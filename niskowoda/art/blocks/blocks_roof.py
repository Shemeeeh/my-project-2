"""Glazed beaver-tail roof tiles in dark plum and dark teal."""
from blocks_lib import *

TILE = '''
44444443
45544433
45444433
44444432
.444332.
..3332..'''
#        per variant: tone of the free tiles: rows 0 and 2 hold two whole tiles, row 1 one whole tile; the tiles that
#        reach over the border (row 1 right, all of row 3) keep the base tone
TONES = [(0, .5, 0, -.5, 0), (.5, 0, .5, 0, -.5), (0, -.5, -.5, .5, 0), (-.5, 0, 0, 0, .5)]
DROP = [[(0, 0), (2, 1)], [(1, 0)], [(2, 0), (0, 1)], [(1, 0), (2, 1)]]                         # tiles with a drop of sky


def roof(mat, sheen, v):
    big = Canvas(mat, 1, 16, 32); big.soft = True                                              # one row above laps in
    a = art(TILE)
    for r in range(6, -2, -1):
        for i in (0, 1):
            x, y, q = 8 * i + (4 if r % 2 else 0), 8 + 4 * r, r % 4
            t = {(0, 0): 0, (0, 1): 1, (1, 0): 2, (2, 0): 3, (2, 1): 4}.get((q, i))
            t = TONES[v][t] if t is not None else 0
            for jj, row in enumerate(a):
                for ii, ch in enumerate(row):
                    if ch != '.': big.px(x + ii, y + jj, int(ch) - .5 + t, mat)
            for ii, jj in ((0, 4), (7, 4), (1, 5), (6, 5), (2, 6), (3, 6), (4, 6), (5, 6)): big.px(x + ii, y + jj, .6, mat)
            big.px(x + 2, y + 1, 5 + t, mat)
            if (q, i) in DROP[v]:
                for dx, dy, l in ((2, 2, 5), (3, 1, 5), (2, 1, 6), (2, 3, 4)): big.px(x + dx, y + dy, l, sheen)
    return big.crop(0, 8)


def build(S):
    n = lambda i: f'_{i}' if i else ''
    S.cur = 'roof'
    for k, mat, sheen, pl, en in (('plum', 'plum', 'glaze', 'śliwkowa', 'Plum'), ('teal', 'glaze', 'glaze', 'morska', 'Teal')):
        t = [S.texture(f'roof_{k}' + n(i), roof(mat, sheen, i)) for i in range(4)]
        kw = dict(sound='deepslate_tiles')
        full = S.cube(f'roof_{k}', f'Dachówka {pl}', f'{en} Roof Tiles', t, **kw)
        S.stairs(f'roof_{k}_stairs', f'Schody z dachówki ({pl})', f'{en} Roof Tile Stairs', t[:3], **kw)
        S.slab(f'roof_{k}_slab', f'Płyta z dachówki ({pl})', f'{en} Roof Tile Slab', t, full, **kw)
