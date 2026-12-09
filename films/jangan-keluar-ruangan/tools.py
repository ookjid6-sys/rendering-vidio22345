#!/usr/bin/env python3
"""Pipeline audio 'Jangan Keluar Dari Ruangan Itu' (horor 3D cartoon).
  python tools.py cues <dir>  -> cues.js (kosong, suara = 1 file narasi utuh)
  python tools.py mix  <dir>  -> out/mix.wav (narasi + musik horor + sfx, sinkron timeline)
Suara: vo/narasi.wav (audio buatan user). Musik & SFX disintesis numpy (tanpa sample pihak ketiga)."""
import sys, os, json, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
CMD = sys.argv[1] if len(sys.argv) > 1 else 'mix'
HERE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))


def load_tl():
    js = ("const w={};new Function('window',require('fs').readFileSync(%r,'utf8'))(w);"
          "console.log(JSON.stringify(w.TL))" % os.path.join(HERE, 'timeline.js'))
    return json.loads(subprocess.check_output(['node', '-e', js]).decode())


if CMD == 'cues':
    open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES={};\n')
    print('cues.js kosong (narasi tunggal)')
    sys.exit(0)

TL = load_tl()
DUR = TL['dur']
N = int(DUR * SR) + SR
rng = np.random.default_rng(777)


def tt(n): return np.arange(n) / SR
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12.0)


def put(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    sig = sig[:len(buf) - i]
    a = (pan + 1) * np.pi / 4
    buf[i:i + len(sig), 0] += sig * gain * np.cos(a)
    buf[i:i + len(sig), 1] += sig * gain * np.sin(a)


def bp(x, lo, hi, order=2):
    hi = min(hi, SR / 2 - 100)
    return signal.sosfilt(signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, fc, order=2): return signal.sosfilt(signal.butter(order, fc, btype='low', fs=SR, output='sos'), x)
def hp(x, fc, order=2): return signal.sosfilt(signal.butter(order, fc, btype='high', fs=SR, output='sos'), x)
def noise(n): return rng.standard_normal(n)


def env(n, a, r):
    e = np.ones(n); na, nr = max(1, min(n, int(a * SR))), max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na) ** 1.5; e[n - nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


# ---------------------------------------------------------------- voice
def load_voice():
    p = os.path.join(HERE, 'vo', 'narasi.wav')
    if not os.path.isfile(p):
        print('ERROR: vo/narasi.wav tidak ada'); sys.exit(2)
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


# ---------------------------------------------------------------- synth musik
def pad(f, dur, bright=900):
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for k in range(1, 7): x += np.sin(2 * np.pi * f * k * t + k) / k ** 1.2 * (0.8 + 0.2 * np.sin(2 * np.pi * (.05 + .013 * k) * t))
    return lp(x, bright) * env(n, 2.0, 2.5) * .5


def boxnote(f, dur=2.4):
    n = int(dur * SR); t = tt(n)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) + .35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 4.5) + .18 * np.sin(2 * np.pi * f * 4.01 * t) * np.exp(-t * 7)
    x[:80] *= np.linspace(0, 1, 80)
    return x * .55


def thump(f0=55, dur=.5, g=1.0):
    n = int(dur * SR); t = tt(n)
    fr = f0 + 40 * np.exp(-t * 28)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9)
    return x * g


def hat(dur=.06):
    n = int(dur * SR); return hp(noise(n), 6000) * np.exp(-tt(n) * 70) * .4


music = np.zeros((N, 2))
BOX_A = [76, 79, 81, 79, 76, 74, 76, None, 72, 74, 76, 74, 72, 71, 69, None]   # A-minor lullaby
BOX_M = [67, 71, 74, 72, 71, 69, 71, None, 67, 69, 71, 69, 67, 66, 64, None]


