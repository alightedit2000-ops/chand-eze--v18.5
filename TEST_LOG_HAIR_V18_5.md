# Chand Eze v18.5 — Test Log: Hybrid Hair Refinement

Tanggal: 2026-12-29 (WIB). Fondasi: **v18.4** (tidak membangun ulang dari nol).
Engine: `scripts/hybrid_hair_engine.py` VERSION **18.5.0**.
Karakter/seed/kamera/konfigurasi SAMA seperti v18.3/v18.4 (seed **184201**).
Semua verdict di log ini didasarkan pada **render Blender aktual yang dibaca
sendiri** (stills + close-up + contact sheet + comparison), bukan pada
"script berjalan" atau "JSON valid".

## 1. Setup render (sama untuk semua metode, sama seperti v18.3/v18.4)

- Blender **4.0.2**, EEVEE, **720×1280**, 32 TAA, AgX.
- Kepala UV-sphere `(0,-.01,2.83)` skala `(.47,.405,.59)`, wajah −Y.
- Kamera 50 mm, jarak 3,35. Target `(0,-.01,2.90)`.
- Key light: area (0.6,−1.2,4.4), 150 W, 4×4 m. Fill: area (0.5,1.5,3.0),
  60 W. Rim: area (0.5,2.2,4.2), 180 W.
- Referensi: screenshot anime 3D ash-blonde @belberbunyi.official
  (`Screenshot_20261229-010746.jpg`): lit `(200,151,112)` gap R−B **88**,
  top-lit `(207,170,115)`, shadow `(185,138,96)`. Punggung tidak terlihat —
  rekonstruksi belakang adalah asumsi.
- Harness: `work/hair_test_harness_v18_5.py` (turunan v18.4, path/versi
  disesuaikan). Test: `scripts/test_hair_system_v18_5.py` — **44 cek**
  (31 warisan v18.4 + 13 cek baru untuk keenam perbaikan v18.5).

## 2. Yang berubah di v18.5 (diff vs v18.4 — hanya ini)

Semua perubahan ada di `scripts/hybrid_hair_engine.py` kecuali disebut lain.
`scripts/blender_renderer_v18.py`: VERSION `18.5.0` saja. `SKILL.md` /
`PANDUAN_V18.md`: catatan versi + ringkasan v18.5.

### Perbaikan 1 — tirai samping seperti sisir (fix 1)

- Jitter per strand **hanya di zona side** (deterministik dari seeded RNG,
  bukan fase global acak — fase koheren tetap dipertahankan):
  phase jitter ±0,15 → **±0,35 rad**; wave amplitude **0,5–1,5×**;
  flow tilt x ±0,05, y ±0,03, z ±0,05 (clamp bila tangent.z > −0,5).
- Panjang strand samping (0,14–0,32) → **(0,12–0,36)**.
- `H15_temple_*` lebar 0,10 → **0,08**.
- `H16_side_*` dipecah jadi dua lock: `H16a_side_*` (lebar 0,07,
  path `[(s*.47,.06,3.02),(s*.51,.12,2.82),(s*.52,.16,2.60)]`, wdir Y)
  dan `H16b_side_*` (lebar 0,055,
  path `[(s*.45,-.04,2.96),(s*.49,.02,2.76),(s*.50,.08,2.56)]`,
  wdir `(0,1,.35)`, material shadow).
- Secondary lock objects 18 → **20**; total objek mesh rambut 48 → **50**.
- v3: jitter ringan diperluas ke zona crown/top (phase ±0,25, wave
  0,7–1,3×, tilt ±0,04, **tanpa** clamp z<−0,5 — tangen crown/top memang
  hampir horizontal; clamp itu akan meratakan seluruh mahkota). Tujuannya
  memecah tirai vertikal top-front yang masih paralel di side view v2.

### Perbaikan 2 — rumbai spike di rim mahkota (fix 2)

- Crown `root_min_nz` 0,35 → **0,45**.
- Tail bend-down di `_strand_points`: untuk zona crown/top_L/top_C/top_R,
  bila root z > 3,50, strand ditekuk ke bawah pada t > 0,55 (smoothstep),
  `bend_down = min(1.5, (root_z − 3.50 + 0.02) / max(strand_len,.06))`.
