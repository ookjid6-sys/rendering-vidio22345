import os
import json
import numpy as np
import soundfile as sf
import librosa

from scipy.ndimage import uniform_filter1d
from core.audio.sfx import SR

HERE = os.path.dirname(os.path.abspath(__file__))

VOICE_DIR = os.path.join(HERE, "vo")
LINES_FILE = os.path.join(VOICE_DIR, "lines.json")
MUSIC_FILE = os.path.join(HERE, "music", "score.wav")
EVENTS_FILE = os.path.join(HERE, "events.json")
OUTPUT_FILE = os.path.join(HERE, "out", "mix.wav")

# Load narration and character dialogue
with open(LINES_FILE, "r", encoding="utf-8") as f:
    lines = json.load(f)

# Determine video duration
with open(EVENTS_FILE, "r", encoding="utf-8") as f:
    events = json.load(f)

duration = float(events["dur"]) + 1.0
total_samples = int(duration * SR)

voice_mix = np.zeros((total_samples, 2), dtype=np.float32)
voice_active = np.zeros(total_samples, dtype=np.float32)

# Place every generated voice clip on the timeline
for line in lines:
    voice_path = os.path.join(
        VOICE_DIR, line["id"] + ".wav"
    )

    if not os.path.exists(voice_path):
        raise FileNotFoundError(
            f"Voice file missing: {voice_path}"
        )

    audio, sample_rate = sf.read(voice_path)

    if audio.ndim == 2:
        audio = audio.mean(axis=1)

    if sample_rate != SR:
        audio = librosa.resample(
            audio,
            orig_sr=sample_rate,
            target_sr=SR
        )

    start = int(float(line["t"]) * SR)
    end = min(total_samples, start + len(audio))

    if start >= total_samples:
        continue

    audio = audio[:end - start]

    voice_mix[start:end, 0] += audio * 0.75
    voice_mix[start:end, 1] += audio * 0.75

    voice_active[start:end] = 1.0

# Load generated background music
if os.path.exists(MUSIC_FILE):
    music, music_sr = sf.read(MUSIC_FILE)

    if music.ndim == 1:
        music = np.column_stack((music, music))

    if music_sr != SR:
        music = librosa.resample(
            music.T,
            orig_sr=music_sr,
            target_sr=SR
        ).T

    if len(music) < total_samples:
        music = np.pad(
            music,
            ((0, total_samples - len(music)), (0, 0))
        )
    else:
        music = music[:total_samples]

    # Lower music while narration or dialogue is active
    duck = uniform_filter1d(
        voice_active,
        size=max(1, int(0.35 * SR))
    )

    music_gain = 0.30 * (1.0 - 0.60 * duck)
    music_mix = music * music_gain[:, None]

else:
    print("WARNING: No BGM found. Rendering voice only.")
    music_mix = np.zeros_like(voice_mix)

# Combine voice and background music
final_mix = voice_mix + music_mix

# Prevent clipping
peak = np.max(np.abs(final_mix))

if peak > 0.95:
    final_mix *= 0.95 / peak

# Save final audio
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

sf.write(
    OUTPUT_FILE,
    final_mix.astype(np.float32),
    SR
)

print("Audio mixing completed:", OUTPUT_FILE)
