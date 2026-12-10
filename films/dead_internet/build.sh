#!/bin/sh
set -e

# LEMO OPUSCAR - THE DEAD INTERNET THEORY (16:9 1920x1080, 3D cartoon documentary)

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

echo "=== CHECKING NARRATION ==="
FOUND=0
for f in "$HERE"/vo/*.wav; do
    [ -f "$f" ] || continue
    FOUND=1
done
if [ "$FOUND" -eq 0 ]; then
    echo "WARNING: vo/*.wav belum ada - video dirender TANPA narasi"
fi

echo "=== FIXING WAV HEADERS ==="
"$PY" - "$HERE/vo" <<'PY'
import sys, glob, struct, os

for p in glob.glob(os.path.join(sys.argv[1], "*.wav")):
    with open(p, "r+b") as f:
        h = f.read(36)

        if h[:4] != b"RIFF" or h[8:12] != b"WAVE":
            raise ValueError("Bukan WAV valid: " + p)

        pos = h.find(b"fmt ")
        if pos < 0:
            raise ValueError("Format WAV tidak ditemukan: " + p)

        fmt = struct.unpack_from("<H", h, pos + 8)[0]
        align = struct.unpack_from("<H", h, pos + 20)[0]
        rate = struct.unpack_from("<I", h, pos + 12)[0]

        if fmt != 1:
            raise ValueError("WAV bukan PCM: " + p)

        f.seek(pos + 16)
        f.write(struct.pack("<I", rate * align))

        print(os.path.basename(p), "OK")
PY

echo "=== GENERATING LIP-SYNC CUES ==="
"$PY" "$HERE/tools.py" cues "$HERE"

echo "=== MIXING VOICE, MUSIC AND SFX ==="
"$PY" "$HERE/tools.py" mix "$HERE"

echo "=== RENDERING VIDEO ==="
node core/render/video.mjs "$HERE" \
  --fps 30 \
  --workers 3 \
  --size 1920x1080 \
  --out "$OUT/video.mp4"

echo "=== MUXING FINAL VIDEO ==="
sh core/render/mux.sh \
  "$OUT/video.mp4" \
  "$OUT/mix.wav" \
  "$OUT/final.mp4" \
  30

echo "=== BUILD COMPLETE ==="
ls -lh "$OUT/final.mp4"
