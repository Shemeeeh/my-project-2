"""The bared sea floor, and the paving and mosaics of the harbour."""
from blocks_lib import *

ROT = (0, 90, 180, 270)


# ----------------------------------------------------------------------------------------------------------- sands
def calm(mat, lv, key, v, lo=.2, hi=.14):
    c = Canvas(mat, lv); c.soft = True
    c.on(patches((key, 'l', v), 4, lo, 8), d=-.5); c.on(patches((key, 'h', v), 4, hi, 6), d=.5)
    return c


def grains(c, key, n, ds=(.5, -.5)):
    """a few pairs of coarser grains"""
    r = rng('grain', key)
    for i in range(n):
        x, y, d = int(r.integers(16)), int(r.integers(16)), ds[i % len(ds)]
        c.add(x, y, d)
        if r.integers(3): c.add(x + 1, y + int(r.integers(2)), d)


# crest lines of the ripples: they cross the border at the same three heights in every variant
WAVE_ = [[0] * 5 + [-1] * 6 + [0] * 5, [0] * 4 + [1] * 8 + [0] * 4, [0] * 3 + [1] * 4 + [0] * 3 + [-1] * 4 + [0] * 2, [0] * 16,
         [0] * 2 + [-1] * 5 + [0] * 4 + [1] * 3 + [0] * 2, [0] * 8 + [1] * 5 + [0] * 3, [0] * 3 + [-1] * 4 + [-2] * 3 + [-1] * 3 + [0] * 3]
RIP = [[[y + d for d in WAVE_[k]] for y, k in zip((2, 7, 12), q)] for q in ((0, 2, 3), (5, 4, 1), (3, 6, 0), (1, 3, 4))]
GAPS = [[(5, 8, 0), (10, 12, 2)], [(3, 5, 1), (9, 12, 0)], [(11, 13, 1)], [(4, 6, 2), (8, 10, 1)]]        # crests that fade: (from, to, line)


def ribbed(v, mat='sand'):
    c = Canvas(mat, 3.5); c.soft = True
    for x in range(16):
        for k in range(3):
            y = RIP[v][k][x]
            f = any(a <= x <= b and q == k for a, b, q in GAPS[v])
            c.px(x, y, 4 if f else 5); c.add(x, y - 1, .5)
            c.add(x, y + 1, 0 if f else -.5); c.px(x, y + 2, 3 if f else 2.5); c.add(x, y + 3, 0 if f else -.5)
    return c


def strata(v, mat='sand', lv=3.5):
    """cut face of a sand bank"""
    c = Canvas(mat, lv); c.soft = True
    for y0, d, w in ((2, -.5, 1), (6, .5, 2), (11, -.5, 2), (14, .5, 1)):
        for x in range(16):
            y = y0 + int(round(math.sin((x + v * 5) / 16 * 2 * math.pi + y0)))
            if v == 1 and x in range(y0 % 7, y0 % 7 + 4): continue
            for k in range(w): c.add(x, y + k, d)
    return c


SMALL = {'fan': '.66.\n6464\n5353\n.44.', 'turret': '..6\n.54\n653\n43.', 'chip': '65\n.4', 'pearl': '65\n53', 'half': '.656\n6545\n.33.', 'ring': '.55.\n5..4\n4..4\n.43.'}


def drop(c, k, x, y, mat, flip=False):
    a = art(SMALL[k])
    for j, r in enumerate(a):
        for i, ch in enumerate(r[::-1] if flip else r):
            if ch != '.': c.add(x + i, y + j + 1, -.7)
    c.stamp(a, x, y, mat=mat, flip=flip)


