"""Brama: the sea gate. Two leaves of wet harbour timber carry the whole town in bronze: houses, cathedral, lighthouse and crane over three
rows of waves, and a square moon that sleeps exactly where the leaves meet. It is the lock, and it opens an eye when a stranger comes near.
Fits a hole of 9 x 7 blocks: two stone posts of 1 block, two leaves of 3.5 blocks; the crest stands in front of the wall above."""
from _budowle import *

m = Model('brama', gradient=.6)
root = m.bone('root')
WAVE = ramp(['#49535a', '#626f70', '#828f89', '#a1ab9f', '#c0c5b5', '#dadccb'])
BELL = ramp(['#2d2230', '#4c343a', '#70493c', '#976a44', '#bb8f55', '#d9b878', '#f1dfa8'])
foamm = mat.custom(CRUST, fn=lambda t: t.add(t.noise(3, salt=3) < -.3, -.12), level=.64, edge=1)
bell_m = mat.brass(BELL, patina=VERDI, patina_share=.14, hammered=.2, shine=.6, level=.55)
planks = mat.wood(TIMBER, plank=7, knots=.12, detail=.6, nails=IRON, level=.50)
stile = mat.wood(TIMBER, plank=0, knots=0, detail=.7, level=.52, ao=0, contact=0)          # edges that only show when the gate is open
beam_f = mat.wood(TIMBER, plank=0, knots=0, detail=.7, level=.52, ao=.15, contact=.2)
verd_top = mat.brass(VERDI, patina=BELL, patina_share=.10, hammered=.2, shine=.2, level=.55, ao=0, contact=0)
raw_edge = mat.brass(BELL, patina=VERDI, patina_share=.25, hammered=.2, shine=.3, level=.50, ao=0, contact=0)
planks_b = mat.wood(TIMBER, plank=7, knots=.16, detail=.6, level=.50)

# ================================================================ posts
for s, n in ((-1, 'l'), (1, 'r')):
    p = root.bone('post_' + n, (64.5 * s, 0, 0))
    pu = p.bone('postu_' + n, (64.5 * s, 52, 0))
    sr = [m['post_l'].cubes, m['postu_l'].cubes] if s > 0 else None
    L = lambda b: dict(like=sr[b is pu][len(b.cubes)], mirror=True) if sr else {}
    C = lambda b, x0, y, z, w, h, d, mt, **k: b.cube((x0 if s > 0 else -x0 - w, y, z), (w, h, d), mt, **{**L(b), **k})
    C(p, 56, 0, -16, 16, 13, 32, STONE_LOW, drop='down')
    C(p, 57, 12.6, -14.6, 15, 4, 29, STONE)
    C(p, 58, 16, -13, 14, 38, 26, WALL, drop='up down')
    C(pu, 58, 52, -13, 14, 42, 26, WALL, drop='up down')
    C(pu, 57, 50, -14, 15, 4, 28, CAP)
    C(pu, 56.6, 90, -14.4, 15.4, 3, 29, bronze)
    C(pu, 56, 93, -15.4, 16, 8, 31, verd_calm, faces={'up': verd_top})
    C(p, 54.6, 8, -4, 4, 10, 8, bell_m)                                  # pintles the leaves turn on
    C(pu, 54.6, 84, -4, 4, 10, 8, bell_m)

for s, n in ((-1, 'l'), (1, 'r')):
    p = m['post_' + n]
    p.cube((65 * s - 4, 24, -17), (8, 8, 5), verd_calm).art('north', '''
..####..
.#oooo#.
#wkoowk#
#wwooww#
#oooooo#
.#kkkk#.
..#kk#..
...##...
''', {'#': (VERDI, 2), 'o': (VERDI, 5), 'k': (BELL, 0), 'w': (CRUST, 4)}, at=(0, 0))
    r_ = p.bone('ring_' + n, (65 * s, 26, -17.6))
    cutout(r_, (65 * s, 21.6, -18), '''
.#####.
##...##
#.....#
#.....#
#.....#
##...##
.#####.
''', iron, axis='x')
    m.spring('ring_' + n, stiffness=30, damping=3, gravity=.6, max=30)

