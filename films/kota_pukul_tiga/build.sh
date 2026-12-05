#!/bin/sh
set -e

# LEMO OPUSCAR — MANUAL VOICE + 3D CARTOON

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

echo "=== GENERATING TTS VOICE FILES (edge-tts) ==="
"$PY" - "$HERE" <<'PY'
import json, os, shutil, subprocess, sys

here = sys.argv[1]
vo_dir = os.path.join(here, "vo")
os.makedirs(vo_dir, exist_ok=True)

js = (
    "const w={};"
    "new Function('window',require('fs').readFileSync(%r,'utf8'))(w);"
    "console.log(JSON.stringify(w.TL));" % os.path.join(here, "timeline.js")
)
tl = json.loads(subprocess.check_output(["node", "-e", js]).decode())

has_edge = shutil.which("edge-tts") is not None
for l in tl.get("lines", []):
    lid = l["id"]
    out_wav = os.path.join(vo_dir, f"{lid}.wav")
    if os.path.isfile(out_wav) and os.path.getsize(out_wav) > 1024:
        continue
    text = l["text"]
    voice = l.get("voice") or ("id-ID-GadisNeural" if l.get("who") == "IBU SARI" else "id-ID-ArdiNeural")
    speed = float(l.get("speed") or 1.0)
    rate_pct = int(round((speed - 1.0) * 100))
    rate_str = f"{rate_pct:+d}%"

    pitch_str = "+0Hz"
    if l.get("who") == "ANAK KECIL":
        pitch_str = "+14Hz"
    elif l.get("who") == "IBU SARI":
        pitch_str = "-2Hz"
    elif l.get("who") == "NARATOR":
        pitch_str = "-5Hz"

    created = False
    if has_edge:
        tmp_mp3 = os.path.join(vo_dir, f"{lid}.mp3")
        try:
            subprocess.run(
                ["edge-tts", "--voice", voice, f"--rate={rate_str}", f"--pitch={pitch_str}", "--text", text, "--write-media", tmp_mp3],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_mp3, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", out_wav],
                check=True
            )
            if os.path.exists(tmp_mp3):
                os.remove(tmp_mp3)
            created = os.path.isfile(out_wav) and os.path.getsize(out_wav) > 1024
        except Exception:
            created = False

    if not created:
        dur = max(1.2, float(l.get("max", 3.0)) - float(l.get("t", 0.0)))
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono", "-t", str(dur), "-c:a", "pcm_s16le", out_wav],
            check=True
        )
    print("VO:", lid, "->", out_wav)
PY

echo "=== CHECKING VOICE FILES ==="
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
"$PY" "$HERE/tools.py" cues "$HERE"

echo "=== MIXING VOICE, MUSIC AND SFX ==="
"$PY" "$HERE/tools.py" mix "$HERE"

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
