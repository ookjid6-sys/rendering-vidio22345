(function () {
  window.TL = {
    duration: 12,
    getState: function (t) {
      if (t < 3.0) {
        const p = t / 3.0;
        return {
          badge: 'SCENE 01 · GUDANG GELAP',
          eyeStatus: 'KONTAK MATA: AKTIF',
          role: 'NARATOR',
          subtitle: 'Seorang petugas menyusuri gudang tua dan menemukan pintu baja merah.',
          doorAngle: 0,
          explorerZ: 4.5 - p * 2.2,
          explorerYaw: 0,
          scpZ: -5.4,
          scpYaw: 0,
          scpScale: 1.0,
          blinkOpacity: 0,
          mouthScaleY: 1.0,
          camPos: [1.4 - p * 0.8, 2.3, 8.6 - p * 1.4],
          camLook: [0, 1.7, -3.5]
        };
      }

      if (t < 6.0) {
        const p = (t - 3.0) / 3.0;
        return {
          badge: 'SCENE 02 · PINTU TERBUKA',
          eyeStatus: 'PERINGATAN: JANGAN BERKEDIP',
          role: 'PETUGAS',
          subtitle: 'Pintu terbuka... ada patung pucat di sudut ruangan!',
          doorAngle: -p * 1.35,
          explorerZ: 2.3 - p * 1.1,
          explorerYaw: 0.12,
          scpZ: -5.4,
          scpYaw: 0,
          scpScale: 1.0,
          blinkOpacity: 0,
          mouthScaleY: 1.2,
          camPos: [-1.2 + p * 2.1, 2.5, 6.2 - p * 1.2],
          camLook: [0, 1.9, -5.2]
        };
      }

      if (t < 7.2) {
        const p = (t - 6.0) / 1.2;
        const blinkCurve = Math.sin(p * Math.PI);
        return {
          badge: 'SCENE 03 · KEDIPAN MATA',
          eyeStatus: 'KONTAK MATA TERPUTUS!',
          role: 'NARATOR',
          subtitle: 'Satu kedipan mata... dan posisinya langsung berubah!',
          doorAngle: -1.35,
          explorerZ: 1.2,
          explorerYaw: 0,
          scpZ: -5.4 + p * 4.2,
          scpYaw: 0,
          scpScale: 1.0 + p * 0.15,
          blinkOpacity: blinkCurve > 0.35 ? 0.96 : blinkCurve * 0.5,
          mouthScaleY: 1.8,
          camPos: [0.6, 2.2, 5.2],
          camLook: [0, 1.8, -2.5]
        };
      }

      const p = (t - 7.2) / 4.8;
      return {
        badge: 'SCENE 04 · TERJANGAN SCP-173',
        eyeStatus: 'BAHAYA TINGKAT TINGGI',
        role: 'NARATOR',
        subtitle: 'Jangan pernah memalingkan pandangan dari SCP-173!',
        doorAngle: -1.35,
        explorerZ: 1.2 + p * 0.8,
        explorerYaw: 0.25,
        scpZ: -1.2 + Math.min(1, p * 1.25) * 3.8,
        scpYaw: 0,
        scpScale: 1.15 + p * 0.22,
        blinkOpacity: 0,
        mouthScaleY: 2.3 + Math.sin(t * 18) * 0.35,
        camPos: [Math.sin(t * 24) * 0.14, 2.0 + Math.cos(t * 18) * 0.08, 4.4 - p * 1.1],
        camLook: [0, 2.0, 1.5]
      };
    }
  };
})();
