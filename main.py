#!/usr/bin/env python3
"""Snowman ice-cream vendor standing in an open wheeled freezer.
Pure stdlib rasterizer + PNG encoder (no PIL / numpy)."""
import math, os, random, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)
NAVY = (23, 63, 79)
rng = random.Random(1511)

def clamp(v, a, b):
    return a if v < a else b if v > b else v

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = clamp(int(x0), 0, W - 1); x1 = clamp(int(x1), 0, W - 1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

def span_a(y, x0, x1, c, a):
    if y < 0 or y >= H:
        return
    x0 = clamp(int(x0), 0, W - 1); x1 = clamp(int(x1), 0, W - 1)
    ia = 1.0 - a
    for x in range(x0, x1 + 1):
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * ia + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * ia + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * ia + c[2] * a)

def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, c)

def rect_a(x0, y0, x1, y1, c, a):
    for y in range(int(y0), int(y1) + 1):
        span_a(y, x0, x1, c, a)

def grad(y0, y1, top, bot, x0=0, x1=W - 1):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, lerp(top, bot, (y - y0) / max(1, y1 - y0)))

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, c)

def ellipse_a(cx, cy, rx, ry, c, a):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span_a(y, cx - dx, cx + dx, c, a)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)

def line(x1, y1, x2, y2, w, c):
    r = w / 2.0
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / max(1.0, r * 0.7)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)

def polyline(pts, w, c):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, c)

def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 4))
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * i / steps)) for i in range(steps + 1)]
    polyline(pts, w, c)

def ellipse_stroke(cx, cy, rx, ry, w, c, a0=0, a1=2 * math.pi):
    arc(cx, cy, rx, ry, a0, a1, w, c)

def rrect(x0, y0, x1, y1, r, c):
    for y in range(int(y0), int(y1) + 1):
        inset = 0
        if y < y0 + r:
            d = y - (y0 + r); inset = r - math.sqrt(max(0, r * r - d * d))
        elif y > y1 - r:
            d = y - (y1 - r); inset = r - math.sqrt(max(0, r * r - d * d))
        span(y, x0 + inset, x1 - inset, c)

def rrect_stroke(x0, y0, x1, y1, r, w, c):
    line(x0 + r, y0, x1 - r, y0, w, c); line(x0 + r, y1, x1 - r, y1, w, c)
    line(x0, y0 + r, x0, y1 - r, w, c); line(x1, y0 + r, x1, y1 - r, w, c)
    arc(x0 + r, y0 + r, r, r, math.pi, 1.5 * math.pi, w, c)
    arc(x1 - r, y0 + r, r, r, 1.5 * math.pi, 2 * math.pi, w, c)
    arc(x1 - r, y1 - r, r, r, 0, 0.5 * math.pi, w, c)
    arc(x0 + r, y1 - r, r, r, 0.5 * math.pi, math.pi, w, c)

def rellipse(cx, cy, rx, ry, ang, c):
    pts = []
    for i in range(28):
        t = i * 2 * math.pi / 28
        px, py = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + px * math.cos(ang) - py * math.sin(ang),
                    cy + px * math.sin(ang) + py * math.cos(ang)))
    poly(pts, c)
    return pts

def cone(x, y, s, scoop, scoop2=None):
    """Ice-cream cone, tip down; (x,y) = centre of scoop."""
    poly([(x - 26 * s, y + 18 * s), (x + 26 * s, y + 18 * s), (x, y + 92 * s)], (222, 158, 86))
    poly([(x - 26 * s, y + 18 * s), (x, y + 92 * s), (x - 4 * s, y + 18 * s)], (196, 128, 64))
    for k in range(-2, 3):
        line(x + k * 11 * s, y + 24 * s, x + k * 4 * s, y + 66 * s, 3.5 * s, (176, 108, 52))
    circle(x, y, 34 * s, scoop)
    ellipse(x - 12 * s, y - 13 * s, 15 * s, 10 * s, lerp(scoop, (255, 255, 255), 0.45))
    if scoop2:
        circle(x + 3 * s, y - 38 * s, 25 * s, scoop2)
        ellipse(x - 6 * s, y - 48 * s, 11 * s, 7 * s, lerp(scoop2, (255, 255, 255), 0.45))
    # drip
    ellipse(x + 24 * s, y + 26 * s, 7 * s, 13 * s, scoop)

