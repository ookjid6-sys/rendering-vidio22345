#!/bin/sh
set -e

# LEMO OPUSCAR — 3D CARTOON BUILD

HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB

PY="$LIB/.venv/bin/python"
[ -x "$PY" ] || PY=python3

OUT="$HERE/out"
mkdir -p "$OUT/voice"

cd "$LIB"

echo "=== GENERATING VOICE LINES ==="
"$PY" "$HERE/tools.py" lines "$HERE"

echo "=== GENERATING VOICE ==="
if ! "$PY" core/tts/tts.py "$HERE/voice_lines.json" "$OUT/voice"; then
  echo "TTS failed, using Kokoro fallback"
  "$PY" "$HERE/tools.py" tts "$HERE"
fi

echo "=== GENERATING CUES ==="
if ! "$PY" "$HERE/tools.py" cues "$HERE"; then
  "$PY" "$HERE/tools.py" tts "$HERE"
  "$PY" "$HERE/tools.py" cues "$HERE"
fi

echo "=== RENDERING VIDEO ==="
node core/render/video.mjs "$HERE" \
  --fps 30 \
  --workers 3 \
  --out "$OUT/video.mp4"

echo "=== MIXING AUDIO ==="
"$PY" "$HERE/tools.py" mix "$HERE"

echo "=== MUXING FINAL VIDEO ==="
sh core/render/mux.sh \
  "$OUT/video.mp4" \
  "$OUT/mix.wav" \
  "$OUT/final.mp4" \
  30

echo "=== BUILD COMPLETE ==="
ls -lh "$OUT/final.mp4"
