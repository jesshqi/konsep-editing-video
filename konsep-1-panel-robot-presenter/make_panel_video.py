"""Panel Robot Presenter — template video TikTok vertikal 1080x1920.

Gaya: panel judul + chip stat + gambar latar scene + robot biru presenter +
subtitle narasi kata-per-kata sinkron audio (Whisper) di bawah robot, layout
aman dari caption TikTok — PLUS ANIMASI GERAK (aturan bos 3 Des 2026):
angka count-up, batang grafik tumbuh, gerakan mikro terus-menerus, framing
statis per scene, transisi hard cut. Latar saja tanpa animasi gerak TIDAK
cukup (referensi: Danau Baikal https://youtube.com/shorts/SSfd-NbU9IE).
Helper animasi ada di animation.py (count_up_pill, growing_bars,
drift_particles, pulse_rings, glow, flying_birds, apply_framing).

Contoh bawaan: "Kampung Naga" (66 detik, 6 scene). Untuk topik sendiri:
ganti PANELS, fungsi base_*/obj_* (latar + objek tiap scene), narration.txt,
narration-v2.wav + narration-v2-words.json (lihat README.md).

Jalankan dari folder mana saja: python3 make_panel_video.py
(butuh Python 3.10+, Pillow, ffmpeg; render ~10 menit, threads=1).
"""
import math, os, subprocess, sys, wave, json
from PIL import Image, ImageDraw
BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path.insert(0, BASE)
import panel_helpers as v5
from panel_helpers import vgrad, txt_c, pop_scale, F
from animation import count_up_pill, growing_bars, apply_framing
import robot_engine as ai  # robot BIRU asli (BLUE/CYAN tidak diubah)

W, H = 1080, 1920
BW, BH = 1400, 2489
FPS = 30
NARR = "narration-v2.wav"
OUT = "kampung-naga-panel-v4-tiktok.mp4"  # ganti nama file hasil di sini
INK = (20, 24, 34, 255)
YEL = (255, 225, 77, 255)
# Warna chip stat: BERVARIASI per video, sesuaikan dengan tema + kenyamanan audiens.
# Teks chip SELALU kuning (YEL). Palet teruji (teks kuning tetap terbaca):
#   hitam  (0, 0, 0, 150)    — default, netral, cocok semua tema
#   navy   (20, 38, 63, 220) — nyambung robot biru, kontras paling tegas
#   hijau  (27, 77, 35, 220) — tema alam/savana
#   coklat (94, 64, 32, 220) — tema tanah/savana, paling hangat
CHIP_FILL = (0, 0, 0, 150)

_w = wave.open(NARR)
_DUR = _w.getnframes() / _w.getframerate()
_w.close()
N_SCENES = 6
SCENE_FRAMES = int(_DUR * FPS) // N_SCENES
TOTAL = SCENE_FRAMES * N_SCENES
AMP = ai.load_amp(NARR, TOTAL)
# pose robot per scene (ala video AI agent): S1 lambaian, S2-S5 tangan terbuka,
# S6 menunjuk; robot kecil di semua scene, bawah-tengah
POSES = [0, 2, 2, 2, 2, 5]

# ---------------- subtitle sinkron audio (Whisper word timestamps) ----------------
# Revisi bos 20:58: subtitle di BAWAH robot, kata aktif ikut suara (tanpa delay).
# Timing dari Groq Whisper (narration-v2-words.json, 144 kata, 66,16 dtk).
_WORDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "narration-v2-words.json")))["words"]
_CHUNKS = []
_cur = []
for wd in _WORDS:
    if _cur and (wd["start"] - _cur[-1]["end"] > 0.5 or len(_cur) >= 7):
        _CHUNKS.append(_cur)
        _cur = []
    _cur.append(wd)
if _cur:
    _CHUNKS.append(_cur)

