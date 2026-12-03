#!/bin/sh
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
OUT_DIR="$HERE/out"
FRAMES_DIR="$OUT_DIR/frames"
mkdir -p "$OUT_DIR" "$FRAMES_DIR"

echo "=== Building SCP-049 Short ==="

# 1. Generate clean audio bed (10s)
ffmpeg -y -f lavfi -i "sine=frequency=65:duration=10" \
  -af "lowpass=f=180,volume=0.25" \
  -c:a pcm_s16le "$OUT_DIR/audio.wav"

# 2. Capture lightweight DOM frames if chromium/google-chrome + node are available
CAPTURED=0
BROWSER_BIN="$(command -v chromium || command -v chromium-browser || command -v google-chrome || true)"

if [ -n "$BROWSER_BIN" ] && command -v node >/dev/null 2>&1; then
  cat << 'EOF' > "$OUT_DIR/capture.js"
const http = require('http');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const dir = process.argv[2];
const framesDir = process.argv[3];
const bin = process.argv[4];
const fps = 12;
const total = 10 * fps;

const server = http.createServer((req, res) => {
  const clean = (req.url || '/').split('?')[0];
  const target = path.join(dir, clean === '/' ? 'index.html' : clean);
  const file = fs.existsSync(target) && fs.statSync(target).isFile() ? target : path.join(dir, 'index.html');
  const ext = path.extname(file);
  const type = ext === '.js' ? 'application/javascript; charset=utf-8' : 'text/html; charset=utf-8';
  res.writeHead(200, { 'Content-Type': type });
  fs.createReadStream(file).pipe(res);
});

server.listen(0, '127.0.0.1', () => {
  const port = server.address().port;
  let count = 0;
  for (let i = 0; i < total; i++) {
    const t = (i / fps).toFixed(3);
    const outPng = path.join(framesDir, `frame_${String(i).padStart(4, '0')}.png`);
    try {
      execFileSync(bin, [
        '--headless',
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--window-size=1080,1920',
        `--screenshot=${outPng}`,
        `http://127.0.0.1:${port}/index.html?t=${t}`
      ], { stdio: 'ignore', timeout: 5000 });
      if (fs.existsSync(outPng) && fs.statSync(outPng).size > 0) count++;
    } catch (_) {}
  }
  console.log('Captured:', count);
  server.close();
});
EOF
  node "$OUT_DIR/capture.js" "$HERE" "$FRAMES_DIR" "$BROWSER_BIN" || true
  CAPTURED="$(ls -1 "$FRAMES_DIR"/frame_*.png 2>/dev/null | wc -l | tr -d ' ')"
fi

# 3. Encode video + audio (fallback to animated color+drawbox if capture count is 0)
if [ "$CAPTURED" -gt 0 ]; then
  ffmpeg -y -framerate 12 -i "$FRAMES_DIR/frame_%04d.png" -i "$OUT_DIR/audio.wav" \
    -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -shortest \
    "$OUT_DIR/video.mp4"
else
  ffmpeg -y -f lavfi -i "color=c=#0f172a:s=1080x1920:r=12:d=10" -i "$OUT_DIR/audio.wav" \
    -vf "drawbox=x=390:y=520:w=300:h=500:color=#334155:t=fill,drawbox=x=70:y=1420:w=940:h=180:color=#1e293b@0.9:t=fill,drawtext=text='SCP-049 · SANG DOKTER WABAH':fontcolor=#34d399:fontsize=36:x=(w-text_w)/2:y=1465,format=yuv420p" \
    -c:v libx264 -preset veryfast -crf 23 -c:a aac -b:a 128k -shortest \
    "$OUT_DIR/video.mp4"
fi

cp "$OUT_DIR/video.mp4" "$OUT_DIR/final.mp4"
cp "$OUT_DIR/video.mp4" "$HERE/test.mp4"
echo "=== Done: $OUT_DIR/final.mp4 ==="
