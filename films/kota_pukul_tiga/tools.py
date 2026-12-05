#!/usr/bin/env python3
import sys, os, json, subprocess, tempfile
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
CMD = sys.argv[1] if len(sys.argv) > 1 else 'mix'
HERE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
VOICE_DIR = os.path.join(HERE, 'vo')
os.makedirs(VOICE_DIR, exist_ok=True)


def load_tl():
    js = (
        "const w={};new Function('window',require('fs').readFileSync(%r,'utf8'))(w);"
        "console.log(JSON.stringify(w.TL))" % os.path.join(HERE, 'timeline.js')
    )
    return json.loads(subprocess.check_output(['node', '-e', js]).decode())


TL = load_tl()
DUR = TL['dur']
N = int(DUR * SR) + SR
rng = np.random.default_rng(1234)


def find_wav(i):
    p = os.path.join(VOICE_DIR, str(i) + '.wav')
    return p if os.path.isfile(p) else None


def read_wav(p):
    sr, x = wavfile.read(p)
    if x.dtype.kind == 'i':
        x = x.astype(np.float32) / np.iinfo(x.dtype).max
    else:
        x = x.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    return sr, x


def trim(x, sr, thr=0.006):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(0.03 * sr))
    b = min(len(x), idx[-1] + int(0.08 * sr))
    return x[a:b]


def resample(x, sr):
    if sr == SR:
        return x
    from math import gcd
    g = gcd(SR, sr)
    return signal.resample_poly(x, SR // g, sr // g).astype(np.float32)


def atempo(x, f):
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav')
        wavfile.write(a, SR, x.astype(np.float32))
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-filter:a', 'atempo=%.4f' % f, b])
        return read_wav(b)[1]


if CMD == 'cues':
    cues = {}
    for l in TL['lines']:
        p = find_wav(l['id'])
        if not p:
            print('WAV tidak ketemu untuk', l['id'])
            sys.exit(2)
        sr, x = read_wav(p)
        cues[l['id']] = round(len(trim(x, sr)) / sr, 3)
    open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES=' + json.dumps(cues) + ';\n')
    print('cues.js:', cues)
    sys.exit(0)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


MODES = {
    'dorian': [0, 2, 3, 5, 7, 9, 10],
    'aeolian': [0, 2, 3, 5, 7, 8, 10],
    'mixolydian': [0, 2, 4, 5, 7, 9, 10],
    'ionian': [0, 2, 4, 5, 7, 9, 11]
}


def deg(root, mode, d):
    s = MODES[mode]
    return root + 12 * (d // 7) + s[d % 7]


def tt(n):
    return np.arange(n) / SR


def put(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf):
        return
    sig = sig[:len(buf) - i]
    a = (pan + 1) * np.pi / 4
    buf[i:i + len(sig), 0] += sig * gain * np.cos(a)
    buf[i:i + len(sig), 1] += sig * gain * np.sin(a)


def adsr(n, a, rel):
    e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(rel * SR))
    na, nr = min(na, n), min(nr, n)
    e[:na] = np.linspace(0, 1, na) ** 1.5
    e[n - nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


def bp(x, lo, hi, order=2):
    hi = min(hi, SR / 2 - 100)
    sos = signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype='low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype='high', fs=SR, output='sos'), x)


def noise(n):
    return rng.standard_normal(n)


def organ(f, dur):
    n = int((dur + 0.7) * SR)
    t = tt(n)
    x = np.zeros(n)
    for k, a in enumerate([1, 0.5, 0.33, 0.2, 0.12, 0.07], 1):
        x += a * (np.sin(2 * np.pi * f * k * t) + np.sin(2 * np.pi * f * 1.004 * k * t + 1))
    return x * adsr(n, 0.3, 0.7) * 0.5


def fiddle(f, dur):
    n = int((dur + 0.25) * SR)
    t = tt(n)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t / 0.35)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.zeros(n)
    for k in range(1, 11):
        x += np.sin(k * ph) / k
    x += 0.04 * lp(noise(n), 3000)
    return lp(x, 3200) * adsr(n, 0.09, 0.22)


def bellsyn(f, dur=4.0, g=1.0):
    n = int(dur * SR)
    t = tt(n)
    x = np.zeros(n)
    for r, a, d in [(1, 1, 1.0), (2.0, 0.55, 0.7), (2.76, 0.5, 0.55), (5.4, 0.22, 0.35), (8.93, 0.12, 0.25)]:
        x += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (1.1 / d))
    x[:100] *= np.linspace(0, 1, 100)
    return x * 0.5 * g


def drone(f, dur):
    n = int(dur * SR)
    t = tt(n)
    x = np.zeros(n)
    for k in range(1, 7):
        x += np.sin(2 * np.pi * f * k * t + k) / (k ** 1.1) * (0.75 + 0.25 * np.sin(2 * np.pi * (0.07 + 0.02 * k) * t))
    x += 0.5 * np.sin(2 * np.pi * f * 1.5 * t)
    return lp(x, 900) * adsr(n, 1.5, 1.8) * 0.5


music = np.zeros((N, 2))
drn = np.zeros((N, 2))


def sec_lament(s):
    r, m = s['root'], s['mode']
    put(drn, drone(mtof(r - 12), s['t1'] - s['t0'] + 1), s['t0'], 0.55)
    put(drn, drone(mtof(r - 5), s['t1'] - s['t0'] + 1), s['t0'], 0.3)
    mel = [(4, 2.4), (3, 1.4), (2, 1.6), (0, 3.2), (1, 1.4), (2, 1.6), (4, 3.0), (5, 1.6), (4, 2.0), (2, 2.4), (3, 1.4), (0, 4.0)]
    t = 1.0
    for d, l in mel:
        put(music, fiddle(mtof(deg(r + 12, m, d)), l), s['t0'] + t, 0.33, 0.15)
        t += l
        if t > s['t1'] - s['t0'] - 1:
            break


