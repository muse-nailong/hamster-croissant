import math
import os
import struct
import zlib

SIZE = 1024
assert SIZE <= 1024

W = H = SIZE
px = bytearray(W * H * 3)


def put(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(color)
        else:
            for k in range(3):
                px[i + k] = int(px[i + k] * (1 - alpha) + color[k] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, angle=0.0, alpha=1.0):
    ca, sa = math.cos(angle), math.sin(angle)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                put(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, 0.0, alpha)


def polygon(points, color, alpha=1.0):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        for x in range(max(0, int(min(xs))), min(W, int(max(xs)) + 1)):
            inside = False
            j = len(points) - 1
            for i in range(len(points)):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, color, alpha)


def line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    r = width / 2
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color, alpha)


def polyline(points, width, color, alpha=1.0):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], width, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
    steps = 90
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


# ---- warm kitchen wall with a soft vertical gradient ----
for y in range(H):
    t = y / H
    rect(0, y, W, y + 1, (int(252 - 28 * t), int(231 - 42 * t), int(196 - 52 * t)))
# faint wall tiles
for x in range(0, W + 1, 128):
    line(x, 0, x, 672, 3, (238, 205, 165), 0.55)
for y in range(0, 673, 112):
    line(0, y, W, y, 3, (238, 205, 165), 0.55)

# arched window, upper right, morning light
ellipse(838, 168, 128, 128, (146, 96, 62))
rect(710, 168, 966, 356, (146, 96, 62))
ellipse(838, 168, 110, 110, (190, 226, 238))
rect(728, 168, 948, 338, (190, 226, 238))
circle(892, 128, 34, (255, 214, 92))
ellipse(790, 150, 52, 22, (255, 252, 244))
ellipse(826, 138, 38, 20, (255, 252, 244))
ellipse(770, 286, 74, 30, (150, 196, 140))
ellipse(902, 300, 70, 34, (132, 186, 128))
line(838, 60, 838, 338, 10, (146, 96, 62))
line(728, 220, 948, 220, 10, (146, 96, 62))
rect(700, 338, 976, 362, (128, 80, 50))

# shelf with jars, upper left (no labels, no text)
rect(56, 208, 392, 228, (150, 98, 60))
rect(56, 228, 392, 238, (120, 74, 44))
for jx, jw, jh, jc in [(84, 62, 92, (244, 190, 120)), (166, 52, 70, (198, 220, 190)),
                       (236, 66, 102, (238, 170, 150)), (320, 48, 64, (190, 210, 232))]:
    rect(jx, 208 - jh, jx + jw, 208, jc)
    ellipse(jx + jw / 2, 208 - jh, jw / 2, 12, jc)
    rect(jx + 4, 208 - jh - 18, jx + jw - 4, 208 - jh - 2, (128, 80, 50))
    ellipse(jx + jw * 0.34, 208 - jh * 0.55, 8, jh * 0.3, (255, 255, 255), 0.0, 0.35)

# hanging lamp with a warm glow
line(512, 0, 512, 86, 7, (110, 72, 48))
circle(512, 150, 150, (255, 222, 140), 0.20)
circle(512, 150, 96, (255, 226, 150), 0.18)
polygon([(448, 148), (576, 148), (536, 84), (488, 84)], (214, 96, 74))
ellipse(512, 150, 64, 14, (255, 238, 180))
circle(512, 158, 20, (255, 214, 110))

# ---- counter top and front ----
polygon([(0, 672), (1024, 672), (1024, 1024), (0, 1024)], (196, 132, 82))
rect(0, 672, W, 694, (222, 160, 102))
for y in (742, 822, 906, 982):
    line(0, y, W, y - 14, 5, (168, 106, 62), 0.7)
for x in range(-200, 1200, 260):
    line(x, 1024, x + 130, 694, 4, (176, 114, 68), 0.45)
rect(0, 672, W, 680, (240, 186, 124))

# gingham cloth under the croissant
polygon([(420, 742), (962, 722), (1002, 842), (452, 866)], (250, 246, 238))
for i in range(7):
    x = 452 + i * 78
    polygon([(x, 738 - i * 2), (x + 38, 737 - i * 2), (x + 66, 858 - i * 3), (x + 28, 860 - i * 3)],
            (226, 110, 104), 0.45)
