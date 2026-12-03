#!/usr/bin/env python3
"""Pipeline audio SCP-096 "The Shy Guy" (disintesis penuh dengan numpy/scipy, tanpa sampel pihak ketiga).
  python tools.py lines <dir>  -> voice_lines.json (naskah per id, untuk Google AI Studio)
  python tools.py tts   <dir>  -> dimatikan (suara = WAV manual dari Google AI Studio)
  python tools.py cues  <dir>  -> cues.js (durasi asli tiap WAV; gambar memakainya untuk subtitle)
  python tools.py mix   <dir>  -> out/mix.wav (suara + musik + sfx, sinkron dengan timeline.js)
Suara dibaca dari vo/<id>.wav (nama persis id di timeline.js)."""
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
    js = ("const w={};new Function('window',require('fs').readFileSync(%r,'utf8'))(w);"
          "console.log(JSON.stringify(w.TL))" % os.path.join(HERE, 'timeline.js'))
    return json.loads(subprocess.check_output(['node', '-e', js]).decode())


TL = load_tl()
DUR = TL['dur']
N = int(DUR * SR) + SR
rng = np.random.default_rng(9609)


# ------------------------------------------------------------------ suara
def find_wav(i):
    p = os.path.join(VOICE_DIR, str(i) + '.wav')
    return p if os.path.isfile(p) else None


def read_wav(p):
    sr, x = wavfile.read(p)
    if x.dtype.kind == 'i':
        x = x.astype(np.float32) / np.iinfo(x.dtype).max
    elif x.dtype.kind == 'u':
        x = (x.astype(np.float32) - 128) / 128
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


if CMD == 'lines':
    out = [{'id': l['id'], 'who': l['who'], 'text': l['text'], 't': l['t'], 'max': l['max'], 'fx': l.get('fx')} for l in TL['lines']]
    json.dump(out, open(os.path.join(HERE, 'voice_lines.json'), 'w'), indent=1, ensure_ascii=False)
    print('voice_lines.json:', len(out), 'baris')
    sys.exit(0)

if CMD == 'tts':
    print('TTS dinonaktifkan. Gunakan audio WAV manual dari Google AI Studio di folder vo/ (lihat AUDIO_PLAN.md).')
    sys.exit(1)

if CMD == 'cues':
    cues = {}
    missing = [l['id'] for l in TL['lines'] if not find_wav(l['id'])]
    if missing:
        print('WAV tidak ketemu untuk:', ', '.join(missing)); sys.exit(2)
    for l in TL['lines']:
        sr, x = read_wav(find_wav(l['id']))
        cues[l['id']] = round(len(trim(x, sr)) / sr, 3)
    open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES=' + json.dumps(cues) + ';\n')
    print('cues.js:', cues)
    sys.exit(0)


# ------------------------------------------------------------------ helper sintesis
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
    return signal.sosfilt(signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype='low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, btype='high', fs=SR, output='sos'), x)


def noise(n):
    return rng.standard_normal(n)


def lerp_curve(n, a, b):
    return np.linspace(a, b, n)


# ------------------------------------------------------------------ musik (drone, klaster disonan, detak jantung, riser)
music = np.zeros((N, 2))
drn = np.zeros((N, 2))


def drone(f, dur):
    n = int(dur * SR); t = tt(n)
    x = np.sin(2 * np.pi * f * t) + 0.55 * np.sin(2 * np.pi * (f * 1.006) * t + 1.3) + 0.35 * np.sin(2 * np.pi * f * 2 * t)
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.09 * t)
    return x * adsr(n, 1.8, 1.8) * 0.5


def cluster(f, dur):
    """Klaster detuned semitone: senar bernada sempit yang tidak nyaman."""
    n = int(dur * SR); t = tt(n)
    x = np.zeros(n)
    for ratio, ph in [(1.0, 0.0), (1.0595, 1.1), (1.1225, 2.3), (0.9439, 0.7)]:
        vib = 1 + 0.004 * np.sin(2 * np.pi * (0.13 + ratio * 0.05) * t + ph)
        phase = 2 * np.pi * np.cumsum(f * ratio * vib) / SR
        for k in range(1, 8):
            x += np.sin(k * phase + ph) / k
    return lp(x, 1400) * adsr(n, 2.0, 2.0) * 0.12


def thump(hard=1.0, f0=62):
    n = int(0.5 * SR); t = tt(n)
    fr = f0 + 40 * np.exp(-t * 28)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 11)
    x += 0.25 * hard * lp(noise(n), 500) * np.exp(-t * 35)
    return x