def _wrap_chunk(chunk, d, size=40, max_w=1000):
    # bagi kata chunk jadi max 2 baris
    fnt = F(size)
    lines, cur_line = [], []
    cur_w = 0
    for wd in chunk:
        wdt = d.textbbox((0, 0), wd["word"], font=fnt)[2]
        add = wdt + (d.textbbox((0, 0), " ", font=fnt)[2] if cur_line else 0)
        if cur_line and cur_w + add > max_w:
            lines.append(cur_line)
            cur_line, cur_w = [], 0
            add = wdt
        cur_line.append((wd["word"], wd["start"], wd["end"], wdt))
        cur_w += add
    if cur_line:
        lines.append(cur_line)
    return lines[:2]

def draw_subtitle(d, t):
    # chunk aktif: kata pertama mulai s.d. 0,25 dtk setelah kata terakhir
    chunk = None
    for ch in _CHUNKS:
        if ch[0]["start"] - 0.05 <= t < ch[-1]["end"] + 0.25:
            chunk = ch
            break
    if not chunk:
        return
    lines = _wrap_chunk(chunk, d)
    fnt = F(40)
    space_w = d.textbbox((0, 0), " ", font=fnt)[2]
    y = 1560  # revisi bos 21:33: naik lagi (dari 1700) supaya aman dari caption TikTok
    for line in lines:
        total = sum(w[3] for w in line) + space_w * (len(line) - 1)
        x = 540 - total // 2
        for (txt, st, en, wdt) in line:
            col = YEL if st <= t < en else (255, 255, 255, 255)
            d.text((x, y), txt, font=fnt, fill=col, stroke_width=6,
                   stroke_fill=(0, 0, 0, 255))
            x += wdt + space_w
        y += 56

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def _sun(d, cx, cy, r, col=(255, 214, 90, 255)):
    for rr, aa in ((r + 70, 25), (r + 40, 40)):
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 235, 140, aa))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)

