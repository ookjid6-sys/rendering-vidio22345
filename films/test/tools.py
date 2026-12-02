#!/usr/bin/env python3
"""Pipeline audio 'The Rise of King Arthur'.
  python tools.py lines <dir>   -> voice_lines.json
  python tools.py tts   <dir>   -> fallback Kokoro TTS (jika core/tts/tts.py gagal)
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


if CMD == 'lines':
    out = [{'id': l['id'], 'text': l['text'], 'voice': l['voice'], 'speed': l['speed'], 'lang': 'en-us'} for l in TL['lines']]
    json.dump(out, open(os.path.join(HERE, 'voice_lines.json'), 'w'), indent=1)
    print('voice_lines.json:', len(out), 'baris')
    sys.exit(0)

if CMD == 'tts':
    from kokoro_onnx import Kokoro
    roots = [os.path.abspath(os.path.join(HERE, '..', '..')), os.path.expanduser('~')]
    models, voices = [], []
    for r in roots:
        models += glob.glob(r + '/**/kokoro*.onnx', recursive=True)
        voices += glob.glob(r + '/**/voices*.bin', recursive=True) + glob.glob(r + '/**/voices*.npz', recursive=True)
    print('model:', models[:1], 'voices:', voices[:1])
    k = Kokoro(models[0], voices[0])
    for l in TL['lines']:
        s, sr = k.create(l['text'], voice=l['voice'], speed=l['speed'], lang='en-us')
        wavfile.write(os.path.join(VOICE_DIR, l['id'] + '.wav'), sr, np.asarray(s, dtype=np.float32))
        print('tts ok', l['id'], len(s) / sr)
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


MODES = {'dorian': [0, 2, 3, 5, 7, 9, 10], 'aeolian': [0, 2, 3, 5, 7, 8, 10],
         'mixolydian': [0, 2, 4, 5, 7, 9, 10], 'ionian': [0, 2, 4, 5, 7, 9, 11]}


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


def recorder(f, dur):
    n = int((dur + 0.15) * SR); t = tt(n)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t) * np.minimum(1, t / .4)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph) + 0.05 * bp(noise(n), 2000, 5000)
    return x * adsr(n, 0.06, 0.15) * 0.8


def bellsyn(f, dur=4.0, g=1.0):
    n = int(dur * SR); t = tt(n)
    x = np.zeros(n)
    for r, a, d in [(1, 1, 1.0), (2.0, .55, .7), (2.76, .5, .55), (5.4, .22, .35), (8.93, .12, .25)]:
        x += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (1.1 / d))
    x[:100] *= np.linspace(0, 1, 100)
    return x * 0.5 * g


def drum(dur=0.5, f0=110, hard=1.0):
    n = int(dur * SR); t = tt(n)
    fr = 62 + (f0 - 62) * np.exp(-t * 25)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9)
    x += 0.35 * hard * lp(noise(n), 900) * np.exp(-t * 30)
    return x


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


# ------------------------------------------------------------------ music
music = np.zeros((N, 2)); drn = np.zeros((N, 2))


def sec_awe(s):
    r, m = s['root'], s['mode']
    put(drn, drone(mtof(r - 12), s['t1'] - s['t0'] + 1), s['t0'], 0.5)
    put(drn, drone(mtof(r - 5), s['t1'] - s['t0'] + 1), s['t0'], 0.3)
    for t0, chord in [(0.5, (0, 4, 7)), (6.5, (-3, 1, 4)), (10.0, (0, 4, 7))]:
        for d in chord:
            put(music, organ(mtof(deg(r, m, d)), 5.2), s['t0'] + t0, 0.18, 0.1)
    mot = [0, 2, 4, 6, 4, 2, 0, 1]
    t = 2.0
    for i in range(7):
        put(music, harp(mtof(deg(r + 12, m, mot[i % 8]))), s['t0'] + t, 0.3, -0.3 + 0.1 * i)
        t += 1.45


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
    for t0, chord in [(2.0, (0, 2, 4)), (8.0, (-2, 0, 2)), (14.0, (0, 2, 4))]:
        for d in chord:
            put(music, organ(mtof(deg(r, m, d)), 5.0), s['t0'] + t0, 0.12, -0.2)


def sec_folk(s):
    r, m = s['root'], s['mode']; bpm = 84; b = 60 / bpm
    put(drn, drone(mtof(r - 12), s['t1'] - s['t0'] + 1), s['t0'], 0.3)
    nb = int((s['t1'] - s['t0']) / b)
    pat = [0, 4, 2, 4]
    for i in range(nb):
        t = s['t0'] + i * b
        put(music, harp(mtof(deg(r + 12 + 0, m, pat[i % 4] + (2 if (i // 8) % 2 else 0)))), t, 0.22, -0.4 + 0.8 * (i % 4) / 3)
        if i % 4 == 0:
            put(music, drum(0.6, 100, .8), t, 0.28)
        if i % 4 == 2:
            put(music, drum(0.4, 130, .5), t, 0.16)
    mel = [(7, 2), (6, 1), (4, 1), (5, 2), (4, 2), (2, 2), (4, 1), (5, 1), (7, 2), (9, 2), (7, 1), (6, 1), (4, 4)]
    t = 0.5; k = 0
    while t < s['t1'] - s['t0'] - 3:
        d, l = mel[k % len(mel)]
        put(music, recorder(mtof(deg(r + 12, m, d)), l * b * 0.95), s['t0'] + t, 0.3, 0.25)
        t += l * b; k += 1
    for d in (0, 2, 4):
        put(music, organ(mtof(deg(r, m, d)), 3.0), s['t1'] - 3.0, 0.15)


def sec_rise(s):
    r = s['root']; bpm = 72; b = 60 / bpm
    put(drn, drone(mtof(r - 12), s['t1'] - s['t0'] + 1), s['t0'], 0.45)
    t = s['t0']
    put(music, fiddle(mtof(r + 12 + 7), 5.8), s['t0'] + .2, 0.28, 0.2)
    k = 0
    while t < 64.0:
        put(music, drum(0.5, 90, .5), t, 0.3 + 0.03 * (k % 2)); t += 0.83; k += 1
    chords = [(0, 2, 4), (4, 6, 8), (5, 7, 9), (3, 5, 7)]
    t = 65.0; ci = 0
    while t < s['t1'] - 0.2:
        for d in chords[ci % 4]:
            put(music, organ(mtof(deg(r, 'ionian', d)), 4 * b - 0.1), t, 0.2, -0.15)
        for j, d in enumerate([0, 2, 4, 7, 4, 2, 4, 7]):
            put(music, harp(mtof(deg(r + 12, 'ionian', d + chords[ci % 4][0]))), t + j * b / 2, 0.25, -0.4 + 0.1 * j)
        put(music, drum(0.6, 100, 1), t, 0.4); put(music, drum(0.4, 120, .6), t + 2 * b, 0.28)
        put(music, bellsyn(mtof(deg(r + 24, 'ionian', chords[ci % 4][0])), 3.0, .6), t, 0.2)
        t += 4 * b; ci += 1
    mel = [(7, 2), (9, 2), (11, 3), (9, 1), (7, 2), (4, 2), (7, 4), (9, 2), (11, 2), (12, 3), (11, 1), (9, 4)]
    t = 65.2; k = 0
    while t < s['t1'] - 1.5:
        d, l = mel[k % len(mel)]
        put(music, fiddle(mtof(deg(r + 12, 'ionian', d)), l * b), t, 0.36, 0.2)
        t += l * b; k += 1


def sec_battle(s):
    r, m = s['root'], s['mode']; bpm = 126; b = 60 / bpm
    put(drn, drone(mtof(r - 12), 8.4), s['t0'], 0.5)
    t = s['t0']; i = 0
    while t < 88.3:
        put(music, drum(0.35, 120 if i % 4 == 0 else 95, 1), t, 0.5 if i % 4 == 0 else 0.3)
        if i % 2 == 1: put(music, drum(0.2, 150, .3), t + b / 2, 0.14)
        i += 1; t += b
    osti = [0, 0, 2, 0, 3, 2, 0, -1]
    t = s['t0'] + 0.1; i = 0
    while t < 88.0:
        put(music, fiddle(mtof(deg(r + 12, m, osti[i % 8])), b / 2 * .9), t, 0.3, 0.1)
        t += b / 2; i += 1
    r2 = s['root']; t0 = 88.4
    for d in (0, 2, 4, 7):
        put(music, organ(mtof(deg(r2, 'aeolian', d)), 6.2), t0, 0.15, -.1)
    for j, d in enumerate([4, 6, 9, 7, 4, 2, 4, 6, 9, 11]):
        put(music, harp(mtof(deg(r2 + 12, 'aeolian', d)), 3.0), t0 + .5 + j * .6, 0.26, -0.5 + 0.1 * j)
    put(music, bellsyn(mtof(r2 + 24), 4, 1), t0 + 0.4, 0.22)


def sec_dawn(s):
    r = s['root']; b = 60 / 72; t0 = s['t0']
    put(drn, drone(mtof(r - 12), 7), t0, 0.4)
    chords = [(0, 2, 4), (3, 5, 7), (4, 6, 8)]
    t = t0
    for ci in range(3):
        for d in chords[ci]:
            put(music, organ(mtof(deg(r, 'mixolydian', d)), 2.2), t, 0.2)
        put(music, drum(.5, 100, .7), t, 0.35)
        t += 2.2
    mel = [(7, 1.5), (9, 1.5), (11, 2), (9, 1), (11, 2), (14, 3)]
    t = t0 + .3
    for d, l in mel:
        put(music, fiddle(mtof(deg(r + 12, 'mixolydian', d)), l), t, 0.36, 0.2); t += l
    for j in range(12):
        put(music, harp(mtof(deg(r + 12, 'mixolydian', [0, 2, 4, 6][j % 4] + (j // 4) * 2))), t0 + j * .52, 0.22, -.4 + .07 * j)


def sec_camelot(s):
    r = s['root']; bpm = 76; b = 60 / bpm; t0 = s['t0']
    put(drn, drone(mtof(r - 12), s['t1'] - t0 + 1), t0, 0.4)
    prog = [(0, 2, 4), (4, 6, 8), (5, 7, 9), (3, 5, 7)]
    t = t0 + 0.1; ci = 0
    while t < 113.0:
        for d in prog[ci % 4]:
            put(music, organ(mtof(deg(r, 'ionian', d)), 4 * b), t, 0.16, -.1)
        for j, d in enumerate([0, 2, 4, 2, 7, 4, 2, 4]):
            put(music, harp(mtof(deg(r + 12, 'ionian', d + prog[ci % 4][0]))), t + j * b / 2, 0.23, -.4 + .1 * j)
        if ci % 2 == 0: put(music, drum(.5, 100, .7), t, 0.3)
        t += 4 * b; ci += 1
    mel = [(7, 2), (9, 1), (11, 1), (12, 3), (11, 1), (9, 2), (7, 2), (9, 2), (11, 2), (14, 3), (12, 1)]
    t = t0 + 1.0; k = 0
    while t < 112.5:
        d, l = mel[k % len(mel)]
        put(music, fiddle(mtof(deg(r + 12, 'ionian', d)), l * b), t, 0.34, 0.25)
        t += l * b; k += 1
    t = 113.2
    for d in (0, 2, 4, 7, 9):
        put(music, organ(mtof(deg(r, 'ionian', d)), 6.0), t, 0.3, -.1 + .05 * d)
    for d in (0, 2, 4, 7, 9, 11, 14):
        put(music, fiddle(mtof(deg(r + 12, 'ionian', d)), 5.0), t + .1, 0.16, .3)
    for j in range(10):
        put(music, harp(mtof(deg(r + 12, 'ionian', [0, 2, 4, 7, 9, 11, 14, 11, 9, 7][j])), 3.0), t + j * .3, 0.25, -.5 + .1 * j)
    put(music, drum(1.0, 100, 1), t, 0.6)
    put(music, bellsyn(mtof(r + 24), 6, 1), t, 0.28)
    put(music, bellsyn(mtof(r + 31), 6, 1), t + .2, 0.2)


KINDS = {'awe': sec_awe, 'lament': sec_lament, 'folk': sec_folk, 'rise': sec_rise,
         'battle': sec_battle, 'dawn': sec_dawn, 'camelot': sec_camelot}
for sec in TL['music']:
    KINDS[sec['kind']](sec)

gate = np.ones(N)
for a, b in TL.get('silences', []):
    ia, ib = int(a * SR), int(b * SR); f = int(.25 * SR)
    gate[ia:ib] = 0.0
    gate[max(0, ia - f):ia] = np.linspace(1, 0, ia - max(0, ia - f))
    gate[ib:ib + f] = np.linspace(0, 1, len(gate[ib:ib + f]))
music *= gate[:, None]
drn *= (0.35 + 0.65 * gate)[:, None]


# ------------------------------------------------------------------ sound effects
sfx = np.zeros((N, 2)); beds = np.zeros((N, 2))


def swoosh(dur):
    n = int(dur * SR); t = tt(n)
    x = bp(noise(n), 300, 3500) * np.sin(np.pi * t / dur) ** 2
    return x * 0.5


def steps(n, dt, surface):
    out = np.zeros(int((n * dt + 0.5) * SR))
    for i in range(n):
        m = int(.16 * SR); tm = tt(m)
        if surface == 'snow':
            s = hp(noise(m), 2200) * np.exp(-tm * 30) + .6 * lp(noise(m), 400) * np.exp(-tm * 40)
        else:
            s = lp(noise(m), 1200) * np.exp(-tm * 45) + .7 * np.sin(2 * np.pi * 90 * tm) * np.exp(-tm * 40)
        j = max(0, int((i * dt + rng.uniform(-.02, .02)) * SR))
        seg = out[j:j + m]
        seg += s[:len(seg)] * (0.8 + .4 * rng.random())
    return out


def clash():
    n = int(1.1 * SR); t = tt(n)
    x = hp(noise(n), 1500) * np.exp(-t * 40) * .6
    for f, a in [(1800, 1), (2730, .7), (4100, .5), (5600, .3)]:
        x += a * np.sin(2 * np.pi * f * (1 + .01 * rng.random()) * t) * np.exp(-t * (5 + f / 800))
    x += .5 * lp(noise(n), 600) * np.exp(-t * 30)
    return x * 0.45


def make_bed(kind, dur):
    n = int(dur * SR); t = tt(n)
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 1.5))
    slow = lambda f, ph=0: 0.55 + 0.45 * np.sin(2 * np.pi * f * t + ph)
    if kind == 'wind':
        x = bp(noise(n), 150, 700) * slow(0.11) + .5 * bp(noise(n), 500, 1400) * slow(.07, 2)
        return x * 0.45 * fade
    if kind == 'fire':
        x = bp(noise(n), 120, 500) * .35
        for _ in range(int(dur * 14)):
            k = int(rng.random() * (n - 800)); m = int(rng.uniform(100, 700))
            x[k:k + m] += hp(noise(m), 1500) * np.exp(-tt(m) * 90) * rng.uniform(.3, 1)
        return x * .6 * fade
    if kind == 'crowd':
        x = bp(noise(n), 250, 1600) * slow(.3) * slow(.9, 1)
        return x * .5 * fade
    if kind == 'battle':
        x = bp(noise(n), 200, 2500) * slow(.5) * .5
        for _ in range(int(dur * 5)):
            k = int(rng.random() * (n - 20000)); c = clash()[:20000]
            x[k:k + len(c)] += c * rng.uniform(.1, .35)
        return x * .6 * fade
    if kind == 'water':
        x = lp(noise(n), 700) * slow(.18) * .5 + .3 * bp(noise(n), 800, 3000) * slow(.4, 1) * .5
        return x * .5 * fade
    if kind == 'cheer':
        x = bp(noise(n), 400, 3000) * (np.minimum(1, t / dur * 2.5))
        return x * .45 * fade
    if kind == 'hall':
        return lp(noise(n), 500) * slow(.05) * .3 * fade
    return np.zeros(n)


def synth_event(e):
    ty = e['type']; g = e.get('g', 1.0); t = e['t']
    if ty == 'bed':
        put(beds, make_bed(e['kind'], e['t1'] - t), t, g * 0.5, 0); return
    if ty == 'whoosh': put(sfx, swoosh(e.get('dur', 1.5)), t, g, 0)
    elif ty == 'bell': put(sfx, bellsyn(e['f'], 5, 1), t, g * 0.55, rng.uniform(-.3, .3))
    elif ty == 'toll':
        put(sfx, bellsyn(e['f'], 7, 1), t, g * .55, 0); put(sfx, bellsyn(e['f'] * 2.01, 5, 1), t, g * .33, 0)
    elif ty == 'steps': put(sfx, steps(e['n'], e['dt'], e['surface']), t, g * .7, 0.1)
    elif ty == 'stone':
        n = int(1.0 * SR); tm = tt(n)
        x = bp(noise(n), 400, 1800) * np.minimum(1, tm * 4) * np.exp(-tm * 3) * .6 + np.sin(2 * np.pi * 55 * tm) * np.exp(-tm * 7)
        put(sfx, x, t, g * .8, 0)
    elif ty == 'unsheathe':
        n = int(1.6 * SR); tm = tt(n)
        x = hp(noise(n), 3000) * np.minimum(1, tm * 8) * np.exp(-tm * 2.2) * .45
        for f, a in [(2200, 1), (3300, .6), (4900, .4), (6400, .25)]:
            x += a * np.sin(2 * np.pi * f * tm) * np.exp(-tm * 3) * .35
        put(sfx, x, t, g * .6, 0)
    elif ty == 'strain':
        n = int(1.2 * SR); tm = tt(n)
        x = lp(sum(np.sin(2 * np.pi * 85 * k * tm * (1 + .02 * np.sin(7 * tm))) / k for k in range(1, 6)), 900) * np.sin(np.pi * tm / 1.2)
        x += .3 * bp(noise(n), 200, 900) * np.sin(np.pi * tm / 1.2)
        put(sfx, x * .6, t, g * .7, 0)
        put(sfx, clash() * .35, t + 1.0, g * .5, 0.2)
    elif ty == 'swell':
        d = e['dur']; n = int(d * SR); tm = tt(n)
        x = bp(noise(n), 400, 4000) * (tm / d) ** 2 * .6
        put(sfx, x, t, g * .8, 0)
    elif ty == 'cloth':
        n = int(1.4 * SR); tm = tt(n)
        put(sfx, bp(noise(n), 800, 4000) * np.sin(np.pi * tm / 1.4) ** 2 * .35, t, g * .6, 0)
    elif ty == 'horn': put(sfx, brass(e['f'], e['dur']), t, g * .5, 0)
    elif ty == 'clash': put(sfx, clash(), t, g * .8, rng.uniform(-.4, .4))
    elif ty == 'shatter':
        put(sfx, clash() * 1.2, t, g, 0)
        for _ in range(26):
            f = rng.uniform(2500, 8000); m = int(.4 * SR); tm = tt(m)
            put(sfx, np.sin(2 * np.pi * f * tm) * np.exp(-tm * 14) * .25, t + rng.uniform(.02, .9), g * .5, rng.uniform(-.6, .6))
    elif ty == 'splash':
        n = int(1.2 * SR); tm = tt(n)
        x = lp(noise(n), 2200) * np.exp(-tm * 4) * .6
        for _ in range(8):
            f = rng.uniform(500, 1400); m = int(.15 * SR); tj = tt(m); k = int(rng.uniform(.1, .9) * SR)
            x[k:k + m] += np.sin(2 * np.pi * f * (1 + 3 * tj) * tj) * np.exp(-tj * 25) * .25
        put(sfx, x, t, g * .8, 0)
    elif ty == 'goblet':
        n = int(1.2 * SR); tm = tt(n); put(sfx, np.sin(2 * np.pi * 3100 * tm) * np.exp(-tm * 6) * .3, t, g, .3)


for e in TL['ev']:
    synth_event(e)


# ------------------------------------------------------------------ voice bus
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
    pan = {'NARRATOR': 0, 'MERLIN': -.15, 'ARTHUR': .1, 'KAY': -.25, 'ECTOR': -.2, 'LADY': .2, 'LANCELOT': -.15}.get(l['who'], 0)
    put(voice, x, l['t'], 1.0, pan)
    i = int(l['t'] * SR); venv[i:i + len(x)] = np.maximum(venv[i:i + len(x)], np.abs(x)[:len(venv) - i])

w = int(.18 * SR)
env = np.convolve(venv, np.ones(w) / w, mode='same')
duck = 1 - 0.62 * np.clip(env / 0.05, 0, 1)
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


music = reverb(music, .3, 2.2); drn = reverb(drn, .15, 1.5)
sfx = reverb(sfx, .22, 1.4)
mus = (music * 0.9 + drn * 0.8) * duck[:, None]
sf = (sfx * 0.9) * (0.45 + 0.55 * duck)[:, None]
bd = beds * (0.4 + 0.6 * duck)[:, None]

mix = voice * 1.0 + mus * 0.55 + sf * 0.55 + bd * 0.5
fo = np.ones(N); a = int((DUR - 1.8) * SR); b = int(DUR * SR)
fo[a:b] = np.linspace(1, 0, b - a); fo[b:] = 0
fi = np.minimum(1, np.arange(N) / (0.8 * SR))
mix *= (fo * fi)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix[:int(DUR * SR)]
mx = np.max(np.abs(mix)); mix = mix / mx * 0.9 if mx > 0.9 else mix
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
print('mix.wav OK', mix.shape, 'peak', float(np.max(np.abs(mix))))
