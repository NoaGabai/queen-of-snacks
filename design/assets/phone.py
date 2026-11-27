"""Mai's phone (הטלפון של מאי): the drawn handset with Lizzy wallpaper + 3 app icons, the illustrated
"snack map" of the 5 worlds with pins, and the delivery scooter that brings Mai home.
Outputs (./phone/): phone.png, app_map.png, app_express.png, app_saves.png, map.png, pin_<state>_<n>.png, scooter_0/1.png
Also returns 12x12 grid icons (PHONE_ICONS) for the 7 temporary icons from the dev conversation.
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
from mai import hx as _hx3
def hx(s): return _hx3(s) + (255,)
from lizzy import lizzy

OUT = 'phone'; os.makedirs(OUT, exist_ok=True)
OL = (0x3A, 0x26, 0x18, 255)


def outline(img, col=OL):
    a = np.array(img); m = a[:, :, 3] > 0
    d = np.zeros_like(m); d[1:] |= m[:-1]; d[:-1] |= m[1:]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
    a[d & ~m] = col; return Image.fromarray(a)


# ------------------------------------------------------------------ the handset (124x228)
CASE = [hx(c) for c in ('C6A8E8', '9C78D0', '7A4FB8', '563488')]    # lilac case (UI secondary purple family)


def app_icon(kind):
    """24x24 rounded app icons."""
    im = Image.new('RGBA', (24, 24)); d = ImageDraw.Draw(im)
    if kind == 'map':
        d.rounded_rectangle((0, 0, 23, 23), 6, fill=hx('7FD3C8')); d.rounded_rectangle((0, 12, 23, 23), 6, fill=hx('4FB3A9'))
        d.polygon([(4, 6), (10, 4), (14, 6), (20, 4), (20, 18), (14, 20), (10, 18), (4, 20)], fill=hx('F6EBD0'))
        d.line((10, 4, 10, 18), fill=hx('D8C8A0')); d.line((14, 6, 14, 20), fill=hx('D8C8A0'))
        d.line((6, 15, 9, 12, 12, 13, 15, 10), fill=hx('9CC456'))
        d.ellipse((13, 5, 19, 11), fill=hx('E8445A')); d.polygon([(14, 10), (18, 10), (16, 14)], fill=hx('E8445A')); d.point((15, 7), hx('FFFFFF'))
    elif kind == 'express':
        d.rounded_rectangle((0, 0, 23, 23), 6, fill=hx('F28C38')); d.rounded_rectangle((0, 12, 23, 23), 6, fill=hx('D8702A'))
        d.ellipse((3, 14, 9, 20), fill=hx('3A2618')); d.ellipse((15, 14, 21, 20), fill=hx('3A2618'))
        d.ellipse((5, 16, 7, 18), fill=hx('C8CDD4')); d.ellipse((17, 16, 19, 18), fill=hx('C8CDD4'))
        d.polygon([(6, 15), (11, 9), (16, 9), (19, 15)], fill=hx('FFF6D6')); d.rectangle((4, 6, 10, 11), fill=hx('F29CC0'))
        d.point((7, 8), hx('FFFFFF')); d.line((15, 9, 17, 5), fill=hx('3A2618')); d.line((16, 5, 19, 5), fill=hx('3A2618'))
    else:   # saves
        d.rounded_rectangle((0, 0, 23, 23), 6, fill=hx('9C78D0')); d.rounded_rectangle((0, 12, 23, 23), 6, fill=hx('7A4FB8'))
        d.rectangle((5, 4, 18, 19), fill=hx('2E2E36')); d.rectangle((8, 4, 15, 9), fill=hx('C8CDD4')); d.rectangle((13, 5, 14, 8), fill=hx('2E2E36'))
        d.rectangle((7, 12, 16, 18), fill=hx('F2E8D5')); d.line((8, 14, 15, 14), fill=hx('C8C3B6')); d.line((8, 16, 13, 16), fill=hx('C8C3B6'))
    return im


def handset():
    W, H = 124, 228
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 16, fill=CASE[2])                  # case
    d.rounded_rectangle((1, 1, W - 3, H - 3), 15, fill=CASE[1])
    d.line((5, 14, 5, H - 18), fill=CASE[0]); d.line((W - 4, 18, W - 4, H - 16), fill=CASE[3])
    d.rounded_rectangle((5, 5, W - 6, H - 6), 12, fill=hx('16161C'))           # black bezel
    sx0, sy0, sx1, sy1 = 9, 11, W - 10, H - 12                                   # screen
    scr = Image.new('RGBA', (sx1 - sx0, sy1 - sy0)); s = ImageDraw.Draw(scr); sw, sh = scr.size
    for y in range(sh):                                                          # warm dusk wallpaper
        t = y / sh; s.line((0, y, sw, y), fill=(int(255 - 60 * t), int(214 - 70 * t), int(170 + 20 * t), 255))
    rnd = random.Random(2)
    for _ in range(14): x, y = rnd.randrange(sw), rnd.randrange(sh // 2); s.point((x, y), (255, 248, 220, 255))
    s.ellipse((-20, sh - 50, sw + 20, sh + 40), fill=hx('C86E96')); s.ellipse((-10, sh - 42, sw + 10, sh + 40), fill=hx('E890B4'))
    liz = lizzy('sit'); scr.alpha_composite(liz, ((sw - liz.width) // 2, sh - liz.height - 8))
    # status bar: signal, wifi-ish dots, battery (no text)
    for i in range(4): s.rectangle((5 + i * 3, 7 - i, 6 + i * 3, 8), fill=(58, 38, 24, 255))
    s.rectangle((sw - 16, 4, sw - 6, 8), outline=(58, 38, 24, 255)); s.rectangle((sw - 15, 5, sw - 9, 7), fill=hx('6CC86A')); s.point((sw - 5, 6), (58, 38, 24, 255))
    s.rounded_rectangle((sw // 2 - 14, 3, sw // 2 + 14, 9), 3, fill=hx('16161C'))  # camera pill
    # 3 apps in a row (labels are HTML text under them)
    for i, k in enumerate(('map', 'express', 'saves')):
        ic = outline(app_icon(k)); scr.alpha_composite(ic, (10 + i * 32, 30))
    s.rounded_rectangle((sw // 2 - 18, sh - 5, sw // 2 + 18, sh - 3), 1, fill=(255, 255, 255, 200))   # home bar
    im.alpha_composite(scr, (sx0, sy0))
    d = ImageDraw.Draw(im)
    for y in (40, 58): d.rectangle((W - 2, y, W, y + 12), fill=CASE[3])      # side buttons
    # a small sticker on the case corner: a pink heart
    for x, y in ((4, 200), (6, 200), (3, 201), (4, 201), (5, 201), (6, 201), (7, 201), (4, 202), (5, 202), (6, 202), (5, 203)):
        im.putpixel((x, y), hx('F29CC0'))
    return outline(im), (sx0, sy0, sx1, sy1)


# ------------------------------------------------------------------ the snack map (480x270)
WORLDS = [  # (x, y) of the pin foot, region colours (light, base, dark)
    (118, 196, ('CFE79A', '9CCF68', '6AAA44')),      # 1 green onion garden
    (196, 132, ('A9D2B4', '6FA48C', '497C6C')),      # 2 pickle swamp
    (298, 186, ('A68ACB', '7A5A9E', '5B3A73')),      # 3 burnt eggplant fields
    (376, 108, ('9CC6E8', '5A96C0', '2E6F95')),      # 4 sushi bay
    (300, 58,  ('7FA05A', '4E6E34', '2F4A22')),      # 5 guacamole castle
]
HOME = (52, 232)


def snack_map():
    W, H = 480, 270
    im = Image.new('RGBA', (W, H), hx('7FC6CC')); d = ImageDraw.Draw(im); rnd = random.Random(9)
    # sea with soft waves
    for _ in range(120):
        x, y = rnd.randrange(W), rnd.randrange(H); d.line((x, y, x + 5, y), fill=hx('A8DCDC')); d.line((x + 1, y + 1, x + 4, y + 1), fill=hx('68B0B8'))
    # the kingdom: one big island blob made of circles, paper-coloured
    blob = Image.new('L', (W, H)); b = ImageDraw.Draw(blob)
    for cx, cy, r in ((70, 220, 56), (130, 190, 66), (200, 140, 70), (250, 190, 60), (300, 170, 72), (370, 110, 66), (300, 70, 66), (230, 70, 46), (420, 150, 40), (160, 240, 40)):
        b.ellipse((cx - r, cy - r * .8, cx + r, cy + r * .8), fill=255)
    m = np.array(blob) > 0
    a = np.array(im)
    sh = np.zeros_like(m); sh[4:] = m[:-4]
    a[sh & ~m] = hx('5AA0A8'); a[m] = hx('F2E4C4')
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); a[edge] = hx('B8955F')
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    # sand texture + grass tufts + little round trees, kept soft so the regions and pins lead
    for _ in range(500):
        x, y = rnd.randrange(W), rnd.randrange(H)
        if m[y, x] and not edge[y, x]: d.point((x, y), hx('E2CFA6') if rnd.random() < .7 else hx('FBF2DC'))
    for _ in range(70):
        x, y = rnd.randrange(W), rnd.randrange(H)
        if m[max(0, y - 3):y + 4, max(0, x - 4):x + 5].all():
            d.line((x, y, x - 1, y - 2), fill=hx('9CC456')); d.line((x + 1, y, x + 2, y - 3), fill=hx('66923A'))
    for _ in range(16):
        x, y = rnd.randrange(W), rnd.randrange(H)
        if m[max(0, y - 8):y + 9, max(0, x - 8):x + 9].all() and all(math.hypot(x - wx, y - wy) > 52 for wx, wy, _ in WORLDS) and math.hypot(x - HOME[0], y - HOME[1]) > 26:
            d.ellipse((x - 5, y - 9, x + 5, y + 1), fill=hx('66923A')); d.ellipse((x - 4, y - 9, x + 1, y - 4), fill=hx('9CC456'))
            d.line((x, y + 1, x, y + 3), fill=hx('8C6C40')); d.ellipse((x - 5, y + 2, x + 5, y + 5), fill=hx('E2CFA6'))
    # the 5 regions, each a little vignette in its world colours
    for i, (x, y, (l, base, dk)) in enumerate(WORLDS):
        d.ellipse((x - 46, y - 26, x + 46, y + 26), fill=hx(l)); d.ellipse((x - 40, y - 20, x + 40, y + 22), fill=hx(base))
        if i == 0:   # lettuce heads + onion stalks
            for dx in (-22, 14): d.ellipse((x + dx - 10, y - 12, x + dx + 10, y + 4), fill=hx('CFE79A')); d.ellipse((x + dx - 6, y - 10, x + dx + 4, y - 2), fill=hx('EEF7C6'))
            for dx in (-4, 0, 4): d.line((x + dx, y - 22, x + dx, y - 4), fill=hx('5FA048'), width=2)
        elif i == 1:  # jars + brine pond
            d.ellipse((x - 24, y - 4, x + 6, y + 12), fill=hx('497C6C')); d.rounded_rectangle((x + 10, y - 20, x + 24, y - 2), 2, fill=hx('C9E8DE')); d.rectangle((x + 10, y - 23, x + 24, y - 19), fill=hx('E8B730'))
            d.rounded_rectangle((x + 13, y - 16, x + 17, y - 5), 2, fill=hx('8CA544'))
        elif i == 2:  # eggplants under a sunset
            for dx in (-16, 4, 22): d.ellipse((x + dx - 6, y - 14, x + dx + 6, y + 6), fill=hx('3E2452')); d.point((x + dx - 2, y - 10), hx('A68ACB')); d.line((x + dx, y - 16, x + dx, y - 12), fill=hx('5FA048'))
            d.ellipse((x - 30, y + 2, x - 20, y + 10), fill=hx('E58A3A'))
        elif i == 3:  # pier + fish
            d.rectangle((x - 30, y - 4, x - 4, y + 2), fill=hx('B29C6E'))
            for px in (-28, -18, -8): d.line((x + px, y + 2, x + px, y + 8), fill=hx('86714A'))
            d.ellipse((x + 6, y - 6, x + 22, y + 2), fill=hx('F4A582')); d.polygon([(x + 22, y - 2), (x + 28, y - 7), (x + 28, y + 3)], fill=hx('F4A582'))
        else:         # castle with gold roofs
            d.rectangle((x - 18, y - 14, x + 18, y + 6), fill=hx('2F4A22'))
            for tx in (-18, -4, 10): d.rectangle((x + tx, y - 24, x + tx + 8, y - 8), fill=hx('2F4A22')); d.polygon([(x + tx - 1, y - 24), (x + tx + 4, y - 32), (x + tx + 9, y - 24)], fill=hx('E8B730'))
            d.rectangle((x - 3, y - 4, x + 3, y + 6), fill=hx('1E2E16'))
    # dotted path: home -> 1 -> 2 -> 3 -> 4 -> 5
    pts = [HOME] + [(x, y) for x, y, _ in WORLDS]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(math.hypot(x1 - x0, y1 - y0) / 6)
        for k in range(1, n):
            t = k / n; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + math.sin(t * math.pi) * 8
            if k % 2: d.rectangle((round(x), round(y), round(x) + 1, round(y) + 1), fill=hx('8C6C40'))
    # home: mom's kitchen (little house with a heart)
    hx0, hy0 = HOME
    d.rectangle((hx0 - 12, hy0 - 16, hx0 + 12, hy0), fill=hx('F2E8D5')); d.polygon([(hx0 - 16, hy0 - 15), (hx0, hy0 - 28), (hx0 + 16, hy0 - 15)], fill=hx('C8843A'))
    d.rectangle((hx0 - 3, hy0 - 9, hx0 + 3, hy0), fill=hx('93AD82'))
    for x, y in ((-1, -22), (1, -22), (-2, -21), (-1, -21), (0, -21), (1, -21), (2, -21), (-1, -20), (0, -20), (1, -20), (0, -19)):
        d.point((hx0 + x, hy0 + y), hx('E8445A'))
    # compass rose in the corner
    cx, cy = 440, 236
    d.polygon([(cx, cy - 14), (cx + 4, cy), (cx, cy + 14), (cx - 4, cy)], fill=hx('3A2618')); d.polygon([(cx - 14, cy), (cx, cy - 4), (cx + 14, cy), (cx, cy + 4)], fill=hx('8C6C40'))
    d.polygon([(cx, cy - 14), (cx + 4, cy), (cx - 4, cy)], fill=hx('E8445A'))
    # paper edge vignette (dithered)
    ov = Image.new('RGBA', (W, H)); o = ImageDraw.Draw(ov)
    for k in range(10):
        o.rectangle((k, k, W - 1 - k, H - 1 - k), outline=(58, 38, 24, 70 - k * 7))
    im.alpha_composite(ov)
    return im


def pin(state, n):
    """16x22 map pin. state: done (gold, with check), here (red), open (red, next world), locked (grey + lock)."""
    im = Image.new('RGBA', (16, 22)); d = ImageDraw.Draw(im)
    body = {'done': ('FFE58A', 'E8B730', 'A07C26'), 'open': ('FF8A8A', 'E8445A', 'A82A3A'), 'locked': ('D8D8DC', 'A8A8B0', '76767E')}[state]
    d.ellipse((1, 1, 14, 14), fill=hx(body[1])); d.polygon([(3, 11), (12, 11), (7, 20)], fill=hx(body[1]))
    d.ellipse((3, 3, 7, 7), fill=hx(body[0])); d.line((13, 6, 12, 12), fill=hx(body[2])); d.line((8, 16, 9, 14), fill=hx(body[2]))
    d.ellipse((4, 4, 11, 11), fill=hx('FFFFFF') if state != 'locked' else hx('EDEDF0'))
    if state == 'locked':
        d.rectangle((5, 7, 10, 10), fill=hx('76767E')); d.arc((5, 4, 10, 9), 180, 360, fill=hx('76767E')); d.point((7, 8), hx('EDEDF0'))
    elif state == 'done':
        d.line((5, 7, 7, 9), fill=hx('3E8A2E')); d.line((7, 9, 10, 5), fill=hx('3E8A2E'))
    else:   # the world number in tiny pixel digits
        DIG = {1: ['010', '110', '010', '010', '111'], 2: ['110', '001', '010', '100', '111'], 3: ['110', '001', '010', '001', '110'],
               4: ['101', '101', '111', '001', '001'], 5: ['111', '100', '110', '001', '110']}[n]
        for yy, row in enumerate(DIG):
            for xx, ch in enumerate(row):
                if ch == '1': d.point((6 + xx, 5 + yy), hx('A82A3A'))
    return outline(im)


# ------------------------------------------------------------------ the delivery scooter with Mai on the back (72x50, 2 frames)
def scooter(frame=0):
    W, H = 74, 52
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    MINT = [hx(c) for c in ('C8F0E4', '8ED8C4', '5AB0A0', '3A8478')]
    # wheels
    for wx in (14, 56):
        d.ellipse((wx - 8, 36, wx + 8, 51), fill=hx('2E2E36')); d.ellipse((wx - 4, 40, wx + 4, 47), fill=hx('C8CDD4'))
        a = frame * math.pi / 4
        d.line((wx + 4 * math.cos(a), 43 + 3 * math.sin(a), wx - 4 * math.cos(a), 43 - 3 * math.sin(a)), fill=hx('6E7A8A'))
    # body: retro scooter shell
    d.polygon([(4, 40), (8, 30), (26, 28), (36, 36), (50, 36), (54, 26), (60, 24), (66, 34), (68, 42), (4, 42)], fill=MINT[1])
    d.polygon([(8, 30), (26, 28), (30, 31), (10, 33)], fill=MINT[0]); d.line((4, 42, 68, 42), fill=MINT[3])
    d.line((60, 24, 58, 8), fill=hx('6E7A8A'), width=2); d.line((54, 8, 64, 8), fill=hx('3A2618'), width=2)   # handlebar
    d.ellipse((62, 26, 68, 31), fill=hx('FFF6C8'))                                                         # headlight
    # delivery box on the back with a pink heart (no brand)
    d.rectangle((2, 12, 18, 28), fill=hx('F28C38')); d.rectangle((2, 12, 18, 15), fill=hx('F6A85E')); d.line((18, 12, 18, 28), fill=hx('C8702A'))
    for x, y in ((8, 19), (11, 19), (7, 20), (8, 20), (9, 20), (10, 20), (11, 20), (12, 20), (8, 21), (9, 21), (10, 21), (11, 21), (9, 22), (10, 22)):
        d.point((x, y), hx('FFFFFF'))
    # courier (helmet, orange jacket), leaning forward
    d.polygon([(40, 18), (50, 16), (54, 26), (44, 30), (38, 28)], fill=hx('F28C38')); d.line((50, 18, 58, 10), fill=hx('F28C38'), width=3)
    d.ellipse((42, 4, 54, 16), fill=hx('2E2E36')); d.rectangle((49, 8, 54, 12), fill=hx('9CC6F0')); d.point((45, 6), hx('6E707A'))
    d.line((42, 30, 46, 36), fill=hx('3A3A42'), width=3)
    # Mai behind, hugging the courier, hair flying back, glasses on her head
    d.polygon([(24, 16), (38, 16), (40, 30), (26, 30)], fill=hx('60626C')); d.rectangle((24, 22, 28, 28), fill=hx('D6CCBA'))
    d.line((36, 20, 44, 22), fill=hx('D6CCBA'), width=3); d.ellipse((42, 20, 46, 24), fill=hx('EDBB8E'))
    d.ellipse((26, 4, 38, 17), fill=hx('EDBB8E'))
    d.polygon([(25, 4), (38, 3), (39, 8), (28, 9), (20, 14 + frame), (14, 12 + frame), (22, 6)], fill=hx('94603A'))
    d.line((16, 12 + frame, 22, 9), fill=hx('D9A86E'))
    d.rectangle((29, 3, 37, 5), fill=hx('3A3A40'))
    d.point((34, 10), hx('5A3A22')); d.point((36, 10), hx('5A3A22')); d.line((33, 14, 36, 14), fill=hx('C46A62'))
    d.line((28, 30, 30, 37), fill=hx('A0A2A7'), width=3); d.rectangle((28, 36, 33, 38), fill=hx('F2F0E8'))
    img = outline(im)
    e = ImageDraw.Draw(img)   # exhaust puff
    r = 3 + frame
    e.ellipse((-2 - frame, 38 - r, 4 - frame + r, 38 + r), fill=(255, 255, 255, 150))
    return img


# ------------------------------------------------------------------ 12x12 icons for the 7 temporary dev icons (+ heart 8x8)
PHONE_ICONS = {
  'disk':    ['.oooooooooo.', '.oDDSSSSDDo.', '.oDDSSDSDDo.', '.oDDSSSSDDo.', '.oDDDDDDDDo.', '.oDeeeeeeDo.',
              '.oDewwwweDo.', '.oDeeeeeeDo.', '.oDewwweeDo.', '.oDeeeeeeDo.', '.oooooooooo.', '............'],
  'copy':    ['.ooooooo....', '.oeeeeeo....', '.oeooooooo..', '.oeoeeeeeo..', '.oeoewwweo..', '.oeoeeeeeo..',
              '.oooewwweo..', '...oeeeeeo..', '...oewweeo..', '...oeeeeeo..', '...ooooooo..', '............'],
  'open':    ['............', '.oooo.......', '.oCCCooooo..', '.oCCCCCCCo..', '.oCooooooooo', '.oCoVVVVVVVo',
              '.ooVVVVVVVo.', '.oVVVVVVVVo.', '.oVVVVVVVo..', '.ooooooooo..', '............', '............'],
  'trash':   ['....oooo....', '..oooooooo..', '..oSSSSSSo..', '..oooooooo..', '...oLSLSo...', '...oLSLSo...',
              '...oLSLSo...', '...oLSLSo...', '...oLSLSo...', '...oLSLSo...', '...oooooo...', '............'],
  'map':     ['............', '.ooooooooooo', 'oVVVoCCCoVVo', 'oVNVoCCCoVVo', 'oVNNoCRCoVVo', 'oVVNoCRRoNVo',
              'oVVVoCCRoNNo', 'oVVVoCCCoVNo', 'oVVVoCCCoVVo', '.ooooooooooo', '............', '............'],
  'scooter': ['............', '........oo..', '.......oSo..', '.oooo..oSo..', '.oOOo..oo...', '.oOOooooooo.',
              'oooooOOOOOOo', 'oOOOOOOOOOOo', '.oooooooooo.', 'oDo....oDo..', 'oDo....oDo..', '.o......o...'],
  'heart':   ['.oo..oo.', 'oRRooRRo', 'oRWRRRRo', 'oRRRRRro', '.oRRRro.', '..oRro..', '...oo...', '........'],
}


if __name__ == '__main__':
    ph, screen = handset(); ph.save(f'{OUT}/phone.png')
    for k in ('map', 'express', 'saves'): outline(app_icon(k)).save(f'{OUT}/app_{k}.png')
    mp = snack_map(); mp.save(f'{OUT}/map.png')
    for n in range(1, 6):
        for st in ('done', 'open', 'locked'): pin(st, n).save(f'{OUT}/pin_{st}_{n}.png')
    for f in (0, 1): scooter(f).save(f'{OUT}/scooter_{f}.png')
    # preview sheet: map with pins (after world 2: 1-2 done, 3 open, 4-5 locked) + phone + scooter
    prev = mp.copy()
    for n, (x, y, _) in enumerate(WORLDS, 1):
        st = 'done' if n <= 2 else 'open' if n == 3 else 'locked'; p = Image.open(f'{OUT}/pin_{st}_{n}.png'); prev.alpha_composite(p, (x - 8, y - 22))
    sheet = Image.new('RGBA', (480 + 140, 270), hx('141B2E')); sheet.alpha_composite(prev, (0, 0)); sheet.alpha_composite(ph, (488, 4))
    sheet.alpha_composite(scooter(0), (20, 190))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('phone_preview.png')
    print('ok', ph.size, screen)
