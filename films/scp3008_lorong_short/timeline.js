(function () {
  const DURATION = 80;

  function lerp(a, b, t) {
    return a + (b - a) * Math.max(0, Math.min(1, t));
  }

  window.TL = {
    duration: DURATION,
    getState: function (t) {
      const ct = Math.max(0, Math.min(DURATION, t));

      // 0s - 18s: Act I - Entering the endless store aisle, exit sign drifts away
      if (ct < 18) {
        const p = ct / 18;
        return {
          badge: 'ACT I · LORONG TAK BERUJUNG',
          role: 'LOG AGEN',
          subtitle: 'Pintu keluar yang tadi terlihat kini menjauh di balik rak-rak tinggi.',
          survX: lerp(-0.5, -0.2, p),
          survZ: lerp(4.2, 0.8, p),
          survYaw: lerp(0, 0.14, p),
          survSpeed: 5.8,
          survMouthScale: 1.0,
          entX: lerp(0.8, 0.4, p),
          entZ: lerp(-14.5, -11.2, p),
          entYaw: 0,
          entLean: 0.04,
          exitZ: lerp(-15.0, -23.0, p),
          neonFlicker: 0.95,
          flashOpacity: 0,
          camPos: [lerp(1.5, 0.8, p), lerp(2.4, 2.2, p), lerp(9.2, 7.2, p)],
          camLook: [0, 1.8, lerp(-4.5, -6.5, p)]
        };
      }

      // 18s - 36s: Act II - Lights flicker, survivor spots tall silhouette between shelves
      if (ct < 36) {
        const p = (ct - 18) / 18;
        const flicker = Math.sin(ct * 11) > 0.65 ? 0.25 : 0.9;
        return {
          badge: 'ACT II · BAYANGAN DI BALIK RAK',
          role: 'PENYINTAS',
          subtitle: 'Ada sosok jangkung berdiri diam... lalu mulai melangkah saat lampu mati.',
          survX: lerp(-0.2, -0.6, p),
          survZ: lerp(0.8, -0.5, p),
          survYaw: lerp(0.14, 0.28, p),
          survSpeed: 4.5,
          survMouthScale: 1.35,
          entX: lerp(0.4, -0.1, p),
          entZ: lerp(-11.2, -6.8, p),
          entYaw: lerp(0, -0.08, p),
          entLean: lerp(0.04, 0.11, p),
          exitZ: -23.0,
          neonFlicker: flicker,
          flashOpacity: flicker < 0.3 ? 0.25 : 0,
          camPos: [lerp(-1.6, 1.4, p), lerp(2.3, 2.5, p), lerp(6.8, 5.6, p)],
          camLook: [0, 2.0, lerp(-5.5, -4.2, p)]
        };
      }

      // 36s - 56s: Act III - Escalating pursuit through narrowing corridor
      if (ct < 56) {
        const p = (ct - 36) / 20;
        const pulse = Math.sin(ct * 14) > 0.72 ? 0.2 : 0.85;
        return {
          badge: 'ACT III · KEJAR-KEJARAN DI LORONG',
          role: 'LOG AGEN',
          subtitle: 'Saat lampu menyala lagi, jaraknya makin dekat tanpa suara langkah kaki.',
          survX: lerp(-0.6, 0.3, Math.sin(p * Math.PI)),
          survZ: lerp(-0.5, 1.4, p),
          survYaw: lerp(0.28, -0.18, p),
          survSpeed: 8.2,
          survMouthScale: 1.8,
          entX: lerp(-0.1, 0.25, p),
          entZ: lerp(-6.8, -1.8, p),
          entYaw: lerp(-0.08, 0.05, p),
          entLean: lerp(0.11, 0.18, p),
          exitZ: -24.0,
          neonFlicker: pulse,
          flashOpacity: pulse < 0.25 ? 0.35 : 0,
          camPos: [
            lerp(1.2, -0.9, p) + Math.sin(ct * 15) * 0.09,
            lerp(2.2, 2.0, p),
            lerp(5.8, 4.4, p)
          ],
          camLook: [0, 1.9, lerp(-3.2, -1.0, p)]
        };
      }

      // 56s - 80s: Act IV - Climax & haunting closing shot as store closes
      const p = (ct - 56) / 24;
      const blackout = p > 0.82 ? (p - 0.82) / 0.18 : 0;
      return {
        badge: 'ACT IV · WAKTU TUTUP TOKO',
        role: 'SCP-3008-B',
        subtitle: 'Toko telah tutup. Silakan tinggalkan area... jika kamu bisa menemukan pintunya.',
        survX: lerp(0.3, -0.5, p),
        survZ: lerp(1.4, 2.6, p),
        survYaw: lerp(-0.18, 0.45, p),
        survSpeed: 9.0,
        survMouthScale: 2.2,
        entX: lerp(0.25, -0.15, p),
        entZ: lerp(-1.8, 0.9, Math.min(1, p * 1.15)),
        entYaw: 0,
        entLean: 0.22,
        exitZ: -25.0,
        neonFlicker: Math.max(0.15, 0.8 - p * 0.65),
        flashOpacity: Math.min(0.92, blackout * 0.92),
        camPos: [
          Math.sin(ct * 20) * (0.12 * (1 - p * 0.5)),
          lerp(2.0, 2.35, p),
          lerp(4.5, 3.6, p)
        ],
        camLook: [0, 2.0, 0.5]
      };
    }
  };
})();
