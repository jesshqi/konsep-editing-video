#!/usr/bin/env python3
"""Short 1080x1920 KONSEP 4 — Full Animasi Background (template generik).

DEFINISI RESMI (bos, 3 Des 2026): FULL ILUSTRASI/ANIMASI — 5 adegan,
hard cut, framing statis, judul kuning bold outline hitam, subtitle
karaoke kata-per-kata (kata aktif kuning), robot bobbing/melambai/kedip
+ mulut ikut narasi, satu animasi ikon per adegan, gerakan mikro TIDAK
PERNAH BERHENTI. Latar WAJIB digambar (prosedural atau FLUX gaya
ilustrasi), beda tiap adegan dan tiap video mengikuti tema/topik.
JANGAN fotorealistis, JANGAN foto — rawan klaim copyright.

ATURAN WAJIB (dari channel Satu Menit Tau):
- Background tiap adegan BENAR-BENAR BERBEDA dan nyambung tema — BUKAN
  motif yang sama hanya diganti warna. Latar default = ILUSTRASI
  PROSEDURAL dari draw_illu_bg.py (illu-scene1-5.jpg). FLUX hanya opsi
  cadangan dengan prompt WAJIB gaya "flat 2D vector illustration,
  cartoon style, no photorealism, not a photo" (scene1-5.jpg); kuota
  FLUX gratis Cloudflare 10.000 neurons/hari, reset 00:00 UTC
  (= 07:00 WIB) — kalau habis, fallback gambar prosedural.
  Gradasi datar di template ini hanya FALLBACK DARURAT, bukan latar final.
- Warna pill menyesuaikan tema adegan + ukuran adaptif (font mengecil bila
  baris terlalu lebar; pill panjang dipecah jadi dua pill seimbang).
- Gerakan mikro per adegan juga menyesuaikan tema (daun, salju, bara, ...).

CARA PAKAI:
1. Siapkan narration.wav (TTS) + narration-words.json (Whisper, timestamp
   per kata) di folder yang sama, plus latar ilustrasi per adegan:
   salin draw_illu_bg.py, tulis fungsi scene_<topik>_<n>() dari
   primitifnya, jalankan `python3 draw_illu_bg.py` -> illu-scene1-5.jpg
   (lihat contoh lengkap Vatikan di dalam file itu).
2. Isi TITLES, PILLS, POSES di bawah (TODO) sesuai topikmu. SCENE_T dihitung
   otomatis: narasi dibagi 5 adegan sama rata — ubah manual bila tiap adegan
   butuh durasi beda (mis. adegan hook lebih pendek).
3. Isi icon_scene() dengan satu ikon animasi per adegan (lihat icon_globe
   sebagai contoh).
4. Cek dulu:  python3 make_konsep4.py --sample   # 5 frame preview
5. Render:   python3 make_konsep4.py            # -> kamu-harus-tau-konsep4.mp4
Encode threads=1.

Template kerja terbaru untuk video baru (pola referensi): pola
Vatikan-ilustrasi — make_vatikan_konsep4_ilustrasi.py + draw_illu_bg.py
di ~/workspace/gemini-api-cli-test/vatikan-video/ (tidak ikut paket ini).
File make_negara_tanpa_tentara_konsep4_v2.py adalah referensi historis
video Negara Tanpa Tentara (masih latar foto-style) — jangan diubah."""

import sys, math, random, subprocess, wave, struct, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
YEL = (255, 225, 77); WHITE = (255, 255, 255); CYAN = (55, 224, 255)
BLUE = (46, 111, 183); DARK = (11, 30, 58); NAVY = (16, 36, 63)
GREEN = (76, 201, 160); GOLD = (255, 209, 102); RED = (255, 107, 107)

# ---------------- kata + chunk subtitle ----------------
WORDS = json.load(open("narration-words.json"))["words"]
DUR = WORDS[-1]["end"]
NFRAMES = int(DUR * FPS)