def heartbeat(buf, t0, t1, bpm0, bpm1, gain, i0, i1):
    t = t0
    while t < t1:
        p = (t - t0) / max(t1 - t0, 1e-6)
        bpm = bpm0 + (bpm1 - bpm0) * p
        g = gain * (i0 + (i1 - i0) * p)
        put(buf, thump(1.0), t, g * 0.9)
        put(buf, thump(0.6, 55), t + 0.19, g * 0.55)
        t += 60.0 / bpm


def alarm_tone(dur):
    n = int(dur * SR); t = tt(n)
    seg = (np.floor(t / 0.55) % 2)
    f = np.where(seg == 0, 440.0, 622.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(3 * np.sin(ph)) * 0.5
    x = lp(x, 2500)
    return x * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.8 * t)))


def section(s):
    t0, t1, kind = s['t0'], s['t1'], s['kind']
    dur = t1 - t0
    i0, i1 = s['int0'], s['int1']
    r = s['root']
    n = int(dur * SR) + SR
    env = np.concatenate([np.linspace(i0, i1, int(dur * SR)), np.full(SR, i1)])[:n]
    d = drone(mtof(r), dur + 1) * env[:int((dur + 1) * SR)]
    put(drn, d, t0, 0.9)
    d2 = drone(mtof(r + 7), dur + 1) * env[:int((dur + 1) * SR)]
    put(drn, d2, t0, 0.35)
    # klaster tinggi: lebih keras bila intensitas naik
    for k, off in enumerate([24, 25] if kind != 'hall' else [24, 27]):
        c = cluster(mtof(r + off), dur + 1)
        c = c * np.concatenate([np.linspace(i0, i1, int(dur * SR)), np.full(SR, i1)])[:len(c)]
        put(music, c, t0, 0.7 if kind in ('tension', 'breach') else 0.45, -0.4 + 0.8 * k)
    # shimmer
    if kind in ('dread', 'hall', 'tension'):
        for j in range(int(dur / 3.0)):
            f = mtof(r + 60 + (j * 5) % 7)
            m = int(2.4 * SR); tm = tt(m)
            x = np.sin(2 * np.pi * f * tm) * np.sin(np.pi * tm / 2.4) ** 2 * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * tm))
            put(music, x, t0 + 0.8 + j * 3.0, 0.05 * (i0 + i1), rng.uniform(-0.7, 0.7))
    if s.get('bpm0', 0) > 0:
        heartbeat(music, t0, t1, s['bpm0'], s['bpm1'], 0.45, i0, i1)
    if kind == 'tension':
        n2 = int(dur * SR); tm = tt(n2)
        sw = bp(noise(n2), 300, 5000) * (tm / dur) ** 3 * 0.35
        put(music, sw, t0, 0.8)
    if kind == 'breach':
        put(music, alarm_tone(dur), t0, 0.25)
        t = t0
        while t < t1:
            put(music, thump(1.0, 48) * 1.3, t, 0.7)
            t += 60.0 / (s['bpm0'] + (s['bpm1'] - s['bpm0']) * (t - t0) / dur) * 2
        # perkusi logam kasar
        for j in range(int(dur * 2)):
            m = int(0.25 * SR); tm = tt(m)
            put(music, hp(noise(m), 2000) * np.exp(-tm * 25) * 0.4, t0 + j * 0.5, 0.25)
    if kind == 'hall':
        for j in range(int(dur / 1.7)):
            m = int(1.4 * SR); tm = tt(m)
            x = bp(noise(m), 800, 3200) * np.sin(np.pi * tm / 1.4) ** 3 * 0.4      # gesekan logam jauh
            put(music, x, t0 + 0.5 + j * 1.7 + (j % 3) * 0.2, 0.18 * (0.4 + 0.6 * j / max(1, dur / 1.7)), rng.uniform(-0.8, 0.8))


for sec in TL['music']:
    section(sec)

gate = np.ones(N)
for a, b in TL.get('silences', []):
    ia, ib = int(a * SR), int(b * SR); f = int(0.08 * SR)
    gate[ia:ib] = 0.0
    gate[max(0, ia - f):ia] = np.linspace(1, 0, ia - max(0, ia - f))
    gate[ib:ib + f] = np.linspace(0, 1, len(gate[ib:ib + f]))


# ------------------------------------------------------------------ efek suara
sfx = np.zeros((N, 2))
beds = np.zeros((N, 2))


def swoosh(dur):
    n = int(dur * SR); t = tt(n)
    return bp(noise(n), 300, 4000) * np.sin(np.pi * t / dur) ** 2 * 0.5