# ----------------------------------------------------------------------------------------------------------- stones
def pebbles(key, n, seeds=None):
    """rounded stones packed by a wrapping distance diagram; returns index map and distance to the nearest gap"""
    r = rng('peb', key)
    P = r.random((n, 2)) * 16
    ys, xs = np.mgrid[0:16, 0:16] + .5
    for _ in range(14):                     # even them out
        d = np.stack([((np.abs(xs - p[0]) + 8) % 16 - 8) ** 2 * .8 + ((np.abs(ys - p[1]) + 8) % 16 - 8) ** 2 * 1.15 for p in P])
        o = d.argmin(0)
        for i in range(n):
            m = o == i
            if m.any():
                dx = (xs[m] - P[i][0] + 8) % 16 - 8; dy = (ys[m] - P[i][1] + 8) % 16 - 8
                P[i] = (P[i] + [dx.mean(), dy.mean()]) % 16
    d = np.sort(np.stack([np.sqrt(((np.abs(xs - p[0]) + 8) % 16 - 8) ** 2 * .8 + ((np.abs(ys - p[1]) + 8) % 16 - 8) ** 2 * 1.15) for p in P]), 0)
    return o, d[1] - d[0]


def stones(key, n, mat, base, gap, tones, special=None, thr=.75, hl=1., sh=-.7, gmat=None):
    c = Canvas(mat, gap); c.soft = True
    if gmat: c.m[:] = MID[gmat]
    o, e = pebbles(key, n)
    for i in range(n):
        m = (o == i) & (e > thr)
        if m.sum() < 2: continue
        mt, t = mat, tones[i % len(tones)]
        if special and i in special: mt, t = special[i]
        c.on(m, lv=base + t, mat=mt)
        up = edge(m, 0, -1) | edge(m, -1, 0) & ~edge(m, 0, 1)
        lo = edge(m, 0, 1) | edge(m, 1, 0) & ~edge(m, 0, -1)
        if m.sum() > 5: c.on(up & ~lo, d=hl); c.on(lo & ~up, d=sh)
    return c


# ------------------------------------------------------------------------------------------------------------ life
MUS = ['''
..66..
.6554.
.5443.
654432
554332
543322
.4322.
..22..''', '''
...66.
..6554
.55443
.54432
554332
54332.
4322..
.22...''', '''
.66...
6554..
55443.
.54432
.544332
..43322
...322.
....2..''']


def mussels(v):
    """mussels standing shoulder to shoulder, one row leaning over the next, each with its own dark rim"""
    c = Canvas('silt', .6); c.soft = True
    r = rng('mus', v)
    for row in (2, 1, 0, -1):
        for i in range(3):
            x = [0, 5, 11][i] + (0, 3, 1)[row % 3]; y = (0, 5, 11)[row % 3] + (i + v) % 2 - 1 - (16 if row < 0 else 0)
            k = (0, .5, -.5, 0, .5)[(i * 2 + row * 3 + v) % 5]
            a = art(MUS[(i + row + v) % 3])
            m = np.zeros((16, 16), bool)
            for jj, q in enumerate(a):
                for ii, ch in enumerate(q):
                    if ch != '.': m[(y + jj) % 16, (x + ii) % 16] = True
            c.on((shift(m, 1, 0) | shift(m, 0, 1) | shift(m, -1, 0)) & ~m, lv=.4, mat='silt')
            for jj, q in enumerate(a):
                for ii, ch in enumerate(q):
                    if ch != '.': c.px(x + ii, y + jj, (int(ch) - 1.2) + k, 'mussel')
    if v == 2: return c
    x, y = [(6, 5), (11, 9)][v]
    c.stamp('.665.\n66543\n5543.\n.33..', x, y, {'6': ('nacre', 4), '5': ('nacre', 3), '4': ('nacre', 1.5), '3': ('mussel', .5)})      # one lies open
    return c


def brain(v):
    """labyrinth of dead brain coral, grown by reaction and diffusion on a wrapping grid"""
    r = rng('brain', v); a = r.random((16, 16)) - .5
    ys, xs = np.mgrid[0:16, 0:16]
    dy, dx = np.minimum(ys, 16 - ys), np.minimum(xs, 16 - xs); d = np.hypot(dx, dy)
    k = np.exp(-(d / 1.35) ** 2) - .62 * np.exp(-(d / 2.35) ** 2) * (1.35 / 2.35) ** 2 * 1.62; k -= k.mean()
    F = np.fft.fft2(k)
    for _ in range(40):
        a = np.tanh(3 * np.real(np.fft.ifft2(np.fft.fft2(a) * F)))
    m = clean(a > 0, 3)
    c = Canvas('bone', 2); c.soft = True
    c.on(m, lv=4); c.on(edge(m, 0, -1), lv=5); c.on(edge(m, 0, 1) & ~edge(m, 0, -1), lv=3.5)
    c.on(~m & shift(m, 0, 1), lv=1.5)
    return c


