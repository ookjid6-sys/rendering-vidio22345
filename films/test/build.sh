#!/bin/sh
# Build satu perintah: voice -> cues -> video -> mix -> mux  (jalankan dari films/test/ di dalam repo Lemo-Opuscar)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB
cd "$LIB"
PY="$LIB/.venv/bin/python"; [ -x "$PY" ] || PY=python3
mkdir -p "$HERE/out/voice"
"$PY" "$HERE/tools.py" lines "$HERE"
if ! "$PY" core/tts/tts.py "$HERE/voice_lines.json" "$HERE/out/voice"; then
  echo "tts.py gagal, pakai fallback Kokoro"; "$PY" "$HERE/tools.py" tts "$HERE"
fi
"$PY" "$HERE/tools.py" cues "$HERE" || { "$PY" "$HERE/tools.py" tts "$HERE"; "$PY" "$HERE/tools.py" cues "$HERE"; }
node core/render/video.mjs "$HERE" --fps 30 --out "$HERE/out/video.mp4"
"$PY" "$HERE/tools.py" mix "$HERE"
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/test.mp4" 30
cp "$HERE/test.mp4" "$HERE/the-rise-of-king-arthur.mp4" 2>/dev/null || true
mkdir -p "$HERE/out" && cp "$HERE/test.mp4" "$HERE/out/final.mp4"
