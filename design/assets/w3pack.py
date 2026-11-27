"""Pack world 3 (4 screens) into one HTML prototype: world3_screen.html + icons -> world3.html.
Run after world3.py, world3_screens.py and friends_map.py (kitchen/friend_shai.png).
Usage: python3 w3pack.py [icons.js]   (defaults to icons.js, falls back to icons_min.js)"""
import json, base64, io, os, sys
from PIL import Image
from world1 import bag


def uri(src):
    b = io.BytesIO(); (src if isinstance(src, Image.Image) else Image.open(src)).save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


out = {'screens': {}}
for sid, d in (('s1', 'world3'), ('s2', 'world3/s2'), ('s3', 'world3/s3'), ('s4', 'world3/s4')):
    L = json.load(open(f'{d}/layout.json'))
    out['screens'][sid] = {'ground': uri(f'{d}/ground.png'), 'walkmask': uri(f'{d}/walk.png'), 'layout': L,
                           'objs': {o['id']: uri(f"{d}/obj_{o['id']}.png") for o in L['objects']},
                           'fogs': {k: uri(f'{d}/{k}.png') for k in (L.get('fogbanks') or {})}}
for k in ('bag_move', 'bag_coin', 'smoke', 'veg_zucchini_map', 'veg_pepper_map', 'veg_zucchini', 'veg_pepper'): out[k] = uri(f'world3/{k}.png')
out['bag_bracelet'] = uri(bag('F29CC0', 'C86E96', 'heart'))
out['walk'] = uri('kitchen/mai_walk.png'); out['shai'] = uri('kitchen/friend_shai.png')
ic = sys.argv[1] if len(sys.argv) > 1 else ('icons.js' if os.path.exists('icons.js') else 'icons_min.js')
t = open('world3_screen.html').read()
open('world3.html', 'w').write(t.replace('__ICONS__', open(ic).read()).replace('__PACK__', json.dumps(out)))
print(len(json.dumps(out)) // 1024, 'KB')
