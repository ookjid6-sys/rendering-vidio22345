#!/usr/bin/env python3
"""Pipeline audio 'Pria yang Tinggal di Cermin' (horror).
  python tools.py cues <dir>  -> cues.js (kosong, narasi tunggal)
  python tools.py mix  <dir>  -> out/mix.wav (sound design + narasi opsional di vo/)
Semua efek suara disintesis dengan numpy/scipy."""
import sys, os, json, glob, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
CMD = sys.argv[1] if len(sys.argv) > 1 else 'mix'
HERE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
VOICE_DIR = os.path.join(HERE, 'vo')
os.makedirs(VOICE_DIR, exist_ok=True)


def load_tl():
    js = ("const w={};new Function('window',require('fs').readFileSync(%r,'utf8'))(w);"
          "console.log(JSON.stringify(w.TL))" % os.path.join(HERE, 'timeline.js'))
    return json.loads(subprocess.check_output(['node', '-e', js]).decode())


TL = load_tl()
if CMD == 'cues':
    open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES={};\n')
    print('cues.js: kosong (narasi tunggal)')
    sys.exit(0)

DUR = TL['dur']
N = int(DUR * SR) + SR
rng = np.random.default_rng(777)


def tt(n): return np.arange(n) / SR
def noise(n): return rng.standard_normal(n)


def put(buf, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= len(buf): return
    sig = sig[:len(buf) - i]
    a = (pan + 1) * np.pi / 4
    buf[i:i + len(sig), 0] += sig * gain * np.cos(a)
    buf[i:i + len(sig), 1] += sig * gain * np.sin(a)


def _sos(kind, x, fc):
    return signal.sosfilt(signal.butter(2, fc, btype=kind, fs=SR, output='sos'), x)
def lp(x, fc): return _sos('low', x, min(fc, SR / 2 - 100))
def hp(x, fc): return _sos('high', x, fc)
def bp(x, lo, hi):
    hi = min(hi, SR / 2 - 100)
    return signal.sosfilt(signal.butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x)


# ------------------------------------------------------------ synth
def drone(dur):
    n = int(dur * SR); t = tt(n)
    x = np.zeros(n)
    for f, a in [(41.2, 1.0), (55.0, .8), (55.8, .7), (82.4, .35), (110.5, .2)]:
        x += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.7 + 0.3 * np.sin(2 * np.pi * rng.uniform(.04, .12) * t))
    x += 0.5 * lp(noise(n), 160) * (0.6 + 0.4 * np.sin(2 * np.pi * .07 * t))
    x += 0.012 * np.sin(2 * np.pi * 440 * t + 3 * np.sin(2 * np.pi * .3 * t)) * (t / dur)
    sw = 0.6 + 0.4 * t / dur
    fade = np.minimum(1, np.minimum(t / 2.0, (dur - t) / 2.0))
    return x * sw * fade * 0.35


def whisper(dur):
    n = int(dur * SR); x = np.zeros(n)
    syl = max(2, int(dur / 0.2))
    for i in range(syl):
        a = int(i * n / syl); b = int((i + 1) * n / syl); m = b - a
        w = np.hanning(m) ** 1.5 * rng.uniform(.5, 1)
        f1 = rng.uniform(400, 900); f2 = rng.uniform(1400, 2600)
        seg = bp(noise(m), f1, f1 * 1.6) + .8 * bp(noise(m), f2, f2 * 1.5) + .35 * bp(noise(m), 3500, 7000)
        x[a:b] += seg * w
    x = hp(x, 300) * np.hanning(n) ** .5
    return x / (np.max(np.abs(x)) + 1e-9) * .6


def knock():
    n = int(1.6 * SR); t = tt(n)
    x = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 22) + .6 * lp(noise(n), 1800) * np.exp(-t * 70)
    x += .5 * hp(noise(n), 2500) * np.exp(-t * 200)
    for f, d in [(1850, 6), (2740, 7), (4020, 9)]:
        x += .12 * np.sin(2 * np.pi * f * t) * np.exp(-t * d)
    return x * .8


def thump(freq, decay, dur=.5):
    n = int(dur * SR); t = tt(n)
    return np.sin(2 * np.pi * freq * t) * np.exp(-t * decay) + .3 * lp(noise(n), 300) * np.exp(-t * decay * 1.4)


def boom(dur=2.5):
    n = int(dur * SR); t = tt(n)
    f = 40 + 40 * np.exp(-t * 7)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + .5 * lp(noise(n), 400) * np.exp(-t * 6)
    return x * .8


def steps(n, dt):
    out = np.zeros(int((n * dt + .4) * SR))
    for i in range(n):
        m = int(.16 * SR); tm = tt(m)
        s = lp(noise(m), 1200) * np.exp(-tm * 45) + .7 * np.sin(2 * np.pi * 85 * tm) * np.exp(-tm * 40)
        j = max(0, int((i * dt + rng.uniform(-.015, .015)) * SR))
        seg = out[j:j + m]; seg += s[:len(seg)] * (.8 + .4 * rng.random())
    return out


