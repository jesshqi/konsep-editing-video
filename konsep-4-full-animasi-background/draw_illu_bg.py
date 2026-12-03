#!/usr/bin/env python3
"""Latar ILUSTRASI DATAR (kartun vector 2D, digambar sendiri) untuk video
KONSEP 4 — Full Animasi Background.

DEFINISI RESMI KONSEP 4 (bos, 3 Des 2026): latar WAJIB full ilustrasi /
animasi — digambar sendiri (prosedural seperti modul ini, atau FLUX gaya
ilustrasi), beda tiap adegan dan tiap video mengikuti tema/topik.
JANGAN fotorealistis, JANGAN foto — kelihatan seperti foto dari Google
dan rawan klaim copyright.

Modul ini berisi PRIMITIF gambar reusable (langit, matahari, awan,
bangunan, kubah, tembok, orang, ...) + CONTOH LENGKAP 5 adegan Vatikan
(video referensi pertama gaya ini) + adegan generik fallback.

CARA PAKAI untuk topik baru (pilih salah satu):
  A. Salin file ini, tulis fungsi scene_<topik>_<n>(d) sendiri dari
     primitif di bawah, daftarkan ke daftar SCENES, jalankan:
         python3 draw_illu_bg.py            # -> illu-scene1..5.jpg
  B. Import primitifnya dari renderer lain:
         from draw_illu_bg import canvas, sky_bands, sun, cloud, dome
  C. (Cadangan) Generate latar pakai FLUX dengan prompt WAJIB gaya
     "flat 2D vector illustration, cartoon style, bold simple shapes,
     no photorealism, not a photo" — simpan sebagai scene1..5.jpg.
     Kuota FLUX gratis Cloudflare: 10.000 neurons/hari, reset 00:00 UTC
     (= 07:00 WIB). Kalau habis, kembali ke cara A/B.

Semua gambar 1080x1920. Bentuk sederhana, warna cerah, outline gelap —
jelas DIGAMBAR, bukan foto.
"""
import math
from PIL import Image, ImageDraw

W, H = 1080, 1920
OUT = (30, 30, 40)          # warna outline gelap standar

# ---------------------------------------------------------------- primitives
def canvas():
    """Kanvas kosong 1080x1920. Kembalikan (img, None) seperti pola lama."""
    return Image.new("RGB", (W, H)), None

