"""Raja Ampat v5 — gaya stickman (referensi @nexolab14).
Flat 2D garis tebal, karakter kepala bulat + ekspresi, subtitle kata-per-kata
(kata aktif kuning), zoom pelan, pill angka, counter 374, cliffhanger Follow.
Render: python3 make_rajaampat_tiktok_v5.py  (nice -n 19, ffmpeg threads=1)
"""
import math, random, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BW, BH = 1400, 2489
FPS = 30
SCENE_FRAMES = 301
N_SCENES = 6
def _font_path(bold):
    cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]

FB = _font_path(True)
FR = _font_path(False)
OUT = "kamu-harus-tau-raja-ampat-v5.mp4"
NARR = "narration.wav"

PARAS = [
    "Kamu harus tahu. Ada satu tempat di Indonesia yang dijuluki surga terakhir di bumi. Namanya Raja Ampat.",
    "Bayangkan, lebih dari seribu lima ratus pulau kecil tersebar di ujung Papua. Dan di bawahnya, ada jantung Segitiga Karang Dunia.",
    "Di sini hidup lebih dari seribu lima ratus jenis ikan, dan lebih dari lima ratus jenis karang. Tujuh puluh lima persen karang yang ada di dunia, semuanya kumpul di satu tempat ini.",
    "Bahkan ada rekor dunia. Di Cape Kri, penyelam pernah menghitung tiga ratus tujuh puluh empat jenis ikan, dalam satu kali menyelam. Satu kali! Airnya pun sebening kaca, tembus sampai puluhan meter.",
    "Belum selesai. Di sini ada pari manta raksasa, duyung, sampai burung cendrawasih yang cuma hidup di Papua. Laut dan daratnya sama-sama luar biasa.",
    "Tapi anehnya, tempat sekaya ini masih sepi wisatawan. Kenapa? Itu cerita yang lebih gila lagi. Follow dulu, biar nggak ketinggalan.",
]
WORDS = [p.split() for p in PARAS]
random.seed(7)

def F(size):
    return ImageFont.truetype(FB, size)

def vgrad(w, h, stops):
    """stops: [(pos0-1, (r,g,b)), ...] -> RGB image vertical gradient."""
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                f = 0 if p1 == p0 else (t - p0) / (p1 - p0)
                c = tuple(int(c0[k] + (c1[k] - c0[k]) * f) for k in range(3))
                break
        else:
            c = stops[-1][1]
        d.line([(0, y), (w, y)], fill=c)
    return img

def txt_c(d, cx, y, s, font, fill, stroke=4):
    d.text((cx, y), s, font=font, fill=fill, anchor="ma",
           stroke_width=stroke, stroke_fill=(0, 0, 0, 255))

def pill(d, cx, y, text, size=44, scale=1.0, fill=(10, 14, 24, 200), text_fill=(255, 255, 255, 255)):
    fnt = F(int(size * scale))
    tw = d.textlength(text, font=fnt)
    pad = int(34 * scale)
    bw, bh = int(tw + pad * 2), int(72 * scale)
    x0, y0 = int(cx - bw / 2), int(y - bh / 2)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(36 * scale),
                        fill=fill)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=int(36 * scale),
                        outline=(255, 255, 255, 255), width=3)
    d.text((cx, y0 + bh / 2), text, font=fnt, fill=text_fill,
           anchor="mm")

def pop_scale(fsc, dur=8, start=1.28):
    if fsc < dur:
        return start - (start - 1.0) * (fsc / dur)
    return 1.0

