"""World 3 - Burnt Eggplant Fields ("שדות החציל השרוף"): an eggplant field at sunset with grill moments.
Screen 1 of 4, 480x270, 3/4 top-down. Mai walks on the field (furrows, paths, scorched patches);
the tahini river is not walkable except over the grill-grate bridge.

Outputs (./world3/):
  ground.png   flat layer: soil + furrows, paths, scorched patches with embers, tahini river, grill bridge, paw prints
  walk.png     1-bit walk mask (white = Mai's feet may stand here)
  obj_<id>.png standing objects, drawn back-to-front by foot line
  bag_move.png, bag_coin.png, smoke.png, layout.json
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw
from world1 import W, H, OL, hx, R, new, outline, bag

OUT = 'world3'
os.makedirs(OUT, exist_ok=True)

# ---- palette: world 3 "charred field at sunset" (art-bible 3.6)
SOIL   = R('B08088', '8E6272', '6C4658', '4A2E40')    # dusky plum field soil
PATH   = R('F6D2A2', 'E6B07E', 'C2865E', '8E5C40')    # sun-baked peach paths
CHAR   = R('5E4852', '3E2E38', '2C2028', '1E161C')    # scorched earth
ASH    = R('C8B8BE', '948290')                        # ash flecks
EMBER  = R('FFE69A', 'FFAE48', 'EE6A2A', 'A8321E')    # glowing coals
EGG    = R('C9A0E6', '7E4BA6', '55307A', '331A4E')    # eggplant skin
EGGSH  = hx('F2E4FA')                                 # glossy shine
CALYX  = R('B6CC72', '7C9A44', '546E2E', '34461C')    # green cap / stems
LEAF   = R('BCC69E', '8E9E76', '667656', '42503A')    # fuzzy grey-green eggplant leaves
VEIN   = hx('8A6A8E')                                 # purple leaf midrib
BLOOM  = R('E6D2F4', 'B996DA', 'FFD84A')              # eggplant flowers (lavender + yellow heart)
TAHINI = R('FBF0D6', 'EEDAAE', 'D4B984', 'AA8E5E')    # the river
OIL    = R('F6DA6A', 'D8B23A')                        # olive-oil pools on the tahini
PARSLEY = R('7CB850', '4E8A34')
PAPRIKA = hx('C84A2A')
GRILL  = R('B4B2BE', '7C7A88', '52505C', '2E2C36')    # grill grates (bridge, braziers)
FLESH  = R('F8E6B6', 'DCB87E', 'A87E4E', '6E4C2E')    # roasted eggplant flesh
BURNT  = R('5A4256', '3C2A3A', '281A28', '180E18')    # charred eggplant skin
GARLIC = R('FBF6F2', 'EADCE2', 'C8B2C0', '967E92')
WOOD   = R('D8A472', 'B07A4C', '84552E', '583618')
SMOKE  = (228, 214, 226)


# =============================================================== helpers
def catmull(pts, n=24):
    out = []; p = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(pts[-1]); return out


def stroke_mask(pts, width, squash=.62):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for x, y in catmull(pts):
        d.ellipse((x - width, y - width * squash, x + width, y + width * squash), fill=255)
    return np.array(m) > 0


def shift(m, dy=0, dx=0):
    o = np.zeros_like(m); h, w = m.shape
    ys = slice(max(dy, 0), h + min(dy, 0)); yd = slice(max(-dy, 0), h + min(-dy, 0))
    xs = slice(max(dx, 0), w + min(dx, 0)); xd = slice(max(-dx, 0), w + min(-dx, 0))
    o[ys, xs] = m[yd, xd]; return o


def edge_of(m):
    return m & ~(shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1))


def blob(cx, cy, rx, ry, seed, w=W, h=H):
    rnd = random.Random(seed); ph = [rnd.random() * 6 for _ in range(3)]
    yy, xx = np.mgrid[0:h, 0:w]
    ang = np.arctan2((yy - cy) / ry, (xx - cx) / rx)
    wob = 1 + .14 * np.sin(3 * ang + ph[0]) + .09 * np.sin(5 * ang + ph[1]) + .05 * np.sin(11 * ang + ph[2])
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < wob ** 2


# =============================================================== GROUND
EXTRA_BURNS = 13
BURNS_OUT = []


def field_ground(paths, river=None, bridges=(), burns=(), paws=(), seed=31, glow_from=(0, 0)):
    """paths: [(pts, half-width)], river: (pts, half-width), bridges: [(x0,y0,x1,y1,'h'|'v')], burns: [(cx,cy,rx,ry)]."""
    rng = np.random.default_rng(seed); rr = random.Random(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    a = np.zeros((H, W, 4), np.uint8); a[:] = SOIL[1]
    blot = np.sin(xx / 39.0 + 1) * np.cos(yy / 27.0) + np.sin((xx + 2 * yy) / 57.0)
    a[blot > 1.05] = hx('A07280'); a[blot < -1.15] = hx('7E5466')
    sp = rng.random((H, W))
    # furrows: gently waving rows across the field (a dark groove with a lit ridge above it)
    wave = yy + 3 * np.sin(xx / 31.0 + yy / 90.0)
    row = np.mod(wave, 12)
    a[(row >= 0) & (row < 1.2)] = SOIL[2]; a[(row >= 10.6) & (row < 11.6)] = SOIL[0]
    a[(row >= 1.2) & (row < 2) & (sp > .5)] = SOIL[2]
    a[sp > .988] = SOIL[3]; a[sp < .006] = SOIL[0]
    # dry straw bits
    for _ in range(140):
        x, y = rr.randrange(2, W - 4), rr.randrange(2, H - 2); a[y, x:x + 2] = hx('C99C84')

    # scorched patches: dark ash with a dithered rim, ash flecks and a few live coals
    burnt = np.zeros((H, W), bool)
    burns = [(cx, cy, rx * 1.35, ry * 1.35) for cx, cy, rx, ry in burns]
    for _ in range(EXTRA_BURNS):                                   # more small scorch marks all over the field
        burns.append((rr.randrange(20, W - 20), rr.randrange(16, H - 12), rr.randint(10, 19), rr.randint(5, 9)))
    BURNS_OUT.clear(); BURNS_OUT.extend([[int(cx), int(cy), int(rx), int(ry)] for cx, cy, rx, ry in burns])
    for i, (cx, cy, rx, ry) in enumerate(burns):
        core = blob(cx, cy, rx, ry, seed + 50 + i); rim = blob(cx, cy, rx + 5, ry + 3, seed + 50 + i) & ~core
        a[rim & ((xx + yy) % 2 == 0)] = CHAR[0]; a[core] = CHAR[1]
        inner = blob(cx, cy, rx * .6, ry * .6, seed + 70 + i); a[inner] = CHAR[2]
        a[core & (sp > .93)] = CHAR[0]; a[core & (sp > .975)] = ASH[1]; a[core & (sp > .992)] = ASH[0]
        a[inner & (sp < .03)] = EMBER[3]; a[inner & (sp < .016)] = EMBER[2]; a[inner & (sp < .006)] = EMBER[1]
        # glowing cracks: short zig-zag veins of live coal through the ash
        for k in range(max(1, int(rx // 6))):
            x, y = cx + rr.uniform(-rx * .5, rx * .5), cy + rr.uniform(-ry * .4, ry * .4); ang = rr.uniform(0, math.pi)
            for j in range(int(rx * .7)):
                ang += rr.uniform(-.7, .7); x += math.cos(ang); y += math.sin(ang) * .6
                xi, yi = int(x), int(y)
                if 0 <= yi < H and 0 <= xi < W and core[yi, xi]:
                    a[yi, xi] = EMBER[2] if j % 4 else EMBER[1]
                    if 0 <= yi + 1 < H and core[yi + 1, xi]: a[yi + 1, xi] = EMBER[3]
        burnt |= core

    # paths
    pm = np.zeros((H, W), bool)
    for pts, wd in paths: pm |= stroke_mask(pts, wd)
    a[pm] = PATH[1]
    inner = pm & shift(pm, 2, 0) & shift(pm, -2, 0)
    a[pm & ~inner] = PATH[2]; a[edge_of(pm)] = PATH[3]
    a[pm & (sp > .965)] = PATH[0]; a[pm & (sp < .015)] = PATH[2]
    a[shift(pm, 1, 0) & ~pm] = SOIL[3]                       # little lip below the path

    # tahini river (not walkable)
    rv = np.zeros((H, W), bool)
    if river:
        pts, wd = river; rv = stroke_mask(pts, wd, squash=1.0)
        bank = stroke_mask(pts, wd + 3, squash=1.0) & ~rv
        a[bank] = SOIL[3]; a[bank & shift(rv, 2, 0)] = SOIL[2]
        a[rv] = TAHINI[1]
        r_in = rv & shift(rv, 3, 0) & shift(rv, -3, 0) & shift(rv, 0, 3) & shift(rv, 0, -3)
        a[rv & ~r_in] = TAHINI[2]; a[rv & shift(~rv, 1, 0)] = TAHINI[3]        # top edge = shaded bank
        a[rv & shift(~rv, -1, 0)] = TAHINI[0]
        # read as a thick, glossy liquid: lit band on the west side, shade on the east, flowing streaks
        cxr = np.full(H, -1.0)
        for y in range(H):
            xs_ = np.nonzero(rv[y])[0]
            if len(xs_): cxr[y] = xs_.mean()
        u = (xx - cxr[:, None]) / wd
        a[rv & (u > -.78) & (u < -.5)] = TAHINI[0]
        a[rv & (u > .5) & (u < .8)] = TAHINI[2]
        for _ in range(70):
            y = rr.randrange(2, H - 12)
            if cxr[y] < 0: continue
            x = int(cxr[y] + rr.uniform(-.4, .45) * wd); ln = rr.randint(5, 11)
            for k in range(ln):
                yk = y + k; xk = x + int(round(1.2 * math.sin(k / 2.2 + x)))
                if 0 <= yk < H and r_in[yk, xk]: a[yk, xk] = TAHINI[0] if k < ln - 2 else TAHINI[2]
        wet = stroke_mask(pts, wd + 1, squash=1.0) & ~rv
        a[wet] = hx('5A3848')
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    if river:
        ys, xs = np.nonzero(r_in)
        for k in range(10):                                   # olive-oil pools + parsley + paprika
            i = rr.randrange(len(xs)); x, y = int(xs[i]), int(ys[i])
            if not r_in[max(0, y - 3):y + 4, max(0, x - 5):x + 6].all(): continue
            if k % 2 == 0:
                d.ellipse((x - 4, y - 2, x + 4, y + 2), fill=OIL[1]); d.ellipse((x - 3, y - 2, x + 2, y), fill=OIL[0])
            elif k % 3 == 0:
                d.point((x, y), PAPRIKA); d.point((x + 2, y + 1), PAPRIKA); d.point((x - 1, y + 2), PAPRIKA)
            else:
                d.point((x, y), PARSLEY[1]); d.point((x + 1, y), PARSLEY[0]); d.point((x + 3, y + 1), PARSLEY[1])

    # grill-grate bridges over the tahini
    br = np.zeros((H, W), bool)
    for x0, y0, x1, y1, o in bridges:
        br[y0:y1, x0:x1] = True
        d.rectangle((x0 - 1, y1, x1, y1 + 2), fill=TAHINI[3])           # shadow on the river
        d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=GRILL[3])
        if o == 'h':
            for y in range(y0 + 2, y1 - 2, 3):
                d.line((x0 + 1, y, x1 - 2, y), fill=GRILL[1]); d.line((x0 + 1, y - 1, x1 - 2, y - 1), fill=GRILL[0]) if (y - y0) % 6 == 2 else None
            for x in range(x0 + 3, x1 - 2, 10): d.line((x, y0 + 1, x, y1 - 2), fill=GRILL[2])
            d.line((x0, y0, x1 - 1, y0), fill=GRILL[0]); d.line((x0, y1 - 1, x1 - 1, y1 - 1), fill=GRILL[2])
        else:
            for x in range(x0 + 2, x1 - 2, 3): d.line((x, y0 + 1, x, y1 - 2), fill=GRILL[1])
            for y in range(y0 + 3, y1 - 2, 10): d.line((x0 + 1, y, x1 - 2, y), fill=GRILL[2])
            d.line((x0, y0, x0, y1 - 1), fill=GRILL[0]); d.line((x1 - 1, y0, x1 - 1, y1 - 1), fill=GRILL[2])
        for x in range(x0 + 6, x1 - 4, 13): d.point((x, y0 + 4), CHAR[2]); d.point((x + 1, y0 + 5), CHAR[2])   # a bit of char on the bars
        for px in (x0 - 2, x1 + 1):                                      # posts in the tahini
            if 0 <= px < W:
                d.rectangle((px - 1, y0 + 2, px + 1, y1), fill=GRILL[2]); d.point((px - 1, y0 + 2), GRILL[0])
    for x, y in paws:
        c = GRILL[3] if br[y, x] else (PATH[3] if pm[y, x] else SOIL[3])
        d.ellipse((x, y, x + 2, y + 2), fill=c)
        for dx, dy in ((-1, -2), (1, -3), (3, -2)): d.point((x + dx, y + dy), c)

    # ash flecks drifted over the whole field
    a2 = np.array(im); a2[(sp > .9935) & ~rv] = ASH[1]; a2[(sp > .9978) & ~rv] = ASH[0]; im = Image.fromarray(a2)
    # heat: an orange-red glow hanging over every scorched patch
    hg = new(); hd = ImageDraw.Draw(hg)
    for cx, cy, rx, ry in burns:
        for k in range(4):
            f = 1.9 - k * .3; hd.ellipse((cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f), fill=(255, 110, 40, 10 + k * 6))
    im = Image.alpha_composite(im, hg)
    # sunset light: warm wash from the low sun (west), cooler violet toward the far corner
    g = np.zeros((H, W, 4), np.uint8)
    dist = np.hypot(xx - glow_from[0], (yy - glow_from[1]) * 1.4) / math.hypot(W, H * 1.4)
    warm = np.clip(1 - dist * 1.6, 0, 1); cool = np.clip(dist * 1.5 - .55, 0, 1)
    g[..., 0] = 255; g[..., 1] = 168; g[..., 2] = 96; g[..., 3] = (warm * 60).astype(np.uint8)
    im = Image.alpha_composite(im, Image.fromarray(g))
    c = np.zeros((H, W, 4), np.uint8); c[..., :3] = (70, 40, 100); c[..., 3] = (cool * 40).astype(np.uint8)
    im = Image.alpha_composite(im, Image.fromarray(c))
    # smoky vignette: the edges of the screen sink into dark smoke
    ex_ = np.minimum(xx, W - 1 - xx) / 70.0; ey_ = np.minimum(yy, H - 1 - yy) / 50.0
    vig = np.clip(1 - np.minimum(ex_, ey_), 0, 1) ** 1.6
    v = np.zeros((H, W, 4), np.uint8); v[..., :3] = (40, 24, 40); v[..., 3] = (vig * 150).astype(np.uint8)
    im = Image.alpha_composite(im, Image.fromarray(v))

    walk = ~rv | br
    pad = np.pad(walk, 2, mode='edge')
    walk = walk & pad[2:-2, 4:] & pad[2:-2, :-4] & pad[:-4, 2:-2]
    return im, walk, dict(path=pm, river=rv, burnt=burnt, burns=list(BURNS_OUT))


# =============================================================== OBJECTS
def eggplant_fruit(w=12, h=26, seed=0, tilt=0):
    """A glossy hanging eggplant: teardrop, shine top-left, green star cap + stalk."""
    im = new(w + 6, h + 8); a = np.zeros((h + 8, w + 6, 4), np.uint8)
    cx = (w + 6) / 2
    m = np.zeros((h + 8, w + 6), bool)
    for y in range(6, h + 6):
        t = (y - 6) / (h - 1)                                   # 0 top .. 1 bottom
        half = (w / 2) * (.45 + .55 * math.sin(min(1, t * 1.15) * math.pi * .62) ** .8)
        if t > .85: half *= math.sqrt(max(0, 1 - ((t - .85) / .17) ** 2))
        x0 = cx - half + tilt * t; x1 = cx + half + tilt * t
        m[y, max(0, int(round(x0))):int(round(x1))] = True
    a[m] = EGG[1]
    sh = m & ~shift(m, 0, -3); a[sh] = EGG[2]; a[m & ~shift(m, -2, 0)] = EGG[2]
    a[m & ~shift(m, 0, -1) & ~shift(m, -1, 0)] = EGG[3]
    lt = m & ~shift(m, 0, 2) & shift(m, 0, -3); a[lt] = EGG[0]
    ys, xs = np.nonzero(m); top = ys.min()
    for k in range(int(h * .35)):                               # long shine streak
        y = top + int(h * .3) + k; row = np.nonzero(m[y])[0]
        if len(row): a[y, row[0] + 2] = EGGSH if k < h * .2 else EGG[0]
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    # cap: green star leaves draped over the top
    cy = top + 2
    d.polygon([(cx - w * .42, cy + 3), (cx - w * .2, cy - 1), (cx, cy - 2), (cx + w * .2, cy - 1), (cx + w * .42, cy + 3),
               (cx + w * .18, cy + 2), (cx + w * .08, cy + 6), (cx - w * .06, cy + 3), (cx - w * .2, cy + 6), (cx - w * .26, cy + 2)], fill=CALYX[1])
    d.line((cx - w * .3, cy + 1, cx - w * .05, cy - 1), fill=CALYX[0])
    d.rectangle((cx - 1, cy - 6, cx, cy - 1), fill=CALYX[2]); d.point((cx - 1, cy - 6), CALYX[1])
    return outline(im)


SCORCH = R('8A7A5A', '6A563E', '4A3A2C', '2A1E18')


def leaf(d_arr, cx, cy, rx, ry, ang, seed, shade_dark=False, scorched=False):
    """Paint one big wavy eggplant leaf into the array (local canvas)."""
    h, w = d_arr.shape[:2]; rnd = random.Random(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    ca, sa = math.cos(ang), math.sin(ang)
    u = ((xx - cx) * ca + (yy - cy) * sa) / rx; v = (-(xx - cx) * sa + (yy - cy) * ca) / ry
    th = np.arctan2(v, u)
    wav = 1 + .08 * np.sin(5 * th + rnd.random() * 6) + .05 * np.sin(9 * th)
    tip = 1 - .25 * np.clip(u, 0, 1) ** 3 * (np.abs(v) > .0)
    m = u ** 2 + (v / tip) ** 2 < wav ** 2
    ramp = LEAF if not shade_dark else [LEAF[1], LEAF[2], LEAF[3], hx('2E3828')]
    if scorched: ramp = SCORCH
    d_arr[m] = ramp[1]
    lit = m & (v < -.25) & (u < .5); d_arr[lit] = ramp[0]
    dk = m & (v > .35); d_arr[dk] = ramp[2]
    rib = m & (np.abs(v) < .09) & (u > -.85); d_arr[rib] = VEIN
    for k in (-.5, 0, .45):                                       # side veins
        side = m & (np.abs(v - (u - k) * .9) < .07) & (u > k) & (u < k + .5) & (v > 0)
        d_arr[side] = ramp[2]
        side2 = m & (np.abs(v + (u - k) * .9) < .07) & (u > k) & (u < k + .5) & (v < 0)
        d_arr[side2] = ramp[1] if not shade_dark else ramp[2]
    e = m & ~(shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1))
    d_arr[e] = ramp[3]
    if not scorched:                                               # singed, curling edge on the far side of most leaves
        singe = m & (u > .45) & (rnd.random() < .7); d_arr[singe & ~e] = SCORCH[1]; d_arr[singe & e] = SCORCH[3]
    return m


def eggplant_bush(h=100, seed=0, fruits=3, flowers=2):
    """Giant eggplant plant: purple-green stems, big fuzzy grey-green leaves, glossy fruits hanging below them."""
    rnd = random.Random(seed); w = int(h * .9)
    A = np.zeros((h + 6, w, 4), np.uint8)
    base = (w // 2, h + 2)
    # stems (purplish, eggplant stems are)
    st = Image.fromarray(A); sd = ImageDraw.Draw(st)
    tips = []
    for k in range(5):
        ang = -math.pi / 2 + (k - 2) * .42 + rnd.uniform(-.1, .1); ln = h * rnd.uniform(.45, .7)
        tx, ty = base[0] + math.cos(ang) * ln * .9, base[1] + math.sin(ang) * ln
        sd.line((base[0], base[1] - 4, tx, ty), fill=hx('5E4462'), width=3); sd.line((base[0] - 1, base[1] - 4, tx - 1, ty), fill=hx('7E6282'))
        tips.append((tx, ty))
    A = np.array(st)
    # leaves: back (dark) then front (light), big and overlapping
    leaves = []
    for k in range(9):
        tx, ty = tips[k % 5]
        cx = tx + rnd.uniform(-14, 14); cy = ty + rnd.uniform(-6, 18)
        rx = h * rnd.uniform(.2, .27); ry = rx * rnd.uniform(.5, .62)
        ang = math.atan2(cy - base[1] + 30, cx - base[0]) + rnd.uniform(-.3, .3)
        leaves.append((cy, cx, rx, ry, ang, k))
    leaves.sort()
    for i, (cy, cx, rx, ry, ang, k) in enumerate(leaves):
        leaf(A, cx, cy, rx, ry, ang, seed * 13 + k, shade_dark=i < 3, scorched=(rnd.random() < .22))
    im = Image.fromarray(A)
    # fruits hang below the canopy
    canopy = np.array(im)[:, :, 3] > 0
    ys = np.nonzero(canopy.any(1))[0]; low = int(np.percentile(ys, 80))
    for k in range(fruits):
        fw = rnd.randint(int(h * .13), int(h * .17)); fh = int(fw * rnd.uniform(1.9, 2.3))
        fx = int(w * (.22 + .56 * (k + .5) / fruits) + rnd.randint(-4, 4)); fy = low - fh // 3 + rnd.randint(-6, 4)
        fr = eggplant_fruit(fw, fh, seed + k, tilt=rnd.choice((-2, 0, 2)))
        im.alpha_composite(fr, (max(0, min(w - fr.width, fx - fr.width // 2)), max(0, min(h + 6 - fr.height, fy))))
    d = ImageDraw.Draw(im)
    for k in range(flowers):                                       # small lavender flowers with yellow hearts
        fx, fy = rnd.randint(int(w * .2), int(w * .8)), rnd.randint(int(h * .15), int(h * .45))
        if not canopy[fy, fx]: continue
        for dx, dy in ((0, -2), (2, 0), (0, 2), (-2, 0), (1, -1), (-1, 1)): d.point((fx + dx, fy + dy), BLOOM[1])
        d.point((fx, fy - 2), BLOOM[0]); d.point((fx, fy), BLOOM[2]); d.point((fx + 1, fy), BLOOM[2])
    # soil mound at the base
    d.ellipse((w * .32, h - 2, w * .68, h + 5), fill=SOIL[2]); d.ellipse((w * .36, h - 2, w * .64, h + 2), fill=SOIL[1])
    return outline(im)


def charred_eggplant(w=74):
    """Giant eggplant roasted on the fire and split open: blistered black skin, smoky golden flesh, grill marks, a few live embers."""
    h = int(w * .38); im = new(w + 10, h + 8); d = ImageDraw.Draw(im); ox, oy = 4, 3
    d.ellipse((ox, oy + 2, ox + w, oy + h + 2), fill=BURNT[3])
    d.ellipse((ox, oy, ox + w, oy + h), fill=BURNT[1])
    d.ellipse((ox + 2, oy, ox + w * .7, oy + h * .45), fill=BURNT[0])
    # the split: flesh visible
    fx0, fx1 = ox + w * .1, ox + w * .86
    d.ellipse((fx0, oy + h * .2, fx1, oy + h * .82), fill=FLESH[2])
    d.ellipse((fx0 + 2, oy + h * .2, fx1 - 2, oy + h * .7), fill=FLESH[1])
    d.ellipse((fx0 + 6, oy + h * .24, fx1 - 18, oy + h * .5), fill=FLESH[0])
    for x in range(int(fx0 + 6), int(fx1 - 4), 7):                       # grill marks
        d.line((x, oy + h * .3, x + 5, oy + h * .66), fill=FLESH[3])
    for k in range(9):                                                   # seeds
        x = fx0 + 8 + k * (fx1 - fx0 - 16) / 8; d.point((int(x), int(oy + h * .5 + (k % 2) * 2)), FLESH[3])
    # blisters + char flakes on the skin edge
    for x in range(ox + 4, ox + w - 4, 6):
        d.point((x, oy + h - 2), BURNT[2]); d.point((x + 2, oy + 2), ASH[1])
    # stem + cap
    d.polygon([(ox + w - 2, oy + h * .3), (ox + w + 6, oy + h * .1), (ox + w + 5, oy + h * .55)], fill=CALYX[3])
    d.line((ox + w + 2, oy + h * .3, ox + w + 8, oy + h * .2), fill=CALYX[2])
    for x, y in ((ox + 6, oy + h * .7), (ox + w * .5, oy + h * .9), (ox + w * .8, oy + h * .85)):
        d.point((int(x), int(y)), EMBER[2]); d.point((int(x) + 1, int(y)), EMBER[1])
    return outline(im)


def brazier(seed=0):
    """A little mangal: metal tray on legs, glowing coals, two eggplants roasting on the grate."""
    im = new(44, 34); d = ImageDraw.Draw(im)
    for x in (6, 36): d.line((x, 20, x - 2, 32), fill=GRILL[3]); d.line((x + 1, 20, x + 1, 32), fill=GRILL[2])   # legs
    d.polygon([(3, 9), (40, 9), (38, 22), (5, 22)], fill=GRILL[2]); d.line((3, 9, 40, 9), fill=GRILL[0])
    d.rectangle((5, 10, 38, 15), fill=CHAR[2])
    rnd = random.Random(seed)
    for _ in range(40):
        x, y = rnd.randint(6, 37), rnd.randint(10, 15); d.point((x, y), rnd.choice((EMBER[1], EMBER[2], EMBER[2], EMBER[3], CHAR[1])))
    for x in range(6, 38, 3): d.line((x, 9, x, 15), fill=GRILL[1])            # grate bars
    d.line((5, 16, 38, 16), fill=GRILL[3]); d.rectangle((5, 17, 38, 21), fill=GRILL[2]); d.line((6, 17, 37, 17), fill=GRILL[1])
    for x in range(9, 36, 6): d.point((x, 19), GRILL[3])                       # vent holes
    # roasting eggplants
    for ex, c in ((12, BURNT), (25, EGG)):
        d.ellipse((ex - 1, 6, ex + 11, 12), fill=c[2]); d.ellipse((ex, 6, ex + 10, 10), fill=c[1]); d.point((ex + 2, 7), c[0])
        d.polygon([(ex + 10, 7), (ex + 14, 6), (ex + 13, 10)], fill=CALYX[2])
    return outline(im)


def garlic(s=18, seed=0):
    rnd = random.Random(seed); im = new(s + 4, s + 6); d = ImageDraw.Draw(im); ox, oy = 2, 4
    d.ellipse((ox, oy + s * .2, ox + s, oy + s), fill=GARLIC[2])
    d.ellipse((ox, oy + s * .15, ox + s - 2, oy + s - 2), fill=GARLIC[1])
    d.ellipse((ox + 2, oy + s * .2, ox + s * .5, oy + s * .55), fill=GARLIC[0])
    for k in (.3, .5, .7): d.arc((ox + s * (k - .25), oy + s * .2, ox + s * (k + .25), oy + s), 200, 300, fill=GARLIC[2])
    d.polygon([(ox + s * .4, oy + s * .25), (ox + s * .5, oy - 3), (ox + s * .6, oy + s * .25)], fill=GARLIC[1]); d.point((int(ox + s * .5), oy - 3), GARLIC[3])
    for k in range(3): d.line((ox + s * .35 + k * 2, oy + s, ox + s * .3 + k * 3, oy + s + 2), fill=GARLIC[3])
    d.point((int(ox + s * .75), int(oy + s * .6)), hx('B7A0C6')); d.point((int(ox + s * .7), int(oy + s * .75)), hx('B7A0C6'))
    return outline(im)


def pita_lizzy():
    """Lizzy asleep on a warm pita (with a pocket) at the side of the path."""
    im = new(40, 20); d = ImageDraw.Draw(im)
    d.ellipse((1, 6, 38, 19), fill=hx('C68A4E')); d.ellipse((2, 5, 37, 17), fill=hx('EBC48A'))
    d.ellipse((5, 6, 34, 15), fill=hx('F4D6A4'))
    for x, y in ((8, 9), (14, 14), (28, 8), (31, 13), (20, 15)): d.point((x, y), hx('B87A40')); d.point((x + 1, y), hx('C68A4E'))
    d.arc((4, 4, 35, 12), 200, 340, fill=hx('C68A4E'))                         # pocket opening
    liz = Image.open('kitchen/lizzy_sleep_map.png'); im.alpha_composite(liz, (10, 1))
    return outline(im)


def eggplant_sign():
    im = new(32, 36); d = ImageDraw.Draw(im)
    d.rectangle((14, 14, 17, 35), fill=WOOD[2]); d.line((14, 14, 14, 35), fill=WOOD[1])
    d.rectangle((1, 2, 30, 17), fill=WOOD[1]); d.rectangle((1, 2, 30, 4), fill=WOOD[0]); d.line((1, 17, 30, 17), fill=WOOD[3])
    for x in range(4, 28, 7): d.point((x, 14), WOOD[3]); d.point((x + 2, 6), CHAR[1])       # scorched edge
    d.ellipse((9, 7, 19, 15), fill=EGG[1]); d.ellipse((10, 8, 14, 11), fill=EGG[0]); d.polygon([(17, 7), (21, 5), (20, 9)], fill=CALYX[1])
    d.polygon([(23, 9), (27, 10), (23, 12)], fill=WOOD[3])
    return outline(im)


def dead_plant(h=56, seed=0):
    """A burnt-out eggplant plant: blackened twisting stems, two shrivelled leaves, a charred fruit, embers at the foot."""
    rnd = random.Random(seed); w = int(h * .8); im = new(w, h + 4); d = ImageDraw.Draw(im); bx, by = w // 2, h
    for k in range(4):
        x, y = bx, by - 2; ang = -math.pi / 2 + (k - 1.5) * .45
        for j in range(int(h * rnd.uniform(.5, .85))):
            ang += rnd.uniform(-.25, .25); nx, ny = x + math.cos(ang), y + math.sin(ang)
            d.line((x, y, nx, ny), fill=BURNT[2] if j % 5 else BURNT[1]); d.point((int(nx) + 1, int(ny)), BURNT[3]); x, y = nx, ny
        if k in (0, 3): d.ellipse((x - 5, y - 2, x + 5, y + 3), fill=SCORCH[2]); d.line((x - 4, y, x + 4, y), fill=SCORCH[3])
    d.ellipse((bx + 2, h * .45, bx + 10, h * .45 + 16), fill=BURNT[1]); d.point((bx + 4, int(h * .45) + 4), BURNT[0])
    d.polygon([(bx + 3, h * .45), (bx + 6, h * .45 - 3), (bx + 9, h * .45)], fill=SCORCH[2])
    d.ellipse((bx - 10, h - 3, bx + 10, h + 3), fill=CHAR[1])
    for x in (bx - 6, bx - 1, bx + 5): d.point((x, h), EMBER[2]); d.point((x + 1, h), EMBER[1])
    return outline(im)


def coal_pile(n=14, seed=0):
    """A small heap of glowing coals on the ground."""
    rnd = random.Random(seed); im = new(26, 14); d = ImageDraw.Draw(im)
    d.ellipse((1, 6, 25, 13), fill=CHAR[2])
    for _ in range(n):
        x, y = rnd.randint(4, 21), rnd.randint(4, 10); c = rnd.choice((CHAR[1], CHAR[1], BURNT[1]))
        d.ellipse((x - 2, y - 2, x + 2, y + 1), fill=c); d.point((x, y), rnd.choice((EMBER[1], EMBER[2], EMBER[2]))); d.point((x + 1, y), EMBER[2]); d.point((x, y + 1), EMBER[3]); d.point((x - 1, y - 1), CHAR[0])
    return outline(im)


def smoke_puff(w=130, h=56, seed=0):
    rnd = random.Random(seed); m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    for _ in range(10):
        cx, cy = rnd.uniform(.15, .85) * w, rnd.uniform(.35, .65) * h; rx, ry = rnd.uniform(.1, .22) * w, rnd.uniform(.2, .36) * h
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
    a = np.array(m) > 0
    core = a.copy()
    for k in range(1, 5): core &= np.roll(a, k, 0) & np.roll(a, -k, 0) & np.roll(a, k, 1) & np.roll(a, -k, 1)
    yy, xx = np.mgrid[0:h, 0:w]; dith = ((xx + yy) % 2 == 0)
    out = np.zeros((h, w, 4), np.uint8); out[(a & ~core & dith) | core] = SMOKE + (255,)
    dark = core.copy()
    for k in range(1, 4): dark &= np.roll(core, k, 0) & np.roll(core, -k, 0) & np.roll(core, k, 1) & np.roll(core, -k, 1)
    out[dark] = (150, 132, 148, 255)
    return Image.fromarray(out)


# =============================================================== SCREEN 1 LAYOUT
MAIN = [(46, 290), (62, 238), (112, 210), (186, 198), (248, 184), (300, 180), (352, 198), (420, 204), (500, 204)]
NORTH = [(300, 182), (306, 136), (296, 80), (300, 30), (300, -20)]
SIDE = [(118, 208), (110, 160), (96, 118), (84, 104)]
RIVER = ([(386, -20), (378, 50), (394, 120), (380, 200), (396, 290)], 15)
BRIDGES = [(358, 192, 408, 216, 'h')]
BURNS = [(150, 122, 22, 12), (328, 104, 18, 10), (446, 240, 16, 8), (262, 236, 24, 11), (40, 152, 14, 8)]
PAWS = ((414, 200), (424, 198), (434, 201), (444, 198), (454, 201), (464, 198))

OBJS = []
def add(oid, img, fx, fy, block=None):
    OBJS.append(dict(id=oid, img=img, x=int(fx - img.width / 2), y=int(fy - img.height), foot=fy, block=block))


def build_s1():
    g, walk, m = field_ground([(MAIN, 18), (NORTH, 14), (SIDE, 10)], RIVER, BRIDGES, BURNS, PAWS, seed=31, glow_from=(-40, 40))
    for i, (x, fy, h, fr) in enumerate(((36, 92, 108, 3), (190, 104, 96, 2), (236, 50, 84, 2), (446, 94, 118, 3),
                                        (470, 272, 54, 2), (300, 268, 92, 2), (16, 214, 86, 2), (112, 274, 58, 1))):
        img = eggplant_bush(h, seed=60 + i, fruits=fr)
        add(f'bush{i}', img, x, fy, block=(x - img.width * .2, fy - 9, x + img.width * .2, fy + 2))
    add('charred', charred_eggplant(74), 168, 248, block=(134, 232, 204, 248))
    add('brazier0', brazier(1), 440, 160, block=(424, 150, 456, 160))
    add('brazier1', brazier(2), 64, 172, block=(48, 162, 80, 172))
    add('garlic0', garlic(20, 1), 214, 226, block=(206, 220, 222, 226)); add('garlic1', garlic(14, 2), 228, 230)
    add('garlic2', garlic(16, 3), 336, 150, block=(330, 144, 344, 150))
    add('sign', eggplant_sign(), 28, 248, block=(20, 240, 38, 248))
    add('lizzypita', pita_lizzy(), 240, 166, block=(222, 156, 258, 166))
    # the coin bag hides in a low eggplant clump at the end of the side path
    add('bushhide', eggplant_bush(46, seed=91, fruits=1, flowers=1), 82, 114, block=(70, 106, 94, 114))
    for i, (x, fy, h) in enumerate(((150, 128, 50), (330, 108, 44), (264, 242, 40))):
        add(f'dead{i}', dead_plant(h, i), x, fy, block=(x - 6, fy - 4, x + 6, fy + 2))
    for i, (x, fy) in enumerate(((120, 236), (340, 236), (440, 236), (210, 150))):
        add(f'coals{i}', coal_pile(14, i), x, fy)
    return g, walk, m


if __name__ == '__main__':
    g, walk, M = build_s1()
    rq = random.Random(5); ey, ex = np.nonzero(M['burnt'] & shift(M['burnt'], 3, 0) & shift(M['burnt'], -3, 0) & shift(M['burnt'], 0, 4) & shift(M['burnt'], 0, -4))
    embers = [[int(ex[i]), int(ey[i])] for i in rq.sample(range(len(ex)), 60)]
    for k, im in (('bag_move', bag('7A4FB8', '4E2E8A', 'star')), ('bag_coin', bag('E8B730', 'A07C26', 'coin')), ('smoke', smoke_puff(130, 56, 4))):
        im.save(f'{OUT}/{k}.png')
    g.save(f'{OUT}/ground.png')
    Image.fromarray((walk * 255).astype(np.uint8)).save(f'{OUT}/walk.png')
    objs = []
    for o in OBJS:
        o['img'].save(f"{OUT}/obj_{o['id']}.png")
        objs.append(dict(id=o['id'], x=o['x'], y=o['y'], foot=o['foot'], w=o['img'].width, h=o['img'].height,
                         block=[round(v) for v in o['block']] if o['block'] else None))
    layout = dict(size=[W, H], objects=objs,
                  bags={'move': dict(x=170, foot=228, at=[170, 258], order=250), 'coin': dict(x=102, foot=106, at=[106, 124])},
                  veggies=[dict(kind='zucchini', x=196, foot=196, range=[172, 186, 232, 206]), dict(kind='pepper', x=300, foot=128, range=[290, 110, 312, 140])],
                  lizzy=dict(x=240, foot=166, at=[240, 182]), sign=dict(x=28, foot=248),
                  braziers=[[440, 146], [64, 158]],
                  exits={'east': [470, 192, 480, 216], 'north': [290, 0, 310, 10], 'south': [0, 262, 90, 270]},
                  start=dict(x=46, y=258), paw_prints=[408, 190, 470, 206], embers=embers, burns=M['burns'])
    json.dump(layout, open(f'{OUT}/layout.json', 'w'), indent=1)
    # preview
    prev = g.copy()
    mai = Image.open('kitchen/mai_walk.png').crop((0, 0, 24, 36))
    items = [(o['foot'], o['img'], o['x'], o['y']) for o in OBJS]
    items += [(214, mai, 150 - 12, 214 - 36), (250, Image.open(f'{OUT}/bag_move.png'), 170 - 7, 228 - 17),
              (113, Image.open(f'{OUT}/bag_coin.png'), 102 - 7, 106 - 17)]
    for foot, img, x, y in sorted(items, key=lambda t: t[0]):
        sh = new(); ImageDraw.Draw(sh).ellipse((x + img.width * .2, foot - 3, x + img.width * .8, foot + 1), fill=(42, 22, 34, 60))
        prev = Image.alpha_composite(prev, sh); prev.alpha_composite(img, (int(x), int(y)))
    sm = Image.open(f'{OUT}/smoke.png'); sa = np.array(sm); sa[:, :, 3] = (sa[:, :, 3] * .22).astype(np.uint8)
    sm = Image.fromarray(sa); prev.alpha_composite(sm, (120, 60)); prev.alpha_composite(sm, (330, 200))
    prev.save(f'{OUT}/preview.png'); prev.resize((W * 3, H * 3), Image.NEAREST).save('w3_preview_x3.png')
    wm = Image.fromarray((walk * 255).astype(np.uint8)).convert('RGBA'); wm.putalpha(80)
    chk = g.copy(); chk.alpha_composite(wm); chk.resize((W * 2, H * 2), Image.NEAREST).save('w3_walk_check.png')
    print('ok', len(OBJS))
