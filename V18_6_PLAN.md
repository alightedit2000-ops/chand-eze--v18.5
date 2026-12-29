# Chand Eze v18.6 — Rencana Pengembangan (DRAFT — belum ada perubahan source)

**Tanggal rencana:** 2026-12-29  
**Fondasi:** v18.5 (`work/v18_5_hybrid/`, VERSION 18.5.0) — TIDAK dibangun ulang dari nol.  
**Aturan keras:** Jangan mengubah source v18.5. Kerjakan HANYA di salinan
pengembangan terpisah `work/v18_6_hybrid/` (dibuat SETELAH audit publikasi
v18.5 selesai). Original v18.2, v18.3, v18.4, v18.5 tidak diubah
(verifikasi hash sebelum/sesudah). Jangan klaim PASS tanpa render Blender
aktual yang dibaca sendiri; jangan klaim kompatibilitas episode penuh
sebelum diuji. Pertahankan v18.3/v18.4/v18.5 sebagai versi terpisah.

## 0. Titik awal (temuan v18.5 yang harus diatasi)

Dari `TEST_LOG_HAIR_V18_5.md` §8 + pemeriksaan frame oleh Muse:

1. Tube belakang masih jari-jari dalam kipas-V (target tube: FAIL).
2. Poni masih 3 kelopak/segitiga besar yang datar dari depan.
3. Bilah emas samping H16a/b menutupi sebagian telinga.
4. Tirai vertikal top-front masih cukup paralel di side view.
5. Varian 4C: side crossings 1.668 (vs 2B: 130) — spesifik varian.
6. Warna cap (183,148,85) di bawah target; terbukti lighting-limited
   (tiga base hex berbeda mendarat di ~(183,150,88)).

Yang SUDAH lolos di v18.5 dan harus dipertahankan: rim spike 0,
stray dahi hilang, groove belakang terlihat (4–5 groove), side crossings
130, crown flyaway 7,8%, 0 akar wajah, test 44/44 PASS, identity lock.

## 1. Rear tubes tidak lagi seperti jari / kipas-V

**Masalah:** tube lebih sempit/bervariasi pun siluet keseluruhannya tetap
kipas-V vertikal; penyempitan saja terbukti tidak cukup (v18.5 §8.1).

**Pendekatan:**
- Ubah bentuk secara radikal, bukan sekadar lebar: tube tidak lagi lurus
  vertikal — variasikan kelengkungan, arah tumbuh, dan panjang antar tube
  (mis. tube tengah lebih panjang dan melengkung ke satu sisi, tube luar
  lebih pendek dan menyebar), serta tumpang-tindihkan lock antar tube
  sehingga siluet belakang terbaca sebagai massa berlapis, bukan 5 jari.
- Pertahankan groove belakang yang sudah terlihat (lebar 0,085, material
  `#1A0D03`) — groove harus tetap ≥2 terlihat jelas di still A.

**Ukur:** analisis siluet belakang (lebar/posisi ujung tube), jumlah
groove terlihat di `A_stylized_back.png`, dan penilaian visual
perbandingan v18.5 vs v18.6.

## 2. Bangs menjadi aliran rambut organik, bukan tiga segitiga

**Masalah:** 7 lock dengan sweep campuran masih terbaca sebagai 3 segitiga
kuning besar yang datar (terutama di A, tanpa strand mat).

**Pendekatan:**
- Ganti 3 lock besar dengan lock yang LEBIH BANYAK dan LEBIH KECIL,
  saling tumpang-tindih mengikuti satu kurva aliran menyapu ke samping
  (side-swept flow field), bukan satu baris lock sejajar.
- Variasikan panjang, kelengkungan, dan depth lebih jauh; ujung tetap
  runcing; strand mat dipertahankan untuk melunakkan tepi.
- Kriteria visual: dari depan, poni terbaca sebagai aliran menyapu,
  bukan baris segitiga/kelopak yang terpisah.

**Ukur:** sweep std, depth spread, dan close-up bangs (bandingkan dengan
`closeup_bangs.png` v18.5).

## 3. Side locks tidak menutupi telinga

**Masalah:** H16a/b (lebar 0,07 / 0,055) masih terbaca sebagai bilah emas
datar di depan telinga; telinga tertutup sebagian.

