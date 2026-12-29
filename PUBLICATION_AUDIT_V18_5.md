# Audit Rekonsiliasi Publikasi — Chand Eze v18.5

**Tanggal audit:** 2026-12-29, 16:07 WIB  
**Auditor:** Muse (pemeriksaan independen, tanpa login, via API publik GitHub + `raw.githubusercontent.com`)  
**Repo:** https://github.com/alightedit2000-ops/chand-eze--v18.5 (tanda hubung GANDA; `chand-eze-v18.5` satu hubung = 404)  
**Branch:** `main` — HEAD saat audit: `2067af7f` ("test: remove temporary binary upload check file")

Dokumen ini TIDAK mengubah hasil pengujian v18.5. Semua verdict, angka, dan
§1–§10 pada `TEST_LOG_HAIR_V18_5.md` tetap berlaku apa adanya. Yang
direkonsiliasi di sini hanyalah status publikasinya.

## 1. Kronologi yang benar

| Waktu (WIB) | Peristiwa |
|---|---|
| 14:45–14:46 | User memerintahkan seluruh hasil v18.5 dipublikasikan ke GitHub publik (bukan tautan internal Muse), dan memilih GitHub sebagai jalur utama. |
| 14:47 | Pengembangan v18.5 dimulai (subagent koordinator, fondasi v18.4). GitHub belum terhubung saat itu. |
| 14:52 | OAuth GitHub berhasil; akun `alightedit2000-ops` terhubung. Tautan instalasi GitHub App diberikan. |
| 15:05 | User: "Buatkan". Percobaan `create_repository` GAGAL: 403 Resource not accessible by integration — GitHub App belum terpasang di akun. |
| 15:42 | User membuat repo sendiri dan meminta verifikasi akses. Akses terverifikasi: baca OK (README + commit awal), tulis OK (file sementara `ACCESS_CHECK.md` dibuat, dibaca balik, lalu dihapus; repo kembali bersih). |
| 15:51 | Pengembangan + pengujian v18.5 selesai; laporan disampaikan. Folder siap-publish `work/v18_5_github/` (90 file) terverifikasi lengkap. |
| 15:54 | **Publikasi pertama:** 60 file teks terunggah ke repo dalam commit `4721ad9e` ("Chand Eze v18.5 Hybrid Hair Engine: source, test report, and docs (text files)"). 30 file binary GAGAL diunggah (batasan tool, lihat §3). Release TIDAK BISA dibuat lewat konektor (tidak ada tool create-release). |
| 15:54 | Browser task dimulai untuk mengunggah 30 binary lewat web UI GitHub + membuat Release v18.5. Task menunggu login GitHub user (kartu secure entry) sejak ~15:55 — belum diisi saat audit ini ditulis. |
| 16:07 | User memerintahkan audit rekonsiliasi publikasi ini + rencana v18.6. |

## 2. Rekonsiliasi §9 TEST_LOG_HAIR_V18_5.md

§9 log tersebut berbunyi (dikutip persis, TIDAK diubah):

> "Tidak ada unggahan ke layanan apa pun. Folder GitHub hanya disiapkan
> lokal (tidak dibuat repo, tidak diunggah)."

Pernyataan itu **benar pada saat ditulis** (log final 15:49 WIB, sebelum
unggahan pertama pukul 15:54 WIB) dan **kedaluwarsa setelahnya** — bukan
kesalahan, melainkan catatan yang mendahului publikasi. Rekonsiliasinya:

- Teks §9 dipertahankan apa adanya sebagai catatan historis.
- Ditambahkan **Addendum §11** pada log yang sama (berstempel tanggal),
  yang menyatakan: 60 file teks sudah dipublikasikan ke
  `alightedit2000-ops/chand-eze--v18.5` (commit `4721ad9e`, 15:54 WIB);
  30 file binary dan Release belum ada (lihat §3).
- Tidak ada hasil pengujian, angka, atau verdict yang diubah dalam
  proses ini.

## 3. Verifikasi per file via URL GitHub langsung (tanpa login)

Metode: `GET https://api.github.com/repos/alightedit2000-ops/chand-eze--v18.5/git/trees/main?recursive=1`
(daftar lengkap file di repo) + `GET https://raw.githubusercontent.com/.../main/<path>`
dengan pencocokan SHA-256 terhadap file lokal. Semua pengecekan dilakukan
saat audit, 16:07 WIB.

### 3a. ADA di repo — terverifikasi (60 file teks)

| File | URL | Bukti |
|---|---|---|
| `README.md` (4.416 byte) | https://github.com/alightedit2000-ops/chand-eze--v18.5/blob/main/README.md | raw SHA-256 `9833db93…` = lokal |
| `TEST_LOG_HAIR_V18_5.md` (23.848 byte) | https://github.com/alightedit2000-ops/chand-eze--v18.5/blob/main/TEST_LOG_HAIR_V18_5.md | raw SHA-256 `8b69c04c…` = lokal (versi pra-addendum; addendum §11 di-push setelah audit ini) |
| `CHANGED_FILES_V18_5.md` (5.203 byte) | https://github.com/alightedit2000-ops/chand-eze--v18.5/blob/main/CHANGED_FILES_V18_5.md | raw SHA-256 `e7c84650…` = lokal |
| `scripts/hybrid_hair_engine.py` (60.338 byte) | https://github.com/alightedit2000-ops/chand-eze--v18.5/blob/main/scripts/hybrid_hair_engine.py | raw SHA-256 `87b90d91…52fd7` = `CHANGED_FILES_V18_5.md` |
| `scripts/test_hair_system_v18_5.py` (12.569 byte) | https://github.com/alightedit2000-ops/chand-eze--v18.5/blob/main/scripts/test_hair_system_v18_5.py | raw SHA-256 cocok dengan lokal |
| `scripts/blender_renderer_v18.py`, `SKILL.md`, `PANDUAN_V18.md`, seluruh `scripts/*.js/py`, `assets/*.json`, `assets/contoh/*.json`, `assets/templates/*.json` | (tree API, tercantum lengkap) | Tercantum di tree repo, ukuran sesuai |

