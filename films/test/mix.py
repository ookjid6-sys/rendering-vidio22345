import os
import json
import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import resample_poly
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))

VOICE_DIR = os.path.join(HERE, "vo")
TIMELINE_FILE = os.path.join(HERE, "timeline.json")
MUSIC_FILE = os.path.join(HERE, "music", "score.wav")
OUTPUT_FILE = os.path.join(HERE, "out", "mix.wav")

SR = 24000

# Load timeline
with open(TIMELINE_FILE, "r", encoding="utf-8") as f:
    timeline = json.load(f)

lines = timeline.get("lines", [])
duration = float(timeline["dur"])
total_samples = int(duration * SR)

voice_mix = np.zeros((total_samples, 2), dtype=np.float32)
voice_active = np.zeros(total_samples, dtype=np.float32)

# Process every dialogue line
for line in lines:
    voice_id = line["id"]
    voice_path = os.path.join(VOICE_DIR, voice_id + ".wav")

    if not os.path.isfile(voice_path):
        raise FileNotFoundError(
            f"Audio dialog belum tersedia: {voice_path}"
        )

    audio, sample_rate = sf.read(voice_path, dtype="float32")

    if audio.ndim == 2:
        audio = audio.mean(axis=1)

    if sample_rate != SR:
        divisor = gcd(sample_rate, SR)
        audio = resample_poly(
            audio,
            SR // divisor,
            sample_rate // divisor
        )

    start = int(float(line["t"]) * SR)

    if start >= total_samples:
        continue

    end = min(total_samples, start + len(audio))
    audio = audio[:end - start]

    voice_mix[start:end, 0] += audio * 0.75
    voice_mix[start:end, 1] += audio * 0.75

    voice_active[start:end] = 1.0

# Load background music if available
music_mix = np.zeros((total_samples, 2), dtype=np.float32)

if os.path.isfile(MUSIC_FILE):
    music, music_sr = sf.read(MUSIC_FILE, dtype="float32")

    if music.ndim == 1:
        music = np.column_stack((music, music))

    elif music.shape[1] > 2:
        music = music[:, :2]

    if music_sr != SR:
        divisor = gcd(music_sr, SR)
        music = resample_poly(
            music.T,
            SR // divisor,
            music_sr // divisor,
            axis=0
        ).T

    if len(music) > 0:
        if len(music) < total_samples:
            repeats = int(np.ceil(total_samples / len(music)))
            music = np.tile(music, (repeats, 1))

        music = music[:total_samples]

        duck = uniform_filter1d(
            voice_active,
            size=max(1, int(0.35 * SR))
        )

        music_gain = 0.30 * (1.0 - 0.60 * duck)
        music_mix = music * music_gain[:, None]

# Combine audio
final_mix = voice_mix + music_mix

peak = np.max(np.abs(final_mix))

if peak > 0.95:
    final_mix *= 0.95 / peak

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

sf.write(OUTPUT_FILE, final_mix, SR)

print("Audio mixing completed:", OUTPUT_FILE)
print("Duration:", duration, "seconds")
print("Voice lines:", len(lines))
