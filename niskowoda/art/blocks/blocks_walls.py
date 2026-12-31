"""Salt brick and salt plaster: the skin of the town."""
from blocks_lib import *

# ------------------------------------------------------------------------------------------------------ salt brick
FLAKE = ['++', '+++', '.+\n+.', '++.\n..+', '+..\n.++', '--', '---', '..-\n--.']


def salt_stone(c, x, y, w, h, mat, lv, key, plane=None):
    """plane: offset of a slanting crystal plane that catches the light, or None"""
    r = rng('saltstone', key)
    c.rect(x, y, w, h, lv, mat)
    gap = x + 2 + int(r.integers(max(w - 4, 1)))
    for i in range(x, x + w - 1):
        if i != gap: c.add(i, y, 1)
    for i in range(x + 1, x + w - 1):
        if i != gap - 1 or w < 5: c.add(i, y + h - 1, -1)
    for j in range(y + 1, y + h - 1): c.add(x + w - 1, j, -1)
    c.add(x, y, -1); c.add(x, y + h - 1, -1); c.add(x + w - 1, y, -1); c.add(x + w - 1, y + h - 1, -2)
    if plane is not None:
        for j in range(y + 1, y + h - 1):
            for i in range(x + 1, x + w - 1):
                k = (i - x) + (j - y) - plane
                if 0 <= k < 3 and not (k == 2 and (j - y) in (2, 4)): c.add(i, j, 1)
                elif k == 3 and (j - y) in (3, 4, 5): c.add(i, j, -1)
    elif w >= 5:
        a = art(FLAKE[int(r.integers(len(FLAKE)))])
        c.stamp(a, x + 1 + int(r.integers(max(w - 2 - len(a[0]), 1))), y + 2 + int(r.integers(max(h - 3 - len(a), 1))))


#          upper course: joints           lower course: joints (the stone across the border keeps one tone)
SALT_LAY = [((15,), (3, 11)), ((8, 15), (4, 12)), ((6, 15), (3, 10)), ((10, 15), (5, 12))]
SALT_TONE = [(('salt', 4),), (('saltrose', 4), ('salt', 4)), (('salt', 4), ('saltsea', 4)), (('salt', 4), ('salt', 3.4))]
SALT_LOW = [('saltsea', 4), ('salt', 4.4), ('salt', 3.6), ('saltrose', 4)]


PLANE = [[(4,), 2], [(None, 2), None], [(1, None), 3], [(6, None), None]]


def salt_wall(v, key='a'):
    c = Canvas('salt', 2)
    top, low = SALT_LAY[v]
    x = 0
    for i, j in enumerate(top):
        m, l = SALT_TONE[v][i % len(SALT_TONE[v])]
        salt_stone(c, x, 0, j - x, 7, m, l, (key, v, 't', i), PLANE[v][0][i]); x = j + 1
    m, l = SALT_LOW[v]
    salt_stone(c, low[0] + 1, 8, low[1] - low[0] - 1, 7, m, l, (key, v, 'l'), PLANE[v][1])
    # the stone that runs over the border has one tone in every variant
    n = 16 - low[1] - 1 + low[0]
    c.rect(low[1] + 1, 8, n, 7, 4, 'salt')
    for i in range(low[1] + 1, low[1] + n): c.add(i, 8, 1)
    for i in range(low[1] + 2, low[1] + n + 1): c.add(i, 14, -1)
    for j in range(9, 14): c.add(low[1] + n, j, -1)
    c.add(low[1] + 1, 14, -1)
    return c


CRACKS = [
    [[(3, 0), (4, 1), (4, 2), (6, 4), (6, 6)], [(6, 4), (8, 3), (9, 3)], [(12, 8), (11, 9), (10, 11), (8, 12), (7, 14)]],
    [[(11, 0), (11, 2), (13, 4), (13, 6)], [(5, 8), (6, 9), (6, 11), (9, 13), (9, 14)], [(6, 10), (8, 9)], [(2, 1), (3, 2), (3, 3)]],
    [[(2, 6), (3, 5), (3, 3), (5, 1), (5, 0)], [(9, 1), (10, 2), (11, 4), (13, 5)], [(7, 14), (7, 12), (5, 10), (5, 9)]],
]
CHIPS = [((13, 0), 'aa\n.a'), ((3, 14), 'a.\naa'), ((8, 5), '.a\naa')]

