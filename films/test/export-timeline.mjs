import { writeFile } from "node:fs/promises";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";

const HERE = new URL("./", import.meta.url);
const TIMELINE_PATH = fileURLToPath(
  new URL("timeline.js", HERE)
);
const OUTPUT_PATH = new URL("timeline.json", HERE);

const source = await readFile(TIMELINE_PATH, "utf8");

const script = `
const window = {};
${source}
if (!window.TL) {
  throw new Error("window.TL tidak ditemukan");
}
process.stdout.write(JSON.stringify(window.TL));
`;

const { spawnSync } = await import("node:child_process");

const result = spawnSync(
  process.execPath,
  ["-e", script],
  { encoding: "utf8" }
);

if (result.status !== 0) {
  throw new Error(result.stderr || "Gagal membaca timeline.js");
}

const timeline = JSON.parse(result.stdout);

await writeFile(
  OUTPUT_PATH,
  JSON.stringify(timeline, null, 2),
  "utf8"
);

console.log("Timeline exported successfully");
console.log("Duration:", timeline.dur);
console.log("Scenes:", timeline.scenes?.length || 0);
console.log("Voice lines:", timeline.lines?.length || 0);
