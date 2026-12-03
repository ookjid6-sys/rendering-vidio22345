#!/usr/bin/env python3
"""SCP-096 audio build. Timeline comes from index.html. Needs numpy+scipy+ffmpeg. Voice: edge-tts id-ID (espeak-ng fallback)."""
import json, re, os, math, subprocess, shutil, sys, asyncio
import numpy as np
from scipy import signal
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); TMP = os.path.join(OUT, 'voice'); os.makedirs(TMP, exist_ok=True)
html = open(os.path.join(HERE, 'index.html'), encoding='utf-8').read()
TL = json.loads(re.search(r'<script[^>]*id="tl"[^>]*>(.*?)</script>', html, re.S).group(1))
SR = 44100; DUR = TL['dur']; N = int(DUR * SR); BLK = TL['blackAt']
rng = np.random.default_rng(11)
def hf(n):
    s = math.sin(n * 127.1 + 311.7) * 43758.5453; return s - math.floor(s)
def smooth(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def tab(T, t):
    if t <= T[0][0]: return T[0][1:]
    for i in range(1, len(T)):
        if t <= T[i][0]:
            u = smooth((t-T[i-1][0])/(T[i][0]-T[i-1][0])); return [a+(b-a)*u for a, b in zip(T[i-1][1:], T[i][1:])]
    return T[-1][1:]
def tarr(d): return np.arange(int(d*SR))/SR
def noise(d): return rng.standard_normal(int(d*SR))
def bp(x, lo, hi): return signal.sosfilt(signal.butter(3, [lo, hi], btype='band', fs=SR, output='sos'), x)
def lp(x, fc): return signal.sosfilt(signal.butter(3, fc, btype='low', fs=SR, output='sos'), x)
def hp(x, fc): return signal.sosfilt(signal.butter(3, fc, btype='high', fs=SR, output='sos'), x)
buses = {k: np.zeros((N, 2)) for k in ('voice', 'sfx', 'music')}
def ir(tau, d=2.0):
    n = int(d*SR); e = np.exp(-np.arange(n)/(tau*SR)); return np.stack([rng.standard_normal(n)*e, rng.standard_normal(n)*e], 1)*0.05
def add(bus, sig, t, gain=1.0, pan=0.0, rev=0.0, rtau=0.8):
    sig = np.asarray(sig, float)*gain; l, r = math.cos((pan+1)*math.pi/4), math.sin((pan+1)*math.pi/4)
    st = np.stack([sig*l, sig*r], 1)
    if rev > 0:
        h = ir(rtau); w = np.stack([signal.fftconvolve(sig, h[:, 0]), signal.fftconvolve(sig, h[:, 1])], 1)*rev
        f = np.zeros((max(len(st), len(w)), 2)); f[:len(st)] += st; f[:len(w)] += w; st = f
    i = int(t*SR)
    if i >= N or i < 0: return
    j = min(N, i+len(st)); buses[bus][i:j] += st[:j-i]
# ---- sfx ----
def thump(d, f0, f1, tau):
    t = tarr(d); return np.sin(2*np.pi*(f1*t + (f0-f1)*(1-np.exp(-30*t))/30)) * np.exp(-t/tau)
def s_step(run=False):
    d = 0.3; t = tarr(d)
    if run: return thump(d, 90, 50, 0.07)*1.0 + bp(noise(d), 700, 3500)*np.exp(-t/0.02)*0.6
    return thump(d, 80, 55, 0.05)*0.8 + bp(noise(d), 900, 3800)*np.exp(-t/0.012)*0.5
def s_bare():
    d = 0.3; t = tarr(d); return thump(d, 70, 40, 0.09)*1.0 + bp(noise(d), 300, 1500)*np.exp(-t/0.05)*0.7
def s_drip():
    d = 0.4; t = tarr(d); f = 1400+900*np.exp(-t/0.02); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.05)*0.4
def s_creak(d=4.0):
    t = tarr(d); f = 180+150*(0.5+0.5*np.sin(2*np.pi*0.5*t))+25*np.sin(2*np.pi*9*t)
    x = signal.sawtooth(2*np.pi*np.cumsum(f)/SR)*(0.65+0.35*np.sign(np.sin(2*np.pi*11*t)))
    return bp(x, 300, 2600)*np.sin(np.pi*t/d)**1.2*0.5
