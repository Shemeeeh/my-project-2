"""Krynia: the last water carrier of a drowned city. A stocky woman of sixty under a yoke of 2.8 blocks,
water in the square bucket on her left, embers in the barrel on her right. Model sheet: krynia.md"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.geom import rot3, euler
from nk.anim import rot3b, eulerb

m = Model('krynia', stride=1.82)

# ================================================================ palette: raw linen, bottle green, copper; cherry is the accent
SKIN = skin_ramp('#cb9070')
FLUSH = SKIN.mix('#b8503f', .26)
LINEN = ramp('#dfcea9', dark=.30, light=.10)
RAW = ramp('#bda47c', dark=.27, light=.14)
GREEN = ramp('#2f6b56', dark=.21, light=.18)
VEST = ramp('#33524a', dark=.17, light=.17)
SKIRT = ramp('#8a523f', dark=.27, light=.15)
PLUM = ramp('#4b3640', dark=.18, light=.13)
HAIR = ramp(['#5a5156', '#7d7575', '#a09893', '#bfb8ac', '#d9d2c3', '#ece5d4'])
BROW = ramp('#43302f', n=5, dark=.12, light=.12)
COPPER = ramp(['#5c2f2f', '#833f33', '#ab5b3f', '#cb7c54', '#e6a478', '#f8d0a6'])
VERDI = ramp('#5f9f8c', n=5, dark=.24, light=.14)
SOOT = metal_ramp('#4e4149')
IRON = metal_ramp('#50505a')
WOOD = ramp('#a88055', dark=.28, light=.16)
RUBBER = ramp('#35463d', dark=.17, light=.18)
GUM = ramp('#b08153', n=5, dark=.22, light=.13)
CHERRY = ramp('#7c2430', n=5, dark=.2, light=.14)
WATER = ramp(['#2f6f74', '#4c9594', '#74b8b0', '#a3d6cb', '#d3f1e6'])
INK, LINE = '#2a1c22', '#6e3a34'

skin = mat.skin(SKIN)
face = mat.skin(SKIN, level=.70, ao=.55, contact=.55)
flush = mat.skin(FLUSH, level=.72, ao=.5, contact=.4)
apple = mat.skin(SKIN.mix('#b0453c', .40), level=.66, ao=.5, contact=.5)
snout = mat.skin(SKIN.mix('#c25a45', .20), level=.80, ao=.35, contact=.5)
linen = mat.linen(LINEN, detail=.6, level=.60)
sleeve = mat.linen(LINEN, detail=.6, level=.62, ao=.3, contact=.35)                            # arms move a lot: little baked shadow
bare = mat.skin(SKIN, level=.68, ao=.15, contact=.2, grad=.3)
raw = mat.linen(RAW, detail=.7, level=.57)
raw_hem = mat.linen(RAW, detail=.7, hem=True, level=.57)
scarf = mat.cloth(GREEN, folds=.35, weave=0, detail=.7)
vest = mat.wool(VEST, folds=.3, detail=.6)
skirt = mat.wool(SKIRT, folds=.7, detail=.7)
trouser = mat.cloth(PLUM, folds=.4, weave=0, detail=.6)
hair = mat.hair(HAIR, level=.55)
brow = mat.hair(BROW, detail=.6)
copper = mat.copper(COPPER, hammered=.12, shine=.55, level=.60, grad=.35)
copper_low = mat.copper(COPPER, hammered=0, shine=.3, detail=.3, level=.56, grad=.3)
copper_clean = mat.copper(COPPER, hammered=.3)
soot = mat.iron(SOOT, hammered=.8, shine=.4)
iron = mat.iron(IRON, hammered=.2)
wood = mat.wood(WOOD, plank=0, knots=.5)
rubber = mat.rubber(RUBBER, gloss=.8)
gum = mat.plain(GUM)
leather = mat.leather('#8a5f3e', stitch='#cbb083', ao=.3, contact=.35)
dark = mat.plain(ramp('#3a2030', n=5, dark=.1, light=.1), level=.3)
ink = mat.flat(LINE)
crease = mat.skin(SKIN.tweak(dl=-.10, dc=1.08), level=.45, ao=.2)

# ================================================================ hips and legs
root = m.bone('root')
body = root.bone('body', (0, 11, 0))
body.soft((-5.2, 9, -3.4), (10.4, 5, 7.2), skirt, r=.8)


def leg(s, k, turn):
    x = 3 * k
    t = body.bone('thigh_' + s, (x, 11, .2))
    t.cube((x - 2.3, 5.6, -2.2), (4.6, 6, 4.8), trouser)
    n = t.bone('shin_' + s, (x, 6.2, .2))
    n.cube((x - 2.1, 1.6, -2), (4.2, 5, 4.2), rubber)
    n.cube((x - 2.5, 5.6, -2.4), (5, 1.3, 5), rubber, rot=(0, 0, 3 * k), tone=.10)            # turned-down top of the wellington
    f = n.bone('foot_' + s, (x, 2, .2), (0, turn, 0))
    f.cube((x - 2.1, .5, -2), (4.2, 2.4, 4.6), rubber)
    f.cube((x - 2.3, .5, -5), (4.6, 2.3, 3.4), rubber)
    f.cube((x - 2, .5, -5.9), (4, 1.6, 1.4), rubber, rot=(-10, 0, 0))
    f.cube((x - 2.5, 0, -5.4), (5, .8, 8.2), gum)
    m.foot(f, (x, 0, -.8))


leg('l', -1, 12)
leg('r', 1, -9)


# skirt: four quarters, each follows its own leg; hitched up on her right. Two woven stripes above the hem
def stripes(t):
    k = t.h - 1 - t.v
    t.set(k == 2, ramp=RAW, add=-.04, lock=True)
    t.set(k == 1, ramp=GREEN, add=.02, lock=True)
    t.add(k == 0, -.08)


def quarter(name, sx, sz, hem, rx, rz):
    q = body.bone(name, (2.8 * sx, 13.4, 1.8 * sz), (rx, 0, rz))
    z = -4.8 if sz < 0 else 3.3
    x0 = -6.1 if sx < 0 else -.4
    a = q.cube((x0, hem, z), (6.5, 14 - hem, 1.5), skirt).paint('sides', stripes)
    q.cube((-6.6 if sx < 0 else 5.1, hem + .2, -4.4 if sz < 0 else -.4), (1.5, 13.6 - hem, 4.8), skirt).paint('sides', stripes)
    return a


quarter('skirt_fl', -1, -1, 5.6, 8, -8)
quarter('skirt_fr', 1, -1, 7.2, 10, 10)
quarter('skirt_bl', -1, 1, 5.4, -10, -8)
patched = quarter('skirt_br', 1, 1, 6.4, -11, 9)
patched.art('south', """
.s.s.
#####
#o##s
#####
.s.s.
""", {'#': (GREEN, 2), 'o': (GREEN, 3), 's': (RAW, 3)}, at=(1, 1))
belt = body.cube((-6.1, 13, -5.1), (12.2, 1.4, 9.9), raw, rot=(0, 0, -2), tone=-.04)
for k, q in ((-1, 8), (1, -10)):                                                               # bow at the back, loops and tails
    body.cube((1.6 * k - 1.6, 13, 4.3), (3.2, 2, 1.4), raw, rot=(0, 14 * k, 20 * k))
    body.chain('bow_' + ('l' if k < 0 else 'r'), 2, (.9 * k, 13.4, 4.9), lambda i: (1.6, .5, 2.6), raw, axis='-y', first=(-14, 0, 14 * k), curve=(4, 0, -q),
               overlap=.3, spring=dict(stiffness=60, damping=6, gravity=.3, drag=1.3, max=50))
body.cube((-1, 13.2, 4.5), (2, 1.6, 1.6), raw)

# apron: two hinged lengths of raw linen, wet on the left, scorched on the right
apron = body.chain('apron', 2, (-.4, 13.4, -5.2), lambda i: ((7.6, .7, 4.4), (8.4, .7, 3.6))[i], lambda i: (raw, raw_hem)[i], axis='-y',
                   first=(10, 0, 1), curve=(-4, 0, 2), overlap=.4, spring=dict(stiffness=90, damping=8, gravity=.3, drag=1.2, max=30))
WET, BURN = RAW.mix('#4d6a66', .42), '#3b2526'
apron[0].cubes[0].art('north', """
........
.....ww.
.b...www
.....www
""", {'w': (WET, '+0'), 'b': (RAW, 1)}, at=(0, 0))
apron[1].cubes[0].art('north', """
bk....www
kck...www
bk.....ww
""", {'w': (WET, '+0'), 'b': (RAW, 0), 'k': BURN, 'c': 'cut'}, at=(0, 0))

# a copper mug on a string: "hold out your cup. No? Then hold out your head."
hook = body.bone('mug', (-4.6, 13, -5), (6, 0, -6))
m.spring(hook, stiffness=70, damping=5, gravity=.5, drag=1, max=50)
hook.cube((-4.9, 11.4, -5.6), (.6, 1.8, .6), raw)
hook.cube((-6, 9, -7), (2.8, 2.8, 2.8), copper_clean).art('up', """
###
###
###
""", {'#': '#4b2a2c'}, at=(0, 0))
hook.cube((-6.2, 11.2, -7.2), (3.2, .7, 3.2), copper_clean, only='sides')
hook.cube((-3.4, 9.6, -6), (1.1, 1.7, .8), copper_clean)

# ================================================================ torso: dark green waistcoat, light sleeves, linen bib
torso = body.bone('torso', (0, 13, 0), (-3, -6, 0))
torso.soft((-5.2, 12.6, -3.8), (10.4, 5, 7.6), vest, r=.7)
chest = torso.bone('chest', (0, 16.5, 0), (-6, -11, 0))
chest.soft((-5.7, 15.6, -3.6), (11.4, 4.6, 7.2), vest, r=.9)
chest.cube((-4.5, 14.9, -5.2), (9, 3.8, 3), vest, rot=(-12, 0, 0))                              # bosom
chest.cube((-4.8, 16.4, 2.4), (9.6, 3.6, 2.2), vest, rot=(12, 0, 0))                            # broad upper back
chest.cube((-3.8, 19.4, -2.4), (7.6, 1.4, 5.4), linen)                                          # collar and shoulders
chest.cube((-3.1, 19.8, -3), (3, 1.3, 1.3), linen, rot=(-14, 10, 16), tone=.06)
chest.cube((.1, 19.8, -3), (3, 1.3, 1.3), linen, rot=(-14, -10, -12), tone=.06)
chest.cube((-2.3, 19.4, -2.5), (4.6, 3, 4.6), skin, tone=-.06)
bib = chest.cube((-3.1, 13, -5.95), (6.2, 5.4, .8), raw, rot=(-10, 0, 1))
bib.art('north', '''
------
......
.++++.
.+--+.
.+..+.
''', {'-': '-1', '+': '-1'}, at=(0, 0))                                                          # pocket nobody uses
for s in (-1, 1):                                                                              # apron straps, crossed on the back
    chest.limb((3.3 * s, 20, -2.4), (2.7 * s, 17.8, -5.3), (1.2, .6), raw, grow=.4)
    chest.limb((3.3 * s, 20, -2.6), (3.2 * s, 20, 2.8), (1.2, .7), raw, grow=.3)
    chest.limb((3.1 * s, 20, 3.4), (-3.2 * s, 14.4, 4.6 + .12 * s), (1.2, .7), raw, grow=.5)


# ================================================================ arms: rolled sleeves, strong forearms, one oven glove
L1, L2 = 5.4, 5.3                                                                               # upper arm, forearm


def arm(s, k):
    x = 6.5 * k
    a = chest.bone('arm_' + s, (x, 18.7, 0))
    a.cube((x - 1.9, 16.4, -2), (3.8, 3.7, 4), sleeve)
    a.cube((x - 2.2, 14.9, -2.3), (4.4, 2.6, 4.6), sleeve)
    a.cube((x - 2.5, 14.3, -2.5), (5, 1.3, 5), sleeve, rot=(2, 0, 4 * k), tone=.06)             # roll of the sleeve
    a.cube((x - 1.6, 12.4, -1.6), (3.2, 2.4, 3.2), bare)
    f = a.bone('fore_' + s, (x, 18.7 - L1, 0))
    f.cube((x - 1.7, 10.2, -1.8), (3.4, 3.8, 3.6), bare)
    f.cube((x - 1.4, 7.6, -1.5), (2.8, 3, 3), bare)
    h = f.bone('hand_' + s, (x, 18.7 - L1 - L2, 0))
    if s == 'l':
        h.cube((x - 1.2, 4.8, -1.8), (2.4, 3.4, 3.6), bare)
        h.cube((x - 1 + .3, 5.4, -2.7), (1.5, 2.2, 1.2), bare, rot=(14, 0, 0))                 # thumb
    else:                                                                                       # leather glove for the hot bucket
        h.cube((x - 1.8, 7.2, -2), (3.6, 2.4, 4), leather)
        h.cube((x - 1.4, 4.7, -2), (2.8, 3, 4), leather)
        h.cube((x - .9, 5.2, -3), (1.8, 2.4, 1.4), leather, rot=(14, 0, 0))
    return a


arm('l', -1)
arm('r', 1)

# ================================================================ head: the quality showcase
head = chest.bone('head', (0, 20.8, -.6), (8, 16, 3))
skull = head.cube((-5, 22.6, -5), (10, 7.8, 9), face)
head.cube((-4.1, 20.7, -4.6), (8.2, 2.4, 7), face)                                              # jaw line, narrower
for k in (-1, 1):
    c = head.cube((3.4 * k - 1.7, 22.6, -5.5), (3.4, 2.2, 2.4), apple, rot=(0, 0, 9 * k))       # cheeks, apple red from the wind
    c.art('north', '..o.' if k < 0 else '.o..', {'o': '+1'}, at=(0, 0))
    head.cube((3.0 * k - 1.2, 20.3, -4.9), (2.4, 1.8, 4), face, rot=(0, 0, 10 * k))             # jowls
    head.cube((5.1 * k - .5, 22.2, -2.6), (1, 1.4, 1), face)                                    # ear lobe with a copper ring
    head.box((5.5 * k, 21.6, -2.1), (.7, 1.3, .9), mat.flat('#e39a6c'), rot=(0, 0, 6 * k))
    for y, a in ((26.7, 24), (25.9, 2), (25.1, -20)):                                           # crow's feet run around the temple
        head.box((4.62 * k, y, -4.5), (1, .32, 1.3), crease, rot=(0, 0, a * k))
head.box((-3.7, 23.0, -5.75), (.65, .65, .3), mat.flat('#7a4a3c'))                                # a mole
head.cube((-4.6, 27.4, -5.5), (9.2, 1.2, 1.2), face, rot=(6, 0, 0))                             # brow ridge
nose = head.bone('nose', (0, 26, -5))
nose.cube((-.8, 24.4, -6.4), (1.6, 3.4, 1.8), snout, rot=(-14, 0, 0), tone=-.04)
nose.cube((-2.1, 23.1, -6.6), (4.2, 1.4, 1.6), snout, tone=-.10)
nose.cube((-1.4, 23, -8), (2.8, 2, 2.7), snout, rot=(-8, 0, 0)).art('north', """
o..
...
""", {'o': '+1'}, at=(0, 0))
head.cube((-3.7, 21.3, -5.4), (7.4, 2.1, 1.2), face)                                            # upper lip
head.cube((-2.2, 19.6, -4.9), (4.4, 2.7, .4), dark)
head.cube((-2, 20.75, -5.1), (4, .8, .3), mat.flat('#e8dcc4')).art('north', '..c.', {'c': '#c9743f'}, at=(0, 0))    # one copper tooth
fold = head.bone('fold', (2.5, 23.2, -5.4), (0, 0, 21))                                         # the one smile wrinkle
fold.cube((2.35, 20.9, -5.47), (.34, 2.3, .5), crease)
jaw = head.bone('jaw', (0, 22.2, -1))
jaw.cube((-2.9, 19.9, -5.2), (5.8, 2, 4), face)
jaw.cube((-1.3, 21.1, -5.6), (2.6, .7, .7), mat.skin(SKIN.mix('#a8453f', .42), level=.6))      # lower lip
jaw.cube((-1.4, 19.4, -5.6), (2.8, 1.4, 1.4), face, rot=(-8, 0, 0), tone=.04)                             # chin
mouth = head.bone('mouth', (0, 22, -5.4), (0, 0, 2))
mouth.cube((-2.1, 21.8, -5.6), (4, .5, .3), ink)
corner = mouth.bone('smirk', (1.8, 22, -5.4), (0, 0, 38))
corner.cube((1.7, 21.8, -5.65), (1.1, .5, .3), ink)
for s, k in (('l', -1), ('r', 1)):
    e = head.cube((2.6 * k - 1.5, 25, -5.25), (3, 2.4, .6), mat.flat('#f1e6d4'))
    e.art('north', 'aaa', {'a': '#c9b8aa'}, at=(0, 0))
    p = head.bone('pupil_' + s, (2.6 * k, 26, -5.3))
    p.cube((2.6 * k - .9 - .1 * k, 25, -5.45), (1.8, 2, .4), dark).art('north', """
    KK
    gK
    """, {'K': INK, 'g': '#4a5f4c'}, at=(0, 0))
    p.cube((2.6 * k + .15 - .1 * k, 26.15, -5.52), (.6, .6, .2), mat.flat('#fff6e6'))           # the glint, always on the same side
    l = head.bone('lid_' + s, (2.6 * k, 27.7, -4.8), (0, 0, -6 * k))
    y = 27.05 if s == 'r' else 26.75                                                              # the left lid is the lazy one
    l.cube((2.6 * k - 1.8, y, -5.75), (3.6, 27.8 - y, 1.2), face, tone=-.10)
    l.cube((2.6 * k - 1.75, y - .28, -5.8), (3.5, .32, 1.2), mat.flat('#5a3033'))
    head.cube((2.6 * k - 1.5, 24.4, -5.5), (3, .7, 1), face, rot=(0, 0, 5 * k), tone=-.06)      # bags
    b = head.bone('brow_' + s, (2.6 * k, 28.4, -5.6), (0, 0, (-14 if s == 'l' else 3) * k))
    b.cube((2.6 * k - 1.9, 27.9 + (.3 if s == 'l' else 0), -6.3), (3.8, 1, 1.1), brow)

# hair parted in the middle, bottle green scarf tied at the nape: small hand printed flowers, a pale border
head.cube((-5, 29, -5.35), (5.4, 1.5, 1.6), hair, rot=(0, 0, 14))
head.cube((-.4, 29, -5.45), (5.4, 1.5, 1.6), hair, rot=(0, 0, -13))
head.cube((-5.4, 23.8, -4.9), (.9, 5, 2.2), hair, rot=(8, 0, 0))
head.cube((4.5, 24.4, -4.9), (.9, 4.4, 2.2), hair, rot=(8, 0, 0))
FLOWER = """
.a.
aba
.a.
"""
FP = {'a': (LINEN, 3), 'b': (SKIRT, 3)}
BORDER = {'=': (RAW, 4), '-': (RAW, 3)}


def border(c, side='down'):
    """Pale woven edge along the lowest texel row of the front."""
    return c.paint('sides', lambda t: t.set((t.v == t.h - 1), ramp=SKIRT, level=.42, lock=True)).paint('sides', lambda t: t.set((t.v == t.h - 1) & (t.u % 3 == 1), ramp=LINEN, level=.70, lock=True))


border(head.cube((-3.6, 30.1, -5.5), (7.2, 1.5, 2.8), scarf, rot=(14, 0, 0)))
for k in (-1, 1):
    border(head.cube((4.1 * k - 1.6, 28.9, -5.3), (3.2, 2, 3.2), scarf, rot=(10, 0, -34 * k)))
    head.cube((5 * k - .7, 22.4, -2.9), (1.4, 7.4, 6.6), scarf, rot=(-12, 0, -2 * k)).art('ew', FLOWER, FP, at=(2, 3))
head.cube((-5.3, 29.2, -3.8), (10.6, 1.9, 7.6), scarf).art('up', FLOWER, FP, at=(1, 3))
head.cube((-3.4, 30.5, -2.6), (6.8, 1, 5.2), scarf, rot=(-4, 0, 0)).art('up', FLOWER, FP, at=(3, 1))
head.cube((-5.2, 22.2, 3), (10.4, 8.3, 1.7), scarf)
head.cube((-3.9, 23.6, 4.2), (7.8, 5, 1.7), scarf, rot=(8, 0, 0)).art('south', """
...a...
..aba..
...a...
.......
rlrlrlr
""", {**FP, 'l': (LINEN, 3), 'r': (SKIRT, 3)}, at=('center', 0))
head.cube((-1.6, 22, 5), (3.2, 2, 1.8), scarf, rot=(0, 0, 8))
for s, k in (('l', -1), ('r', 1)):
    q = head.chain('knot_' + s, 2, (1.2 * k, 22.8, 6.2), lambda i: ((2, .6, 2.6), (2.6, .6, 2.8))[i], scarf, axis='-y', first=(-22, 0, 30 * k), curve=(8, 0, -6 * k),
                   overlap=.3, spring=dict(stiffness=70, damping=6, gravity=.2, drag=1.4, max=50))
    border(q[1].cubes[0])

PLAIT = [(3, 2.4), (3.5, 2.5), (3.6, 2.6), (3.4, 2.6), (3, 2.5), (2.6, 2.4)]
BEND = [(-62, 0, 0), (30, 0, 6), (22, 0, -4), (8, 0, 3), (2, 0, -3), (0, 0, 2)]
braid = head.chain('braid', 6, (.4, 22.8, 4.8), lambda i: (PLAIT[i][0] * .62, PLAIT[i][0] * .7, PLAIT[i][1]), hair, axis='-y', curve=lambda i: BEND[i], overlap=.5,
                   spring=dict(stiffness=75, damping=7, gravity=.45, drag=.55, max=32))
for i, b in enumerate(braid):                                                                   # plait: strands lie over each other left and right
    w, L = PLAIT[i]
    x, y, z = b.pivot
    for k in (-1, 1):
        b.box((x + k * w * .24, y - L * (.42 if k < 0 else .85), z + .1 * k), (w * .6, L * 1.15, w * .84), hair, rot=(0, 0, 17 * k), tone=.05 * k)
x, y, z = braid[-1].pivot
braid[-1].cube((x - 1.2, y - 3.4, z - 1.1), (2.4, 1, 2.2), copper_clean)                        # tied off with copper wire
braid[-1].cube((x - 1, y - 5.6, z - .9), (2, 2.4, 1.8), hair, rot=(0, 0, 4))

# ================================================================ the yoke: 2.8 blocks of ash wood, turned 30 degrees against the hips
yoke = chest.bone('yoke', (0, 20.6, 4.6), (5, -13, 0))
yoke.cube((-4.4, 19, 5.2), (8.8, 2.6, 2.6), wood)
yoke.limb((-3.8, 20.5, 6.3), (-8.4, 21.8, 4.6), (2.6, 2.6), wood, grow=.5)
yoke.limb((3.8, 20.5, 6.3), (8.4, 21.8, 4.6), (2.6, 2.6), wood, grow=.5)
notch = yoke.limb((-8.2, 21.8, 4.6), (-14.6, 22.8, 4.6), (2.3, 2.4), wood, grow=.4)
notch.art('ns', '''
.
#
#
#
#
''', {'#': (WOOD, 1)}, at=(0, 1))
yoke.box((-6.2, 21.2, 5.5), (3.6, 3.2, 3.4), raw, rot=(-8, 18, 14))                             # folded cloth where it presses
yoke.limb((8.2, 21.8, 4.6), (14.6, 22.8, 4.6), (2.3, 2.4), wood, grow=.4)
WAVES = '''
#..##..#
.##..##.
'''                                                                                             # mark of the drowned city's waterworks
DRIPS = '''
wvv.r.vwvv
.vw....vw.
.w......v.
'''
for s, k in (('l', -1), ('r', 1)):
    t = yoke.bone('yoke_' + s, (14.4 * k, 22.8, 4.6))
    t.limb((14.2 * k, 22.8, 4.6), (21.4 * k, 22.1, 4.6), (1.9, 2.1), wood, grow=.4)
    t.cube((22 * k - 1.2, 20.9, 3.3), (2.4, 2.4, 2.6), copper_clean, rot=(0, 0, -6 * k))
    ch = t.chain('chain_' + s, 4, (21.8 * k, 21.1, 4.6), lambda i: (2.4, .8, 1.8) if i % 2 == 0 else (.8, 2.4, 1.8), iron, axis='-y', overlap=1,
                 spring=dict(stiffness=60, damping=14, gravity=.6, drag=.12, inertia=.4, max=6))
    for i, q in enumerate(ch):
        q.cubes[0].art('ns' if i % 2 == 0 else 'ew', '#', {'#': 'cut'})
    e = ch[-1]
    x, y = 21.8 * k, 13.9
    b = e.bone('bucket_' + s, (x, y, 4.6), (0, (10 if s == 'l' else 0), 0), tone=.07)
    m.spring(b, stiffness=60, damping=9, gravity=.8, drag=.12, inertia=.5, max=12)
    b.cube((x - .9, y - .6, 3.9), (1.8, 1.6, 1.4), iron)
    b.limb((x - .4, y, 4.6), (x - 4.9, y - 2.7, 4.6), (.9, 1), iron, grow=.2)
    b.limb((x + .4, y, 4.6), (x + 4.9, y - 2.7, 4.6), (.9, 1), iron, grow=.2)
    top = y - 2.6
    if s == 'l':                                                                                # square copper bucket, green with age
        h = 8.2
        for a in (-1, 1):
            for lo, hi, r in ((top - h, top - 3.6, 4.3), (top - 4, top, 4.7)):                  # two courses of sheet, the upper one wider
                M = copper if r > 4.5 else copper_low
                b.cube((x - r, lo, 4.6 + r * a - .5 - .5 * a), (2 * r, hi - lo, 1), M)
                b.cube((x + r * a - .5 - .5 * a, lo, 5.6 - r), (1, hi - lo, 2 * r - 2), M)
            b.cube((x - 5.2, top - 1.1, 4.6 + 4.6 * a - .6), (10.4, 1.4, 1.2), copper_clean)     # rolled rim
            b.cube((x + 4.6 * a - .6, top - 1.1, .6), (1.2, 1.4, 8), copper_clean)
            b.cube((x + 4.9 * a - .5, top - 2.6, 3.6), (1, 2.6, 2), iron)                        # lugs of the handle
        b.cube((x - 4.1, top - h, .5), (8.2, 1, 8.2), copper)
        for c in b.cubes:                                                                       # verdigris runs down from the seams
            if c.mat in (copper, copper_low) and max(c.size) > 6:
                f = 'ns' if c.size[0] > 6 else 'ew'
                if c.size[1] == 4:
                    c.art(f, DRIPS, {'v': (VERDI, 3), 'w': (VERDI, 2), 'r': (COPPER, 5)}, at=(0, 1))
                else:
                    c.art(f, WAVES, {'#': (COPPER, 1)}, at=('center', 2))
        w = b.bone('water_l', (x, top - h + 1, 4.6))
        w.cube((x - 3.6, top - h + 1, 1), (7.2, h - 2.2, 7.2), mat.glass(WATER, alpha=.62, rim=.8, glint=False))
        m.glassy('water_l')
    else:                                                                                       # barrel bucket, black with fire
        h = 9
        b.ring((x, top - h / 2, 4.6), 4.7, h, 1, soot, sides=8)
        b.ring((x, top - h / 2, 4.6), 5.4, 4.6, 1.2, soot, sides=8)
        b.cylinder((x, top - h + .5, 4.6), 4.2, 1, soot)
        for y0 in (top - 1.6, top - 3.2, top - 6.6):                                            # copper hoops
            m.decal(band('y', y0 - .5, y0 + .5), ramp=COPPER, level=.08, bones=['bucket_r'], mats=soot, space='bone', rim=0)
        w = b.bone('lava_r', (x, top - h + 1, 4.6))
        w.cylinder((x, top - h + 1 + (h - 2) / 2, 4.6), 3.8, h - 2, mat.ember('#352a30', heat=.45, hot=('#6a1020', '#a8182a', '#d8471f')))
m.spring(['yoke_l', 'yoke_r'], stiffness=260, damping=11, gravity=0, drag=0, max=9)


# ================================================================ IK: hands and feet are placed on things, elbows and knees follow
PALM = np.array([0, -1.7, -.2])                                                                  # wrist -> palm, hand space
TH, SH = 4.8, 4.2                                                                               # thigh, shin


def two_bone(S, W, pole, l1, l2, knee=False):
    """Joint chain from S to W in one space -> (rotation of the upper bone, hinge angle in degrees)."""
    n = W - S
    D = np.linalg.norm(n)
    n = n / max(D, 1e-6)
    D = np.clip(D, abs(l1 - l2) + 1.2, l1 + l2 - .015)
    a = (l1 ** 2 - l2 ** 2 + D * D) / (2 * D)
    q = np.asarray(pole, float) - np.dot(pole, n) * n
    q = q / max(np.linalg.norm(q), 1e-6)
    E = S + n * a + q * np.sqrt(max(l1 ** 2 - a * a, 0))
    W = S + n * D
    u, f = (E - S) / l1, (W - E) / l2
    w = (f - np.dot(f, u) * u) * (1 if knee else -1)
    w = w / np.linalg.norm(w) if np.linalg.norm(w) > 1e-4 else np.array([0, 0, 1.])
    R = np.stack([np.cross(-u, w), -u, w], 1)
    bend = np.degrees(np.arccos(np.clip(np.dot(u, f), -1, 1)))
    return R, -bend if knee else bend


def solve_arm(k, P, Rh, pole):
    """Chest space. P = where the palm goes, Rh = hand rotation, pole = where the elbow points."""
    R, bend = two_bone(np.array([6.5 * k, 18.7, 0]), P - Rh @ PALM, pole, L1, L2)
    return R, bend, (R @ rot3((bend, 0, 0))).T @ Rh


GRIP_R = dict(on='yoke', at=(12.4, 22.7, 4), R=(60, 0, 90), pole=(1, -.9, .1))                    # glove hooked over the yoke
GRIP_L = dict(on='yoke', at=(-12.6, 22.9, 3.8), R=(60, 0, -90), pole=(-1, -.9, .1))
HIP_L = dict(on='body', at=(-6.6, 12.4, -2.6), R=(0, 60, -50), pole=(-1, .1, 1.1))              # fist on the hip
HAND = {'r': GRIP_R, 'l': HIP_L}
KS = {'l': -1, 'r': 1}
for s, k in KS.items():
    g = HAND[s]
    M = np.linalg.inv(chest.matrix()) @ m[g['on']].matrix()
    R, bend, H = solve_arm(k, (M @ np.append(np.array(g['at'], float), 1))[:3], M[:3, :3] @ rot3(g['R']), g['pole'])
    m['arm_' + s].rot = tuple(euler(R))
    m['fore_' + s].rot = (bend, 0, 0)
    m['hand_' + s].rot = tuple(euler(H))

# the same mug in her hand (select only, scaled away everywhere else) and its last drop
pm = m['hand_l'].bone('prop_mug', (-6.6, 4.6, -.6))
pm.cube((-8.1, 2.2, -2.2), (3, 2.8, 2.8), copper_clean).art('north', '###\n###\n###', {'#': '#4b2a2c'}, at=(0, 0))
pm.cube((-8.3, 2, -2.5), (3.4, 3.2, .7), copper_clean, only='up down east west')
pm.cube((-7, 4.6, -1.6), (.9, 1.6, 1.8), copper_clean)
dr = root.bone('drop', (0, 1, 0))
dr.cube((-.5, .4, -.5), (1, 1.2, 1), mat.flat('#a3d6cb'))
m.floating.add('drop')

# ================================================================ sockets, look
m.look('head', .6, .55)
m.look('chest', .15, .2)
m.aim('chest')
m.spotlight((0, 25, -6), 7, .06)
m.socket('muzzle', 'bucket_l', (-21.8, 11.4, 4.6))
m.socket('muzzle_r', 'bucket_r', (21.8, 11.4, 4.6))
m.socket('head', 'head', (0, 25.6, -.8))
m.socket('chest', 'chest', (0, 17.5, -1))
m.socket('overhead', 'root', (0, 37, 0))
m.socket('feet', 'root', (0, 0, 0))
m.socket('hand_l', 'hand_l', (-6.5, 6.3, -.2))
m.socket('hand_r', 'hand_r', (6.5, 6.3, -.2))


# ================================================================ animation tools
def blend(a, b, w):
    """Rotation matrices (n,3,3) mixed by w (n,) and made orthonormal again."""
    U, _, V = np.linalg.svd(a * (1 - w[:, None, None]) + b * w[:, None, None])
    d = np.sign(np.linalg.det(U @ V))
    U[:, :, 2] *= d[:, None]
    return U @ V


def smooth_euler(R, bind):
    """(n,3,3) -> continuous Euler angles minus the bind rotation, starting as close to it as possible."""
    e = eulerb(R)
    out = np.empty_like(e)
    last = np.array(bind, float)
    for i, v in enumerate(e):
        best = None
        for q in (v, np.array([v[0] + 180, 180 - v[1], v[2] + 180])):
            q = q + 360 * np.round((last - q) / 360)
            d = np.abs(q - last).sum()
            if best is None or d < best[0] - 1e-6:
                best = (d, q)
        out[i] = last = best[1]
    return out - np.array(bind, float)


SIM = {}                                                                                        # simulated bucket motion of the first pass, chest space
LIFT = {}                                                                                       # (clip, side) -> (times, units): how far a bucket would sink into the floor
SLACK = 6.0                                                                                     # so much the chain can go slack; beyond that the yoke has to give way


def give_way(c, name):
    """A bucket that touches the ground stands on it: the links of its chain slide together, then the yoke is pushed up on that side."""
    need = {}
    for s in KS:
        if (name, s) not in LIFT:
            continue
        T, V = LIFT[(name, s)]
        if name == 'death':                                                                      # it tumbles: straight up, whatever way the chain points
            c.adds.append(('bucket_' + s, 'pos', lambda t, T=T, V=V: np.stack([np.interp(t, T, V[:, k]) for k in range(3)], -1)))
            continue
        need[s] = lambda t, T=T, V=V: np.interp(t, T, V)
        for b in ('chain_%s2', 'chain_%s3', 'chain_%s4', 'bucket_%s'):
            c.adds.append((b % s, 'pos', lambda t, f=need[s]: np.stack([0 * t, np.minimum(f(t), SLACK) / 4, 0 * t], -1)))
    if any(np.max(LIFT[(name, s)][1]) > SLACK for s in need):
        def rest(s, t):
            return np.maximum(need[s](t) - SLACK, 0) if s in need else 0 * t
        c.adds.append(('yoke', 'rot', lambda t: np.stack([0 * t, 0 * t, np.degrees(np.arctan((rest('r', t) - rest('l', t)) / 21))], -1)))
        c.adds.append(('yoke', 'pos', lambda t: np.stack([0 * t, np.minimum(rest('l', t), rest('r', t)), 0 * t], -1)))


def sinking():
    """Plays the files that were just written and notes where a bucket goes through the floor. True when something changed."""
    from nk.runtime import Rig
    rig, worst = Rig('krynia'), 0
    for name, c in rig.clips.items():
        ts = np.linspace(0, c['length'], int(round(c['length'] * 60)) + 1)
        W = np.array(rig.play(name, ts))
        for s in KS:
            q = rig.B == rig.names.index('bucket_' + s)
            low = (np.einsum('tij,qkj->tqki', W[:, rig.names.index('bucket_' + s), :3, :3], rig.V[q]) + W[:, rig.names.index('bucket_' + s), None, None, :3, 3])[..., 1].min((1, 2))
            v = np.maximum(.2 - low, 0)
            worst = max(worst, v.max())
            if v.max() < .5:
                continue
            loop = c['loop'] is True
            pad = np.concatenate([v[-7:-1], v, v[1:7]]) if loop else np.concatenate([np.repeat(v[:1], 6), v, np.repeat(v[-1:], 6)])
            wide = np.array([pad[i - 3:i + 4].max() for i in range(3, len(pad) - 3)])
            k = np.array([1, 2, 3, 2, 1]) / 9
            v = np.convolve(wide, k, 'same')[3:-3]
            old = LIFT.get((name, s))
            if name == 'death':
                R = W[:, rig.names.index('chain_%s4' % s), :3, :3]
                LIFT[(name, s)] = (ts, v[:, None] * R[:, 1, :] / np.linalg.norm(R[:, 1, :], axis=1, keepdims=True) + (old[1] if old else 0))
                continue
            LIFT[(name, s)] = (ts, v * .95 + (np.interp(ts, *old) if old else 0))
    print('buckets sink at most %.1f units' % worst)
    return worst > 1


class Act:
    """A clip plus hands, feet and a yoke that can be placed in space."""

    def __init__(self, name, length, loop=False):
        self.name, self.L, self.loop = name, length, loop
        self.c = m.clip(name, length, loop)
        self.key, self.rot, self.pos, self.scale, self.sway, self.mark = self.c.key, self.c.rot, self.c.pos, self.c.scale, self.c.sway, self.c.mark
        self.h, self.f, self.y = {}, {}, None

    def hand(self, s, *keys):
        """keys = (t, grip, ease)."""
        self.h[s] = [k if len(k) > 2 else k + ('in_out_sine',) for k in keys]
        return self

    def foot(self, s, *keys):
        """keys = (t, (dx, dy, dz) of the sole, (pitch, yaw, roll), ease); model space offsets from the standing foot."""
        self.f[s] = [tuple(k) + ((0, 0, 0), 'in_out_sine')[len(k) - 2:] for k in keys]
        return self

    def step(self, s, phase, way, duty=.42, lift=3.4, toe=24):
        """Gait of one foot: on the ground it moves back exactly as fast as the body moves on (same curves as the kit's step)."""
        self.f[s] = (phase, np.array(dict(forward=(0, -1), back=(0, 1), left=(-1, 0), right=(1, 0))[way], float), duty, lift, toe)
        return self

    def _path(self, s, ts):
        keys = self.f.get(s) or [(0, (0, 0, 0), (0, 0, 0), 'linear')]
        if isinstance(keys, list):
            c = self.c
            return (c._interp({q[0]: (np.array(q[1], float), q[3]) for q in keys}, ts), c._interp({q[0]: (np.array(q[2], float), q[3]) for q in keys}, ts))
        phase, d, du, lift, toe = keys
        S = m.stride * 16
        ph = (ts / self.L - phase) % 1.0
        x = np.clip((ph - du) / (1 - du), 0, 1)
        k = -S * (1 - du) * .8
        f = np.where(ph < du, S * du * (.5 - ph / du), -S * du / 2 * (2 * x**3 - 3 * x**2 + 1) + k * (x**3 - 2 * x**2 + x) + S * du / 2 * (3 * x**2 - 2 * x**3) + k * (x**3 - x**2))
        y = np.where(ph < du, 0, lift * np.sin(np.pi * x ** .85))
        r = np.where(ph < du, 0, toe * (.7 * np.sin(np.pi * np.clip(x * 1.8 - .8, 0, 1)) - np.sin(np.pi * np.clip(x * 1.7, 0, 1))))
        return np.stack([f * d[0], y, f * d[1]], -1), np.stack([-r * d[1], 0 * r, -r * d[0] * .6], -1)

    def yoke(self, *keys):
        """Yoke in model space: keys = (t, None, None, ease) on the shoulders or (t, (x,y,z) of its middle, (rx,ry,rz), ease)."""
        self.y = keys
        return self

    def _seg(self, keys, ts):
        """index of the key before, and weight of the next one"""
        T = np.array([k[0] for k in keys], float)
        n = len(T)
        i = np.searchsorted(T, ts + 1e-9, 'right') - 1
        j = i + 1
        t0, t1 = T[np.clip(i, 0, n - 1)], T[np.clip(j, 0, n - 1)]
        if self.loop and n > 1:
            t0 = np.where(i < 0, T[-1] - self.L, t0)
            t1 = np.where(j >= n, T[0] + self.L, t1)
            i, j = i % n, j % n
        else:
            i, j = np.clip(i, 0, n - 1), np.clip(j, 0, n - 1)
        x = np.clip((ts - t0) / np.maximum(t1 - t0, 1e-6), 0, 1)
        w = np.zeros(len(ts))
        for q in range(n):
            e = keys[q][-1]
            k = j == q
            w[k] = EASE.get(e, EASE['in_out_sine'])(x[k])
        return i, j, w

    def done(self):
        c, L = self.c, self.L
        give_way(c, self.name)
        n = max(int(round(L * 60)), 12)
        ts = np.linspace(0, L, n + 1)
        keyed = {b for b, _ in c.keys} | {b for b, _, _ in c.adds}
        chest_w = c._world('chest', ts)
        inv = np.linalg.inv(chest_w)
        if self.y:
            piv, bind = np.array(yoke.pivot), np.array(yoke.rot)
            Y0 = c._world('yoke', ts)
            pk, rk, free = {}, {}, []
            for t, p, r, e in self.y:
                if p is None:
                    M = np.array([[np.interp(t, ts, Y0[:, a, b]) for b in range(4)] for a in range(4)])
                    p, r = (M @ np.append(piv, 1))[:3], np.array(euler(M[:3, :3]))
                    free.append(0)
                else:
                    free.append(1)
                pk[t], rk[t] = (np.array(p, float), e), (np.array(r, float), e)
            P, E = c._interp(pk, ts), c._interp(rk, ts)
            i, j, w = self._seg(self.y, ts)
            on = np.array(free)[i] + np.array(free)[j] > 0
            M = np.tile(np.eye(4), (n + 1, 1, 1))
            M[:, :3, :3] = rot3b(E)
            M[:, :3, 3] = P - np.einsum('nij,j->ni', M[:, :3, :3], piv)
            M = np.where(on[:, None, None], M, Y0)
            loc = inv @ M
            c.fixed[('yoke', 'rot')] = (ts, smooth_euler(loc[:, :3, :3], bind))
            c.fixed[('yoke', 'pos')] = (ts, np.einsum('nij,j->ni', loc, np.append(piv, 1))[:, :3] - piv)
        if keyed & {'torso', 'chest', 'yoke', 'body'} or self.y or self.h:
            for s, k in KS.items():
                keys = self.h.get(s) or [(0, HAND[s], 'linear')]
                Ps, Rs, Q = [], [], []
                for _, g, _ in keys:
                    sim = SIM.get((self.name, g['on']))
                    if sim is not None:
                        M = np.stack([np.interp(ts, sim[0], sim[1][:, a, b]) for a in range(4) for b in range(4)], -1).reshape(-1, 4, 4)
                    else:
                        M = inv @ c._world(g['on'], ts)
                    R = M[:, :3, :3] / np.linalg.norm(M[:, :3, :3], axis=1, keepdims=True).clip(1e-6)
                    Ps.append((M @ np.append(np.array(g['at'], float), 1))[:, :3])
                    Rs.append(R @ rot3(g['R']))
                    Q.append(np.array(g['pole'], float))
                i, j, w = self._seg(keys, ts)
                A, F, H = [], [], []
                a = np.arange(n + 1)
                P = np.array(Ps)[i, a] * (1 - w[:, None]) + np.array(Ps)[j, a] * w[:, None]
                R = blend(np.array(Rs)[i, a], np.array(Rs)[j, a], w)
                pole = np.array(Q)[i] * (1 - w[:, None]) + np.array(Q)[j] * w[:, None]
                for q in range(n + 1):
                    x = solve_arm(k, P[q], R[q], pole[q])
                    A.append(x[0]), F.append(x[1]), H.append(x[2])
                c.fixed[('arm_' + s, 'rot')] = (ts, smooth_euler(np.array(A), m['arm_' + s].rot))
                c.fixed[('fore_' + s, 'rot')] = (ts, np.stack([np.array(F) - m['fore_' + s].rot[0], 0 * ts, 0 * ts], -1))
                c.fixed[('hand_' + s, 'rot')] = (ts, smooth_euler(np.array(H), m['hand_' + s].rot))
        if self.f:
            ib = np.linalg.inv(c._world('body', ts))
            rt = c._world('root', ts)
            for s, k in KS.items():
                off, turn = self._path(s, ts)
                ft, hip = m['foot_' + s], np.array(m['thigh_' + s].pivot)
                sole = np.array([3 * k, 0, -.8])
                Rf = rot3b(turn) @ rot3(ft.rot)
                ank = np.array(ft.pivot) - sole
                P = sole + off + np.einsum('nij,j->ni', rot3b(turn), ank)
                M = ib @ rt
                P = np.einsum('nij,nj->ni', M, np.concatenate([P, np.ones((n + 1, 1))], 1))[:, :3]
                Rf = M[:, :3, :3] @ Rf
                A, B, H = [], [], []
                for q in range(n + 1):
                    R, b = two_bone(hip, P[q], (.18 * k, .15, -1), TH, SH, True)
                    A.append(R), B.append(b), H.append((R @ rot3((b, 0, 0))).T @ Rf[q])
                c.fixed[('thigh_' + s, 'rot')] = (ts, smooth_euler(np.array(A), (0, 0, 0)))
                c.fixed[('shin_' + s, 'rot')] = (ts, np.stack([np.array(B), 0 * ts, 0 * ts], -1))
                c.fixed[('foot_' + s, 'rot')] = (ts, smooth_euler(np.array(H), ft.rot))
            cloth(c)
        return c


def soft(v):
    """max(v, 0) without the corner; 0 stays 0."""
    return np.maximum((v + np.sqrt(v * v + 144) - 12) / 2, 0)


def cloth(c, k=.6):
    """Skirt quarters and apron are pushed by the thighs."""
    def th(s, t):
        return c.value('thigh_' + s, 'rot', t)
    for q, s, front in (('fl', 'l', 1), ('fr', 'r', 1), ('bl', 'l', -1), ('br', 'r', -1)):
        def fn(t, s=s, front=front):
            v = th(s, t)
            o = np.zeros_like(v)
            o[:, 0] = front * soft(front * v[:, 0]) * k
            out = v[:, 2] * (1 if s == 'r' else -1)
            o[:, 2] = soft(out) * .8 * (1 if s == 'r' else -1)
            return o
        c.add('skirt_' + q, fn)
    c.add('apron1', lambda t: np.stack([soft(np.maximum(th('l', t)[:, 0], th('r', t)[:, 0])) * k * .95, 0 * t, 0 * t], -1))


# ---------------------------------------------------------------- faces
OPEN = {'lid_l': 1, 'lid_r': 1}


def mood(jaw=0, brow_l=(0, 0), brow_r=(0, 0), lid_l=1.0, lid_r=1.0, eye=(0, 0), smile=0, mouth=0):
    """jaw degrees open; brow (up, tilt: positive = angry); lids 1 = normal, 2.7 = shut, .5 = wide; eye (right, up); smile -1..1."""
    p = {'jaw': (-jaw, 0, 0), 'mouth': dict(rot=(0, 0, 0), pos=(0, .25 * max(smile, 0), 0), scale=(1 + .25 * smile - .2 * mouth, 1, 1)),
         'smirk': (0, 0, 14 * smile), 'fold': dict(rot=(0, 0, 4 * smile), scale=(1, 1 + .12 * smile, 1))}
    for s, b, l in (('l', brow_l, lid_l), ('r', brow_r, lid_r)):
        k = KS[s]
        p['brow_' + s] = dict(rot=(0, 0, 1 * k * b[1]), pos=(0, b[0], 0))
        p['lid_' + s] = dict(scale=(1, l, 1))
        p['pupil_' + s] = dict(pos=(eye[0] * .65, eye[1] * .35, 0))
    return p


CALM = mood()
GRIN = mood(jaw=9, brow_l=(.5, -6), brow_r=(.7, -6), lid_l=1.7, lid_r=1.7, smile=1)
LAUGH = mood(jaw=20, brow_l=(.8, -10), brow_r=(.9, -10), lid_l=2.7, lid_r=2.6, smile=1)
STRAIN = mood(jaw=5, brow_l=(-.5, 14), brow_r=(-.5, 14), lid_l=1.9, lid_r=1.8, smile=-.3)
AIM_L = mood(jaw=2, brow_l=(-.4, 12), brow_r=(.6, -4), lid_l=1.9, lid_r=.85, smile=.6)
AIM_R = mood(jaw=2, brow_l=(.7, -4), brow_r=(-.4, 12), lid_l=.9, lid_r=1.9, smile=.6)
WIDE = mood(jaw=12, brow_l=(1, -10), brow_r=(1.1, -8), lid_l=.45, lid_r=.45, smile=-.2, mouth=1)
SHUT = mood(jaw=6, brow_l=(-.6, 12), brow_r=(-.6, 12), lid_l=2.7, lid_r=2.6, smile=-.6)
HOT = mood(jaw=4, brow_l=(.6, -16), brow_r=(-.5, 14), lid_l=1.5, lid_r=2.6, smile=-.8, eye=(.6, -.4))


def blink(c, *ts):
    for t in ts:
        for s, k in (('l', 2.6), ('r', 2.5)):
            v = c.value('lid_' + s, 'scale', [t - .02, t + .2])[:, 1]
            c.scale('lid_' + s, [(t, (1, v[0], 1), 'linear'), (t + .05, (1, k, 1), 'out_quad'), (t + .09, (1, k, 1), 'linear'), (t + .19, (1, v[1], 1), 'in_out_sine')])


def merge(*ps):
    out = {}
    for p in ps:
        for b, v in p.items():
            out[b] = v
    return out


def swing(s, a, tip=0, z=0, curl=.12):
    """Bucket on side s: a = degrees forward (+) or back (-) on its chain, z = sideways, tip = extra pitch of the bucket (-: mouth forward)."""
    k = '_' + s
    p = {'chain%s%d' % (k, i): (a * (curl if i > 1 else 1 - 3 * curl), 0, z * (curl if i > 1 else 1 - 3 * curl)) for i in (1, 2, 3, 4)}
    p['bucket' + k] = (tip, 0, 0)
    return p




def hand_R(fingers, thumb):
    """Hand rotation from where the fingers point and where the thumb side points."""
    y = -np.array(fingers, float) / np.linalg.norm(fingers)
    z = -np.array(thumb, float)
    z = z - np.dot(z, y) * y
    z /= np.linalg.norm(z)
    return tuple(euler(np.stack([np.cross(y, z), y, z], 1)))


MUG = dict(on='body', at=(-5.2, 11.6, -7), R=hand_R((.3, -.7, -.5), (.9, .3, 0)), pole=(-1, -.2, .3))
OFFER = dict(on='chest', at=(-3.6, 17.2, -12.2), R=hand_R((.25, .1, -1), (0, 1, .1)), pole=(-1, -.7, .2))
DRINK = dict(on='head', at=(-3.8, 22.4, -8.2), R=hand_R((1, .05, .1), (.1, 1, .25)), pole=(-1, -.5, -.2))
EMPTY = dict(on='chest', at=(-4.6, 18.4, -11.4), R=hand_R((.35, 0, -1), (.9, -.75, .1)), pole=(-1, -.5, .2))
WIPE = dict(on='head', at=(1.2, 22.6, -7.4), R=hand_R((1, .1, .3), (0, 1, 0)), pole=(-1, .2, -.4))
FACE_L = dict(on='head', at=(.4, 25.4, -9.6), R=hand_R((.7, .7, 0), (-.7, .7, 0)), pole=(-1, -.3, -.4))
OUT_L = dict(on='chest', at=(-15.5, 21.5, -3), R=hand_R((-1, .25, -.2), (0, .3, -1)), pole=(-.2, -1, .2))
OUT_R = dict(on='chest', at=(15.5, 21.5, -3), R=hand_R((1, .25, -.2), (0, .3, -1)), pole=(.2, -1, .2))


def rest_at(a, t, ease='in_out_sine'):
    a.key(t, 'rest', ease)
    return a


def clips():
    # ---------------------------------------------------------------- idle: breath, weight from hip to hip, a look into each bucket, one shrug
    a = Act('idle', 6.0, True)
    a.key(0, merge(CALM, {'body': dict(rot=(0, 0, 0), pos=(.5, -.35, 0)), 'torso': (0, 0, 0), 'chest': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'head': (0, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0))}))
    a.key(.7, merge(CALM, {'head': (0, 0, 0)}))
    a.key(.95, mood(brow_l=(.4, -4), brow_r=(.5, -4), eye=(-1, -.6), lid_l=1.1))                  # eyes first, head second
    a.key(1.25, {'head': (-13, 40, 7)}, 'out_cubic')
    a.key(2.1, {'head': (-14, 42, 8)}, 'linear')
    a.key(2.2, mood(brow_l=(.4, -4), brow_r=(.5, -4), eye=(-1, -.6), lid_l=1.1, smile=.7))
    a.key(2.45, merge(mood(eye=(1, -.3), lid_l=1.2, lid_r=1.1), {'body': dict(rot=(0, 0, 0), pos=(-.6, -.45, 0))}))
    a.key(2.85, {'head': (-6, -44, -8)}, 'in_out_cubic')
    a.key(3.0, mood(brow_l=(.7, -10), brow_r=(-.4, 10), eye=(1, -.3), lid_l=1.1, lid_r=1.5, smile=-.4))
    a.key(3.6, merge(mood(brow_l=(.7, -10), brow_r=(-.4, 10), eye=(1, -.3), lid_l=1.1, lid_r=1.5, smile=-.4), {'head': (-7, -46, -9)}), 'linear')
    a.key(4.1, merge(CALM, {'head': (0, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'chest': dict(rot=(0, 0, 0), pos=(0, 0, 0))}), 'in_out_cubic')
    a.key(4.3, {'yoke': dict(rot=(0, 0, 0), pos=(0, -.3, 0)), 'chest': dict(rot=(-3, 0, 0), pos=(0, -.4, 0))})
    a.key(4.48, {'yoke': dict(rot=(0, 3, 2), pos=(0, 1.3, 0)), 'chest': dict(rot=(4, 0, 0), pos=(0, .5, 0)), 'head': (-4, 0, 3)}, 'out_cubic')      # hitch the yoke
    a.key(4.62, {'yoke': dict(rot=(0, 0, 0), pos=(0, -.25, 0)), 'chest': dict(rot=(-2, 0, 0), pos=(0, -.3, 0)), 'head': (2, 0, 0)}, 'in_quad')
    a.key(4.95, merge(mood(smile=.5), {'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'chest': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'head': (0, 0, 0)}))
    a.sway('chest', 'x', 1.1, 3.0, phase=.1).sway('torso', 'x', .8, 3.0).sway('yoke', 'z', 1.0, 3.0, phase=.3).sway('body', 'z', 1.2, 6.0, phase=.1)
    a.sway('chain_l1', 'x', 2.5, 3.0, phase=.2).sway('chain_r1', 'x', 2.5, 2.0, phase=.55)
    blink(a.c, .55, 2.35, 3.95, 5.3)
    a.foot('l', (0, (0, 0, 0))).done()

    # ---------------------------------------------------------------- walking: the hips do everything, the yoke glides
    LEN = m.stride / 5.2

    def gait(name, way, lean, turn=0, side=0, duty=.40, lift=3.4, low=-2.1, headkey=None, face=CALM):
        a = Act(name, LEN, True)
        a.key(0, merge(face, {'body': dict(rot=(0, turn, 0), pos=(0, 0, 0)), 'torso': (lean, -turn * .6, side), 'chest': (lean * .3, -turn * .4, side * .4),
                              'head': headkey or (-lean * 1.3, 0, 0), 'yoke': (0, 0, -side * .9)}))
        a.sway('body', 'y', .22, LEN / 2, phase=.05, bias=low, channel='pos').sway('body', 'x', .55, LEN, phase=.45, channel='pos')
        w = 9 if way == 'forward' else -7 if way == 'back' else 0
        a.sway('body', 'y', w, LEN, phase=.25).sway('body', 'z', 6.5, LEN, phase=.46)
        a.sway('torso', 'y', -w * .8, LEN, phase=.27).sway('torso', 'z', -5.2, LEN, phase=.48)
        a.sway('chest', 'y', -w * .2, LEN, phase=.3).sway('chest', 'z', -1.3, LEN, phase=.5)
        a.sway('yoke', 'z', 1.6, LEN, phase=.7).sway('yoke', 'x', 1.2, LEN / 2, phase=.3).sway('head', 'z', 1.2, LEN, phase=.6)
        a.sway('chain_l1', 'x', 9, LEN, phase=.2).sway('chain_r1', 'x', 9, LEN, phase=.75).sway('chain_l1', 'z', 5, LEN, phase=.4).sway('chain_r1', 'z', 5, LEN, phase=.4)
        a.hand('l', (0, GRIP_L))
        a.step('l', 0, way, duty, lift, 24 if way == 'forward' else 10).step('r', .5, way, duty, lift, 24 if way == 'forward' else 10)
        a.done()
        return a
    gait('run', 'forward', -5)
    gait('run_back', 'back', 5, headkey=(-6, -34, -4), face=mood(eye=(1, 0), brow_l=(.5, -4)))
    gait('strafe_l', 'left', -3, turn=12, side=5, duty=.40, lift=2.8, low=-1.9, headkey=(4, 6, -4), face=mood(eye=(-.8, 0)))
    gait('strafe_r', 'right', -3, turn=-12, side=-5, duty=.40, lift=2.8, low=-1.9, headkey=(4, -6, 4), face=mood(eye=(.8, 0)))

    # ---------------------------------------------------------------- air and landing: not a drop must be lost
    a = Act('air', 1.2, True)
    a.key(0, merge(mood(jaw=7, brow_l=(.9, -8), brow_r=(1, -8), lid_l=.6, lid_r=.6, eye=(-.8, -1), mouth=.6),
                   {'body': dict(rot=(-3, 0, 0), pos=(0, .2, 0)), 'torso': (-7, 6, 0), 'chest': (-5, 6, 0), 'head': (-6, 18, 5), 'yoke': (0, 0, 0),
                    'skirt_fl': (16, 0, -10), 'skirt_fr': (18, 0, 10), 'skirt_bl': (-20, 0, -10), 'skirt_br': (-20, 0, 10), 'apron1': (26, 0, 0)},
                   swing('l', 6, z=-16), swing('r', -8, z=16)))
    a.sway('yoke', 'z', 5, 1.2).sway('chest', 'z', -3, 1.2, phase=.05).sway('body', 'z', 2.5, 1.2, phase=.5).sway('chain_l1', 'x', 8, .6).sway('chain_r1', 'x', 8, .6, phase=.4)
    for q, p in (('skirt_fl', 0), ('skirt_fr', .3), ('skirt_bl', .5), ('skirt_br', .8), ('apron1', .2)):
        a.sway(q, 'x', 4, .4, phase=p)
    a.hand('l', (0, GRIP_L))
    a.foot('l', (0, (0, 2.6, -2.4), (16, 0, 0)), (.6, (0, 3.2, -1.6), (8, 0, 0)))
    a.foot('r', (0, (0, 1.0, 2.6), (-34, 0, 0)), (.6, (0, .4, 1.8), (-24, 0, 0)))
    a.done()

    a = Act('land', .4)
    a.key(0, merge(mood(lid_l=1.5, lid_r=1.5, brow_l=(-.3, 6), brow_r=(-.3, 6)), {'body': dict(rot=(0, 0, 0), pos=(0, -.4, 0)), 'torso': (0, 0, 0), 'chest': (0, 0, 0), 'head': (0, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)),
                          'yoke_l': (0, 0, 0), 'yoke_r': (0, 0, 0)}), 'linear')
    a.key(.09, merge(SHUT, {'body': dict(rot=(-4, 0, 0), pos=(0, -4.2, 1)), 'torso': (-10, 0, 0), 'chest': (-9, 0, 0), 'head': (16, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, -.6, 0)),
                            'yoke_l': (0, 0, 14), 'yoke_r': (0, 0, -14)}), 'out_quad')
    a.key(.20, merge(mood(smile=.4), {'body': dict(rot=(0, 0, 0), pos=(0, .1, 0)), 'torso': (3, 0, 0), 'chest': (3, 0, 0), 'head': (-4, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, .7, 0)),
                                     'yoke_l': (0, 0, -8), 'yoke_r': (0, 0, 8)}), 'in_out_quad')
    a.key(.40, merge(CALM, {'body': dict(rot=(0, 0, 0), pos=(0, -.35, 0)), 'torso': (0, 0, 0), 'chest': (0, 0, 0), 'head': (0, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)),
                           'yoke_l': (0, 0, 0), 'yoke_r': (0, 0, 0)}))
    a.hand('l', (0, GRIP_L, 'linear'), (.22, GRIP_L), (.4, HIP_L)).foot('l', (0, (0, 0, 0))).done()

    # ---------------------------------------------------------------- dodge: rubber boots on a wet floor, and she meant to do that
    a = Act('dodge', .5)
    Z = {'body': dict(rot=(0, 0, 0), pos=(0, -.35, 0)), 'torso': (0, 0, 0), 'chest': (0, 0, 0), 'head': (0, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0))}
    a.key(0, merge(CALM, Z, swing('l', 0), swing('r', 0)))
    a.key(.09, merge(WIDE, {'body': dict(rot=(10, -18, 0), pos=(0, -4.4, 2.6)), 'torso': (8, -10, 0), 'chest': (6, -6, -6), 'head': (-14, 30, 6), 'yoke': dict(rot=(0, -10, 10), pos=(0, 0, 0))},
                     swing('l', -40), swing('r', -46)), 'out_cubic')
    a.key(.26, merge(mood(jaw=6, brow_l=(.8, -8), brow_r=(.9, -8), lid_l=.8, lid_r=.8, smile=1), {'body': dict(rot=(14, -24, 4), pos=(0, -5, 3)), 'torso': (10, -10, 0), 'chest': (6, -8, 6), 'head': (-18, 36, -4), 'yoke': dict(rot=(0, -8, -14), pos=(0, 0, 0))},
                     swing('l', -52), swing('r', -34)), 'linear')
    a.key(.38, merge(mood(smile=1), {'body': dict(rot=(-8, 0, 0), pos=(0, .1, -1)), 'torso': (-8, 0, 0), 'chest': (-4, 0, 0), 'head': (10, 0, 0), 'yoke': dict(rot=(0, 4, 4), pos=(0, .8, 0))},
                     swing('l', 40), swing('r', 36)), 'in_out_quad')
    a.key(.5, merge(CALM, Z, swing('l', 0), swing('r', 0)))
    a.hand('l', (0, HIP_L, 'linear'), (.08, GRIP_L), (.36, GRIP_L), (.5, HIP_L))
    a.foot('l', (0, (0, 0, 0)), (.09, (0, .8, -7), (24, 0, 0), 'out_cubic'), (.26, (.6, .3, -8.4), (16, 0, 0), 'linear'), (.38, (0, 1.4, -1), (0, 0, 0)), (.44, (0, 0, 0), (0, 0, 0), 'in_quad'))
    a.foot('r', (0, (0, 0, 0)), (.09, (0, 0, 1.6), (0, -30, 0), 'out_cubic'), (.26, (0, 0, .8), (0, -34, 0), 'linear'), (.40, (0, 0, 0), (0, 0, 0)))
    a.done()

    # ---------------------------------------------------------------- primary: water. The whole trunk is the pendulum, the yoke's left end the hammer
    U = {'torso': (0, 0, 0), 'chest': (0, 0, 0), 'head': (0, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'yoke_l': (0, 0, 0), 'yoke_r': (0, 0, 0)}
    a = Act('primary', .5)
    a.key(0, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.key(.085, merge(AIM_L, {'torso': (5, 18, -3), 'chest': (6, 26, -4), 'head': (-10, -38, 4), 'yoke': dict(rot=(0, 8, 6), pos=(0, 0, 0)), 'yoke_l': (0, 8, 0)}, swing('l', -60, 20), swing('r', 20)), 'out_cubic')
    a.key(.17, merge(mood(jaw=10, brow_l=(-.3, 10), brow_r=(.5, -4), lid_l=1.5, lid_r=1.1, smile=.8), {'torso': (-15, -22, 4), 'chest': (-14, -34, 6), 'head': (24, 46, -6), 'yoke': dict(rot=(4, -14, -10), pos=(-1.5, .4, -1.5)),
                                 'yoke_l': (0, -9, -6)}, swing('l', 95, -150), swing('r', -30)), 'in_quad')
    a.key(.27, merge(mood(jaw=4, brow_l=(0, 0), brow_r=(.6, -6), smile=1), {'torso': (-12, -24, 3), 'chest': (-11, -36, 5), 'head': (20, 50, -5), 'yoke': dict(rot=(4, -15, -6), pos=(-1.5, .2, -1.2)), 'yoke_l': (0, 0, 5)},
                     swing('l', 80, -165), swing('r', -20)), 'out_quad')
    a.key(.5, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.mark('fire', .18)
    a.hand('l', (0, HIP_L, 'linear'), (.07, GRIP_L, 'out_quad'), (.32, GRIP_L), (.5, HIP_L)).done()

    # ---------------------------------------------------------------- primary_2: embers. Bowled over the top of her head in a full circle, she ducks under it
    a = Act('primary_2', .5)
    a.key(0, merge(CALM, U, swing('l', 0), {'chain_r1': (0, 0, 0), 'bucket_r': (0, 0, 0)}))
    a.key(.08, merge(AIM_R, {'torso': (-6, -12, -4), 'chest': (-8, -16, -7), 'head': (12, 26, 8), 'yoke': dict(rot=(0, -6, -14), pos=(0, -.3, 0)), 'yoke_r': (0, 0, -6), 'chain_r1': (-70, 0, 0), 'bucket_r': (-10, 0, 0)}, swing('l', 16)), 'out_quad')
    a.key(.18, merge(HOT, {'torso': (-8, 22, 6), 'chest': (-16, 40, 10), 'head': (8, -48, -16), 'yoke': dict(rot=(-8, 24, 20), pos=(1.5, 1.4, -1)), 'yoke_r': (0, 0, 10), 'chain_r1': (-235, 0, 0), 'bucket_r': (-20, 0, 0)}, swing('l', -20)), 'in_out_quad')
    a.key(.30, merge(mood(brow_l=(.6, -10), brow_r=(.2, 4), lid_l=1.0, lid_r=1.6, smile=.7), {'torso': (-10, 24, 2), 'chest': (-14, 42, 2), 'head': (14, -52, -6), 'yoke': dict(rot=(4, 24, -4), pos=(1.2, .2, -1)), 'yoke_r': (0, 0, -6),
                                 'chain_r1': (-330, 0, 0), 'bucket_r': (0, 0, 0)}, swing('l', -8)), 'linear')
    a.key(.5, merge(CALM, U, swing('l', 0), {'chain_r1': (-360, 0, 0), 'bucket_r': (0, 0, 0)}), 'out_sine')
    a.mark('fire', .18)
    a.hand('l', (0, HIP_L, 'linear'), (.08, GRIP_L, 'out_quad'), (.34, GRIP_L), (.5, HIP_L)).done()

    # ---------------------------------------------------------------- secondary: water leaps over her own head into the ember bucket. And back.
    def juggle(name, s):
        k = KS[s]
        o = 'r' if s == 'l' else 'l'
        a = Act(name, .6)
        a.key(0, merge(CALM, U, swing('l', 0), swing('r', 0)))
        a.key(.09, merge(mood(brow_l=(-.3, 8), brow_r=(-.3, 8), eye=(k, -.5), lid_l=1.4, lid_r=1.4), {'torso': (-6, 0, -6 * k), 'chest': (-6, -6 * k, -9 * k), 'head': (4, -18 * k, 4 * k),
                                'yoke': dict(rot=(0, 0, -10 * k), pos=(0, -.5, 0)), 'yoke_' + s: (0, 0, -8 * k)}, swing(s, 0, z=14 * k), swing(o, 0)), 'out_quad')
        a.key(.19, merge(WIDE if s == 'l' else mood(jaw=8, brow_l=(-.4, 14), brow_r=(-.4, 14), lid_l=2.6, lid_r=2.5, smile=-.6),
                         {'torso': (8, 0, 9 * k), 'chest': (10, 6 * k, 12 * k), 'head': (22 if s == 'l' else -16, 10 * k, -8 * k), 'yoke': dict(rot=(0, 0, 18 * k), pos=(0, 1.8, 0)), 'yoke_' + s: (0, 0, 12 * k)},
                         {'chain_%s1' % s: (0, 0, 40 * k), 'bucket_' + s: (0, 0, 130 * k)}, swing(o, 0, z=-12 * k)), 'in_quad')
        a.key(.33, merge(mood(jaw=5, brow_l=(.9, -8), brow_r=(.9, -8), lid_l=.6, lid_r=.6, eye=(-k * .6, 1)), {'torso': (4, 0, 7 * k), 'chest': (6, -2 * k, 10 * k), 'head': (24 if s == 'l' else 4, 18 * k, 2 * k),
                         'yoke': dict(rot=(0, 0, 16 * k), pos=(0, 1.2, 0)), 'yoke_' + s: (0, 0, 4 * k)}, {'chain_%s1' % s: (0, 0, 22 * k), 'bucket_' + s: (0, 0, 70 * k)}, swing(o, 0, z=0)), 'out_quad')
        a.key(.43, merge(mood(brow_l=(.3, 0), brow_r=(.3, 0), eye=(-k, -.4), smile=.4), {'torso': (-3, 0, 10 * k), 'chest': (-4, 6 * k, 13 * k), 'head': (-2, 34 * k, -4 * k), 'yoke': dict(rot=(0, 0, 12 * k), pos=(0, -.5, 0)), 'yoke_' + o: (0, 0, 14 * k),
                         'yoke_' + s: (0, 0, 0)}, {'chain_%s1' % s: (0, 0, -6 * k), 'bucket_' + s: (0, 0, 0)}, swing(o, 0, z=0)), 'in_quad')
        a.key(.6, merge(CALM, U, {'chain_%s1' % s: (0, 0, 0), 'bucket_' + s: (0, 0, 0)}, swing(o, 0)), 'in_out_sine')
        a.mark('pour', .19).mark('catch', .42)
        a.hand('l', (0, HIP_L, 'linear'), (.08, GRIP_L, 'out_quad'), (.46, GRIP_L), (.6, HIP_L)).done()
    juggle('secondary', 'l')
    juggle('secondary_2', 'r')

    # ---------------------------------------------------------------- reload: the yoke is a pump handle, two strokes
    a = Act('reload', 1.1)
    a.key(0, merge(CALM, U, swing('l', 0), swing('r', 0)))
    for t, k, q in ((.16, 1, 1), (.40, -1, 1.1), (.62, 1, 1.0), (.84, -1, .7)):
        a.key(t, merge(STRAIN if q > .8 else mood(smile=.6), {'torso': (-8 * q, 0, 8 * k * q), 'chest': (-8 * q, 8 * k, 12 * k * q), 'head': (8, -12 * k, -9 * k), 'yoke': dict(rot=(0, 0, 15 * k * q), pos=(0, -.6, 0)),
                                'yoke_l': (0, 0, 7 * k), 'yoke_r': (0, 0, 7 * k)}), 'in_out_quad')
    for t in (.28, .51, .73):
        a.key(t, {'torso': (2, 0, 0), 'chest': (4, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 1.1, 0))}, 'in_out_sine')
    a.key(1.1, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.mark('stroke', .16).mark('stroke', .40).mark('stroke', .62).mark('full', .84)
    a.hand('l', (0, HIP_L, 'linear'), (.12, GRIP_L, 'out_quad'), (.88, GRIP_L), (1.1, HIP_L)).done()

    # ---------------------------------------------------------------- a1: the yoke becomes a crane that points where the water goes
    a = Act('a1', .5)
    a.key(0, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.key(.08, merge(AIM_L, {'torso': (6, 8, 0), 'chest': (8, 10, 6), 'head': (-10, -14, 0), 'yoke': dict(rot=(0, 6, -6), pos=(0, .6, 0))}, swing('l', -30), swing('r', 0)), 'out_quad')
    a.key(.19, merge(mood(jaw=3, brow_l=(.4, -4), brow_r=(.9, -8), lid_l=1.3, lid_r=1.2, smile=1), {'torso': (-20, -20, 4), 'chest': (-22, -26, 14), 'head': (34, 42, -14), 'yoke': dict(rot=(2, -20, 4), pos=(-2, .8, 0)), 'yoke_l': (0, -4, 12)},
                     swing('l', 40, -130), swing('r', -20)), 'in_out_quad')
    a.key(.34, merge(mood(jaw=5, brow_l=(.5, -6), brow_r=(1, -8), lid_l=1.4, lid_r=1.3, smile=1), {'torso': (-22, -22, 4), 'chest': (-25, -24, 18), 'head': (38, 42, -18), 'yoke': dict(rot=(2, -20, 8), pos=(-2, .6, 0)), 'yoke_l': (0, -4, 14)},
                     swing('l', 34, -150), swing('r', -26)), 'linear')
    a.key(.5, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.mark('fire', .20)
    a.hand('l', (0, HIP_L, 'linear'), (.08, GRIP_L, 'out_quad'), (.36, GRIP_L), (.5, HIP_L)).done()

    # ---------------------------------------------------------------- a2: same job, but hot: arm's length, face behind her hand, trunk leaning away
    a = Act('a2', .5)
    a.key(0, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.key(.08, merge(AIM_R, {'torso': (-4, -8, 0), 'chest': (-4, -12, -4), 'head': (6, 16, 0), 'yoke': dict(rot=(0, -4, 4), pos=(0, .4, 0))}, swing('l', 0), swing('r', -24)), 'out_quad')
    a.key(.20, merge(HOT, {'torso': (12, 34, 3), 'chest': (13, 44, 4), 'head': (-14, -34, -20), 'yoke': dict(rot=(-10, 26, 8), pos=(2, 1.4, 1)), 'yoke_r': (0, 4, -8)}, swing('l', 10), swing('r', 30, -125)), 'in_out_quad')
    a.key(.35, merge(mood(jaw=6, brow_l=(.8, -16), brow_r=(-.6, 16), lid_l=1.9, lid_r=2.6, smile=-.9, eye=(.6, -.4)), {'torso': (14, 36, 5), 'chest': (16, 46, 6), 'head': (-14, -30, -24), 'yoke': dict(rot=(-12, 26, 5), pos=(2, 1.2, 1)), 'yoke_r': (0, 4, -10)},
                     swing('l', 14), swing('r', 26, -145)), 'linear')
    a.key(.5, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.mark('fire', .21)
    a.hand('l', (0, HIP_L, 'linear'), (.18, FACE_L, 'out_quad'), (.36, FACE_L), (.5, HIP_L)).done()

    # ---------------------------------------------------------------- a3: one full turn on the heel, both buckets flying level with the yoke
    a = Act('a3', .6)
    B0 = {'body': dict(rot=(0, 0, 0), pos=(0, -.35, 0)), 'root': (0, 0, 0)}
    a.key(0, merge(CALM, U, B0, {'chain_l1': (0, 0, 0), 'chain_r1': (0, 0, 0), 'chain_l2': (0, 0, 0), 'chain_r2': (0, 0, 0)}))
    a.key(.11, merge(STRAIN, {'body': dict(rot=(-4, -24, 0), pos=(0, -2.6, 0)), 'root': (0, -20, 0), 'torso': (-8, -16, 0), 'chest': (-8, -14, 0), 'head': (12, 24, 0), 'yoke': dict(rot=(0, -8, -9), pos=(0, 1.4, 0)),
                              'chain_l1': (-20, 0, -10), 'chain_r1': (20, 0, 10)}), 'out_cubic')
    a.key(.35, merge(mood(jaw=16, brow_l=(-.3, 10), brow_r=(-.3, 10), lid_l=1.5, lid_r=1.4, smile=.6), {'body': dict(rot=(6, 14, 0), pos=(0, -1.6, 0)), 'root': (0, 250, 0), 'torso': (4, 12, 0), 'chest': (4, 12, 0), 'head': (0, 26, 0), 'yoke': dict(rot=(0, 8, 0), pos=(0, 1.2, 0)),
                              'yoke_l': (0, 0, -8), 'yoke_r': (0, 0, 8), 'chain_l1': (0, 0, -98), 'chain_r1': (0, 0, 98), 'chain_l2': (0, 0, -12), 'chain_r2': (0, 0, 12)}), 'in_quad')
    a.key(.48, merge(mood(jaw=8, smile=1, brow_l=(.5, -4), brow_r=(.5, -4)), {'body': dict(rot=(2, 6, 0), pos=(0, -2.4, 0)), 'root': (0, 352, 0), 'torso': (-4, -4, 0), 'chest': (-6, -8, 0), 'head': (8, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)),
                              'yoke_l': (0, 0, 6), 'yoke_r': (0, 0, -6), 'chain_l1': (0, 0, -50), 'chain_r1': (0, 0, 50)}), 'out_quad')
    a.key(.6, merge(CALM, U, B0, {'root': (0, 360, 0), 'chain_l1': (0, 0, 0), 'chain_r1': (0, 0, 0), 'chain_l2': (0, 0, 0), 'chain_r2': (0, 0, 0)}))
    a.mark('hit', .35)
    a.hand('l', (0, HIP_L, 'linear'), (.09, GRIP_L, 'out_quad'), (.48, GRIP_L), (.6, HIP_L))
    a.foot('l', (0, (0, 0, 0)), (.11, (.8, 0, 0)), (.35, (2.4, 0, .6), (0, 0, 0)), (.6, (0, 0, 0)))
    a.foot('r', (0, (0, 0, 0)), (.11, (0, 0, 1.6), (-10, 0, 0)), (.24, (3.5, 3.6, 1), (-20, 0, 0)), (.38, (2.4, 3.2, 1.6), (-24, 0, 0)), (.49, (0, 0, 0), (0, 0, 0), 'in_quad'))
    a.done()

    # ---------------------------------------------------------------- ult: over the head, down in front of her, both buckets at once. After forty years.
    a = Act('ult', 2.2)
    B1 = {'body': dict(rot=(0, 0, 0), pos=(0, -.35, 0)), 'torso': (0, 0, 0), 'chest': (0, 0, 0), 'head': (0, 0, 0), 'yoke_l': (0, 0, 0), 'yoke_r': (0, 0, 0)}
    a.key(0, merge(CALM, B1, swing('l', 0), swing('r', 0)))
    a.key(.14, merge(STRAIN, {'body': dict(rot=(-4, 0, 0), pos=(0, -3.2, 0)), 'torso': (-8, 4, 0), 'chest': (-8, 8, 0), 'head': (8, -4, 0)}), 'out_quad')
    a.key(.34, merge(mood(jaw=10, brow_l=(-.3, 8), brow_r=(-.3, 8), lid_l=1.5, lid_r=1.5), {'body': dict(rot=(2, 0, 0), pos=(0, -.2, 0)), 'torso': (8, 6, 0), 'chest': (10, 11, 0), 'head': (18, -10, 0), 'yoke_l': (0, 0, 10), 'yoke_r': (0, 0, -10)}), 'in_out_quad')
    a.key(.60, merge(STRAIN, {'body': dict(rot=(-14, 0, 0), pos=(0, -4.0, 2.4)), 'torso': (-14, 6, 0), 'chest': (-12, 11, 0), 'head': (30, -12, 0), 'yoke_l': (0, 0, 8), 'yoke_r': (0, 0, -8)}), 'in_quad')
    a.key(.72, merge(mood(brow_l=(.8, -8), brow_r=(1, -8), lid_l=.9, lid_r=.9, eye=(-1, -.3)), {'body': dict(rot=(-12, 0, 0), pos=(0, -3.4, 2.2)), 'torso': (-10, 6, 0), 'chest': (-8, 11, 0), 'head': (24, 4, 4), 'yoke_l': (0, 0, 0), 'yoke_r': (0, 0, 0)}), 'out_quad')
    a.key(.86, merge(mood(brow_l=(.8, -8), brow_r=(1, -8), lid_l=.9, lid_r=.9, eye=(1, -.3), smile=.8), {'head': (24, -26, -4)}), 'in_out_cubic')
    a.key(1.02, merge(GRIN, {'body': dict(rot=(-4, 0, 0), pos=(0, -4.6, 4.2)), 'torso': (0, 6, 0), 'chest': (2, 11, 0), 'head': (14, -12, 0)}, swing('l', -14, 16), swing('r', -14, 16)), 'in_out_quad')
    a.key(1.20, merge(LAUGH, {'body': dict(rot=(-20, 0, 0), pos=(0, -2.2, -1.6)), 'torso': (-20, 6, 0), 'chest': (-16, 11, 0), 'head': (42, -12, 0), 'yoke_l': (0, 0, -6), 'yoke_r': (0, 0, 6)}, swing('l', 46, -150), swing('r', 46, -150)), 'in_quad')
    a.key(1.48, merge(LAUGH, {'body': dict(rot=(-20, 0, 0), pos=(0, -1.8, -1.8)), 'torso': (-22, 6, 0), 'chest': (-16, 11, 0), 'head': (44, -12, 6)}, swing('l', 44, -160), swing('r', 44, -160)), 'linear')
    a.key(1.72, merge(GRIN, {'body': dict(rot=(4, 0, 0), pos=(0, -1.6, 0)), 'torso': (8, 6, 0), 'chest': (10, 11, 0), 'head': (12, -10, 0)}, swing('l', 0), swing('r', 0)), 'in_out_quad')
    a.key(1.92, merge(mood(smile=1), {'body': dict(rot=(0, 0, 0), pos=(0, -1.8, 0)), 'torso': (-4, 0, 0), 'chest': (-6, 0, 0), 'head': (8, 0, 0), 'yoke_l': (0, 0, 9), 'yoke_r': (0, 0, -9)}), 'in_quad')
    a.key(2.2, merge(CALM, B1, swing('l', 0), swing('r', 0)))
    a.yoke((0, None, None, 'linear'), (.14, None, None, 'linear'), (.36, (0, 33, 0), (0, -6, 0), 'out_quad'), (.60, (0, 18.6, -11), (0, 0, 0), 'in_quad'), (.72, (0, 19.2, -10.8), (0, 0, 0), 'out_quad'),
           (1.02, (0, 19.4, -8.4), (0, 0, 0), 'in_out_quad'), (1.20, (0, 21.5, -16), (0, 0, 0), 'in_quad'), (1.48, (0, 20.6, -16.4), (0, 0, 0), 'linear'), (1.74, (0, 33, -2), (0, -8, 0), 'in_out_quad'), (1.92, None, None, 'in_quad'), (2.2, None, None, 'linear'))
    Y_R = dict(on='yoke', at=(7.2, 22.4, 3.6), R=(60, 0, 90), pole=(1, -.9, .1))
    Y_L = dict(on='yoke', at=(-7.2, 22.4, 3.6), R=(60, 0, -90), pole=(-1, -.9, .1))
    a.hand('l', (0, HIP_L, 'linear'), (.12, GRIP_L, 'out_quad'), (.24, Y_L), (1.8, Y_L), (1.95, GRIP_L), (2.2, HIP_L))
    a.hand('r', (0, GRIP_R, 'linear'), (.14, GRIP_R), (.24, Y_R), (1.8, Y_R), (1.95, GRIP_R), (2.2, GRIP_R))
    a.foot('l', (0, (0, 0, 0)), (.9, (0, 0, 0)), (1.08, (0, 2.6, -2), (10, 0, 0)), (1.18, (0, 0, -4.6), (0, 0, 0), 'in_quad'), (1.56, (0, 0, -4.6)), (1.66, (0, 1.6, -2)), (1.78, (0, 0, 0)))
    a.foot('r', (0, (0, 0, 0)), (1.02, (0, 0, 0)), (1.2, (0, .3, .6), (-24, 0, 0)), (1.5, (0, .3, .6), (-24, 0, 0)), (1.7, (0, 0, 0)))
    a.mark('down', .60).mark('fire', 1.20)
    a.done()

    # ---------------------------------------------------------------- hit, stun, death
    a = Act('hit', .35)
    a.key(0, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.key(.06, merge(SHUT, {'torso': (9, -6, 5), 'chest': (10, -10, 7), 'head': (-16, 8, 10), 'yoke': dict(rot=(0, 5, -12), pos=(0, .8, .4)), 'yoke_l': (0, 0, -9), 'yoke_r': (0, 0, -9)}, swing('l', 24), swing('r', -20)), 'out_quart')
    a.key(.17, merge(mood(jaw=5, brow_l=(-.6, 14), brow_r=(.3, 2), lid_l=1.7, lid_r=1.1, smile=-.4), {'torso': (-3, 2, -2), 'chest': (-4, 3, -3), 'head': (6, -4, -4), 'yoke': dict(rot=(0, 0, 5), pos=(0, -.3, 0)), 'yoke_l': (0, 0, 4), 'yoke_r': (0, 0, 4)}), 'in_out_quad')
    a.key(.35, merge(CALM, U, swing('l', 0), swing('r', 0)))
    a.done()

    a = Act('stun', 1.6, True)
    a.key(0, merge(mood(jaw=9, brow_l=(.7, -14), brow_r=(.2, 8), lid_l=1.9, lid_r=1.0, smile=-.5), {'body': dict(rot=(0, 0, 0), pos=(0, -1.5, 0)), 'torso': (-5, 0, 0), 'chest': (-5, 0, 0), 'head': (4, 0, 0), 'yoke': (0, 0, 0)}))
    for b, ch, amp in (('body', 'pos', 1.3), ('torso', 'rot', 6), ('chest', 'rot', 5), ('head', 'rot', 13), ('yoke', 'rot', 11)):
        lag = {'body': 0, 'torso': .06, 'chest': .12, 'head': .25, 'yoke': .2}[b]
        a.sway(b, 'x', amp if ch == 'pos' else amp * .8, 1.6, phase=lag + (0 if ch == 'pos' else .25), channel=ch)
        a.sway(b, 'z', amp, 1.6, phase=lag + (.25 if ch == 'pos' else 0), channel=ch)
    a.sway('pupil_l', 'x', .55, .8, channel='pos').sway('pupil_l', 'y', .45, .8, phase=.25, channel='pos')
    a.sway('pupil_r', 'x', -.55, .8, channel='pos').sway('pupil_r', 'y', .45, .8, phase=.25, channel='pos')
    a.hand('l', (0, dict(on='head', at=(-3.4, 28.4, -8.2), R=hand_R((.6, .75, .2), (-.6, .5, -.2)), pole=(-1, -.2, -.5))))
    a.foot('l', (0, (0, 0, 0)), (.25, (0, 0, 0)), (.4, (-.6, 1.2, -.4)), (.55, (-1.2, 0, -.6)), (1.05, (-1.2, 0, -.6)), (1.2, (-.6, 1.0, 0)), (1.35, (0, 0, 0)))
    a.foot('r', (0, (0, 0, 0)), (.65, (0, 0, 0)), (.8, (.8, 1.2, .6)), (.95, (1.2, 0, 1)), (1.4, (1.2, 0, 1)), (1.5, (.6, .8, .5)), (1.6, (0, 0, 0)))
    a.done()

    a = Act('death', 1.9)
    a.key(0, merge(CALM, B1, {'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0))}, swing('l', 0), swing('r', 0)))
    a.key(.10, merge(WIDE, {'body': dict(rot=(8, 0, 0), pos=(0, -.8, 1.4)), 'torso': (8, 0, 0), 'chest': (10, 0, 0), 'head': (-12, 0, 6)}), 'out_cubic')
    a.key(.30, merge(mood(jaw=6, brow_l=(.9, -14), brow_r=(.9, -14), lid_l=1.2, lid_r=1.2, smile=-.6), {'body': dict(rot=(-6, 0, 3), pos=(0, -3.4, 1.4)), 'torso': (-10, 0, 0), 'chest': (-10, 0, 4), 'head': (6, 0, -6)}), 'in_out_sine')
    a.key(.56, merge(SHUT, {'body': dict(rot=(4, 0, 0), pos=(0, -8.2, 5)), 'torso': (-12, 0, 0), 'chest': (-10, 0, 0), 'head': (-6, 0, 4), 'yoke_l': (0, 0, 14), 'yoke_r': (0, 0, -14)}, swing('l', 0), swing('r', 0)), 'in_quad')
    a.key(.66, merge(mood(lid_l=1.5, lid_r=1.5, brow_l=(.6, -10), brow_r=(.6, -10)), {'body': dict(rot=(10, 0, 0), pos=(0, -7.6, 5)), 'torso': (-2, 0, 0), 'chest': (-4, 0, 0), 'head': (8, 10, 4), 'yoke_l': (0, 0, -8), 'yoke_r': (0, 0, 8)}), 'out_quad')
    a.key(1.02, merge(SHUT, {'body': dict(rot=(74, 0, 0), pos=(0, -6.6, 5)), 'torso': (8, 0, 0), 'chest': (10, 0, 0), 'head': (-20, 0, 0), 'yoke_l': (0, 0, 0), 'yoke_r': (0, 0, 0)}, swing('l', 34, 10), swing('r', 26, 10)), 'in_quad')
    a.key(1.16, merge(SHUT, {'body': dict(rot=(70, 0, 0), pos=(0, -6.0, 5)), 'torso': (6, 0, 0), 'chest': (6, 0, 0), 'head': (-8, 6, 0)}), 'out_quad')
    a.key(1.32, merge(mood(jaw=2, lid_l=2.7, lid_r=2.6, brow_l=(.3, -6), brow_r=(.3, -6), smile=.4), {'body': dict(rot=(74, 0, 0), pos=(0, -6.6, 5)), 'torso': (8, 0, 0), 'chest': (10, 0, 0), 'head': (-18, 24, 4)}), 'in_quad')
    a.key(1.9, merge(mood(jaw=2, lid_l=2.7, lid_r=2.6, brow_l=(.3, -6), brow_r=(.3, -6), smile=.7), {'head': (-18, 34, 6)}))
    a.foot('l', (0, (0, 0, 0)), (.18, (0, 0, 0)), (.40, (0, 1.4, -4), (10, 0, 0)), (.56, (-.6, .6, -7.4), (30, 0, 0), 'in_quad'), (.80, (-.6, 1.4, -7.8), (40, 0, 0)), (1.02, (-1, 8, -7), (70, 10, 0), 'out_quad'), (1.28, (-1.4, .8, -7.8), (62, 14, 0), 'in_quad'), (1.36, (-1.4, 1.3, -7.8), (62, 14, 0)), (1.44, (-1.4, .8, -7.8), (62, 14, 0)))
    a.foot('r', (0, (0, 0, 0)), (.26, (0, 0, 0)), (.44, (0, 1.4, -4), (10, 0, 0)), (.60, (.6, .6, -7.2), (30, 0, 0), 'in_quad'), (.80, (.6, 1.4, -7.4), (40, 0, 0)), (1.06, (1, 9.4, -6), (80, -10, 0), 'out_quad'), (1.40, (1.4, .8, -7.6), (62, -16, 0), 'in_quad'), (1.46, (1.4, 1.2, -7.6), (62, -16, 0)), (1.54, (1.4, .8, -7.6), (62, -16, 0)))
    LIE_L = dict(on='chest', at=(-13.6, 15.4, 3.4), R=hand_R((-1, -.5, .2), (0, .2, -1)), pole=(-1, 0, .4))
    a.hand('l', (0, HIP_L, 'linear'), (.10, OUT_L, 'out_quad'), (.5, GRIP_L), (.66, GRIP_L), (1.02, OUT_L), (1.3, LIE_L, 'in_quad'), (1.9, LIE_L))
    a.hand('r', (0, GRIP_R, 'linear'), (1.9, GRIP_R))
    a.mark('sit', .56).mark('thud', 1.02)
    a.done()

    # ---------------------------------------------------------------- spawn: one honest deadlift
    a = Act('spawn', 1.4)
    SQ = {'body': dict(rot=(-14, 0, 0), pos=(0, -4.6, 3.0)), 'torso': (-14, 0, 0), 'chest': (-8, 0, 0), 'head': (4, 0, 0), 'yoke': dict(rot=(20, 0, 0), pos=(0, 0, 0)), 'yoke_l': (0, 0, -3), 'yoke_r': (0, 0, 3)}
    a.key(0, merge(mood(lid_l=1.5, lid_r=1.5, eye=(0, -1)), SQ), 'linear')
    a.key(.16, merge(mood(brow_l=(.6, -4), brow_r=(.8, -4), lid_l=1.0, lid_r=1.0, smile=.5), {'head': (30, 0, 4)}), 'out_cubic')
    a.key(.34, merge(STRAIN, {'body': dict(rot=(-16, 0, 0), pos=(0, -5.2, 3.2)), 'torso': (-16, 0, 0), 'chest': (-10, 0, 0), 'head': (24, 0, 0), 'yoke_l': (0, 0, 10), 'yoke_r': (0, 0, -10)}), 'in_out_sine')
    a.key(.60, merge(mood(jaw=14, brow_l=(-.4, 12), brow_r=(-.4, 12), lid_l=1.8, lid_r=1.7), {'body': dict(rot=(4, 0, 0), pos=(0, .1, 0)), 'torso': (6, 0, 0), 'chest': (8, 0, 0), 'head': (4, 0, 0), 'yoke': dict(rot=(-6, 0, 0), pos=(0, 1.4, 0)), 'yoke_l': (0, 0, 13), 'yoke_r': (0, 0, -13)}), 'in_out_quad')
    a.key(.74, merge(SHUT, {'body': dict(rot=(-3, 0, 0), pos=(0, -2.2, 0)), 'torso': (-6, 0, 0), 'chest': (-6, 0, 0), 'head': (8, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, -.5, 0)), 'yoke_l': (0, 0, -7), 'yoke_r': (0, 0, 7)}), 'in_out_quad')
    a.key(.92, merge(mood(jaw=5, smile=.6), {'body': dict(rot=(0, 0, 2), pos=(-1, -.3, 0)), 'torso': (2, 0, -3), 'chest': (2, 0, 0), 'head': (0, 0, -3), 'yoke': dict(rot=(0, 0, 4), pos=(0, .2, 0)), 'yoke_l': (0, 0, 4), 'yoke_r': (0, 0, -4)}), 'in_out_sine')
    a.key(1.1, merge(mood(smile=1), {'body': dict(rot=(0, 0, -2), pos=(.8, -.5, 0)), 'torso': (0, 0, 3), 'chest': (0, 0, 0), 'head': (-2, 0, 3), 'yoke': dict(rot=(0, 0, -3), pos=(0, 0, 0)), 'yoke_l': (0, 0, 0), 'yoke_r': (0, 0, 0)}))
    a.key(1.4, merge(CALM, B1, {'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0))}))
    a.foot('l', (0, (-1.4, 0, 0), (0, 10, 0)), (.78, (-1.4, 0, 0), (0, 10, 0)), (.88, (-.8, 2.4, -.4), (0, 6, 0)), (.98, (0, 0, 0), (0, 0, 0), 'in_quad'))
    a.foot('r', (0, (1.4, 0, 0), (0, -10, 0)), (.98, (1.4, 0, 0), (0, -10, 0)), (1.07, (.8, 1.8, -.2), (0, -6, 0)), (1.16, (0, 0, 0), (0, 0, 0), 'in_quad'))
    a.hand('l', (0, GRIP_L, 'linear'), (1.12, GRIP_L), (1.4, HIP_L))
    a.mark('lift', .45).mark('stomp', .98)
    a.done()

    # ---------------------------------------------------------------- emote: forty years, not a drop. A tightrope walk on one leg, the yoke stays level
    a = Act('emote', 3.2)
    a.key(0, merge(CALM, B1, {'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0))}))
    a.key(.25, merge(mood(brow_l=(.8, -4), brow_r=(1, -4), eye=(0, 0), smile=.8), {'body': dict(rot=(0, 0, 0), pos=(0, -1.6, 0)), 'torso': (-4, 0, 0), 'chest': (-4, 0, 0), 'head': (4, 0, 0)}))
    a.key(.60, merge(mood(brow_l=(1, -8), brow_r=(1.1, -8), lid_l=.7, lid_r=.7, eye=(-1, -.6), mouth=.6), {'body': dict(rot=(0, 0, 16), pos=(-3, -.7, 0)), 'torso': (0, 0, 8), 'chest': (0, 0, 6), 'head': (0, 14, -14), 'yoke': dict(rot=(0, 0, -30), pos=(0, 1.2, 0))}), 'in_out_quad')
    a.key(1.05, merge(mood(brow_l=(1, -8), brow_r=(1.1, -8), lid_l=.7, lid_r=.7, eye=(-1, -.6), mouth=.6), {'body': dict(rot=(0, 0, 20), pos=(-3.4, -.9, 0)), 'torso': (0, 0, 10), 'chest': (0, 0, 7), 'head': (0, 14, -18), 'yoke': dict(rot=(0, 0, -37), pos=(0, 1.2, 0))}), 'in_out_sine')
    a.key(1.45, merge(mood(brow_l=(1, -8), brow_r=(1.1, -8), lid_l=.7, lid_r=.7, eye=(1, -.6), mouth=.6), {'body': dict(rot=(0, 0, -14), pos=(3, -.7, 0)), 'torso': (0, 0, -9), 'chest': (0, 0, -7), 'head': (0, -14, 14), 'yoke': dict(rot=(0, 0, 30), pos=(0, 1.2, 0))}), 'in_out_quad')
    a.key(1.95, merge(mood(brow_l=(1, -8), brow_r=(1.1, -8), lid_l=.7, lid_r=.7, eye=(1, -.6), mouth=.6), {'body': dict(rot=(0, 0, -19), pos=(3.4, -.9, 0)), 'torso': (0, 0, -11), 'chest': (0, 0, -8), 'head': (0, -14, 18), 'yoke': dict(rot=(0, 0, 38), pos=(0, 1.2, 0))}), 'in_out_sine')
    a.key(2.2, merge(SHUT, {'body': dict(rot=(0, 0, 0), pos=(0, -2.4, 0)), 'torso': (-6, 0, 0), 'chest': (-6, 0, 0), 'head': (8, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, -.6, 0)), 'yoke_l': (0, 0, 9), 'yoke_r': (0, 0, -9)}), 'in_quad')
    a.key(2.42, merge(mood(eye=(-1, -.5), brow_l=(.5, -2), brow_r=(.5, -2)), {'body': dict(rot=(0, 0, 0), pos=(0, -.3, 0)), 'torso': (2, 0, 0), 'chest': (2, 0, 0), 'head': (-4, 26, 4), 'yoke': dict(rot=(0, 0, 0), pos=(0, .2, 0)), 'yoke_l': (0, 0, 0), 'yoke_r': (0, 0, 0)}), 'out_quad')
    a.key(2.62, merge(mood(eye=(1, -.5), brow_l=(.5, -2), brow_r=(.5, -2)), {'head': (-4, -26, -4)}), 'in_out_cubic')
    a.key(2.85, merge(mood(smile=1, lid_l=2.6, lid_r=2.5, brow_l=(.5, -6), brow_r=(.5, -6)), {'head': (-10, 0, 0), 'chest': (4, 0, 0)}))
    a.key(3.2, merge(CALM, B1, {'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0))}))
    a.hand('l', (0, HIP_L, 'linear'), (.45, OUT_L), (2.05, OUT_L), (2.3, HIP_L), (3.2, HIP_L))
    a.hand('r', (0, GRIP_R, 'linear'), (.2, GRIP_R), (.5, OUT_R), (2.05, OUT_R), (2.35, GRIP_R), (3.2, GRIP_R))
    a.foot('l', (0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.4, (-2, 5, -1), (0, 0, 20)), (1.95, (-4, 6, -1), (0, 0, 26)), (2.2, (0, 0, 0), (0, 0, 0), 'in_quad'))
    a.foot('r', (0, (0, 0, 0)), (.3, (0, 0, 0)), (.55, (2, 5, -1), (0, 0, -20)), (1.05, (4, 6, -1), (0, 0, -26)), (1.28, (0, 0, 0), (0, 0, 0), 'in_quad'))
    a.mark('stomp', 2.2)
    a.done()

    # ---------------------------------------------------------------- victory: hip against bucket, bucket against the sky
    a = Act('victory', 3.2, True)
    for i, k in enumerate((-1, 1)):
        t = i * .8
        a.key(t + .0, merge(GRIN, {'body': dict(rot=(0, 6 * k, 0), pos=(0, -1.8, 0)), 'torso': (-3, 0, 0), 'chest': (0, 0, 0), 'head': (2, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'root': (0, 0, 0)}))
        a.key(t + .20, merge(LAUGH, {'body': dict(rot=(0, -12 * k, 16 * k), pos=(4 * k, -1.0, 0)), 'torso': (0, 4 * k, -14 * k), 'chest': (4, 4 * k, -14 * k), 'head': (6, 10 * k, -10 * k), 'yoke': dict(rot=(0, 0, 16 * k), pos=(0, .6, 0))}), 'in_quad')
        a.key(t + .45, merge(GRIN, {'body': dict(rot=(0, -10 * k, 13 * k), pos=(3.4 * k, -.8, 0)), 'torso': (2, 4 * k, -10 * k), 'chest': (4, 4 * k, -12 * k), 'head': (4, 16 * k, -12 * k), 'yoke': dict(rot=(0, 0, 12 * k), pos=(0, .3, 0))}), 'out_quad')
    a.key(1.6, merge(GRIN, {'body': dict(rot=(-4, -14, 0), pos=(0, -3, 0)), 'torso': (-6, -8, 0), 'chest': (-6, -8, 0), 'head': (6, 14, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, -.3, 0)), 'root': (0, 0, 0), 'chain_l1': (0, 0, 0), 'chain_r1': (0, 0, 0)}))
    a.key(2.15, merge(LAUGH, {'body': dict(rot=(4, 0, 0), pos=(0, -.5, 0)), 'torso': (6, 6, 0), 'chest': (8, 6, 0), 'head': (12, 10, 6), 'yoke': dict(rot=(0, 0, 0), pos=(0, 1, 0)), 'root': (0, 200, 0), 'chain_l1': (0, 0, -62), 'chain_r1': (0, 0, 62)}), 'in_out_sine')
    a.key(2.65, merge(GRIN, {'body': dict(rot=(0, 0, 0), pos=(0, -2.6, 0)), 'torso': (-6, 0, 0), 'chest': (-6, 0, 0), 'head': (8, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'root': (0, 360, 0), 'chain_l1': (0, 0, 0), 'chain_r1': (0, 0, 0)}), 'out_quad')
    a.key(2.85, merge(LAUGH, {'body': dict(rot=(0, 0, 0), pos=(0, -.4, 0)), 'torso': (6, 0, 0), 'chest': (10, 0, 0), 'head': (12, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 1.2, 0))}), 'out_quad')
    a.rot('root', [(2.66, (0, 0, 0), 'hold')])
    a.hand('l', (0, GRIP_L))
    a.foot('l', (0, (0, 0, 0)), (.08, (-1, 2, 0)), (.2, (-3, 0, 0), (0, 0, 0), 'in_quad'), (.55, (-3, 0, 0)), (.7, (-1.5, 1.6, 0)), (.8, (0, 0, 0)), (.92, (0, 0, 0)), (1.05, (-1, 3.4, 2.4), (-40, 0, 0)), (1.3, (-1, 3, 2.4), (-40, 0, 0)), (1.5, (0, 0, 0)), (1.8, (0, 0, 0)),
           (1.95, (0, 2.4, 0)), (2.1, (0, 0, 0)), (2.25, (0, 2, 0)), (2.4, (0, 0, 0)), (3.2, (0, 0, 0)))
    a.foot('r', (0, (0, 0, 0)), (.12, (0, 0, 0)), (.25, (1, 3.4, 2.4), (-40, 0, 0)), (.5, (1, 3, 2.4), (-40, 0, 0)), (.7, (0, 0, 0)), (.8, (0, 0, 0)), (.88, (1, 2, 0)), (1.0, (3, 0, 0), (0, 0, 0), 'in_quad'), (1.35, (3, 0, 0)), (1.5, (1.5, 1.6, 0)), (1.6, (0, 0, 0)), (1.7, (0, 0, 0)),
           (1.85, (0, 2.4, 0)), (2.0, (0, 0, 0)), (2.15, (0, 2.4, 0)), (2.3, (0, 0, 0)), (2.45, (0, 2, 0)), (2.6, (0, 0, 0)), (3.2, (0, 0, 0)))
    a.done()

    # ---------------------------------------------------------------- select: "Hold out your cup. No? Then hold out your head."
    a = Act('select', 7.0, True)
    H0 = {'head': (0, 0, 0), 'chest': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'torso': (0, 0, 0), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'body': dict(rot=(0, 0, 0), pos=(.5, -.35, 0))}
    a.key(0, merge(CALM, H0)).key(.4, merge(CALM, H0))
    a.key(.55, mood(eye=(-.8, -1), brow_l=(.3, 0), brow_r=(.3, 0)))
    a.key(.8, {'head': (-20, 12, 4), 'chest': dict(rot=(-5, 0, 0), pos=(0, 0, 0))}, 'out_cubic')
    a.key(1.05, merge(mood(eye=(-.8, -1), brow_l=(.3, 0), brow_r=(.3, 0)), {'head': (-20, 12, 4), 'chest': dict(rot=(-5, 0, 0), pos=(0, 0, 0))}))
    a.key(1.2, mood(eye=(0, .2), brow_l=(.9, -6), brow_r=(1.1, -6), lid_l=.85, lid_r=.85, smile=1))
    a.key(1.5, merge(mood(eye=(0, .2), brow_l=(.9, -6), brow_r=(1.1, -6), lid_l=.85, lid_r=.85, smile=1), {'head': (6, -4, 8), 'chest': dict(rot=(-4, -10, 0), pos=(0, 0, 0)), 'torso': (-6, -4, 0), 'body': dict(rot=(0, 0, 0), pos=(-.4, -.6, -.6))}), 'out_back')
    a.key(1.72, {'chest': dict(rot=(-7, -13, 0), pos=(0, 0, 0)), 'head': (8, -2, 9)}).key(1.86, {'chest': dict(rot=(-4, -10, 0), pos=(0, 0, 0))}).key(2.0, {'chest': dict(rot=(-7, -13, 0), pos=(0, 0, 0))}).key(2.15, {'chest': dict(rot=(-5, -11, 0), pos=(0, 0, 0))})
    a.key(2.5, merge(mood(eye=(0, .2), brow_l=(.9, -6), brow_r=(1.1, -6), lid_l=.85, lid_r=.85, smile=1), {'head': (8, -4, 9)}))
    a.key(2.7, merge(mood(eye=(0, 0), brow_l=(-.3, 6), brow_r=(1, -4), lid_l=1.6, lid_r=1.1, smile=-.3), {'head': (2, -6, -4), 'torso': (-6, -4, 0), 'chest': dict(rot=(-5, -11, 0), pos=(0, 0, 0)), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0))}))
    a.key(2.95, merge(mood(eye=(0, 0), brow_l=(.2, 2), brow_r=(1.1, -6), lid_l=1.5, lid_r=1.2, smile=-.4, mouth=.4), {'head': (-3, -6, -12), 'torso': (0, 0, 0), 'chest': dict(rot=(2, -6, 0), pos=(0, .9, 0)), 'yoke': dict(rot=(0, 0, 2), pos=(0, 1.3, 0))}), 'out_cubic')   # shrug
    a.key(3.15, merge(mood(eye=(-.3, -.6), smile=.3, lid_l=1.3, lid_r=1.2), {'head': (0, 0, 0), 'chest': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'yoke': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'body': dict(rot=(0, 0, 0), pos=(.3, -.4, 0))}))
    a.key(3.5, merge(mood(lid_l=2.2, lid_r=2.1, brow_l=(.5, -6), brow_r=(.5, -6), mouth=.8, jaw=4), {'head': (-4, 4, 0), 'chest': dict(rot=(-2, 0, 0), pos=(0, 0, 0))}))
    a.key(3.85, merge(mood(lid_l=2.7, lid_r=2.6, brow_l=(.8, -8), brow_r=(.8, -8), mouth=.8, jaw=6), {'head': (28, 0, 0), 'chest': dict(rot=(8, 0, 0), pos=(0, 0, 0)), 'torso': (5, 0, 0)}), 'in_out_quad')
    for i, t in enumerate((4.0, 4.12, 4.24, 4.36)):
        a.key(t, {'head': (31 + (-3 if i % 2 else 2), 0, 0)})
    a.key(4.45, mood(lid_l=2.7, lid_r=2.6, brow_l=(.8, -8), brow_r=(.8, -8), mouth=.8, jaw=6))
    a.key(4.75, merge(LAUGH, {'head': (4, -4, 4), 'chest': dict(rot=(-3, -4, 0), pos=(0, .3, 0)), 'torso': (-3, 0, 0)}), 'in_out_cubic')
    a.key(5.0, LAUGH)
    a.key(5.15, merge(mood(eye=(-.6, -.6), brow_l=(.6, -6), brow_r=(.6, -6), lid_l=1.1, lid_r=1.1), {'head': (-6, 8, 6), 'chest': dict(rot=(-3, -6, 0), pos=(0, 0, 0))}))
    a.key(5.5, merge(mood(eye=(-.6, -.8), brow_l=(.8, -8), brow_r=(.8, -8), lid_l=.9, lid_r=.9), {'head': (-10, 10, 8)}))
    a.key(5.66, merge(mood(eye=(0, .2), smile=1, brow_l=(-.4, 8), brow_r=(1.1, -6), lid_l=2.7, lid_r=1), {'head': (3, -6, -6)}), 'out_cubic')                       # wink
    a.key(5.95, mood(eye=(0, .2), smile=1, brow_l=(-.4, 8), brow_r=(1.1, -6), lid_l=2.7, lid_r=1))
    a.key(6.15, merge(mood(smile=.8), {'head': (-4, 6, 2), 'chest': dict(rot=(-2, 0, 0), pos=(0, 0, 0)), 'torso': (0, 0, 0)}))
    a.key(6.45, {'yoke': dict(rot=(0, 0, 0), pos=(0, -.3, 0)), 'chest': dict(rot=(-3, 0, 0), pos=(0, -.3, 0))})
    a.key(6.6, {'yoke': dict(rot=(0, 3, 2), pos=(0, 1.2, 0)), 'chest': dict(rot=(3, 0, 0), pos=(0, .5, 0)), 'head': (-2, 0, 2)}, 'out_cubic')
    a.key(6.74, {'yoke': dict(rot=(0, 0, 0), pos=(0, -.2, 0)), 'chest': dict(rot=(-1, 0, 0), pos=(0, -.2, 0))}, 'in_quad')
    a.sway('chest', 'x', .9, 3.5, phase=.1).sway('yoke', 'z', 1.0, 3.5, phase=.3).sway('chain_l1', 'x', 2.5, 3.5).sway('chain_r1', 'x', 2.5, 1.75, phase=.5)
    blink(a.c, .15, 2.3, 6.3)
    HOLD = dict(MUG, at=(-5.2, 12.4, -8))
    a.hand('l', (0, HIP_L), (.5, HIP_L), (.85, MUG), (1.0, MUG), (1.15, HOLD), (1.5, OFFER, 'out_back'), (2.75, OFFER), (3.4, DRINK), (4.45, DRINK), (4.8, OFFER), (5.05, OFFER), (5.25, EMPTY), (5.62, EMPTY), (5.95, HOLD), (6.05, MUG), (6.12, MUG), (6.4, HIP_L))
    a.scale('prop_mug', [(0, .01, 'linear'), (.93, 1, 'hold'), (6.09, .01, 'hold')]).scale('mug', [(0, 1, 'linear'), (.93, .01, 'hold'), (6.09, 1, 'hold')])
    a.scale('drop', [(0, .01, 'linear'), (5.28, .01, 'linear'), (5.42, 1, 'out_quad'), (5.7, 1, 'linear'), (5.72, .01, 'linear')])
    a.foot('l', (0, (0, 0, 0)))
    a.done()
    # the drop hangs under the upturned mug, lets go and falls straight down
    ts = np.linspace(0, 7.0, 421)
    W = a.c._world('prop_mug', ts)
    P = (W @ np.array([-7.4, 3.4, -4.6, 1]))[:, :3]
    j = int(round(5.45 * 60))
    P[j:] = P[j] - np.stack([0 * ts[j:], np.minimum(157 * .5 * (ts[j:] - 5.45) ** 2, P[j][1] - .5), 0 * ts[j:]], -1)
    P[int(round(5.75 * 60)):] = P[0]
    a.c.fixed[('drop', 'pos')] = (ts, P - np.array(m['drop'].pivot))

    for c in m.clips.values():                                                                   # the mug in her hand exists only in select
        if c.name != 'select':
            c.scale('prop_mug', {0: .01}).scale('drop', {0: .01})


if __name__ == '__main__':
    clips()
    m.save()
    for _ in range(3):                                                                           # play it, lift the buckets off the floor, build again
        if not sinking():
            break
        m.clips.clear()
        clips()
        m.save()
    for x in m.notes:
        print('note:', x)