def polyps(v):
    """star coral: round cups of different ages set close together"""
    c = Canvas('mauve', 2.5); c.soft = True
    for i, (x, y, R) in enumerate(pack(('polyp', v), [3.1, 2.6, 2.6, 2.6, 2.1, 2.1, 2.1, 1.6, 1.6, 1.6, 1.2, 1.2, 1.2, 1.2], .1, 900)):
        m, d, s = disc(x, y, R)
        t = (0, .4, -.3)[i % 3]
        c.on(m, lv=3.5 + t)
        c.l[m] -= np.clip(s[m], -1, 1) * 1.1
        if R > 1.5:
            q, _, s2 = disc(x, y, R - 1.25)
            c.on(q, lv=1.6); c.l[q] += np.clip(s2[q], -1, 1) * .7
    return c


def gravel(v):
    c = Canvas('pebble', 1.8); c.soft = True
    glass = [{2: ('paint', 4.2), 7: ('glassrose', 3.4)}, {4: ('verdi', 4.4)}, {3: ('glassplum', 3.6), 9: ('paint', 4.4)}][v]
    for i, (x, y, R) in enumerate(pack(('gravel', v), [2.7, 2.4, 2.2, 2.2, 1.9, 1.9, 1.9, 1.6, 1.6, 1.6, 1.6, 1.3, 1.3, 1.3, 1.3, 1.3, 1, 1, 1, 1, 1], .05, 900)):
        m, d, s = disc(x, y, R)
        mat, l = glass.get(i, ('pebble', (3.2, 2.8, 3.6, 3, 3.4)[i % 5]))
        c.on(m, lv=l, mat=mat)
        c.l[m] -= np.clip(s[m], -1, 1) * .8
    return c


def turf(v):
    """broad kelp blades lying flat, combed by the last ebb"""
    c = Canvas('kelp', 2); c.soft = True
    r = rng('turf', v)
    for n in range(9):
        x, y = (n * 7 + int(r.integers(4))) % 16, (n * 5 + int(r.integers(3)) + v * 2) % 16
        L = 9 + int(r.integers(5)); t = (0, .5, -.4, .3, -.2)[n % 5]; w = r.random() * 6
        for k in range(L):
            yy = y + round(math.sin((k + w) * .5) * 1.2 + k * .15)
            tip = k in (0, L - 1)
            if not tip: c.px(x + k, yy - 1, 3.4 + t + (.5 if k % 4 < 2 else 0)); c.px(x + k, yy + 1, 1.9 + t)
            c.px(x + k, yy, 2.9 + t)
        if n % 4 == 0:
            c.px(x + 4, yy - 1, 5); c.px(x + 5, yy - 1, 4.5); c.px(x + 4, yy, 4); c.px(x + 5, yy, 3)             # air bladder
    return c


def turf_side(v, base):
    c = base.copy()
    r = rng('tside', v)
    L = [3, 4, 6, 5, 3, 2, 4, 7, 8, 5, 3, 4, 5, 3, 2, 3]
    for x in range(16):
        n = L[(x + v * 5) % 16]
        for y in range(n): c.px(x, y, 3.4 - y * .3 - (.8 if x % 3 == 2 else 0) + (.8 if y == 0 else 0), 'kelp')
        c.add(x, n, -1)
        if n > 6: c.px(x, n - 1, 5, 'kelp')
    return c


def moss(v, mat='moss'):
    """soft cushions"""
    c = Canvas(mat, 3); c.soft = True
    o, e = pebbles(('moss', v), 9)
    for i in range(9):
        m = o == i
        c.on(m, lv=3 + (0, .4, -.3)[i % 3])
        c.on(edge(m, 0, -1) | edge(shift(m, 0, 1) & m, 0, -1), d=.5)
        c.on(edge(m, 0, 1), d=-.7)
    grains(c, ('moss', v), 7, (.6, -.5, .6))
    return c