def sec_box(s, notes=BOX_A, bpm=84, g=.22, drone=True):
    b = 60 / bpm; t = s['t0'] + .5; i = 0
    if drone:
        put(music, pad(mtof(33), s['t1'] - s['t0'] + 2, 500), s['t0'], .55)
        put(music, pad(mtof(40), s['t1'] - s['t0'] + 2, 500), s['t0'], .3)
    while t < s['t1'] - 1.5:
        m = notes[i % len(notes)]
        if m is not None:
            det = 1.0 + (.012 if (i // 16) % 2 else 0) * (1 if i % 3 == 0 else 0)
            put(music, boxnote(mtof(m) * det), t, g, -.25 + .5 * ((i % 4) / 3))
        t += b * (1.0 + .06 * rng.standard_normal() * (1 if s.get('wobble') else 0)); i += 1


def sec_dread(s, g=1.0, hi=True):
    d = s['t1'] - s['t0'] + 2
    put(music, pad(mtof(33), d, 380), s['t0'], .7 * g)
    put(music, pad(mtof(34), d, 380), s['t0'], .45 * g)      # sekon kecil: bergesekan
    put(music, pad(mtof(39), d, 450), s['t0'], .3 * g)       # tritone
    if hi:
        n = int(d * SR); t = tt(n)
        fr = 2200 + 140 * np.sin(2 * np.pi * .13 * t) + 60 * np.sin(2 * np.pi * .41 * t)
        x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (0.5 + .5 * np.sin(2 * np.pi * 5.5 * t)) ** 2 * .06
        put(music, x * env(n, 3, 3), s['t0'], g, .3)


def sec_tense(s, bpm=62, g=1.0):
    sec_dread(s, g)
    b = 60 / bpm; t = s['t0']
    while t < s['t1'] - .3:
        put(music, thump(49, .7, .5), t, .5 * g); put(music, thump(55, .5, .3), t + .18, .35 * g)
        t += b
    t = s['t0'] + 1
    while t < s['t1'] - 2:
        put(music, boxnote(mtof(76 + int(rng.integers(0, 3)) * 1) * 1.0, 3.0), t, .12, rng.uniform(-.6, .6)); t += rng.uniform(2.4, 4.2)


def sec_chase(s):
    b = 60 / 142; t = s['t0']; i = 0
    put(music, pad(mtof(33), s['t1'] - s['t0'] + 1, 700), s['t0'], .6)
    put(music, pad(mtof(34), s['t1'] - s['t0'] + 1, 700), s['t0'], .35)
    osti = [33, 33, 36, 33, 39, 36, 33, 32]
    while t < s['t1'] - .2:
        put(music, thump(52, .35, 1.0), t, .75 if i % 2 == 0 else .45)
        n = int(b / 2 * SR * .9); tm = tt(n)
        note = mtof(osti[i % 8] + 12); x = (signal.sawtooth(2 * np.pi * note * tm) * np.exp(-tm * 7)) * .5
        put(music, lp(x, 1800), t, .3, .2)
        put(music, hat(), t + b / 2, .5, -.3)
        if i % 4 == 2: put(music, hp(noise(int(.15 * SR)), 2000) * np.exp(-tt(int(.15 * SR)) * 22) * .5, t, .35)
        t += b; i += 1
    n = int((s['t1'] - s['t0']) * SR); tm = tt(n)
    put(music, np.sin(2 * np.pi * np.cumsum(900 + 1700 * tm / tm[-1]) / SR) * .05 * (tm / tm[-1]), s['t0'], 1.0)


def sec_morning(s):
    sec_box(dict(t0=s['t0'], t1=s['t1']), BOX_M, 96, .2, False)
    put(music, pad(mtof(45), s['t1'] - s['t0'] + 1, 700), s['t0'], .35)
    put(music, pad(mtof(52), s['t1'] - s['t0'] + 1, 700), s['t0'], .25)


def sec_quiet(s):
    put(music, pad(mtof(33), s['t1'] - s['t0'] + 2, 300), s['t0'], .55)


KINDS = {'box': sec_box, 'dread': sec_dread, 'tense': sec_tense, 'chase': sec_chase, 'morning': sec_morning, 'quiet': sec_quiet}
for sec in TL.get('music', []):
    KINDS[sec['kind']](sec)

gate = np.ones(N)
for a, b in TL.get('silences', []):
    ia, ib = int(a * SR), int(b * SR); f = int(.15 * SR)
    gate[ia:ib] = 0.0
    gate[max(0, ia - f):ia] = np.linspace(1, 0, ia - max(0, ia - f))
    gate[ib:ib + f] = np.linspace(0, 1, len(gate[ib:ib + f]))
music *= gate[:, None]

# ---------------------------------------------------------------- sfx
sfx = np.zeros((N, 2)); beds = np.zeros((N, 2))


def bed(kind, dur):
    n = int(dur * SR); t = tt(n); fade = np.minimum(1, np.minimum(t / 2, (dur - t) / 2))
    if kind == 'hum':
        x = np.sin(2 * np.pi * 100 * t) * .5 + np.sin(2 * np.pi * 200 * t) * .25 + np.sin(2 * np.pi * 300 * t) * .12 + lp(noise(n), 500) * .08
        return x * .22 * fade
    if kind == 'wind':
        slow = lambda f, ph=0: .55 + .45 * np.sin(2 * np.pi * f * t + ph)
        return (bp(noise(n), 150, 700) * slow(.11) + .5 * bp(noise(n), 500, 1400) * slow(.07, 2)) * .4 * fade
    if kind == 'heart':
        return np.zeros(n)
    return np.zeros(n)


def heart(dur, bpm):
    n = int(dur * SR); x = np.zeros(n); b = 60 / bpm; t = 0.0
    while t < dur - .5:
        for off, g in ((0, 1.0), (.22, .7)):
            k = int((t + off) * SR); m = int(.25 * SR); tm = tt(m)
            seg = (np.sin(2 * np.pi * 52 * tm) + .4 * np.sin(2 * np.pi * 95 * tm)) * np.exp(-tm * 16) * g
            x[k:k + m] += seg[:max(0, min(m, n - k))]
        t += b
    return x * .9


def keys(dur):
    n = int(dur * SR); x = np.zeros(n); t = 0
    while t < dur - .05:
        m = int(.012 * SR); tm = tt(m); k = int(t * SR)
        c = (bp(noise(m), 2200, 6500) * np.exp(-tm * 400) + .4 * np.sin(2 * np.pi * rng.uniform(900, 1500) * tm) * np.exp(-tm * 500))
        x[k:k + m] += c[:max(0, min(m, n - k))] * rng.uniform(.5, 1)
        t += rng.choice([.07, .09, .11, .16, .24, .45]) * (1 if rng.random() > .08 else 3)
    return x * .55


def steps(n, dt, surf):
    out = np.zeros(int((n * dt + .6) * SR))
    for i in range(n):
        m = int(.2 * SR); tm = tt(m)
        if surf == 'tile': s = hp(noise(m), 1800) * np.exp(-tm * 50) * .7 + .6 * np.sin(2 * np.pi * 120 * tm) * np.exp(-tm * 45)
        elif surf == 'metal': s = (bp(noise(m), 600, 3500) * np.exp(-tm * 38) + .5 * np.sin(2 * np.pi * 330 * tm) * np.exp(-tm * 30)) * .9
        else: s = lp(noise(m), 700) * np.exp(-tm * 45) + .6 * np.sin(2 * np.pi * 80 * tm) * np.exp(-tm * 40)
        j = max(0, int((i * dt + rng.uniform(-.015, .015)) * SR))
        seg = out[j:j + m]; seg += s[:len(seg)] * rng.uniform(.75, 1.15)
    return out


def rattle(n, dt):
    out = np.zeros(int((n * dt + 1.0) * SR))
    for i in range(n):
        m = int(.5 * SR); tm = tt(m)
        s = (bp(noise(m), 800, 4500) * np.exp(-tm * 22) + .5 * np.sin(2 * np.pi * 2300 * tm) * np.exp(-tm * 18) + .6 * np.sin(2 * np.pi * 160 * tm) * np.exp(-tm * 30)) * .8
        j = int((i * dt + rng.uniform(-.03, .03)) * SR); seg = out[j:j + m]; seg += s[:len(seg)]
    return out


def buzz(dur):
    n = int(dur * SR); t = tt(n)
    gate_ = (np.sin(2 * np.pi * 4.2 * t) > -.2).astype(float)
    x = (signal.square(2 * np.pi * 150 * t) * .4 + np.sin(2 * np.pi * 300 * t) * .3) * gate_
    return lp(x, 1800) * .5 * env(n, .02, .05)


def ring(dur):
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    per = 1.6
    for k in range(int(dur / per) + 1):
        for j in range(4):
            m = int(.11 * SR); tm = tt(m); f = 1320 if j % 2 == 0 else 1760
            s = (np.sin(2 * np.pi * f * tm) + .3 * np.sin(2 * np.pi * f * 2 * tm)) * env(m, .005, .02)
            a = int((k * per + j * .16) * SR); seg = x[a:a + m]; seg += s[:len(seg)] * .4
    return x * .6


def ding(f=1175, dur=2.5):
    n = int(dur * SR); t = tt(n)
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3)) * np.exp(-t * 1.9) * .5


