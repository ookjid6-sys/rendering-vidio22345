// Animasi: render(t) murni fungsi waktu, agar aman dirender paralel.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { buildArya, buildPassenger, buildTrain, buildStation, buildTunnel } from './assets.js';
const TL = window.TL, W = innerWidth, H = innerHeight;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.prepend(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color('#05070d'); scene.fog = new THREE.Fog('#070a12', 12, 34);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .18;
const camera = new THREE.PerspectiveCamera(50, W/H, .08, 80);
const hemi = new THREE.HemisphereLight('#9fb4e0', '#2a2018', 1); scene.add(hemi);
const key = new THREE.DirectionalLight('#ffe3b0', 1.8); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0004; key.shadow.normalBias = .02;
Object.assign(key.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9 }); scene.add(key, key.target);
const rim = new THREE.DirectionalLight('#5f86ff', 1.2); rim.position.set(-6, 3, -5); scene.add(rim);
const points = [0, 1, 2].map(() => { const p = new THREE.PointLight('#fff0cc', 5, 9, 1.8); scene.add(p); return p; });
const fill = new THREE.PointLight('#8fa8e8', 0, 3, 1.5); scene.add(fill);

const station = buildStation(), train = buildTrain(), tunnel = buildTunnel();
scene.add(station.g, train.g, tunnel.g);
const arya = buildArya(), other = buildArya(), man = buildPassenger();
scene.add(arya.root, other.root, man.root);
// Pantulan jendela: salinan aset yang sama, dicerminkan pada bidang dinding belakang kereta.
const MIRROR = -3.3, mirror = new THREE.Group(); mirror.scale.z = -1; mirror.position.z = 2*MIRROR; scene.add(mirror);
const rArya = buildArya(), rMan = buildPassenger(true); mirror.add(rArya.root, rMan.root);

const C = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const S = (t, a, b) => { const x = C((t-a)/(b-a)); return x*x*(3-2*x); };
const L = (a, b, k) => a + (b-a)*k;

// p: {x,z,ry,walk(fase),amt,sit,fear,headY,headX,look,talk,run}
function pose(u, t, p) {
  const sit = p.sit || 0, amt = p.amt || 0, ph = p.walk || 0, fear = p.fear || 0, run = p.run || 0;
  u.root.visible = true; u.root.position.set(p.x, 0, p.z); u.root.rotation.y = p.ry || 0;
  const breathe = Math.sin(t*(2 + fear*5));
  u.hips.position.y = L(u.hipH, .64, sit) + Math.abs(Math.sin(ph))*.05*amt + breathe*.004;
  u.spine.rotation.set(run*.25 - fear*.07 + breathe*.012, Math.sin(ph)*.08*amt, 0);
  u.legs.forEach((l, i) => {
    const w = Math.sin(ph + i*Math.PI);
    l.up.rotation.x = L(w*(.5 + run*.35)*amt, -1.5, sit);
    l.low.rotation.x = L(Math.max(0, Math.cos(ph + i*Math.PI))*(.8 + run*.7)*amt, 1.5, sit);
  });
  u.arms.forEach((a, i) => {
    a.up.rotation.x = L(-Math.sin(ph + i*Math.PI)*(.45 + run*.4)*amt - fear*.35, -.5, sit);
    a.up.rotation.z = a.s*(.04 + fear*.12 + breathe*.012);
    a.low.rotation.x = L(-.18 - amt*.25 - run*.9 - fear*1.0, -.7, sit);
  });
  if (u.skirt) u.skirt.rotation.x = -sit*1.25;
  u.head.rotation.set((p.headX || 0) + Math.sin(t*1.3)*.015, p.headY || 0, Math.sin(t*.9)*.012*(1 + fear));
  if (!u.eyes) return;
  const blink = Math.max(0, 1 - Math.abs((t % 3.1) - 2.9)/.09);
  const lx = (p.look || 0) + (fear > .5 ? Math.sin(t*23)*.004 : 0);
  u.eyes.forEach(e => { e.lid.rotation.x = L(L(-.35, -1.05, fear), 1.5, blink); e.iris.position.x = lx; e.iris.scale.setScalar(1 - fear*.22); e.iris.position.z = fear*.007; });
  u.brows.forEach((b, i) => { b.position.y = .115 + fear*.025; b.rotation.z = (i ? -1 : 1)*fear*.38; });
  const talk = p.talk ? Math.abs(Math.sin(t*13))*.7 + .3*Math.abs(Math.sin(t*7.3)) : 0;
  const open = Math.max(talk*.8, fear*.75);
  u.hole.visible = open > .06; u.hole.scale.set(.036 - fear*.008, .006 + open*.028, .012); u.lip.visible = open <= .06;
}
const speaking = (t) => TL.lines.find(l => t >= l.t && t <= l.t + ((window.CUES || {})[l.id] || l.max - l.t));