# ---------------- backgrounds (1400x2489, flat) ----------------
def bg_beach():
    img = vgrad(BW, BH, [(0, (126, 200, 247)), (0.45, (205, 235, 252)),
                         (0.55, (47, 163, 216)), (0.75, (27, 127, 184)),
                         (0.76, (240, 217, 160)), (1, (226, 196, 138))])
    d = ImageDraw.Draw(img, "RGBA")
    # matahari + awan
    for rr, aa in ((170, 25), (130, 40)):
        d.ellipse([1150 - rr, 180 - rr, 1150 + rr, 180 + rr], fill=(255, 235, 140, aa))
    d.ellipse([1060, 90, 1240, 270], fill=(255, 214, 90, 255))
    for (cx, cy, s) in ((250, 260, 90), (520, 200, 70), (900, 420, 80)):
        d.ellipse([cx - s, cy - s // 2, cx + s, cy + s // 2], fill=(255, 255, 255, 220))
        d.ellipse([cx - s // 2, cy - s, cx + s // 2, cy + s // 3], fill=(255, 255, 255, 220))
    # pulau karst Wayag
    for (x, w, h, col) in ((120, 420, 330, (46, 125, 50)), (480, 520, 420, (56, 142, 60)),
                           (950, 380, 280, (46, 125, 50))):
        d.pieslice([x, 1350 - h, x + w, 1350 + h // 2], 180, 360, fill=col)
        d.rectangle([x, 1300, x + w, 1400], fill=col)
        for (tx, ty, tr) in ((x + w // 3, 1180, 26), (x + 2 * w // 3, 1130, 30), (x + w // 2, 1080, 22)):
            d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=(34, 100, 40, 255))
    # garis laut
    for i in range(5):
        y = 1560 + i * 90
        d.arc([100 + i * 40, y, 1300 - i * 40, y + 60], 180, 360,
              fill=(255, 255, 255, 90), width=6)
    # pasir + kerang
    for (sx, sy) in ((200, 2150), (1150, 2050), (700, 2350)):
        d.ellipse([sx - 26, sy - 12, sx + 26, sy + 12], fill=(255, 182, 193, 255))
        d.line([(sx, sy - 12), (sx, sy + 12)], fill=(220, 120, 140, 255), width=3)
    return img

def bg_sea():
    img = vgrad(BW, BH, [(0, (126, 200, 247)), (0.4, (210, 238, 252)),
                         (0.5, (47, 163, 216)), (1, (18, 110, 165))])
    d = ImageDraw.Draw(img, "RGBA")
    for rr, aa in ((170, 25), (130, 40)):
        d.ellipse([1150 - rr, 180 - rr, 1150 + rr, 180 + rr], fill=(255, 235, 140, aa))
    d.ellipse([1060, 90, 1240, 270], fill=(255, 214, 90, 255))
    for (cx, cy, s) in ((300, 250, 80), (800, 380, 70)):
        d.ellipse([cx - s, cy - s // 2, cx + s, cy + s // 2], fill=(255, 255, 255, 220))
    # pulau-pulau kecil di horizon
    for i, (x, w, h) in enumerate([(60, 180, 90), (300, 240, 130), (620, 150, 80),
                                   (850, 260, 140), (1150, 200, 100)]):
        d.pieslice([x, 1250 - h, x + w, 1250 + h // 2], 180, 360, fill=(46, 125, 50, 255))
        d.rectangle([x, 1210, x + w, 1280], fill=(46, 125, 50, 255))
    for i in range(6):
        y = 1450 + i * 140
        d.arc([80 + i * 30, y, 1320 - i * 30, y + 70], 180, 360,
              fill=(255, 255, 255, 80), width=6)
    return img

def _under_base(dark=False):
    top = (10, 60, 100) if dark else (14, 77, 122)
    bot = (4, 40, 74) if dark else (6, 58, 94)
    img = vgrad(BW, BH, [(0, top), (1, bot)])
    d = ImageDraw.Draw(img, "RGBA")
    # sinar matahari dari permukaan
    for (x0, w, a) in ((200, 130, 26), (600, 180, 20), (1000, 120, 30)):
        d.polygon([(x0, 0), (x0 + w, 0), (x0 + w + 260, BH), (x0 + 260, BH)],
                  fill=(180, 220, 255, a))
    # pasir dasar
    d.pieslice([-100, 2250, 1500, 2600], 180, 360, fill=(214, 186, 130, 255))
    return img, d

def _coral(d, x, base_y, h, col, seed):
    rnd = random.Random(seed)
    branches = [((x, base_y), (x + rnd.randint(-30, 30), base_y - h // 2)),
                ((x, base_y - h // 2), (x + rnd.randint(-90, -30), base_y - h)),
                ((x, base_y - h // 2), (x + rnd.randint(30, 90), base_y - h)),
                ((x, base_y - h // 2), (x + rnd.randint(-20, 20), base_y - h - 30))]
    for (p0, p1) in branches:
        d.line([p0, p1], fill=col, width=14)
        d.ellipse([p1[0] - 12, p1[1] - 12, p1[0] + 12, p1[1] + 12], fill=col)
    d.ellipse([x - 16, base_y - 16, x + 16, base_y + 16], fill=col)

def bg_under():
    img, d = _under_base(dark=False)
    for (x, h, col, sd) in ((150, 260, (255, 120, 150, 255), 11),
                            (420, 320, (255, 150, 80, 255), 22),
                            (1050, 280, (200, 120, 255, 255), 33),
                            (1280, 220, (255, 120, 150, 255), 44)):
        _coral(d, x, 2320, h, col, sd)
    # batu karang
    for (x, y, r) in ((700, 2340, 90), (900, 2360, 70)):
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2], fill=(90, 100, 120, 255))
    return img

def bg_under_close():
    img, d = _under_base(dark=True)
    _coral(d, 120, 2350, 240, (255, 120, 150, 255), 55)
    _coral(d, 1290, 2350, 220, (200, 120, 255, 255), 66)
    return img

def bg_manta():
    img = vgrad(BW, BH, [(0, (140, 205, 245)), (0.32, (215, 240, 250)),
                         (0.36, (60, 175, 210)), (1, (16, 105, 150))])
    d = ImageDraw.Draw(img, "RGBA")
    for rr, aa in ((150, 25), (110, 40)):
        d.ellipse([1120 - rr, 170 - rr, 1120 + rr, 170 + rr], fill=(255, 235, 140, aa))
    d.ellipse([1040, 90, 1200, 250], fill=(255, 214, 90, 255))
    for (x, w, h) in ((80, 260, 120), (1080, 220, 100)):
        d.pieslice([x, 880 - h, x + w, 880 + h // 2], 180, 360, fill=(46, 125, 50, 255))
        d.rectangle([x, 850, x + w, 900], fill=(46, 125, 50, 255))
    for i in range(4):
        y = 1150 + i * 220
        d.arc([100 + i * 40, y, 1300 - i * 40, y + 70], 180, 360,
              fill=(255, 255, 255, 70), width=6)
    return img

def bg_sunset():
    img = vgrad(BW, BH, [(0, (255, 154, 61)), (0.4, (255, 94, 98)),
                         (0.55, (123, 45, 139)), (0.62, (255, 150, 80)),
                         (0.75, (230, 90, 80)), (0.78, (240, 217, 160)),
                         (1, (226, 196, 138))])
    d = ImageDraw.Draw(img, "RGBA")
    for rr, aa in ((260, 20), (200, 35)):
        d.ellipse([700 - rr, 1050 - rr, 700 + rr, 1050 + rr], fill=(255, 220, 120, aa))
    d.ellipse([560, 910, 840, 1190], fill=(255, 196, 66, 255))
    # pantulan di laut
    for i in range(6):
        y = 1500 + i * 110
        d.line([(500 - i * 40, y), (900 + i * 40, y)], fill=(255, 220, 130, 160), width=10)
    # burung jauh
    for (bx, by, s) in ((300, 500, 26), (1050, 380, 22)):
        d.arc([bx - s, by - s // 2, bx, by + s // 2], 180, 360, fill=(40, 20, 40, 255), width=5)
        d.arc([bx, by - s // 2, bx + s, by + s // 2], 180, 360, fill=(40, 20, 40, 255), width=5)
    return img

BGS = [bg_beach(), bg_sea(), bg_under(), bg_under_close(), bg_manta(), bg_sunset()]
print("backgrounds ready", flush=True)

# ---------------- characters (flat, garis tebal) ----------------
SKIN = (245, 215, 161, 255)
HAIR = (109, 76, 65, 255)
SHIRT = (76, 175, 80, 255)
INK = (20, 24, 34, 255)

def stickman(d, cx, base_y, s=1.0, expr="normal", pose="down", t=0.0, sweat=False):
    """Berdiri. base_y = telapak kaki. s = skala (kepala r ~62*s)."""
    bob = math.sin(t * 2.2) * 3 * s
    hip_y = base_y - 190 * s + bob
    sh_y = base_y - 300 * s + bob
    # kaki (lidi)
    for dx in (-1, 1):
        d.line([(cx, hip_y), (cx + dx * 34 * s, base_y)], fill=INK, width=int(9 * s))
        d.ellipse([cx + dx * 34 * s - 14 * s, base_y - 8 * s,
                   cx + dx * 34 * s + 14 * s, base_y + 8 * s], fill=INK)
    # badan (kaus hijau)
    d.rounded_rectangle([cx - 56 * s, sh_y, cx + 56 * s, hip_y + 14 * s],
                        radius=int(26 * s), fill=SHIRT, outline=INK, width=int(5 * s))
    d.line([(cx - 56 * s, sh_y + 40 * s), (cx + 56 * s, sh_y + 40 * s)],
           fill=(255, 255, 255, 160), width=int(4 * s))
    # lengan
    sx, sy = cx - 52 * s, sh_y + 22 * s
    if pose == "point":
        d.line([(sx, sy), (cx - 110 * s, sh_y + 90 * s)], fill=INK, width=int(9 * s))
        d.line([(cx + 52 * s, sy), (cx + 150 * s, sh_y - 60 * s)], fill=INK, width=int(9 * s))
        d.ellipse([cx + 150 * s - 12 * s, sh_y - 60 * s - 12 * s,
                   cx + 150 * s + 12 * s, sh_y - 60 * s + 12 * s], fill=SKIN, outline=INK, width=int(4 * s))
    elif pose == "wave":
        wob = math.sin(t * 6) * 14 * s
        d.line([(sx, sy), (cx - 110 * s, sh_y + 90 * s)], fill=INK, width=int(9 * s))
        d.line([(cx + 52 * s, sy), (cx + 120 * s, sh_y - 150 * s + wob)], fill=INK, width=int(9 * s))
        d.ellipse([cx + 120 * s - 12 * s, sh_y - 150 * s + wob - 12 * s,
                   cx + 120 * s + 12 * s, sh_y - 150 * s + wob + 12 * s], fill=SKIN, outline=INK, width=int(4 * s))
    else:
        d.line([(sx, sy), (cx - 95 * s, hip_y + 40 * s)], fill=INK, width=int(9 * s))
        d.line([(cx + 52 * s, sy), (cx + 95 * s, hip_y + 40 * s)], fill=INK, width=int(9 * s))
    # kepala
    hx, hy, hr = cx, sh_y - 92 * s, 62 * s
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=SKIN, outline=INK, width=int(5 * s))
    d.pieslice([hx - hr, hy - hr, hx + hr, hy + hr - 10 * s], 180, 360, fill=HAIR)
    d.arc([hx - hr, hy - hr, hx + hr, hy + hr - 10 * s], 180, 360, fill=INK, width=int(4 * s))
    # mata
    if expr == "wow":
        for ex in (-24, 24):
            d.ellipse([hx + ex * s - 13 * s, hy - 22 * s, hx + ex * s + 13 * s, hy + 8 * s],
                      fill=(255, 255, 255, 255), outline=INK, width=int(3 * s))
            d.ellipse([hx + ex * s - 6 * s, hy - 12 * s, hx + ex * s + 6 * s, hy + 2 * s], fill=INK)
        d.arc([hx - 34 * s, hy - 48 * s, hx - 10 * s, hy - 28 * s], 200, 340, fill=INK, width=int(4 * s))
        d.arc([hx + 10 * s, hy - 48 * s, hx + 34 * s, hy - 28 * s], 200, 340, fill=INK, width=int(4 * s))
        d.ellipse([hx - 16 * s, hy + 22 * s, hx + 16 * s, hy + 48 * s], fill=(120, 40, 40, 255), outline=INK, width=int(3 * s))
    else:
        for ex in (-24, 24):
            d.ellipse([hx + ex * s - 12 * s, hy - 18 * s, hx + ex * s + 12 * s, hy + 6 * s],
                      fill=(255, 255, 255, 255), outline=INK, width=int(3 * s))
            d.ellipse([hx + ex * s - 5 * s, hy - 9 * s, hx + ex * s + 5 * s, hy + 1 * s], fill=INK)
        d.arc([hx - 22 * s, hy + 12 * s, hx + 22 * s, hy + 42 * s], 0, 180, fill=INK, width=int(4 * s))
    # pipi + keringat
    for bx in (-40, 40):
        d.ellipse([hx + bx * s - 10 * s, hy + 14 * s, hx + bx * s + 10 * s, hy + 26 * s],
                  fill=(255, 150, 150, 180))
    if sweat:
        d.ellipse([hx + 66 * s - 9 * s, hy - 52 * s, hx + 66 * s + 9 * s, hy - 34 * s],
                  fill=(80, 180, 255, 255))
        d.polygon([(hx + 66 * s - 8 * s, hy - 46 * s), (hx + 66 * s + 8 * s, hy - 46 * s),
                   (hx + 66 * s, hy - 66 * s)], fill=(80, 180, 255, 255))

def diver(d, cx, cy, s=1.0, t=0.0):
    """Penyelam horizontal, kepala kiri, kaki kanan + fin."""
    kick = math.sin(t * 5) * 12 * s
    # kaki + fin oranye
    for dy in (-1, 1):
        d.line([(cx + 130 * s, cy + dy * 14 * s), (cx + 215 * s, cy + dy * 30 * s + kick * dy)],
               fill=INK, width=int(9 * s))
        d.polygon([(cx + 215 * s, cy + dy * 30 * s + kick * dy),
                   (cx + 275 * s, cy + dy * 8 * s + kick * dy),
                   (cx + 275 * s, cy + dy * 52 * s + kick * dy)],
                  fill=(255, 140, 40, 255), outline=INK)
    # badan (wetsuit teal)
    d.rounded_rectangle([cx - 140 * s, cy - 42 * s, cx + 140 * s, cy + 42 * s],
                        radius=int(30 * s), fill=(38, 166, 154, 255), outline=INK, width=int(5 * s))
    d.line([(cx - 60 * s, cy - 42 * s), (cx - 60 * s, cy + 42 * s)], fill=(255, 255, 255, 160), width=int(4 * s))
    # lengan ke depan
    for dy in (-1, 1):
        d.line([(cx - 130 * s, cy + dy * 20 * s), (cx - 215 * s, cy + dy * 34 * s + math.sin(t * 3 + dy) * 8 * s)],
               fill=INK, width=int(9 * s))
    # kepala + masker + snorkel
    hx, hy, hr = cx - 185 * s, cy, 58 * s
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=SKIN, outline=INK, width=int(5 * s))
    d.pieslice([hx - hr, hy - hr, hx + hr, hy + hr - 10 * s], 180, 360, fill=HAIR)
    d.rounded_rectangle([hx - 52 * s, hy - 24 * s, hx + 52 * s, hy + 14 * s],
                        radius=int(14 * s), fill=(40, 140, 220, 255), outline=INK, width=int(4 * s))
    for ex in (-24, 24):
        d.ellipse([hx + ex * s - 10 * s, hy - 14 * s, hx + ex * s + 10 * s, hy + 6 * s],
                  fill=(255, 255, 255, 255))
        d.ellipse([hx + ex * s - 5 * s, hy - 9 * s, hx + ex * s + 5 * s, hy + 1 * s], fill=INK)
    d.line([(hx + 40 * s, hy - 20 * s), (hx + 40 * s, hy - 95 * s), (hx + 70 * s, hy - 95 * s)],
           fill=(60, 90, 120, 255), width=int(8 * s))
    d.rectangle([hx + 58 * s, hy - 108 * s, hx + 82 * s, hy - 82 * s], fill=(255, 200, 60, 255), outline=INK, width=int(3 * s))
    # gelembung
    for i in range(4):
        ph = (t * 0.7 + i * 0.25) % 1.0
        bx = hx + 30 * s + math.sin(ph * 9 + i) * 18
        by = hy - 110 * s - ph * 260
        r = 7 + ph * 12
        d.ellipse([bx - r, by - r, bx + r, by + r], outline=(255, 255, 255, 200), width=3)

def fish(d, x, y, s, col, facing=1):
    d.polygon([(x - facing * 26 * s, y), (x - facing * 48 * s, y - 16 * s),
               (x - facing * 48 * s, y + 16 * s)], fill=col)
    d.ellipse([x - 26 * s, y - 14 * s, x + 26 * s, y + 14 * s], fill=col, outline=INK, width=int(3 * s))
    d.ellipse([x + facing * 12 * s - 4 * s, y - 5 * s, x + facing * 12 * s + 4 * s, y + 3 * s], fill=INK)

def manta(d, cx, cy, s, flap):
    wy = 62 * s * math.sin(flap)
    # sayap
    d.polygon([(cx - 40 * s, cy), (cx - 270 * s, cy - 90 * s - wy), (cx - 240 * s, cy + 40 * s)],
              fill=(38, 50, 56, 255), outline=INK)
    d.polygon([(cx + 40 * s, cy), (cx + 270 * s, cy - 90 * s - wy), (cx + 240 * s, cy + 40 * s)],
              fill=(38, 50, 56, 255), outline=INK)
    d.ellipse([cx - 90 * s, cy - 34 * s, cx + 90 * s, cy + 34 * s], fill=(55, 71, 79, 255), outline=INK, width=int(4 * s))
    for (sx, sy, sr) in ((-40, -8, 7), (10, 10, 6), (45, -14, 5), (-70, 8, 5)):
        d.ellipse([cx + sx * s - sr, cy + sy * s - sr, cx + sx * s + sr, cy + sy * s + sr],
                  fill=(255, 255, 255, 220))
    d.line([(cx + 85 * s, cy), (cx + 330 * s, cy + 26 * s)], fill=INK, width=int(6 * s))

def dugong(d, cx, cy, s, t):
    bob = math.sin(t * 1.5) * 8
    d.ellipse([cx - 130 * s, cy - 46 * s + bob, cx + 130 * s, cy + 46 * s + bob],
              fill=(140, 150, 160, 255), outline=INK, width=int(4 * s))
    d.ellipse([cx - 150 * s, cy - 30 * s + bob, cx - 90 * s, cy + 30 * s + bob],
              fill=(140, 150, 160, 255), outline=INK, width=int(4 * s))
    d.polygon([(cx + 120 * s, cy + bob), (cx + 200 * s, cy - 34 * s + bob), (cx + 200 * s, cy + 34 * s + bob)],
              fill=(140, 150, 160, 255), outline=INK)
    d.ellipse([cx - 138 * s, cy - 12 * s + bob, cx - 126 * s, cy + bob], fill=INK)

def bird(d, x, y, s, t):
    flap = math.sin(t * 8) * 16 * s
    d.ellipse([x - 26 * s, y - 14 * s, x + 26 * s, y + 14 * s], fill=(220, 60, 50, 255), outline=INK, width=int(3 * s))
    d.ellipse([x + 22 * s - 10 * s, y - 16 * s, x + 22 * s + 10 * s, y + 4 * s],
              fill=(220, 60, 50, 255), outline=INK, width=int(3 * s))
    d.polygon([(x + 30 * s, y - 8 * s), (x + 52 * s, y - 4 * s), (x + 30 * s, y + 2 * s)],
              fill=(255, 180, 40, 255))
    d.arc([x - 44 * s, y - 30 * s - flap, x - 6 * s, y + 10 * s], 180, 360, fill=INK, width=int(4 * s))
    d.arc([x + 6 * s, y - 30 * s + flap, x + 44 * s, y + 10 * s], 180, 360, fill=INK, width=int(4 * s))
    for i in range(3):
        d.line([(x - 24 * s, y + 10 * s + i * 6 * s), (x - 60 * s - i * 8 * s, y + 34 * s + i * 10 * s)],
               fill=(40, 180, 120, 255), width=int(5 * s))

def boat(d, cx, water_y, s, t, rider=None):
    bob = math.sin(t * 1.8) * 8
    wy = water_y + bob
    d.polygon([(cx - 190 * s, wy), (cx + 190 * s, wy), (cx + 140 * s, wy + 70 * s),
               (cx - 140 * s, wy + 70 * s)], fill=(160, 110, 60, 255), outline=INK)
    d.line([(cx, wy - 150 * s), (cx, wy)], fill=INK, width=int(7 * s))
    d.polygon([(cx + 6 * s, wy - 140 * s), (cx + 6 * s, wy - 16 * s), (cx + 130 * s, wy - 16 * s)],
              fill=(255, 255, 255, 255), outline=INK)
    if rider:
        rider(d, cx - 40 * s, wy + 4 * s, 0.85, t)

# ---------------- subtitle kata-per-kata ----------------
def _wrap(d, words, fnt, maxw):
    lines, cur_line = [], []
    for w in words:
        trial = cur_line + [w]
        tw = d.textlength(" ".join(trial), font=fnt)
        if tw > maxw and cur_line:
            lines.append(cur_line)
            cur_line = [w]
        else:
            cur_line = trial
    if cur_line:
        lines.append(cur_line)
    return lines

def draw_subtitle(d, words, t_scene, scene_dur):
    n = len(words)
    cur = min(n - 1, int(t_scene / scene_dur * n)) if n else 0
    size, lh, y0 = 40, 58, 1640
    lines = _wrap(d, words, F(size), 1000)
    if len(lines) > 3:  # adegan kata banyak: font kecil + mulai lebih tinggi
        size, lh, y0 = 36, 52, 1590
        lines = _wrap(d, words, F(size), 1000)
    fnt = F(size)
    y = y0
    idx = 0
    for line in lines:
        total = d.textlength(" ".join(line), font=fnt)
        x = (W - total) / 2
        for w in line:
            fill = (255, 225, 77, 255) if idx == cur else (255, 255, 255, 255)
            d.text((x, y), w, font=fnt, fill=fill, stroke_width=4, stroke_fill=(0, 0, 0, 255))
            x += d.textlength(w + " ", font=fnt)
            idx += 1
        y += lh

# ---------------- scenes ----------------
FISH_COLS = [(255, 140, 60, 255), (255, 210, 60, 255), (80, 200, 255, 255),
             (255, 110, 150, 255), (120, 230, 150, 255)]

def big_diver_head(d, cx, cy, s, t):
    hr = 150 * s
    d.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], fill=SKIN, outline=INK, width=int(6 * s))
    d.pieslice([cx - hr, cy - hr, cx + hr, cy + hr - 16 * s], 180, 360, fill=HAIR)
    # masker
    d.rounded_rectangle([cx - 128 * s, cy - 46 * s, cx + 128 * s, cy + 26 * s],
                        radius=int(30 * s), fill=(40, 140, 220, 255), outline=INK, width=int(5 * s))
    for ex in (-58, 58):
        d.ellipse([cx + ex * s - 26 * s, cy - 30 * s, cx + ex * s + 26 * s, cy + 12 * s],
                  fill=(255, 255, 255, 255), outline=INK, width=int(3 * s))
        d.ellipse([cx + ex * s - 12 * s, cy - 18 * s, cx + ex * s + 12 * s, cy + 2 * s], fill=INK)
    d.ellipse([cx - 34 * s, cy + 52 * s, cx + 34 * s, cy + 96 * s], fill=(120, 40, 40, 255), outline=INK, width=int(4 * s))
    # snorkel
    d.line([(cx + 110 * s, cy - 40 * s), (cx + 110 * s, cy - 230 * s), (cx + 165 * s, cy - 230 * s)],
           fill=(60, 90, 120, 255), width=int(12 * s))
    d.rectangle([cx + 145 * s, cy - 258 * s, cx + 185 * s, cy - 202 * s],
                fill=(255, 200, 60, 255), outline=INK, width=int(4 * s))
    # gelembung
    for i in range(5):
        ph = (t * 0.6 + i * 0.2) % 1.0
        bx = cx + 120 * s + math.sin(ph * 8 + i) * 26
        by = cy - 240 * s - ph * 420
        r = 10 + ph * 18
        d.ellipse([bx - r, by - r, bx + r, by + r], outline=(255, 255, 255, 200), width=4)

def scene_frame(si, fsc):
    t = fsc / FPS
    scene_dur = SCENE_FRAMES / FPS
    zoom = 1.0 + (0.25 if si == 3 else 0.08) * (fsc / SCENE_FRAMES)
    ax, ay = (0.5, 0.45) if si == 3 else (0.5, 0.5)
    cw, ch = BW / zoom, BH / zoom
    x0 = min(max(ax * BW - cw / 2, 0), BW - cw)
    y0 = min(max(ay * BH - ch / 2, 0), BH - ch)
    bg = BGS[si].crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    frame = bg.convert("RGBA")
    d = ImageDraw.Draw(frame, "RGBA")

    if si == 0:
        stickman(d, 540, 1520, 1.0, "wow" if fsc < 150 else "normal", "point", t)
        if fsc < 75:
            sc = pop_scale(fsc)
            txt_c(d, 540, 300, "KAMU HARUS TAU", F(int(76 * sc)), (255, 225, 77, 255), stroke=6)
    elif si == 1:
        rider = lambda dd, cx, by, s, tt: stickman(dd, cx, by, s, "normal", "point", tt)
        boat(d, 540, 1380, 1.0, t, rider=rider)
        if fsc >= 60:
            pill(d, 540, 420, "1.500+ PULAU", 46, pop_scale(fsc - 60))
    elif si == 2:
        dx = 250 + 500 * (fsc / SCENE_FRAMES)
        for i in range(8):
            fx = ((i * 190 + fsc * (2 + i * 0.35)) % 1400) - 160
            fy = 700 + i * 130
            fish(d, fx, fy, 0.8, FISH_COLS[i % len(FISH_COLS)], facing=1)
        diver(d, dx, 1150, 1.0, t)
        if fsc >= 60:
            pill(d, 540, 420, "75% KARANG DUNIA", 46, pop_scale(fsc - 60))
    elif si == 3:
        for i in range(6):
            fx = ((i * 230 + fsc * 4) % 1300) - 120
            fish(d, fx, 620 + i * 120, 0.7, (30, 70, 110, 255), facing=1)
        big_diver_head(d, 540, 980, 1.0, t)
        if fsc >= 60:
            n = int(374 * min(1.0, (fsc - 60) / 90))
            txt_c(d, 540, 330, str(n), F(120), (255, 225, 77, 255), stroke=6)
            txt_c(d, 540, 500, "JENIS IKAN • 1X MENYELAM", F(38), (255, 255, 255, 255), stroke=4)
    elif si == 4:
        mx = -300 + 1700 * (fsc / SCENE_FRAMES)
        manta(d, mx, 640, 1.0, t * 4)
        bx = 900 - 700 * (fsc / SCENE_FRAMES)
        bird(d, bx, 300, 1.0, t)
        rider = lambda dd, cx, by, s, tt: stickman(dd, cx, by, s, "wow", "down", tt, sweat=True)
        boat(d, 540, 1420, 1.0, t, rider=rider)
        dugong(d, 260, 1790, 0.8, t)
        if fsc >= 60:
            pill(d, 540, 420, "MANTA • DUYUNG • CENDRAWASIH", 40, pop_scale(fsc - 60))
    else:
        stickman(d, 540, 1520, 1.0, "normal", "wave", t)
        if fsc >= 60:
            pill(d, 540, 420, "Follow dulu!", 52, pop_scale(fsc - 60))

    draw_subtitle(d, WORDS[si], t, scene_dur)
    return frame.convert("RGB")

def main():
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
           "-i", NARR, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-threads", "1", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "128k", "-shortest", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    total = N_SCENES * SCENE_FRAMES
    n = 0
    for si in range(N_SCENES):
        for fsc in range(SCENE_FRAMES):
            fr = scene_frame(si, fsc)
            p.stdin.write(fr.tobytes())
            n += 1
            if n % 300 == 0:
                print(f"frame {n}/{total}", flush=True)
    p.stdin.close()
    rc = p.wait()
    print("ffmpeg rc", rc, "->", OUT, flush=True)

if __name__ == "__main__":
    main()
