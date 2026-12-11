import os
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "score.wav")

SAMPLE_RATE = 24000
DURATION = 20

t = np.arange(SAMPLE_RATE * DURATION) / SAMPLE_RATE

# Simple ambient musical bed
frequencies = [130.81, 164.81, 196.00]
music = sum(
    0.08 * np.sin(2 * np.pi * freq * t)
    for freq in frequencies
)

# Gentle fade in and fade out
fade = np.ones_like(t)
fade[:SAMPLE_RATE * 2] = np.linspace(0, 1, SAMPLE_RATE * 2)
fade[-SAMPLE_RATE * 3:] = np.linspace(1, 0, SAMPLE_RATE * 3)

music *= fade

sf.write(OUT, music, SAMPLE_RATE)
print(f"Music generated: {OUT}")
