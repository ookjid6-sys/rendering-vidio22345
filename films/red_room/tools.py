#!/usr/bin/env python3
"""RED ROOM audio pipeline.
  python tools.py cues <dir>  -> cues.js (stub, narasi tunggal)
  python tools.py mix  <dir>  -> out/mix.wav (narasi + ambient gelap + SFX)
Narasi: letakkan vo/red_room.wav (atau wav apa pun di vo/). Dipasang di detik 0.
Semua musik & SFX disintesis dengan numpy (tanpa sample pihak ketiga)."""
import sys, os, json, glob, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
CMD = sys.argv[1] if len(sys.argv) > 1 else 'mix'
HERE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))

if CMD == 'cues':
    open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES={};\n')
    print('cues.js stub OK'); sys.exit(0)

js = ("const w={};new Function('window',require('fs').readFileSync(%r,'utf8'))(w);"
      "console.log(JSON.stringify(w.TL))" % os.path.join(HERE, 'timeline.js'))
TL = json.loads(subprocess.check_output(['node', '-e', js]).decode())
DUR = TL['dur']
N = int(DUR * SR) + SR
T = np.arange(N) / SR
rng = np.random.default_rng(666)
VIS = TL['vis']


def tt(n): return np.arange(n) / SR
def noise(n): return rng.standard_normal(n)
def lerp(a, b, x): return a + (b - a) * x
def ramp(x, a, b): return np.clip((x - a) / (b - a), 0, 1)


def bp(x, lo, hi, order=2):
    hi = min(hi, SR / 2 - 100)
    return signal.sosfilt(signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype='low', fs=SR, output='sos'), x)
def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype='high', fs=SR, output='sos'), x)


def put(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    sig = sig[:len(buf) - i]
    a = (pan + 1) * np.pi / 4
    buf[i:i + len(sig), 0] += sig * gain * np.cos(a)
    buf[i:i + len(sig), 1] += sig * gain * np.sin(a)


def curve(keys):
    return np.interp(T, [k[0] for k in keys], [k[1] for k in keys])


def reverb(x, wet=0.25, rt=1.8):
    n = int(rt * SR); t = tt(n); out = np.zeros_like(x)
    for c in range(2):
        ir = lp(noise(n) * np.exp(-t * 5.2 / rt), 5000)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x * (1 - wet) + out * wet * 1.4


# ------------------------------------------------------------ musik ambient gelap
def dark_music():
    L = curve(TL['mus'])
    ph = lambda f, d=0.0: (f * (1 + d) * T) % 1.0
    saw = lambda f, d=0.0: (2 * ph(f, d) - 1)
    sine = lambda f, d=0.0, p=0.0: np.sin(2 * np.pi * ph(f, d) + p)
    out = np.zeros((N, 2))
    sub = sine(36.71) * .7 + sine(73.42) * .3 + sine(36.71, 0.012) * .5
    sub *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * T)
    out[:, 0] += sub * .55; out[:, 1] += sub * .55
    notes = [73.42, 110.0, 155.56, 174.61, 233.08]
    pads = [np.zeros(N), np.zeros(N)]
    for i, f in enumerate(notes):
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * (0.04 + 0.017 * i) * T + i)
        pads[0] += saw(f, -0.004) * lfo * (0.6 / (1 + i * .4))
        pads[1] += saw(f, 0.004) * lfo * (0.6 / (1 + i * .4))
    for c in range(2):
        out[:, c] += (lp(pads[c], 380) * (1 - L) + lp(pads[c], 2400) * L) * 0.5
    for f, a in [(1760, 1.0), (2489, 0.6), (3322, 0.4)]:
        sh = np.sin(2 * np.pi * f * T + 6 * np.sin(2 * np.pi * 0.05 * T)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * T + f))
        out[:, 0] += sh * a * 0.05 * L ** 2.5; out[:, 1] += sh[::-1] * a * 0.05 * L ** 2.5
    w = bp(noise(N), 80, 700) * (0.25 + 0.2 * np.sin(2 * np.pi * 0.07 * T))
    out += (w * L)[:, None] * 0.35
    gr = lp(saw(55.0) + saw(55.0, 0.01), 1100) * ramp(T, 92, 101.6)
    gr2 = lp(saw(55.0) + saw(82.4, 0.01) + noise(N) * .3, 2200) * ramp(T, 101.6, 101.9)
    out += ((gr * .28 + gr2 * .32))[:, None]
    out *= (0.25 + 0.75 * L)[:, None]
    return out / (np.max(np.abs(out)) + 1e-9)


