"""Kafel's feast: three tables from three lost houses pushed together under one cloth, food for twenty, and one chair nobody sits on.

Facing -Z = away from the cook. The chair stands in the middle on the +Z side; its glow (bone chair_glow) is hidden until the code shows it.
Flames are seafoam like his own fire. The cat has stepped out of the picture on his side.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('kafel_stol', tex=(256, 256), gradient=.35)

# ================================================================ palette: the same as on Kafel
IVORY = ramp(['#83656a', '#ad9189', '#cdb9a1', '#e2d3b6', '#efe5cc', '#f8f1df'])
INK = ramp('#6d4450', dark=.20, light=.17, cool=320, warm=40, shift=18)
IRON = metal_ramp('#45424d')
PLUM = ramp('#774861', dark=.24, light=.17, cool=300, warm=30, shift=22)
ROSE = ramp('#b98a8a', dark=.26, light=.14, cool=330, warm=70)
BRASS = metal_ramp('#a98446')
SAGE = ramp('#6f9886', dark=.26, light=.18, cool=250, warm=110)
WOOD = ramp('#a87f56', dark=.27, light=.16, cool=340)
CHERRY = ramp('#7f4c42', dark=.24, light=.16, cool=320, warm=40)
CRUST = ramp(['#5e3222', '#8a4d2c', '#b57239', '#d5964c', '#ecb869', '#f7d797'])
CRUMB = ramp(['#c79a62', '#e6c78d', '#f5e2b4', '#fdf3d6'])
FISH = ramp(['#4c2f2c', '#7d4a34', '#b06f42', '#d29a5c', '#e8bf82', '#f6dfae'])
LEMON = ramp('#e3c65f', dark=.22, light=.14, cool=40)
GREEN = ramp('#7d9455', dark=.26, light=.16, cool=170, warm=90)
BOTTLE = ramp('#4f7a68', dark=.24, light=.24, cool=220, warm=120)
WAX = ramp('#efe2c4', dark=.22, light=.05, cool=20)
FLAME, FLAME2, FLAME3 = '#4fc3a0', '#93ecc9', '#e2fff0'


def st(r):
    return 1.0 / len(r)


def linen_fn(t):
    """Best tablecloth: a runner of stitched diamonds down the middle, cross-stitch along the hem, one old wine stain."""
    s = st(IVORY)
    x, y, z = t.bpos[..., 0], t.bpos[..., 1], t.bpos[..., 2]
    t.add(t.noise(5, salt=1), .3 * s)
    if t.face == 'up':
        a, b = np.floor(x + 200).astype(int), np.abs(z)
        t.set((b > 8.4) & (b < 9.5), ramp=PLUM, add=-.02)
        run = b < 4.5
        t.set(run, ramp=SAGE, add=-.08)
        t.set(run & (b > 3.4), ramp=IVORY, add=-.1)
        d = np.abs(a % 10 - 5) + np.floor(b)
        t.set(run & (d == 2), ramp=IVORY, add=-.06, lock=True)
        t.set(run & (d < 1), ramp=ROSE, add=0, lock=True)
        t.add((a % 16 == 3) & ~run, -.8 * s)                                              # creases from the drawer
        t.add((a % 16 == 4) & ~run, .5 * s)
        r = np.hypot(x + 33, z + 7)
        t.set((r < 2.6) & (r > 1.4), ramp=ROSE, add=.02)
        return
    if not t.side or t.h < 3:
        return
    up = t.h - 1 - t.v
    h = np.floor((x if abs(t.nl[2]) > .5 else z) + 200).astype(int)
    fold = (h + (t.v > t.h * .5) * 1) % 7
    t.add(fold == 0, -1.0 * s)
    t.add(fold == 1, .6 * s)
    t.set(up == 0, ramp=PLUM, add=-.05)
    t.set((up == 2) & (h % 4 == 0) | (up == 3) & (h % 4 != 2) & (h % 2 == 1) | (up == 4) & (h % 4 == 2), ramp=PLUM, add=.02, lock=True)
    t.set((up == 3) & (h % 4 == 0), ramp=ROSE, add=.04, lock=True)


def door_fn(t):
    """A front door that lost its house: panels, peeling sage paint."""
    s = st(SAGE)
    t.set(t.blobs(3.2, .2, salt=5) & (t.border < 3), ramp=WOOD, add=-.03)
    if t.face == 'up':
        z, x = np.abs(t.bpos[..., 2]), t.bpos[..., 0]
        for a, b in ((25, 41), (45, 60)):
            on = (z > 1.4) & (z < 8.6) & (x > a) & (x < b)
            rim = on & ((z < 2.4) | (z > 7.6) | (x < a + 1) | (x > b - 1))
            t.add(rim, -1.4 * s)
            t.add(on & ~rim, .5 * s)


def paint_flowers(t):
    s = st(CHERRY)
    t.add(t.noise(4, 7, salt=2), .3 * s)


def roast(t):
    """Crisp skin, scored three times."""
    s = st(FISH)
    x, y = t.bpos[..., 0], t.bpos[..., 1]
    if abs(t.nl[0]) < .5:
        for q in (-6.5, -2.5, 1.5):
            d = np.floor(x - q + (y - 16) * .5)
            t.set((d == 0) & (y > 17.4), ramp=FISH, level=.26, lock=True)
    t.add(y < 16.9, -.9 * s)


def tureen_fn(t):
    if not t.side:
        return
    up = t.h - 1 - t.v
    h = t.u + int(abs(t.nl[0]) > .5) * 2
    t.set((up == 2) & (h % 3 != 0) | (up == 1) & (h % 3 == 1), ramp=INK, add=.12, lock=True)


linen = mat.custom(IVORY, fn=linen_fn, level=.70, contact=.5, name='linen')
cherry = mat.wood(CHERRY, plank=0, knots=.1, detail=.8, level=.52)
cherry_top = mat.wood(CHERRY, plank=7, knots=.1, detail=.7, level=.56)
oak = mat.wood(WOOD, plank=6, knots=.3, detail=.9)
oak1 = mat.wood(WOOD, plank=0, knots=.2, detail=.8)
drift = mat.driftwood(WOOD.mix('#9a8f88', .5))
doorm = mat.custom(SAGE, fn=door_fn, level=.55, name='door')
iron = mat.iron(IRON, hammered=.3, shine=.4)
brass = mat.brass(BRASS, shine=.8, hammered=.2, level=.54)
glaze = mat.shell(IVORY, gloss=.5, level=.70, ao=.5)
soup = mat.custom(IVORY, fn=tureen_fn, level=.68, name='tureen')
crust = mat.shell(CRUST, gloss=.3, level=.58)
crumb = mat.bone(CRUMB, level=.68, ao=.2, contact=.2)
fishm = mat.custom(FISH, fn=roast, level=.56, name='fish')
fin = mat.kelp(FISH, level=.42)
lemon = mat.plain(LEMON, level=.62, ao=.3)
dill = mat.moss(GREEN, level=.5)
bottle = mat.shell(BOTTLE, gloss=1, level=.42)
wax = mat.plain(WAX, level=.7, ao=.3, contact=.3)
quilt = mat.cloth(PLUM, folds=0, weave=0, stripes=ROSE, stripe_every=4, stripe_width=1, level=.56)
wool = mat.wool(SAGE, folds=.2, stripes=IVORY.tweak(dl=-.05), stripe_every=5, stripe_width=2, level=.56)
chairm = mat.custom(CHERRY, fn=paint_flowers, level=.56, edge=.9, name='chair')
pickle = mat.shell(GREEN, gloss=.4, level=.5)

root = m.bone('root')


def plate(b, frm, size, r=1.6, mt=None):
    (x, y, z), (w, h, d) = frm, size
    b.cube((x + r, y, z), (w - 2 * r, h, d), mt or glaze)
    b.cube((x, y, z + r), (w, h - .05, d - 2 * r), mt or glaze)


# ================================================================ three tables that never met before
A = root.bone('tab_a', (-42, 0, 0), (0, 1.2, 0))
A.cube((-64, 11.4, -11), (43, 2.2, 22), cherry_top)
A.cube((-61, 8.8, -9), (38, 3, 18), cherry, drop='up')
for x in (-59.5, -26):
    for z in (-8, 8):
        A.cube((x - 1.6, 0, z - 1.6), (3.2, 9.4, 3.2), cherry)
        if x < -30:
            A.cube((x - 2.2, 3.4, z - 2.2), (4.4, 2.6, 4.4), cherry, tone=.05)
B = root.bone('tab_b', (0, 0, 0), (0, -.6, 0))
B.cube((-22, 11.8, -11), (44, 2.2, 22), oak)
for x in (-17, 17):
    B.cube((x - 2, 0, -9.6), (4, 11.8, 19.2), oak1)
C = root.bone('tab_c', (42, 0, 0), (0, -2, .8))
C.cube((21, 11.2, -10.4), (43, 2.2, 20.8), doorm)
C.cube((27, 13, -10.9), (5, .8, 3.4), iron)
C.cube((52, 13, -10.9), (5, .8, 3.4), iron)
C.cube((42.4, 13, 5.4), (1.6, 1.8, 4), brass)
for x in (29, 55):                                                                         # fish barrels for legs
    C.cube((x - 5, 0, -6.6), (10, 11.2, 13.2), drift)
    C.cube((x - 6, 2.4, -7.2), (12, 6.4, 14.4), drift)
    C.cube((x - 6.3, 4.6, -7.5), (12.6, 1.6, 15), iron)

# ================================================================ the cloth
cloth = B.bone('cloth', (-14, 14, 0))
cloth.cube((-57, 13.9, -11.6), (84, 1, 23.2), linen, drop='down')
for i, (x, w, L, rx, rz) in enumerate(((-57, 18, 8, 5, 0), (-39, 16, 6.6, 9, 0), (-23, 18, 8.4, 4, 0), (-5, 15, 7.4, 8, 0), (10, 17, 5.6, 6, -4))):
    f = cloth.bone('cloth_f%d' % (i + 1), (x + w / 2, 14.6, -11.4), (rx, 0, rz))
    f.cube((x, 14.6 - L, -11.9 - i % 2 * .4), (w, L, 1), linen, inflate=.05)
for i, (x, w, L, rx, rz) in enumerate(((-57, 20, 7.4, -5, 0), (-37, 21, 8.6, -8, 0), (-16, 27, 4.6, -12, 0), (11, 16, 7, -5, 3))):
    f = cloth.bone('cloth_b%d' % (i + 1), (x + w / 2, 14.6, 11.4), (rx, 0, rz))
    f.cube((x, 14.6 - L, 10.9 + i % 2 * .4), (w, L, 1), linen, inflate=.05)
f = cloth.bone('cloth_e', (-56.8, 14.6, 0), (0, 0, -6))
f.cube((-57.6, 7, -11), (1, 7.6, 22), linen, inflate=.05)
f.cube((-57.9, 4.6, -3), (.8, 8, 6), wool, inflate=.05)

# ================================================================ the food; every dish is its own bone and can hop
T = 14.9
FL = """
..a..
..aa.
.aba.
.abba
abcba
.bcb.
"""
clear = mat.custom(IRON, fn=lambda t: t.cut(np.ones((t.h, t.w), bool)))


def flame(par, n, x, y, z):
    b = par.bone('flame%d' % n, (x, y, z))
    pal = {'a': (FLAME, 'glow'), 'b': (FLAME2, 'glow'), 'c': (FLAME3, 'glow')}
    b.plane((x - 2.5, y, z), (5, 6, 0), clear).art('north', FL, pal, at=(0, 0))
    b.plane((x, y, z - 2.5), (0, 6, 5), clear).art('west', FL, pal, at=(0, 0))


# a candle that has used up its bottle
b = root.bone('dish_butla', (-51, T, 4), (0, 0, 3))
b.cube((-53.2, T, 1.8), (4.4, 6, 4.4), bottle)
b.cube((-52.2, T + 5.6, 2.8), (2.4, 3, 2.4), bottle)
b.cube((-52.8, T + 7.4, 2.4), (3.4, 2.4, 3.2), wax)
b.cube((-51.8, T + 9.4, 3.2), (1.6, 1.6, 1.6), wax)
flame(b, 1, -51, T + 10.8, 4)

# soup for everybody
b = root.bone('dish_zupa', (-41, T, -2))
b.cube((-44.4, T - .4, -5.4), (6.8, 2, 6.8), glaze)
plate(b, (-46.5, T + 1.4, -7.5), (11, 5.8, 11), 2, soup)
b.cube((-48.4, T + 4, -3.4), (15, 1.6, 2.8), glaze)
l = b.bone('pokrywa', (-41, T + 7, 2), (0, 0, 7))
plate(l, (-46, T + 7, -7), (10, 1.6, 10))
l.cube((-44, T + 8.4, -5), (6, 1.4, 6), glaze)
l.cube((-42, T + 9.6, -3), (2, 1.6, 2), mat.plain(PLUM))
b.limb((-37.4, T + 6, -3.4), (-34.6, T + 11.4, -4.6), 1.2, brass)

# bread, already cut
b = root.bone('dish_chleb', (-25, T, 1), (0, 14, 0))
b.cube((-32.5, T, -3.6), (15, 1.2, 9.4), oak1)
b.cube((-31.6, T + 1.1, -2.6), (7, 5.4, 7.2), crust)
b.cube((-30.8, T + 5.8, -1.8), (5.6, 1.4, 5.6), crust)
b.cube((-24.9, T + 1.4, -2), (.8, 4.6, 6), crumb)
for i, r in enumerate((-22, -48)):
    b.cube((-23.4 + i * 2.6, T + 1, -2.4), (1.5, 5.4, 6.4), crust, rot=(0, 0, r), pivot=(-23 + i * 2.6, T + 1, 0), faces={'ew': crumb}, solid=False)

# the fish
b = root.bone('dish_ryba', (-3, T, -4.5), (0, -5, 0))
b.cube((-17, T, -9.4), (28, 1.2, 9.4), glaze)
b.cube((-15, T, -10.4), (24, 1, 11.4), glaze)
b.cube((-10, T + 1.2, -7), (14, 4.6, 4.6), fishm)
b.cube((-8.6, T + 1.2, -7.5), (10.4, 3.8, 5.6), fishm)
b.cube((-8.4, T + 5, -6.6), (9.6, 1.6, 3.8), fishm)
b.cube((3.4, T + 1.8, -6.4), (4.6, 3.2, 3.4), fishm)
b.cube((7, T + 2.3, -5.8), (2.4, 2.2, 2.2), fishm)
b.cube((-14.4, T + 1.3, -6.8), (5, 4.2, 4.2), mat.plain(FISH, level=.6)).art('north', """
.....
.o...
.....
-....
""", {'o': '#f8f1df', '-': '#4c2f2c'}, at=(0, 0))
b.cube((-16.4, T + 1.5, -6.2), (2.4, 3, 3), mat.plain(FISH, level=.52))
b.cube((-6, T + 6.4, -5.2), (6.4, 1.6, 1), fin)
for s_, a_ in ((1, 26), (-1, -26)):
    b.cube((8.6, T + 2.4, -5.2), (4.6, 2, 1), fin, rot=(0, 0, a_), pivot=(8.6, T + 3.4, -4.7))
for x, z, r in ((-11, -9.2, 10), (-4.6, -9.6, -14), (2.4, -9.2, 24)):
    b.cube((x, T + 1, z), (3.2, .8, 2.6), lemon, rot=(16, r, 0), solid=False)
b.cube((-2, T + 1, -2.4), (6, 1.4, 1.8), dill, rot=(0, 6, 0), solid=False)

# the place that is laid for whoever is missing
b = root.bone('dish_nakrycie', (0, T, 7.4))
plate(b, (-4.4, T, 3), (8.8, .9, 7.6))
b.cube((-2, T + .8, 4.6), (4, 1.4, 4), mat.linen(IVORY, stripes=PLUM, stripe_every=3, stripe_width=1, folds=0, weave=0, level=.66), rot=(0, 24, 0))
b.cube((5.6, T, 3.8), (1, .5, 6), brass, solid=False)
b.cube((-7, T, 3.6), (1, .5, 6.4), brass, solid=False)

# the tallest thing on the table
b = root.bone('dish_swiecznik', (17, T, -1), (0, 24, 0))
plate(b, (13.4, T, -4.6), (7.2, 1.2, 7.2), 1.8, iron)
b.cube((16.2, T + 1, -1.8), (1.6, 10, 1.6), iron)
b.cube((10.6, T + 6.4, -1.7), (12.8, 1.4, 1.4), iron)
for i, (x, y, h) in enumerate(((11.2, 7, 2.6), (17, 10.6, 4), (22.8, 7, 1.8))):
    b.cube((x - 1.7, T + y, -2.7), (3.4, 1, 3.4), iron)
    b.cube((x - 1.1, T + y + .8, -2.1), (2.2, h, 2.2), wax)
    flame(b, i + 2, x, T + y + .6 + h, -1)

# dumplings, obwarzanki, pickles, on the bare door
D = 13.6
b = root.bone('dish_pierogi', (31, D, -3))
plate(b, (25.4, D, -8), (11.2, 1.4, 10))
for x, z, y, r in ((28, -5.4, 1, 10), (32, -5, 1, -20), (33.4, -1.4, 1, -6), (30.6, -3.4, 2.6, 16)):
    b.cube((x - 2, D + y, z - 1.3), (4, 1.8, 2.6), mat.plain(CRUMB, level=.62), rot=(8, r, 0), solid=False)
b = root.bone('dish_ogorki', (43, D, -3))
b.cube((40.8, D, -5.2), (4.4, 6.4, 4.4), pickle)
b.cube((41.3, D + 6.2, -4.7), (3.4, 1.2, 3.4), mat.cloth(ROSE, folds=0, weave=0, stripes=IVORY, stripe_every=2, level=.6))
b = root.bone('dish_kubek', (24.5, T, 7))
b.cube((23, T - .9, 5.4), (3.6, 4.4, 3.6), glaze).art('north', '#w#w', {'#': (INK, 3), 'w': (INK, 3)}, at=(0, 1))
b.cube((26.4, T, 6.6), (1.8, 2.4, 1), glaze)

# ================================================================ the cat from the picture, waiting for the fish to be left alone
FUR = IVORY
cat_f = mat.fur(FUR, level=.70, density=.25)
patch = mat.fur(INK, level=.5, density=.3)
c = root.bone('kot', (53, D, 1), (0, 62, 0))
c.cube((50, D, -1.4), (6, 5, 6.6), cat_f)
c.cube((50.4, D + 2.6, -2.2), (5.2, 6, 5), cat_f, rot=(-14, 0, 0))
c.cube((49.6, D, .6), (6.8, 3.6, 4.4), patch)
c.cube((50.6, D, -3), (1.8, 3.6, 2), cat_f)
c.cube((53.6, D, -3), (1.8, 3.6, 2), cat_f)
h = c.bone('kot_glowa', (53, D + 8, -.6))
h.cube((49.8, D + 6.8, -4.6), (6.4, 5, 5), cat_f).art('north', """
#....#
#....#
.o..o.
..pp..
......
""", {'#': (INK, 2), 'o': '#33202c', 'p': (ROSE, 2)}, at=(0, 0))
h.cube((49.8, D + 11.2, -2.6), (2, 2, 1.2), patch, rot=(0, 0, 8))
h.cube((54.2, D + 11.2, -2.6), (2, 2, 1.2), patch, rot=(0, 0, -8))
h.cube((51.6, D + 7, -5.2), (2.8, 1.6, 1), cat_f)
c.chain('ogon', 3, (53, D + 1, 4.8), (1.8, 1.8, 3.4), lambda i: patch if i != 1 else cat_f, axis='z', first=(-34, -20, 0), curve=(24, -10, 0), overlap=.4)

# ================================================================ the chair: a mountain "zydel" with a heart cut in its back
ch = root.bone('chair', (0, 0, 24), (0, 7, 0))
for sx in (-1, 1):
    for z0, z1 in ((18.6, 20), (29.4, 28)):
        ch.limb((sx * 6, 0, z0), (sx * 4.6, 9, z1), 2, chairm)
ch.cube((-6.6, 8.4, 18), (13.2, 1.8, 12), chairm)
ch.soft((-5.6, 10, 18.6), (11.2, 1.8, 9.4), quilt, r=1)
bk = ch.bone('chair_back', (0, 10, 29), (-9, 0, 0))
bk.cube((-3.5, 9.6, 28.2), (7, 4.6, 1.8), chairm)
HEART = """
.w.........w.
..w..XX.XX..w
.w..XXXXXXX..
.o..XXXXXXX.o
..w..XXXXX..w
.....rXXX....
...r...X...r.
...wr.....rw.
"""
p = bk.cube((-6.5, 13.4, 28.1), (13, 8, 2), chairm)
for fc in ('north', 'south'):
    p.art(fc, '\n'.join(r.ljust(13, '.') for r in HEART.strip('\n').split('\n')), {'X': 'cut', 'w': (IVORY, 4), 'r': (ROSE, 3), 'o': (SAGE, 4)}, at=(0, 0))
bk.cube((-5, 21, 28.2), (10, 2.6, 1.8), chairm)
bk.cube((-2.6, 23, 28.3), (5.2, 1.8, 1.6), chairm)
for s in (-1, 1):
    bk.cube((s * 6 - 1.2, 20.6, 28), (2.4, 2.4, 2.2), chairm, rot=(0, 0, s * -20))

g = bk.bone('chair_glow', (0, 18, 29))                                                       # shown by code when the seat is ready
G = {'a': (FLAME, 'glow'), 'b': (FLAME2, 'glow'), 'c': (FLAME3, 'glow')}
hp = g.plane((-3.5, 14.4, 29), (7, 7, 0), clear)
hp.art('north', """
.......
.bb.bb.
bccbccb
bcccccb
.bcccb.
..bcb..
...b...
""", G, at=(0, 0))
for (x, y, w, hh) in ((-7.4, 13.4, 1, 8), (6.4, 13.4, 1, 8)):
    g.plane((x, y, 29), (w, hh, 0), mat.flat(FLAME2, glow=1))
g.plane((-2.6, 25, 29), (5.2, 1, 0), mat.flat(FLAME3, glow=1))

# somebody else's stool, still pushed in
s = root.bone('stolek', (-40, 0, 16), (0, 20, 0))
s.cube((-44.6, 7.4, 11.4), (9.2, 1.6, 9.2), oak1)
s.cube((-44, 8.8, 12), (8, 1.4, 8), wool)
for x, z in ((-43.4, 12.8), (-36.6, 12.8), (-40, 19)):
    s.limb((x, 0, z), (x * .5 - 20, 7.8, z * .5 + 8), 1.8, oak1)

m.hide('chair_glow')
m.socket('chair', 'chair', (0, 11.6, 23))
m.socket('zupa', 'dish_zupa', (-41, T + 9, -2))
m.socket('chest', 'root', (0, 14, 0))
m.socket('overhead', 'root', (0, 34, 0))

# ================================================================ motion
DISH = ['dish_butla', 'dish_zupa', 'dish_chleb', 'dish_ryba', 'dish_nakrycie', 'dish_swiecznik', 'dish_pierogi', 'dish_ogorki', 'dish_kubek']
FRONT = ['cloth_f%d' % i for i in range(1, 6)]
REAR = ['cloth_b%d' % i for i in range(1, 5)]
TAIL = ['ogon1', 'ogon2', 'ogon3']

c = m.clip('idle', 4.8, loop=True)
for i in range(4):
    c.sway('flame%d' % (i + 1), 'y', .13, (.3, .4, .32, .48)[i], phase=i * .3, channel='scale', bias=0)
    c.sway('flame%d' % (i + 1), 'z', 7, (.8, .6, .96, .69)[i], phase=i * .21)
for i, b in enumerate(FRONT):
    c.sway(b, 'x', 1.6, 2.4, phase=i * .17)
for i, b in enumerate(REAR):
    c.sway(b, 'x', -1.6, 2.4, phase=.4 + i * .17)
c.sway('cloth_e', 'z', 2, 2.4, phase=.2)
c.chain(TAIL, 'y', 13, 2.4, lag=.12, grow=1.3)
c.rot('kot_glowa', {0: (0, 0, 0), .9: (4, 6, 0), 1.3: (2, -34, 6), 2.3: (2, -36, 4), 2.6: (10, 4, -4), 3.1: (16, 6, 0), 4.2: (12, 4, 2)})
c.pos('kot_glowa', {0: (0, 0, 0), 2.6: (0, 0, -.4), 3.1: (0, -.5, -1.4), 4.2: (0, -.4, -1.2)})
c.squash('kot', {0: 1, 1.2: 1.02, 2.4: 1, 3.6: 1.02}, axis='y')
c.rot('pokrywa', [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (1.58, (0, 0, 6), 'out_quad'), (1.68, (0, 0, -1)), (1.76, (0, 0, 4)), (1.9, (0, 0, 0)), (3.7, (0, 0, 0)), (3.78, (0, 0, 4)), (3.9, (0, 0, 0))])
c.sway('chair_glow', 'x', .07, 1.2, channel='scale').sway('chair_glow', 'y', .07, 1.2, channel='scale')

# it lands: everything on it is in the air for a moment
c = m.clip('spawn', 1.1)
c.squash('root', [(0, .72), (.07, .8), (.17, 1.09, 'out_quad'), (.28, .97), (.4, 1)])
c.mark('hit', 0)
for i, b in enumerate(DISH):
    up, t0 = (8, 5, 6, 7, 3, 9, 6, 8, 10)[i], .16 + .015 * (i * 5 % 7)
    r = ((0, 30, 12), (5, 0, -8), (8, -20, 10), (0, 9, 11), (0, 20, 6), (4, 0, -12), (-10, 30, 8), (12, 0, 16), (20, 60, -20))[i]
    c.pos(b, [(0, (0, -1, 0)), (t0, (0, up, 0), 'out_quad'), (t0 * 2.3, (0, 0, 0), 'in_quad'), (t0 * 2.3 + .07, (0, up * .16, 0), 'out_quad'), (t0 * 2.3 + .15, (0, 0, 0), 'in_quad')])
    c.rot(b, [(0, (0, 0, 0)), (t0, r, 'out_quad'), (t0 * 2.3, tuple(-q * .3 for q in r), 'in_quad'), (t0 * 2.3 + .15, (0, 0, 0))])
c.rot('pokrywa', [(0, (0, 0, 0)), (.2, (0, 0, -50), 'out_quad'), (.46, (0, 0, 14), 'in_quad'), (.56, (0, 0, -4)), (.66, (0, 0, 0))])
c.pos('pokrywa', [(0, (0, 0, 0)), (.2, (0, 5, 0), 'out_quad'), (.46, (0, 0, 0), 'in_quad')])
for i, b in enumerate(FRONT + REAR):
    s = 1 if b in FRONT else -1
    c.rot(b, [(0, (s * 85, 0, 0)), (.16 + i % 3 * .02, (s * 60, 0, 0), 'out_quad'), (.42, (s * -10, 0, 0)), (.6, (s * 7, 0, 0)), (.8, (0, 0, 0))])
c.rot('cloth_e', [(0, (0, 0, -70)), (.42, (0, 0, 8)), (.6, (0, 0, -4)), (.8, (0, 0, 0))])
c.pos('kot', [(0, (0, 0, 0)), (.2, (0, 13, 0), 'out_quad'), (.44, (0, 0, 0), 'in_quad')])
c.rot('kot', [(0, (0, 0, 0)), (.2, (-14, 24, 0), 'out_quad'), (.44, (6, -4, 0), 'in_quad'), (.6, (0, 0, 0))])
c.squash('kot', [(0, .8), (.14, 1.3, 'out_quad'), (.44, 1.1), (.5, .7, 'out_quad'), (.64, 1.05), (.78, 1)])
c.chain(TAIL, 'x', 24, .4, lag=.1)
c.pos('chair', [(0, (0, 0, 16)), (.3, (0, 3, 13), 'out_quad'), (.62, (0, 0, 0), 'in_out_cubic')])
c.rot('chair', [(0, (-16, 0, 0)), (.3, (-22, 12, 6), 'out_quad'), (.62, (10, 0, 0), 'in_quad'), (.74, (-3, 0, 0)), (.84, (0, 0, 0))])
c.pos('stolek', [(0, (0, 0, 0)), (.14, (0, 4, 2), 'out_quad'), (.32, (0, 0, 0), 'in_quad')])
c.rot('stolek', [(0, (0, 0, 0)), (.14, (12, 0, -10), 'out_quad'), (.32, (0, 0, 0), 'in_quad')])
for i in range(4):
    t0 = .56 + i * .07
    c.scale('flame%d' % (i + 1), [(0, (.01, .01, .01)), (t0, (.01, .01, .01)), (t0 + .08, (1.4, 1.8, 1.4), 'out_quad'), (t0 + .2, (.9, .85, .9)), (t0 + .3, (1, 1, 1))])
    c.mark('flame', t0)

# somebody shoots at dinner
c = m.clip('hit', .32)
c.squash('root', [(0, 1), (.04, .95, 'out_quad'), (.13, 1.03), (.24, 1)])
for i, b in enumerate(DISH):
    s = 1 if i % 2 else -1
    c.pos(b, [(0, (0, 0, 0)), (.07, (0, 1.6 + i % 3, 0), 'out_quad'), (.17, (0, 0, 0), 'in_quad')])
    c.rot(b, [(0, (0, 0, 0)), (.07, (3 * s, 0, 7 * s), 'out_quad'), (.17, (0, 0, -4 * s)), (.28, (0, 0, 0))])
c.squash('kot', [(0, 1), (.06, .75, 'out_quad'), (.18, 1.06), (.3, 1)])
for b in FRONT:
    c.rot(b, [(0, (0, 0, 0)), (.08, (16, 0, 0), 'out_quad'), (.2, (-4, 0, 0)), (.32, (0, 0, 0))])

# broken in the middle: the two ends fall towards each other, the cat leaves
c = m.clip('death', 1.0)
c.rot('tab_a', [(0, (0, 0, 0)), (.1, (0, 0, 3), 'out_quad'), (.34, (0, 4, -15), 'in_quad'), (.44, (0, 4, -12)), (.54, (0, 4, -14))])
c.pos('tab_a', [(0, (0, 0, 0)), (.1, (0, 1.5, 0), 'out_quad'), (.34, (4, -3.4, 0), 'in_quad')])
c.rot('tab_c', [(0, (0, 0, 0)), (.1, (0, 0, -3), 'out_quad'), (.36, (0, -5, 15), 'in_quad'), (.46, (0, -5, 12)), (.56, (0, -5, 14))])
c.pos('tab_c', [(0, (0, 0, 0)), (.1, (0, 1.5, 0), 'out_quad'), (.36, (-4, -3.4, 0), 'in_quad')])
c.pos('tab_b', [(0, (0, 0, 0)), (.08, (0, 2, 0), 'out_quad'), (.34, (0, -9.4, 0), 'in_quad'), (.42, (0, -8.4, 0)), (.5, (0, -9.2, 0))])
c.rot('tab_b', [(0, (0, 0, 0)), (.34, (5, 3, 4), 'in_quad')])
c.squash('cloth', [(0, 1), (.34, .7), (.5, .8)])
for i, b in enumerate(DISH):
    s = 1 if i % 2 else -1
    x = (12, 9, 8, 0, 3, -6, -9, -12, -5)[i]
    c.pos(b, [(0, (0, 0, 0)), (.2 + i % 3 * .03, (x * .5, 13 + i * 7 % 9, s * 6), 'out_quad'), (.62 + i % 4 * .04, (x, -12.6, s * 17), 'in_quad')])
    c.rot(b, [(0, (0, 0, 0)), (.62 + i % 4 * .04, (s * (130 + i * 23), i * 40, s * 150), 'linear')])
for i in range(4):
    c.scale('flame%d' % (i + 1), [(0, (1, 1, 1)), (.12, (.01, .01, .01))])
c.pos('kot', [(0, (0, 0, 0)), (.1, (0, -1, 0)), (.38, (13, 15, 6), 'out_quad'), (.78, (32, -13, 14), 'in_quad'), (1, (44, -13, 18), 'linear')])
c.rot('kot', [(0, (0, 0, 0)), (.1, (14, 0, 0)), (.38, (-20, -130, 0), 'out_quad'), (.78, (16, -160, 0)), (1, (0, -160, 0))])
c.squash('kot', [(0, 1), (.1, .65), (.26, 1.35, 'out_quad'), (.74, 1.15), (.82, .7), (.94, 1.1)])
c.chain(TAIL, 'x', 20, .5, lag=.1)
c.rot('chair', [(0, (0, 0, 0)), (.12, (8, 0, 0), 'out_quad'), (.55, (-82, 10, 6), 'in_quad'), (.64, (-74, 10, 6)), (.74, (-84, 10, 6))])
c.pos('chair', [(0, (0, 0, 0)), (.55, (0, 2.4, 6), 'in_quad')])
c.rot('stolek', [(0, (0, 0, 0)), (.18, (-20, 0, 20)), (.5, (-10, 20, 88), 'in_quad')])
c.pos('stolek', [(0, (0, 0, 0)), (.18, (0, 5, 3), 'out_quad'), (.5, (0, 3, 7), 'in_quad')])
c.mark('crack', .02).mark('hit', .34)

# dinner is over: a hop, and it is gone in its own steam
c = m.clip('leave', .6)
c.squash('root', [(0, 1), (.14, .82, 'out_quad'), (.3, 1.22, 'out_quad'), (.44, 1.1), (.6, 1)])
c.pos('root', [(0, (0, 0, 0)), (.14, (0, 0, 0)), (.44, (0, 9, 0), 'out_quad'), (.6, (0, 8, 0))])
for b in ('tab_a', 'tab_b', 'tab_c', 'chair', 'stolek', 'kot') + tuple(DISH):
    c.scale(b, [(0, (1, 1, 1)), (.3, (1, 1, 1)), (.58, (.01, .01, .01), 'in_quad')])
for i, b in enumerate(DISH):
    c.pos(b, [(0, (0, 0, 0)), (.14, (0, -1, 0)), (.4, (0, 5 + i * 3 % 5, 0), 'out_quad'), (.6, (0, 8, 0))])
    c.rot(b, [(0, (0, 0, 0)), (.14, (0, 0, 0)), (.6, (0, (90, -120)[i % 2], (14, -18)[i % 2]))])
for i in range(4):
    c.scale('flame%d' % (i + 1), [(0, (1, 1, 1)), (.1, (.01, .01, .01))])
for b in FRONT + REAR:
    c.rot(b, [(0, (0, 0, 0)), (.14, (0, 0, 0)), (.3, (-14 if b in FRONT else 14, 0, 0)), (.6, (50 if b in FRONT else -50, 0, 0))])
m.save()
