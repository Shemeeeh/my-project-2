"""Draws all ability and item icons (32x32).

    python3 art/ui/icons.py              all icons + contact sheets in art/preview/icons_*.png
    python3 art/ui/icons.py hopsa buklak only names containing one of the words, plus an 8x sheet of them
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import numpy as np                                               # noqa: E402
from PIL import Image, ImageDraw                                 # noqa: E402

import _abilities                                                # noqa: E402
import _grounds                                                  # noqa: E402
try:
    import _items                                                # noqa: E402
    ITEMS = _items.ALL
except ImportError:
    ITEMS = {}

GUI = os.path.join(HERE, '../../src/main/resources/assets/niskowoda/textures/gui')
PREV = os.path.join(HERE, '../preview')
HEROES = 'hopsa krynia kafel pomalu sirkiel zefka bolko glusza'.split()
KINDS = 'primary secondary passive a1 a2 a3 ult'.split()
HUD, SLOT = (16, 18, 28), (24, 32, 48)


def ability(name):
    hero, kind = name.rsplit('_', 1)
    return _abilities.ALL[name]().compose(_grounds.ground(hero, kind)).convert('RGB')


def item(name):
    return ITEMS[name]().compose(None)


def sheet(ims, cols, k, pad, path, bg=HUD, slot=None):
    rows = -(-len(ims) // cols)
    c = 32 * k + pad
    S = Image.new('RGB', (cols * c + pad, rows * c + pad), bg)
    d = ImageDraw.Draw(S)
    for i, im in enumerate(ims):
        if im is None:
            continue
        x, y = pad + i % cols * c, pad + i // cols * c
        if slot:
            d.rectangle((x - 1, y - 1, x + 32 * k, y + 32 * k), fill=slot, outline=(90, 88, 84))
        b = im.convert('RGBA').resize((32 * k, 32 * k), 0)
        S.paste(b, (x, y), b)
    S.save(path)
    return path


def main(words):
    done = {}
    for n in _abilities.ALL:
        if not words or any(w in n for w in words):
            done[n] = ability(n)
            p = os.path.join(GUI, 'ability', n + '.png')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            done[n].save(p, optimize=True)
    for n in ITEMS:
        if not words or any(w in n for w in words):
            done[n] = item(n)
            p = os.path.join(GUI, 'item', n + '.png')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            done[n].save(p, optimize=True)
    if words:
        out = os.environ.get('ICONS_OUT', os.path.join(PREV, 'icons_part.png'))
        print(sheet(list(done.values()), 4, 10, 12, out, slot=SLOT), len(done), 'icons')
        return
    A = [done.get('%s_%s' % (h, k)) for h in HEROES for k in KINDS]
    B = [done[n] for n in ITEMS]
    sheet(A, 7, 4, 10, PREV + '/icons_abilities_4x.png')
    sheet(A, 14, 1, 4, PREV + '/icons_abilities_1x.png')
    if B:
        sheet(B, 6, 4, 14, PREV + '/icons_items_4x.png', slot=SLOT)
        sheet(B, 12, 1, 5, PREV + '/icons_items_1x.png', slot=SLOT)
    print(len(done), 'icons')


if __name__ == '__main__':
    main(sys.argv[1:])
