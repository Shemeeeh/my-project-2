"""Kafel: a tiled stove that spent eighty years on the sea bed, is still freezing, and feeds everyone until they cannot run.

Model in the first half, animation in the second. Sheet for the programmer: kafel.md
"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.anim import rot3b, eulerb

m = Model('kafel', tex=(256, 256), stride=2.2)

# ================================================================ palette
# ivory glaze, plum-brown ink and quilt, black iron; small: aged brass, sage wool, bread-peel wood; seafoam only in the fire
IVORY = ramp(['#83656a', '#ad9189', '#cdb9a1', '#e2d3b6', '#efe5cc', '#f8f1df'])
INK = ramp('#6d4450', dark=.20, light=.17, cool=320, warm=40, shift=18)
WASH = IVORY.mix('#9a6d74', .45)
GROUT = ramp('#7d6664', n=5, dark=.2, light=.12, cool=330)
IRON = metal_ramp('#45424d')
STEEL = metal_ramp('#6d6b76')
PLUM = ramp('#774861', dark=.24, light=.17, cool=300, warm=30, shift=22)
ROSE = ramp('#b98a8a', dark=.26, light=.14, cool=330, warm=70)
BRASS = metal_ramp('#a98446')
SAGE = ramp('#6f9886', dark=.26, light=.18, cool=250, warm=110)
WOOD = ramp('#a87f56', dark=.27, light=.16, cool=340)
BRICK = ramp('#97604c', dark=.25, light=.13, cool=330)
BREAD = ramp('#b67c42', dark=.28, light=.18, cool=350, warm=80)
CORN = ramp('#e8d8ae', dark=.24, light=.09, cool=40)
SOOT = ramp('#2e2730', n=5, dark=.10, light=.10, cool=320)
EYE = ramp('#efe6d3', dark=.2, light=.06, cool=340)
PUPIL = '#33202c'
FLAME, FLAME2, FLAME3 = '#4fc3a0', '#93ecc9', '#e2fff0'


def st(r):
    return 1.0 / len(r)


def glaze(xs=(), ys=(), art=None, at=(0, 0), wear=.5, soft=False):
    """Big stove tiles. xs, ys = where the grout runs (cube coordinates), so tiles line up across cubes.
    art = a picture that runs over several tiles: # dark ink, + mid ink, - thin wash, o rose, w bare white."""
    def fn(t):
        if not t.side:
            return
        h = t.bpos[..., 0 if abs(t.nl[2]) > .5 else 2]
        y = t.bpos[..., 1]
        ix, iy = np.searchsorted(xs, h) if len(xs) else 0 * t.u, np.searchsorted(ys, y) if len(ys) else 0 * t.u
        s = st(IVORY)
        t.add(1, (t.rnd(ix, iy, salt=1) - .5) * .7 * s)
        g, lit, dim = np.zeros((t.h, t.w), bool), np.zeros((t.h, t.w), bool), np.zeros((t.h, t.w), bool)
        du = t.dirs[1][0 if abs(t.nl[2]) > .5 else 2]
        for q in xs:
            d = (h - q) * (1 if du > 0 else -1)
            g |= np.abs(d) < .5
            lit |= (d >= .5) & (d < 1.5)
            dim |= (d <= -.5) & (d > -1.5)
        for q in ys:
            d = q - y
            g |= np.abs(d) < .5
            lit |= (d >= .5) & (d < 1.5)
            dim |= (d <= -.5) & (d > -1.5)
        t.add(lit & ~g, .8 * s)
        t.add(dim & ~g & ~lit, -.7 * s)
        c = np.abs(t.noise(3.4, salt=4)) < .06                                # crackled glaze, only in patches
        t.add(c & t.blobs(5, .22 * wear, salt=5) & ~g, -.9 * s)
        if art:
            stamp(t, art, {'#': (INK, '-1.5'), '+': (INK, '+1.5'), '-': (WASH, '+0'), 'o': (ROSE, '+0'), 'w': (IVORY, '+1.5')}, at)
        if soft:                                                            # a painting that runs over the joint
            t.add(g, -.13)
        else:
            t.set(g, ramp=GROUT, level=.42, lock=True)
    return fn


