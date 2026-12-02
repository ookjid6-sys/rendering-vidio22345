#!/bin/sh
set -e

# Lemo Opuscar automatic audio + video build

HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:?LIB environment variable is required}
export LIB

PY="$LIB/.venv/bin/python"
OUT="$HERE/out"

mkdir -p "$OUT" "$HERE/vo" "$HERE/music"

# Check required project files
[ -f "$HERE/index.html" ] || {
  echo "ERROR: index.html missing"
  exit 1
}

[ -f "$HERE/vo/lines.json" ] || {
  echo "ERROR: vo/lines.json missing"
  exit 1
}

[ -f "$HERE/mix.py" ] || {
  echo "ERROR: mix.py missing"
  exit 1
}

[ -f "$HERE/music/score.py" ] || {
  echo "ERROR: music/score.py missing"
  exit 1
}

[ -x "$PY" ] || {
  echo "ERROR: Lemo Python environment missing"
  exit 1
}

cd "$LIB"

# 1. Prepare music instruments if required
"$PY" core/audio/sampler.py --need "$HERE/mix.py"

# 2. Generate background music
"$PY" "$HERE/music/score.py"

# 3. Generate narrator and character voices
"$PY" core/tts/tts.py \
  "$HERE/vo/lines.json" \
  "$HERE/vo"

# 4. Verify generated speech
"$PY" core/tts/asr_check.py \
  "$HERE/vo/lines.json" \
  "$HERE/vo" \
  --lang en

# 5. Export sound and music timeline events
node core/render/events.mjs "$HERE"

# 6. Render video
node core/render/video.mjs "$HERE" \
  --fps 24 \
  --workers 2 \
  --out "$OUT/video.mp4"

# 7. Mix voice, background music and sound effects
"$PY" "$HERE/mix.py"

# 8. Combine video and final audio
sh core/render/mux.sh \
  "$OUT/video.mp4" \
  "$OUT/mix.wav" \
  "$OUT/final.mp4" \
  24 0

echo "================================"
echo "LEMO VIDEO BUILD COMPLETE"
echo "OUTPUT: $OUT/final.mp4"
echo "================================"
