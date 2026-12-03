// Mengekspor window.TL dari timeline.js menjadi timeline.json (dibaca oleh tools.py / pemeriksaan).
import { writeFile, readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const HERE = new URL("./", import.meta.url);
const source = await readFile(fileURLToPath(new URL("timeline.js", HERE)), "utf8");
const script = `
const window = {};
${source}
if (!window.TL) throw new Error("window.TL tidak ditemukan");
process.stdout.write(JSON.stringify(window.TL));
`;
const r = spawnSync(process.execPath, ["-e", script], { encoding: "utf8" });
if (r.status !== 0) throw new Error(r.stderr || "Gagal membaca timeline.js");
const tl = JSON.parse(r.stdout);
await writeFile(new URL("timeline.json", HERE), JSON.stringify(tl, null, 2), "utf8");
console.log("Timeline exported successfully");
console.log("Duration:", tl.dur, "| Scenes:", tl.scenes?.length || 0, "| Voice lines:", tl.lines?.length || 0);
