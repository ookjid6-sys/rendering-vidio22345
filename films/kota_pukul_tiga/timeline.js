window.TL = {
  dur: 75,
  theme: 'horror',
  cam: [
    [0, 960, 540, 1.0, 1],
    [14.5, 1020, 540, 1.08, 1],
    [29.5, 960, 540, 1.12, 1],
    [45.8, 1010, 540, 1.15, 1],
    [62.2, 1060, 540, 1.22, 1],
    [75, 960, 540, 1.1, 0]
  ],
  cast: [
    {
      id: 'ibu_sari',
      who: 'IBU SARI',
      skin: '#e5b38c',
      hair: '#241b26',
      robe: '#8a3319',
      rd: '#5c1f0e'
    },
    {
      id: 'raka',
      who: 'RAKA',
      skin: '#e8b690',
      hair: '#1e1b24',
      robe: '#2563eb',
      rd: '#1e3a8a'
    },
    {
      id: 'anak_kecil',
      who: 'ANAK KECIL',
      skin: '#cbd5e1',
      hair: '#1e293b',
      robe: '#64748b',
      rd: '#475569'
    }
  ],
  scenes: [
    {
      t: [0, 14.5],
      set: 'town',
      title: 'BABAK 1 · KOTA TANPA PETA',
      subtitle: 'Ada sebuah kota kecil yang tidak pernah muncul di peta mana pun.',
      theme: 'horror',
      night: false,
      fx: 'fog',
      sun: true,
      sunX: 1480,
      sunY: 220,
      sunR: 84,
      hill1: '#2b3b4e',
      hill2: '#1f2d3d',
      ground: '#384438',
      actors: [
        { id: 'raka', pos: [700, 820], to: [1140, 820], t0: 1.0, t1: 14.0, dir: 1, h: 270 }
      ]
    },
    {
      t: [14.5, 29.5],
      set: 'town',
      title: 'BABAK 1 · SIANG HARI',
      subtitle: 'Kota itu terlihat sangat normal pada siang hari.',
      theme: 'horror',
      night: false,
      fx: 'dust',
      sun: true,
      sunX: 1120,
      sunY: 190,
      sunR: 88,
      hill1: '#354a61',
      hill2: '#26394d',
      ground: '#435442',
      actors: [
        { id: 'ibu_sari', pos: [680, 820], dir: 1, h: 275 },
        { id: 'raka', pos: [1120, 820], to: [880, 820], t0: 16.0, t1: 25.0, dir: -1, h: 270 }
      ]
    },
    {
      t: [29.5, 34.0],
      set: 'town',
      title: 'BABAK 1 · SENJA KE MALAM',
      subtitle: 'Tapi ketika malam tiba, semuanya berubah.',
      theme: 'horror',
      night: true,
      fx: 'fog',
      sun: false,
      hill1: '#172030',
      hill2: '#111826',
      ground: '#1b2420',
      actors: [
        { id: 'raka', pos: [960, 820], dir: -1, h: 275, face: 'sad' }
      ]
    },
    {
      t: [34.0, 49.8],
      set: 'room',
      title: 'BABAK 2 · PERINGATAN IBU SARI',
      subtitle: 'Jangan pernah membuka pintu setelah pukul tiga pagi.',
      theme: 'horror',
      night: true,
      fx: 'fog',
      actors: [
        { id: 'ibu_sari', pos: [720, 810], dir: 1, h: 295, aF: 1.2 },
        { id: 'raka', pos: [1040, 810], dir: -1, h: 300 }
      ]
    },
    {
      t: [49.8, 62.2],
      set: 'room',
      title: 'BABAK 3 · PUKUL 03.00',
      subtitle: 'Kak, tolong bukain pintunya.',
      theme: 'horror',
      night: true,
      fx: 'fog',
      doorTremor: 0.45,
      doorPresence: 0.6,
      actors: [
        { id: 'raka', pos: [960, 810], to: [1180, 810], t0: 52.0, t1: 61.5, dir: 1, h: 300, tremor: 0.35 }
      ]
    },
    {
      t: [62.2, 65.8],
      set: 'room',
      title: 'BABAK 3 · TELEPON BERDERING',
      subtitle: 'Raka mendekati pintu. Namun sebelum tangannya menyentuh gagang pintu, telepon rumahnya tiba-tiba berdering.',
      theme: 'horror',
      night: true,
      fx: 'fog',
      shake: 0.35,
      doorTremor: 0.65,
      doorPresence: 0.75,
      phoneRinging: true,
      actors: [
        { id: 'raka', pos: [1180, 810], to: [1040, 810], t0: 62.5, t1: 65.5, dir: -1, h: 300, tremor: 0.55 }
      ]
    },
    {
      t: [65.8, 75],
      set: 'room',
      title: 'BABAK 4 · SUARA DARI LUAR',
      subtitle: 'Karena suara itu adalah suaranya sendiri.',
      theme: 'horror',
      night: true,
      fx: 'fog',
      alarm: true,
      shake: 0.75,
      doorTremor: 0.95,
      doorPresence: 1.0,
      doorOpen: 0.16,
      actors: [
        { id: 'raka', pos: [1040, 810], to: [820, 810], t0: 66.0, t1: 71.0, dir: -1, h: 300, tremor: 0.95, face: 'sad' }
      ]
    }
  ],
  lines: [
    { id: 'l01', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.96, t: 0.5, max: 5.2, text: 'Ada sebuah kota kecil yang tidak pernah muncul di peta mana pun.' },
    { id: 'l02', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.96, t: 5.5, max: 9.8, text: 'Tidak ada yang tahu kapan kota itu dibangun.' },
    { id: 'l03', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.96, t: 10.0, max: 14.2, text: 'Tidak ada yang tahu berapa jumlah penduduknya.' },
    { id: 'l04', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.96, t: 14.5, max: 19.5, text: 'Namun, orang-orang yang pernah melewatinya selalu mengatakan hal yang sama.' },
    { id: 'l05', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.98, t: 20.0, max: 24.2, text: 'Kota itu terlihat sangat normal pada siang hari.' },
    { id: 'l06', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.98, t: 24.5, max: 29.0, text: 'Toko-toko buka. Anak-anak bermain. Orang-orang bekerja.' },
    { id: 'l07', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.93, t: 29.5, max: 33.8, text: 'Tapi ketika malam tiba, semuanya berubah.' },
    { id: 'l08', who: 'IBU SARI', voice: 'id-ID-GadisNeural', speed: 1.0, t: 34.0, max: 36.8, text: 'Kamu pendatang baru?' },
    { id: 'l09', who: 'RAKA', voice: 'id-ID-ArdiNeural', speed: 1.0, t: 37.0, max: 39.8, text: 'Iya, Bu. Saya baru pindah ke sini.' },
    { id: 'l10', who: 'IBU SARI', voice: 'id-ID-GadisNeural', speed: 0.96, t: 40.0, max: 43.2, text: 'Kalau begitu, ada satu hal yang harus kamu ingat.' },
    { id: 'l11', who: 'RAKA', voice: 'id-ID-ArdiNeural', speed: 1.0, t: 43.5, max: 45.6, text: 'Apa itu?' },
    { id: 'l12', who: 'IBU SARI', voice: 'id-ID-GadisNeural', speed: 0.92, t: 45.8, max: 49.5, text: 'Jangan pernah membuka pintu setelah pukul tiga pagi.' },
    { id: 'l13', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.96, t: 49.8, max: 52.6, text: 'Malam pertama Raka berjalan seperti biasa.' },
    { id: 'l14', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.95, t: 52.8, max: 55.4, text: 'Sampai sebuah suara terdengar dari luar rumahnya.' },
    { id: 'l15', who: 'ANAK KECIL', voice: 'id-ID-GadisNeural', speed: 1.05, t: 55.6, max: 57.3, text: 'Kak...' },
    { id: 'l16', who: 'ANAK KECIL', voice: 'id-ID-GadisNeural', speed: 1.03, t: 57.5, max: 60.0, text: 'Kak, tolong bukain pintunya.' },
    { id: 'l17', who: 'RAKA', voice: 'id-ID-ArdiNeural', speed: 1.02, t: 60.2, max: 62.0, text: 'Siapa itu?' },
    { id: 'l18', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 1.0, t: 62.2, max: 65.5, text: 'Raka mendekati pintu. Namun sebelum tangannya menyentuh gagang pintu, telepon rumahnya tiba-tiba berdering.' },
    { id: 'l19', who: 'RAKA', voice: 'id-ID-ArdiNeural', speed: 1.03, t: 65.8, max: 67.1, text: 'Halo?' },
    { id: 'l20', who: 'IBU SARI', voice: 'id-ID-GadisNeural', speed: 1.08, t: 67.2, max: 69.0, text: 'JANGAN BUKA PINTUNYA!' },
    { id: 'l21', who: 'RAKA', voice: 'id-ID-ArdiNeural', speed: 1.06, t: 69.2, max: 70.4, text: 'Bu? Kenapa?' },
    { id: 'l22', who: 'IBU SARI', voice: 'id-ID-GadisNeural', speed: 0.95, t: 70.5, max: 74.0, text: 'Karena anak kecil yang kamu dengar itu sudah meninggal dua puluh tahun lalu.' },
    { id: 'l23', who: 'NARATOR', voice: 'id-ID-ArdiNeural', speed: 0.95, t: 74.2, max: 74.9, text: 'Raka mundur beberapa langkah.' }
  ],
  ev: [
    { t: 0.5, type: 'bed', kind: 'wind', t1: 34.0, g: 0.45 },
    { t: 34.0, type: 'bed', kind: 'hall', t1: 75.0, g: 0.35 },
    { t: 46.0, type: 'toll', f: 110, g: 0.7 },
    { t: 55.5, type: 'steps', n: 5, dt: 0.45, g: 0.6, surface: 'stone' },
    { t: 62.2, type: 'bell', f: 880, g: 0.75 },
    { t: 67.2, type: 'shatter', g: 0.75 }
  ],
  music: [
    { t0: 0, t1: 34, mode: 'aeolian', root: 48, kind: 'lament' },
    { t0: 34, t1: 75, mode: 'aeolian', root: 45, kind: 'lament' }
  ],
  silences: [
    [33.8, 34.0],
    [49.5, 49.8]
  ]
};
