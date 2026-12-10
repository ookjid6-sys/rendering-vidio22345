#!/usr/bin/env python3
"""THE DEAD INTERNET THEORY - audio pipeline.
  python tools.py cues <dir> -> cues.js  (envelope suara 30 fps untuk lip-sync/gestur dari WAV narasi)
  python tools.py mix  <dir> -> out/mix.wav (narasi + dark ambient + SFX)
Narasi: WAV pertama di vo/ (nama bebas). Dipasang di detik 0.
Semua musik & SFX disintesis dengan numpy."""
import sys, os, json, glob, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
CMD = sys.argv[1] if len(sys.argv) > 1 else 'mix'
HERE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))

js = ("const w={};new Function('window',require('fs').readFileSync(%r,'utf8'))(w);"
      "console.log(JSON.stringify(w.TL))" % os.path.join(HERE, 'timeline.js'))
TL = json.loads(subprocess.check_output(['node', '-e', js]).decode())
DUR = TL['dur']


def find_wav():
    w = sorted(glob.glob(os.path.join(HERE, 'vo', '*.wav')))
    return w[0] if w else None


def read_voice():
    p = find_wav()
    if not p: return None
    sr, x = wavfile.read(p)
    x = x.astype(np.float32) / (np.iinfo(x.dtype).max if x.dtype.kind == 'i' else 1.0)
    if x.ndim > 1: x = x.mean(axis=1)
    return sr, x, os.path.basename(p)


if CMD == 'cues':
    v = read_voice()
    env = []
    if v:
        sr, x, name = v
        step = sr / 30.0
        n = int(DUR * 30) + 2
        for i in range(n):
            seg = x[int(i * step):int((i + 1) * step)]
            env.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
        env = np.array(env)
        env = np.convolve(env, [.25, .5, .25], mode='same')
        env = np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1)
        env = [round(float(e), 2) for e in env]
        print('cues dari', name, len(env), 'frame')
    open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES=' + json.dumps({'env': env or None}) + ';\n')
    sys.exit(0)

N = int(DUR * SR) + SR
T = np.arange(N) / SR
rng = np.random.default_rng(1984)


def tt(n): return np.arange(n) / SR
def noise(n): return rng.standard_normal(n)
def lerp(a, b, x): return a + (b - a) * x
def ramp(x, a, b): return np.clip((x - a) / (b - a), 0, 1)
def bp(x, lo, hi, order=2):
    hi = min(hi, SR / 2 - 100)
    return signal.sosfilt(signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, fc, order=2): return signal.sosfilt(signal.butter(order, fc, btype='low', fs=SR, output='sos'), x)
def hp(x, fc, order=2): return signal.sosfilt(signal.butter(order, fc, btype='high', fs=SR, output='sos'), x)


def put(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    sig = sig[:len(buf) - i]
    a = (pan + 1) * np.pi / 4
    buf[i:i + len(sig), 0] += sig * gain * np.cos(a)
    buf[i:i + len(sig), 1] += sig * gain * np.sin(a)


def curve(keys): return np.interp(T, [k[0] for k in keys], [k[1] for k in keys])


def reverb(x, wet=0.25, rt=1.8):
    n = int(rt * SR); t = tt(n); out = np.zeros_like(x)
    for c in range(2):
        ir = lp(noise(n) * np.exp(-t * 5.2 / rt), 5000)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x * (1 - wet) + out * wet * 1.4


# ---------------------------------------------------------- musik: dark ambient / mysterious documentary
def pluck(f, dur=3.2):
    n = int(dur * SR); t = tt(n)
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t)) * np.exp(-t * 1.7)
    x[:80] *= np.linspace(0, 1, 80)
    return lp(x, 2600) * 0.5


def thump(f0=48, dur=0.7):
    n = int(dur * SR); t = tt(n)
    return np.sin(2 * np.pi * (f0 + 50 * np.exp(-t * 28)) * t) * np.exp(-t * 6)


