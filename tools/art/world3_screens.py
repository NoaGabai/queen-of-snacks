"""World 3 - screens 2, 3, 4 (world3.py draws screen 1 and holds the shared drawing functions).
Map 2x2, laid out differently from worlds 1-2 (art-world3.md):
  s3 (NW) the boss: an open-air theatre stage with a purple velvet curtain = boss gate, Lizzy 2 in front
  s4 (NE) the chocolate-bracelet bag on an island in a tahini bend, reached over a grill plank hidden in smoke
  s1 (SW) entrance (world3.py)
  s2 (SE) Shai waits at a little bus stop hidden behind a hedge of eggplant bushes
Ring: s1 -east-> s2 -north-> s4 -west-> s3, plus the short way s1 -north-> s3.
Outputs world3/s2, world3/s3, world3/s4 (same files as screen 1).
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw
from world1 import W, H, hx, R, new, outline, bag
from world3 import (field_ground, eggplant_bush, charred_eggplant, brazier, garlic, pita_lizzy, smoke_puff, shift,
                    SOIL, PATH, CHAR, EMBER, EGG, CALYX, GRILL, WOOD, TAHINI, BLOOM)

GOLD = R('FFE58A', 'E8B730', 'A07C26', '6E5214')
VELVET = R('A070C8', '6E3A96', '4A2268', '2C1240')   # curtain: eggplant-purple velvet
BOARDS = R('C89466', 'A06E44', '7A4E2E', '52321C')   # stage planks
SHELTER = R('9ED2C4', '5FA894', '3E7A6A', '26524A')  # bus-stop roof + frame (a cool note against the warm field)


# =============================================================== new objects
def bus_stop():
    """Little rural bus stop: green metal frame, corrugated roof, wooden bench, round sign with a tiny bus (no text)."""
    im = new(64, 50); d = ImageDraw.Draw(im)
    for x in (6, 50): d.rectangle((x, 12, x + 2, 46), fill=SHELTER[2]); d.line((x, 12, x, 46), fill=SHELTER[1])   # posts
    d.rectangle((8, 16, 50, 36), fill=SHELTER[3])                                                                  # back panel
    d.rectangle((9, 17, 49, 35), fill=hx('2E5C54')); d.line((10, 18, 30, 18), fill=SHELTER[1])
    d.polygon([(2, 8), (58, 8), (56, 15), (4, 15)], fill=SHELTER[1])                                              # roof
    for x in range(4, 57, 3): d.line((x, 8, x, 15), fill=SHELTER[0] if x % 2 else SHELTER[2])
    d.line((2, 8, 58, 8), fill=SHELTER[0]); d.line((4, 15, 56, 15), fill=SHELTER[3])
    d.rectangle((12, 34, 46, 37), fill=WOOD[1]); d.line((12, 34, 46, 34), fill=WOOD[0]); d.rectangle((12, 38, 46, 39), fill=WOOD[3])  # bench
    for x in (14, 44): d.line((x, 39, x, 45), fill=WOOD[3])
    # sign pole with a round sign: a tiny bus pictogram
    d.rectangle((57, 14, 58, 46), fill=GRILL[2])
    d.ellipse((52, 1, 63, 12), fill=hx('F2E8D5')); d.ellipse((53, 2, 62, 11), fill=hx('3A86C8'))
    d.rectangle((55, 4, 60, 8), fill=hx('FFFFFF')); d.line((55, 6, 60, 6), fill=hx('3A86C8')); d.point((56, 9), hx('FFFFFF')); d.point((59, 9), hx('FFFFFF'))
    return outline(im)


def stage():
    """Open-air theatre stage for the eggplant boss: plank platform, closed purple velvet curtain, scalloped valance,
    gold eggplant crest, footlights. 196x116."""
    w, h = 196, 116; im = new(w, h); d = ImageDraw.Draw(im)
    # back frame (proscenium) posts
    for x in (6, w - 18): d.rectangle((x, 6, x + 11, h - 30), fill=BOARDS[2]); d.line((x, 6, x, h - 30), fill=BOARDS[1]); d.line((x + 11, 6, x + 11, h - 30), fill=BOARDS[3])
    # curtains: vertical folds, each fold = lit stripe + base + shadow
    cx0, cx1, cy0, cy1 = 18, w - 18, 14, h - 30
    for x in range(cx0, cx1):
        k = (x - cx0) % 10; c = VELVET[0] if k in (2, 3) else VELVET[1] if k < 7 else VELVET[2]
        d.line((x, cy0, x, cy1), fill=c)
    mid = (cx0 + cx1) // 2
    d.line((mid, cy0, mid, cy1), fill=VELVET[3]); d.line((mid + 1, cy0, mid + 1, cy1), fill=VELVET[3])   # the split where it opens
    for x in range(cx0, cx1, 2): d.point((x, cy1), VELVET[3])
    # tie-backs with gold tassels
    for tx in (cx0 + 14, cx1 - 16):
        d.line((tx - 6, 52, tx + 6, 54), fill=GOLD[1]); d.ellipse((tx - 2, 52, tx + 2, 57), fill=GOLD[1]); d.line((tx, 57, tx, 63), fill=GOLD[2])
    # valance with scallops
    d.rectangle((6, 2, w - 7, 14), fill=VELVET[2]); d.line((6, 2, w - 7, 2), fill=VELVET[1])
    for x in range(10, w - 10, 14):
        d.pieslice((x - 2, 6, x + 14, 22), 0, 180, fill=VELVET[2]); d.arc((x - 2, 6, x + 14, 22), 0, 180, fill=GOLD[2])
        d.ellipse((x + 4, 19, x + 8, 23), fill=GOLD[1])
    d.line((6, 13, w - 7, 13), fill=GOLD[1])
    # gold eggplant crest
    ex = w // 2; d.ellipse((ex - 12, -1, ex + 12, 17), fill=GOLD[2]); d.ellipse((ex - 10, 0, ex + 10, 15), fill=GOLD[1])
    d.ellipse((ex - 5, 4, ex + 5, 14), fill=EGG[1]); d.ellipse((ex - 3, 2, ex + 2, 8), fill=EGG[1]); d.point((ex - 3, 7), EGG[0])
    d.polygon([(ex - 3, 3), (ex, 0), (ex + 3, 3), (ex, 5)], fill=CALYX[1])
    # the stage is a giant mangal: a bed of glowing coals under a grill grate, on a soot-black metal box
    rnd = random.Random(7); top, front = h - 30, h - 18
    d.rectangle((0, top, w - 1, front), fill=CHAR[2])
    for _ in range(520):
        x, y = rnd.randint(1, w - 2), rnd.randint(top + 1, front - 1)
        d.point((x, y), rnd.choice((EMBER[1], EMBER[2], EMBER[2], EMBER[3], EMBER[3], CHAR[1], CHAR[1])))
    for _ in range(70):
        x, y = rnd.randint(2, w - 3), rnd.randint(top + 2, front - 2)
        d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=rnd.choice((EMBER[1], EMBER[2], CHAR[1]))); d.point((x, y - 1), EMBER[0]) if rnd.random() < .3 else None
    for y in range(top + 1, front, 3): d.line((0, y, w - 1, y), fill=GRILL[1]); d.line((0, y - 1, w - 1, y - 1), fill=GRILL[0]) if (y - top) % 6 == 1 else None
    for x in range(4, w, 16): d.line((x, top, x, front), fill=GRILL[2])
    d.line((0, top, w - 1, top), fill=GRILL[0]); d.line((0, front, w - 1, front), fill=GRILL[3])
    d.rectangle((0, front + 1, w - 1, h - 1), fill=GRILL[3])
    for x in range(0, w, 24): d.line((x, front + 1, x, h - 2), fill=GRILL[2])
    for x in range(8, w - 12, 24):                                     # vents glowing from inside
        d.rectangle((x, front + 6, x + 10, front + 9), fill=EMBER[2]); d.line((x, front + 6, x + 10, front + 6), fill=EMBER[1])
    d.line((0, front + 1, w - 1, front + 1), fill=GRILL[1]); d.line((0, h - 1, w - 1, h - 1), fill=hx('1A1820'))
    # heat glow climbing up the bottom of the curtain
    gl = new(w, h); gd = ImageDraw.Draw(gl)
    for k in range(10): gd.line((cx0, cy1 - k, cx1, cy1 - k), fill=(255, 120, 40, 120 - k * 12))
    im = Image.alpha_composite(im, gl); d = ImageDraw.Draw(im)
    return outline(im)


def fan(flip=False, seed=0):
    """A giant woven mangal fan (נפנף): straw paddle with a red rim, stuck in the ground by its handle."""
    STRAW = R('F6DC96', 'DDB560', 'B08638', '7A5820')
    im = new(36, 64); d = ImageDraw.Draw(im)
    d.rectangle((16, 34, 19, 62), fill=WOOD[2]); d.line((16, 34, 16, 62), fill=WOOD[1])            # handle
    d.rounded_rectangle((3, 2, 32, 38), 7, fill=hx('C8382A'))                                       # red rim
    d.rounded_rectangle((5, 4, 30, 36), 6, fill=STRAW[1])
    for y in range(5, 36):                                                                          # basket weave
        for x in range(6, 30):
            if ((x // 3) + (y // 3)) % 2 == 0: d.point((x, y), STRAW[0] if (x + y) % 3 else STRAW[1])
            elif (x + y) % 4 == 0: d.point((x, y), STRAW[2])
    d.line((6, 36, 30, 36), fill=STRAW[3]); d.line((30, 6, 30, 35), fill=STRAW[2])
    d.rectangle((14, 32, 21, 37), fill=hx('8E241A'))                                                # binding where the handle meets
    d.ellipse((8, 58, 28, 64), fill=CHAR[1])
    for x in (12, 18, 24): d.point((x, 60), EMBER[2])
    im = im.rotate(-9 if not flip else 9, resample=Image.NEAREST, expand=False, center=(18, 62))
    return outline(im)


def spotlight(flip=False):
    """A theatre spotlight on a tall stand, aimed at the stage."""
    im = new(22, 60); d = ImageDraw.Draw(im)
    d.line((11, 18, 11, 56), fill=GRILL[3]); d.line((12, 18, 12, 56), fill=GRILL[2])
    for dx in (-6, 6): d.line((11, 54, 11 + dx, 59), fill=GRILL[3])
    d.polygon([(3, 6), (15, 2), (19, 14), (7, 18)], fill=GRILL[2]); d.polygon([(4, 7), (14, 3), (16, 8), (6, 12)], fill=GRILL[1])
    d.ellipse((13, 3, 21, 15), fill=hx('FFE69A')); d.ellipse((15, 5, 19, 11), fill=hx('FFFFFF'))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return outline(im)


def light_pool(g, cx, cy, rx, ry, a=46):
    pool = new(); pd = ImageDraw.Draw(pool)
    for k in range(4):
        f = 1 - k * .22; pd.ellipse((cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f), fill=(255, 226, 150, int(a * (k + 1) / 4)))
    return Image.alpha_composite(g, pool)


def flower_bits(g, pts):
    d = ImageDraw.Draw(g)
    for x, y in pts:
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)): d.point((x + dx, y + dy), hx('FFFFFF'))
        d.point((x, y), BLOOM[2])


# =============================================================== build helpers
class Screen:
    def __init__(self, sid): self.sid = sid; self.objs = []; self.out = f'world3/{sid}'; os.makedirs(self.out, exist_ok=True)

    def add(self, oid, img, fx, fy, block=None):
        self.objs.append(dict(id=oid, img=img, x=int(fx - img.width / 2), y=int(fy - img.height), foot=fy, block=block))

    def bush(self, oid, x, fy, h, seed, fruits=2, flowers=2, block=True):
        img = eggplant_bush(h, seed=seed, fruits=fruits, flowers=flowers)
        self.add(oid, img, x, fy, block=(x - img.width * .2, fy - 9, x + img.width * .2, fy + 2) if block else None)

    def save(self, g, walk, layout, extra_items=(), fogs=()):
        g.save(f'{self.out}/ground.png'); Image.fromarray((walk * 255).astype(np.uint8)).save(f'{self.out}/walk.png')
        objs = []
        for o in self.objs:
            o['img'].save(f"{self.out}/obj_{o['id']}.png")
            objs.append(dict(id=o['id'], x=o['x'], y=o['y'], foot=o['foot'], w=o['img'].width, h=o['img'].height,
                             block=[round(v) for v in o['block']] if o['block'] else None))
        for k, img in fogs: img.save(f'{self.out}/{k}.png')
        layout = dict(size=[W, H], objects=objs, **layout)
        json.dump(layout, open(f'{self.out}/layout.json', 'w'), indent=1)
        prev = g.copy(); mai = Image.open('kitchen/mai_walk.png').crop((0, 0, 24, 36))
        items = [(o['foot'], o['img'], o['x'], o['y']) for o in self.objs] + list(extra_items)
        st = layout['start']; items.append((st['y'], mai, st['x'] - 12, st['y'] - 36))
        for foot, img, x, y in sorted(items, key=lambda t: t[0]):
            sh = new(); ImageDraw.Draw(sh).ellipse((x + img.width * .2, foot - 3, x + img.width * .8, foot + 1), fill=(42, 22, 34, 55))
            prev = Image.alpha_composite(prev, sh); prev.alpha_composite(img, (int(x), int(y)))
        for fid, (fx, fy, fw, fh, al) in (layout.get('fogbanks') or {}).items():
            f = np.array(Image.open(f'{self.out}/{fid}.png')); f[:, :, 3] = (f[:, :, 3] * al).astype(np.uint8); prev.alpha_composite(Image.fromarray(f), (fx, fy))
        prev.save(f'{self.out}/preview.png'); prev.resize((W * 3, H * 3), Image.NEAREST).save(f'w3_{self.sid}_x3.png')
        wm = Image.fromarray((walk * 255).astype(np.uint8)).convert('RGBA'); wm.putalpha(80)
        chk = g.copy(); chk.alpha_composite(wm); chk.resize((W * 2, H * 2), Image.NEAREST).save(f'w3_{self.sid}_walk.png')


def wall(walk, *rects):
    for x0, y0, x1, y1 in rects: walk[max(0, y0):y1, max(0, x0):x1] = False


def ember_points(burnt, n, seed):
    rq = random.Random(seed); m = burnt & shift(burnt, 3, 0) & shift(burnt, -3, 0) & shift(burnt, 0, 4) & shift(burnt, 0, -4)
    ey, ex = np.nonzero(m); return [[int(ex[i]), int(ey[i])] for i in rq.sample(range(len(ex)), min(n, len(ex)))]


# =============================================================== SCREEN 2 - rows of eggplants, Shai's hidden bus stop (SE)
def s2():
    S = Screen('s2')
    MAIN = [(-20, 204), (70, 206), (170, 194), (250, 168), (296, 120), (302, 50), (300, -20)]
    SIDE = [(250, 170), (318, 196), (364, 226), (398, 240), (430, 236)]          # side path -> hedge gap -> bus stop
    POCKET = [(424, 236), (450, 226)]
    g, walk, M = field_ground([(MAIN, 17), (SIDE, 9), (POCKET, 12)], None, (), [(120, 120, 24, 11), (200, 250, 20, 9), (380, 120, 16, 8)],
                              paws=((330, 202), (342, 210), (354, 218), (366, 226), (378, 232), (392, 238), (404, 240)), seed=41, glow_from=(-160, 0))
    flower_bits(g, ((396, 230), (404, 248), (392, 250), (408, 228)))
    # the hedge: a wall of eggplant bushes closing the south-east corner, with one gap at y 232-246
    wall(walk, (398, 150, 412, 228), (398, 250, 412, 270), (398, 150, 480, 166))
    for i, (x, fy, h) in enumerate(((412, 166, 70), (448, 162, 64), (476, 168, 58), (404, 196, 62), (404, 226, 50), (404, 274, 52))):
        S.bush(f'hedge{i}', x, fy, h, seed=200 + i, fruits=1 + i % 2, flowers=1, block=False)
    # field rows (planted crops) on the open ground + scenery
    for i, (x, fy, h, fr) in enumerate(((40, 118, 96, 3), (130, 84, 80, 2), (210, 108, 72, 2), (380, 90, 108, 3), (460, 70, 92, 2),
                                         (70, 272, 84, 2), (290, 272, 76, 2), (180, 168, 54, 1))):
        S.bush(f'bush{i}', x, fy, h, seed=120 + i, fruits=fr)
    S.add('brazier0', brazier(5), 230, 222, block=(214, 212, 246, 222))
    S.add('garlic0', garlic(18, 7), 350, 172, block=(342, 166, 358, 172)); S.add('garlic1', garlic(13, 8), 362, 176)
    S.add('busstop', bus_stop(), 440, 214, block=(414, 194, 470, 214))
    from world3 import dead_plant, coal_pile
    for i, (x, fy, h) in enumerate(((120, 130, 50), (330, 120, 46), (200, 254, 42))):
        S.add(f'dead{i}', dead_plant(h, 10 + i), x, fy, block=(x - 6, fy - 4, x + 6, fy + 2))
    for i, (x, fy) in enumerate(((60, 230), (150, 160), (360, 252))): S.add(f'coals{i}', coal_pile(14, 20 + i), x, fy)
    eggs = ember_points(M['burnt'], 50, 2)
    layout = dict(veggies=[dict(kind='zucchini', x=120, foot=206, range=[92, 196, 160, 214]), dict(kind='pepper', x=282, foot=136, range=[272, 126, 294, 146])], braziers=[[230, 208]], bags={}, embers=eggs, burns=M['burns'],
                  shai=dict(x=434, foot=209, top=209 - 31, at=[434, 230], hear=[300, 180, 400, 250]),
                  paw_prints=[324, 196, 410, 244], gap=[396, 226, 414, 252],
                  start=dict(x=12, y=204))
    shai = Image.open('kitchen/friend_shai.png')
    S.save(g, walk, layout, extra_items=[(215, shai, 434 - 12, 209 - 31)])


# =============================================================== SCREEN 4 - the tahini bend and the bracelet island (NE)
def s4():
    S = Screen('s4')
    MAIN = [(300, 290), (300, 228), (262, 180), (180, 150), (80, 144), (-20, 142)]
    SPUR = [(300, 200), (330, 150), (344, 106), (352, 84)]                        # faint side path toward the smoke
    RIVER = ([(318, -20), (330, 40), (370, 92), (430, 118), (500, 126)], 13)
    PLANK = (342, 46, 364, 94, 'v')                                                # grill plank hidden in the smoke
    g, walk, M = field_ground([(MAIN, 17), (SPUR, 8)], RIVER, [PLANK], [(140, 220, 26, 11), (420, 214, 20, 9), (60, 60, 16, 8)],
                              paws=((338, 120), (344, 108), (350, 96), (352, 84), (356, 72), (360, 60)), seed=47, glow_from=(-200, -60))
    g = light_pool(g, 432, 52, 40, 22, 30)                                         # a soft warm glow over the island
    for i, (x, fy, h, fr) in enumerate(((60, 112, 100, 3), (170, 104, 86, 2), (250, 84, 78, 2), (440, 240, 110, 3), (360, 272, 90, 2),
                                         (40, 260, 86, 2), (210, 270, 70, 1))):
        S.bush(f'bush{i}', x, fy, h, seed=160 + i, fruits=fr)
    # the island in the bend is ringed by short bushes; the bag waits in the middle
    for i, (x, fy, h) in enumerate(((398, 30, 52), (468, 40, 56), (470, 96, 50), (410, 90, 44))):
        S.bush(f'ring{i}', x, fy, h, seed=230 + i, fruits=1, flowers=1)
    S.add('brazier0', brazier(9), 120, 196, block=(104, 186, 136, 196))
    S.add('garlic0', garlic(16, 11), 236, 214, block=(228, 208, 244, 214))
    from world3 import dead_plant, coal_pile
    for i, (x, fy, h) in enumerate(((140, 236, 50), (420, 210, 46), (60, 70, 44))):
        S.add(f'dead{i}', dead_plant(h, 20 + i), x, fy, block=(x - 6, fy - 4, x + 6, fy + 2))
    for i, (x, fy) in enumerate(((250, 120), (190, 200), (90, 180))): S.add(f'coals{i}', coal_pile(14, 30 + i), x, fy)
    eggs = ember_points(M['burnt'], 50, 3)
    sm = smoke_puff(110, 70, 21)
    layout = dict(veggies=[dict(kind='zucchini', x=200, foot=153, range=[168, 144, 232, 160]), dict(kind='pepper', x=297, foot=216, range=[288, 206, 308, 226])], braziers=[[120, 182]], embers=eggs, burns=M['burns'],
                  bags={'bracelet': dict(x=436, foot=62, at=[436, 74])},
                  fogbanks={'fogA': [306, 30, 110, 70, .62]}, paw_prints=[332, 54, 366, 124],
                  start=dict(x=300, y=256))
    S.save(g, walk, layout, extra_items=[(62, bag('F29CC0', 'C86E96', 'heart'), 436 - 7, 62 - 17)], fogs=[('fogA', sm)])


# =============================================================== SCREEN 3 - the eggplant's theatre (NW, boss)
def s3():
    S = Screen('s3')
    SOUTH = [(300, 290), (296, 226), (282, 184), (252, 150)]
    EAST = [(500, 142), (420, 146), (340, 156), (280, 160)]
    PLAZA = [(180, 144), (240, 140), (300, 144)]
    g, walk, M = field_ground([(SOUTH, 17), (EAST, 17), (PLAZA, 26)], None, (), [(400, 226, 22, 10), (70, 214, 18, 8), (450, 40, 14, 7)],
                              paws=(), seed=53, glow_from=(-120, 200))
    g = light_pool(g, 222, 130, 46, 14, 44); g = light_pool(g, 270, 132, 40, 12, 40)    # coal glow spilling onto the plaza
    S.add('stage', stage(), 240, 124, block=(142, 98, 338, 124))
    wall(walk, (142, 0, 338, 124))
    S.add('spot0', spotlight(flip=True), 392, 150, block=(386, 144, 398, 150))
    S.add('spot1', spotlight(), 92, 156, block=(86, 150, 98, 156))
    S.add('fan0', fan(), 128, 140, block=(118, 134, 138, 140))
    S.add('fan1', fan(flip=True), 352, 140, block=(342, 134, 362, 140))
    from world3 import dead_plant, coal_pile
    for i, (x, fy, h) in enumerate(((330, 210, 48), (110, 214, 44), (420, 186, 52))):
        S.add(f'dead{i}', dead_plant(h, 30 + i), x, fy, block=(x - 6, fy - 4, x + 6, fy + 2))
    for i, (x, fy) in enumerate(((150, 156), (330, 152), (270, 214))): S.add(f'coals{i}', coal_pile(16, 40 + i), x, fy)
    S.add('lizzypita', pita_lizzy(), 196, 190, block=(178, 180, 214, 190))
    for i, (x, fy, h, fr) in enumerate(((410, 100, 104, 3), (474, 70, 84, 2), (56, 116, 98, 3), (440, 262, 100, 3),
                                         (370, 272, 70, 2), (60, 272, 90, 2), (150, 262, 76, 2), (20, 200, 60, 1))):
        S.bush(f'bush{i}', x, fy, h, seed=180 + i, fruits=fr)
    S.add('charred', charred_eggplant(60), 236, 252, block=(208, 238, 264, 252))
    eggs = ember_points(M['burnt'], 40, 4)
    rs = random.Random(9); eggs += [[rs.randint(144, 336), rs.randint(95, 104)] for _ in range(60)]   # coals on the stage
    layout = dict(veggies=[dict(kind='pepper', x=276, foot=166, range=[256, 158, 300, 172])], braziers=[], bags={}, embers=eggs, burns=M['burns'], fans=['fan0', 'fan1'],
                  lizzy=dict(x=196, foot=190, at=[196, 204]),
                  gate=[210, 34, 270, 124], gate_at=[240, 140],
                  start=dict(x=300, y=256))
    S.save(g, walk, layout)


if __name__ == '__main__':
    s2(); s3(); s4(); print('ok')