def hit(g=1.0):
    n = int(2.4 * SR); t = tt(n)
    x = thump(42, 2.4, 1.2) * np.exp(-t * .8) * 1.0
    x += lp(noise(n), 400) * np.exp(-t * 6) * .6
    for f, a in [(1760, .35), (1864, .3), (3322, .22), (2489, .18)]:
        x += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * 2.2) * .5
    return x * .55 * g


def whisper(dur):
    n = int(dur * SR); t = tt(n)
    x = bp(noise(n), 1200, 6500) * (.5 + .5 * np.sin(2 * np.pi * 3.3 * t)) ** 1.5 * np.sin(np.pi * t / dur) ** 1.5
    return x * .5


def creak(dur):
    n = int(dur * SR); t = tt(n)
    f = 170 + 60 * np.sin(2 * np.pi * .9 * t) + 40 * t / dur
    x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * 9 * t))
    return lp(x, 1400) * np.sin(np.pi * t / dur) * .35


def flicker(dur):
    n = int(dur * SR); x = np.zeros(n); t = 0
    while t < dur - .05:
        m = int(rng.uniform(.02, .08) * SR); k = int(t * SR); tm = tt(m)
        s = (np.sin(2 * np.pi * 100 * tm) * .6 + hp(noise(m), 3000) * .5) * np.exp(-tm * 20)
        x[k:k + m] += s[:max(0, min(m, n - k))]; t += rng.uniform(.04, .22)
    return x * .5


