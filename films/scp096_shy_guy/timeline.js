// timeline.js — SCP-096 "The Shy Guy" · 40 s · 1080x1920 · 30 fps
// Satu-satunya sumber kebenaran: gambar (index.html), suara (tools.py) dan pemeriksaan (preflight.mjs) membaca file ini.
// Hanya boleh berisi `window.TL = {...}` (export-timeline.mjs & tools.py mengeksekusinya dengan `window` palsu di Node).
//
// Format keyframe:
//   cam   : [t, posX,posY,posZ, tgtX,tgtY,tgtZ, fov, ease, shake]   (koordinat lokal set; ease 0 linear, 1 smoothstep, 2 ease-out, 3 ease-in)
//   track : [[t, nilai, ease?], ...]  ease berlaku untuk segmen yang DIMULAI di keyframe itu (default 1 = smoothstep)
window.TL = {
  dur: 40,
  fps: 30,
  size: [1080, 1920],
  theme: 'horror',

  // Posisi dunia tiap set (supaya tiga ruangan tidak saling menerangi / bertabrakan).
  sets: {
    archive: [0, 0, 0],
    cell:    [40, 0, 0],
    hall:    [-40, 0, 0]
  },

  // ---------------------------------------------------------------- SCENES
  scenes: [
    {
      id: 'photograph', name: 'THE PHOTOGRAPH', t: [0, 7], set: 'archive',
      bg: '#06080a', fog: [0.060], ambient: ['#16202a', 0.55], exposure: 1.0,
      bloom: 0.55, aperture: 0.016,
      label: 'ARSIP FOUNDATION  //  BERKAS 096', rec: false,
      cam: [
        [0.0, 2.4, 1.75, 2.4,   -0.2, 1.2, -3.5,   46, 1, 0.35],
        [2.6, 1.3, 1.60, 0.5,    0.0, 1.4, -3.9,   40, 1, 0.30],
        [5.2, 0.35, 1.50, -1.4,  0.0, 1.5, -3.93,  34, 1, 0.25],
        [6.7, 0.02, 1.50, -2.55, 0.0, 1.5, -3.93,  22, 2, 0.12],
        [7.0, 0.02, 1.50, -2.60, 0.0, 1.5, -3.93,  21, 0, 0.12]
      ]
    },
    {
      id: 'containment', name: 'CONTAINMENT', t: [7, 15], set: 'cell', actor: true,
      bg: '#05070a', fog: [0.075], ambient: ['#1a2630', 0.65], exposure: 1.0,
      bloom: 0.5, aperture: 0.012,
      label: 'SITE-19  //  RUANG KURUNG 096  //  CAM 03', rec: true,
      cam: [
        [7.0,  0.9, 1.45, 1.0,   -1.4, 0.85, -1.4,   40, 1, 0.30],
        [11.0, 0.3, 1.20, 0.3,   -1.35, 0.95, -1.35, 36, 1, 0.28],
        [14.9, -0.35, 1.10, -0.35, -1.35, 1.05, -1.35, 30, 1, 0.26],
        [15.0, -0.35, 1.10, -0.35, -1.35, 1.05, -1.35, 30, 0, 0.26]
      ]
    },
    {
      id: 'scream', name: 'THE SCREAM', t: [15, 24], set: 'cell', actor: true,
      bg: '#05070a', fog: [0.080], ambient: ['#1a2630', 0.6], exposure: 1.0,
      bloom: 0.7, aperture: 0.014,
      label: 'SITE-19  //  RUANG KURUNG 096  //  CAM 03', rec: true,
      cam: [
        [15.0, -0.30, 0.90, -0.30,  -1.35, 1.05, -1.35, 30, 1, 0.30],
        [20.0, -0.70, 1.00, -0.70,  -1.35, 1.10, -1.35, 26, 1, 0.55],
        [21.9, -0.85, 1.12, -0.85,  -1.35, 1.12, -1.35, 22, 2, 0.80],
        [22.0, -0.95, 1.10, -0.95,  -1.35, 1.12, -1.35, 16, 0, 1.50],
        [23.9, -1.00, 1.10, -1.00,  -1.35, 1.12, -1.35, 14, 0, 1.70]
      ]
    },
    {
      id: 'breach', name: 'BREACH', t: [24, 33], set: 'cell', actor: true, door: true,
      bg: '#080506', fog: [0.070], ambient: ['#2a1a1c', 0.6], exposure: 1.05,
      bloom: 0.9, aperture: 0.010,
      label: 'PERINGATAN  //  KEBOCORAN CONTAINMENT', rec: true, alert: true,
      cam: [
        [24.0, 2.1, 1.80, 2.1,   -0.5, 0.9, -1.0,   52, 1, 1.00],
        [27.5, 1.5, 1.40, 1.8,   -1.0, 1.0, -1.0,   46, 1, 1.60],
        [28.0, 1.2, 1.50, 2.0,    2.4, 1.2, 0.5,    50, 0, 2.20],
        [29.0, 0.5, 1.30, 1.6,    1.6, 1.2, 0.4,    48, 1, 2.20],
        [30.0, 1.0, 1.50, 2.2,    1.8, 1.2, 0.4,    48, 1, 2.00],
        [31.5, 1.6, 1.40, 1.2,    3.0, 1.2, 0.7,    45, 1, 2.00],
        [33.0, 1.9, 1.40, 1.0,    3.6, 1.2, 0.8,    44, 0, 1.80]
      ]
    },
    {
      id: 'hallway', name: 'THE HALLWAY', t: [33, 40], set: 'hall', actor: true,
      bg: '#03050a', fog: [0.052], ambient: ['#0e1a20', 0.5], exposure: 1.0,
      bloom: 0.75, aperture: 0.009,
      label: 'LORONG C-4  //  CAM 11', rec: true,
      cam: [
        [33.0, 0.0, 1.55, 2.5,   0.0, 1.4, -30, 36, 1, 0.25],
        [36.5, 0.0, 1.50, 0.5,   0.0, 1.4, -30, 35, 1, 0.35],
        [39.4, 0.0, 1.45, -1.8,  0.0, 1.4, -30, 32, 1, 0.55],
        [40.0, 0.0, 1.45, -2.0,  0.0, 1.4, -30, 31, 0, 0.60]
      ]
    }
  ],

  // ---------------------------------------------------------------- POSE SCP-096 (koordinat lokal set; radian)
  // px,pz,yaw = posisi/hadap · sit = duduk meringkuk · hunch/curl/neck = lengkung punggung/dada/leher
  // face = tangan menutup wajah · reach = tangan menjangkau ke depan · walk = amplitudo langkah · gait = langkah/detik
  // trem = gemetar · jaw = rahang terbuka · hroll/hyaw/hpitch = gerak kepala · claw = jari mencengkeram
  pose: {
    px:   [[0, -1.9], [27.0, -1.9, 1], [28.9, -1.55, 1], [31.2, 2.7, 3], [31.9, 5.5, 1], [33, 5.5], [33.01, 0], [40, 0]],
    pz:   [[0, -1.9], [27.0, -1.9, 1], [28.9, -1.5, 1],  [31.2, 0.5, 3], [31.9, 0.9, 1], [33, 0.9], [33.01, -32, 1], [36, -24, 0], [38, -17, 1], [39.5, -11.5, 1], [40, -10.8]],
    yaw:  [[0, 0.785], [26.8, 0.785, 1], [28.2, 1.05, 1], [31.9, 1.05], [33, 1.05], [33.01, 0], [40, 0]],
    sit:   [[0, 1], [26.7, 1, 1], [28.2, 0, 1], [33, 0], [40, 0]],
    hunch: [[0, 0.55], [14, 0.55, 1], [19, 0.62, 1], [23, 0.70, 1], [26.7, 0.70, 1], [28.4, 0.45, 1], [31, 0.55, 1], [33, 0.55], [33.01, 0.50], [40, 0.58, 1]],
    curl:  [[0, 0.35], [23, 0.45, 1], [26.7, 0.45, 1], [28.4, 0.30, 1], [33.01, 0.30], [40, 0.38, 1]],
    neck:  [[0, -0.20], [20, -0.28, 1], [21.6, -0.60, 2], [22.2, -0.55, 1], [24, -0.45, 1], [27, -0.25, 1], [28.4, 0.35, 1], [33.01, 0.35], [40, 0.55, 1]],
    face:  [[0, 1], [20.5, 1, 1], [23.8, 0.88, 1], [26.7, 0.88, 1], [28.0, 0.0, 1], [33, 0], [40, 0]],
    reach: [[0, 0], [28.6, 0, 1], [29.2, 0.85, 1], [31.9, 0.85, 1], [33, 0], [40, 0]],
    walk:  [[0, 0], [28.6, 0, 1], [29.1, 1.0, 1], [31.9, 1.0, 1], [32.0, 0], [33.01, 0.0], [33.02, 0.75], [40, 0.85, 1]],
    gait:  [[0, 1.3], [28.9, 3.4, 1], [31.9, 3.4], [33.01, 0.95], [40, 1.0]],
    trem:  [[0, 0.06], [11, 0.12, 1], [15, 0.22, 1], [20, 0.80, 1], [22.0, 1.40, 0], [24, 1.30, 1], [27, 1.20, 1], [28.5, 0.3, 1], [33.01, 0.25], [40, 0.35, 1]],
    jaw:   [[0, 0.02], [21.9, 0.02, 1], [22.15, 1.0, 2], [23.2, 0.80, 1], [24, 0.25, 1], [26.5, 0.10, 1], [28.4, 0.9, 1], [30.5, 0.6, 1], [33.01, 0.15], [40, 0.35, 1]],
    hroll: [[0, 0.05], [16, 0.05, 1], [17.4, 0.18, 1], [18.2, -0.10, 1], [19.5, 0.22, 1], [21, 0.05, 1], [27, 0.10, 1], [28.5, 0.0, 1], [33.01, 0.14], [40, 0.20, 1]],
    hyaw:  [[0, 0], [18, 0.0, 1], [19.0, 0.35, 1], [20.4, -0.20, 1], [22, 0.0, 1], [33.01, 0.0], [38, 0.12, 1], [40, 0.0, 1]],
    hpitch:[[0, 0.0], [21.6, 0.0, 1], [22.1, -0.30, 2], [24, -0.10, 1], [33.01, 0.0], [40, 0.10, 1]],
    claw:  [[0, 0.3], [20, 0.6, 1], [22.0, 1.0, 2], [27, 1.0], [28.5, 0.5, 1], [33.01, 0.4], [40, 0.5, 1]]
  },

  // ---------------------------------------------------------------- CAHAYA, PROP & FADE (track global)
  tracks: {
    lampA:   [[0, 0.0], [0.5, 1.0, 1], [7, 1.0]],                              // lampu meja arsip
    lampC:   [[7, 1.0], [14.2, 1.0, 1], [14.5, 0.0, 2], [15.3, 0.9, 1], [21.4, 0.55, 1], [22.0, 1.4, 2], [24, 0.55, 1], [26.5, 0.25, 1], [33, 0.0]], // lampu sangkar sel
    alarm:   [[0, 0], [22.0, 0.0], [22.1, 0.9, 2], [23.9, 0.9, 1], [24, 1.0], [32.2, 1.0, 1], [32.5, 0.0, 2], [33, 0]],   // lampu merah berputar
    strobe:  [[0, 0], [23.9, 0.0], [24.0, 1.0, 2], [24.3, 0.0, 1], [32.3, 0.0]],
    lampH:   [[33, 0.0], [33.5, 1.0, 1], [39.0, 0.85, 1], [39.6, 0.0, 2], [40, 0.0]], // lampu lorong
    door:    [[0, 0], [27.9, 0.0, 0], [28.15, 1.0, 2], [31.0, 1.0, 1], [31.6, 0.05, 0], [33, 0.05]],   // 0 tertutup .. 1 terbuka penuh (dibanting)
    sparks:  [[0, 0], [27.85, 0], [27.9, 1.0, 2], [28.7, 0.0, 1], [33, 0]],
    black:   [[0, 1.0], [0.55, 0.0, 1], [14.6, 0.0], [14.85, 1.0, 1], [15.30, 1.0], [15.34, 0.0], [32.35, 0.0], [32.65, 1.0, 1], [33.3, 1.0], [33.6, 0.0, 1], [39.55, 0.0], [39.86, 1.0, 3], [40, 1.0]],
    flash:   [[0, 0], [21.98, 0.0], [22.0, 0.55, 2], [22.35, 0.0], [23.98, 0.0], [24.0, 0.8, 2], [24.3, 0.0]],
    bloomK:  [[0, 1.0], [21.9, 1.0], [22.0, 2.2, 2], [23, 1.4, 1], [24, 1.0]]
  },

  // Jendela kedip lampu: [t0, t1, laju(kedip/dtk), kedalaman(0..1), seed]. Dipakai pada track bernama sama.
  flick: {
    lampA: [[0.55, 1.70, 16, 0.55, 1], [4.8, 5.1, 20, 0.6, 2]],
    lampC: [[10.6, 10.9, 18, 0.7, 3], [13.4, 14.4, 16, 0.65, 4], [17.8, 18.3, 20, 0.6, 5], [19.4, 21.4, 14, 0.55, 6], [22.2, 24, 22, 0.6, 7], [24, 27.5, 24, 0.7, 8], [27.5, 33, 26, 0.75, 9]],
    lampH: [[33.5, 34.2, 14, 0.5, 11], [36.2, 36.7, 18, 0.6, 12], [37.4, 38.2, 16, 0.65, 13], [38.2, 39.6, 24, 0.8, 14]]
  },

  // ---------------------------------------------------------------- NARASI / DIALOG (audio dari Google AI Studio -> vo/<id>.wav)
  // t..max = jendela tayang & batas durasi di mixer. fx: 'radio' = suara radio petugas.
  lines: [
    { id: 'narr_01',   who: 'NARATOR', t: 1.2,  max: 6.7,  text: 'Berkas nol sembilan enam. Jangan pernah melihat wajahnya. Bahkan lewat sebuah foto.' },
    { id: 'narr_02',   who: 'NARATOR', t: 7.8,  max: 14.0, text: 'Selama tak seorang pun menatap wajahnya, ia hanya duduk. Diam. Menangis pelan.' },
    { id: 'petugas_01', who: 'PETUGAS', t: 15.8, max: 21.2, text: 'Pusat kendali, detak jantung subjek naik. Seseorang baru saja melihat fotonya.', fx: 'radio' },
    { id: 'scream_01', who: 'SCP096',  t: 22.0, max: 25.6, text: '[ jeritan ]', fx: 'scream' },
    { id: 'petugas_02', who: 'PETUGAS', t: 26.4, max: 32.0, text: 'Pintu jebol! Semua mundur, jangan lihat ke arahnya!', fx: 'radio' },
    { id: 'narr_03',   who: 'NARATOR', t: 34.3, max: 39.3, text: 'Satu tatapan sudah cukup. Dan kini, ia berjalan ke arahmu.' }
  ],

  // ---------------------------------------------------------------- SFX (disintesis tools.py; semua di-gate oleh silences)
  // type: bed(kind,t1) whoosh steps paper clack creak boom thump door sparks zap breath shriek riser
  ev: [
    { t: 0.00, type: 'bed', kind: 'hum',  t1: 7.4,  g: 0.55 },
    { t: 0.50, type: 'clack', g: 0.8 },
    { t: 2.10, type: 'paper', g: 0.7 },
    { t: 3.00, type: 'riser', dur: 4.0, g: 0.5 },
    { t: 6.95, type: 'thump', g: 0.9 },

    { t: 6.90, type: 'bed', kind: 'vent', t1: 15.4, g: 0.6 },
    { t: 7.00, type: 'bed', kind: 'hum',  t1: 14.5, g: 0.45 },
    { t: 9.00, type: 'breath', dur: 1.8, g: 0.55 },
    { t: 11.2, type: 'breath', dur: 1.8, g: 0.6 },
    { t: 13.2, type: 'breath', dur: 1.6, g: 0.65 },

    { t: 15.30, type: 'boom', g: 0.8 },
    { t: 15.30, type: 'bed', kind: 'hum', t1: 24.0, g: 0.7 },
    { t: 17.00, type: 'creak', dur: 1.6, g: 0.6 },
    { t: 18.00, type: 'riser', dur: 4.0, g: 0.85 },
    { t: 19.60, type: 'zap', g: 0.7 },
    { t: 20.40, type: 'zap', g: 0.8 },
    { t: 21.20, type: 'zap', g: 0.9 },
    { t: 22.00, type: 'boom', g: 1.0 },
    { t: 22.00, type: 'shriek', dur: 2.2, g: 0.8 },

    { t: 24.00, type: 'zap', g: 1.0 },
    { t: 24.05, type: 'bed', kind: 'alarm', t1: 32.4, g: 0.55 },
    { t: 24.60, type: 'zap', g: 0.8 },
    { t: 25.10, type: 'zap', g: 0.7 },
    { t: 27.85, type: 'sparks', g: 0.9 },
    { t: 27.90, type: 'door', g: 1.0 },
    { t: 29.10, type: 'steps', n: 9, dt: 0.27, g: 1.0, surface: 'concrete' },
    { t: 30.60, type: 'door', g: 0.8 },
    { t: 31.00, type: 'boom', g: 0.9 },
    { t: 31.70, type: 'whoosh', dur: 1.2, g: 0.7 },

    { t: 33.30, type: 'zap', g: 0.8 },
    { t: 33.30, type: 'bed', kind: 'hum', t1: 40, g: 0.65 },
    { t: 33.40, type: 'bed', kind: 'vent', t1: 40, g: 0.45 },
    { t: 34.60, type: 'steps', n: 6, dt: 0.70, g: 0.30, surface: 'tile' },
    { t: 38.80, type: 'steps', n: 4, dt: 0.62, g: 0.60, surface: 'tile' },
    { t: 37.50, type: 'zap', g: 0.6 },
    { t: 38.30, type: 'zap', g: 0.7 },
    { t: 38.90, type: 'zap', g: 0.9 },
    { t: 38.80, type: 'riser', dur: 1.0, g: 0.9 },
    { t: 39.55, type: 'boom', g: 1.0 }
  ],

  // ---------------------------------------------------------------- MUSIK (disintesis; tanpa melodi manis: drone, klaster, detak, riser)
  // kind: dread | tension | breach | hall   · bpm0->bpm1 = detak jantung · int0->int1 = intensitas
  music: [
    { t0: 0.0,  t1: 7.0,  kind: 'dread',   root: 28, int0: 0.30, int1: 0.55, bpm0: 0,  bpm1: 0 },
    { t0: 7.0,  t1: 14.5, kind: 'dread',   root: 28, int0: 0.50, int1: 0.75, bpm0: 48, bpm1: 52 },
    { t0: 15.3, t1: 24.0, kind: 'tension', root: 28, int0: 0.55, int1: 1.00, bpm0: 54, bpm1: 120 },
    { t0: 24.0, t1: 32.4, kind: 'breach',  root: 28, int0: 1.00, int1: 1.00, bpm0: 132, bpm1: 150 },
    { t0: 33.3, t1: 40.0, kind: 'hall',    root: 26, int0: 0.35, int1: 0.95, bpm0: 50, bpm1: 84 }
  ],

  // Keheningan nyata (semua dibungkam kecuali suara): sebelum jeritan & sebelum lorong.
  silences: [
    [14.55, 15.30],
    [32.45, 33.30]
  ]
};
