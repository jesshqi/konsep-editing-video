#!/usr/bin/env python3
"""TikTok 1080x1920 v2 PRESENTASI: robot gerak + grafik animasi per scene.
Scene 1 & 6: robot besar. Scene 2-5: panel grafik + robot kecil presenter.
Grafik: S2 banding Chatbot vs AI Agent, S3 loop 4 langkah, S4 chart harga live,
S5 bar chart hemat waktu. Encode threads=1."""
import sys, math, random, subprocess, wave, struct, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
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
WHITE = (242, 245, 247); BLUE = (46, 111, 183); CYAN = (55, 224, 255)
DARK = (11, 30, 58); NAVY = (16, 36, 63)
SCENES = [
    ("AI AGENT", "Asisten Pintar", "Bekerja sendiri sampai tugas selesai", (76, 201, 240)),
    ("Apa itu AI Agent?", "Bukan sekadar chatbot", "Berpikir, merencanakan, bertindak", (76, 201, 240)),
    ("Cara Kerjanya", "Lihat, Pikir, Bertindak, Belajar", "Ia belajar dari hasilnya", (76, 201, 160)),
    ("Contoh Nyata", "Pantau harga Bitcoin", "Cek berkala, lapor otomatis", (255, 209, 102)),
    ("Kenapa Penting?", "Hemat waktu", "Kerja 24 jam tanpa lelah", (255, 209, 102)),
    ("Ingat!", "Alat bantu manusia", "Keputusan penting tetap di tanganmu", (255, 107, 107)),
]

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

def bg_for(i):
    img = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 f"scene{i+1}.jpg")).convert("RGB")
    cw = int(1024 * 9 / 16)
    x0 = (1024 - cw) // 2
    img = img.crop((x0, 0, x0 + cw, 1024)).resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.GaussianBlur(24))
    return Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)

def ct(d, y, s, f, fill, x0=0, x1=W):
    bb = d.textbbox((0, 0), s, font=f)
    x = x0 + (x1 - x0 - (bb[2] - bb[0])) / 2
    d.text((x + 3, y + 3), s, font=f, fill=(0, 0, 0, 200))
    d.text((x, y), s, font=f, fill=fill)

def caption_full(i):
    title, sub, note, accent = SCENES[i]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ct(d, 120, title, ImageFont.truetype(FB, 76), (255, 255, 255, 255))
    d.rounded_rectangle([60, 1510, 1020, 1800], radius=36, fill=(0, 0, 0, 150))
    ct(d, 1550, sub, ImageFont.truetype(FB, 54), accent + (255,))
    ct(d, 1650, note, ImageFont.truetype(FR, 42), (235, 235, 235, 255))
    return lay

def caption_top(i):
    title = SCENES[i][0]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ct(d, 110, title, ImageFont.truetype(FB, 76), (255, 255, 255, 255))
    return lay

BG = [bg_for(i) for i in range(6)]
CAPF = [caption_full(i) for i in (0, 5)]
CAPT = [caption_top(i) for i in range(6)]
random.seed(7)
SPARKS = [(random.randint(40, 1040), random.randint(100, 1850), random.randint(4, 10),
           random.uniform(0.4, 1.2), random.uniform(0, 6.28)) for _ in range(26)]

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
    # bola antena PADAT (dulu cincin outline saja -> langit tembus = bolong;
    # dan bola lama terpotong kanvas di y<0 -> atapnya rata, sekarang utuh)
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
    """Robot 1080x1000, kepala ~y360, kaki ~y900. pose 0-5 = pose tangan per scene."""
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
    elif pose == 4:
        arm(d, *SR, 810, 230 + bob, (30, 30)); arm(d, *SL, 270, 230 + bob, (-30, 30))
    else:
        arm(d, *SR, 830, 660 + bob, (30, 45)); arm(d, *SL, 330, 750 + bob, (-28, 55))
    d.rounded_rectangle([415, 540 + bob, 665, 790 + bob], radius=60, fill=WHITE + (255,), outline=BLUE, width=6)
    # cincin dada PADAT (dulu alpha 70 -> background hijau tembus = bolong)
    d.ellipse([540 - 78, 680 + bob - 78, 540 + 78, 680 + bob + 78], fill=(140, 225, 255, 255))
    d.ellipse([540 - 55, 680 + bob - 55, 540 + 55, 680 + bob + 55], fill=CYAN + (255,))
    d.ellipse([520, 660 + bob, 550, 690 + bob], fill=(255, 255, 255, 255))
    tilt = 2.5 * math.sin(2 * math.pi * f / 150)
    hl = head_layer(f, amp, tilt)
    lay.paste(hl, (230, 10 + int(bob)), hl)
    return lay

