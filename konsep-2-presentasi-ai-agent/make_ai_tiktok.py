#!/usr/bin/env python3
"""TikTok 1080x1920: robot anime 3D prosedural yang BENAR-BENAR GERAK.
Kedip, mulut ikut amplitudo narasi, tangan per-scene, badan napas, antena goyang.
Background dari scene FLUX (blur). Encode threads=1 (pelajaran v4)."""
import sys, math, random, subprocess, wave, struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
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

# ---- amplitudo narasi per frame (untuk mulut) ----
def load_amp(path, nframes):
    w = wave.open(path, "rb")
    n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels()
    raw = w.readframes(n); w.close()
    fmt = "<%dh" % (len(raw) // 2)
    s = struct.unpack(fmt, raw)
    if ch == 2:
        s = s[0::2]
    per = max(1, sr // FPS)
    rms = []
    for f in range(nframes):
        seg = s[f * per:(f + 1) * per]
        if not seg:
            rms.append(0.0); continue
        rms.append(math.sqrt(sum(v * v for v in seg) / len(seg)))
    mx = max(rms) or 1.0
    a = [min(1.0, v / (mx * 0.75)) for v in rms]
    sm = []
    for i, v in enumerate(a):
        lo = max(0, i - 1); hi = min(len(a), i + 2)
        sm.append(sum(a[lo:hi]) / (hi - lo))
    return sm

def bg_for(i):
    img = Image.open(f"scene{i+1}.jpg").convert("RGB")
    cw = int(1024 * 9 / 16)
    x0 = (1024 - cw) // 2
    img = img.crop((x0, 0, x0 + cw, 1024)).resize((W, H), Image.LANCZOS)
    img = img.filter(ImageFilter.GaussianBlur(24))
    return Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)

def caption_layer(i):
    title, sub, note, accent = SCENES[i]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ft = ImageFont.truetype(FB, 76); fs = ImageFont.truetype(FB, 54); fn = ImageFont.truetype(FR, 42)
    def ct(y, s, f, fill):
        bb = d.textbbox((0, 0), s, font=f)
        x = (W - (bb[2] - bb[0])) / 2
        d.text((x + 3, y + 3), s, font=f, fill=(0, 0, 0, 200))
        d.text((x, y), s, font=f, fill=fill)
    ct(120, title, ft, (255, 255, 255, 255))
    d.rounded_rectangle([60, 1510, 1020, 1800], radius=36, fill=(0, 0, 0, 150))
    ct(1550, sub, fs, accent + (255,))
    ct(1650, note, fn, (235, 235, 235, 255))
    return lay

BG = [bg_for(i) for i in range(6)]
CAP = [caption_layer(i) for i in range(6)]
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
    d.line([cx, cy - 235, cx + sway, 30], fill=BLUE, width=14)
    d.ellipse([cx + sway - 34, -4, cx + sway + 34, 64], fill=CYAN)
    d.ellipse([cx + sway - 52, -22, cx + sway + 52, 82], outline=CYAN, width=4)
    d.ellipse([cx - 285, cy - 40, cx - 195, cy + 40], fill=WHITE, outline=BLUE, width=5)
    d.ellipse([cx + 195, cy - 40, cx + 285, cy + 40], fill=WHITE, outline=BLUE, width=5)
    d.ellipse([cx - 240, cy - 240, cx + 240, cy + 240], fill=WHITE + (255,), outline=BLUE, width=6)
    # visor
    d.rounded_rectangle([cx - 185, cy - 90, cx + 185, cy + 70], radius=70, fill=DARK + (255,))
    # blink
    k = f % 96
    bf = 1.0
    if k < 5:
        bf = 1.0 - 0.9 * math.sin(math.pi * k / 5)
    for ex in (cx - 105, cx + 105):
        d.ellipse([ex - 58, cy - 42 * bf, ex + 58, cy + 42 * bf], fill=(55, 224, 255, 90))
        d.ellipse([ex - 42, cy - 34 * bf, ex + 42, cy + 34 * bf], fill=CYAN + (255,))
        d.ellipse([ex - 14, cy - 26 * bf, ex + 14, cy + 2 * bf], fill=(255, 255, 255, 255))
    # mulut ikut suara
    mh = 5 + 30 * amp
    if mh < 9:
        d.arc([cx - 48, cy + 108, cx + 48, cy + 148], start=15, end=165, fill=NAVY + (255,), width=7)
    else:
        d.ellipse([cx - 48, cy + 108, cx + 48, cy + 108 + mh], fill=(24, 40, 70, 255))
        d.ellipse([cx - 48, cy + 108, cx + 48, cy + 108 + mh * 0.45], fill=(150, 60, 70, 255))
    return lay.rotate(tilt, resample=Image.BICUBIC, center=(cx, cy))

def draw_frame(f, amp, scene):
    img = BG[scene].copy()
    d = ImageDraw.Draw(img, "RGBA")
    bob = 7 * math.sin(2 * math.pi * f / 75)
    t = f / FPS
    # sparkles
    for (x0, y0, r, sp, ph) in SPARKS:
        y = (y0 - sp * f * 1.6) % H
        a = int(120 + 100 * math.sin(2 * math.pi * f / 50 + ph))
        d.ellipse([x0 - r, y - r, x0 + r, y + r], fill=(140, 230, 255, max(0, a)))
    # bayangan
    d.ellipse([420, 1330 + bob, 660, 1370 + bob], fill=(0, 0, 0, 110))
    # kaki
    for lx in (468, 552):
        d.rounded_rectangle([lx, 1170 + bob, lx + 60, 1300 + bob], radius=22, fill=(70, 100, 140, 255))
        d.ellipse([lx - 8, 1288 + bob, lx + 68, 1326 + bob], fill=(40, 70, 110, 255))
    # lengan per scene
    SL, SR = (425, 1005 + bob), (655, 1005 + bob)
    if scene == 0:
        wx = 55 * math.sin(2 * math.pi * f / 18)
        arm(d, *SR, 770 + wx, 800 + bob, (28, 40)); arm(d, *SL, 330, 1150 + bob, (-28, 55))
    elif scene == 1:
        arm(d, *SR, 705, 650 + bob, (30, 30)); arm(d, *SL, 330, 1150 + bob, (-28, 55))
    elif scene == 2:
        arm(d, *SR, 845, 950 + bob, (30, 45)); arm(d, *SL, 235, 950 + bob, (-30, 45))
    elif scene == 3:
        ty = 12 * math.sin(2 * math.pi * f / 9)
        arm(d, *SR, 700, 1130 + ty + bob, (28, 45)); arm(d, *SL, 380, 1130 - ty + bob, (-28, 45))
    elif scene == 4:
        arm(d, *SR, 810, 630 + bob, (30, 30)); arm(d, *SL, 270, 630 + bob, (-30, 30))
    else:
        arm(d, *SR, 830, 1060 + bob, (30, 45)); arm(d, *SL, 330, 1150 + bob, (-28, 55))
    # badan
    d.rounded_rectangle([415, 940 + bob, 665, 1190 + bob], radius=60, fill=WHITE + (255,), outline=BLUE, width=6)
    d.ellipse([540 - 78, 1080 + bob - 78, 540 + 78, 1080 + bob + 78], fill=(55, 224, 255, 70))
    d.ellipse([540 - 55, 1080 + bob - 55, 540 + 55, 1080 + bob + 55], fill=CYAN + (255,))
    d.ellipse([520, 1060 + bob, 550, 1090 + bob], fill=(255, 255, 255, 255))
    # kepala (miring halus)
    tilt = 2.5 * math.sin(2 * math.pi * f / 150)
    hl = head_layer(f, amp, tilt)
    img.paste(hl, (230, 410 + int(bob)), hl)
    img.paste(CAP[scene], (0, 0), CAP[scene])
    return img.convert("RGB")

def main():
    sample = "--sample" in sys.argv
    import wave as _w
    w = _w.open("narration.wav", "rb")
    dur = w.getnframes() / w.getframerate(); w.close()
    nframes = int(dur * FPS)
    amp = load_amp("narration.wav", nframes)
    print(f"durasi {dur:.2f}s, frame {nframes}, scene {nframes // 6} fr/scene")
    if sample:
        for f in (0, 310, 620, 930, 1240, 1560, 1800):
            sc = min(f // (nframes // 6), 5)
            draw_frame(f, amp[f], sc).save(f"sample-f{f}.png")
            print("saved", f"sample-f{f}.png", "scene", sc + 1)
        return
    cmd = ["ffmpeg", "-filter_threads", "1", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "narration.wav", "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-crf", "20", "-preset", "ultrafast", "-threads", "1",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-shortest", "-y", "ai-agent-tiktok.mp4"]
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
