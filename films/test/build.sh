#!/bin/sh
set -e

HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:?LIB environment variable is required}
export LIB

PY="$LIB/.venv/bin/python"
OUT="$HERE/out"

mkdir -p "$OUT" "$HERE/vo" "$HERE/music"

# Check required files
for FILE in \
  "$HERE/index.html" \
  "$HERE/timeline.js" \
  "$HERE/export-timeline.mjs" \
  "$HERE/vo/lines.json" \
  "$HERE/music/score.py" \
  "$HERE/mix.py"
do
  [ -f "$FILE" ] || {
    echo "ERROR: Missing file: $FILE"
    exit 1
  }
done

[ -x "$PY" ] || {
  echo "ERROR: Lemo Python environment missing"
  exit 1
}

cd "$LIB"

# 1. Prepare instruments
"$PY" core/audio/sampler.py --need "$HERE/mix.py"

# 2. Export timeline to JSON
node "$HERE/export-timeline.mjs"

# 3. Generate background music
"$PY" "$HERE/music/score.py"

# 4. Generate voices
"$PY" core/tts/tts.py "$HERE/vo/lines.json" "$HERE/vo"

# 5. Verify voices
"$PY" core/tts/asr_check.py \
  "$HERE/vo/lines.json" "$HERE/vo" --lang en

# 6. Export Lemo render events
node core/render/events.mjs "$HERE"

# 7. Render video
node core/render/video.mjs "$HERE" \
  --fps 24 --workers 2 --out "$OUT/video.mp4"

# 8. Mix audio
"$PY" "$HERE/mix.py"

# 9. Mux final video
sh core/render/mux.sh \
  "$OUT/video.mp4" "$OUT/mix.wav" "$OUT/final.mp4" 24 0

echo "BUILD COMPLETE: $OUT/final.mp4"