**Pendekatan:**
- Sempitkan dan pendekkan H16a/b, geser path-nya ke belakang (menjauhi
  pipi/telinga), dan/atau pecah bilah menjadi lock yang lebih kecil
  dengan celah di area telinga.
- Strand samping tetap ada (jangan dihapus sebagai jalan pintas).

**Ukur:** metrik keterlihatan telinga di side view (area telinga yang
tertutup clump/strand) + penilaian visual `closeup_side.png`.

## 4. Top-front strands tidak paralel seperti sisir

**Masalah:** jitter top-zone v18.5 (±0,04) terlalu halus untuk terlihat
pada skala ini; tirai vertikal di atas pelipis masih paralel.

**Pendekatan:**
- Perkuat variasi per strand di zona top-front (phase/wave/tilt lebih
  besar dari v18.5, tetapi bertahap dan terukur), dengan arah mengikuti
  arah lokal clump di bawahnya — bukan acak global.
- Jaga metrik lattice: side crossings harus tetap jauh di bawah baseline
  v18.3 (2.568); target tetap di kisaran v18.5 (130) — variasi tidak
  boleh mengembalikan pola jala.

**Ukur:** side crossings (algoritma yang sama), chord-deviation CV,
dan close-up side.

## 5. Varian 4C diperbaiki tanpa merusak profil lain

**Masalah:** 4C memiliki side crossings 1.668 (vs 2B: 130) — diduga
interaksi `wave_amp` 0,0 + 13 points/strand pada profil coily.

**Pendekatan:**
- Diagnosis dulu: uji 4C dengan variasi wave_amp dan points/strand
  secara terpisah untuk menemukan penyebabnya.
- Perbaiki HANYA pada jalur profil 4C (atau per-profil), lalu uji ulang
  SEMUA profil 1A–4C (geometri lateral/bend + strand count + crossings)
  untuk memastikan 1A/2B/3B tidak berubah.

**Ukur:** tabel per-profil (lateral, bend, strand, crossings) v18.5 vs
v18.6; semua profil selain 4C harus identik/tidak memburuk.

## 6. Warna cap lewat evaluasi pencahayaan terkontrol

**Masalah:** cap lighting-limited — tiga base hex berbeda mendarat di
~(183,150,88); target cap (195–205, 150–160, 105–120) tidak tercapai
dengan mengubah hex.

**Pendekatan:**
- Evaluasi pencahayaan TERKONTROL (bukan menebak hex): variasikan
  energi dan sudut key light, lalu roughness, satu variabel sekali,
  dengan karakter/seed/kamera yang sama.
- Ukur patch cap yang sama di setiap varian; pilih pengaturan yang
  membawa cap ke pita target TANPA merusak area lain (bangs, tube,
  tirai) dan tanpa mengembalikan washout.
- Hex base/mid TIDAK diubah kecuali hasil evaluasi membuktikan
  sebaliknya.

**Ukur:** tabel patch warna per area per varian pencahayaan vs target;
gap R-B tetap 70–95.

## 7. Pengujian (sama seperti v18.5)

- Karakter, seed 184201, kamera, konfigurasi SAMA; Blender 4.0.2 EEVEE.
- Render Hybrid C (depan/kiri/kanan/belakang) + Stylized A + close-up
  bangs/side/crown/rear + comparison v18.5 vs v18.6 + contact sheet
  (periksa baris close-up tersusun benar).
- Test script `test_hair_system_v18_6.py` (44 cek warisan + cek baru
  untuk keenam prioritas). Target: semua PASS; verdict per perbaikan
  dari frame yang dibaca sendiri.
- Waktu render: usahakan run bersih (mesin sepi) agar perbandingan
  v18.5 vs v18.6 like-for-like — celah pengukuran v18.5.
- Kompatibilitas episode penuh: NOT TESTED (hanya still kepala)
  kecuali benar-benar merender MP4 episode.

## 8. Publikasi (setelah v18.6 selesai)

- Folder siap-publish `work/v18_6_github/` (cermin v18.5).
- Push file teks via konektor GitHub; file binary + Release lewat
  browser task di github.com SEJAK AWAL (pelajaran v18.5: jangan
  menunggu akhir untuk jalur binary/release).
- Tag `v18.6`, Release terpisah; v18.3/v18.4/v18.5 tetap versi terpisah.
- Verifikasi semua URL tanpa login + SHA-256 ZIP sebelum menyatakan
  publikasi lengkap.
