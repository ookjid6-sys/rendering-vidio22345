#!/bin/sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB
PY="$LIB/.venv/bin/python"
[ -x "$PY" ] || PY=python3
OUT="$HERE/out"
mkdir -p "$OUT" "$HERE/vo"
[ -f "$LIB/core/render/video.mjs" ] || { echo "ERROR: Lemo library not found in $LIB"; exit 1; }
cd "$LIB"

echo "=== PREPARING TIMELINE AND VOICE SLOTS ==="
node "$HERE/prepare.mjs"

echo "=== MIXING AUDIO ==="
"$PY" "$HERE/mix.py"

echo "=== PREFLIGHT STILLS (stops on page errors) ==="
node core/render/still.mjs "$HERE" 1 12 29 34.8 --size 1080x1920

echo "=== RENDERING VIDEO ==="
node core/render/video.mjs "$HERE" --fps 30 --workers 3 --size 1080x1920 --out "$OUT/video.mp4"
"$PY" "$HERE/verify.py" "$OUT/video.mp4"

echo "=== MUXING FINAL VIDEO ==="
sh core/render/mux.sh "$OUT/video.mp4" "$OUT/mix.wav" "$OUT/final.mp4" 30
[ -s "$OUT/final.mp4" ] || { echo "ERROR: out/final.mp4 missing or empty"; exit 1; }
"$PY" "$HERE/verify.py" "$OUT/final.mp4"
ls -lh "$OUT/final.mp4"
