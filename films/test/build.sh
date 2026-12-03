#!/bin/sh
set -e

# LEMO OPUSCAR — MANUAL VOICE + 3D CARTOON

HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB

PY="$LIB/.venv/bin/python"
[ -x "$PY" ] || PY=python3

OUT="$HERE/out"
mkdir -p "$OUT" "$HERE/vo" "$HERE/music"

cd "$LIB"

echo "=== EXPORTING TIMELINE ==="
node "$HERE/export-timeline.mjs"

echo "=== CHECKING MANUAL VOICE FILES ==="
for f in "$HERE"/vo/*.wav; do
    [ -f "$f" ] || {
        echo "ERROR: Belum ada audio WAV di folder vo/"
        exit 1
    }
done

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
