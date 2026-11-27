"""Mai's closet (הארון של מאי): open-wardrobe background, Mai wearing any 2 of the 6 accessories,
and 12x12 icons for the 8 moves that had none + the 6 accessories (added to icons.js).
Outputs (./closet/): bg_closet.png, mai_<acc1>_<acc2>.png (every pair + none + each single), icons_preview.png
"""
import itertools, math, os, random
import numpy as np
from PIL import Image, ImageDraw
from mai import Canvas, mask_from, hx, SKIN
from chars_mai import mai, PANTS_M

OUT = 'closet'; os.makedirs(OUT, exist_ok=True)
OL = (0x3A, 0x26, 0x18, 255)

PINK   = [hx(c) for c in ('FBD3E4', 'F29CC0', 'C86E96', '8E4468')]     # pouch / slippers (Lizzy-collar pink)
FLUFF  = [hx(c) for c in ('FFFFFF', 'F6EEF2', 'DCCFD6')]
CHOC   = [hx(c) for c in ('A8744A', '6E4228', '4E2C18', '321A0E')]
LEATH  = [hx(c) for c in ('E0A86A', 'B9773E', '8A5228', '5C3416')]     # snack bag
GOLDC  = [hx(c) for c in ('FFE58A', 'E8B730', 'A07C26')]
RED    = hx('E2231A'); RED_D = hx('9E1A12')
WHITEC = [hx(c) for c in ('FFFFFF', 'EEF0F2', 'C8CDD4', '9298A3')]

ACC = ['pouch', 'slippers', 'bracelet', 'nails', 'shaker', 'bag']
HE = {'pouch': "פאוץ'", 'slippers': 'נעלי בית פרוותיות', 'bracelet': 'צמיד שוקולד', 'nails': 'לק אדום', 'shaker': 'מלחייה', 'bag': 'תיק נישנושים'}


def dressed(acc=()):
    acc = set(acc)
    c = mai('idle', outline=False)
    if 'slippers' in acc:      # fluffy pink slippers replace the sneakers
        c.a[85:92, 21:44] = False
        for x0, x1 in ((22, 31), (33, 42)):
            c.part(mask_from(lambda d, a=x0, b=x1: d.rounded_rectangle((a, 86, b, 91), 3, fill=1)), PINK, (2, 1))
            c.part(mask_from(lambda d, a=x0, b=x1: d.ellipse((a - 1, 84, b + 1, 88), fill=1)), [FLUFF[0], FLUFF[1], FLUFF[2], FLUFF[2]], (1, 1))
            c.px([(x, 85 + (x % 2)) for x in range(x0, x1 + 1, 2)], FLUFF[2])
    if 'bag' in acc:           # crossbody snack bag: strap from the left shoulder to the right hip
        for t in np.linspace(0, 1, 40):
            x, y = round(24 + (41 - 24) * t), round(31 + (56 - 31) * t)
            c.px([(x, y), (x + 1, y)], LEATH[2])
        c.part(mask_from(lambda d: d.rounded_rectangle((38, 55, 51, 67), 2, fill=1)), LEATH, (2, 2))
        c.rect(38, 55, 51, 57, LEATH[2]); c.px([(44, 58), (45, 58)], GOLDC[1]); c.px([(44, 59)], GOLDC[2])
        c.px([(40, 53), (41, 52), (42, 53), (43, 54)], hx('F7C531')); c.px([(46, 53), (47, 52), (48, 53)], hx('E0A45A'))   # snacks peeking
        c.part(mask_from(lambda d: d.ellipse((44, 58, 48, 63), fill=1)), SKIN, (1, 1))   # hand over the bag
    if 'pouch' in acc:         # small pink zip pouch in the left hand
        c.part(mask_from(lambda d: d.rounded_rectangle((9, 59, 19, 67), 2, fill=1)), PINK, (2, 2))
        c.px([(x, 60) for x in range(10, 19)], WHITEC[2]); c.px([(18, 61), (18, 62)], GOLDC[1])
        c.part(mask_from(lambda d: d.ellipse((16, 58, 20, 63), fill=1)), SKIN, (1, 1))
    if 'shaker' in acc:        # a little salt shaker clipped to the waistband
        c.px([(24, 62), (24, 63), (24, 64)], WHITEC[3])
        c.part(mask_from(lambda d: d.rounded_rectangle((22, 65, 27, 73), 1, fill=1)), WHITEC, (1, 1))
        c.rect(22, 65, 27, 66, WHITEC[3]); c.px([(23, 65), (25, 65)], WHITEC[1]); c.px([(24, 69), (25, 70)], WHITEC[2])
    if 'bracelet' in acc:      # chocolate-chunk bracelet on the right wrist
        for i, x in enumerate(range(43, 50)):   # dark chocolate chunks with white-chocolate bits, two rows on the wrist
            c.px([(x, 57)], hx('F0DCC0') if i % 3 == 1 else CHOC[0]); c.px([(x, 58)], CHOC[1] if i % 2 else CHOC[0]); c.px([(x, 59)], CHOC[2])
    if 'nails' in acc:         # red nail polish: fingertips on both hands
        c.px([(16, 62), (18, 63), (20, 62), (44, 62), (46, 63), (48, 62)], RED)
        c.px([(17, 63), (47, 63)], RED_D)
    c.outline()
    img = c.image()
    return img


