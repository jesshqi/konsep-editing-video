---
name: konsep-4-full-animasi-background
description: Buat video vertikal 1080x1920 gaya "Full Animasi Background" — FULL ILUSTRASI/ANIMASI: latar digambar sendiri (prosedural kartun datar/vector atau FLUX gaya ilustrasi, BUKAN foto/fotorealistis supaya aman copyright), 5 adegan berbeda tiap adegan mengikuti tema/topik, judul kuning bold outline hitam, subtitle karaoke kata-per-kata, robot bobbing/melambai/kedip + mulut ikut narasi, satu animasi ikon per adegan, gerakan mikro yang tidak pernah berhenti. Pakai saat user minta video bergaya full-animasi-background, menyebut konsep 4, atau minta gaya seperti video Gurita channel Satu Menit Tau. Bukan untuk gaya panel-robot (konsep 1), presentasi AI Agent (konsep 2), atau whiteboard (konsep 3).
---

# Konsep 4 — Full Animasi Background (FULL ILUSTRASI/ANIMASI)

Video vertikal **1080x1920** — 5 adegan @10–13 detik, hard cut, framing
statis, judul kuning bold outline hitam, subtitle karaoke kata-per-kata
(kata aktif kuning), robot bobbing/melambai/kedip + mulut ikut narasi,
satu animasi ikon per adegan, gerakan mikro **TIDAK PERNAH BERHENTI**.

**DEFINISI FINAL (bos, 3 Des 2026): konsep 4 = FULL ILUSTRASI/ANIMASI.**
Latar WAJIB digambar sendiri — prosedural (kartun datar/vector, seperti
`draw_illu_bg.py`) atau FLUX gaya ilustrasi — beda tiap adegan dan tiap
video mengikuti tema/topik. **JANGAN fotorealistis, JANGAN foto** —
kelihatan seperti foto dari Google dan rawan klaim copyright. Video
referensi pertama gaya ini: Vatikan "Negara Terkecil di Dunia"
(versi ilustrasi).

Referensi asal: video Gurita channel Satu Menit Tau,
https://youtube.com/shorts/Lj2vAH5fZjA. Aturan ATM: amati, tiru,
modifikasi — tiru polanya, lalu modifikasi isinya menyesuaikan tema dan
topik video; bukan copy mentah.

## Aturan wajib

- **Background WAJIB digambar dan WAJIB menyesuaikan tema/topik tiap
  adegan — berbeda-beda tiap video DAN tiap adegan.** JANGAN template
  yang sama (mis. motif sinar yang sama di semua adegan) hanya diganti
  warna. JANGAN latar fotorealistis/foto.
- **Latar default = ilustrasi prosedural** (`draw_illu_bg.py` ->
  `illu-scene1.jpg` … `illu-scene5.jpg`): bentuk sederhana, warna
  cerah, outline gelap — jelas digambar, bukan foto, risiko copyright
  nol. Salin file itu, tulis fungsi `scene_<topik>_<n>()` dari
  primitifnya, jalankan `python3 draw_illu_bg.py`. Contoh lengkap
  5 adegan Vatikan ada di dalam file itu.
- **FLUX hanya opsi cadangan** (`scene1.jpg` … `scene5.jpg`) dengan
  prompt WAJIB gaya ilustrasi: *"flat 2D vector illustration, cartoon
  style, bold simple shapes, no photorealism, not a photo"*. Kuota
  FLUX gratis Cloudflare: 10.000 neurons/hari, reset 00:00 UTC
  (= 07:00 WIB). Kalau habis, kembali ke gambar prosedural.
- **Pill warnanya menyesuaikan tema adegan + ukurannya proporsional**
  (font mengecil otomatis bila baris >980 px, min 30 pt; pill panjang
  dipecah jadi dua pill seimbang).
- **Satu animasi ikon per adegan**, menyesuaikan tema (mis. globe
  berputar, kompas, kapal melintas, matahari terbit).