MOSS = [  # moss sits in the joints and hangs down; l lit, m body, d shaded
    ('''
................
................
................
................
................
....ll..........
..lllml.........
..mmmmmmll......
..dmmdmmmml.....
...dd.dmmd......
.......dd.......
................
................
..........lll...
.........lmmll..
.........mmmmm..'''),
    ('''
..mdmm..........
...dd...........
................
................
................
.........ll.....
........lmmll...
..ll...lmmmmmm..
.lmmlllmmdmmdm..
.dmmmmmmd.dd.d..
..dd.dmd........
......d.........
................
................
................
...ll...........'''),
    ('''
................
......l.........
.....lml........
....lmmm........
....mmmd........
...lmmd.........
..lmmml.........
.mmmmmmmll......
.dmdmmddmm......
..d.dm...d......
.....d..........
................
................
................
................
................'''),
    ('''
................
................
................
................
................
................
................
................
................
................
................
..........l.....
.........lml....
.......llmmmll..
......lmmmmmmml.
......dmdmmddmd.'''),
]

SHELLS = {
    'starfish': '''
....5....
...454...
...454...
455565554
.4456544.
..44544..
..45454..
.454.454.
.44...44.''',
    'ammonite': '''
...666...
.6655566.
665444556
654222446
654265245
654544235
.5544435.
..53333..''',
    'mussel': '''
...66
.6655
66544
65443
5443.
433..''',
}


FAN = {'scallop': '''
...xxx...
.xxxxxxx.
xxxxxxxxx
xxxxxxxxx
xxxxxxxxx
.xxxxxxx.
..xxxxx..
..xxxxx..''', 'cockle': '''
.xxxxx.
xxxxxxx
xxxxxxx
.xxxxx.
..xxx..'''}


def fan(kind):
    """ribbed shell: the ribs run down to the hinge"""
    a = art(FAN[kind]); n, m = len(a), len(a[0]) // 2; out = []
    for j, r in enumerate(a):
        q = ''
        for i, ch in enumerate(r):
            k = round(abs(i - m) * (1 + .55 * max(j - 2, 0) / 3))
            q += '.' if ch == '.' else str(min(6, max(2, (6 if k % 2 == 0 else 4) - (j >= n - 2) - (j >= n - 1) + (j == 0))))
        out.append(q)
    return out


def shell(c, kind, x, y, mat='shell', flip=False, under=True):
    a = fan(kind) if kind in FAN else art(SHELLS[kind])
    if under:       # pressed into the stone: a soft shadow on the lower right
        for j, r in enumerate(a):
            for i, ch in enumerate(r[::-1] if flip else r):
                if ch != '.': c.add(x + i + 1, y + j + 1, -1)
    c.stamp(a, x, y, mat=mat, flip=flip)


def salt(S):
    S.cur = 'salt'
    clean_ = [salt_wall(v) for v in range(4)]
    T = [S.texture('salt_brick' + (f'_{i}' if i else ''), c) for i, c in enumerate(clean_)]
    full = S.cube('salt_brick', 'Solna cegła', 'Salt Brick', T, sound='calcite')

    t = []
    for i in range(3):
        c = salt_wall(i, 'crack')
        for p in CRACKS[i]: c.crack(p)
        (x, y), s = CHIPS[i]
        c.stamp(s, x, y, {'a': ('salt', 2)})
        t.append(S.texture('salt_brick_cracked' + (f'_{i}' if i else ''), c))
    S.cube('salt_brick_cracked', 'Popękana solna cegła', 'Cracked Salt Brick', t, sound='calcite')

    t = []
    for i in range(4):
        c = salt_wall((i + 1) % 4, 'moss')
        m = art(MOSS[i])
        for y, r in enumerate(m):
            for x, ch in enumerate(r):
                if ch != '.' and m[(y + 1) % 16][x] == '.': c.add(x, y + 1, -1)
        c.stamp(m, 0, 0, {'l': ('moss', 5), 'm': ('moss', 4), 'd': ('moss', 3)})
        t.append(S.texture('salt_brick_mossy' + (f'_{i}' if i else ''), c))
    S.cube('salt_brick_mossy', 'Omszała solna cegła', 'Mossy Salt Brick', t, sound='calcite')

    put = [[('starfish', 3, 6, 'lath', 0), ('cockle', 8, 1, 'shell', 0)],
           [('ammonite', 4, 0, 'shell', 0), ('mussel', 10, 9, 'mussel', 0)],
           [('scallop', 3, 7, 'shell', 0), ('mussel', 10, 1, 'nacre', 1)]]
    t = []
    for i in range(3):
        c = salt_wall((3, 0, 2)[i], 'shell')
        for k, x, y, m, f in put[i]: shell(c, k, x, y, m, bool(f))
        t.append(S.texture('salt_brick_shells' + (f'_{i}' if i else ''), c))
    S.cube('salt_brick_shells', 'Solna cegła z muszlami', 'Salt Brick with Shells', t, sound='calcite')

    S.stairs('salt_brick_stairs', 'Schody z solnej cegły', 'Salt Brick Stairs', T[:2], sound='calcite')
    S.slab('salt_brick_slab', 'Płyta z solnej cegły', 'Salt Brick Slab', T[:3], full, sound='calcite')
    S.wall('salt_brick_wall', 'Murek z solnej cegły', 'Salt Brick Wall', T[0], sound='calcite')


