"""World 3 enemies: zucchini and pepper - battle sprites (64x96 canvas, cropped) and map sprites.
Same rules as veggies.py: face, little arms and legs, the world's own colours; funny, not scary.
Outputs world3/veg_zucchini.png, veg_pepper.png (battle) and veg_zucchini_map.png, veg_pepper_map.png (map)."""
import os
import numpy as np
from PIL import Image, ImageDraw
from mai import Canvas, mask_from, hx

ZUC    = [hx(c) for c in ('E4F2B6', 'B6D484', '88B05A', '5C803C')]   # pale Israeli zucchini
ZSPECK = hx('F6FCDC'); ZSTRIPE = hx('9EC26C')
GRILLM = [hx(c) for c in ('4E3E30', '2A1E18')]                       # grill marks
PEPPER = [hx(c) for c in ('FF8A6A', 'D8301E', 'A01E16', '661210')]   # roasted red pepper
PSHINE = hx('FFD4C4')
CHARB  = [hx(c) for c in ('5A4256', '2A1E18')]                       # blistered char
STEM   = [hx(c) for c in ('B6CC72', '7C9A44', '546E2E', '34461C')]
FLAME  = [hx(c) for c in ('FFF2B0', 'FFC24A', 'FF7A2A', 'D8401E')]
BROW = hx('2A1210'); EYE_W = hx('FFF8F0'); PUP = hx('1A0E0A')
OUT = 'world3'


def _face(c, cx, ey, angry=True):
    for dx in (-5, 3):
        c.rect(cx + dx, ey, cx + dx + 2, ey + 2, EYE_W); c.px([(cx + dx + 1, ey + 1), (cx + dx + 1, ey + 2)], PUP)
    if angry:
        c.px([(cx - 6, ey - 2), (cx - 5, ey - 2), (cx - 4, ey - 1), (cx - 3, ey - 1)], BROW)
        c.px([(cx + 5, ey - 2), (cx + 6, ey - 2), (cx + 3, ey - 1), (cx + 4, ey - 1)], BROW)
    c.px([(cx - 2, ey + 6), (cx - 1, ey + 5), (cx, ey + 5), (cx + 1, ey + 5), (cx + 2, ey + 6)], BROW)


def zucchini():
    """A chunky pale zucchini, fatter at the bottom, with grill marks across it (it has been on the fire),
    holding a round zucchini slice as a shield (its pattern has a guard)."""
    c = Canvas()
    for x in (25, 35):
        c.rect(x, 84, x + 2, 88, ZUC[3]); c.rect(x - 1, 88, x + 3, 89, hx('3E5A28'))
    c.px([(19, 58), (18, 59), (17, 60), (16, 61)], ZUC[3])                                  # left arm
    body = mask_from(lambda d: (d.ellipse((18, 50, 46, 87), fill=1), d.rounded_rectangle((21, 24, 42, 70), radius=10, fill=1)))
    c.part(body, ZUC, (3, 2))
    c.px([(26, y) for y in range(30, 80) if y % 5], ZSTRIPE); c.px([(37, y) for y in range(32, 82) if y % 4], ZSTRIPE)
    ys, xs = np.nonzero(body)
    rng = np.random.default_rng(3)
    for i in rng.choice(len(xs), 34, replace=False):                                       # pale speckles
        c.px([(int(xs[i]), int(ys[i]))], ZSPECK)
    for y0 in (50, 62, 74):                                                             # diagonal grill marks
        for k in range(16):
            x, y = 22 + k * 1.4, y0 + k * .45
            if body[int(y), int(x)]: c.px([(int(x), int(y))], GRILLM[1]); c.px([(int(x), int(y) - 1)], GRILLM[0])
    c.px([(23, 30), (23, 31), (22, 33), (22, 34)], hx('F8FFE0'))                            # shine
    # stem
    c.part(mask_from(lambda d: d.polygon([(28, 25), (35, 25), (34, 18), (30, 17)], fill=1)), STEM, (1, 1))
    c.px([(31, 17), (32, 16)], STEM[3])
    # shield: a round zucchini slice held in the right hand
    c.part(mask_from(lambda d: d.ellipse((40, 50, 58, 70), fill=1)), [hx('C8E09A'), hx('8AB05C'), hx('5C803C'), hx('3E5A28')], (2, 2))
    c.part(mask_from(lambda d: d.ellipse((42, 52, 56, 68), fill=1)), [hx('FFFFF0'), hx('F2F6D2'), hx('D8E4AC'), hx('B4C886')], (1, 1), edge=False)
    for k in range(6):
        import math
        a = k / 6 * math.tau; c.px([(round(49 + 3.5 * math.cos(a)), round(60 + 3.5 * math.sin(a)))], hx('C8D896'))
    c.px([(48, 59), (49, 60), (50, 60)], hx('D2E0A2'))
    c.px([(45, 55), (46, 54)], GRILLM[0])                                                   # a grill mark on the shield too
    _face(c, 31, 40)
    c.outline()
    img = c.image(bg_shadow=False); return img.crop(img.getbbox())


