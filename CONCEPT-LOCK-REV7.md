# CONCEPT LOCK — NEWS-29 REVISI 7 (kurangi berita bawah supaya terbaca)

Perintah Rendi (30 Nov ~18:45 WIB, setelah melihat versi putih rev 6): "Maksud nya gini hapus beberapa berita yang bawah biar keliatan" — hapus BEBERAPA berita di seksi ALSO ON supaya yang tersisa kelihatan/terbaca. Ini revisi KONTEN, bukan warna. Diterapkan ke KEDUA versi (putih DAN krem) supaya mana pun yang Rendi pilih sudah siap.

## Diagnosis (koordinator, mata sendiri + baca kode)
- Seksi ALSO ON saat ini: 23 entri (10–32), 4 kolom × 5–6 entri, font 17, jarak antar entri 42px — padat dan susah dibaca di 300px meski warna sudah diperdalam (rev 6).
- Menghapus 7 entri membebaskan ruang vertikal: 4 kolom × 4 entri tersisa → tiap entri bisa naik font + jarak, tanpa ruang kosong mati.
- Tiga dari 7 yang dihapus adalah duplikasi/kelanjutan cerita utama 1–9 (Moe Bye + Mrauk-U = kelanjutan Myanmar #2; Lusail/Wellington/Montevideo = olahraga minor; California = obituari selebriti; Bern = kebijakan minor).

## 7 entri yang DIHAPUS (nomor lama → alasan)
1. #13 Lusail — "Antonelli wins Qatar GP, 10th win (Reuters)" — olahraga minor (balap F1, hasil rutin); MIDDLE EAST masih 7 cerita.
2. #19 Wellington — "Tall Blacks qualify for 2027 World Cup (NZ Herald)" — olahraga minor (kualifikasi basket); OCEANIA masih 1 cerita (Melbourne).
3. #28 Montevideo — "Palmeiras lift a 4th Libertadores (Reuters)" — olahraga minor (sepak bola klub); SATU-SATUNYA cerita S AMERICA → chip S AMERICA dihapus, region jadi 7.
4. #32 California — "Mike Love, Beach Boys co-founder, dies at 85 (Zark)" — obituari selebriti, nilai berita paling rendah; N AMERICA masih 1 cerita (Los Angeles).
5. #20 Moe Bye — "rescuers search the wedding ruins (AFP)" — kelanjutan/duplikasi cerita utama #2 (Myanmar wedding airstrike); SE ASIA masih 2 cerita.
6. #21 Mrauk-U — "nine killed at a market in Rakhine (AFP)" — konflik Myanmar skala kecil, satu region dengan #2; SE ASIA masih 2 cerita.
7. #17 Bern — "Switzerland votes to ease arms export rules (Globe Recap)" — kebijakan minor satu negara; EUROPE masih 8 cerita.

## Yang DIPERTAHANKAN (16 entri ALSO ON, nomor baru 10–25)
| Baru | Lama | Tempat — isi |
|---|---|---|
| 10 | 10 | Jerusalem — Netanyahu offers Eisenkot first term (BBC) |
| 11 | 11 | Gaza — Israeli strike kills two MSF aid workers (Reuters) |
| 12 | 12 | Los Angeles — M5.0 quake off Manhattan Beach (AP) |
| 13 | 14 | Riyadh — coalition strikes 19 Houthi targets (AP) |
| 14 | 15 | Islamabad — Pakistan sends troops to Saudi Arabia (AP) |
| 15 | 16 | Gulf of Oman — US disables ship breaching Iran blockade (AP) |
| 16 | 18 | Melbourne — Wilson sworn in as first female premier (10 News) |
| 17 | 22 | Madrid — polls close 20:00 CET; count tonight (Reuters) |
| 18 | 23 | Taipei — KMT holds capital, Chiang 53.7–45.7 (Reuters) |
| 19 | 24 | Tirana — students call day two of protests (Reuters) |
| 20 | 25 | Kyiv — Zelensky: 1,960+ drones, 1,600+ bombs in a week (AP) |
| 21 | 26 | Beijing — China insists on reunification after DPP gains (BBC) |
| 22 | 27 | Tehran — Iran 'used Starlink' for drone control (Washington Post) |
| 23 | 29 | Tbilisi — tens of thousands rally for the EU (AFP) |
| 24 | 30 | West Bank — Israeli forces fatally shoot a Palestinian (AP) |
| 25 | 31 | Gaza — Hamas says strike targeted al-Hayya son (AP) |

Penomoran BERURUTAN 10–25, tidak ada nomor lompat. Cerita 1–9 TIDAK berubah.

## Total baru (konsisten di semua tempat)
- Total cerita: 32 → **25 STORIES** (9 kartu utama + 16 ALSO ON).
- Top bar (baris 191): `"25 STORIES  ·  7 REGIONS  ·  ALL FROM SUNDAY 29 NOVEMBER 2026"`.
- Region chips (baris 247): `["EUROPE 8","MIDDLE EAST 7","SE ASIA 2","E ASIA 4","S ASIA 2","N AMERICA 1","OCEANIA 1"]` — jumlah 8+7+2+4+2+1+1 = 25; chip "S AMERICA 1" DIHAPUS (region jadi 7). Perhitungan: EUROPE 9−1 (Bern), MIDDLE EAST 8−1 (Lusail), SE ASIA 4−2 (Moe Bye, Mrauk-U), E ASIA 4, S ASIA 2, N AMERICA 2−1 (California), S AMERICA 1−1 (Montevideo → 0), OCEANIA 2−1 (Wellington).
- Grep "32" dan "8 REGIONS" dan "S AMERICA" di kedua script untuk memastikan tidak ada sisa hitungan lama (DATE CHECK dan footer TIDAK menyebut jumlah cerita — verifikasi).
- README repo: kalau menyebut "32 stories", update ke 25 juga.

## Layout baru seksi ALSO ON (manfaatkan ruang yang dibebaskan)
- 4 kolom × 4 entri: `cols = [also[0:4], also[4:8], also[8:12], also[12:16]]`.
- Font naik: SANS 17 → **20** (teks isi, nomor, nama tempat), lh 20 → **24**, jarak antar entri `yy += 42` → **63**. Cek: entri mulai yy = AY+48 = 1743; 4 entri × 63 = 252px; entri terakhir mulai 1743+3×63 = 1932, 2 baris × lh 24 = 48px → bawah ≈ 1980, garis footer di 2000 — seksi terisi penuh, tanpa ruang kosong mati.
- Kode recolor nama tempat HARUS ikut naik ke font baru: pengukuran `d.textlength(..., font=SANS(20))`, gambar `SANS_B(20)`, tinggi rect penghapus disesuaikan (yy−2 s.d. yy+23).
- CATCOL baru (nomor baru): 10 BLUE, 11 CRIMSON, 12 SLATE_PURPLE, 13 CRIMSON, 14 CRIMSON, 15 TEAL, 16 BLUE, 17 BLUE, 18 BLUE, 19 ORANGE, 20 CRIMSON, 21 BLUE, 22 CRIMSON, 23 ORANGE, 24 CRIMSON, 25 CRIMSON. GREEN dan (di putih) BRONZE_DARK kini tidak terpakai di ALSO ON — konstanta boleh dibiarkan (tidak berbahaya) atau dihapus; jangan ubah warna lain.
- RISIKO: font 20 membuat entri panjang membungkus ke 3 baris (maks 2). Builder HARUS mengukur tiap entri di font baru; entri yang jadi 3 baris DIPERPENDK minimal dengan fakta tetap utuh (contoh yang mungkin perlu: Madrid buang "; count tonight", Kyiv buang "in a week" atau angka kedua, Beijing buang "after DPP gains", Tehran "for drone control" → "for drones", Melbourne sesuaikan bila perlu). Kalau >3 entri butuh diperpendek, turun ke font 19 (lh 23) dan ukur ulang. Catat font akhir + pemendekan apa pun di laporan.
- Versi putih: warna gelap rev 6 TETAP (GREEN/TEAL/SLATE_PURPLE/ORANGE gelap + BRONZE_DARK — yang masih terpakai: TEAL, SLATE_PURPLE, ORANGE gelap); latar putih TETAP.

## Yang TIDAK berubah
- Cerita 1–9, layout lain, ilustrasi, warna (selain yang disebut), strip timeline UTC, strip angka merah, label bar kartu 4–9, hemicycle, Taipei 101, peta + pin 1–9, DATE CHECK, footer, krem madu (krem tetap krem, putih tetap putih).
- Output: entry.png + entry-300px.jpg (krem) DAN entry-white.png + entry-white-300px.jpg (putih) diregenerasi, + crop ALSO ON kedua versi.

## QA (koordinator, mata sendiri)
Full + 300px + crop 2× ALSO ON KEDUA versi: entri tersisa terbaca jelas di 300px; penomoran berurutan 10–25 tanpa lompat; total 25 cerita + 7 region konsisten di top bar dan chips (jumlah chip = 25); tidak ada teks terpotong/tumpang tindih; tidak ada ruang kosong mati; angka konsisten; NOL CACAT.
