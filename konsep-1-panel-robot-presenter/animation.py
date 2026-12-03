"""Animasi gerak ala Danau Baikal — helper pakai-ulang untuk KONSEP 1
(Panel Robot Presenter).

Definisi konsep 1 (aturan bos 3 Des 2026, 11:00 WIB): panel judul + chip stat
+ gambar latar scene + robot biru presenter + subtitle sinkron + ANIMASI
GERAK. Latar saja tanpa animasi gerak TIDAK cukup — audiens harus selalu
melihat sesuatu yang bergerak supaya nyaman menonton. Referensi:
video Danau Baikal, https://youtube.com/shorts/SSfd-NbU9IE
(1.287 views, paling banyak ditonton di channel).

Paket animasi ini (dipetik dari make_baikal_tiktok_panel.py dan port Sahara
di make_gurun_sahara_panel.py):
  - angka count-up untuk angka kunci (0 -> 1.642 m, 0 -> 9,2 jt km²)
  - batang grafik tumbuh (perbandingan dua nilai, pengukur vertikal)
  - gerakan mikro terus-menerus (partikel, gelembung, cincin denyut,
    halo berdenyut, burung terbang, robot mengambang*)
  - framing statis per scene (tanpa zoom-pan), transisi hard cut
  * robot bobbing sudah ada di robot_engine.robot_layer (bob 7*sin) —
    tidak perlu diulang di sini.

Cara pakai (di dalam obj_*() renderer video, kanvas BW 1400x2489):
  from animation import count_up_pill, growing_bars, drift_particles, apply_framing

  def obj_luas(d, fsc, t):
      count_up_pill(d, fsc, 9.2, decimals=1, cy=640, size=80)
      growing_bars(d, fsc, [("SAHARA", 9.2, YEL),
                            ("AMERIKA SERIKAT", 9.8, (255, 255, 255, 220))])
      drift_particles(d, fsc)  # pasir melayang

  # di scene_frame(), ganti blok zoom-pan dengan:
  bg = apply_framing(canvas, fsc, SCENE_FRAMES, mode="static")

Semua helper digambar di kanvas BW (1400x2489) SEBELUM resize — seperti
pola Baikal/Sahara — supaya posisi animasi konsisten di semua frame.
`d` harus ImageDraw mode "RGBA" (kanvas RGBA), warna ditulis RGB 3-tuple;
alpha ditambahkan helper secara otomatis.
"""
import math
from PIL import Image

from panel_helpers import F, pill

YEL = (255, 225, 77, 255)


def ease_out_cubic(x):
    """Ease-out cubic (0->1), sama seperti ease() di renderer Baikal/Sahara."""
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


ease = ease_out_cubic


def fmt_id(value, decimals=0):
    """Format angka gaya Indonesia: ribuan pakai titik, desimal pakai koma.
    fmt_id(1642) -> '1.642'; fmt_id(9.2, 1) -> '9,2';
    fmt_id(23600) -> '23.600'; fmt_id(23600.5, 1) -> '23.600,5'."""
    if decimals == 0:
        return f"{int(round(value)):,}".replace(",", ".")
    s = f"{value:,.{decimals}f}"
    integer, _, frac = s.partition(".")
    return f"{integer.replace(',', '.')},{frac}"


def count_up_value(fsc, target, *, delay=0, ramp=200):
    """Nilai count-up saat ini: 0 -> target selama `ramp` frame (ease-out),
    mulai dari frame `delay`. Di luar jendela: 0 (sebelum) / target (sesudah)."""
    return target * ease_out_cubic((fsc - delay) / ramp)


def count_up_pill(d, fsc, target, *, cx=700, cy=640, size=80, decimals=0,
                  delay=0, ramp=200, fill=(10, 14, 24, 200),
                  text_fill=(255, 255, 255, 255)):
    """Pill berisi angka yang menghitung naik 0 -> target (ease-out cubic).
    Contoh (Baikal): count_up_pill(d, fsc, 1642, cy=640, size=80)
    Contoh (Sahara): count_up_pill(d, fsc, 9.2, decimals=1, cy=640, size=80)
    Mengembalikan nilai saat ini (berguna kalau mau dipakai di teks lain)."""
    val = count_up_value(fsc, target, delay=delay, ramp=ramp)
    pill(d, cx, cy, fmt_id(val, decimals), size=size, fill=fill,
         text_fill=text_fill)
    return val