- **Front-silhouette ceiling** (v2, menggantikan cap-surface ceiling v1
  yang menimbulkan rain streaks): `ceil_z = 3.04 + 0.52 *
  sqrt(max(0, 1 − (x/0.53)^2)) + 0.005` — hanya memotong titik yang
  menonjol di atas outline dome depan, menjaga air gap/aliran alami.
- Stat baru: `rim_spike_tips` (ambang z > 3,57), `rim_spike_max_tip_z`.

### Perbaikan 3 — tube belakang seperti jari + groove tidak terlihat (fix 3)

- Tube belakang dirampingkan & divariasikan (asimetris, bukan kipas-V):
  `H10_rear_L` lebar **0,12** tebal 0,10 shadow;
  `H11_rear_CL` lebar **0,17** tebal 0,13 mid;
  `H12_rear_CR` lebar **0,14** tebal 0,11 base;
  `H13_rear_R` lebar **0,13** tebal 0,10 shadow
  (v18.4: 0,18/0,20, tebal 0,13). Backlock H18/H19/H20 0,14 → **0,12**,
  H21/H22 0,12 → **0,10**.
- Groove belakang: lebar 0,060 → **0,085**, tip 0,020 → 0,030,
  tebal 0,020 → **0,028**, offset +y 0,075/0,080 → **+0,100**;
  G14 centre lebar 0,045 → 0,070, tebal 0,026. Semua groove kini memakai
  material groove khusus (bukan shadow).
- **Warna groove: `#3A2410` → `#1A0D03` (v3).** Penyelidikan membuktikan
  groove secara geometri ADA dan ter-render duluan (raycast dari kamera
  belakang mengenai G12 di `(0.119,0.57,2.891)`; render grooves-only
  menunjukkan 5 groove), tetapi `#3A2410` ter-render sebagai
  `(181,147,101)` — hampir sama terangnya dengan tube. Penyebab:
  `v18.hexcol()` mengembalikan nilai sRGB 0–1 tanpa linearisasi, dan
  Blender membaca input warna node sebagai linear, sehingga setiap hex
  ter-render ~2× lebih terang dari nominalnya. Uji recolour membuktikan
  `#1A0D03` ter-render sebagai garis gelap yang jelas
  (diag15: lekuk gelap `(96,63,14)` vs tube `(208,179,130)`).
- Stat baru: `rear_groove_width = 0.085`.
- `G15`/`G16` (groove atas) di-seat ulang sebagai groove cap biasa
  (sebelumnya mengambang 0,06+ di atas permukaan dan terbaca sebagai
  fragmen "cacing" emas di atas cap pada still v1).

### Perbaikan 4 — poni seperti deretan kelopak (fix 4)

- 7 primary lock poni (v18.4: 5 lock sejajar), sweep lateral campuran:
  `(-.38,3.16,3.13,.20,-.08), (-.26,3.22,3.10,.22,+.11),
  (-.13,3.24,3.15,.20,-.06), (.00,3.25,3.11,.23,+.12),
  (.13,3.22,3.16,.20,-.10), (.26,3.20,3.12,.21,+.07),
  (.38,3.15,3.17,.19,-.05)` — format (x, z_top, z_tip, lebar, sweep).
- Depth spread **0,11** (v18.4: 0,06); sweep std **0,0877**,
  range **[−0,10, +0,12]**; ujung tetap runcing (taper dipertahankan).
- Stat baru: `bangs_sweep_std`, `bangs_sweep_range`.

### Perbaikan 5 — warna (fix 5)

- Swatch test dulu (2 ronde, 12 kandidat, metode lit-decile seperti
  v18.4 §5). Ronde 1 (hex lebih terang/desaturasi) GAGAL: gap R−B
  runtuh ke 30–50. Ronde 2: D5 `#A66E2E` hsv 1,3 → lit `(199,168,114)`
  gap 85 dipilih; D4 `#B07030` hsv 1,35 → lit `(203,165,104)` gap 99.
- Final (v4): base **`#A66E2E` hsv 1,3**, mid **`#755636` hsv 1,5**,
  shadow `#54381E` hsv 1,6, root `#4A2F18` hsv 1,6,
  groove **`#1A0D03`** hsv 1,4. Roughness tidak berubah (0,55/0,60).