def snowball(cx, cy, rx, ry):
    ellipse(cx + 7, cy + 9, rx, ry, (168, 205, 226))          # cool shadow side
    ellipse(cx, cy, rx, ry, (252, 254, 255))
    ellipse_a(cx - rx * 0.42, cy - ry * 0.45, rx * 0.34, ry * 0.26, (255, 255, 255), 0.9)
    ellipse_a(cx + rx * 0.55, cy + ry * 0.42, rx * 0.38, ry * 0.34, (178, 214, 235), 0.55)
    ellipse_stroke(cx, cy, rx, ry, 6, NAVY)

# ---------- sky / sea / sand ----------
grad(0, 375, (62, 178, 222), (196, 240, 244))
# sun + rays (top right, blazing)
for k in range(12):
    a = k * math.pi / 6 + 0.25
    line(862 + 96 * math.cos(a), 128 + 96 * math.sin(a),
         862 + 132 * math.cos(a), 128 + 132 * math.sin(a), 11, (255, 196, 64))
circle(862, 128, 84, (255, 205, 66))
circle(862, 128, 68, (255, 224, 110))
ellipse(838, 104, 26, 18, (255, 240, 170))
# clouds
for (cx, cy, s) in [(168, 118, 1.0), (560, 72, 0.72), (96, 262, 0.62)]:
    for (dx, dy, rx, ry) in [(-62, 12, 62, 30), (0, -12, 78, 42), (66, 14, 58, 28), (0, 22, 92, 26)]:
        ellipse_a(cx + dx * s, cy + dy * s, rx * s, ry * s, (255, 255, 255), 0.92)
# sea
grad(372, 612, (24, 150, 178), (84, 204, 205))
for i in range(46):  # sparkles
    x = rng.uniform(10, 1010); y = rng.uniform(386, 590)
    line(x, y, x + rng.uniform(14, 42), y, 4, (190, 242, 240))
for (cx, cy, r) in [(120, 470, 90), (905, 500, 110), (700, 430, 70), (250, 555, 120), (960, 585, 90)]:
    arc(cx, cy, r, r * 0.24, math.pi * 1.08, math.pi * 1.92, 7, (225, 250, 248))
# sailboat
poly([(128, 392), (128, 330), (172, 392)], (255, 255, 255))
poly([(120, 392), (120, 344), (88, 392)], (255, 120, 105))
poly([(76, 398), (184, 398), (164, 420), (96, 420)], (146, 84, 52))
line(128, 326, 128, 400, 5, NAVY)
# sand with wavy shoreline
sand_pts = [(0, 612)]
for x in range(0, 1025, 64):
    sand_pts.append((x, 600 + 14 * math.sin(x / 130.0)))
sand_pts += [(1024, 1024), (0, 1024)]
poly(sand_pts, (246, 214, 150))
for y in range(640, 1024):
    span_a(y, 0, 1023, (238, 190, 112), (y - 640) / 384 * 0.35)
# foam edge
foam = [(x, 602 + 14 * math.sin(x / 130.0)) for x in range(0, 1025, 32)]
polyline(foam, 10, (255, 255, 255))
for i in range(320):  # sand speckle
    x = rng.uniform(4, 1018); y = rng.uniform(640, 1018)
    rect(x, y, x + rng.uniform(2, 5), y + 2, (222, 178, 104))
# distant beach ball + bucket
circle(88, 700, 34, (255, 105, 95))
ellipse(88, 700, 17, 34, (255, 255, 255))
ellipse(88, 700, 7, 34, (64, 170, 205))
ellipse_stroke(88, 700, 34, 34, 5, NAVY)