# ---------------- grafik presentasi ----------------
def g_s2(d, fsc):
    sl = ease(fsc / 25); off = (1 - sl) * 320
    d.rounded_rectangle([90 - off, 340, 500 - off, 1000], radius=28, fill=(38, 52, 72, 255), outline=(120, 140, 160), width=3)
    d.rounded_rectangle([580 + off, 340, 990 + off, 1000], radius=28, fill=(16, 42, 66, 255), outline=CYAN, width=4)
    ct(d, 380, "CHATBOT", ImageFont.truetype(FB, 44), (170, 180, 190, 255), 90 - off, 500 - off)
    ct(d, 380, "AI AGENT", ImageFont.truetype(FB, 44), CYAN + (255,), 580 + off, 990 + off)
    left = ["Menunggu perintah", "Jawab pertanyaan", "Berhenti di akhir"]
    right = ["Berpikir sendiri", "Merencanakan", "Bertindak tuntas"]
    f32 = ImageFont.truetype(FR, 32)
    for i, s in enumerate(left):
        y = 510 + i * 130
        d.ellipse([120 - off, y + 8, 140 - off, y + 28], fill=(120, 140, 160, 255))
        d.text((158 - off, y), s, font=f32, fill=(220, 225, 230, 255))
    for i, s in enumerate(right):
        y = 510 + i * 130
        pop = ease((fsc - 40 - i * 30) / 8)
        r = int(14 * pop)
        if r > 2:
            d.ellipse([610 + off - r, y + 18 - r, 610 + off + r, y + 18 + r], fill=(76, 201, 160, 255))
            d.text((648 + off, y), s, font=f32, fill=(255, 255, 255, 255))
    d.ellipse([492, 622, 588, 718], fill=(220, 60, 60, 255))
    ct(d, 648, "VS", ImageFont.truetype(FB, 44), (255, 255, 255, 255), 492, 588)

