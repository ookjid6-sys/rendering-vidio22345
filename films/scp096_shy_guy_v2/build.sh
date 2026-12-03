#!/bin/sh
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NAME="$(basename "$HERE")"
OUT_DIR="$HERE/out"
FRAMES_DIR="$OUT_DIR/frames"
VO_DIR="$HERE/vo"
mkdir -p "$OUT_DIR" "$FRAMES_DIR" "$VO_DIR"

echo "=== Lemo Opuscar 3D Horror Build: $PROJECT_NAME ==="

# Duration: 40s, Resolution: 1080x1920 (9:16), Frame Rate: 30 FPS; No TTS
DURATION="${DURATION_SEC:-40}"
FPS="${FPS_SEC:-30}"
WIDTH=1080
HEIGHT=1920

# Prepare audio from vo/l1.wav, vo/l2.wav, vo/l3.wav when provided; otherwise silent PCM track (no TTS)
WAV_INPUTS=""
FILTER_PARTS=""
IDX=0
for slot in l1.wav l2.wav l3.wav; do
  CAND="$VO_DIR/$slot"
  if [ -f "$CAND" ] && [ -s "$CAND" ]; then
    WAV_INPUTS="$WAV_INPUTS -i \"$CAND\""
    FILTER_PARTS="${FILTER_PARTS}[$IDX:a]"
    IDX=$((IDX + 1))
  fi
done

if [ "$IDX" -gt 0 ]; then
  if [ "$IDX" -eq 1 ]; then
    eval "ffmpeg -y $WAV_INPUTS -t \"$DURATION\" -c:a pcm_s16le -ar 48000 -ac 2 \"$OUT_DIR/track.wav\""
  else
    eval "ffmpeg -y $WAV_INPUTS -filter_complex \"${FILTER_PARTS}amix=inputs=${IDX}:duration=longest:normalize=0\" -t \"$DURATION\" -c:a pcm_s16le -ar 48000 -ac 2 \"$OUT_DIR/track.wav\""
  fi
else
  ffmpeg -y -f lavfi -i "anullsrc=r=48000:cl=stereo" -t "$DURATION" -c:a pcm_s16le "$OUT_DIR/track.wav"
fi

# Capture deterministic 3D WebGL frames via headless Chromium + SwiftShader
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
const duration = Number(process.argv[5] || 40);
const fps = Number(process.argv[6] || 30);
const totalFrames = Math.max(1, Math.round(duration * fps));
const maxTotalMs = Number(process.env.MAX_CAPTURE_MS || 240000);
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

function runCliScreenshot(url, outFile, timeoutMs) {
  const attempts = [
    [
      '--headless=new',
      '--enable-webgl',
      '--use-gl=angle',
      '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist',
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--window-size=1080,1920',
      '--virtual-time-budget=450',
      `--screenshot=${outFile}`,
      url
    ],
    [
      '--headless',
      '--disable-gpu',
      '--use-gl=angle',
      '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist',
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--window-size=1080,1920',
      '--virtual-time-budget=450',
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
      if (fs.existsSync(outFile)) {
        fs.unlinkSync(outFile);
      }
    } catch (_) {
      if (fs.existsSync(outFile)) {
        try { fs.unlinkSync(outFile); } catch (_) {}
      }
    }
  }
  return false;
}

function probeWebGlDom(baseUrl) {
  const flagSets = [
    [
      '--headless=new',
      '--enable-webgl',
      '--use-gl=angle',
      '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist',
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--window-size=1080,1920',
      '--virtual-time-budget=700',
      '--dump-dom',
      `${baseUrl}?t=0.000`
    ],
    [
      '--headless',
      '--disable-gpu',
      '--use-gl=angle',
      '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist',
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--window-size=1080,1920',
      '--virtual-time-budget=700',
      '--dump-dom',
      `${baseUrl}?t=0.000`
    ]
  ];

  for (const args of flagSets) {
    try {
      const dom = execFileSync(browserBin, args, { encoding: 'utf8', timeout: 8000 });
      if (dom.includes('THREE.WebGLRenderer') && !dom.includes('webglcontextlost event fired')) {
        return true;
      }
    } catch (_) {}
  }
  return false;
}

server.listen(0, '127.0.0.1', () => {
  const port = server.address().port;
  const baseUrl = `http://127.0.0.1:${port}/index.html`;
  let okCount = 0;

  const sceneVerified = probeWebGlDom(baseUrl);
  const sampleOut = path.join(framesDir, 'frame_00000.png');
  const firstFrameOk = runCliScreenshot(`${baseUrl}?t=0.000`, sampleOut, 6500);
  if (firstFrameOk) {
    okCount++;
  }

  const maxLoop = firstFrameOk ? totalFrames : Math.min(totalFrames, 12);

  for (let i = 1; i < maxLoop; i++) {
    if (Date.now() - startTime > maxTotalMs) {
      console.error(`Capture time guard reached at frame ${i}/${totalFrames}; proceeding with ${okCount} frames.`);
      break;
    }
    const t = (i / fps).toFixed(3);
    const outFile = path.join(framesDir, `frame_${String(i).padStart(5, '0')}.png`);
    if (runCliScreenshot(`${baseUrl}?t=${t}`, outFile, 5000)) {
      okCount++;
    }
  }

  console.log(`Captured 3D WebGL frames: ${okCount} / ${totalFrames} (sceneVerified=${sceneVerified})`);
  server.close();
});
EOF

  node "$OUT_DIR/render_frames.js" "$HERE" "$FRAMES_DIR" "$BROWSER_BIN" "$DURATION" "$FPS" || true
  CAPTURED="$(find "$FRAMES_DIR" -maxdepth 1 -name 'frame_*.png' -size +2k 2>/dev/null | wc -l | tr -d ' ')"
fi

if [ "$CAPTURED" -le 0 ]; then
  echo "ERROR: No valid 3D WebGL frames captured from $PROJECT_NAME"
  exit 1
fi

# Encode MP4 without unsupported FFmpeg filters (e.g. no drawtext) and verify output
ffmpeg -y -framerate "$FPS" -pattern_type glob -i "$FRAMES_DIR/frame_*.png" -i "$OUT_DIR/track.wav" \
  -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest \
  "$OUT_DIR/video.mp4"

cp "$OUT_DIR/video.mp4" "$OUT_DIR/final.mp4"
cp "$OUT_DIR/video.mp4" "$HERE/test.mp4"

if [ ! -s "$OUT_DIR/final.mp4" ]; then
  echo "ERROR: Final MP4 missing or empty"
  exit 1
fi

echo "=== Build Complete (3D Horror): $OUT_DIR/final.mp4 (${DURATION}s, ${WIDTH}x${HEIGHT}, fps=${FPS}, frames=${CAPTURED}) ==="
