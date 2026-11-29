"""App icon (home screen / PWA): Mai's head and shoulders with a gold crown, on a dreamy purple ground. 64x64 pixel art,
2px safe margin of background on every side, scaled nearest-neighbour.
Outputs app_icon/icon-64.png, icon-192.png, icon-512.png, icon-1024.png, apple-touch-icon.png (180 = centre 60x60 x3)."""
import os, math
import numpy as np
from PIL import Image, ImageDraw
import mai as M
M.W = M.H = 64
from mai import Canvas, mask_from, hx

SKIN  = [hx(c) for c in ('F7D6B2', 'EDBB8E', 'D3956B', 'A8694A')]
HAIR  = [hx(c) for c in ('C98E58', '94603A', '6A4026', '442816')]
TIPS  = hx('D9A86E')
SWEAT = [hx(c) for c in ('7D7F89', '60626C', '4B4C56', '36373F')]
SLEEVE = [hx(c) for c in ('EEE6D6', 'D6CCBA', 'B8AC96', '8E836E')]
GOLD  = [hx(c) for c in ('FFF2A8', 'F2C54A', 'C8921E', '8A5E12')]
SILVER = [hx(c) for c in ('FFFFFF', 'CDD1D6', '9298A3', '676C78')]
EYE = hx('5A3A22'); EYE_DK = hx('24140B'); BROW = hx('3E2214'); WHITE = hx('FFFFFF')
LIP = hx('C46A62'); BLUSH = hx('EEA58C'); FRECK = hx('C98A62'); TEETH = hx('FFFDF4')


def background():
    im = Image.new('RGBA', (64, 64)); d = ImageDraw.Draw(im)
    for y in range(64):                                     # dreamy purple, lighter toward the top
        t = y / 63; d.line((0, y, 63, y), fill=(int(150 - 60 * t), int(104 - 52 * t), int(214 - 70 * t), 255))
    glow = Image.new('RGBA', (64, 64)); g = ImageDraw.Draw(glow)
    for k in range(6):                                      # warm halo behind the head (stepped, pixel-art rings)
        r = 30 - k * 4; g.ellipse((32 - r, 26 - r, 32 + r, 26 + r), fill=(255, 217, 154, 16 + k * 9))
    im.alpha_composite(glow); d = ImageDraw.Draw(im)
    for x, y, s in ((8, 9, 2), (55, 12, 2), (6, 34, 1), (58, 38, 1), (51, 4, 1), (12, 22, 1)):   # little sparkles
        c = (255, 242, 168, 255)
        d.point((x, y), c)
        for k in range(1, s + 1): d.point((x + k, y), c); d.point((x - k, y), c); d.point((x, y + k), c); d.point((x, y - k), c)
    return im