def s_slam(d=1.6):
    t = tarr(d); return lp(noise(d), 2200)*np.exp(-t/0.1)*1.2 + thump(d, 70, 40, 0.3)*1.1 + bp(noise(d), 200, 900)*np.exp(-t/0.6)*0.3
def s_bang():
    d = 1.2; t = tarr(d); return thump(d, 90, 45, 0.15)*1.2 + bp(noise(d), 150, 1200)*np.exp(-t/0.12)*0.9 + bp(noise(d), 1500, 5000)*np.exp(-t/0.3)*0.25
def s_rattle():
    d = 0.35; t = tarr(d); return bp(noise(d), 1500, 6000)*np.exp(-t/0.06)*(0.5+0.5*np.sign(np.sin(2*np.pi*40*t)))*0.5
def s_crash():
    d = 2.5; t = tarr(d); return noise(d)*np.exp(-t/0.35)*0.9 + thump(d, 60, 35, 0.6)*1.2 + bp(noise(d), 2000, 8000)*np.exp(-t/0.8)*0.5
def s_sob():
    d = 0.9; t = tarr(d); f = 230-60*t+10*np.sin(2*np.pi*6*t)
    v = signal.sawtooth(2*np.pi*np.cumsum(f)/SR)*0.5; v = bp(v, 300, 1400)+0.3*bp(noise(d), 800, 3000)
    return v*np.sin(np.pi*np.clip(t/d, 0, 1))**1.5*0.5
def s_pant():
    d = 0.5; t = tarr(d); return bp(noise(d), 500, 3000)*np.sin(np.pi*t/d)**2*0.35
def s_beat():
    d = 0.6; t = tarr(d); return thump(d, 60, 48, 0.09) + np.roll(thump(d, 55, 42, 0.08), int(0.22*SR))*0.6
def s_flash():
    return bp(noise(0.1), 3000, 9000)*np.exp(-tarr(0.1)/0.02)*0.8
def s_whine(d=1.0):
    t = tarr(d); f = 1800+5200*t/d; return np.sin(2*np.pi*np.cumsum(f)/SR)*(t/d)*0.25
def s_static(d=1.0): return bp(noise(d), 500, 12000)*0.5*(0.5+0.5*np.sign(np.sin(2*np.pi*23*tarr(d))))
def scream(d, harsh=1.0, glide=(500, 1100)):
    t = tarr(d); wob = 1+0.06*np.sin(2*np.pi*7*t)+0.03*np.sin(2*np.pi*17*t+1)
    f = (glide[0]+(glide[1]-glide[0])*np.clip(t/(d*0.5), 0, 1)**0.7)*wob
    ph = 2*np.pi*np.cumsum(f)/SR
    v = sum(signal.sawtooth(ph*(1+dt))*a for dt, a in ((0, 1), (0.007, .7), (-0.009, .7), (0.5, .4)))/2.8
    v = v*(1+0.5*np.sin(2*np.pi*55*t)); v = np.tanh(v*3*harsh)
    f1 = bp(v, 700, 1300)+0.6*bp(v, 1800, 3200)+0.5*bp(noise(d), 2500, 8000)*0.5
    env = np.minimum(1, t/0.03)*np.minimum(1, (d-t)/min(0.8, d/2))
    return f1*env*0.9
# ---- events ----
K = TL['man']
def manz(t):
    i = 0
    while i < len(K)-2 and t > K[i+1][0]: i += 1
    a, b = K[i], K[i+1]; u = min(1, max(0, (t-a[0])/(b[0]-a[0]))); return a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u
dt = 1/60; cum = 0.0; px, pz = manz(0); nxt = 0.62
for i in range(int(BLK/dt)):
    t = i*dt; x, z = manz(t); step = math.hypot(x-px, z-pz); cum += step; px, pz = x, z
    spd = step/dt; run = spd > 3
    if cum >= nxt and spd > 0.3:
        add('sfx', s_step(run), t, 0.9 if run else 0.45, 0.0, 0.2, 0.6); nxt = cum + (1.5 if run else 0.62)
    elif spd <= 0.3: nxt = cum + 0.3
