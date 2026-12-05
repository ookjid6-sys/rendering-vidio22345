(function () {
  const DUR = 75;

  function clamp(v, a, b) {
    return Math.max(a, Math.min(b, v));
  }

  function lerp(a, b, t) {
    return a + (b - a) * clamp(t, 0, 1);
  }

  const SEGMENTS = [
    {
      start: 0, end: 5.5,
      id: 'l01', who: 'NARATOR',
      text: 'Ada sebuah kota kecil yang tidak pernah muncul di peta mana pun.',
      badge: 'BABAK 1 · KOTA TANPA PETA',
      mode: 'town', duskFactor: 0.05, zoom: 1.0
    },
    {
      start: 5.5, end: 10.0,
      id: 'l02', who: 'NARATOR',
      text: 'Tidak ada yang tahu kapan kota itu dibangun.',
      badge: 'BABAK 1 · KOTA TANPA PETA',
      mode: 'town', duskFactor: 0.12, zoom: 1.03
    },
    {
      start: 10.0, end: 14.5,
      id: 'l03', who: 'NARATOR',
      text: 'Tidak ada yang tahu berapa jumlah penduduknya.',
      badge: 'BABAK 1 · KOTA TANPA PETA',
      mode: 'town', duskFactor: 0.2, zoom: 1.05
    },
    {
      start: 14.5, end: 20.0,
      id: 'l04', who: 'NARATOR',
      text: 'Namun, orang-orang yang pernah melewatinya selalu mengatakan hal yang sama.',
      badge: 'BABAK 1 · KOTA TANPA PETA',
      mode: 'town', duskFactor: 0.28, zoom: 1.07
    },
    {
      start: 20.0, end: 24.5,
      id: 'l05', who: 'NARATOR',
      text: 'Kota itu terlihat sangat normal pada siang hari.',
      badge: 'BABAK 1 · SIANG HARI',
      mode: 'town', duskFactor: 0.15, zoom: 1.02
    },
    {
      start: 24.5, end: 29.5,
      id: 'l06', who: 'NARATOR',
      text: 'Toko-toko buka. Anak-anak bermain. Orang-orang bekerja.',
      badge: 'BABAK 1 · SIANG HARI',
      mode: 'town', duskFactor: 0.35, zoom: 1.06
    },
    {
      start: 29.5, end: 34.0,
      id: 'l07', who: 'NARATOR',
      text: 'Tapi ketika malam tiba, semuanya berubah.',
      badge: 'BABAK 1 · SENJA KE MALAM',
      mode: 'town', duskFactor: 0.88, zoom: 1.1
    },
    {
      start: 34.0, end: 37.0,
      id: 'l08', who: 'IBU SARI',
      text: 'Kamu pendatang baru?',
      badge: 'BABAK 2 · RUMAH RAKA',
      mode: 'room', showIbuSari: true, rakaX: 390
    },
    {
      start: 37.0, end: 40.0,
      id: 'l09', who: 'RAKA',
      text: 'Iya, Bu. Saya baru pindah ke sini.',
      badge: 'BABAK 2 · RUMAH RAKA',
      mode: 'room', showIbuSari: true, rakaX: 405
    },
    {
      start: 40.0, end: 43.5,
      id: 'l10', who: 'IBU SARI',
      text: 'Kalau begitu, ada satu hal yang harus kamu ingat.',
      badge: 'BABAK 2 · PERINGATAN',
      mode: 'room', showIbuSari: true, rakaX: 405
    },
    {
      start: 43.5, end: 45.8,
      id: 'l11', who: 'RAKA',
      text: 'Apa itu?',
      badge: 'BABAK 2 · PERINGATAN',
      mode: 'room', showIbuSari: true, rakaX: 410
    },
    {
      start: 45.8, end: 49.8,
      id: 'l12', who: 'IBU SARI',
      text: 'Jangan pernah membuka pintu setelah pukul tiga pagi.',
      badge: 'BABAK 2 · PUKUL 03.00',
      mode: 'room', showIbuSari: true, rakaX: 410, alarmFactor: 0.25
    },
    {
      start: 49.8, end: 52.8,
      id: 'l13', who: 'NARATOR',
      text: 'Malam pertama Raka berjalan seperti biasa.',
      badge: 'BABAK 3 · MALAM PERTAMA',
      mode: 'room', showIbuSari: false, rakaX: 420
    },
    {
      start: 52.8, end: 55.6,
      id: 'l14', who: 'NARATOR',
      text: 'Sampai sebuah suara terdengar dari luar rumahnya.',
      badge: 'BABAK 3 · SUARA DARI LUAR',
      mode: 'room', showIbuSari: false, rakaX: 455, doorPresence: 0.25
    },
    {
      start: 55.6, end: 57.5,
      id: 'l15', who: 'ANAK KECIL',
      text: 'Kak...',
      badge: 'BABAK 3 · DI BALIK PINTU',
      mode: 'room', showIbuSari: false, rakaX: 475, doorPresence: 0.4, doorTremor: 0.2
    },
    {
      start: 57.5, end: 60.2,
      id: 'l16', who: 'ANAK KECIL',
      text: 'Kak, tolong bukain pintunya.',
      badge: 'BABAK 3 · DI BALIK PINTU',
      mode: 'room', showIbuSari: false, rakaX: 495, doorPresence: 0.55, doorTremor: 0.35
    },
    {
      start: 60.2, end: 62.2,
      id: 'l17', who: 'RAKA',
      text: 'Siapa itu?',
      badge: 'BABAK 3 · MENDEKATI PINTU',
      mode: 'room', showIbuSari: false, rakaX: 515, doorPresence: 0.65
    },
    {
      start: 62.2, end: 65.8,
      id: 'l18', who: 'NARATOR',
      text: 'Raka mendekati pintu. Namun sebelum tangannya menyentuh gagang pintu, telepon rumahnya tiba-tiba berdering.',
      badge: 'BABAK 3 · TELEPON BERDERING',
      mode: 'room', showIbuSari: false, rakaX: 525, phoneRinging: true, doorPresence: 0.75, cameraShake: 0.35
    },
    {
      start: 65.8, end: 67.2,
      id: 'l19', who: 'RAKA',
      text: 'Halo?',
      badge: 'BABAK 3 · TELEPON',
      mode: 'room', showIbuSari: false, rakaX: 465, phoneRinging: true, rakaTremor: 0.35
    },
    {
      start: 67.2, end: 69.2,
      id: 'l20', who: 'IBU SARI',
      text: 'JANGAN BUKA PINTUNYA!',
      badge: 'BABAK 3 · PERINGATAN DARURAT',
      mode: 'room', showIbuSari: false, rakaX: 430, rakaTremor: 0.6, alarmFactor: 0.55, cameraShake: 0.5
    },
    {
      start: 69.2, end: 70.5,
      id: 'l21', who: 'RAKA',
      text: 'Bu? Kenapa?',
      badge: 'BABAK 3 · PANIK',
      mode: 'room', showIbuSari: false, rakaX: 410, rakaTremor: 0.75, alarmFactor: 0.65
    },
    {
      start: 70.5, end: 74.2,
      id: 'l22', who: 'IBU SARI',
      text: 'Karena anak kecil yang kamu dengar itu sudah meninggal dua puluh tahun lalu.',
      badge: 'BABAK 3 · KEBENARAN',
      mode: 'room', showIbuSari: false, rakaX: 375, rakaTremor: 0.85, alarmFactor: 0.8, doorPresence: 0.85
    },
    {
      start: 74.2, end: 76.5,
      id: 'l23', who: 'NARATOR',
      text: 'Raka mundur beberapa langkah.',
      badge: 'BABAK 4 · MUNDUR',
      mode: 'room', showIbuSari: false, rakaX: 310, rakaTremor: 0.9, alarmFactor: 0.85, doorPresence: 0.9
    },
    {
      start: 76.5, end: 79.2,
      id: 'l24', who: 'NARATOR',
      text: 'Lalu suara dari luar kembali terdengar. Namun kali ini bukan suara anak kecil.',
      badge: 'BABAK 4 · SUARA BERUBAH',
      mode: 'room', showIbuSari: false, rakaX: 285, rakaTremor: 0.95, alarmFactor: 0.9, doorTremor: 0.65, doorPresence: 0.95
    },
    {
      start: 79.2, end: 82.0,
      id: 'l25', who: 'RAKA DARI LUAR',
      text: 'Bu... tolong bukakan pintunya.',
      badge: 'BABAK 4 · SUARA DARI LUAR',
      mode: 'room', showIbuSari: false, rakaX: 265, rakaTremor: 1.0, alarmFactor: 1.0, doorTremor: 0.85, doorPresence: 1.0, cameraShake: 0.75
    },
    {
      start: 82.0, end: 84.0,
      id: 'l26', who: 'NARATOR',
      text: 'Raka membeku.',
      badge: 'BABAK 4 · MEMBEKU',
      mode: 'room', showIbuSari: false, rakaX: 255, rakaTremor: 1.0, alarmFactor: 1.0, doorTremor: 0.9, doorPresence: 1.0, cameraShake: 0.6
    },
    {
      start: 84.0, end: 86.5,
      id: 'l27', who: 'NARATOR',
      text: 'Karena suara itu adalah suaranya sendiri.',
      badge: 'BABAK 4 · SUARA SENDIRI',
      mode: 'room', showIbuSari: false, rakaX: 255, rakaTremor: 1.0, alarmFactor: 1.0, doorTremor: 1.0, doorPresence: 1.0, cameraShake: 0.85
    },
    {
      start: 86.5, end: 90.0,
      id: 'l28', who: 'NARATOR',
      text: 'Dan seseorang di luar sana sedang mencoba masuk.',
      badge: 'BABAK 4 · DI LUAR PINTU',
      mode: 'room', showIbuSari: false, rakaX: 245, rakaTremor: 1.0, alarmFactor: 1.0, doorTremor: 1.0, doorPresence: 1.0, cameraShake: 1.0
    }
  ];

  const RAW_DUR = 90;
  const SCALE = DUR / RAW_DUR;

  function mapTime(t) {
    return clamp(t, 0, DUR) / SCALE;
  }

  window.TL = {
    dur: DUR,
    theme: 'horror',
    ev: [],
    lines: SEGMENTS.map((s) => ({
      id: s.id,
      who: s.who,
      t: Number((s.start * SCALE).toFixed(2)),
      max: Number((s.end * SCALE).toFixed(2)),
      text: s.text
    })),
    getState: function (t) {
      const rt = mapTime(t);
      let seg = SEGMENTS[SEGMENTS.length - 1];
      for (let i = 0; i < SEGMENTS.length; i++) {
        if (rt >= SEGMENTS[i].start && rt < SEGMENTS[i].end) {
          seg = SEGMENTS[i];
          break;
        }
      }
      const p = clamp((rt - seg.start) / Math.max(0.01, seg.end - seg.start), 0, 1);
      const endFade = clamp((t - (DUR - 2.0)) / 2.0, 0, 1);

      return {
        badge: seg.badge,
        who: seg.who,
        line: seg.text,
        mode: seg.mode,
        duskFactor: lerp(seg.duskFactor || 0, (seg.duskFactor || 0) + 0.06, p),
        nightFactor: 0.85,
        alarmFactor: seg.alarmFactor || 0,
        doorTremor: seg.doorTremor || 0,
        doorPresence: seg.doorPresence || 0,
        showIbuSari: Boolean(seg.showIbuSari),
        rakaX: seg.rakaX || 400,
        rakaTremor: seg.rakaTremor || 0,
        phoneRinging: Boolean(seg.phoneRinging),
        cameraShake: seg.cameraShake || 0,
        zoom: lerp(seg.zoom || 1.0, (seg.zoom || 1.0) + 0.04, p),
        blackout: endFade
      };
    }
  };
})();
