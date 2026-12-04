#!/usr/bin/env python3
"""Mix dialog manual (vo/l1.wav..l6.wav) + musik otomatis + efek suara. Tidak ada TTS.
SYNTH_SFX=0 mematikan efek suara.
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

def find_vo(name):
    """Cari di vo/; huruf besar/kecil diabaikan (L1.wav = l1.wav)."""
    d = os.path.join(HERE, 'vo')
    hit = [f for f in os.listdir(d) if f.lower() == name]
    if len(hit) > 1:
        sys.exit(f'ERROR: ada lebih dari satu file untuk {name}: {hit}')
    return os.path.join(d, hit[0]) if hit else None

def tighten(x, keep=.25):
    """Pendekkan jeda hening panjang menjadi 'keep' detik. Kata tidak dipotong."""
    hop = SR // 100
    quiet = [np.abs(x[i:i + hop]).max() < .02 for i in range(0, len(x), hop)]
    out, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j] == quiet[i]:
            j += 1
        part = x[i * hop:j * hop]
        if quiet[i] and len(part) > keep * SR:
            h = int(keep * SR / 2); part = np.concatenate([part[:h], part[-h:]])
        out.append(part); i = j
    return np.concatenate(out)

def voices():
    paths = {l['id']: find_vo(l['id'] + '.wav') for l in TL['lines']}
    missing = [i + '.wav' for i, p in paths.items() if not p]
    if missing:
        sys.exit('ERROR: audio belum ada di vo/: ' + ', '.join(missing))
    out, errors = [], []
    for l in TL['lines']:
        x = trim(load(paths[l['id']]))
        slot, dur = l['max'] - l['t'], len(x) / SR
        if dur > slot:
            x = tighten(x); dur = len(x) / SR
            print(f"{l['id']}: jeda dirapikan -> {dur:.2f}s (slot {slot:.2f}s)")
        if dur > slot:
            f = dur / slot
            if f > 1.25:
                errors.append(f"{l['id']} {dur:.2f}s, slot {slot:.2f}s (perlu {f:.2f}x)"); continue
            with tempfile.TemporaryDirectory() as d:
                a = os.path.join(d, 'a.wav'); b = os.path.join(d, 'b.wav')
                wavfile.write(a, SR, x)
                subprocess.check_call(['ffmpeg', '-v', 'error', '-i', a, '-af', f'atempo={f + .005:.4f}', '-c:a', 'pcm_f32le', b])
                x = wavfile.read(b)[1][:int(slot * SR)]
            print(f"{l['id']}: dipercepat {f:.2f}x")
        out.append((l, x))
    if errors:
        sys.exit('ERROR: suara terlalu panjang, buat ulang lebih cepat: ' + '; '.join(errors))
    return out

def music():
    """Musik latar orisinal, disintesis dari kode (D minor, suasana misteri)."""
    t = np.arange(N) / SR
    bus = np.zeros(N)
    def note(at, dur, midi, amp, attack, decay=0.0):
        i = int(at * SR); n = min(int(dur * SR), N - i); u = np.arange(n) / SR
        f = 440 * 2 ** ((midi - 69) / 12)
        w = np.sin(2*np.pi*f*u) + .5*np.sin(2*np.pi*f*1.004*u) + .18*np.sin(4*np.pi*f*u)
        env = np.minimum(1, u / attack) * np.minimum(1, (dur - u) / min(1.5, dur / 2)) * np.exp(-decay * u)
        bus[i:i + n] += amp * w * env
    # pad akor per bagian cerita
    for a, b, chord in [(0, 7, (50, 57, 65)), (7, 15, (46, 53, 62)), (15, 23, (43, 50, 58, 61)),
                        (23, 26.5, (45, 52, 61)), (27.3, 32, (38, 44, 51)), (32, 39.35, (50, 57, 65, 68))]:
        for m in chord:
            note(a, b - a + .4, m, .2, 1.2)
    # nada lonceng jarang
    for at, m in [(1, 74), (3.4, 77), (5.8, 76), (8, 74), (11, 70), (13.5, 69), (16, 73), (18.5, 74),
                  (21, 68), (24, 69), (35, 74), (36.6, 77), (38.2, 73)]:
        note(at, 2.5, m, .22, .01, 1.8)
    # denyut tegang
    for a, b, step in [(15, 23, .8), (28, 32, .5), (32, 34.6, .32)]:
        for at in np.arange(a, b, step):
            note(at, .35, 38, .7, .01, 9)
    bus *= np.clip((39.35 - t) / .05, 0, 1) * np.minimum(1, t / 1.0)
    return (bus * (.035 / np.sqrt(np.mean(bus**2)))).astype(np.float32)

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
    # ducking: mulai turun 0,2 dtk sebelum dialog, naik lagi setelahnya
    k = int(.2 * SR)
    wide = (np.convolve(gate, np.ones(2 * k) / (2 * k), 'same') > 0).astype(float)
    talk = np.convolve(wide, np.ones(k) / k, 'same')
    back = music() * (1 - .65 * talk)
    if os.environ.get('SYNTH_SFX', '1') != '0':
        back = back + sfx() * (1 - .5 * talk)
    mix = voice + back
    mix[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))
    mix *= min(1.0, .95 / np.abs(mix).max())
    during = gate > 0
    gap = 20 * np.log10(np.sqrt(np.mean(voice[during]**2)) / np.sqrt(np.mean(back[during]**2)))
    print(f'dialog lebih keras {gap:.1f} dB dari musik+efek')
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    wavfile.write(os.path.join(HERE, 'out', 'mix.wav'), SR, (mix * 32767).astype(np.int16))
    print('out/mix.wav OK')
