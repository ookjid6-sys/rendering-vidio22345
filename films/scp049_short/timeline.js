(function () {
  window.TL = {
    duration: 12,
    getState: function (t) {
      if (t < 3.0) {
        const p = t / 3.0;
        return {
          badge: 'SCENE 01 · LORONG GUDANG',
          status: 'STATUS: MENYELIDIKI',
          role: 'NARATOR',
          subtitle: 'Seorang penjelajah masuk ke gudang tua dan menemukan pintu rahasia.',
          doorAngle: 0,
          explorerZ: 4.5 - p * 2.2,
          explorerYaw: 0,
          scpZ: -5.3,
          scpYaw: 0,
          scpTilt: 0,
          auraOpacity: 0.35,
          mouthScaleY: 1.0,
          camPos: [1.3 - p * 0.7, 2.3, 8.6 - p * 1.3],
          camLook: [0, 1.7, -3.5]
        };
      }

      if (t < 6.0) {
        const p = (t - 3.0) / 3.0;
        return {
          badge: 'SCENE 02 · PINTU TERBUKA',
          status: 'STATUS: WABAH TERDETEKSI',
          role: 'PENJELAJAH',
          subtitle: 'Pintu terbuka... sosok berjubah topeng burung berdiri di sana!',
          doorAngle: -p * 1.35,
          explorerZ: 2.3 - p * 1.0,
          explorerYaw: 0.1,
          scpZ: -5.3,
          scpYaw: 0,
          scpTilt: 0,
          auraOpacity: 0.45 + p * 0.2,
          mouthScaleY: 1.5,
          camPos: [-1.1 + p * 2.0, 2.4, 6.4 - p * 1.2],
          camLook: [0, 1.8, -5.2]
        };
      }

      if (t < 9.0) {
        const p = (t - 6.0) / 3.0;
        return {
          badge: 'SCENE 03 · SCP-049 MENDEKAT',
          status: 'PERINGATAN: KONTAK BERBAHAYA',
          role: 'SCP-049',
          subtitle: 'Aku mencium aroma wabah di tubuhmu. Biarkan aku menyembuhkanmu.',
          doorAngle: -1.35,
          explorerZ: 1.3,
          explorerYaw: -0.15,
          scpZ: -5.3 + p * 3.1,
          scpYaw: 0,
          scpTilt: 0.12 * p,
          auraOpacity: 0.65 + p * 0.2,
          mouthScaleY: 1.9,
          camPos: [0.5, 2.15, 5.2 - p * 0.8],
          camLook: [0, 1.8, -2.5]
        };
      }

      const p = (t - 9.0) / 3.0;
      return {
        badge: 'SCENE 04 · PENYEMBUHAN',
        status: 'BAHAYA: MENDEKAT CEPAT',
        role: 'NARATOR',
        subtitle: 'Satu sentuhan saja sudah cukup untuk mengubah segalanya!',
        doorAngle: -1.35,
        explorerZ: 1.3 + p * 0.7,
        explorerYaw: 0.22,
        scpZ: -2.2 + p * 2.4,
        scpYaw: 0,
        scpTilt: 0.18,
        auraOpacity: 0.85,
        mouthScaleY: 2.2,
        camPos: [Math.sin(t * 16) * 0.1, 2.05, 4.4 - p * 0.9],
        camLook: [0, 1.9, 0.5]
      };
    }
  };
})();