# ------------------------------------------------------------ SFX
def hum(dur):
    n = int(dur * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * 50 * k * t + k) for k, a in [(1, .5), (2, .35), (3, .2), (4, .12), (6, .06)])
    x += 0.35 * bp(noise(n), 150, 1500) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t))
    x += 0.025 * np.sin(2 * np.pi * 3150 * t)
    fade = np.minimum(1, np.minimum(t / 2.0, (dur - t) / 0.1))
    return x * fade * 0.5


def static(dur):
    n = max(int(dur * SR), 64)
    x = bp(noise(n), 400, 9000)
    step = 660
    amp = np.repeat(rng.random(n // step + 2) ** 1.4 * 1.4 + 0.25, step)[:n]
    x = x * amp
    for _ in range(int(dur * 25)):
        k = int(rng.random() * max(1, n - 300)); m = min(int(rng.uniform(30, 300)), n - k)
        x[k:k + m] += rng.standard_normal(m) * rng.uniform(1, 3) * np.exp(-tt(m) * 400)
    f = min(int(.015 * SR), n // 2)
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    return x * 0.3


def knock():
    n = int(.7 * SR); t = tt(n)
    x = np.sin(2 * np.pi * (95 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 24) * .9
    x += lp(noise(n), 1600) * np.exp(-t * 55) * .7 + np.sin(2 * np.pi * 210 * t) * np.exp(-t * 33) * .3
    x += 0.35 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9)
    return x


def ping(f):
    n = int(2.2 * SR); t = tt(n)
    x = sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) * a for r, d, a in [(1, 2.4, 1), (1.5, 3.3, .5), (2.01, 5, .3), (1.0595, 2.0, .45)])
    x[:100] *= np.linspace(0, 1, 100)
    return lp(x, 4500) * 0.35


def hit(g=1.0):
    n = int(3.6 * SR); t = tt(n)
    x = np.sin(2 * np.pi * (40 + 95 * np.exp(-t * 16)) * t) * np.exp(-t * 1.5)
    x += lp(noise(n), 4500) * np.exp(-t * 11) * .8
    for f in (311, 466, 628, 933):
        x += 0.12 * np.sin(2 * np.pi * f * t) * np.exp(-t * 2.8)
    return x * 0.8 * g


def riser(dur):
    n = int(dur * SR); t = tt(n); q = (t / dur)
    f = 120 * (1800 / 120) ** q
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18 * q ** 2
    x += lp(noise(n), 3000) * q ** 2.2 * .5 + bp(noise(n), 500, 6000) * q ** 3 * .35
    return x


def thump(f0=62):
    n = int(.4 * SR); t = tt(n)
    return np.sin(2 * np.pi * (f0 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 13)


def creak(dur):
    n = int(dur * SR); t = tt(n)
    f = 170 + 120 * (t / dur) + 12 * np.sin(2 * np.pi * 7 * t)
    p = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * p) / k for k in range(1, 9))
    am = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 23 * t + 3 * np.sin(2 * np.pi * 3 * t)))
    x = bp(x * am + 0.3 * noise(n) * am, 250, 2800)
    return x * np.sin(np.pi * t / dur) ** 0.7 * 0.55


def click():
    n = int(.08 * SR); t = tt(n)
    return hp(noise(n), 2000) * np.exp(-t * 300) * .6 + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 400) * .3


def zap():
    n = int(.9 * SR); t = tt(n)
    x = static(.9)[:n] * 1.4 + np.sign(np.sin(2 * np.pi * 120 * t)) * 0.18 * np.exp(-t * 6)
    return x * np.exp(-t * 2.2)


