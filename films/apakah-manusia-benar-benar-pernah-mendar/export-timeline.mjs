import { writeFile, readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const HERE = new URL("./", import.meta.url);
const source = await readFile(fileURLToPath(new URL("timeline.js", HERE)), "utf8");
const script = `
const window = {};
${source}
if (!window.TL) throw new Error("window.TL tidak ditemukan");
process.stdout.write(JSON.stringify(window.TL.resolve({})));
`;
const result = spawnSync(process.execPath, ["-e", script], { encoding: "utf8" });
if (result.status !== 0) throw new Error(result.stderr || "Gagal membaca timeline.js");
const timeline = JSON.parse(result.stdout);
await writeFile(new URL("timeline.json", HERE), JSON.stringify(timeline, null, 2), "utf8");
console.log("Timeline exported successfully");
console.log("Duration (perkiraan):", timeline.dur);
