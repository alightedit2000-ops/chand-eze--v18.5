# Chand Eze v18 — Cinematic Blender Renderer

## Apa yang berubah

v18 mengganti jalur render default dari Chromium + WebGL SwiftShader menjadi Blender. Paket v17 dan aset katalog tetap disertakan sebagai referensi/legacy, tetapi bukan renderer default.

- Gaya: stylized cinematic.
- Output default: 9:16, 1080×1920, 60 FPS, H.264 + AAC.
- Material: Principled BSDF, roughness, micro texture, skin subsurface, metal, glass, polished hospital floor.
- Karakter: kepala oval anatomis yang lebih terdefinisi, rahang/dagu, telinga, hidung, mata berlapis, alis, bibir, rambut strand curves, tangan lima jari, kostum berdasarkan `character_costume_lock`.
- Set: interior bangsal rumah sakit dengan ranjang, monitor, TV, jendela, IV stand, pintu, key/fill/rim lights.
- Kamera: portrait framing, depth of field, shot markers per adegan.
- Audio: WAV eksternal di VSE; tidak dibuat ulang oleh generator SFX lama.
- JSON v5.4 dibaca read-only. Bagian 2 yang timestamp-nya reset diberi offset timeline +125 detik oleh adapter render, tanpa mengubah data sumber.

## Kebutuhan

- Blender 3.6+; Blender 4.x direkomendasikan.
- FFmpeg tersedia di PATH untuk muxing MP4.
- Ruang disk cukup untuk render 1080×1920 60 FPS.

Blender tidak disertakan di ZIP. Mesin eksekusi tempat paket dijalankan harus memiliki Blender.

## Validasi sumber

```bash
python3 scripts/validate_v54.py episode_2_gabungan_v5_4.json
```

## Render 9:16

```bash
./render_v18.sh episode_2_gabungan_v5_4.json \
  "Generated Audio December 28, 2026 - 12_09AM.wav" \
  episode_2_cinematic_v18.mp4 125
```

Atau:

```bash
blender -b --python scripts/blender_renderer_v18.py -- \
  --json episode_2_gabungan_v5_4.json \
  --audio "Generated Audio December 28, 2026 - 12_09AM.wav" \
  --out episode_2_cinematic_v18.mp4 \
  --resolution 1080x1920 --fps 60 --audio-offset 125
```

## Catatan audio penting

WAV yang dilampirkan berdurasi 142,41 detik. JSON memiliki dua bagian cerita dengan total 240 detik (bagian pertama 125 detik, bagian kedua 115 detik). Secara default, WAV ditempatkan mulai detik 125 dan tidak dipercepat/dipotong; karena itu audionya berakhir pada detik 267,41 dan frame akhir video ditahan sampai audio selesai.

Jika WAV berisi potongan yang dikelompokkan per speaker atau tidak mengikuti urutan dialog, audio tidak bisa disinkronkan per baris hanya dari waveform. Buat peta potongan berdasarkan pendengaran:

1. Analisis jeda/energi WAV:
   ```bash
   python3 scripts/analyze_audio_v18.py "voice.wav" --out audio_activity_v18.json
   ```
2. Salin `assets/templates/audio_sync_map.example.json` dan isi setiap `kode`, `wav_start_sec`, `wav_end_sec`, dan `timeline_start_sec`.
3. Render dengan `--audio-map audio_sync_map.json`.

Analyzer hanya menemukan kandidat rentang suara; ia bukan speech recognition dan tidak tahu identitas speaker atau kata yang diucapkan. Sinkronisasi fonem presisi memerlukan transkrip bertimestamp/phoneme alignment atau pemetaan klip manual.

## Batas kemampuan yang harus dinyatakan