def swell(dur):
    n = int(dur * SR); t = tt(n)
    return bp(noise(n), 400, 6000) * (t / dur) ** 2.2 * .6


def birds(dur):
    n = int(dur * SR); x = np.zeros(n); t = 0
    while t < dur - .5:
        m = int(rng.uniform(.08, .18) * SR); tm = tt(m); f0 = rng.uniform(2600, 4200)
        f = f0 * (1 + .35 * np.sin(2 * np.pi * rng.uniform(8, 18) * tm) * np.exp(-tm * 6))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tm * 14)
        for r in range(int(rng.integers(2, 5))):
            k = int((t + r * .13) * SR); x[k:k + m] += s[:max(0, min(m, n - k))] * .3
        t += rng.uniform(.7, 2.2)
    return x * .6


def synth(e):
    ty = e['type']; g = e.get('g', 1.0); t = e['t']
    if ty == 'bed':
        if e['kind'] == 'heart': put(beds, heart(e['t1'] - t, e.get('bpm', 70)), t, g * .6, 0)
        else: put(beds, bed(e['kind'], e['t1'] - t), t, g, 0)
    elif ty == 'keys': put(sfx, keys(e['dur']), t, g, -.2)
    elif ty == 'steps': put(sfx, steps(e['n'], e['dt'], e.get('surface', 'carpet')), t, g * .7, .1)
    elif ty == 'rattle': put(sfx, rattle(e['n'], e['dt']), t, g, -.3)
    elif ty == 'buzz': put(sfx, buzz(e['dur']), t, g, 0)
    elif ty == 'ring': put(sfx, ring(e['dur']), t, g, -.1)
    elif ty == 'ding': put(sfx, ding(e.get('f', 1175)), t, g, .2)
    elif ty == 'hit': put(sfx, hit(), t, g, 0)
    elif ty == 'whisper': put(sfx, whisper(e['dur']), t, g, rng.uniform(-.7, .7))
    elif ty == 'creak': put(sfx, creak(e['dur']), t, g, -.1)
    elif ty == 'flicker': put(sfx, flicker(e['dur']), t, g, 0)
    elif ty == 'swell': put(sfx, swell(e['dur']), t, g, 0)
    elif ty == 'birds': put(sfx, birds(e['dur']), t, g, .3)
    elif ty == 'thud': put(sfx, thump(60, .5, 1.0), t, g, 0)


