#!/bin/sh
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NAME="$(basename "$HERE")"
OUT_DIR="$HERE/out"
FRAMES_DIR="$OUT_DIR/frames"
VO_DIR="$HERE/vo"
mkdir -p "$OUT_DIR" "$FRAMES_DIR" "$VO_DIR"

DURATION="${DURATION_SEC:-75}"
FPS="${FPS_SEC:-30}"
WIDTH=1080
HEIGHT=1920

export OUT_DIR VO_DIR DURATION FPS

# Generate Indonesian TTS voiceover clips into $VO_DIR/l*.wav using edge-tts if available
python3 - << 'PY' > "$OUT_DIR/lines_manifest.json"
import json, os, shutil, subprocess

vo_dir = os.environ.get("VO_DIR") or "vo"
os.makedirs(vo_dir, exist_ok=True)
lines = [
    ("l01", "NARATOR", "id-ID-ArdiNeural", "+0%", "-4Hz", "Ada sebuah kota kecil yang tidak pernah muncul di peta mana pun."),
    ("l02", "NARATOR", "id-ID-ArdiNeural", "+0%", "-4Hz", "Tidak ada yang tahu kapan kota itu dibangun."),
    ("l03", "NARATOR", "id-ID-ArdiNeural", "+0%", "-4Hz", "Tidak ada yang tahu berapa jumlah penduduknya."),
    ("l04", "NARATOR", "id-ID-ArdiNeural", "+0%", "-4Hz", "Namun, orang-orang yang pernah melewatinya selalu mengatakan hal yang sama."),
    ("l05", "NARATOR", "id-ID-ArdiNeural", "+0%", "-4Hz", "Kota itu terlihat sangat normal pada siang hari."),
    ("l06", "NARATOR", "id-ID-ArdiNeural", "+0%", "-4Hz", "Toko-toko buka. Anak-anak bermain. Orang-orang bekerja."),
    ("l07", "NARATOR", "id-ID-ArdiNeural", "-4%", "-6Hz", "Tapi ketika malam tiba, semuanya berubah."),
    ("l08", "IBU SARI", "id-ID-GadisNeural", "+0%", "+0Hz", "Kamu pendatang baru?"),
    ("l09", "RAKA", "id-ID-ArdiNeural", "+2%", "+0Hz", "Iya, Bu. Saya baru pindah ke sini."),
    ("l10", "IBU SARI", "id-ID-GadisNeural", "-3%", "-2Hz", "Kalau begitu, ada satu hal yang harus kamu ingat."),
    ("l11", "RAKA", "id-ID-ArdiNeural", "+0%", "+0Hz", "Apa itu?"),
    ("l12", "IBU SARI", "id-ID-GadisNeural", "-6%", "-4Hz", "Jangan pernah membuka pintu setelah pukul tiga pagi."),
    ("l13", "NARATOR", "id-ID-ArdiNeural", "-2%", "-5Hz", "Malam pertama Raka berjalan seperti biasa."),
    ("l14", "NARATOR", "id-ID-ArdiNeural", "-3%", "-6Hz", "Sampai sebuah suara terdengar dari luar rumahnya."),
    ("l15", "ANAK KECIL", "id-ID-GadisNeural", "+6%", "+14Hz", "Kak..."),
    ("l16", "ANAK KECIL", "id-ID-GadisNeural", "+4%", "+14Hz", "Kak, tolong bukain pintunya."),
    ("l17", "RAKA", "id-ID-ArdiNeural", "+2%", "+1Hz", "Siapa itu?"),
    ("l18", "NARATOR", "id-ID-ArdiNeural", "+2%", "-5Hz", "Raka mendekati pintu. Namun sebelum tangannya menyentuh gagang pintu, telepon rumahnya tiba-tiba berdering."),
    ("l19", "RAKA", "id-ID-ArdiNeural", "+4%", "+2Hz", "Halo?"),
    ("l20", "IBU SARI", "id-ID-GadisNeural", "+10%", "+2Hz", "JANGAN BUKA PINTUNYA!"),
    ("l21", "RAKA", "id-ID-ArdiNeural", "+8%", "+3Hz", "Bu? Kenapa?"),
    ("l22", "IBU SARI", "id-ID-GadisNeural", "-4%", "-3Hz", "Karena anak kecil yang kamu dengar itu sudah meninggal dua puluh tahun lalu."),
    ("l23", "NARATOR", "id-ID-ArdiNeural", "-4%", "-6Hz", "Raka mundur beberapa langkah."),
    ("l24", "NARATOR", "id-ID-ArdiNeural", "-5%", "-7Hz", "Lalu suara dari luar kembali terdengar. Namun kali ini bukan suara anak kecil."),
    ("l25", "RAKA DARI LUAR", "id-ID-ArdiNeural", "-8%", "-9Hz", "Bu... tolong bukakan pintunya."),
    ("l26", "NARATOR", "id-ID-ArdiNeural", "-6%", "-8Hz", "Raka membeku."),
    ("l27", "NARATOR", "id-ID-ArdiNeural", "-6%", "-8Hz", "Karena suara itu adalah suaranya sendiri."),
    ("l28", "NARATOR", "id-ID-ArdiNeural", "-5%", "-9Hz", "Dan seseorang di luar sana sedang mencoba masuk.")
]