# --------------------------------------------------------------------------------------------------------- plaster
STROKE = ['.+++\n+...', '+++.\n...+', '++++', '..++\n++..', '--\n..-', '---', '.--\n-..']


def plaster(mat, v, key):
    """v 0, 1: nearly flat; v 2, 3: one broad trowel pass. Half steps only: this covers whole streets."""
    c = Canvas(mat, 4)
    c.soft = True
    if v % 4 > 1:
        c.on(pool(('pl', key, v), 3, .22, 8), d=-.5)
        c.on(pool(('ph', key, v), 3, .12, 6), d=.5)
    r = rng('stroke', key, v)
    for i in range(3 + v % 2):
        s = STROKE[int(r.integers(len(STROKE)))]
        a = art(s)
        x, y, f = 1 + int(r.integers(10)), 1 + int(r.integers(12)), bool(r.integers(2))
        for j, q in enumerate(a):
            for k, ch in enumerate(q[::-1] if f else q):
                if ch != '.': c.add(x + k, y + j, .5 if ch == '+' else -.5)
    c.l = np.clip(c.l, 3, 5)
    return c


PLASTER_W = [3, 3, 1, 1]
HOLES = ['''
................
................
..xxxx..........
.xxxxxxx........
.xxxxxxxxx......
..xxxxxxxxxxx...
....xxxxxxxxxx..
...xxxxxxxxxxx..
..xxxxxxxxxxxxx.
..xxxxx.xxxxxx..
...xx....xxxxxx.
..........xxxx..
...........xx...
................
................
................''', '''
................
................
................
.........xxxx...
.......xxxxxx...
.......xxxxxxx..
........xxxx....
.........xx.....
................
................
................
..xx............
..xxxx..........
...xx...........
................
................''', '''
................
................
................
................
................
................
................
................
................
.....xx.........
....xxxx........
.....xxx........
................
................
................
................''']
HAIR = [[[(6, 2), (8, 1), (9, 0)], [(13, 4), (14, 3), (15, 3)], [(3, 11), (2, 12), (2, 14)]],
        [[(7, 5), (6, 6), (6, 8), (5, 9), (5, 11)], [(12, 3), (13, 2), (13, 1)]],
        [[(8, 10), (9, 9), (9, 7), (11, 5), (11, 4), (12, 3)], [(9, 7), (7, 6), (6, 5)], [(4, 11), (3, 12), (3, 13)]]]
# how high the bare brick climbs at the foot of a wall, per column; all variants meet at the same height
FOOT = [[8, 8, 8, 7, 7, 5, 5, 4, 4, 4, 5, 7, 7, 8, 8, 8], [8, 8, 9, 9, 9, 11, 11, 11, 10, 8, 8, 8, 7, 7, 8, 8],
        [8, 8, 7, 7, 8, 8, 8, 9, 9, 9, 8, 8, 8, 8, 8, 8], [8, 8, 8, 9, 9, 12, 12, 13, 13, 12, 9, 9, 8, 8, 7, 8]]


