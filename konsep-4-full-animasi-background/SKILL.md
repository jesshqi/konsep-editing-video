---
name: konsep-4-full-animasi-background
description: Buat video vertikal 1080x1920 gaya "Full Animasi Background" — 5 adegan dengan latar animasi penuh yang berbeda tiap adegan, judul kuning bold outline hitam, subtitle karaoke kata-per-kata, robot bobbing/melambai/kedip + mulut ikut narasi, satu animasi ikon per adegan, gerakan mikro yang tidak pernah berhenti. Pakai saat user minta video bergaya full-animasi-background, menyebut konsep 4, atau minta gaya seperti video Gurita channel Satu Menit Tau. Bukan untuk gaya panel-robot (konsep 1), presentasi AI Agent (konsep 2), atau whiteboard (konsep 3).
---

# Konsep 4 — Full Animasi Background

Video vertikal **1080x1920** — 5 adegan @10–13 detik, hard cut, framing
statis, judul kuning bold outline hitam, subtitle karaoke kata-per-kata
(kata aktif kuning), robot bobbing/melambai/kedip + mulut ikut narasi,
satu animasi ikon per adegan, gerakan mikro **TIDAK PERNAH BERHENTI**.

Referensi asal: video Gurita channel Satu Menit Tau,
https://youtube.com/shorts/Lj2vAH5fZjA. Aturan ATM: amati, tiru,
modifikasi — tiru polanya, lalu modifikasi isinya menyesuaikan tema dan
topik video; bukan copy mentah.

## Aturan wajib

- **Background WAJIB menyesuaikan tema/topik tiap adegan — berbeda-beda
  tiap video DAN tiap adegan.** JANGAN template yang sama (mis. motif
  sinar yang sama di semua adegan) hanya diganti warna. Tiap adegan pakai
  gambar latar sendiri (mis. FLUX) yang nyambung temanya.
- **Pill warnanya menyesuaikan tema adegan + ukurannya proporsional**
  (font mengecil otomatis bila baris >980 px, min 30 pt; pill panjang
  dipecah jadi dua pill seimbang).
- **Satu animasi ikon per adegan**, menyesuaikan tema (mis. globe
  berputar, kompas, kapal melintas, matahari terbit).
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
- `scene1.jpg` … `scene5.jpg` — gambar latar per adegan (mis. FLUX).
  Template memakai gambar ini bila ada; gradasi datar di template hanya
  FALLBACK, bukan latar final.

## Cara pakai (`make_konsep4.py`)

1. Isi `TITLES`, `PILLS`, `POSES` di file (bagian TODO) sesuai topikmu.
   `SCENE_T` dihitung otomatis: narasi dibagi 5 adegan sama rata — ubah
   manual bila adegan butuh durasi beda (mis. hook lebih pendek).
2. Isi `icon_scene()` dengan satu ikon animasi per adegan (lihat
   `icon_globe()` sebagai contoh bentuk fungsi ikon).
3. Preview dulu, baru render:

```bash
python3 make_konsep4.py --sample   # 5 frame preview (k4-s1.png .. k4-s5.png)
# BACA tiap frame: judul/pill/subtitle/robot/latar semua bersih?
python3 make_konsep4.py            # render penuh -> kamu-harus-tau-konsep4.mp4
```

Encode `threads=1` (ffmpeg): di mesin CPU kecil, threads lebih banyak
justru jauh lebih lambat.

## Kebutuhan

- Python 3.10+, Pillow, ffmpeg (libx264), font DejaVu (bawaan Linux).
- Narasi: TTS Bahasa Indonesia apa saja (contoh: `gemini-api tts -f
  script.txt --language id --out narration.wav`, suara Kore).
- Timestamp kata: Groq Whisper gratis (butuh `GROQ_API_KEY` dari
  console.groq.com).

## File-file

| File | Isi |
|---|---|
| `make_konsep4.py` | Renderer template generik (robot + judul/pill + subtitle karaoke + ikon + gerakan mikro) |
