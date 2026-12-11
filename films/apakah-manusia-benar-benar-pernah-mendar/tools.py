#!/usr/bin/env python3
"""Audio pipeline: narasi manual (vo/narration.wav) + musik & efek suara sintetis.
  python tools.py cues <dir>  -> cues.js (durasi & jeda narasi asli, dipakai untuk sinkron visual)
  python tools.py mix  <dir>  -> out/mix.wav
Semua musik dan SFX disintesis dengan numpy (tanpa sampel pihak ketiga)."""
import sys, os, json, subprocess, tempfile
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
CMD = sys.argv[1] if len(sys.argv) > 1 else 'mix'
HERE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.join(HERE, 'vo', 'narration.wav')
rng = np.random.default_rng(42)


def read_wav(p):
    sr, x = wavfile.read(p)
    x = x.astype(np.float32) / np.iinfo(x.dtype).max if x.dtype.kind == 'i' else x.astype(np.float32)
    return sr, (x.mean(axis=1) if x.ndim > 1 else x)


def trim(x, sr, thr=0.006):
    i = np.where(np.abs(x) > thr)[0]
    if len(i) == 0:
        return x
    return x[max(0, i[0] - int(.03 * sr)):min(len(x), i[-1] + int(.08 * sr))]


def pauses(x, sr):
    hop = int(.01 * sr); n = len(x) // hop
    e = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1))
    thr = max(.004, .06 * np.percentile(e, 90)); low = e < thr; out = []; i = 0
    while i < n:
        if low[i]:
            j = i
            while j < n and low[j]:
                j += 1
            d = (j - i) * .01
            if d >= .22 and i > 20 and j < n - 20:
                out.append([round((i + j) / 2 * .01, 3), round(d, 3)])
            i = j
        else:
            i += 1
    return out


if CMD == 'cues':
    if not os.path.isfile(VOICE):
        print('vo/narration.wav belum ada'); sys.exit(2)
    sr, x = read_wav(VOICE); x = trim(x, sr)
    cue = {'narration': round(len(x) / sr, 3), 'pauses': pauses(x, sr)}
    open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES=' + json.dumps(cue) + ';\n')
    print('cues.js:', cue['narration'], 's,', len(cue['pauses']), 'jeda'); sys.exit(0)

js = ("const fs=require('fs'),p=%r;const w={};new Function('window',fs.readFileSync(p+'/timeline.js','utf8'))(w);"
      "const c={};try{new Function('window',fs.readFileSync(p+'/cues.js','utf8'))(c)}catch(e){}"
      "process.stdout.write(JSON.stringify(w.TL.resolve(c.CUES||{})))") % HERE
R = json.loads(subprocess.check_output(['node', '-e', js]).decode())
DUR = R['dur']; N = int(DUR * SR) + SR


def mtof(m): return 440.0 * 2 ** ((m - 69) / 12.0)
def tt(n): return np.arange(n) / SR
def noise(n): return rng.standard_normal(n)
def lp(x, fc, o=2): return signal.sosfilt(signal.butter(o, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, o=2): return signal.sosfilt(signal.butter(o, fc, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, min(b, SR / 2 - 100)], 'band', fs=SR, output='sos'), x)


def put(buf, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    sig = sig[:len(buf) - i]; a = (pan + 1) * np.pi / 4
    buf[i:i + len(sig), 0] += sig * g * np.cos(a); buf[i:i + len(sig), 1] += sig * g * np.sin(a)


def env(n, a, r):
    e = np.ones(n); na, nr = min(max(1, int(a * SR)), n), min(max(1, int(r * SR)), n)
    e[:na] = np.linspace(0, 1, na) ** 1.5; e[n - nr:] *= np.linspace(1, 0, nr) ** 1.5; return e


def organ(f, d):
    n = int((d + .6) * SR); t = tt(n); x = sum(a * (np.sin(2 * np.pi * f * k * t) + np.sin(2 * np.pi * f * 1.004 * k * t + 1)) for k, a in enumerate([1, .5, .33, .2, .1], 1))
    return x * env(n, .4, .6) * .4


def harp(f, d=2.2):
    n = int(d * SR); t = tt(n); x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 * np.exp(-t * (2.5 + 1.2 * k)) for k in range(1, 7)); x[:150] *= np.linspace(0, 1, 150); return x * .8


def bell(f, d=4.0):
    n = int(d * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (1.1 / dd)) for r, a, dd in [(1, 1, 1.0), (2.0, .55, .7), (2.76, .5, .55), (5.4, .22, .35)]); x[:100] *= np.linspace(0, 1, 100); return x * .5


def drum(d=.5, f0=100, hard=1.0):
    n = int(d * SR); t = tt(n); fr = 55 + (f0 - 55) * np.exp(-t * 25); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9) + .3 * hard * lp(noise(n), 900) * np.exp(-t * 30)


