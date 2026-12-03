---
name: konsep-2-presentasi-ai-agent
description: Buat video vertikal 1080x1920 gaya "Presentasi AI Agent" — robot anime prosedural yang bergerak (kedip, mulut ikut narasi, tangan per scene, badan napas) plus panel grafik presentasi per scene (perbandingan, diagram loop, chart, bar chart). Pakai saat user minta video penjelasan bergaya presentasi, video AI agent, atau menyebut konsep 2. Bukan untuk gaya panel-robot (konsep 1), whiteboard (konsep 3), atau full-animasi-background (konsep 4).
---

# Konsep 2 — Presentasi AI Agent

Video penjelasan vertikal **1080x1920, 62 detik** — robot anime prosedural
yang bergerak (kedip, mulut ikut narasi, tangan per scene, badan napas,
antena goyang) + panel grafik presentasi per scene. Dibuat dengan Python +
Pillow + ffmpeg (bukan AI video generator).

Contoh jadi: video penjelasan AI agent (`ai-agent-tiktok-v2.mp4`).

## Struktur (6 scene)

- **Scene 1 & 6:** robot besar + panel judul penuh (pembuka & penutup).
- **Scene 2–5:** panel grafik + robot kecil presenter di bawah.
  - S2: perbandingan dua kolom (mis. Chatbot vs AI Agent).
  - S3: diagram loop 4 langkah (mis. Lihat → Pikir → Tindak → Belajar).
  - S4: chart garis naik + notifikasi.
  - S5: bar chart perbandingan (mis. hemat waktu: kerja manual vs chatbot
    vs AI agent) + jam 24 jam.
- **Poin kunci ditulis di teks panel** — video ini TIDAK punya subtitle
  karaoke yang dibakar ke video (beda dengan konsep 1 & 4).

## Yang perlu disiapkan

- `narration.wav` — narasi TTS (mono WAV), di folder yang sama.
- `scene1.jpg` … `scene6.jpg` — gambar latar per scene (mis. FLUX),
  dipakai sebagai background yang di-blur + digelapkan.
- Edit `SCENES` di `make_ai_tiktok2.py` untuk mengganti judul, subjudul,
  catatan, dan warna aksen tiap scene; edit fungsi `g_s2` … `g_s5`
  untuk mengganti isi grafiknya.

## Varian

- `make_ai_tiktok2.py` — versi lengkap (robot + panel grafik), output
  `ai-agent-tiktok-v2.mp4`.
- `make_ai_tiktok.py` — varian sederhana tanpa grafik (robot + caption
  saja), output `ai-agent-tiktok.mp4`.

## Cara pakai

```bash
python3 make_ai_tiktok2.py --sample   # 6 frame preview (sample2-f*.png)
# BACA tiap frame: robot/panel/grafik semua bersih?
python3 make_ai_tiktok2.py            # render penuh -> ai-agent-tiktok-v2.mp4
```

Encode `threads=1` (ffmpeg): di mesin CPU kecil, threads lebih banyak
justru jauh lebih lambat.

## Kebutuhan

- Python 3.10+, Pillow, ffmpeg (libx264), font DejaVu (bawaan Linux).
- Narasi: TTS Bahasa Indonesia apa saja (contoh: `gemini-api tts -f
  script.txt --language id --out narration.wav`, suara Kore).

## File-file

| File | Isi |
|---|---|
| `make_ai_tiktok2.py` | Renderer utama (robot + panel grafik per scene) |
| `make_ai_tiktok.py` | Varian sederhana tanpa grafik (robot + caption) |
| `script.txt` | Naskah contoh (penjelasan AI agent) |
