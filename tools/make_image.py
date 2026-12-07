#!/usr/bin/env python3
"""Draw the 1024x1024 frontpage for make.fun news-image-20261206.

Sunday 6 December 2026, final edition closed 23:59 GMT: 42 dated stories
(13 pictured main cards + 29 ALSO items), a numbers band with
cross-references, a GMT timeline, a world map with numbered pins, a
three-class DATE CHECK audit and a four-tier HOW SURE legend. Every DUE
item from the 05:25 GMT first edition is replaced by its actual result.
Fully deterministic: fixed layout, fixed text, no randomness, no network.
Two runs produce byte-identical output.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

FDIR = "/usr/share/fonts/truetype/dejavu/"
SERIF = FDIR + "DejaVuSerif-Bold.ttf"
SERIF_R = FDIR + "DejaVuSerif.ttf"
SERIF_I = FDIR + "DejaVuSerif.ttf"
SANS = FDIR + "DejaVuSans.ttf"
SANSB = FDIR + "DejaVuSans-Bold.ttf"

BLACK = (16, 16, 20)
WHITE = (255, 255, 255)
PAPER = (250, 248, 243)
INK = (24, 24, 28)
NAVY = (18, 42, 92)
RED = (178, 24, 32)
DRED = (140, 16, 24)
GOLD = (246, 214, 160)
GREY = (92, 96, 104)
LGREY = (216, 214, 208)
GREEN = (22, 122, 62)
BLUE = (28, 84, 160)
AMBER = (196, 118, 10)
PURPLE = (104, 52, 140)
TEAL = (10, 116, 120)

TIER_COLORS = {
    "OFFICIAL": GREEN,
    "CONFIRMED": BLUE,
    "REPORTED": AMBER,
    "CLAIM": RED,
    "DUE": PURPLE,
}


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(d, text, f):
    return d.textbbox((0, 0), text, font=f)[2]


def wrap(d, text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if tw(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(d, x, y, text, f, color, maxw, leading, max_lines=None):
    lines = wrap(d, text, f, maxw)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=f, fill=color)
        y += leading
    return y


def badge(d, x, y, text, fill=RED):
    f = font(SANSB, 11)
    w_ = tw(d, text, f) + 12
    d.rounded_rectangle([x, y, x + w_, y + 17], radius=3, fill=fill)
    d.text((x + 6, y + 2.5), text, font=f, fill=WHITE)
    return w_


def status_chip(d, x, y, status):
    color = TIER_COLORS.get(status.split()[0], GREY)
    f = font(SANSB, 7.5)
    w_ = tw(d, status, f) + 8
    d.rounded_rectangle([x, y, x + w_, y + 12], radius=2, fill=color)
    d.text((x + 4, y + 2), status, font=f, fill=WHITE)
    return w_


def masthead(d):
    d.rectangle([0, 0, W, 118], fill=BLACK)
    f_small = font(SANSB, 12.5)
    d.text((18, 9), "THE WORLD IN ONE DAY", font=f_small, fill=WHITE)
    d.text((18, 26), "EVERY STORY DATED AND SOURCED", font=font(SANS, 9.5),
           fill=(170, 180, 205))
    right_lines = ["42 stories", "6 CONTINENTS - 13 PICTURED",
                   "ALL DATED 6 DEC - TIMES GMT"]
    ry = 8
    for i, ln in enumerate(right_lines):
        f = font(SANSB, 12.5) if i == 0 else font(SANS, 9.5)
        d.text((W - 18 - tw(d, ln, f), ry), ln, font=f,
               fill=WHITE if i == 0 else (170, 180, 205))
        ry += 15 if i == 0 else 13
    f_date = font(SERIF, 47)
    date = "Sunday 6 December 2026"
    d.text(((W - tw(d, date, f_date)) / 2, 34), date, font=f_date, fill=WHITE)
    f_sub = font(SERIF_I, 15)
    sub = ("Barrow wins third term - Verstappen's last-lap win - "
           "Eisenkot forms a government")
    d.text(((W - tw(d, sub, f_sub)) / 2, 88), sub, font=f_sub, fill=GOLD)
    sub2 = "Trump beats Wu 10-6 - Bitcoin rebounds - Hormuz claim still unverified"
    d.text(((W - tw(d, sub2, f_sub)) / 2, 105), sub2, font=font(SERIF_I, 12.5),
           fill=(220, 200, 170))


NUMBERS = [
    ("39.25%", "1", "BARROW FINAL SHARE"),
    ("127", "2", "RUSSIAN DRONES OVERNIGHT"),
    ("5", "3", "TANKERS IN IRGC CLAIM"),
    ("47", "4", "EISENKOT SEATS OF 120"),
    ("$47,201", "5", "BITCOIN SUNDAY CLOSE"),
    ("10-6", "10", "TRUMP BEATS WU, UK FINAL"),
]


def numbers_band(d, y0=120):
    d.rectangle([0, y0, W, y0 + 52], fill=PAPER)
    d.line([0, y0, W, y0], fill=RED, width=3)
    d.line([0, y0 + 52, W, y0 + 52], fill=LGREY, width=1)
    f_lab = font(SANSB, 9)
    d.text((18, y0 + 4), "SUNDAY IN NUMBERS", font=f_lab, fill=DRED)
    f_num = font(SERIF, 26)
    f_sup = font(SERIF, 12)
    f_cap = font(SANSB, 8.5)
    cell = (W - 36) / 6
    for i, (num, ref, cap) in enumerate(NUMBERS):
        cx = 18 + cell * i + cell / 2
        nw = tw(d, num, f_num)
        d.text((cx - nw / 2, y0 + 13), num, font=f_num, fill=DRED)
        d.text((cx + nw / 2 + 2, y0 + 13), ref, font=f_sup, fill=DRED)
        d.text((cx - tw(d, cap, f_cap) / 2, y0 + 42), cap, font=f_cap,
               fill=GREY)


TIMELINE = [
    ("00:41", "Redkino hit"),
    ("06:03", "M5.6 Java"),
    ("09:15", "F2 decider"),
    ("12:21", "M5.6 PNG"),
    ("13:00", "F1 Abu Dhabi"),
    ("14:00", "Tyne-Wear"),
    ("16:30", "N. London"),
    ("17:00", "CFP bracket"),
    ("19:13", "Gambia result"),
    ("21:59", "Trump + Eisenkot"),
]


def timeline(d, y0=174):
    d.rectangle([0, y0, W, y0 + 46], fill=(238, 240, 244))
    f_lab = font(SANSB, 8.5)
    d.text((18, y0 + 3), "SUNDAY ON THE CLOCK (GMT)", font=f_lab, fill=NAVY)
    x0, x1 = 44, W - 44
    ly = y0 + 32
    d.line([x0, ly, x1, ly], fill=NAVY, width=2)
    f_t = font(SANSB, 8.5)
    f_c = font(SANS, 7.5)
    n = len(TIMELINE)
    for i, (t, cap) in enumerate(TIMELINE):
        cx = x0 + (x1 - x0) * i / (n - 1)
        d.ellipse([cx - 3.5, ly - 3.5, cx + 3.5, ly + 3.5], fill=RED)
        d.text((cx - tw(d, t, f_t) / 2, y0 + 20), t, font=f_t, fill=INK)
        d.text((cx - tw(d, cap, f_c) / 2, ly + 5), cap, font=f_c, fill=GREY)


def sky(d, x, y, w, h, top, bottom):
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.rectangle([x, y + h * i / steps, x + w, y + h * (i + 1) / steps],
                    fill=c)


def sc_gambia(d, x, y, w, h):
    sky(d, x, y, w, h, (250, 236, 200), (240, 210, 150))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(150, 108, 62))
    # three marble drums
    drums = [(0.06, (30, 120, 70)), (0.24, (200, 60, 50)), (0.42, (240, 170, 30))]
    for fx, col in drums:
        dx = x + w * fx
        dw, dh = w * 0.15, h * 0.52
        dy = y + h * 0.78 - dh
        d.rectangle([dx, dy, dx + dw, dy + dh], fill=col)
        d.ellipse([dx, dy - 5, dx + dw, dy + 5], fill=(90, 60, 30))
        for mx, my in [(0.3, 0.25), (0.6, 0.4), (0.45, 0.6), (0.7, 0.75)]:
            cx, cy = dx + dw * mx, dy + dh * my
            d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(245, 245, 240),
                      outline=(110, 110, 110))
    d.text((x + 8, y + 5), "MARBLE VOTING", font=font(SANSB, 8.5),
           fill=(100, 60, 20))
    # percentage bars on the right
    bx = x + w * 0.62
    bw = w * 0.22
    rows = [("BARROW", 39.25, (30, 120, 70)), ("DARBOE", 34.50, (200, 60, 50)),
            ("BENSOUDA", 13.5, (240, 170, 30))]
    f = font(SANSB, 8)
    by = y + 4
    for name, pct, col in rows:
        d.text((bx, by), name, font=f, fill=INK)
        d.rectangle([bx, by + 10, bx + bw, by + 17], fill=(225, 220, 205))
        d.rectangle([bx, by + 10, bx + bw * pct / 60.0, by + 17], fill=col)
        d.text((bx + bw + 3, by + 9), f"{pct:.1f}%", font=f, fill=INK)
        by += 20
    d.text((bx, by + 1), "53/53 - TURNOUT 68.8%", font=font(SANSB, 8.5), fill=DRED)


def sc_redkino(d, x, y, w, h):
    sky(d, x, y, w, h, (40, 48, 84), (120, 90, 90))
    gy = y + h * 0.78
    d.rectangle([x, gy, x + w, y + h], fill=(52, 50, 56))
    # plant buildings and chimneys
    d.rectangle([x + w * 0.18, gy - h * 0.34, x + w * 0.62, gy],
                fill=(96, 98, 108))
    for fx in (0.26, 0.40, 0.54):
        cx = x + w * fx
        d.rectangle([cx, gy - h * 0.62, cx + w * 0.045, gy - h * 0.30],
                    fill=(120, 122, 132))
    d.rectangle([x + w * 0.66, gy - h * 0.22, x + w * 0.86, gy],
                fill=(80, 82, 92))
    # explosion bursts
    for fx, fy, r in [(0.34, 0.44, 11), (0.52, 0.34, 14), (0.70, 0.48, 9)]:
        cx, cy = x + w * fx, y + h * fy
        for ang in range(0, 360, 30):
            import math
            ex = cx + r * 1.7 * math.cos(math.radians(ang))
            ey = cy + r * 1.7 * math.sin(math.radians(ang))
            d.line([cx, cy, ex, ey], fill=(255, 170, 60), width=3)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 120, 40))
        d.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55,
                   cy + r * 0.55], fill=(255, 210, 90))
    # incoming drone silhouettes
    for fx, fy in [(0.12, 0.16), (0.84, 0.12)]:
        cx, cy = x + w * fx, y + h * fy
        d.line([cx - 12, cy, cx + 12, cy], fill=(230, 230, 235), width=3)
        d.line([cx, cy - 5, cx, cy + 5], fill=(230, 230, 235), width=3)
    lab = "130 KM N OF MOSCOW"
    d.rectangle([x + w - tw(d, lab, font(SANSB, 8.5)) - 14, y + 4,
                 x + w - 4, y + 18], fill=(24, 26, 40))
    d.text((x + w - tw(d, lab, font(SANSB, 8.5)) - 9, y + 6), lab,
           font=font(SANSB, 8.5), fill=WHITE)


def sc_hormuz(d, x, y, w, h):
    sky(d, x, y, w, h, (250, 214, 160), (240, 180, 120))
    # sea
    d.rectangle([x, y + h * 0.52, x + w, y + h], fill=(30, 90, 140))
    for i in range(6):
        wy = y + h * (0.58 + i * 0.07)
        d.line([x + 6, wy, x + w - 6, wy], fill=(70, 130, 180), width=1)
    # headlands
    d.polygon([(x, y + h * 0.52), (x + w * 0.30, y + h * 0.38),
               (x + w * 0.44, y + h * 0.52)], fill=(170, 130, 80))
    d.polygon([(x + w, y + h * 0.52), (x + w * 0.78, y + h * 0.42),
               (x + w * 0.64, y + h * 0.52)], fill=(160, 120, 74))
    # tankers
    def tanker(cx, cy, tw_, burning):
        d.polygon([(cx - tw_ / 2, cy), (cx + tw_ / 2, cy),
                   (cx + tw_ / 2 - 6, cy + 9), (cx - tw_ / 2 + 6, cy + 9)],
                  fill=(40, 44, 52))
        d.rectangle([cx - tw_ / 2 + 4, cy - 7, cx - tw_ / 2 + 14, cy],
                    fill=(200, 205, 212))
        d.rectangle([cx - 8, cy - 5, cx + tw_ / 2 - 6, cy], fill=(150, 60, 50))
        if burning:
            for fx, fh in [(-0.1, 16), (0.12, 22), (0.3, 13)]:
                fx_ = cx + tw_ * fx
                d.polygon([(fx_ - 5, cy - 5), (fx_ + 5, cy - 5),
                           (fx_, cy - 5 - fh)], fill=(255, 130, 40))
                d.polygon([(fx_ - 2.5, cy - 5), (fx_ + 2.5, cy - 5),
                           (fx_, cy - 5 - fh * 0.6)], fill=(255, 205, 80))
    tanker(x + w * 0.36, y + h * 0.60, w * 0.30, True)
    tanker(x + w * 0.72, y + h * 0.70, w * 0.24, False)
    tanker(x + w * 0.40, y + h * 0.84, w * 0.20, True)
    d.text((x + 8, y + 6), "STRAIT OF HORMUZ", font=font(SANSB, 8.5),
           fill=(90, 50, 20))
    d.text((x + 8, y + 18), "IRGC CLAIM - UNVERIFIED", font=font(SANSB, 8.5),
           fill=DRED)


def sc_knesset(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(242, 240, 232))
    f = font(SANSB, 8)
    bx = x + 8
    bw = w - 16
    scale = 70.0
    # stacked seat bar: 47 signed + 7 UTJ + 8 Ra'am against the 61 line
    by = y + 15
    segs = [("47", 47, NAVY), ("7", 7, (120, 90, 160)), ("8", 8, (40, 140, 90))]
    cx = bx
    for lab, seats, col in segs:
        sw_ = bw * seats / scale
        d.rectangle([cx, by, cx + sw_, by + 16], fill=col)
        d.text((cx + sw_ / 2 - tw(d, lab, f) / 2, by + 3), lab, font=f,
               fill=WHITE)
        cx += sw_
    lx = bx + bw * 61 / scale
    d.line([lx, by - 6, lx, by + 22], fill=RED, width=2)
    d.text((lx - 8, by - 14), "61", font=font(SANSB, 9), fill=RED)
    d.text((x + 56, by + 20), "SIGNED 47 - UTJ 7 - RA'AM 8", font=f, fill=INK)
    d.text((x + 56, by + 30), "VOTE IN 7 DAYS: SIMPLE MAJ.", font=f, fill=GREY)


def sc_btc(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 26, 36))
    pts = [("3 DEC $52,853", 52853), ("$45,500", 45500),
           ("LOW $40,833", 40833), ("CLOSE $47,201", 47201)]
    lo, hi = 38000, 56000
    px0, px1 = x + 18, x + w - 18
    py0, py1 = y + 22, y + h - 12
    coords = []
    for i, (lab, val) in enumerate(pts):
        cx = px0 + (px1 - px0) * i / (len(pts) - 1)
        cy = py1 - (py1 - py0) * (val - lo) / (hi - lo)
        coords.append((cx, cy, lab, val))
    d.line([(c[0], c[1]) for c in coords], fill=(255, 170, 60), width=3)
    f = font(SANSB, 8)
    for cx, cy, lab, val in coords:
        d.ellipse([cx - 3.5, cy - 3.5, cx + 3.5, cy + 3.5],
                  fill=(255, 210, 120))
        vx = max(x + 2, min(cx - tw(d, lab, f) / 2, x + w - tw(d, lab, f) - 2))
        d.text((vx, cy - 14), lab, font=f, fill=(255, 190, 150))
    title = "BITCOIN, USD"
    d.text((x + w - 8 - tw(d, title, font(SANSB, 8.5)), y + 4), title,
           font=font(SANSB, 8.5), fill=(200, 205, 220))


def sc_clock(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 242, 248))
    cx, cy, r = x + w * 0.34, y + h * 0.44, min(w, h) * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=NAVY,
              width=3)
    import math
    for hr in range(12):
        a = math.radians(hr * 30 - 90)
        d.line([cx + r * 0.82 * math.cos(a), cy + r * 0.82 * math.sin(a),
                cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a)],
               fill=NAVY, width=2)
    # hands at 21:00
    a_h = math.radians(9 * 30 - 90)
    d.line([cx, cy, cx + r * 0.55 * math.cos(a_h), cy + r * 0.55 * math.sin(a_h)],
           fill=RED, width=4)
    d.line([cx, cy, cx, cy - r * 0.8], fill=INK, width=3)
    d.text((cx - 14, cy + r + 3), "21:00 ET", font=font(SANSB, 8.5), fill=RED)
    # session bars
    bx = x + w * 0.56
    bw = w * 0.40
    f = font(SANSB, 7.5)
    d.text((bx, y + 6), "OLD 6.5 HRS", font=f, fill=GREY)
    d.rectangle([bx, y + 17, bx + bw * 6.5 / 24, y + 25], fill=(170, 176, 188))
    d.text((bx, y + 29), "NEW 23 HRS", font=f, fill=NAVY)
    d.rectangle([bx, y + 40, bx + bw * 23 / 24, y + 48], fill=NAVY)
    d.text((bx, y + 51), "LIMIT ORDERS", font=f, fill=GREY)


def sc_f1(d, x, y, w, h):
    sky(d, x, y, w, h, (250, 190, 120), (240, 150, 100))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(70, 70, 78))
    d.line([x, y + h * 0.80, x + w, y + h * 0.80], fill=WHITE, width=2)
    # car silhouette
    cy = y + h * 0.70
    d.polygon([(x + w * 0.14, cy), (x + w * 0.30, cy - 10), (x + w * 0.46, cy - 12),
               (x + w * 0.52, cy - 24), (x + w * 0.64, cy - 24),
               (x + w * 0.70, cy - 10), (x + w * 0.86, cy - 6),
               (x + w * 0.88, cy)], fill=(200, 40, 40))
    d.rectangle([x + w * 0.80, cy - 22, x + w * 0.88, cy - 12], fill=(160, 30, 30))
    for fx in (0.26, 0.74):
        cx = x + w * fx
        d.ellipse([cx - 11, cy - 4, cx + 11, cy + 18], fill=(24, 24, 28))
        d.ellipse([cx - 4, cy + 3, cx + 4, cy + 11], fill=(190, 190, 195))
    # chequered flag
    fx, fy = x + w * 0.82, y + 8
    d.line([fx, fy, fx, fy + 34], fill=INK, width=2)
    for r_ in range(3):
        for c_ in range(4):
            col = BLACK if (r_ + c_) % 2 == 0 else WHITE
            d.rectangle([fx + 1 + c_ * 6, fy + r_ * 6, fx + 7 + c_ * 6,
                         fy + 6 + r_ * 6], fill=col, outline=(150, 150, 150))
    f = font(SANSB, 8.5)
    d.text((x + 8, y + 5), "VERSTAPPEN WINS, LAP 57 PASS", font=f, fill=(90, 40, 20))
    d.text((x + 8, y + 17), "PIASTRI +1.672 - ANT 3RD", font=f, fill=(90, 40, 20))


def sc_derby(d, x, y, w, h):
    sky(d, x, y, w, h, (140, 180, 220), (200, 220, 240))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(40, 140, 70))
    d.line([x + w / 2, y + h * 0.66, x + w / 2, y + h], fill=WHITE, width=2)
    d.ellipse([x + w / 2 - 16, y + h * 0.78 - 8, x + w / 2 + 16,
               y + h * 0.78 + 8], outline=WHITE, width=2)
    # stadium stand
    d.rectangle([x + w * 0.08, y + h * 0.46, x + w * 0.92, y + h * 0.66],
                fill=(60, 64, 78))
    for i in range(40):
        sx = x + w * 0.10 + (w * 0.80) * (i % 20) / 19
        sy = y + h * 0.51 + (i // 20) * 7
        col = [(230, 230, 230), (200, 40, 40), (30, 30, 34), (240, 200, 60)][i % 4]
        d.ellipse([sx - 2.5, sy - 2.5, sx + 2.5, sy + 2.5], fill=col)
    d.rectangle([x + w * 0.08, y + h * 0.40, x + w * 0.92, y + h * 0.46],
                fill=(40, 44, 56))
    # ball
    bx, by = x + w * 0.72, y + h * 0.84
    d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=WHITE, outline=INK)
    d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=INK)
    f = font(SANSB, 8.5)
    d.text((x + 8, y + 3), "NEWCASTLE 0-1 SUNDERLAND", font=f, fill=NAVY)
    d.text((x + 8, y + 13), "TOTTENHAM 1-1 ARSENAL", font=f, fill=NAVY)


def sc_cfp(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 242, 236))
    f = font(SANSB, 8.5)
    # Top-four seeds with byes, then the 12-team field box
    champs = ["1 GEORGIA", "2 UTAH", "3 NOTRE DAME", "4 WAKE FOREST"]
    cy = y + 5
    for nm in champs:
        d.text((x + 8, cy), nm, font=f, fill=NAVY)
        tx_ = x + 8 + tw(d, nm, f) + 5
        d.line([tx_, cy + 5, tx_ + 3, cy + 8], fill=GREEN, width=2)
        d.line([tx_ + 3, cy + 8, tx_ + 8, cy + 1], fill=GREEN, width=2)
        cy += 10.5
    bx = x + w * 0.58
    d.rectangle([bx, y + 5, bx + w * 0.36, y + 50], fill=WHITE,
                outline=RED, width=2)
    d.text((bx + w * 0.18 - tw(d, "12", font(SERIF, 22)) / 2, y + 7), "12",
           font=font(SERIF, 22), fill=RED)
    d.text((bx + w * 0.18 - tw(d, "TEAM FIELD", f) / 2, y + 29), "TEAM FIELD",
           font=f, fill=INK)
    d.text((bx + w * 0.18 - tw(d, "INDIANA 9TH", f) / 2, y + 39), "INDIANA 9TH",
           font=f, fill=RED)


def sc_snooker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 60, 40))
    tx, ty, tw_, th = x + 12, y + 8, w - 24, h - 16
    d.rectangle([tx, ty, tx + tw_, ty + th], fill=(24, 120, 64),
                outline=(90, 60, 30), width=4)
    # pockets
    for px, py in [(tx, ty), (tx + tw_ / 2, ty), (tx + tw_, ty),
                   (tx, ty + th), (tx + tw_ / 2, ty + th), (tx + tw_, ty + th)]:
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(16, 16, 16))
    # baulk line + D
    d.line([tx + tw_ * 0.22, ty, tx + tw_ * 0.22, ty + th], fill=WHITE, width=1)
    d.arc([tx + tw_ * 0.22 - 14, ty + th / 2 - 14, tx + tw_ * 0.22 + 14,
           ty + th / 2 + 14], start=270, end=90, fill=WHITE, width=1)
    # balls: reds triangle + colours
    import math
    bx = tx + tw_ * 0.72
    by = ty + th / 2
    for r_ in range(4):
        for c_ in range(r_ + 1):
            cx = bx + r_ * 8
            cy = by + (c_ - r_ / 2) * 8
            d.ellipse([cx - 3.5, cy - 3.5, cx + 3.5, cy + 3.5],
                      fill=(200, 30, 30))
    d.ellipse([bx - 12, by - 3.5, bx - 5, by + 3.5], fill=(240, 160, 180))
    d.ellipse([tx + tw_ * 0.16, by - 3.5, tx + tw_ * 0.16 + 7, by + 3.5],
              fill=WHITE)
    d.ellipse([tx + tw_ * 0.45, by - 3.5, tx + tw_ * 0.45 + 7, by + 3.5],
              fill=(30, 60, 200))


def sc_gaza(d, x, y, w, h):
    sky(d, x, y, w, h, (120, 130, 150), (170, 175, 185))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(110, 96, 80))
    # flooded ground
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(90, 120, 150))
    # tents
    for i, fx in enumerate([0.08, 0.30, 0.52, 0.74]):
        tx = x + w * fx
        tw_ = w * 0.20
        ty = y + h * 0.70
        col = (235, 230, 215) if i % 2 == 0 else (210, 200, 180)
        d.polygon([(tx, ty), (tx + tw_ / 2, ty - h * 0.26), (tx + tw_, ty)],
                  fill=col, outline=(120, 110, 90))
        d.polygon([(tx + tw_ * 0.38, ty), (tx + tw_ / 2, ty - h * 0.14),
                   (tx + tw_ * 0.62, ty)], fill=(90, 80, 64))
    # rain
    for i in range(26):
        rx = x + 6 + (w - 12) * (i % 13) / 12
        ry = y + 20 + (i // 13) * 14 + (i % 3) * 4
        d.line([rx, ry, rx - 3, ry + 9], fill=(200, 220, 240), width=2)
    f = font(SANSB, 8.5)
    lab = "GAZA CITY - SABIH KILLED, 6 DEAD"
    d.rectangle([x + 4, y + 3, x + tw(d, lab, f) + 12, y + 16],
                fill=(70, 78, 95))
    d.text((x + 8, y + 5), lab, font=f, fill=WHITE)


def sc_lebanon(d, x, y, w, h):
    sky(d, x, y, w, h, (240, 220, 180), (230, 200, 160))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(140, 128, 110))
    # buildings
    for fx, fh in [(0.04, 0.42), (0.24, 0.55), (0.72, 0.48), (0.88, 0.38)]:
        bx = x + w * fx
        d.rectangle([bx, y + h * 0.66 - h * fh, bx + w * 0.13, y + h * 0.66],
                    fill=(180, 168, 150), outline=(140, 128, 110))
    # crowd
    for i in range(30):
        cx = x + w * 0.08 + w * 0.84 * (i % 15) / 14
        cy = y + h * 0.74 + (i // 15) * 13
        col = [(40, 40, 44), (200, 180, 60), (120, 60, 40), (60, 80, 120)][i % 4]
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=col)
        d.rectangle([cx - 3, cy + 3, cx + 3, cy + 10], fill=col)
    # flags
    for fx in (0.30, 0.55, 0.78):
        fx_ = x + w * fx
        d.line([fx_, y + h * 0.44, fx_, y + h * 0.72], fill=INK, width=2)
        d.rectangle([fx_, y + h * 0.44, fx_ + 16, y + h * 0.44 + 5],
                    fill=(200, 40, 40))
        d.rectangle([fx_, y + h * 0.44 + 5, fx_ + 16, y + h * 0.44 + 10],
                    fill=WHITE)
        d.rectangle([fx_, y + h * 0.44 + 10, fx_ + 16, y + h * 0.44 + 15],
                    fill=(200, 40, 40))
    f = font(SANSB, 8.5)
    lab = "BEIRUT - DAY 6"
    d.rectangle([x + 4, y + 3, x + tw(d, lab, f) + 12, y + 16],
                fill=(250, 240, 215))
    d.text((x + 8, y + 5), lab, font=f, fill=(100, 60, 30))


def sc_australia(d, x, y, w, h):
    sky(d, x, y, w, h, (250, 200, 120), (250, 230, 180))
    # sun
    cx, cy, r = x + w * 0.24, y + h * 0.52, 14
    import math
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([cx + r * 1.15 * math.cos(a), cy + r * 1.15 * math.sin(a),
                cx + r * 1.5 * math.cos(a), cy + r * 1.5 * math.sin(a)],
               fill=(240, 160, 40), width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 190, 60))
    # wind swirls
    for i, wy in enumerate([0.55, 0.68, 0.81]):
        yy = y + h * wy
        d.arc([x + w * 0.45, yy - 8, x + w * 0.72, yy + 8], start=200,
              end=340, fill=(90, 140, 190), width=3)
        d.line([x + w * 0.55, yy, x + w * 0.95, yy], fill=(90, 140, 190),
               width=3)
    # thermometer
    tx = x + w * 0.86
    d.rectangle([tx, y + 12, tx + 8, y + h - 22], fill=WHITE, outline=INK)
    d.rectangle([tx + 2, y + h * 0.30, tx + 6, y + h - 22], fill=RED)
    d.ellipse([tx - 3, y + h - 26, tx + 11, y + h - 12], fill=RED)
    f = font(SANSB, 8.5)
    d.text((x + 8, y + 5), "SYDNEY GUSTS 63 KM/H", font=f, fill=(120, 60, 20))


BIG_CARDS = [
    {
        "num": "1", "place": "GAMBIA", "field": "ELECTION",
        "status": "OFFICIAL", "scene": sc_gambia, "badge": "39.25%",
        "headline": "Barrow wins third term as IEC declares result",
        "body": ("All 53 constituencies in: Barrow 309,774 votes (39.25%), "
                 "Darboe 34.50%, Bensouda over 13%. Turnout 68.8%."),
        "source": "IEC via Reuters, Sun; QTV declaration",
        "why": "Single round, no runoff: under four votes in ten was enough to keep power.",
    },
    {
        "num": "2", "place": "RUSSIA-UKRAINE", "field": "WAR",
        "status": "REPORTED", "scene": sc_redkino, "badge": "127 DRONES",
        "headline": "Ukraine hits missile-fuel plant; 127 drones overnight",
        "body": ("10+ blasts at Redkino, 130 km N of Moscow, maker of Kh-101 "
                 "fuel parts. Russia fired 127 drones; 13 killed, 62 hurt."),
        "source": "Kyiv Independent 00:41 GMT; Ukraine AF",
        "why": "Both sides target the other's war machine: fuel plants and city power.",
    },
    {
        "num": "3", "place": "MIDDLE EAST", "field": "ENERGY WAR",
        "status": "CLAIM", "scene": sc_hormuz, "badge": "5 TANKERS",
        "headline": "Five-tanker claim unverified; US disables Fogas",
        "body": ("IRGC: five tankers burned Sat evening, GPS off, no names. "
                 "Sun: Iran says one hit a mine; CENTCOM disabled Fogas."),
        "source": "IRGC; CENTCOM; UKMTO",
        "why": "A fifth of world oil passes Hormuz; claims alone can move oil prices.",
    },
]

SMALL_CARDS = [
    {
        "num": "4", "place": "ISRAEL", "field": "POLITICS",
        "status": "CONFIRMED", "scene": sc_knesset, "badge": "47/61",
        "headline": "Eisenkot tells Herzog: I have a government",
        "body": ("Notified Sun before midnight: 47 signed seats, vote "
                 "within 7 days. Netanyahu stays caretaker for now."),
        "source": "AP; Reuters; CNN, 6 Dec",
    },
    {
        "num": "5", "place": "GLOBAL", "field": "CRYPTO",
        "status": "CONFIRMED", "scene": sc_btc, "badge": "$47,201",
        "headline": "Bitcoin rebounds 9.6% Sunday to $47,201 close",
        "body": ("From Sat's $40,833 low, lowest since Jan 2024. Week "
                 "still about -22% despite Sunday's bounce."),
        "source": "Finnhub daily candle, 6 Dec UTC",
    },
    {
        "num": "6", "place": "US", "field": "MARKETS",
        "status": "OFFICIAL", "scene": sc_clock, "badge": "23/5",
        "headline": "Wall Street goes 23/5 from tonight ET",
        "body": ("Nasdaq, NYSE Arca, Cboe EDGX, MEMX, 24X open 21:00 ET "
                 "Sun (02:00 GMT Mon): 23-hour trading begins."),
        "source": "Nasdaq Trader Alert 2026-77; WSJ",
    },
    {
        "num": "7", "place": "UAE", "field": "MOTORSPORT",
        "status": "CONFIRMED", "scene": sc_f1, "badge": "VER WINS",
        "headline": "Verstappen passes Piastri on penultimate lap",
        "body": ("Abu Dhabi: Verstappen 1st, Piastri +1.672, Antonelli "
                 "3rd. Russell 3rd overall; Hadjar pole to 8th."),
        "source": "Formula1.com; FIA Doc 63, 6 Dec",
    },
    {
        "num": "8", "place": "UK", "field": "FOOTBALL",
        "status": "CONFIRMED", "scene": sc_derby, "badge": "1-0 + 1-1",
        "headline": "Sunderland stun Newcastle; Gabriel saves Arsenal",
        "body": ("Hume penalty: Newcastle 0-1 Sunderland. Kudus overhead, "
                 "Gabriel 74': Tottenham 1-1 Arsenal."),
        "source": "Premier League; Reuters, 6 Dec",
    },
    {
        "num": "9", "place": "US", "field": "COLLEGE FB",
        "status": "OFFICIAL", "scene": sc_cfp, "badge": "12 TEAMS",
        "headline": "CFP bracket set: Georgia 1, Indiana 9th on road",
        "body": ("Byes: Georgia, Utah, Notre Dame, Wake Forest. USC and "
                 "Alabama out; Boise State takes 12th seed."),
        "source": "CFP committee via NBC; USA TODAY",
    },
    {
        "num": "10", "place": "UK", "field": "SNOOKER",
        "status": "CONFIRMED", "scene": sc_snooker, "badge": "10-6",
        "headline": "Trump beats Wu 10-6 for third UK title",
        "body": ("York Barbican, ended 21:59 GMT. Trump takes GBP 312,500; "
                 "Wu, beaten finalist, is new world No.1 Mon."),
        "source": "WST; TNT Sports, 6 Dec",
    },
    {
        "num": "11", "place": "GAZA", "field": "GAZA WAR",
        "status": "CONFIRMED", "scene": sc_gaza, "badge": "6 DEAD",
        "headline": "Israel kills Hamas chief Sabih; Hamas confirms",
        "body": ("Pre-dawn Gaza City strike killed Nafez Sabih and 3 "
                 "commanders; 6 dead incl. 2 children, 12 hurt."),
        "source": "IDF/Shin Bet; Hamas; Gaza Health Min.",
    },
    {
        "num": "12", "place": "LEBANON", "field": "PROTEST",
        "status": "REPORTED", "scene": sc_lebanon, "badge": "DAY 6",
        "headline": "Day 6: airport road blocked, Aoun urges calm",
        "body": ("Hezbollah supporters block Beirut airport routes over "
                 "explosives case. 80+ security staff hurt since Tue."),
        "source": "Reuters; NNA; Al Jazeera, 6 Dec",
    },
    {
        "num": "13", "place": "AUSTRALIA", "field": "WEATHER",
        "status": "OFFICIAL", "scene": sc_australia, "badge": "63 KM/H",
        "headline": "Sydney gusts 63 km/h as Perth heat builds",
        "body": ("Damaging-wind warning for Sydney Sun afternoon; Perth "
                 "33C Sun, 39C forecast Mon. Darwin heatwave too."),
        "source": "BoM, 6 Dec",
    },
]


def card_header(d, x, y, w, card):
    d.ellipse([x + 2, y + 2, x + 24, y + 24], fill=RED)
    f_num = font(SANSB, 11)
    num = card["num"]
    d.text((x + 13 - tw(d, num, f_num) / 2, y + 6), num, font=f_num,
           fill=WHITE)
    f = font(SANSB, 8.5)
    d.text((x + 29, y + 6), f"{card['place']} - {card['field']}", font=f,
           fill=NAVY)
    status = card["status"]
    sw = tw(d, status, font(SANSB, 7.5)) + 8
    status_chip(d, x + w - sw - 2, y + 5, status)


def big_card(d, x, y, w, h, card):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LGREY, width=1)
    card_header(d, x, y, w, card)
    sy = y + 27
    sh = 78
    card["scene"](d, x + 3, sy, w - 6, sh)
    badge(d, x + 8, sy + sh - 22, card["badge"])
    ty = sy + sh + 5
    ty = draw_wrap(d, x + 8, ty, card["headline"], font(SERIF, 14.5), INK,
                   w - 16, 16, max_lines=2)
    ty = draw_wrap(d, x + 8, ty + 1, card["body"], font(SANS, 9.5),
                   (48, 50, 56), w - 16, 12, max_lines=3)
    wy = y + h - 44
    d.rectangle([x + 6, wy, x + w - 6, wy + 28], fill=(244, 238, 226))
    d.text((x + 10, wy + 2), "WHY IT MATTERS", font=font(SANSB, 7.5),
           fill=DRED)
    draw_wrap(d, x + 10, wy + 12, card["why"], font(SANS, 8.5),
              (48, 50, 56), w - 20, 10.5, max_lines=2)
    d.text((x + 8, y + h - 13), card["source"], font=font(SANS, 8),
           fill=GREY)


def small_card(d, x, y, w, h, card):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LGREY, width=1)
    card_header(d, x, y, w, card)
    sy = y + 25
    sh = 56
    card["scene"](d, x + 3, sy, w - 6, sh)
    badge(d, x + 7, sy + sh - 21, card["badge"])
    ty = sy + sh + 4
    ty = draw_wrap(d, x + 7, ty, card["headline"], font(SERIF, 11), INK,
                   w - 14, 12.5, max_lines=2)
    ty = draw_wrap(d, x + 7, ty + 1, card["body"], font(SANS, 8.5),
                   (48, 50, 56), w - 14, 10, max_lines=3)
    d.text((x + 7, y + h - 12), card["source"], font=font(SANS, 7.5),
           fill=GREY)


ALSO = [
    ("14", "CONFIRMED", "F2: Dunne champion, Tsolov out lap 1; Ugochukwu wins [FIA]"),
    ("15", "REPORTED", "Nigeria Plateau toll Sun: Amnesty 72, local count 80 [AP]"),
    ("16", "CONFIRMED", "Indiana 31-21 UCLA: Big Ten title, early Sun GMT [USA TODAY]"),
    ("17", "OFFICIAL", "Ukraine-IMF staff deal Sun on $1.6bn tranche [IMF]"),
    ("18", "OFFICIAL", "M5.6 quake E Java 06:03 GMT, 589 km deep [USGS]"),
    ("19", "OFFICIAL", "M5.6 D'Entrecasteaux Is. 12:21 GMT, green alert [USGS]"),
    ("20", "OFFICIAL", "M5.3 W of Kupang, Indonesia 17:33 GMT [USGS]"),
    ("21", "CONFIRMED", "CENTCOM Sun: F-16 loss Fri was friendly fire [CENTCOM]"),
    ("22", "CONFIRMED", "Everton 2-2 Fulham: twice led, twice pegged back [PL]"),
    ("23", "CONFIRMED", "NFL early finals: Lions 20-12, Bears 27-9, 49ers 33-23 [ESPN]"),
    ("24", "CONFIRMED", "Red Bull 485 beat McLaren 484 for 3rd, provisional [FIA]"),
    ("25", "CONFIRMED", "Norris 5-sec penalty drops him 5th; McLaren may appeal [FIA]"),
    ("26", "REPORTED", "Gaza tents: 103,630 hit since 7 Nov, rain due [Gaza media]"),
    ("27", "CONFIRMED", "Wu breaks 121 in comeback 8-3 to 8-6, still loses [WST]"),
    ("28", "CONFIRMED", "Sunderland: 3rd straight Tyne-Wear win, Hume pen [Reuters]"),
    ("29", "CONFIRMED", "Arsenal: 4th straight draw, still 4 pts clear [Reuters]"),
    ("30", "CONFIRMED", "CFP snubs: USC first out, Alabama next [CFP]"),
    ("31", "OFFICIAL", "Ukraine hourly blackouts in force nationwide [Ukrenergo]"),
    ("32", "REPORTED", "Zaporizhzhia tree strike Sat wounds 5, incl. toddler [Kyiv Ind.]"),
    ("33", "CONFIRMED", "Sabih funeral Sun in Gaza City; 3 commanders also dead [Hamas]"),
    ("34", "OFFICIAL", "UP voter-list camps Sun 10:00-16:00 IST [ECI]"),
    ("35", "CONFIRMED", "Police chiefs' conference ends in Tirupati [PIB]"),
    ("36", "CONFIRMED", "Spain overseas-vote count to Mon; Congress 23 Dec [El Pais]"),
    ("37", "CONFIRMED", "Fujairah: two projectile hits since Friday [UKMTO]"),
    ("38", "REPORTED", "Boy, 5, drowned N of Khan Younis in storm [Al Jazeera]"),
    ("39", "OFFICIAL", "Darwin heatwave warning; Sydney gusts 63 km/h [BoM]"),
    ("40", "CONFIRMED", "Hadjar pole to 8th ends 11-year Abu Dhabi streak [F1]"),
    ("41", "CONFIRMED", "Eisenkot down 48 to 47 after ally defects [AP]"),
    ("42", "CONFIRMED", "Oil futures open 23:00 GMT Sun under Hormuz watch [CME]"),
]


def also_block(d, x, y, w):
    d.text((x, y), "ALSO TODAY - 29 MORE DATED STORIES",
           font=font(SANSB, 11), fill=NAVY)
    d.line([x, y + 16, x + w, y + 16], fill=RED, width=2)
    f = font(SANS, 8)
    f_num = font(SANSB, 8)
    col_w = (w - 12) / 2
    cols = [ALSO[:15], ALSO[15:]]
    for ci, col in enumerate(cols):
        cx = x + ci * (col_w + 12)
        cy = y + 21
        for num, tier, text in col:
            d.rectangle([cx, cy + 1, cx + 7, cy + 8],
                        fill=TIER_COLORS[tier])
            d.text((cx + 10, cy), num, font=f_num, fill=DRED)
            cy = draw_wrap(d, cx + 27, cy, text, f, INK, col_w - 27, 9.5,
                           max_lines=2)
            cy += 2.2
    return cy


CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-85, 66),
     (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 44), (-74, 40),
     (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29),
     (-97, 26), (-97, 22), (-94, 18), (-90, 15), (-83, 9), (-79, 9),
     (-83, 15), (-87, 16), (-92, 15), (-97, 16), (-102, 18), (-105, 20),
     (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 46),
     (-130, 54), (-140, 60), (-152, 58), (-162, 60)],
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3),
     (-35, -8), (-39, -13), (-40, -22), (-48, -26), (-52, -33), (-58, -39),
     (-62, -41), (-65, -45), (-67, -50), (-68, -55), (-71, -54), (-73, -46),
     (-73, -37), (-70, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4),
     (-80, 1), (-77, 4)],
    [(-6, 35), (10, 37), (20, 32), (30, 31), (34, 28), (35, 24), (38, 20),
     (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10),
     (38, -18), (35, -24), (32, -29), (26, -34), (19, -35), (17, -32),
     (14, -22), (13, -12), (9, -1), (9, 4), (4, 6), (-2, 5), (-8, 5),
     (-13, 8), (-17, 15), (-16, 21), (-15, 25), (-10, 29)],
    [(-9, 43), (-2, 44), (0, 46), (-5, 48), (0, 49), (5, 50), (8, 54),
     (8, 57), (12, 56), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60),
     (28, 66), (25, 71), (18, 69), (12, 65), (5, 60), (5, 58), (0, 52),
     (-2, 50), (-5, 48)],
    [(-5, 50), (-3, 53), (-2, 55), (-4, 58), (-7, 58), (-8, 55), (-6, 52)],
    [(30, 60), (40, 64), (50, 68), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 66), (178, 65), (170, 60), (162, 56), (156, 51),
     (142, 50), (141, 45), (135, 40), (129, 38), (126, 40), (122, 38),
     (120, 34), (122, 30), (118, 25), (110, 20), (108, 15), (105, 9),
     (103, 2), (100, 6), (98, 10), (95, 16), (92, 21), (88, 22), (85, 19),
     (80, 13), (77, 8), (72, 20), (66, 25), (61, 25), (57, 26), (50, 29),
     (48, 30), (44, 29), (42, 20), (39, 21), (35, 28), (34, 31), (36, 36),
     (30, 36), (27, 37), (30, 41), (30, 46), (28, 50), (30, 55)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (142, -11),
     (142, -17), (140, -18), (136, -15), (135, -12), (132, -11), (130, -13),
     (126, -14), (122, -17), (118, -20)],
]

PINS = [
    ("1", -15, 13), ("2", 37, 57), ("3", 56, 26), ("4", 35, 31),
    ("5", -30, -8), ("6", -74, 40), ("7", 54, 24), ("8", -3, 53),
    ("9", -86, 40), ("10", 0, 54), ("11", 34, 31), ("12", 37, 34),
    ("13", 151, -34),
]


def world_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 234, 244),
                outline=LGREY, width=1)

    def proj(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (84 - lat) / 138 * h)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(196, 210, 180),
                  outline=(150, 165, 140))
    f = font(SANSB, 7.5)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=WHITE, width=1)
        d.text((px - tw(d, num, f) / 2, py - 4.5), num, font=f, fill=WHITE)
    d.text((x + 5, y + h - 13), "MAIN STORIES 1-13 (5 = GLOBAL)",
           font=font(SANSB, 7.5), fill=NAVY)


DATE_CHECK = [
    ("EARLIER - NOT TODAY:",
     "F-16 downed Fri, friendly-fire finding Sun - Hadjar pole Sat, "
     "race Sun - Gambia voting Sat, result Sun - Nigeria attacks "
     "Thu-Sat, toll raised Sun - Hasan execution Sat"),
    ("CARRIED OVER - TODAY'S NEW FACT:",
     "Hormuz blasts Sat evening, mine claim Sun - Lebanon day 6 Sun - "
     "Gaza tents toll to Sun rain - Ukraine blackouts in force Sun"),
    ("NOT YET:",
     "Knesset confidence vote in 7 days - CFP 18-19 Dec - Wu No.1 Mon - "
     "23/5 night session 02:00 GMT Mon - McLaren appeal - Perth 39C Mon"),
]


def date_check(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(252, 240, 238), outline=RED,
                width=2)
    d.text((x + 8, y + 4), "DATE CHECK - EVERY STORY AUDITED TO 6 DEC",
           font=font(SANSB, 9.5), fill=DRED)
    cy = y + 17
    for head, body in DATE_CHECK:
        d.text((x + 8, cy), head, font=font(SANSB, 7.5), fill=DRED)
        cy = draw_wrap(d, x + 8, cy + 9, body, font(SANS, 7.5),
                       (60, 40, 40), w - 16, 9)
        cy += 2


def how_sure(d, y0):
    d.rectangle([0, y0, W, H], fill=BLACK)
    d.text((18, y0 + 5), "HOW SURE", font=font(SANSB, 10), fill=WHITE)
    tiers = [
        ("OFFICIAL", "authority stated it"),
        ("CONFIRMED", "two+ sources"),
        ("REPORTED", "one credible source"),
        ("CLAIM", "asserted, unverified"),
    ]
    x = 100
    f = font(SANS, 8.5)
    fb = font(SANSB, 8.5)
    for name, defn in tiers:
        d.rectangle([x, y0 + 7, x + 8, y0 + 15], fill=TIER_COLORS[name])
        d.text((x + 11, y0 + 5), name, font=fb, fill=WHITE)
        x += 11 + tw(d, name, fb) + 4
        d.text((x, y0 + 5), defn, font=f, fill=(190, 198, 214))
        x += tw(d, defn, f) + 14
    note = "Pictures are drawings, not photos."
    d.text((W - 18 - tw(d, note, f), y0 + 5), note, font=f,
           fill=(190, 198, 214))
    d.text((18, y0 + 20),
           "Sources named on every card. Times GMT. Final edition closed "
           "23:59 GMT, 6 Dec 2026. No DUE items remain.",
           font=font(SANS, 8), fill=(150, 160, 182))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    masthead(d)
    numbers_band(d, 120)
    timeline(d, 174)
    # big row
    bw, bh, by = 326, 224, 226
    for i, card in enumerate(BIG_CARDS):
        big_card(d, 14 + i * (bw + 10), by, bw, bh, card)
    # small rows
    sw, sh = 192, 156
    for r in range(2):
        ry = 458 + r * (sh + 8)
        for c in range(5):
            card = SMALL_CARDS[r * 5 + c]
            small_card(d, 14 + c * (sw + 8), ry, sw, sh, card)
    # bottom band
    bottom_y = 786
    world_map(d, 14, bottom_y, 332, 82)
    date_check(d, 14, bottom_y + 86, 332, 112)
    also_block(d, 358, bottom_y, 652)
    how_sure(d, H - 38)
    img.save("entry.png", format="PNG")
    print("wrote entry.png")


if __name__ == "__main__":
    main()
