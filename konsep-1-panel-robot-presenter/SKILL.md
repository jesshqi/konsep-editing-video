---
name: konsep-1-panel-robot-presenter
description: Buat video vertikal 1080x1920 gaya "Panel Robot Presenter" — panel judul + chip stat, gambar latar per scene, robot biru presenter, dan subtitle narasi kata-per-kata yang sinkron dengan audio, plus animasi gerak di setiap scene. Pakai saat user minta video Short/TikTok bergaya panel-robot, video penjelasan dengan robot presenter, atau saat tidak disebut gaya lain (ini gaya default channel Satu Menit Tau). Bukan untuk gaya presentasi AI Agent (konsep 2), whiteboard (konsep 3), atau full-animasi-background (konsep 4).
---

# Konsep 1 — Panel Robot Presenter

Template video vertikal **1080x1920** — panel judul + chip stat, gambar
latar scene, robot biru presenter, dan subtitle narasi kata-per-kata yang
**sinkron dengan audio**, PLUS **animasi gerak** di setiap scene — supaya
audiens selalu melihat sesuatu yang bergerak dan nyaman menonton.

Contoh jadi: video Danau Baikal, https://youtube.com/shorts/SSfd-NbU9IE
(paling banyak ditonton di channel Satu Menit Tau). Contoh bawaan di repo
ini: **"Kampung Naga"** — 66 detik, 6 scene. Dibuat dengan Python + Pillow
+ ffmpeg (bukan AI video generator — semua animasi digambar prosedural
lewat kode, jadi hasilnya konsisten dan bisa diulang).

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
  scene (tanpa zoom-pan), transisi antar scene hard cut. **Latar saja
  tanpa animasi gerak TIDAK cukup.**
- **Robot biru presenter:** kedip, mulut ikut amplitudo suara narasi,
  kepala miring, antena goyang, pose beda tiap scene.
- **Subtitle kata-per-kata** di bawah robot, kata yang sedang diucapkan
  jadi kuning — timing-nya dari transkrip Whisper (timestamp per kata),
  bukan tebakan, jadi tidak ada delay.

## Animasi gerak (helper pakai-ulang di `animation.py`)

| Helper | Fungsi |
|---|---|
| `count_up_pill(d, fsc, target, ...)` | Pill angka menghitung naik 0→target (ease-out) |
| `count_up_value(fsc, target, ...)` | Nilai count-up saat ini (tanpa gambar) |
| `growing_bars(d, fsc, rows, ...)` | Batang perbandingan tumbuh kiri→kanan |
| `vertical_gauge(d, fsc, ...)` | Pengukur vertikal terisi atas→bawah |
| `drift_particles(d, fsc, ...)` | Partikel melayang (pasir/salju/debu) |
| `rising_bubbles(d, fsc, ...)` | Gelembung naik dari bawah |
| `pulse_rings(d, fsc, cx, cy, ...)` | Cincin denyut mengembang + memudar |
| `glow(d, t, cx, cy, ...)` | Halo cahaya berdenyut halus |
| `flying_birds(d, fsc, ...)` | Burung terbang melintasi langit |
| `apply_framing(canvas, fsc, n, ...)` | Framing: `mode="static"` (default) atau `mode="zoom"` (gaya lama) |

Aturan pemakaian: **setiap scene WAJIB punya minimal satu animasi gerak**
(count-up / batang / partikel / denyut / burung) + robot yang mengambang.
Framing statis. **Animasi HARUS menyesuaikan isi tema topik** — mis.
gurun = partikel pasir + halo matahari, hutan = hujan + daun melayang +
burung, laut = gelembung + ikan, kulkas = salju + kabut dingin; jangan
pakai animasi yang sama mentah-mentah di semua topik. Angka ditulis gaya
Indonesia (`fmt_id`: ribuan pakai titik, desimal pakai koma — `1.642`,
`9,2`).

## Layout aman

- Robot kecil (lebar 700 px) di tengah, posisi y=880.
- Subtitle di y=1560 dari 1920 — baris bawah berakhir ~1670, jauh di atas
  area caption/deskripsi TikTok, jadi tidak ketutup tulisan saat di-upload.
- Objek kunci JANGAN di tengah (robot menutupi) — kiri x ≤ 350 atau kanan
  x ≥ 1100 (kanvas kerja 1400 px).

## Kebutuhan

- Python 3.10+, Pillow (`pip install -r requirements.txt`), ffmpeg
  (dengan libx264), font DejaVu (bawaan Linux) atau Liberation/Arial.
- Narasi: TTS Bahasa Indonesia apa saja (contoh: `gemini-api tts -f
  narration.txt --language id --out narration-v2.wav`, suara Kore).
- Timestamp kata: Groq Whisper gratis (`transcribe_narration.py`,
  butuh `GROQ_API_KEY` dari console.groq.com).
- Gambar latar: FLUX-1-schnell via `generate_image.py` (butuh
  `CLOUDFLARE_ACCOUNT_ID` + `CLOUDFLARE_API_TOKEN`), atau gambar apa saja.