### 3b. TIDAK ADA di repo — terverifikasi tidak ada (HTTP 404)

| File / folder | Status | Keterangan |
|---|---|---|
| `evidence/` (seluruh folder: comparison, contact sheet, 16 stills/close-up) | 404 — tidak ada | `evidence/comparison_v18_4_vs_v18_5.jpg`, `evidence/contact_sheet_hair_v18_5.jpg`, `evidence/stills_v18_5/closeup_bangs.png` (dan 15 PNG lain) semuanya 404. Folder `evidence/` tidak tercantum di tree repo. |
| `assets/katalog/*.jpg` (12 file) | 404 — tidak ada | Hanya 2 file JSON katalog ada di repo; 12 JPG tidak ada. |
| `work/` (counts JSON, `.blend`, harness, skrip diagnostik) | 404 — tidak ada | File-file ini ada di dalam ZIP v18.5, tetapi tidak termasuk folder siap-publish GitHub, jadi tidak diunggah ke repo. |
| ZIP `chand-eze-v18.5-hybrid-hair.zip` | Tidak ada di repo | Tidak ada file `.zip` di tree repo; tidak ada Release yang melampirkannya. |

### 3c. ZIP SHA-256 — BELUM bisa dicocokkan dengan file publik

- Hash lokal: `d9a871dd0a60f8548394964634ca8ca572e705bba76cd1b3e7e6447ae2e7758f`
  (17.737.241 byte, `unzip -t` OK) — cocok dengan catatan di
  `CHANGED_FILES_V18_5.md`.
- **Tidak ada salinan ZIP yang dipublikasikan** untuk dibandingkan, jadi
  pencocokan SHA-256 terhadap file publik **PENDING** sampai Release
  v18.5 terbit. Jangan menyatakan ZIP sudah terpublikasi.

### 3d. GitHub Release — BELUM ADA

- `GET /repos/.../releases` → `[]` (nol release). `GET /repos/.../tags` → `[]`
  (nol tag). **Tidak ada Release v18.5.** Pernyataan sebaliknya adalah
  klaim palsu.
- Penyebab: konektor GitHub MCP tidak memiliki tool create-release
  (hanya `get_latest_release`, `get_release_by_tag`, `list_releases` —
  semuanya baca). Release harus dibuat lewat web GitHub (browser task
  sedang menunggu login user) atau cara lain yang sah.

## 4. Pemisahan versi v18.3 / v18.4 / v18.5

- Repo `chand-eze--v18.5` saat ini **hanya berisi v18.5** — tidak ada
  file v18.3 atau v18.4 yang tercampur ke dalamnya. Pemisahan terjaga.
- v18.3 dan v18.4 tetap ada sebagai versi terpisah di workspace:
  `work/v18_3_hybrid/`, `work/v18_4_hybrid/` (hash terverifikasi tidak
  berubah), serta ZIP `your_files/chand-eze-v18.3-hybrid-hair.zip` dan
  `chand-eze-v18.4-hybrid-hair.zip`. Keduanya **belum dipublikasikan**
  ke GitHub — itu bukan pencampuran, tapi cakupan publikasi yang
  memang baru v18.5.
- Rekomendasi: saat Release v18.5 dibuat, beri tag `v18.5` pada commit
  yang sesuai. Bila v18.3/v18.4 kelak dipublikasikan, jadikan Release
  terpisah (tag `v18.3`, `v18.4`) atau repo terpisah — JANGAN digabung
  ke branch `main` repo ini.

## 5. Yang masih tertunda (blocker)

1. **Login GitHub user** untuk browser task (kartu secure entry sejak
   ~15:55 WIB, belum diisi). Setelah login: unggah 30 binary + buat
   Release v18.5 + lampirkan ZIP.
2. Setelah itu: verifikasi ulang semua URL evidence (comparison,
   4 close-up, contact sheet), URL unduhan ZIP release, dan SHA-256
   ZIP release vs `d9a871dd…7758f`, sebelum menyatakan publikasi lengkap.
3. Addendum §11 log + dokumen audit ini + `V18_6_PLAN.md` di-push ke
   repo sebagai file teks (menyusul audit ini).

## 6. Rencana v18.6

Lihat `V18_6_PLAN.md` (dokumen terpisah, di repo root dan di
`evidence/`). Ringkasnya — enam prioritas, dikerjakan HANYA di salinan
pengembangan terpisah `work/v18_6_hybrid/` (fondasi v18.5, dibuat
setelah audit ini selesai; source v18.5 tidak diubah):

1. Rear tubes tidak lagi seperti jari/kipas-V (perubahan bentuk radikal).
2. Bangs menjadi aliran organik, bukan tiga segitiga.
3. Side locks tidak menutupi telinga.
4. Top-front strands tidak paralel seperti sisir.
5. Varian 4C diperbaiki tanpa merusak profil tekstur lain.
6. Warna cap lewat evaluasi pencahayaan terkontrol (bukan hex lagi).
