import { readFileSync, existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const full = path.join(HERE, "vo", "full.wav");
if (!existsSync(full)) {
  console.log("vo/full.wav tidak ada, split dilewati (pakai vo/l1.wav dst jika sudah ada)");
  process.exit(0);
}
const TL = JSON.parse(readFileSync(path.join(HERE, "timeline.json"), "utf8"));
for (const l of TL.lines) {
  const a = Math.max(0, l.t - 0.06);
  const d = l.e + 0.06 - a;
  const out = path.join(HERE, "vo", l.id + ".wav");
  const r = spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-i", full, "-ss", a.toFixed(3), "-t", d.toFixed(3), "-ac", "1", "-c:a", "pcm_s16le", out], { encoding: "utf8" });
  if (r.status !== 0) { console.error(r.stderr); process.exit(1); }
  console.log("split", l.id, a.toFixed(2), "+", d.toFixed(2));
}