- v3 sempat memakai base `#B07030` hsv 1,35 + mid `#86684A` hsv 1,4,
  lalu **di-revert**: cap ter-render `(186,148,81)` gap **105** — lebih
  amber dan di luar pita target 70–95, sementara v2 `(182,149,90)`
  gap 92 lebih baik. Tiga base hex berbeda (`#9A6526`, `#A66E2E`,
  `#B07030`) semuanya mendaratkan cap di ~(183,150,88): patch cap
  **lighting-limited, bukan hex-limited** (lihat §5).

### Perbaikan 6 — strand liar di depan dahi (fix 6)

- Identifikasi (5 skrip diagnostik + hide-and-render + proyeksi piksel):
  "strand" itu **bukan strand rambut** — melainkan groove cap samping
  `G09_groove` (kanan) / `G08_groove` (kiri) yang menjalar terlalu jauh
  ke bawah-depan sehingga ujungnya menonjol melewati siluet cap dan
  terbaca sebagai bilah runcing menggantung di depan dahi pada side view.
- Perbaikan: G08/G09 dipendekkan/dinaikkan — direction
  `(±.85,.05,.52)` → `(±.80,.08,.58)`, flow `(±.30,.25,-.90)` →
  `(±.25,.20,-.55)`, lebar tetap 0,040. Min vertex z G08/G09 kini
  **3,2384** (cek baru ≥ 3,20).

## 3. Hasil terverifikasi per metode (angka dari bpy, bukan klaim)

### C — HYBRID v18.5 final (iterasi v4; v1–v3 dicatat di §6)

- Objek mesh rambut total: **50** (clump 14, secondary lock 20,
  groove 16). Vertex mesh total: **6.812**.
- Strand spline dibuat: **1.989** dari 3.060 percobaan
  (ditolak low-root 849, too-short 222, capped-tip 566,
  outward 0, face-root 0). Points/strand: crown/top/bangs 11,
  side/back 9.
- Akar di wajah: **0**.
- Min tip z per zona: crown 3,3233; top_L 3,0871; top_C 3,2941;
  top_R 3,1236; **bangs 3,1205** (≥ 3,10 ✓); side_L 2,5697;
  side_R 2,5711; back 2,3181.
- **Side crossings: 130 total** (L 66/624 pasang/101 strand,
  R 64/598 pasang/98 strand) — v18.4: 159; baseline v18.3: 2.568.
  Chord-deviation CV sisi: **1,65** (n=317, mean 0,0444, sd 0,0732;
  ambang > 0,3).
- Panjang strand samping: L mean 0,176 sd 0,0705 (0,062–0,328);
  R mean 0,1832 sd 0,0712 (0,064–0,353).
- **Rim spikes: 0** ujung di atas z 3,57; max tip z **3,5649**.
- Crown flyaway: **24 = 7,8%** (selektif, dalam target).
- Bangs depth spread **0,11**; sweep std **0,0877**; range [−0,10, +0,12].
- Rear groove width **0,085**. G08/G09 min vertex z **3,2384**.
- Root hash: `ed3e581d9681538d2f943e1f215cd9ab9dba0d7e3f270ba96876e2884bff9ccf`
  (berubah vs v18.4 `f587d508…` — diharapkan: rng stream berubah karena
  jitter top-zone; hash stabil di 2 build identitas sama, lihat §7).
- Test script: **44/44 PASS, 0 FAIL** (Blender 4.0.2).

### A — STYLIZED v18.5 (clumps + grooves, tanpa strand)

- Objek mesh rambut total: **50**; vertex mesh total: **6.812**
  (sama seperti C — A memakai clump/groove yang sama).
- Groove belakang: 5 groove (G10–G14) lebar 0,085, material `#1A0D03`.
- Render 4 view: depan 38,9 dtk; side kiri 33,1; side kanan 30,6;
  belakang 28,7 (di bawah beban mesin, lihat §3 waktu).

### Perbandingan waktu render v18.4 vs v18.5

