(function () {
  const DURATION = 80;

  function lerp(a, b, t) {
    return a + (b - a) * Math.max(0, Math.min(1, t));
  }

  window.TL = {
    duration: DURATION,
    getState: function (t) {
      const ct = Math.max(0, Math.min(DURATION, t));

      // Babak 1 (0s - 18s): Opening & endless IKEA showroom corridor
      if (ct < 18) {
        const p = ct / 18;
        return {
          badge: 'LORONG TANPA UJUNG · BABAK 1',
          role: 'CATATAN PENYINTAS',
          subtitle: 'Pintu keluar toko terlihat di ujung lorong, namun jaraknya tak pernah berkurang.',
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
          exitZ: lerp(-18.5, -28.0, p),
          nightFactor: lerp(0.08, 0.22, p),
          neonFlicker: 0.96,
          camPos: [lerp(1.5, 0.6, p), lerp(2.35, 2.15, p), lerp(9.8, 7.6, p)],
          camLook: [0, 1.85, lerp(-4.5, -6.5, p)]
        };
      }

      // Babak 2 (18s - 36s): Night falls & staff mutate with spider-like limbs
      if (ct < 36) {
        const p = (ct - 18) / 18;
        const flicker = Math.sin(ct * 11.5) > 0.65 ? 0.2 : 0.92;
        return {
          badge: 'LORONG TANPA UJUNG · BABAK 2',
          role: 'PENYINTAS',
          subtitle: 'Saat lampu meredup, para pegawai mulai berubah dan menggerakkan kaki mengerikan.',
          survX: lerp(-0.2, -0.75, p),
          survZ: lerp(1.0, -0.5, p),
          survYaw: lerp(0.16, 0.34, p),
          survSpeed: 4.9,
          survMouthScale: 1.45,
          entX: lerp(0.5, -0.1, p),
          entZ: lerp(-12.0, -6.8, p),
          entYaw: lerp(0, -0.05, p),
          entLean: lerp(0.04, 0.14, p),
          entHorrorScale: lerp(1.0, 1.24, p),
          exitZ: -28.0,
          nightFactor: lerp(0.22, 0.74, p),
          neonFlicker: flicker,
          camPos: [lerp(-1.6, 1.4, p), lerp(2.2, 2.45, p), lerp(7.2, 5.6, p)],
          camLook: [0, 1.95, lerp(-5.5, -3.6, p)]
        };
      }

      // Babak 3 (36s - 56s): Chase through showroom racks, tables, chairs & lamps
      if (ct < 56) {
        const p = (ct - 36) / 20;
        const pulse = Math.sin(ct * 14.5) > 0.7 ? 0.16 : 0.85;
        return {
          badge: 'LORONG TANPA UJUNG · BABAK 3',
          role: 'CATATAN PENYINTAS',
          subtitle: 'Aku berlari di sela meja dan rak, sementara entitas itu merayap mendekat.',
          survX: lerp(-0.75, 0.35, Math.sin(p * Math.PI)),
          survZ: lerp(-0.5, 1.6, p),
          survYaw: lerp(0.34, -0.22, p),
          survSpeed: 8.8,
          survMouthScale: 1.9,
          entX: lerp(-0.1, 0.15, p),
          entZ: lerp(-6.8, -1.2, p),
          entYaw: lerp(-0.05, 0.03, p),
          entLean: lerp(0.14, 0.22, p),
          entHorrorScale: lerp(1.24, 1.36, p),
          exitZ: -30.0,
          nightFactor: lerp(0.74, 0.94, p),
          neonFlicker: pulse,
          camPos: [
            lerp(1.4, -1.1, p) + Math.sin(ct * 16) * 0.09,
            lerp(2.15, 2.0, p),
            lerp(5.8, 4.3, p)
          ],
          camLook: [0, 1.9, lerp(-2.8, -0.6, p)]
        };
      }

      // Babak 4 (56s - 80s): Monster close-up & cliffhanger ending
      const p = (ct - 56) / 24;
      return {
        badge: 'LORONG TANPA UJUNG · BABAK 4',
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
        entHorrorScale: lerp(1.36, 1.45, p),
        exitZ: -32.0,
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
