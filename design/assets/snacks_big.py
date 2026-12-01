"""Legendary snacks — big versions with a golden halo (for the boss-end comics and the finale).
Ticket: אייקוני הנישנושים האגדיים (01.12.2026) · art-snacks.md
Each snack: 64x64 RGBA, pixel art, outline #3A2618, light from top-left, drawn as the food itself.
  python3 snacks_big.py  ->  snacks_big/<id>.png  (+ <id>_halo.png, the version with the golden halo)
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw

N = 64
OL = (0x3A, 0x26, 0x18, 255)
OUT = 'snacks_big'


def hx(s, a=255):
    s = s.lstrip('#'); return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def new():
    return Image.new('RGBA', (N, N), (0, 0, 0, 0))


def outline(im, col=OL):
    a = np.array(im); m = a[:, :, 3] > 0
    grow = m.copy(); grow[1:, :] |= m[:-1, :]; grow[:-1, :] |= m[1:, :]; grow[:, 1:] |= m[:, :-1]; grow[:, :-1] |= m[:, 1:]
    out = np.zeros_like(a); out[grow & ~m] = col; out[m] = a[m]
    return Image.fromarray(out)


def inner_lines(im, col=OL):
    """Dark line where two differently-tagged parts meet is drawn by the caller; this just composites."""
    return im


def comp(*layers):
    base = layers[0]
    for l in layers[1:]: base = Image.alpha_composite(base, l)
    return base


# ------------------------------------------------------------------ halo
def halo(seed=1):
    im = new(); px = im.load(); c = (N - 1) / 2
    for y in range(N):
        for x in range(N):
            r = math.hypot(x - c, y - c) / (N / 2)
            if r < 1:
                a = int(150 * (1 - r) ** 1.6)
                px[x, y] = (255, 214, 102, a)
    d = ImageDraw.Draw(im)
    for k in range(12):                       # soft rays
        ang = k * math.pi / 6 + math.pi / 12
        x1, y1 = c + math.cos(ang) * 31, c + math.sin(ang) * 31
        d.line((c + math.cos(ang) * 18, c + math.sin(ang) * 18, x1, y1), fill=(255, 230, 140, 70 if k % 2 else 110), width=2)
    rnd = random.Random(seed)
    spark = Image.new('RGBA', (N, N), (0, 0, 0, 0)); s = ImageDraw.Draw(spark)
    for (x, y, big) in ((7, 10, 1), (55, 8, 0), (58, 44, 1), (5, 50, 0), (32, 2, 0), (50, 58, 0)):
        s.point((x, y), (255, 255, 255, 255))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): s.point((x + dx, y + dy), (255, 236, 160, 255))
        if big:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)): s.point((x + dx, y + dy), (255, 214, 102, 200))
    return Image.alpha_composite(im, spark)


# ------------------------------------------------------------------ 1. popcorn
def popcorn():
    im = new(); d = ImageDraw.Draw(im)
    RED = [hx('FF6A5A'), hx('E2231A'), hx('B01A12')]; WH = [hx('FFFFFF'), hx('F2ECDD'), hx('D6CCBA')]
    top, bot = 30, 58
    for y in range(top, bot + 1):           # bucket, tapering
        t = (y - top) / (bot - top); x0 = round(14 + 4 * t); x1 = round(49 - 4 * t)
        w = x1 - x0
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(w, 1); stripe = int(u * 6) % 2
            shade = 0 if u < 0.22 else (1 if u < 0.72 else 2)
            d.point((x, y), (RED if stripe == 0 else WH)[shade])
    d.rectangle((12, 28, 51, 31), fill=hx('F2ECDD')); d.line((12, 28, 51, 28), fill=hx('FFFFFF')); d.line((12, 31, 51, 31), fill=hx('D6CCBA'))
    d.line((13, 32, 50, 32), fill=hx('B01A12', 160))
    body = outline(im)
    # kernels: cream puffs with yellow shading, overlapping, a few flying
    K = new(); kd = ImageDraw.Draw(K); rnd = random.Random(3)
    kern = [(16, 24, 5), (23, 20, 6), (31, 17, 6), (39, 20, 6), (46, 24, 5), (20, 27, 5), (28, 25, 6), (36, 25, 6), (44, 28, 4),
            (27, 12, 4), (35, 11, 4), (13, 28, 4), (50, 28, 3)]
    kernels = []
    for (x, y, r) in kern:
        k = new(); q = ImageDraw.Draw(k)
        q.ellipse((x - r, y - r, x + r, y + r), fill=hx('FFF6D6'))
        q.ellipse((x - r + 1, y - r + 1, x + r - 2, y + r - 2), fill=hx('FFFFFF'))
        q.arc((x - r, y - r, x + r, y + r), 20, 160, fill=hx('F2D98A'))
        q.point((x + r // 2, y + r // 2), hx('E8B730')); q.point((x - 1, y + r - 1), hx('F2D98A'))
        for _ in range(2):                    # lumpy edge
            a = rnd.uniform(0, 6.28); q.ellipse((x + math.cos(a) * r * .8 - 2, y + math.sin(a) * r * .8 - 2, x + math.cos(a) * r * .8 + 2, y + math.sin(a) * r * .8 + 2), fill=hx('FFF6D6'))
        kernels.append(outline(k))
    for k in kernels: K = Image.alpha_composite(K, k)
    for (x, y) in ((10, 14), (54, 15), (45, 7)):   # flying kernels
        k = new(); q = ImageDraw.Draw(k); q.ellipse((x - 2, y - 2, x + 2, y + 2), fill=hx('FFF6D6')); q.point((x - 1, y - 1), hx('FFFFFF')); q.point((x + 1, y + 1), hx('F2D98A'))
        K = Image.alpha_composite(K, outline(k))
    return comp(K, body) if False else comp(body, K)


# ------------------------------------------------------------------ 2. wavy chips
def chip(cx, cy, rx, ry, ang, phase, seed):
    im = new(); px = im.load(); a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); rnd = random.Random(seed)
    LIGHT, MID, DARK, EDGE = hx('FFE9A8'), hx('F4C45C'), hx('D9962E'), hx('A86A24')
    for y in range(N):
        for x in range(N):
            dx, dy = x + .5 - cx, y + .5 - cy; u = dx * ca + dy * sa; v = -dx * sa + dy * ca
            wob = 1 + 0.07 * math.sin(3 * math.atan2(v, u) + seed)
            r = (u / (rx * wob)) ** 2 + (v / (ry * wob)) ** 2
            if r <= 1:
                w = math.sin((u + phase) * 1.15)                          # ridges across the chip
                c = LIGHT if w > 0.55 else (MID if w > -0.35 else DARK)
                if v > ry * 0.35 and c == LIGHT: c = MID                    # lower half a bit darker
                if r > 0.78 and rnd.random() < 0.55: c = EDGE if rnd.random() < 0.5 else DARK   # browned rim
                px[x, y] = c
    for _ in range(5):                                                   # seasoning flecks
        x, y = int(cx + rnd.uniform(-rx * .6, rx * .6)), int(cy + rnd.uniform(-ry * .5, ry * .5))
        if px[x, y][3]: px[x, y] = hx('C25A14')
    return outline(im)


def chips():
    return comp(chip(38, 22, 19, 13, 25, 0, 1), chip(26, 40, 21, 13, -12, 1.4, 2), chip(47, 47, 12, 8, 40, 0.6, 3))


# ------------------------------------------------------------------ 3. kinder fingers
def finger(x0, y0, h, seed, bite=False):
    """A chocolate finger: 4 chunks with bevels, rounded top; optional bite showing the white milk filling."""
    im = new(); d = ImageDraw.Draw(im)
    CH = [hx('B87A48'), hx('8A5430'), hx('6A3E22'), hx('4A2A16')]
    w = 12; n = 4; ch = h // n
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 4, fill=CH[1])
    d.rectangle((x0 + w - 3, y0 + 2, x0 + w, y0 + h - 1), fill=CH[2])
    for k in range(n):
        ty = y0 + k * ch
        d.line((x0 + 1, ty + 1, x0 + w - 2, ty + 1), fill=CH[0])                 # bevel light (top of chunk)
        d.line((x0 + 1, ty + 1, x0 + 1, ty + ch - 2), fill=CH[0])                # bevel light (left)
        if k: d.line((x0, ty, x0 + w, ty), fill=CH[3])                          # groove
        d.point((x0 + 3, ty + 3), hx('D9A070'))                                  # gloss dot
    if bite:   # broken-off top: jagged edge and the white milk filling inside the chocolate shell
        d.rectangle((x0, y0 - 1, x0 + w, y0 + 4), fill=(0, 0, 0, 0))
        top = [0, 1, 0, 2, 1, 0, 1, 2, 0, 1, 0, 1, 0]
        for i, t in enumerate(top): d.line((x0 + i, y0 + t, x0 + i, y0 + 6), fill=CH[1])
        d.rectangle((x0 + 3, y0 + 3, x0 + w - 3, y0 + 7), fill=hx('F2ECDD'))
        d.line((x0 + 3, y0 + 3, x0 + w - 4, y0 + 3), fill=hx('FFFFFF'))
        d.line((x0 + w - 3, y0 + 4, x0 + w - 3, y0 + 7), fill=hx('D9CFBC'))
        for (cx, cy) in ((x0 + 15, y0 - 4), (x0 + 17, y0 + 1), (x0 - 4, y0 - 2)):   # crumbs
            d.rectangle((cx, cy, cx + 1, cy + 1), fill=CH[1])
    im = outline(im)
    d = ImageDraw.Draw(im)
    for k in range(1, n): d.line((x0, y0 + k * ch, x0 + w, y0 + k * ch), fill=OL)
    return im


def kinder():
    return comp(finger(17, 10, 46, 1), finger(34, 6, 50, 2, bite=True))


# ------------------------------------------------------------------ 4. cheetos "kaafa" (hand)
def cheetos():
    im = new(); d = ImageDraw.Draw(im)
    def cap(x0, y0, x1, y1, r):   # capsule
        d.line((x0, y0, x1, y1), fill=(255, 0, 0, 255), width=r * 2)
        d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=(255, 0, 0, 255)); d.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=(255, 0, 0, 255))
    cap(30, 30, 27, 8, 5); cap(40, 30, 40, 9, 5); cap(49, 32, 52, 14, 4)          # 3 fingers up
    d.ellipse((14, 22, 52, 56), fill=(255, 0, 0, 255))                             # palm
    cap(16, 40, 9, 30, 5)                                                          # thumb
    d.ellipse((24, 35, 34, 45), fill=(0, 0, 0, 0))                                 # the hole (ok-ring)
    m = np.array(im)[:, :, 3] > 0
    # texture: crunchy orange with speckles, light from top-left
    rnd = np.random.default_rng(7); out = np.zeros((N, N, 4), np.uint8)
    yy, xx = np.mgrid[0:N, 0:N]
    lum = (-(xx - 32) - (yy - 32)) / 64.0 + rnd.normal(0, .18, (N, N))
    ramp = [hx('FFD27A'), hx('F7B544'), hx('E39A2E'), hx('C9822A'), hx('A8641E')]
    idx = np.clip((0.55 - lum) * 3.2, 0, 4).astype(int)
    for i, c in enumerate(ramp): out[m & (idx == i)] = c
    spk = m & (rnd.random((N, N)) < 0.08); out[spk] = hx('C25A14')
    lt = m & (rnd.random((N, N)) < 0.05); out[lt] = hx('FFE9A8')
    im = Image.fromarray(out)
    # inner contour around the hole + finger gaps
    d = ImageDraw.Draw(im)
    d.ellipse((23, 34, 35, 46), outline=OL)
    for (x0, y0, x1, y1) in ((35, 26, 35, 10), (45, 28, 46, 13)):
        d.line((x0, y0, x1, y1), fill=OL)
    d.line((17, 34, 21, 40), fill=hx('A8641E'))
    im = outline(im)
    # cheese dust around
    dd = ImageDraw.Draw(im)
    for (x, y) in ((8, 50), (12, 55), (55, 50), (58, 40), (6, 18), (57, 26)):
        dd.point((x, y), hx('F7B544')); dd.point((x + 1, y), hx('E39A2E'))
    return im


# ------------------------------------------------------------------ 5. plain sufganiya
def sufganiya():
    im = new(); d = ImageDraw.Draw(im)
    DOUGH = [hx('EDB06A'), hx('D08A40'), hx('A8662C'), hx('7E4A20')]
    d.ellipse((5, 22, 58, 58), fill=DOUGH[2])                                    # body, shaded
    d.ellipse((5, 21, 55, 54), fill=DOUGH[1])
    d.ellipse((6, 21, 46, 46), fill=DOUGH[0])
    d.chord((8, 30, 55, 58), 35, 145, fill=DOUGH[3])
    # pale band around the middle (the un-fried ring)
    for x in range(6, 58):
        t = (x - 31.5) / 26.5; y = round(43 + 4 * (1 - t * t))
        col = hx('F8E8C4') if x < 36 else (hx('EED6A6') if x < 48 else hx('D8BC88'))
        for k in range(3): d.point((x, y - k), col)
    # powdered sugar cap
    m = new(); md = ImageDraw.Draw(m); md.ellipse((7, 18, 56, 44), fill=(255, 255, 255, 255))
    a = np.array(m)[:, :, 3] > 0; rnd = np.random.default_rng(5); arr = np.array(im)
    yy, xx = np.mgrid[0:N, 0:N]
    edge_y = 31 + 6 * np.sqrt(np.clip(1 - ((xx - 31.5) / 24.5) ** 2, 0, 1))
    cap = a & (yy <= edge_y + rnd.integers(-1, 2, (N, N)))
    sugar = rnd.random((N, N))
    arr[cap & (sugar < .78)] = hx('FFFFFF'); arr[cap & (sugar >= .78) & (sugar < .93)] = hx('F4F1E8'); arr[cap & (sugar >= .93)] = hx('E0D6C4')
    arr[cap & (xx > 44) & (sugar < .5)] = hx('E6E0D4')
    drip = (~cap) & a & (yy <= edge_y + 3) & (rnd.random((N, N)) < .35); arr[drip] = hx('F4F1E8')
    im = outline(Image.fromarray(arr))
    d = ImageDraw.Draw(im)
    for (x, y) in ((14, 8), (22, 4), (33, 9), (44, 5), (52, 11), (27, 13), (40, 14)):   # falling sugar
        d.point((x, y), hx('FFFFFF')); d.point((x, y + 1), hx('E6E0D4'))
    return im


SNACKS = {'popcorn': popcorn, 'chips': chips, 'kinder': kinder, 'cheetos': cheetos, 'sufganiya': sufganiya}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n, f in SNACKS.items():
        im = f(); im.save(f'{OUT}/{n}.png')
        Image.alpha_composite(halo(), im).save(f'{OUT}/{n}_halo.png')
    print('ok')
