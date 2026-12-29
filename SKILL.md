---
name: 3d-animation-video-chand-eze
description: Renderer animasi 3D stylized cinematic berbasis Blender, kompatibel JSON Engine v5.4 dan WAV eksternal.
---

# Chand Eze — v18 Cinematic Blender Renderer


## Renderer utama v18 (wajib dipakai)

- Renderer utama sekarang `scripts/blender_renderer_v18.py` berbasis Blender 3.6+ (Blender 4.x direkomendasikan), bukan renderer Chromium/SwiftShader lama.
- Gunakan `render_v18.sh episode_2_gabungan_v5_4.json voice.wav output.mp4 125` atau jalankan Blender secara langsung sesuai `PANDUAN_V18.md`.
- Profil visual: stylized cinematic, PBR materials, skin subsurface, facial features, groom strands, soft area lighting, depth of field, rumah sakit 3D, 9:16, 1080x1920, 60 FPS.
- `episode_2_gabungan_v5_4.json` dibaca sebagai read-only. Adapter hanya menambahkan offset 125 detik untuk bagian 2 pada timeline hasil render; file sumber tidak ditulis ulang.
- Semua key schema v5.4 tetap berada di file sumber. Jangan menyederhanakan atau menghapus `render_pipeline_lock`, `sync_enforcement`, `material_and_physics_library`, `advanced_impact_environmental_physics`, `collision_policy`, `ground_lock`, `foot_lock`, `fade_out`, atau `subtitle_safe_bottom_px`.
- WAV eksternal tidak diganti dengan audio sintetis. Jika WAV direkam per kelompok speaker atau urutannya berbeda dari naskah, wajib gunakan `--audio-map` yang diisi berdasarkan hasil mendengarkan. `analyze_audio_v18.py` hanya mendeteksi energi/silence, bukan mengenali kata atau speaker.
- Viseme memakai `viseme_seq` v5.4 (`t`) atau `offset_sec`. Bila data fonem/audio per baris tidak tersedia, gerak mulut bersifat estimasi dari teks dan tidak boleh disebut sinkron fonem presisi.
- Renderer Blender memerlukan Blender terpasang pada mesin render. Tidak boleh mengklaim video telah dirender jika proses Blender/FFmpeg belum selesai dan file output belum ada.
- Renderer v17 Chromium/SwiftShader tetap disimpan sebagai legacy; jangan gunakan sebagai jalur default untuk target cinematic.

## Katalog pakaian wajib
Gunakan `assets/katalog/wardrobe_catalog.json` sebagai katalog pilihan kostum. Jangan menjadikan sweater sebagai pakaian default. Jika naskah tidak menyebut pakaian, pilih variasi yang sesuai konteks dan karakter dari: kaos, kemeja, polo, jaket, hoodie, blazer, batik, rompi, tunik, dress, mantel, dan sweater.

### Aturan pemilihan kostum
- Sesuaikan pakaian dengan lokasi, cuaca, pekerjaan, usia, budaya, kegiatan, dan suasana adegan.
- Variasikan pakaian antarkarakter. Jangan membuat semua karakter memakai sweater/hoodie atau model yang sama kecuali naskah memang meminta seragam.
- Pertahankan kostum karakter secara konsisten sepanjang cerita. Ganti hanya jika ada pergantian pakaian yang dinyatakan dalam cerita.
- Jika tidak ada arahan kostum, gunakan variasi deterministik per karakter; jangan mengacak pakaian setiap frame atau setiap adegan.
- Untuk setiap karakter, tentukan `jenis_baju` atau `model_baju` dengan salah satu ID katalog. Renderer mendukung: `kaos`, `kemeja`, `polo`, `jaket`, `hoodie`, `blazer`, `batik`, `rompi`, `tunik`, `dress`, `mantel`, `sweater`, `seragam`.
- Tetapkan juga warna utama, warna aksen, motif/bahan, bawahan (`celana` atau `rok`), sepatu, dan aksesori bila relevan. Jangan hanya menulis warna.
- Untuk sekolah, gunakan seragam yang sesuai jenjang bila memang konteksnya sekolah. Untuk cerita Indonesia, pertimbangkan batik, seragam sekolah, pakaian kerja, dan pakaian kasual yang masuk akal.
- Jangan memaksakan pakaian terbuka atau tidak sesuai umur/konteks karakter.

## Contoh format karakter
```json
{
  "karakter": {
    "dimas": {
      "preset": "DIMAS",
      "jenis_baju": "kemeja",
      "baju": "#285c42",
      "dalaman": "#f2eadc",
      "celana": "#303744",
      "sepatu": "#292a30"
    },
    "lia": {
      "preset": "LIA",
      "jenis_baju": "jaket",
      "baju": "#a83d55",
      "dalaman": "#f4e8dd",
      "celana": "#34405c",
      "sepatu": "#6d4a2f"
    }
  }
}
```

