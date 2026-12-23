#!/usr/bin/env python3
"""Cat Crime Scene: Wordless Comedy -- one square picture, no words in it.

Three original concepts were drafted; only the sharpest is drawn:

1. CHOSEN -- "The Pot Is a Hat Now". The overturned flowerpot is not
   beside the cat, it is ON the cat, worn upside down like a proud
   helmet, one daisy flopping out of it over the cat's ear. Below, the
   spilled soil mound, the uprooted plant and the broken saucer shards
   sit in plain view, and a trail of muddy pawprints walks straight
   from the soil to the cat's feet. The cat sits bolt upright, chin
   high, eyes serenely shut, one muddy paw raised in a dainty little
   "not me" wave. The evidence is worn as a trophy; the face denies
   everything. It reads in one glance at thumbnail size.
2. Rejected -- "Sweeping It Under the Rug". The cat holds a tiny broom
   and sweeps soil under the rug's lifted corner. Charming, but the
   broom and rug corner need a second look to parse, and the brief's
   proud, innocent sitting pose gets lost in the housework.
3. Rejected -- "Throne of Terracotta". The cat sits regally on top of
   the overturned pot like a throne, leaf crown on its head. The crown
   is a familiar gag and sitting ON the pot hides the mess instead of
   staging it beside the suspect.

Pure Python standard library raster drawing (2x supersampled): no
external assets, no network, no lettering anywhere, fully deterministic.
Writes one 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (/output).
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor for smooth edges
IW, IH = W * SS, H * SS

INK = (46, 34, 40)
WALL = (250, 232, 203)
SUN = (255, 205, 118)
FLOOR = (198, 110, 76)
FLOOR_LINE = (170, 86, 58)
RUG = (36, 128, 133)
RUG_RING = (255, 240, 214)
CAT = (244, 141, 52)
CAT_DARK = (203, 100, 32)
CREAM = (255, 238, 214)
PINK = (244, 130, 145)
BLUSH = (250, 170, 150)
TERRA = (196, 84, 52)
TERRA_DARK = (158, 62, 38)
TERRA_LIGHT = (224, 122, 80)
SOIL = (84, 54, 32)
SOIL_DARK = (60, 38, 22)
SOIL_LIGHT = (122, 84, 50)
LEAF = (74, 160, 84)
LEAF_DARK = (50, 124, 62)
WHITE = (255, 253, 248)
GOLD = (255, 196, 64)

buf = bytearray(IW * IH * 3)


def _set(x, y, color):
    if 0 <= x < IW and 0 <= y < IH:
        i = (y * IW + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, y0, x1, y1 = (int(v * SS) for v in (x0, y0, x1, y1))
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(IH, y1)):
        i = (y * IW + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color, outline=0):
    if outline:
        ellipse(cx, cy, rx + outline, ry + outline, INK)
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        x0, x1 = int(cx - half), int(cx + half)
        row = bytes(color) * max(0, x1 - x0)
        yy = max(0, min(IH - 1, y))
        i = (yy * IW + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def circle(cx, cy, r, color, outline=0):
    ellipse(cx, cy, r, r, color, outline)


def polygon(points, color, outline=0):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            row = bytes(color) * max(0, int(b) - int(a))
            yy = max(0, min(IH - 1, y))
            i = (yy * IW + max(0, int(a))) * 3
            buf[i:i + len(row)] = row
    if outline:
        for p, q in zip(points, points[1:] + points[:1]):
            line(p, q, outline, INK)


def line(p, q, width, color):
    dist = math.hypot(q[0] - p[0], q[1] - p[1])
    steps = max(2, int(dist * SS))
    for i in range(steps + 1):
        t = i / steps
        ellipse(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
                width / 2, width / 2, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * r * SS / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + r * math.cos(a), cy + r * math.sin(a),
                width / 2, width / 2, color)


def pawprint(cx, cy, scale, color):
    ellipse(cx, cy, 16 * scale, 13 * scale, color)
    for dx, dy in ((-20, -14), (0, -20), (20, -14)):
        ellipse(cx + dx * scale, cy + dy * scale,
                8 * scale, 10 * scale, color)


def leaf(cx, cy, length, angle, color):
    tip = (cx + length * math.cos(angle), cy + length * math.sin(angle))
    px, py = -math.sin(angle), math.cos(angle)
    w = length * 0.30
    polygon([(cx, cy),
             (cx + length * 0.45 * math.cos(angle) + w * px,
              cy + length * 0.45 * math.sin(angle) + w * py),
             tip,
             (cx + length * 0.45 * math.cos(angle) - w * px,
              cy + length * 0.45 * math.sin(angle) - w * py)],
            color, outline=4)


def draw():
    rng = random.Random(20261223)

    # Room: cream wall, terracotta floor, backdrop sun disc.
    rect(0, 0, W, 712, WALL)
    rect(0, 712, W, H, FLOOR)
    rect(0, 700, W, 716, INK)
    for x in range(-200, W + 200, 170):
        line((x, 716), (x - 90, H), 5, FLOOR_LINE)
    circle(655, 445, 318, SUN)

    # Rug.
    ellipse(512, 892, 468, 112, RUG, outline=7)
    ellipse(512, 892, 408, 88, RUG_RING)
    ellipse(512, 892, 372, 76, RUG)

    # --- The mess, stage left -------------------------------------------
    # Spilled soil mound with speckles.
    ellipse(238, 868, 218, 74, SOIL, outline=7)
    ellipse(238, 838, 164, 56, SOIL_LIGHT, outline=5)
    ellipse(238, 818, 104, 38, SOIL, outline=5)
    for x, y, r in ((150, 826, 20), (320, 820, 17), (238, 792, 15),
                    (196, 806, 13), (286, 800, 12)):
        circle(x, y, r, SOIL_DARK, outline=4)
    for _ in range(90):
        a, rr = rng.uniform(0, 6.283), rng.random() ** 0.5
        x = 238 + 200 * rr * math.cos(a)
        y = 856 + 58 * rr * math.sin(a)
        ellipse(x, y, rng.uniform(3, 8), rng.uniform(2, 5),
                rng.choice((SOIL_DARK, SOIL_LIGHT, SOIL)))
    # Soil scattered beyond the mound, toward the cat.
    for _ in range(46):
        x = rng.uniform(90, 560)
        y = rng.uniform(880, 968)
        ellipse(x, y, rng.uniform(3, 7), rng.uniform(2, 4),
                rng.choice((SOIL, SOIL_DARK)))
    # Uprooted plant lying on its side, roots in the soil.
    line((250, 828), (128, 768), 13, LEAF_DARK)
    for cx, cy, ln, ang in ((150, 762, 92, -2.75), (178, 788, 84, -2.25),
                            (128, 800, 78, -3.05), (205, 806, 70, -1.85),
                            (108, 748, 66, -2.45)):
        leaf(cx, cy, ln, ang, LEAF)
    circle(150, 742, 17, GOLD, outline=4)
    for i in range(8):
        a = i * math.pi / 4
        ellipse(150 + 30 * math.cos(a), 742 + 30 * math.sin(a),
                15, 15, WHITE, outline=3)
    circle(150, 742, 16, GOLD, outline=4)
    # Broken saucer shards.
    polygon([(356, 918), (448, 896), (470, 936), (392, 952)], TERRA,
            outline=6)
    polygon([(392, 952), (470, 936), (452, 962)], TERRA_LIGHT, outline=5)
    polygon([(96, 934), (168, 920), (182, 950), (118, 960)], TERRA_DARK,
            outline=6)

    # Muddy pawprint trail: soil -> cat. The smoking gun.
    for cx, cy, s in ((392, 946, 0.9), (462, 974, 0.95), (532, 950, 1.0)):
        pawprint(cx, cy, s, SOIL_DARK)

    # --- The suspect, stage right ---------------------------------------
    # Tail curling smugly around the base, striped tip.
    arc(655, 800, 238, math.radians(18), math.radians(168), 58, CAT)
    arc(655, 800, 238, math.radians(18), math.radians(168), 58, CAT)
    for ang in (30, 52, 74):
        a = math.radians(ang)
        x, y = 655 + 238 * math.cos(a), 800 + 238 * math.sin(a)
        line((x - 24 * math.cos(a), y - 24 * math.sin(a)),
             (x + 24 * math.cos(a), y + 24 * math.sin(a)), 20, CAT_DARK)
    ellipse(893, 874, 44, 34, CAT, outline=6)
    line((872, 848), (884, 900), 16, CAT_DARK)

    # Haunches and proud upright body.
    ellipse(520, 822, 92, 104, CAT, outline=7)
    ellipse(792, 822, 92, 104, CAT, outline=7)
    ellipse(656, 650, 188, 238, CAT, outline=8)
    ellipse(656, 700, 112, 168, CREAM)
    for dx in (-150, 150):                      # flank stripes
        for dy in (-70, -10, 50):
            line((656 + dx, 650 + dy), (656 + dx * 0.78, 662 + dy),
                 17, CAT_DARK)
    # Mud splatters on the chest: more evidence.
    for x, y, r in ((612, 612, 9), (700, 668, 7), (640, 730, 6),
                    (688, 586, 5)):
        ellipse(x, y, r, r * 0.75, SOIL)

    # One front leg planted, paw muddy at the toes.
    polygon([(716, 720), (776, 720), (782, 906), (710, 906)], CAT,
             outline=7)
    ellipse(746, 912, 52, 30, CAT, outline=6)
    for dx in (-26, 0, 26):
        line((746 + dx, 892), (746 + dx, 918), 6, INK)
    ellipse(724, 928, 13, 8, SOIL)
    ellipse(766, 930, 11, 7, SOIL_DARK)

    # The other paw raised in a dainty "not me" wave -- muddy pads out.
    line((548, 652), (456, 552), 78, INK)
    line((548, 652), (456, 552), 62, CAT)
    circle(442, 532, 56, CAT, outline=7)
    ellipse(442, 548, 27, 22, SOIL)             # main pad, caked in soil
    for dx, dy in ((-34, -26), (-12, -38), (12, -38), (34, -26)):
        ellipse(442 + dx, 532 + dy, 12, 15, SOIL_DARK)
    for dx in (-34, -12, 12, 34):               # toe separations
        line((442 + dx, 500), (442 + dx, 518), 5, INK)

    # Head, chin high.
    polygon([(524, 318), (500, 196), (606, 258)], CAT, outline=7)   # ears
    polygon([(788, 318), (812, 196), (706, 258)], CAT, outline=7)
    polygon([(532, 292), (522, 224), (580, 260)], PINK)
    polygon([(780, 292), (790, 224), (732, 260)], PINK)
    circle(656, 378, 168, CAT, outline=8)
    ellipse(656, 452, 96, 66, CREAM)            # muzzle
    for dx in (-138, 138):                      # cheek stripes
        line((656 + dx, 410), (656 + dx * 0.82, 424), 15, CAT_DARK)
        line((656 + dx, 452), (656 + dx * 0.84, 458), 15, CAT_DARK)
    ellipse(540, 462, 34, 20, BLUSH)
    ellipse(772, 462, 34, 20, BLUSH)

    # Serenely shut eyes, raised brows: total innocence.
    arc(578, 398, 40, math.radians(15), math.radians(165), 13, INK)
    arc(734, 398, 40, math.radians(15), math.radians(165), 13, INK)
    arc(578, 356, 42, math.radians(205), math.radians(335), 10, CAT_DARK)
    arc(734, 356, 42, math.radians(205), math.radians(335), 10, CAT_DARK)
    # Nose and smug little mouth.
    polygon([(634, 438), (678, 438), (656, 464)], PINK, outline=5)
    arc(638, 466, 19, math.radians(10), math.radians(150), 8, INK)
    arc(674, 466, 19, math.radians(30), math.radians(170), 8, INK)
    # Whiskers.
    for sgn in (-1, 1):
        for dy, tilt in ((-16, -22), (2, 0), (20, 22)):
            line((656 + sgn * 92, 452 + dy),
                 (656 + sgn * 196, 452 + dy + tilt), 6, INK)

    # --- The trophy: overturned pot worn as a helmet ---------------------
    polygon([(540, 238), (772, 238), (728, 92), (584, 92)], TERRA,
            outline=8)
    rect(508, 224, 804, 282, TERRA_DARK)        # rim band
    line((508, 224), (804, 224), 9, INK)
    line((508, 282), (804, 282), 9, INK)
    line((508, 224), (508, 282), 9, INK)
    line((804, 224), (804, 282), 9, INK)
    ellipse(656, 150, 30, 17, TERRA_DARK, outline=5)   # drainage hole
    line((584, 92), (728, 92), 9, INK)
    for x, y, r in ((596, 196, 10), (716, 176, 8), (656, 262, 7),
                    (752, 252, 6)):             # soil smudges on the pot
        ellipse(x, y, r, r * 0.7, SOIL)
    # One daisy flopping out of the pot, over the cat's ear.
    arc(742, 210, 118, math.radians(-96), math.radians(-6), 12, LEAF_DARK)
    leaf(806, 150, 64, -0.5, LEAF)
    for i in range(9):
        a = i * 2 * math.pi / 9
        ellipse(868 + 36 * math.cos(a), 196 + 36 * math.sin(a),
                19, 19, WHITE, outline=4)
    circle(868, 196, 21, GOLD, outline=5)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * IW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += buf[i]
                    acc[1] += buf[i + 1]
                    acc[2] += buf[i + 2]
            n = SS * SS
            raw += bytes((acc[0] // n, acc[1] // n, acc[2] // n))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    os.chmod(path, 0o644)
    print(f"wrote {path}: {W}x{H} PNG, {size} bytes, no lettering")


if __name__ == "__main__":
    main()
