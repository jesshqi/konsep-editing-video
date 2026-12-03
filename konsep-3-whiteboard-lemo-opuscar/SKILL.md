---
name: konsep-3-whiteboard-lemo-opuscar
description: Direct and produce a short film made entirely in code, in one of the styles of the Lemo-Opuscar library (e.g. Impasto Oil Painting, Watercolor Brush, Ukiyo-e, Satellite Briefing, Exploded Teardown). Use when the user asks for a video, film, short, promo, explainer or animation in a named style, including explainers built from real material such as satellite imagery, laser scans, CAD files or archive scans, and new films cut from real archive footage and documents; when they want a film about their own topic and haven't chosen a style (help them choose); when they want to change a style into their own, make their own style from a blank page, or use a style they saved; when they start the skill without saying what they want; or when they ask which film styles there are. Not for plain editing, trimming or converting the user's existing video files.
---

# Konsep 3 — Whiteboard (Lemo-Opuscar)

> **Skill wrapper untuk library Lemo-Opuscar** (`lemomo-ai/lemo-opuscar`,
> https://github.com/lemomo-ai/lemo-opuscar). Library-nya TIDAK disertakan
> di repo ini — diunduh oleh `scripts/setup.sh` saat pertama dipakai.
> Atribusi + lisensi upstream dipertahankan. Lisensi: kode MIT; dokumen
> (semua *.md incl. STYLE.md, DIRECTOR.md, TECHNIQUE.md) CC BY-NC 4.0
> DENGAN izin tambahan tertulis di LICENSE upstream — film yang dibuat
> dengan library ini milik pembuat, termasuk film komersial, tanpa perlu
> credit. Jangan membagikan/menjual dokumennya sendiri. Dua gaya
> kontribusi (Memphis Diorama oleh EianLu, Crayon World 3D oleh 2nd1st)
> tetap disebut penulisnya bila dipakai.
>
> **Catatan model sutradara:** gaya-gaya di library ini disetel untuk
> Claude Opus 5.5 — model lain mungkin tidak mereproduksi sebaik itu,
> jadi selalu render frame contoh + cek STYLE.md dulu. Model
> `gemini-4-carbon` (yang direkomendasikan upstream sebagai "Carbon"-nya
> Gemini) terverifikasi TIDAK BISA dipakai dengan key gratis (429, limit
> 0 token/menit di Free Tier — butuh tier berbayar); pakai model gratis
> lain yang mampu (mis. Groq / Gemini 3-flash-preview) sebagai sutradara.
>
> **Penyesuaian untuk channel Satu Menit Tau:** bahasa default Indonesia;
> folder proyek film `<nama>-video/`; bila library sudah ada di mesin,
> set `LEMO_OPUSCAR_HOME` ke sana sebelum menjalankan setup.sh (jangan
> clone kedua); suara default narasi bila gaya butuh voice: Gemini TTS
> (Kore), kecuali STYLE.md menuntut lain; musik dari pustaka sampel
> gratis sesuai TECHNIQUE.md. Gaya bertanda ✦ butuh image generator —
> cek dulu `python3 core/image/gen_image.py --check`.

The styles, guides and tools live in the Lemo-Opuscar library (github.com/lemomo-ai/lemo-opuscar). This skill fetches it and hands you over to it.

1. **Get the library.** Run `sh "<skill base directory>/scripts/setup.sh"`. It clones or updates the library (default `~/lemo-opuscar`; a clone the user is standing in is used as it is), lists any missing system tools (Node, ffmpeg, Python) and prints `LIB=<path>` on its last line.
2. **Install the core tools early.** Start `sh "<skill base directory>/scripts/setup.sh" deps` right away, in the background if you can: it takes a few minutes the first time. Add `deps voice` or `deps music` later, only if the film needs them (`$LIB/TECHNIQUE.md` §1). Report missing system tools (Node, ffmpeg, Python); don't install system software yourself. A style marked ✦ also needs an image generator the user provides (`$LIB/AGENTS.md`, Workflow, Brief). Packages a style needs (its `STYLE.md` lists them) you install yourself, into the project folder.
3. **Follow the library.** Read `$LIB/AGENTS.md` and do what it says, starting with **Start** (the user's own styles in `~/lemo-my-styles/`; when they started the skill without writing anything, the language question first, then the ways in): finding the style or making their own, the one round of questions, the treatment, production and delivery.

What changes in skill mode:

| | |
|---|---|
| Project folder | `<name>/` in the folder the user started from (lowercase letters, digits, hyphens; avoid `#` and `?` in the path). Wherever the guides say `films/<name>/`, read this folder |
| Running tools | from `$LIB`, with the project's absolute path: `cd "$LIB" && node core/render/still.mjs "<project>" 1.5 3` |
| Library files in pages | absolute URLs: `/core/lib.js`, `/node_modules/three/…` (the project is served at `/@film/`) |
| Library files in scripts and `build.sh` | `$LIB/…`, with `LIB=<path>` at the top of `build.sh`; never `../..` |
| Demo source | not downloaded. `sh "<skill base directory>/scripts/setup.sh" demo <slug>`, only after your `TREATMENT.md` is written, to read its techniques; it is not meant to be rendered. An Edit & Documentary style is the exception: fetch it before the treatment to use the material tools its `STYLE.md` names in `demo/tools/` (`$LIB/AGENTS.md`, "Treatment first") |

Deliver what `$LIB/DIRECTOR.md` §11 lists, in the project folder, and tell the user where it is.