## Alur kerja (5 langkah)

### 1. Tulis naskah narasi

6 paragraf, 1 paragraf = 1 scene (±11 detik per scene). Target durasi
**80 detik (~185 kata)** — TTS ~0,43 dtk/kata, tapi durasi TTS tidak
deterministik, jadi hitung `SCENE_FRAMES` dari durasi WAV yang sebenarnya.
Akhiri naskah dengan: *"Follow dulu untuk cerita menarik berikutnya."*
Simpan sebagai `narration.txt` (contoh Kampung Naga disertakan).

### 2. Buat suara narasi (TTS)

Simpan sebagai `narration-v2.wav` (mono WAV, 24 kHz).

### 3. Buat timestamp per kata (supaya subtitle sinkron)

```bash
export GROQ_API_KEY=...   # gratis di console.groq.com
python3 transcribe_narration.py
# -> narration-v2-words.json (timestamp start/end tiap kata)
```

Perbaiki ejaan nama/istilah yang salah dengar Whisper di file ini
(termasuk token bertanda baca) sebelum render; regenerasi preview setelah
perubahan file kata apa pun.

### 4. Isi konten tiap scene

Di `make_panel_video.py`, ganti tiga hal ini:

- **`PANELS`** — judul, chip stat, dan badge tiap scene.
- **`base_*()`** — latar tiap scene. **WAJIB pakai gambar latar per scene
  (`scene1.jpg` … `scene6.jpg`)** — latar gradasi prosedural kosong
  ditolak. Foto/ilustrasi dipakai sebagai background penuh (cover
  1400x2489) dengan gradasi gelap atas & bawah supaya panel dan subtitle
  tetap terbaca.
- **`obj_*()`** — animasi objek tiap scene. Objek digambar di ruang
  background 1400x2489 dulu, baru di-crop/zoom. **Pakai helper
  `animation.py`** (count-up, batang tumbuh, partikel, denyut, burung) —
  jangan tulis ulang dari nol. Setiap scene WAJIB punya minimal satu
  animasi gerak.

Pose robot tiap scene diatur di `POSES` (0 = lambaian, 1 = menunjuk ke
atas, 2 = tangan terbuka, 3 = mengetik, 4 = dua tangan ke atas,
5 = menunjuk samping). Warna robot bisa diubah lewat
`robot_engine.BLUE` / `CYAN`.

### 5. Preview dulu, baru render

Preview 3 frame (scene 1/3/5) sebelum render penuh — baca tiap frame:
judul/pill/subtitle/robot/latar semua bersih?

```bash
python3 -c "from make_panel_video import scene_frame; [scene_frame(s, 60).save(f'preview-s{s+1}.png') for s in (0, 2, 4)]"
# -> preview-s1.png, preview-s3.png, preview-s5.png
python3 make_panel_video.py            # render penuh -> OUT (lihat variabel OUT)
```

Render sengaja pakai `-threads 1` (ffmpeg): di mesin CPU terbatas,
threads lebih banyak justru jauh lebih lambat. Ubah nama file hasil di
variabel `OUT` di atas file.

## File-file

| File | Isi |
|---|---|
| `make_panel_video.py` | Renderer utama (panel + objek + robot + subtitle) |
| `animation.py` | Helper animasi gerak pakai-ulang (count-up, batang tumbuh, partikel, denyut, halo, burung, framing statis) |
| `robot_engine.py` | Mesin robot biru (kedip, mulut ikut suara, pose, bobbing) |
| `panel_helpers.py` | Helper gambar (gradasi, teks, pill, pop-scale) |
| `transcribe_narration.py` | Transkrip narasi via Groq Whisper (timestamp per kata) |
| `generate_image.py` | Gambar latar via Cloudflare FLUX-1-schnell |
| `narration.txt` | Naskah contoh (Kampung Naga, 148 kata) |
| `scene1.jpg` … `scene6.jpg` | Gambar latar contoh |
| `examples/make_kampungnaga_tiktok_panel.py` | Renderer contoh asli Kampung Naga (referensi) |
| `requirements.txt` | `Pillow>=10.0` |

`narration-v2.wav` dan `narration-v2-words.json` TIDAK disertakan — buat
sendiri di langkah 2–3 dari `narration.txt` contoh bila mau mencoba.

## Pelajaran yang sudah dibayar mahal

- **Jangan gambar fill semi-transparan di layer RGBA yang ditempel** —
  jadi bolong tembus background. Semua isi di dalam layer robot harus
  opaque (alpha 255).
- **Jangan pakai satu nama variabel untuk dua hal** (misalnya `OUT`
  untuk warna dan untuk nama file output).
- **ffmpeg `threads=1`** di mesin CPU kecil — threads 2 justru ~0,6 fps,
  threads 1 mencapai ~8 fps pada composite kompleks.
- **Durasi TTS tidak deterministik** — naskah yang sama bisa menghasilkan
  61–77 detik di run yang berbeda. Hitung `SCENE_FRAMES` dari durasi WAV
  yang sebenarnya, jangan hardcode.