def draw():
    c = Canvas()
    # shoulders: oversize charcoal sweatshirt with bleached sleeves and the yellow tee at the collar
    c.part(mask_from(lambda d: d.polygon([(6, 63), (9, 53), (20, 47), (44, 47), (55, 53), (58, 63)], fill=1)), SWEAT, shade=(3, 2))
    c.part(mask_from(lambda d: d.polygon([(6, 63), (9, 53), (16, 49), (14, 63)], fill=1)), SLEEVE, shade=(1, 1))
    c.part(mask_from(lambda d: d.polygon([(58, 63), (55, 53), (48, 49), (50, 63)], fill=1)), SLEEVE, shade=(2, 1))
    c.px([(x, 56) for x in range(7, 14)] + [(x, 56) for x in range(51, 58)], SLEEVE[2])
    c.part(mask_from(lambda d: d.ellipse((24, 45, 40, 52), fill=1)), [hx('FBE6A0'), hx('F2D98A'), hx('D8BA62'), hx('A8893A')], shade=(1, 1))
    c.part(mask_from(lambda d: d.ellipse((26, 43, 38, 50), fill=1)), SKIN, shade=(1, 1), hi=False)   # neck
    # long hair behind
    c.part(mask_from(lambda d: d.polygon([(32, 12), (45, 14), (51, 24), (52, 40), (51, 52), (46, 54), (18, 54), (13, 52), (12, 40), (13, 24), (19, 14)], fill=1)), HAIR, shade=(3, 2))
    c.px([(x, y) for y in (51, 52) for x in list(range(14, 19)) + list(range(46, 51))], TIPS)   # caramel ends
    # face
    c.part(mask_from(lambda d: d.ellipse((20, 18, 44, 46), fill=1)), SKIN, shade=(3, 2))
    c.px([(x, 44) for x in range(28, 37)], SKIN[2])
    # front hair: middle part, curtains framing the face
    c.part(mask_from(lambda d: d.polygon([(32, 14), (31, 17), (26, 20), (23, 26), (22, 36), (19, 46), (16, 40), (16, 26), (20, 17), (27, 14)], fill=1)), HAIR, shade=(2, 1))
    c.part(mask_from(lambda d: d.polygon([(32, 14), (33, 17), (38, 20), (41, 26), (42, 36), (45, 46), (48, 40), (48, 26), (44, 17), (37, 14)], fill=1)), HAIR, shade=(2, 1))
    c.px([(32, 15), (32, 16)], SKIN[2])
    c.px([(23, 19), (24, 18), (25, 18), (39, 18), (40, 18), (41, 19), (18, 26), (18, 27), (46, 27), (46, 28)], HAIR[0])
    c.px([(17, 42), (18, 44), (47, 42), (46, 44)], TIPS)
    # thick brows
    c.rect(24, 26, 29, 27, BROW); c.px([(23, 27)], BROW)
    c.rect(35, 26, 40, 27, BROW); c.px([(41, 27)], BROW)
    # eyes: brown, catchlight, warm glow
    for x0 in (25, 36):
        c.rect(x0, 29, x0 + 3, 32, EYE); c.rect(x0, 29, x0 + 3, 29, EYE_DK)
        c.px([(x0 + 1, 30), (x0 + 2, 30), (x0 + 1, 31)], EYE_DK); c.px([(x0, 30)], WHITE); c.px([(x0 + 3, 32)], hx('C99A72'))
        c.px([(x0 - 1, 29), (x0 + 4, 29)], EYE_DK)
    # nose + silver nose ring, freckles, blush
    c.px([(32, 33), (32, 34), (31, 35)], SKIN[2]); c.px([(30, 36)], SKIN[3])
    c.px([(33, 36)], SILVER[1]); c.px([(33, 37)], SILVER[2])
    c.px([(27, 35), (29, 34), (35, 34), (37, 35)], hx('DCA27C'))
    c.px([(23, 36), (24, 36), (25, 37), (39, 37), (40, 36), (41, 36)], BLUSH)
    # big snack smile
    c.rect(28, 39, 36, 40, hx('7A2E2A')); c.px([(27, 38), (37, 38)], LIP)
    c.rect(29, 39, 35, 39, TEETH); c.px([(28, 41), (29, 41), (35, 41), (36, 41)], LIP); c.rect(30, 41, 34, 41, LIP)
    # silver hoops
    for ex in (18, 44):
        c.px([(ex, 38), (ex + 1, 37), (ex + 2, 38), (ex + 2, 39), (ex + 1, 40), (ex, 39)], SILVER[1]); c.px([(ex + 1, 37)], SILVER[0])
    # gold crown sitting on the head, with snack-coloured gems
    crown = mask_from(lambda d: d.polygon([(19, 16), (19, 7), (24, 11), (28, 3), (32, 9), (36, 3), (40, 11), (45, 7), (45, 16)], fill=1))
    c.part(crown, GOLD, shade=(2, 1))
    c.rect(19, 14, 45, 16, GOLD[2]); c.px([(x, 15) for x in range(20, 45, 3)], GOLD[0])
    for x, y, col in ((24, 12, hx('E2231A')), (32, 12, hx('7A4FB8')), (40, 12, hx('4FB3A9'))):
        c.rect(x - 1, y - 1, x + 1, y + 1, col); c.px([(x - 1, y - 1)], WHITE)
    for x, y in ((19, 6), (28, 2), (36, 2), (45, 6)): c.px([(x, y)], GOLD[0])
    c.outline()
    return c


if __name__ == '__main__':
    os.makedirs('app_icon', exist_ok=True)
    c = draw(); fg = np.zeros((64, 64, 4), np.uint8); fg[c.a, :3] = c.rgb[c.a]; fg[c.a, 3] = 255
    icon = background(); icon.alpha_composite(Image.fromarray(fg))
    icon.save('app_icon/icon-64.png')
    for s in (192, 512, 1024): icon.convert('RGB').resize((s, s), Image.NEAREST).save(f'app_icon/icon-{s}.png')
    icon.crop((2, 2, 62, 62)).convert('RGB').resize((180, 180), Image.NEAREST).save('app_icon/apple-touch-icon.png')
    # preview: big + a rounded "home screen" mock at small size
    prev = Image.new('RGB', (760, 560), (24, 28, 44)); big = icon.convert('RGB').resize((512, 512), Image.NEAREST)
    prev.paste(big, (24, 24))
    for i, s in enumerate((180, 120, 60)):
        sm = icon.crop((2, 2, 62, 62)).convert('RGB').resize((s, s), Image.NEAREST)
        m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s - 1, s - 1), int(s * .22), fill=255)
        prev.paste(sm, (560, 24 + [0, 200, 340][i]), m)
    prev.save('app_icon_preview.png'); print('ok')
