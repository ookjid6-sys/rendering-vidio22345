#!/usr/bin/env python3
"""Pipeline audio SCP-4471 (horor).
  python tools.py tts   <dir>   -> VO Indonesia (edge-tts, fallback espeak-ng)
  python tools.py cues  <dir>   -> cues.js (durasi suara asli)
  python tools.py mix   <dir>   -> out/mix.wav (suara + musik + sfx, sinkron timeline)
Semua musik & sfx disintesis dengan numpy (tanpa sample pihak ketiga)."""
import sys, os, json, glob, subprocess, tempfile
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
CMD = sys.argv[1] if len(sys.argv) > 1 else 'mix'
HERE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
VOICE_DIR = os.path.join(HERE, 'out', 'voice')
os.makedirs(VOICE_DIR, exist_ok=True)


def load_tl():
    js = ("const w={};new Function('window',require('fs').readFileSync(%r,'utf8'))(w);"
          "console.log(JSON.stringify(w.TL))" % os.path.join(HERE, 'timeline.js'))
    return json.loads(subprocess.check_output(['node', '-e', js]).decode())


TL = load_tl()
DUR = TL['dur']
N = int(DUR * SR) + SR
rng = np.random.default_rng(1234)


# ------------------------------------------------------------------ voice
def find_wav(i):
    c = sorted(glob.glob(os.path.join(VOICE_DIR, '**', '*%s*.wav' % i), recursive=True))
    return c[0] if c else None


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


if CMD == 'tts':
    import asyncio, shutil

    def to_wav(src, dst):
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ar', '24000', '-ac', '1', dst])

    def ensure_edge():
        try:
            import edge_tts
            return edge_tts
        except ImportError:
            for cmd in ([sys.executable, '-m', 'pip', 'install', '-q', 'edge-tts'],
                        ['uv', 'pip', 'install', '--python', sys.executable, 'edge-tts'],
                        ['pip', 'install', '-q', 'edge-tts']):
                try:
                    subprocess.check_call(cmd); break
                except Exception as e:
                    print('install gagal:', cmd[0], e)
            import edge_tts
            return edge_tts

    def run_edge():
        edge_tts = ensure_edge()

        async def one(l):
            mp3 = os.path.join(VOICE_DIR, l['id'] + '.mp3')
            for k in range(4):
                try:
                    cm = edge_tts.Communicate(l.get('say', l['text']), l['voice'], rate=l.get('rate', '+0%'),
                                              pitch=l.get('pitch', '+0Hz'), volume=l.get('volume', '+0%'))
                    await cm.save(mp3)
                    to_wav(mp3, os.path.join(VOICE_DIR, l['id'] + '.wav'))
                    print('edge-tts ok', l['id'])
                    return
                except Exception as e:
                    print('retry', l['id'], repr(e)); await asyncio.sleep(2)
            raise RuntimeError('edge-tts gagal: ' + l['id'])

        async def main():
            for l in TL['lines']:
                await one(l)
        asyncio.run(main())

    def run_espeak():
        if not shutil.which('espeak-ng'):
            raise RuntimeError('espeak-ng tidak ada')
        for l in TL['lines']:
            low = l.get('fx') == 'ghost'
            subprocess.check_call(['espeak-ng', '-v', 'id', '-s', '120' if low else '150', '-p', '8' if low else '45',
                                   '-w', os.path.join(VOICE_DIR, l['id'] + '.wav'), l.get('say', l['text'])])
            print('espeak ok', l['id'])

    try:
        run_edge()
    except Exception as e:
        print('edge-tts tidak bisa dipakai, fallback espeak-ng:', repr(e))
        run_espeak()
    sys.exit(0)

if CMD == 'cues':
    cues = {}
    for l in TL['lines']:
        p = find_wav(l['id'])
        if not p:
            print('WAV tidak ketemu untuk', l['id']); sys.exit(2)
        sr, x = read_wav(p)
        cues[l['id']] = round(len(trim(x, sr)) / sr, 3)
    open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES=' + json.dumps(cues) + ';\n')
    print('cues.js:', cues)
    sys.exit(0)