for sec in TL.get('music', []):
    if sec.get('kind') == 'lament':
        sec_lament(sec)

gate = np.ones(N)
for a, b in TL.get('silences', []):
    ia, ib = int(a * SR), int(b * SR)
    f = int(0.25 * SR)
    gate[ia:ib] = 0.0
    gate[max(0, ia - f):ia] = np.linspace(1, 0, ia - max(0, ia - f))
    gate[ib:ib + f] = np.linspace(0, 1, len(gate[ib:ib + f]))
music *= gate[:, None]
drn *= (0.35 + 0.65 * gate)[:, None]

sfx = np.zeros((N, 2))
beds = np.zeros((N, 2))


def make_bed(kind, dur):
    n = int(dur * SR)
    t = tt(n)
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 1.5))
    slow = lambda f, ph=0: 0.55 + 0.45 * np.sin(2 * np.pi * f * t + ph)
    if kind == 'wind':
        x = bp(noise(n), 150, 700) * slow(0.11) + 0.5 * bp(noise(n), 500, 1400) * slow(0.07, 2)
        return x * 0.45 * fade
    if kind == 'hall':
        return lp(noise(n), 500) * slow(0.05) * 0.3 * fade
    return np.zeros(n)


def steps(n, dt, surface):
    out = np.zeros(int((n * dt + 0.5) * SR))
    for i in range(n):
        m = int(0.16 * SR)
        tm = tt(m)
        s = lp(noise(m), 1200) * np.exp(-tm * 45) + 0.7 * np.sin(2 * np.pi * 90 * tm) * np.exp(-tm * 40)
        j = max(0, int((i * dt + rng.uniform(-0.02, 0.02)) * SR))
        seg = out[j:j + m]
        seg += s[:len(seg)] * (0.8 + 0.4 * rng.random())
    return out


def synth_event(e):
    ty = e['type']
    g = e.get('g', 1.0)
    t = e['t']
    if ty == 'bed':
        put(beds, make_bed(e['kind'], e['t1'] - t), t, g * 0.5, 0)
    elif ty == 'toll':
        put(sfx, bellsyn(e['f'], 7, 1), t, g * 0.55, 0)
    elif ty == 'bell':
        put(sfx, bellsyn(e['f'], 5, 1), t, g * 0.55, 0.1)
    elif ty == 'steps':
        put(sfx, steps(e['n'], e['dt'], e['surface']), t, g * 0.7, 0.1)
    elif ty == 'shatter':
        n = int(1.1 * SR)
        tm = tt(n)
        x = hp(noise(n), 1500) * np.exp(-tm * 35) * 0.5
        put(sfx, x, t, g * 0.7, 0)


for e in TL.get('ev', []):
    synth_event(e)

voice = np.zeros((N, 2))
venv = np.zeros(N)
for l in TL.get('lines', []):
    p = find_wav(l['id'])
    if not p:
        print('PERINGATAN: suara hilang', l['id'])
        continue
    sr, x = read_wav(p)
    x = resample(trim(x, sr), sr)
    slot = l['max'] - l['t']
    d = len(x) / SR
    if d > slot and slot > 0.2:
        f = min(1.35, d / slot)
        x = atempo(x, f)
    pk = np.max(np.abs(x)) + 1e-9
    x = x / pk * 0.9
    x = np.tanh(1.8 * x) / np.tanh(1.8)
    rms = np.sqrt(np.mean(x ** 2))
    x = x * (0.13 / max(rms, 1e-4))
    x = np.clip(x, -0.95, 0.95)
    x = x * adsr(len(x), 0.01, 0.06)
    put(voice, x, l['t'], 1.0, 0.0)
    i = int(l['t'] * SR)
    venv[i:i + len(x)] = np.maximum(venv[i:i + len(x)], np.abs(x)[:len(venv) - i])

w = int(0.18 * SR)
env = np.convolve(venv, np.ones(w) / w, mode='same')
duck = 1 - 0.62 * np.clip(env / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode='same')
duck = np.clip(duck, 0.3, 1)


def reverb(x, wet=0.22, rt=1.8):
    n = int(rt * SR)
    t = tt(n)
    out = np.zeros_like(x)
    for c in range(2):
        ir = noise(n) * np.exp(-t * 3.6 / rt * 1.6)
        ir = lp(ir, 5000)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x * (1 - wet) + out * wet * 1.4


music = reverb(music, 0.3, 2.2)
drn = reverb(drn, 0.15, 1.5)
sfx = reverb(sfx, 0.22, 1.4)
mus = (music * 0.9 + drn * 0.8) * duck[:, None]
sf = (sfx * 0.9) * (0.45 + 0.55 * duck)[:, None]
bd = beds * (0.4 + 0.6 * duck)[:, None]

mix = voice * 1.0 + mus * 0.55 + sf * 0.55 + bd * 0.5
fo = np.ones(N)
a = int((DUR - 1.8) * SR)
b = int(DUR * SR)
fo[a:b] = np.linspace(1, 0, b - a)
fo[b:] = 0
fi = np.minimum(1, np.arange(N) / (0.8 * SR))
mix *= (fo * fi)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix))
mix = mix / mx * 0.9 if mx > 0.9 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', float(np.max(np.abs(mix))))
