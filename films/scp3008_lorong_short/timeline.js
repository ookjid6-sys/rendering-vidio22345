(function () {
  const DURATION = 80;

  function lerp(a, b, t) {
    return a + (b - a) * Math.max(0, Math.min(1, t));
  }

  window.TL = {
    duration: DURATION,
    getState: function (t) {
      const ct = Math.max(0, Math.min(DURATION, t));

      // Scene 1 (0s - 18s): Endless IKEA showroom aisle, exit door drifts away
      if (ct < 18) {
        const p = ct / 18;
        return {
          badge: 'SCENE 1 · LORONG SHOWROOM TAK BERUJUNG',
          role: 'CATATAN PENYINTAS',
          subtitle: 'Aku masuk mencari pintu keluar, tapi lorong ini terus menyambung ke dalam kabut.',
          survX: lerp(-0.6, -0.2, p),
          survZ: lerp(4.4, 0.8, p),
          survYaw: lerp(0, 0.14, p),
          survSpeed: 5.8,
          survMouthScale: 1.0,
          entX: lerp(0.9, 0.5, p),
          entZ: lerp(-15.0, -12.0, p),
          entYaw: 0,
          entLean: 0.04,
          entHorrorScale: 1.0,
          exitZ: lerp(-18.0, -27.0, p),
          nightFactor: lerp(0.1, 0.25, p),
          neonFlicker: 0.96,
          camPos: [lerp(1.4, 0.7, p), lerp(2.4, 2.2, p), lerp(9.8, 7.6, p)],
          camLook: [0, 1.8, lerp(-4.5, -6.5, p)]
        };
      }

      // Scene 2 (18s - 36s): Store lights dim & staff entities begin transforming as night falls
      if (ct < 36) {
        const p = (ct - 18) / 18;
        const flicker = Math.sin(ct * 11) > 0.65 ? 0.22 : 0.9;
        return {
          badge: 'SCENE 2 · SAAT LAMPU MEREDUP',
          role: 'PENYINTAS',
          subtitle: 'Para pegawai di antara meja dan rak mulai berubah saat lampu toko meredup.',
          survX: lerp(-0.2, -0.7, p),
          survZ: lerp(0.8, -0.6, p),
          survYaw: lerp(0.14, 0.32, p),
          survSpeed: 4.8,
          survMouthScale: 1.4,
          entX: lerp(0.5, -0.1, p),
          entZ: lerp(-12.0, -7.2, p),
          entYaw: lerp(0, -0.06, p),
          entLean: lerp(0.04, 0.13, p),
          entHorrorScale: lerp(1.0, 1.18, p),
          exitZ: -27.0,
          nightFactor: lerp(0.25, 0.68, p),
          neonFlicker: flicker,
          camPos: [lerp(-1.5, 1.5, p), lerp(2.3, 2.5, p), lerp(7.2, 5.8, p)],
          camLook: [0, 2.0, lerp(-5.5, -4.0, p)]
        };
      }

      // Scene 3 (36s - 56s): Full store night terror, sprinting past furniture & pursuing entity
      if (ct < 56) {
        const p = (ct - 36) / 20;
        const pulse = Math.sin(ct * 14) > 0.7 ? 0.18 : 0.85;
        return {
          badge: 'SCENE 3 · TEROR MALAM HARI',
          role: 'CATATAN PENYINTAS',
          subtitle: 'Mereka tidak lagi berbicara—hanya mengejar dalam gelap di balik rak dan meja.',
          survX: lerp(-0.7, 0.35, Math.sin(p * Math.PI)),
          survZ: lerp(-0.6, 1.5, p),
          survYaw: lerp(0.32, -0.2, p),
          survSpeed: 8.6,
          survMouthScale: 1.85,
          entX: lerp(-0.1, 0.22, p),
          entZ: lerp(-7.2, -1.8, p),
          entYaw: lerp(-0.06, 0.04, p),
          entLean: lerp(0.13, 0.2, p),
          entHorrorScale: lerp(1.18, 1.32, p),
          exitZ: -29.0,
          nightFactor: lerp(0.68, 0.92, p),
          neonFlicker: pulse,
          camPos: [
            lerp(1.3, -1.0, p) + Math.sin(ct * 15) * 0.09,
            lerp(2.2, 2.0, p),
            lerp(6.0, 4.5, p)
          ],
          camLook: [0, 1.9, lerp(-3.2, -1.0, p)]
        };
      }

      // Scene 4 (56s - 80s): Climax in the dark showroom aisle
      const p = (ct - 56) / 24;
      return {
        badge: 'SCENE 4 · TOKO TELAH TUTUP',
        role: 'SCP-3008-1',
        subtitle: 'Toko telah tutup. Silakan tinggalkan area... jika kamu bisa menemukan jalan keluarnya.',
        survX: lerp(0.35, -0.55, p),
        survZ: lerp(1.5, 2.7, p),
        survYaw: lerp(-0.2, 0.45, p),
        survSpeed: 9.2,
        survMouthScale: 2.2,
        entX: lerp(0.22, -0.15, p),
        entZ: lerp(-1.8, 1.0, Math.min(1, p * 1.15)),
        entYaw: 0,
        entLean: lerp(0.2, 0.25, p),
        entHorrorScale: lerp(1.32, 1.4, p),
        exitZ: -31.0,
        nightFactor: lerp(0.92, 1.0, p),
        neonFlicker: Math.max(0.15, 0.75 - p * 0.6),
        camPos: [
          Math.sin(ct * 19) * (0.11 * (1 - p * 0.5)),
          lerp(2.0, 2.35, p),
          lerp(4.6, 3.7, p)
        ],
        camLook: [0, 2.0, 0.5]
      };
    }
  };
})();
