# Chand Eze v18.5 — Hybrid Hair Refinement

Chand Eze Hybrid Hair Engine **VERSION 18.5.0** — perbaikan atas v18.4,
fondasi v18.4 dipertahankan, tidak ada fitur lama yang dihapus.
Diverifikasi dengan render Blender 4.0.2 EEVEE aktual (bukan klaim dari
"script berjalan"): semua still, close-up, contact sheet, dan comparison
di bawah dibaca frame demi frame sebelum verdict ditulis.

## Ringkasan

Enam sisa cacat v18.4 yang diperbaiki:

| # | Perbaikan | Verdict |
|---|---|---|
| 1 | Tirai samping seperti sisir → variasi per strand (panjang/lengkung/aliran), bilah emas samping dipecah | **PARTIAL PASS** — tirai bervariasi, side crossings 159 → **130** (baseline v18.3: 2.568), tanpa lattice; bilah emas masih menonjol di depan telinga |
| 2 | Rumbai spike di rim mahkota → `root_min_nz` 0,35 → 0,45 + bend-down + front-silhouette ceiling | **PASS** — 0 ujung strand di atas siluet cap (max tip z 3,5649) |
| 3 | Tube belakang seperti jari + groove tidak terlihat → tube dirampingkan, groove 0,085 + warna `#1A0D03` | **PARTIAL PASS** — **4–5 groove kini terlihat jelas** di still A (syarat ≥2 terpenuhi); tube masih terbaca seperti jari dalam kipas-V |
| 4 | Poni seperti deretan kelopak → sweep campuran + depth lebih besar | **PARTIAL PASS** — depth spread 0,06 → **0,11**, sweep std 0,0877; masih terbaca 3 kelopak |
| 5 | Warna lebih terang/ash tanpa kehilangan saturasi | **PARTIAL PASS** — bangs `(198,165,107)` gap 91 hampir mencapai target; cap `(183,148,85)` gap 98, terbukti lighting-limited |
| 6 | Strand liar di depan dahi → ternyata groove G08/G09, dipendekkan | **PASS** — hilang di kedua side view |

**Verdict metode: C Hybrid PARTIAL PASS, A Stylized PARTIAL PASS.
Tidak ada full pass vs referensi rambut anime blonde — sama seperti
v18.3 dan v18.4.** Kompatibilitas episode penuh (MP4): NOT TESTED.

## Angka terverifikasi (bpy)

- C Hybrid: 50 objek mesh, 6.812 vertex, **1.989 strand spline**
  (dari 3.060 percobaan), 0 akar di wajah, bangs min tip z 3,1205.
- Side crossings **130** (L 66 + R 64); crown flyaway 24 = **7,8%**.
- Test script `scripts/test_hair_system_v18_5.py`: **44/44 PASS**.
- Identity: hash stabil di 2 build, berubah bila seed diubah, lock +
  seed berbeda → WARNING + seed 184201 dipertahankan.
- Tekstur 1A/3B/4C tetap menggerakkan geometri nyata
  (lateral 1A 0,0000 / 3B 0,0215 / 4C 0,0128).

## Cara pakai

```bash
# Uji sistem (Blender 4.0.2, headless):
blender -b --python scripts/test_hair_system_v18_5.py
# Render still uji (depan/samping kiri/samping kanan/belakang):
blender -b --python ../work/hair_test_harness_v18_5.py -- --method C
blender -b --python ../work/hair_test_harness_v18_5.py -- --method A
```

Setup render: Blender 4.0.2 EEVEE, 720×1280, 32 TAA, AgX; kepala
UV-sphere `(0,-.01,2.83)` skala `(.47,.405,.59)`, wajah −Y; kamera
50 mm jarak 3,35; seed 184201. Detail lengkap di
`TEST_LOG_HAIR_V18_5.md` §1.

## Struktur folder

```
chand-eze-v18.5-hybrid/
├── scripts/                # hybrid_hair_engine.py (VERSION 18.5.0),
│                           # blender_renderer_v18.py, test_hair_system_v18_5.py, ...
├── assets/                 # contoh JSON, katalog, template (termasuk hair_identity_lock.json)
├── SKILL.md  PANDUAN_V18.md  PANDUAN.md  ...
├── TEST_LOG_HAIR_V18_5.md  # log pengujian lengkap (§1–§10)
├── CHANGED_FILES_V18_5.md  # diff v18.4→v18.5 + SHA-256 semua file berubah & hasil utama
└── evidence/
    ├── comparison_v18_4_vs_v18_5.jpg   # depan/samping/belakang × v18.4/v18.5
    ├── contact_sheet_hair_v18_5.jpg    # 9 sel berlabel (C 4 view, A 2 view, 3 close-up)
    └── stills_v18_5/                   # C/A stills + TEX + 4 close-up
```

Referensi rambut: screenshot anime 3D ash-blonde @belberbunyi.official
(lit `(200,151,112)` gap 88). Punggung tidak terlihat di referensi —
rekonstruksi belakang adalah asumsi.

## Sisa cacat (jujur)

1. Tube belakang masih seperti jari dalam kipas-V (groove-nya lolos,
   tube-nya belum). 2. Poni masih 3 kelopak dari depan. 3. Bilah emas
   samping masih menutupi sebagian telinga. 4. Tirai vertikal top-front
   masih cukup paralel di side view. 5. Rumbai kecil di rim atas
   kiri/kanan. 6. Warna cap depan di bawah target (lighting-limited).
7. Varian tekstur 4C: side crossings 1.668 (spesifik varian, bukan
   konfigurasi default). 8. Episode penuh: NOT TESTED.