| View | v18.4 (run bersih) | v18.5 (final v4, di bawah beban) |
|---|---|---|
| C front | 32,0 dtk | 79,6 dtk |
| C side kiri | 27,7 dtk | 70,8 dtk |
| C side kanan | 28,2 dtk | 70,5 dtk |
| C back | 28,1 dtk | 67,1 dtk |
| **C total 4 view** | **116,6 dtk** | **288,0 dtk** |
| A front | 15,2 dtk | 38,9 dtk |
| A side kiri | 12,2 dtk | 33,1 dtk |
| A side kanan | 11,9 dtk | 30,6 dtk |
| A back | 10,6 dtk | 28,7 dtk |
| **A total 4 view** | **50,2 dtk** | **131,3 dtk** |

**Perbandingan ini TIDAK like-for-like — jangan dibaca sebagai engine
v18.5 3× lebih lambat.** Seluruh render v18.5 (v1–v4) berjalan di bawah
beban berat proses lain: load average 4–11 selama render (dua proses
Chrome Headless Shell GPU dari pekerjaan Remotion bersamaan, masing-masing
~63% CPU). Satu percobaan "clean front" saat load 8,34 tetap 77,8 dtk.
Engine v18.5 sendiri punya strand LEBIH SEDIKIT (1.989 vs 2.046) dan
vertex sebanding (6.812 vs 6.600), jadi tidak ada alasan engine-side
untuk melambat 3×. Waktu v18.5 dicatat apa adanya; perbandingan bersih
memerlukan mesin sepi.

### Perbandingan kualitas geometri v18.4 vs v18.5 (C Hybrid)

| Ukuran | v18.4 | v18.5 final |
|---|---|---|
| Objek mesh / vertex | 48 / 6.600 | **50 / 6.812** |
| Strand spline | 2.046 | **1.989** |
| Side crossings | 159 | **130** |
| Crown flyaway | 9,1% | **7,8%** |
| Rim spike tips (>3,57) | (tidak diukur) | **0** |
| Bangs min tip z | 3,1196 | **3,1205** |
| Bangs depth spread | 0,06 | **0,11** |
| Bangs sweep std | (sejajar) | **0,0877** |
| Rear groove width | 0,060 | **0,085** |
| Akar di wajah | 0 | **0** |

## 4. Tabel penilaian per perbaikan (1–6) — bukti = still yang disebut

| # | Perbaikan | Verdict | Bukti frame |
|---|---|---|---|
| 1 | Tirai samping tidak seperti sisir; bilah emas dipecah | **PARTIAL PASS** | `C_hybrid_side_right.png`, `C_hybrid_side_left.png`, `closeup_side.png`: tirai samping kini bervariasi panjang/lengkung, tanpa lattice (crossings 130 < 159, jauh di bawah 2.568) dan tanpa tampilan sisir. TAPI: lock samping H16a/b masih terbaca sebagai bilah emas datar yang menonjol di depan telinga (telinga tertutup sebagian), dan tirai vertikal top-front di atas pelipis masih cukup paralel (jitter top-zone v3 hanya membantu sedikit). |
| 2 | Rumbai spike rim mahkota | **PASS** | `C_hybrid_front.png`, `closeup_crown.png`: 0 ujung strand di atas siluet cap (max tip z 3,5649); mahkota terbaring alami di atas cap, tanpa rain streaks (v1) dan tanpa blob (v1). Sisa: rumbai kecil masih menonjol ke samping di rim kiri/kanan atas pada front view — bukan di atas siluet. |
| 3 | Tube belakang + groove terlihat | **PARTIAL PASS** | `A_stylized_back.png`, `C_hybrid_back.png`, `closeup_rear.png`: **4–5 groove belakang kini terlihat jelas** sebagai garis gelap vertikal pada tube (syarat ≥2 groove di still A TERPENUHI; lekuk piksel `(96,63,14)` vs tube `(208,179,130)`). TAPI: tube tetap terbaca sebagai jari-jari dalam kipas-V — lebih sempit/bervariasi dari v18.4, namun siluet keseluruhannya belum berubah. |
| 4 | Poni bukan deretan kelopak | **PARTIAL PASS** | `C_hybrid_front.png`, `closeup_bangs.png`: sweep campuran (std 0,0877, −0,10…+0,12), depth 0,11, lock saling tumpang-tindih, tidak ada horn; strand mat melunakkan. TAPI: dari depan masih terbaca sebagai 3 kelopak membulat yang terpisah (di A lebih jelas lagi — tanpa strand mat, 3 petal segitiga). |
| 5 | Warna lebih terang/ash, saturasi terjaga | **PARTIAL PASS** | Lihat §5. Bangs `(198,165,107)` gap 91 hampir mencapai target; sebagian besar area lebih terang dari v18.4; gap 66–98. TAPI: cap depan `(183,148,85)` gap 98 masih di bawah target (195–205,150–160,105–120) dan terbukti lighting-limited. |
| 6 | Strand liar di depan dahi | **PASS** | `C_hybrid_side_left.png` DAN `C_hybrid_side_right.png`: tidak ada lagi bilah menggantung di depan dahi di kedua sisi. Penyebabnya groove G08/G09 (bukan strand), sudah dipendekkan (min z 3,2384). |

