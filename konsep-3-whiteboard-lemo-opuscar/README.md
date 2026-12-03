# Konsep 3 — Whiteboard (Lemo-Opuscar)

Film pendek yang dibuat sepenuhnya lewat kode, dalam salah satu dari 99
gaya library **Lemo-Opuscar** — mis. Impasto Oil Painting (cat minyak
tebal), Watercolor Brush (cat air), Ukiyo-e, Satellite Briefing, Exploded
Teardown (bedah produk), whiteboard, blueprint, dan lain-lain. Galeri
gaya: https://lemomo-ai.github.io/lemo-opuscar/

Skill ini adalah **wrapper**: library Lemo-Opuscar-nya TIDAK disertakan
di repo ini — diunduh otomatis oleh `scripts/setup.sh` saat pertama
dipakai.

## Install

```bash
sh scripts/setup.sh          # clone/update library (-> ~/lemo-opuscar), cek tools
sh scripts/setup.sh deps     # install paket core (beberapa menit, pertama kali)
# bila film butuh: sh scripts/setup.sh deps voice   (TTS + speech check)
#                 sh scripts/setup.sh deps music   (pluck.py)
```

Kebutuhan sistem: Node 20+, ffmpeg 7+, Python 3.11+ (atau `uv`).
Bila library sudah ada di mesin, set `LEMO_OPUSCAR_HOME` ke foldernya
sebelum menjalankan setup.sh (jangan clone kedua).

## Cara pakai

1. Jalankan `setup.sh` (lihat atas) — catat `LIB=<path>` di baris terakhir.
2. Baca `$LIB/AGENTS.md` dan ikuti panduannya, mulai dari **Start**:
   pilih gaya (atau buat gaya sendiri), satu ronde pertanyaan, treatment,
   produksi, delivery.
3. Render contoh dulu, mis. still vertikal:
   `cd "$LIB" && node core/render/still.mjs "<proyek>" 1.5 3`
4. Render video: `node core/render/video.mjs <proyek> --fps 24 --workers 3 --size 1080x1920`
5. Gabung audio: `sh core/render/mux.sh` (−14 LUFS).

Lihat `SKILL.md` untuk detail mode skill (folder proyek, path absolut,
demo source).

## Catatan penting

- **Gaya disetel untuk Claude Opus 5.5** — model lain mungkin tidak
  mereproduksi sebaik itu. Selalu render frame contoh + cek STYLE.md
  dulu sebelum produksi penuh.
- **Model `gemini-4-carbon` TIDAK BISA dipakai dengan key gratis**
  (429, limit 0 token/menit di Free Tier — butuh tier berbayar).
  Sutradarai film dengan model gratis lain yang mampu (mis. Groq /
  Gemini 3-flash-preview).
- Gaya bertanda ✦ butuh image generator — cek dulu
  `python3 core/image/gen_image.py --check`.
- Gaya 3D/shader lambat tanpa GPU (software rendering) — prioritaskan
  gaya 2D bila mesin tidak punya GPU.
- Film vertikal harus disusun khusus sejak treatment (demo aslinya
  landscape).

## Atribusi & lisensi

Lemo-Opuscar oleh Lemomo / SecondFirst Pty Ltd (LemoLab),
https://github.com/lemomo-ai/lemo-opuscar. Lisensi: kode MIT; dokumen
(semua *.md) CC BY-NC 4.0 DENGAN izin tambahan tertulis di LICENSE
upstream — film yang dibuat dengan library ini milik pembuat, termasuk
film komersial, tanpa perlu credit. Jangan membagikan/menjual
dokumennya sendiri. Dua gaya kontribusi (Memphis Diorama oleh EianLu,
Crayon World 3D oleh 2nd1st) tetap disebut penulisnya bila dipakai.

Skill wrapper ini (SKILL.md + setup.sh) dilisensikan MIT oleh jesshqi.
