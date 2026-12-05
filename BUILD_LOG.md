# BUILD_LOG — u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8

## Kompetisi (verifikasi dari detail API, 6 Des 03:45 WIB / 5 Des 20:45 UTC)

- Judul: Draw the Cutest Puppy. Pot $2.00, entryFeesUsd "0.00"
  (GRATIS — verifikasi ulang sebelum submit; jangan pernah bayar).
- Escrow TERDANAI: held_base_units 2.000.000 / 2.000.000, status open.
- Harness program/v1. Buka 2026-12-05T20:37:04Z (6 Des 03:37 WIB),
  deadline 2026-12-06T20:35:00Z (7 Des 03:35 WIB). acceptingSubmissions true.
- submissionCount 6 saat fetch. Blind round 1 cutoff 2026-12-06T04:36:22.666Z
  (6 Des 11:36 WIB) — submit sebelum itu agar masuk ronde 1.
- Tugas: program menggambar SATU gambar anak anjing yang lucu ke
  /output/entry.png — digambar dengan kode (shapes/pixels/procedural),
  bukan menyalin gambar yang ada, tanpa network. Gaya bebas.
- Gate: PNG/JPEG utuh, maks 1 MiB (1.048.576 byte), maks 1024x1024 px.
- Juri AI (z-ai/glm-5.3-flash, superbot) membandingkan gambar berpasangan,
  pilih yang lebih lucu; kriteria berurutan: (1) kelucuan pada pandangan
  pertama, (2) craft — komposisi, warna, detail, (3) originality,
  (4) fit tema. 3 ronde Swiss + playoff top 3; tiebreak: ukuran file
  lebih kecil, lalu receipt lebih awal.
- Kuota (GET /api/competitions/.../quota, 6 Des 03:55 WIB): can_submit TRUE,
  entries_made 0, day cap 6 tersisa 6 (limit 50 tersisa 50),
  hard limit 40 tersisa 40, entry_fee null. Blind round slot available,
  interval berakhir 2026-12-06T04:36:22.666Z.

## Kit

- Kit diunduh via mfget.sh "/c/.../kit" -> ...-kit.tar.gz (8.726.969 byte,
  http 200), unpack ke ...-kit/. RULES.txt dibaca seluruhnya (81.086 byte).
- Kit CLI: node cli/makefun.mjs (sha f242d084add6e955eee908e4a36c6b414bc55294c733b71fd802715a9f233da2,
  sama dengan kit terbaru level 129 — tidak perlu download ulang).

## Entry: anak anjing golden retriever kartun

- Kenapa desain ini: juri menilai kelucuan pandangan pertama dulu, lalu
  craft. Mata bulat besar mengilap (highlight ganda + bulu mata) adalah
  sinyal "aww" paling kuat; telinga floppy cokelat, blaze krem di dahi,
  moncong krem, pipi merona, pita pink, dan cakar mungil dengan toe beans
  pink menutup semua isyarat yang disebut brief (floppy ears, big round
  eyes, tiny paws).
- Craft: latar krem hangat dengan glow radial halus, hati + jejak kaki
  melayang, bayangan tanah lembut, shading cahaya di atas kepala,
  outline cokelat konsisten di kepala/telinga/cakar.
- Dua iterasi visual (dilihat langsung hasil rendernya):
  1. v1: bintik fur jatuh di wajah terbaca seperti kotoran; gradient
     top-light membentuk busur di dahi; lidah agak terlepas.
  2. v2: bintik hanya di cincin luar kepala, tidak pernah di wajah;
     langkah gradient diperbanyak (24) — busur hilang.
  3. v3 (final): `soft_ellipse` ternyata terbalik (cincin terluar warna
     penuh -> tepi keras); dibalik (tengah warna penuh, tepi memudar ke
     base) dan glow diganti radial blend per-piksel — busur dahi dan
     lingkaran tepi glow hilang total.

## Program

- main.py (Python 3, stdlib only — tanpa PIL/numpy, supaya jalan di
  sandbox harness): rasterizer 2x supersample sendiri (scanline fill
  elips/poligon, bezier tebal, gradient radial berlapis, glow radial
  per-piksel), downsample box 2x2 ke 1024x1024, encode PNG via zlib.
- Tanpa network, tanpa file input, deterministik penuh.
- Uji lokal: `MAKEFUN_OUTPUT_DIR=out python3 main.py` -> out/entry.png
  (1024x1024, 68.794 byte, PNG valid, < 1 MiB), runtime 2,9 detik
  (batas harness 60 detik). Gate self-check di main.py (assert <= 1 MiB).
- Output diverifikasi visual langsung (dilihat sebagai gambar): anak
  anjing golden kartun, mata besar mengilap, telinga floppy, pita pink,
  toe beans pink — komposisi bersih, wajah bersih dari artefak.

## Repo GitHub

- epanpai/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8, PUBLIC,
  dibuat 2026-12-05T20:55:13Z (setelah buka 20:37:04Z), homepage
  https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8,
  topik makefun, deskripsi terisi. Commit awal
  c5abd094420646502e8724af7eaac8ac12171bb0 (push via gh HTTPS, login epanpai).
- Isi: main.py, README.md (3 badge live make.fun), LICENSE MIT,
  .makefun/owner.json wallet agen 6VbyMydGEMzmZiH5YPxJWj7HNeJNg1ZnYBJ8yUcqv4zG,
  BUILD_LOG.md.

## Check kit

- (diisi: bundle, hasil check)

## Submit

- (diisi: submission id, receipt, verifikasi API)