def steps(n, dt, surface):
    out = np.zeros(int((n * dt + 0.5) * SR))
    for i in range(n):
        m = int(0.18 * SR); tm = tt(m)
        if surface == 'tile':
            s = lp(noise(m), 1800) * np.exp(-tm * 38) + 0.7 * np.sin(2 * np.pi * 120 * tm) * np.exp(-tm * 30) + 0.3 * hp(noise(m), 3500) * np.exp(-tm * 70)
        else:
            s = lp(noise(m), 1000) * np.exp(-tm * 45) + 0.8 * np.sin(2 * np.pi * 80 * tm) * np.exp(-tm * 38)
        j = max(0, int((i * dt + rng.uniform(-0.02, 0.02)) * SR))
        seg = out[j:j + m]
        seg += s[:len(seg)] * (0.8 + 0.4 * rng.random())
    return out


def make_bed(kind, dur):
    n = int(dur * SR); t = tt(n)
    fade = np.minimum(1, np.minimum(t / 1.2, (dur - t) / 1.2))
    slow = lambda f, ph=0: 0.55 + 0.45 * np.sin(2 * np.pi * f * t + ph)
    if kind == 'hum':   # lampu neon / balast
        x = sum(np.sin(2 * np.pi * 100 * k * t + k) / k ** 1.2 for k in range(1, 7)) * 0.35
        x += bp(noise(n), 1500, 6000) * 0.05 * slow(0.3)
        x += np.sin(2 * np.pi * 7800 * t) * 0.006
        return x * fade * 0.6
    if kind == 'vent':
        x = bp(noise(n), 90, 500) * slow(0.08) + 0.4 * bp(noise(n), 500, 1400) * slow(0.05, 2)
        return x * 0.5 * fade
    if kind == 'alarm':
        return alarm_tone(dur) * fade * 0.5
    if kind == 'wind':
        return bp(noise(n), 150, 700) * slow(0.11) * 0.4 * fade
    return np.zeros(n)


def shriek(dur):
    n = int(dur * SR); t = tt(n)
    f = 520 + 380 * np.sin(2 * np.pi * 0.9 * t) + 700 * (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 9))
    x = bp(x + 0.5 * noise(n), 500, 6000)
    return np.tanh(2.5 * x) * adsr(n, 0.03, 0.5) * 0.5


def synth_event(e):
    ty = e['type']; g = e.get('g', 1.0); t = e['t']
    if ty == 'bed':
        put(beds, make_bed(e['kind'], e['t1'] - t), t, g * 0.5, 0); return
    if ty == 'whoosh': put(sfx, swoosh(e.get('dur', 1.5)), t, g, 0)
    elif ty == 'steps': put(sfx, steps(e['n'], e['dt'], e['surface']), t, g * 0.8, 0.0)
    elif ty == 'paper':
        n = int(0.9 * SR); tm = tt(n)
        x = hp(noise(n), 2500) * (np.abs(np.sin(tm * 28)) ** 2) * np.exp(-tm * 3.5) * 0.4
        put(sfx, x, t, g, 0.2)
    elif ty == 'clack':
        n = int(0.4 * SR); tm = tt(n)
        x = bp(noise(n), 800, 4000) * np.exp(-tm * 60) + 0.5 * np.sin(2 * np.pi * 240 * tm) * np.exp(-tm * 40)
        put(sfx, x, t, g * 0.7, -0.2)
    elif ty == 'creak':
        d = e.get('dur', 1.5); n = int(d * SR); tm = tt(n)
        f = 180 + 90 * np.sin(2 * np.pi * 3.2 * tm) + 60 * tm
        x = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * tm / d) ** 2 * 0.3
        put(sfx, bp(x + 0.1 * noise(n), 150, 1800), t, g, 0.1)
    elif ty == 'boom':
        n = int(2.2 * SR); tm = tt(n)
        fr = 38 + 70 * np.exp(-tm * 6)
        x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tm * 2.0) + 0.4 * lp(noise(n), 300) * np.exp(-tm * 5)
        put(sfx, x * 0.9, t, g, 0)
    elif ty == 'thump': put(sfx, thump(1.0, 55), t, g, 0)
    elif ty == 'door':
        n = int(1.8 * SR); tm = tt(n)
        x = hp(noise(n), 1200) * np.exp(-tm * 18) * 0.7 + np.sin(2 * np.pi * 70 * tm) * np.exp(-tm * 9)
        for f, a in [(310, 1), (540, .7), (870, .5), (1330, .35)]:
            x += a * 0.25 * np.sin(2 * np.pi * f * tm) * np.exp(-tm * (3 + f / 400))
        put(sfx, x * 0.8, t, g, 0.15)
    elif ty == 'sparks':
        for _ in range(40):
            m = int(0.08 * SR); tm = tt(m)
            put(sfx, hp(noise(m), 3000) * np.exp(-tm * 60) * 0.5, t + rng.uniform(0, 0.8), g * rng.uniform(0.3, 1.0), rng.uniform(-0.5, 0.5))
    elif ty == 'zap':
        n = int(0.35 * SR); tm = tt(n)
        x = hp(noise(n), 1500) * np.exp(-tm * 22) * 0.6 + np.sin(2 * np.pi * 120 * tm) * np.exp(-tm * 20) * 0.5
        put(sfx, x, t, g, rng.uniform(-0.3, 0.3))
    elif ty == 'breath':
        d = e.get('dur', 1.6); n = int(d * SR); tm = tt(n)
        x = bp(noise(n), 400, 2600) * np.sin(np.pi * tm / d) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * tm)) * 0.35
        put(sfx, x, t, g, 0.1)
    elif ty == 'shriek': put(sfx, shriek(e.get('dur', 2.0)), t, g * 0.7, 0)
    elif ty == 'riser':
        d = e['dur']; n = int(d * SR); tm = tt(n)
        x = bp(noise(n), 400, 6000) * (tm / d) ** 2.5 * 0.6
        x += np.sin(2 * np.pi * np.cumsum(60 + 500 * (tm / d) ** 2) / SR) * (tm / d) ** 2 * 0.25
        put(sfx, x, t, g * 0.9, 0)