# ------------------------------------------------------------------ icons (icons.js grid strings)
NEW_ICONS = {
  'chocbite': ['............', '.oooooo.....', '.oCcKKoo....', '.ocKKKKKo...', '.oKKKKKKKo..', '.oooooooooo.',
               '.oCcKKoCcKo.', '.ocKKKocKKo.', '.oKKKKoKKKo.', '.oooooooooo.', '............', '............'],
  'cracker':  ['............', '.oooooooooo.', '.oVCCCoCCco.', '.oCcCCocCco.', '.oCCCCCoCco.', '.oCcCCcoCco.',
               '.oCCCCCCoco.', '.oCcCCcCoco.', '.occcccccco.', '.oooooooooo.', '............', '............'],
  'saltwave': ['.W...W....W.', '....oooo....', '..ooBBBBoo..', '.oBBWWWBBBo.', '.oBWoooWBBo.', 'oBWo..oWBbo.',
               'oBo..oBBbbo.', 'oo..oBBbbbo.', '...oBBbbbbo.', '.ooBBbbbbbbo', 'oBBbbbbbbbbo', 'oooooooooooo'],
  'chocsyrup':['....oo......', '...oKKo.....', '...oKKo.....', '..oKKKKo....', '.oKCKKKKo...', '.oKCKKKKo...',
               '.oKKKKKKo...', '.oKKKKKKo...', '..ooooooo...', '.......oKo..', '........oKo.', '.........o..'],
  'pancake':  ['............', '.....oo.....', '....oYYo....', '.oooooooooo.', 'oCCKKKKCCCCo', 'occKccccccco',
               'oCCKCCCCCCCo', 'occcccccccco', 'oCCCCCCCCCCo', 'occcccccccco', '.oooooooooo.', '............'],
  'chilisauce':['.....o......', '....oRo.....', '....oRRo....', '...oRRRo....', '.oooooooooo.', '.oRRRRRRRro.',
               '..oRRWRRro..', '..oRRRRrro..', '...orrrro...', '....oooo....', '............', '............'],
  'tabasco':  ['.....oo.....', '....oNNo....', '....oNNo....', '....oRRo....', '...oRRRRo...', '...oRWWRo...',
               '...oRWWro...', '...oRRRro...', '...oRRRro...', '...orrrro...', '....oooo....', '............'],
  'chiligross':['.........on.', '........onN.', '......ooNo..', '....ooRRo...', '...oRRRRo...', '..oRYRRro...',
               '.oRRRRro....', '.oRRRro.....', 'oRRrro......', 'oRrro.......', '.ooo........', '............'],
  # accessories
  'pouch':    ['............', '............', '.oooooooooo.', '.oSSSSSSSGo.', '.oHHHHHHHHo.', '.oHWHHHHHho.',
               '.oHHHHHHHho.', '.oHHHHHHhho.', '.ohhhhhhhho.', '.oooooooooo.', '............', '............'],
  'slippers': ['....oooo....', '..ooWWWWoo..', '.oWWWWWWWWo.', '.oWHHHHHHWo.', 'oWHHHHHHHHWo', 'oWHHHHHHHHWo',
               'oWHHHHHHHhWo', '.oWHHHHHhWo.', '.oWWWWWWWWo.', '..oooooooo..', '............', '............'],
  'bracelet': ['....oooo....', '..ooKcKcoo..', '.oKco..oKco.', '.oco....oKo.', 'oKo......oKo', 'oco......oco',
               'oKo......oKo', '.oco....oKo.', '.oKco..oKco.', '..ooKcKcoo..', '....oooo....', '............'],
  'nails':    ['....oooo....', '....oDDo....', '....oDDo....', '...oooooo...', '..oRRRRRRo..', '..oRWRRRRo..',
               '..oRWRRRRo..', '..oRRRRRro..', '..oRRRRrro..', '..orrrrrro..', '...oooooo...', '............'],
  'shaker':   ['....oooo....', '...oSsSso...', '...oSSSSo...', '..oooooooo..', '..oWWWWWwo..', '..oWLWWWwo..',
               '..oWLWWWwo..', '..oWWWWWwo..', '..oWWWWwwo..', '..oWWWwwwo..', '..oooooooo..', '............'],
  'bag':      ['...oooooo...', '..oo....oo..', '..o......o..', '.oMoYoOoMo..', 'oCCCCCCCCCCo', 'oCcCCCCCCCco',
               'oCCCCGGCCCco', 'oCCCCgGCCCco', 'oCCCCCCCCCco', 'occcccccccco', '.oooooooooo.', '............'],
}
PAL = {'o': '#3A2618', 'W': '#FFFFFF', 'L': '#E8EEF2', 'S': '#A9B4C2', 's': '#6E7A8A', 'G': '#F2C54A', 'g': '#B0821E',
       'R': '#E2231A', 'r': '#9E1A12', 'O': '#F39A2C', 'Y': '#FFE066', 'B': '#9CC6F0', 'b': '#5A86C0', 'N': '#7CCB5A',
       'n': '#3E8A2E', 'C': '#E0A45A', 'c': '#A86A2E', 'K': '#5A3420', 'D': '#2E2E36', 'w': '#CFC7B4', 'M': '#F7C531',
       'V': '#FFF6D6', 'H': '#F29CC0', 'h': '#C86E96'}


