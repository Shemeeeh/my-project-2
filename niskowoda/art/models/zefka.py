"""Zefka and Gruda: a paper kite that is terrified of heights and the stone on little legs that dreams of flying."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *
from nk.geom import euler, rot3

m = Model('zefka', stride=2.4, gradient=0.55)

# ================================================================ palette: black paper, fuchsia, lime, cream, warm grey stone
NIGHT = ramp(['#1b1624', '#251e30', '#30273d', '#3d334d', '#51456a'])
FUCH = ramp('#d12f85', dark=0.26, light=0.16)
LIME = ramp('#a6c938', dark=0.28, light=0.13, shift=30)
CREAM = ramp('#eddfbf', dark=0.27, light=0.08)
APRI = ramp('#ec9a3c', n=5, dark=0.24, light=0.13)
STONE = ramp('#a29e99', dark=0.26, light=0.16, shift=34)
PEBBLE = STONE.mix('#c79a84', 0.30)                         # toes, nose, knuckles: a touch of warmth
MOSS = ramp('#7d9a3a', dark=0.28, light=0.15, shift=34)
BAMBOO = ramp('#b98a55', dark=0.28, light=0.15)
CORD = ramp('#d3ba8a', n=5, dark=0.28, light=0.12)
INK = '#231a2e'
CHALK = '#efe9da'

rim = mat.custom(FUCH, fn=lambda t: rim_fn(t), level=0.56)
paper_f = mat.paper(FUCH, level=0.52, grain=0.3, rim=0.3)
paper_l = mat.paper(LIME, level=0.56, grain=0.3, rim=0.3)
paper_c = mat.paper(CREAM, level=0.68, grain=0.3, rim=0.3)
white = mat.paper(CREAM, level=0.80, grain=0.2, rim=0.0, ao=0.3, contact=0, edge=0.3)
paper_n = mat.paper(NIGHT, level=0.55, grain=0.5, rim=0.0)
bamboo = mat.wood(BAMBOO, plank=0, knots=0.0, level=0.55, detail=0.6)
cord = mat.rope(CORD, level=0.62, detail=0.7)
stone = mat.stone(STONE, size=5.0, cracks=0.16, level=0.56, detail=0.62)
stone_hi = mat.stone(STONE, size=5.0, cracks=0.1, level=0.64, detail=0.5)
pebble = mat.stone(PEBBLE, size=4.0, cracks=0.0, level=0.62, detail=0.4)
moss = mat.moss(MOSS, level=0.56)


def rim_fn(t):
    """Folded paper binding with a pinch every four texels."""
    a, b, end = t.grain('y')
    if not end:
        t.add(a % 4 == 3, -0.13)


# ================================================================ the wycinanka: right half, column 0 is the middle, mirrored
# F fuchsia  f dark fuchsia  L lime  l dark lime  C cream  c shaded cream  O apricot  K ink
YT = 55.0                                                              # row r is centred at y = YT - r, column c at x = +-c
FRONT = """
.
F
FF
CFF
CFF.L
FF..LL
F..LLL.
...LL...
........C.C
........CCC
........FFF..L
.......OFKF..CLL
........CFF..CCLL
........CFFF.FFCL
.........FFFFFFC
.........FCCCFF
.........FFCCFF
....FF....FFFF
....FF....O.O
.........OOO
.........LL
.......LLLL
......LLLL
......LLL
.....LLL
.....LL
.....L
.
.
.
.
.
.
.
"""
BACK = """
.
F
FF
CFF
CFF.L
FF..LL
F..LLL.
...LL...
........C.C
........CCC
........FFF..L
.......OFKF..CLL
........CFF..CCLL
........CFFF.FFCL
.........FFFFFFC
.........FCCCFF
.........FFCCFF
..........FFFF
....LL....O.O
...LLL...OOO
.LLLL....LL
.LL....LLLL
......LLLL
......LLL
.....LLL
.....LL
.....L
.
.
.
.
.
.
.
"""
INKS = {'F': (FUCH, .02), 'f': (FUCH, -.18), 'L': (LIME, .06), 'l': (LIME, -.16), 'C': (CREAM, .20), 'c': (CREAM, 0), 'O': (APRI, .10), 'K': (NIGHT, -.2)}


def grid(art):
    r = [x for x in art.split('\n')[1:-1]]
    return np.array([list(x.ljust(18)[:18]) for x in r])


FRONT, BACK = grid(FRONT), grid(BACK)
TOP, SIDE_, BOT = (0, 56.0), (17.8, 42.6), (0, 21.4)


def inside(x, y):
    x = np.abs(x)
    up = (TOP[1] - y) / (TOP[1] - SIDE_[1]) * SIDE_[0]
    dn = (y - BOT[1]) / (SIDE_[1] - BOT[1]) * SIDE_[0]
    return x <= np.minimum(up, dn) - 0.1


def cutout(art):
    def fn(t):
        x, y = t.lpos[..., 0], t.lpos[..., 1]
        c, r = np.abs(np.round(x)).astype(int).clip(0, 17), np.round(YT - y).astype(int)
        ok = (r >= 0) & (r < len(art))
        ch = np.where(ok, art[r.clip(0, len(art) - 1), c], ' ')
        for k, (rp, add) in INKS.items():
            t.set(ch == k, ramp=rp, add=add, lock=True)
        t.cut(~inside(x, y))
    return fn


def sheet(bone, c0, c1, r0, r1, z=4.0):
    q = bone.cube((c0 - .5, YT - .5 - r1, z - .15), (c1 - c0 + 1, r1 - r0 + 1, .3), black, only='north south', solid=False)
    q.paint('north', cutout(FRONT)).paint('south', cutout(BACK))
    return q


def crease(t):
    """Black paper is never flat black: soft folds that run towards the spars."""
    x, y = t.lpos[..., 0], t.lpos[..., 1]
    n = noise3(np.stack([(np.abs(x) + (y - 43) * .5) / 3.2, (y - np.abs(x) * .4) / 7, 0 * x], -1), 11)
    t.add(1, n * 0.16)


black = mat.custom(NIGHT, fn=crease, level=0.46, edge=0, contact=0.3, ao=0.4, grad=0.5)


def edge(bone, a, b, s=1, grow=.35):
    """Binding along the rhombus between two points of the outline."""
    return bone.limb((a[0] * s, a[1], 4), (b[0] * s, b[1], 4), (1.2, 1.2), rim, grow=grow, solid=False)


def on_top(x):
    return (x, TOP[1] - (TOP[1] - SIDE_[1]) * x / SIDE_[0])


def on_low(x):
    return (x, BOT[1] + (SIDE_[1] - BOT[1]) * x / SIDE_[0])


# ================================================================ ZEFKA
kite = m.bone('kite', None, (0, 24, 0))                                 # code owns this bone: height and lean
kb = kite.bone('k_body', (0, 24, 0), (-20, 0, 0))                       # swings around the bridle point
ks = kb.bone('k_sail', (0, 42, 4))                                      # snaps, rolls and squashes around her middle

sheet(ks, -6, 6, 5, 21)
for s in (-1, 1):                                                       # cross spar rises to the middle like a gull wing
    ks.limb((0, 48.6, 4.9), (6.6 * s, 47.0, 4.9), (.9, .9), bamboo, grow=.2)
ks.cube((-.5, 21.5, 4.25), (1, 35.6, 1), bamboo)                        # spine
ks.cube((-1, 47.4, 4.1), (2, 2, 1.7), cord, rot=(0, 0, 45))             # lashing where the spars cross
ks.cube((-.8, 55.8, 3.9), (1.6, 1.6, 1.6), bamboo, rot=(0, 0, 8))       # nose knob

# ---------------------------------------------------------------- six panels
p1 = ks.bone('panel1', (0, 50, 4), (7, 0, 0))
sheet(p1, -7, 7, 0, 5)
for s in (-1, 1):
    edge(p1, TOP, on_top(7.4), s)

for s, n, side in ((-1, 2, 'l'), (1, 3, 'r')):
    w = ks.bone('panel%d' % n, (6.5 * s, 42, 4), (0, -13 * s, 0))
    a, b = sorted((7 * s, 12 * s))
    sheet(w, a, b, 4, 21)
    edge(w, on_top(6.6), on_top(12.6), s)
    edge(w, on_low(12.6), on_low(10.4), s)
    w.limb((6 * s, 47.1, 4.9), (12.6 * s, 45.0, 4.9), (.9, .9), bamboo, grow=.2)
    t = w.bone('wing_' + side, (12.4 * s, 42, 4), (0, -9 * s, 0))
    a, b = sorted((12 * s, 17 * s))
    sheet(t, a, b, 8, 19)
    edge(t, on_top(12.4), SIDE_, s)
    edge(t, SIDE_, on_low(12.4), s)
    t.limb((12.4 * s, 45.1, 4.9), (18.6 * s, 42.8, 4.9), (.9, .9), bamboo, grow=.2)
    for i, (mt, rz, L) in enumerate(((paper_c, 24, 5), (paper_f, -4, 6), (paper_l, -34, 5))):       # paper tassels, her fingers
        f = t.bone('finger_%s%d' % (side, i + 1), (17.8 * s, 42.6 + (1 - i) * .5, 4), (0, -6 * s, rz * s))
        x0 = 17.6 if s > 0 else -17.6 - L
        f.plane((x0, 41.9 + (1 - i) * .5, 4 - .2 * i), (L, 1.6, 0), mt)
        m.spring(f, stiffness=70, damping=6, gravity=0.05, drag=1.2, max=50)

for s, n in ((-1, 4), (1, 5)):
    w = ks.bone('panel%d' % n, (0, 34, 4), (0, -9 * s, 0))
    a, b = sorted((0, 11 * s))
    sheet(w, a, b, 20, 27)
    edge(w, on_low(10.8), on_low(4.8), s)
p6 = ks.bone('panel6', (0, 28, 4), (-9, 0, 0))
sheet(p6, -6, 6, 27, 33)
for s in (-1, 1):
    edge(p6, on_low(5.2), BOT, s)

# ---------------------------------------------------------------- face
face = ks.bone('k_face', (0, 42, 3.8))
for s, side in ((-1, 'l'), (1, 'r')):
    e = face.bone('k_eye_' + side, (4 * s, 42.5, 3.4))
    x = 1 if s > 0 else -7
    e.cube((x, 40.5, 2.8), (6, 4, 1), white)
    e.cube((x + .5, 39.5, 2.75), (5, 6, 1.05), white)
    e.cube((x + 1.5, 38.6, 2.7), (3, 7.8, 1.1), white)
    q = e.bone('k_pupil_' + side, (3.5 * s, 42, 2.6))
    q.cube((3.5 * s - 1.5, 40.5, 2.35), (3, 3, .5), mat.flat(INK), drop='south').art('north', """
    CKK
    KKK
    KKF
    """, {'C': '#fbf3df', 'K': INK, 'F': '#a8317a'})
    l = e.bone('k_lid_' + side, (4 * s, 47.0, 3.2))
    h = 0.9 if s > 0 else 1.7
    l.cube((x - .2, 47.0 - h, 2.3), (6.4, h, 1.7), paper_n)
    u = e.bone('k_shut_' + side, (4 * s, 42, 3.3))                       # line of the shut eye, waits inside the paper: push out by 1.15
    u.plane((x + .5, 41, 3.3), (5, 2, 0), white).art('north', 'x...x\n.xxx.', {'x': (CREAM, 5), '.': 'cut'})
    b = face.bone('k_brow_' + side, (3.8 * s, 48.8, 2.6), (0, 0, (-17 if s > 0 else 12)))
    b.cube((4 * s - 3.4, 48.2, 2.0), (6.8, 1.2, .8), paper_l)
    b.cube((4 * s - 2.2, 47.8, 1.9), (4.4, 2, .8), paper_l)
mo = face.bone('k_mouth', (0, 36, 3.6))
mo.cube((-2.5, 34.5, 3.2), (5, 3, .6), mat.flat(INK), drop='south').art('north', """
.CCC.
CKKKC
.CFC.
""", {'C': '#f3e6c8', 'K': INK, 'F': '#c23a7c', '.': 'cut'})

# ---------------------------------------------------------------- relief: a star glued over the spine, a heart on both sides
STAR = """
.....F.....
.LL.FFF.LL.
.LLLFCFLLL.
..LLFCFLL..
.FFFCCCFFF.
FFCCCOCCCFF
.FFFCCCFFF.
..LLFCFLL..
.LLLFCFLLL.
.LL.FFF.LL.
.....F.....
"""
HEART = """
.FF.FF.
FFFFFFF
FFCFCFF
FFCCCFF
.FFOFF.
..FFF..
...F...
"""
glued = mat.paper(FUCH, level=0.60, grain=0.2, rim=0.0, ao=0, contact=0, edge=0)
STARS = {'F': (FUCH, '+0'), 'L': (LIME, '+0'), 'C': (CREAM, '+1'), 'O': (APRI, '+1'), 'K': (NIGHT, 1), '.': 'cut'}
ks.bone('k_star', (0, 41, 4)).cube((-5.5, 35.5, 5.6), (11, 11, 0), glued, solid=False).art('north', STAR, STARS)
hb = ks.bone('k_heart', (0, 29.5, 4))
hb.cube((-3.5, 26, 3.4), (7, 7, 0), glued, solid=False).art('north', HEART, STARS)
hb.cube((-3.5, 26, 5.5), (7, 7, 0), glued, solid=False).art('north', HEART, STARS)

# ---------------------------------------------------------------- bridle and knot
kn = ks.bone('knot', (0, 24, 0))
for s in (-1, 1):
    kn.limb((6.2 * s, 34.2, 3.7), (0, 24.2, 0), (.5, .5), cord, grow=.2)
kn.limb((0, 26.2, 4), (0, 24, 0), (.5, .5), cord, grow=.2)
kn.box((0, 24, 0), (1.8, 1.8, 1.8), cord, rot=(20, 30, 45))
kg = kn.bone('knot_glow', (0, 24, 0))
kg.box((0, 24, 0), (2.6, 2.6, 2.6), mat.flat('#e6ff9e', glow=1.0), rot=(20, 30, 45))
m.hide('knot_glow')

# ---------------------------------------------------------------- a rooster's comb on the nose
pv = ks.bone('k_comb', (0, 56, 4.2), (12, 0, 0))
for i, (x, h, rz) in enumerate(((-1.6, 3.6, 34), (0, 5.2, 3), (1.6, 4.2, -28))):
    c_ = pv.bone('k_comb%d' % (i + 1), (x * .5, 56, 4.2), (0, 0, rz))
    c_.cube((x * .5 - 1.1, 55.2, 3.6 + .1 * i), (2.2, h, 1), paper_f)
    c_.cube((x * .5 - .6, 55 + h, 3.65 + .1 * i), (1.2, 1.4, .9), paper_f)
    m.spring(c_, stiffness=90, damping=6, gravity=0.0, drag=.8, max=40)

# ---------------------------------------------------------------- two ribbon tails, ten bones each, with bows
RW = [3, 3, 3, 3, 2.5, 2.5, 2.5, 2, 2, 2]
for s, side, mt, bow in ((-1, 'l', paper_f, paper_c), (1, 'r', paper_l, paper_f)):
    tw = [0, 18, 14, -16, -22, 14, 20, -12, -18, 10]
    bend = [-34, -8, 10, 14, 6, -10, -14, -4, 10, 14]
    T = p6.chain('tail_%s' % side, 10, (.8 * s, 22.4, 4.4), lambda i: (RW[i], 0, 3.4), mt, axis='-y',
                 curve=lambda i: (bend[i], tw[i] * s, (7 if i == 0 else 1.5) * s), overlap=.2, tone=.13)
    for i, b in enumerate(T):
        m.spring(b, stiffness=42 - 2.2 * i, damping=5.2, gravity=0.03, drag=1.3, max=38, inertia=.8)
        if i in (2, 5, 8):
            k = (3.4, 2.8, 2.2)[i // 3]
            x, y, z = b.pivot
            for q in (-1, 1):
                b.cube((x + (0.3 if q > 0 else -.3 - k), y - 1.6, z - .5), (k, 2.2, 1), bow, rot=(0, 0, 16 * q), pivot=(x, y - .5, z))
            b.box((x, y - .5, z), (1.2, 1.4, 1.4), mt)

D_ = os.path.dirname(os.path.abspath(__file__))
exec(open(D_ + '/zefka_part2.py').read())
exec(open(D_ + '/zefka_part3.py').read())
exec(open(D_ + '/zefka_part4.py').read())
exec(open(D_ + '/zefka_part5.py').read())
exec(open(D_ + '/zefka_part6.py').read())
exec(open(D_ + '/zefka_part7.py').read())
m.save()
for n in m.notes:
    print('note:', n)