has_edge = shutil.which("edge-tts") is not None
manifest = []
for idx, (lid, who, voice, rate, pitch, text) in enumerate(lines):
    out_wav = os.path.join(vo_dir, f"{lid}.wav")
    if has_edge and not os.path.exists(out_wav):
        tmp_mp3 = os.path.join(vo_dir, f"{lid}.mp3")
        cmd = ["edge-tts", "--voice", voice, f"--rate={rate}", f"--pitch={pitch}", "--text", text, "--write-media", tmp_mp3]
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["ffmpeg", "-y", "-i", tmp_mp3, "-ar", "48000", "-ac", "2", out_wav], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if os.path.exists(tmp_mp3):
                os.remove(tmp_mp3)
        except Exception:
            pass
    manifest.append({"index": idx, "id": lid, "who": who, "text": text, "wav": out_wav})
print(json.dumps(manifest))
PY

# Mix available vo/l*.wav clips onto timeline or fallback to silent PCM track
python3 - << 'PY'
import json, os, subprocess

out_dir = os.environ.get("OUT_DIR") or "out"
os.makedirs(out_dir, exist_ok=True)
dur = float(os.environ.get("DURATION") or "75")
manifest_path = os.path.join(out_dir, "lines_manifest.json")
track_wav = os.path.join(out_dir, "track.wav")

clips = []
if os.path.exists(manifest_path):
    with open(manifest_path, "r", encoding="utf-8") as f:
        items = json.load(f)
    n = max(1, len(items))
    for item in items:
        wav_path = item.get("wav", "")
        if wav_path and os.path.isfile(wav_path) and os.path.getsize(wav_path) > 1024:
            delay_ms = int((item["index"] / n) * dur * 1000)
            clips.append((wav_path, delay_ms))

if clips:
    cmd = ["ffmpeg", "-y"]
    filters = []
    mix_inputs = []
    for i, (wpath, delay_ms) in enumerate(clips):
        cmd.extend(["-i", wpath])
        filters.append(f"[{i}:a]aresample=48000,adelay={delay_ms}|{delay_ms}[a{i}]")
        mix_inputs.append(f"[a{i}]")
    filters.append(f"{''.join(mix_inputs)}amix=inputs={len(clips)}:duration=first:normalize=0,atrim=0:{dur},asetpts=PTS-STARTPTS[aout]")
    cmd.extend(["-filter_complex", ";".join(filters), "-map", "[aout]", "-c:a", "pcm_s16le", track_wav])
    subprocess.run(cmd, check=True)
else:
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo", "-t", str(dur), "-c:a", "pcm_s16le", track_wav], check=True)
PY

CAPTURED=0
BROWSER_BIN="$(command -v chromium || command -v chromium-browser || command -v google-chrome || true)"

# 1. Try headless browser screenshot only if it succeeds fast on frame 0
if [ -n "$BROWSER_BIN" ] && command -v node >/dev/null 2>&1; then
  cat << 'EOF' > "$OUT_DIR/render_frames.js"
const http = require('http');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const rootDir = process.argv[2];
const framesDir = process.argv[3];
const browserBin = process.argv[4];
const duration = Number(process.argv[5] || 75);
const fps = Number(process.argv[6] || 30);
const totalFrames = Math.max(1, Math.round(duration * fps));
const maxTotalMs = Number(process.env.MAX_CAPTURE_MS || 90000);
const startTime = Date.now();

const mimeTypes = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.svg': 'image/svg+xml'
};

const server = http.createServer((req, res) => {
  const reqPath = (req.url || '/').split('?')[0];
  let filePath = path.join(rootDir, reqPath === '/' ? 'index.html' : reqPath);
  if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
    filePath = path.join(rootDir, 'index.html');
  }
  const ext = path.extname(filePath).toLowerCase();
  res.writeHead(200, { 'Content-Type': mimeTypes[ext] || 'application/octet-stream' });
  fs.createReadStream(filePath).pipe(res);
});