## 5. Warna — hasil ukur (perbaikan 5)

Median patch PIL (r=12), area sama seperti v18.4 §5. Referensi:
lit `(200,151,112)` gap 88; top-lit `(207,170,115)`; shadow `(185,138,96)`.
Target tugas: cap depan (195–205, 150–160, 105–120), gap ~70–95.

| Area (still) | v18.4 | v18.5 final (v4) | Selisih vs ref |
|---|---|---|---|
| Cap depan (360,320), C front | (183,151,91) gap 92 | **(183,148,85) gap 98** | R −17, G −3, B −27 |
| Cap depan (360,280), C front | (167,133,72) gap 95 | **(171,144,104) gap 67** | R −29, G −7, B −8 |
| Bangs (360,490), C front | (184,151,91) gap 93 | **(198,165,107) gap 91** | R −2, G +14, B −5 |
| Tirai samping (430,760), C side R | (147,115,63) gap 84 | **(152,123,81) gap 71** | vs shadow: R −33, G −15, B −15 |
| Tube belakang (360,750), C back | (184,151,94) gap 90 | **(186,159,120) gap 66** | R −14, G +8, B +8 |
| Strand belakang (200,750), C back | (175,142,86) gap 89 | **(122,90,46) gap 76** | (patch kini jatuh pada groove gelap) |
| Cap belakang top-lit (360,330), C back | (207,183,149) gap 58 | **(208,189,165) gap 43** | R +1, G +19, B +50 |

Swatch (lit-decile, terverifikasi pada swatch v18.4): ronde 1 —
`#A87B45` hsv1,2 (198,180,155) gap 43; `#B08A52` hsv1,1 (198,186,168)
gap 30; `#AC7C40` hsv1,1 (198,181,157) gap 41; `#B98A4E` hsv1,2
(199,183,159) gap 40 — semuanya runtuh saturasinya. Ronde 2 —
D3 `#A86512` hsv1,2 (201,167,99) gap 102; D4 `#B07030` hsv1,35
(203,165,104) gap 99; D5 `#A66E2E` hsv1,3 (199,168,114) gap 85
(dipilih); D6 `#9A6526` hsv1,35 (197,162,92) gap 105.

**Temuan penting (v3→v4):** cap depan TIDAK merespons perubahan base
hex. `#9A6526` → (183,151,91); `#A66E2E` → (182,149,90);
`#B07030` → (186,148,81) gap 105 (lebih amber, di-revert). Patch cap
dipatok oleh sudut cahaya/geometri dome, bukan oleh hex. Untuk mencapai
target cap (195–205,150–160,105–120) diperlukan perubahan pencahayaan
(energi/sudut key light) atau roughness — di luar lingkup perbaikan
warna v18.5 dan tidak dicoba agar tidak merusak setup yang sama dengan
v18.3/v18.4. Bangs sudah hampir mencapai target; saturasi terjaga
(gap 66–98 di sebagian besar area).

## 6. Iterasi yang dilakukan (jujur)

- **v1:** variasi sisi bekerja (crossings 139), stray blade hilang,
  warna lebih terang. GAGAL: cap-surface ceiling membuat rain streaks
  (strand menempel datar di cap); poni bercelah + horn di x=−0,52;
  fragmen "cacing" G15/G16 mengambang di atas cap; groove belakang
  tetap tidak terlihat.
- **v2:** silhouette ceiling (streaks hilang, spike 0); poni v2
  (sweep campuran, tanpa horn); G15/G16 di-seat ulang (blob hilang);
  tube belakang dirampingkan. SISA: groove tetap tidak terlihat
  (material `#3A2410` ternyata ter-render terang); tirai vertikal
  top-front paralel di side view; cap depan tidak lebih terang.