def tile_mat(**kw):
    return mat.custom(IVORY, fn=glaze(**kw), level=.68, edge=.6, face=.8, ao=.8, name='tile')


def pipe_fn(t):
    """Stove pipe: rolled sheet, one seam, soft bands of reflected light."""
    s = st(IRON)
    if not t.side:
        t.add(1, -1.2 * s)
        return
    t.add(np.abs((t.u + .5) / t.w - .3) < .17, 1.0 * s)
    t.add((t.u + .5) / t.w > .78, -.7 * s)
    t.add(t.noise(2.4, salt=2) > .5, .5 * s)


def quilt_fn(t):
    """Patchwork: 6x6 patches, dark plum against light ones, puffed in the middle, stitched along the seams."""
    N = 6
    a, b = t.bpos[..., 0], t.bpos[..., 1] if t.side else t.bpos[..., 2]
    if abs(t.nl[0]) > .5:
        a = t.bpos[..., 2]
    ia, ib = np.floor((a + 96.4) / N).astype(int), np.floor((b + 98.4) / N).astype(int)
    x, y = ((a + 96.4) % N).astype(int), ((b + 98.4) % N).astype(int)
    s = 1 / 6
    dark = (ia + ib) % 2 == 0
    k = (ia * 5 + ib * 3 + (ia * ib) % 7) % 4
    t.set(~dark & (k < 2), ramp=ROSE, add=.02)
    t.set(~dark & (k == 2), ramp=IVORY, add=-.05)
    t.set(~dark & (k == 3), ramp=SAGE, add=0)
    t.add(dark, -.05)
    t.add((x == 0) | (y == 0), -1.3 * s)                                                 # seam
    t.add((x == N - 1) & (y > 0), -.5 * s)
    t.add((y == N - 1) & (x > 0) & (x < N - 1), .7 * s)
    d = np.abs(x - 3) + np.abs(y - 3)
    t.set(dark & (d == 0) & (k != 1), ramp=IVORY, add=-.08, lock=True)
    t.set(~dark & (k == 2) & (d == 1), ramp=PLUM, add=.02, lock=True)
    t.set(~dark & (k == 0) & ((x == 2) | (x == 4)) & (y > 0), ramp=PLUM, add=.1, lock=True)