## Profil Gerak Baku
- Easing masuk: `ease-out`, durasi `0.4s`, overshoot ringan (`0.06` / peak `1.08`).
- Anti-kaku: `followLagSec: 0.06`, `headTiltDeg: 3.5`, napas/idle halus (`state: hold` & `downed` tetap terkunci).
- Kemunculan berurutan (*stagger*): jeda `0.1s` antar karakter/elemen.
- Kepadatan adegan: tambahkan karakter latar/pendukung & properti aktif agar *frame* lebih ramai.

## Roster & Aturan Narator
- Karakter utama: `dimas`, `juragan_sarmin`, `tetangga` (kepala bulat putih, baju motif daun/V, tungkai *stick* hitam).
- Saat `Narator` aktif, semua aktor wajib `bicara: false` dan `lip_sync: false`.

## FPS, tekstur, dan dunia
- Standar render: **60 fps**.
- Aktifkan tekstur prosedural tajam (`anisotropy: 16`, `bumpMap` + `roughnessMap`) dan hindari material polos.
- Latar meluas ujung ke ujung: tanah 2400m, sky dome 1600m, kabut horizon menyatu, serta lapisan lingkungan hingga batas pandang.
- `scripts/style3d.html` otomatis memuat `scripts/asal_mula_auto_patch.js`.

## Katalog dan skrip
- `assets/katalog/wardrobe_catalog.json`: katalog pilihan pakaian.
- `scripts/style3d_scenes.js`: pemetaan `jenis_baju` / `model_baju` ke renderer.
- `scripts/style3d.html`: detail visual siluet pakaian.


## Mode baru: Engine v5 JSON + External AI Studio Sync

Jika pengguna menempelkan JSON adegan, storyboard, atau naskah lalu meminta
"perbarui", "hasilkan", "aktifkan JSON", atau menyebut profil Engine v5,
gunakan **Engine v5 JSON Mode**. Mode ini menghasilkan satu dokumen JSON valid,
bukan ringkasan atau storyboard bebas.

### Kontrak output
- Output akhir hanya satu objek JSON valid. Jangan bungkus dalam Markdown,
  jangan tambahkan komentar, trailing comma, atau teks di luar JSON.
- Pertahankan semua key dan nilai sumber yang tidak diminta untuk diubah.
  Jangan mengganti nama, menghapus, atau mengarang ulang key engine yang sudah
  ada. Secara khusus pertahankan `collision_policy`, `ground_lock`,
  `foot_lock`, `subtitle_safe_bottom_px` (240), dan `fade_out` bila ada.
- Pertahankan teks `teks`, `dialog`, `narasi`, dan `vo_clean` persis seperti
  sumber: jangan parafrasa, koreksi ejaan, mengubah tanda baca, atau memotong.
- Tetapkan `fps: 60` dan `audio_mode: "external_ai_studio_sync"` untuk profil
  ini. Jangan mengubah audio menjadi baked-in.
- Setiap baris dialog diberi `durasi_est_sec`, `mulai_sec`, `selesai_sec`,
  dan `viseme_seq`. Waktu bersifat detik absolut pada timeline video; offset
  viseme bersifat relatif terhadap awal baris dialog.
- `viseme_seq` hanya memakai label `A`, `I`, `U`, `E`, `O` dengan `offset_sec`.
  Untuk `vo_narasi`, `vo_batin`, dan `vo_closing`, set `bicara:false`,
  `lip_sync:false`, `viseme_seq:[]`. Untuk dialog karakter dan
  `siaran_tv`, aktifkan sinkronisasi mulut pada aktor/speaker yang benar.
- Jangan mengklaim sinkronisasi waveform presisi jika waveform atau timecode
  AI Studio tidak disediakan. Tanpa waveform, tandai timing sebagai estimasi
  menggunakan `timing_source:"estimated_from_text"`; jika waveform/timecode
  tersedia, gunakan `timing_source:"ai_studio_waveform"` dan selaraskan
  offset dengan data tersebut.
- Pertahankan atau tambahkan `subtitle_safe_bottom_px: 240` dan `fade_out`
  sesuai struktur engine v5 sumber. Jangan mengarang nilai `fade_out` jika
  sumber sudah menetapkannya.

### Template metadata dialog
Gunakan struktur berikut sebagai pola, sambil mempertahankan key sumber lain:
```json
{
  "nama": "Nama Speaker",
  "teks": "Teks asli tanpa perubahan",
  "mulai": 1.2,
  "selesai": 3.8,
  "mulai_sec": 1.2,
  "selesai_sec": 3.8,
  "durasi_est_sec": 2.6,
  "timing_source": "estimated_from_text",
  "bicara": true,
  "lip_sync": true,
  "viseme_seq": [
    {"v": "A", "offset_sec": 0.18},
    {"v": "I", "offset_sec": 0.54},
    {"v": "U", "offset_sec": 0.91},
    {"v": "E", "offset_sec": 1.37},
    {"v": "O", "offset_sec": 1.92}
  ]
}
```
Contoh di atas hanya ilustrasi bentuk data; jangan memaksakan lima vokal jika
tidak terdengar/terdapat pada baris sebenarnya. Petakan vokal yang dominan
berdasarkan fonetik teks dan, jika tersedia, waveform. `offset_sec` harus
berada dalam rentang `0 <= offset_sec <= durasi_est_sec`, urut menaik.

