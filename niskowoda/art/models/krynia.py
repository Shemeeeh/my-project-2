"""Krynia: the last water carrier of a drowned city. A stocky woman of sixty under a yoke of 2.8 blocks,
water in the square bucket on her left, embers in the barrel on her right. Model sheet: krynia.md"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('krynia', stride=1.8)

# ================================================================ palette: raw linen, bottle green, copper; cherry is the accent
SKIN = skin_ramp('#c98c68')
LINEN = ramp('#dccaa6', dark=.30, light=.10)
RAW = ramp('#b59d78', dark=.27, light=.14)
GREEN = ramp('#2f6350', dark=.20, light=.17)
SKIRT = ramp('#85503c', dark=.27, light=.15)
PLUM = ramp('#4b3640', dark=.18, light=.13)
HAIR = ramp(['#4a4148', '#6d6467', '#8f8784', '#b0a9a0', '#cfc8ba', '#e6dfcd'])
BROW = ramp('#4a3b3d', n=5, dark=.12, light=.12)
COPPER = metal_ramp('#b06a42')
VERDI = ramp('#5d9a88', n=5, dark=.24, light=.14)
SOOT = metal_ramp('#574045')
IRON = metal_ramp('#4c4c55')
WOOD = ramp('#a07a50', dark=.28, light=.16)
RUBBER = ramp('#35463d', dark=.17, light=.18)
GUM = ramp('#a87a4e', n=5, dark=.22, light=.13)
CHERRY = ramp('#7c2430', n=5, dark=.2, light=.14)
WATER = ramp(['#2f6f74', '#4c9594', '#74b8b0', '#a3d6cb', '#d3f1e6'])
INK, EYE = '#2a1c22', '#f0e4d0'

skin = mat.skin(SKIN)
linen = mat.linen(LINEN, detail=.6, level=.60)
linen_hem = mat.linen(LINEN, detail=.6, hem=True, level=.60)
raw = mat.linen(RAW, detail=.7)
raw_hem = mat.linen(RAW, detail=.7, hem=True)
scarf = mat.cloth(GREEN, folds=.35, weave=0, detail=.7)
skirt = mat.wool(SKIRT, folds=.7, detail=.7)
trouser = mat.cloth(PLUM, folds=.4, weave=0, detail=.6)
hair = mat.hair(HAIR, level=.5)
brow = mat.hair(BROW, detail=.6)
copper = mat.copper(COPPER, patina=VERDI, patina_share=.24, hammered=.4)
copper_clean = mat.copper(COPPER, hammered=.3)
soot = mat.iron(SOOT, hammered=.8, shine=.35, patina=ramp('#8e5338', n=5), patina_share=.10)
iron = mat.iron(IRON, hammered=.2)
wood = mat.wood(WOOD, plank=0, knots=.5)
rubber = mat.rubber(RUBBER, gloss=.8)
gum = mat.plain(GUM)
leather = mat.leather('#8a5f3e', stitch='#cbb083')
dark = mat.plain(ramp('#3a2030', n=5, dark=.1, light=.1), level=.3)
white = mat.plain(ramp(EYE, dark=.2, light=.05), level=.7, contact=.5)

# ================================================================ hips and legs
root = m.bone('root')
body = root.bone('body', (0, 11, 0))
body.soft((-5.4, 9, -3.4), (10.8, 5, 7.2), skirt, r=.8)
belt = body.cube((-5.8, 12.5, -3.9), (11.6, 1.2, 8.2), raw)


def leg(s, k, turn):
    x = 3 * k
    t = body.bone('thigh_' + s, (x, 11, .2))
    t.cube((x - 2.3, 5.6, -2.2), (4.6, 6, 4.8), trouser)
    n = t.bone('shin_' + s, (x, 6.2, .2))
    n.cube((x - 2.2, 1.6, -2.1), (4.4, 5, 4.4), rubber)
    n.cube((x - 2.5, 5.6, -2.4), (5, 1.3, 5), rubber, rot=(0, 0, 3 * k), tone=.10)            # turned-down top of the wellington
    f = n.bone('foot_' + s, (x, 2, .3), (0, turn, 0))
    f.cube((x - 2.1, .5, -2), (4.2, 2.4, 4.6), rubber)
    f.cube((x - 2.3, .5, -5), (4.6, 2.3, 3.4), rubber)
    f.cube((x - 2, .5, -5.9), (4, 1.6, 1.4), rubber, rot=(-10, 0, 0))
    f.cube((x - 2.5, 0, -5.4), (5, .8, 8.2), gum)
    m.foot(f, (x, 0, -.8))


leg('l', -1, 12)
leg('r', 1, -9)

# skirt: four quarters, each follows its own leg; hitched up on her right
def quarter(name, sx, sz, hem, rx, rz):
    q = body.bone(name, (2.8 * sx, 13, 1.8 * sz), (rx, 0, rz))
    z = -4.9 if sz < 0 else 3.4
    x0 = -6.2 if sx < 0 else -.3
    q.cube((x0, hem, z), (6.5, 13 - hem, 1.5), skirt)
    q.cube((-6.8 if sx < 0 else 5.3, hem + .2, -4.4 if sz < 0 else -.4), (1.5, 12.6 - hem, 4.8), skirt)
    return q


quarter('skirt_fl', -1, -1, 5.6, 7, -5)
quarter('skirt_fr', 1, -1, 7.4, 9, 7)
quarter('skirt_bl', -1, 1, 5.4, -8, -5)
quarter('skirt_br', 1, 1, 6.4, -9, 6)

# apron: two hinged lengths of raw linen, wet on the left, scorched on the right
apron = body.chain('apron', 2, (-.4, 12.9, -5.2), lambda i: ((7.4, .7, 4.2), (7.8, .7, 3.6))[i], lambda i: (raw, raw_hem)[i], axis='-y',
                   first=(9, 0, 1), curve=(-4, 0, 2), overlap=.4, spring=dict(stiffness=90, damping=8, gravity=.3, drag=1.2, max=30))

# ================================================================ torso
torso = body.bone('torso', (0, 13, 0), (-3, -4, 0))
torso.soft((-5.7, 12.4, -4), (11.4, 5.6, 8), linen, r=.7)
chest = torso.bone('chest', (0, 16.5, 0), (-5, -10, 0))
chest.soft((-6.3, 15.8, -3.7), (12.6, 5, 7.4), linen, r=1)
chest.cube((-4.7, 15.4, -5.4), (9.4, 3.8, 3), linen, rot=(-10, 0, 0))                          # bosom
chest.cube((-5, 17, 2.6), (10, 3.6, 2.2), linen, rot=(10, 0, 0))                                # broad upper back
chest.cube((-4.2, 20.1, -2.4), (8.4, 1.4, 5.8), linen)                                          # shoulders rising to the neck
chest.cube((-3.4, 20.5, -3.1), (6.8, 1.3, 1.2), linen, rot=(-14, 0, 5), tone=.06)               # open collar
chest.cube((-2.4, 20, -2.6), (4.8, 2.6, 4.6), skin, tone=-.06)
bib = chest.cube((-3.5, 13.9, -6.1), (7, 5.4, .8), raw_hem, rot=(-9, 0, 1), faces={})
for s in (-1, 1):                                                                              # apron straps
    chest.limb((3.1 * s, 20.7, -2.6), (3 * s, 18.4, -5.6), (1.2, .6), raw, grow=.4)
    chest.limb((3.1 * s, 20.7, -2.8), (3.1 * s, 21.2, 2.6), (1.2, .5), raw, grow=.3)

# ================================================================ arms: rolled sleeves, strong forearms, one oven glove
def arm(s, k):
    x = 7.2 * k
    a = chest.bone('arm_' + s, (x, 19, 0))
    a.cube((x - 2.3, 14.6, -2.3), (4.6, 5.7, 4.6), linen)
    a.cube((x - 2, 19.6, -2), (4, 1.2, 4), linen)
    a.cube((x - 2.6, 13.4, -2.6), (5.2, 1.7, 5.2), linen, rot=(0, 0, 4 * k), tone=.06)         # roll of the sleeve
    f = a.bone('fore_' + s, (x, 13.6, 0))
    f.cube((x - 1.8, 10.4, -1.8), (3.6, 3.8, 3.6), skin)
    f.cube((x - 1.5, 7.8, -1.5), (3, 3, 3), skin)
    h = f.bone('hand_' + s, (x, 8.2, 0))
    if s == 'l':
        h.cube((x - 1.3, 5, -1.8), (2.6, 3.4, 3.6), skin)
        h.cube((x - 1.1, 5.6, -2.7), (1.6, 2.2, 1.2), skin, rot=(14, 0, 0))                    # thumb
    else:                                                                                       # leather glove for the hot bucket
        h.cube((x - 1.8, 7.4, -2), (3.6, 2.4, 4), leather)
        h.cube((x - 1.5, 4.9, -2), (3, 3, 4), leather)
        h.cube((x - .7, 5.4, -3), (1.8, 2.4, 1.4), leather, rot=(14, 0, 0))
    return a


arm('l', -1)
arm('r', 1)

# ================================================================ head: the quality showcase
head = chest.bone('head', (0, 21.6, -.6), (5, 13, 3))
skull = head.cube((-5, 22.4, -5), (10, 8, 9), skin)
head.cube((-4.4, 21, -4.6), (8.8, 2.4, 7.4), skin)                                              # jaw line, narrower
head.cube((-5.2, 22.8, -5.5), (3.4, 2.1, 3), skin, rot=(0, 0, -7))                              # cheeks
head.cube((1.8, 22.8, -5.5), (3.4, 2.1, 3), skin, rot=(0, 0, 7))
head.cube((-4.8, 27.2, -5.6), (9.6, 1.4, 1.2), skin, rot=(6, 0, 0))                             # brow ridge
nose = head.bone('nose', (0, 26, -5))
nose.cube((-1, 24.6, -6.4), (2, 2.8, 1.8), skin, rot=(-12, 0, 0))
nose.cube((-2.5, 23.2, -6.4), (5, 1.5, 1.6), skin)
nose.cube((-1.5, 23.1, -7.7), (3, 2.1, 2.6), skin, rot=(-6, 0, 0))
head.cube((-3.4, 21.9, -5.5), (6.8, 1.5, 1.2), skin)                                            # upper lip
head.cube((-2.4, 21, -5), (4.8, 1.4, .4), dark)
jaw = head.bone('jaw', (0, 22.4, -1))
jaw.cube((-3.8, 20.3, -5.4), (7.6, 1.8, 4), skin)
jaw.cube((-2.2, 20, -5.9), (4.4, 1.4, 1.4), skin, rot=(-8, 0, 0))                               # chin
for s, k in (('l', -1), ('r', 1)):
    head.cube((2.6 * k - 1.5, 25, -5.2), (3, 2.2, .6), white)
    p = head.bone('pupil_' + s, (2.6 * k, 26, -5.2))
    p.cube((2.6 * k - 1 - .4 * k, 25.1, -5.35), (2, 2, .4), dark)
    l = head.bone('lid_' + s, (2.6 * k, 27.4, -4.6), (0, 0, -7 * k))
    l.cube((2.6 * k - 1.8, 26.5, -5.7), (3.6, .9, 1.2), skin)
    head.cube((2.6 * k - 1.6, 24.5, -5.5), (3.2, .7, 1), skin, rot=(0, 0, 5 * k))               # bags
    b = head.bone('brow_' + s, (2.6 * k, 28, -5.6), (0, 0, (-9 if s == 'l' else 5) * k))
    b.cube((2.6 * k - 2.1, 27.5, -6.5), (4.2, 1.2, 1.2), brow)

# hair under the scarf, bottle green scarf tied at the nape
head.cube((-5.1, 28.3, -5.7), (5.6, 1.3, 1.4), hair, rot=(0, 0, 9))
head.cube((-.3, 28.3, -5.8), (5.4, 1.3, 1.4), hair, rot=(0, 0, -7))
head.cube((-5.4, 24.4, -4.6), (.9, 4, 2), hair, rot=(6, 0, 0))
head.cube((4.5, 24.8, -4.6), (.9, 3.6, 2), hair, rot=(6, 0, 0))
head.cube((-5.7, 28.9, -6.1), (11.4, 1.8, 3.4), scarf, rot=(8, 0, 2))
head.cube((-5.4, 29.2, -4.4), (10.8, 1.9, 8.6), scarf)
head.cube((-4.4, 30.4, -3), (8.8, 1.1, 6), scarf, rot=(-3, 0, 0))
for k in (-1, 1):
    head.cube((5 * k - .7, 23.4, -2.8), (1.4, 6.8, 6.6), scarf, rot=(-10, 0, 0))
head.cube((-5.2, 22.6, 3), (10.4, 7.6, 1.8), scarf)
head.cube((-4.2, 23.8, 4.4), (8.4, 5, 1.6), scarf, rot=(8, 0, 0))
head.cube((-1.6, 22.6, 5.2), (3.2, 2, 1.8), scarf, rot=(0, 0, 8))
for s, k in (('l', -1), ('r', 1)):
    head.chain('knot_' + s, 2, (1.2 * k, 23.4, 6.4), lambda i: ((2, .6, 2.6), (2.4, .6, 2.6))[i], scarf, axis='-y', first=(-22, 0, 26 * k), curve=(8, 0, -6 * k),
               overlap=.3, spring=dict(stiffness=70, damping=6, gravity=.2, drag=1.4, max=50))

PLAIT = [(3, 2.4), (3.5, 2.5), (3.6, 2.6), (3.4, 2.6), (3, 2.5), (2.6, 2.4)]
BEND = [(-62, 0, 0), (30, 0, 6), (22, 0, -4), (8, 0, 3), (2, 0, -3), (0, 0, 2)]
braid = head.chain('braid', 6, (.4, 23.4, 4.8), lambda i: (PLAIT[i][0], PLAIT[i][0] * .86, PLAIT[i][1]), hair, axis='-y', curve=lambda i: BEND[i], overlap=.5,
                   spring=dict(stiffness=75, damping=7, gravity=.35, drag=1.0, max=40))

# ================================================================ the yoke: 2.8 blocks of ash wood, turned 30 degrees against the hips
yoke = chest.bone('yoke', (0, 21.4, 4.6), (4, -16, 0))
yoke.cube((-4.6, 19.8, 5.2), (9.2, 2.7, 2.7), wood)
yoke.limb((-3.8, 21.3, 6.3), (-8.4, 22.4, 4.6), (2.7, 2.7), wood, grow=.5)
yoke.limb((3.8, 21.3, 6.3), (8.4, 22.4, 4.6), (2.7, 2.7), wood, grow=.5)
yoke.limb((-8.2, 22.4, 4.6), (-14.6, 23.2, 4.6), (2.4, 2.5), wood, grow=.4)
yoke.limb((8.2, 22.4, 4.6), (14.6, 23.2, 4.6), (2.4, 2.5), wood, grow=.4)
for s, k in (('l', -1), ('r', 1)):
    t = yoke.bone('yoke_' + s, (14.4 * k, 23.2, 4.6))
    t.limb((14.2 * k, 23.2, 4.6), (21.4 * k, 22.4, 4.6), (2, 2.2), wood, grow=.4)
    t.cube((22 * k - 1.2, 21.2, 3.3), (2.4, 2.4, 2.6), copper_clean, rot=(0, 0, -6 * k))
    ch = t.chain('chain_' + s, 4, (21.8 * k, 21.4, 4.6), lambda i: (2, .8, 1.9) if i % 2 == 0 else (.8, 2, 1.9), iron, axis='-y', overlap=.7,
                 spring=dict(stiffness=26, damping=3.4, gravity=.9, drag=.7, max=70))
    e = ch[-1]
    x, y = 21.8 * k, 13.8
    b = e.bone('bucket_' + s, (x, y, 4.6), (0, (10 if s == 'l' else 0), 0))
    m.spring(b, stiffness=40, damping=4.5, gravity=.8, drag=.5, max=50)
    b.cube((x - .9, y - .6, 3.9), (1.8, 1.6, 1.4), iron)
    b.limb((x - .4, y, 4.6), (x - 4.9, y - 2.7, 4.6), (.9, 1), iron, grow=.2)
    b.limb((x + .4, y, 4.6), (x + 4.9, y - 2.7, 4.6), (.9, 1), iron, grow=.2)
    top = y - 2.6
    if s == 'l':                                                                                # square copper bucket, green with age
        h = 8.2
        for a in (-1, 1):
            b.cube((x - 4.6, top - h, 4.6 + 4.6 * a - .5 - .5 * a), (9.2, h, 1), copper)
            b.cube((x + 4.6 * a - .5 - .5 * a, top - h, 1), (1, h, 7.2), copper)
        b.cube((x - 4.4, top - h, .4), (8.8, 1, 8.4), copper)
        for a in (-1, 1):                                                                       # rolled rim
            b.cube((x - 5.1, top - 1.2, 4.6 + 4.5 * a - .7), (10.2, 1.5, 1.4), copper_clean)
            b.cube((x + 4.5 * a - .7, top - 1.2, .6), (1.4, 1.5, 8), copper_clean)
        w = b.bone('water_l', (x, top - h + 1, 4.6))
        w.cube((x - 3.6, top - h + 1, 1), (7.2, h - 2.2, 7.2), mat.glass(WATER, alpha=.62, rim=.8, glint=False))
        m.glassy('water_l')
    else:                                                                                       # barrel bucket, black with fire
        h = 9
        b.ring((x, top - h / 2, 4.6), 4.7, h, 1, soot, sides=8)
        b.ring((x, top - h / 2, 4.6), 5.4, 4.6, 1.2, soot, sides=8)
        b.cylinder((x, top - h + .5, 4.6), 4.2, 1, soot)
        w = b.bone('lava_r', (x, top - h + 1, 4.6))
        w.cylinder((x, top - h + 1 + (h - 2) / 2, 4.6), 3.8, h - 2, mat.ember('#352a30', heat=.45, hot=('#6a1020', '#a8182a', '#d8471f')))
m.spring(['yoke_l', 'yoke_r'], stiffness=260, damping=11, gravity=0, drag=0, max=9)

m.look('head', .6, .55)
m.look('chest', .15, .2)
m.aim('chest')
m.spotlight((0, 25, -6), 7, .06)

m.socket('muzzle', 'bucket_l', (-21.8, 11.4, 0))
m.socket('head', 'head', (0, 25.6, -.8))
m.socket('chest', 'chest', (0, 18, -4))
m.socket('overhead', 'root', (0, 37, 0))
m.socket('feet', 'root', (0, 0, 0))

if __name__ == '__main__':
    m.save()