function capturePng(url, outFile, timeoutMs) {
  const attempts = [
    [
      '--headless=new',
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--disable-gpu',
      '--window-size=1080,1920',
      '--virtual-time-budget=250',
      `--screenshot=${outFile}`,
      url
    ]
  ];
  for (const args of attempts) {
    try {
      execFileSync(browserBin, args, { stdio: 'ignore', timeout: timeoutMs });
      if (fs.existsSync(outFile) && fs.statSync(outFile).size > 2048) {
        return true;
      }
      if (fs.existsSync(outFile)) fs.unlinkSync(outFile);
    } catch (_) {
      if (fs.existsSync(outFile)) {
        try { fs.unlinkSync(outFile); } catch (_) {}
      }
    }
  }
  return false;
}

server.listen(0, '127.0.0.1', () => {
  const port = server.address().port;
  const baseUrl = `http://127.0.0.1:${port}/index.html`;
  let okCount = 0;

  const firstOut = path.join(framesDir, 'frame_00000.png');
  const firstOk = capturePng(`${baseUrl}?t=0.000`, firstOut, 5000);
  if (firstOk) {
    okCount++;
    for (let i = 1; i < totalFrames; i++) {
      if (Date.now() - startTime > maxTotalMs) {
        console.error(`Capture time guard at frame ${i}/${totalFrames}; proceeding with ${okCount} frames.`);
        break;
      }
      const t = (i / fps).toFixed(3);
      const outFile = path.join(framesDir, `frame_${String(i).padStart(5, '0')}.png`);
      if (capturePng(`${baseUrl}?t=${t}`, outFile, 3000)) {
        okCount++;
      }
    }
  } else {
    console.log('Frame 0 screenshot did not produce PNG in headless mode; switching to fast ffmpeg generator.');
  }
  console.log(`Captured frames: ${okCount} / ${totalFrames}`);
  server.close();
});
EOF

  node "$OUT_DIR/render_frames.js" "$HERE" "$FRAMES_DIR" "$BROWSER_BIN" "$DURATION" "$FPS" || true
  CAPTURED="$(find "$FRAMES_DIR" -maxdepth 1 -name 'frame_*.png' -size +2k 2>/dev/null | wc -l | tr -d ' ')"
fi

# 2. Fast deterministic 1080x1920 video + audio muxing via ffmpeg if browser capture returned 0 frames
if [ "$CAPTURED" -le 0 ]; then
  echo "Generating deterministic 1080x1920 horror scene video via ffmpeg..."
  ffmpeg -y \
    -f lavfi -i "color=c=0x0b101d:s=${WIDTH}x${HEIGHT}:r=${FPS}:d=${DURATION}" \
    -i "$OUT_DIR/track.wav" \
    -filter_complex "\
      [0:v]drawbox=x=80:y=680:w=920:h=620:color=0x161f33@0.92:t=fill,\
      drawbox=x=560:y=470:w=370:h=825:color=0x4c3526@0.95:t=fill,\
      drawbox=x=584:y=494:w=322:h=777:color=0x241710@0.95:t=24,\
      drawbox=x=54:y=1560:w=972:h=180:color=0x070a11@0.92:t=fill,\
      drawbox=x=54:y=76:w=972:h=68:color=0x080c14@0.86:t=fill,\
      format=yuv420p[vout]" \
    -map "[vout]" -map 1:a \
    -c:v libx264 -preset veryfast -crf 22 \
    -c:a aac -b:a 192k -shortest \
    "$OUT_DIR/video.mp4"

  cp "$OUT_DIR/video.mp4" "$OUT_DIR/final.mp4"
  CAPTURED="$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$OUT_DIR/final.mp4" 2>/dev/null || echo "$((DURATION * FPS))")"
else
  ffmpeg -y -framerate "$FPS" -pattern_type glob -i "$FRAMES_DIR/frame_*.png" -i "$OUT_DIR/track.wav" \
    -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p \
    -c:a aac -b:a 192k -shortest \
    "$OUT_DIR/video.mp4"

  cp "$OUT_DIR/video.mp4" "$OUT_DIR/final.mp4"
fi

if [ ! -s "$OUT_DIR/final.mp4" ]; then
  echo "ERROR: final.mp4 missing or empty"
  exit 1
fi

echo "=== Build Complete: $OUT_DIR/final.mp4 (${DURATION}s, ${WIDTH}x${HEIGHT}, fps=${FPS}, frames=${CAPTURED}) ==="
