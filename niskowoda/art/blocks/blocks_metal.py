"""Bronze, and the same castings after a few hundred years of salt water."""
from blocks_lib import *


def rivet(c, x, y, mat):
    c.px(x, y, 5.5, mat); c.px(x + 1, y, 4, mat); c.px(x, y + 1, 4, mat); c.px(x + 1, y + 1, 2, mat)
    c.add(x + 2, y + 1, -.5); c.add(x + 1, y + 2, -.5); c.add(x, y + 2, -.5)


def weather(c, old, v, key):
    """bronze: green collects under edges and rivets; verdigris: metal shows on worn arrises, pale salt runs down"""
    if old:
        for x, y, n in ([(3, 4, 6), (13, 5, 4)], [(12, 4, 7), (6, 1, 3)], [(4, 4, 4), (8, 1, 6)])[v]:
            for k in range(n): c.add(x, y + k, .5 if k else 1)
        for x, y in ([(0, 0), (1, 0), (2, 0), (0, 1)], [(14, 0), (13, 0), (12, 0)], [(0, 9), (0, 10), (0, 11)])[v]: c.px(x, y, 4.5 if y == 0 else 4, 'bronze')
    else:
        for x, y, l in ([(1, 14, 4), (2, 14, 3), (3, 14, 3), (1, 13, 3), (4, 15, 2), (5, 15, 2)], [(14, 14, 3), (13, 14, 3), (14, 13, 4), (14, 12, 3), (12, 15, 2)],
                        [(7, 15, 2), (8, 15, 2), (8, 14, 3), (9, 14, 4), (10, 14, 3), (11, 15, 2)])[v]: c.px(x, y, l, 'verdi')


def plate(old, v):
    mat = 'verdi' if old else 'bronze'
    c = Canvas(mat, 3.5); c.soft = True
    for y in range(16):
        for x in range(16):
            k = (x + y + v * 6) % 32
            if 8 <= k < 12 or k == 14: c.add(x, y, .5)
    c.on(inner(patches(('plate', old, v), 3, .25, 8), 2), d=-.5)
    for i in range(16): c.px(i, 0, 5); c.px(0, i, 4.5); c.px(i, 15, 1.5); c.px(15, i, 2)
    c.px(15, 0, 3); c.px(0, 15, 3)
    for i in range(2, 14): c.add(i, 1, -.5); c.add(1, i, -.5)
    weather(c, old, v, 'plate')
    for x, y in ((2, 2), (12, 2), (2, 12), (12, 12)): rivet(c, x, y, mat)
    return c


SCROLL = '''
5555555555555555
4444444444444444
1111111111111111
3333333333333333
3335553333355533
3353335333533353
3533533353353335
5335353355335353
3335335533353355
3333555333335553
5555333355553333
3333333333333333
5555555555555555
3333333333333333
2222222222222222
1111111111111111'''


def scroll(old, v):
    mat = 'verdi' if old else 'bronze'
    c = Canvas(mat, 3); c.soft = True
    a = art(SCROLL)
    c.stamp(a, 0, 0, mat=mat)
    for y in range(4, 11):
        for x in range(16):
            if a[y][x] == '5' and a[(y + 1) % 16][x] == '3': c.px(x, y + 1, 1.8, mat)
    for x in range(16):
        for y in (4, 5, 6, 7, 8, 9, 10):
            if a[y][x] == '3' and a[y - 1][x] != '5': c.px(x, y, 2.8, mat)
    r = rng('scroll', old, v)
    for i in range(3):
        x = int(r.integers(14)); y = (12, 0, 13)[i]
        for k in range(3 - i % 2): c.px(x + k, y + (i == 1) + (k == 1 and i != 0), 3 if old else 2.5, 'bronze' if old else 'verdi')
    return c