for kind, a, b, gap in TL['loops']:
    t = a; n = 0
    while t < b:
        p = (t-a)/(b-a)
        if kind == 'sob': add('sfx', s_sob(), t, 0.5+0.5*p, -0.5, 0.35, 1.2); t += gap*(0.8+0.5*hf(n*3.1))
        elif kind == 'drip': add('sfx', s_drip(), t, 0.5, rng.uniform(-0.7, 0.7), 0.5, 1.4); t += gap*(0.6+1.6*hf(n*5.3))
        elif kind == 'bang': add('sfx', s_bang(), t, 0.7+0.5*p, 0.0, 0.3, 1.0); t += gap*(0.7+0.7*hf(n*2.7))
        elif kind == 'pant': add('sfx', s_pant(), t, 0.8, 0, 0.05); t += gap
        elif kind == 'rattle': add('sfx', s_rattle(), t, 0.7, 0.1, 0.2); t += gap*(0.4+1.2*hf(n*4.1))
        elif kind == 'sprint': add('sfx', s_bare(), t, 0.5+0.9*p, 0, 0.25, 0.9); t += gap
        n += 1
for kind, ts in TL['sfx']:
    if kind == 'slam': add('sfx', s_slam(), ts, 1.0, 0, 0.35, 1.2)
    elif kind == 'creak': add('sfx', s_creak(), ts, 0.7, 0.2, 0.3, 1.0)
    elif kind == 'flash':
        add('sfx', s_whine(1.0), ts-1.0, 0.7); add('sfx', s_flash(), ts, 1.0, 0, 0.2, 0.5)
    elif kind == 'static': add('sfx', s_static(3.0 if ts < 150 else 1.8), ts, 0.45)
    elif kind == 'scream': add('sfx', scream(9.0, 1.0, (450, 1000)), ts, 1.0, 0, 0.4, 1.3); add('sfx', thump(1.5, 60, 38, 0.6), ts, 1.2)
    elif kind == 'crash': add('sfx', s_crash(), ts, 1.2, 0, 0.35, 1.4)
    elif kind == 'wail': add('sfx', scream(10.9, 1.2, (700, 1300)), ts, 0.95, 0, 0.3, 1.0)
    elif kind == 'hit': add('sfx', s_crash(), ts, 1.2, 0, 0.1, 0.5)
for a, b in TL['heart']:
    t = a
    while t < b:
        p = smooth((t-a)/(b-a)); add('sfx', s_beat(), t, 0.3+0.5*p); t += 60/(62+66*p)
# ---- music ----
tt = np.arange(N)/SR
amp = np.interp(tt, [0, 40, 100, 125, 130, 157, 157.5, 162, 180], [0.12, 0.16, 0.22, 0.4, 0.3, 0.5, 0.05, 0.06, 0.06])
drone = np.sin(2*np.pi*49*tt)+0.8*np.sin(2*np.pi*49.9*tt)+0.5*np.sin(2*np.pi*73.4*tt+1)+0.35*np.sin(2*np.pi*98.7*tt)+0.5*bp(rng.standard_normal(N), 100, 380)
drone += 0.05*np.interp(tt, [0, 80, 125], [0, .3, 1])*np.sin(2*np.pi*1108*tt)*(1+np.sin(2*np.pi*0.11*tt))
buses['music'] += (drone*amp*0.35)[:, None]
for ts in [20, 48, 66, 84, 96, 108]:
    t = tarr(4.0)
    for f, p in ((415.3, .3), (440.0, -.3)): add('music', np.sin(2*np.pi*f*t+2*np.sin(2*np.pi*1.4*f*t)*np.exp(-t/0.5))*np.exp(-t/2.5), ts, 0.05, p, 0.5, 1.6)