def glitch(dur):
    n = int(dur * SR); t = tt(n)
    gate = np.repeat(rng.integers(0, 2, int(dur * 60) + 2), SR // 60 + 1)[:n]
    x = hp(noise(n), 1500) * gate * .4
    x += np.sign(np.sin(2 * np.pi * (800 + 1200 * t / dur) * t)) * gate * .12
    return x * np.minimum(1, (dur - t) / .05)


def heart(n, bpm):
    out = np.zeros(int((n * 60 / bpm + 2) * SR)); tm = 0.0
    for i in range(n):
        per = 60 / (bpm * (1 + .5 * i / max(1, n - 1)))
        a = thump(55, 18, .35); b = thump(48, 22, .3) * .6
        for sig, o in [(a, 0), (b, .26)]:
            k = int((tm + o) * SR); out[k:k + len(sig)] += sig[:len(out) - k]
        tm += per
    return out


def door():
    n = int(1.2 * SR); t = tt(n)
    return boom(1.2)[:n] * .8 + hp(noise(n), 1200) * np.exp(-t * 40) * .5


def birds(dur):
    n = int(dur * SR); x = np.zeros(n)
    for _ in range(int(dur * 4)):
        st = int(rng.uniform(0, dur - .2) * SR); m = int(.09 * SR); tm = tt(m)
        f = rng.uniform(3000, 4500) * (1 + .25 * tm / .09 * rng.choice([-1, 1]))
        x[st:st + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(m) * .25
    return x


def cloth():
    n = int(1.4 * SR); t = tt(n)
    return bp(noise(n), 800, 4000) * np.sin(np.pi * t / 1.4) ** 2 * .35


def ring(dur):
    n = int(dur * SR); t = tt(n)
    return (np.sin(2 * np.pi * 3150 * t) + np.sin(2 * np.pi * 3162 * t)) * np.sin(np.pi * t / dur) ** 2 * .25


def pound(n, dt):
    out = np.zeros(int((n * dt + .6) * SR))
    for i in range(n):
        s = lp(thump(rng.uniform(55, 80), 16, .4), 500) * rng.uniform(.6, 1)
        k = int(i * dt * SR); out[k:k + len(s)] += s[:len(out) - k]
    return out


drn = np.zeros((N, 2)); sfx = np.zeros((N, 2))
for e in TL['ev']:
    ty = e['type']; t = e['t']; g = e.get('g', 1.0); pan = e.get('pan', 0)
    if ty == 'drone': put(drn, drone(e['t1'] - t), t, g, 0)
    elif ty == 'whisper': put(sfx, whisper(e['dur']), t, g, pan)
    elif ty == 'knock': put(sfx, knock(), t, g, 0)
    elif ty == 'boom': put(sfx, boom(), t, g, 0)
    elif ty == 'steps': put(sfx, steps(e['n'], e['dt']), t, g * .7, .1)
    elif ty == 'glitch': put(sfx, glitch(e['dur']), t, g, 0)
    elif ty == 'heart': put(sfx, heart(e['n'], e['bpm']), t, g, 0)
    elif ty == 'door': put(sfx, door(), t, g, .2)
    elif ty == 'birds': put(sfx, birds(e['dur']), t, g, .3)
    elif ty == 'cloth': put(sfx, cloth(), t, g, 0)
    elif ty == 'ring': put(sfx, ring(e['dur']), t, g, 0)
    elif ty == 'pound': put(sfx, pound(e['n'], e['dt']), t, g, -.1)

gate = np.ones(N)
for a, b in TL.get('silences', []):
    ia, ib = int(a * SR), int(b * SR); f = int(.3 * SR)
    gate[ia:ib] = 0.0
    gate[max(0, ia - f):ia] = np.linspace(1, 0, ia - max(0, ia - f))
    gate[ib:ib + f] = np.linspace(0, 1, len(gate[ib:ib + f]))
drn *= gate[:, None]


def reverb(x, wet=.25, rt=1.8):
    n = int(rt * SR); t = tt(n); out = np.zeros_like(x)
    for c in range(2):
        ir = lp(noise(n) * np.exp(-t * 4.0 / rt * 1.6), 5000)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x * (1 - wet) + out * wet * 1.4


sfx = reverb(sfx, .3, 1.8); drn = reverb(drn, .1, 1.2)

# narasi (opsional): vo/narasi.wav atau wav pertama di vo/
voice = np.zeros((N, 2)); duck = np.ones(N)
vc = TL.get('voice', {})
cands = [os.path.join(VOICE_DIR, vc.get('file', 'narasi.wav'))] + sorted(glob.glob(os.path.join(VOICE_DIR, '*.wav')))
vp = next((p for p in cands if os.path.isfile(p)), None)
if vp:
    try:
        sr, x = wavfile.read(vp)
        x = x.astype(np.float32) / (np.iinfo(x.dtype).max if x.dtype.kind == 'i' else 1)
    except ValueError:
        import wave
        wf = wave.open(vp); sr = wf.getframerate(); ch = wf.getnchannels()
        x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if ch > 1: x = x.reshape(-1, ch)
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR:
        from math import gcd
        g_ = gcd(SR, sr); x = signal.resample_poly(x, SR // g_, sr // g_).astype(np.float32)
    x = x / (np.max(np.abs(x)) + 1e-9) * .9
    put(voice, x, vc.get('t', 0), 1.0, 0)
    env = np.zeros(N); i = int(vc.get('t', 0) * SR); env[i:i + len(x)] = np.abs(x)[:N - i]
    w = int(.2 * SR); env = np.convolve(env, np.ones(w) / w, mode='same')
    duck = np.clip(1 - .55 * np.clip(env / .08, 0, 1), .45, 1)
    duck = np.convolve(duck, np.ones(int(.3 * SR)) / int(.3 * SR), mode='same')
    print('voice:', os.path.basename(vp))
else:
    print('INFO: tidak ada narasi di vo/, hanya sound design')

mix = voice * 1.0 + drn * .7 * duck[:, None] + sfx * .85 * (.6 + .4 * duck)[:, None]
fo = np.ones(N); a = int((DUR - 1.5) * SR); b = int(DUR * SR)
fo[a:b] = np.linspace(1, 0, b - a); fo[b:] = 0
fi = np.minimum(1, np.arange(N) / (.5 * SR))
mix *= (fo * fi)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix)); mix = mix / mx * .9 if mx > .9 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', float(np.max(np.abs(mix))))