def ambient():
    L = curve(TL['mus'])
    ph = lambda f, d=0.0: (f * (1 + d) * T) % 1.0
    saw = lambda f, d=0.0: 2 * ph(f, d) - 1
    sine = lambda f, d=0.0: np.sin(2 * np.pi * ph(f, d))
    out = np.zeros((N, 2))
    sub = (sine(36.71) * .7 + sine(36.71, 0.01) * .5 + sine(73.42) * .25) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.06 * T))
    out[:, 0] += sub * .5; out[:, 1] += sub * .5
    notes = [73.42, 110.0, 146.83, 155.56, 220.0]
    pads = [np.zeros(N), np.zeros(N)]
    for i, f in enumerate(notes):
        lfo = 0.55 + 0.45 * np.sin(2 * np.pi * (0.03 + 0.013 * i) * T + i * 1.7)
        pads[0] += saw(f, -0.0035) * lfo * (0.55 / (1 + i * .35))
        pads[1] += saw(f, 0.0035) * lfo * (0.55 / (1 + i * .35))
    for c in range(2):
        out[:, c] += (lp(pads[c], 420) * (1 - L) + lp(pads[c], 1900) * L) * 0.5
    w = bp(noise(N), 70, 520) * (0.3 + 0.2 * np.sin(2 * np.pi * 0.05 * T))
    out += (w * (0.3 + L))[:, None] * 0.18
    mel = np.zeros((N, 2))
    scale = [293.66, 311.13, 349.23, 392.0, 440.0, 466.16, 523.25]
    t = 2.0; k = 0
    while t < DUR - 2:
        lev = float(np.interp(t, [m[0] for m in TL['mus']], [m[1] for m in TL['mus']]))
        f = scale[[0, 2, 4, 1, 3, 0, 5, 2, 6, 4][k % 10]] * (0.5 if k % 7 == 3 else 1)
        put(mel, pluck(f), t, 0.12 + 0.2 * lev, -0.4 + 0.8 * ((k * 37) % 10) / 10)
        t += 2.2 + 1.6 * ((k * 53) % 7) / 7 - 1.0 * lev; k += 1
    out += mel * 0.8
    pul = np.zeros((N, 2)); t = 38.0
    while t < 112.4:
        lev = float(np.interp(t, [m[0] for m in TL['mus']], [m[1] for m in TL['mus']]))
        put(pul, thump(), t, 0.25 * lev, 0); t += 1.1 if t < 100 else 0.8
    out += pul * 0.7
    out *= (0.3 + 0.7 * L)[:, None]
    return out / (np.max(np.abs(out)) + 1e-9)


# ---------------------------------------------------------- SFX
def static(dur):
    n = max(int(dur * SR), 64)
    x = bp(noise(n), 500, 9000) * np.repeat(rng.random(n // 440 + 2) ** 1.4 * 1.4 + .25, 440)[:n]
    f = min(int(.01 * SR), n // 2); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    return x * 0.3


def glitch(dur=0.3):
    n = int(dur * SR); t = tt(n)
    x = np.zeros(n); pos = 0
    while pos < n:
        m = int(rng.uniform(.01, .05) * SR)
        seg = noise(m) * 0.5 + np.sign(np.sin(2 * np.pi * rng.uniform(200, 2400) * tt(m))) * 0.4
        q = 2 ** int(rng.integers(3, 7)); seg = np.round(seg * q) / q
        x[pos:pos + m] += seg[:n - pos] * (rng.random() > .3)
        pos += m
    return hp(x, 300) * np.minimum(1, (n - np.arange(n)) / (.03 * SR)) * 0.5


def whoosh(dur=.9):
    n = int(dur * SR); t = tt(n)
    return bp(noise(n), 250, 3800) * np.sin(np.pi * t / dur) ** 2 * 0.45


def hit(g=1.0):
    n = int(3.2 * SR); t = tt(n)
    x = np.sin(2 * np.pi * (42 + 90 * np.exp(-t * 16)) * t) * np.exp(-t * 1.6)
    x += lp(noise(n), 4000) * np.exp(-t * 11) * .7
    for f in (311, 466, 628): x += 0.1 * np.sin(2 * np.pi * f * t) * np.exp(-t * 3)
    return x * 0.8 * g


def riser(dur):
    n = int(dur * SR); t = tt(n); q = t / dur
    f = 110 * (1900 / 110) ** q
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15 * q ** 2 + lp(noise(n), 3500) * q ** 2.2 * .5
    return x


def tick(f=1800):
    n = int(.05 * SR); t = tt(n)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + hp(noise(n), 3000) * np.exp(-t * 200) * .4) * 0.5


def beep(f):
    n = int(.22 * SR); t = tt(n)
    return (np.sin(2 * np.pi * f * t) + .3 * np.sign(np.sin(2 * np.pi * f * t))) * np.exp(-t * 14) * 0.25


def ping(f=720):
    n = int(2.0 * SR); t = tt(n)
    x = sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) * a for r, d, a in [(1, 2.4, 1), (1.5, 3.3, .5), (2.01, 5, .3), (1.0595, 2.0, .4)])
    x[:100] *= np.linspace(0, 1, 100)
    return lp(x, 4500) * 0.3