- Renderer menghasilkan geometri karakter prosedural stylized dan rig skeleton dasar. Ini bukan library karakter komersial/scan manusia, bukan rig facial blendshape lengkap, dan bukan simulasi cloth/hair groom tingkat film.
- Rambut strand dibuat sebagai curve geometry; gerak dinamis rambut belum disimulasikan secara penuh.
- Fisika kain, air, pecahan kaca, dan collision di JSON dipertahankan sebagai kontrak/metadata; tidak semua sistem tersebut telah diimplementasikan sebagai simulasi bake penuh di v18.
- `collision_policy`, `ground_lock`, `foot_lock`, dan batas fisik tidak boleh dihapus dari JSON. Validasi struktur tidak membuktikan seluruh aturan tersebut sudah aktif sebagai solver runtime.
- Jangan mengklaim hasil 1080p/60 FPS atau render selesai sebelum Blender menyelesaikan semua frame dan file MP4 dapat dibuka.


## Advanced Human Hair System v18.2

Renderer `scripts/blender_renderer_v18.py` now builds one scalp-attached multi-spline
curve groom instead of a floating UV-sphere hair cap and 34 decorative curves.
The default groom uses 7,000 deterministic strands, distributed over the upper
scalp, crown, temples, sides and back. The head ellipsoid is used as the scalp
surface reference. Strand seed and style can be supplied per character through
`hair_identity` in the character JSON. The renderer supports `short`, `medium`,
`long`, and `curly` strand-length profiles.

Example:

```json
{
  "hair_identity": {
    "locked": true,
    "system": "advanced_human_hair",
    "character_id": "dimas",
    "style": "short",
    "texture_type": "2B",
    "seed": 184201,
    "strand_count": 7000,
    "density": "very_dense",
    "color": "#241812"
  }
}
```

The same character must reuse the same `hair_identity` object across scenes.
The lock is a deterministic renderer input; it does not create persistent storage
by itself. Claude or the project workflow must carry the profile forward.

Validation limitation: Python syntax and archive integrity can be checked without
Blender, but final strand appearance, render time and Blender-version behavior
must be verified with an actual Blender render.

## Hybrid Hair Engine v18.5

- Engine rambut: `scripts/hybrid_hair_engine.py` (VERSION 18.5.0; refinement dari v18.4, bukan rebuild).
- Dispatch: engine hybrid adalah default bila `hair_identity.system == 'hybrid_hair_engine'` ATAU `style == 'anime'`; selain itu dipakai stock `create_hair_groom()` yang sudah diperbaiki (facial-exclusion mask, clamp rak-z dihapus).
- Fondasi: Method A stylized mesh clumps (Bezier-tube melengkung, bukan prisma datar) + Method C hybrid strands yang akarnya di permukaan clump dan arahnya mengikuti flow clump setempat, ujung dipotong di ujung clump.
- `texture_type` 1A–4C kini mengubah geometri nyata (gelombang/keriting clump dan strand), bukan metadata. Contoh identitas memakai 2B.
- Hair Identity Lock: `hair_identity` (system, character_id, style, texture_type, seed, strand_count, density, color, coverage_angle, strand_radius, locked) ditulis sebagai custom properties pada objek groom/clump DAN ke `assets/templates/hair_identity_lock.json` beserta hash posisi akar. Hash sama untuk identitas yang sama, berubah bila seed berubah; bila `locked=true`, engine mempertahankan seed/style terkunci dan mencatat WARNING. Batas: lock berbasis renderer + file, bukan database.
- Stock groom B TIDAK lagi generator utama sebelum bug-nya diperbaiki; ia dipertahankan dan sudah diberi mask wajah.
- Renderer WebGL lama (`scripts/style3d.html`, `style3d_scenes.js`) tidak disentuh dan HAIR6 tidak diaktifkan kembali sebagai default.
- Bukti: `evidence/TEST_LOG_HAIR_V18_5.md`, `evidence/stills_v18_5/`, `evidence/contact_sheet_hair_v18_5.jpg`. Tidak ada metode yang PASS penuh terhadap referensi anime pirang — dinilai per perbaikan di log.