### Anatomi, rig, dan properti
- Untuk profil karakter realistis, minta kepala anatomis membulat, bukan kubus;
  gunakan rig artikulasi yang sesuai gaya visual dan gerak sekunder yang halus.
- Tangan/prop harus mempunyai attachment socket dan batas kolisi yang konsisten
  dengan skala karakter. Jangan menyatakan fitur rig aktif bila engine/asset
  yang digunakan belum mengimplementasikannya.
- Rambut, kumis, dan jenggot ditangani sebagai groom/strand terpisah hanya bila
  renderer mendukungnya. Jika tidak, catat sebagai kebutuhan asset, jangan
  mengklaim physics collision sudah berjalan.

### Aksi dan benturan sinematik
- Untuk adegan aksi fiksi, prioritaskan bahasa visual sinematik yang tidak
  instruksional: gerak menghindar, blocking abstrak, benturan energi/perisai,
  cut kamera, recoil kartun, debu, dan gelombang kejut.
- Jangan menyusun instruksi pertarungan dunia nyata, teknik serangan yang dapat
  ditiru, sasaran anatomi, cara memakai senjata, atau urutan gerak rinci untuk
  melukai orang. Jangan membuat koreografi menjadi panduan latihan.
- Jika skema sumber membutuhkan `combat_exchange`, gunakan deskripsi abstrak
  non-operasional seperti `stylized_clash`, `energy_guard`, atau
  `cinematic_evade`. Titik kontak hanya boleh berupa titik efek visual pada
  perisai/objek/permukaan aman, bukan target tubuh rentan. Hindari penetrasi
  mesh; tampilkan benturan melalui efek, recoil, dan cut.
- Jangan mengarang benturan bila naskah tidak memuat aksi kontak.

### Energi, dunia, dan audio
- Energi fiksi dapat divisualisasikan sebagai volume aura, partikel terarah,
  distorsi udara, shockwave, debu, serta pantulan cahaya pada lingkungan.
  Efek tidak boleh berubah menjadi instruksi penggunaan senjata atau bahan
  berbahaya.
- Tambahkan detail pencahayaan, DOF, material, cuaca, dan lokasi sesuai adegan,
  tanpa mengubah fakta naskah.
- `duck_under_vo:true` pada BGM bila ada voice-over. Sinkronkan cue SFX ke
  timestamp dialog/impact yang benar-benar ada; jangan menempatkan cue secara
  acak.
- Bila renderer tidak mengenali suatu key, pertahankan key tersebut dalam JSON
  dan beri tahu pengguna di dokumentasi bahwa key itu metadata/ekstensi dan
  perlu adapter engine. Jangan mengklaim renderer v5 sudah menjalankannya
  hanya karena JSON lolos validasi.

### Validasi sebelum output
Periksa JSON dapat diparse, timeline tidak negatif, `selesai_sec` lebih besar
dari `mulai_sec`, `durasi_est_sec` konsisten, viseme berurutan dan berada dalam
durasi dialog, teks sumber identik, serta key engine wajib tidak hilang.
Untuk narasi/batin/closing, pastikan lip-sync mati dan viseme kosong.
Gunakan `assets/templates/engine_v5_external_sync.template.json` sebagai
referensi bentuk data dan `scripts/validate_v5_json.py` untuk pemeriksaan
struktural bila tersedia.

## Hybrid Hair Engine v18.5

- v18.5 refinement (lihat `evidence/TEST_LOG_HAIR_V18_5.md`): variasi per strand di tirai samping (lattice tetap jauh di bawah baseline v18.3), bend-down strand rim + root_min_nz crown 0,45, tube belakang lebih ramping/asimetris + groove belakang lebih lebar/gelap, poni sweep campuran kiri/kanan (depth spread 0,12), warna base #A66E2E hsv 1,3 (lebih terang, gap tetap ~85), groove samping G08/G09 dipendekkan — keduanya adalah 'strand liar' di depan dahi v18.4 (terbukti lewat proyeksi, bukan strand).

- Rambut default memakai `scripts/hybrid_hair_engine.py` bila `hair_identity.system == 'hybrid_hair_engine'` atau `style == 'anime'`; selain itu stock groom yang sudah diperbaiki.
- Fondasi: mesh clumps stylized melengkung + strand hybrid mengikuti permukaan clump, dengan facial/bangs exclusion mask (0 akar di wajah, ujung poni di atas alis).
- `texture_type` 1A–4C mengubah geometri (gelombang/keriting), bukan sekadar metadata.
- Hair Identity Lock tersimpan di `assets/templates/hair_identity_lock.json` (hash posisi akar; sama untuk identitas yang sama, berubah bila seed berubah).