def servo(dur):
    n = int(dur * SR); t = tt(n); q = t / dur
    f = 90 + 520 * q ** 1.5
    p = 2 * np.pi * np.cumsum(f) / SR
    x = lp(sum(np.sin(k * p) / k for k in range(1, 7)), 2200) * np.sin(np.pi * q) ** .8
    return (x + 0.15 * bp(noise(n), 800, 4000) * np.sin(np.pi * q)) * 0.4


def wind(dur):
    n = int(dur * SR); t = tt(n)
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 1.5))
    sl = lambda f, p=0: 0.55 + 0.45 * np.sin(2 * np.pi * f * t + p)
    return (bp(noise(n), 120, 700) * sl(.11) + .5 * bp(noise(n), 500, 1400) * sl(.07, 2)) * 0.4 * fade


def zap():
    n = int(.8 * SR); t = tt(n)
    return (static(.8)[:n] * 1.3 + np.sign(np.sin(2 * np.pi * 100 * t)) * 0.2 * np.exp(-t * 7)) * np.exp(-t * 2.5)


sfx = np.zeros((N, 2)); beds = np.zeros((N, 2))
for g in TL['glitch']:
    put(sfx, glitch(min(g[1] - g[0], 1.2)), g[0], 0.5 * g[2], 0)
for s in TL['shots'][1:]:
    put(sfx, whoosh(), s[0] - 0.3, 0.6, 0); put(sfx, glitch(.18), s[0], 0.45, 0)
for e in TL['ev']:
    ty, t, g = e['type'], e['t'], e.get('g', 1.0)
    if ty == 'bed' and e['kind'] == 'wind': put(beds, wind(e['t1'] - t), t, g, 0)
    elif ty == 'zap': put(sfx, zap(), t, g, 0)
    elif ty == 'hit': put(sfx, hit(), t, g * .9, 0)
    elif ty == 'riser': put(sfx, riser(e['dur']), t, g, 0)
    elif ty == 'servo': put(sfx, servo(e['dur']), t, g, 0)
    elif ty == 'ping': put(sfx, ping(720 + 40 * rng.random()), t, g, rng.uniform(-.3, .3))
    elif ty == 'beeps':
        for i in range(e['n']):
            x = i / max(1, e['n'] - 1)
            put(sfx, beep(lerp(e['f0'], e['f1'], x)), lerp(t, e['t1'], x), g, rng.uniform(-.6, .6))
    elif ty == 'ticks':
        tc = t
        while tc < e['t1']:
            x = (tc - t) / (e['t1'] - t); r = lerp(e['r0'], e['r1'], x)
            put(sfx, tick(1400 + 1400 * x + 300 * rng.random()), tc, g * (0.5 + 0.5 * x), rng.uniform(-.4, .4)); tc += 1.0 / r


# ---------------------------------------------------------- narasi
voice = np.zeros((N, 2))
v = read_voice()
if not v:
    print('PERINGATAN: vo/*.wav tidak ada -> video dirender TANPA narasi')
else:
    sr, x, name = v
    if sr != SR:
        from math import gcd
        g = gcd(SR, sr); x = signal.resample_poly(x, SR // g, sr // g).astype(np.float32)
    x = hp(x - np.mean(x), 70)
    x = np.tanh(1.6 * x / (np.max(np.abs(x)) + 1e-9)) / np.tanh(1.6)
    x *= 0.17 / max(np.sqrt(np.mean(x ** 2)), 1e-4)
    put(voice, np.clip(x, -.95, .95), 0.0, 1.0, 0)
    print('narasi:', name, round(len(x) / SR, 2), 's')

env = np.zeros(N)
for a, b in TL['speech']: env[int(a * SR):int(b * SR)] = 1
duck = 1 - 0.5 * np.clip(lp(env, 3, 1), 0, 1)

music = reverb(ambient(), .4, 2.8)
sfx = reverb(sfx, .2, 1.4)
mix = voice * 1.0 + music * 0.6 * duck[:, None] + sfx * 0.6 * (0.55 + 0.45 * duck)[:, None] + beds * 0.4 * duck[:, None]
mix *= (np.minimum(1, T / 0.5) * (1 - ramp(T, 117.75, 117.9)))[:, None]
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix)); mix = mix / mx * 0.9 if mx > 0.9 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', float(np.max(np.abs(mix))))
