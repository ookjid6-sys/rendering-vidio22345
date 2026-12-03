#!/bin/sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB
PY="$LIB/.venv/bin/python"; [ -x "$PY" ] || PY=python3
OUT="$HERE/out"; mkdir -p "$OUT"
[ -f "$LIB/core/render/video.mjs" ] || { echo "ERROR: core Lemo tidak ditemukan di $LIB (atur variabel LIB)"; exit 1; }
# Runner GitHub tidak punya GPU: pakai render WebGL software.
if [ -n "$GITHUB_ACTIONS" ] && [ -z "$LEMO_ANGLE" ]; then export LEMO_ANGLE=swiftshader; fi
node "$HERE/export-timeline.mjs"
"$PY" "$HERE/mix.py" cues
"$PY" "$HERE/mix.py" mix
cd "$LIB"
node core/render/video.mjs "$HERE" --fps 30 --workers 3 --size 1080x1920 --out "$OUT/video.mp4"
sh core/render/mux.sh "$OUT/video.mp4" "$OUT/mix.wav" "$OUT/final.mp4" 30
ls -lh "$OUT/final.mp4"