# ================================================================ lintel and crest
head = root.bone('header', (0, 101, 0))
for s in (-1, 1):
    head.cube((-72 if s < 0 else 0, 101, -12), (72, 11, 24), wood_big, faces={'north': beam_f})
for x in (-60, -34, 34, 60):
    head.cube((x - 3, 100.4, -12.8), (6, 12.2, 25.6), iron)
crest = head.bone('crest', (0, 112, -12))
BREAKER = """
..........FFFFF.............
........FFFfffFFF...........
.......FFfddddffFF..........
......FFfddxxxxdfFF.........
.....FFfdbxxxxxxxfF.........
.....FfdbFxxxxxxxFF.........
....FFfdbxFFxxxxFF..........
....FfdbbbxxxxxxF...........
...FFfdbbbbxxxx.............
...FfdbbbbbbFx..............
..FFfdblbbbbbbF.............
.FFfdbblbbbbbbbbFF........FF
FFfdbbblbbbbbbbbbbbFFFFFFFfd
fddbbbblbbbbbbbbbbbbbbbbbbdb
bbbbbbblbbbbblbbbbbbblbbbbbb
bbbbbbblbbbbbblbbbbblbbbbbbb
bbbbbblbbbbbbblbbbbblbbbbbbb
bbbbbblbbbbbblbbbbblbbbbbbbb
bbbbblbbbbbbblbbbbblbbbbbbbb
bbbbblbbbbbbbblbbbbblbbbbbbb
bbbbbblbbbbbbblbbbbblbbbbbbb
bbbbbblbbbbbbblbbbbbblbbbbbb
"""
BR = np.array([list(r) for r in BREAKER.strip('\n').split('\n')])


def waves(b, x0, w, y, z, h, mt, phase=0, flip=False, thick=1.4):
    """One row of breakers cut from sheet bronze, foam in white enamel. Drawn once, period 28, so the two leaves join up."""
    c = b.cube((x0, y, z), (w, h, thick), mt, drop='down', solid=False)

    def fn(t):
        x = np.floor(t.lpos[..., 0] - phase).astype(int) % 28
        A = BR[np.minimum(t.v, 21), x if not flip else 27 - x]
        t.cut((A == '.') | (A == 'x'))
        t.set(A == 'F', ramp=CRUST, level=.86, lock=True)
        t.set(A == 'f', ramp=CRUST, level=.55, lock=True)
        t.add(A == 'd', -.20)
        t.add(A == 'l', .13)
        t.lock[:] = True
    c.paint('ns', fn)
    c.hide('up ew')
    return c


def hook(b, x, y, k, s, z=-11.6, d=7):
    """Foam curl in the plane of the gate, breaking outwards."""
    ang, c = 20 * s, np.array([x * s, y])
    for w, L_, turn in ((5, 6, 0), (4.2, 4.6, 38), (3.4, 4, 80), (2.6, 3, 125)):
        e = np.radians(20 + turn)
        g = c + np.array([np.sin(e) * s, np.cos(e)]) * L_ * k
        b.limb((g[0], g[1], z), (c[0], c[1], z), (w * k, d), foamm, grow=.7)
        c, d = g, d - .8


def shells(t):
    """Scallop shells cut into the stone in staggered rows, like roof slates."""
    for x0 in range(0, t.w + 8, 8):
        for j, y0 in enumerate(range(0, t.h + 5, 5)):
            u, v = t.u - x0 + (j % 2) * 4 + 3.5, t.v - y0
            q = np.hypot(u, v * 1.15)
            k = (v >= 0) & (v < 5)
            t.add(k & (q >= 3.4) & (q < 4.6) & (np.abs(u) < 4), -.20)
            t.add(k & (q < 3.4) & (v == 0), .12)
            t.add(k & (q < 3.2) & (np.abs(np.abs(u) - v * .45) < .5) & (v > 0), -.09)


