# AUDIO_PLAN — SCP-096 "The Shy Guy" (40 dtk)

Semua suara dibuat sendiri di **Google AI Studio** lalu ditaruh di `vo/`. TTS otomatis dimatikan.
Musik, dengung neon, alarm, langkah, benturan, dan efek lain **disintesis otomatis** oleh `tools.py`. Anda hanya perlu 6 file suara.

## Daftar file yang harus dibuat (folder `films/scp096_shy_guy/vo/`)

| # | File | Pembicara | Mulai | Slot maks | Target durasi | Adegan |
|---|---|---|---|---|---|---|
| 1 | `narr_01.wav` | NARATOR | 1,2 dtk | 6,7 dtk | 4,5–5,3 dtk | 1 Foto |
| 2 | `narr_02.wav` | NARATOR | 7,8 dtk | 14,0 dtk | 5,0–6,0 dtk | 2 Containment |
| 3 | `petugas_01.wav` | PETUGAS (radio) | 15,8 dtk | 21,2 dtk | 4,3–5,2 dtk | 3 Jeritan |
| 4 | `scream_01.wav` | SCP-096 | 22,0 dtk | 25,6 dtk | 2,5–3,4 dtk | 3→4 |
| 5 | `petugas_02.wav` | PETUGAS (radio) | 26,4 dtk | 32,0 dtk | 4,0–5,0 dtk | 4 Breach |
| 6 | `narr_03.wav` | NARATOR | 34,3 dtk | 39,3 dtk | 3,6–4,6 dtk | 5 Lorong |

Durasi di atas adalah estimasi dari jumlah kata. Jika rekaman lebih panjang dari slot, mixer mempercepatnya sampai 1,35x lalu memberi peringatan. Lebih baik rekam ulang lebih singkat. Subtitle otomatis hilang saat suara selesai (dibaca dari `cues.js`).

## Naskah, karakter suara, emosi

**1. narr_01 — NARATOR** (0:01,2)
> "Berkas nol sembilan enam. Jangan pernah melihat wajahnya. Bahkan lewat sebuah foto."

Suara: pria/wanita dewasa, datar, dingin, seperti pembaca laporan Foundation. Emosi: tenang, sedikit menekan. Jeda singkat setelah "enam".
Sinkron: dimulai saat kamera mulai bergerak masuk dan lampu meja menyala (±0,5–1,7 dtk berkedip). "foto" jatuh sekitar 5,5–6 dtk, saat kamera mendekati foto.

**2. narr_02 — NARATOR** (0:07,8)
> "Selama tak seorang pun menatap wajahnya, ia hanya duduk. Diam. Menangis pelan."

Suara: sama dengan narasi 1 tetapi lebih lembut dan lambat, empati samar. Jeda di antara "Diam." dan "Menangis pelan.".
Sinkron: sosok sudah terlihat meringkuk sejak 7,0 dtk; "Menangis pelan" kira-kira 12,5–13,8 dtk, bertepatan napas tersengal di SFX (11,2 dan 13,2 dtk). Setelah itu ada **keheningan total 14,55–15,30**, jadi suara harus selesai sebelum 14,5.

**3. petugas_01 — PETUGAS (efek radio otomatis)** (0:15,8)
> "Pusat kendali, detak jantung subjek naik. Seseorang baru saja melihat fotonya."

Suara: petugas pria/wanita, berbisik tegang, napas tertahan, makin cepat di akhir. Emosi: waspada menuju takut.
Sinkron: bersamaan dengan gemetar yang meningkat. Kalimat selesai sebelum 21,2 dtk, supaya ada napas hening sebelum jeritan di 22,0.

**4. scream_01 — SCP-096 (jeritan)** (0:22,0)
> [jeritan, bukan kata]

Suara: serak, melengking, pecah, lalu parau. Mulai **tiba-tiba tanpa tarikan napas** tepat di 22,0 dtk, saat rahang terbuka dan kamera snap zoom. Tahan ±2,2–3 dtk, putus mendadak. Berlanjut melewati cut ke adegan Breach (24,0 dtk) sebagai L-cut.
Catatan: efek `shriek` sintetis ikut berbunyi sebagai lapisan tipis. Jika jeritan Anda sudah kuat, turunkan `g` event `shriek` di `timeline.js`.

**5. petugas_02 — PETUGAS (efek radio otomatis)** (0:26,4)
> "Pintu jebol! Semua mundur, jangan lihat ke arahnya!"

Suara: sama dengan petugas_01 tapi panik, berteriak ke radio, suara pecah. Emosi: takut, panik.
Sinkron: dimulai 26,4 dtk, sesudah strobo dan alarm menyala (24,0) dan sebelum pintu dibanting terbuka (27,9). Kalimat selesai sebelum 32,0, karena keheningan dimulai 32,45. Mixer memotong hening di awal dan akhir file otomatis, jadi **rekam tanpa jeda awal**; kalau ingin menggeser waktu, ubah `t` baris itu di `timeline.js`.

**6. narr_03 — NARATOR** (0:34,3)
> "Satu tatapan sudah cukup. Dan kini, ia berjalan ke arahmu."

Suara: paling pelan, hampir berbisik, datar. Tekanan pada "ke arahmu"; jangan naikkan nada di akhir.
Sinkron: siluet sudah terlihat sejak 33,6 dtk, langkah dekat dari 38,8 dtk. "ke arahmu" sekitar 37,5–38,8 dtk. Layar menjadi hitam mendadak di 39,86 dtk.

## Timeline ringkas (timestamp munculnya)

| Waktu | Audio |
|---|---|
| 1,2 | narr_01 |
| 7,8 | narr_02 |
| 14,55–15,30 | **KEHENINGAN** (musik/efek dibungkam) |
| 15,3 | benturan rendah pertama setelah hening |
| 15,8 | petugas_01 |
| 22,0 | scream_01 (+ benturan) |
| 24,0 | strobo + alarm; scream_01 berlanjut |
| 26,4 | petugas_02 |
| 27,9 | pintu dibanting (SFX) |
| 32,45–33,30 | **KEHENINGAN** |
| 34,3 | narr_03 |
| 39,86 | hitam mendadak, mix berhenti di 40,0 |

## Petunjuk Google AI Studio
- Satu file per baris naskah. Jangan gabungkan beberapa baris dalam satu rekaman.
- Gunakan model TTS, bahasa Indonesia, dan sertakan arahan gaya dari kolom `direction` di `vo/lines.json` (mis. "bisikkan dengan dingin dan datar").
- Pilih satu suara tetap untuk NARATOR di tiga rekaman, satu suara tetap untuk PETUGAS, dan satu untuk SCP-096.
- Ekspor sebagai WAV, simpan persis dengan nama di tabel.
- `l1.wav`, `l2.wav`, `l3.wav` di `films/test/vo/` hanya referensi karakter suara dan tidak dipakai proyek ini.

## Struktur folder audio
    films/scp096_shy_guy/
      vo/            <- 6 file WAV Anda (README.md + lines.json sudah ada)
      music/         <- kosong; musik disintesis otomatis ke out/mix.wav
      out/           <- dibuat saat build (mix.wav, video.mp4, final.mp4)