def growing_bars(d, fsc, rows, *, x=180, y=840, track_w=900, bar_h=46,
                 label_gap=62, row_gap=140, delay=30, ramp=180,
                 label_size=40, value_size=40, show_values=True,
                 track_fill=(0, 0, 0, 160), value_fill=YEL, max_value=None,
                 value_fmt=None):
    """Batang perbandingan yang tumbuh kiri -> kanan (ease-out cubic).
    rows: [(label, nilai, warna), ...]; panjang batang proporsional terhadap
    nilai terbesar (atau `max_value` bila diisi). Nilai akhir ditulis di ujung
    kanan track. `value_fmt`: fungsi nilai -> string; default fmt_id
    (desimal otomatis: float -> 1 desimal, int -> tanpa desimal).
    Contoh (Baikal, volume air):
        growing_bars(d, fsc, [("BAIKAL", 23600, GRN),
                              ("5 DANAU BESAR", 22700, GRN)],
                     value_fmt=lambda v: f"{v / 1000:.1f} rb".replace(".", ","))
    Contoh (Sahara, luas):
        growing_bars(d, fsc, [("SAHARA", 9.2, YEL),
                              ("AMERIKA SERIKAT", 9.8, (255, 255, 255, 220))])
    Contoh (satu batang tanpa label/nilai, mis. progress rumah):
        growing_bars(d, fsc, [("", 111, YEL)], x=240, y=720, track_w=920,
                     bar_h=32, label_gap=0, row_gap=0, delay=0, ramp=250,
                     show_values=False, track_fill=(0, 0, 0, 120))"""
    if value_fmt is None:
        value_fmt = lambda v: fmt_id(v, 1 if isinstance(v, float) else 0)
    top = max((v for _, v, _ in rows), default=1) if max_value is None else max_value
    frac = ease_out_cubic((fsc - delay) / ramp)
    for i, (label, value, color) in enumerate(rows):
        ry = y + i * row_gap
        if label:
            d.text((x, ry), label, font=F(label_size),
                   fill=(255, 255, 255, 255), anchor="la",
                   stroke_width=6, stroke_fill=(0, 0, 0, 255))
        ty = ry + label_gap
        d.rounded_rectangle([x, ty, x + track_w, ty + bar_h],
                            radius=bar_h // 2, fill=track_fill)
        wdt = int(track_w * value / top * frac)
        if wdt > 4:
            d.rounded_rectangle([x, ty, x + wdt, ty + bar_h],
                                radius=bar_h // 2, fill=color)
        if show_values:
            d.text((x + track_w + 40, ty - 2), value_fmt(value),
                   font=F(value_size), fill=value_fill, anchor="la",
                   stroke_width=6, stroke_fill=(0, 0, 0, 255))


def vertical_gauge(d, fsc, *, x=180, y_top=900, y_bot=2200, width=40,
                   delay=0, ramp=250, fill=YEL, track_fill=(0, 0, 0, 120),
                   label="DASAR", label_size=36):
    """Pengukur vertikal yang terisi dari atas ke bawah (ala Baikal:
    kedalaman 0 -> 1.642 m). Label (mis. 'DASAR') ditulis di bawah pengukur.
    Contoh: vertical_gauge(d, fsc)  # bar kedalaman Baikal"""
    frac = ease_out_cubic((fsc - delay) / ramp)
    d.rounded_rectangle([x, y_top, x + width, y_bot],
                        radius=width // 2, fill=track_fill)
    fill_h = int((y_bot - y_top) * frac)
    if fill_h > 4:
        d.rounded_rectangle([x, y_top, x + width, y_top + fill_h],
                            radius=width // 2, fill=fill)
    if label:
        d.text((x + width + 60, y_bot - 50), label, font=F(label_size),
               fill=(255, 255, 255, 255), anchor="la",
               stroke_width=6, stroke_fill=(0, 0, 0, 255))


def drift_particles(d, fsc, *, n=12, x_lo=0, x_hi=1400, y_lo=300, y_hi=2200,
                    vx=3, vy=2, color=(255, 230, 180), r_min=4, r_max=8):
    """Partikel melayang terus-menerus (pasir / salju / debu / serbuk sari).
    Tiap partikel punya posisi dasar pseudo-acak, digeser (vx, vy) per frame
    dan di-wrap di dalam area — jadi tidak pernah habis. Alpha berkedip
    halus (twinkle) supaya terasa hidup.
    Contoh: drift_particles(d, fsc)  # pasir Sahara (default)
            drift_particles(d, fsc, n=8, vx=0, vy=5, color=(255, 255, 255),
                            r_min=7, r_max=7)  # salju Baikal"""
    w, h = x_hi - x_lo, y_hi - y_lo
    for k in range(n):
        sx = x_lo + (k * 173 + fsc * vx) % w
        sy = y_lo + (k * 260 + fsc * vy) % h
        a = 100 + int(55 * math.sin(fsc * 0.1 + k))
        r = r_min + (k % (r_max - r_min + 1))
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=color + (a,))


def rising_bubbles(d, fsc, *, n=4, x0=1000, y_top=800, y_bot=2100, step=300,
                   speed=6, r=12, alpha=150, color=(255, 255, 255)):
    """Gelembung naik dari bawah ke atas (ala Baikal: obj_depth / obj_seal).
    Tiap gelembung naik `speed` px/frame, lalu muncul lagi dari bawah.
    Contoh: rising_bubbles(d, fsc)  # gelembung di scene bawah air"""
    for k in range(n):
        by = y_bot - ((fsc * speed + k * step) % (y_bot - y_top))
        bx = x0 + k * 80
        d.ellipse([bx - r, by - r, bx + r, by + r],
                  outline=color + (alpha,), width=3)


def pulse_rings(d, fsc, cx, cy, *, n_rings=2, period=400, r0=80, speed=3,
                color=(255, 240, 200), width=5):
    """Cincin denyut mengembang dari satu titik lalu memudar (ala Sahara:
    Mata Sahara / Richat — efek radar). `period` = panjang siklus satu
    cincin (frame); cincin-cincin bergantian supaya selalu ada yang jalan.
    Contoh: pulse_rings(d, fsc, 700, 1244)  # denyut dari pusat Richat"""
    for k in range(n_rings):
        ph = (fsc * speed + k * (period // n_rings)) % period
        r = r0 + ph
        a = int(110 * (1 - ph / period))
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  outline=color + (a,), width=width)


def glow(d, t, cx, cy, *, r=150, color=(255, 235, 140), pulse=2.0,
         rings=((1.0, 18), (0.7, 28))):
    """Halo cahaya berdenyut halus di sekitar satu titik (ala Sahara: halo
    matahari; Baikal: _sun). `t` = waktu detik dalam scene.
    rings: [(skala_radius, alpha_dasar), ...]; alpha berdenyut +-10.
    Contoh: glow(d, t, 200, 580)  # halo di posisi matahari foto
    (Cakram mataharinya sendiri bagian dari background, bukan helper ini.)"""
    for scale, base_a in rings:
        a = int(base_a + 10 * math.sin(t * pulse))
        rr = int(r * scale)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                  fill=color + (max(0, a),))


def flying_birds(d, fsc, *, n=2, y_list=(380, 520), speed=4, x_lo=100,
                 span=1300, color=(40, 20, 40, 255), width=5):
    """Burung terbang melintasi langit (ala Baikal: obj_sunset;
    Sahara: obj_s5). Tiap burung = dua busur; bergerak kiri -> kanan
    lalu muncul lagi dari kiri.
    Contoh: flying_birds(d, fsc)  # 2 burung di langit"""
    for k in range(n):
        bx = x_lo + ((fsc * speed + k * 500) % span)
        by = y_list[k % len(y_list)]
        d.arc([bx - 26, by - 13, bx, by + 13], 180, 360, fill=color, width=width)
        d.arc([bx, by - 13, bx + 26, by + 13], 180, 360, fill=color, width=width)


def apply_framing(canvas, fsc, scene_frames, *, mode="static", zoom_amp=0.08,
                  scene_index=0, anchor=(0.5, 0.5), out_size=(1080, 1920)):
    """Framing latar per scene. `canvas` = gambar BW 1400x2489 (sudah termasuk
    objek animasi). Mengembalikan frame RGB 1080x1920.
    mode="static" (DEFAULT — ATURAN bos 3 Des 2026): crop penuh, tanpa
    zoom-pan. Gerakan datang dari objek animasi, bukan dari latar.
    mode="zoom": zoom-pan bolak-balik ala Baikal asli (scene genap zoom-in,
    ganjil zoom-out). Dipakai hanya kalau bos minta gaya lama.
    Contoh di scene_frame():
        bg = apply_framing(canvas, fsc, SCENE_FRAMES, mode="static")"""
    BW, BH = canvas.size
    W, H = out_size
    if mode == "static":
        return canvas.resize((W, H), Image.BILINEAR).convert("RGB")
    if scene_index % 2 == 0:
        zoom = 1.0 + zoom_amp * (fsc / scene_frames)
    else:
        zoom = 1.0 + zoom_amp - zoom_amp * (fsc / scene_frames)
    cw, ch = BW / zoom, BH / zoom
    x0 = min(max(anchor[0] * BW - cw / 2, 0), BW - cw)
    y0 = min(max(anchor[1] * BH - ch / 2, 0), BH - ch)
    return canvas.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize(
        (W, H), Image.BILINEAR).convert("RGB")
