#!/bin/sh
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NAME="$(basename "$HERE")"
OUT_DIR="$HERE/out"
FRAMES_DIR="$OUT_DIR/frames"
mkdir -p "$OUT_DIR" "$FRAMES_DIR"

echo "=== Lemo Opuscar Build: $PROJECT_NAME ==="

# Duration in seconds (60-120s range for YouTube Shorts; default 80s, override via DURATION_SEC)
DURATION="${DURATION_SEC:-80}"
FPS="${FPS_SEC:-12}"
WIDTH=1080
HEIGHT=1920

# Optional external audio provided by user (e.g., audio.wav or audio.mp3 placed in project folder)
EXT_AUDIO=""
for cand in "$HERE/audio.wav" "$HERE/audio.mp3" "$HERE/audio.m4a" "$HERE/audio.ogg"; do
  if [ -f "$cand" ] && [ -s "$cand" ]; then
    EXT_AUDIO="$cand"
    break
  fi
done

# Prepare audio track without TTS: use external audio if present, otherwise silent track matching DURATION
if [ -n "$EXT_AUDIO" ]; then
  ffmpeg -y -i "$EXT_AUDIO" -t "$DURATION" -c:a pcm_s16le -ar 48000 -ac 2 "$OUT_DIR/track.wav"
else
  ffmpeg -y -f lavfi -i "anullsrc=r=48000:cl=stereo" -t "$DURATION" -c:a pcm_s16le "$OUT_DIR/track.wav"
fi

# Render 3D scene frames via headless browser (SwiftShader) with bounded per-frame and total guard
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
const maxTotalMs = Number(process.env.MAX_CAPTURE_MS || 900000); // 15m guard well inside 1h workflow limit
const startTime = Date.now();

const mimeTypes = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.wav': 'audio/wav',
  '.mp3': 'audio/mpeg'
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
          '--virtual-time-budget=600',
          `--screenshot=${outFile}`,
          url
        ],
        { stdio: 'ignore', timeout: 8000 }
      );
      if (fs.existsSync(outFile) && fs.statSync(outFile).size > 0) {
        okCount++;
      }
    } catch (_) {
      // Skip stalled frame so the job never hangs
    }
  }

  console.log(`Captured frames: ${okCount} / ${totalFrames}`);
  server.close();
});
EOF

  node "$OUT_DIR/render_frames.js" "$HERE" "$FRAMES_DIR" "$BROWSER_BIN" "$DURATION" "$FPS" || true
  CAPTURED="$(ls -1 "$FRAMES_DIR"/frame_*.png 2>/dev/null | wc -l | tr -d ' ')"
fi

# Encode MP4 (1080x1920, 9:16 vertical) + mux audio track
if [ "$CAPTURED" -gt 0 ]; then
  ffmpeg -y -framerate "$FPS" -i "$FRAMES_DIR/frame_%05d.png" -i "$OUT_DIR/track.wav" \
    -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p \
    -c:a aac -b:a 192k -shortest \
    "$OUT_DIR/video.mp4"
else
  # Animated fallback if headless WebGL capture produced 0 frames
  ffmpeg -y -f lavfi -i "color=c=#0c1220:s=${WIDTH}x${HEIGHT}:r=${FPS}:d=${DURATION}" -i "$OUT_DIR/track.wav" \
    -vf "drawbox=x=0:y=1180:w=${WIDTH}:h=740:color=#182030@0.95:t=fill,drawbox=x=390:y=460:w=300:h=560:color=#2b3446@1.0:t=fill,drawbox=x=70:y=1420:w=940:h=190:color=#080c16@0.88:t=fill,drawtext=text='SCP-3008-B · LORONG TANPA UJUNG':fontcolor=#7dd3fc:fontsize=34:x=(w-text_w)/2:y=1455,format=yuv420p" \
    -c:v libx264 -preset veryfast -crf 22 -c:a aac -b:a 192k -shortest \
    "$OUT_DIR/video.mp4"
fi

cp "$OUT_DIR/video.mp4" "$OUT_DIR/final.mp4"
cp "$OUT_DIR/video.mp4" "$HERE/test.mp4"

echo "=== Build Complete: $OUT_DIR/final.mp4 (${DURATION}s, ${WIDTH}x${HEIGHT}) ==="