def tiles(old, v):
    mat = 'verdi' if old else 'bronze'
    c = Canvas(mat, 1.5); c.soft = True
    r = rng('mt', old, v)
    for j in range(2):
        for i in range(2):
            x, y = 8 * i, 8 * j; t = (0, .5, -.5, 0, .5)[int(r.integers(5))]
            c.rect(x, y, 7, 7, 3.4 + t, mat)
            for k in range(7): c.add(x + k, y, 1); c.add(x + k, y + 6, -.8)
            for k in range(1, 6): c.add(x, y + k, .5); c.add(x + 6, y + k, -.6)
            if (i + j + v) % 2: c.add(x + 2, y + 3, .5); c.add(x + 3, y + 2, .5); c.add(x + 4, y + 1, .5)
            else: c.add(x + 4, y + 4, -.5); c.add(x + 3, y + 4, -.5)
    if v in (1, 3):                                                                   # here and there the other metal
        k = (0, 2, 0, 1)[v]; x, y = 8 * (k % 2), 8 * (k // 2)
        for a, b, l in ([(4, 5, 3), (5, 5, 4), (5, 4, 3), (3, 6, 2), (4, 6, 2), (5, 6, 2)], None, [(0, 4, 3), (0, 5, 3), (1, 5, 4), (0, 6, 2), (1, 6, 2)])[v - 1]:
            c.px(x + a, y + b, l, 'bronze' if old else 'verdi')
    return c


def grate(old):
    mat = 'verdi' if old else 'bronze'
    c = Canvas(mat, 3); c.a[:] = 0; c.soft = True
    for y in range(16):
        for x in range(16):
            a, b = (x + y) % 8, (x - y) % 8
            if a in (0, 1) or b in (0, 1): c.px(x, y, 3.6 if a == 0 or b == 0 else 2.6, a=255)
    for y in range(0, 16, 4):                                                            # cast knobs on the crossings
        for x in range(0, 16, 4):
            if ((x + y) // 4) % 2 == 0:
                for dx, dy, l in ((0, 0, 5), (1, 0, 4), (0, 1, 3.6), (1, 1, 2), (-1, 0, 3.4), (0, -1, 4), (1, -1, 3.4), (2, 0, 2.4), (2, 1, 1.6), (0, 2, 1.8), (1, 2, 1.6), (-1, 1, 2.6)): c.px(x + dx, y + dy, l, a=255)
    r = rng('grate', old)
    for i in range(7):
        x, y = int(r.integers(16)), int(r.integers(16))
        if c.a[y, x]: c.px(x, y, 3.5, 'bronze' if old else 'verdi')
    return c


def build(S):
    n = lambda i: f'_{i}' if i else ''
    S.cur = 'metal'
    for old, k, pl, en in ((False, 'bronze', 'brązu', 'Bronze'), (True, 'verdigris', 'śniedzi', 'Verdigris')):
        T = lambda name, cs: [S.texture(name + n(i), c) for i, c in enumerate(cs)]
        kw = dict(sound='copper', hardness=3)
        S.cube(f'{k}_plate', f'Blacha z {pl}', f'{en} Plate', T(f'{k}_plate', [plate(old, i) for i in range(3)]), **kw)
        t = T(f'{k}_tiles', [tiles(old, i) for i in range(4)])
        sc = T(f'{k}_trim', [scroll(old, i) for i in range(2)])
        S.cube(f'{k}_trim', f'Listwa z {pl}', f'{en} Trim', [{'side': s, 'end': t[i]} for i, s in enumerate(sc)], model='cube_column', **kw)
        full = S.cube(f'{k}_tiles', f'Płytki z {pl}', f'{en} Tiles', t, **kw)
        S.stairs(f'{k}_stairs', f'Schody z {pl}', f'{en} Stairs', t[:2], **kw)
        S.slab(f'{k}_slab', f'Płyta z {pl}', f'{en} Slab', t, full, **kw)
        S.cube(f'{k}_grate', f'Krata z {pl}', f'{en} Grate', T(f'{k}_grate', [grate(old)]), kind='glass', render='cutout', sound='copper_grate', hardness=3)
