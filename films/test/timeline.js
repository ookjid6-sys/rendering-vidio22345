window.TL = {
  // 1. Durasi Total Video (dalam detik)
  dur: 30,

  // 2. Tema Visual Global (opsi: 'default', 'horror', 'history', 'fantasy', 'comedy', 'scifi')
  theme: 'history',

  // 3. Kamera Keyframe Global (Opsional: [t, x, y, zoom, ease])
  // ease: 0 = linear, 1 = smooth (smoothstep), 2 = ease-out
  cam: [
    [0, 960, 540, 1.0, 0],
    [15, 1100, 540, 1.2, 1],
    [30, 960, 540, 1.0, 0]
  ],

  // 4. Daftar Karakter Global (Cast)
  // Tempat mendefinisikan tampilan dasar karakter agar tidak perlu ditulis ulang di tiap scene
  cast: [
    {
      id: 'pahlawan',
      who: 'PAHLAWAN',
      robe: '#c8321f',     // Warna baju utama (VERM, ULTRA, ROSE, VERD, AZURE, dll.)
      rd: '#8f2214',       // Warna bayangan baju
      hair: '#5a3a1c',     // Warna rambut
      beard: null,         // Warna janggut (misal: '#ffffff' atau null)
      cape: '#22379a',     // Warna jubah belakang (atau null)
      helm: false,         // Helm ksatria (true / false)
      hat: null,           // Topi khusus (misal: 'merlin' atau null)
      crown: false,        // Mahkota emas (true / false)
      weapon: { len: 110, ang: 0 }, // Senjata pedang (len: panjang, ang: sudut rotasi)
      staff: false,        // Tongkat penyihir (true / false)
      bundle: false        // Buntalan tas (true / false)
    },
    {
      id: 'penasihat',
      who: 'PENASIHAT',
      robe: '#4f86c6',
      rd: '#2f5c97',
      hair: '#cfd0e6',
      beard: '#cfd0e6',
      hat: 'merlin',
      staff: true
    }
  ],

  // 5. Daftar Adegan (Scenes)
  scenes: [
    {
      // Waktu adegan berjalan [t_mulai, t_selesai]
      t: [0, 15],

      // Judul / Banner Utama & Subtitle Adegan (Opsional)
      title: "BABAK PERTAMA",
      subtitle: "Perjalanan Dimulai",

      // Override Tema & Lingkungan Per Adegan (Opsional)
      theme: 'history',
      night: false,        // Mode malam (true / false)
      fx: 'dust',          // Efek visual adegan ('fog', 'snow', 'stars', 'dust', 'none')
      cloud: '#8e8fb0',    // Warna awan

      // Elemen Matahari / Bulan (Opsional)
      sun: true,
      sunX: 1520,
      sunY: 220,
      sunR: 84,

      // Warna Lapisan Latar Belakang & Tanah (Opsional)
      hill1: '#8e8fb0',
      hill2: '#3f8f7a',
      ground: '#6b4423',
      groundRim: '#472a14',
      groundY: 800,

      // Posisi Kamera Spesifik Adegan (Jika `cam` global tidak dipakai)
      cam: [960, 540, 1.0],

      // Aktor yang muncul di adegan ini
      actors: [
        {
          id: 'pahlawan',
          pos: [400, 805],  // Posisi awal [X, Y]
          to: [850, 805],   // Posisi akhir gerakan jalan [X, Y] (Opsional)
          t0: 2,            // Waktu mulai berjalan
          t1: 10,           // Waktu selesai berjalan
          dir: 1,           // Arah hadap (1 = kanan, -1 = kiri)
          h: 300,           // Tinggi karakter (default: 300)
          kneel: 0          // Pose berlutut (0 = berdiri, 1 = berlutut penuh)
        },
        {
          id: 'penasihat',
          pos: [1400, 800],
          dir: -1,
          aF: 1.5           // Elevasi/posisi tangan depan
        }
      ]
    },

    {
      t: [15, 30],
      theme: 'horror',
      night: true,
      fx: 'fog',
      cam: [1060, 540, 1.15],
      actors: [
        {
          id: 'pahlawan',
          pos: [850, 805],
          dir: 1,
          weapon: { len: 120, ang: 0.5 }
        },
        {
          id: 'penasihat',
          pos: [1200, 800],
          dir: -1,
          aF: 2.2
        }
      ]
    }
  ],

  // 6. Narasi dan Dialog Karakter
  // Karakter yang `who`-nya aktif pada detik `t` otomatis menggerakkan mulut & muncul di subtitle scroll
  lines: [
    {
      id: 'l1',
      who: 'NARATOR',
      voice: 'bm_george',
      speed: 0.93,
      t: 1.5,
      max: 8.0,
      text: "Pada zaman dahulu kala, sebuah keputusan besar harus diambil."
    },
    {
      id: 'l2',
      who: 'PAHLAWAN',
      voice: 'am_adam',
      speed: 0.98,
      t: 8.5,
      max: 13.0,
      text: "Kita tidak bisa berdiam diri lagi di tempat ini."
    },
    {
      id: 'l3',
      who: 'PENASIHAT',
      voice: 'bm_lewis',
      speed: 0.92,
      t: 16.0,
      max: 22.0,
      text: "Waspadalah, kegelapan di depan jauh lebih pekat dari yang kau bayangkan."
    }
  ],

  // 7. Efek Suara & SFX (ev)
  // Tipe yang didukung: whoosh, bed, bell, toll, steps, stone, unsheathe, strain, swell, horn, cloth, battle, clash, shatter, water, splash, cheer, hall, goblet
  ev: [
    { t: 0.5, type: 'whoosh', dur: 2.0, g: 0.6 },
    { t: 1.0, type: 'bed', kind: 'wind', t1: 14.5, g: 0.4 },
    { t: 2.5, type: 'steps', n: 6, dt: 0.5, g: 0.7, surface: 'stone' },
    { t: 15.0, type: 'bed', kind: 'fire', t1: 29.0, g: 0.5 },
    { t: 16.2, type: 'unsheathe', g: 0.8 }
  ],

  // 8. Segmen Musik Latar (music)
  // mode: 'dorian', 'aeolian', 'mixolydian', 'ionian'
  // kind: 'awe', 'lament', 'folk', 'rise', 'battle', 'dawn', 'camelot'
  music: [
    { t0: 0, t1: 15, mode: 'dorian', root: 50, kind: 'rise' },
    { t0: 15, t1: 30, mode: 'aeolian', root: 50, kind: 'lament' }
  ],

  // 9. Jeda Hening Musik (silences)
  silences: [
    [14.0, 15.0]
  ]
};
