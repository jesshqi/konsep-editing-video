# Panel Robot Presenter

Template video TikTok/Short vertikal **1080x1920** — panel judul + chip
stat, gambar latar scene, robot biru presenter, dan subtitle narasi
kata-per-kata yang **sinkron dengan audio**, PLUS **animasi gerak** di
setiap scene — supaya audiens selalu melihat sesuatu yang bergerak dan
nyaman menonton.

Definisi konsep 1: panel judul + chip stat + gambar latar scene + robot
biru presenter + subtitle sinkron + ANIMASI GERAK (angka count-up, batang
grafik tumbuh, gerakan mikro terus-menerus, framing statis per scene,
transisi hard cut). **Latar saja tanpa animasi gerak TIDAK cukup.**
Referensi: video Danau Baikal, https://youtube.com/shorts/SSfd-NbU9IE
(1.287 views — paling banyak ditonton di channel Satu Menit Tau).

Contoh bawaan: **"Kampung Naga"** — 66 detik, 6 scene, robot biru +
subtitle kuning kata aktif. Dibuat dengan Python + Pillow + ffmpeg
(bukan AI video generator — semua animasi digambar prosedural lewat kode,
jadi hasilnya konsisten dan bisa diulang).

## Yang ada di tiap scene

- **Panel atas:** judul besar kuning + chip stat + badge konten
  (contoh: `KAMU HARUS TAU / 1 MENIT`, chip `1,5 HEKTARE` +
  `JAWA BARAT`). Teks chip selalu kuning; warna dasar chip bervariasi
  per video sesuai tema — hitam (default), navy, hijau tua, atau coklat
  tua (lihat `CHIP_FILL` di `make_panel_video.py`). Pill counter angka
  memakai warna dasar yang SAMA dengan chip (`CHIP_FILL`) dan teks angka
  kuning.
- **Tempat sebagai objek animasi:** sungai mengalir, tangga tersusun
  satu-satu, rumah muncul satu-satu + counter 0→111, api lampu berkedip,
  matahari terbenam + jendela menyala.
- **Animasi gerak (WAJIB, bukan hiasan):** angka kunci menghitung naik
  (count-up 0→1.642 m, 0→9,2 jt km²), batang grafik tumbuh (perbandingan
  dua nilai, pengukur vertikal), gerakan mikro terus-menerus (partikel
  pasir/salju melayang, gelembung naik, cincin denyut, halo berdenyut,
  burung terbang, robot mengambang naik-turun), framing **statis** per
  scene (tanpa zoom-pan), transisi antar scene hard cut. Helper pakai-ulang
  ada di `animation.py` — lihat tabel di `SKILL.md`.
- **Robot biru presenter:** kedip, mulut ikut amplitudo suara narasi,
  kepala miring, antena goyang, pose beda tiap scene.
- **Subtitle kata-per-kata** di bawah robot, kata yang sedang diucapkan
  jadi kuning — timing-nya dari transkrip Whisper (timestamp per kata),
  bukan tebakan, jadi tidak ada delay.

## Layout aman

- Robot kecil (lebar 700 px) di tengah, posisi y=880.
- Subtitle di y=1560 dari 1920 — baris bawah berakhir ~1670, jauh di atas
  area caption/deskripsi TikTok, jadi tidak ketutup tulisan saat di-upload.
- Objek kunci JANGAN di tengah (robot menutupi) — kiri x ≤ 350 atau kanan
  x ≥ 1100 (kanvas kerja 1400 px).

## Kebutuhan

- Python 3.10+
- Pillow (`pip install -r requirements.txt`)
- ffmpeg (dengan libx264)
- Font DejaVu (bawaan Linux) atau Liberation/Arial — skrip otomatis mencari
  font yang tersedia

## Coba contohnya dulu

`narration-v2.wav` dan `narration-v2-words.json` TIDAK disertakan — buat
dulu dari `narration.txt` contoh (langkah 2–3 di `SKILL.md`: TTS lalu
transkrip Whisper), lalu:

