"""Build w3sprites.js for the battle screen: window.W3SPR = {zucchini, pepper, boss_eggplant_1/2, bg_field, bg_stage}.
Run after veggies_w3.py and boss_eggplant.py. battle_screen.html loads it next to w2sprites.js."""
import base64, io, json
from PIL import Image


def uri(p):
    b = io.BytesIO(); Image.open(p).save(b, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


W = 'world3/'
spr = {'zucchini': uri(W + 'veg_zucchini.png'), 'pepper': uri(W + 'veg_pepper.png'),
       'boss_eggplant_1': uri(W + 'boss_eggplant_1.png'), 'boss_eggplant_2': uri(W + 'boss_eggplant_2.png'),
       'bg_field': uri(W + 'bg_field.png'), 'bg_stage': uri(W + 'bg_stage.png')}
open('w3sprites.js', 'w').write('/* World 3 battle sprites (boss_eggplant.py, veggies_w3.py) */\nwindow.W3SPR = ' + json.dumps(spr) + ';\n')
print('ok')
