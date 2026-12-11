#!/bin/sh
set -e

# LEMO OPUSCAR — PREVIEW ANIMASI (narasi placeholder hening)
# Identik dengan films/test/build.sh + langkah pembuatan WAV hening jika vo/ kosong.

HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB

PY="$LIB/.venv/bin/python"
[ -x "$PY" ] || PY=python3

TOOLS="$HERE/tools.py"
[ -f "$TOOLS" ] || TOOLS="$HERE/../test/tools.py"
# Versi LAMA: index.html berisi penanda LEMO_USE_TEMPLATE -> memakai template films/test apa adanya.
if [ ! -f "$HERE/index.html" ] || grep -q LEMO_USE_TEMPLATE "$HERE/index.html"; then
  cp "$HERE/../test/index.html" "$HERE/index.html"
fi

OUT="$HERE/out"
mkdir -p "$OUT" "$HERE/vo" "$HERE/music"

cd "$LIB"

echo "=== EXPORTING TIMELINE ==="
node "$HERE/export-timeline.mjs"

echo "=== PREVIEW: NARASI PLACEHOLDER (HENING) ==="
"$PY" - "$HERE" <<'PY'
import sys, os, json, subprocess, wave
here = sys.argv[1]
js = "const w={};new Function('window',require('fs').readFileSync(%r,'utf8'))(w);console.log(JSON.stringify(w.TL))" % os.path.join(here, 'timeline.js')
tl = json.loads(subprocess.check_output(['node', '-e', js]).decode())
for l in tl['lines']:
    p = os.path.join(here, 'vo', l['id'] + '.wav')
    if os.path.isfile(p):
        continue
    n = int((l['max'] - l['t']) * 0.8 * 24000)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
        w.writeframes(b'\x00\x00' * n)
    print('placeholder', os.path.basename(p))
PY

echo "=== CHECKING MANUAL VOICE FILES ==="
FOUND=0
for f in "$HERE"/vo/*.wav; do
    [ -f "$f" ] || continue
    FOUND=1
done

if [ "$FOUND" -eq 0 ]; then
    echo "ERROR: Belum ada audio WAV di folder vo/"
    exit 1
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
