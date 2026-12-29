# Panduan Singkat - 3D Animation Video Chand Eze

Paket ini memakai aturan inti di `SKILL.md` (termasuk ekstraksi kostum otomatis dari naskah, `bgm` & `sfx` wajib per adegan, `ground_lock`, dan *fallback* aksi tanpa pukul/jatuh/sihir).

## Isi
- `SKILL.md` - aturan utama, format JSON, katalog *homage*, dan *cue* audio.
- `scripts/` - `style3d.html`, `style3d_scenes.js`, `render.py`, `katalog.py`.
- `assets/contoh/` - naskah siap pakai (`hujan_berdua`, `kota_kendaraan`, `pegang_barang`, `kelas_ramai`, `lari_hujan`, plus contoh *pop-up* & duel bila ada).
- `assets/katalog/` - referensi visual rambut, wajah, karakter, barang, kendaraan, dan *homage* non-IP.
- `assets/audio/cue_presets.json` - *preset* & *default* BGM/SFX.

## Langkah Cepat
1. Siapkan Python 3, `ffmpeg`, lalu jalankan `pip install playwright numpy pillow` dan `playwright install chromium`.
2. Render uji: `python3 scripts/render.py assets/contoh/hujan_berdua.json hasil.mp4`
3. Gandakan JSON contoh, tulis ciri pakaian langsung di naskah/dialog (hindari mengulang daftar manual bila tidak perlu), lalu render ulang.

## Tips & Anti-Nyasar
- Cek *frame* dulu dengan `--stills 1.0,3.0` sebelum render penuh.
- Sesuaikan `--jobs` dengan jumlah CPU; untuk *chat* Claude, pakai **1 *skill* saja** dan pisahkan *file* `.WAV` agar tidak cepat habis limit.
- Dua orang berpayung: beri jarak `x` minimal `2.5`.
- Warna kendaraan: mobil/angkot/bus/sepeda pakai `"warna":"#2f6fb5"`, motor pakai `"warna_kendaraan":{"C":"#hex"}`.
- *Close-up* wajah & ekspresi: pakai kamera `dekat`.
- Jaga `foot_lock` / `ground_lock` dan `cue_sheet` tetap sinkron walau memakai *generator* yang suaranya sudah menyatu.


## Variasi Pakaian v16
- Pilih `jenis_baju` atau `model_baju` dari `assets/katalog/wardrobe_catalog.json` (kaos, kemeja, polo, jaket, hoodie, blazer, batik, rompi, tunik, dress, mantel, sweater, seragam).
- Jangan gunakan sweater sebagai default; sesuaikan kostum dengan adegan dan jaga kontinuitas karakter.
- Renderer kini memberi detail bentuk berbeda untuk setiap model pakaian. Jalankan `python3 scripts/katalog.py assets/katalog` (perlu Chromium Playwright) untuk membuat lembar pratinjau katalog.


## Engine v5 JSON + External AI Studio Sync (v17)
- Tempelkan JSON/naskah ke Claude dan minta mode Engine v5 JSON.
- Skill mempertahankan teks dialog sumber dan menambahkan metadata waktu serta viseme per baris.
- Tanpa waveform/timecode AI Studio, timestamp ditandai sebagai estimasi; sinkronisasi presisi memerlukan data waveform/timecode.
- Template: `assets/templates/engine_v5_external_sync.template.json`.
- Validasi struktur: `python3 scripts/validate_v5_json.py cerita_v5.json`.
- Beberapa key Engine v5 dapat menjadi metadata bila renderer lokal belum mengenalinya. JSON valid tidak otomatis berarti semua fitur runtime sudah didukung.
- Untuk adegan aksi, skill memakai koreografi sinematik abstrak dan non-instruksional, bukan panduan teknik pertarungan nyata.


## Chand Eze v18 — Cinematic Blender Renderer
Lihat `PANDUAN_V18.md` untuk instalasi, audio mapping, dan perintah render. Jalur render default sekarang Blender, bukan renderer WebGL lama.
