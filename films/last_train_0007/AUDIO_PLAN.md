# Audio Plan (Google AI Studio, manual)

Simpan sebagai WAV ke `films/last_train_0007/vo/` dengan nama persis di bawah (huruf kecil). Rate bebas (24 kHz bawaan AI Studio boleh).
Durasi melebihi slot sampai 1,25x dipercepat otomatis; lebih dari itu build berhenti dengan pesan. Nama voice hanya saran; pakai voice yang sama untuk semua baris satu tokoh.

## l1.wav
- Teks: Tengah malam. Stasiun sudah kosong... kecuali Arya.
- Pembicara: Narator
- Karakter suara: Pria dewasa, rendah, hangat tapi misterius (voice: Charon)
- Emosi: tenang, sunyi
- Penyampaian: pelan, jeda sebelum "kecuali Arya"
- Durasi perkiraan: 3,5-4 dtk
- Timestamp: mulai 0.6 dtk, batas 4.8 dtk
- Prompt AI Studio:
```
Bacakan dalam bahasa Indonesia. Suara: pria dewasa, rendah, hangat tapi misterius. Emosi: tenang, sunyi. Gaya: pelan, jeda sebelum "kecuali Arya". Durasi sekitar 3,5-4 dtk. Hanya ucapkan teks berikut, tanpa musik atau efek:
Tengah malam. Stasiun sudah kosong... kecuali Arya.
```

## l2.wav
- Teks: Kereta terakhir...? Untung masih ada.
- Pembicara: Arya
- Karakter suara: Pria muda 20-an, natural (voice: Puck)
- Emosi: penasaran, sedikit lega
- Penyampaian: gumaman pada diri sendiri
- Durasi perkiraan: 1,8-2 dtk
- Timestamp: mulai 5.1 dtk, batas 7.2 dtk
- Prompt AI Studio:
```
Bacakan dalam bahasa Indonesia. Suara: pria muda 20-an, natural. Emosi: penasaran, sedikit lega. Gaya: gumaman pada diri sendiri. Durasi sekitar 1,8-2 dtk. Hanya ucapkan teks berikut, tanpa musik atau efek:
Kereta terakhir...? Untung masih ada.
```

## l3.wav
- Teks: Tapi malam itu, dia bukan satu-satunya penumpang.
- Pembicara: Narator
- Karakter suara: Pria dewasa, rendah, hangat tapi misterius (voice: Charon)
- Emosi: waspada
- Penyampaian: suara diturunkan, penekanan pada "bukan"
- Durasi perkiraan: 3,5-4 dtk
- Timestamp: mulai 9.8 dtk, batas 14.2 dtk
- Prompt AI Studio:
```
Bacakan dalam bahasa Indonesia. Suara: pria dewasa, rendah, hangat tapi misterius. Emosi: waspada. Gaya: suara diturunkan, penekanan pada "bukan". Durasi sekitar 3,5-4 dtk. Hanya ucapkan teks berikut, tanpa musik atau efek:
Tapi malam itu, dia bukan satu-satunya penumpang.
```

## l4.wav
- Teks: Pantulannya... kok nggak punya wajah?
- Pembicara: Arya
- Karakter suara: Pria muda 20-an, natural (voice: Puck)
- Emosi: takut, tidak percaya
- Penyampaian: berbisik, napas tertahan
- Durasi perkiraan: 2,3-2,8 dtk
- Timestamp: mulai 19.6 dtk, batas 22.6 dtk
- Prompt AI Studio:
```
Bacakan dalam bahasa Indonesia. Suara: pria muda 20-an, natural. Emosi: takut, tidak percaya. Gaya: berbisik, napas tertahan. Durasi sekitar 2,3-2,8 dtk. Hanya ucapkan teks berikut, tanpa musik atau efek:
Pantulannya... kok nggak punya wajah?
```

## l5.wav
- Teks: S-siapa... kamu?
- Pembicara: Arya
- Karakter suara: Pria muda 20-an, natural (voice: Puck)
- Emosi: panik tertahan
- Penyampaian: terbata-bata, gemetar
- Durasi perkiraan: 1,5-1,8 dtk
- Timestamp: mulai 29.9 dtk, batas 31.8 dtk
- Prompt AI Studio:
```
Bacakan dalam bahasa Indonesia. Suara: pria muda 20-an, natural. Emosi: panik tertahan. Gaya: terbata-bata, gemetar. Durasi sekitar 1,5-1,8 dtk. Hanya ucapkan teks berikut, tanpa musik atau efek:
S-siapa... kamu?
```

## l6.wav
- Teks: Arya berhasil keluar. Tapi... Arya yang mana?
- Pembicara: Narator
- Karakter suara: Pria dewasa, rendah, hangat tapi misterius (voice: Charon)
- Emosi: dingin, menggantung
- Penyampaian: jeda sebelum "Arya yang mana?"
- Durasi perkiraan: 3,5-4 dtk
- Timestamp: mulai 35 dtk, batas 39.2 dtk
- Prompt AI Studio:
```
Bacakan dalam bahasa Indonesia. Suara: pria dewasa, rendah, hangat tapi misterius. Emosi: dingin, menggantung. Gaya: jeda sebelum "Arya yang mana?". Durasi sekitar 3,5-4 dtk. Hanya ucapkan teks berikut, tanpa musik atau efek:
Arya berhasil keluar. Tapi... Arya yang mana?
```

## Musik dan efek
Musik latar dibuat otomatis oleh `mix.py` (disintesis dari kode, tidak perlu unggah file). Efek suara juga aktif; matikan dengan `SYNTH_SFX=0`. Keduanya diturunkan otomatis saat dialog.

## Pemrosesan dialog
Nama `L1.wav` maupun `l1.wav` diterima. Jika suara melebihi slot: jeda hening dipendekkan ke 0,25 dtk, lalu dipercepat maksimal 1,25x. Jika masih terlalu panjang, build berhenti. Teks dan timestamp tidak diubah.

## Cara memasukkan WAV lewat GitHub
Buka folder `films/last_train_0007/vo` → Add file → Upload files → pilih l1.wav–l6.wav → Commit.