r0, r1 = TL['riser']; d = r1-r0; t = tarr(d); f = 120*(2400/120)**(t/d)
add('music', (np.sin(2*np.pi*np.cumsum(f)/SR)*0.4+bp(noise(d), 400, 5000)*0.25)*(t/d)**2, r0, 0.5)
add('music', np.sin(2*np.pi*55*tarr(7.0))*np.exp(-tarr(7.0)/4)*0.25, 169.5, 0.4, 0, 0.3, 1.5)
room = lp(rng.standard_normal(N), 280)*0.035+np.sin(2*np.pi*50*tt)*0.008
buses['music'] += room[:, None]
# ---- voice ----
VOICES = {'N': ('id-ID-GadisNeural', '-4%', '-2Hz'), 'M': ('id-ID-ArdiNeural', '+0%', '+4Hz')}
def run(cmd): return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode == 0
def tts(text, who, base):
    voice, rate, pitch = VOICES[who]; mp3 = base+'.mp3'; wav = base+'.wav'
    try:
        import edge_tts
        async def go(): await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(mp3)
        asyncio.run(go())
        if os.path.getsize(mp3) > 1000 and run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-ar', '24000', '-ac', '1', wav]): return 'edge-tts'
    except Exception as e: print('edge-tts failed:', e)
    if shutil.which('edge-tts') and run(['edge-tts', '--voice', voice, '--rate='+rate, '--pitch='+pitch, '--text', text, '--write-media', mp3]) and run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mp3, '-ar', '24000', '-ac', '1', wav]): return 'edge-tts-cli'
    if shutil.which('espeak-ng') and run(['espeak-ng', '-v', 'id', '-s', '140', '-p', '35' if who == 'M' else '55', '-w', wav, text]): return 'espeak-ng'
    return None
def load(p):
    sr, x = wavfile.read(p); x = x.astype(float)/(32768 if x.dtype == np.int16 else 1)
    return (x.mean(1) if x.ndim > 1 else x), sr
def fit(wav, maxdur):
    x, sr = load(wav); dur = len(x)/sr
    if dur > maxdur:
        tempo = min(1.25, dur/maxdur); o = wav[:-4]+'_t.wav'
        if run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-filter:a', f'atempo={tempo:.3f}', o]): x, sr = load(o)
    x = x[:int(maxdur*sr)]; return signal.resample_poly(x, SR, sr) if sr != SR else x
status = {'lines': {}, 'missing': []}; L = TL['lines']
for i, l in enumerate(L):
    eng = tts(l['text'], l['who'], os.path.join(TMP, f"l{l['id']}")); status['lines'][l['id']] = eng
    if not eng: status['missing'].append(l['id']); continue
    nxt = L[i+1]['t0'] if i+1 < len(L) else DUR; maxd = max(l['t1']-l['t0'], min(nxt-0.2, l['t1']+1.2)-l['t0'])
    x = fit(os.path.join(TMP, f"l{l['id']}.wav"), maxd); x = hp(x, 80); x = np.tanh(x*1.4); x = x/(np.max(np.abs(x))+1e-9)*0.85
    add('voice', x, l['t0'], 1.0, 0.0, 0.1 if l['who'] == 'N' else 0.06, 0.6)
status['engines'] = sorted(set(v for v in status['lines'].values() if v))
json.dump(status, open(os.path.join(OUT, 'voice_status.json'), 'w'), indent=1)
# ---- master ----
vm = np.abs(buses['voice']).mean(1); env = lp(vm, 6) if vm.any() else vm
duck = 1-0.45*np.clip(np.abs(env)/0.15, 0, 1)
gate = np.ones(N)
for a, b in TL['silence']:
    i, j = int(a*SR), min(N, int(b*SR)); gate[i:j] = 0; fl = int(0.03*SR); lo = max(0, i-fl); gate[lo:i] = np.minimum(gate[lo:i], np.linspace(1, 0, i-lo))
mix = buses['voice']*gate[:, None] + (buses['sfx']*0.85*(1-0.2*(1-duck))[:, None] + buses['music']*0.8*duck[:, None])*gate[:, None]
mix = np.tanh(mix*1.1); mix /= max(1e-9, np.max(np.abs(mix)))/0.95
wavfile.write(os.path.join(OUT, 'mix.wav'), SR, mix.astype(np.float32))
def ts(x):
    ms = int(round(x*1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
with open(os.path.join(HERE, 'subtitles_id.srt'), 'w', encoding='utf-8') as f:
    for i, l in enumerate(L, 1): f.write(f"{i}\n{ts(l['t0'])} --> {ts(l['t1'])}\n{l['text']}\n\n")
print('voice engines:', status['engines'], 'missing:', status['missing'])
if status['missing']: sys.exit(3)
