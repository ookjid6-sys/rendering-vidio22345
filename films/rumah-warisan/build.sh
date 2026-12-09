#!/bin/sh
set -e

# RUMAH WARISAN - 3D CARTOON HORROR SHORT (1080x1920, 30fps)
# Taruh audio narasi di: vo/full.wav (otomatis dipotong per baris), atau vo/l1.wav ... vo/l18.wav

HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB

PY="$LIB/.venv/bin/python"
[ -x "$PY" ] || PY=python3

TOOLS="$HERE/tools.py"
[ -f "$TOOLS" ] || TOOLS="$LIB/films/test/tools.py"

OUT="$HERE/out"
mkdir -p "$OUT" "$HERE/vo" "$HERE/music"

cd "$LIB"

echo "=== EXPORTING TIMELINE ==="
node "$HERE/export-timeline.mjs"

echo "=== SPLITTING NARRATION ==="
node "$HERE/split-audio.mjs"

echo "=== CHECKING VOICE FILES ==="
FOUND=0
for f in "$HERE"/vo/l*.wav; do
    [ -f "$f" ] || continue
    FOUND=1
done
if [ "$FOUND" -eq 0 ]; then
    echo "ERROR: Belum ada audio. Upload narasi sebagai films/rumah-warisan/vo/full.wav"
    exit 1
fi

echo "=== FIXING WAV HEADERS ==="
"$PY" - "$HERE/vo" <<'PY'
import sys, glob, struct, os
for p in glob.glob(os.path.join(sys.argv[1], "l*.wav")):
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

echo "=== GENERATING AUDIO CUES ==="
"$PY" "$TOOLS" cues "$HERE"

echo "=== MIXING VOICE, MUSIC AND SFX ==="
"$PY" "$TOOLS" mix "$HERE"

echo "=== RENDERING VIDEO ==="
node core/render/video.mjs "$HERE" \
  --fps 30 \
  --workers 3 \
  --size 1080x1920 \
  --out "$OUT/video.mp4"

echo "=== MUXING FINAL VIDEO ==="
sh core/render/mux.sh \
  "$OUT/video.mp4" \
  "$OUT/mix.wav" \
  "$OUT/final.mp4" \
  30

echo "=== BUILD COMPLETE ==="
ls -lh "$OUT/final.mp4"
