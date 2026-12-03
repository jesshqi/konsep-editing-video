# Konsep Editing Video — Satu Menit Tau

Empat gaya editing video vertikal (1080x1920) yang dipakai channel
YouTube **Satu Menit Tau** (@satumenit1tau) — "Fakta unik dunia dalam
1 menit. Kamu Harus Tau." Semua gaya dibuat dengan Python + Pillow +
ffmpeg (bukan AI video generator): semua animasi digambar prosedural
lewat kode, jadi hasilnya konsisten dan bisa diulang.

Dibuat oleh **Jesse Hyper / jesshqi** — https://www.youtube.com/@satumenit1tau

## Empat konsep

| # | Nama | Ciri khas | Kapan dipakai | Durasi khas |
|---|---|---|---|---|
| 1 | **Panel Robot Presenter** | Panel judul + chip stat + gambar latar per scene + robot biru presenter + subtitle kata-per-kata sinkron + animasi gerak menyesuaikan tema | **Default channel** — video penjelasan/fakta apa pun | 80 dtk (~185 kata) |
| 2 | **Presentasi AI Agent** | Robot anime prosedural + panel grafik presentasi per scene (perbandingan, diagram loop, chart, bar chart); tanpa subtitle karaoke | Video penjelasan bergaya presentasi | 62 dtk |
| 3 | **Whiteboard (Lemo-Opuscar)** | Film pendek sepenuhnya lewat kode dalam 99 gaya (cat air, impasto, ukiyo-e, whiteboard, blueprint, teardown, ...) | Film bergaya visual khusus / whiteboard | Bebas |
| 4 | **Full Animasi Background** | FULL ILUSTRASI/ANIMASI — latar digambar sendiri (prosedural kartun datar/vector atau FLUX gaya ilustrasi, BUKAN foto/fotorealistis, aman copyright), beda tiap adegan + judul kuning outline hitam + subtitle karaoke + robot bobbing + satu ikon animasi per adegan + gerakan mikro tak pernah berhenti | Video yang mau terasa "hidup" penuh, atau saat diminta eksplisit | 70–80 dtk (5 adegan @10–13 dtk) |

Aturan umum semua konsep:

- **Preview frame dulu, render hanya setelah preview disetujui.**
- **Akhiri setiap naskah dengan:** *"Follow dulu untuk cerita menarik berikutnya."*
- **Render `threads=1`** (ffmpeg) — di mesin CPU kecil, threads lebih
  banyak justru jauh lebih lambat.
- **Gambar latar per scene wajib** (konsep 1, 2, 4) — latar gradasi
  prosedural kosong tidak cukup.
- **Animasi HARUS menyesuaikan tema topik** — jangan pakai animasi yang
  sama mentah-mentah di semua topik.

## Cara install

```bash
git clone https://github.com/jesshqi/konsep-editing-video.git
```

Lalu pakai salah satu cara:

**A. Sebagai skill Muse** — salin folder konsep yang mau dipakai ke
folder skill Muse, mis.:

```bash
cp -r konsep-editing-video/konsep-1-panel-robot-presenter ~/workspace/custom-skills/
```

**B. Langsung pakai skripnya** — masuk ke folder konsepnya dan ikuti
`README.md` di dalamnya (naskah → TTS → transkrip Whisper → isi konten
→ preview → render).

## Prasyarat umum

- Python 3.10+, Pillow (`pip install -r requirements.txt` di konsep 1),
  ffmpeg (libx264), font DejaVu (bawaan Linux).
- **Narasi (konsep 1, 2, 4):** TTS Bahasa Indonesia apa saja — contoh:
  `gemini-api tts -f script.txt --language id --out narration.wav`
  (suara Kore). Butuh API key masing-masing layanan (disimpan sebagai
  environment variable, JANGAN hardcode di skrip).
- **Timestamp kata (konsep 1, 4):** Groq Whisper gratis
  (`GROQ_API_KEY` dari console.groq.com) — supaya subtitle sinkron
  dengan audio.
- **Gambar latar (konsep 1, 2, 4):** FLUX-1-schnell via Cloudflare
  Workers AI gratis (`CLOUDFLARE_ACCOUNT_ID` + `CLOUDFLARE_API_TOKEN`),
  atau gambar apa saja.
- **Konsep 3:** Node 20+, ffmpeg 7+, Python 3.11+ (atau `uv`).
  Library Lemo-Opuscar TIDAK disertakan di repo ini — diunduh otomatis
  oleh `konsep-3-whiteboard-lemo-opuscar/scripts/setup.sh` dari
  https://github.com/lemomo-ai/lemo-opuscar. Lihat README konsep 3
  untuk atribusi & lisensi upstream.

## Struktur repo

```
konsep-editing-video/
├── README.md                          (file ini)
├── LICENSE                            (MIT)
├── konsep-1-panel-robot-presenter/    SKILL.md + README.md + renderer + helper + contoh
├── konsep-2-presentasi-ai-agent/      SKILL.md + README.md + 2 renderer + naskah contoh
├── konsep-3-whiteboard-lemo-opuscar/  SKILL.md + README.md + scripts/setup.sh (wrapper saja)
└── konsep-4-full-animasi-background/  SKILL.md + README.md + template generik make_konsep4.py + draw_illu_bg.py (penggambar latar ilustrasi prosedural)
```

## Lisensi

MIT — bebas dipakai, diubah, dan dibagikan, dengan atribusi (lihat
`LICENSE`). Pengecualian: **konsep 3** memakai library Lemo-Opuscar
milik Lemomo / SecondFirst Pty Ltd — kode MIT, dokumen CC BY-NC 4.0
dengan izin tambahan tertulis (film yang dibuat milik pembuat, termasuk
komersial, tanpa perlu credit; jangan membagikan/menjual dokumennya
sendiri). Lihat README konsep 3.
