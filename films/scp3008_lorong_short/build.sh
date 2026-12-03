#!/bin/sh
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NAME="$(basename "$HERE")"
OUT_DIR="$HERE/out"
FRAMES_DIR="$OUT_DIR/frames"
OVERLAYS_DIR="$OUT_DIR/overlays"
mkdir -p "$OUT_DIR" "$FRAMES_DIR" "$OVERLAYS_DIR"

echo "=== Lemo Opuscar True 3D WebGL Build: $PROJECT_NAME ==="

# Duration in seconds (60-120s range for YouTube Shorts; default 80s)
DURATION="${DURATION_SEC:-80}"
FPS="${FPS_SEC:-12}"
WIDTH=1080
HEIGHT=1920

# External audio track (no TTS): use user audio if present, otherwise silent track matching DURATION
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
const converterBin = process.argv[3];

const acts = [
  { id: 'scene1', badge: 'SCENE 1 · LORONG SHOWROOM TAK BERUJUNG', role: 'CATATAN PENYINTAS', sub: 'Aku masuk mencari pintu keluar, tapi lorong ini terus menyambung ke dalam kabut.' },
  { id: 'scene2', badge: 'SCENE 2 · SAAT LAMPU MEREDUP', role: 'PENYINTAS', sub: 'Para pegawai di antara meja dan rak mulai berubah saat lampu toko meredup.' },
  { id: 'scene3', badge: 'SCENE 3 · TEROR MALAM HARI', role: 'CATATAN PENYINTAS', sub: 'Mereka tidak lagi berbicara—hanya mengejar dalam gelap di balik rak dan meja.' },
  { id: 'scene4', badge: 'SCENE 4 · TOKO TELAH TUTUP', role: 'SCP-3008-1', sub: 'Toko telah tutup. Silakan tinggalkan area... jika kamu bisa menemukan jalan keluarnya.' }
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

# Capture deterministic 3D WebGL frames via persistent headless Chromium + SwiftShader
CAPTURED=0
BROWSER_BIN="$(command -v chromium || command -v chromium-browser || command -v google-chrome || true)"

if [ -n "$BROWSER_BIN" ] && command -v node >/dev/null 2>&1; then
  cat << 'EOF' > "$OUT_DIR/render_frames.js"
const http = require('http');
const fs = require('fs');
const path = require('path');
const { execFileSync, spawn } = require('child_process');
const net = require('net');

const rootDir = process.argv[2];
const framesDir = process.argv[3];
const browserBin = process.argv[4];
const duration = Number(process.argv[5] || 80);
const fps = Number(process.argv[6] || 12);
const totalFrames = Math.max(1, Math.round(duration * fps));
const maxTotalMs = Number(process.env.MAX_CAPTURE_MS || 300000);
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

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer();
    srv.listen(0, '127.0.0.1', () => {
      const p = srv.address().port;
      srv.close(() => resolve(p));
    });
    srv.on('error', reject);
  });
}

function sendCdpCommand(ws, id, method, params) {
  return new Promise((resolve, reject) => {
    const onMessage = (raw) => {
      try {
        const msg = JSON.parse(String(raw));
        if (msg.id === id) {
          ws.off('message', onMessage);
          if (msg.error) reject(new Error(msg.error.message || method));
          else resolve(msg.result);
        }
      } catch (_) {}
    };
    ws.on('message', onMessage);
    ws.send(JSON.stringify({ id, method, params: params || {} }));
  });
}

async function waitForDevToolsWs(port, timeoutMs) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      if (res.ok) {
        const list = await res.json();
        const page = Array.isArray(list) ? (list.find((t) => t.type === 'page') || list[0]) : null;
        if (page && page.webSocketDebuggerUrl) {
          return page.webSocketDebuggerUrl;
        }
      }
    } catch (_) {}
    await new Promise((r) => setTimeout(r, 200));
  }
  return null;
}

