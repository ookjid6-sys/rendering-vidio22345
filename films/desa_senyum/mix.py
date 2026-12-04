"""Ambience + SFX (synthesised) + your voice files -> out/mix.wav. No TTS."""
import os, json, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
TL = json.load(open(os.path.join(HERE, 'timeline.json'), encoding='utf-8'))
N = int(TL['dur'] * SR)
rng = np.random.default_rng(19)
fx = np.zeros(N); voice = np.zeros(N)
tt = lambda d: np.arange(int(d * SR)) / SR
def lp(x, w): return np.convolve(x, np.ones(w) / w, 'same')
def put(buf, x, t):
    i = int(t * SR); n = min(len(x), N - i)
    if n > 0: buf[i:i + n] += x[:n]
T = tt(TL['dur'])
bed = .05*np.sin(2*np.pi*43*T) + .035*np.sin(2*np.pi*64.7*T)*(1+np.sin(.7*T)) + .25*lp(rng.standard_normal(N), 90)
bed *= .6 + .6*np.clip((T-8)/19, 0, 1)
bed[(T > 26.75) & (T < 27)] = 0
bed[(T > 31.4) & (T < 32.4)] *= .1
for e in TL['ev']:
    k, t = e['type'], e['t']
    if k == 'knock':
        x = tt(.5); put(fx, (np.sin(2*np.pi*72*x)*.8 + lp(rng.standard_normal(len(x)), 25)*2)*np.exp(-x*14), t)
    elif k == 'steps':
        for i in range(e['n']):
            x = tt(.2); put(fx, lp(rng.standard_normal(len(x)), 18)*np.exp(-x*28)*1.1, t+i*e['dt'])
    elif k == 'swell':
        d = e['dur']; x = tt(d); put(fx, (np.sin(2*np.pi*(90*x+60*x*x))*.2 + lp(rng.standard_normal(len(x)), 6)*.5)*(x/d)**3, t)
    elif k == 'sting':
        x = tt(1.6); put(fx, sum(np.sin(2*np.pi*f*x) for f in (311, 329, 466, 493))*.11*np.exp(-x*2.5), t)
    elif k == 'power':
        x = tt(1.1); put(fx, np.sin(2*np.pi*(120*x-48*x*x))*np.exp(-x*2.5)*.6, t)
    elif k == 'zap':
        x = tt(.45); put(fx, (np.sign(np.sin(2*np.pi*55*x))*.15 + rng.standard_normal(len(x))*.2)*np.exp(-x*9), t)
    elif k == 'scream':
        x = tt(1.9); f = 520 + 260*x + 45*np.sin(2*np.pi*31*x)
        ph = 2*np.pi*np.cumsum(f)/SR
        s = np.tanh(3*(np.sin(ph)+np.sin(ph*1.414)+np.sin(ph*.5)))*.22 + rng.standard_normal(len(x))*.1
        put(fx, s*np.minimum(1, x*30)*np.minimum(1, (1.9-x)*3), t)
for l in TL['lines']:
    p = os.path.join(HERE, 'vo', l['id'] + '.wav')
    if not os.path.isfile(p): continue
    with open(p, 'rb') as fh, wave.open(fh) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768
    x = x[:len(x)//ch*ch].reshape(-1, ch).mean(1)
    if sr != SR: x = np.interp(np.arange(int(len(x)*SR/sr))*sr/SR, np.arange(len(x)), x)
    x *= .8 / max(np.abs(x).max(), 1e-6)
    if len(x)/SR > l['max'] - l['t']:
        print('WARNING: %s is %.1fs, slot is %.1fs (it may overlap the next shot)' % (l['id'], len(x)/SR, l['max']-l['t']))
    put(voice, x, l['t'])
env = np.clip(lp((np.abs(voice) > .02).astype(float), SR//4)*1.5, 0, 1)
m = voice + (bed + fx*.8)*(1 - .6*env)
m *= np.minimum(1, (TL['dur']-T)*4)
m = np.tanh(m); m *= .9 / max(np.abs(m).max(), 1e-6)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
with wave.open(os.path.join(HERE, 'out', 'mix.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.repeat((m*32767).astype('<i2')[:, None], 2, 1).tobytes())
print('mix.wav OK')