- **v3:** groove `#1A0D03` TERBUKTI terlihat jelas (diag15 + A back);
  base `#B07030` hsv 1,35 dicoba — cap `(186,148,81)` gap 105, LEBIH
  BURUK dari v2; jitter top-zone ditambahkan. SISA: warna v3 mundur.
- **v4 (final):** base/mid di-revert ke nilai v2 (`#A66E2E` hsv 1,3 /
  `#755636` hsv 1,5); groove `#1A0D03` + jitter top-zone dipertahankan.
  Test 44/44 PASS; semua still final di-render ulang dari engine v4
  dan dibaca sendiri.

## 7. Tabel penilaian per target (bukti = still yang disebut)

### C — Hybrid v18.5 final

| Target | Verdict | Bukti |
|---|---|---|
| Tirai samping bervariasi, tanpa lattice | **PARTIAL PASS** | Crossings 130; `C_hybrid_side_right.png` — variasi jelas, tanpa lattice; bilah emas masih menonjol |
| Tidak ada spike di atas siluet cap (depan) | **PASS** | `C_hybrid_front.png`, `closeup_crown.png`; 0 tips > 3,57 |
| Groove belakang terlihat (≥2, still A) | **PASS** | `A_stylized_back.png` — 4–5 groove jelas |
| Tube belakang tidak seperti jari/kipas-V | **FAIL** (sebagai target penuh) | `C_hybrid_back.png`, `A_stylized_back.png` — lebih sempit/bervariasi, tapi siluet jari + kipas-V masih terbaca. Dinilai PARTIAL PASS pada perbaikan 3 secara keseluruhan karena groove-nya lolos; target tube-nya sendiri belum lolos. |
| Poni organik, side-swept, bukan kelopak | **PARTIAL PASS** | `C_hybrid_front.png`, `closeup_bangs.png` — sweep/depth membaik, tetap 3 kelopak |
| Warna cap ≈ (195–205,150–160,105–120), gap 70–95 | **PARTIAL PASS** | §5 — bangs hampir target; cap (183,148,85) gap 98, lighting-limited |
| Tidak ada strand di depan dahi (kedua sisi) | **PASS** | `C_hybrid_side_left.png`, `C_hybrid_side_right.png` |
| Wajah bersih (0 akar di wajah) | **PASS** | bpy: 0 roots in face region |
| Mahkota padat, flyaway selektif | **PASS** | Flyaway 7,8%; `C_hybrid_front.png` |
| Tekstur 1A/3B/4C menggerakkan geometri | **PASS** | TEX: lateral 1A 0,0000 / 3B 0,0215 / 4C 0,0128; bend 1A 0,0000 / 3B 0,0700 / 4C 0,1100; 2B 1.989 vs 4C 1.939 strand |
| Identity lock | **PASS** | Hash sama di 2 build (`ed3e581d…`); seed berbeda → hash berbeda (`00618add…`); lock + seed berbeda → WARNING + seed 184201 dipertahankan |
| Stock groom mask wajah | **PASS** | STOCKMASK: 7.000 spline, 0 akar di wajah, min tip z 2,3764 |

### A — Stylized v18.5

| Target | Verdict | Bukti |
|---|---|---|
| Wajah paling bersih / poni paling rapi | **PARTIAL PASS** | `A_stylized_front.png` — wajah bersih, tapi poni tetap 3 petal segitiga |
| Groove belakang terlihat | **PASS** | `A_stylized_back.png` — 4–5 groove jelas |
| Tube belakang tidak seperti jari | **FAIL** | Sama seperti C — siluet jari/kipas-V masih terbaca |
| Render lebih cepat dari C | **PASS** | A 131,3 dtk vs C 288,0 dtk (4 view, di bawah beban yang sama) |

### Repair a–e, identity, kompatibilitas

- Repair v18.2 (mask wajah, shelf clamp, side curtain, starburst,
  V-seam, white washout): **tetap PASS** — 0 akar wajah, tidak ada
  shelf, tidak ada starburst/V-seam; washout tidak kembali
  (gap 66–98, bukan washout v18.3).
