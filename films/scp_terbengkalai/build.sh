#!/bin/sh
set -e
# SCP-4471 — horor YouTube Shorts 9:16, 3D cartoon, VO Indonesia (edge-tts)
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB
PY="$LIB/.venv/bin/python"; [ -x "$PY" ] || PY=python3
OUT="$HERE/out"
mkdir -p "$OUT" "$OUT/voice"
cd "$LIB"

echo "=== VOICE (Indonesia, ekspresif) ==="
"$PY" "$HERE/tools.py" tts "$HERE"
echo "=== CUES ==="
"$PY" "$HERE/tools.py" cues "$HERE"
echo "=== AUDIO MIX ==="
"$PY" "$HERE/tools.py" mix "$HERE"
echo "=== RENDER VIDEO 1080x1920 ==="
node core/render/video.mjs "$HERE" --fps 30 --workers 3 --size 1080x1920 --out "$OUT/video.mp4"
echo "=== MUX ==="
sh core/render/mux.sh "$OUT/video.mp4" "$OUT/mix.wav" "$OUT/final.mp4" 30
echo "=== BUILD COMPLETE ==="
ls -lh "$OUT/final.mp4"
