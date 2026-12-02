import { timeline, DUR } from "./timeline.js";
import { writeFile } from "node:fs/promises";

const output = {
  title: timeline.title,
  fps: timeline.fps,
  dur: DUR,
  scenes: timeline.scenes
};

await writeFile(
  new URL("./timeline.json", import.meta.url),
  JSON.stringify(output, null, 2),
  "utf8"
);

console.log("Timeline exported successfully");
