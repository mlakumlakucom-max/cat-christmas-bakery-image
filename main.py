"""A Cat Secretly Running a Christmas Bakery.

Pure-stdlib procedural illustration: a 1024x1024 PNG drawn pixel by pixel
with math/os/struct/zlib only (no Pillow, no numpy).
"""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


# ---------------------------------------------------------------- primitives
def _span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    row = bytes(color) * (x1 - x0 + 1)
    buf[i:i + len(row)] = row


def _span_alpha(y, x0, x1, color, alpha):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    r, g, b = color
    ia = 1.0 - alpha
    for x in range(x0, x1 + 1):
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * ia + r * alpha)
        buf[i + 1] = int(buf[i + 1] * ia + g * alpha)
        buf[i + 2] = int(buf[i + 2] * ia + b * alpha)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        _span(y, x0, x1, color)


def rect_alpha(x0, y0, x1, y1, color, alpha):
    for y in range(int(y0), int(y1) + 1):
        _span_alpha(y, x0, x1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for dy in range(-int(ry), int(ry) + 1):
        t = 1.0 - (dy / ry) ** 2
        if t < 0:
            continue
        dx = rx * math.sqrt(t)
        if alpha >= 1.0:
            _span(int(cy) + dy, cx - dx, cx + dx, color)
        else:
            _span_alpha(int(cy) + dy, cx - dx, cx + dx, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def rrect(x0, y0, x1, y1, rad, color):
    rect(x0 + rad, y0, x1 - rad, y1, color)
    rect(x0, y0 + rad, x1, y1 - rad, color)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        circle(cx, cy, rad, color)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            if alpha >= 1.0:
                _span(y, xs[i], xs[i + 1], color)
            else:
                _span_alpha(y, xs[i], xs[i + 1], color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / max(1.0, width * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / max(1.0, width * 0.4)))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), width / 2, color, alpha)


def speckles(x0, y0, x1, y1, count, color, rmax, seed, alpha=1.0):
    for i in range(count):
        fx = abs(math.sin(i * 12.9898 + seed) * 43758.5453) % 1.0
        fy = abs(math.sin(i * 78.233 + seed * 2.7) * 12543.123) % 1.0
        r = 1.0 + (i % 5) / 5.0 * rmax
        circle(x0 + fx * (x1 - x0), y0 + fy * (y1 - y0), r, color, alpha)


# ------------------------------------------------------------------- palette
NIGHT = (26, 38, 70)
WALL_TOP = (34, 44, 78)
WALL_BOT = (96, 58, 66)
CREAM = (252, 240, 214)
PAPER = (246, 231, 199)
WOOD_D = (92, 52, 32)
WOOD = (140, 84, 46)
WOOD_L = (196, 132, 74)
ORANGE = (238, 140, 52)
ORANGE_D = (196, 96, 32)
ORANGE_L = (252, 178, 92)
PINK = (244, 150, 150)
RED = (190, 44, 48)
RED_D = (146, 30, 38)
GREEN = (44, 110, 62)
GREEN_D = (28, 78, 46)
GREEN_L = (82, 156, 88)
GOLD = (246, 190, 74)
BROWN_COOKIE = (156, 94, 44)
BRICK = (150, 70, 54)
BRICK_D = (116, 50, 42)
FIRE = (252, 150, 44)
FIRE_Y = (255, 216, 110)


# ------------------------------------------------------------------- helpers
def gingerbread(cx, cy, s, icing=True):
    """A little gingerbread person, s = overall half-height."""
    line(cx - s * 0.72, cy - s * 0.18, cx + s * 0.72, cy - s * 0.18,
         s * 0.34, BROWN_COOKIE)                       # arms
    line(cx, cy + s * 0.25, cx - s * 0.42, cy + s * 0.95, s * 0.36, BROWN_COOKIE)
    line(cx, cy + s * 0.25, cx + s * 0.42, cy + s * 0.95, s * 0.36, BROWN_COOKIE)
    ellipse(cx, cy + s * 0.08, s * 0.42, s * 0.52, BROWN_COOKIE)   # body
    circle(cx, cy - s * 0.62, s * 0.38, BROWN_COOKIE)               # head
    if icing:
        circle(cx - s * 0.14, cy - s * 0.68, s * 0.055, CREAM)
        circle(cx + s * 0.14, cy - s * 0.68, s * 0.055, CREAM)
        arc(cx, cy - s * 0.58, s * 0.16, s * 0.13, 0.25, math.pi - 0.25,
            max(2.0, s * 0.06), CREAM)
        for j, col in enumerate((RED, GREEN_L, GOLD)):
            circle(cx, cy - s * 0.12 + j * s * 0.26, s * 0.085, col)
        for sx in (-1, 1):
            circle(cx + sx * s * 0.66, cy - s * 0.18, s * 0.07, CREAM)
            circle(cx + sx * s * 0.40, cy + s * 0.90, s * 0.07, CREAM)