for e in TL['ev']:
    synth(e)

# ---------------------------------------------------------------- voice bus
v = load_voice()
v = hp(v, 70)
pk = np.max(np.abs(v)) + 1e-9
v = v / pk * .9
v = np.tanh(1.6 * v) / np.tanh(1.6)
act = np.abs(v) > .02
rms = np.sqrt(np.mean(v[act] ** 2)) if act.any() else .1
v = np.clip(v * (0.17 / max(rms, 1e-4)), -.95, .95)
vt = TL.get('voice_t', 0.0)
voice = np.zeros((N, 2)); put(voice, v, vt, 1.0, 0)
# gema horor pada baris tertentu [t0, t1, delay, gain]
for a, b, dl, gn in TL.get('echo', []):
    ia, ib = int(a * SR), int(b * SR); seg = lp(v[ia:ib], 2600)
    for k, (d2, g2) in enumerate([(dl, gn), (dl * 2, gn * .55), (dl * 3, gn * .3)]):
        j = int((a + d2) * SR); L = min(len(seg), N - j)
        voice[j:j + L, 0] += seg[:L] * g2; voice[j:j + L, 1] += seg[:L] * g2 * (.8 if k % 2 else 1.1)

venv = np.zeros(N); L = min(len(v), N); venv[:L] = np.abs(v[:L])
w = int(.2 * SR); venv = np.convolve(venv, np.ones(w) / w, mode='same')
duck = 1 - .5 * np.clip(venv / .06, 0, 1)
duck = np.convolve(duck, np.ones(int(.25 * SR)) / int(.25 * SR), mode='same'); duck = np.clip(duck, .35, 1)


def reverb(x, wet=.25, rt=2.0):
    n = int(rt * SR); t = tt(n); out = np.zeros_like(x)
    for c in range(2):
        ir = lp(noise(n) * np.exp(-t * 3.8 / rt * 1.6), 4500); ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x * (1 - wet) + out * wet * 1.4


music = reverb(music, .35, 3.0); sfx = reverb(sfx, .22, 1.6)
mix = voice * 1.0 + music * .55 * duck[:, None] + sfx * .6 * (.55 + .45 * duck)[:, None] + beds * .55 * (.5 + .5 * duck)[:, None]
fo = np.ones(N); a = int((DUR - 1.5) * SR); b = int(DUR * SR); fo[a:b] = np.linspace(1, 0, b - a); fo[b:] = 0
mix *= (fo * np.minimum(1, np.arange(N) / (.4 * SR)))[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix)); mix = mix / mx * .92 if mx > .92 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', float(np.max(np.abs(mix))))
