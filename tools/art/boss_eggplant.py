"""Boss of world 3: the Eggplant (החציל), a vain stage actor. Two looks, 128x136 (never taller: art-bible 5.1).
Phase 1: a plump, glossy eggplant in a crimson velvet opera cape with a tall collar, tiny gold crown on its green cap,
         haughty half-lidded eyes, curled moustache, stage rouge; one arm flung up in a grand gesture, the other holding
         a comedy mask on a stick. Orange rim light from the coals under the stage.
Phase 2 "drama": a spotlight falls on him; back of the hand to the forehead, eyes squeezed shut, mouth wide open,
         two fountains of theatrical tears; only the cheeks flush; the mask lies cracked at his feet, crown askew,
         cape flaring.
Outputs: world3/boss_eggplant_1.png, world3/boss_eggplant_2.png (+ eggplant_zoom.png). Standalone (PIL + numpy).
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw

OL = (0x3A, 0x26, 0x18, 255)


def hx(s, a=255):
    s = s.lstrip('#'); return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def R(*c): return [hx(x) for x in c]


EGG    = R('C9A0E6', '7E4BA6', '55307A', '331A4E')   # art-world3 palette
SHINE  = hx('F2E4FA')
CALYX  = R('B6CC72', '7C9A44', '546E2E', '34461C')
CAPE   = R('E8606E', 'B42A40', '7A1A2E', '4A0E1C')   # crimson velvet
LINING = R('FFE9A8', 'F2C86A', 'C8963A', '8A6420')   # gold lining / trim
GOLD   = R('FFE58A', 'E8B730', 'A07C26', '6E5214')
EMBER  = R('FFE69A', 'FFAE48', 'EE6A2A', 'A8321E')
MASK   = R('FFFFF4', 'F2ECD8', 'CFC6AA', '9A9076')
BROW = hx('1E0E1E'); PUP = hx('1A0E14'); EYE_W = hx('FFF8F0'); ROUGE = hx('E88AAE'); FLUSH = hx('F06A9A')
TEAR = R('E6F8FF', '9AD8F6', '5AAEE0')
W_, H_ = 128, 136


def new(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def outline(img, col=OL):
    a = np.array(img); m = a[:, :, 3] > 200
    d = np.zeros_like(m); d[1:] |= m[:-1]; d[:-1] |= m[1:]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
    a[d & ~m] = col
    return Image.fromarray(a)


def body_geom(phase):
    top, bot = 30, 123
    rows = {}
    for y in range(top, bot + 1):
        t = (y - top) / (bot - top)
        cx = 64 + 3 * math.sin(t * math.pi) + (-2 if phase == 2 else 0) * (1 - t)      # a little lean back in phase 2
        hw = 10 + 15 * math.sin(min(1, t * 1.1) * math.pi * .55) ** 1.3       # long and slim
        if t > .84: hw *= math.sqrt(max(0, 1 - ((t - .84) / .17) ** 2))
        if t < .08: hw *= .75 + t * 3
        if hw > .8: rows[y] = (cx, hw)
    return rows


def arm(e, pts, ramp=CALYX):
    for a, b in zip(pts, pts[1:]): e.line((*a, *b), fill=OL, width=7)
    for a, b in zip(pts, pts[1:]): e.line((*a, *b), fill=ramp[2], width=5)
    for a, b in zip(pts, pts[1:]): e.line((a[0] - 1, a[1] - 1, b[0] - 1, b[1] - 1), fill=ramp[1], width=2)


def hand(e, x, y, r=4, ramp=CALYX):
    e.ellipse((x - r - 1, y - r - 1, x + r + 1, y + r + 1), fill=OL); e.ellipse((x - r, y - r, x + r, y + r), fill=ramp[1])
    e.point((x - 1, y - 2), ramp[0]); e.point((x - 2, y - 1), ramp[0])


def comedy_mask(e, x, y, s=1.0, cracked=False, angle=0):
    w, h = 18 * s, 22 * s
    m = new(int(w) + 6, int(h) + 6); d = ImageDraw.Draw(m); ox, oy = 3, 3
    d.ellipse((ox, oy, ox + w, oy + h), fill=MASK[1]); d.ellipse((ox + 2, oy + 1, ox + w * .55, oy + h * .45), fill=MASK[0])
    d.arc((ox, oy, ox + w, oy + h), 20, 160, fill=MASK[2], width=2)
    for sx in (-1, 1):                                                   # eye holes, smiling arcs
        ex = ox + w / 2 + sx * w * .22; ey = oy + h * .38
        d.chord((ex - 3, ey - 2, ex + 3, ey + 3), 180, 360, fill=hx('2A1A22'))
    d.chord((ox + w * .25, oy + h * .5, ox + w * .75, oy + h * .82), 0, 180, fill=hx('2A1A22'))   # big grin
    d.ellipse((ox + 1, oy - 1, ox + w - 1, oy + 3), outline=GOLD[1])
    if cracked:
        d.line((ox + w * .6, oy, ox + w * .45, oy + h * .4), fill=MASK[3]); d.line((ox + w * .45, oy + h * .4, ox + w * .62, oy + h * .7), fill=MASK[3])
    m = outline(m)
    if angle: m = m.rotate(angle, resample=Image.NEAREST, expand=True)
    return m


def crown(e, x, y, tilt=0):
    pts = [(x - 6, y + 3), (x - 6, y - 3), (x - 3, y), (x, y - 5), (x + 3, y), (x + 6, y - 3), (x + 6, y + 3)]
    pts = [(px + tilt * (py - y) * .4, py) for px, py in pts]
    e.polygon(pts, fill=GOLD[1], outline=OL); e.line((pts[0][0] + 1, y + 1, pts[-1][0] - 1, y + 1), fill=GOLD[2])
    e.point((round(x + tilt * -2), y - 4), hx('E2231A')); e.point((round(x - 4), y - 1), GOLD[0])


def boss(phase=1):
    im = new(W_, H_)
    # --- spotlight (phase 2): a soft cone falling from above, behind everything
    if phase == 2:
        sp = new(W_, H_); sd = ImageDraw.Draw(sp)
        for k, a in enumerate((28, 36, 46)):
            f = 1 - k * .22
            sd.polygon([(64 - 10 * f, 0), (64 + 10 * f, 0), (64 + 62 * f, H_), (64 - 62 * f, H_)], fill=(255, 244, 196, a))
        sd.ellipse((10, H_ - 12, 118, H_), fill=(255, 238, 180, 70))
        im.alpha_composite(sp)
    # --- cape behind the body: high standing collar + long cape flaring to the floor
    cp = new(W_, H_); c = ImageDraw.Draw(cp)
    flare = 6 if phase == 2 else 0
    cape = [(48, 36), (34 - flare, 80), (24 - flare, 124), (32, 130), (48, 126), (64, 130), (80, 126), (96, 130), (104 + flare, 124), (94 + flare, 80), (80, 36)]
    c.polygon(cape, fill=CAPE[1])
    c.polygon([(48, 36), (38 - flare, 82), (32 - flare, 122), (40, 124), (51, 64)], fill=CAPE[0])          # lit fold on the left
    c.polygon([(80, 36), (90 + flare, 82), (96 + flare, 122), (88, 124), (77, 64)], fill=CAPE[2])          # shaded fold on the right
    for x0 in (42, 56, 72, 86): c.line((x0 + 2, 56, x0 - 2 + (x0 > 64) * 4, 126), fill=CAPE[2])            # velvet folds
    c.line((24 - flare, 124, 104 + flare, 124), fill=LINING[1], width=2)                                     # gold hem
    # tall collar (shows the gold lining inside)
    c.polygon([(46, 38), (34, 4), (41, 7), (54, 32)], fill=LINING[1]); c.polygon([(82, 38), (94, 4), (87, 7), (74, 32)], fill=LINING[2])
    c.polygon([(46, 38), (32, 3), (36, 3), (51, 34)], fill=CAPE[1]); c.polygon([(82, 38), (96, 3), (92, 3), (77, 34)], fill=CAPE[2])
    c.line((34, 4, 41, 7), fill=LINING[0]); c.line((94, 4, 87, 7), fill=LINING[0])
    im.alpha_composite(outline(cp))
    cc = ImageDraw.Draw(im)
    for x0, x1 in ((47, 55), (81, 73)):
        cc.line((x0, 38, x1, 46), fill=OL, width=3); cc.line((x0, 38, x1, 46), fill=GOLD[1], width=1)
    # --- body: per-pixel lighting from the top-left + warm coal rim light from below-right
    rows = body_geom(phase); ys = sorted(rows); top, bot = ys[0], ys[-1]
    bd = new(W_, H_); px = bd.load(); mask = np.zeros((H_, W_), bool)
    for y in ys:
        cx, hw = rows[y]; t = (y - top) / (bot - top)
        for x in range(int(cx - hw), int(cx + hw) + 1):
            u = (x - cx) / hw
            if abs(u) > 1: continue
            mask[y, x] = True
            v = -u * .9 + (.3 - t) * .6 + (.3 if u < -.5 else 0)
            if u > .8: v -= .5
            dth = ((x + y) % 2) * .12
            col = EGG[0] if v + dth > .85 else EGG[1] if v + dth > -.3 else EGG[2] if v + dth > -.9 else EGG[3]
            if u > .72 and t > .45 and (x + y) % 2 == 0: col = EMBER[3]       # coal glow on the rim
            if u > .84 and t > .55: col = EMBER[2]
            px[x, y] = col
    d = ImageDraw.Draw(bd)
    for y in range(top + 16, top + 66):                                      # long glossy shine
        cx, hw = rows[y]; x = round(cx - hw * .6 + (y - top) * .05)
        if (y // 4) % 5 != 4: px[x, y] = SHINE; px[x + 1, y] = EGG[0]
    for y in range(top + 6, top + 12):
        cx, hw = rows[y]; px[round(cx - hw * .3), y] = SHINE
    fy = top + 30; fcx = round(rows[fy][0])
    # stage rouge / phase-2 flush (only the cheeks)
    for sx in (-1, 1):
        r = 3 if phase == 1 else 5
        d.ellipse((fcx + sx * 11 - r, fy + 8 - r // 2, fcx + sx * 11 + r, fy + 8 + r // 2), fill=ROUGE if phase == 1 else FLUSH)
    # --- face
    if phase == 1:
        for sx in (-1, 1):
            ex = fcx + sx * 8
            d.ellipse((ex - 5, fy - 4, ex + 5, fy + 5), fill=EYE_W)
            d.rectangle((ex - 2 - sx, fy - 1, ex + 2 - sx, fy + 4), fill=PUP); d.point((ex - 1 - sx, fy), EYE_W)
            d.chord((ex - 6, fy - 6, ex + 6, fy + 4), 180, 360, fill=EGG[2]); d.line((ex - 6, fy - 1, ex + 6, fy - 1), fill=EGG[3])   # heavy lid: haughty
            for k in range(2): d.line((ex + sx * (3 + k * 2), fy - 1, ex + sx * (5 + k * 2), fy - 4), fill=BROW)                   # lashes
            ix, ox = ex - sx * 5, ex + sx * 7
            d.polygon([(ox, fy - 14), (ix, fy - 9), (ix, fy - 6), (ox, fy - 11)], fill=BROW)
        my = fy + 13
        # waxed, curled actor's moustache
        d.polygon([(fcx - 1, my - 2), (fcx - 6, my - 1), (fcx - 10, my - 3), (fcx - 12, my - 6), (fcx - 10, my - 7), (fcx - 9, my - 4), (fcx - 6, my - 3), (fcx - 1, my - 4)], fill=BROW)
        d.polygon([(fcx + 1, my - 2), (fcx + 6, my - 1), (fcx + 10, my - 3), (fcx + 12, my - 6), (fcx + 10, my - 7), (fcx + 9, my - 4), (fcx + 6, my - 3), (fcx + 1, my - 4)], fill=BROW)
        d.point((fcx - 4, my - 3), hx('5A3A5A')); d.point((fcx + 4, my - 3), hx('5A3A5A'))
        d.line((fcx - 3, my + 1, fcx + 3, my + 1), fill=BROW)
        d.line((fcx - 5, my + 4, fcx + 1, my + 5), fill=EGG[3], width=2); d.line((fcx + 1, my + 5, fcx + 6, my + 2), fill=EGG[3], width=2)  # smirk
    else:
        for sx in (-1, 1):
            ex = fcx + sx * 8
            d.arc((ex - 5, fy - 3, ex + 5, fy + 6), 200, 340, fill=BROW, width=2)              # squeezed shut
            for k in range(2): d.line((ex + sx * (3 + k * 2), fy + 1, ex + sx * (6 + k * 2), fy - 2), fill=BROW)
            ix, ox = ex - sx * 5, ex + sx * 7
            d.polygon([(ix, fy - 15), (ox, fy - 9), (ox, fy - 6), (ix, fy - 12)], fill=BROW)    # brows up in anguish
        my = fy + 13
        d.ellipse((fcx - 7, my - 1, fcx + 7, my + 14), fill=hx('3A0E22')); d.ellipse((fcx - 4, my + 7, fcx + 4, my + 13), fill=hx('E26A8A'))
        d.line((fcx - 5, my, fcx + 5, my), fill=hx('FBF5E4'))
        d.line((fcx - 11, my - 4, fcx - 6, my - 2), fill=BROW, width=2); d.line((fcx + 6, my - 2, fcx + 11, my - 4), fill=BROW, width=2)  # droopy moustache
    bd = outline(bd); im.alpha_composite(bd)
    e = ImageDraw.Draw(im)
    # --- green cap (calyx) draped over the top + curly stem + tiny crown
    tcx = round(rows[top + 2][0])
    cap = [(tcx - 16, top + 9), (tcx - 10, top - 2), (tcx, top - 6), (tcx + 10, top - 2), (tcx + 16, top + 9),
           (tcx + 9, top + 6), (tcx + 7, top + 15), (tcx + 2, top + 7), (tcx - 4, top + 16), (tcx - 7, top + 6), (tcx - 12, top + 13)]
    e.polygon(cap, fill=CALYX[1], outline=OL)
    e.line((tcx - 13, top + 6, tcx - 3, top - 3), fill=CALYX[0]); e.line((tcx + 3, top + 1, tcx + 12, top + 6), fill=CALYX[2])
    stem = [(tcx, top - 5), (tcx + 2, top - 12), (tcx + 7, top - 16), (tcx + 12, top - 15), (tcx + 13, top - 11), (tcx + 9, top - 10)]
    e.line(stem, fill=OL, width=5); e.line(stem, fill=CALYX[2], width=3); e.line(stem[:3], fill=CALYX[1], width=1)
    crown(e, tcx - 9, top - 8, tilt=0 if phase == 1 else 3) if phase == 1 else crown(e, tcx - 12, top - 3, tilt=4)
    # --- arms + props
    ay = top + 46; L = rows[ay]; lx, rx = round(L[0] - L[1]), round(L[0] + L[1])
    if phase == 1:
        # right arm (viewer's right) flung high in a grand gesture, open hand
        arm(e, [(rx - 2, ay), (rx + 12, ay - 16), (rx + 16, ay - 36)]); hand(e, rx + 16, ay - 40, 5)
        for k in range(3): e.line((rx + 13 + k * 3, ay - 45, rx + 12 + k * 4, ay - 49), fill=OL, width=3); e.line((rx + 13 + k * 3, ay - 45, rx + 12 + k * 4, ay - 48), fill=CALYX[1])
        # left arm out to the side holding a comedy mask on a gold stick
        arm(e, [(lx + 2, ay), (lx - 12, ay + 6), (lx - 18, ay - 4)])
        e.line((lx - 18, ay - 2, lx - 22, ay - 24), fill=OL, width=4); e.line((lx - 18, ay - 2, lx - 22, ay - 24), fill=GOLD[1], width=2)
        im.alpha_composite(comedy_mask(e, 0, 0, 1.0, angle=8), (lx - 36, ay - 50)); e = ImageDraw.Draw(im)
        hand(e, lx - 18, ay - 3, 4)
    else:
        # back of the hand pressed to the forehead (left), the other arm flung out wide
        arm(e, [(lx + 2, ay), (lx - 12, ay - 14), (fcx - 16, fy - 18)]); hand(e, fcx - 14, fy - 18, 5)
        arm(e, [(rx - 2, ay), (rx + 16, ay - 6), (rx + 26, ay - 2)]); hand(e, rx + 28, ay - 2, 4)
        for k in range(3): e.line((rx + 31, ay - 4 + k * 2, rx + 35, ay - 5 + k * 3), fill=OL, width=2)
        # fountains of theatrical tears
        for sx in (-1, 1):
            x0, y0 = fcx + sx * 11, fy + 3
            pts = [(x0 + sx * k * 1.6, y0 - 4 + (k * k) * .12 - k * .6) for k in range(26)]
            for a, b in zip(pts, pts[1:]): e.line((*a, *b), fill=TEAR[2], width=4)
            for a, b in zip(pts, pts[1:]): e.line((*a, *b), fill=TEAR[1], width=2)
            for a in pts[::5]: e.point((round(a[0]), round(a[1]) - 1), TEAR[0])
            for k, (dx, dy) in enumerate(((10, 30), (16, 20), (22, 36), (6, 42))):
                tx, ty = x0 + sx * (24 + dx), y0 + dy - 10
                e.ellipse((tx - 2, ty - 2, tx + 2, ty + 3), fill=TEAR[1], outline=OL); e.point((tx - 1, ty - 1), TEAR[0])
        # puddle of tears at his feet + the cracked mask on the floor
        e.ellipse((24, H_ - 7, 106, H_ - 2), fill=(154, 216, 246, 150))
        im.alpha_composite(comedy_mask(e, 0, 0, .85, cracked=True, angle=-70), (90, H_ - 26)); e = ImageDraw.Draw(im)
    # --- little legs + pointed velvet slippers
    for sx in (-1, 1):
        lx2 = round(rows[bot - 4][0] + sx * 12)
        e.rectangle((lx2 - 3, bot - 2, lx2 + 3, bot + 7), fill=CALYX[2], outline=OL)
        e.polygon([(lx2 - 5, bot + 6), (lx2 + 5, bot + 6), (lx2 + 5 + sx * 6, bot + 10), (lx2 - 5, bot + 11)], fill=CAPE[1], outline=OL)
        e.point((lx2 + 4 + sx * 6, bot + 9), GOLD[1])
    return im


if __name__ == '__main__':
    os.makedirs('world3', exist_ok=True)
    b1, b2 = boss(1), boss(2)
    b1.save('world3/boss_eggplant_1.png'); b2.save('world3/boss_eggplant_2.png')
    z = Image.new('RGBA', (W_ * 2 + 12, H_ + 8), hx('6C4658')); z.alpha_composite(b1, (4, 4)); z.alpha_composite(b2, (W_ + 8, 4))
    z.resize((z.width * 3, z.height * 3), Image.NEAREST).save('eggplant_zoom.png')
    print('ok', b1.getbbox(), b2.getbbox())


# =============================================================== BATTLE BACKGROUNDS (480x270)
# Same rule as worlds 1-2: quiet, muted backdrop; the fighters, hits and buttons stay on top.
# Fighter stands: Mai bottom-left (x~100, feet y~198), enemy top-right (x~360, feet y~124).
SKY   = [(92, 58, 112), (176, 86, 108), (236, 140, 92), (250, 190, 120)]     # dusk violet -> sunset orange at the horizon


def _grilled_slice(d, x, y, rx, ry):
    """A giant grilled eggplant slice as a fighter stand: purple skin ring, golden flesh, char lines."""
    d.ellipse((x - rx, y - ry + 4, x + rx, y + ry + 4), fill=hx('3A2232'))
    d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=hx('6A3E86'))
    d.ellipse((x - rx + 4, y - ry + 2, x + rx - 4, y + ry - 2), fill=hx('D8B47E'))
    d.ellipse((x - rx * .7, y - ry + 3, x + rx * .1, y - ry * .1), fill=hx('E6C896'))
    for k in range(-4, 5):
        x0 = x + k * rx * .2
        d.line((x0 - 6, y - ry + 4, x0 + 6, y + ry - 4), fill=hx('8A5E3A'))
    for k in range(9):
        a = k / 9 * math.tau; d.point((round(x + rx * .45 * math.cos(a)), round(y + ry * .45 * math.sin(a))), hx('B88A56'))


def _grate(d, x, y, rx, ry):
    """A round grill grate over coals (boss stage stands)."""
    d.ellipse((x - rx, y - ry + 4, x + rx, y + ry + 5), fill=hx('2A1E26'))
    d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=hx('4A2A2E'))
    rnd = random.Random(x)
    for _ in range(int(rx * 6)):
        a = rnd.random() * math.tau; r = math.sqrt(rnd.random())
        px_, py_ = x + rx * r * math.cos(a) * .92, y + ry * r * math.sin(a) * .85
        d.point((round(px_), round(py_)), rnd.choice((hx('EE6A2A'), hx('A8321E'), hx('FFAE48'), hx('5A3030'))))
    for k in range(-9, 10):
        xx = x + k * rx / 10; h = ry * math.sqrt(max(0, 1 - (k / 10) ** 2))
        d.line((xx, y - h + 1, xx, y + h - 1), fill=hx('B4B2BE'))
    d.ellipse((x - rx, y - ry, x + rx, y + ry), outline=hx('D2D0DA'), width=2)
    d.arc((x - rx, y - ry, x + rx, y + ry), 200, 320, fill=hx('D8D6E0'))


def background(kind='field'):
    W, H = 480, 270
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); rnd = random.Random(11)
    if kind == 'field':
        hz = 112
        for y in range(hz):                                                   # dusk sky -> low sun
            t = y / hz; seg = min(2, int(t * 3)); f = t * 3 - seg
            c = tuple(int(SKY[seg][i] * (1 - f) + SKY[seg + 1][i] * f) for i in range(3)); d.line((0, y, W, y), fill=c)
        d.ellipse((60, hz - 26, 110, hz + 24), fill=(255, 214, 140))           # sinking sun, half behind the field
        d.ellipse((66, hz - 20, 104, hz + 18), fill=(255, 232, 170))
        ov = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(ov)
        for k in range(7):                                                    # smoke plumes rising from far fires
            x = 30 + k * 70 + rnd.randint(-12, 12)
            for j in range(9):
                r = 6 + j * 3; o.ellipse((x + j * 6 - r, hz - 8 - j * 10 - r * .6, x + j * 6 + r, hz - 8 - j * 10 + r * .6), fill=(74, 52, 74, 46 - j * 4))
        im.alpha_composite(ov); d = ImageDraw.Draw(im)
        # far field: soft silhouettes of eggplant bushes, burnt stalks, a far stage roof and grill smoke
        for x in range(-10, W + 20, 26):
            h = 10 + (x * 7) % 14; d.ellipse((x - 18, hz - h, x + 18, hz + 8), fill=(122, 92, 112))
        for x in (40, 150, 260, 330, 420):
            d.line((x, hz - 24, x + 3, hz), fill=(70, 50, 66), width=2); d.line((x + 1, hz - 18, x - 6, hz - 26), fill=(70, 50, 66))
        for x in range(-10, W + 20, 34):
            h = 6 + (x * 11) % 10; d.ellipse((x - 22, hz - h + 4, x + 22, hz + 12), fill=(108, 74, 98))
        # near ground: dark plum field with furrows, glowing cracks, quiet
        for y in range(hz, H):
            t = (y - hz) / (H - hz); d.line((0, y, W, y), fill=(int(120 - 40 * t), int(80 - 30 * t), int(100 - 34 * t)))
        for y in range(hz + 6, H, 10):
            for x in range(0, W, 2):
                yy = y + round(2 * math.sin(x / 40 + y)); d.point((x, yy), (86, 56, 74))
        for _ in range(9):                                                    # scorch patches with ember veins
            x, y = rnd.randrange(20, W - 20), rnd.randrange(hz + 20, H - 10)
            if 60 < x < 150 and y > 170 or 300 < x < 420 and y < 145: continue   # keep the stands clear
            d.ellipse((x - 24, y - 6, x + 24, y + 6), fill=(58, 40, 52)); d.ellipse((x - 14, y - 3, x + 14, y + 3), fill=(44, 30, 40))
            for k in range(6): d.point((x - 10 + k * 4, y + (k % 2) - 1), (238, 106, 42))
        _grilled_slice(d, 360, 126, 60, 13); _grilled_slice(d, 100, 202, 72, 14)
    else:   # 'stage': the hot stage - open purple curtain, coals under a grill floor, the two fans, spotlights
        for y in range(H): t = y / H; d.line((0, y, W, y), fill=(int(40 + 20 * t), int(22 + 10 * t), int(40 + 12 * t)))
        # curtains pulled open on both sides + valance
        for side in (0, 1):
            for k in range(70):
                x = k if side == 0 else W - 1 - k
                kk = k % 10; c = (160, 112, 200) if kk in (2, 3) else (110, 58, 150) if kk < 7 else (74, 34, 104)
                bottom = 150 + int(10 * math.sin(k / 9))
                d.line((x, 18, x, bottom), fill=c)
            tx = 60 if side == 0 else W - 60
            d.line((tx - 6, 110, tx + 6, 112), fill=GOLD[1]); d.ellipse((tx - 3, 108, tx + 3, 116), fill=GOLD[1])
        d.rectangle((0, 0, W, 22), fill=(74, 34, 104))
        for x in range(0, W, 24):
            d.pieslice((x - 2, 10, x + 24, 36), 0, 180, fill=(74, 34, 104)); d.arc((x - 2, 10, x + 24, 36), 0, 180, fill=GOLD[2]); d.ellipse((x + 9, 32, x + 13, 36), fill=GOLD[1])
        d.ellipse((W / 2 - 16, 0, W / 2 + 16, 24), fill=GOLD[1]); d.ellipse((W / 2 - 8, 4, W / 2 + 8, 20), fill=EGG[1]); d.polygon([(W / 2 - 4, 4), (W / 2, 0), (W / 2 + 4, 4)], fill=CALYX[1])
        # back wall between the curtains: dark velvet with a soft glow from below
        ov = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(ov)
        for k in range(12): o.ellipse((70 - k * 8, 110 - k * 4, W - 70 + k * 8, 190 + k * 2), fill=(255, 120, 50, 6))
        for x0 in (150, 330):                                                  # spotlight beams from above
            o.polygon([(x0 - 6, 22), (x0 + 6, 22), (x0 + 60, 160), (x0 - 60, 160)], fill=(255, 240, 190, 22))
        im.alpha_composite(ov); d = ImageDraw.Draw(im)
        # the stage floor: a vast grill over coals
        fy = 120
        for y in range(fy, H): t = (y - fy) / (H - fy); d.line((0, y, W, y), fill=(int(70 - 20 * t), int(34 - 10 * t), int(36 - 10 * t)))
        for _ in range(1100):                                                  # coals glowing between the bars
            x, y = rnd.randrange(W), rnd.randrange(fy + 2, H)
            d.point((x, y), rnd.choice(((170, 70, 36), (120, 44, 30), (210, 110, 50), (70, 38, 40), (70, 38, 40), (70, 38, 40))))
        y, gap = fy + 3, 4                                                      # long grill bars, spacing grows toward the viewer
        while y < H:
            d.line((0, y, W, y), fill=(96, 94, 108)); d.line((0, y + 1, W, y + 1), fill=(58, 56, 66)); y += gap; gap = min(12, gap + 1)
        for x in (-120, 240, 600): d.line((W / 2 + (x - W / 2) * .5, fy, x, H), fill=(70, 68, 80), width=2)
        d.line((0, fy, W, fy), fill=(180, 178, 190))
        # giant straw fans at the edges (quiet, partly cut off) + side spotlights
        for side, x in ((0, 26), (1, W - 26)):
            fx0 = x - 22
            d.rounded_rectangle((fx0, 60, fx0 + 44, 116), 10, fill=(160, 54, 44)); d.rounded_rectangle((fx0 + 3, 63, fx0 + 41, 113), 9, fill=(196, 160, 92))
            for yy in range(64, 113, 4):
                for xx in range(fx0 + 4, fx0 + 41, 4):
                    if ((xx // 4) + (yy // 4)) % 2: d.rectangle((xx, yy, xx + 1, yy + 1), fill=(216, 184, 112))
            d.rectangle((x - 2, 116, x + 2, 150), fill=(110, 72, 40))
        _grate(d, 360, 126, 60, 13); _grate(d, 100, 202, 72, 14)
    return im


if __name__ == '__main__':
    background('field').save('world3/bg_field.png'); background('stage').save('world3/bg_stage.png')
    from PIL import Image as _I
    for k in ('field', 'stage'):
        bg = _I.open(f'world3/bg_{k}.png').convert('RGBA')
        mai = _I.open('kitchen/mai_walk.png').crop((0, 0, 24, 36)).resize((48, 72), _I.NEAREST)
        en = _I.open('world3/boss_eggplant_1.png' if k == 'stage' else 'world3/veg_pepper.png')
        bg.alpha_composite(mai, (100 - 24, 198 - 72)); bg.alpha_composite(en, (360 - en.width // 2, 124 - en.height))
        bg.resize((1440, 810), _I.NEAREST).save(f'w3_bg_{k}_x3.png')