def pepper():
    """A roasted red bell pepper: lobed, glossy where it isn't blistered black; its curly stem is on fire (it burns)."""
    c = Canvas()
    for x in (25, 36):
        c.rect(x, 82, x + 2, 86, PEPPER[3]); c.rect(x - 1, 86, x + 3, 87, hx('4A0C0A'))
    c.px([(13, 60), (12, 61), (11, 62), (10, 63), (51, 60), (52, 61), (53, 62), (54, 63)], PEPPER[3])
    lobes = mask_from(lambda d: (d.ellipse((13, 40, 33, 84), fill=1), d.ellipse((24, 38, 42, 84), fill=1), d.ellipse((32, 40, 52, 84), fill=1)))
    c.part(lobes, PEPPER, (4, 2))
    for x in (24, 32, 41):                                                                  # creases between the lobes
        c.px([(x, y) for y in range(46, 82)], PEPPER[2])
    c.px([(17, 57), (17, 58), (18, 56), (18, 59), (17, 60)], PSHINE); c.px([(28, 44), (29, 44), (27, 45)], PSHINE)
    # charred blisters: irregular black patches on the shoulders and one side, ashy rim, a bit of peeled skin
    for parts in (((18, 47, 4), (21, 45, 3), (16, 51, 2)), ((44, 46, 3), (47, 49, 3)), ((46, 70, 3), (43, 74, 3), (48, 75, 2))):
        m = np.zeros_like(lobes)
        for a, b, rr in parts: m |= mask_from(lambda d, a=a, b=b, rr=rr: d.ellipse((a - rr, b - rr, a + rr, b + rr), fill=1))
        m &= lobes
        rim = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
        c.rgb[m] = CHARB[1]; c.rgb[rim] = CHARB[0]
        ys_, xs_ = np.nonzero(m)
        for k in range(0, len(xs_), 5): c.px([(int(xs_[k]), int(ys_[k]))], hx('7A6A72'))
    c.px([(21, 52), (22, 53), (23, 53)], hx('F2B49A'))                                       # peeled skin edge
    # curly stem + a little flame dancing on it
    c.part(mask_from(lambda d: d.polygon([(28, 40), (36, 40), (35, 34), (31, 30), (29, 34)], fill=1)), STEM, (1, 1))
    c.px([(32, 29), (33, 28), (34, 28), (35, 29)], STEM[2])
    c.part(mask_from(lambda d: d.polygon([(30, 29), (33, 14), (35, 20), (38, 16), (39, 26), (36, 30)], fill=1)), FLAME, (1, 1), edge=False)
    c.px([(34, 24), (35, 25), (35, 23), (36, 26)], FLAME[0])
    _face(c, 32, 56)
    c.px([(28, 63), (29, 64), (35, 64), (36, 63)], PEPPER[3])                               # gritted cheeks
    c.outline()
    img = c.image(bg_shadow=False); return img.crop(img.getbbox())


def _outline(im):
    a = np.array(im); m = a[:, :, 3] > 0
    d = np.zeros_like(m); d[1:] |= m[:-1]; d[:-1] |= m[1:]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
    a[d & ~m] = (0x3A, 0x26, 0x18, 255); return Image.fromarray(a)


def map_zucchini():
    im = Image.new('RGBA', (12, 22), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    z = [c + (255,) for c in ZUC]
    d.rounded_rectangle((2, 4, 9, 20), radius=4, fill=z[1]); d.ellipse((1, 11, 10, 20), fill=z[1])
    d.line((3, 6, 3, 17), fill=z[0]); d.line((8, 7, 8, 19), fill=z[2])
    for y in (9, 14, 18): d.line((2, y, 9, y + 1), fill=GRILLM[1] + (255,))
    d.rectangle((5, 1, 6, 3), fill=STEM[1] + (255,))
    for x in (4, 7): d.point((x, 6), (255, 255, 255, 255)); d.point((x, 7), PUP + (255,))
    d.line((3, 5, 4, 5), fill=BROW + (255,)); d.line((7, 5, 8, 5), fill=BROW + (255,))
    return _outline(im)


def map_pepper():
    im = Image.new('RGBA', (14, 17), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = [c + (255,) for c in PEPPER]
    for x0 in (1, 4, 7): d.ellipse((x0, 5, x0 + 6, 16), fill=p[1])
    d.line((5, 7, 5, 15), fill=p[2]); d.line((8, 7, 8, 15), fill=p[2]); d.point((2, 7), PSHINE + (255,))
    d.point((10, 12), CHARB[1] + (255,)); d.point((11, 12), CHARB[1] + (255,)); d.point((3, 14), CHARB[1] + (255,))
    d.rectangle((6, 3, 7, 5), fill=STEM[1] + (255,))
    d.point((7, 1), FLAME[2] + (255,)); d.point((6, 2), FLAME[1] + (255,)); d.point((7, 2), FLAME[0] + (255,)); d.point((8, 0), FLAME[3] + (255,))
    for x in (4, 9): d.point((x, 9), (255, 255, 255, 255)); d.point((x, 10), PUP + (255,))
    d.line((3, 8, 5, 8), fill=BROW + (255,)); d.line((8, 8, 10, 8), fill=BROW + (255,)); d.line((5, 13, 8, 13), fill=p[3])
    return _outline(im)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    z, p = zucchini(), pepper()
    z.save(f'{OUT}/veg_zucchini.png'); p.save(f'{OUT}/veg_pepper.png')
    map_zucchini().save(f'{OUT}/veg_zucchini_map.png'); map_pepper().save(f'{OUT}/veg_pepper_map.png')
    # sheet: battle sprites on a field-coloured backdrop + map sprites, x4
    sh = Image.new('RGBA', (170, 100), hx('8E6272') + (255,))
    sh.alpha_composite(z, (8, 96 - z.height - 2)); sh.alpha_composite(p, (60, 96 - p.height - 2))
    sh.alpha_composite(map_zucchini(), (126, 60)); sh.alpha_composite(map_pepper(), (146, 65))
    sh.resize((sh.width * 4, sh.height * 4), Image.NEAREST).save('w3_veggies_x4.png')
    print(z.size, p.size)