def paw_print(cx, cy, s, color, alpha=0.85, tilt=0.0):
    ellipse(cx, cy, s * 0.62, s * 0.5, color, alpha)
    for dx, dy in ((-0.85, -0.72), (-0.3, -1.0), (0.3, -1.0), (0.85, -0.72)):
        rx = dx * math.cos(tilt) - dy * math.sin(tilt)
        ry = dx * math.sin(tilt) + dy * math.cos(tilt)
        ellipse(cx + rx * s, cy + ry * s, s * 0.26, s * 0.34, color, alpha)


def bauble(cx, cy, r, color):
    circle(cx, cy, r, color)
    circle(cx - r * 0.35, cy - r * 0.35, max(1.5, r * 0.28), (255, 246, 225))
    rect(cx - 2, cy - r - 5, cx + 2, cy - r + 1, GOLD)


def bulb(cx, cy, color):
    circle(cx, cy, 17, color, alpha=0.20)
    circle(cx, cy, 10, color, alpha=0.35)
    circle(cx, cy, 5.5, color)
    circle(cx - 1.5, cy - 1.5, 2, (255, 252, 240))


def jar(cx, base_y, w, h, fill, lid):
    rrect(cx - w / 2, base_y - h, cx + w / 2, base_y, 9, (226, 232, 230))
    rrect(cx - w / 2 + 5, base_y - h * 0.72, cx + w / 2 - 5, base_y - 5, 7, fill)
    rect(cx - w / 2 - 3, base_y - h - 11, cx + w / 2 + 3, base_y - h + 2, lid)
    rect(cx - w / 2 + 7, base_y - h + 8, cx - w / 2 + 13, base_y - 12,
         (255, 255, 255))


