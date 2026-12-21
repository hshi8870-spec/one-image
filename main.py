#!/usr/bin/env python3
"""
ONE PNG: the exact second rain starts on just-hung laundry.
No text, no collage — one frame, readable in two seconds:
sun still out on the left, a fat storm cloud parked over fresh laundry,
the first huge raindrops landing, and the owner realizing the sky waited.

Pure Pillow, deterministic (fixed seed). Drawn at 2x and downscaled
with LANCZOS for clean edges. Output: entry.png, 1600x1200.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

W, H = 1600, 1200
S = 2  # supersampling factor
rng = random.Random(20261221)

OUT = Path(__file__).with_name("entry.png")


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- sky
def make_sky():
    """Left: sunny morning. Right: the sky has other plans."""
    small_w = 400
    grad = Image.new("RGB", (small_w, H * S))
    px = grad.load()
    sunny_top, sunny_bot = (126, 199, 245), (214, 242, 255)
    storm_top, storm_bot = (58, 66, 92), (138, 150, 172)
    for x in range(small_w):
        t = x / (small_w - 1)
        t = t * t * (3 - 2 * t)  # smoothstep
        for y in range(0, H * S, 8):
            v = y / (H * S)
            c = lerp(lerp(sunny_top, sunny_bot, v), lerp(storm_top, storm_bot, v), t)
            for dy in range(8):
                if y + dy < H * S:
                    px[x, y + dy] = c
    return grad.resize((W * S, H * S), Image.BILINEAR)


img = make_sky()
d = ImageDraw.Draw(img, "RGBA")


def ellipse(x0, y0, x1, y1, fill, outline=None, width=1):
    d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline, width=width * S)


def poly(points, fill, outline=None, width=1):
    d.polygon([P(x, y) for x, y in points], fill=fill)
    if outline:
        d.line([P(x, y) for x, y in points] + [P(*points[0])],
               fill=outline, width=width * S, joint="curve")


def line(points, fill, width=3):
    d.line([P(x, y) for x, y in points], fill=fill, width=width * S, joint="curve")


def rrect(x0, y0, x1, y1, r, fill, outline=None, width=1):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=r * S, fill=fill,
                        outline=outline, width=width * S)


# ---------------------------------------------------------------- sun (last of it)
sun_cx, sun_cy, sun_r = 150, 138, 86
for i in range(12):
    a = i * math.pi / 6 + 0.25
    # rays fade toward the storm side
    alpha = 190 if math.cos(a) < 0.2 else 70
    x0 = sun_cx + math.cos(a) * (sun_r + 18)
    y0 = sun_cy + math.sin(a) * (sun_r + 18)
    x1 = sun_cx + math.cos(a) * (sun_r + 62)
    y1 = sun_cy + math.sin(a) * (sun_r + 62)
    line([(x0, y0), (x1, y1)], (255, 205, 66, alpha), 11)
ellipse(sun_cx - sun_r, sun_cy - sun_r, sun_cx + sun_r, sun_cy + sun_r, (255, 214, 84))
ellipse(sun_cx - sun_r + 16, sun_cy - sun_r + 14, sun_cx + sun_r - 30, sun_cy + sun_r - 44,
        (255, 231, 150))
# one innocent little white cloud drifting away from the crime scene
for (cx, cy, rx, ry) in [(330, 120, 92, 40), (395, 100, 70, 46), (270, 108, 58, 34)]:
    ellipse(cx - rx, cy - ry, cx + rx, cy + ry, (255, 255, 255, 235))
rrect(238, 104, 462, 152, 24, (255, 255, 255, 235))

# fleeing bird, top centre — it knows
for (bx, by, s) in [(560, 150, 1.0), (640, 112, 0.7)]:
    line([(bx - 26 * s, by), (bx - 4 * s, by - 13 * s), (bx, by)], (40, 48, 70), 5)
    line([(bx, by), (bx + 6 * s, by - 13 * s), (bx + 28 * s, by - 2 * s)], (40, 48, 70), 5)

# ---------------------------------------------------------------- storm cloud
# Big, dark, and parked exactly over the laundry. Slightly smug silhouette.
cloud_shadow = (44, 50, 74)
cloud_main = (74, 82, 108)
cloud_light = (104, 114, 140)
puffs = [
    (820, 210, 210, 120), (1010, 150, 250, 150), (1230, 140, 260, 155),
    (1440, 180, 230, 135), (1560, 240, 180, 110), (700, 260, 150, 90),
    (930, 250, 230, 115), (1170, 245, 260, 120), (1390, 255, 230, 110),
]
for cx, cy, rx, ry in puffs:  # shadow layer, offset down
    ellipse(cx - rx, cy - ry + 26, cx + rx, cy + ry + 26, cloud_shadow)
for cx, cy, rx, ry in puffs:
    ellipse(cx - rx, cy - ry, cx + rx, cy + ry, cloud_main)
for cx, cy, rx, ry in puffs[:5]:  # lit tops
    ellipse(cx - rx * 0.72, cy - ry * 0.95, cx + rx * 0.55, cy + ry * 0.25, cloud_light)
# flat-ish belly so the rain clearly comes from *this* cloud
rrect(640, 250, 1620, 348, 48, cloud_main)
rrect(640, 312, 1620, 360, 24, cloud_shadow)
for cx in range(700, 1600, 118):  # scalloped belly
    ellipse(cx - 66, 300, cx + 66, 378, cloud_shadow)
for cx in range(700, 1600, 118):
    ellipse(cx - 60, 292, cx + 60, 362, cloud_main)

# ---------------------------------------------------------------- ground & fence
rrect(-20, 1010, 1620, 1220, 0, (92, 168, 84))
rrect(-20, 1010, 1620, 1052, 0, (116, 190, 102))
for _ in range(260):  # grass blades
    gx, gy = rng.uniform(0, 1600), rng.uniform(1024, 1190)
    line([(gx, gy), (gx + rng.uniform(-7, 7), gy - rng.uniform(12, 30))],
         (70, 140, 66), 3)
# fence behind, getting darker toward the storm
for i, fx in enumerate(range(-10, 1610, 92)):
    t = fx / 1600
    c = lerp((196, 158, 116), (122, 104, 92), t)
    rrect(fx, 880, fx + 78, 1030, 6, c)
    poly([(fx, 880), (fx + 39, 848), (fx + 78, 880)], c)
rrect(-10, 916, 1610, 942, 4, (150, 118, 86))
rrect(-10, 972, 1610, 998, 4, (150, 118, 86))

# house edge on the sunny left, where the line is tied
rrect(-30, 470, 168, 1030, 0, (250, 230, 196))
poly([(-50, 486), (70, 386), (210, 486)], (196, 92, 72))
rrect(28, 590, 128, 716, 8, (168, 216, 240), outline=(150, 110, 78), width=7)
line([(78, 590), (78, 716)], (150, 110, 78), 6)
line([(28, 653), (128, 653)], (150, 110, 78), 6)
ellipse(46, 606, 74, 634, (255, 255, 255, 200))  # window glint

# ---------------------------------------------------------------- clothesline
# Sagging line from the house (left, sunny) to a pole (right, under the cloud).
pole_x = 1452
rrect(pole_x - 13, 470, pole_x + 13, 1046, 8, (120, 88, 60))
line([(pole_x - 74, 512), (pole_x + 74, 512)], (120, 88, 60), 13)
ellipse(pole_x - 20, 448, pole_x + 20, 488, (150, 110, 76))

A = (150, 512)       # house end
B = (pole_x, 486)    # pole end
SAG = 74


def line_y(t):
    x = A[0] + (B[0] - A[0]) * t
    y = A[1] + (B[1] - A[1]) * t + SAG * 4 * t * (1 - t)
    return x, y


pts = [line_y(t / 80) for t in range(81)]
line([(x, y + 5) for x, y in pts], (90, 90, 100, 120), 4)   # shadow
line(pts, (245, 245, 248), 5)

PIN = (232, 178, 92)


def pin(x, y):
    rrect(x - 7, y - 16, x + 7, y + 26, 5, PIN, outline=(176, 128, 58), width=2)
    line([(x, y - 12), (x, y + 22)], (176, 128, 58), 3)


def wet_spots(cx, cy, w, h, n, seed):
    r = random.Random(seed)
    for _ in range(n):
        sx = cx + r.uniform(-w / 2, w / 2)
        sy = cy + r.uniform(-h / 2, h / 2)
        sr = r.uniform(10, 22)
        ellipse(sx - sr, sy - sr * 0.75, sx + sr, sy + sr * 0.75, (52, 74, 110, 72))


def sparkle(x, y, s=16):
    poly([(x, y - s), (x + s * 0.28, y - s * 0.28), (x + s, y),
          (x + s * 0.28, y + s * 0.28), (x, y + s), (x - s * 0.28, y + s * 0.28),
          (x - s, y), (x - s * 0.28, y - s * 0.28)], (255, 240, 160, 235))


def shirt(t, color, dark, wet=0, seed=1):
    cx, cy = line_y(t)
    w, h = 168, 196
    sway = 10
    body = [(cx - w / 2, cy + 26), (cx + w / 2, cy + 26),
            (cx + w / 2 + sway, cy + h), (cx - w / 2 + sway, cy + h)]
    sleeves_l = [(cx - w / 2, cy + 26), (cx - w / 2 - 62, cy + 86),
                 (cx - w / 2 - 18, cy + 122), (cx - w / 2 + 4, cy + 84)]
    sleeves_r = [(cx + w / 2, cy + 26), (cx + w / 2 + 62, cy + 86),
                 (cx + w / 2 + 18, cy + 122), (cx + w / 2 - 4, cy + 84)]
    for shp in (sleeves_l, sleeves_r, body):
        poly(shp, color, outline=dark, width=4)
    # collar + hem shading + fold lines
    d.arc(box(cx - 42, cy + 2, cx + 42, cy + 62), 15, 165, fill=dark, width=7 * S)
    line([(cx - w / 2 + sway + 6, cy + h - 20), (cx + w / 2 + sway - 6, cy + h - 20)], dark, 5)
    for fx in (-0.28, 0.05, 0.34):
        line([(cx + w * fx, cy + 70), (cx + w * fx + sway, cy + h - 34)],
             (0, 0, 0, 36), 7)
    if wet:
        wet_spots(cx + sway / 2, cy + h * 0.55, w * 0.8, h * 0.7, wet, seed)
    pin(cx - w / 2 + 14, cy + 8)
    pin(cx + w / 2 - 14, cy + 8)
    return cx, cy + h


def dress(t, color, dark, wet=0, seed=2):
    cx, cy = line_y(t)
    pts = [(cx - 52, cy + 24), (cx + 52, cy + 24), (cx + 40, cy + 108),
           (cx + 108, cy + 268), (cx - 96, cy + 268), (cx - 40, cy + 108)]
    poly(pts, color, outline=dark, width=4)
    for i in range(5):  # polka dots
        for j in range(3):
            dx, dy = cx - 64 + i * 34 + (j % 2) * 14, cy + 150 + j * 44
            if abs(dx - cx) < 40 + (dy - cy - 108) * 0.42:
                ellipse(dx - 10, dy - 10, dx + 10, dy + 10, (255, 255, 255, 190))
    line([(cx - 40, cy + 108), (cx + 40, cy + 108)], dark, 7)
    if wet:
        wet_spots(cx, cy + 180, 150, 140, wet, seed)
    pin(cx - 44, cy + 8)
    pin(cx + 44, cy + 8)
    return cx, cy + 268


def pants(t, color, dark, wet=0, seed=3):
    cx, cy = line_y(t)
    w, h = 150, 248
    poly([(cx - w / 2, cy + 22), (cx + w / 2, cy + 22),
          (cx + w / 2 - 6, cy + h), (cx + 16, cy + h), (cx, cy + 118),
          (cx - 16, cy + h), (cx - w / 2 + 6, cy + h)], color, outline=dark, width=4)
    rrect(cx - w / 2, cy + 22, cx + w / 2, cy + 58, 4, dark)
    for fx in (-0.3, 0.3):
        line([(cx + w * fx, cy + 76), (cx + w * fx, cy + h - 26)], (0, 0, 0, 40), 7)
    if wet:
        wet_spots(cx, cy + 140, w * 0.8, 170, wet, seed)
    pin(cx - w / 2 + 16, cy + 8)
    pin(cx + w / 2 - 16, cy + 8)
    return cx, cy + h


def towel(t, base, stripe, wet=0, seed=4):
    cx, cy = line_y(t)
    w, h = 196, 216
    rrect(cx - w / 2, cy + 20, cx + w / 2, cy + h, 10, base, outline=stripe, width=4)
    for i, sy in enumerate(range(52, h - 18, 40)):
        rrect(cx - w / 2 + 5, cy + sy, cx + w / 2 - 5, cy + sy + 17, 4,
              stripe if i % 2 == 0 else (255, 255, 255, 150))
    if wet:
        wet_spots(cx, cy + h * 0.55, w * 0.85, h * 0.75, wet, seed)
    pin(cx - w / 2 + 18, cy + 8)
    pin(cx + w / 2 - 18, cy + 8)
    return cx, cy + h


def socks(t, color, dark, wet=0, seed=5):
    cx, cy = line_y(t)
    for off, drop in [(-42, 0), (42, 18)]:
        x, y = cx + off, cy + 20 + drop
        poly([(x - 26, y), (x + 26, y), (x + 26, y + 92), (x + 58, y + 128),
              (x + 52, y + 162), (x - 26, y + 150)], color, outline=dark, width=4)
        rrect(x - 26, y, x + 26, y + 24, 4, dark)
        rrect(x - 26, y + 32, x + 26, y + 46, 3, (255, 255, 255, 170))
        pin(x, cy + 8 + drop)
    if wet:
        wet_spots(cx + 42, cy + 120, 70, 110, wet, seed)
    return cx, cy + 190


# Fresh laundry, left (still sunny, sparkling) -> right (first hits landing).
shirt(0.10, (255, 255, 255), (176, 196, 216))
sparkle(*[line_y(0.10)[0] - 96, line_y(0.10)[1] + 60])
sparkle(line_y(0.10)[0] + 104, line_y(0.10)[1] + 150, 12)
dress(0.245, (244, 114, 182), (190, 62, 128))
sparkle(line_y(0.245)[0] - 118, line_y(0.245)[1] + 120, 13)
pants(0.385, (70, 116, 196), (44, 78, 146))
towel(0.53, (94, 209, 196), (38, 150, 142), wet=3, seed=11)
shirt(0.675, (255, 196, 64), (214, 148, 32), wet=6, seed=12)
socks(0.79, (255, 122, 98), (206, 78, 58), wet=4, seed=13)
shirt(0.895, (150, 196, 255), (96, 140, 208), wet=9, seed=14)

# ---------------------------------------------------------------- first fat raindrops
def raindrop(x, y, size, alpha=235):
    """One comically fat drop: pointed top, round belly, bright highlight."""
    w, h = size * 0.62, size
    pts = []
    for i in range(25):
        a = math.pi * i / 24  # right side, tip -> bottom
        pts.append((x + math.sin(a) ** 1.9 * w / 2, y - h / 2 + (1 - math.cos(a)) / 2 * h))
    for i in range(24, -1, -1):
        a = math.pi * i / 24
        pts.append((x - math.sin(a) ** 1.9 * w / 2, y - h / 2 + (1 - math.cos(a)) / 2 * h))
    poly(pts, (86, 156, 235, alpha), outline=(44, 102, 190, alpha), width=3)
    ellipse(x - w * 0.30, y + h * 0.02, x - w * 0.02, y + h * 0.34,
            (220, 242, 255, alpha))


def splash(x, y, s=1.0):
    for dx, dy in [(-30, -14), (-14, -26), (4, -30), (20, -22), (32, -10)]:
        ellipse(x + dx * s - 6 * s, y + dy * s - 8 * s,
                x + dx * s + 6 * s, y + dy * s + 8 * s, (110, 180, 245, 230))
    d.arc(box(x - 38 * s, y - 14 * s, x + 38 * s, y + 16 * s), 0, 180,
          fill=(110, 180, 245), width=int(5 * S))


# Drops only just starting: sparse, huge, all on the cloud side.
drops = [
    (760, 420, 54), (880, 392, 66), (985, 448, 58), (1085, 398, 74),
    (1175, 462, 60), (1268, 405, 80), (1358, 470, 64), (1448, 412, 72),
    (1532, 458, 58), (830, 505, 46), (1030, 540, 50), (1218, 556, 54),
    (1395, 548, 48), (1508, 566, 52), (700, 468, 40), (1130, 330, 44),
    (1310, 322, 48), (1470, 336, 42),
]
for x, y, size in drops:
    line([(x + 16, y - size * 0.95), (x + 4, y - size * 0.55)],
         (140, 190, 240, 130), 5)  # motion streak
    raindrop(x, y, size)
# First splashes: on the yellow shirt, the blue shirt, and the ground.
splash(line_y(0.675)[0] + 30, line_y(0.675)[1] + 34, 0.9)
splash(line_y(0.895)[0] - 24, line_y(0.895)[1] + 30, 1.05)
splash(1330, 1064, 1.2)
splash(1120, 1096, 0.9)
ellipse(1240, 1086, 1430, 1122, (120, 180, 235, 150))  # newborn puddle
ellipse(1280, 1096, 1380, 1114, (190, 224, 250, 160))

# ---------------------------------------------------------------- the owner
# Big foreground figure, lower centre-right, mid-realization.
SKIN = (247, 196, 152)
SKIN_D = (222, 158, 112)
HAIR = (74, 48, 36)
TOP = (88, 178, 120)
TOP_D = (58, 138, 92)

ox, oy = 1010, 1140  # feet baseline centre
# legs + shoes
poly([(ox - 88, oy - 210), (ox - 18, oy - 210), (ox - 26, oy - 16), (ox - 96, oy - 16)],
     (74, 92, 140))
poly([(ox + 20, oy - 210), (ox + 92, oy - 210), (ox + 118, oy - 16), (ox + 34, oy - 16)],
     (64, 80, 126))
rrect(ox - 118, oy - 34, ox - 8, oy + 2, 16, (240, 240, 244), outline=(160, 160, 172), width=3)
rrect(ox + 22, oy - 34, ox + 142, oy + 2, 16, (240, 240, 244), outline=(160, 160, 172), width=3)
line([(ox - 104, oy - 16), (ox - 22, oy - 16)], (230, 96, 96), 7)
line([(ox + 38, oy - 16), (ox + 128, oy - 16)], (230, 96, 96), 7)
# torso (leaning back slightly, recoiling)
poly([(ox - 118, oy - 452), (ox + 112, oy - 466), (ox + 96, oy - 196), (ox - 92, oy - 196)],
     TOP, outline=TOP_D, width=5)
rrect(ox - 92, oy - 232, ox + 96, oy - 196, 6, TOP_D)
rrect(ox - 108, oy - 356, ox + 104, oy - 330, 6, (255, 255, 255, 170))
rrect(ox + 34, oy - 316, ox + 88, oy - 262, 8, TOP_D)  # chest pocket
# left arm: thrown up toward the laundry in a futile rescue reach
line([(ox - 104, oy - 430), (ox - 238, oy - 540)], SKIN, 52)
line([(ox - 104, oy - 430), (ox - 238, oy - 540)], SKIN_D, 52)  # subtle edge pass
line([(ox - 100, oy - 436), (ox - 232, oy - 540)], SKIN, 44)
ellipse(ox - 144, oy - 452, ox - 68, oy - 386, TOP)  # sleeve
hx, hy = ox - 252, oy - 556
ellipse(hx - 34, hy - 30, hx + 34, hy + 38, SKIN, outline=SKIN_D, width=3)
for i, a in enumerate([-1.9, -1.35, -0.85, -0.35, 0.25]):  # splayed fingers
    fx = hx + math.cos(a) * 62
    fy = hy + math.sin(a) * 62
    line([(hx + math.cos(a) * 22, hy + math.sin(a) * 22), (fx, fy)], SKIN, 17)
    ellipse(fx - 11, fy - 11, fx + 11, fy + 11, SKIN)
# right arm: clutching head in disbelief
line([(ox + 102, oy - 438), (ox + 216, oy - 520)], SKIN, 48)
line([(ox + 216, oy - 520), (ox + 150, oy - 668)], SKIN, 44)
ellipse(ox + 64, oy - 458, ox + 144, oy - 392, TOP)
ellipse(ox + 112, oy - 706, ox + 186, oy - 632, SKIN, outline=SKIN_D, width=3)

# head — the whole joke lives here
head_cx, head_cy, head_rx, head_ry = ox + 6, oy - 606, 128, 142
ellipse(head_cx - head_rx - 26, head_cy - 18, head_cx - head_rx + 26, head_cy + 52, SKIN)  # ears
ellipse(head_cx + head_rx - 26, head_cy - 18, head_cx + head_rx + 26, head_cy + 52, SKIN)
ellipse(head_cx - head_rx, head_cy - head_ry, head_cx + head_rx, head_cy + head_ry,
         SKIN, outline=SKIN_D, width=4)
# hair: a mop that was calm thirty seconds ago
for cx, cy, rx, ry in [(head_cx - 78, head_cy - 118, 72, 50),
                       (head_cx - 6, head_cy - 136, 84, 54),
                       (head_cx + 72, head_cy - 120, 70, 48),
                       (head_cx - 118, head_cy - 72, 44, 56),
                       (head_cx + 118, head_cy - 68, 42, 52)]:
    ellipse(cx - rx, cy - ry, cx + rx, cy + ry, HAIR)
poly([(head_cx - 126, head_cy - 104), (head_cx - 60, head_cy - 88),
      (head_cx - 8, head_cy - 106), (head_cx + 44, head_cy - 86),
      (head_cx + 92, head_cy - 102), (head_cx + 126, head_cy - 80),
      (head_cx + 126, head_cy - 130), (head_cx - 126, head_cy - 130)], HAIR)
# one rebellious strand standing up in alarm
d.arc(box(head_cx - 8, head_cy - 238, head_cx + 88, head_cy - 140), 300, 95,
      fill=HAIR, width=13 * S)
# cheeks flushing
ellipse(head_cx - 112, head_cy + 34, head_cx - 44, head_cy + 82, (246, 150, 130, 130))
ellipse(head_cx + 48, head_cy + 34, head_cx + 116, head_cy + 82, (246, 150, 130, 130))
# eyebrows: shot up, uneven — left higher (it saw the cloud first)
line([(head_cx - 96, head_cy - 66), (head_cx - 58, head_cy - 84), (head_cx - 18, head_cy - 72)],
     HAIR, 15)
line([(head_cx + 22, head_cy - 62), (head_cx + 62, head_cy - 76), (head_cx + 98, head_cy - 56)],
     HAIR, 15)
# eyes: wide, pupils rolled up-right at the cloud
for ex in (head_cx - 58, head_cx + 60):
    ellipse(ex - 40, head_cy - 58, ex + 40, head_cy + 22, (255, 255, 255),
            outline=(90, 64, 48), width=4)
    ellipse(ex + 6, head_cy - 52, ex + 38, head_cy - 20, (46, 36, 30))   # iris, up-right
    ellipse(ex + 14, head_cy - 48, ex + 26, head_cy - 36, (255, 255, 255))
# nose
line([(head_cx + 4, head_cy + 6), (head_cx - 8, head_cy + 40), (head_cx + 10, head_cy + 46)],
     SKIN_D, 7)
# mouth: open "oh no" oval, slightly lopsided
ellipse(head_cx - 38, head_cy + 66, head_cx + 46, head_cy + 136, (122, 44, 44),
        outline=(96, 32, 32), width=4)
ellipse(head_cx - 22, head_cy + 104, head_cx + 32, head_cy + 132, (224, 112, 112))
rrect(head_cx - 30, head_cy + 68, head_cx + 38, head_cy + 88, 8, (255, 255, 255))
# sweat / first-drop-on-forehead: one fat drop has found the owner too
raindrop(head_cx + 96, head_cy - 116, 46)
splash(head_cx + 96, head_cy - 88, 0.55)
for sx, sy in [(head_cx - 150, head_cy - 40), (head_cx - 168, head_cy + 26)]:
    raindrop(sx, sy, 34, alpha=200)

# laundry basket at their feet — freshly emptied, about to be refilled at speed
bx, by = ox - 356, oy - 6
poly([(bx - 118, by - 128), (bx + 118, by - 128), (bx + 88, by), (bx - 88, by)],
     (250, 176, 92), outline=(204, 132, 56), width=5)
for i in range(-3, 4):
    line([(bx + i * 32, by - 124), (bx + i * 24, by - 6)], (204, 132, 56), 7)
line([(bx - 108, by - 78), (bx + 108, by - 78)], (204, 132, 56), 7)
line([(bx - 98, by - 38), (bx + 98, by - 38)], (204, 132, 56), 7)
rrect(bx - 132, by - 150, bx + 132, by - 118, 14, (255, 196, 110),
      outline=(204, 132, 56), width=4)
# one last folded towel inside, still dry, still hopeful
rrect(bx - 76, by - 196, bx + 66, by - 142, 16, (255, 255, 255),
      outline=(176, 196, 216), width=4)
line([(bx - 76, by - 170), (bx + 66, by - 170)], (150, 196, 255), 9)

# a couple of dropped clothespins on the grass — the rush has begun
for px_, py_, ang in [(560, 1088, 0.5), (640, 1124, -0.4)]:
    dx, dy = math.cos(ang) * 30, math.sin(ang) * 30
    line([(px_ - dx, py_ - dy), (px_ + dx, py_ + dy)], PIN, 15)

# ---------------------------------------------------------------- finish
img = img.resize((W, H), Image.LANCZOS)
img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
img.save(OUT, "PNG", optimize=True)
print(f"wrote {OUT}  {img.size[0]}x{img.size[1]}  mode={img.mode}")