def fix_icons():
    for k, rows in NEW_ICONS.items():
        rows = [r.replace('о', 'o') for r in rows]               # guard against a stray cyrillic o
        rows = [(r + '............')[:12] for r in rows] + ['............'] * (12 - len(rows))
        NEW_ICONS[k] = rows[:12]
        bad = set(''.join(rows)) - set(PAL) - {'.'}
        assert not bad, (k, bad)


def icon_img(rows):
    im = Image.new('RGBA', (12, 12)); px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in PAL: px[x, y] = hx(PAL[ch][1:])
    return im


# ------------------------------------------------------------------ background: inside the open wardrobe
WOOD = [hx(c) for c in ('D9A872', 'B8834E', '8E5E32', '5E3C1E')]
WALL = [hx(c) for c in ('F0E2CC', 'E2CFB2', 'C9B194')]


def background():
    W, H = 480, 270
    im = Image.new('RGBA', (W, H), WALL[1]); d = ImageDraw.Draw(im); rnd = random.Random(3)
    # warm kitchen wall behind, very soft (the panel will sit over the right side)
    for y in range(0, H, 6): d.line((0, y, W, y), fill=WALL[2] if (y // 6) % 5 == 0 else WALL[1])
    # the wardrobe: x 20..300, open doors on both sides
    x0, x1, y0, y1 = 40, 280, 14, 238
    d.rectangle((x0 - 8, y0 - 8, x1 + 8, y1 + 6), fill=WOOD[2])                       # carcass
    d.rectangle((x0, y0, x1, y1), fill=WOOD[3])                                       # deep interior
    for x in range(x0 + 2, x1 - 1, 12):                                               # back planks
        d.rectangle((x, y0 + 2, x + 10, y1 - 2), fill=hx('7A5030')); d.line((x + 1, y0 + 2, x + 1, y1 - 2), fill=hx('8E6038'))
    # warm light falling in from the top
    ov = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(ov)
    o.polygon([(x0 + 30, y0), (x1 - 30, y0), (x1 + 10, y1), (x0 - 10, y1)], fill=(255, 217, 154, 40))
    im.alpha_composite(ov); d = ImageDraw.Draw(im)
    # top shelf with a shoebox, folded tees, a little Lizzy photo
    d.rectangle((x0, 52, x1, 57), fill=WOOD[1]); d.line((x0, 52, x1, 52), fill=WOOD[0]); d.line((x0, 57, x1, 57), fill=WOOD[3])
    d.rectangle((58, 30, 104, 51), fill=hx('E8DCC8')); d.rectangle((58, 30, 104, 34), fill=hx('F6EEE0')); d.rectangle((76, 40, 86, 44), fill=hx('F29CC0'))
    for i, col in enumerate(('F2D98A', '60626C', 'EEE6D6', 'F29CC0')):
        yy = 46 - i * 4; d.rectangle((120, yy, 152, yy + 4), fill=hx(col)); d.line((120, yy + 4, 152, yy + 4), fill=hx('3A2618'))
    d.rectangle((236, 32, 256, 51), fill=GOLDC[1]); d.rectangle((239, 35, 253, 48), fill=hx('977046')); d.ellipse((242, 38, 250, 46), fill=hx('C29A68'))
    # hanging rail + clothes on hangers
    d.line((x0 + 2, 66, x1 - 2, 66), fill=hx('C8CDD4'), width=2); d.line((x0 + 2, 65, x1 - 2, 65), fill=hx('FFFFFF'))
    clothes = [(70, 'sweat'), (106, 'tee'), (136, 'sweat_b'), (174, 'shirt'), (208, 'hoodie'), (244, 'jacket')]
    cols = {'sweat': ('7D7F89', '60626C', '4B4C56'), 'sweat_b': ('EEE6D6', 'D6CCBA', 'B8AC96'), 'tee': ('F8E6A6', 'F2D98A', 'D4B866'),
            'shirt': ('F4B8D0', 'E890B4', 'C06A8E'), 'hoodie': ('9CB0C8', '7890AE', '5A7090'), 'jacket': ('5A5A64', '3A3A42', '26262C')}
    for cx, kind in clothes:
        hi, base, sh = (hx(c) for c in cols[kind])
        d.arc((cx - 5, 62, cx + 5, 70), 180, 360, fill=hx('C8CDD4')); d.line((cx, 66, cx, 70), fill=hx('C8CDD4'))
        L = 62 if kind in ('tee', 'shirt') else 88 if kind != 'jacket' else 100
        # sleeves hang down the sides, body in the middle -> reads as a garment, not a curtain
        d.polygon([(cx - 15, 73), (cx - 10, 72), (cx - 10, 72 + L * .7), (cx - 16, 72 + L * .7)], fill=hi)
        d.polygon([(cx + 10, 72), (cx + 15, 73), (cx + 16, 72 + L * .7), (cx + 10, 72 + L * .7)], fill=sh)
        d.polygon([(cx - 10, 72), (cx + 10, 72), (cx + 10, 72 + L), (cx - 10, 72 + L)], fill=base)
        d.line((cx - 10, 74, cx - 10, 72 + L * .7), fill=sh); d.line((cx + 10, 74, cx + 10, 72 + L * .7), fill=sh)
        d.line((cx - 10, 72 + L, cx + 10, 72 + L), fill=sh); d.line((cx - 16, 72 + L * .7, cx - 10, 72 + L * .7), fill=sh)
        d.arc((cx - 5, 69, cx + 5, 77), 0, 180, fill=sh)
        if kind == 'sweat':   # bleached band, Mai's signature
            for y in range(118, 128, 2): d.line((cx - 16, y, cx - 10, y + 1), fill=hx('D6CCBA')); d.line((cx + 10, y, cx + 16, y + 1), fill=hx('D6CCBA'))
    # bottom: shoe shelf with sneakers + a shoe that's tipped over
    d.rectangle((x0, 196, x1, 200), fill=WOOD[1]); d.line((x0, 196, x1, 196), fill=WOOD[0])
    for sx in (60, 84, 196, 222):
        d.rounded_rectangle((sx, 186, sx + 20, 195), 3, fill=hx('F2F0E8')); d.line((sx, 195, sx + 20, 195), fill=hx('C8C3B6'))
        d.point((sx + 6, 189), hx('F4A6C0')); d.point((sx + 9, 189), hx('C8C3B6'))
    # open doors (in perspective) with a mirror on the left one
    d.polygon([(x0 - 8, y0 - 8), (2, y0 + 6), (2, y1 - 6), (x0 - 8, y1 + 6)], fill=WOOD[1])
    d.polygon([(x0 - 14, y0 + 6), (8, y0 + 16), (8, y1 - 16), (x0 - 14, y1 - 4)], fill=hx('BFE0E6'))
    d.line((x0 - 18, y0 + 30, 12, y0 + 60), fill=hx('EAF6F8'), width=2)
    d.polygon([(x1 + 8, y0 - 8), (x1 + 46, y0 + 6), (x1 + 46, y1 - 6), (x1 + 8, y1 + 6)], fill=WOOD[1])
    d.polygon([(x1 + 12, y0 + 6), (x1 + 42, y0 + 16), (x1 + 42, y1 - 16), (x1 + 12, y1 - 4)], fill=WOOD[0])
    # floor: the kitchen's warm tiles + a round rug for Mai to stand on
    d.rectangle((0, 238, W, H), fill=hx('D8B48C'))
    for x in range(0, W, 16):
        for y in range(238, H, 16): d.rectangle((x, y, x + 15, y + 15), outline=hx('C9A27C'))
    d.ellipse((92, 236, 248, 262), fill=hx('B4553A')); d.ellipse((100, 238, 240, 258), fill=hx('D06A48'))
    d.ellipse((120, 242, 220, 254), outline=hx('F2D98A'))
    # a dim wall on the right where the panel sits
    ov = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(ov); o.rectangle((300, 0, W, H), fill=(20, 27, 46, 70)); im.alpha_composite(ov)
    return im


if __name__ == '__main__':
    fix_icons()
    bg = background(); bg.save(f'{OUT}/bg_closet.png')
    for k in [()] + [(a,) for a in ACC] + list(itertools.combinations(ACC, 2)):
        dressed(k).save(f"{OUT}/mai_{'_'.join(k) or 'none'}.png")
    # preview sheet 1: background with Mai x2 standing on the rug (as in the screen)
    p = bg.copy(); m = dressed(('bag', 'slippers')); m2 = m.resize((128, 192), Image.NEAREST)
    p.alpha_composite(m2, (170 - 64, 256 - 192))
    p.resize((960, 540), Image.NEAREST).save('closet_bg_preview.png')
    # preview sheet 2: Mai with each accessory, x4
    row = Image.new('RGBA', (64 * 7 + 8 * 8, 104), hx('E2CFB2'))
    for i, k in enumerate([()] + [(a,) for a in ACC]):
        row.alpha_composite(dressed(k), (8 + i * 72, 4))
    row.resize((row.width * 3, row.height * 3), Image.NEAREST).save('closet_mai_preview.png')
    # preview sheet 3: new icons x5 on the navy UI tile colour
    keys = list(NEW_ICONS)
    sheet = Image.new('RGBA', (len(keys) * 16 + 4, 16), hx('151C33'))
    for i, k in enumerate(keys): sheet.alpha_composite(icon_img(NEW_ICONS[k]), (4 + i * 16, 2))
    sheet.resize((sheet.width * 5, sheet.height * 5), Image.NEAREST).save('closet_icons_preview.png')
    print('ok', len(keys))
