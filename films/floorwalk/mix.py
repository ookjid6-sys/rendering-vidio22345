#!/usr/bin/env python3
"""The Deep - audio build. Reads the timeline embedded in index.html (single source of truth).
Only needs numpy + scipy + ffmpeg. Voice: edge-tts (id-ID) -> espeak-ng fallback. Writes out/mix.wav,
out/voice_status.json and subtitles_id.srt."""
import json, re, os, math, subprocess, shutil, sys, asyncio
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); TMP = os.path.join(OUT, 'voice'); os.makedirs(TMP, exist_ok=True)
html = open(os.path.join(HERE, 'index.html'), encoding='utf-8').read()
TL = json.loads(re.search(r'<script[^>]*id="tl"[^>]*>(.*?)</script>', html, re.S).group(1))
SR = 44100; DUR = TL['dur']; N = int(DUR * SR)
rng = np.random.default_rng(7)

def hf(n):
    s = math.sin(n * 127.1 + 311.7) * 43758.5453
    return s - math.floor(s)
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def tab(T, t):
    if t <= T[0][0]: return T[0][1:]
    for i in range(1, len(T)):
        if t <= T[i][0]:
            u = smooth((t - T[i-1][0]) / (T[i][0] - T[i-1][0]))
            return [a + (b - a) * u for a, b in zip(T[i-1][1:], T[i][1:])]
    return T[-1][1:]