async function captureWithPersistentCdp(baseUrl) {
  const cdpPort = await getFreePort();
  const profileDir = path.join(framesDir, '.cdp-profile');
  fs.mkdirSync(profileDir, { recursive: true });

  const proc = spawn(
    browserBin,
    [
      '--headless=new',
      `--remote-debugging-port=${cdpPort}`,
      `--user-data-dir=${profileDir}`,
      '--enable-webgl',
      '--use-gl=angle',
      '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist',
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--window-size=1080,1920',
      'about:blank'
    ],
    { stdio: 'ignore' }
  );

  let okCount = 0;
  let sceneVerified = false;
  let msgId = 1;
  let ws = null;

  try {
    const wsUrl = await waitForDevToolsWs(cdpPort, 12000);
    if (!wsUrl || typeof WebSocket === 'undefined') {
      throw new Error('CDP WebSocket endpoint unavailable');
    }

    ws = new WebSocket(wsUrl);
    await new Promise((resolve, reject) => {
      ws.addEventListener('open', resolve, { once: true });
      ws.addEventListener('error', reject, { once: true });
    });

    const cdp = (method, params) => sendCdpCommand(ws, msgId++, method, params);
    await cdp('Page.enable');
    await cdp('Runtime.enable');
    await cdp('Emulation.setDeviceMetricsOverride', {
      width: 1080,
      height: 1920,
      deviceScaleFactor: 1,
      mobile: false
    });

    await cdp('Page.navigate', { url: `${baseUrl}?t=0.000` });
    await new Promise((r) => setTimeout(r, 600));

    const initCheck = await cdp('Runtime.evaluate', {
      expression: `JSON.stringify({
        ready: Boolean(window.__SCENE_READY),
        frameOk: Boolean(window.__FRAME_RENDERED_OK),
        lost: Boolean(window.__CONTEXT_LOST),
        info: window.__SCENE_INFO || null,
        errors: window.__WEBGL_ERRORS || []
      })`,
      returnByValue: true
    });
    const parsedInit = JSON.parse(initCheck.result && initCheck.result.value ? initCheck.result.value : '{}');
    sceneVerified = Boolean(parsedInit.ready && parsedInit.frameOk && !parsedInit.lost && parsedInit.info && parsedInit.info.rendererType === 'THREE.WebGLRenderer');
    if (parsedInit.info) {
      console.log('WebGL Scene Info:', JSON.stringify(parsedInit.info));
    }

    for (let i = 0; i < totalFrames; i++) {
      if (Date.now() - startTime > maxTotalMs) {
        console.error(`Capture time guard reached at frame ${i}/${totalFrames}; proceeding with ${okCount} frames.`);
        break;
      }
      const t = (i / fps).toFixed(3);
      const outFile = path.join(framesDir, `frame_${String(i).padStart(5, '0')}.png`);
      try {
        const evalRes = await cdp('Runtime.evaluate', {
          expression: `(() => {
            if (typeof window.__renderAtTime === 'function') {
              window.__renderAtTime(${t});
            }
            return Boolean(window.__FRAME_RENDERED_OK && !window.__CONTEXT_LOST);
          })()`,
          returnByValue: true
        });
        const frameOk = Boolean(evalRes && evalRes.result && evalRes.result.value);
        if (!frameOk) {
          continue;
        }
        const shot = await cdp('Page.captureScreenshot', { format: 'png' });
        if (shot && shot.data) {
          const buf = Buffer.from(shot.data, 'base64');
          if (buf.length > 2048) {
            fs.writeFileSync(outFile, buf);
            okCount++;
          }
        }
      } catch (_) {
        if (fs.existsSync(outFile)) {
          try { fs.unlinkSync(outFile); } catch (_) {}
        }
      }
    }
  } finally {
    if (ws) {
      try { ws.close(); } catch (_) {}
    }
    try { proc.kill('SIGKILL'); } catch (_) {}
    try { fs.rmSync(profileDir, { recursive: true, force: true }); } catch (_) {}
  }

  return { okCount, sceneVerified };
}

async function captureWithCliFallback(baseUrl) {
  let okCount = 0;
  let sceneVerified = false;
  for (let attempt = 0; attempt < 3 && !sceneVerified; attempt++) {
    try {
      const probeStdout = execFileSync(
        browserBin,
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
          '--virtual-time-budget=800',
          '--dump-dom',
          `${baseUrl}?t=0.000`
        ],
        { encoding: 'utf8', timeout: 8000 }
      );
      if (probeStdout.includes('THREE.WebGLRenderer') && !probeStdout.includes('webglcontextlost event fired')) {
        sceneVerified = true;
      }
    } catch (_) {}
  }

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
          '--headless=new',
          '--enable-webgl',
          '--use-gl=angle',
          '--use-angle=swiftshader',
          '--enable-unsafe-swiftshader',
          '--ignore-gpu-blocklist',
          '--no-sandbox',
          '--disable-dev-shm-usage',
          '--window-size=1080,1920',
          '--virtual-time-budget=500',
          `--screenshot=${outFile}`,
          url
        ],
        { stdio: 'ignore', timeout: 5500 }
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
  return { okCount, sceneVerified };
}

server.listen(0, '127.0.0.1', async () => {
  const port = server.address().port;
  const baseUrl = `http://127.0.0.1:${port}/index.html`;
  let res = { okCount: 0, sceneVerified: false };

  try {
    res = await captureWithPersistentCdp(baseUrl);
  } catch (err) {
    console.error('Persistent CDP capture fallback:', err && err.message ? err.message : err);
  }

  if (res.okCount === 0) {
    res = await captureWithCliFallback(baseUrl);
  }

  console.log(`Captured 3D WebGL frames: ${res.okCount} / ${totalFrames} (sceneVerified=${res.sceneVerified})`);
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

ffmpeg -y -framerate "$FPS" -pattern_type glob -i "$FRAMES_DIR/frame_*.png" -i "$OUT_DIR/track.wav" \
  -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest \
  "$OUT_DIR/video.mp4"

cp "$OUT_DIR/video.mp4" "$OUT_DIR/final.mp4"
cp "$OUT_DIR/video.mp4" "$HERE/test.mp4"

echo "=== Build Complete (True 3D WebGL): $OUT_DIR/final.mp4 (${DURATION}s, ${WIDTH}x${HEIGHT}, frames=${CAPTURED}) ==="