# ------------------------------------------------------------------ synthesis helpers
def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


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
    n = int((dur + 0.7) * SR); t = tt(n)
    x = np.zeros(n)
    for k, a in enumerate([1, .5, .33, .2, .12, .07], 1):
        x += a * (np.sin(2 * np.pi * f * k * t) + np.sin(2 * np.pi * f * 1.004 * k * t + 1))
    return x * adsr(n, 0.3, 0.7) * 0.5


def fiddle(f, dur):
    n = int((dur + 0.25) * SR); t = tt(n)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t / 0.35)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.zeros(n)
    for k in range(1, 11):
        x += np.sin(k * ph) / k
    x += 0.04 * lp(noise(n), 3000)
    return lp(x, 3200) * adsr(n, 0.09, 0.22)


def harp(f, dur=2.5):
    n = int(dur * SR); t = tt(n)
    x = np.zeros(n)
    for k in range(1, 7):
        x += np.sin(2 * np.pi * f * k * t) / (k ** 1.3) * np.exp(-t * (2.5 + 1.2 * k))
    x[:200] *= np.linspace(0, 1, 200)
    return x * 0.8


def bellsyn(f, dur=4.0, g=1.0):
    n = int(dur * SR); t = tt(n)
    x = np.zeros(n)
    for r, a, d in [(1, 1, 1.0), (2.0, .55, .7), (2.76, .5, .55), (5.4, .22, .35), (8.93, .12, .25)]:
        x += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (1.1 / d))
    x[:100] *= np.linspace(0, 1, 100)
    return x * 0.5 * g


def drone(f, dur):
    n = int(dur * SR); t = tt(n)
    x = np.zeros(n)
    for k in range(1, 7):
        x += np.sin(2 * np.pi * f * k * t + k) / (k ** 1.1) * (0.75 + 0.25 * np.sin(2 * np.pi * (0.07 + .02 * k) * t))
    x += 0.5 * np.sin(2 * np.pi * f * 1.5 * t)
    return lp(x, 900) * adsr(n, 1.5, 1.8) * 0.5