def drone(f, d):
    n = int(d * SR); t = tt(n); x = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.1 * (.75 + .25 * np.sin(2 * np.pi * (.07 + .02 * k) * t)) for k in range(1, 6)); return lp(x, 800) * env(n, 1.5, 1.8) * .5


def brass(f, d):
    n = int((d + .4) * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(f * (1 + .003 * np.sin(2 * np.pi * 4.8 * t))) / SR
    return lp(sum(np.sin(k * ph) / k ** .9 for k in range(1, 10)), 2000) * env(n, .35, .5) * .45


MODE = {'min': [0, 2, 3, 5, 7, 8, 10], 'maj': [0, 2, 4, 5, 7, 9, 11]}
def deg(root, mode, d): return root + 12 * (d // 7) + MODE[mode][d % 7]

music = np.zeros((N, 2)); drn = np.zeros((N, 2))


def sec_doubt(s):
    r, a, b = s['root'], s['t0'], s['t1']
    put(drn, drone(mtof(r - 12), b - a + 1), a, .55); put(drn, drone(mtof(r - 5), b - a + 1), a, .3)
    t = a; k = 0
    while t < b:
        put(music, drum(.5, 80, .4), t, .32 if k % 2 == 0 else .2); t += .95; k += 1
    t = a + .8; seq = [0, 2, 4, 2, 6, 4, 1, 3]; k = 0
    while t < b - .5:
        put(music, harp(mtof(deg(r + 24, 'min', seq[k % 8]))), t, .24, -.4 + .1 * (k % 8)); t += 1.45; k += 1
    for tc in np.arange(a + 2.0, b - 2.0, 8.0):
        for d in (0, 2, 4): put(music, organ(mtof(deg(r, 'min', d)), 5.0), tc, .12, -.2)


def sec_wonder(s):
    r, a, b = s['root'], s['t0'], s['t1']; bt = 60 / 92
    put(drn, drone(mtof(r - 12), b - a + 1), a, .4)
    ch = [(0, 2, 4), (5, 7, 9), (3, 5, 7), (4, 6, 8)]; t = a; ci = 0
    while t < b - .5:
        c = ch[ci % 4]
        for d in c: put(music, organ(mtof(deg(r, 'maj', d)), 4 * bt), t, .14, -.15)
        for j, d in enumerate([0, 2, 4, 7, 4, 2, 4, 7]): put(music, harp(mtof(deg(r + 12, 'maj', d + c[0]))), t + j * bt / 2, .2, -.4 + .1 * j)
        if ci % 2 == 0: put(music, bell(mtof(deg(r + 24, 'maj', c[0] + 4)), 3.0), t + bt, .14, .3)
        t += 4 * bt; ci += 1


def sec_triumph(s):
    r, a, b = s['root'], s['t0'], s['t1']; bt = 60 / 84
    put(drn, drone(mtof(r - 12), b - a + 1), a, .4)
    ch = [(0, 2, 4), (4, 6, 8), (5, 7, 9), (3, 5, 7)]; t = a + .45; ci = 0
    while t < b - .4:
        c = ch[ci % 4]
        for d in c: put(music, organ(mtof(deg(r, 'maj', d)), 4 * bt), t, .2, -.1)
        for j, d in enumerate([0, 2, 4, 7, 9, 7, 4, 2]): put(music, harp(mtof(deg(r + 12, 'maj', d + c[0]))), t + j * bt / 2, .24, -.4 + .1 * j)
        put(music, drum(.6, 100, 1), t, .4); put(music, bell(mtof(deg(r + 24, 'maj', c[0])), 3.0), t, .2)
        t += 4 * bt; ci += 1
    for d in (0, 4, 7): put(music, brass(mtof(deg(r, 'maj', d)), 3.0), a + .5, .26, -.1 + .05 * d)
    put(music, bell(mtof(r + 24), 5), a + .5, .3)


for s in R['music']:
    {'doubt': sec_doubt, 'wonder': sec_wonder, 'triumph': sec_triumph}[s['kind']](s)

gate = np.ones(N)
for a, b in R['silences']:
    ia, ib, f = int(a * SR), int(b * SR), int(.2 * SR)
    gate[ia:ib] = 0; gate[max(0, ia - f):ia] = np.linspace(1, 0, ia - max(0, ia - f)); gate[ib:ib + f] = np.linspace(0, 1, len(gate[ib:ib + f]))
music *= gate[:, None]; drn *= (.35 + .65 * gate)[:, None]

sfx = np.zeros((N, 2)); beds = np.zeros((N, 2))


def ev_synth(e):
    ty, g, t = e['type'], e.get('g', 1.0), e['t']
    if ty == 'bed':
        d = e['t1'] - t; n = int(d * SR); tm = tt(n); fade = np.minimum(1, np.minimum(tm / 1.2, (d - tm) / 1.2))
        put(beds, lp(noise(n), 500) * (.55 + .45 * np.sin(2 * np.pi * .05 * tm)) * .3 * fade, t, g * .5)
    elif ty == 'whoosh':
        d = e.get('dur', 1.0); n = int(d * SR); tm = tt(n); put(sfx, bp(noise(n), 300, 3500) * np.sin(np.pi * tm / d) ** 2 * .5, t, g)
    elif ty == 'swell':
        d = e['dur']; n = int(d * SR); tm = tt(n); put(sfx, bp(noise(n), 400, 4000) * (tm / d) ** 2 * .6, t, g * .8)
    elif ty == 'ping':
        n = int(.5 * SR); tm = tt(n); put(sfx, (np.sin(2 * np.pi * e['f'] * tm) + .4 * np.sin(2 * np.pi * e['f'] * 2.01 * tm)) * np.exp(-tm * 9) * .3, t, g, .2)
    elif ty == 'thud':
        n = int(.7 * SR); tm = tt(n); fr = 40 + 90 * np.exp(-tm * 18); put(sfx, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tm * 6) + .4 * lp(noise(n), 700) * np.exp(-tm * 25), t, g * .8)
    elif ty == 'laser':
        n = int(.6 * SR); tm = tt(n); fr = 2200 * np.exp(-tm * 3.0) + 500; put(sfx, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tm * 4) * .3, t, g, -.1)
    elif ty == 'toll':
        put(sfx, bell(e['f'], 7), t, g * .55); put(sfx, bell(e['f'] * 2.01, 5), t, g * .3)
    elif ty == 'bell':
        put(sfx, bell(e['f'], 5), t, g * .5, rng.uniform(-.3, .3))


