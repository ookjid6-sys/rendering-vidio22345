// PREVIEW ANIMASI — "Langkah di Belakangmu" (creepypasta) | 1080x1920 @30fps | 24 s
// Timeline yang sama dipakai untuk versi LAMA dan BARU.
// pos/to/t0/t1 = aksi tunggal (dipahami versi lama). track = keyframe (dipakai versi baru).
window.TL = {
  dur: 24,
  theme: 'horror',
  cam: [
    [0, 760, 760, 1.0, 1], [3, 870, 760, 1.08, 1], [6, 990, 740, 1.2, 1], [9, 1010, 720, 1.3, 1],
    [9, 1180, 760, 1.0, 1], [12, 1100, 760, 1.05, 1], [16, 960, 780, 1.25, 1],
    [16, 1080, 760, 1.1, 1], [19, 1000, 800, 1.4, 1], [21, 930, 860, 1.9, 1],
    [21, 880, 880, 2.6, 1], [24, 870, 880, 3.0, 0]
  ],
  cast: [
    { id: 'raka', who: 'RAKA', robe: '#3d4f63', rd: '#26303d', hair: '#2b211c' },
    { id: 'sosok', who: 'SOSOK', robe: '#d8d4e6', rd: '#a8a4c0', hair: '#0a0a12', skin: '#cfd0e6' }
  ],
  scenes: [
    { t: [0, 9], night: true, fx: 'fog', ground: '#2a2f2a', hill1: '#1b2030', hill2: '#141a22',
      actors: [
        { id: 'raka', pos: [700, 1020], to: [1000, 1020], t0: .8, t1: 5, dir: 1, h: 320,
          track: [
            { t: 0, x: 700, y: 1020, dir: 1 }, { t: .8 }, { t: 5, x: 1000 },
            { t: 6.2, dir: -1 }, { t: 6.6, aF: 0 }, { t: 7.4, aF: 1.4 }, { t: 8.6, aF: 0 }
          ] }
      ] },
    { t: [9, 16], night: true, fx: 'fog', ground: '#2a2f2a', hill1: '#1b2030', hill2: '#141a22',
      actors: [
        { id: 'raka', pos: [1000, 1020], to: [820, 1020], t0: 11, t1: 13.5, dir: 1, h: 320, face: 'sad',
          track: [
            { t: 9, x: 1000, y: 1020, dir: 1, face: 'sad' }, { t: 11 }, { t: 13.5, x: 820 },
            { t: 14 }, { t: 15.4, kneel: 1, aF: 2.4 }
          ] },
        { id: 'sosok', pos: [1350, 1020], dir: -1, h: 360 }
      ] },
    { t: [16, 24], night: true, fx: 'fog', ground: '#1f231f', hill1: '#141826', hill2: '#0f141b',
      actors: [
        { id: 'raka', pos: [820, 1020], dir: 1, h: 320, kneel: 1, aF: 2.4, face: 'sad' },
        { id: 'sosok', pos: [1350, 1020], to: [1020, 1020], t0: 16.5, t1: 21, dir: -1, h: 360, face: 'angry',
          track: [
            { t: 16, x: 1350, y: 1020, dir: -1, face: 'angry' }, { t: 16.5 }, { t: 18.2, x: 1220 },
            { t: 19 }, { t: 21, x: 1020 }, { t: 22.5, aF: 3 }
          ] }
      ] }
  ],
  lines: [
    { id: 'l1', who: 'NARRATOR', voice: 'manual', speed: 1, t: .5, max: 8.5,
      text: 'Setiap malam aku pulang lewat jalan ini. Malam itu, ada langkah lain di belakangku.' },
    { id: 'l2', who: 'NARRATOR', voice: 'manual', speed: 1, t: 9.2, max: 15.5,
      text: 'Saat aku menoleh... sosok itu sudah berdiri di sana.' },
    { id: 'l3', who: 'NARRATOR', voice: 'manual', speed: 1, t: 16.2, max: 23.5,
      text: 'Dan setiap kali aku berkedip, dia semakin dekat.' }
  ],
  ev: [
    { t: 0, type: 'bed', kind: 'wind', t1: 24, g: 1.0 },
    { t: .9, type: 'steps', n: 6, dt: .7, surface: 'stone', g: .9 },
    { t: 7.8, type: 'swell', dur: 1.4, g: .6 },
    { t: 9, type: 'toll', f: 90, g: .8 },
    { t: 11.1, type: 'steps', n: 4, dt: .6, surface: 'stone', g: .7 },
    { t: 14, type: 'cloth', g: .8 },
    { t: 16.6, type: 'steps', n: 6, dt: .75, surface: 'stone', g: .9 },
    { t: 19, type: 'swell', dur: 2, g: .8 },
    { t: 21, type: 'toll', f: 70, g: .9 }
  ],
  music: [
    { t0: 0, t1: 12, kind: 'lament', root: 45, mode: 'aeolian' },
    { t0: 12, t1: 24, kind: 'awe', root: 43, mode: 'aeolian' }
  ],
  silences: []
};
