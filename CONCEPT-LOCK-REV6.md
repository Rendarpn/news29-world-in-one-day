# CONCEPT LOCK — NEWS-29 REVISI 6 (teks bawah versi putih terbaca jelas)

Perintah Rendi (30 Nov ~18:31 WIB, setelah melihat versi putih): "Tapi berita yang bawah nya kayah kaga kebaca yah" — seksi ALSO ON (10–32) di VERSI PUTIH susah dibaca.

## Diagnosis (koordinator, mata sendiri — crop ALSO ON putih vs krem)
- Di atas putih, nama tempat berwarna yang TERANG pucat dan susah dibaca, terutama di 300px: perunggu/emas GOLD2 (California #32, dan hijau Lusail #13 yang di render kecil terlihat kekuningan), TEAL (Gulf of Oman #16), HIJAU (Wellington #19, Montevideo #28), ORANYE (Tirana #24, Tbilisi #29), UNGU-SLATE (Los Angeles #12).
- CRIMSON (158,26,46) dan BIRU (30,90,150) sudah cukup gelap — terbaca jelas di atas putih, TIDAK diubah.
- Teks isi ALSO ON (44,38,30) hampir hitam — terbaca jelas di atas putih, TIDAK diubah. Sumber dalam kurung bagian dari teks isi — TIDAK diubah.
- Di atas krem madu warna-warna itu sedikit lebih terbaca karena latar lebih hangat/gelap — tapi versi krem TIDAK disentuh (perintah: hanya versi putih).

## Perbaikan (hanya build_news29_white.py — JANGAN sentuh build_news29.py / entry.png krem)
Perdalam/gelapkan warna nama tempat ALSO ON supaya kontras ≥ 4,5:1 terhadap putih (WCAG AA, diverifikasi hitung oleh builder), TETAP BERWARNA (hue tiap kategori dipertahankan, jangan jadi navy/hitam):
- CRIMSON (158,26,46) → TETAP (sudah ~7:1).
- BIRU (30,90,150) → TETAP (sudah ~7:1).
- HIJAU (34,138,58) → HIJAU GELAP, target ~(16,96,36) — kontras ~5–6:1.
- TEAL (0,128,128) → TEAL GELAP, target ~(0,90,90) — kontras ~5:1.
- UNGU-SLATE (96,70,130) → UNGU GELAP, target ~(70,45,110) — kontras ~7:1.
- ORANYE (200,110,30) → ORANYE GELAP / BATA, target ~(170,80,10) — kontras ~4,5–5:1.
- PERUNGGU GOLD2 (150,108,28) → PERUNGGU GELAP, target ~(120,80,10) — kontras ~5:1. PENTING: GOLD2 adalah konstanta GLOBAL (dipakai juga WHY IT MATTERS + garis emas) — JANGAN ubah GOLD2; buat konstanta terpisah BRONZE_DARK hanya untuk nama tempat #32.
- GREEN/TEAL/SLATE_PURPLE/ORANGE didefinisikan LOKAL di blok ALSO ON (hanya dipakai nama tempat) — boleh digelapkan langsung di tempat. CRIMSON global tapi sudah cukup gelap — JANGAN diubah (dipakai nomor/badge/kicker/label bar).

## Pemetaan per entri (TETAP — hanya nilai RGB yang digelapkan)
10 BIRU, 11 CRIMSON, 12 UNGU GELAP, 13 HIJAU GELAP, 14 CRIMSON, 15 CRIMSON, 16 TEAL GELAP, 17 BIRU, 18 BIRU, 19 HIJAU GELAP, 20 CRIMSON, 21 CRIMSON, 22 BIRU, 23 BIRU, 24 ORANYE GELAP, 25 CRIMSON, 26 BIRU, 27 CRIMSON, 28 HIJAU GELAP, 29 ORANYE GELAP, 30 CRIMSON, 31 CRIMSON, 32 PERUNGGU GELAP.

## Yang TIDAK berubah
- Layout, konten, angka, teks, ilustrasi, strip timeline UTC, strip angka merah, label bar kartu 4–9, hemicycle, Taipei 101, peta, DATE CHECK, krem madu, footer.
- entry.png + entry-300px.jpg (krem) dan build_news29.py utama — JANGAN disentuh.
- Output: entry-white.png + entry-white-300px.jpg + crop ALSO ON putih (entry-white-alsoon.png) diregenerasi.
- #18 tetap "Melbourne — Wilson sworn in as first female premier (10 News)", semua 23 entri ALSO ON tetap tepat 2 baris.

## QA (koordinator, mata sendiri)
Full + 300px + crop 2× ALSO ON putih: SEMUA nama tempat + teks isi + sumber terbaca jelas di 300px (bandingkan dengan versi krem — yang putih harus setara atau lebih terbaca); tidak ada teks terpotong/tumpang tindih; angka konsisten; NOL CACAT.