```bash
pip install -r requirements.txt
python3 -c "from make_panel_video import scene_frame; [scene_frame(s, 60).save(f'preview-s{s+1}.png') for s in (0, 2, 4)]"
# -> preview-s1.png, preview-s3.png, preview-s5.png (baca dulu, pastikan bersih)
python3 make_panel_video.py
# -> kampung-naga-panel-v4-tiktok.mp4 (66 detik, ~10 menit render)
```

Jalankan dari folder mana saja — skrip otomatis pindah ke foldernya sendiri.
Render sengaja pakai `-threads 1` (ffmpeg): di mesin dengan CPU terbatas,
threads lebih banyak justru jauh lebih lambat.

## Bikin video topik sendiri (5 langkah)

Lihat `SKILL.md` — ringkasnya: (1) tulis naskah 6 paragraf
(~185 kata, target 80 detik, akhiri dengan *"Follow dulu untuk cerita
menarik berikutnya."*), (2) TTS jadi `narration-v2.wav`, (3) transkrip
Whisper jadi `narration-v2-words.json`, (4) isi `PANELS` / `base_*()` /
`obj_*()` di `make_panel_video.py` (gambar latar `scene1.jpg` …
`scene6.jpg` WAJIB per scene — latar gradasi prosedural kosong ditolak),
(5) preview dulu, baru render.

## Gambar latar (wajib, satu per scene)

Setiap video konsep 1 WAJIB pakai gambar latar per scene (`scene1.jpg` …
`scene6.jpg`, FLUX-1-schnell via `generate_image.py` — gratis).
Foto/ilustrasi dipakai sebagai background penuh (cover 1400x2489) dengan
gradasi gelap atas & bawah supaya panel dan subtitle tetap terbaca.

```bash
export CLOUDFLARE_ACCOUNT_ID=...
export CLOUDFLARE_API_TOKEN=...   # dash.cloudflare.com/profile/api-tokens
python3 generate_image.py "aerial view of a hidden valley village, Indonesia" lembah.jpg
```

## File-file

| File | Isi |
|---|---|
| `make_panel_video.py` | Renderer utama (panel + objek + robot + subtitle) |
| `animation.py` | Helper animasi gerak pakai-ulang ala Baikal (count-up, batang tumbuh, partikel, denyut, halo, burung, framing statis) |
| `robot_engine.py` | Mesin robot biru (kedip, mulut ikut suara, pose, bobbing) + adegan contoh |
| `panel_helpers.py` | Helper gambar (gradasi, teks, pill, pop-scale) |
| `transcribe_narration.py` | Transkrip narasi via Groq Whisper (timestamp per kata) |
| `generate_image.py` | Gambar latar via Cloudflare FLUX-1-schnell |
| `narration.txt` | Naskah contoh (Kampung Naga) |
| `scene1.jpg` … `scene6.jpg` | Gambar latar contoh |
| `examples/make_kampungnaga_tiktok_panel.py` | Renderer contoh asli Kampung Naga (referensi) |

## Pelajaran yang sudah dibayar mahal

- **Jangan gambar fill semi-transparan di layer RGBA yang ditempel** — jadi
  bolong tembus background. Semua isi di dalam layer robot harus opaque
  (alpha 255). Ini yang dulu bikin tubuh robot "bolong".
- **Jangan pakai satu nama variabel untuk dua hal** (misalnya `OUT` untuk
  warna dan untuk nama file output).
- **ffmpeg `threads=1`** di mesin CPU kecil — threads 2 justru ~0,6 fps,
  threads 1 mencapai ~8 fps pada composite kompleks.
- **Durasi TTS tidak deterministik** — naskah yang sama bisa menghasilkan
  61–77 detik di run yang berbeda. Hitung `SCENE_FRAMES` dari durasi WAV
  yang sebenarnya, jangan hardcode.

## Lisensi

MIT — bebas dipakai, diubah, dan dibagikan, dengan atribusi.