def moss_side(v, base):
    c = base.copy(); t = moss(v)
    L = [4, 5, 5, 6, 5, 3, 3, 4, 5, 7, 7, 6, 4, 3, 3, 4]
    for x in range(16):
        n = L[(x + v * 6) % 16]
        for y in range(n): c.m[y, x], c.l[y, x] = t.m[y, x], t.l[y, x] + (.6 if y == 0 else 0) - (.8 if y == n - 1 else 0)
        c.add(x, n, -.8)
    return c


def silt(v):
    c = calm('silt', 3, 'silt', v, .24, .18)
    for x, y, k in ([(4, 5, 0), (11, 10, 1)], [(9, 4, 1)], [(3, 11, 0), (12, 6, 0)])[v]:
        c.stamp('.4.\n4.1\n.1.' if k else '4.\n.1', x, y, {'4': ('silt', 4.5), '1': ('silt', 1.5)})        # breathing holes
        if k: c.px(x + 1, y + 1, .5)
    return c


# ---------------------------------------------------------------------------------------------------------- paving
#   coursed flagstones, set off from the block grid. Three stones run over the border and look the same in every variant
OVER = [((9, 10, 9, 9), 'pave', 3.6), ((2, 10, 7, 9), 'pave', 3), ((13, 3, 7, 7), 'pave', 3.3)]
FREE = [[(4, 3, 9, 7)], [(4, 3, 5, 7), (9, 3, 4, 7)], [(4, 3, 9, 7)], [(4, 3, 4, 7), (8, 3, 5, 7)], [(4, 3, 9, 7)]]
FTONE = [[('paverose', 3.5)], [('pave', 3.8), ('paveblue', 3.2)], [('pave', 3.1)], [('paverose', 3.2), ('pave', 3.5)], [('paveblue', 3.7)]]


