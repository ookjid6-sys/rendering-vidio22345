// Pemeriksaan statis sebelum render: durasi, cakupan scene, kamera, pose, baris suara, file yang dibutuhkan.
// Pakai: node preflight.mjs [--audio]   (--audio = wajib semua vo/<id>.wav ada)
import { readFile, access } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import path from "node:path";

const HERE = fileURLToPath(new URL("./", import.meta.url));
const needAudio = process.argv.includes("--audio");
const errs = [], warn = [];
const E = m => errs.push(m), Wn = m => warn.push(m);

const src = await readFile(path.join(HERE, "timeline.js"), "utf8");
const r = spawnSync(process.execPath, ["-e", `const window={};${src}\nprocess.stdout.write(JSON.stringify(window.TL))`], { encoding: "utf8" });
if (r.status !== 0) { console.error("timeline.js gagal dieksekusi:\n" + r.stderr); process.exit(1); }
const TL = JSON.parse(r.stdout);

if (TL.dur !== 40) E(`dur harus 40, ditemukan ${TL.dur}`);
if (TL.fps !== 30) E(`fps harus 30, ditemukan ${TL.fps}`);
if (!TL.size || TL.size[0] !== 1080 || TL.size[1] !== 1920) E("size harus [1080,1920]");

// scene: berurutan, tanpa celah, 0..dur
let cur = 0;
for (const s of TL.scenes) {
  if (Math.abs(s.t[0] - cur) > 1e-6) E(`scene ${s.id}: mulai ${s.t[0]} tapi scene sebelumnya berakhir ${cur}`);
  cur = s.t[1];
  if (!TL.sets[s.set]) E(`scene ${s.id}: set '${s.set}' tidak ada di TL.sets`);
  if (!s.cam || s.cam.length < 2) E(`scene ${s.id}: kamera minimal 2 keyframe`);
  else {
    for (const k of s.cam) if (k.length !== 10) E(`scene ${s.id}: keyframe kamera harus 10 elemen: ${JSON.stringify(k)}`);
    for (let i = 1; i < s.cam.length; i++) if (s.cam[i][0] < s.cam[i - 1][0]) E(`scene ${s.id}: keyframe kamera tidak berurutan`);
    if (s.cam[0][0] > s.t[0] + 1e-6) E(`scene ${s.id}: kamera mulai terlambat`);
    if (s.cam[s.cam.length - 1][0] < s.t[1] - 1e-6) Wn(`scene ${s.id}: keyframe kamera terakhir ${s.cam.at(-1)[0]} < akhir scene ${s.t[1]} (ditahan)`);
  }
}
if (Math.abs(cur - TL.dur) > 1e-6) E(`scene berakhir di ${cur}, bukan ${TL.dur}`);

// track: urut waktu & numerik
const chk = (name, a) => {
  if (!Array.isArray(a) || !a.length) return E(`track ${name} kosong`);
  for (let i = 0; i < a.length; i++) {
    if (typeof a[i][0] !== "number" || typeof a[i][1] !== "number") E(`track ${name}[${i}] bukan angka`);
    if (i && a[i][0] < a[i - 1][0]) E(`track ${name}[${i}] tidak berurutan`);
  }
};
for (const [k, v] of Object.entries(TL.pose)) chk("pose." + k, v);
for (const [k, v] of Object.entries(TL.tracks)) chk("tracks." + k, v);
for (const k of Object.keys(TL.flick || {})) if (!TL.tracks[k]) E(`flick.${k} tidak punya track bernama sama`);

// suara
const ids = new Set();
for (const l of TL.lines) {
  if (ids.has(l.id)) E(`id suara ganda: ${l.id}`); ids.add(l.id);
  if (!(l.max > l.t)) E(`baris ${l.id}: max <= t`);
  if (l.max > TL.dur) E(`baris ${l.id}: melewati durasi`);
  if (!TL.scenes.some(s => l.t >= s.t[0] && l.max <= s.t[1] + 0.01)) Wn(`baris ${l.id} (${l.t}-${l.max}) melintasi batas scene`);
  if (needAudio) { try { await access(path.join(HERE, "vo", l.id + ".wav")); } catch { E(`vo/${l.id}.wav belum ada`); } }
}
// sfx & musik
const SFX = new Set(["bed", "whoosh", "steps", "paper", "clack", "creak", "boom", "thump", "door", "sparks", "zap", "breath", "shriek", "riser"]);
for (const e of TL.ev) { if (!SFX.has(e.type)) E(`tipe sfx tidak dikenal: ${e.type}`); if (e.t < 0 || e.t > TL.dur) E(`sfx di luar durasi: ${e.type}@${e.t}`); }
const KINDS = new Set(["dread", "tension", "breach", "hall"]);
for (const m of TL.music) if (!KINDS.has(m.kind)) E(`musik kind tidak dikenal: ${m.kind}`);
if ((TL.silences || []).length < 2) Wn("kurang dari 2 keheningan");

// file wajib
for (const f of ["index.html", "rigmath.js", "timeline.js", "cues.js", "tools.py", "build.sh", "export-timeline.mjs", "package.json"]) {
  try { await access(path.join(HERE, f)); } catch { E(`file wajib tidak ada: ${f}`); }
}
// path berbahaya
for (const f of ["index.html", "build.sh", "tools.py"]) {
  try { const s = await readFile(path.join(HERE, f), "utf8"); if (/films\/test/.test(s)) E(`${f} menunjuk ke films/test`); } catch {}
}

warn.forEach(w => console.log("WARN :", w));
errs.forEach(e => console.log("ERROR:", e));
console.log(errs.length ? `\nPREFLIGHT GAGAL (${errs.length} error)` : `\nPREFLIGHT OK (${warn.length} peringatan) — dur ${TL.dur}s, ${TL.scenes.length} scene, ${TL.lines.length} baris suara, ${TL.ev.length} sfx`);
process.exit(errs.length ? 1 : 0);
