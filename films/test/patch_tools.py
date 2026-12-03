#!/usr/bin/env python3
"""
One-time patcher for the existing Lemo Opuscar tools.py.

Run this file in the same folder as tools.py:
    python patch_tools.py

It preserves the original music, SFX, voice bus, reverb, ducking and mixer code.
It only changes the voice folder, exact WAV lookup, and disables Kokoro TTS.
"""
from pathlib import Path
import re
import shutil
import sys

target = Path(__file__).with_name("tools.py")
if not target.is_file():
    print("ERROR: tools.py tidak ditemukan di folder yang sama.")
    sys.exit(1)

source = target.read_text(encoding="utf-8")

old_voice_dir = "VOICE_DIR = os.path.join(HERE, 'out', 'voice')\nos.makedirs(VOICE_DIR, exist_ok=True)"
new_voice_dir = "VOICE_DIR = os.path.join(HERE, 'vo')\nos.makedirs(VOICE_DIR, exist_ok=True)"

if old_voice_dir in source:
    source = source.replace(old_voice_dir, new_voice_dir, 1)
elif new_voice_dir not in source:
    print("ERROR: Baris VOICE_DIR tidak dikenali. File tidak diubah.")
    sys.exit(1)

old_find = """def find_wav(i):
    c = sorted(glob.glob(os.path.join(VOICE_DIR, '**', '*%s*.wav' % i), recursive=True))
    return c[0] if c else None"""
new_find = """def find_wav(i):
    # Satu ID dialog = satu file WAV dengan nama yang persis sama.
    p = os.path.join(VOICE_DIR, str(i) + '.wav')
    return p if os.path.isfile(p) else None"""

if old_find in source:
    source = source.replace(old_find, new_find, 1)
elif new_find not in source:
    print("ERROR: Fungsi find_wav tidak dikenali. File tidak diubah.")
    sys.exit(1)

# Replace the old Kokoro block, stopping immediately before the cues block.
tts_pattern = re.compile(
    r"if CMD == 'tts':\n.*?(?=\nif CMD == 'cues':)",
    re.S
)
tts_replacement = """if CMD == 'tts':
    print('TTS dinonaktifkan. Gunakan audio WAV manual dari Google AI Studio.')
    sys.exit(1)
"""
if tts_pattern.search(source):
    source = tts_pattern.sub(tts_replacement.rstrip(), source, count=1)
elif "TTS dinonaktifkan. Gunakan audio WAV manual dari Google AI Studio." not in source:
    print("ERROR: Blok TTS tidak ditemukan. File tidak diubah.")
    sys.exit(1)

# Verify key parts remain before writing.
required = [
    "if CMD == 'cues':",
    "def synth_event(e):",
    "for e in TL['ev']:",
    "def reverb(",
    "mix = voice * 1.0 + mus * 0.55 + sf * 0.55 + bd * 0.5",
    "out', 'mix.wav"
]
missing = [item for item in required if item not in source]
if missing:
    print("ERROR: Pemeriksaan gagal; file asli tidak diubah.")
    print("Bagian yang tidak ditemukan:", missing)
    sys.exit(1)

backup = target.with_suffix(".py.backup")
if not backup.exists():
    shutil.copy2(target, backup)

target.write_text(source, encoding="utf-8")
print("BERHASIL: tools.py sudah diperbarui.")
print("Backup asli:", backup.name)
print("Audio manual dibaca dari folder vo/ dengan nama ID persis, contoh l1.wav.")
print("Musik, SFX, voice bus, reverb, ducking, dan mixer asli dipertahankan.")