def sky_bands(d, cols):
    """Langit gradasi kasar dari daftar warna (atas -> bawah)."""
    n = len(cols)
    for i, c in enumerate(cols):
        d.rectangle([0, i * H // n, W, (i + 1) * H // n], fill=c)

def sun(d, cx, cy, r, col=(255, 210, 90)):
    """Matahari + 12 sinar."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col,
              outline=(230, 150, 40), width=5)
    for k in range(12):
        ang = math.radians(k * 30)
        x1 = cx + int((r + 12) * math.cos(ang)); y1 = cy + int((r + 12) * math.sin(ang))
        x2 = cx + int((r + 48) * math.cos(ang)); y2 = cy + int((r + 48) * math.sin(ang))
        d.line([x1, y1, x2, y2], fill=(255, 210, 90), width=10)

def moon(d, cx, cy, r, col=(250, 240, 200)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col,
              outline=(200, 190, 160), width=5)
    d.ellipse([cx - r // 2, cy - r // 3, cx - r // 5, cy], fill=(220, 210, 175))
    d.ellipse([cx + r // 5, cy + r // 4, cx + r // 2, cy + r // 2], fill=(220, 210, 175))

def stars(d, pts):
    """Bintang kecil: pts = [(x, y, r), ...]."""
    for (x, y, r) in pts:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 220, 120))

def cloud(d, x, y, s, col=(255, 255, 255)):
    d.ellipse([x, y, x + int(160 * s), y + int(70 * s)], fill=col)
    d.ellipse([x + int(30 * s), y - int(40 * s), x + int(130 * s), y + int(40 * s)], fill=col)
    d.ellipse([x + int(90 * s), y - int(20 * s), x + int(200 * s), y + int(60 * s)], fill=col)

def bird(d, x, y, s=1):
    d.arc([x - 22 * s, y - 14 * s, x, y + 14 * s], 200, 340, fill=OUT, width=5)
    d.arc([x, y - 14 * s, x + 22 * s, y + 14 * s], 200, 340, fill=OUT, width=5)

def ground(d, y0, col):
    """Tanah / lantai dari y0 sampai bawah frame."""
    d.rectangle([0, y0, W, H], fill=col)

def hills(d, y0, col, amp=120):
    """Bukit bergelombang sederhana (dua lapis)."""
    pts = [(0, y0)]
    for x in range(0, W + 1, 90):
        pts.append((x, y0 - int(amp * (0.5 + 0.5 * math.sin(x / 180.0)))))
    pts += [(W, H), (0, H)]
    d.polygon(pts, fill=col, outline=(30, 60, 40), width=4)

def cypress(d, x, base, h, w=70):
    d.polygon([(x - w // 2, base), (x - w // 2 + 12, base - h),
               (x + w // 2 - 12, base - h), (x + w // 2, base)],
              fill=(38, 105, 58), outline=(20, 60, 32), width=4)
    d.ellipse([x - w // 2, base - h - 26, x + w // 2, base - h + 26],
              fill=(38, 105, 58), outline=(20, 60, 32), width=4)
    d.rectangle([x - 8, base - 14, x + 8, base], fill=(110, 80, 50))

def dome(d, cx, base, w, h, body=(168, 188, 205), rib=(120, 145, 165)):
    """Kubah setengah lingkaran + lentera + salib + drum penghubung ke
    bawah, supaya kubah DUDUK di bangunan, tidak melayang."""
    d.pieslice([cx - w // 2, base - h, cx + w // 2, base + h // 3], 180, 360,
               fill=body, outline=(60, 80, 100), width=5)
    d.rectangle([cx - w // 2 + 40, base - h // 3, cx + w // 2 - 40, base],
                fill=body, outline=(60, 80, 100), width=4)
    for k in (-2, -1, 0, 1, 2):
        d.arc([cx - w // 2, base - h, cx + w // 2, base + h // 3], 180, 360,
              fill=rib, width=4)
    d.rectangle([cx - 26, base - h - 52, cx + 26, base - h + 6],
                fill=body, outline=(60, 80, 100), width=4)
    d.ellipse([cx - 34, base - h - 74, cx + 34, base - h - 40],
              fill=body, outline=(60, 80, 100), width=4)
    d.line([cx, base - h - 118, cx, base - h - 74], fill=(60, 80, 100), width=6)
    d.line([cx - 18, base - h - 100, cx + 18, base - h - 100], fill=(60, 80, 100), width=6)

def rooftop_row(d, y0, h, cols):
    """Baris atap rumah (kota jauh)."""
    x = -20
    i = 0
    while x < W + 20:
        w = 190 + (i % 3) * 40
        c = cols[i % len(cols)]
        d.rectangle([x, y0, x + w, y0 + h], fill=c, outline=(120, 70, 40), width=4)
        d.polygon([(x - 8, y0), (x + w // 2, y0 - 55), (x + w + 8, y0)],
                  fill=(190, 90, 55), outline=(120, 70, 40), width=4)
        for wx in range(3):
            d.rectangle([x + 30 + wx * 55, y0 + 45, x + 62 + wx * 55, y0 + 95],
                        fill=(60, 60, 80), outline=(40, 40, 60), width=3)
        x += w + 14
        i += 1

def wall_bricks(d, x0, y0, x1, y1, fill=(190, 160, 120), line=(110, 85, 55)):
    """Tembok bata besar + gigi tembok di atasnya."""
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=line, width=5)
    for row in range((y1 - y0) // 95 + 1):
        y = y0 + 20 + row * 95
        off = 60 if row % 2 else 0
        for x in range(x0 - 60 + off, x1 + 60, 180):
            d.rectangle([x, y, x + 170, y + 85], outline=(120, 95, 60), width=4)
    for x in range(x0, x1 + 1, 120):
        d.rectangle([x, y0 - 60, x + 70, y0], fill=fill, outline=line, width=4)

def cobble_ground(d, y0, base=(200, 185, 160), line=(150, 135, 115)):
    """Jalan berbatu (pola elips berbaris)."""
    d.polygon([(0, y0), (W, y0), (W, H), (0, H)], fill=base)
    for r in range(6):
        y = y0 + 20 + r * 85
        for x in range(-40, W + 40, 120):
            d.ellipse([x + (30 if r % 2 else 0), y,
                       x + 90 + (30 if r % 2 else 0), y + 55],
                      outline=line, width=3)

def colonnade(d, y0, y1):
    """Baris kolom (serambi) + balok atas."""
    d.rectangle([0, y0, W, y0 + 60], fill=(235, 220, 185),
                outline=(150, 120, 80), width=4)
    for x in range(20, W, 130):
        d.rectangle([x, y0 + 60, x + 46, y1], fill=(250, 240, 215),
                    outline=(150, 120, 80), width=4)
        d.rectangle([x - 8, y0 + 60, x + 54, y0 + 88], fill=(250, 240, 215),
                    outline=(150, 120, 80), width=4)
        d.rectangle([x - 8, y1 - 28, x + 54, y1], fill=(250, 240, 215),
                    outline=(150, 120, 80), width=4)

def person(d, x, base, s=1.0, shirt=(220, 60, 50), skin=(245, 210, 170)):
    """Sosok orang sederhana (kepala + badan + kaki)."""
    w = int(70 * s)
    top = base - int(270 * s)
    bot = base - int(60 * s)
    d.rectangle([x - w // 2, top, x + w // 2, bot], fill=shirt,
                outline=(40, 40, 60), width=4)
    d.rectangle([x - int(28 * s), bot, x - int(4 * s), base],
                fill=(40, 40, 70), outline=(30, 30, 50), width=3)
    d.rectangle([x + int(4 * s), bot, x + int(28 * s), base],
                fill=(40, 40, 70), outline=(30, 30, 50), width=3)
    d.ellipse([x - int(34 * s), top - int(70 * s), x + int(34 * s), top],
              fill=skin, outline=(40, 40, 60), width=4)

def guard(d, x, base, s=1.0):
    """Garda Swiss: seragam garis merah-kuning-biru + topi merah + tombak."""
    w = int(70 * s)
    top = base - int(270 * s)
    bot = base - int(60 * s)
    d.rectangle([x - w // 2, top, x + w // 2, bot], fill=(220, 60, 50),
                outline=(40, 40, 60), width=4)
    d.polygon([(x - w // 2, top), (x - w // 6, top), (x - w // 6, bot),
               (x - w // 2, bot)], fill=(255, 200, 60))
    d.polygon([(x + w // 6, top), (x + w // 2, top), (x + w // 2, bot),
               (x + w // 6, bot)], fill=(50, 90, 200))
    d.rectangle([x - int(28 * s), bot, x - int(4 * s), base], fill=(40, 40, 70),
                outline=(30, 30, 50), width=3)
    d.rectangle([x + int(4 * s), bot, x + int(28 * s), base], fill=(40, 40, 70),
                outline=(30, 30, 50), width=3)
    d.ellipse([x - int(34 * s), top - int(70 * s), x + int(34 * s), top],
              fill=(245, 210, 170), outline=(40, 40, 60), width=4)
    d.polygon([(x - int(34 * s), top - int(30 * s)), (x, top - int(110 * s)),
               (x + int(34 * s), top - int(30 * s))],
              fill=(220, 60, 50), outline=(40, 40, 60), width=4)
    d.ellipse([x - int(14 * s), top - int(126 * s), x + int(14 * s), top - int(98 * s)],
              fill=(220, 60, 50))
    d.line([x + int(60 * s), top - int(40 * s), x + int(60 * s), base - int(320 * s)],
           fill=(60, 45, 30), width=8)

def building(d, x0, y0, x1, y1, fill, roof=None, windows=3,
             win_col=(90, 110, 130), line=(150, 120, 80)):
    """Gedung kotak + atap segitiga (opsional) + jendela."""
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=line, width=5)
    if roof:
        d.polygon([(x0 - 20, y0), ((x0 + x1) // 2, y0 - 90), (x1 + 20, y0)],
                  fill=roof, outline=line, width=5)
    w = (x1 - x0) // (windows + 1)
    for k in range(windows):
        wx = x0 + w * (k + 1) - 30
        d.rectangle([wx, y0 + 70, wx + 60, y0 + 190], fill=win_col,
                    outline=(60, 80, 100), width=4)

def fresco_panel(d, x0, y0, w, h, robe, skin=(245, 210, 170)):
    """Panel fresko: bingkai emas + sosok berjubah tangan terulur."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(250, 235, 200),
                outline=(255, 200, 90), width=8)
    cx = x0 + w // 2
    d.polygon([(cx - 70, y0 + h - 20), (cx - 40, y0 + 90), (cx + 40, y0 + 90),
               (cx + 70, y0 + h - 20)], fill=robe, outline=(60, 40, 30), width=4)
    d.ellipse([cx - 42, y0 + 30, cx + 42, y0 + 114], fill=skin,
              outline=(60, 40, 30), width=4)
    d.pieslice([cx - 46, y0 + 10, cx + 46, y0 + 80], 180, 360, fill=(120, 80, 40))
    d.line([cx + 40, y0 + 150, cx + 110, y0 + 120], fill=skin, width=14)
    d.ellipse([cx + 100, y0 + 108, cx + 128, y0 + 136], fill=skin,
              outline=(60, 40, 30), width=3)

# ---------------------------------------------------------------- contoh: Vatikan
def scene_vatikan_1(d):
    """S1: udara Vatikan + kubah Santo Petrus di tengah Roma."""
    sky_bands(d, [(135, 200, 235), (170, 215, 240), (250, 220, 160)])
    sun(d, 880, 480, 95)
    cloud(d, 80, 300, 1.1); cloud(d, 620, 520, 0.8); cloud(d, 60, 700, 0.7)
    bird(d, 300, 240); bird(d, 420, 300, 0.8); bird(d, 620, 210, 0.7)
    rooftop_row(d, 980, 180, [(235, 170, 120), (225, 150, 105), (245, 190, 140)])
    d.rectangle([0, 1150, W, 1420], fill=(240, 225, 190), outline=(150, 120, 80), width=5)
    for x in range(0, W + 1, 90):
        d.rectangle([x, 1150, x + 46, 1196], fill=(240, 225, 190), outline=(150, 120, 80), width=4)
    dome(d, 540, 1180, 520, 330)
    d.rectangle([200, 1180, 880, 1420], fill=(245, 235, 210), outline=(150, 120, 80), width=5)
    for x in (300, 470, 640):
        d.rectangle([x, 1240, x + 60, 1420], fill=(90, 110, 130), outline=(60, 80, 100), width=4)
        d.pieslice([x, 1210, x + 60, 1270], 180, 360, fill=(90, 110, 130), outline=(60, 80, 100), width=4)
    cypress(d, 120, 1420, 260); cypress(d, 980, 1420, 220)
    ground(d, 1420, (120, 170, 110))
    d.rectangle([380, 1420, 700, H], fill=(220, 205, 170), outline=(150, 120, 80), width=4)

def scene_vatikan_2(d):
    """S2: tembok Vatikan + jalan berbatu. Tanpa matahari latar — adegan
    sudah punya animasi sun_sweep + jam di renderer."""
    sky_bands(d, [(120, 190, 235), (175, 215, 245), (255, 225, 170)])
    cloud(d, 560, 260, 1.0); cloud(d, 120, 520, 0.7)
    bird(d, 700, 220); bird(d, 820, 280, 0.8)
    wall_bricks(d, 0, 620, W, 1400)
    d.rectangle([430, 1080, 650, 1400], fill=(90, 70, 50), outline=(60, 45, 30), width=5)
    d.pieslice([430, 990, 650, 1170], 180, 360, fill=(90, 70, 50), outline=(60, 45, 30), width=5)
    cypress(d, 950, 1400, 300); cypress(d, 90, 1400, 240)
    cobble_ground(d, 1400)

def scene_vatikan_3(d):
    """S3: Garda Swiss di Lapangan Santo Petrus (basilika + kolonade)."""
    sky_bands(d, [(130, 195, 240), (180, 220, 245), (255, 228, 175)])
    sun(d, 60, 300, 60)
    cloud(d, 90, 280, 1.0); cloud(d, 600, 470, 0.7)
    bird(d, 250, 220); bird(d, 380, 280, 0.8)
    d.rectangle([140, 900, 940, 1180], fill=(245, 235, 210), outline=(150, 120, 80), width=5)
    dome(d, 540, 920, 460, 300)
    for x in (250, 420, 620, 770):
        d.rectangle([x, 1000, x + 50, 1180], fill=(90, 110, 130), outline=(60, 80, 100), width=4)
    colonnade(d, 1180, 1480)
    ground(d, 1480, (205, 190, 165))
    d.polygon([(520, 1480), (540, 1280), (560, 1480)], fill=(220, 210, 190),
              outline=(150, 120, 80), width=4)
    d.ellipse([528, 1252, 552, 1280], fill=(255, 210, 90), outline=(180, 130, 40), width=4)
    guard(d, 300, 1760, 1.0); guard(d, 540, 1780, 1.1); guard(d, 790, 1760, 1.0)

def scene_vatikan_4(d):
    """S4: stasiun kereta mini + kantor pos kuning."""
    sky_bands(d, [(125, 195, 240), (180, 220, 245), (255, 228, 175)])
    sun(d, 950, 300, 90)
    cloud(d, 600, 300, 1.0); cloud(d, 150, 480, 0.7)
    bird(d, 700, 220)
    dome(d, 900, 980, 300, 190)
    building(d, 80, 900, 620, 1380, (255, 205, 60), roof=(200, 70, 50))
    d.ellipse([310, 760, 390, 840], fill=(255, 240, 180), outline=(150, 100, 20), width=4)
    d.rectangle([270, 1180, 430, 1380], fill=(140, 70, 40), outline=(90, 45, 20), width=4)
    d.rectangle([300, 1210, 400, 1290], fill=(255, 240, 180), outline=(90, 45, 20), width=3)
    d.line([700, 700, 700, 1380], fill=(80, 80, 80), width=8)
    d.polygon([(700, 700), (860, 745), (700, 790)], fill=(220, 60, 50),
              outline=(120, 30, 30), width=4)
    d.ellipse([710, 730, 740, 760], fill=(255, 255, 255))
    ground(d, 1380, (215, 200, 175))
    d.rectangle([0, 1560, W, 1660], fill=(190, 175, 150), outline=(140, 125, 100), width=4)
    for y in (1720, 1800):
        d.line([0, y, W, y], fill=(90, 90, 95), width=10)
    for x in range(0, W + 1, 110):
        d.line([x, 1700, x, 1830], fill=(120, 100, 80), width=12)
    cypress(d, 980, 1560, 200)

def scene_vatikan_5(d):
    """S5: langit-langit Kapel Sistina (biru gelap berbintang + panel fresko)."""
    d.rectangle([0, 0, W, H], fill=(35, 55, 110))
    stars(d, [(120, 200, 6), (300, 120, 5), (520, 260, 6), (760, 150, 5),
              (950, 300, 6), (200, 480, 5), (880, 520, 6), (60, 700, 5),
              (1020, 700, 5), (420, 620, 5), (640, 700, 5), (180, 900, 5),
              (900, 900, 5)])
    d.arc([-260, 120, W + 260, 1500], 180, 360, fill=(255, 200, 90), width=14)
    d.arc([-160, 220, W + 160, 1400], 180, 360, fill=(255, 200, 90), width=10)
    fresco_panel(d, 90, 620, 260, 420, (200, 90, 70))
    fresco_panel(d, 410, 560, 260, 460, (90, 120, 190))
    fresco_panel(d, 730, 620, 260, 420, (80, 150, 100))
    for x in range(60, W, 120):
        d.ellipse([x, 1560, x + 60, 1620], fill=(255, 200, 90),
                  outline=(180, 130, 40), width=4)
    d.rectangle([0, 1680, W, H], fill=(25, 40, 85))
    for x in range(40, W, 140):
        d.polygon([(x, 1760), (x + 30, 1720), (x + 60, 1760)], fill=(255, 200, 90))

SCENES_VATIKAN = [scene_vatikan_1, scene_vatikan_2, scene_vatikan_3,
                  scene_vatikan_4, scene_vatikan_5]

# ---------------------------------------------------------------- adegan generik
def generic_scene(d, i):
    """Fallback bila topik belum digambar: 5 latar ilustrasi SEDERHANA tapi
    jelas BERBEDA tiap adegan (bukan gradasi polos). Ganti dengan gambar
    topik sendiri sebelum render final."""
    if i == 0:      # bukit + matahari terbit
        sky_bands(d, [(255, 200, 120), (255, 170, 100), (255, 220, 160)])
        sun(d, 540, 500, 130)
        cloud(d, 100, 300, 1.0); cloud(d, 650, 420, 0.8)
        bird(d, 300, 260); bird(d, 420, 320, 0.8)
        hills(d, 1150, (120, 170, 110))
        hills(d, 1350, (80, 140, 90))
        ground(d, 1500, (90, 150, 100))
    elif i == 1:    # laut + perahu
        sky_bands(d, [(140, 200, 240), (180, 220, 245), (255, 230, 180)])
        sun(d, 880, 420, 90)
        cloud(d, 120, 300, 1.0); cloud(d, 600, 500, 0.7)
        bird(d, 300, 240); bird(d, 430, 300, 0.8)
        d.rectangle([0, 1000, W, H], fill=(60, 140, 200))
        for y in (1150, 1350, 1550, 1750):
            d.arc([-100, y, W + 100, y + 90], 0, 180, fill=(255, 255, 255, 180), width=6)
        d.polygon([(420, 1000), (420, 700), (640, 1000)], fill=(255, 255, 255),
                  outline=(60, 60, 80), width=4)
        d.polygon([(380, 1000), (700, 1000), (660, 1120), (420, 1120)],
                  fill=(200, 90, 60), outline=(120, 50, 30), width=4)
        d.line([420, 660, 420, 1000], fill=(80, 60, 40), width=8)
    elif i == 2:    # hutan
        sky_bands(d, [(150, 210, 160), (190, 230, 180), (240, 245, 210)])
        sun(d, 200, 350, 80)
        cloud(d, 600, 280, 1.0)
        for x in (120, 320, 520, 720, 920):
            cypress(d, x, 1500, 420 + (x % 3) * 60)
        ground(d, 1500, (110, 160, 100))
        d.rectangle([420, 1500, 660, H], fill=(200, 180, 140), outline=(150, 120, 80), width=4)
    elif i == 3:    # gurun malam + bulan
        d.rectangle([0, 0, W, H], fill=(30, 40, 90))
        stars(d, [(120, 200, 6), (300, 120, 5), (520, 260, 6), (760, 150, 5),
                  (950, 300, 6), (200, 480, 5), (880, 520, 6)])
        moon(d, 830, 400, 110)
        d.polygon([(0, 1300), (300, 950), (600, 1300)], fill=(230, 200, 150),
                  outline=(180, 150, 100), width=4)
        d.polygon([(400, 1300), (750, 850), (1080, 1300)], fill=(210, 180, 130),
                  outline=(170, 140, 90), width=4)
        ground(d, 1300, (200, 170, 120))
    else:           # pegunungan bersalju
        sky_bands(d, [(160, 200, 240), (200, 225, 245), (255, 240, 220)])
        sun(d, 880, 380, 85)
        cloud(d, 100, 320, 0.9); cloud(d, 600, 480, 0.7)
        d.polygon([(0, 1400), (280, 800), (560, 1400)], fill=(180, 200, 225),
                  outline=(120, 140, 170), width=4)
        d.polygon([(200, 940), (280, 800), (360, 940)], fill=(255, 255, 255))
        d.polygon([(480, 1400), (800, 700), (1080, 1400)], fill=(150, 175, 205),
                  outline=(110, 130, 160), width=4)
        d.polygon([(720, 850), (800, 700), (880, 850)], fill=(255, 255, 255))
        ground(d, 1400, (235, 240, 245))

# ---------------------------------------------------------------- util
def draw_scenes(scenes, prefix="illu-scene", outdir="."):
    """Gambar daftar fungsi adegan -> {prefix}1..N.jpg di outdir."""
    import os
    for i, fn in enumerate(scenes):
        img, _ = canvas()
        d = ImageDraw.Draw(img)
        fn(d)
        path = os.path.join(outdir, f"{prefix}{i + 1}.jpg")
        img.save(path, quality=92)
        print("saved", path)

def main():
    # Default: contoh Vatikan (5 adegan referensi gaya ini).
    draw_scenes(SCENES_VATIKAN)

if __name__ == "__main__":
    main()
