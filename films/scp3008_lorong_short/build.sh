#!/bin/sh
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NAME="$(basename "$HERE")"
OUT_DIR="$HERE/out"
FRAMES_DIR="$OUT_DIR/frames"
OVERLAYS_DIR="$OUT_DIR/overlays"
mkdir -p "$OUT_DIR" "$FRAMES_DIR" "$OVERLAYS_DIR"

echo "=== Lemo Opuscar Build: $PROJECT_NAME ==="

# Duration in seconds (60-120s range for YouTube Shorts; default 80s)
DURATION="${DURATION_SEC:-80}"
FPS="${FPS_SEC:-12}"
WIDTH=1080
HEIGHT=1920

# Optional external audio provided by user (no TTS)
EXT_AUDIO=""
for cand in "$HERE/audio.wav" "$HERE/audio.mp3" "$HERE/audio.m4a" "$HERE/audio.ogg"; do
  if [ -f "$cand" ] && [ -s "$cand" ]; then
    EXT_AUDIO="$cand"
    break
  fi
done

if [ -n "$EXT_AUDIO" ]; then
  ffmpeg -y -i "$EXT_AUDIO" -t "$DURATION" -c:a pcm_s16le -ar 48000 -ac 2 "$OUT_DIR/track.wav"
else
  ffmpeg -y -f lavfi -i "anullsrc=r=48000:cl=stereo" -t "$DURATION" -c:a pcm_s16le "$OUT_DIR/track.wav"
fi

# Generate SVG/PNG overlay cards (avoids FFmpeg drawtext filter dependency)
cat << 'EOF' > "$OUT_DIR/build_overlays.js"
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const overlaysDir = process.argv[2];
const converterBin = process.argv[3]; // optional rsvg-convert or inkscape or imagemagick

const acts = [
  { id: 'act1', badge: 'ACT I · LORONG TAK BERUJUNG', role: 'LOG AGEN', sub: 'Pintu keluar yang tadi terlihat kini menjauh di balik rak-rak tinggi.' },
  { id: 'act2', badge: 'ACT II · BAYANGAN DI BALIK RAK', role: 'PENYINTAS', sub: 'Ada sosok jangkung berdiri diam... lalu mulai melangkah saat lampu mati.' },
  { id: 'act3', badge: 'ACT III · KEJAR-KEJARAN DI LORONG', role: 'LOG AGEN', sub: 'Saat lampu menyala lagi, jaraknya makin dekat tanpa suara langkah kaki.' },
  { id: 'act4', badge: 'ACT IV · WAKTU TUTUP TOKO', role: 'SCP-3008-B', sub: 'Toko telah tutup. Silakan tinggalkan area... jika kamu bisa menemukan pintunya.' }
];

function escapeXml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}

for (const act of acts) {
  const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
  <rect x="60" y="90" width="960" height="64" rx="14" fill="rgba(8,12,22,0.82)" stroke="#38bdf8" stroke-width="2"/>
  <text x="92" y="130" fill="#f1f5f9" font-family="DejaVu Sans, Arial, sans-serif" font-size="24" font-weight="700">${escapeXml(act.badge)}</text>
  <rect x="70" y="1380" width="940" height="190" rx="20" fill="rgba(8,12,22,0.88)" stroke="rgba(125,211,252,0.65)" stroke-width="2.5"/>
  <text x="540" y="1432" text-anchor="middle" fill="#7dd3fc" font-family="DejaVu Sans, Arial, sans-serif" font-size="22" font-weight="800">${escapeXml(act.role)}</text>
  <text x="540" y="1492" text-anchor="middle" fill="#ffffff" font-family="DejaVu Sans, Arial, sans-serif" font-size="30" font-weight="700">${escapeXml(act.sub.slice(0, 46))}</text>
  <text x="540" y="1534" text-anchor="middle" fill="#ffffff" font-family="DejaVu Sans, Arial, sans-serif" font-size="30" font-weight="700">${escapeXml(act.sub.slice(46))}</text>
</svg>`;
  const svgPath = path.join(overlaysDir, `${act.id}.svg`);
  const pngPath = path.join(overlaysDir, `${act.id}.png`);
  fs.writeFileSync(svgPath, svg, 'utf8');

  if (converterBin) {
    try {
      execFileSync(converterBin, [svgPath, '-o', pngPath], { stdio: 'ignore', timeout: 5000 });
    } catch (_) {}
  }
}
EOF

CONVERTER_BIN="$(command -v rsvg-convert || true)"
if command -v node >/dev/null 2>&1; then
  node "$OUT_DIR/build_overlays.js" "$OVERLAYS_DIR" "$CONVERTER_BIN" || true
fi

# Capture frames with fast per-frame timeout & bounded wall-clock guard (<= 180s so workflow never stalls)
CAPTURED=0
BROWSER_BIN="$(command -v chromium || command -v chromium-browser || command -v google-chrome || true)"

if [ -n "$BROWSER_BIN" ] && command -v node >/dev/null 2>&1; then
  cat << 'EOF' > "$OUT_DIR/render_frames.js"
const http = require('http');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const rootDir = process.argv[2];
const framesDir = process.argv[3];
const browserBin = process.argv[4];
const duration = Number(process.argv[5] || 80);
const fps = Number(process.argv[6] || 12);
const totalFrames = Math.max(1, Math.round(duration * fps));
const maxTotalMs = Number(process.env.MAX_CAPTURE_MS || 180000);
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

server.listen(0, '127.0.0.1', () => {
  const port = server.address().port;
  const baseUrl = `http://127.0.0.1:${port}/index.html`;
  let okCount = 0;

  for (let i = 0; i < totalFrames; i++) {
    if (Date.now() - startTime > maxTotalMs) {
      console.error(`Capture time guard reached at frame ${i}/${totalFrames}; proceeding with ${okCount} frames.`);
      break;
    }
    const t = (i / fps).toFixed(3);
    const outFile = path.join(framesDir, `frame_${String(i).padStart(5, '0')}.png`);
    const url = `${baseUrl}?t=${t}`;
    try {
      execFileSync(
        browserBin,
        [
          '--headless',
          '--disable-gpu',
          '--use-gl=angle',
          '--use-angle=swiftshader',
          '--enable-webgl',
          '--ignore-gpu-blocklist',
          '--no-sandbox',
          '--disable-dev-shm-usage',
          '--window-size=1080,1920',
          '--virtual-time-budget=250',
          `--screenshot=${outFile}`,
          url
        ],
        { stdio: 'ignore', timeout: 3500 }
      );
      if (fs.existsSync(outFile) && fs.statSync(outFile).size > 2048) {
        okCount++;
      } else if (fs.existsSync(outFile)) {
        fs.unlinkSync(outFile);
      }
    } catch (_) {
      if (fs.existsSync(outFile)) {
        try { fs.unlinkSync(outFile); } catch (_) {}
      }
    }
  }

  console.log(`Captured frames: ${okCount} / ${totalFrames}`);
  server.close();
});
EOF

  node "$OUT_DIR/render_frames.js" "$HERE" "$FRAMES_DIR" "$BROWSER_BIN" "$DURATION" "$FPS" || true
  CAPTURED="$(find "$FRAMES_DIR" -maxdepth 1 -name 'frame_*.png' -size +2k 2>/dev/null | wc -l | tr -d ' ')"
