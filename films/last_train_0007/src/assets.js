// Semua aset dikunci di sini: satu palet, satu model per karakter, satu kereta, satu stasiun.
import * as THREE from 'three';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const PAL = { skin:'#d9a07c', hair:'#17151b', hoodie:'#1f3566', pants:'#17181d', shoe:'#e9e9ee', bag:'#6b4a32',
  coat:'#3a3d44', shade:'#0b0c10', pale:'#b9b4b0', train:'#1c3158', trim:'#b08d57', inside:'#8d9488', seat:'#5a2630',
  tile:'#8f9690', floor:'#55575c', lamp:'#ffe9bd' };
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function tex(w, h, draw, rx = 1, ry = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; return t;
}
const noise = (base, amt, grid, rx, ry) => tex(256, 256, (g, w, h) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${rnd() > .5 ? '255,255,255' : '0,0,0'},${rnd() * amt})`; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 3, 1 + rnd() * 3); }
  if (grid) { g.strokeStyle = 'rgba(0,0,0,.45)'; g.lineWidth = 3; for (let i = 0; i <= w; i += grid) { g.strokeRect(i, -4, 0, h + 8); g.strokeRect(-4, i, w + 8, 0); } }
}, rx, ry);
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .75, ...o });
export const MAT = {};
for (const k of ['skin','hair','shoe','bag','coat','pale','trim','inside','seat']) MAT[k] = std(PAL[k]);
Object.assign(MAT, {
  hoodie: std('#ffffff', { map: noise(PAL.hoodie, .12, 0, 2, 2), roughness: .9 }),
  pants: std(PAL.pants, { roughness: .9 }), coat: std('#ffffff', { map: noise(PAL.coat, .14, 0, 2, 3), roughness: .92 }),
  shade: new THREE.MeshBasicMaterial({ color: PAL.shade }),
  white: std('#f4f1ec', { roughness: .3 }), iris: std('#3b2114', { roughness: .2 }), black: std('#08070a', { roughness: .3 }),
  lip: std('#8a4a45'), mouth: std('#2a0f12'), glint: new THREE.MeshBasicMaterial({ color: '#ffffff' }),
  train: std(PAL.train, { roughness: .35, metalness: .45 }), steel: std('#9aa0a8', { roughness: .3, metalness: .8 }),
  dark: std('#15161a'), wood: std('#6a4a2e'),
  tile: std('#ffffff', { map: noise(PAL.tile, .1, 32, 10, 2), roughness: .45 }),
  floor: std('#ffffff', { map: noise(PAL.floor, .16, 64, 12, 3), roughness: .5 }),
  yellow: std('#c9a227'), glass: std('#6f8fb8', { transparent: true, opacity: .13, roughness: .05, metalness: .6, depthWrite: false }),
  lamp: new THREE.MeshBasicMaterial({ color: PAL.lamp }), cabin: new THREE.MeshBasicMaterial({ color: '#e8f0d8' })
});
function mesh(p, geo, m, x = 0, y = 0, z = 0) { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = !m.transparent; p.add(o); return o; }
const box = (p, m, x, y, z, w, h, d) => mesh(p, new THREE.BoxGeometry(w, h, d), m, x, y, z);
const ball = (p, m, x, y, z, sx, sy = sx, sz = sx) => { const o = mesh(p, new THREE.SphereGeometry(1, 28, 20), m, x, y, z); o.scale.set(sx, sy, sz); return o; };
function seg(p, m, a, b, r1, r2) { // tungkai membulat meruncing
  const A = V(...a), d = V(...b).sub(A), L = d.length();
  const o = mesh(p, new THREE.CylinderGeometry(r2, r1, L, 18), m); o.position.copy(A).addScaledVector(d, .5); o.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
  ball(p, m, ...a, r1); ball(p, m, ...b, r2); return o;
}
const lathe = (p, m, pts, sz = 1) => { const o = mesh(p, new THREE.LatheGeometry(pts.map(q => new THREE.Vector2(q[0], q[1])), 36), m); o.scale.z = sz; return o; };
const grp = (p, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); return g; };
const tube = (p, m, pts, r) => mesh(p, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(q => V(...q))), 24, r, 8), m);

// ---------- KARAKTER (model final, dibuat dari satu fungsi) ----------
function skeleton(o) {
  const root = new THREE.Group(), hips = grp(root, 0, o.hip), spine = grp(hips), neck = grp(spine, 0, o.torso);
  const head = grp(neck, 0, o.neck);
  const legs = [-1, 1].map(s => { const up = grp(hips, s * o.leg, 0), low = grp(up, 0, -o.hip * .5); return { up, low }; });
  const arms = [-1, 1].map(s => { const up = grp(spine, s * o.shoulder, o.torso - .08), low = grp(up, s * .04, -o.arm); return { up, low, s }; });
  root.userData = { root, hips, spine, neck, head, legs, arms, hipH: o.hip };
  return root.userData;
}
export function buildArya() {
  const u = skeleton({ hip: .82, torso: .52, neck: .24, leg: .11, shoulder: .23, arm: .27 });
  lathe(u.spine, MAT.hoodie, [[0,-.06],[.19,-.05],[.2,.08],[.19,.2],[.23,.38],[.23,.46],[.15,.54],[.07,.57],[0,.57]], .68);
  ball(u.hips, MAT.pants, 0, -.03, 0, .185, .11, .13);
  ball(u.spine, MAT.hoodie, 0, .47, -.12, .15, .11, .09); // tudung
  for (const s of [-1, 1]) tube(u.spine, MAT.white, [[s*.05,.52,.11],[s*.06,.42,.17],[s*.065,.31,.16]], .007);
  tube(u.spine, MAT.bag, [[.18,.5,.09],[.05,.34,.17],[-.1,.17,.15],[-.23,.02,.07]], .018);
  tube(u.spine, MAT.bag, [[.18,.5,-.09],[0,.3,-.17],[-.23,.02,-.06]], .018);
  box(u.spine, MAT.bag, -.25, -.04, .02, .1, .17, .22); box(u.spine, MAT.trim, -.305, -.01, .02, .012, .03, .05);
  for (const l of u.legs) {
    seg(l.up, MAT.pants, [0,0,0], [0,-.4,0], .095, .072); seg(l.low, MAT.pants, [0,0,0], [0,-.34,0], .072, .058);
    ball(l.low, MAT.shoe, 0, -.368, .055, .085, .06, .15); box(l.low, MAT.white, 0, -.4, .055, .15, .03, .27);
  }
  for (const a of u.arms) {
    seg(a.up, MAT.hoodie, [0,0,0], [a.s*.04,-.27,0], .082, .064); seg(a.low, MAT.hoodie, [0,0,0], [0,-.23,.02], .064, .05);
    ball(a.low, MAT.skin, 0, -.29, .03, .045, .062, .035); seg(a.low, MAT.skin, [-a.s*.025,-.27,.05], [-a.s*.045,-.32,.07], .017, .013);
  }
  seg(u.neck, MAT.skin, [0,0,0], [0,.1,0], .062, .058);
  const h = u.head; ball(h, MAT.skin, 0, .015, 0, .185, .215, .175);
  for (const s of [-1, 1]) ball(h, MAT.skin, s*.183, .015, -.01, .028, .05, .028);
  ball(h, MAT.skin, 0, -.012, .178, .027, .034, .032);
  u.eyes = [-1, 1].map(s => {
    const e = grp(h, s*.07, .048, .143); ball(e, MAT.white, 0, 0, 0, .047, .047, .036);
    const iris = grp(e); ball(iris, MAT.iris, 0, 0, .03, .025, .027, .011); ball(iris, MAT.black, 0, 0, .039, .012, .013, .005); ball(iris, MAT.glint, .008, .01, .044, .005);
    const lid = grp(e); const l = mesh(lid, new THREE.SphereGeometry(.051, 24, 12, 0, Math.PI*2, 0, Math.PI*.5), MAT.skin); l.scale.z = .84;
    return { e, iris, lid };
  });
  u.brows = [-1, 1].map(s => { const b = grp(h, s*.074, .115, .17); seg(b, MAT.hair, [-.036,0,-.002*s], [.036,0,.002*s], .01, .01); return b; });
  u.mouth = grp(h, 0, -.078, .163); u.hole = ball(u.mouth, MAT.mouth, 0, 0, 0, .036, .007, .012); u.lip = tube(u.mouth, MAT.lip, [[-.04,.002,0],[0,-.004,.012],[.04,.002,0]], .006);
  // rambut pendek, sedikit berantakan
  const cap = mesh(h, new THREE.SphereGeometry(1, 32, 18, 0, Math.PI*2, 0, Math.PI*.52), MAT.hair, 0, .065, -.012); cap.scale.set(.2, .2, .195); cap.rotation.x = -.38;
  ball(h, MAT.hair, 0, .04, -.055, .188, .17, .14);
  const tuft = (a, b, r) => { seg(h, MAT.hair, a, b, r, .016); };
  for (let i = 0; i < 9; i++) { const x = -.14 + i*.035; tuft([x*.8,.21,.08], [x-.035,.15+(i%3)*.018,.18-Math.abs(x)*.35], .026); }
  for (let i = 0; i < 12; i++) { const a = i/12*Math.PI*2; tuft([Math.sin(a)*.09,.23,Math.cos(a)*.09-.02], [Math.sin(a+.5)*.16,.225+(i%2)*.025,Math.cos(a+.5)*.145-.03], .032); }
  return u;
}
// blank=true: versi pantulan, kepala pucat tanpa wajah. Tubuh dan mantel identik.
export function buildPassenger(blank = false) {
  const u = skeleton({ hip: 1.02, torso: .66, neck: .25, leg: .1, shoulder: .24, arm: .38 });
  lathe(u.spine, MAT.coat, [[0,-.08],[.18,-.07],[.17,.2],[.24,.52],[.22,.62],[.08,.7],[0,.7]], .65);
  u.skirt = grp(u.hips); lathe(u.skirt, MAT.coat, [[.29,-.68],[.24,-.4],[.18,0]], .72).material.side = THREE.DoubleSide;
  for (const l of u.legs) { seg(l.up, MAT.pants, [0,0,0], [0,-.5,0], .085, .065); seg(l.low, MAT.pants, [0,0,0], [0,-.45,0], .065, .05); ball(l.low, MAT.black, 0, -.47, .06, .08, .055, .15); }
  for (const a of u.arms) { seg(a.up, MAT.coat, [0,0,0], [a.s*.04,-.38,0], .078, .058); seg(a.low, MAT.coat, [0,0,0], [0,-.34,0], .058, .045); ball(a.low, MAT.pale, 0, -.42, 0, .035, .085, .025); }
  for (const s of [-1, 1]) { const c = box(u.spine, MAT.coat, s*.11, .68, .04, .05, .17, .2); c.rotation.z = -s*.35; }
  for (let i = 0; i < 3; i++) ball(u.spine, MAT.black, .035, .15+i*.15, .16, .02);
  const h = u.head; ball(h, blank ? MAT.pale : MAT.shade, 0, 0, .015, .14, .19, .135);
  const hood = mesh(h, new THREE.SphereGeometry(1, 32, 20, Math.PI*.82, Math.PI*1.36), MAT.coat, 0, .015, 0); hood.scale.set(.19, .24, .19);
  const brim = mesh(h, new THREE.CylinderGeometry(.2, .23, .03, 32), MAT.coat, 0, .18, .02); brim.rotation.x = .16;
  lathe(h, MAT.coat, [[.19,0],[.16,.1],[.09,.14],[0,.15]]).position.y = .18;
  return u;
}
// ---------- KERETA (z lokal +1.5 = sisi peron) ----------
export function buildTrain() {
  const g = new THREE.Group(), doors = [], T = MAT.train;
  box(g, MAT.floor, 0, -.08, 0, 14, .16, 3); box(g, MAT.dark, 0, -.4, 0, 13.4, .5, 2.6);
  box(g, MAT.inside, 0, 2.76, 0, 14, .1, 3); box(g, T, 0, 2.92, 0, 13.8, .24, 2.8);
  for (const x of [-5, -4, 4, 5]) { const w = mesh(g, new THREE.CylinderGeometry(.34, .34, 2.4, 24), MAT.dark, x, -.62, 0); w.rotation.x = Math.PI/2; }
  for (const s of [-1, 1]) {
    const z = s*1.5, door = s > 0;
    for (const [a, b] of door ? [[-7,-.85],[.85,7]] : [[-7,7]]) {
      const c = (a+b)/2, w = b-a;
      box(g, T, c, .47, z, w, .94, .1); box(g, MAT.inside, c, .47, z-s*.065, w, .94, .03);
      box(g, T, c, 2.47, z, w, .5, .1); box(g, MAT.inside, c, 2.47, z-s*.065, w, .5, .03);
      box(g, MAT.trim, c, .86, z+s*.06, w, .06, .02); box(g, MAT.trim, c, 2.3, z+s*.06, w, .03, .02);
    }
    for (const x of door ? [-6.85,-5,-3,-1.05,1.05,3,6.85] : [-6.85,-5,-3,-1.05,1.05,2.6,6.85]) { box(g, T, x, 1.58, z, door && Math.abs(x) < 2 ? .4 : .14, 1.3, .12); }
    box(g, MAT.glass, door ? -3.9 : 0, 1.58, z, door ? 6.1 : 13.8, 1.28, .01); if (door) box(g, MAT.glass, 3.9, 1.58, z, 6.1, 1.28, .01);
    // bangku memanjang
    for (const [a, b] of [[-6.6,-1.2],[1.2,6.6]]) { box(g, MAT.seat, (a+b)/2, .45, s*1.12, b-a, .14, .55); box(g, MAT.seat, (a+b)/2, .72, s*1.37, b-a, .42, .1); box(g, MAT.steel, (a+b)/2, .2, s*1.15, b-a, .36, .35); }
  }
  for (const s of [-1, 1]) {
    const d = grp(g, s*.42, 0, 1.52); d.userData.s = s; doors.push(d);
    box(d, T, 0, .47, 0, .84, .94, .07); box(d, T, 0, 2.28, 0, .84, .4, .07);
    for (const x of [-.37, .37]) box(d, T, x, 1.5, 0, .1, 1.2, .07);
    box(d, MAT.glass, 0, 1.5, 0, .66, 1.18, .01); box(d, MAT.trim, -s*.32, 1.1, .05, .03, .3, .03);
  }
  box(g, T, 0, 2.6, 1.5, 1.7, .24, .1);
  for (const x of [-7, 7]) { box(g, T, x, 1.35, 0, .14, 2.9, 3.05); box(g, MAT.dark, x*.989, 1.1, 0, .03, 2.1, 1); }
  for (const x of [-5.2,-2.6,0,2.6,5.2]) box(g, MAT.cabin, x, 2.69, 0, 1.5, .04, .22);
  for (const z of [-.75, .75]) { const r = mesh(g, new THREE.CylinderGeometry(.022, .022, 13, 10), MAT.steel, 0, 2.28, z); r.rotation.z = Math.PI/2;
    for (let x = -6; x <= 6; x += .8) { const ring = mesh(g, new THREE.TorusGeometry(.075, .014, 8, 20), MAT.trim, x, 2.08, z); ring.rotation.y = Math.PI/2; box(g, MAT.dark, x, 2.19, z, .02, .16, .03); } }
  for (const x of [-1.05, 1.05]) for (const z of [-1.05, 1.05]) mesh(g, new THREE.CylinderGeometry(.025, .025, 2.7, 12), MAT.steel, x, 1.35, z);
  for (const x of [-7.08, 7.08]) for (const z of [-.8, .8]) ball(g, MAT.lamp, x, .45, z, .09);
  return { g, doors };
}
// ---------- STASIUN ----------
export function buildStation() {
  const g = new THREE.Group();
  box(g, MAT.floor, 0, -.2, 3.2, 40, .4, 6.8); box(g, MAT.yellow, 0, .005, .12, 40, .02, .16);
  box(g, MAT.dark, 0, -1.2, -2, 40, .2, 4);
  for (const z of [-1.1, -2.5]) box(g, MAT.steel, 0, -1.02, z, 40, .09, .09);
  for (let x = -19; x < 20; x += .8) box(g, MAT.wood, x, -1.09, -1.8, .22, .08, 2.4);
  box(g, MAT.tile, 0, 2, -4.1, 40, 6.6, .2); box(g, MAT.train, 0, 2.55, -3.97, 40, .22, .05);
  box(g, MAT.dark, 0, 5.4, 1, 40, .3, 11);
  for (const x of [-10.5, 10.5]) { // mulut terowongan
    const t = mesh(g, new THREE.TorusGeometry(2.15, .38, 12, 32, Math.PI), MAT.tile, x, .8, -1.8); t.rotation.y = Math.PI/2;
    const hole = mesh(g, new THREE.CircleGeometry(2.1, 32, 0, Math.PI), MAT.shade, x, .8, -1.8); hole.rotation.y = x < 0 ? Math.PI/2 : -Math.PI/2;
    box(g, MAT.shade, x, -.1, -1.8, .02, 1.9, 4.2);
  }
  for (const x of [-9, -4.5, 4.5, 9]) { box(g, MAT.tile, x, 2.6, 3.9, .45, 5.4, .45); box(g, MAT.trim, x, .15, 3.9, .55, .3, .55); }
  for (let x = -12; x <= 12; x += 4) { box(g, MAT.dark, x, 4.35, 1.2, 1.9, .14, .45); box(g, MAT.lamp, x, 4.26, 1.2, 1.7, .05, .3); for (const s of [-.7,.7]) box(g, MAT.dark, x+s, 4.85, 1.2, .03, 1, .03); }
  for (const x of [-3.6, 4]) { const b = grp(g, x, 0, 4.6); for (let i = 0; i < 3; i++) { box(b, MAT.wood, 0, .5, -.2+i*.18, 2, .06, .15); box(b, MAT.wood, 0, .75+i*.18, .32, 2, .13, .05); } for (const s of [-.85,.85]) { box(b, MAT.dark, s, .25, 0, .08, .5, .5); box(b, MAT.dark, s, .75, .35, .08, .6, .06); } }
  for (const x of [-6, 0, 6]) { const p = mesh(g, new THREE.PlaneGeometry(2.4, .6), new THREE.MeshBasicMaterial({ map: tex(512, 128, (c) => { c.fillStyle = '#13243f'; c.fillRect(0,0,512,128); c.fillStyle = '#e8dcc0'; c.font = 'bold 58px sans-serif'; c.textAlign = 'center'; c.fillText('PERON 7', 256, 84); }) }), x, 3.3, -3.98); }
  // jam digital besar
  const canvas = document.createElement('canvas'); canvas.width = 512; canvas.height = 200;
  const ct = new THREE.CanvasTexture(canvas); ct.colorSpace = THREE.SRGBColorSpace;
  const clock = grp(g, 1.75, 2.85, 1); box(clock, MAT.dark, 0, 0, -.1, 1.7, .72, .16);
  mesh(clock, new THREE.PlaneGeometry(1.58, .62), new THREE.MeshBasicMaterial({ map: ct }), 0, 0, 0).castShadow = false;
  for (const s of [-.6,.6]) box(g, MAT.dark, 1.75+s, 4.2, .9, .05, 2.1, .05);
  let shown = '';
  const setClock = s => { if (s === shown) return; shown = s; const c = canvas.getContext('2d'); c.fillStyle = '#080a0c'; c.fillRect(0,0,512,200); c.fillStyle = '#ff5a36'; c.shadowColor = '#ff3010'; c.shadowBlur = 24; c.font = 'bold 150px monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 256, 108); ct.needsUpdate = true; };
  setClock('00:07');
  return { g, setClock };
}
export function buildTunnel() {
  const g = new THREE.Group(), lamps = [];
  box(g, std('#0d1118'), 0, 1.5, -9, 60, 9, .2); box(g, std('#0d1118'), 0, 1.5, 5.5, 60, 9, .2);
  for (let i = 0; i < 12; i++) for (const z of [-8.8, 5.3]) { const l = grp(g, 0, 0, z); box(l, MAT.lamp, 0, 2.1, 0, .5, .07, .05); box(l, std('#232a36'), 1.8, 1.5, 0, .25, 5, .15); l.userData.i = i; lamps.push(l); }
  return { g, lamps };
}