def old_brick(v, seam=True):
    """the soft old brick under the plaster: four low courses, stones over the border share one tone"""
    c = Canvas('lath', 1.6)
    r = rng('lath', v)
    for k in range(4):
        off = (0, 4)[k % 2] + (0, 0, 1, 0)[(v + k) % 4]
        for i in range(2):
            x = off + 8 * i
            lv = 3 if x + 7 > 16 or k % 2 == 0 and x == 0 and off else 3 + (0, .8, -.8, 0, .8)[int(r.integers(5))]
            c.rect(x, 4 * k, 7, 3, lv, 'lath')
            for a in range(6): c.add(x + a, 4 * k, .8 if a != 3 + (v + k) % 3 else 0)
            c.add(x + 6, 4 * k + 1, -.8); c.add(x + 6, 4 * k + 2, -.8); c.add(x + 1 + (v + i) % 4, 4 * k + 2, -.8)
    return c


def lay_bare(c, h, v, key):
    b = old_brick(v)
    c.m[h], c.l[h] = b.m[h], b.l[h]
    top = edge(h, 0, -1)
    c.on(top, d=-1.2)                                    # shadow under the upper lip
    c.on(edge(h, -1, 0) & ~top, d=-.8)
    lip = shift(h, 0, 1) & ~h                            # the lower lip catches the light
    c.on(lip, lv=6)
    rim = (shift(h, 0, -1) | shift(h, 1, 0)) & ~h & ~lip
    c.on(rim, lv=3)
    return c


def peeled(mat, v, key):
    h = np.array([[ch == 'x' for ch in r] for r in art(HOLES[v])])
    c = plaster(mat, 0, (key, 'p', v))
    for p in HAIR[v]: c.line(p, d=-1.5)
    return lay_bare(c, h, v, key)


def foot(mat, v, key):
    h = np.array([[15 - y < FOOT[v][x] for x in range(16)] for y in range(16)])
    c = plaster(mat, v % 2, (key, 'f', v))
    b = old_brick(v)
    c.m[h], c.l[h] = b.m[h], b.l[h]
    top = edge(h, 0, -1); top[0] = False
    c.on(top, d=-1.2)
    c.on(shift(top, 0, -1), lv=3)
    side = (edge(h, 1, 0) | edge(h, -1, 0)) & ~top
    c.on(side, d=-.8)
    if v in (0, 2):                                      # a scab of plaster still holding on
        s = '.xx\nxxx.\n.xx' if v else 'xxx\n.xx'
        m = np.zeros((16, 16), bool)
        for j, r in enumerate(art(s)):
            for i, ch in enumerate(r):
                if ch == 'x': m[11 + j, (3 if v else 11) + i] = True
        c.on(shift(m, 0, 1), d=-1)
        c.on(m, mat=mat, lv=4); c.on(edge(m, 0, -1), lv=5)
    return c


def plasters(S):
    S.cur = 'plaster'
    for mat, pl, en in (('ivory', ('Solny tynk kremowy', 'Odrapany tynk kremowy'), 'Ivory'),
                        ('teal', ('Solny tynk zielonkawy', 'Odrapany tynk zielonkawy'), 'Teal'),
                        ('rose', ('Solny tynk różany', 'Odrapany tynk różany'), 'Rose')):
        t = [S.texture(f'plaster_{mat}' + (f'_{i}' if i else ''), plaster(mat, i, mat)) for i in range(4)]
        S.cube(f'plaster_{mat}', pl[0], f'{en} Salt Plaster', t, weights=PLASTER_W, sound='calcite')
        t = [S.texture(f'plaster_{mat}_peeled' + (f'_{i}' if i else ''), peeled(mat, i, mat)) for i in range(3)]
        S.cube(f'plaster_{mat}_peeled', pl[1], f'Peeling {en} Plaster', t, weights=[1, 2, 2], sound='calcite')
        t = [S.texture(f'plaster_{mat}_foot' + (f'_{i}' if i else ''), foot(mat, i, mat)) for i in range(4)]
        S.cube(f'plaster_{mat}_foot', pl[1] + ' u podstawy', f'{en} Plaster, Worn Foot', t, sound='calcite')
    t = [S.texture('old_brick' + (f'_{i}' if i else ''), old_brick(i)) for i in range(4)]
    S.cube('old_brick', 'Stara cegła', 'Old Brick', t, sound='stone')


def build(S):
    salt(S); plasters(S)