# ---------- vendor umbrella ----------
line(512, 250, 512, 700, 15, (120, 74, 44))
line(512, 250, 512, 700, 6, (160, 104, 62))
cols = [(255, 105, 95), (255, 246, 226)]
for x in range(140, 884, 4):  # striped dome, bands clipped to the half-ellipse
    t = (x - 512) / 372.0
    ytop = 252 - 148 * math.sqrt(max(0.0, 1 - t * t))
    rect(x, ytop, x + 3, 252, cols[int((x - 140) // 62) % 2])
arcpts = [(512 + 372 * math.cos(math.pi - i * math.pi / 40),
           252 - 148 * math.sin(math.pi - i * math.pi / 40)) for i in range(41)]
for i in range(12):  # scalloped rim along the bottom chord
    x = 512 - 341 + i * 62
    circle(x, 252, 21, cols[i % 2])
    arc(x, 252, 21, 21, 0, math.pi, 5, NAVY)
polyline(arcpts, 6, NAVY)
line(512, 104, 512, 72, 9, NAVY)
circle(512, 64, 15, (255, 205, 66))
ellipse_stroke(512, 64, 15, 15, 4, NAVY)

# ---------- freezer lid, propped open behind right ----------
poly([(676, 656), (788, 624), (856, 386), (744, 418)], (240, 250, 252))
poly([(700, 632), (780, 608), (834, 412), (754, 436)], (186, 228, 240))
polyline([(676, 656), (788, 624), (856, 386), (744, 418), (676, 656)], 8, NAVY)
polyline([(700, 632), (780, 608), (834, 412), (754, 436), (700, 632)], 5, (140, 190, 208))
for (x, y, r) in [(790, 478, 28), (748, 552, 22), (808, 552, 17)]:
    ellipse_a(x, y, r, r * 0.7, (255, 255, 255), 0.85)
for (x, y) in [(760, 500), (800, 458), (736, 578)]:  # frost crystals on lid
    for k in range(3):
        a = k * math.pi / 3 + 0.4
        line(x - 13 * math.cos(a), y - 13 * math.sin(a),
             x + 13 * math.cos(a), y + 13 * math.sin(a), 4, (255, 255, 255))
line(762, 404, 838, 382, 13, (255, 105, 95))  # lid handle
circle(700, 648, 11, NAVY); circle(772, 628, 11, NAVY)  # hinges

# ---------- snowman (waist-up, standing in the freezer) ----------
# stick arms first (behind body)
line(392, 585, 268, 500, 17, (110, 70, 40))           # left arm raised with scoop
line(268, 500, 232, 462, 11, (110, 70, 40))
line(268, 500, 238, 512, 11, (110, 70, 40))
line(638, 590, 758, 636, 17, (110, 70, 40))           # right arm offering cone
line(758, 636, 790, 612, 11, (110, 70, 40))
line(758, 636, 796, 648, 11, (110, 70, 40))
# belly
snowball(512, 618, 158, 142)
# head (slightly slumped: melt blob on left cheek)
snowball(512, 408, 112, 104)
ellipse(414, 452, 34, 46, (252, 254, 255))
ellipse_stroke(414, 452, 34, 46, 5, NAVY, math.pi * 0.55, math.pi * 1.55)
ellipse(414, 500, 13, 24, (210, 238, 250))            # drip off the slump
ellipse_stroke(414, 500, 13, 24, 4, (120, 180, 205))
# vendor cap, tilted
cap = [(432, 346), (456, 290), (512, 270), (572, 290), (596, 346)]
poly(cap, (255, 255, 255))
for i in range(6):  # stripes clipped to the cap trapezoid by interpolation
    t0, t1 = i / 6, (i + 1) / 6
    if i % 2 == 0:
        poly([(432 + 164 * t0, 346), (432 + 164 * t1, 346),
              (456 + 116 * t1, 288), (456 + 116 * t0, 288)], (255, 105, 95))
polyline(cap + [cap[0]], 6, NAVY)
ellipse(514, 350, 92, 17, (255, 105, 95))             # brim
ellipse_stroke(514, 350, 92, 17, 6, NAVY)
# face: eyes glancing at the crab, brows up (pretending all is fine)
arc(462, 372, 24, 14, math.pi * 1.12, math.pi * 1.85, 7, NAVY)
arc(556, 372, 24, 14, math.pi * 1.15, math.pi * 1.88, 7, NAVY)
circle(464, 400, 13, NAVY); circle(558, 400, 13, NAVY)
circle(469, 395, 4.5, (255, 255, 255)); circle(563, 395, 4.5, (255, 255, 255))
ellipse_a(438, 448, 26, 16, (255, 150, 145), 0.75)    # cheeks
ellipse_a(592, 448, 26, 16, (255, 150, 145), 0.75)
poly([(508, 412), (632, 458), (510, 448)], (245, 128, 44))   # carrot nose
poly([(508, 412), (632, 458), (512, 432)], (255, 158, 66))
line(545, 426, 552, 442, 4, (205, 96, 28)); line(580, 438, 586, 450, 4, (205, 96, 28))
arc(500, 452, 46, 34, math.pi * 0.12, math.pi * 0.78, 8, NAVY)  # brave grin
ellipse(502, 484, 20, 13, (120, 52, 58))              # open smile
ellipse(502, 490, 13, 7, (240, 130, 140))
ellipse(452, 512, 10, 20, (210, 238, 250))            # chin drip
ellipse_stroke(452, 512, 10, 20, 4, (120, 180, 205))
# sweat drops flying (heat!)
for (x, y, s) in [(646, 386, 0.95), (668, 438, 0.7), (380, 446, 0.65)]:
    poly([(x, y - 26 * s), (x - 13 * s, y + 8 * s), (x + 13 * s, y + 8 * s)], (96, 196, 240))
    circle(x, y + 10 * s, 13 * s, (96, 196, 240))
    ellipse(x - 4 * s, y + 5 * s, 4 * s, 6 * s, (210, 244, 255))
# bow tie + coal buttons (so professional)
poly([(512, 528), (462, 504), (462, 552)], (20, 150, 160))
poly([(512, 528), (562, 504), (562, 552)], (20, 150, 160))
polyline([(512, 528), (462, 504), (462, 552), (512, 528)], 5, NAVY)
polyline([(512, 528), (562, 504), (562, 552), (512, 528)], 5, NAVY)
circle(512, 528, 13, (255, 205, 66)); ellipse_stroke(512, 528, 13, 13, 5, NAVY)
circle(512, 592, 12, NAVY); circle(512, 648, 12, NAVY)
circle(508, 588, 4, (255, 255, 255)); circle(508, 644, 4, (255, 255, 255))
# scoop in left hand, cone offered in right
line(268, 500, 244, 452, 10, (150, 160, 168))
circle(238, 438, 26, (150, 160, 168)); circle(238, 432, 21, (196, 206, 214))
circle(238, 420, 24, (255, 150, 185))
ellipse(229, 410, 10, 7, (255, 205, 226))
cone(800, 592, 1.0, (140, 220, 190), (255, 205, 90))

# ---------- freezer chest (front + side + open top) ----------
ellipse_a(545, 958, 330, 42, (196, 150, 84), 0.55)    # ground shadow
poly([(725, 702), (815, 652), (815, 876), (725, 918)], (34, 140, 156))   # side
poly([(275, 702), (725, 702), (725, 918), (275, 918)], (74, 190, 196))   # front
grad(702, 918, (100, 210, 212), (50, 160, 176), 275, 725)
rect(275, 702, 725, 730, (255, 105, 95))                                  # coral trim
poly([(275, 702), (725, 702), (815, 652), (365, 652)], (248, 253, 255))  # rim
poly([(312, 694), (706, 694), (776, 662), (398, 662)], (86, 178, 220))   # icy interior
for (x, y, s) in [(356, 682, 15), (404, 690, 11), (636, 688, 13), (682, 680, 16)]:
    poly([(x - s, y), (x, y - s * 0.7), (x + s, y), (x, y + s * 0.55)], (214, 244, 252))
    polyline([(x - s, y), (x, y - s * 0.7), (x + s, y)], 3, (140, 200, 230))
ellipse(512, 688, 150, 17, (255, 255, 255))   # snow mound he stands in
ellipse_a(512, 682, 182, 12, (220, 244, 252), 0.85)
polyline([(275, 702), (725, 702), (815, 652), (365, 652), (275, 702)], 7, NAVY)
polyline([(275, 702), (275, 918), (725, 918), (725, 702)], 7, NAVY)
polyline([(725, 918), (815, 876), (815, 652)], 7, NAVY)
line(275, 730, 725, 730, 5, NAVY)
# snow piled on rim + light frost (piles embed his belly inside the chest)
for (x, y, r) in [(322, 686, 32), (692, 684, 34), (420, 696, 24), (612, 696, 26)]:
    ellipse(x, y, r, r * 0.45, (255, 255, 255))
for (x, y) in [(372, 690), (652, 690)]:
    ellipse(x, y, 48, 22, (255, 255, 255))
    arc(x, y, 48, 22, math.pi * 0.08, math.pi * 0.92, 5, (150, 200, 226))
for (x, y, r) in [(352, 796, 34), (672, 856, 38), (452, 884, 28)]:
    ellipse_a(x, y, r, r * 0.6, (235, 250, 255), 0.32)
# icicles under front rim
for x in range(300, 712, 44):
    ln = 22 + (x * 7) % 26
    poly([(x, 732), (x + 18, 732), (x + 9, 732 + ln)], (214, 242, 252))
    line(x + 9, 734, x + 9, 732 + ln - 6, 3, (150, 205, 230))
# sign panel with ice-cream icon (no text)
rrect(414, 756, 596, 888, 26, (255, 248, 230))
rrect_stroke(414, 756, 596, 888, 26, 7, NAVY)
cone(505, 802, 0.72, (255, 120, 140), (140, 220, 190))
# cone rack on the left of the front
rrect(302, 818, 394, 848, 10, (255, 105, 95)); rrect_stroke(302, 818, 394, 848, 10, 5, NAVY)
cone(326, 778, 0.55, (255, 205, 90)); cone(370, 778, 0.55, (170, 140, 235))
# dial + side handle + vents
circle(660, 788, 23, (255, 248, 230)); ellipse_stroke(660, 788, 23, 23, 6, NAVY)
line(660, 788, 673, 775, 6, (255, 105, 95)); circle(660, 788, 5, NAVY)
for i in range(3):
    line(636, 838 + i * 16, 692, 838 + i * 16, 6, (30, 120, 138))
line(756, 736, 792, 720, 12, NAVY); line(756, 796, 792, 780, 12, NAVY)
line(792, 720, 792, 780, 12, NAVY)
# wheels
for (x, y, r) in [(356, 934, 40), (656, 934, 40), (788, 896, 30)]:
    circle(x, y, r, (38, 52, 64)); circle(x, y, r * 0.55, (170, 184, 194))
    circle(x, y, r * 0.22, NAVY)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        line(x, y, x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), 6, (120, 136, 148))
# cold vapour spilling over the edges
for (x, y, rx, ry, a) in [(284, 696, 62, 24, 0.5), (250, 724, 46, 19, 0.34),
                          (732, 690, 66, 25, 0.5), (792, 724, 48, 19, 0.32),
                          (330, 646, 50, 20, 0.4), (700, 638, 54, 21, 0.4)]:
    ellipse_a(x, y, rx, ry, (255, 255, 255), a)
for (x, y, r) in [(262, 648, 13), (352, 622, 10), (668, 612, 11), (756, 648, 13), (300, 760, 9)]:
    for k in range(3):  # snowflakes drifting off the freezer
        a = k * math.pi / 3
        line(x - r * math.cos(a), y - r * math.sin(a),
             x + r * math.cos(a), y + r * math.sin(a), 4, (220, 246, 255))
# melt puddle in front
ellipse_a(520, 976, 280, 34, (140, 214, 240), 0.8)
ellipse_a(520, 970, 220, 24, (190, 236, 250), 0.8)
ellipse_stroke(520, 976, 280, 34, 4, (110, 190, 224), 0, math.pi)
for (x, y) in [(380, 972), (640, 980), (520, 964)]:
    arc(x, y, 26, 8, 0, math.pi, 4, (255, 255, 255))

# ---------- seagull on the rim ----------
ellipse(322, 632, 44, 30, (255, 255, 255))
ellipse_stroke(322, 632, 44, 30, 5, NAVY)
circle(358, 606, 22, (255, 255, 255)); ellipse_stroke(358, 606, 22, 22, 5, NAVY)
poly([(376, 604), (406, 612), (376, 618)], (255, 170, 40))
circle(362, 602, 5, NAVY)
arc(316, 630, 30, 18, math.pi * 0.15, math.pi * 0.95, 6, (170, 200, 215))
line(316, 660, 316, 678, 5, (255, 170, 40)); line(334, 660, 334, 678, 5, (255, 170, 40))

# ---------- turtle customer (left, in queue, already has a cone) ----------
ellipse_a(168, 946, 118, 24, (196, 150, 84), 0.5)
ellipse(158, 884, 104, 66, (74, 168, 110))            # shell
ellipse(158, 876, 88, 54, (96, 192, 128))
for (x, y, r) in [(118, 862, 24), (168, 850, 28), (206, 884, 22), (132, 902, 20)]:
    ellipse(x, y, r, r * 0.78, (58, 146, 96))
    ellipse_stroke(x, y, r, r * 0.78, 4, (38, 110, 72))
ellipse_stroke(158, 884, 104, 66, 6, NAVY)
circle(268, 852, 36, (140, 216, 150))                 # head up, delighted
ellipse_stroke(268, 852, 36, 36, 6, NAVY)
circle(280, 842, 7, NAVY); circle(283, 839, 2.5, (255, 255, 255))
arc(282, 858, 16, 12, math.pi * 0.1, math.pi * 0.7, 5, NAVY)
ellipse_a(252, 864, 13, 9, (255, 150, 145), 0.7)
ellipse(96, 938, 34, 16, (120, 204, 140)); ellipse(226, 938, 34, 16, (120, 204, 140))
ellipse_stroke(96, 938, 34, 16, 5, NAVY); ellipse_stroke(226, 938, 34, 16, 5, NAVY)
ellipse(244, 918, 30, 15, (140, 216, 150))            # front flipper, waiting in queue
ellipse_stroke(244, 918, 30, 15, 5, NAVY)

# ---------- crab customer (right foreground, reaching for the cone) ----------
ellipse_a(858, 962, 132, 26, (196, 150, 84), 0.5)
for sgn in (-1, 1):                                   # legs
    for k in range(3):
        line(858 + sgn * 78, 916 + k * 8, 858 + sgn * (128 + k * 8), 946 + k * 6, 13, (226, 84, 64))
ellipse(858, 892, 102, 66, (245, 102, 78))            # body
ellipse(858, 878, 88, 54, (255, 122, 94))
ellipse_a(822, 856, 34, 20, (255, 170, 140), 0.8)
ellipse_stroke(858, 892, 102, 66, 7, NAVY)
# eye stalks, gazing up at the cone
line(826, 842, 818, 786, 11, (226, 84, 64)); line(884, 842, 892, 786, 11, (226, 84, 64))
circle(816, 774, 21, (255, 255, 255)); circle(894, 774, 21, (255, 255, 255))
ellipse_stroke(816, 774, 21, 21, 5, NAVY); ellipse_stroke(894, 774, 21, 21, 5, NAVY)
circle(810, 766, 9, NAVY); circle(888, 766, 9, NAVY)
circle(807, 762, 3, (255, 255, 255)); circle(885, 762, 3, (255, 255, 255))
arc(855, 896, 30, 20, math.pi * 0.15, math.pi * 0.85, 7, NAVY)   # happy mouth
ellipse_a(792, 894, 18, 12, (255, 150, 145), 0.8)
ellipse_a(918, 894, 18, 12, (255, 150, 145), 0.8)
# big claw reaching up toward the offered cone
line(782, 866, 756, 756, 26, (245, 102, 78))
p1 = rellipse(734, 700, 21, 31, -0.3, (245, 102, 78))
p2 = rellipse(776, 702, 21, 30, 0.3, (255, 122, 94))
circle(752, 734, 39, (245, 102, 78))
polyline(p1 + [p1[0]], 6, NAVY); polyline(p2 + [p2[0]], 6, NAVY)
ellipse_stroke(752, 734, 39, 39, 6, NAVY, math.pi * 0.05, math.pi * 0.95)
ellipse_a(736, 718, 14, 10, (255, 170, 140), 0.8)
# small claw waving
line(934, 866, 972, 810, 22, (245, 102, 78))
p3 = rellipse(962, 764, 16, 24, -0.3, (245, 102, 78))
p4 = rellipse(996, 766, 16, 23, 0.3, (255, 122, 94))
circle(978, 792, 30, (245, 102, 78))
polyline(p3 + [p3[0]], 6, NAVY); polyline(p4 + [p4[0]], 6, NAVY)
ellipse_stroke(978, 792, 30, 30, 6, NAVY, math.pi * 0.05, math.pi * 0.95)

# ---------- foreground beach bits ----------
# starfish
cx, cy = 120, 990
pts = []
for k in range(10):
    a = -math.pi / 2 + k * math.pi / 5
    r = 40 if k % 2 == 0 else 17
    pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.8))