for j in range(3):
    y = 762 + j * 36
    polygon([(428 + j * 8, y), (968 + j * 10, y - 18), (972 + j * 10, y), (432 + j * 8, y + 18)],
            (226, 110, 104), 0.45)

# soft shadows
ellipse(700, 792, 272, 46, (120, 72, 40), 0.0, 0.35)
ellipse(252, 796, 168, 38, (120, 72, 40), 0.0, 0.35)

# ---- the giant croissant: fat middle, tapered curving tips ----
segments = [  # cx, cy, rx, ry, angle
    (452, 646, 62, 44, 0.65),
    (522, 578, 86, 66, 0.45),
    (606, 524, 104, 86, 0.22),
    (700, 502, 116, 98, 0.0),
    (794, 524, 104, 86, -0.22),
    (876, 578, 86, 66, -0.45),
    (944, 646, 58, 42, -0.65),
]
for cx, cy, rx, ry, a in segments:
    ellipse(cx, cy + 7, rx + 7, ry + 7, (146, 82, 34), a)
for i, (cx, cy, rx, ry, a) in enumerate(segments):
    base = (232, 156, 74) if i % 2 == 0 else (240, 170, 88)
    ellipse(cx, cy, rx, ry, base, a)
    ellipse(cx - rx * 0.18, cy - ry * 0.34, rx * 0.55, ry * 0.42, (250, 196, 116), a, 0.85)
    ellipse(cx + rx * 0.24, cy + ry * 0.42, rx * 0.58, ry * 0.4, (198, 116, 48), a, 0.55)
# baked segment grooves
for cx, cy, rx, ry, a in segments[1:-1]:
    arc(cx, cy, rx * 0.82, ry * 0.9, math.pi * 0.72, math.pi * 1.55, 9, (160, 92, 38), 0.8)
    arc(cx, cy, rx * 0.55, ry * 0.62, math.pi * 0.8, math.pi * 1.45, 6, (176, 104, 44), 0.6)
# flaky speckles
for sx, sy in [(640, 462), (716, 448), (786, 478), (566, 526), (848, 540), (692, 548),
               (612, 574), (758, 586), (500, 604), (902, 610), (664, 500), (736, 512)]:
    ellipse(sx, sy, 16, 7, (176, 100, 42), 0.4, 0.75)

# rope harness looped around the croissant's near tip
arc(500, 600, 74, 84, math.pi * 0.35, math.pi * 1.85, 13, (122, 88, 52))
arc(500, 600, 74, 84, math.pi * 0.35, math.pi * 1.85, 5, (176, 138, 86))

# ---- taut rope from hamster paws to the croissant ----
line(372, 598, 462, 622, 15, (122, 88, 52))
line(372, 592, 462, 616, 6, (190, 150, 96))
for t in (0.18, 0.38, 0.58, 0.78):
    rx_ = 372 + 90 * t
    ry_ = 598 + 24 * t
    line(rx_ - 6, ry_ - 9, rx_ + 6, ry_ + 9, 5, (96, 66, 38))

# strain / motion marks
for x0, y0, x1, y1 in [(96, 470, 48, 448), (88, 540, 36, 540), (104, 612, 56, 634),
                       (430, 500, 478, 478), (452, 700, 404, 722)]:
    line(x0, y0, x1, y1, 9, (196, 130, 80), 0.8)

# ---- the hamster, leaning back and heaving ----
FUR = (238, 178, 110)
FUR_D = (206, 138, 76)
CREAM = (255, 240, 216)
INK = (74, 48, 34)
PINK = (244, 150, 150)

# braced feet first (behind body)
ellipse(168, 782, 62, 26, FUR_D, -0.25)
ellipse(318, 788, 64, 26, FUR_D, 0.18)
for fx, fy in [(128, 776), (152, 786), (292, 796), (318, 800)]:
    line(fx, fy - 8, fx - 4, fy + 8, 5, INK, 0.55)
