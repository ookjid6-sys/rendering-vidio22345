# Folder audio (vo/)

Taruh rekaman Google AI Studio di sini dengan **nama file persis sama dengan id** di `timeline.js`:

    narr_01.wav   narr_02.wav   petugas_01.wav   scream_01.wav   petugas_02.wav   narr_03.wav

- Format: WAV PCM (16-bit atau 24-bit), mono atau stereo, sample rate bebas (24 kHz / 44,1 kHz / 48 kHz diterima).
- Jangan ada nama lain atau spasi. `build.sh` berhenti jika ada yang hilang (dan memberi tahu yang mana).
- Detail naskah, emosi, dan timestamp: lihat `../AUDIO_PLAN.md`. Naskah mesin-terbaca: `lines.json`.
- `l1.wav`, `l2.wav`, `l3.wav` dari `films/test/vo/` hanyalah referensi karakter suara. Jangan salin ke sini dengan nama itu, karena bukan id proyek ini.