for s in (-1, 1):
    crest.cube((12 if s > 0 else -34, 112, -16), (22, 13, 9), STONE).paint('ns', shells)
    crest.cube((33 if s > 0 else -54, 112, -15.4), (21, 8, 8), STONE).paint('ns', shells)
    crest.cube((53 if s > 0 else -72, 112, -14.8), (19, 4.4, 7), STONE).paint('ns', shells)
    hook(crest, 24, 122, 1.15, s)
    hook(crest, 45, 118, .9, s)
    hook(crest, 63, 114.6, .75, s)
for i in range(3):
    crest.cube((-72 + 48 * i, 112, -16.9 - (.4 if i == 1 else 0)), (48, 6, 1.2), verd_calm, drop='down south').art('north', "\n".join([
        '...#....' * 6, '..###...' * 6, '..###..#' * 6, '.#####..' * 6]), {'#': (BELL, 5)}, at=(0, 1))
roundel(crest, 0, 121, 15, -18.4, 11, bell_m)
crest.cube((-8, 113, -20), (16, 16, 2), verd_calm).art('north', """
................
.......##.......
......#..#......
.......##.......
.....######.....
....##oooo##....
....#oooooo#....
....#oooooo#....
....#oooooo#....
...##oooooo##...
...#oooooooo#...
..##oooooooo##..
..############..
.......oo.......
.......##.......
................
""", {'#': (BELL, 6), 'o': (BELL, 4)}, at='center')

crest.cube((-7, 114, -8.4), (14, 14, 1.4), verd_calm, drop='north').art('south', '''
..............
...########...
..#........#..
.#...oooo...#.
.#..ooo.....#.
.#.ooo...o..#.
.#.ooo......#.
.#.ooo......#.
.#.ooo.....o#.
.#..ooo...oo#.
.#...oooooo.#.
..#...ooo..#..
...########...
..............
''', {'#': (BELL, 6), 'o': (BELL, 5)}, at='center')

# ================================================================ the leaves
LIT = '#bfeedd'
SHIP = """
.......#.......
.......##......
.......###.....
.......#.......
...ss..#ssss...
..sss..#sssss..
..sss..#sssss..
.ssss..#ssssss.
.ssss..#ssssss.
.......#.......
bbb....#....bbb
.bbbbbbbbbbbbb.
.bwbwbwbwbwbwb.
..bbbbbbbbbbb..
...bbbbbbbbb...
"""
FISH = """
#...####..
##.#oooo#.
.##ooooe##
.##oooooo.
##.#oooo..
#...####..
"""


def cut_art(b, x, y, z, art, pal, thick=1.2):
    """Small sheet-metal figure from string art; '.' = hole."""
    A = np.array([list(r) for r in art.strip('\n').split('\n')])
    c = b.cube((x, y, z), (A.shape[1], A.shape[0], thick), bell_m, solid=False, drop='up down ew')
    c.art('north', art, pal, at=(0, 0)).art('south', art, pal, at=(0, 0), flip=True)
    c.paint('north', lambda t: t.cut(A == '.')).paint('south', lambda t: t.cut(A[:, ::-1] == '.'))
    return c