def flagstone(c, x, y, w, h, mat, lv, key, soft=1.):
    r = rng('flag', key)
    c.rect(x, y, w - 1, h - 1, lv, mat)
    for k in range(1, w - 2): c.add(x + k, y, .5 * soft); c.add(x + k, y + h - 2, -.5 * soft)
    for k in range(1, h - 2): c.add(x + w - 2, y + k, -.4 * soft)
    for a, b in ((w - 2, 0), (0, h - 2), (w - 2, h - 2)): c.add(x + a, y + b, -.8)
    for q in range(max(1, w * h // 60)):
        a, b = x + 1 + int(r.integers(max(w - 5, 1))), y + 2 + int(r.integers(max(h - 5, 1)))
        s = art(('++\n.+', '--\n.--', '--', '.--\n---')[int(r.integers(4))])
        for j, q_ in enumerate(s):
            for i, ch in enumerate(q_):
                if ch != '.': c.add(a + i, b + j, .5 if ch == '+' else -.5)


def flags(v):
    c = Canvas('grout', 2.6); c.soft = True
    for i, (b, m, l) in enumerate(OVER): flagstone(c, *b, m, l, ('over', i))
    for i, b in enumerate(FREE[v]): flagstone(c, *b, *FTONE[v][i], (v, i))
    if v == 2: c.line([(8, 3), (7, 5), (8, 6), (7, 8)], d=-1.2)
    return c


def big_slab(v):
    """one worn slab to a block"""
    c = Canvas('grout', 3); c.soft = True
    c.rect(0, 0, 15, 15, (3.5, 3.5, 4, 3.5, 3)[v], 'pave')
    c.on(pool(('hollow', v), 3, (.24, .16, .3, .1, .2)[v], 8, 6.), d=-.5)
    for k in range(1, 14): c.add(k, 0, .5); c.add(k, 14, -.5); c.add(14, k, -.5)
    for a, b in ((14, 0), (0, 14), (14, 14)): c.add(a, b, -1)
    if v == 1: c.stamp('++++\n...++', 3, 11); c.l = np.minimum(c.l, 4.5)
    if v == 3: c.line([(15, 6), (12, 7), (11, 9), (8, 10), (7, 12), (7, 15)], d=-1); c.line([(12, 8), (11, 10), (9, 11), (8, 13)], d=.5)
    if v == 4: c.add(12, 1, -1); c.add(13, 1, -1); c.add(13, 2, -1)
    return c


#   setts in four rows: (first joint, then widths); the sett over the border is the same in every variant
SETT = [[(2, 5, 4, 5), (4, 4, 5, 3), (1, 5, 5, 4), (3, 4, 4, 5)], [(2, 4, 6, 4), (4, 5, 3, 4), (1, 4, 4, 6), (3, 5, 4, 4)],
        [(2, 6, 4, 4), (4, 3, 4, 5), (1, 5, 4, 5), (3, 4, 6, 3)], [(2, 4, 5, 5), (4, 4, 4, 4), (1, 6, 4, 4), (3, 5, 5, 3)]]


def cobbles(v):
    c = Canvas('grout', 2.4); c.soft = True
    r = rng('sett', v)
    for row in range(4):
        x0, *ws = SETT[v][row]; x = x0; ln = []
        for w in ws: ln.append((x, w)); x += w
        ln.append((x, 16 + x0 - x))
        for i, (x, w) in enumerate(ln):
            over = i == len(ln) - 1
            lv = 3.4 if over else 3.4 + (0, .5, -.5, .5, 0)[int(r.integers(5))]
            mat = 'pave' if over or r.random() < .84 else ('paveblue', 'paverose')[int(r.integers(2))]
            y = 4 * row
            c.rect(x, y, w - 1, 3, lv, mat)
            for k in range(w - 1): c.add(x + k, y, .5 if 0 < k < w - 2 or k == 0 else 0); c.add(x + k, y + 2, -.5)
            c.add(x + w - 2, y + 2, -.5); c.add(x + w - 2, y, -.5)
            if w > 5: c.add(x + 2, y + 1, -.5)
    return c


def tess(c, x, y, mat, lv):
    """one 2x2 tessera with a lit corner"""
    c.rect(x, y, 2, 2, lv, mat); c.add(x, y, .6); c.add(x + 1, y + 1, -.6)


def mosaic(grid, legend, key):
    """grid of characters, one per tessera; tones shift a little from stone to stone, by hand-size steps"""
    h, w = len(grid), len(grid[0]); c = Canvas('cream', 3, w * 2, h * 2); c.soft = True
    r = rng('mosaic', key)
    for j in range(h):
        for i in range(w):
            m, l = legend[grid[j][i]]
            tess(c, 2 * i, 2 * j, m, l + (0, 0, .4, -.4)[int(r.integers(4))])
    return c


LEG = {'c': ('cream', 3.6), 's': ('cream', 2.4), 't': ('verdi', 3.4), 'd': ('paint', 1.4), 'p': ('plum', 3.4), 'r': ('rose', 3.6), 'k': ('cath', 1.6), 'g': ('pave', 3.4), 'w': ('cream', 5), 'n': ('glaze', 2)}


def ring_mosaic(kind):
    """32 x 32 floor medallion made of 16 x 16 tesserae, cut into four blocks"""
    g = [['c'] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5; r = math.hypot(dx, dy); a = (math.degrees(math.atan2(dy, dx)) + 360) % 360
            if r > 8.3: g[y][x] = 's' if (x + y) % 2 else 'c'
            elif r > 7.1: g[y][x] = 'd'
            elif r > 5.9:
                g[y][x] = 't' if int((a + (r - 6.5) * 10) // 22.5) % 2 else 'w'
            elif r > 5.0: g[y][x] = 'd'
            else: g[y][x] = 'c'
    if kind == 'bell':
        a = '''
...kk...
...pp...
..pppk..
..rppk..
..rppk..
.rpppkk.
rppppppk
...kk...'''
        for j, q in enumerate(art(a)):
            for i, ch in enumerate(q):
                if ch != '.': g[4 + j][4 + i] = ch
    else:
        a = '''
...www..
..wttww.
.wtdd.w.
.tdd....
.td...t.
.tdd.tdt
.tttttdd
..dddd..'''
        for j, q in enumerate(art(a)):
            for i, ch in enumerate(q):
                if ch != '.': g[4 + j][4 + i] = ch
    return g


def swirl(v):
    """quarter arcs round two opposite corners: any rotation joins any neighbour, so the pattern runs on like currents"""
    g = [['c'] * 8 for _ in range(8)]
    for y in range(8):
        for x in range(8):
            r = min(math.hypot(x + .5, y + .5), math.hypot(7.5 - x, 7.5 - y))
            g[y][x] = 'd' if 3.05 < r <= 4.95 else ('t' if 2.2 < r <= 3.05 else ('s' if r < 1.2 else 'c'))
    if v: g[3][4] = g[4][3] = 'c'
    return g


def quarter(c, i, j): return c.crop(16 * i, 16 * j)


def build(S):
    n = lambda i: f'_{i}' if i else ''
    T = lambda name, cs: [S.texture(name + n(i), c) for i, c in enumerate(cs)]
    S.cur = 'seafloor'
    sand = dict(sound='sand', hardness=.8)
    side = T('sand_side', [strata(i) for i in range(2)]); wside = T('wet_sand_side', [strata(i, 'wet', 3) for i in range(2)])
    col = lambda tops, sides, bottom: [{'top': t, 'side': sides[i % len(sides)], 'bottom': bottom} for i, t in enumerate(tops)]
    plain = []
    for i in range(3):
        c = calm('sand', 4, 'sea_sand', i, .2, .12); grains(c, ('sea', i), 5); plain.append(c)
    ps = T('sea_sand', plain)
    S.cube('sea_sand', 'Piasek morski', 'Sea Sand', col(ps, side, ps[0]), rot=ROT, model='cube_bottom_top', **sand)
    rb = T('ribbed_sand', [ribbed(i) for i in range(4)])
    S.cube('ribbed_sand', 'Prążkowany piasek', 'Ribbed Sand', col(rb, side, ps[0]), model='cube_bottom_top', **sand)
    wet = []
    for i in range(3):
        c = calm('wet', 3, 'wet', i, .22, .16); grains(c, ('wet', i), 4)
        if i == 1: c.stamp('.dd.\nd44d\n.55.', 6, 7, {'d': ('wet', 2), '4': ('wet', 4), '5': ('wet', 5)})     # worm cast
        if i == 2: c.stamp('.222..\n22w522\n.2255.', 5, 6, {'2': ('wet', 2), '5': ('wet', 5), 'w': ('wet', 6)})  # a last puddle
        wet.append(c)
    ws = T('wet_sand', wet)
    S.cube('wet_sand', 'Mokry piasek', 'Wet Sand', col(ws, wside, ws[0]), rot=ROT, weights=[3, 1, 1], model='cube_bottom_top', **sand)
    sh = []
    for i, put in enumerate(([('fan', 3, 3, 'shell'), ('chip', 11, 10, 'nacre')], [('half', 9, 9, 'shell'), ('chip', 3, 4, 'mussel')], [('turret', 10, 2, 'nacre')], [('pearl', 5, 11, 'saltrose')])):
        c = calm('sand', 4, 'shells', i, .16, .1)
        for k, x, y, m in put: drop(c, k, x, y, m, i == 1)
        sh.append(c)
    ss = T('shell_sand', sh)
    S.cube('shell_sand', 'Piasek z muszlami', 'Shelly Sand', col(ss, side, ps[0]), rot=ROT, weights=[1, 1, 1, 2], model='cube_bottom_top', **sand)
    gr = [gravel(i) for i in range(3)]
    gt = T('glass_gravel', gr)
    S.cube('glass_gravel', 'Żwir ze szkiełkami', 'Sea-Glass Gravel', gt, rot=ROT, sound='gravel', hardness=.8)
    si = T('black_silt', [silt(i) for i in range(3)])
    S.cube('black_silt', 'Czarny muł', 'Black Silt', si, rot=ROT, weights=[2, 1, 2], sound='mud', hardness=.8)
    mu = T('mussel_bed', [mussels(i) for i in range(3)])
    S.cube('mussel_bed', 'Ławica małży', 'Mussel Bed', mu, rot=ROT, weights=[1, 1, 3], sound='coral_block', hardness=1.5)
    S.cube('dead_coral_bone', 'Martwy koral kościany', 'Bone Coral Rock', T('dead_coral_bone', [brain(i) for i in range(3)]), rot=ROT, sound='coral_block', hardness=1.5)
    S.cube('dead_coral_mauve', 'Martwy koral wrzosowy', 'Mauve Coral Rock', T('dead_coral_mauve', [polyps(i) for i in range(3)]), rot=ROT, sound='coral_block', hardness=1.5)
    tu = T('kelp_turf', [turf(i) for i in range(4)]); wb = [strata(i, 'wet', 3) for i in range(2)]
    S.cube('kelp_turf', 'Darń z wodorostów', 'Kelp Turf', col(tu, T('kelp_turf_side', [turf_side(i, wb[i]) for i in range(2)]), ws[0]), rot=(0, 180), model='cube_bottom_top', sound='wet_grass', hardness=.8)
    mo = T('sea_moss', [moss(i) for i in range(3)])
    S.cube('sea_moss', 'Morski mech', 'Sea Moss', mo, rot=ROT, sound='moss', hardness=.8)
    ms = [{'model': S.model('sea_moss_carpet' + n(i), 'carpet', {'wool': t}), **({'y': r} if r else {})} for i, t in enumerate(mo[:2]) for r in ROT]
    S.state('sea_moss_carpet', {'variants': {'': ms}}); S.item('sea_moss_carpet', NS + 'sea_moss_carpet')
    S.block('sea_moss_carpet', 'carpet', 'Dywan morskiego mchu', 'Sea Moss Carpet', sound='moss_carpet', hardness=.2, solid=False)

    S.cur = 'paving'
    kw = dict(sound='stone')
    fl = T('paving', [flags(i) for i in range(5)])
    full = S.cube('paving', 'Płyty portowe', 'Harbour Flagstones', fl, **kw)
    S.cube('paving_large', 'Wielkie płyty portowe', 'Great Harbour Slabs', T('paving_large', [big_slab(i) for i in range(5)]), weights=[3, 3, 3, 1, 3], **kw)
    S.stairs('paving_stairs', 'Schody z płyt portowych', 'Harbour Flagstone Stairs', fl[1:3], **kw)
    S.slab('paving_slab', 'Płyta chodnikowa portowa', 'Harbour Flagstone Slab', fl[1:], full, **kw)
    S.cube('cobbles', 'Bruk portowy', 'Harbour Cobbles', T('cobbles', [cobbles(i) for i in range(4)]), **kw)
    for k, pl, en in (('bell', 'Mozaika z dzwonem', 'Bell Mosaic'), ('wave', 'Mozaika z falą', 'Wave Mosaic')):
        big = mosaic(ring_mosaic(k), LEG, k)
        v = {}
        plain_ = None
        for f, i, j in (('north', 0, 0), ('east', 1, 0), ('south', 1, 1), ('west', 0, 1)):
            t = S.texture(f'mosaic_{k}_{f}', quarter(big, i, j))
            v[f'facing={f}'] = {'model': S.model(f'mosaic_{k}_{f}', 'cube_bottom_top', {'top': t, 'side': fl[2], 'bottom': fl[0]})}
        S.state(f'mosaic_{k}', {'variants': v}); S.item(f'mosaic_{k}', NS + f'mosaic_{k}_north')
        S.block(f'mosaic_{k}', 'prop', pl, en, shape=[0, 0, 0, 16, 16, 16], render='solid', **kw)
    pl_ = []
    for i in range(3):
        g = [['c'] * 8 for _ in range(8)]
        for x, y, ch in ([(2, 5, 's'), (6, 1, 's')], [(5, 3, 't'), (1, 6, 's')], [(3, 2, 's'), (6, 6, 's'), (0, 4, 's')])[i]: g[y][x] = ch
        pl_.append(S.texture('mosaic_plain' + n(i), mosaic(g, LEG, ('plain', i))))
    S.cube('mosaic_plain', 'Mozaika gładka', 'Plain Mosaic', [{'top': t, 'side': fl[2], 'bottom': fl[0]} for t in pl_], rot=ROT, model='cube_bottom_top', **kw)
    sw = [S.texture('mosaic_currents' + n(i), mosaic(swirl(i), LEG, ('sw', i))) for i in range(2)]
    S.cube('mosaic_currents', 'Mozaika prądów', 'Currents Mosaic', [{'top': t, 'side': fl[2], 'bottom': fl[0]} for t in sw], rot=(0, 90), model='cube_bottom_top', **kw)