def tarr(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def bp(x, lo, hi): return signal.sosfilt(signal.butter(3, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, fc): return signal.sosfilt(signal.butter(3, fc, btype='low', fs=SR, output='sos'), x)
def hp(x, fc): return signal.sosfilt(signal.butter(3, fc, btype='high', fs=SR, output='sos'), x)
def ex(n, tau): return np.exp(-np.arange(n) / (tau * SR))

buses = {k: np.zeros((N, 2), np.float64) for k in ('voice', 'sfx', 'music')}
def ir(tau, d=1.8):
    n = int(d * SR); e = np.exp(-np.arange(n) / (tau * SR))
    return np.stack([rng.standard_normal(n) * e, rng.standard_normal(n) * e], 1) * 0.05
def add(bus, sig, t, gain=1.0, pan=0.0, rev=0.0, rtau=0.8):
    sig = np.asarray(sig, np.float64) * gain
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    st = np.stack([sig * l, sig * r], 1)
    if rev > 0:
        h = ir(rtau)
        w = np.stack([signal.fftconvolve(sig, h[:, 0]), signal.fftconvolve(sig, h[:, 1])], 1) * rev
        full = np.zeros((max(len(st), len(w)), 2)); full[:len(st)] += st; full[:len(w)] += w; st = full
    i = int(t * SR)
    if i >= N: return
    j = min(N, i + len(st)); buses[bus][i:j] += st[:j - i]

# ---------------- SFX ----------------
def s_step(kind):
    d = 0.3; t = tarr(d)
    if kind == 'man':
        th = np.sin(2*np.pi*(55*t + 55*(1-np.exp(-18*t))/18)) * np.exp(-t/0.05)
        ck = bp(noise(d), 900, 3800) * np.exp(-t/0.012)
        return th*0.8 + ck*0.55
    th = np.sin(2*np.pi*(40*t + 40*(1-np.exp(-14*t))/14)) * np.exp(-t/0.09)
    sq = bp(noise(d), 180, 900) * np.exp(-t/0.07) * (0.6 + 0.4*np.sin(2*np.pi*30*t))
    return th*1.0 + sq*0.7
def s_creak(d=2.0):
    t = tarr(d); f = 260 + 180*(0.5+0.5*np.sin(2*np.pi*0.7*t)) + 25*np.sin(2*np.pi*9*t)
    ph = 2*np.pi*np.cumsum(f)/SR; x = signal.sawtooth(ph) * (0.65 + 0.35*np.sign(np.sin(2*np.pi*13*t)))
    return bp(x, 400, 2600) * np.sin(np.pi*t/d)**1.5 * 0.5
def s_slam():
    d = 1.0; t = tarr(d)
    return lp(noise(d), 1800)*np.exp(-t/0.08)*1.2 + np.sin(2*np.pi*58*t)*np.exp(-t/0.25)*1.0
def s_whisper(d=1.8):
    t = tarr(d); m = np.abs(np.sin(2*np.pi*3.1*t))**2 * np.hanning(len(t))
    return bp(noise(d), 1500, 7000) * m * 0.5
def s_cloth(): d = 0.35; t = tarr(d); return bp(noise(d), 300, 3000)*np.sin(np.pi*t/d)*0.3
def s_breath(): d = 1.0; t = tarr(d); return bp(noise(d), 400, 2200)*np.sin(np.pi*t/d)**2*0.25
def s_flick(): d = 0.08; t = tarr(d); return bp(noise(d), 2000, 8000)*np.exp(-t/0.004)*0.6 + np.sin(2*np.pi*100*t)*np.exp(-t/0.03)*0.3
def s_beat():
    d = 0.6; t = tarr(d); b1 = np.sin(2*np.pi*48*t)*np.exp(-t/0.09)
    b2 = np.roll(np.sin(2*np.pi*42*t)*np.exp(-t/0.08), int(0.22*SR))*0.6
    return b1 + b2
def s_scare():
    d = 1.4; t = tarr(d)
    nz = noise(d)*np.exp(-t/0.25)*0.9; boom = np.sin(2*np.pi*45*t)*np.exp(-t/0.5)*1.1
    f = 900 + 1400*np.clip(t/0.5, 0, 1) + 40*np.sin(2*np.pi*28*t)
    sh = sum(signal.sawtooth(2*np.pi*np.cumsum(f*(1+dt))/SR) for dt in (0, 0.013, -0.011))/3
    sh = bp(sh, 600, 6500) * np.minimum(1, t/0.005) * np.exp(-t/0.45) * 1.1
    return nz + boom + sh

# ---------------- timeline-derived events ----------------
dt = 1/120; ns = int(DUR/dt) + 2
dist = np.zeros(ns); r = 0.0
for i in range(ns):
    dist[i] = r; r += tab(TL['speed'], i*dt)[0] * dt
need = TL['z0'] - (TL['zm'] + TL['gap']); ks = need / dist[int(round(50.2/dt))]
dist *= ks
steps = []; nxt = TL['stride']
for i in range(ns):
    if dist[i] >= nxt: steps.append(i*dt); nxt += TL['stride']
for k, ts in enumerate(steps):
    if ts < DUR - 0.3: add('sfx', s_step('man'), ts, 0.5, rng.uniform(-0.08, 0.08), 0.12, 0.5)
t = 14.6; n = 0
while t < 50.5:
    cl = tab([[14.6,.25],[26,.35],[36,.5],[44,.75],[50.5,1.0]], t)[0]
    add('sfx', s_step('ghost'), t, 0.25 + 0.55*cl, -0.3 + 0.6*((n*0.37) % 1), 0.3, 1.2)
    t += tab([[14.6,.7],[30,.55],[52,.62]], t)[0]; n += 1
for kind, ts in TL['sfx']:
    if kind == 'creak': add('sfx', s_creak(), ts, 0.7, 0.4, 0.3, 1.0)
    elif kind == 'slam': add('sfx', s_slam(), ts, 0.9, -0.4, 0.3, 1.0)
    elif kind == 'whisper': add('sfx', s_whisper(), ts, 0.8, -0.3, 0.5, 1.4)
    elif kind == 'cloth': add('sfx', s_cloth(), ts, 0.8, 0, 0.1)
    elif kind == 'breath': add('sfx', s_breath(), ts, 0.9, 0, 0.1)
    elif kind == 'scare': add('sfx', s_scare(), ts, 1.0, 0, 0.35, 1.0)
# lamp flicker clicks (lamp k=2)
prev = 1.0
for q in range(int(DUR*20)):
    tt = q/20; F = tab(TL['flicker'], tt)[0]
    v = 0.05 if hf(2*7.31 + q*1.713) < F*0.5 else 1.0
    if v != prev and tt < 56.4: add('sfx', s_flick(), tt, 0.5 if v < prev else 0.3, 0.2)
    prev = v
# heartbeat
h0, h1 = TL['heart']; t = h0
while t < h1:
    bpm = 62 + (128-62)*smooth((t-h0)/(h1-h0)); add('sfx', s_beat(), t, 0.25 + 0.55*smooth((t-h0)/(h1-h0))); t += 60/bpm

# ---------------- music / ambience ----------------
tt = np.arange(N)/SR
amp = np.interp(tt, [0, 10, 25, 40, 50, 56], [0.12, 0.16, 0.2, 0.28, 0.38, 0.5])
drone = (np.sin(2*np.pi*55*tt) + 0.8*np.sin(2*np.pi*55.9*tt) + 0.5*np.sin(2*np.pi*82.4*tt + 1) + 0.35*np.sin(2*np.pi*110.9*tt))
drone += 0.5*bp(rng.standard_normal(N), 120, 400)
drone += 0.04*np.interp(tt, [0, 30, 56], [0, 0.2, 1]) * np.sin(2*np.pi*1244*tt) * (1 + np.sin(2*np.pi*0.13*tt))
buses['music'] += (drone * amp * 0.35)[:, None]
for ts in [20, 27, 34, 41, 46, 49]:
    d = 4.0; t = tarr(d)
    for f in (466.2, 493.9):
        bell = np.sin(2*np.pi*f*t + 2*np.sin(2*np.pi*1.4*f*t)*np.exp(-t/0.5)) * np.exp(-t/2.5)
        add('music', bell, ts, 0.05, 0.3 if f < 480 else -0.3, 0.5, 1.6)
r0, r1 = TL['riser']; d = r1 - r0; t = tarr(d)
f = 150 * (2000/150) ** (t/d); ris = np.sin(2*np.pi*np.cumsum(f)/SR) * 0.4 + bp(noise(d), 400, 5000) * 0.25
add('music', ris * (t/d)**2, r0, 0.5)
room = lp(rng.standard_normal(N), 300) * 0.03 + np.sin(2*np.pi*50*tt) * 0.008
buzz = sum(np.sin(2*np.pi*100*h*tt)/h for h in (1, 2, 3)) * 0.012
qv = np.array([0.05 if hf(2*7.31 + q*1.713) < tab(TL['flicker'], q/20)[0]*0.5 else 1.0 for q in range(int(DUR*20)+2)])
buzz *= np.interp(tt, np.arange(len(qv))/20, qv) * 0.9
buses['music'] += (room + buzz)[:, None]

# ---------------- voice ----------------
VOICES = {'N': ('id-ID-GadisNeural', '+0%', '-2Hz'), 'M': ('id-ID-ArdiNeural', '+0%', '+0Hz'), 'W': ('id-ID-GadisNeural', '-12%', '-18Hz')}
def run(cmd): return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode == 0
def tts(text, who, base):
    voice, rate, pitch = VOICES[who]; mp3 = base + '.mp3'; wav = base + '.wav'
    try:
        import edge_tts
        async def go(): await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(mp3)
        asyncio.run(go())
        if os.path.getsize(mp3) > 1000 and run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-ar', '24000', '-ac', '1', wav]): return 'edge-tts'
    except Exception as e: print('edge-tts failed:', e)
    if shutil.which('edge-tts') and run(['edge-tts', '--voice', voice, '--rate=' + rate, '--pitch=' + pitch, '--text', text, '--write-media', mp3]) \
            and run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-ar', '24000', '-ac', '1', wav]): return 'edge-tts-cli'
    if shutil.which('espeak-ng') and run(['espeak-ng', '-v', 'id', '-s', '145', '-p', '35' if who == 'M' else '55', '-w', wav, text]): return 'espeak-ng'
    return None
def fit(wav, slot):
    sr, x = wavfile.read(wav); x = x.astype(np.float64) / (32768 if x.dtype == np.int16 else 1)
    if x.ndim > 1: x = x.mean(1)
    dur = len(x)/sr
    if dur > slot - 0.05:
        tempo = min(1.6, dur/(slot - 0.1)); out = wav[:-4] + '_t.wav'
        if run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-filter:a', f'atempo={tempo:.3f}', out]):
            sr, x = wavfile.read(out); x = x.astype(np.float64) / 32768
            if x.ndim > 1: x = x.mean(1)
    x = x[:int((slot - 0.02) * sr)]
    return signal.resample_poly(x, SR, sr) if sr != SR else x
def whisperize(x):
    f, tq, Z = signal.stft(x, SR, nperseg=1024, noverlap=768)
    Z2 = np.abs(Z) * np.exp(1j * rng.uniform(0, 2*np.pi, Z.shape)); _, y = signal.istft(Z2, SR, nperseg=1024, noverlap=768)
    return hp(y, 400)

status = {'lines': {}, 'missing': []}
for l in TL['lines']:
    eng = tts(l['text'], l['who'], os.path.join(TMP, f"l{l['id']}"))
    status['lines'][l['id']] = eng
    if not eng: status['missing'].append(l['id']); print('NO VOICE for line', l['id']); continue
    x = fit(os.path.join(TMP, f"l{l['id']}.wav"), l['t1'] - l['t0'])
    x = hp(x, 90); x = np.tanh(x * 1.6)
    if l['who'] == 'W':
        x = whisperize(x); x = x / (np.max(np.abs(x)) + 1e-9) * 0.7; add('voice', x, l['t0'], 0.9, -0.3, 0.6, 1.4)
    else:
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.8; add('voice', x, l['t0'], 1.0, 0.0, 0.18 if l['who'] == 'N' else 0.1, 0.7)
status['engines'] = sorted(set(v for v in status['lines'].values() if v))
json.dump(status, open(os.path.join(OUT, 'voice_status.json'), 'w'), indent=1)

# ---------------- duck, gate, master ----------------
vm = np.abs(buses['voice']).mean(1)
env = lp(vm, 6) if vm.any() else vm
duck = 1 - 0.45 * np.clip(np.abs(env)/0.15, 0, 1)
gate = np.ones(N)
for a, b in TL['silence']:
    i, j = int(a*SR), int(b*SR); gate[i:j] = 0
    fl = int(0.03*SR); gate[max(0, i-fl):i] = np.minimum(gate[max(0, i-fl):i], np.linspace(1, 0, i - max(0, i-fl)))
mix = (buses['voice'] + (buses['sfx'] * 0.85 * (1 - 0.2*(1-duck))[:, None] + buses['music'] * 0.8 * duck[:, None]) * gate[:, None])
mix = np.tanh(mix * 1.1); mix /= max(1e-9, np.max(np.abs(mix))) / 0.95
wavfile.write(os.path.join(OUT, 'mix.wav'), SR, mix.astype(np.float32))

def ts(x):
    ms = int(round(x*1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
with open(os.path.join(HERE, 'subtitles_id.srt'), 'w', encoding='utf-8') as f:
    for i, l in enumerate(TL['lines'], 1): f.write(f"{i}\n{ts(l['t0'])} --> {ts(l['t1'])}\n{l['text']}\n\n")
print('mix.wav written; voice engines:', status['engines'], 'missing:', status['missing'])
if status['missing']: sys.exit(3)