def knit_fn(t):
    """Hand-knitted scarf: broad stripes across its length, columns of stitches."""
    s = st(SAGE)
    h = t.bpos[..., 0] if abs(t.nl[2]) > .5 or not t.side and t.w > t.h else t.bpos[..., 2]
    t.set((h + 60) % 10 < 3, ramp=IVORY, add=-.06)
    k = np.floor(h + 60).astype(int)
    t.add((k + t.v // 2) % 2 == 0, -.45 * s)


tile = tile_mat()
iron = mat.iron(IRON, hammered=.35, shine=.3)
frame = mat.iron(IRON, hammered=.2, rivets=True, rivet_every=5)
eyelid = mat.plain(ROSE.tweak(dl=-.07), level=.6, ao=.25, contact=.3)
lid_under = mat.iron(STEEL, level=.62, ao=0, contact=0, face=0, grad=0)
rod = mat.iron(STEEL, hammered=.2, shine=.7, level=.5, ao=0, contact=0, grad=.3)
steel = mat.iron(STEEL, hammered=.3, shine=.7, level=.5)
pipe = mat.custom(IRON, fn=pipe_fn, level=.46, edge=1.2, name='pipe')
brass = mat.brass(BRASS, shine=.8, hammered=.2, level=.52)
quilt = mat.custom(PLUM, fn=quilt_fn, level=.58, name='quilt')
wool = mat.custom(SAGE, fn=knit_fn, level=.56, name='wool')
wool_plain = mat.wool(SAGE, folds=.2, level=.55)
soot = mat.plain(SOOT, level=.42)
door_in = mat.iron(IRON, hammered=.5, level=.62, ao=.3)
mitt_r = mat.custom(PLUM, level=.56, name='mitt', fn=lambda t: t.add(((t.u + t.v) % 4 == 0) & (t.border > 0), -.9 * st(PLUM)))
mitt_l = mat.custom(ROSE, level=.56, name='mitt', fn=lambda t: t.add(((t.u - t.v) % 4 == 0) & (t.border > 0), -.9 * st(ROSE)))
cuff = mat.cloth(IVORY, folds=0, weave=0, level=.6)
towel = mat.linen(IVORY, stripes=PLUM, stripe_every=5, stripe_width=1, folds=.3, weave=0, level=.6)
wood = mat.wood(WOOD, plank=0, knots=.15, detail=.7)
enamel = mat.plain(EYE, level=.72, edge=.4)
brick = mat.brick(BRICK, size=(5, 2), mortar='#8d7d74')
coal = mat.ember('#3a3038', heat=.55, hot=('#1f6a5c', '#4fc3a0', '#c9ffe6'), size=2.6)
popcorn = mat.plain(CORN, level=.8, ao=.2, contact=.2)
barnacle = mat.bone(IVORY.mix('#8fa39a', .35), level=.6)
crust = mat.shell(BREAD, gloss=.4, level=.55)

# ================================================================ paintings of the lost house
SEA_WINDOW = """
......................
.....###############..
......#++wwwwwww++#...
......#++www#www++#...
......#+wwww##www+#...
......#+www#+#www+#...
......#+ww#++##ww+#...
......#ww#++++#www#...
......#wwwwww#wwww#...
......#ww########w#...
......#---######--#...
......#-ww-----ww-#...
......#----ww-----#...
.....###############..
.....+++++++++++++++..
......................
......+..+..+..+..+...
......................
......................
......................
......................
"""
CAT_TABLE = """
......................
......................
....#...#.............
....##.##.....-.......
....#####....-........
....w#w##.....-.......
....#####....-........
..#..####...+++++.....
..#.######..+w+++++...
..#.######..++++++....
...#######...+++......
.################.....
..#woowoowoowoo#......
..#.o..o..o..o.#......
..#............#......
..#............#......
..#............#......
......................
......................
......................
......................
"""
CLIFF_HOUSE = """
..........
......-...
.....#..-.
....###.#.
...#######
....#w#w#.
....##w##.
.#########
..+######+
---+###+--
"""
ROSETTE = """
..o..
.o#o.
o#w#o
.o#o.
..o..
"""

# ================================================================ skeleton
root = m.bone('root')
body = root.bone('body', (0, 5, 0))
torso = body.bone('torso', (0, 8, 0), (0, 0, .9))
crown = torso.bone('crown', (0, 29, 0), (0, 1.5, -2.2))

# ---------------------------------------------------------------- four tiny brass lion feet
for i, z in ((1, -9), (2, 9)):
    f = body.bone('foot_l%d' % i, (-12.5, 5, z))
    f.cube((-14, 2, z - 1.5), (3, 6, 3.6), brass)
    f.cube((-15.2, 3.2, z - 3), (5.4, 2.6, 5), brass, rot=(12, 0, 0))                     # haunch
    f.cube((-15.5, 0, z - 5), (6, 2.6, 7), brass).art('north', """
.#..#.
+#++#+
w#ww#w
""", {'#': (BRASS, 0), '+': '+1', 'w': (IVORY, 4)}, at=(0, 0))
    m.foot(f, (-12.5, 0, z - 1.5))
    m.mirror('foot_l%d' % i)

# ---------------------------------------------------------------- plinth
body.cube((-16.5, 4.8, -12.5), (33, 3.4, 25), frame, drop='up down')
body.cube((-15.5, 3.8, -11.5), (31, 1.5, 23), soot, drop='up')
body.cube((-14, 7.4, -10), (28, 3, 19), soot, drop='down')                                     # seen only when he stretches

# ---------------------------------------------------------------- the tiled body, hollow in front
GX = (-15, -5, 5, 15)
torso.cube((-15, 8, -11), (8, 21, 21), tile, faces={'south': brick,
    'west': tile_mat(xs=(0,), ys=(18.5,), art=SEA_WINDOW, soft=True),
    'north': tile_mat(ys=(20.4, 11.6), art=ROSETTE, at=(1, 11)), 'east': soot})
torso.cube((7, 8, -11), (8, 21, 21), tile, faces={
    'east': tile_mat(xs=(0,), ys=(18.5,), art=CAT_TABLE, soft=True),
    'north': tile_mat(ys=(20.4, 11.6), art=ROSETTE, at=(2, 11)), 'west': soot})
torso.cube((-7, 8, -2), (14, 21, 12), brick, faces={'north': soot})
torso.cube((-7, 20, -11), (14, 9, 9), tile, faces={'down': soot, 'north': tile_mat(xs=(0,))})
torso.cube((-7, 8, -11), (14, 3.5, 9), soot, faces={'north': tile, 'up': coal})
# back: tiles glued on brick, one lost to the sea
back = dict(xs=(-5, 5), ys=(18.5,))
torso.cube((-15, 18.5, 10), (30, 10.5, 2), tile, faces={'south': tile_mat(art='\n'.join(r[1:] for r in CLIFF_HOUSE.split('\n')), at=(1, 0), **back)})
torso.cube((-5, 8, 10), (20, 10.5, 2), tile, faces={'south': tile_mat(**back)})
torso.cube((-8, 10, 9.6), (3.2, 5, 1.6), tile, rot=(0, 0, 12))                              # the last shard still holds on
# iron angles on the corners
for sx in (-1, 1):
    for z in (-12, 10):
        torso.cube((sx * 15.2 - 1.2, 8, z), (2.4, 21, 2.4), iron)

# ---------------------------------------------------------------- fire
fire = torso.bone('fire', (0, 11, -6))
fire.limb((-5, 12.6, -8.4), (5.4, 12, -5), (2.2, 2.2), mat.driftwood('#8d8078'))
fire.limb((5, 13, -8), (-3, 12.4, -4.4), (2, 2), mat.bark('#5b4a48'))
FL = ["""
...a..
..aa..
..aba.
.abba.
.abcba
abcccb
.bccb.
""", """
...a...
..aa.a.
.aba.a.
.abbaa.
abbcba.
abcccba
abcccba
.bccca.
""", """
..a...
..aa..
.aba..
.abba.
abcba.
bcccba
.bccb.
"""]
for i, (x, z, w, h) in enumerate(((-4, -7, 6, 7), (.4, -6, 7, 8), (4.4, -7.4, 6, 7))):
    b = fire.bone('flame%d' % (i + 1), (x, 12.2, z))
    pal = {'a': (FLAME, 'glow'), 'b': (FLAME2, 'glow'), 'c': (FLAME3, 'glow')}
    clear = mat.custom(SOOT, fn=lambda t: t.cut(np.ones((t.h, t.w), bool)))
    b.plane((x - w / 2, 12.2, z), (w, h, 0), clear).art('north', FL[i], pal, at=(0, 0))
    b.plane((x, 12.2, z - w / 2), (0, h, w), clear).art('west', FL[i], pal, at=(0, 0))

# ---------------------------------------------------------------- the mouth: an oven door that drops like a jaw
torso.cube((-9.4, 19.6, -12.4), (18.8, 2, 3), iron)                                          # frame around the opening
torso.cube((-9.4, 10.6, -12.4), (2.4, 9.4, 3), iron)
torso.cube((7, 10.6, -12.4), (2.4, 9.4, 3), iron)
door = torso.bone('door', (0, 10.8, -12))
door.cube((-7.6, 10.4, -13.8), (15.2, 3, 2.4), iron, faces={'south': door_in})
door.cube((-7.6, 17.8, -13.8), (15.2, 1.9, 2.2), iron, faces={'south': door_in})
for s in (-1, 1):
    door.cube((s * 6.5 - 1.1, 13, -13.7), (2.2, 5.2, 2), iron, faces={'south': door_in})
for i, x in enumerate((-3.7, -1.2, 1.3, 3.8)):
    door.cube((x - .6, 13, -13.3), (1.2, 5.2, 1.2), steel, rot=(0, 0, (0, 2, 0, -6)[i]))
door.cube((-2.6, 11.2, -15.4), (5.2, 1.2, 1.2), brass)
for s in (-1, 1):
    door.cube((s * 2.2 - .5, 11.3, -14.6), (1, 1, 1.4), brass)

# ---------------------------------------------------------------- eyes, brows, nose, moustache
EX, EY = 7.6, 25
for s, sd in ((-1, 'l'), (1, 'r')):
    x = s * EX
    torso.cube((x - 4.5, EY - 3.5, -12.3), (9, 7, 2.4), iron)
    torso.cube((x - 3.5, EY - 4.5, -12.2), (7, 9, 2.2), iron)
    torso.cube((x - 3.5, EY - 3.5, -13), (7, 7, 1.6), enamel).art('north', """
K.....K
.......
.......
.......
.......
-.....-
K-----K
""", {'K': (IRON, 1), '-': '-1'}, at=(0, 0))
    p = torso.bone('pupil_' + sd, (x, EY, -7))
    p.cube((x - 1.5 - .3 * s, EY - 2, -13.6), (3, 4, 1), mat.plain(PUPIL, level=.5)).art('north', """
oo.
o..
...
..-
""", {'o': '#fff6e6', '-': '#7a4a5e'}, at=(0, 0))
    lid = (2, 1.4)[sd == 'l']
    e = torso.bone('eyelid_' + sd, (x, EY + 3.7, -12.6))
    e.cube((x - 3.7, EY + 3.7 - lid, -14), (7.4, lid, 2), eyelid)
    e = torso.bone('underlid_' + sd, (x, EY - 3.7, -12.6))
    e.cube((x - 3.7, EY - 3.7, -13.9), (7.4, .8, 2), iron, tone=.02)
    b = torso.bone('brow_' + sd, (x - s * 1.2, EY + 4.4, -13), (0, 0, (12, -7)[sd == 'r']))
    b.cube((x - 4.4, EY + 3.6, -14.8), (8.8, 2.2, 3), iron, tone=.04)
    b.cube((x + s * 4.2 - 1.6, EY + 3.2, -14.4), (3.2, 1.8, 2.4), iron, rot=(0, 0, -16 * s), tone=.04)
nose = torso.bone('nose', (0, 22.6, -11.5))
nose.cube((-1.5, 20.8, -13), (3, 3, 2), brass)
nose.cube((-2.2, 20.2, -15.6), (4.4, 4, 3.2), brass)
ms = torso.bone('mous_l', (-1, 20.6, -13.6), (0, 6, 0))
ms.cube((-5.4, 18.4, -15.4), (5.2, 3, 2.4), brass, rot=(0, 0, 10))
ms.cube((-9.6, 17.5, -15.2), (5, 2.4, 2), brass, rot=(0, 0, -8))
ms.cube((-11.4, 18.6, -15), (2.2, 3.4, 1.8), brass, rot=(0, 0, -20))
ms.cube((-10, 20.8, -14.9), (2, 1.6, 1.6), brass)
m.mirror('mous_l')

# ---------------------------------------------------------------- crown: cornice, cooktop, bench
crown.cube((-16.6, 28, -13), (33.2, 2.2, 25.6), tile_mat(ys=()), drop='down')
crown.cube((-17.4, 30, -13.8), (34.8, 2.2, 27), frame, drop='down')
crown.cube((-6, 32, 1.6), (22, 4.2, 10.6), tile_mat(xs=(-.5, 5, 10.5)))
for i, (x, z, r) in enumerate(((1.2, -6, 5), (10.8, -6.4, 4), (-8, -6.8, 3.6), (-13.8, -1.2, 2.4))):
    crown.cylinder((x, 32, z), r + .5, .9, soot, sides=8)
    l = crown.bone('lid%d' % (i + 1), (x, 32.6, z), ((2, 0, 0), (0, 0, -4), (-3, 0, 5), (0, 0, 0))[i])
    for q in range(2):
        w = r * 2 * .75
        l.box((x, 33.5 + (i == 0) * .3, z), ((2 * r, 1.8, w), (w, 1.9 + (i == 0) * .6, 2 * r))[q], steel, faces={'down': lid_under})
    l.cube((x - 1, 34.2, z - 1), (2, 2 + (i == 0) * .4, 2), brass)
for x, z, s in ((0, -7, 3), (2.6, -5, 3), (11, -6.4, 3)):
    crown.cube((x - s / 2, 31.6, z - s / 2), (s, 1.4, s), popcorn, rot=(0, 25, 0))

# ---------------------------------------------------------------- the crooked chimney
def tube(b, x, y, z, w, h, mt=pipe, **kw):
    b.cube((x - w / 2, y, z - w * .36), (w, h, w * .72), mt, **kw)
    b.cube((x - w * .36, y + .02, z - w / 2), (w * .72, h - .04, w), mt, **kw)


CX, CZ = -11, 6.2
crown.cube((CX - 5, 32, CZ - 5), (10, 2.4, 10), frame)
c1 = crown.bone('chim1', (CX, 33, CZ), (0, 0, -7))
tube(c1, CX, 33, CZ, 7, 6.4)
tube(c1, CX, 38, CZ, 8.4, 1.5, steel)
c2 = c1.bone('chim2', (CX, 39, CZ), (5, 0, 25))
tube(c2, CX, 38.4, CZ, 6.6, 6)
tube(c2, CX, 43, CZ, 8, 1.5, steel)
c3 = c2.bone('chim3', (CX, 44, CZ), (-5, 0, -30))
tube(c3, CX, 43.2, CZ, 6.2, 5)
cap = c3.bone('cap', (CX, 48, CZ), (-6, 0, 14))
for s in (-1, 1):
    cap.cube((CX + s * 2.4 - .5, 47, CZ - .5), (1, 3, 1), iron)
cap.cube((CX - 5, 49.4, CZ - 5), (10, 1.4, 10), iron)
cap.cube((CX - 3, 50.6, CZ - 3), (6, 1.4, 6), iron)
cap.cube((CX - .8, 51.8, CZ - .8), (1.6, 1.4, 1.6), brass)

# ---------------------------------------------------------------- quilt: cushion on the warm bench, cape down the back
crown.soft((-6.4, 36, .6), (24, 2.4, 12), quilt, r=.8, axes='y')
crown.cube((-6.6, 33.6, .4), (12, 3.4, 1.4), quilt, rot=(0, 0, -3))
for n, x, w, ls, dz in (('a', -6.4, 6, (10, 6, 6), 0), ('b', -.4, 12, (10, 6, 6, 6), .4), ('c', 11.6, 6, (10, 6), .1)):
    par, y, z = crown, 37.6, 12.6 + dz
    names = []
    for i, L in enumerate(ls):                                                             # joints sit on the seams
        q = par.bone('quilt_%s%d' % (n, i + 1), (x + w / 2, y, z), ((-7, 0, {'a': 1.5, 'b': 0, 'c': -1.5}[n]), (4, 0, 0), (5, 0, 0), (4, 0, 0))[i])
        q.cube((x, y - L, z - .2), (w, L, 1.6), quilt, inflate=.12)
        names.append(q.name)
        par, y = q, y - L
    m.spring(names, stiffness=70, damping=8, gravity=.5, drag=.7, max=16, inertia=.8)

# ---------------------------------------------------------------- scarf under the chin
sc = torso.bone('scarf', (0, 10, 0))
sc.cube((-17.4, 7.4, -15), (18, 4, 4), wool, rot=(0, 0, -4))
sc.cube((-1, 7.4, -14.8), (18.4, 4, 4), wool, rot=(0, 0, 5))
sc.cube((-18, 8, -13), (3.4, 4.2, 25), wool)
sc.cube((14.6, 8.4, -13), (3.4, 4.2, 25), wool, rot=(-1.5, 0, 0))
sc.cube((-17, 8, 10.4), (34, 3.6, 3), wool)
sc.cube((-14.6, 6.6, -17), (5.4, 5.4, 3.6), wool_plain, rot=(0, 0, 12))
fr = mat.wool(SAGE, folds=0, stripes=IVORY.tweak(dl=-.05), stripe_every=6, stripe_width=2, ragged=0)
tip = mat.wool(IVORY, folds=0, ragged=2, rag_width=1)
for n, x, k, r, L in (('a', -13.6, 2, (0, 0, -6), 3.1), ('b', -9.8, 2, (0, 0, 14), 2.4)):
    names = sc.chain('tail_%s' % n, k, (x, 7.8, -16.4), (4.4, 1.2, L), fr, axis='-y', first=(-8, 0, r[2]), curve=(5, 0, 0), overlap=.3)
    y = 7.8 - L * k
    names[-1].plane((x - 2.2, y - 1.4, -16.4), (4.4, 1.6, 0), tip)
    m.spring([q.name for q in names], stiffness=50, damping=6, gravity=.5, drag=1.0, max=40)

# ---------------------------------------------------------------- arms of stove pipe, hands of oven mitts
S_, E_, H_ = np.array([16.5, 22.5, -6]), np.array([24, 15.6, -.5]), np.array([25.6, 13.6, -8])
SL, EL, HL = S_ * [-1, 1, 1], np.array([-24.4, 15.6, -1]), np.array([-23.4, 12.4, -10.4])


def arm(sd, s, S, E, H, mt):
    a = torso.bone('arm_' + sd, S)
    for q in range(2):
        a.box((S[0] - s * .6, S[1], S[2]), (2.4 - q * .1, (6.8, 4.8)[q], (4.8, 6.8)[q]), iron)
    a.limb(S, E, 4.4, pipe, grow=1.4)
    f = a.bone('fore_' + sd, E)
    u = (H - E) / np.linalg.norm(H - E)
    f.limb(E - u * 2.5, E + u * 1.8, 5.4, iron)
    f.limb(E, H, 4.8, pipe, grow=.6)
    h = f.bone('hand_' + sd, H)
    f.bone('tele_' + sd, H).limb(H - u * 12, H, 3.4, rod)                               # the pipes are telescopes: this one is hidden until he reaches far
    return a, f, h


a, f, hr = arm('r', 1, S_, E_, H_, mitt_r)
hx, hy, hz = H_
ur = (H_ - E_) / np.linalg.norm(H_ - E_)
hr.limb(H_ - ur * 1.6, H_ + ur * 1.8, 6.9, cuff)
hr.cube((hx - 2.8, hy - 3, hz - 6), (5.6, 6, 5), mitt_r)                                      # palm around the shaft
hr.cube((hx - 3.6, hy - 2.8, hz - 7), (3, 5.6, 5), mitt_r, rot=(0, -12, 0))
hr.cube((hx - 1.4, hy + 1.6, hz - 5.6), (2.8, 4, 2.8), mitt_r, rot=(-10, 0, -14))
a, f, hl = arm('l', -1, SL, EL, HL, mitt_l)
hx, hy, hz = HL
ul = (HL - EL) / np.linalg.norm(HL - EL)
hl.limb(HL - ul * 1.6, HL + ul * 1.8, 6.9, cuff)
hl.cube((hx - 3.2, hy - 2.4, hz - 6.6), (6.4, 5, 6), mitt_l)
hl.cube((hx - 3, hy - 2.8, hz - 10), (6, 4.6, 4.4), mitt_l, rot=(-14, 0, 0))
hl.cube((hx + 1.8, hy + .2, hz - 6.8), (2.8, 3, 4.6), mitt_l, rot=(12, -28, 0))

# ---------------------------------------------------------------- bread peel
GX_, GY, GZ = H_[0], H_[1], H_[2] - 4
peel = hr.bone('peel', (GX_, GY, GZ), (4, 16, -7))
peel.cube((GX_ - .9, 2, GZ - .9), (1.8, 31, 1.8), wood)
peel.cube((GX_ - 2.5, 31, GZ - .7), (5, 3, 1.4), wood)
peel.cube((GX_ - 5, 33.6, GZ - .6), (10, 12, 1.2), mat.wood(WOOD.tweak(dl=.04), plank=5, knots=.2, detail=.8))
peel.cube((GX_ - 4, 45.4, GZ - .55), (8, 1.8, 1.1), wood)
m.decal(ball((GX_, 46, GZ), (7, 5, 3)) & spots(2.4, .55), ramp=IVORY, bones='peel', space='bone')

loaf = peel.bone('prop_loaf', (GX_, 40, GZ))
loaf.soft((GX_ - 4.5, 36, GZ - 4.8), (9, 8, 4.6), crust, r=1, axes='z', solid=False)
loaf.cube((GX_ - .6, 37, GZ - 5.2), (1.2, 6, 1), mat.plain(CORN), rot=(0, 0, 40), solid=False)
loaf.cube((GX_ - .6, 37, GZ - 5.1), (1.2, 6, 1), mat.plain(CORN), rot=(0, 0, -50), solid=False)

# ---------------------------------------------------------------- waiter's towel on the left forearm
mid = EL * .46 + HL * .54
u = (HL - EL) / np.linalg.norm(HL - EL)
tw = m['fore_l'].bone('towel1', tuple(mid))
tw.limb(mid - u * 1.8, mid + u * 1.8, 6, towel)
t1 = tw.bone('towel2', tuple(mid + [-1, -2.4, 0]), (0, -35, 0))
t1.cube(tuple(mid + [-3.2, -8.4, -2.8]), (1.2, 7, 5.6), towel)
t2 = t1.bone('towel3', tuple(mid + [-2.6, -8.4, 0]))
t2.cube(tuple(mid + [-3.2, -12.4, -2.8]), (1.2, 4.4, 5.6), towel)
m.spring(['towel2', 'towel3'], stiffness=55, damping=6, gravity=.5, drag=1, max=50)

# ---------------------------------------------------------------- eighty years under water
for x, y, z, k in ((-16.9, 5, 8, 3), (-17.2, 6.6, 10.4, 2), (-13, 5.2, 12, 2.4), (-10.6, 6, 12, 1.6)):
    body.cube((x - k / 2, y, z - k / 2), (k, k * .8, k), barnacle, rot=(0, 20, 8))

m.spring(['chim1', 'chim2', 'chim3'], stiffness=190, damping=11, gravity=0, drag=.15, max=9, inertia=.9)
m.spring('cap', stiffness=160, damping=8, gravity=0, drag=.3, max=12, inertia=.6)
m.spring(['mous_l', 'mous_r'], stiffness=170, damping=9, gravity=0, drag=.1, max=12, inertia=.6)
m.look('torso', .12, .16)
m.look('pupil_l', .28, .3)
m.look('pupil_r', .28, .3)
m.aim('torso')
m.socket('muzzle', 'crown', (1.2, 34, -6))
m.socket('head', 'torso', (0, 23, -10))
m.socket('chest', 'torso', (0, 16, 0))
m.socket('overhead', 'root', (0, 58, 0))
m.socket('feet', 'root', (0, 0, 0))
m.socket('smoke', 'chim3', (CX, 49, CZ))
m.socket('seat', 'crown', (5.5, 38.4, 5.5))
m.socket('door', 'torso', (0, 15, -16))
m.socket('peel', 'peel', (GX_, 40, GZ - 3))

if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kafel_clips_wip.py')):
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kafel_clips_wip.py')).read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kafel_clips_end.py')).read())
m.save()