poly(pts, (255, 150, 80)); polyline(pts + [pts[0]], 5, (205, 105, 48))
for k in range(5):
    a = -math.pi / 2 + k * 2 * math.pi / 5
    circle(cx + 20 * math.cos(a), cy + 16 * math.sin(a), 4, (255, 210, 150))
circle(cx, cy, 5, (255, 210, 150))
# shells
for (x, y, c) in [(920, 660, (255, 200, 210)), (64, 800, (255, 224, 190)), (958, 1000, (210, 190, 240))]:
    ellipse(x, y, 26, 18, c); ellipse_stroke(x, y, 26, 18, 4, NAVY)
    for k in range(-2, 3):
        line(x, y + 14, x + k * 10, y - 14, 3, (190, 150, 140))

# ---------- encode PNG ----------
def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))

raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += buf[y * W * 3:(y + 1) * W * 3]
png = (b"\x89PNG\r\n\x1a\n" +
       chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
       chunk(b"IDAT", zlib.compress(bytes(raw), 6)) +
       chunk(b"IEND", b""))
out = os.environ.get("ENTRY_OUT", "/output/entry.png")
d = os.path.dirname(out)
if d:
    os.makedirs(d, exist_ok=True)
with open(out, "wb") as f:
    f.write(png)
print(out, len(png))