def garland(x0, x1, y, sag, seed):
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((x0 + (x1 - x0) * t, y + math.sin(t * math.pi) * sag))
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 13, GREEN_D)
    for i, (px, py) in enumerate(pts):
        if i % 2 == 0:
            circle(px + ((i * 7 + seed) % 13) - 6, py + ((i * 5) % 11) - 5,
                   10, GREEN if i % 4 else GREEN_L)
    cols = (RED, GOLD, (96, 170, 230), PINK)
    for i in range(3, 40, 5):
        px, py = pts[i]
        bauble(px, py + 15, 9, cols[(i // 5 + seed) % 4])
    for i in range(1, 40, 4):
        px, py = pts[i]
        bulb(px, py + 4, (255, 214, 130))


# --------------------------------------------------------------------- scene
def draw():
    # wall gradient
    for y in range(0, 782):
        t = y / 782
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        _span(y, 0, W - 1, col)
    # subtle wall boards
    for x in range(64, W, 128):
        rect_alpha(x, 0, x + 3, 780, (18, 24, 48), 0.25)
    # warm central glow
    for r, a in ((560, 0.10), (440, 0.12), (330, 0.14)):
        ellipse(512, 470, r, r * 0.82, (255, 186, 104), alpha=a)

    # floor
    for y in range(782, H):
        t = (y - 782) / 242
        col = tuple(int((104, 62, 38)[i] + ((66, 38, 26)[i] - (104, 62, 38)[i]) * t)
                    for i in range(3))
        _span(y, 0, W - 1, col)
    for i, y in enumerate(range(806, H, 46)):
        rect(0, y, W - 1, y + 3, (52, 30, 20))
    for x in range(-200, W + 200, 170):
        line(512 + (x - 512) * 0.55, 782, x, H, 3, (52, 30, 20))
    ellipse(512, 952, 470, 58, (30, 16, 12), alpha=0.35)     # counter shadow
    # rug
    ellipse(512, 968, 330, 46, (128, 40, 44))
    ellipse(512, 968, 292, 36, (160, 56, 52))
    ellipse(512, 968, 238, 26, (196, 140, 84))

    # ---- window (right): night, moon, snow, rooftops
    wx0, wy0, wx1, wy1 = 692, 96, 946, 452
    rrect(wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16, 26, WOOD_D)
    rrect(wx0, wy0, wx1, wy1, 18, NIGHT)
    for y in range(wy0, wy1):
        t = (y - wy0) / (wy1 - wy0)
        col = tuple(int((20, 32, 72)[i] + ((52, 66, 112)[i] - (20, 32, 72)[i]) * t)
                    for i in range(3))
        _span(y, wx0 + 6, wx1 - 6, col)
    circle(872, 168, 52, (255, 240, 190), alpha=0.25)
    circle(872, 168, 36, (252, 240, 200))
    circle(858, 158, 7, (232, 216, 170))
    circle(884, 182, 5, (232, 216, 170))
    speckles(wx0 + 14, wy0 + 14, wx1 - 14, wy1 - 90, 90, (255, 255, 255), 2.2, 3)
    # snowy rooftops
    poly([(wx0, 408), (770, 352), (848, 408), (848, wy1), (wx0, wy1)], (30, 40, 78))
    poly([(820, 420), (892, 372), (wx1, 420), (wx1, wy1), (820, wy1)], (24, 34, 68))
    line(wx0 + 4, 406, 770, 350, 9, (240, 246, 252))
    line(770, 350, 846, 406, 9, (240, 246, 252))
    line(824, 418, 892, 370, 9, (240, 246, 252))
    line(892, 370, wx1 - 4, 418, 9, (240, 246, 252))
    for hx, hy in ((742, 424), (806, 432), (898, 428)):
        rect(hx, hy, hx + 16, hy + 20, (255, 204, 110))
    # window cross bars + sill
    rect((wx0 + wx1) // 2 - 7, wy0, (wx0 + wx1) // 2 + 7, wy1, WOOD_D)
    rect(wx0, 268, wx1, 282, WOOD_D)
    rrect(wx0 - 26, wy1 + 12, wx1 + 26, wy1 + 38, 8, WOOD)
    ellipse(wx0 + 40, wy1 + 14, 60, 9, (240, 246, 252))
    ellipse(wx1 - 50, wy1 + 14, 52, 8, (240, 246, 252))
    # candle on the sill
    rect(730, 438, 748, 478, CREAM)
    circle(739, 428, 16, FIRE_Y, alpha=0.35)
    ellipse(739, 428, 6, 11, FIRE_Y)
    ellipse(739, 432, 3, 6, FIRE)

    # ---- shelf (left) with jars and a gingerbread house
    rect(56, 206, 452, 224, WOOD_D)
    rect(56, 206, 452, 212, WOOD_L)
    poly([(92, 224), (92, 258), (126, 224)], WOOD_D)
    poly([(416, 224), (416, 258), (382, 224)], WOOD_D)
    jar(118, 206, 62, 92, (246, 240, 222), RED)
    jar(196, 206, 54, 76, (196, 120, 60), GREEN)
    jar(264, 206, 48, 64, (232, 170, 190), GOLD)
    # gingerbread house
    rect(316, 140, 416, 206, BROWN_COOKIE)
    poly([(304, 142), (366, 96), (428, 142)], (128, 72, 36))
    line(304, 142, 366, 96, 8, CREAM)
    line(366, 96, 428, 142, 8, CREAM)
    rrect(350, 164, 382, 206, 12, (110, 60, 30))
    circle(374, 186, 3.5, GOLD)
    for hx, hy, c in ((330, 158, RED), (402, 158, GREEN_L), (366, 126, GOLD)):
        circle(hx, hy, 6, c)
    rect(326, 176, 342, 192, (255, 214, 130))
    rect(392, 176, 408, 192, (255, 214, 130))
    speckles(60, 196, 448, 204, 26, (255, 255, 255), 1.6, 8, alpha=0.7)

    # ---- brick oven (left) with fire and gingerbread inside
    rrect(52, 420, 372, 800, 22, BRICK_D)
    rrect(64, 432, 360, 788, 18, BRICK)
    for row, y in enumerate(range(452, 788, 42)):
        rect(64, y, 360, y + 4, BRICK_D)
        off = 36 if row % 2 else 0
        for x in range(100 + off, 360, 72):
            rect(x, y - 38, x + 4, y, BRICK_D)
    rect(40, 404, 384, 434, WOOD_D)                    # mantel
    rect(40, 404, 384, 411, WOOD_L)
    # stockings on the mantel
    for sx, col in ((96, RED), (168, GREEN), (240, RED)):
        rect(sx, 434, sx + 34, 448, CREAM)
        poly([(sx, 448), (sx + 34, 448), (sx + 34, 500), (sx + 58, 522),
              (sx + 58, 548), (sx, 548)], col)
        circle(sx + 17, 478, 7, GOLD)
    # arched mouth
    ellipse(212, 640, 118, 128, (26, 14, 12))
    rect(94, 640, 330, 762, (26, 14, 12))
    ellipse(212, 652, 100, 108, (84, 30, 14))
    rect(112, 652, 312, 752, (84, 30, 14))
    ellipse(212, 700, 92, 66, FIRE, alpha=0.55)
    ellipse(212, 716, 96, 52, FIRE, alpha=0.75)
    for fx, fh, fc in ((148, 96, FIRE), (184, 138, FIRE_Y), (220, 118, FIRE),
                       (254, 92, FIRE_Y), (282, 64, FIRE)):
        poly([(fx - 24, 744), (fx, 744 - fh), (fx + 24, 744)], fc)
    for fx, fh in ((184, 84), (220, 66)):
        poly([(fx - 12, 744), (fx, 744 - fh), (fx + 12, 744)], (255, 244, 196))
    line(146, 748, 240, 730, 17, (74, 42, 24))         # logs
    line(190, 752, 282, 734, 17, (92, 52, 28))
    speckles(130, 600, 296, 730, 34, FIRE_Y, 2.0, 5)
    # two gingerbread silhouettes baking on a rack inside the oven
    line(128, 668, 296, 668, 6, (40, 24, 20))
    gingerbread(172, 640, 24)
    gingerbread(252, 640, 24)
    ellipse(212, 640, 150, 150, (255, 160, 70), alpha=0.10)   # fire glow

    # ---- small Christmas tree (right)
    rect(856, 724, 892, 772, WOOD_D)
    for ty, tw in ((772, 128), (700, 104), (632, 80), (570, 54)):
        poly([(874 - tw, ty), (874 + tw, ty), (874, ty - 118)], GREEN_D)
        poly([(874 - tw * 0.78, ty - 8), (874 + tw * 0.78, ty - 8),
              (874, ty - 104)], GREEN)
    for i, (tx, ty) in enumerate(((826, 726), (920, 712), (852, 656), (902, 640),
                                  (874, 592), (838, 600), (910, 584))):
        bauble(tx, ty, 10, (RED, GOLD, PINK, (96, 170, 230))[i % 4])
    # star
    for a in range(5):
        ang = -math.pi / 2 + a * 2 * math.pi / 5
        line(874, 500, 874 + 26 * math.cos(ang), 500 + 26 * math.sin(ang),
             9, GOLD)
    circle(874, 500, 9, FIRE_Y)
    # presents
    for px, py, pw, col, rib in ((776, 806, 66, RED, GOLD),
                                 (856, 820, 78, GREEN, CREAM),
                                 (934, 806, 58, (70, 110, 180), PINK)):
        rrect(px, py, px + pw, py + 52, 5, col)
        rect(px + pw // 2 - 5, py, px + pw // 2 + 5, py + 52, rib)
        rect(px, py + 8, px + pw, py + 16, rib)

    # ---- garlands across the top
    garland(30, 500, 36, 74, 1)
    garland(500, 994, 30, 70, 2)
    # wreath centre-top of the wall, behind the hat
    for i in range(26):
        a = i / 26 * 2 * math.pi
        circle(512 + 86 * math.cos(a), 150 + 86 * math.sin(a), 21,
               GREEN if i % 2 else GREEN_D)
        if i % 3 == 0:
            bauble(512 + 86 * math.cos(a), 150 + 86 * math.sin(a), 8,
                   RED if i % 6 else GOLD)
    poly([(512, 238), (478, 272), (512, 262), (546, 272)], RED)   # bow
    circle(512, 250, 10, RED_D)

    # ============================================================ the cat
    # tail curling up on the right, striped
    tail = [(700, 760), (790, 720), (828, 640), (812, 552), (756, 506)]
    for i in range(len(tail) - 1):
        line(tail[i][0], tail[i][1], tail[i + 1][0], tail[i + 1][1], 46, ORANGE)
    for tx, ty in ((800, 676), (824, 596), (786, 528)):
        line(tx - 16, ty + 12, tx + 16, ty - 12, 13, ORANGE_D)
    circle(752, 502, 25, ORANGE_L)

    # torso behind the counter
    ellipse(512, 668, 198, 196, ORANGE)
    ellipse(512, 668, 198, 196, ORANGE_D, alpha=0.0)
    # apron
    poly([(420, 560), (604, 560), (646, 800), (378, 800)], CREAM)
    poly([(420, 560), (604, 560), (618, 640), (406, 640)], PAPER)
    line(446, 566, 486, 512, 15, CREAM)                # straps
    line(578, 566, 538, 512, 15, CREAM)
    rrect(462, 672, 562, 752, 12, (240, 222, 188))     # pocket
    rect(462, 672, 562, 686, RED)
    # little holly sprig on the pocket (no text anywhere)
    circle(498, 716, 11, GREEN)
    circle(526, 716, 11, GREEN_L)
    circle(512, 706, 8, RED)
    circle(512, 726, 8, RED)
    speckles(400, 580, 630, 790, 40, (255, 255, 255), 2.4, 11, alpha=0.55)

    # ears
    poly([(366, 356), (342, 216), (472, 292)], ORANGE)
    poly([(658, 356), (682, 216), (552, 292)], ORANGE)
    poly([(376, 332), (362, 252), (440, 300)], PINK)
    poly([(648, 332), (662, 252), (584, 300)], PINK)
    line(356, 240, 386, 306, 7, ORANGE_D)
    line(668, 240, 638, 306, 7, ORANGE_D)

    # head
    ellipse(512, 416, 192, 164, ORANGE)
    ellipse(512, 486, 118, 82, (252, 226, 192))        # muzzle / chin
    ellipse(428, 470, 52, 44, (252, 226, 192))
    ellipse(596, 470, 52, 44, (252, 226, 192))
    # forehead + cheek stripes
    for sx, ln in ((452, 44), (512, 54), (572, 44)):
        line(sx, 272, sx, 272 + ln, 13, ORANGE_D)
    for sx, sy, ex, ey in ((338, 420, 392, 434), (342, 462, 394, 464),
                           (686, 420, 632, 434), (682, 462, 630, 464)):
        line(sx, sy, ex, ey, 11, ORANGE_D)
    # blush
    ellipse(392, 492, 34, 18, (248, 150, 130), alpha=0.55)
    ellipse(632, 492, 34, 18, (248, 150, 130), alpha=0.55)

    # wide caught-in-the-act eyes, glancing sideways
    for ex in (440, 584):
        ellipse(ex, 416, 42, 50, (255, 252, 246))
        ellipse(ex + 13, 420, 24, 32, (64, 150, 92))
        ellipse(ex + 16, 420, 11, 24, (24, 26, 30))
        circle(ex + 7, 404, 7, (255, 255, 255))
        circle(ex + 22, 436, 3.5, (255, 255, 255))
        arc(ex, 412, 44, 52, math.pi * 1.08, math.pi * 1.92, 7, ORANGE_D)
    # raised brows
    arc(440, 366, 40, 26, math.pi * 1.15, math.pi * 1.85, 8, ORANGE_D)
    arc(584, 366, 40, 26, math.pi * 1.15, math.pi * 1.85, 8, ORANGE_D)

    # nose, tiny "o" mouth, flour dusted on the nose
    poly([(494, 478), (530, 478), (512, 500)], (226, 96, 110))
    ellipse(512, 528, 13, 16, (120, 52, 48))
    ellipse(512, 534, 8, 8, (196, 100, 100))
    circle(500, 470, 9, (255, 255, 255), alpha=0.85)
    circle(528, 486, 6, (255, 255, 255), alpha=0.8)
    # whiskers
    for sx, sy, ex, ey in ((420, 492, 300, 472), (420, 512, 306, 516),
                           (426, 530, 322, 556), (604, 492, 724, 472),
                           (604, 512, 718, 516), (598, 530, 702, 556)):
        line(sx, sy, ex, ey, 4, (255, 248, 232), alpha=0.9)

    # chef hat: puffy top + band, tilted a touch
    for hx, hy, hr in ((420, 238, 62), (512, 206, 76), (604, 238, 62),
                       (466, 222, 66), (558, 222, 66)):
        circle(hx, hy, hr, (250, 248, 244))
    for hx, hy, hr in ((420, 252, 52), (604, 252, 52)):
        circle(hx, hy, hr, (232, 230, 226))
    rrect(398, 252, 626, 318, 16, (250, 248, 244))
    rect(398, 298, 626, 318, (226, 222, 216))
    speckles(410, 200, 620, 300, 22, (255, 255, 255), 2.0, 14, alpha=0.8)
    circle(596, 236, 10, (255, 255, 255))              # flour blob on hat

    # red neckerchief
    poly([(452, 548), (572, 548), (512, 622)], RED)
    poly([(452, 548), (512, 548), (512, 622)], RED_D)
    circle(512, 556, 15, RED_D)

    # arms: left paw flat on the counter, right paw raised with a spoon
    line(356, 640, 300, 742, 62, ORANGE)
    line(668, 628, 742, 540, 60, ORANGE)
    for ax, ay in ((330, 696), (706, 584)):
        line(ax - 14, ay - 18, ax + 16, ay + 14, 12, ORANGE_D)
    # wooden spoon in the raised paw, dripping batter
    line(742, 540, 806, 428, 15, WOOD_L)
    ellipse(814, 414, 24, 32, WOOD_L)
    ellipse(814, 414, 16, 24, (196, 138, 76))
    ellipse(806, 462, 7, 14, (246, 226, 180))
    ellipse(820, 486, 5, 10, (246, 226, 180))

    # ============================================================ counter
    poly([(64, 756), (960, 756), (1000, 828), (24, 828)], WOOD_L)   # top slab
    poly([(64, 756), (960, 756), (1000, 828), (24, 828)], (255, 214, 150),
         alpha=0.18)
    rect(24, 828, 1000, 852, WOOD_D)
    rect(48, 852, 976, 972, WOOD)                                   # front
    for px in (96, 372, 648):
        rrect(px, 876, px + 228, 948, 10, (118, 68, 38))
        rrect(px + 14, 890, px + 214, 934, 8, WOOD)
    rect(48, 960, 976, 972, WOOD_D)
    # garland along the counter front
    garland(70, 512, 856, 34, 3)
    garland(512, 954, 856, 34, 4)

    # flour dusting on the counter top
    for fx, fy, frx, fry in ((300, 792, 190, 26), (600, 806, 230, 28),
                             (820, 788, 130, 20), (150, 812, 100, 16)):
        ellipse(fx, fy, frx, fry, (255, 252, 246), alpha=0.75)
    speckles(60, 762, 970, 824, 160, (255, 255, 255), 2.0, 21, alpha=0.8)

    # paws resting in the flour (drawn over the counter)
    ellipse(336, 778, 56, 32, ORANGE)
    for tx in (300, 328, 356, 382):
        ellipse(tx, 754, 16, 19, ORANGE_L)
        line(tx, 744, tx, 758, 4, ORANGE_D)
    ellipse(336, 786, 30, 14, ORANGE_L)
    ellipse(742, 540, 40, 36, ORANGE)                  # raised paw grip
    for tx, ty in ((716, 518), (742, 508), (768, 518)):
        ellipse(tx, ty, 14, 17, ORANGE_L)
    speckles(292, 740, 392, 800, 18, (255, 255, 255), 2.2, 31, alpha=0.85)

    # paw prints wandering through the flour
    paw_print(428, 802, 19, (196, 168, 132), 0.95, tilt=0.5)
    paw_print(492, 782, 16, (196, 168, 132), 0.95, tilt=-0.4)
    paw_print(560, 804, 19, (196, 168, 132), 0.95, tilt=0.45)
    paw_print(676, 784, 15, (196, 168, 132), 0.95, tilt=-0.5)
    paw_print(206, 880, 20, (255, 252, 246), 0.5, tilt=0.4)    # on the front
    paw_print(820, 906, 20, (255, 252, 246), 0.45, tilt=-0.4)
    paw_print(360, 990, 18, (255, 252, 246), 0.55, tilt=0.3)   # on the rug
    paw_print(660, 996, 18, (255, 252, 246), 0.5, tilt=-0.3)

    # flattened dough + rolling pin
    ellipse(470, 798, 108, 30, (246, 226, 184))
    ellipse(470, 794, 96, 25, (252, 236, 200))
    line(372, 776, 566, 752, 38, WOOD_L)
    line(372, 776, 566, 752, 15, (222, 170, 104))
    line(340, 782, 376, 775, 16, WOOD)
    line(562, 753, 600, 746, 16, WOOD)
    circle(338, 782, 11, WOOD_D)
    circle(602, 746, 11, WOOD_D)
    # gingerbread cut-outs waiting in the dough
    gingerbread(430, 796, 17)
    gingerbread(516, 790, 15)

    # tray of finished gingerbread (left)
    rrect(96, 796, 292, 818, 7, (84, 84, 92))
    rrect(104, 790, 284, 802, 6, (116, 116, 126))
    gingerbread(146, 764, 30)
    gingerbread(200, 758, 34)
    gingerbread(254, 764, 30)

    # mixing bowl with batter (right of centre)
    poly([(618, 762), (748, 762), (724, 816), (642, 816)], (70, 110, 170))
    ellipse(683, 762, 65, 15, (96, 140, 196))
    ellipse(683, 760, 54, 11, (252, 236, 196))
    speckles(640, 752, 726, 768, 14, (190, 120, 60), 1.8, 41)
    arc(683, 786, 40, 22, 0.3, math.pi - 0.3, 6, (140, 180, 220))

    # flour sack (right), spilling a little
    poly([(806, 816), (822, 724), (896, 724), (912, 816)], (232, 216, 182))
    poly([(822, 724), (896, 724), (888, 752), (830, 752)], (214, 194, 156))
    ellipse(859, 726, 36, 10, (255, 252, 246))
    line(828, 756, 838, 812, 5, (200, 176, 136))
    line(890, 756, 882, 812, 5, (200, 176, 136))
    rect(824, 748, 894, 756, (196, 168, 124))
    circle(859, 782, 20, RED)
    circle(852, 776, 6, GREEN_L)
    circle(866, 776, 6, GREEN)
    ellipse(792, 820, 42, 10, (255, 252, 246), alpha=0.85)

    # cupcake stand (far right)
    line(948, 818, 948, 770, 9, GOLD)
    ellipse(948, 820, 34, 8, GOLD)
    ellipse(948, 768, 52, 11, (240, 222, 188))
    for cx, frost in ((916, PINK), (948, CREAM), (980, (170, 220, 190))):
        poly([(cx - 17, 762), (cx + 17, 762), (cx + 12, 736), (cx - 12, 736)],
             (196, 120, 60))
        circle(cx, 732, 16, frost)
        circle(cx, 718, 11, frost)
        circle(cx, 706, 6, RED)

    # scattered crumbs + candy canes
    speckles(80, 770, 960, 824, 60, BROWN_COOKIE, 1.8, 51)
    for cx, cy in ((612, 822), (330, 824)):
        line(cx, cy, cx + 44, cy - 8, 11, CREAM)
        for t in (0.15, 0.45, 0.75):
            line(cx + 44 * t - 4, cy - 8 * t + 5, cx + 44 * t + 4,
                 cy - 8 * t - 5, 6, RED)
        arc(cx + 52, cy - 16, 10, 10, -math.pi / 2, math.pi * 0.6, 10, CREAM)

    # floating flour motes in the warm light
    speckles(60, 120, 970, 740, 130, (255, 240, 210), 1.7, 61, alpha=0.5)

    # soft vignette
    for i in range(46):
        a = 0.16 * (1 - i / 46)
        rect_alpha(0, i, W - 1, i, (10, 8, 20), a)
        rect_alpha(0, H - 1 - i, W - 1, H - 1 - i, (10, 8, 20), a)
        rect_alpha(i, 0, i, H - 1, (10, 8, 20), a)
        rect_alpha(W - 1 - i, 0, W - 1 - i, H - 1, (10, 8, 20), a)


# ------------------------------------------------------------------ PNG out
def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png("/output/entry.png")
        print("wrote /output/entry.png (%d bytes)" % size)
    except OSError:
        os.makedirs("output", exist_ok=True)
        size = write_png(os.path.join("output", "entry.png"))
        print("wrote output/entry.png (%d bytes)" % size)


if __name__ == "__main__":
    main()
