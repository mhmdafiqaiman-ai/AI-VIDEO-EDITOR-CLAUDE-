# Program MEKAR Komuniti, SKS City Mall Bandar Penawar — Papan Cerita (Storyboard)

Format: 1080 × 1920 (9:16), 30 FPS, 106 saat, MP4 / H.264.
Audio: audio asal kamera **dimutekan sepenuhnya**. Hanya kesan bunyi (SFX) yang disintesis
dan diselaraskan dengan setiap animasi/transisi. Tiada muzik latar dan tiada suara AI.

## 1. Analisis bahan sumber (`SKS MALL.mov`, 106 s)

| Masa sumber | Kandungan | Guna |
|---|---|---|
| 00:00–00:07 | Rakaman pemanduan di jambatan | **Pembukaan** (rakaman paling sinematik) |
| 00:07–00:14 | Plaza tol Penawar | Tidak digunakan (berulang) |
| 00:14–00:25 | Tanda "Bandar Penawar" | Pengenalan program |
| 00:25–00:31 | SKS City Mall | Pengenalan + lokasi |
| 00:31–00:36 | Kaunter luar, urusan bersama pelanggan | Sorotan |
| 00:36–00:42 | Ruang menunggu | Sorotan |
| 00:42–00:52 | Pengambilan gambar kad pengenalan | Sorotan |
| 00:52–00:58 | Kaunter & pencetak bersama pelanggan | Sorotan |
| 00:58–01:07 | Bunting MEKAR, orang ramai beratur | Sorotan (dipanjangkan, 6 s) |
| 01:07–01:13 | Pengambilan gambar (dalam trak) | Tidak digunakan (berulang) |
| 01:13–01:46 | 11 foto (landskap, 3 s setiap satu) | Diekstrak sebagai foto pegun p00–p10 |

Foto: p00–p05 = 1080×608, p06–p10 = 1080×812. Resolusi terhad, jadi foto dipaparkan
dalam susunan editorial (bingkai, grid) dan bukan diregangkan penuh skrin 9:16.

## 2. Garis masa

| Masa | Babak | Visual | Teks / grafik | SFX |
|---|---|---|---|---|
| 00:00–00:07 | Pembukaan | Jambatan, push-in perlahan | PERKHIDMATAN / LEBIH DEKAT / DENGAN RAKYAT (masking reveal) | reveal, swish |
| 00:07–00:17 | Pengenalan | Tanda Bandar Penawar → SKS City Mall (wipe berarah) | PROGRAM MEKAR / KOMUNITI, SKS CITY MALL BANDAR PENAWAR, garis animasi, lower-third: 7 Disember 2026 \| Isnin | whoosh, click |
| 00:17.0–00:19.8 | Sorotan | Video kaunter luar | Perkhidmatan kepada masyarakat | whoosh, click |
| 00:19.8–00:22.4 | Sorotan | Video ruang menunggu | Suasana pelaksanaan program | click |
| 00:22.4–00:25.7 | Sorotan | Komposisi 2 foto (p01, p03) + parallax | Interaksi petugas bersama pelanggan | whoosh, swish |
| 00:25.7–00:31.9 | Sorotan | Video pengambilan gambar → grid 3 foto (p09, p08, p10) | Urusan permohonan kad pengenalan | whoosh, swish |
| 00:31.9–00:34.9 | Sorotan | Foto p07 lebar penuh, pan perlahan | Khidmat nasihat | whoosh, click |
| 00:34.9–00:37.0 | Sorotan | Video kaunter & pencetak | — | whoosh |
| 00:37.0–00:43.0 | Sorotan | Bunting MEKAR → **orang ramai beratur** (6 s) | — | — |
| 00:43–01:08 | Statistik | Jalur foto (p05 → p04 → p06) + panel biru tua | STATISTIK PERMOHONAN, 3 kumpulan, pembilang nombor + ikon garis | tick, click, whoosh |
| 01:08–01:22 | Impak | Latar biru tua + grid editorial | 51 Jumlah Permohonan · 70 Khidmat Nasihat → **121 JUMLAH KESELURUHAN** | tick, soft impact |
| 01:22–01:30 | Pasukan | Foto p03 + senarai | PASUKAN PELAKSANA, 4 / 1 / 1, **6 Petugas** → RAKYAT DI HATI JPN | reveal, click |
| 01:30–01:37 | Identiti | Latar putih | Jata Negara → KEMENTERIAN DALAM NEGERI → JABATAN PENDAFTARAN NEGARA → NEGERI JOHOR → UNIT MEKAR DAN KORPORAT | logo chime |
| 01:37–01:46 | Hubungi | Latar biru tua, Jata kecil kekal | HUBUNGI KAMI, Telefon, Facebook \| Instagram \| TikTok @jpnjohor.official, Emel pppjb@jpn.gov.my → fade-out | whoosh, click |

Statistik (tepat seperti brief, dikemas kini): Gantian Biasa Kad Pengenalan (Rosak/Tukar Alamat) 26 · Gantian Hilang Kali Pertama 2 ·
Kad Pengenalan 12 Tahun 18 · Cabutan Sijil Kelahiran 2 · Daftar Lahir 2 · Gantian MyKid 1
(jumlah 51). Khidmat Nasihat 70. Jumlah keseluruhan 121.

## 3. Gaya

- Warna: biru tua `#0B1F42`, putih, emas `#CBA34C`, aksen merah minimum `#C4202E`.
- Tipografi: Montserrat (tajuk & nombor), Inter (maklumat sokongan). Dua keluarga sahaja.
- Gred warna: kontras/saturasi ringan, sorotan foto dimampatkan (foto asal agak terdedah),
  ketajaman ringan. Tiada LUT sinematik, tiada HDR.
- Zon selamat: teks utama dalam y 250–1500 px dan x 90–930 px (elak UI Reels/TikTok).

## 4. Binaan

Semakan v2: nama lokasi dibetulkan kepada **SKS City Mall Bandar Penawar**, "Minggu 1"
dibuang, dan babak orang ramai beratur dipanjangkan (00:37–00:43).

```
python3 build.py --src "SKS MALL.mov" --work WORKDIR --scale 0.5 --out preview_540p.mp4
python3 build.py --src "SKS MALL.mov" --work WORKDIR --scale 1.0 --final --out final_1080x1920.mp4
```

`build.py` melukis semua grafik gerak bingkai demi bingkai (Pillow) dan menyahkod rakaman
dengan FFmpeg; `sfx.py` mensintesis kesan bunyi. Fail sumber asal tidak diubah.

## 5. Thumbnail / cover

```
python3 build.py --src "SKS MALL.mov" --work WORKDIR --scale 1.0 --thumbnail cover.png
```

Menghasilkan `cover.png` / `cover.jpg` (1080×1920) dan `cover_4x5.jpg` (1080×1350, potongan
tengah untuk grid profil). Latar: bingkai 01:03.6 (orang ramai beratur, bunting MEKAR di kanan; semua dalam posisi rehat).