for e in R['ev']: ev_synth(e)

voice = np.zeros((N, 2)); venv = np.zeros(N)
if os.path.isfile(VOICE):
    sr, x = read_wav(VOICE); x = trim(x, sr)
    if sr != SR:
        from math import gcd
        g = gcd(SR, sr); x = signal.resample_poly(x, SR // g, sr // g).astype(np.float32)
    ln = R['lines'][0]; slot = ln['max'] - ln['t']; d = len(x) / SR
    if d > slot:
        f = min(1.35, d / slot)
        with tempfile.TemporaryDirectory() as td:
            a, b = os.path.join(td, 'a.wav'), os.path.join(td, 'b.wav'); wavfile.write(a, SR, x.astype(np.float32))
            subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-filter:a', 'atempo=%.4f' % f, b]); x = read_wav(b)[1]
    x = x / (np.max(np.abs(x)) + 1e-9) * .9; x = np.tanh(1.6 * x) / np.tanh(1.6)
    x = x * (.14 / max(np.sqrt(np.mean(x ** 2)), 1e-4)); x = np.clip(x, -.95, .95) * env(len(x), .01, .06)
    put(voice, x, ln['t'], 1.0, 0)
    i = int(ln['t'] * SR); venv[i:i + len(x)] = np.abs(x)[:len(venv) - i]
else:
    print('PERINGATAN: vo/narration.wav tidak ada, video tanpa narasi')

w = int(.18 * SR); ev_ = np.convolve(venv, np.ones(w) / w, mode='same')
duck = np.clip(np.convolve(1 - .6 * np.clip(ev_ / .05, 0, 1), np.ones(int(.3 * SR)) / int(.3 * SR), mode='same'), .3, 1)


def reverb(x, wet=.22, rt=1.8):
    n = int(rt * SR); t = tt(n); out = np.zeros_like(x)
    for c in range(2):
        ir = lp(noise(n) * np.exp(-t * 5.8 / rt), 5000); ir /= np.sqrt(np.sum(ir ** 2)); out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x * (1 - wet) + out * wet * 1.4


music = reverb(music, .3, 2.2); drn = reverb(drn, .15, 1.5); sfx = reverb(sfx, .2, 1.3)
mix = voice + (music * .9 + drn * .8) * duck[:, None] * .55 + sfx * (.45 + .55 * duck)[:, None] * .5 + beds * (.4 + .6 * duck)[:, None] * .5
fo = np.ones(N); a, b = int((DUR - 1.4) * SR), int(DUR * SR); fo[a:b] = np.linspace(1, 0, b - a); fo[b:] = 0
mix *= (fo * np.minimum(1, np.arange(N) / (.5 * SR)))[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix)); mix = mix / mx * .9 if mx > .9 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', round(float(np.max(np.abs(mix))), 3), 'dur', DUR)