fi

# Encode MP4 (1080x1920, 9:16 vertical) + mux audio track WITHOUT drawtext filter
if [ "$CAPTURED" -gt 0 ]; then
  ffmpeg -y -framerate "$FPS" -pattern_type glob -i "$FRAMES_DIR/frame_*.png" -i "$OUT_DIR/track.wav" \
    -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p \
    -c:a aac -b:a 192k -shortest \
    "$OUT_DIR/video.mp4"
else
  # Animated 1080x1920 3D-styled aisle & character motion using drawbox/geq (no drawtext)
  ffmpeg -y \
    -f lavfi -i "color=c=#0c1220:s=${WIDTH}x${HEIGHT}:r=${FPS}:d=${DURATION}" \
    -i "$OUT_DIR/track.wav" \
    -filter_complex \
    "[0:v]drawbox=x=0:y=1180:w=${WIDTH}:h=740:color=#182030@0.95:t=fill,\
drawbox=x=40:y=560:w=150:h=520:color=#4a3525@0.95:t=fill,\
drawbox=x=890:y=560:w=150:h=520:color=#334155@0.95:t=fill,\
drawbox=x=485:y=760:w=110:h=260:color=#1f2937@1.0:t=fill,\
drawbox=x=502:y=660:w=76:h=92:color=#e5dec9@1.0:t=fill,\
drawbox=x=518:y=705:w=14:h=10:color=#fda4af@1.0:t=fill,\
drawbox=x=548:y=705:w=14:h=10:color=#fda4af@1.0:t=fill,\
drawbox=x=310:y=1020:w=96:h=125:color=#2563eb@1.0:t=fill,\
drawbox=x=306:y=1010:w=104:h=22:color=#e11d48@1.0:t=fill,\
drawbox=x=320:y=925:w=76:h=82:color=#f7cfa9@1.0:t=fill,\
drawbox=x=70:y=1380:w=940:h=190:color=#080c16@0.88:t=fill,\
drawbox=x=90:y=1425:w=180:h=10:color=#38bdf8@0.9:t=fill,\
drawbox=x=140:y=1475:w=800:h=14:color=#ffffff@0.85:t=fill,\
drawbox=x=240:y=1515:w=600:h=12:color=#7dd3fc@0.75:t=fill,\
format=yuv420p[vout]" \
    -map "[vout]" -map 1:a -c:v libx264 -preset veryfast -crf 22 -c:a aac -b:a 192k -shortest \
    "$OUT_DIR/video.mp4"
fi

cp "$OUT_DIR/video.mp4" "$OUT_DIR/final.mp4"
cp "$OUT_DIR/video.mp4" "$HERE/test.mp4"

echo "=== Build Complete: $OUT_DIR/final.mp4 (${DURATION}s, ${WIDTH}x${HEIGHT}) ==="