sfx = np.zeros((N, 2)); beds = np.zeros((N, 2))
for a, b, amp in VIS['static']:
    put(sfx, static(b - a), a, amp * 0.8, 0)
for i, k in enumerate(VIS['knocks']):
    put(sfx, knock(), k, 1.0, -0.1 + 0.1 * i)
for i, m in enumerate(VIS['msgs']):
    put(sfx, ping(660 if i == 0 else 600 - 8 * i), m, 0.55 + 0.04 * i, -0.2 + 0.05 * i)
for c in VIS['clicks']:
    put(sfx, click(), c, 0.8, 0.2)
for e in TL['ev']:
    ty, t, g = e['type'], e['t'], e.get('g', 1.0)
    if ty == 'bed': put(beds, hum(e['t1'] - t), t, g, 0)
    elif ty == 'hit': put(sfx, hit(), t, g * .9, 0)
    elif ty == 'zap': put(sfx, zap(), t, g, 0)
    elif ty == 'riser': put(sfx, riser(e['dur']), t, g, 0)
    elif ty == 'creak': put(sfx, creak(e['dur']), t, g, 0.3)
    elif ty == 'heart':
        tc = t
        while tc < e['t1']:
            x = (tc - t) / (e['t1'] - t); bpm = lerp(e['b0'], e['b1'], x); per = 60 / bpm
            put(sfx, thump(62), tc, g * (0.5 + 0.5 * x), 0); put(sfx, thump(55), tc + 0.28 * per, g * 0.6 * (0.5 + 0.5 * x), 0)
            tc += per


# ------------------------------------------------------------ narasi
voice = np.zeros((N, 2))
wavs = sorted(glob.glob(os.path.join(HERE, 'vo', '*.wav')))
pref = [w for w in wavs if os.path.basename(w) == 'red_room.wav']
wavs = pref or wavs[:1]
if not wavs:
    print('PERINGATAN: vo/red_room.wav tidak ada -> video dirender TANPA narasi')
else:
    sr, x = wavfile.read(wavs[0])
    x = x.astype(np.float32) / (np.iinfo(x.dtype).max if x.dtype.kind == 'i' else 1.0)
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR:
        from math import gcd
        g = gcd(SR, sr); x = signal.resample_poly(x, SR // g, sr // g).astype(np.float32)
    x = hp(x - np.mean(x), 70)
    x = np.tanh(1.6 * x / (np.max(np.abs(x)) + 1e-9)) / np.tanh(1.6)
    x *= 0.17 / max(np.sqrt(np.mean(x ** 2)), 1e-4)
    put(voice, np.clip(x, -.95, .95), 0.0, 1.0, 0)
    print('narasi:', os.path.basename(wavs[0]), round(len(x) / SR, 2), 's')

env = np.zeros(N)
for l in TL['lines']:
    env[int(l['t'] * SR):int(l['max'] * SR)] = 1
env = np.clip(lp(env, 3, 1), 0, 1)
duck = 1 - 0.5 * env

gate = np.ones(N)
for a, b, g in TL.get('silences', []):
    ia, ib, f = int(a * SR), int(b * SR), int(.12 * SR)
    gate[ia:ib] = g
    gate[max(0, ia - f):ia] = np.linspace(1, g, ia - max(0, ia - f))
    gate[ib:ib + f] = np.linspace(g, 1, len(gate[ib:ib + f]))

music = reverb(dark_music(), .38, 2.6)
sfx = reverb(sfx, .22, 1.6)
mix = (voice * 1.0
       + music * 0.62 * (duck * gate)[:, None]
       + sfx * 0.6 * (0.5 + 0.5 * duck)[:, None]
       + beds * 0.35 * (0.6 + 0.4 * gate)[:, None])
fi = np.minimum(1, T / 0.6)
fo = 1 - ramp(T, 105.5, 105.62)
mix *= (fi * fo)[:, None]
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix)); mix = mix / mx * 0.9 if mx > 0.9 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', float(np.max(np.abs(mix))))
