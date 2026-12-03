# Visual Style Bible — Kereta Terakhir Pukul 00:07
Gaya: stylized 3D cartoon bernuansa sinematik misteri. 9:16, 1080x1920, 30 FPS, 40 detik. Semua aset prosedural (Three.js 0.170) di `src/assets.js`.

## Palet (objek PAL)
Kulit #d9a07c · Rambut #17151b · Hoodie #1f3566 · Celana #17181d · Sepatu #e9e9ee · Tas #6b4a32 · Mantel #3a3d44 · Wajah bayangan #0b0c10 · Kereta #1c3158 · Aksen emas #b08d57 · Interior #8d9488 · Kursi #5a2630 · Ubin #8f9690 · Lantai #55575c · Lampu #ffe9bd

## Character lock
- ARYA (`buildArya`): pria muda, kepala besar proporsi kartun, rambut hitam pendek berantakan, hoodie biru tua bertali putih, celana hitam, sepatu putih, tas selempang cokelat. Mata dengan kelopak, iris bergerak, alis dan mulut ekspresif.
- PENUMPANG (`buildPassenger`): tinggi kurus, mantel panjang abu gelap berkerah, topi, wajah tertutup bayangan, tangan pucat. Gerakan sangat tenang.
- Arya kedua dan pantulan memakai fungsi dan material yang sama. Pantulan penumpang (`blank=true`) hanya berbeda di kepala: pucat tanpa wajah (alasan cerita).
- Dilarang mengubah geometri atau warna per shot. Lembar referensi: buka `reference.html`.

## Lingkungan
Peron 7: ubin dinding, lantai, garis kuning, rel, dua mulut terowongan, pilar, lampu putih kekuningan, dua bangku, jam digital gantung. Kereta tua biru gelap: satu model untuk eksterior dan interior (pintu geser, jendela, bangku merah marun, pegangan, lampu kabin).

## Pencahayaan
ACES tone mapping, hemisphere dingin, key hangat, rim biru, 3 lampu titik, vignette. Flicker 8,8–9,5 dtk; padam 26,5–27,3 dtk.

## Kamera
Wide, insert, medium, tracking, POV, over-the-shoulder, close-up; gerak halus (smoothstep), guncangan hanya pada momen tegang.

## Hindari
Gaya balok/low-poly kasar, komedi kekanak-kanakan, pergantian desain karakter.
