window.TL = {
  dur: 40, fps: 30, size: [1080, 1920],
  scenes: [
    { id: 'S1', name: 'The Last Train', t: [0, 7] },
    { id: 'S2', name: 'The Passenger', t: [7, 15] },
    { id: 'S3', name: 'Something Is Wrong', t: [15, 23] },
    { id: 'S4', name: 'The Reveal', t: [23, 32] },
    { id: 'S5', name: 'The Twist', t: [32, 40] }
  ],
  // [mulai, selesai, posisiAwal, targetAwal, posisiAkhir, targetAkhir, fov, jenis]
  shots: [
    [0, 3.2, [5.5,3.4,6.8], [-1,1.6,0], [3.6,2.5,5.6], [-.6,1.7,0], 55, 'wide'],
    [3.2, 4.9, [.6,1.8,6.4], [1.6,2.4,1], [1.0,2.0,5.6], [1.75,2.6,1], 40, 'insert jam'],
    [4.9, 7, [3.2,1.8,3.6], [-1.2,1.2,.2], [2.6,1.7,3.4], [-.8,1.3,-.2], 52, 'medium'],
    [7, 9.4, [-4.6,1.9,-1.5], [0,1.1,-1.4], [-3.8,1.8,-1.5], [1,1.1,-1.8], 52, 'tracking'],
    [9.4, 12.4, [-1.2,1.65,-1.7], [5,1.1,-2.2], [.6,1.55,-1.8], [5,1.15,-2.4], 40, 'POV'],
    [12.4, 15, [1.9,1.75,-1.15], [5,1.15,-2.5], [2.2,1.72,-1.2], [5,1.2,-2.5], 42, 'over-the-shoulder'],
    [15, 17.4, [-1,2,-1.1], [4,1.1,-2], [0,1.9,-1.2], [4,1.1,-2.2], 55, 'wide interior'],
    [17.4, 20.8, [4.15,1.62,-.35], [4.1,1.35,-3.8], [4.2,1.58,-.65], [4.3,1.35,-3.8], 55, 'pantulan'],
    [20.8, 23, [4.55,1.58,-2.5], [3.2,1.54,-1.75], [4.3,1.58,-2.36], [3.2,1.56,-1.75], 36, 'close-up'],
    [23, 26.6, [2.3,1.95,-.75], [4.7,.95,-2.7], [2.75,1.9,-.85], [4.9,.9,-2.8], 52, 'over-the-shoulder'],
    [26.6, 29.8, [5.6,1.5,-.75], [2.85,1.6,-1.8], [5.2,1.5,-.85], [2.85,1.65,-1.8], 46, 'reveal siluet'],
    [29.8, 32, [4.7,1.6,-1.05], [2.95,1.65,-1.8], [4.45,1.6,-1.15], [2.95,1.67,-1.8], 40, 'close-up'],
    [32, 34.2, [-2.8,1.7,2.8], [.2,1.1,-.8], [-3.2,1.7,3.8], [.2,1.1,0], 52, 'tracking keluar'],
    [34.2, 35.6, [-3.6,3,6.4], [.5,1.7,0], [-3.2,3.1,6], [.8,1.9,0], 55, 'wide kosong'],
    [35.6, 37.2, [.8,1.8,6.0], [1.6,2.5,1], [1.1,2.0,5.2], [1.75,2.6,1], 38, 'jam'],
    [37.2, 40, [1.7,1.6,2.6], [1.7,1.3,-2.4], [1.75,1.5,1.0], [1.75,1.3,-2.6], 40, 'twist']
  ],
  lines: [
    { id: 'l1', who: 'NARATOR', t: 0.6, max: 4.8, text: 'Tengah malam. Stasiun sudah kosong... kecuali Arya.' },
    { id: 'l2', who: 'ARYA', t: 5.1, max: 8.3, text: 'Kereta terakhir...? Untung masih ada.' },
    { id: 'l3', who: 'NARATOR', t: 9.8, max: 14.2, text: 'Tapi malam itu, dia bukan satu-satunya penumpang.' },
    { id: 'l4', who: 'ARYA', t: 19.6, max: 22.6, text: 'Pantulannya... kok nggak punya wajah?' },
    { id: 'l5', who: 'ARYA', t: 29.9, max: 31.8, text: 'S-siapa... kamu?' },
    { id: 'l6', who: 'NARATOR', t: 35.0, max: 39.2, text: 'Arya berhasil keluar. Tapi... Arya yang mana?' }
  ],
  ev: [
    { t: 2.2, type: 'train', dur: 4.6 }, { t: 7.1, type: 'steps', n: 5, dt: .42 },
    { t: 8.8, type: 'flicker', dur: .7 }, { t: 15, type: 'rumble', dur: 17 },
    { t: 20.8, type: 'sting' }, { t: 26.5, type: 'blackout', dur: .8 }, { t: 27.35, type: 'sting' },
    { t: 31.9, type: 'door' }, { t: 32.3, type: 'steps', n: 7, dt: .24 }, { t: 39.35, type: 'sting' }
  ]
};
