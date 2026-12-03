(function () {
  const DURATION = 80;

  function lerp(a, b, t) {
    return a + (b - a) * Math.max(0, Math.min(1, t));
  }

  window.TL = {
    duration: DURATION,
    getState: function (t) {
      const ct = Math.max(0, Math.min(DURATION, t));

      // Babak 1 (0s - 16s): Opening & introduction to the endless IKEA showroom corridor
      if (ct < 16) {
        const p = ct / 16;
        return {
          badge: 'BABAK 1 · LORONG TANPA UJUNG',
          role: 'CATATAN PENYINTAS',
          subtitle: 'Pintu keluar yang tadi kulihat kini hilang di balik lorong yang terus memanjang.',
          survX: lerp(-0.6, -0.2, p),
          survZ: lerp(4.4, 1.0, p),
          survYaw: lerp(0, 0.16, p),
          survSpeed: 5.8,
          survMouthScale: 1.0,
          entX: lerp(0.9, 0.5, p),
          entZ: lerp(-15.5, -12.0, p),
          entYaw: 0,
          entLean: 0.04,
          entHorrorScale: 1.0,
          exitZ: lerp(-18.5, -27.5, p),
          nightFactor: lerp(0.08, 0.22, p),
          neonFlicker: 0.96,
          camPos: [lerp(1.5, 0.6, p), lerp(2.35, 2.15, p), lerp(9.8, 7.6, p)],
          camLook: [0, 1.8, lerp(-4.5, -6.5, p)]
        };
      }

      // Babak 2 (16s - 34s): Night falls, lights flicker & staff begin mutating with spider-like limbs
      if (ct < 34) {
        const p = (ct - 16) / 18;
        const flicker = Math.sin(ct * 11.5) > 0.65 ? 0.2 : 0.92;
        return {
          badge: 'BABAK 2 · PEGAWAI BERUBAH SAAT MALAM',
          role: 'PENYINTAS',
          subtitle: 'Saat lampu meredup, para pegawai mulai berubah dan menggerakkan anggota tubuh mengerikan.',
          survX: lerp(-0.2, -0.75, p),
          survZ: lerp(1.0, -0.5, p),
          survYaw: lerp(0.16, 0.34, p),
          survSpeed: 4.9,
          survMouthScale: 1.45,
          entX: lerp(0.5, -0.1, p),
          entZ: lerp(-12.0, -6.8, p),
          entYaw: lerp(0, -0.05, p),
          entLean: lerp(0.04, 0.14, p),
          entHorrorScale: lerp(1.0, 1.22, p),
          exitZ: -27.5,
          nightFactor: lerp(0.22, 0.72, p),
          neonFlicker: flicker,
          camPos: [lerp(-1.6, 1.4, p), lerp(2.2, 2.45, p), lerp(7.2, 5.6, p)],
          camLook: [0, 1.95, lerp(-5.5, -3.6, p)]
        };
      }

      // Babak 3 (34s - 54s): Chase through racks, tables, chairs & lamps
      if (ct < 54) {
        const p = (ct - 34) / 20;
        const pulse = Math.sin(ct * 14.5) > 0.7 ? 0.16 : 0.85;
        return {
          badge: 'BABAK 3 · KEJAR-KEJARAN DI LORONG',
          role: 'CATATAN PENYINTAS',
          subtitle: 'Aku berlari melewati meja dan rak, tapi bayangannya merayap tepat di belakangku.',
          survX: lerp(-0.75, 0.35, Math.sin(p * Math.PI)),
          survZ: lerp(-0.5, 1.6, p),
          survYaw: lerp(0.34, -0.22, p),
          survSpeed: 8.8,
          survMouthScale: 1.9,
          entX: lerp(-0.1, 0.15, p),
          entZ: lerp(-6.8, -1.2, p),
          entYaw: lerp(-0.05, 0.03, p),
          entLean: lerp(0.14, 0.22, p),
          entHorrorScale: lerp(1.22, 1.35, p),
          exitZ: -29.5,
          nightFactor: lerp(0.72, 0.94, p),
          neonFlicker: pulse,
          camPos: [
            lerp(1.4, -1.1, p) + Math.sin(ct * 16) * 0.09,
            lerp(2.15, 2.0, p),
            lerp(5.8, 4.3, p)
          ],
          camLook: [0, 1.9, lerp(-2.8, -0.6, p)]
        };
      }

      // Babak 4 (54s - 80s): Monster close-up & cliffhanger ending
      const p = (ct - 54) / 26;
      return {
        badge: 'BABAK 4 · WAKTU TUTUP TOKO',
        role: 'SCP-3008-1',
        subtitle: 'Toko telah tutup... dan kamu tidak pernah benar-benar keluar dari sini.',
        survX: lerp(0.35, -0.6, p),
        survZ: lerp(1.6, 2.8, p),
        survYaw: lerp(-0.22, 0.5, p),
        survSpeed: 9.4,
        survMouthScale: 2.25,
        entX: lerp(0.15, -0.1, p),
        entZ: lerp(-1.2, 1.45, Math.min(1, p * 1.2)),
        entYaw: 0,
        entLean: lerp(0.22, 0.28, p),
        entHorrorScale: lerp(1.35, 1.44, p),
        exitZ: -31.5,
        nightFactor: lerp(0.94, 1.0, p),
        neonFlicker: Math.max(0.14, 0.72 - p * 0.58),
        camPos: [
          Math.sin(ct * 20) * (0.1 * (1 - p * 0.5)),
          lerp(2.0, 2.45, p),
          lerp(4.4, 3.25, p)
        ],
        camLook: [0, 2.05, 0.85]
      };
    }
  };
})();
