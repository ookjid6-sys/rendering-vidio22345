#!/usr/bin/env python3
"""Mix audio manual (vo/l1.wav..l6.wav). Tidak ada TTS.
Opsional: music/bgm.wav. SYNTH_SFX=1 menambah efek suara sintetis (default mati).
  python3 mix.py cues  -> cek WAV, tulis cues.js
  python3 mix.py mix   -> out/mix.wav"""
import os, sys, json, subprocess, tempfile
import numpy as np
from scipy.io import wavfile
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
TL = json.load(open(os.path.join(HERE, 'timeline.json')))
N = int(TL['dur'] * SR)

def load(path):
    """Baca WAV apa pun lewat ffmpeg -> float32 mono 48 kHz."""
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'a.wav')
        subprocess.check_call(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_f32le', out])
        return wavfile.read(out)[1].astype(np.float32)

def trim(x):
    i = np.where(np.abs(x) > 0.008)[0]
    if not len(i):
        sys.exit('ERROR: ada file suara yang isinya hening')
    return x[max(0, i[0] - int(.03 * SR)):i[-1] + int(.1 * SR)]

def voices():
    missing = [l['id'] + '.wav' for l in TL['lines'] if not os.path.isfile(os.path.join(HERE, 'vo', l['id'] + '.wav'))]
    if missing:
        sys.exit('ERROR: audio belum ada di vo/: ' + ', '.join(missing))
    out = []
    for l in TL['lines']:
        x = trim(load(os.path.join(HERE, 'vo', l['id'] + '.wav')))
        slot, dur = l['max'] - l['t'], len(x) / SR
        if dur > slot:
            f = dur / slot
            if f > 1.25:
                sys.exit(f"ERROR: {l['id']} {dur:.2f}s, slot {slot:.2f}s. Buat ulang lebih cepat/pendek.")
            with tempfile.TemporaryDirectory() as d:
                a = os.path.join(d, 'a.wav'); b = os.path.join(d, 'b.wav')
                wavfile.write(a, SR, x)
                subprocess.check_call(['ffmpeg', '-v', 'error', '-i', a, '-af', f'atempo={f + .005:.4f}', '-c:a', 'pcm_f32le', b])
                x = wavfile.read(b)[1][:int(slot * SR)]
            print(f"{l['id']}: dipercepat {f:.2f}x")
        out.append((l, x))
    return out

def sfx():
    rng = np.random.default_rng(7)
    bus = np.zeros(N, np.float32)
    def band(n, lo, hi):
        return signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.standard_normal(n))
    def put(t, x):
        i = int(t * SR); x = x[:N - i]; bus[i:i + len(x)] += x.astype(np.float32)
    def env(n, a=.05):
        k = max(1, int(a * SR)); e = np.ones(n); e[:k] = np.linspace(0, 1, k); e[-k:] *= np.linspace(1, 0, k); return e
    t = np.arange(N) / SR
    bus += (.018 * np.sin(2*np.pi*55*t) + .01 * np.sin(2*np.pi*82.5*t)).astype(np.float32)
    for e in TL['ev']:
        k, at, d = e['type'], e['t'], e.get('dur', 1.0)
        n = int(d * SR); tt = np.arange(n) / SR
        if k in ('train', 'rumble'):
            put(at, band(n, 30, 260) * env(n, .8) * (.25 if k == 'train' else .08))
        elif k == 'steps':
            for i in range(e['n']):
                m = int(.12 * SR); put(at + i * e['dt'], band(m, 80, 1200) * np.exp(-np.arange(m) / SR * 40) * .25)
        elif k in ('flicker', 'blackout'):
            put(at, band(n, 900, 5000) * env(n, .01) * np.sign(np.sin(2*np.pi*19*tt)).clip(0) * .08)
        elif k == 'sting':
            m = int(min(1.4, TL['dur'] - at) * SR); u = np.arange(m) / SR
            put(at, sum(np.sin(2*np.pi*f*u) for f in (65, 69, 523, 554)) * np.exp(-u * 3) * env(m, .005) * .07)
        elif k == 'door':
            m = int(.7 * SR); put(at, band(m, 600, 4000) * env(m, .2) * .12)
    return bus

if __name__ == '__main__':
    v = voices()
    if sys.argv[1:] == ['cues']:
        cues = {l['id']: round(len(x) / SR, 3) for l, x in v}
        open(os.path.join(HERE, 'cues.js'), 'w').write('window.CUES=' + json.dumps(cues) + ';\n')
        print('cues.js:', cues); sys.exit(0)
    voice = np.zeros(N, np.float32); gate = np.zeros(N, np.float32)
    for l, x in v:
        x = x * min(.12 / (np.sqrt(np.mean(x**2)) + 1e-9), .9 / (np.abs(x).max() + 1e-9))
        i = int(l['t'] * SR); x = x[:N - i]
        voice[i:i + len(x)] += x; gate[i:i + len(x)] = 1
    duck = 1 - .6 * np.convolve(gate, np.ones(SR // 4) / (SR // 4), 'same')
    back = np.zeros(N, np.float32)
    bgm = os.path.join(HERE, 'music', 'bgm.wav')
    if os.path.isfile(bgm):
        m = np.resize(load(bgm), N); back += m * (.05 / (np.sqrt(np.mean(m**2)) + 1e-9))
    if os.environ.get('SYNTH_SFX') == '1':
        back += sfx()
    mix = voice + back * duck
    mix[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
    mix = np.clip(mix, -.95, .95)
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
    print('out/mix.wav OK')
