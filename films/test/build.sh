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

# 1. Generate voice lines
"$PY" "$HERE/tools.py" lines "$HERE"

# 2. Generate voice
if ! "$PY" core/tts/tts.py "$HERE/voice_lines.json" "$OUT/voice"; then
  echo "TTS failed: using Kokoro fallback"
  "$PY" "$HERE/tools.py" tts "$HERE"
fi

# 3. Generate cues
if ! "$PY" "$HERE/tools.py" cues "$HERE"; then
  "$PY" "$HERE/tools.py" tts "$HERE"
  "$PY" "$HERE/tools.py" cues "$HERE"
fi

# 4. Render Three.js 3D cartoon
node "$LIB/core/render/video.mjs" "$HERE" \
  --fps 30 \
  --out "$OUT/video.mp4"

# 5. Mix audio
"$PY" "$HERE/tools.py" mix "$HERE"

# 6. Mux audio and video
sh "$LIB/core/render/mux.sh" \
  "$OUT/video.mp4" \
  "$OUT/mix.wav" \
  "$OUT/final.mp4" \
  30

echo "3D CARTOON BUILD COMPLETE"
ls -lh "$OUT/final.mp4"
