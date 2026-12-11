// APAKAH MANUSIA BENAR-BENAR PERNAH MENDARAT DI BULAN? — timeline (semua waktu dihitung dari narasi nyata)
window.TL = (function () {
  const SENT = [
    [0, "Apakah manusia benar-benar pernah mendarat di Bulan?"],
    [0, "Banyak orang masih ragu."],
    [1, "Tiga klaim paling terkenal: bendera berkibar, langit tanpa bintang, dan bayangan tidak sejajar."],
    [2, "Bendera itu punya batang penahan."],
    [2, "Tanpa udara, ia terus bergoyang setelah disentuh."],
    [3, "Bintang tak terlihat karena kamera disetel untuk permukaan yang terang."],
    [3, "Bayangan berbeda arah karena tanahnya bergelombang."],
    [4, "Sekarang buktinya."],
    [4, "Enam misi Apollo mendarat antara 1969 dan 1972."],
    [4, "Dua belas astronaut berjalan di sana."],
    [5, "Mereka membawa pulang 382 kilogram batuan."],
    [5, "Ilmuwan dari banyak negara mempelajarinya."],
    [6, "Cermin yang ditinggalkan di sana masih memantulkan laser dari Bumi sampai hari ini."],
    [7, "Pesawat pengorbit memotret lokasi pendaratan, lengkap dengan jejak dan peralatan."],
    [7, "Uni Soviet pun tak pernah membantah."],
    [8, "Jadi, ya."],
    [8, "Manusia benar-benar pernah ke Bulan."],
    [8, "Jangan percaya begitu saja, periksa buktinya."]
  ];
  const T0 = 0.8, TAIL = 3.4, MAXD = 59.8;

  function resolve(cue) {
    cue = cue || {};
    let n = cue.narration > 0 ? cue.narration : 50;
    const slot = MAXD - TAIL - T0;
    const f = n > slot ? Math.min(1.35, n / slot) : 1;
    let eff = Math.max(16, Math.min(n / f, slot));
    const dur = Math.min(MAXD, T0 + eff + TAIL);
    const w = SENT.map(s => s[1].length + 10);
    const W = w.reduce((a, b) => a + b, 0);
    const est = [0]; w.forEach((x, i) => est.push(est[i] + x * eff / W));
    const pz = (cue.pauses || []).map(p => ({ t: p[0] / f, d: p[1] }));
    const bnd = est.slice();
    for (let k = 1; k < SENT.length; k++) {
      let best = null, bs = -1e9;
      for (const p of pz) {
        const dt = Math.abs(p.t - est[k]);
        if (dt > 1.6) continue;
        const sc = p.d - 0.18 * dt;
        if (sc > bs) { bs = sc; best = p; }
      }
      if (best) bnd[k] = best.t;
    }
    bnd[SENT.length] = eff;
    for (let k = 1; k <= SENT.length; k++) if (bnd[k] < bnd[k - 1] + 0.7) bnd[k] = Math.min(eff, bnd[k - 1] + 0.7);
    bnd[SENT.length] = eff;
    const sent = SENT.map((s, i) => ({ b: s[0], text: s[1], t0: T0 + bnd[i], t1: T0 + bnd[i + 1] }));
    const beats = [];
    for (let b = 0; b < 9; b++) {
      const ss = sent.filter(x => x.b === b);
      beats.push({ s: ss[0].t0, e: ss[ss.length - 1].t1 });
    }
    const endN = T0 + eff;
    const at = (b, fr) => b < 0 ? fr * T0 : b > 8 ? endN + fr * (dur - endN) : beats[b].s + fr * (beats[b].e - beats[b].s);
    const R = { dur, T0, eff, endN, sent, beats, at, atempo: f };
    const A = (p) => at(p[0], p[1]);
    R.shots = D.shots.map(s => ({ ...s, t: A(s.at) }));
    R.labels = D.labels.map(l => ({ ...l, t0: A(l.from), t1: A(l.to) }));
    R.tracks = D.tracks.map(k => ({ t: A(k.at), pose: k.pose }));
    R.ev = D.ev.map(e => { const o = { ...e, t: A(e.at) }; if (e.to) o.t1 = A(e.to); return o; });
    R.music = D.music.map(m => ({ ...m, t0: A(m.from), t1: A(m.to) }));
    R.silences = D.silences.map(s => [A(s[0]), A(s[1])]);
    R.lines = [{ id: 'narration', who: 'NARATOR', t: T0, max: T0 + slot, text: 'narasi' }];
    return R;
  }

  const D = {
    resolve,
    SENT,
    shots: [
      { at: [-1, 0], st: 'room', from: [0.4, 2.2, 9.6, 0, 2.9, 0, 40], to: [0, 2.3, 7.6, 0, 2.85, 0, 40], ease: 1, hh: 0.03 },
      { at: [0, 0.62], st: 'room', from: [-2.6, 2.6, 11.5, -0.4, 2.7, 0, 42], to: [0.5, 2.8, 10.2, 0, 2.8, 0, 42], ease: 1, hh: 0.03 },
      { at: [1, 0.25], st: 'room', from: [3.0, 3.1, 9.0, 0.4, 3.0, -1, 42], to: [-1.8, 3.3, 9.6, -0.8, 3.0, -1, 42], ease: 1, hh: 0.03 },
      { at: [2, 0], st: 'moon', from: [200.4, 1.6, 9.6, 204.0, 2.0, 0, 46], to: [202.8, 1.9, 8.4, 204.4, 2.1, 0, 46], ease: 1, hh: 0.02 },
      { at: [2, 0.58], st: 'moon', from: [208.6, 3.2, 6.6, 205.4, 3.4, 0, 42], to: [207.2, 3.6, 5.4, 205.4, 3.5, 0, 42], ease: 0, hh: 0.02 },
      { at: [3, 0], st: 'moon', from: [204.0, 1.4, 9.0, 204, 3.2, 0, 52], to: [204.0, 1.6, 9.0, 220, 15, -40, 52], ease: 1, hh: 0.02 },
      { at: [3, 0.52], st: 'moon', from: [210.5, 2.6, 7.5, 205.0, 0.4, 0, 52], to: [208.0, 1.8, 6.2, 204.5, 0.3, 0, 52], ease: 1, hh: 0.02 },
      { at: [4, 0], st: 'room', from: [0.5, 2.2, 7.5, 0, 2.2, 0, 40], to: [0.2, 2.2, 6.6, 0, 2.3, 0, 40], ease: 1, hh: 0.03 },
      { at: [4, 0.2], st: 'moon', from: [199.5, 2.2, 9.5, 203.5, 1.6, 0, 52], to: [253, 2.4, 9.5, 257, 1.6, 0, 52], ease: 0, hh: 0.02 },
      { at: [5, 0], st: 'moon', from: [274.2, 2.4, 9.6, 277.8, 0.9, 0.3, 46], to: [276.4, 2.4, 8.4, 278.0, 0.9, 0.3, 46], ease: 1, hh: 0.02 },
      { at: [6, 0], st: 'moon', from: [284.6, 2.0, 7.4, 291.4, 2.1, 0.2, 46], to: [286.6, 2.2, 6.2, 291.2, 2.4, 0.2, 46], ease: 1, hh: 0.02 },
      { at: [6, 0.72], st: 'room', from: [0.6, 2.2, 7.2, 0, 2.3, 0, 40], to: [0.1, 2.25, 6.5, 0, 2.3, 0, 40], ease: 1, hh: 0.03 },
      { at: [7, 0], st: 'moon', from: [205, 40, 2, 205, 0, -0.5, 50], to: [205.5, 6.5, 2.2, 205.5, 0, -0.5, 50], ease: 2, hh: 0.0 },
      { at: [7, 0.55], st: 'dish', from: [492.0, 2.0, 14.0, 500.6, 7, -8, 50], to: [494.2, 2.4, 12.0, 501.0, 8, -10, 50], ease: 1, hh: 0.02 },
      { at: [8, 0], st: 'room', from: [0.3, 2.3, 7.4, 0, 2.3, 0, 40], to: [0, 2.3, 8.6, 0, 2.5, 0, 40], ease: 1, hh: 0.03 },
      { at: [8, 0.62], st: 'room', from: [0, 2.6, 8.6, 0, 2.7, 0, 42], to: [0, 3.0, 13.5, 0, 3.0, 0, 42], ease: 1, hh: 0.0 }
    ],
    tracks: [
      { at: [-1, 0], pose: 'smirk' }, { at: [0, 0.5], pose: 'think' }, { at: [1, 0], pose: 'point' },
      { at: [1, 0.55], pose: 'pointR' }, { at: [1, 0.95], pose: 'doubt' }, { at: [3, 0.9], pose: 'doubt' },
      { at: [4, 0], pose: 'finger' }, { at: [4, 0.2], pose: 'finger' }, { at: [6, 0.72], pose: 'wow' },
      { at: [7, 0], pose: 'idle' }, { at: [8, 0], pose: 'shock' }, { at: [8, 0.33], pose: 'smile' },
      { at: [8, 0.58], pose: 'stamp' }, { at: [8, 0.7], pose: 'proud' }, { at: [9, 0], pose: 'proud' }
    ],
    labels: [
      { from: [-1, 0], to: [0, 0.95], cls: 'title', text: 'APAKAH MANUSIA BENAR-BENAR PERNAH MENDARAT DI BULAN?' },
      { from: [1, 0.05], to: [1, 0.4], cls: 'chip', pos: 'top', text: 'KLAIM #1  BENDERA BERKIBAR' },
      { from: [1, 0.4], to: [1, 0.7], cls: 'chip', pos: 'top', text: 'KLAIM #2  TANPA BINTANG' },
      { from: [1, 0.7], to: [1, 1.0], cls: 'chip', pos: 'top', text: 'KLAIM #3  BAYANGAN TIDAK SEJAJAR' },
      { from: [2, 0.05], to: [2, 0.55], cls: 'chip', pos: 'top', text: 'ADA BATANG PENAHAN DI ATAS' },
      { from: [2, 0.58], to: [2, 1.0], cls: 'chip red', pos: 'top', text: 'TANPA UDARA = TIDAK ADA PEREDAM' },
      { from: [3, 0.05], to: [3, 0.5], cls: 'chip', pos: 'top', text: 'KAMERA DISETEL UNTUK TANAH YANG TERANG' },
      { from: [3, 0.52], to: [3, 1.0], cls: 'chip', pos: 'top', text: 'TANAH BERGELOMBANG + LENSA LEBAR' },
      { from: [4, 0.2], to: [4, 0.36], cls: 'big', pos: 'mid', text: 'APOLLO 11\n1969' },
      { from: [4, 0.36], to: [4, 0.52], cls: 'big', pos: 'mid', text: 'APOLLO 12\n1969' },
      { from: [4, 0.52], to: [4, 0.68], cls: 'big', pos: 'mid', text: 'APOLLO 14 · 15\n1971' },
      { from: [4, 0.68], to: [4, 0.84], cls: 'big', pos: 'mid', text: 'APOLLO 16\n1972' },
      { from: [4, 0.84], to: [4, 1.0], cls: 'big', pos: 'mid', text: 'APOLLO 17\n1972' },
      { from: [5, 0.08], to: [5, 1.0], cls: 'count', pos: 'mid', text: '' },
      { from: [6, 0.05], to: [6, 0.7], cls: 'chip green', pos: 'top', text: 'LASER DARI BUMI → CERMIN DI BULAN' },
      { from: [7, 0.02], to: [7, 0.53], cls: 'vf', pos: 'top', text: 'LRO · FOTO ORBIT' },
      { from: [7, 0.56], to: [7, 1.0], cls: 'chip', pos: 'top', text: 'SOVIET MEMANTAU, TAK MEMBANTAH' },
      { from: [8, 0.58], to: [9, 1], cls: 'end', pos: 'mid', text: 'YA.\nMANUSIA PERNAH\nKE BULAN.' }
    ],
    ev: [
      { at: [-1, 0.0], type: 'toll', f: 98, g: 0.8 },
      { at: [-1, 0.0], type: 'whoosh', dur: 1.2, g: 0.5 },
      { at: [1, 0.0], type: 'swell', dur: 1.6, g: 0.5 },
      { at: [1, 0.25], type: 'ping', f: 1500, g: 0.5 }, { at: [1, 0.5], type: 'ping', f: 1500, g: 0.5 }, { at: [1, 0.75], type: 'ping', f: 1500, g: 0.5 },
      { at: [2, 0.0], type: 'whoosh', dur: 0.6, g: 0.9 },
      { at: [2, 0.0], type: 'bed', kind: 'hall', to: [3, 1.0], g: 0.6 },
      { at: [2, 0.58], type: 'whoosh', dur: 0.5, g: 0.6 },
      { at: [3, 0.0], type: 'whoosh', dur: 0.6, g: 0.7 },
      { at: [3, 0.6], type: 'ping', f: 2200, g: 0.5 },
      { at: [4, 0.0], type: 'whoosh', dur: 0.5, g: 0.7 },
      { at: [4, 0.2], type: 'whoosh', dur: 0.8, g: 0.8 },
      { at: [4, 0.36], type: 'ping', f: 1300, g: 0.5 }, { at: [4, 0.52], type: 'ping', f: 1500, g: 0.5 },
      { at: [4, 0.68], type: 'ping', f: 1700, g: 0.5 }, { at: [4, 0.84], type: 'ping', f: 2000, g: 0.6 },
      { at: [5, 0.0], type: 'whoosh', dur: 0.6, g: 0.7 },
      { at: [5, 0.2], type: 'thud', g: 0.5 }, { at: [5, 0.34], type: 'thud', g: 0.5 }, { at: [5, 0.48], type: 'thud', g: 0.5 },
      { at: [5, 0.62], type: 'thud', g: 0.5 }, { at: [5, 0.76], type: 'thud', g: 0.5 },
      { at: [6, 0.0], type: 'whoosh', dur: 0.6, g: 0.7 },
      { at: [6, 0.2], type: 'laser', g: 0.6 }, { at: [6, 0.5], type: 'laser', g: 0.6 },
      { at: [7, 0.0], type: 'whoosh', dur: 1.0, g: 0.8 },
      { at: [7, 0.3], type: 'ping', f: 2600, g: 0.6 },
      { at: [7, 0.56], type: 'whoosh', dur: 0.6, g: 0.7 },
      { at: [7, 0.6], type: 'bed', kind: 'hall', to: [8, 0.0], g: 0.5 },
      { at: [8, 0.0], type: 'whoosh', dur: 0.6, g: 0.8 },
      { at: [8, 0.58], type: 'thud', g: 1.0 },
      { at: [8, 0.6], type: 'bell', f: 1046, g: 0.9 }, { at: [8, 0.6], type: 'bell', f: 1568, g: 0.6 }
    ],
    music: [
      { from: [-1, 0], to: [2, 0], kind: 'doubt', root: 45 },
      { from: [2, 0], to: [6, 0.7], kind: 'wonder', root: 50 },
      { from: [6, 0.7], to: [8, 0.0], kind: 'doubt', root: 45 },
      { from: [8, 0.0], to: [9, 1.0], kind: 'triumph', root: 50 }
    ],
    silences: [[[8, 0.0], [8, 0.16]]]
  };
  return D;
})();