def build_chunks(words):
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        end_sentence = w["word"][-1] in ".?!"
        gap = (words[i + 1]["start"] - w["end"]) if i + 1 < len(words) else 0
        if len(cur) >= 7 or end_sentence or gap > 0.6:
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks

CHUNKS = build_chunks(WORDS)

# scene: (t_start, t_end) detik; S4 = Panama + kenapa bisa (2 beat, ganti di 50.08)
# scene: (t_start, t_end) detik — dibagi rata dari durasi narasi.
# TODO: ubah manual bila adegan butuh durasi beda (mis. hook lebih pendek).
SCENE_T = [(i * DUR / 5, (i + 1) * DUR / 5) for i in range(5)]
SCENE_F = [(int(a * FPS), int(b * FPS)) for a, b in SCENE_T]
# TODO: judul tiap adegan (1-2 baris, HURUF BESAR). Contoh isi:
#   TITLES = [["JAKARTA SIANG", "NEW YORK MALAM"], ["BUMI BERPUTAR"], ...]
TITLES = [
    ["JUDUL ADEGAN 1"],
    ["JUDUL ADEGAN 2"],
    ["JUDUL ADEGAN 3"],
    ["JUDUL ADEGAN 4"],
    ["JUDUL ADEGAN 5"],
]
# pill: (teks, fill, warna_teks). WARNA MENYESUAIKAN TEMA adegan + ukuran
# adaptif (font mengecil otomatis bila baris >980 px, min 30 pt).
# Pill panjang dipecah jadi dua pill seimbang (lihat adegan 2 di bawah).
# TODO: ganti isi pill dengan angka/fakta kunci tiap adegan.
PNAVY = (20, 38, 63); TEAL = (0, 128, 128)
DGREEN = (27, 77, 35); MGREEN = (56, 140, 70)
ICEBLUE = (90, 150, 200); DBLUE = (30, 70, 130)
BROWN = (94, 64, 32); OCHRE = (146, 102, 20)
PILLS = [
    [[("CONTOH PILL 1", PNAVY, YEL)]],
    [[("CONTOH PILL 2", DGREEN, YEL)],
     [("PILL PANJANG", MGREEN, WHITE)]],
    [[("CONTOH PILL 3", PNAVY, YEL)]],
    [[("CONTOH PILL 4", BROWN, YEL)]],
    [[("CONTOH PILL 5", OCHRE, YEL)]],
]
# pose robot per adegan: 0 = lambaian, 1 = menunjuk ke atas, 2 = tangan
# terbuka, 3 = mengetik, 4 = dua tangan ke atas (lihat robot_layer).
POSES = [0, 4, 2, 1, 0]

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def load_amp(path, nframes):
    w = wave.open(path, "rb")
    n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels()
    raw = w.readframes(n); w.close()
    s = struct.unpack("<%dh" % (len(raw) // 2), raw)
    if ch == 2:
        s = s[0::2]
    per = max(1, sr // FPS)
    rms = []
    for f in range(nframes):
        seg = s[f * per:(f + 1) * per]
        rms.append(math.sqrt(sum(v * v for v in seg) / len(seg)) if seg else 0.0)
    mx = max(rms) or 1.0
    a = [min(1.0, v / (mx * 0.75)) for v in rms]
    return [sum(a[max(0, i - 1):min(len(a), i + 2)]) / (min(len(a), i + 2) - max(0, i - 1)) for i, v in enumerate(a)]

# ---------------- latar: ILUSTRASI per adegan (WAJIB digambar, bukan foto) ----------------
# Urutan prioritas latar adegan ke-i:
#   1. illu-scene{i+1}.jpg — ilustrasi prosedural digambar sendiri
#      (draw_illu_bg.py) — DEFAULT, paling aman copyright.
#   2. scene{i+1}.jpg — FLUX gaya ilustrasi (prompt WAJIB "flat 2D vector
#      illustration, cartoon style, no photorealism, not a photo").
#      JANGAN pakai gambar fotorealistis / mirip foto Google di sini.
#   3. generic_scene() dari draw_illu_bg — 5 latar ilustrasi sederhana
#      (fallback bila topik belum digambar; ganti sebelum render final).
#   4. Gradasi datar vgrad — FALLBACK DARURAT saja, bukan latar final.
try:
    from draw_illu_bg import generic_scene
except ImportError:  # draw_illu_bg.py tidak ikut disalin ke folder video
    generic_scene = None

def vgrad(c1, c2):
    g = Image.new("RGB", (1, H))
    px = g.load()
    for y in range(H):
        k = y / (H - 1)
        px[0, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))
    return g.resize((W, H))

# Gradasi fallback darurat bila tidak ada latar ilustrasi sama sekali.
FALLBACK = [vgrad((18, 52, 96), (24, 110, 130)),
            vgrad((34, 110, 60), (120, 200, 110)),
            vgrad((190, 225, 245), (240, 248, 255)),
            vgrad((140, 205, 235), (255, 240, 200)),
            vgrad((255, 170, 100), (255, 205, 165))]

def bg_for_scene(i):
    """Latar adegan ke-i: ilustrasi prosedural dulu, lalu FLUX ilustrasi,
    lalu adegan generik, terakhir gradasi darurat. Semua di-cover penuh
    1080x1920 + gradasi gelap atas/bawah supaya judul & subtitle terbaca."""
    img = None
    for path in (f"illu-scene{i + 1}.jpg", f"scene{i + 1}.jpg"):
        try:
            img = Image.open(path).convert("RGB")
            break
        except FileNotFoundError:
            continue
    if img is None and generic_scene is not None:
        img = Image.new("RGB", (W, H))
        generic_scene(ImageDraw.Draw(img), i)
    if img is None:
        img = FALLBACK[i].convert("RGB")
    iw, ih = img.size
    scale = max(W / iw, H / ih)
    img = img.resize((int(iw * scale) + 1, int(ih * scale) + 1), Image.LANCZOS)
    x = (img.width - W) // 2; y = (img.height - H) // 2
    img = img.crop((x, y, x + W, y + H)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for yy in range(0, 420):
        a = int(150 * (1 - yy / 420))
        od.line([(0, yy), (W, yy)], fill=(0, 0, 0, a))
    for yy in range(H - 420, H):
        a = int(150 * (yy - (H - 420)) / 420)
        od.line([(0, yy), (W, yy)], fill=(0, 0, 0, a))
    return Image.alpha_composite(img, ov)

BG = [bg_for_scene(i) for i in range(5)]


random.seed(11)
PARTS = [(random.randint(30, 1050), random.randint(200, 1500), random.randint(3, 8),
          random.uniform(0.3, 1.0), random.uniform(0, 6.28)) for _ in range(30)]
CLOUDS = [(random.randint(-200, 1000), random.randint(380, 900), random.randint(90, 170),
           random.uniform(0.15, 0.4)) for _ in range(5)]
FLAKES = [(random.randint(30, 1050), random.randint(100, 1600), random.randint(3, 7),
           random.uniform(0.5, 1.4)) for _ in range(24)]

def clouds(d, f):
    for (x0, y0, r, sp) in CLOUDS:
        x = (x0 + f * sp) % 1300 - 120
        d.ellipse([x, y0, x + r * 2, y0 + r], fill=(255, 255, 255, 50))
        d.ellipse([x + r // 2, y0 - r // 2, x + r * 3 // 2 + r, y0 + r // 2], fill=(255, 255, 255, 50))

def particles(d, f):
    for (x0, y0, r, sp, ph) in PARTS:
        y = (y0 - sp * f * 1.4) % 1700
        a = int(90 + 90 * math.sin(2 * math.pi * f / 60 + ph))
        d.ellipse([x0 - r, y - r, x0 + r, y + r], fill=(255, 250, 200, max(0, a)))

def flakes(d, f):
    for (x0, y0, r, sp) in FLAKES:
        y = (y0 + sp * f * 1.6) % 1700
        x = x0 + 18 * math.sin(2 * math.pi * f / 90 + y0)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 200))

def birds(d, f, y0=430, n=3, col=(60, 60, 80, 220)):
    for k in range(n):
        x = ((k * 420 + f * 1.1) % 1250) - 80
        y = y0 + k * 70 + 10 * math.sin(2 * math.pi * f / 70 + k * 2)
        flap = 10 * math.sin(2 * math.pi * f / 8 + k)
        d.arc([x - 26, y - 12 - flap, x, y + 12], start=200, end=340, fill=col, width=5)
        d.arc([x, y - 12 - flap, x + 26, y + 12], start=200, end=340, fill=col, width=5)

LEAVES = [(random.randint(30, 1050), random.randint(100, 1600), random.randint(6, 12),
           random.uniform(0.4, 1.0), random.uniform(0, 6.28)) for _ in range(18)]
EMBERS = [(random.randint(30, 1050), random.randint(200, 1600), random.randint(3, 7),
           random.uniform(0.3, 0.9), random.uniform(0, 6.28)) for _ in range(26)]

def leaves(d, f):
    # daun hijau jatuh berayun (S2 hutan hujan)
    for (x0, y0, r, sp, ph) in LEAVES:
        y = (y0 + sp * f * 1.2) % 1700
        x = x0 + 26 * math.sin(2 * math.pi * f / 80 + ph)
        d.ellipse([x - r, y - r * 0.6, x + r, y + r * 0.6], fill=(60, 160, 80, 200))

def embers(d, f):
    # partikel hangat naik (S5 senja)
    for (x0, y0, r, sp, ph) in EMBERS:
        y = (y0 - sp * f * 1.1) % 1700
        a = int(100 + 100 * math.sin(2 * math.pi * f / 60 + ph))
        d.ellipse([x0 - r, y - r, x0 + r, y + r], fill=(255, 200, 90, max(0, a)))

# ---------------- ikon per adegan ----------------
def icon_globe(d, f, cx=540, cy=610, r=210):
    pulse = 1 + 0.04 * math.sin(2 * math.pi * f / 45)
    rr = int(r * pulse)
    d.ellipse([cx - rr - 14, cy - rr - 14, cx + rr + 14, cy + rr + 14],
              outline=(255, 255, 255, 160), width=5)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(70, 160, 220, 255), outline=(255, 255, 255), width=5)
    # benua datar (geser pelan = rotasi)
    sh = int(26 * math.sin(2 * math.pi * f / 300))
    for (ex, ey, erx, ery) in [(cx - 80 + sh, cy - 70, 62, 44), (cx + 70 + sh, cy - 30, 55, 70),
                               (cx - 40 + sh, cy + 90, 70, 40), (cx + 95 + sh, cy + 80, 38, 30)]:
        d.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=(90, 190, 110, 255))
    d.arc([cx - r + 20, cy - r + 30, cx + r - 60, cy + r - 90], start=300, end=30,
          fill=(255, 255, 255, 200), width=8)

def icon_scene(d, f, scene):
    """Satu animasi ikon per adegan. TODO: ganti/isi sesuai tema topikmu —
    contoh di bawah hanya pemanis (globe di adegan 1). Tiap adegan boleh
    punya ikon sendiri; lihat icon_globe() sebagai contoh bentuk fungsi
    ikon (parameter: d = ImageDraw, f = nomor frame, cx/cy = tengah)."""
    if scene == 0:
        icon_globe(d, f)
    # elif scene == 1: icon_xxx(d, f)  # TODO: ikon adegan 2
    # elif scene == 2: icon_xxx(d, f)  # TODO: ikon adegan 3
    # elif scene == 3: icon_xxx(d, f)  # TODO: ikon adegan 4
    # elif scene == 4: icon_xxx(d, f)  # TODO: ikon adegan 5


# ---------------- robot (salinan teruji dari renderer konsep 2) ----------------
def arm(d, sx, sy, hx, hy, bend):
    mx, my = (sx + hx) / 2 + bend[0], (sy + hy) / 2 + bend[1]
    for wdt, col in ((54, BLUE), (40, WHITE)):
        d.line([sx, sy, mx, my, hx, hy], fill=col, width=wdt, joint="curve")
    for (x, y) in ((sx, sy), (mx, my)):
        d.ellipse([x - 27, y - 27, x + 27, y + 27], fill=WHITE, outline=BLUE, width=4)
    d.ellipse([hx - 30, hy - 30, hx + 30, hy + 30], fill=WHITE, outline=BLUE, width=4)

def head_layer(f, amp, tilt):
    lay = Image.new("RGBA", (620, 680), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx, cy = 310, 350
    sway = 12 * math.sin(2 * math.pi * f / 60)
    d.line([cx, cy - 235, cx + sway, 52], fill=BLUE, width=14)
    d.ellipse([cx + sway - 52, 0, cx + sway + 52, 104], fill=CYAN)
    d.ellipse([cx + sway - 52, 0, cx + sway + 52, 104], outline=BLUE, width=4)
    d.ellipse([cx + sway - 34, 18, cx + sway + 34, 86], fill=CYAN)
    d.ellipse([cx - 285, cy - 40, cx - 195, cy + 40], fill=WHITE, outline=BLUE, width=5)
    d.ellipse([cx + 195, cy - 40, cx + 285, cy + 40], fill=WHITE, outline=BLUE, width=5)
    d.ellipse([cx - 240, cy - 240, cx + 240, cy + 240], fill=WHITE + (255,), outline=BLUE, width=6)
    d.rounded_rectangle([cx - 185, cy - 90, cx + 185, cy + 70], radius=70, fill=DARK + (255,))
    k = f % 96
    bf = 1.0 - 0.9 * math.sin(math.pi * k / 5) if k < 5 else 1.0
    for ex in (cx - 105, cx + 105):
        d.ellipse([ex - 58, cy - 42 * bf, ex + 58, cy + 42 * bf], fill=CYAN + (255,))
        d.ellipse([ex - 14, cy - 26 * bf, ex + 14, cy + 2 * bf], fill=(255, 255, 255, 255))
    mh = 5 + 30 * amp
    if mh < 9:
        d.arc([cx - 48, cy + 108, cx + 48, cy + 148], start=15, end=165, fill=NAVY + (255,), width=7)
    else:
        d.ellipse([cx - 48, cy + 108, cx + 48, cy + 108 + mh], fill=(24, 40, 70, 255))
        d.ellipse([cx - 48, cy + 108, cx + 48, cy + 108 + mh * 0.45], fill=(150, 60, 70, 255))
    return lay.rotate(tilt, resample=Image.BICUBIC, center=(cx, cy))

def robot_layer(f, amp, pose):
    lay = Image.new("RGBA", (1080, 1000), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bob = 7 * math.sin(2 * math.pi * f / 75)
    d.ellipse([420, 930 + bob, 660, 970 + bob], fill=(0, 0, 0, 110))
    for lx in (468, 552):
        d.rounded_rectangle([lx, 770 + bob, lx + 60, 900 + bob], radius=22, fill=(70, 100, 140, 255))
        d.ellipse([lx - 8, 888 + bob, lx + 68, 926 + bob], fill=(40, 70, 110, 255))
    SL, SR = (425, 605 + bob), (655, 605 + bob)
    if pose == 0:
        wx = 55 * math.sin(2 * math.pi * f / 18)
        arm(d, *SR, 770 + wx, 400 + bob, (28, 40)); arm(d, *SL, 330, 750 + bob, (-28, 55))
    elif pose == 1:
        arm(d, *SR, 705, 250 + bob, (30, 30)); arm(d, *SL, 330, 750 + bob, (-28, 55))
    elif pose == 2:
        arm(d, *SR, 845, 550 + bob, (30, 45)); arm(d, *SL, 235, 550 + bob, (-30, 45))
    elif pose == 3:
        ty = 12 * math.sin(2 * math.pi * f / 9)
        arm(d, *SR, 700, 730 + ty + bob, (28, 45)); arm(d, *SL, 380, 730 - ty + bob, (-28, 45))
    else:
        arm(d, *SR, 810, 230 + bob, (30, 30)); arm(d, *SL, 270, 230 + bob, (-30, 30))
    d.rounded_rectangle([415, 540 + bob, 665, 790 + bob], radius=60, fill=WHITE + (255,), outline=BLUE, width=6)
    d.ellipse([540 - 78, 680 + bob - 78, 540 + 78, 680 + bob + 78], fill=(140, 225, 255, 255))
    d.ellipse([540 - 55, 680 + bob - 55, 540 + 55, 680 + bob + 55], fill=CYAN + (255,))
    d.ellipse([520, 660 + bob, 550, 690 + bob], fill=(255, 255, 255, 255))
    tilt = 2.5 * math.sin(2 * math.pi * f / 150)
    hl = head_layer(f, amp, tilt)
    lay.paste(hl, (230, 10 + int(bob)), hl)
    return lay

# ---------------- judul + pill ----------------
def ct(d, y, s, f, fill, x0=0, x1=W, stroke=0):
    bb = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
    x = x0 + (x1 - x0 - (bb[2] - bb[0])) / 2
    d.text((x, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))

def title_pill_layer(scene, fsc, t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # judul kuning outline hitam
    y = 96
    for line in TITLES[scene]:
        ct(d, y, line, ImageFont.truetype(FB, 78), YEL + (255,), stroke=7)
        y += 96
    # pill pop-in (alpha + geser naik); S4: satu pill per beat
    rows = PILLS[scene]
    s = ease(fsc / 12)
    alpha = int(255 * s)
    yoff = int((1 - s) * 34)
    py = 300 + yoff
    for row in rows:
        # font adaptif: kecilkan sampai satu baris muat (maks lebar 980), min 30pt
        fsize = 44
        while fsize > 30:
            fnt = ImageFont.truetype(FB, fsize)
            widths = [d.textbbox((0, 0), txt, font=fnt)[2] + 64 for (txt, _, _) in row]
            if sum(widths) + 24 * (len(row) - 1) <= 980:
                break
            fsize -= 2
        fnt = ImageFont.truetype(FB, fsize)
        widths = [d.textbbox((0, 0), txt, font=fnt)[2] + 64 for (txt, _, _) in row]
        total = sum(widths) + 24 * (len(row) - 1)
        x = (W - total) // 2
        ph = int(76 * fsize / 44)
        for (txt, fill, tcol), wd in zip(row, widths):
            d.rounded_rectangle([x, py, x + wd, py + ph], radius=ph // 2,
                                fill=fill + (alpha,),
                                outline=(255, 255, 255, alpha), width=3)
            ct(d, py + (ph - fsize) // 2 - 2, txt, fnt, tcol + (alpha,), x, x + wd)
            x += wd + 24
        py += ph + 16
    return lay

# ---------------- subtitle karaoke ----------------
def subtitle_layer(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    chunk = None
    for c in CHUNKS:
        if c[0]["start"] - 0.05 <= t <= c[-1]["end"] + 0.15:
            chunk = c
            break
    if not chunk:
        return lay
    active = 0
    for i, w in enumerate(chunk):
        if w["start"] <= t <= w["end"]:
            active = i
            break
    else:
        active = len(chunk) - 1 if t > chunk[-1]["end"] else 0
    f44 = ImageFont.truetype(FB, 44)
    words = [w["word"] for w in chunk]
    # pecah 2 baris bila terlalu lebar
    def wwidth(ws):
        return sum(d.textbbox((0, 0), w + " ", font=f44)[2] for w in ws)
    lines = [words]
    if wwidth(words) > 980 and len(words) > 3:
        mid = len(words) // 2
        lines = [words[:mid], words[mid:]]
    y = 1560
    gi = 0
    for line in lines:
        total = wwidth(line)
        x = (W - total) // 2
        for w in line:
            col = YEL if gi == active else WHITE
            d.text((x, y), w, font=f44, fill=col + (255,), stroke_width=5,
                   stroke_fill=(0, 0, 0, 255))
            x += d.textbbox((0, 0), w + " ", font=f44)[2]
            gi += 1
        y += 62
    return lay

# ---------------- frame ----------------
def draw_frame(f, amp, scene):
    t = f / FPS
    fsc = f - SCENE_F[scene][0]
    img = BG[scene].copy()
    d = ImageDraw.Draw(img, "RGBA")
    # Gerakan mikro PER ADEGAN — tiap adegan kombinasinya beda (jangan motif
    # yang sama di semua adegan). TODO: sesuaikan dengan tema topikmu
    # (mis. daun jatuh untuk hutan, salju untuk gletser, bara untuk senja).
    if scene == 0:      # contoh: awan + partikel + burung
        clouds(d, f); particles(d, f); birds(d, f, y0=430)
    elif scene == 1:    # contoh: daun jatuh + partikel + burung
        leaves(d, f); particles(d, f); birds(d, f, y0=380, col=(30, 80, 45, 220))
    elif scene == 2:    # contoh: salju turun + awan
        flakes(d, f); clouds(d, f)
    elif scene == 3:    # contoh: awan + bara hangat
        clouds(d, f); embers(d, f)
    else:               # contoh: bara naik + awan + burung jauh
        embers(d, f); clouds(d, f); birds(d, f, y0=200, n=2)
    icon_scene(d, f, scene)
    rl = robot_layer(f, amp, POSES[scene])
    small = rl.resize((700, 648), Image.LANCZOS)
    img.paste(small, (190, 880), small)
    tp = title_pill_layer(scene, fsc, t)
    img.paste(tp, (0, 0), tp)
    st = subtitle_layer(t)
    img.paste(st, (0, 0), st)
    return img.convert("RGB")

def main():
    sample = "--sample" in sys.argv
    amp = load_amp("narration.wav", NFRAMES)
    print(f"durasi {DUR:.2f}s, frame {NFRAMES}, chunks {len(CHUNKS)}")
    if sample:
        for sc in range(5):
            f0, f1 = SCENE_F[sc]
            f = (f0 + f1) // 2
            draw_frame(f, amp[f], sc).save(f"k4-s{sc + 1}.png")
            print("saved", f"k4-s{sc + 1}.png", "scene", sc + 1, "t=%.2fs" % (f / FPS))
        return
    cmd = ["ffmpeg", "-filter_threads", "1", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "narration.wav", "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-crf", "20", "-preset", "ultrafast", "-threads", "1",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-shortest", "-y", "kamu-harus-tau-konsep4.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for f in range(NFRAMES):
        sc = next(i for i in range(5) if SCENE_F[i][0] <= f < SCENE_F[i][1] or
                  (i == 4 and f >= SCENE_F[4][0]))
        try:
            p.stdin.write(draw_frame(f, amp[f], sc).tobytes())
        except BrokenPipeError:
            print("ffmpeg pipe putus di frame", f); break
        if f % 300 == 0:
            print(f"frame {f}/{NFRAMES} ({100 * f / NFRAMES:.0f}%)", flush=True)
    p.stdin.close(); p.wait()
    print("ffmpeg rc =", p.returncode)

if __name__ == "__main__":
    main()
