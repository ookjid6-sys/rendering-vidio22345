(function () {
  window.TL = {
    duration: 10,
    at: function (t) {
      if (t < 2.5) {
        const p = t / 2.5;
        return {
          scene: 'SCENE 01 · GUDANG LAMA',
          status: 'STATUS: MENYELIDIKI',
          role: 'NARATOR',
          text: 'Seorang penjelajah masuk ke gudang lama dan menemukan pintu rahasia.',
          doorOpen: 0,
          expX: 230 + p * 80,
          expY: 610 + Math.abs(Math.sin(t * 8)) * 12,
          scpX: 210,
          scpTilt: 0,
          mouthH: 10
        };
      }
      if (t < 5.0) {
        const p = (t - 2.5) / 2.5;
        return {
          scene: 'SCENE 02 · PINTU TERBUKA',
          status: 'STATUS: PERINGATAN',
          role: 'PENJELAJAH',
          text: 'Pintu terbuka... sosok bertopeng burung berdiri di dalam!',
          doorOpen: p,
          expX: 310,
          expY: 610,
          scpX: 210,
          scpTilt: -4 * p,
          mouthH: 18
        };
      }
      if (t < 7.5) {
        const p = (t - 5.0) / 2.5;
        return {
          scene: 'SCENE 03 · SCP-049 MENDEKAT',
          status: 'STATUS: BAHAYA',
          role: 'SCP-049',
          text: 'Biarkan aku menyembuhkanmu dari wabah itu.',
          doorOpen: 1,
          expX: 310 - p * 30,
          expY: 610,
          scpX: 210 + p * 140,
          scpTilt: -8,
          mouthH: 20
        };
      }
      const p = (t - 7.5) / 2.5;
      return {
        scene: 'SCENE 04 · AKSI PENUTUP',
        status: 'STATUS: DARURAT',
        role: 'NARATOR',
        text: 'Sang Dokter Wabah sudah berada sangat dekat!',
        doorOpen: 1,
        expX: 280 - p * 40,
        expY: 610 + Math.abs(Math.sin(t * 14)) * 14,
        scpX: 350 + p * 80,
        scpTilt: -12,
        mouthH: 24
      };
    }
  };
})();