- Fitur lama: **tidak ada yang dihapus** — engine, renderer, WebGL,
  dan seluruh fitur v18.4 dipertahankan (hanya parameter/cek yang
  ditambah/diubah, lihat §2).
- Kompatibilitas episode penuh (MP4): **NOT TESTED** (hanya still
  kepala; tidak ada render MP4 episode).

## 8. Kesimpulan

**C Hybrid: PARTIAL PASS. A Stylized: PARTIAL PASS. Tidak ada full pass
vs referensi rambut anime blonde — sama seperti v18.3 dan v18.4.**

Enam perbaikan v18.4 yang ditargetkan:

- **Lolos (PASS):** rim spike (2), stray strand dahi (6).
- **Membaik tapi belum lolos penuh (PARTIAL PASS):** tirai samping (1),
  tube+groove belakang (3 — groove-nya lolos, tube-nya belum), poni (4),
  warna (5).

Kemajuan terukur vs v18.4: side crossings 159 → **130**; crown flyaway
9,1% → **7,8%**; bangs depth spread 0,06 → **0,11** dengan sweep campuran;
groove belakang dari **tidak terlihat → 4–5 groove jelas**; cap-top blob
dan rain streaks v1 sudah tidak ada; stray blade hilang di kedua sisi.

Sisa cacat yang masih terbuka (jujur):

1. Tube belakang masih terbaca sebagai jari-jari dalam kipas-V meski
   lebih sempit/bervariasi — memerlukan perubahan bentuk yang lebih
   radikal (mis. tube tidak lagi lurus vertikal, atau lock tumpang-tindih
   antar tube), bukan sekadar penyempitan.
2. Poni masih 3 kelopak membulat yang terpisah dari depan (terutama di A).
3. Bilah emas samping (H16a/b) masih menonjol dan menutupi sebagian
   telinga.
4. Tirai vertikal top-front masih cukup paralel di side view (jitter
   ±0,04 terlalu halus untuk terlihat pada skala ini).
5. Rumbai kecil masih menonjol ke samping di rim atas kiri/kanan (front).
6. Warna cap depan (183,148,85) masih di bawah target; terbukti
   lighting-limited — perbaikan berikutnya harus menyentuh pencahayaan,
   bukan hex.
7. Varian tekstur 4C: side crossings 1.668 (vs 2B: 130) — spesifik
   varian 4C (wave_amp 0,0, 13 points/strand), bukan konfigurasi
   default; dicatat, tidak dikejar di v18.5.
8. Kompatibilitas episode penuh: NOT TESTED.

## 9. Verifikasi akhir

- Test script `test_hair_system_v18_5.py`: **44/44 PASS, 0 FAIL**
  (Blender 4.0.2, dijalankan ulang setelah edit v4 terakhir).
- Semua still final (C 4 view + A 4 view) + 4 close-up + contact sheet
  + comparison **dibaca sendiri** sebelum verdict ditulis.
- Contact sheet v18.5: baris close-up **tersusun benar** — perbaikan
  atas bug v18.4: semua sel diisi dengan cover-resize + centre-crop
  (tanpa `thumbnail()` yang meninggalkan pita hitam), dan baris close-up
  memakai sel lebih pendek (360×240) karena close-up bangs/mahkota
  memang lebar. Hasil akhir dibaca ulang: tidak ada area hitam/offset.
- Close-up di-crop dari render asli (bukan AI), box v18.4 ×1,4:
  bangs C front (110,400–610,590); crown C front (140,140–580,340);
  side C side_right (240,540–600,960); rear C back (150,480–570,980).
- Original v18.2 + v18.3 + v18.4 **tidak berubah**: SHA-256 semua file
  di `work/v18_3_hybrid/` dan `work/v18_4_hybrid/` dibandingkan dengan
  hash sebelum bekerja — diff kosong. ZIP asli
  `chand-eze-v18_2-advanced-human-hair-repair.zip` md5
  `f22112c574cb6e35760a64e24de1525c` (terverifikasi ulang).
- ZIP final `unzip -t` OK; tanpa `__pycache__`.
- Tidak ada unggahan ke layanan apa pun. Folder GitHub hanya disiapkan
  lokal (tidak dibuat repo, tidak diunggah).

## 10. File hasil

