# SCP-096 — The Shy Guy · Treatment
Gaya: horor psikologis sinematik, 3D prosedural bergaya (tanpa model/tekstur pihak ketiga). 40 dtk, 1080x1920 (9:16), 30 fps.
Bahasa: narasi & subtitle Indonesia. Audio = rekaman manual Google AI Studio.

## Tiga struktur yang dipertimbangkan
1. Lurus kronologis: arsip → sel → jeritan → jebol → lorong. (dipilih)
2. Dibuka dari lorong (kejar-kejaran) lalu flashback ke sel. Ditolak: membuang ketegangan "menunggu".
3. Satu take panjang dari sudut CCTV. Ditolak: 3D prosedural tidak cukup detail untuk bertahan di satu sudut 40 dtk.

## Logline
Sebuah foto dibuka di arsip, dan makhluk yang tak boleh dilihat itu mulai menangis, menjerit, lalu berjalan ke arah penonton.

## Busur
Setup (foto, ruang kurung, sosok menunduk) → belok (jeritan, 22,0 dtk) → akibat (jebol, lampu merah) → akhir menggantung (siluet mendekat di lorong, hitam mendadak di 39,9 dtk).

## Benchmark (tata bahasa saja, bukan salinan)
Pelajari: horor "rasa takut dari yang tak terlihat", diam sebelum benturan, kamera CCTV. Jangan ambil: shot, desain, atau musik spesifik dari film/game mana pun.

## Shot list
| # | waktu | adegan | kamera | alasan |
|---|---|---|---|---|
| 1 | 0–7 | Arsip, foto di papan | dolly masuk lambat, fokus mengunci foto, FOV menyempit | rasa ditarik ke foto; match-cut ke sel |
| 2 | 7–15 | Sel, sosok meringkuk tangan menutup wajah | mendekat perlahan, handheld ringan | ketenangan palsu |
| 3 | 15–24 | Gemetar → jeritan | sudut rendah, dolly dan zoom makin dekat, snap FOV di 22,0 | puncak: rahang terbuka di bawah tangan |
| 4 | 24–33 | Lampu strobo, alarm merah, pintu dibanting | handheld kasar, whip ke pintu | kekacauan, sosok berdiri dan berlari |
| 5 | 33–40 | Lorong C-4 | maju lambat, fokus tarik ke siluet | akhir menggantung |

## Peta suara
Tanpa melodi: drone sub 41 Hz + klaster semiton disonan + detak jantung (48→150 bpm) + riser. Bed: dengung neon, ventilasi, alarm. Keheningan nyata di 14,55–15,30 dan 32,45–33,30 (semua dibungkam kecuali suara); bunyi pertama sesudahnya adalah benturan di 15,30 dan zap di 33,30. Transisi suara: jeritan (22,0) berlanjut melewati cut ke adegan 4.

## Gerak karakter
Rig prosedural (IK dua tulang untuk lengan dan kaki, leher panjang, punggung melengkung). Semua pose diatur lewat track keyframe di `timeline.js` (sit, face, reach, walk, trem, jaw, dst.) dengan easing, bukan if-else.
