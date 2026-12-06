// RED ROOM - timeline (sumber tunggal waktu untuk visual DAN audio). Satuan: detik.
// Waktu narasi diukur dari red_room.wav (105.52 s).
window.TL = {
  dur: 106,
  theme: 'horror',

  scenes: [
    { t: [0, 3.6],     title: '' },
    { t: [3.6, 14.1],  title: 'LEGENDA INTERNET' },
    { t: [14.1, 25.9], title: 'SUATU MALAM' },
    { t: [25.9, 46.4], title: 'PESAN MISTERIUS' },
    { t: [46.4, 63.4], title: 'RUANG MERAH' },
    { t: [63.4, 76],   title: 'WE KNOW' },
    { t: [76, 92],     title: 'KETUKAN' },
    { t: [92, 106],    title: 'WAJAH ITU' }
  ],

  lines: [
    { id: 'l01', who: 'NARATOR', t: 0.10,  max: 2.55,  text: 'Pernah dengar tentang Red Room?' },
    { id: 'l02', who: 'NARATOR', t: 3.59,  max: 8.40,  text: 'Sebuah legenda internet gelap tentang situs misterius' },
    { id: 'l03', who: 'NARATOR', t: 8.40,  max: 12.65, text: 'yang konon menampilkan satu ruangan berwarna merah.' },
    { id: 'l04', who: 'NARATOR', t: 14.13, max: 17.74, text: 'Awalnya, semuanya terlihat biasa saja.' },
    { id: 'l05', who: 'NARATOR', t: 18.31, max: 21.60, text: 'Sampai suatu malam, seorang pengguna internet' },
    { id: 'l06', who: 'NARATOR', t: 21.60, max: 24.70, text: 'menerima pesan misterius di komputernya.' },
    { id: 'l07', who: 'NARATOR', t: 25.91, max: 28.73, text: 'Pesannya hanya berisi satu kalimat...' },
    { id: 'l08', who: 'NARATOR', t: 29.67, max: 31.56, text: '"Do you like the red room?"', q: true },
    { id: 'l09', who: 'NARATOR', t: 32.80, max: 33.92, text: 'Dia mengabaikannya.' },
    { id: 'l10', who: 'NARATOR', t: 34.80, max: 39.24, text: 'Tapi beberapa detik kemudian, pesan yang sama muncul lagi.' },
    { id: 'l11', who: 'NARATOR', t: 39.84, max: 40.74, text: 'Dan lagi.' },
    { id: 'l12', who: 'NARATOR', t: 41.59, max: 46.42, text: 'Sampai akhirnya, layar komputernya berubah menjadi merah.' },
    { id: 'l13', who: 'NARATOR', t: 47.63, max: 50.60, text: 'Di tengah layar, muncul sebuah ruangan kosong' },
    { id: 'l14', who: 'NARATOR', t: 50.60, max: 53.37, text: 'dengan sebuah kursi di tengahnya.' },
    { id: 'l15', who: 'NARATOR', t: 54.49, max: 58.94, text: 'Anehnya, kamera di dalam ruangan itu perlahan bergerak.' },
    { id: 'l16', who: 'NARATOR', t: 59.50, max: 62.39, text: 'Seolah-olah seseorang sedang memegangnya.' },
    { id: 'l17', who: 'NARATOR', t: 63.46, max: 66.00, text: 'Kemudian, muncul tulisan baru...' },
    { id: 'l18', who: 'NARATOR', t: 66.91, max: 68.97, text: '"WE KNOW YOU ARE WATCHING."', q: true },
    { id: 'l19', who: 'NARATOR', t: 70.33, max: 72.29, text: 'Dia langsung mencoba menutup browser.' },
    { id: 'l20', who: 'NARATOR', t: 72.84, max: 75.16, text: 'Tapi komputernya tidak merespons.' },
    { id: 'l21', who: 'NARATOR', t: 76.15, max: 79.62, text: 'Lalu terdengar suara ketukan dari belakangnya.' },
    { id: 'l22', who: 'NARATOR', t: 80.47, max: 81.19, text: 'Satu kali.' },
    { id: 'l23', who: 'NARATOR', t: 82.02, max: 82.75, text: 'Dua kali.' },
    { id: 'l24', who: 'NARATOR', t: 83.61, max: 84.29, text: 'Tiga kali.' },
    { id: 'l25', who: 'NARATOR', t: 85.54, max: 88.56, text: 'Ketika dia memberanikan diri untuk melihat ke belakang...' },
    { id: 'l26', who: 'NARATOR', t: 89.31, max: 90.89, text: 'Tidak ada siapa-siapa.' },
    { id: 'l27', who: 'NARATOR', t: 92.10, max: 95.10, text: 'Namun, saat kembali menatap layar...' },
    { id: 'l28', who: 'NARATOR', t: 95.10, max: 99.21, text: 'Kursi yang sebelumnya kosong kini sudah ditempati seseorang.' },
    { id: 'l29', who: 'NARATOR', t: 100.21, max: 101.24, text: 'Dan orang itu...' },
    { id: 'l30', who: 'NARATOR', t: 101.68, max: 105.52, text: 'Memiliki wajah yang sama persis dengannya.' }
  ],

  vis: {
    static: [[0.0,3.5,0.45],[3.5,3.75,0.9],[22.3,22.55,0.35],[43.0,46.4,0.35],[46.4,46.7,0.8],
             [63.4,64.6,0.7],[66.9,67.3,0.8],[72.84,73.3,0.8],[88.5,88.62,0.7],[99.4,101.6,0.4],[101.7,105.5,0.85]],
    glitch: [[41.8,46.4],[63.5,70.0],[72.84,76.0],[100.0,105.5]],
    flash: [[46.4,0.5,'255,20,20',0.8],[66.9,0.25,'255,0,0',0.5],[101.7,0.35,'255,255,255',0.95]],
    knocks: [81.30, 82.85, 84.40],
    msgs: [22.4, 35.3, 40.3, 41.7, 42.5, 43.2, 43.8, 44.3, 44.8, 45.2, 45.6, 46.0],
    clicks: [71.6, 72.0, 72.4]
  },

  cam: [
    [0,     0.15,1.32,0.05,   0,1.25,-1.5, 58],
    [3.55,  0.05,1.30,-0.15,  0,1.25,-1.5, 52],
    [3.6,   1.7,1.75,3.7,    -0.1,1.15,-0.5, 62],
    [14.1,  0.8,1.6,2.3,      0,1.22,-1.3, 56],
    [25.9,  0.35,1.52,1.3,    0,1.25,-1.5, 52],
    [41.6,  0.12,1.42,0.62,   0,1.25,-1.5, 50],
    [46.4,  0.0,1.3,0.32,     0,1.25,-1.5, 48],
    [63.4,  0.0,1.28,0.22,    0,1.25,-1.5, 44],
    [70.3,  0.2,1.45,0.9,     0,1.2,-1.5, 50],
    [75.9,  0.25,1.5,1.0,     0,1.2,-1.5, 52],
    [76.0, -0.3,1.45,-0.9,    0.25,1.38,1.9, 50],
    [85.5, -0.25,1.48,-0.55,  0.1,1.45,0.3, 46],
    [88.5, -0.2,1.5,-0.45,    0.2,1.45,0.3, 44],
    [88.56, 0.0,1.55,0.3,     1.1,1.3,4.4, 52],
    [92.05, 0.15,1.5,1.0,     1.1,1.3,4.4, 50],
    [92.1,  0.35,1.55,1.1,    0,1.25,-1.5, 52],
    [96,    0.18,1.46,0.62,   0,1.25,-1.5, 50],
    [99.2,  0.05,1.32,0.3,    0,1.25,-1.5, 46],
    [101.7, 0.0,1.27,-0.2,    0,1.25,-1.5, 40],
    [106,   0.0,1.27,-0.45,   0,1.25,-1.5, 36]
  ],

  ev: [
    { t: 0.0,   type: 'bed',   kind: 'hum', t1: 105.5, g: 0.55 },
    { t: 66.9,  type: 'zap',   g: 0.7 },
    { t: 63.5,  type: 'hit',   g: 0.35 },
    { t: 72.84, type: 'hit',   g: 0.55 },
    { t: 76.2,  type: 'riser', dur: 4.2, g: 0.5 },
    { t: 76.0,  type: 'heart', t1: 101.6, b0: 58, b1: 150, g: 0.7 },
    { t: 89.15, type: 'creak', dur: 1.9, g: 0.7 },
    { t: 92.1,  type: 'riser', dur: 9.5, g: 0.95 },
    { t: 101.7, type: 'hit',   g: 1.0 }
  ],

  mus: [[0,0.16],[3.6,0.22],[14,0.30],[26,0.36],[41,0.50],[46.4,0.60],[63,0.62],[72,0.55],
        [76,0.62],[89,0.55],[89.3,0.04],[90.9,0.04],[91.4,0.6],[96,0.8],[101.6,1.0],[105.4,1.0],[105.55,0]],
  silences: [[89.3, 90.9, 0.1]]
};