function actors(t) {
  const line = speaking(t), talk = line?.who === 'ARYA';
  for (const u of [arya, other, man, rArya, rMan]) u.root.visible = false;
  let a;
  if (t < 7) {           // S1: berjalan, melihat sekitar, menoleh ke kereta
    const k = S(t, .2, 2.6), turn = S(t, 3, 4);
    a = { x: L(1.6, -.1, k), z: L(2.5, 1.5, k), ry: L(-2.1, -1.35, turn) + S(t, 5.6, 6.6)*-1.4, walk: k*13, amt: S(t,.2,.5)*(1 - S(t,2.2,2.6)),
      headY: Math.sin(t*2.2)*.55*(1 - turn), look: Math.sin(t*2.2)*.012, fear: S(t, 4, 5)*.18, talk };
    if (t > 6) { const w = S(t, 6, 7); a.z = L(1.5, .35, w); a.x = L(-.1, 0, w); a.walk = w*7; a.amt = Math.sin(w*Math.PI); a.ry = Math.PI; }
  } else if (t < 15) {   // S2: masuk, berjalan di gerbong, memperhatikan
    const k = S(t, 7, 8.2), m = S(t, 8.2, 11.5);
    a = { x: L(0, 2.3, m), z: L(.35, -1.75, k), ry: L(Math.PI, Math.PI/2, S(t, 7.7, 8.5)), walk: k*8 + m*10, amt: Math.max(Math.sin(k*Math.PI), Math.sin(m*Math.PI)),
      headY: Math.sin(t*2.4)*.4*(1 - S(t, 10, 11)), look: Math.sin(t*3)*.01, fear: S(t, 11, 13)*.2 };
  } else if (t < 23) {   // S3: menoleh ke jendela, lalu takut
    a = { x: L(2.3, 3.2, S(t, 15, 17)), z: -1.75, ry: Math.PI/2, walk: S(t, 15, 17)*8, amt: Math.sin(S(t, 15, 17)*Math.PI),
      headY: S(t, 17.6, 18.8)*.85 - S(t, 20.8, 21.3)*.25, look: S(t, 17.2, 18)*.012, fear: S(t, 19, 21.4), talk };
  } else if (t < 32) {   // S4: menoleh perlahan ke kursi, membeku
    a = { x: 3.2, z: -1.75, ry: Math.PI/2, headY: L(.6, -.18, S(t, 23.2, 25.6)) + (t > 29 ? -S(t, 29, 29.8)*.45 : 0),
      look: t > 28.4 ? -.016*S(t, 28.4, 28.9) : 0, fear: L(.55, 1, S(t, 27.3, 28)), talk };
  } else if (t < 37.2) { // S5: berlari keluar, berhenti, melihat jam
    const k = S(t, 32.2, 33.1), o = S(t, 33, 34.6);
    a = { x: L(3.2, 0, k), z: L(L(-1.75, -1.4, k), 2.2, o), ry: o > 0 ? L(0, .35, S(t, 34.4, 35.2)) + S(t, 35.4, 36)*1.2 : -Math.PI/2*(1 - S(t, 32.8, 33.2)),
      walk: k*14 + o*15, amt: Math.max(Math.sin(k*Math.PI), Math.sin(o*Math.PI)), run: 1 - S(t, 34, 34.6), fear: .75, headX: -S(t, 35.5, 36.1)*.4 };
    if (t < 32.2) { a.run = 0; a.ry = Math.PI/2 - Math.PI*S(t, 32, 32.2)*1; }
  } else a = { x: .75, z: 1.9, ry: Math.PI - .25, fear: .8 };
  pose(arya, t, a);

  // Penumpang
  const seat = { x: 4.9, z: -2.75, ry: Math.PI, sit: 1, headX: .08 };
  if (t >= 7 && t < 23) pose(man, t, seat);
  else if (t >= 27.3 && t < 32.6) pose(man, t, { x: 2.52, z: -1.78, ry: Math.PI/2, headX: .22 + S(t, 29, 31.5)*.12 });
  if (t >= 17.4 && t < 23) { // pantulan: Arya normal, penumpang tanpa wajah
    pose(rArya, t, a); pose(rMan, t, { ...seat, headY: S(t, 18.6, 20.2)*1.15 });
  }
  if (t >= 37.2) pose(other, t, { x: 1.75, z: -2.75, ry: S(t, 37.6, 38.8)*.0, sit: 1, headY: L(-.9, 0, S(t, 37.8, 38.9)), headX: .02 });
  return line;
}
const v = a => new THREE.Vector3(...a);
function render(t) {
  const line = actors(t);
  const inside = t >= 7 && t < 32, exit = t >= 32;
  station.g.visible = !inside; tunnel.g.visible = inside;
  // kereta: datang dari terowongan kiri; di dalam, pusat gerbong tetap
  const arrive = 1 - Math.pow(1 - C((t - 2.4)/3.6), 3);
  train.g.visible = t > 2.4; train.g.position.set(t < 7 ? L(-24, 0, arrive) : 0, 0, -1.8);
  const open = t < 7 ? S(t, 6, 6.5) : t < 8.6 ? 1 - S(t, 8.1, 8.6) : t >= 32 ? S(t, 32, 32.6) - S(t, 34.6, 35.4) : 0;
  train.doors.forEach(d => d.position.x = d.userData.s*(.42 + open*.78));
  tunnel.lamps.forEach(l => { const moving = t > 15 ? t*11 : t*2; l.position.x = ((l.userData.i*5 - moving) % 60 + 60) % 60 - 30; });
  station.setClock(t >= 34.2 && t < 36.3 ? '00:08' : '00:07');

  let power = 1;
  if (t > 8.8 && t < 9.5) power = Math.sin(t*67) > 0 ? 1 : .12;
  if (t > 26.5 && t < 27.3) power = .015;
  if (t > 31.2 && t < 32 && Math.sin(t*51) > .6) power = .35;
  hemi.intensity = (inside ? .75 : .65)*power; key.intensity = (inside ? 1.0 : 1.9)*power; rim.intensity = (inside ? .7 : 1.4)*power;
  scene.environmentIntensity = .2*power;
  if (inside) { key.position.set(4, 2.65, -.9); key.target.position.set(2.5, 0, -2.2); key.castShadow = false; }
  else { key.position.set(3, 8, 6); key.target.position.set(0, 0, 0); key.castShadow = true; }
  points.forEach((p, i) => { p.position.set(inside ? [-.2, 2.8, 5.4][i] : [-4, 0, 4][i], inside ? 2.45 : 3.9, inside ? -1.8 : 1.4); p.intensity = (inside ? 3.2 : 9)*power; });
  scene.fog.near = inside ? 9 : 10;

  const s = TL.shots.find(s => t >= s[0] && t < s[1]) || TL.shots[TL.shots.length - 1];
  const k = S(t, s[0], s[1]);
  camera.position.copy(v(s[2]).lerp(v(s[4]), k));
  const target = v(s[3]).lerp(v(s[5]), k);
  const shake = (t > 27.3 && t < 28) ? (28 - t)*.025 : (t > 32.2 && t < 34 ? .018 : (inside && t > 15 ? .004 : 0));
  camera.position.x += Math.sin(t*47)*shake; camera.position.y += Math.sin(t*61)*shake;
  camera.fov = s[6]; camera.updateProjectionMatrix(); camera.lookAt(target);
  const close = s[7] === 'close-up';
  fill.position.copy(camera.position); fill.intensity = close ? .7*power : 0;

  renderer.render(scene, camera);
  document.getElementById('sub').textContent = line ? line.text : '';
  document.getElementById('black').style.opacity = Math.max(1 - S(t, 0, .6), t >= 39.35 ? 1 : 0);
}
window.DUR = TL.dur; window.EV = TL.ev; window.render = render;
render(0); window.READY = true;