# tail puff
circle(140, 700, 30, CREAM)
circle(140, 700, 30, FUR, 0.25)
# body leaning away from the load
ellipse(252, 656, 118, 104, FUR_D, -0.32)
ellipse(248, 648, 110, 97, FUR, -0.32)
ellipse(232, 676, 70, 66, CREAM, -0.32)
# back stripe
arc(262, 640, 96, 84, math.pi * 0.95, math.pi * 1.55, 16, FUR_D, 0.8)

# ears
circle(146, 452, 40, FUR_D)
circle(146, 452, 24, PINK)
circle(282, 440, 42, FUR_D)
circle(282, 440, 25, PINK)
# head
circle(214, 540, 104, FUR_D)
circle(214, 534, 98, FUR)
# big cheek pouches
ellipse(152, 586, 56, 48, CREAM, 0.2)
ellipse(278, 582, 54, 46, CREAM, -0.2)
ellipse(214, 606, 62, 44, CREAM)
# forehead tuft
polyline([(196, 444), (208, 414), (224, 442)], 10, FUR_D)
polyline([(224, 442), (242, 416), (250, 446)], 10, FUR_D)

# straining face: squeezed-shut eye, slanted brow, gritted teeth
polyline([(238, 512), (272, 530), (238, 550)], 11, INK)          # > eye
polyline([(230, 488), (278, 502)], 11, INK)                       # brow
ellipse(196, 574, 20, 13, (250, 170, 160), 0.0, 0.85)             # blush
ellipse(214, 562, 13, 9, (232, 110, 118))                         # nose
# gritted-teeth grimace
polygon([(176, 606), (252, 600), (248, 640), (182, 644)], (255, 255, 252))
polyline([(176, 606), (252, 600), (248, 640), (182, 644), (176, 606)], 7, INK)
line(176, 624, 250, 619, 5, INK)
for tx in (196, 214, 232):
    line(tx, 603, tx - 2, 642, 4, INK, 0.8)
# whiskers swept back by effort
for wy, dy in [(556, -16), (574, 0), (592, 16)]:
    line(150, wy, 84, wy + dy, 4, INK, 0.6)
    line(282, wy - 6, 336, wy - 6 + dy, 4, INK, 0.45)

# arms stretched to the rope, paws gripping
line(310, 632, 376, 606, 34, FUR_D)
line(306, 626, 372, 600, 28, FUR)
line(296, 668, 368, 626, 30, FUR_D)
line(294, 662, 364, 622, 24, FUR)
circle(378, 600, 22, FUR)
circle(370, 624, 20, FUR)
for gx, gy in [(368, 588), (382, 592), (360, 614), (374, 618)]:
    line(gx, gy, gx + 10, gy + 10, 5, INK, 0.6)

# flying sweat drops
for sx, sy, s in [(96, 420, 1.0), (150, 372, 0.8), (316, 386, 0.9), (368, 448, 0.7), (64, 500, 0.75)]:
    polygon([(sx, sy - 30 * s), (sx - 16 * s, sy + 12 * s), (sx + 16 * s, sy + 12 * s)], (110, 186, 232))
    circle(sx, sy + 12 * s, 16 * s, (110, 186, 232))
    circle(sx - 5 * s, sy + 6 * s, 5 * s, (220, 244, 255))

# crumbs and flour dust along the drag path
for cx, cy, r in [(420, 806, 13), (486, 838, 10), (556, 812, 12), (640, 848, 9),
                  (726, 824, 11), (812, 850, 9), (896, 820, 12), (372, 846, 8),
                  (300, 858, 9), (520, 776, 8), (676, 786, 8), (858, 780, 9)]:
    ellipse(cx, cy, r, r * 0.7, (214, 142, 70))
    ellipse(cx - r * 0.3, cy - r * 0.3, r * 0.45, r * 0.3, (244, 188, 116))
for fx, fy in [(392, 760), (452, 788), (612, 762), (768, 770), (216, 824), (120, 800)]:
    ellipse(fx, fy, 30, 10, (255, 250, 240), 0.0, 0.5)


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
assert len(png) < 1024 * 1024

os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
print(f"wrote /output/entry.png {W}x{H} {len(png)} bytes")