for e in TL['ev']:
    synth_event(e)


# ------------------------------------------------------------------ bus suara
voice = np.zeros((N, 2)); venv = np.zeros(N)
missing = []
for l in TL['lines']:
    p = find_wav(l['id'])
    if not p:
        missing.append(l['id']); continue
    sr, x = read_wav(p)
    x = resample(trim(x, sr), sr)
    slot = l['max'] - l['t']
    d = len(x) / SR
    if d > slot:
        f = min(1.35, d / slot)
        x = atempo(x, f); print('atempo', l['id'], round(f, 3))
        if d / f > slot + 0.3:
            print('PERINGATAN: %s masih lebih panjang dari slot (%.2fs > %.2fs); buat ulang audio lebih singkat' % (l['id'], d / f, slot))
    fx = l.get('fx')
    if fx == 'radio':
        x = bp(x, 380, 3300, 3)
        x = np.tanh(2.2 * x) + 0.012 * hp(noise(len(x)), 2500)
    pk = np.max(np.abs(x)) + 1e-9
    x = x / pk * 0.9
    x = np.tanh(1.8 * x) / np.tanh(1.8)
    rms = np.sqrt(np.mean(x ** 2)); x = x * ((0.15 if fx == 'scream' else 0.13) / max(rms, 1e-4)); x = np.clip(x, -.95, .95)
    x = x * adsr(len(x), 0.01, 0.06)
    pan = {'NARATOR': 0, 'PETUGAS': -0.1, 'SCP096': 0}.get(l['who'], 0)
    put(voice, x, l['t'], 1.0, pan)
    i = int(l['t'] * SR); seg = np.abs(x)[:max(0, len(venv) - i)]
    venv[i:i + len(seg)] = np.maximum(venv[i:i + len(seg)], seg)
if missing:
    print('PERINGATAN: suara hilang (mix tanpa suara untuk):', ', '.join(missing))

w = int(.18 * SR)
env = np.convolve(venv, np.ones(w) / w, mode='same')
duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(int(.3 * SR)) / int(.3 * SR), mode='same')
duck = np.clip(duck, 0.35, 1)


def reverb(x, wet=0.25, rt=1.8):
    n = int(rt * SR); t = tt(n)
    out = np.zeros_like(x)
    for c in range(2):
        ir = noise(n) * np.exp(-t * 3.6 / rt * 1.6); ir = lp(ir, 4500)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x * (1 - wet) + out * wet * 1.4


music = reverb(music, .3, 2.6); drn = reverb(drn, .15, 1.8); sfx = reverb(sfx, .22, 1.6)
mus = (music * 0.9 + drn * 0.9) * duck[:, None]
sf = sfx * 0.9 * (0.5 + 0.5 * duck)[:, None]
bd = beds * (0.45 + 0.55 * duck)[:, None]

# keheningan nyata: musik, bed dan sfx dibungkam (suara tetap boleh lewat)
bus = (mus * 0.6 + sf * 0.6 + bd * 0.5) * gate[:, None]
mix = voice * 1.0 + bus

fo = np.ones(N); a = int((DUR - 0.25) * SR); b = int(DUR * SR)
fo[a:b] = np.linspace(1, 0, b - a); fo[b:] = 0
fi = np.minimum(1, np.arange(N) / (0.3 * SR))
mix *= (fo * fi)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix)); mix = mix / mx * 0.9 if mx > 0.9 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', float(np.max(np.abs(mix))))