def _cloud(d, cx, cy, s):
    d.ellipse([cx - s, cy - s // 2, cx + s, cy + s // 2], fill=(255, 255, 255, 220))
    d.ellipse([cx - s // 2, cy - s, cx + s // 2, cy + s // 3], fill=(255, 255, 255, 220))

def _hill(d, x, w, h, base_y, col):
    d.pieslice([x, base_y - h, x + w, base_y + h // 2], 180, 360, fill=col)

def _house_small(d, x, y, s, roof=(70, 70, 78, 255), wall=(200, 170, 120, 255)):
    d.polygon([(x - 46 * s, y - 52 * s), (x, y - 96 * s), (x + 46 * s, y - 52 * s)],
              fill=roof, outline=INK)
    d.rectangle([x - 38 * s, y - 52 * s, x + 38 * s, y], fill=wall, outline=INK, width=int(3 * s))
    d.rectangle([x - 9 * s, y - 30 * s, x + 9 * s, y], fill=(60, 45, 30, 255))

def _stilt_house(d, x, y, s=1.0):
    # rumah panggung seragam, y = alas tanah
    for sx in (-90, -30, 30, 90):
        d.line([(x + sx * s, y - 260 * s), (x + sx * s, y)], fill=(90, 60, 30, 255), width=12)
    d.rectangle([x - 120 * s, y - 260 * s, x + 120 * s, y - 180 * s],
                fill=(150, 105, 55, 255), outline=INK, width=4)
    d.rectangle([x - 110 * s, y - 520 * s, x + 110 * s, y - 260 * s],
                fill=(210, 175, 110, 255), outline=INK, width=5)
    for lx in range(-90, 100, 30):
        d.line([(x + lx * s, y - 510 * s), (x + lx * s, y - 270 * s)], fill=(170, 135, 80, 255), width=4)
    d.polygon([(x - 150 * s, y - 500 * s), (x, y - 700 * s), (x + 150 * s, y - 500 * s)],
              fill=(120, 100, 70, 255), outline=INK)
    d.rectangle([x - 26 * s, y - 360 * s, x + 26 * s, y - 260 * s], fill=(60, 45, 30, 255))

# ---------------- base (tanpa objek) ----------------
def base_valley():
    img = vgrad(BW, BH, [(0, (126, 200, 247)), (0.4, (205, 235, 252)),
                         (0.5, (120, 190, 110)), (1, (60, 140, 70))])
    d = ImageDraw.Draw(img, "RGBA")
    _sun(d, 1150, 220, 90)
    _hill(d, -100, 800, 420, 1350, (46, 125, 50))
    _hill(d, 700, 900, 520, 1400, (34, 100, 40))
    for (tx, ty) in ((150, 1500), (1250, 1600), (200, 2100), (1300, 2200)):
        d.ellipse([tx - 34, ty - 34, tx + 34, ty + 34], fill=(30, 90, 35, 255))
        d.rectangle([tx - 6, ty + 20, tx + 6, ty + 60], fill=(90, 60, 30, 255))
    return img

def base_steps():
    img = vgrad(BW, BH, [(0, (150, 210, 250)), (0.35, (200, 235, 200)),
                         (0.4, (90, 160, 80)), (1, (50, 120, 55))])
    d = ImageDraw.Draw(img, "RGBA")
    _sun(d, 200, 200, 80)
    _hill(d, 800, 700, 380, 1100, (46, 125, 50))
    for (tx, ty) in ((150, 900), (300, 1500), (1250, 1300), (1150, 2000)):
        d.ellipse([tx - 40, ty - 40, tx + 40, ty + 40], fill=(30, 90, 35, 255))
        d.rectangle([tx - 7, ty + 24, tx + 7, ty + 70], fill=(90, 60, 30, 255))
    return img

def base_houses():
    img = vgrad(BW, BH, [(0, (130, 200, 245)), (0.4, (210, 238, 250)),
                         (0.45, (120, 190, 110)), (1, (70, 150, 70))])
    d = ImageDraw.Draw(img, "RGBA")
    _sun(d, 1150, 200, 85)
    _hill(d, -50, 700, 300, 1150, (70, 150, 70))
    _hill(d, 750, 750, 360, 1180, (56, 135, 60))
    d.rectangle([0, 1150, BW, BH], fill=(110, 190, 80, 255))
    return img

def base_lamp():
    img = vgrad(BW, BH, [(0, (70, 45, 25)), (1, (35, 22, 12))])
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, BW, 90):
        d.line([(x, 0), (x, BH)], fill=(95, 65, 35, 255), width=6)
        d.line([(x + 45, 0), (x + 45, BH)], fill=(55, 35, 18, 255), width=4)
    for y in range(120, 500, 110):
        d.rectangle([0, y, BW, y + 26], fill=(60, 40, 20, 255))
    d.rectangle([0, 2050, BW, BH], fill=(60, 40, 20, 255))
    for x in range(0, BW, 140):
        d.line([(x, 2050), (x, BH)], fill=(40, 25, 12, 255), width=4)
    d.rectangle([950, 1850, 1300, 1880], fill=(80, 55, 28, 255), outline=INK, width=4)
    d.rectangle([970, 1880, 990, 2050], fill=(60, 40, 20, 255))
    d.rectangle([1260, 1880, 1280, 2050], fill=(60, 40, 20, 255))
    return img

def base_ritual():
    img = vgrad(BW, BH, [(0, (255, 170, 90)), (0.35, (220, 110, 130)),
                         (0.5, (90, 70, 130)), (1, (40, 40, 70))])
    d = ImageDraw.Draw(img, "RGBA")
    _sun(d, 700, 700, 110, col=(255, 200, 100, 255))
    d.rectangle([520, 1150, 880, 1500], fill=(120, 80, 45, 255), outline=INK, width=5)
    d.pieslice([560, 1000, 840, 1300], 180, 360, fill=(90, 60, 35, 255), outline=INK)
    d.line([(700, 950), (700, 1000)], fill=INK, width=6)
    d.ellipse([688, 930, 712, 954], fill=(255, 220, 120, 255))
    d.rectangle([500, 1500, 900, 1560], fill=(90, 60, 35, 255), outline=INK, width=4)
    d.rectangle([920, 1000, 970, 1500], fill=(120, 80, 45, 255), outline=INK, width=4)
    d.pieslice([915, 970, 975, 1070], 180, 360, fill=(90, 60, 35, 255), outline=INK)
    for (lx, ly) in ((200, 1200), (1200, 1150), (350, 1350), (1050, 1400)):
        d.ellipse([lx - 16, ly - 22, lx + 16, ly + 22], fill=(255, 200, 90, 255), outline=INK, width=3)
    return img

def base_sunset():
    img = vgrad(BW, BH, [(0, (255, 154, 61)), (0.4, (255, 94, 98)),
                         (0.55, (123, 45, 139)), (0.62, (255, 150, 80)),
                         (0.75, (230, 90, 80)), (0.78, (240, 217, 160)),
                         (1, (226, 196, 138))])
    d = ImageDraw.Draw(img, "RGBA")
    _hill(d, -100, 800, 380, 1600, (60, 30, 70))
    _hill(d, 700, 900, 460, 1650, (45, 22, 55))
    for i in range(6):
        y = 1700 + i * 110
        d.line([(500 - i * 40, y), (900 + i * 40, y)], fill=(255, 220, 130, 160), width=10)
    return img

BASES = [base_valley(), base_steps(), base_houses(), base_lamp(), base_ritual(), base_sunset()]
print("bases ready", flush=True)

# ---------------- objek tempat (animasi per frame) ----------------
def obj_valley(d, fsc, t):
    # sungai mengalir: garis kilau bergerak turun
    d.polygon([(650, 1300), (720, 1300), (680, 1700), (750, 2100), (690, 2489),
               (620, 2489), (660, 2100), (610, 1700)], fill=(150, 200, 215, 255))
    for i in range(5):
        yy = 1350 + ((fsc * 6 + i * 240) % 1050)
        xx = 665 + 30 * math.sin(yy / 300)
        d.line([(xx - 25, yy), (xx + 25, yy + 40)], fill=(220, 240, 250, 200), width=8)
    # awan bergerak pelan
    _cloud(d, 300 + int(40 * math.sin(t * 0.3)), 260, 90)
    _cloud(d, 700 + int(40 * math.sin(t * 0.3 + 2)), 380, 70)
    # rumah kecil muncul satu-satu di tepi sungai
    spots = [(480, 1450), (920, 1510), (430, 1710), (970, 1770),
             (400, 1970), (1000, 2030), (450, 2230), (950, 2290)]
    for i, (hx, hy) in enumerate(spots):
        sc = pop_scale(max(0, fsc - i * 22), dur=10)
        if sc > 0:
            _house_small(d, hx, hy, 0.8 + i * 0.06, )

def obj_steps(d, fsc, t):
    # tangga batu tersusun dari atas, satu per satu
    for i in range(14):
        appear = i * 16
        if fsc < appear:
            continue
        sl = ease((fsc - appear) / 12)
        x0 = 1150 - i * 62 + int((1 - sl) * 120)
        y0 = 700 + i * 118
        d.rectangle([x0, y0, x0 + 260, y0 + 46], fill=(180, 180, 175, 255), outline=INK, width=4)
        d.rectangle([x0, y0, x0 + 260, y0 + 12], fill=(210, 210, 205, 255))
    for (gx, gy) in ((200, 2200), (700, 2350), (1100, 2250)):
        d.pieslice([gx - 90, gy - 30, gx + 90, gy + 30], 180, 360, fill=(60, 140, 60, 255))

def obj_houses(d, fsc, t):
    # 5 rumah panggung muncul satu-satu + counter + bar terisi
    # (pakai helper animation.py — contoh pemakaian count-up + batang tumbuh)
    for i in range(5):
        x = 180 + i * 260
        sc = pop_scale(max(0, fsc - i * 28), dur=10)
        if sc > 0:
            _stilt_house(d, x, 1750, sc)
    count_up_pill(d, fsc, 111, cy=640, size=120, delay=40, ramp=200,
                  fill=CHIP_FILL, text_fill=YEL)
    growing_bars(d, fsc, [("", 111, YEL)], x=240, y=720, track_w=920,
                 bar_h=32, label_gap=0, row_gap=0, delay=0, ramp=250,
                 show_values=False, track_fill=(0, 0, 0, 120))

def obj_lamp(d, fsc, t):
    # api lampu gantung berkedip + cahaya berdenyut
    fl = 1.0 + 0.07 * math.sin(t * 9) + 0.04 * math.sin(t * 23)
    for rr, aa in ((420, 18), (300, 30), (200, 45)):
        r2 = int(rr * fl)
        d.ellipse([700 - r2, 700 - r2, 700 + r2, 700 + r2], fill=(255, 200, 90, aa))
    d.line([(700, 480), (700, 640)], fill=(40, 25, 12, 255), width=10)
    d.rounded_rectangle([640, 640, 760, 800], radius=24, fill=(255, 220, 120, 255), outline=INK, width=5)
    d.ellipse([672, 700, 728, 760], fill=(255, 250, 200, 255))
    # lampu minyak kecil di meja, nyala berdenyut
    fl2 = 1.0 + 0.08 * math.sin(t * 7 + 1)
    for rr, aa in ((130, 20), (90, 35)):
        r2 = int(rr * fl2)
        d.ellipse([1125 - r2, 1760 - r2, 1125 + r2, 1760 + r2], fill=(255, 190, 80, aa))
    d.ellipse([1095, 1720, 1155, 1790], fill=(255, 220, 130, 255), outline=INK, width=4)
    d.rectangle([1105, 1790, 1145, 1850], fill=(180, 120, 60, 255), outline=INK, width=3)

def obj_ritual(d, fsc, t):
    # jamaah berdatangan baris demi baris
    for row, y in enumerate((1620, 1780, 1940, 2100)):
        if fsc < row * 30:
            continue
        sl = ease((fsc - row * 30) / 15)
        for i in range(6 - (row % 2)):
            x = 150 + i * 220 + (row % 2) * 110
            s = (1.0 - row * 0.08) * sl
            if s <= 0:
                continue
            d.rounded_rectangle([x - 34 * s, y - 70 * s, x + 34 * s, y + 60 * s],
                                radius=int(20 * s), fill=(240, 240, 235, 255), outline=INK, width=3)
            d.ellipse([x - 24 * s, y - 110 * s, x + 24 * s, y - 62 * s],
                      fill=(245, 215, 161, 255), outline=INK, width=3)
            d.pieslice([x - 24 * s, y - 110 * s, x + 24 * s, y - 62 * s], 180, 360,
                       fill=(255, 255, 255, 255))
    # 6 dot menyala satu-satu (6x setahun)
    for i in range(6):
        cx = 400 + i * 120
        lit = fsc >= 60 + i * 25
        d.ellipse([cx - 26, 600, cx + 26, 652],
                  fill=YEL if lit else (255, 255, 255, 60),
                  outline=INK if lit else (255, 255, 255, 120), width=4)

def obj_sunset(d, fsc, t):
    # matahari turun pelan + jendela rumah menyala satu-satu + burung lewat
    cy = 1050 + int(fsc * 0.45)
    for rr, aa in ((260, 20), (200, 35)):
        d.ellipse([700 - rr, cy - rr, 700 + rr, cy + rr], fill=(255, 220, 120, aa))
    d.ellipse([560, cy - 140, 840, cy + 140], fill=(255, 196, 66, 255))
    for j, (hx, hy) in enumerate(((200, 2050), (950, 2120), (1250, 2000))):
        _house_small(d, hx, hy, 1.6, roof=(30, 20, 40, 255), wall=(45, 30, 55, 255))
        if fsc >= 40 + j * 40:
            d.rectangle([hx - 14, hy - 34, hx + 14, hy - 6], fill=(255, 220, 120, 255))
    for k in range(2):
        bx = 100 + ((fsc * 4 + k * 500) % 1300)
        by = 380 + k * 140
        d.arc([bx - 26, by - 13, bx, by + 13], 180, 360, fill=(40, 20, 40, 255), width=5)
        d.arc([bx, by - 13, bx + 26, by + 13], 180, 360, fill=(40, 20, 40, 255), width=5)

OBJS = [obj_valley, obj_steps, obj_houses, obj_lamp, obj_ritual, obj_sunset]

# ---------------- panel ala v1: judul + chip stat + subtitle ----------------
def fit_size(d, s, max_w, start):
    size = start
    while size > 30:
        if d.textbbox((0, 0), s, font=F(size))[2] <= max_w:
            break
        size -= 4
    return size

def title_lines(d, lines, y0=110):
    y = y0
    for s in lines:
        size = fit_size(d, s, 1000, 72)
        txt_c(d, 540, y, s, F(size), YEL, stroke=7)
        y += size + 22
    return y

def badge(d, s, y):
    # objek konten: badge kuning nama topik (S1: KAMPUNG NAGA)
    size = fit_size(d, s, 900, 54)
    wdt = d.textbbox((0, 0), s, font=F(size))[2] + 64
    x = 540 - wdt // 2
    d.rounded_rectangle([x, y, x + wdt, y + 74], radius=37, fill=YEL, outline=(20, 24, 34, 255), width=4)
    d.text((540, y + 37), s, font=F(size), fill=(20, 24, 34, 255), anchor="mm")
    return y + 74

def chips(d, items, y):
    # chip gelap berisi stat, berjejer di tengah
    widths = []
    fnt = F(34)
    for s in items:
        widths.append(d.textbbox((0, 0), s, font=fnt)[2] + 48)
    total = sum(widths) + 16 * (len(items) - 1)
    x = 540 - total // 2
    for s, wdt in zip(items, widths):
        d.rounded_rectangle([x, y, x + wdt, y + 60], radius=30, fill=CHIP_FILL,
                            outline=(255, 255, 255, 180), width=3)
        d.text((x + wdt // 2, y + 30), s, font=fnt, fill=YEL, anchor="mm")
        x += wdt + 16
    return y + 60

def subtitle(d, s, y):
    # subtitle pendukung satu baris, putih, tidak menutupi objek visual
    size = fit_size(d, s, 1000, 40)
    txt_c(d, 540, y, s, F(size), (255, 255, 255, 255), stroke=6)
    return y + size + 14

PANELS = [
    (["KAMU HARUS TAU", "1 MENIT"], ["1,5 HEKTARE", "JAWA BARAT"], "KAMPUNG NAGA"),
    (["400+ ANAK TANGGA"], ["TANGGA BATU", "TURUN KE LEMBAH"], None),
    (["111 RUMAH SERAGAM"], ["TANPA PAKU", "ATAP IJUK"], None),
    (["TANPA LISTRIK"], ["0 WATT PLN", "LAMPU MINYAK"], None),
    (["HAJAT SASIH", "6X SETAHUN"], ["ZIARAH LELUHUR", "KHUSUS LAKI-LAKI"], None),
    (["FOLLOW DULU!"], ["KAMPUNG NAGA", "HORMATI ADATNYA"], None),
]

def scene_frame(si, fsc):
    t = fsc / FPS
    g = si * SCENE_FRAMES + fsc
    amp = AMP[g] if g < len(AMP) else 0.0
    # objek digambar di ruang BG (1400x2489) dulu supaya posisi animasi tepat
    canvas = BASES[si].copy().convert("RGBA")
    d_bg = ImageDraw.Draw(canvas, "RGBA")
    OBJS[si](d_bg, fsc, t)
    # framing STATIS (aturan bos 3 Des 2026): tanpa zoom-pan — gerakan datang
    # dari objek animasi, bukan dari latar. (Gaya lama: mode="zoom".)
    frame = apply_framing(canvas, fsc, SCENE_FRAMES, mode="static").convert("RGBA")
    # robot BIRU presenter (mesin video AI agent), mulut ikut amplitudo narasi.
    # Revisi bos 21:33: naik lagi supaya subtitle aman dari caption TikTok.
    rl = ai.robot_layer(g, amp, POSES[si])
    small = rl.resize((700, 648), Image.LANCZOS)
    frame.paste(small, (190, 880), small)
    d = ImageDraw.Draw(frame, "RGBA")
    lines, chip_items, bdg = PANELS[si]
    y = title_lines(d, lines)
    if bdg:
        y = badge(d, bdg, y + 10)
    chips(d, chip_items, y + 14)
    draw_subtitle(d, g / FPS)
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
    n = 0
    for si in range(N_SCENES):
        for fsc in range(SCENE_FRAMES):
            p.stdin.write(scene_frame(si, fsc).tobytes())
            n += 1
            if n % 300 == 0:
                print(f"frame {n}/{TOTAL}", flush=True)
    p.stdin.close()
    print("ffmpeg rc", p.wait(), "->", OUT, flush=True)

if __name__ == "__main__":
    main()
