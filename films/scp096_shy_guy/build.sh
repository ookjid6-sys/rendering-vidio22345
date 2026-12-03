#!/bin/sh
set -e

# LEMO OPUSCAR — SCP-096 "The Shy Guy" · 40 s · 1080x1920 · 30 fps
# Audio narasi/dialog = file WAV manual dari Google AI Studio di vo/<id>.wav (TTS otomatis dimatikan).

HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB

PY="$LIB/.venv/bin/python"
[ -x "$PY" ] || PY=python3

OUT="$HERE/out"
mkdir -p "$OUT" "$HERE/vo" "$HERE/music"

cd "$LIB"

echo "=== PREFLIGHT (timeline, durasi, file, audio) ==="
node "$HERE/preflight.mjs" --audio

echo "=== EXPORTING TIMELINE ==="
node "$HERE/export-timeline.mjs"

echo "=== FIXING WAV HEADERS ==="
"$PY" - "$HERE/vo" <<'PYEOF'
import sys, glob, struct, os
for p in glob.glob(os.path.join(sys.argv[1], "*.wav")):
    with open(p, "r+b") as f:
        h = f.read(64)
        if h[:4] != b"RIFF" or h[8:12] != b"WAVE":
            raise ValueError("Bukan WAV valid: " + p)
        pos = h.find(b"fmt ")
        if pos < 0:
            raise ValueError("Chunk fmt tidak ditemukan: " + p)
        fmt = struct.unpack_from("<H", h, pos + 8)[0]
        rate = struct.unpack_from("<I", h, pos + 12)[0]
        align = struct.unpack_from("<H", h, pos + 20)[0]
        if fmt != 1:
            raise ValueError("WAV bukan PCM: " + p)
        f.seek(pos + 16)
        f.write(struct.pack("<I", rate * align))
        print(os.path.basename(p), "OK")
PYEOF

echo "=== GENERATING AUDIO CUES ==="
"$PY" "$HERE/tools.py" cues "$HERE"

echo "=== MIXING VOICE, MUSIC AND SFX ==="
"$PY" "$HERE/tools.py" mix "$HERE"

echo "=== RENDERING VIDEO ==="
node core/render/video.mjs "$HERE" \
  --fps 30 \
  --workers 3 \
  --size 1080x1920 \
  --out "$OUT/video.mp4"

echo "=== MUXING FINAL VIDEO ==="
sh core/render/mux.sh \
  "$OUT/video.mp4" \
  "$OUT/mix.wav" \
  "$OUT/final.mp4" \
  30

echo "=== BUILD COMPLETE ==="
ls -lh "$OUT/final.mp4"