- `evidence/TEST_LOG_HAIR_V18_5.md` (log ini)
- `evidence/comparison_v18_4_vs_v18_5.jpg` (720×2022)
- `evidence/contact_sheet_hair_v18_5.jpg` (1080×1622)
- `evidence/stills_v18_5/`:
  `C_hybrid_front.png`, `C_hybrid_side_left.png`,
  `C_hybrid_side_right.png`, `C_hybrid_side.png` (salinan side_right),
  `C_hybrid_back.png`, `A_stylized_front.png`,
  `A_stylized_side_left.png`, `A_stylized_side_right.png`,
  `A_stylized_side.png` (salinan side_right), `A_stylized_back.png`,
  `TEX_2B_front.png`, `TEX_4C_front.png`,
  `closeup_bangs.png`, `closeup_side.png`, `closeup_crown.png`,
  `closeup_rear.png`, plus subfolder `v1/`, `v2/`, `v3/` (still
  iterasi — bukti iterasi, bukan still final).
- `work/counts_C_hybrid_v18_5.json`, `counts_A_stylized_v18_5.json`,
  `counts_TEX_v18_5.json`, `counts_IDENTITY_v18_5.json`,
  `counts_STOCKMASK_v18_5.json`
- `work/hair_C_hybrid_v18_5.blend`, `work/hair_A_stylized_v18_5.blend`
- `work/hair_test_harness_v18_5.py`,
  `work/make_contact_sheet_v18_5.py`,
  `work/colour_swatch_v18_5.py`, `work/colour_swatch_v18_5b.py`,
  `work/apply_v185_edits.py`, `work/apply_v185_edits_v2.py`,
  `work/apply_v185_edits_v3.py`, `work/diag*_v18_5_*.py`
  (skrip diagnostik stray/groove/rim/blob)
- `~/workspace/your_files/chand-eze-v18.5-hybrid-hair.zip`
  (source v18.5 + evidence + work, cermin layout ZIP v18.4)
- `evidence/CHANGED_FILES_V18_5.md` — daftar file berubah v18.4→v18.5
  + SHA-256 tiap file berubah dan tiap file hasil utama.
- `work/v18_5_github/` — folder siap-publish GitHub (lokal saja):
  source v18.5 lengkap + README.md + TEST_LOG_HAIR_V18_5.md +
  CHANGED_FILES_V18_5.md + evidence/ (comparison, contact sheet,
  stills, close-up).

## 11. Addendum — Rekonsiliasi publikasi (2026-12-29, 16:07 WIB)

Addendum ini DITAMBAHKAN setelah §9 ditulis; teks §9 di atas TIDAK diubah.

- Pernyataan §9 ("Tidak ada unggahan ke layanan apa pun. Folder GitHub
  hanya disiapkan lokal") benar pada saat log ini ditulis (15:49 WIB).
- Setelah itu, pada 15:54 WIB, 60 file teks v18.5 dipublikasikan ke repo
  publik https://github.com/alightedit2000-ops/chand-eze--v18.5
  (tanda hubung ganda; branch `main`, commit `4721ad9e`) — README,
  TEST_LOG ini, CHANGED_FILES, source, dan dokumentasi. Verifikasi
  tanpa login: SHA-256 file-file tersebut di `raw.githubusercontent.com`
  sama persis dengan file lokal.
- Yang pada 16:07 WIB BELUM ada di repo: folder `evidence/` (comparison,
  contact sheet, 16 stills/close-up — HTTP 404), 12 JPG
  `assets/katalog/`, file `work/` (`.blend`, counts, harness), dan ZIP
  v18.5 (tidak ada Release; daftar release kosong). SHA-256 ZIP lokal
  `d9a871dd0a60f8548394964634ca8ca572e705bba76cd1b3e7e6447ae2e7758f`
  cocok dengan `CHANGED_FILES_V18_5.md`, tetapi belum ada salinan ZIP
  yang dipublikasikan untuk dibandingkan.
- Audit lengkapnya: `PUBLICATION_AUDIT_V18_5.md` (repo root dan
  `evidence/`). Rencana berikutnya: `V18_6_PLAN.md`.
- Tidak ada hasil pengujian, angka, atau verdict pada §1–§10 yang
  diubah oleh addendum ini.