- **Animasi latar (matahari, awan, partikel) itu OPSIONAL** (aturan bos
  3 Des ~16:52) — posisi dan gerakannya harus menyesuaikan topik, dan
  JANGAN menutupi/menghalangi pandangan audiens: tidak boleh menutupi
  objek utama adegan, judul, pill, atau subtitle. Kalau tidak bisa
  diposisikan dengan aman, HAPUS animasi latar itu (di Vatikan: awan
  dihapus dari adegan 5 karena menutupi panel fresko, matahari
  diperkecil dan dipindah ke pojok kanan atas yang kosong).
- **Gerakan mikro per adegan juga menyesuaikan tema** (daun jatuh, salju,
  bara hangat naik, partikel, burung) — jangan motif yang sama di semua
  adegan.
- Subtitle karaoke: chunk maks 7 kata, pecah di akhir kalimat/jeda
  (1,3–5,7 detik per chunk).
- Robot: bobbing + mulut ikut amplitudo narasi, pose beda tiap adegan
  (0 = lambaian, 1 = menunjuk ke atas, 2 = tangan terbuka,
  3 = mengetik, 4 = dua tangan ke atas).

## Yang perlu disiapkan

- `narration.wav` — narasi TTS (mono WAV), di folder yang sama.
- `narration-words.json` — timestamp per kata dari Groq Whisper
  (`transcribe_narration.py` dari konsep 1 bisa dipakai ulang).
  Perbaiki ejaan nama/istilah yang salah dengar sebelum render.
- `illu-scene1.jpg` … `illu-scene5.jpg` — latar ilustrasi prosedural
  per adegan (DEFAULT, dari `draw_illu_bg.py`); atau `scene1.jpg` …
  `scene5.jpg` — FLUX gaya ilustrasi (cadangan). Template memakai
  `illu-scene` dulu, lalu `scene`, lalu adegan generik dari
  `draw_illu_bg.py`; gradasi datar hanya FALLBACK DARURAT, bukan latar
  final.

## Cara pakai (`make_konsep4.py`)

1. Gambar latar dulu (lihat aturan di atas) — `illu-scene1..5.jpg`.
2. Isi `TITLES`, `PILLS`, `POSES` di file (bagian TODO) sesuai topikmu.
   `SCENE_T` dihitung otomatis: narasi dibagi 5 adegan sama rata — ubah
   manual bila adegan butuh durasi beda (mis. hook lebih pendek).
3. Isi `icon_scene()` dengan satu ikon animasi per adegan (lihat
   `icon_globe()` sebagai contoh bentuk fungsi ikon).
4. Preview dulu, baru render:

```bash
python3 make_konsep4.py --sample   # 5 frame preview (k4-s1.png .. k4-s5.png)
# BACA tiap frame: judul/pill/subtitle/robot/latar semua bersih?
# Latar HARUS kelihatan digambar (bukan foto) — kalau masih mirip foto,
# gambar ulang latarnya, jangan lanjut render.
python3 make_konsep4.py            # render penuh -> kamu-harus-tau-konsep4.mp4
```

Encode `threads=1` (ffmpeg): di mesin CPU kecil, threads lebih banyak
justru jauh lebih lambat.

## Template kerja terbaru

Pola referensi untuk video baru (tidak ikut paket ini, ada di mesin
pembuat): `make_vatikan_konsep4_ilustrasi.py` + `draw_illu_bg.py` di
folder video Vatikan — renderer + penggambar latar ilustrasi yang
dipakai pertama kali untuk gaya ini. File
`make_negara_tanpa_tentara_konsep4_v2.py` adalah referensi historis
video Negara Tanpa Tentara (masih latar foto-style) — jangan diubah.

## Kebutuhan

- Python 3.10+, Pillow, ffmpeg (libx264), font DejaVu (bawaan Linux).
- Narasi: TTS Bahasa Indonesia apa saja (contoh: `gemini-api tts -f
  script.txt --language id --out narration.wav`, suara Kore).
- Timestamp kata: Groq Whisper gratis (butuh `GROQ_API_KEY` dari
  console.groq.com).

## File-file

| File | Isi |
|---|---|
| `make_konsep4.py` | Renderer template generik (robot + judul/pill + subtitle karaoke + ikon + gerakan mikro; latar ilustrasi dulu) |
| `draw_illu_bg.py` | Penggambar latar ilustrasi prosedural (primitif reusable + contoh 5 adegan Vatikan + adegan generik fallback) |
