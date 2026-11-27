"""Lizzy – chubby brown tabby, sitting 3/4, pink collar with black tag holder."""
from PIL import Image
from mai import Canvas, mask_from, hx

FUR   = [hx(c) for c in ('C29A68', '977046', '6C4F30', '48341F')]
CREAM = [hx(c) for c in ('FBF1E2', 'EEDCC2', 'D2B996', 'A88E6C')]
STRIPE = hx('2A1C10'); EYE = hx('B9C24C'); PUPIL = hx('1A140E')
PINK = hx('F29CC0'); PINK_D = hx('C86E96'); TAG = hx('1E1E22'); NOSE = hx('D9828E')


def lizzy(pose='sit'):
    c = Canvas()
    # tail curling around the front
    c.part(mask_from(lambda d: d.line((47, 90, 40, 93, 24, 93, 16, 90), fill=1, width=4)), FUR, (1, 1))
    c.px([(44, 92), (38, 93), (32, 93), (26, 93), (20, 92)], STRIPE)
    # chubby body + haunch
    c.part(mask_from(lambda d: d.ellipse((19, 64, 47, 93), fill=1)), FUR, (3, 2))
    c.part(mask_from(lambda d: d.ellipse((30, 72, 50, 92), fill=1)), FUR, (2, 2))
    for y, x0, x1 in ((70, 34, 44), (75, 37, 48), (80, 39, 49), (85, 40, 48), (68, 26, 32)):
        c.px([(x, y + (x % 3 == 0)) for x in range(x0, x1)], STRIPE)
    # cream chest/belly
    c.part(mask_from(lambda d: d.ellipse((19, 68, 31, 88), fill=1)), CREAM, (2, 2), edge=False)
    # front legs + paws
    for x0 in (20, 26):
        c.part(mask_from(lambda d, a=x0: d.rectangle((a, 80, a + 4, 91), fill=1)), FUR, (1, 1))
        c.px([(x0 + 1, 83), (x0 + 2, 83), (x0 + 1, 86), (x0 + 3, 86)], STRIPE)
        c.part(mask_from(lambda d, a=x0: d.ellipse((a - 1, 89, a + 5, 93), fill=1)), CREAM, (1, 1))
    # head
    c.part(mask_from(lambda d: d.polygon([(15, 56), (17, 45), (23, 52), (28, 51), (32, 44), (35, 55)], fill=1)), FUR, (1, 1))
    c.px([(18, 50), (18, 51), (19, 52), (32, 49), (32, 50), (31, 51)], NOSE)  # inner ears
    c.part(mask_from(lambda d: d.ellipse((13, 51, 37, 72), fill=1)), FUR, (2, 2))
    # tabby "M" + cheek stripes
    c.px([(22, 53), (23, 54), (24, 55), (25, 54), (26, 55), (27, 54), (28, 53), (25, 52), (25, 51)], STRIPE)
    c.px([(14, 62), (15, 62), (14, 65), (15, 65), (35, 62), (36, 62), (35, 65), (36, 65)], STRIPE)
    # white muzzle + chin
    c.part(mask_from(lambda d: d.ellipse((19, 62, 31, 71), fill=1)), CREAM, (1, 1), edge=False)
    # eyes
    if pose == 'sleep':
        c.px([(19, 60), (20, 61), (21, 61), (22, 60), (28, 60), (29, 61), (30, 61), (31, 60)], STRIPE)
    else:
        for x0 in (19, 28):
            c.rect(x0, 58, x0 + 3, 61, EYE); c.px([(x0 + 1, 58), (x0 + 1, 59), (x0 + 1, 60), (x0 + 2, 59), (x0 + 2, 60)], PUPIL)
            c.px([(x0, 58)], hx('FFFFFF')); c.px([(x0 - 1, 58), (x0 + 4, 58)], STRIPE)
    # nose, mouth, whiskers
    c.px([(24, 63), (25, 63), (26, 63), (25, 64)], NOSE); c.px([(24, 66), (25, 65), (26, 66)], FUR[3])
    c.px([(14, 64), (12, 63), (36, 64), (38, 63)], CREAM[0])
    # pink collar + black round tag holder
    c.px([(x, 71) for x in range(17, 34)], PINK); c.px([(x, 72) for x in range(18, 33)], PINK_D)
    c.px([(23, 73), (24, 73), (25, 73), (22, 74), (26, 74), (22, 75), (26, 75), (23, 76), (24, 76), (25, 76)], TAG)
    c.px([(24, 74), (24, 75)], hx('5A5A62'))
    if pose == 'purr':
        heart = [(0, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2), (1, 3)]
        for hx0, hy0 in ((38, 50), (44, 42), (40, 34)):
            c.px([(hx0 + a, hy0 + b) for a, b in heart], hx('E8445A'))
    c.outline()
    img = c.image(bg_shadow=False)
    return img.crop(img.getbbox())


if __name__ == '__main__':
    for p in ('sit', 'sleep', 'purr'):
        lizzy(p).save(f'lizzy_{p}.png')