def windows(c, every=4, up=5, lit=(), top=2):
    def fn(t):
        x, y = (t.u - 1) % every, (t.v - top) % up
        k = (x < 2) & (y < 3) & (t.u > 0) & (t.u < t.w - 1) & (t.v < t.h - 2) & (t.v >= top)
        t.set(k, level=.06, lock=True)
        n = ((t.u - 1) // every) + 10 * ((t.v - top) // up)
        t.color(k & np.isin(n, lit), LIT, glow=.6)
    c.paint('north', fn)


def house(b, x, y, w, h, mt, roof='gable', z=-3.4, d=3, lit=(), rm=None, **kw):
    """Relief house on the leaf: body with windows, then a stepped gable, a hip, a spire or a flat cornice."""
    c = b.cube((x, y, z - d), (w, h, d + .6), mt, drop='down south')
    windows(c, lit=lit, **kw)
    t, rm = y + h, rm or mt
    if roof == 'gable':
        k = w - 2
        while k > 0:
            b.cube((x + (w - k) / 2, t, z - d - .3), (k, 2, d + .9), rm, drop='down south', tone=.03)
            k, t = k - 4, t + 2
    elif roof == 'hip':
        b.cube((x - 1, t, z - d - 1), (w + 2, 2, d + 1.6), rm, drop='south')
        b.cube((x + 1, t + 2, z - d - .2), (w - 2, 3, d + .8), rm, drop='down south')
    elif roof == 'spire':
        b.cube((x - 1, t, z - d - 1), (w + 2, 2, d + 1.6), rm, drop='south')
        for k, hh in ((w - 1, 4), (w - 3, 4), (w - 5, 5)):
            b.cube((x + (w - k) / 2, t + 2, z - d / 2 - k / 2), (k, hh, k / 2 + d / 2), rm, drop='down south')
            t += hh
        b.box((x + w / 2, t + 4.4, z - d / 2), (1, 5, 1), brass)
        b.box((x + w / 2, t + 5, z - d / 2), (3.6, 1, 1), brass)
    elif roof == 'flat':
        b.cube((x - 1, t, z - d - .8), (w + 2, 2, d + 1.4), rm, drop='south')
    return c


MOONR = ramp(['#7d766f', '#a09889', '#c2baa7', '#dcd5c2', '#eee8d8', '#faf7ec'])
def moonskin(t):
    """Round light on a square moon: bright brow, a dusky rim."""
    if t.face != 'north':
        return
    x, y = np.abs(t.lpos[..., 0]) / 17, (t.lpos[..., 1] - 66) / 17
    o = np.maximum(np.maximum(x, np.abs(y)), (x + np.abs(y)) * .70)
    t.add(o > .80, -.10)
    t.add(o > .93, -.12)
    t.add((o < .66) & (y > .1), .06)
    t.add((np.hypot(x - .15, y - .45) < .3), .05)


MOON = mat.custom(MOONR, fn=moonskin, level=.72, edge=.5, grad=.3, ao=.5)
LIDM = mat.plain(MOONR, level=.76, edge=0, contact=0, ao=0, grad=0)


def farside(t):
    if t.face != 'south':
        return
    x, y = t.lpos[..., 0], t.lpos[..., 1] - 66
    for cx, cy, r in ((-6, 9, 4.6), (8, 4, 3.4), (-9, -6, 3), (3, -10, 5), (12, -11, 2.4), (11, 12, 2.6), (-13, 3, 2)):
        q = np.hypot(x - cx, y - cy)
        t.add(q < r, -.17)
        t.add((q >= r) & (q < r + 1) & (y > cy), .17)


MOON_B = mat.custom(ramp(['#39434c', '#4d5a62', '#66757a', '#83928f', '#a3afa6', '#c4ccc0']), fn=farside, level=.55, edge=.6)
LINE, BLUSH = '#5a5058', ramp(['#9c7f78', '#bd9a8c', '#d8b5a2', '#e9cdb9'])
# half a face, the middle of the moon is on the left; mirrored for the other leaf
FACE_ = """
.............
.............
.........oo..
........oOOo.
........oOOo.
.........oo..
.............
...kkkkk.....
.kkk...kkkk..
.............
.............
.............
.............
.............
.............
n............
nn...........
nnn......bbb.
nnn.....bbbbb
nn......bbbbb
k........bbb.
.............
.............
.............
......k......
.....kk......
kkkkkk.......
.LLLL........
..kk.........
.............
.............
.......oo....
......oOOo...
.......oo....
.............
"""
PAL_FACE = {'o': '-1', 'O': '-2', 'k': (BELL, 2), 'n': '-1', 'b': (BLUSH, 2), 'L': '+1'}
EYE = """
.kkkkkkk.
kwwIIIwwk
kwIIPPIwk
kwIIPPIwk
kwwIIIwwk
.kwwwwwk.
..kkkkk..
"""
PAL_EYE = {'k': LINE, 'w': '#f6f3e6', 'I': ('#8fd9c4', .8), 'P': ('#1f3a42', .01)}
LID = """
..........
..........
..........
..........
k........k
.kk....kk.
..kkkkkk..
"""


def cog(b, x, y, z, r, mt=bronze):
    """Gear wheel: a disc and four crossed bars whose ends are the teeth."""
    disc(b, (x, y, z), r - 1.6, 2, mt, axis='z')
    for i in range(4):
        b.box((x, y, z), (2 * r, r * .30, 1.5 - .05 * i), mt, rot=(0, 0, 45 * i + 22.5))
    b.box((x, y, z + .4), (r * .6, r * .6, 3), brass, rot=(0, 0, 45))


for s, n in ((-1, 'l'), (1, 'r')):
    lf = root.bone('leaf_' + n, (56 * s, 0, 0))
    IN = 'west' if s > 0 else 'east'                                      # the edge where the leaves meet
    X = lambda x0, w: x0 if s > 0 else -x0 - w                            # mirrored left edge, x counted from the middle
    B = lambda x0, y, z, w, h, d, mt, **k: lf.cube((X(x0, w), y, z), (w, h, d), mt, **k)
    B(.1, 4, -3, 55, 66, 6, planks, faces={'south': planks_b})
    B(50, 1, -4.4, 6, 98, 8.8, wood_big)                                 # hinge stile, meeting stile, rails
    B(.04, 1, -4, 5, 99, 8, wood_big, faces={IN: stile})
    B(.08, .6, -4.8, 55.6, 7, 9.4, wood_big, faces={IN: stile})
    B(.06, 68, -3.6, 55, 5, 7.6, wood_big, faces={IN: stile})
    lf.limb((X(3, 0), 98, 0), (X(53, 0), 91, 0), (5, 7), wood_big, grow=1)
    for y in (12, 68.6):                                                 # strap hinges, forged like waves on the back
        B(28, y, -5, 28, 4.4, 10, iron)
        lf.cubes[-1].paint('ns', lambda t: t.set((t.v == 1) & (t.u % 6 == 2), level=.85, lock=True))
        B(24, y + .8, 3, 5, 2.8, 1.6, iron)
    # the moon, one half each
    mo = lf.bone('moon_' + n, (0, 66, -5))
    M_ = lambda x0, y, w, h, z, d, mt, **k: mo.cube((X(x0, w), y, z), (w, h, d), mt, **k)
    f0 = M_(.02, 49, 13, 34, -10, 14.6, MOON, faces={'south': MOON_B, IN: raw_edge})
    f0.paint(IN, lambda t: t.set((t.v % 6 == 3) & ((t.u == 2) | (t.u == t.w - 3)), level=.95)).paint(IN, lambda t: t.set((t.v % 6 == 4) & ((t.u == 2) | (t.u == t.w - 3)), level=.15))
    f1 = M_(13, 53, 4, 26, -9.6, 13.6, MOON, faces={'south': MOON_B})
    f0.art('north', FACE_, PAL_FACE, at=(0, 0), flip=s > 0)
    f1.art('north', "\n".join(['....'] * 11 + ['.oo.', 'oOOo', '.oo.']) if s > 0 else "\n".join(['....'] * 3 + ['o...', '.o..']), PAL_FACE, at=(0, 0))
    M_(.03, 46.6, 11, 38.8, -8, 11, bell_m, faces={IN: raw_edge})
    M_(10, 50, 9.6, 32, -8, 11, bell_m)
    ex, ey = 6.5, 66.5
    mo.cube((X(ex - 4.5, 9), ey - 3.5, -10.3), (9, 7, .5), MOON, only='north', solid=False).art('north', EYE, PAL_EYE, at=(0, 0), flip=s > 0)
    ld = mo.bone('lid_' + n, (0, ey + 3.6, -10.4))
    ld.cube((X(ex - 5, 10), ey - 3.6, -10.9), (10, 7.2, .9), LIDM, drop='south up', solid=False).art('north', LID, {'k': (BELL, 1)}, at=(0, 0))
    mo.cube((X(.03, 2.6), 61, -11.4), (2.6, 8, 1.6), MOON, drop='south')
    mo.cube((X(.05, 3.6), 60.6, -12), (3.6, 3.4, 2.2), MOON, drop='south')
    # rays
    for ax, ay in ((14, 93.6), (27, 91.8), (39, 90.2), (50, 85)):
        d = np.array([ax, ay]) - [0, 60]
        q = np.array([0, 60]) + d / np.linalg.norm(d) * 23
        lf.limb((X(ax, 0), ay + 1, 0), (X(q[0], 0), q[1], 0), (2.4, 3), bell_m, grow=1)
        lf.box((X((ax + q[0]) / 2, 0), (ay + q[1]) / 2, 0), (4, 4, 3.6), brass, rot=(0, 0, 45))
    # three rows of sea, each on its own rail
    for i, (y, z, h, mt, ph, fl) in enumerate(((23, -5.6, 24, verd, 6, False), (13, -7.6, 24, bell_m, 20, False), (5.4, -9.6, 21, verd_calm, 11, False))):
        sb = lf.bone('sea%d_%s' % (i + 1, n), (28 * s, y, z))
        waves(sb, X(0, 56), 56, y, z, h, mt, phase=ph, flip=fl)
    # back: braces, brackets, clockwork
    lf.limb((X(48, 0), 64, 4.2), (X(8, 0), 10, 4.2), (6, 3), wood_big)
    B(.2, 36, 3, 50, 5, 2.4, wood_big)
    for x in (9, 40):
        B(x, 24.6, 3, 4, 9, 6.6, iron)
    g1 = lf.bone('gear_' + n, (27 * s, 53, 6.8))
    cog(g1, 27 * s, 53, 6.8, 12, bell_m)
    g2 = lf.bone('gear2_' + n, (41.6 * s, 47, 6.8))
    cog(g2, 41.6 * s, 47, 6.8, 6, iron)
    bo = lf.bone('bolt_' + n, (47 * s, 40, 5))
    bo.cube((47 * s - 1.6, 4, 4.8), (3.2, 60, 3), iron)
    for y in (18, 58):
        lf.cube((47 * s - 3, y, 3.4), (6, 3, 5.2), bell_m)
L_, R_ = m['leaf_l'], m['leaf_r']
# its left leaf: gabled houses, the lighthouse, the crane
house(L_, -50, 36, 8, 17, bell_m, 'gable', lit=(1,), rm=verd_calm)
house(L_, -42, 36, 9, 24, verd_raw, 'gable', lit=(11,), d=2.4)
house(L_, -34, 36, 7, 14, bell_m, 'flat', rm=verd_calm)
lh = house(L_, -28, 36, 6, 34, CAP, 'flat', d=3.6, every=9, up=9, rm=bell_m)
lh.paint('north', lambda t: t.set((t.v // 5) % 2 == 1, ramp=VERDI, add=-.05))
L_.cube((-27, 72, -6.6), (4, 5, 3.4), mat.plain(LIGHT, level=.8, glow=.9), solid=False)
L_.cube((-28.4, 77, -7.6), (6.8, 2, 5.4), verd_calm)
L_.cube((-26.6, 79, -6.4), (3.2, 2.4, 3), verd_calm)
L_.limb((-35, 78, -4.6), (-46, 62, -4.6), (1.6, 1.6), bell_m)
L_.limb((-35, 78, -4.6), (-35, 70, -4.6), (.8, .8), iron)
L_.cube((-36.4, 67, -5.6), (2.8, 3, 2), brass)
# its right leaf: the cathedral with its tower, small houses round it
house(R_, 20, 36, 9, 32, bell_m, 'spire', lit=(1, 20), rm=verd_calm, d=4)
house(R_, 28, 36, 14, 22, verd_raw, 'gable', every=5, up=20, top=5, rm=verd_calm)
R_.cubes[-1].tone += .02
R_.cube((32.2, 50, -7.2), (5.6, 5.6, 1), brass, rot=(0, 0, 45), solid=False)
house(R_, 41, 36, 8, 16, bell_m, 'gable', lit=(10,), d=3.6)
# somebody is out there: a ship behind the first wave, a fish between the second and the third
sh = L_.bone('ship', (-42, 32, -6))
cut_art(sh, -49.5, 31, -6.2, SHIP, {'#': (BELL, 4), 's': (CRUST, 4), 'b': (BELL, 2), 'w': (BELL, 6)}, .6)
fi = R_.bone('fish', (34, 12, -8.6))
cut_art(fi, 29, 21, -8.2, FISH, {'#': (BELL, 5), 'o': (BELL, 4), 'e': (BELL, 0)}, .5)
bar = R_.bone('bar', (0, 29, 7))
bar.cube((-24, 26.4, 5), (48, 5.4, 3.6), wood_big)
for x in (-24.4, 21.4):
    bar.cube((x, 26, 4.8), (3, 6.2, 4), iron)
# small bells under the lintel ring when the leaves move
for s, n in ((-1, 'l'), (1, 'r')):
    ch = head.bone('chime_' + n, (44 * s, 101, -13.6))
    ch.cube((44 * s - .8, 96, -14.4), (1.6, 6, 1.6), iron)
    ch.cube((44 * s - 2.6, 92, -16.2), (5.2, 4.4, 5.2), bell_m)
    ch.cube((44 * s - 3.6, 88.6, -17.2), (7.2, 3.6, 7.2), bell_m)
    ch.cube((44 * s - 1, 87, -14.6), (2, 2, 2), brass)
    m.spring('chime_' + n, stiffness=26, damping=2.2, gravity=.6, max=40, inertia=1.2)

# ================================================================ team cloth
banner(m, m['postu_l'], 'team_cloth', -65, 92, -16.4, 12, 45, segs=3)
banner(m, m['postu_r'], 'team_cloth_r', 65, 92, -16.4, 12, 45, segs=3)
banner(m, m['postu_l'], 'team_cloth_bl', -65, 92, 16.4, 12, 45, segs=3)
banner(m, m['postu_r'], 'team_cloth_br', 65, 92, 16.4, 12, 45, segs=3)

# ================================================================ damage layers. One per leaf, the third on posts and lintel
DARKM = mat.plain(DARK, level=.2, edge=0, contact=0, ao=0, grad=0)
SCARS = ([(9, 34, 9, 30), (9, 30, 7, 28), (7, 28, 9, 24), (7, 28, 3, 27)], [(7, 0, 8, 3), (8, 3, 6, 5), (6, 5, 7, 8), (8, 3, 12, 6)])


def scar(lines, s):
    """A few hand-placed cracks: dark cut, a lit lip under it. x counts from the middle of the moon."""
    def fn(t):
        x, y = np.abs(t.lpos[..., 0]), 83 - t.lpos[..., 1]
        k = np.zeros(x.shape, bool)
        for x0, y0, x1, y1 in lines:
            for q in np.linspace(0, 1, 24):
                k |= (np.floor(x) == np.floor(x0 + (x1 - x0) * q)) & (np.floor(y) == np.floor(y0 + (y1 - y0) * q))
        lip = np.roll(k, 1, 0) & ~k
        t.cut(~(k | lip))
        t.set(lip, ramp=MOONR, level=.98, lock=True)
    return fn


for k, (lf, s) in enumerate(((L_, -1), (R_, 1))):
    c = lf.bone('crack%d' % (k + 1), (56 * s, 0, 0))
    X = lambda x0, w: x0 if s > 0 else -x0 - w
    kw = dict(rim=TIMBER_PALE)
    c.cube((X(5, 45), 7, -3), (45, 61, 6), Crack(DARK, cracks=4, holes=0, reach=1, wide=1.5, seedling=4 * k, faces=('north', 'south'), **kw), inflate=.25, drop='up down ew')
    c.cube((X(.02, 13), 49, -10), (13, 34, 14.6), DARKM, inflate=.22, drop='up down ew south', solid=False).paint('north', scar(SCARS[k], s))
    # planks sprung from the back, a new board nailed over the worst place, a splinter in front
    for x, y, L_n, rz, rx in ((14, 44, 26, 8, -9), (33, 40, 30, -6, -12)) if k == 0 else ((20, 42, 28, -9, -10),):
        c.limb((X(x, 0), y, 4), (X(x + rz * .5, 0), y - L_n, 8), (6, 1.6), wood)
    c.box((X(30, 0), 42 if k else 22, 6), (40, 6, 1.8), wood_pale, rot=(0, 0, 14 if k else -11))
    c.box((X(24, 0), 88, -3), (15, 4, 1.6), wood_pale, rot=(0, 0, 32 * s))
    c.limb((X(52, 0), 30, -9.8), (X(38, 0), 15, -10.6), (4, 1.4), wood_pale)
k3 = root.bone('crack3', (0, 0, 0))
ks = k3.bone('scars', (0, 101, 0))
kp = k3.bone('prop', (54.5, 52, -19))              
for s in (-1, 1):
    ks.cube((58 if s > 0 else -72, 16, -13), (14, 38, 26), crack_salt(cracks=2, holes=2, reach=1, seedling=6), inflate=.2, drop='up down')
    ks.cube((58 if s > 0 else -72, 52, -13), (14, 38, 26), crack_salt(cracks=2, holes=1, reach=1, seedling=8), inflate=.2, drop='up down')
    ks.cube((12 if s > 0 else -34, 112, -16), (22, 13, 9), crack_salt(cracks=2, holes=1, reach=1, seedling=3), inflate=.2, drop='up down')
ks.cube((-72, 101, -12), (144, 11, 24), split(lo=.2, hi=.8, wide=2), inflate=.2, drop='up down ew')
kp.limb((53, 101, -14.6), (56, 2, -24), (4.6, 4.6), wood_pale, grow=0)
kp.box((56, 1.6, -24), (12, 3, 9), wood_big, rot=(0, 12, 0))
kp.box((53.7, 78, -16.8), (7, 5, 7), rope, rot=(-5, 0, -2))
rubble(k3, [(-60, 3.4, -20, 9, 7, 8, 14, 30, 10, STONE), (-50, 2.6, -24, 6, 5, 6, 8, 60, 20, STONE_LOW), (62, 3, 20, 9, 6, 8, 10, 20, 12, STONE), (-54, 3, 19, 8, 6, 7, 6, 44, 14, CAP)])
rb = root.bone('rubble', (0, 0, 0))
pile(rb, 3, 46, 10, 10, [rubble_m, rubble_low, rubble_wood], size=(8, 15))

# ================================================================ rig
m.socket('muzzle', 'root', (0, 66, -12))
m.socket('head', 'header', (0, 112, 0))
m.socket('chest', 'root', (0, 60, 0))
m.socket('overhead', 'root', (0, 140, 0))
m.socket('feet', 'root', (0, 0, 0))
m.hide('crack1', 'crack2', 'crack3')
m.floating.update(['header', 'leaf_l', 'leaf_r', 'crest', 'post_l', 'post_r', 'ship', 'fish', 'chime_l', 'chime_r', 'team_cloth', 'team_cloth_r', 'team_cloth_bl', 'team_cloth_br', 'rubble', 'ring_l', 'ring_r'] + ['sea%d_%s' % (i, n) for i in (1, 2, 3) for n in 'lr'])

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brama_clips.py')).read())
m.save()
