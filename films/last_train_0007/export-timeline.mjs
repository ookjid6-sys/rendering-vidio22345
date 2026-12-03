// timeline.js -> timeline.json, sekaligus validasi timeline.
import { readFile, writeFile } from 'node:fs/promises';
const src = await readFile(new URL('timeline.js', import.meta.url), 'utf8');
const win = {}; new Function('window', src)(win); const TL = win.TL;
const die = m => { throw new Error(m); };
for (const [name, list] of [['scenes', TL.scenes.map(s => s.t)], ['shots', TL.shots]]) {
  list.forEach((s, i) => { if (s[0] !== (i ? list[i-1][1] : 0)) die(`${name}: celah/tumpang tindih di index ${i}`); });
  if (list.at(-1)[1] !== TL.dur) die(`${name}: tidak berakhir di ${TL.dur}`);
}
TL.lines.forEach((l, i) => { if (l.max <= l.t || l.max > TL.dur || (i && l.t < TL.lines[i-1].max)) die(`slot suara salah: ${l.id}`); });
await writeFile(new URL('timeline.json', import.meta.url), JSON.stringify(TL, null, 2));
console.log('OK timeline:', TL.dur, 'detik,', TL.scenes.length, 'scene,', TL.shots.length, 'shot,', TL.lines.length, 'suara');