def brass(f, dur):
    n = int((dur + .5) * SR); t = tt(n)
    vib = 1 + 0.003 * np.sin(2 * np.pi * 4.8 * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = sum(np.sin(k * ph) / k ** .9 for k in range(1, 12))
    return lp(x, 1400 + 800 * 1.0) * adsr(n, 0.35, 0.5) * 0.5


# ------------------------------------------------------------------ horror music
music = np.zeros((N, 2)); drn = np.zeros((N, 2))


def sec_dread(s):
    t0, t1 = s['t0'], s['t1']
    put(drn, drone(mtof(39), t1 - t0 + 2), t0, 0.55)
    put(drn, drone(mtof(38), t1 - t0 + 2), t0 + 0.5, 0.35)       # minor second: Eb2 + D2
    put(drn, drone(mtof(51), t1 - t0 + 2), t0 + 1.0, 0.18)
    pings = [86, 85, 81, 84, 86, 79]
    for i, p in enumerate(pings):
        put(music, harp(mtof(p), 3.2), t0 + 2.4 + i * 1.55, 0.2, -0.5 + 0.2 * i)
    put(music, bellsyn(mtof(75), 5, 0.6), t0 + 6.8, 0.15, 0.3)


def sec_tension(s):
    t0, t1 = s['t0'], s['t1']
    put(drn, drone(mtof(39), t1 - t0 + 2), t0, 0.5)
    put(drn, drone(mtof(38), t1 - t0 + 2), t0 + 0.3, 0.38)
    put(drn, drone(mtof(45), 14), t0 + 8, 0.25)
    put(drn, drone(mtof(44), 14), t0 + 14, 0.28)
    # kluster organ yang mendekat
    for tc, notes, g in [(t0 + 7.5, (63, 64, 69), .14), (t0 + 16.5, (63, 64, 66, 70), .17), (t0 + 24.0, (62, 63, 65, 68, 70), .2)]:
        for n in notes:
            put(music, organ(mtof(n), 5.5), tc, g, rng.uniform(-.4, .4))
    # pluck rendah jarang
    seq = [51, 50, 51, 54, 50, 51, 49, 50]
    for i, p in enumerate(seq):
        put(music, harp(mtof(p), 3.0), t0 + 1.8 + i * 3.4, 0.3, -0.2)
    # harmonik tinggi bergetar
    put(music, fiddle(mtof(91), 6.0), t0 + 11.0, 0.05, 0.5)
    put(music, fiddle(mtof(92), 6.0), t0 + 19.0, 0.07, -0.5)
    put(music, fiddle(mtof(93), 4.5), t0 + 24.0, 0.09, 0.2)


def sec_stab(s):
    t0 = s['t0']
    for n in (48, 60, 61, 62, 63, 66, 67):
        put(music, organ(mtof(n), 1.9), t0, 0.3, rng.uniform(-.5, .5))
    put(music, brass(mtof(40), 1.8), t0, 0.45)
    put(music, bellsyn(mtof(96), 4, 1), t0, 0.35)


def sec_box(s):
    t0, t1 = s['t0'], s['t1']
    put(drn, drone(mtof(39), t1 - t0 + 1.5), t0, 0.35)
    mel = [(79, 0.7), (77, 0.7), (74, 0.7), (77, 0.7), (79, 0.7), (82, 1.1), (81, 0.7), (79, 0.7), (77, 0.7), (76, 1.4),
           (79, 0.7), (77, 0.7), (74, 0.7), (77, 0.7), (79, 0.7), (82, 1.1), (80, 0.7), (79, 1.6)]
    t = t0 + 0.4
    for i, (p, l) in enumerate(mel):
        det = 1 + (0.012 if i % 3 == 0 else -0.006)
        put(music, bellsyn(mtof(p) * det, 2.4, 1), t, 0.2, -0.2 + 0.4 * (i % 2))
        t += l
        if t > t1 - 2.2:
            break
    # akhir: akor minor menggantung + dentum
    for n in (50, 53, 57, 62):
        put(music, organ(mtof(n), 3.0), t1 - 4.6, 0.12)


KINDS = {'dread': sec_dread, 'tension': sec_tension, 'stab': sec_stab, 'box': sec_box}
for sec in TL['music']:
    KINDS[sec['kind']](sec)

gate = np.ones(N)
for a, b in TL.get('silences', []):
    ia, ib = int(a * SR), int(b * SR); f = int(.15 * SR)
    gate[ia:ib] = 0.0
    gate[max(0, ia - f):ia] = np.linspace(1, 0, ia - max(0, ia - f))
    gate[ib:ib + f] = np.linspace(0, 1, len(gate[ib:ib + f]))
music *= gate[:, None]
drn *= (0.2 + 0.8 * gate)[:, None]


# ------------------------------------------------------------------ sound effects
sfx = np.zeros((N, 2)); beds = np.zeros((N, 2))


def steps(n, dt, surface):
    out = np.zeros(int((n * dt + 0.5) * SR))
    for i in range(n):
        m = int(.18 * SR); tm = tt(m)
        if surface == 'snow':      # cipratan air
            s = hp(noise(m), 1800) * np.exp(-tm * 26) + .5 * lp(noise(m), 500) * np.exp(-tm * 38)
        else:                      # sepatu basah di lantai ubin
            s = lp(noise(m), 1400) * np.exp(-tm * 42) + .6 * np.sin(2 * np.pi * 85 * tm) * np.exp(-tm * 38) + .25 * hp(noise(m), 2500) * np.exp(-tm * 60)
        j = max(0, int((i * dt + rng.uniform(-.015, .015)) * SR))
        seg = out[j:j + m]
        seg += s[:len(seg)] * (0.8 + .4 * rng.random())
    return out


def make_bed(kind, dur):
    n = int(dur * SR); t = tt(n)
    fade = np.minimum(1, np.minimum(t / 1.2, (dur - t) / 1.2))
    if kind == 'rain':
        x = bp(noise(n), 1800, 9000) * .5 + lp(noise(n), 500) * .25
        return x * (0.7 + 0.3 * np.sin(2 * np.pi * .13 * t)) * fade
    if kind == 'rainin':
        x = lp(noise(n), 700) * .6 + bp(noise(n), 900, 2500) * .08
        return x * (0.8 + 0.2 * np.sin(2 * np.pi * .09 * t)) * fade
    if kind == 'buzz':
        x = np.zeros(n)
        for k, a in [(1, 1), (2, .7), (3, .5), (5, .25)]:
            x += a * np.sin(2 * np.pi * 100 * k * t + k)
        x = x * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t)) * .1 + .03 * bp(noise(n), 3000, 7000)
        return x * fade
    return np.zeros(n)


