#!/bin/sh
# The Deep - one-command build. Output: out/final.mp4
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the Lemo library folder"; exit 1; }
PY="$LIB/.venv/bin/python"; [ -x "$PY" ] || PY=python3
mkdir -p "$HERE/out"
"$PY" -m pip install --quiet edge-tts 2>/dev/null || "$PY" -m pip install --quiet --break-system-packages edge-tts 2>/dev/null || true
cd "$LIB"
node core/render/events.mjs "$HERE"
node core/render/video.mjs "$HERE" --fps 30 --size 1080x1920 --out "$HERE/out/video.mp4"
"$PY" "$HERE/mix.py"
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/out/final.mp4" 30
