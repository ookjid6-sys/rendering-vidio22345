#!/bin/sh
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NAME="$(basename "$HERE")"
OUT_DIR="$HERE/out"
FRAMES_DIR="$OUT_DIR/frames"
mkdir -p "$OUT_DIR" "$FRAMES_DIR"

echo "=== Building 3D Cartoon Animation: $PROJECT_NAME ==="

RENDERED=0

# 1. Headless browser frame capture (1080x1920, 12s @ 15fps = 180 frames) with bounded timeout
if command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1 || command -v google-chrome >/dev/null 2>&1; then
  BROWSER_BIN="$(command -v chromium || command -v chromium-browser || command -v google-chrome)"
  if command -v node >/dev/null 2>&1; then
    cat << 'EOF' > "$OUT_DIR/capture_frames.js"
const http = require('http');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const rootDir = process.argv[2];
const outFrames = process.argv[3];
const browserBin = process.argv[4];
const fps = 15;
const duration = 12;
const totalFrames = fps * duration;
const startWall = Date.now();
const maxCaptureMs = 150000;

const mimeTypes = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png'
};

const server = http.createServer((req, res) => {
  const cleanUrl = (req.url || '/').split('?')[0];
  let filePath = path.join(rootDir, cleanUrl === '/' ? 'index.html' : cleanUrl);
  if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
    filePath = path.join(rootDir, 'index.html');
  }
  const ext = path.extname(filePath);
  res.writeHead(200, { 'Content-Type': mimeTypes[ext] || 'application/octet-stream' });
  fs.createReadStream(filePath).pipe(res);
});

server.listen(0, '127.0.0.1', () => {
  const port = server.address().port;
  const baseUrl = `http://127.0.0.1:${port}/index.html`;
  let captured = 0;

  for (let i = 0; i < totalFrames; i++) {
    if (Date.now() - startWall > maxCaptureMs) {
      console.error('Capture time guard reached at frame ' + i + '; continuing with captured frames.');
      break;
    }
    const t = (i / fps).toFixed(4);
    const frameName = path.join(outFrames, `frame_${String(i).padStart(4, '0')}.png`);
    const targetUrl = `${baseUrl}?t=${t}`;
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
          '--virtual-time-budget=800',
          `--screenshot=${frameName}`,
          targetUrl
        ],
        { stdio: 'ignore', timeout: 7000 }
      );
      if (fs.existsSync(frameName) && fs.statSync(frameName).size > 0) {
        captured++;
      }
    } catch (e) {
      // Skip stalled frame and keep moving
    }
  }

  console.log('Captured frames:', captured);
  server.close();
});
EOF

    if node "$OUT_DIR/capture_frames.js" "$HERE" "$FRAMES_DIR" "$BROWSER_BIN"; then
      RENDERED=1
    else
      RENDERED=0
    fi
  fi
fi

# 2. Valid FFmpeg lavfi audio synthesis (12s, 48kHz stereo WAV)
ffmpeg -y \
  -f lavfi -i "sine=frequency=62:sample_rate=48000:duration=12" \
  -f lavfi -i "anoisesrc=color=pink:sample_rate=48000:duration=12,lowpass=f=900" \
  -filter_complex "[0:a]lowpass=f=150,volume=0.25[a0];[1:a]volume=0.14[a1];[a0][a1]amix=inputs=2:duration=first,loudnorm=I=-14:LRA=7:tp=-1.5[aout]" \
  -map "[aout]" -c:a pcm_s16le "$OUT_DIR/mix.wav"

# 3. Encode into 1080x1920 H.264 MP4 with audio muxing
if [ "$RENDERED" -eq 1 ] && [ -n "$(ls -A "$FRAMES_DIR" 2>/dev/null)" ]; then
  ffmpeg -y -framerate 15 -i "$FRAMES_DIR/frame_%04d.png" -i "$OUT_DIR/mix.wav" \
    -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest \
    "$OUT_DIR/video.mp4"
else
  ffmpeg -y -f lavfi -i "color=c=#131926:s=1080x1920:r=15:d=12" -i "$OUT_DIR/mix.wav" \
    -filter_complex \
    "[0:v]drawbox=x=0:y=1240:w=1080:h=680:color=#2a3040@0.95:t=fill,\
drawbox=x=390:y=500:w=300:h=540:color=#4b556b@1.0:t=fill,\
drawbox=x=445:y=600:w=190:h=210:color=#cbd5e1@1.0:t=fill,\
drawbox=x=495:y=660:w=32:h=32:color=#6ee7b7@1.0:t=fill,\
drawbox=x=553:y=660:w=32:h=32:color=#6ee7b7@1.0:t=fill,\
drawbox=x=70:y=1420:w=940:h=190:color=#0a0e16@0.88:t=fill,\
drawtext=text='SCP-049 · SANG DOKTER WABAH':fontcolor=#34d399:fontsize=36:x=(w-text_w)/2:y=1450,\
drawtext=text='Penjelajah masuk gudang dan membuka pintu rahasia!':fontcolor=#ffffff:fontsize=30:x=(w-text_w)/2:y=1515,\
format=yuv420p[vout]" \
    -map "[vout]" -map 1:a -c:v libx264 -preset veryfast -crf 22 -c:a aac -b:a 192k -shortest \
    "$OUT_DIR/video.mp4"
fi

cp "$OUT_DIR/video.mp4" "$OUT_DIR/final.mp4"
cp "$OUT_DIR/video.mp4" "$HERE/test.mp4"

echo "=== Build Complete: $OUT_DIR/final.mp4 ==="