def thunder():
    n = int(5.0 * SR); t = tt(n)
    x = lp(noise(n), 140) * np.minimum(1, t * 3) * np.exp(-t * 0.8) * 2.2
    x += hp(noise(n), 1200) * np.exp(-t * 25) * .5
    return x


def creak(dur):
    n = int(dur * SR); t = tt(n)
    f = 210 + 90 * np.sin(2 * np.pi * .35 * t) + 40 * np.sin(2 * np.pi * 3.1 * t) * np.sin(np.pi * t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 9))
    x = bp(x, 300, 2600) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 5.5 * t)))
    return x * np.sin(np.pi * t / dur) ** 0.6 * .5


def screech():
    n = int(1.6 * SR); t = tt(n)
    f1 = 1400 + 900 * (t / 1.6); f2 = 1480 + 1000 * (t / 1.6)
    x = np.sin(2 * np.pi * np.cumsum(f1) / SR) + np.sin(2 * np.pi * np.cumsum(f2) / SR) * .8
    x += hp(noise(n), 3000) * .6
    return x * np.exp(-t * 1.6) * .55


def scream():
    n = int(1.5 * SR); t = tt(n)
    f0 = 520 + 380 * np.sin(np.pi * t / 1.5) + 18 * np.sin(2 * np.pi * 8 * t)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    x = sum(np.sin(k * ph) / k ** .7 for k in range(1, 18))
    y = bp(x, 700, 1100) + .8 * bp(x, 1700, 2300) + .5 * bp(x, 2900, 3600) + .3 * bp(noise(n), 2000, 5000)
    return y * np.minimum(1, t * 20) * np.exp(-t * 1.1) * .5


def synth_event(e):
    ty = e['type']; g = e.get('g', 1.0); t = e['t']
    if ty == 'bed':
        put(beds, make_bed(e['kind'], e['t1'] - t), t, g * 0.5, 0); return
    if ty == 'steps': put(sfx, steps(e['n'], e['dt'], e['surface']), t, g * .7, 0.05)
    elif ty == 'thunder': put(sfx, thunder(), t, g * .7, 0)
    elif ty == 'slam':
        n = int(1.4 * SR); tm = tt(n)
        x = lp(noise(n), 900) * np.exp(-tm * 9) * 1.4 + np.sin(2 * np.pi * 52 * tm) * np.exp(-tm * 6) + hp(noise(n), 2000) * np.exp(-tm * 40) * .5
        put(sfx, x, t, g * .8, 0)
    elif ty == 'flick':
        n = int(.2 * SR); tm = tt(n)
        x = hp(noise(n), 3000) * np.exp(-tm * 120) + .4 * np.sin(2 * np.pi * 120 * tm) * np.exp(-tm * 25)
        put(sfx, x, t, g * .7, rng.uniform(-.3, .3))
    elif ty == 'heart':
        tc = t; b = e['b0']
        while tc < e['t1']:
            u = (tc - t) / (e['t1'] - t)
            b = e['b0'] + (e['b1'] - e['b0']) * u
            for off, a in [(0, 1), (0.16 * 60 / b * 2.2, .7)]:
                m = int(.3 * SR); tm = tt(m)
                put(sfx, np.sin(2 * np.pi * (50 + 25 * np.exp(-tm * 30)) * tm) * np.exp(-tm * 14), tc + off, g * a * .8, 0)
            tc += 60 / b
    elif ty == 'swell':
        d = e['dur']; n = int(d * SR); tm = tt(n)
        f = 300 + 2400 * (tm / d) ** 2
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + bp(noise(n), 500, 6000) * .6
        put(sfx, x * (tm / d) ** 2.2 * .7, t, g * .8, 0)
    elif ty == 'boom':
        n = int(2.5 * SR); tm = tt(n)
        x = np.sin(2 * np.pi * (38 + 30 * np.exp(-tm * 6)) * tm) * np.exp(-tm * 1.8) * 1.2 + lp(noise(n), 400) * np.exp(-tm * 5)
        put(sfx, x, t, g * .9, 0)
    elif ty == 'screech': put(sfx, screech(), t, g * .8, 0)
    elif ty == 'scream': put(sfx, scream(), t, g * .9, 0.1)
    elif ty == 'creak': put(sfx, creak(e.get('dur', 2.5)), t, g * .7, 0.2)