def g_s3(d, fsc):
    cx, cy, R = 540, 670, 250
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(90, 110, 140), width=6)
    step = min(3, fsc // 78)
    words = ["LIHAT", "PIKIR", "TINDAK", "BELAJAR"]
    for i in range(4):
        a0 = -90 + i * 90 + 22; a1 = -90 + (i + 1) * 90 - 22
        col = CYAN if i == step else (70, 90, 120)
        d.arc([cx - R, cy - R, cx + R, cy + R], start=a0, end=a1, fill=col, width=10 if i == step else 6)
    for i, wtxt in enumerate(words):
        a = math.radians(-90 + i * 90)
        nx, ny = cx + R * math.cos(a), cy + R * math.sin(a)
        act = (i == step)
        if act:
            d.ellipse([nx - 108, ny - 108, nx + 108, ny + 108], outline=CYAN, width=5)
        d.ellipse([nx - 92, ny - 92, nx + 92, ny + 92], fill=(0, 90, 120, 255) if act else (20, 42, 72, 255),
                  outline=CYAN if act else (110, 130, 160), width=4)
        ct(d, ny - 34, str(i + 1), ImageFont.truetype(FB, 30), (150, 220, 255, 255), nx - 92, nx + 92)
        ct(d, ny + 2, wtxt, ImageFont.truetype(FB, 32), (255, 255, 255, 255), nx - 92, nx + 92)
    ct(d, cy - 30, "AI", ImageFont.truetype(FB, 54), CYAN + (255,), cx - 100, cx + 100)
    ct(d, cy + 30, "AGENT", ImageFont.truetype(FB, 28), (200, 220, 240, 255), cx - 100, cx + 100)

def g_s4(d, fsc):
    x0, x1, y0, y1 = 110, 970, 380, 880
    for i in range(5):
        yy = y0 + i * (y1 - y0) / 4
        d.line([x0, yy, x1, yy], fill=(60, 75, 100), width=2)
    ty = y1 - 0.85 * (y1 - y0)
    for xx in range(x0, x1, 30):
        d.line([xx, ty, min(xx + 18, x1), ty], fill=(255, 209, 102), width=3)
    d.text((x1 - 210, ty - 48), "TARGET +18%", font=ImageFont.truetype(FB, 28), fill=(255, 209, 102, 255))
    pts = []
    for i in range(48):
        t = i / 47
        v = 0.18 + 0.62 * t + 0.10 * math.sin(9 * t) * (1 - t * 0.5) + 0.05 * math.sin(23 * t + 1.3)
        v = max(0.05, min(0.95, v))
        pts.append((x0 + t * (x1 - x0), y1 - v * (y1 - y0)))
    p = min(1.0, fsc / 250); n = int(p * 47)
    if n >= 1:
        seg = pts[:n + 1]
        for wdt, col in ((16, (55, 224, 255, 60)), (6, CYAN)):
            d.line(seg, fill=col, width=wdt, joint="curve")
        tx, tyy = seg[-1]
        d.ellipse([tx - 24, tyy - 24, tx + 24, tyy + 24], fill=(55, 224, 255, 70))
        d.ellipse([tx - 12, tyy - 12, tx + 12, tyy + 12], fill=CYAN)
    if p > 0.85:
        d.text((x0 + 10, y0 - 44), "Rp 950 jt", font=ImageFont.truetype(FB, 40), fill=(255, 255, 255, 255))
        d.text((x0 + 250, y0 - 44), "+18%", font=ImageFont.truetype(FB, 40), fill=(76, 201, 160, 255))
    if fsc > 240:
        e = ease((fsc - 240) / 20); sh = (1 - e) * 500
        d.rounded_rectangle([110 + sh, 900, 970 + sh, 1000], radius=22, fill=(20, 70, 50, 255), outline=(76, 201, 160), width=3)
        d.text((140 + sh, 912), "NOTIFIKASI", font=ImageFont.truetype(FB, 32), fill=(76, 201, 160, 255))
        d.text((140 + sh, 952), "Harga naik 18% — laporan terkirim otomatis", font=ImageFont.truetype(FR, 30), fill=(255, 255, 255, 255))

def g_s5(d, fsc):
    rows = [("KERJA MANUAL", "8 jam", 1.00, (120, 140, 160)),
            ("CHATBOT", "3 jam", 0.375, (70, 140, 220)),
            ("AI AGENT", "30 menit", 0.14, CYAN)]
    for i, (label, val, frac, col) in enumerate(rows):
        ly = 400 + i * 190
        d.text((110, ly), label, font=ImageFont.truetype(FB, 36), fill=(255, 255, 255, 255))
        by = ly + 52
        g = ease((fsc - i * 40) / 140)
        wdt = int(800 * frac * g)
        if wdt > 10:
            d.rounded_rectangle([110, by, 110 + wdt, by + 70], radius=18, fill=col + (255,))
        if g > 0.6:
            d.text((118 + wdt, by + 12), val, font=ImageFont.truetype(FB, 36), fill=(255, 255, 255, 255))
    d.rounded_rectangle([290, 930, 790, 1020], radius=30, fill=(16, 42, 66, 255), outline=CYAN, width=3)
    ang = math.radians((fsc * 6) % 360 - 90)
    cxk, cyk = 355, 975
    d.ellipse([cxk - 32, cyk - 32, cxk + 32, cyk + 32], outline=(255, 255, 255), width=4)
    d.line([cxk, cyk, cxk + 22 * math.cos(ang), cyk + 22 * math.sin(ang)], fill=(255, 255, 255), width=4)
    d.line([cxk, cyk, cxk, cyk - 14], fill=(255, 255, 255), width=4)
    d.text((405, 955), "24 JAM NONSTOP", font=ImageFont.truetype(FB, 36), fill=(255, 255, 255, 255))

GRAPHICS = {1: g_s2, 2: g_s3, 3: g_s4, 4: g_s5}

def draw_frame(f, amp, scene):
    img = BG[scene].copy()
    d = ImageDraw.Draw(img, "RGBA")
    for (x0, y0, r, sp, ph) in SPARKS:
        y = (y0 - sp * f * 1.6) % H
        a = int(120 + 100 * math.sin(2 * math.pi * f / 50 + ph))
        d.ellipse([x0 - r, y - r, x0 + r, y + r], fill=(140, 230, 255, max(0, a)))
    if scene in (0, 5):
        rl = robot_layer(f, amp, scene)
        img.paste(rl, (0, 400), rl)
        img.paste(CAPF[0 if scene == 0 else 1], (0, 0), CAPF[0 if scene == 0 else 1])
    else:
        d.rounded_rectangle([60, 280, 1020, 1180], radius=40, fill=(8, 18, 36, 255), outline=CYAN, width=4)
        fsc = f - scene * 312
        GRAPHICS[scene](d, fsc)
        _, sub, note, accent = SCENES[scene]
        ct(d, 1045, sub, ImageFont.truetype(FB, 48), accent + (255,))
        ct(d, 1115, note, ImageFont.truetype(FR, 36), (235, 235, 235, 255))
        rl = robot_layer(f, amp, 2)
        small = rl.resize((756, 700), Image.LANCZOS)
        img.paste(small, (162, 1180), small)
        img.paste(CAPT[scene], (0, 0), CAPT[scene])
    return img.convert("RGB")

def main():
    sample = "--sample" in sys.argv
    w = wave.open("narration.wav", "rb")
    dur = w.getnframes() / w.getframerate(); w.close()
    nframes = int(dur * FPS)
    amp = load_amp("narration.wav", nframes)
    print(f"durasi {dur:.2f}s, frame {nframes}, scene {nframes // 6} fr/scene")
    if sample:
        for f in (0, 400, 700, 1000, 1300, 1600):
            sc = min(f // (nframes // 6), 5)
            draw_frame(f, amp[f], sc).save(f"sample2-f{f}.png")
            print("saved", f"sample2-f{f}.png", "scene", sc + 1)
        return
    cmd = ["ffmpeg", "-filter_threads", "1", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "narration.wav", "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-crf", "20", "-preset", "ultrafast", "-threads", "1",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-shortest", "-y", "ai-agent-tiktok-v2.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for f in range(nframes):
        sc = min(f // (nframes // 6), 5)
        try:
            p.stdin.write(draw_frame(f, amp[f], sc).tobytes())
        except BrokenPipeError:
            print("ffmpeg pipe putus di frame", f); break
        if f % 300 == 0:
            print(f"frame {f}/{nframes} ({100 * f / nframes:.0f}%)", flush=True)
    p.stdin.close(); p.wait()
    print("ffmpeg rc =", p.returncode)

if __name__ == "__main__":
    main()