for e in TL['ev']:
    synth_event(e)


# ------------------------------------------------------------------ voice
def ghost(x):
    """suara sosok: echo, turun nada tipis, lowpass, reverb gelap"""
    y = x.copy()
    for d, a in [(0.17, .5), (0.36, .32), (0.6, .2)]:
        k = int(d * SR); pad = np.zeros(len(y) + k); pad[:len(y)] += y; pad[k:k + len(x)] += x * a; y = pad
    y = lp(y, 3800) * (1 + 0.25 * np.sin(2 * np.pi * 6 * tt(len(y))))
    return y


voice = np.zeros((N, 2)); venv = np.zeros(N)
for l in TL['lines']:
    p = find_wav(l['id'])
    if not p:
        print('PERINGATAN: suara hilang', l['id']); continue
    sr, x = read_wav(p)
    x = resample(trim(x, sr), sr)
    slot = l['max'] - l['t']
    d = len(x) / SR
    if d > slot:
        f = min(1.35, d / slot)
        x = atempo(x, f); print('atempo', l['id'], round(f, 3))
    pk = np.max(np.abs(x)) + 1e-9
    x = x / pk * 0.9
    x = np.tanh(1.8 * x) / np.tanh(1.8)
    rms = np.sqrt(np.mean(x ** 2)); x = x * (0.13 / max(rms, 1e-4)); x = np.clip(x, -.95, .95)
    x = x * adsr(len(x), 0.01, 0.06)
    if l.get('fx') == 'ghost':
        x = ghost(x)
    pan = {'NARATOR': 0, 'RAKA': .05, 'SOSOK': -.1}.get(l['who'], 0)
    put(voice, x, l['t'], 1.0, pan)
    i = int(l['t'] * SR); venv[i:i + len(x)] = np.maximum(venv[i:i + len(x)], np.abs(x)[:len(venv) - i])

w = int(.18 * SR)
env = np.convolve(venv, np.ones(w) / w, mode='same')
duck = 1 - 0.6 * np.clip(env / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(int(.3 * SR)) / int(.3 * SR), mode='same')
duck = np.clip(duck, 0.3, 1)


def reverb(x, wet=0.22, rt=1.8):
    n = int(rt * SR); t = tt(n)
    out = np.zeros_like(x)
    for c in range(2):
        ir = noise(n) * np.exp(-t * 3.6 / rt * 1.6); ir = lp(ir, 5000)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x * (1 - wet) + out * wet * 1.4


music = reverb(music, .35, 2.6); drn = reverb(drn, .15, 1.5); sfx = reverb(sfx, .2, 1.6)
mus = (music * 0.9 + drn * 0.8) * duck[:, None]
sf = (sfx * 0.9) * (0.5 + 0.5 * duck)[:, None]
bd = beds * (0.45 + 0.55 * duck)[:, None]

mix = voice * 1.0 + mus * 0.55 + sf * 0.55 + bd * 0.5
fo = np.ones(N); a = int((DUR - 1.0) * SR); b = int(DUR * SR)
fo[a:b] = np.linspace(1, 0, b - a); fo[b:] = 0
fi = np.minimum(1, np.arange(N) / (0.5 * SR))
mix *= (fo * fi)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix)); mix = mix / mx * 0.9 if mx > 0.9 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', float(np.max(np.abs(mix))))
