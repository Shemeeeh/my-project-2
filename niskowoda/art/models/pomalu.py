"""Pomalu: a giant marine sloth who borrows the ground and always gives it back.

A hill on three limbs with a cube above it. The left knuckles carry the weight, the right paw carries somebody's floor.
Sections: palette, body, arms, legs, tail, head, yoke and pegs, sponge, tally stick, clod, fronds, rig, hand IK, clips.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.geom import rot3
import numpy as np

m = Model('pomalu', stride=3.1)

# =============================================================== palette: olive grey, ivory, wet brown; sponge as the accent
FURRY = dict(shift=8, cool=300, tint=.22, sat_dark=1.0)       # shadows stay olive brown, never teal
OLIVE = ramp('#7a7a5f', dark=0.21, light=0.17, **FURRY)
WRACK = ramp('#8d8646', dark=0.25, light=0.18, **FURRY)
WRACK2 = ramp('#706342', dark=0.22, light=0.18, **FURRY)
REED = ramp('#83866a', dark=0.24, light=0.16, **FURRY)
DEEP = ramp('#625c4a', dark=0.17, light=0.15, **FURRY)
IVORY = ramp('#dfcfa9', dark=0.32, light=0.11, cool=20, shift=18, sat_dark=1.25, tint=0.08)
CLAW = ramp('#e8dcbc', dark=0.42, light=0.08, cool=20, shift=20, sat_dark=1.3, tint=0.08)
BROWN = ramp('#644a3a', dark=0.20, light=0.22, cool=330, shift=5, sat_dark=.95, tint=.15)
PATCH = ramp('#5b4335', n=5, dark=0.16, light=0.17, cool=330, shift=4, sat_dark=.9, tint=.12)
WOOD = ramp('#a18a6c', dark=0.30, light=0.15, cool=330, shift=10)
PALE = ramp('#e2c791', dark=0.28, light=0.11, cool=20)
SPONGE = ramp('#dba04a', dark=0.30, light=0.15, cool=10, shift=22)
GRASS = ramp('#74a85e', dark=0.26, light=0.17)
SAND = ramp('#cdb285', dark=0.28, light=0.13, cool=350, shift=18)
MUD = ramp('#6f523e', dark=0.22, light=0.17, cool=320, shift=6, sat_dark=.95, tint=.2)
INK = '#241a1e'

fur = mat.fur(OLIVE, clump=(4, 6), density=.26, detail=.7, level=.52)
fur_back = mat.fur(OLIVE.mix('#5a5040', .45), clump=(4, 6), density=.25, detail=.6, level=.50, ao=.8)
fur_low = mat.fur(DEEP, clump=(4, 6), density=.3, detail=.6, level=.52, ao=.72)
face_fur = mat.fur(IVORY, clump=(3, 4), density=.18, detail=.45, level=.68, ao=.6, grad=.6)
lip = mat.plain(IVORY, level=.64, ao=.8)
skin = mat.shell(BROWN, gloss=.55, level=.5)
claw = mat.bone(CLAW, level=.72, cracks=.5, axis='y')
wood = mat.driftwood(WOOD, level=.58)
peg_wood = mat.wood(PALE, plank=0, knots=0, level=.6)
rope = mat.rope('#b0966a', level=.58)
dark = mat.plain(ramp('#3a2a2c', n=4, dark=.10, light=.12), level=.4)


def frond_paint(tip):
    """Bladder wrack: dark root, one lit rim, one shaded rim, pairs of air bladders and a forked wet end."""
    def fn(t):
        st = 1.0 / 6
        n, h = t.w, t.h
        a, x = t.v, t.u
        mid = (n - 1) // 2
        t.add(1, np.interp(a / max(h - 1, 1), [0, .35, 1], [-1.0, 0, .45] if tip else [-1.5, -.6, 0]) * st)
        t.add(x == 0, .9 * st)
        t.add(x == n - 1, -1.25 * st)
        o = t.seed % 5
        if n >= 4:
            t.add((x == mid) & (a > 0), -.75 * st)
            k = (a + o) % 9
            b = ((x == mid - 1) | (x == mid + 1)) & (a > 1) & (a < h - 1 - 3 * tip)
            t.set(b & (k == 3), add=1.9 * st, lock=True)
            t.set(b & (k == 4), add=-.9 * st, lock=True)
            t.cut((x == 0) & (k >= 7) & (a > 2) | (x == n - 1) & ((a + o + 4) % 9 >= 7) & (a > 2))
        if tip:
            f = min(3, h // 3)
            t.cut((x == mid) & (a >= h - f) | ((x == 0) | (x == n - 1)) & (a >= h - 1) | (x < mid) & (a >= h - 1 - o % 2))
            t.add(a >= h - f - 1, .8 * st)
    return fn


def frond_mat(r, level, tip):
    return mat.custom(r, fn=frond_paint(tip), level=level, grad=1.3)


FRONDS = [[frond_mat(r, lv, tip) for tip in (False, True)] for r, lv in ((WRACK, .58), (WRACK2, .56), (REED, .56))]
fronds = []


def frond(parent, name, at, out, tilt, L, w, kind=0, twist=0, stiff=46, curl=8):
    """One flat strand. at = root in cube coordinates of the parent, out = where it looks (0 front, 90 its left, 180 back),
    tilt = degrees away from hanging straight down. Long ones have two joints."""
    n = 1 if L <= 11 else 2
    seg = L / n
    p, par = list(at), m[parent]
    for i in range(n):
        b = par.bone(name + ('b' if i else ''), p, (tilt, out, twist) if i == 0 else (-curl, 0, 0))
        fronds.append(b.name)
        ov = .4 if i < n - 1 else 0
        b.plane((p[0] - w / 2, p[1] - seg - ov, p[2]), (w, seg + ov, 0), FRONDS[kind][i == n - 1])
        m.spring(b.name, stiffness=stiff * (1 if i == 0 else .62), damping=6.5 if i == 0 else 5, gravity=.16, drag=1.1,
                 max=48 if i == 0 else 42, inertia=.9)
        p = [p[0], p[1] - seg, p[2]]
        par = b


# =============================================================== body: a hill, high at the shoulders, low at the tail
root = m.bone('root')
hips = root.bone('hips', (0, 18, 9))
hips.soft((-10.5, 9, 4), (21, 15, 15), fur_back, r=1.5, axes='xz', rot=(16, 0, 0))
hips.cube((-9, 8, 5), (18, 5, 11), fur_low)
torso = hips.bone('torso', (0, 19, 8))
torso.box((0, 26, 3), (23, 17, 19), fur_back, rot=(30, 0, 0))
torso.box((0, 27.2, 4.6), (19, 17, 17), fur_back, rot=(38, 0, 2))
torso.box((0, 21, -2), (17, 12, 14), fur_low, rot=(24, 0, 0))
belt = torso.cube((-12, 16.9, -3.2), (24, 18.2, 1.8), rope, rot=(30, 0, 0), pivot=(0, 26, 3))
chest = torso.bone('chest', (0, 30, 1), (0, 0, 3.5))
chest.box((0, 34, -3), (25, 15, 14), fur, rot=(12, 0, 0))
chest.box((0, 36, -1), (22, 14, 15), fur, rot=(12, 0, 0))
chest.box((0, 40.4, 0), (18, 8, 13), fur, rot=(8, 0, 2))
chest.box((.6, 43, -1.4), (13, 4, 8), fur, rot=(4, 0, -3))
chest.box((0, 28.5, -8.5), (17, 13, 7), fur_low, rot=(-12, 0, 0))

# =============================================================== arms: built hanging straight down, then folded by the IK below
UP, LO, HA = 17.0, 16.0, 5.5                      # upper arm, forearm, wrist to knuckles
SH = np.array([12.5, 34.0, -4.0])                 # right shoulder
sx, sy, sz = -SH[0], SH[1], SH[2]
arm = chest.bone('arm_l', (sx, sy, sz))
arm.box((sx, sy - .5, sz), (10.5, 11, 11), fur, rot=(0, 0, 8))
arm.box((sx - .3, sy - 2.2, sz), (8, 13, 12), fur, rot=(0, 0, 4))
arm.box((sx, sy - 10.5, sz), (8.5, 14, 8.5), fur)
fore = arm.bone('fore_l', (sx, sy - UP, sz))
fore.box((sx, sy - UP - 1, sz + .3), (8, 6, 8), fur_low, rot=(20, 0, 0))
fore.box((sx, sy - UP - 6.5, sz), (9.5, 12, 9.5), fur)
fore.box((sx, sy - UP - 7.6, sz), (10.5, 7, 8), fur)
fore.box((sx, sy - UP - 13, sz), (7, 9, 7), skin)
hand = fore.bone('hand_l', (sx, sy - UP - LO, sz))
wy = sy - UP - LO
hand.box((sx, wy - 1.8, sz), (8.5, 5.4, 6), skin)
hand.box((sx, wy - 4, sz - .3), (9.6, 3, 7), skin)
hand.box((sx, wy - 2.2, sz + 2.7), (6.5, 5, 1.6), mat.plain(BROWN.tweak(dl=.10, dc=1.1), level=.52))        # palm pad
for i, dx in enumerate((-3.2, 0, 3.2)):
    k = hand.bone('claw_l%d' % (i + 1), (sx + dx, wy - HA + .8, sz), (0, 0, -dx * 2.5))
    L = (3.6, 4.4, 3.8)[i]
    y = wy - HA + 1.3
    k.cube((sx + dx - 1.4, y - 1.8, sz - 1.7), (2.8, 2.4, 3.4), skin)
    k.cube((sx + dx - 1.2, y - 1 - L, sz - 1.4), (2.4, L + .4, 2.8), claw)
    q = k.bone('clawtip_l%d' % (i + 1), (sx + dx, y - 1 - L, sz), (-28, 0, 0))
    q.cube((sx + dx - 1, y - 1.4 - L * 2, sz - 1.1), (2, L + .7, 2.3), claw)
    q.cube((sx + dx - .6, y - 1.2 - L * 2.8, sz - .7), (1.2, L * .8 + .4, 1.5), claw, rot=(-18, 0, 0), pivot=(sx + dx, y - 1.4 - L * 2, sz))
for j, (dx, dz, out, tl, L, w, kd) in enumerate(((-5.5, -.6, 90, 12, 14, 5, 0), (-3, 5, 160, 12, 11, 5, 1), (-3.8, -5.6, 24, 13, 11, 5, 2))):
    frond('arm_l', 'mane_l%d' % (j + 1), (sx + dx, sy + 2.5, sz + dz), out, tl, L, w, kd)
for j, (dx, dz, out, tl, L, w, kd) in enumerate(((-5.4, .3, 90, 9, 9, 6, 1), (0, -5, 0, 9, 8, 5, 0), (.5, 5, 180, 9, 8, 6, 2))):
    frond('fore_l', 'cuff_l%d' % (j + 1), (sx + dx, sy - UP - 6.5, sz + dz), out, tl, L, w, kd, stiff=60)
m.mirror('arm_l')

# =============================================================== the borrowed ground: block_hand stands upright on the palm
hand_r = m['hand_r']
block = hand_r.bone('block_hand', (SH[0], wy - 2.6, sz + 3.4), (-90, 180, 0))
clod = block.bone('clod_hand')
cx, cy, cz = SH[0], wy - 2.6, sz + 3.4
mud = mat.mud(MUD, wet=.4, level=.44)
mud2 = mat.mud(MUD.tweak(dl=.07, dc=.95), wet=.3, level=.5)
sand = mat.plain(SAND, level=.62)
shell_m = mat.shell(IVORY, gloss=.7, level=.62)


def blades(t):
    """Separate blades of different height, pale at the tip."""
    h = (.45 + .55 * t.rnd(t.u, salt=5)) * t.h
    y = t.h - 1 - t.v
    t.cut((y > h) | (t.u % 2 == 1) & (y > 1))
    t.add(1, np.interp(y / t.h, [0, 1], [-.2, .25]))
    t.lock[:] = True


blade = mat.custom(GRASS, fn=blades, level=.5)
root_m = mat.custom(MUD.tweak(dl=.12, dc=.7), fn=lambda t: t.cut(t.rnd(t.u, salt=5) * t.h < t.v - t.h * .35), level=.45)


def build_clod(b, x, y, z, k=1.0):
    """A lump of somebody's sea floor, 14 units: mud below, shelly silt, sand and sea grass on top."""
    b.box((x + 2, y + 1.2, z - 1), (7, 2.4, 8), mud, rot=(0, 12, 0))
    b.box((x - 3.4, y + 1.7, z + 2.4), (5, 2.4, 6), mud, rot=(0, -10, 0))
    b.box((x, y + 5, z), (13.2, 5, 13), mud, rot=(0, -3, 0))
    b.box((x, y + 8.6, z + .2), (14, 4.4, 13.8), mud2, rot=(0, 2, 0))
    b.box((x + .1, y + 11.9, z), (14.6, 2.6, 14.4), sand, rot=(0, 2, 0))
    b.box((x + 1.6, y + 13.4, z + 1.6), (8, 1.4, 9), sand, rot=(0, -9, 0))
    m.decal(band('y', y + 9.8, y + 10.6), level=-.16, bones=b.name, space='bone')
    b.box((x - 7, y + 6.6, z - 2), (1, 3, 3.4), shell_m, rot=(14, 0, 0))                       # a cockle in the side
    b.box((x + 3.4, y + 7.4, z - 6.9), (3, 2.4, 1), mat.stone('#8b8a82'), rot=(0, 0, 14))
    b.box((x - 3.6, y + 4.6, z - 6.4), (2.4, 2, 1), shell_m, rot=(0, 0, -20))
    b.box((x + 6.8, y + 4.6, z + 2.6), (1, 2.6, 3), mat.stone('#8b8a82'), rot=(10, 0, 0))
    for dx, dz, r, w, h in ((-4, 3.6, 20, 7, 7), (-3.4, 3.8, 105, 7, 6), (4.4, 4.6, -35, 5, 6), (4.8, -4.6, 30, 5, 4)):
        b.plane((x + dx - w / 2, y + 13, z + dz), (w, h, 0), blade, rot=(4, r, 0), pivot=(x + dx, y + 13, z + dz))
    for dx, dz, r, w, h in ((-3, -5.2, 10, 7, 5), (3, 5, 170, 7, 5), (5, -1, 80, 6, 4)):
        b.plane((x + dx - w / 2, y + 2.6 - h, z + dz), (w, h, 0), root_m, rot=(0, r, 0), pivot=(x + dx, y + 2, z + dz))


build_clod(clod, cx, cy, cz)
# the tenant: a periwinkle whose floor this was. Code hides it together with clod_hand
ten = clod.bone('tenant', (cx - 1.5, cy + 13.2, cz - 4))
tx, ty, tz = cx - 1.5, cy + 13.2, cz - 4
TEN = ramp('#a9607c', dark=.28, light=.16)
ten.box((tx, ty + 1.9, tz + 1.4), (4.6, 4, 4), mat.shell(TEN, gloss=.8, level=.56), rot=(0, 0, 8))
ten.box((tx + .3, ty + 3.9, tz + 2), (2.8, 1.8, 2.8), mat.shell(TEN, gloss=.4, level=.62), rot=(0, 20, 14))
ten.box((tx + .6, ty + 5.1, tz + 2.2), (1.4, 1.2, 1.4), shell_m, rot=(0, 40, 14))
body_t = ten.bone('tenant_body', (tx, ty + .8, tz))
body_t.box((tx, ty + .9, tz - .8), (3, 1.8, 4), lip)
for s, k in (('l', -1), ('r', 1)):
    e = body_t.bone('tenant_eye_' + s, (tx + .9 * k, ty + 1.4, tz - 2.2), (8, 0, -14 * k))
    e.cube((tx + .9 * k - .5, ty + 1.4, tz - 2.7), (1, 2.6, 1), lip)
    e.cube((tx + .9 * k - .75, ty + 3.6, tz - 3), (1.5, 1.5, 1.5), mat.plain('#fff0d4', level=.75)).art('north', 'K', {'K': INK}, at=(0, 0)).art('north', 'K', {'K': INK}, at=(1, 0))

# =============================================================== hind legs: short, bowed, pigeon-toed
leg = hips.bone('thigh_l', (-8.5, 20, 9))
leg.limb((-8.5, 22, 9), (-10, 10, 2.5), (10, 11), fur, grow=1)
leg.box((-10.4, 15.6, 6), (10, 9, 10), fur, rot=(-24, 0, -6))
shin = leg.bone('shin_l', (-10, 10, 2.5))
shin.limb((-10, 11, 2.5), (-10, 2.5, 8), (7.5, 8), fur_low, grow=.8)
shin.limb((-10, 8, 4.2), (-10, 3, 7.6), (8.6, 9), fur, grow=.2)
foot = shin.bone('foot_l', (-10, 3, 8), (0, -10, 0))
foot.cube((-13.6, 0, .4), (7.2, 4, 10.6), skin)
foot.cube((-14, 0, -2.4), (8, 3, 6), skin)
for i, dx in enumerate((-2.8, 0, 2.8)):
    foot.cube((-10 + dx - .9, .3, -5.2), (1.8, 2, 4), claw, rot=(0, -dx * 4, 0))
    foot.cube((-10 + dx * 1.12 - .5, .05, -6.8), (1, 1.2, 2.4), claw, rot=(-10, -dx * 4, 0))
for j, (dx, z, out, tl, L, w, kd) in enumerate(((-14.8, 9, 96, 13, 10, 6, 0), (-13.4, 2, 40, 12, 9, 5, 2))):
    frond('thigh_l', 'skirt_l%d' % (j + 1), (dx, 20, z), out, tl, L, w, kd)
m.foot('foot_l', (-10, 0, 5))
m.mirror('thigh_l')

# =============================================================== tail: a fifth of him, dragged along like a wet rug
T = ((13, 11, 8), (10.5, 9, 7.5), (8, 6.5, 7), (5, 4, 7))
bone_ = hips
p = np.array([0., 12.5, 17.])
for i, (w, h, L) in enumerate(T):
    r = ((22, 0, 0), (1, 6, 0), (-13, 9, 0), (-9, 10, 0))[i]
    bone_ = bone_.bone('tail%d' % (i + 1), p, r)
    bone_.box((p[0], p[1], p[2] + L / 2 - .6), (w, h, L + 1.6), fur)
    bone_.box((p[0], p[1] + h * .18, p[2] + L / 2 - .4), (w * .76, h * .86, L + .8), fur, rot=(-5, 0, (3, -4, 5, 0)[i]))
    bone_.box((p[0], p[1] - h / 2 + .7, p[2] + L / 2 - .4), (w * .7, 2, L + 1), skin)
    if i < 3:
        for s in ((-1, 1) if i < 2 else (1,)):
            frond(bone_.name, 'tail%d_%s' % (i + 1, 'l' if s < 0 else 'r'), (s * w * .47, p[1] + h * .42, p[2] + L * (.62 if s < 0 else .4)), 100 if s < 0 else -115, 34 - 4 * i, h * .9, 4, (i + (s > 0)) % 3)
    p[2] += L
frond('tail4', 'tailtip', (0, p[1] + 1.4, p[2] - 1.5), 180, 58, 9, 5, 2)
m.spring(['tail1', 'tail2', 'tail3', 'tail4'], stiffness=95, damping=11, gravity=0, drag=.25, max=13, inertia=.35)

# =============================================================== head: ivory mask, the kindest eyes on the sea floor
neck = chest.bone('neck', (0, 33, -7))
neck.limb((0, 35, -5), (0, 32, -14), (14, 13), fur, grow=.5)
neck.box((0, 28.5, -10), (11, 7, 7), fur_low, rot=(20, 0, 0))
head = neck.bone('head', (0, 31.5, -12), (-3, 0, -2))
head.soft((-8, 25, -22), (16, 13.5, 11.5), fur, r=1, axes='xyz')
mask = head.cube((-7, 24.6, -23), (14, 12.4, 2), face_fur)
head.cube((-9.2, 23.2, -21.8), (3, 9, 5), face_fur, rot=(0, 0, 9))                             # cheek ruffs make the face round
head.cube((6.2, 23.2, -21.8), (3, 9, 5), face_fur, rot=(0, 0, -9))
head.cube((-9, 26, -20.4), (18, 6, 4), face_fur)
head.cube((-2, 28, -24.8), (4, 6, 2.4), face_fur, rot=(9, 0, 0))                               # bridge
muz = head.cube((-4.5, 23.8, -27.6), (9, 5, 5.6), lip)
head.cube((-5.1, 23.7, -26.8), (3, 3.6, 4.6), lip, rot=(0, 7, 0))                              # lip pads
head.cube((2.1, 23.7, -26.8), (3, 3.6, 4.6), lip, rot=(0, -7, 0))
nose = head.cube((-3, 26.6, -28.8), (6, 3, 3), mat.shell(PATCH, gloss=.0, level=.5))
nose.art('north', '''
    .gg...
    ......
    KK..KK
''', {'K': INK, 'g': '#c9aca0'}, at=(0, 0))
muz.art('north', '''
    ....m....
    m...m...m
    .m..m..m.
''', {'m': (PATCH, 1)}, at=(0, 2))
# eyes: sunk in a dark patch that slides down the cheek, honey iris, one spark
EYE = {'K': '#271a1c', 'i': '#c98f4c', 'I': '#ecc284', 'o': '#fff6e2', 'd': '#7a4a2c'}
for s, k in (('l', -1), ('r', 1)):
    x = 4.9 * k
    head.box((x, 31.2, -23.2), (5.2, 5.4, 1.2), mat.plain(PATCH, level=.46))
    head.box((x + 2.2 * k, 28.4, -22.9), (3, 5, 1.3), mat.plain(PATCH, level=.42), rot=(0, 0, 26 * k))
    head.box((x + 4 * k, 25.4, -21.6), (2.4, 4.4, 2), mat.plain(PATCH, level=.40), rot=(0, 0, 30 * k))
    e = head.bone('eye_' + s, (x, 31.4, -22.5))
    e.cube((x - 2, 29.4, -24.4), (4, 4, 2), mat.plain('#c98f4c')).art('north', '''
        dddd
        iKKi
        IKoI
        dIId
    ''', EYE, at=(0, 0)).art('ew', '''
        dd
        id
        Id
        dd
    ''', EYE, at=(0, 0))
    l = head.bone('lid_' + s, (x, 34, -22.5))                                                  # hinge on top, a blink stretches it down
    l.cube((x - 2.5, 32.1 if s == 'l' else 31.7, -24.9), (5, 2 if s == 'l' else 2.4, 2.6), mat.plain(PATCH.tweak(dl=.09, dc=.9), level=.56), rot=(0, 0, -4 * k))
    b = head.bone('bag_' + s, (x, 29, -23))
    b.cube((x - 2.2, 28.6, -24.6), (4.4, 1, 1.6), mat.plain(PATCH.tweak(dl=.05), level=.52), rot=(0, 0, 5 * k))
    w = head.bone('brow_' + s, (x, 35, -23), (0, 0, -8 * k))
    w.cube((x - 3, 34.2 if s == 'r' else 34.9, -24.9), (6, 1.8, 2.6), fur)
    w.cube((x - 1.4 + 1.4 * k, 35.2 if s == 'r' else 35.9, -24.5), (3, 1.4, 1.8), fur)
jaw = head.bone('jaw', (0, 25.2, -18.5), (2, 0, 0))
jaw.cube((-4, 21.4, -26.4), (8, 2.4, 9), lip).art('up', '''
    ........
    .tttttt.
    .gggggg.
    .gGGGGg.
    .gGGGGg.
    .gGGGGg.
''', {'t': '#efe3c6', 'g': '#6b3340', 'G': '#a8606a'}, at='center')
jaw.cube((-3, 20.2, -24.6), (6, 2, 6), face_fur, rot=(-8, 0, 0))
head.cube((-3.8, 23.3, -26.6), (7.6, .8, 7), dark)
for j, (x, z, out, L, w, kd) in enumerate(((-1.4, -23.6, 6, 9, 5, 2), (1.6, -21.4, -10, 11, 5, 0))):
    frond('jaw', 'beard%d' % (j + 1), (x, 21, z), out, 6, L, w, kd, stiff=40)
# he is always chewing on the same blade of sea grass
gr = jaw.chain('straw', 3, (3.8, 24, -25.4), lambda i: ((1.2, 0, 4), (1.6, 0, 4), (1.2, 0, 3))[i], lambda i: mat.kelp(GRASS, rib=False, level=.62), axis='z',
               first=(2, 132, 0), curve=(15, 6, 0), overlap=.3)
m.spring([b.name for b in gr], stiffness=70, damping=5, gravity=.1, drag=1, max=40)
# hair: a wet centre parting that frames the face
for j, (x, z, out, tl, L, w, kd) in enumerate(((-8.2, -20.4, 80, 9, 13, 5, 2), (8.2, -20, -80, 9, 12, 5, 0), (-8.3, -15.4, 95, 12, 14, 5, 1), (8.3, -15.2, -95, 12, 13, 5, 1))):
    frond('head', 'hair%d' % (j + 1), (x, 38, z), out, tl, L, w, kd, stiff=52)
head.box((-4, 38.4, -17.4), (8.6, 2, 11.6), fur, rot=(5, 0, 10))
head.box((4.2, 38.4, -17.2), (8.4, 2, 11), fur, rot=(5, 0, -11))
head.box((-1.2, 38.6, -21.8), (3.4, 2.4, 3), fur, rot=(24, 12, 14))

# =============================================================== the ledger yoke: six pegs, one pulled out per borrowed block
PEGS = []
yoke_wood = mat.wood(WOOD.mix('#4a3530', .35), plank=0, knots=.5, level=.50)
for j, (nm, x, rz) in enumerate((('yoke_l', -8.8, 15), ('yoke_m', 0, 0), ('yoke_r', 8.8, -15))):
    y0 = 45.4 - (1.15 if j != 1 else 0)
    y = chest.bone(nm, (x, y0, 4), (16, 0, rz))
    y.cube((x - (4.7 if j != 0 else 5.2), y0 - 1.6, 1.4), (9.9, 3, 5.4), yoke_wood)
    if j == 1:
        for q_ in (-4.7, 4.7):
            y.cube((q_ - .9, y0 - 2.1, 1), (1.8, 4, 6.2), rope, rot=(0, 0, q_ * .7))
    for k in (0, 1):
        i = j * 2 + k + 1
        px = x + ((-2.2, 2.4), (-2.3, 2.3), (-2.4, 2.2))[j][k]
        p = y.bone('peg%d' % i, (px, y0 + 1.4, 4.1))
        r = ((3, 9, -3), (-4, -14, 2), (2, 6, 2), (-3, -8, -2), (4, 12, 3), (-2, -6, -4))[i - 1]
        h = (.0, .7, -.3, .4, .2, -.4)[i - 1]
        s_ = p.cube((px - .95, y0 - 3, 3.15), (1.9, 6.4, 1.9), mat.plain(SPONGE, level=.6), rot=r, pivot=(px, y0 + 1.4, 4.1))
        p.cube((px - 1.3, y0 + 2.4, 2.8), (2.6, 2.6 + h, 2.6), peg_wood, rot=r, pivot=(px, y0 + 1.4, 4.1))
        PEGS.append(p.name)

# =============================================================== squatters on the left shoulder: a sponge and barnacles
def pores(t):
    st = 1 / 6
    t.add(1, t.noise(2.4, salt=2) * .6 * st)
    h = (t.rnd(t.u // 2, t.v // 2, salt=3) < .30) & ((t.u + t.v // 2 * 2) % 2 == 0) & (t.v % 2 == 0)
    t.set(h, add=-2.2 * st, lock=True)


sponge = mat.custom(SPONGE, fn=pores, level=.58)
sp = chest.bone('sponge', (-10.4, 40.5, -5), (-6, 0, 13))
sp.box((-10.4, 42.6, -5), (6.4, 5.6, 6), sponge)
sp.box((-11.4, 45.8, -6), (3.6, 5, 3.6), sponge, rot=(4, 14, 6)).art('up', '''
    ....
    .KK.
    .KK.
''', {'K': (SPONGE, 0)}, at='center')
sp.box((-8.6, 45.2, -4), (3, 3, 3), sponge, rot=(-6, -10, -10)).art('up', 'K', {'K': (SPONGE, 0)}, at='center')
m.spring('sponge', stiffness=170, damping=9, gravity=0, drag=.4, max=10, inertia=.6)
BARN = ramp('#b9b3a0', dark=.30, light=.14, cool=300, shift=14)
barn = mat.bone(BARN, level=.6, cracks=1)


def barnacle(b, x, y, z, s, rot_):
    b.box((x, y, z), (3 * s, 2 * s, 3 * s), barn, rot=rot_)
    b.box((x, y + 1.3 * s, z), (2 * s, 1.4 * s, 2 * s), barn, rot=(rot_[0], rot_[1] + 20, rot_[2]), pivot=(x, y, z)).art('up', 'KK', {'K': '#4a3d42'}, at='center')


al = m['arm_l']
barnacle(al, -13.4, 40.2, -7.4, 1.1, (-14, 10, 10))
barnacle(al, -16.4, 39.4, -5.6, .9, (-6, 30, 26))
barnacle(al, -15.4, 39.9, -2.6, 1.2, (8, 0, 14))
barnacle(al, -18.2, 36.6, -4.4, .9, (0, 20, 62))
barnacle(chest, -6.6, 45.6, -3.4, .8, (-14, 20, 12))
barnacle(head, 5.4, 38.9, -20.6, .8, (-16, 10, -10))

# =============================================================== the tally stick: every debt is a notch, fresh ones glow
sr = torso.bone('stick_rope', (13.2, 30, -1.2), (0, 0, 7))
sr.limb((13.2, 30.4, -1.2), (14.6, 25.6, -2), (1.2, 1.2), rope, grow=.3)
sr.box((13, 30, -1.2), (2.6, 2.6, 2.6), rope, rot=(20, 0, 30))
st = sr.bone('stick', (14.6, 25.8, -2), (0, 24, -5))
S0 = 25.2                                                       # top of the stick; notches at S0 - 4, 7, 10, 13, 16
STICK = mat.wood(PALE.mix('#8a6a4c', .28), plank=0, knots=.4, level=.56)
sp_ = st.cube((13.6, S0 - 19, -3.8), (2, 19, 2.6), STICK)
for j, h in enumerate((4, 2, 2, 2, 2, 2)):
    y = (S0 - 4, S0 - 7, S0 - 10, S0 - 13, S0 - 16, S0 - 19)[j]
    st.cube((13.6 - .02, y, -1.3), (2.04, h, 1.6), STICK, tone=.03)
st.box((14.6, S0 - .4, -2.4), (3, 2, 5), rope, rot=(0, 0, 4))
st.taper((13.8, S0 - 21.4, -3.6), (1.6, 2.6, 2.6), STICK, to=.4, steps=2, axis='-y')
CUT, NEW = (PATCH, 0), ('#f4faf0', 'glow')
for j, v in enumerate((3, 6, 9, 12, 15)):
    ink = NEW if v >= 12 else CUT
    sp_.art('south', 'KK', {'K': ink}, at=(0, v)).art('ew', 'KK' if v % 2 else 'KKK', {'K': ink}, at=(0 if v % 2 else 0, v))
sp_.art('north', 'KK', {'K': CUT}, at=(0, 5)).art('north', 'KK', {'K': CUT}, at=(0, 8)).art('north', 'KK', {'K': CUT}, at=(0, 14))
m.spring('stick_rope', stiffness=52, damping=7.5, gravity=.35, drag=.7, max=30, inertia=.7)
m.spring('stick', stiffness=44, damping=6.5, gravity=.35, drag=.7, max=30, inertia=.7)

# =============================================================== long wet fur in three lengths, laid like roof shingles
for j, (x, y, z, out, L, w, kd) in enumerate(((-8.4, 41, 6.8, 196, 16, 6, 0), (-3.4, 42, 7.6, 184, 18, 6, 2), (2, 41.4, 7.7, 177, 16, 6, 1), (7.4, 41.6, 7.2, 166, 17, 6, 0))):
    frond('chest', 'back%d' % (j + 1), (x, y, z), out, 34, L, w, kd, twist=(5, -4, 3, -6)[j], curl=-13)
for j, (x, y, z, out, L, w, kd) in enumerate(((-9.8, 31.6, 11, 204, 15, 6, 1), (-5, 32, 12.2, 188, 17, 6, 0), (.2, 31.6, 12.6, 181, 15, 5, 2), (5.2, 32.2, 12.2, 173, 17, 6, 1),
                                              (9.8, 31.4, 11, 158, 15, 6, 0))):
    frond('torso', 'saddle%d' % (j + 1), (x, y, z), out, 44, L, w, kd, twist=(-4, 4, -3, 5, -5)[j], curl=14)
for j, (x, y, z, out, L, w, kd) in enumerate(((-12, 31.6, 1, 88, 18, 6, 2), (-11.8, 29.4, 8, 104, 15, 6, 0), (12.2, 30.6, 5.4, -94, 18, 6, 2), (11.8, 28.4, 10.4, -110, 14, 5, 0))):
    frond('torso', 'flank%d' % (j + 1), (x, y, z), out, 9, L, w, kd, twist=(3, -3, 4, -4)[j], curl=4)
for j, (x, y, z, out, L, w, kd) in enumerate(((-8.4, 22.8, 18.6, 200, 12, 6, 2), (8, 23, 18.8, 162, 12, 6, 1), (-.4, 23.8, 20, 180, 9, 6, 0))):
    frond('hips', 'rump%d' % (j + 1), (x, y, z), out, 26, L, w, kd, twist=(4, -4, 2)[j])
for j, (x, y, z, out, L, w, kd) in enumerate(((-6.8, 31.6, -12.4, 14, 15, 6, 2), (6.8, 31.4, -12.4, -14, 16, 6, 0), (0, 27, -13, 0, 12, 6, 1))):
    frond('chest', 'bib%d' % (j + 1), (x, y, z), out, 7, L, w, kd, twist=(4, -4, 2)[j], curl=2)


# =============================================================== hand IK: arms are animated by where the hands go
def euler_near(R, ref):
    """ZYX Euler angles of R (R = Rz Ry Rx) in degrees, in the representation closest to ref."""
    y = np.degrees(np.arcsin(np.clip(-R[2, 0], -1, 1)))
    x, z = np.degrees(np.arctan2(R[2, 1], R[2, 2])), np.degrees(np.arctan2(R[1, 0], R[0, 0]))
    best = None
    for e in ((x, y, z), (x + 180, 180 - y, z + 180)):
        e = np.array(e)
        e = e + 360 * np.round((np.asarray(ref, float) - e) / 360)
        d = np.abs(e - ref).sum()
        if best is None or d < best[0]:
            best = (d, e)
    return best[1]


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def grip(fingers, palm):
    """Rotation of a hand whose fingers point along `fingers` and whose palm looks along `palm`."""
    Y = -unit(fingers)
    Z = np.asarray(palm, float)
    Z = unit(Z - Y * (Z @ Y))
    return np.stack([np.cross(Y, Z), Y, Z], 1)


def solve_arm(M, side, wrist, R_hand, pole, ref):
    """M = world matrix of the chest. pole = direction the elbow points. ref = (arm, hand) total angles nearby.
    Returns total angles of arm, fore, hand and how far the hand is out of reach."""
    S = (M @ np.append(SH * [1 if side == 'r' else -1, 1, 1], 1))[:3]
    d = np.asarray(wrist, float) - S
    L = np.linalg.norm(d)
    l = np.clip(L, 5.0, (UP + LO) * .997)
    d = d / max(L, 1e-6)
    ca = np.clip((UP ** 2 + l ** 2 - LO ** 2) / (2 * UP * l), -1, 1)
    p = np.asarray(pole, float)
    p = unit(p - d * (p @ d))
    E = S + UP * (d * ca + p * np.sqrt(1 - ca * ca))
    W = S + d * l
    Y = (S - E) / UP
    f = (W - E) / LO
    Z = f - Y * (f @ Y)
    Z = -unit(Z)
    R = np.stack([np.cross(Y, Z), Y, Z], 1)
    bend = np.degrees(np.arccos(np.clip(-f @ Y, -1, 1)))
    a = euler_near(M[:3, :3].T @ R, ref[0])
    Rf = R @ rot3((bend, 0, 0))
    h = euler_near(Rf.T @ R_hand, ref[1])
    return a, np.array([bend, 0, 0]), h, np.asarray(wrist, float) - W, Rf


KNUCKLES = grip((.10, -1, -.05), (.35, 0, 1))                   # left fist on the ground
LEFT_AT = np.array([-21.0, 5.5, -11.0])
HOLD_AT, HOLD = np.array([22.0, 44.5, -5.5]), grip((-.18, .12, -1), (-.10, 1, .10))
POLE = {'l': (-.75, .1, .65), 'r': (1, -.75, -.55)}
C0 = chest.matrix()
for s, w_, R_, ref in (('l', LEFT_AT, KNUCKLES, ((-30, -40, -10), (-60, 0, 0))), ('r', HOLD_AT, HOLD, ((100, -60, -20), (0, 60, -90)))):
    a, f, h, miss, _ = solve_arm(C0, s, w_, R_, POLE[s], ref)
    for b, r in zip(('arm_', 'fore_', 'hand_'), (a, f, h)):
        m[b + s].rot = tuple(np.round(r, 3))
    print(s, *[np.round(x, 1).tolist() for x in (a, f, h)], 'miss %.2f' % np.linalg.norm(miss))
FIST, TIPS = (-80, -86, -92), (-34, -30, -38)
PALM, PTIPS = (-6, -9, -4), (-74, -70, -78)
for i in (1, 2, 3):
    m['claw_l%d' % i].rot = (FIST[i - 1], 0, m['claw_l%d' % i].rot[2])
    m['clawtip_l%d' % i].rot = (TIPS[i - 1], 0, 0)
    m['claw_r%d' % i].rot = (PALM[i - 1], 0, m['claw_r%d' % i].rot[2])
    m['clawtip_r%d' % i].rot = (PTIPS[i - 1], 0, 0)

# =============================================================== rig
m.foot('hand_l', (sx, wy - HA, sz))
m.look('head', .5, .55)
m.look('neck', .28, .25)
m.aim('chest')
m.socket('head', 'head', (0, 32, -18))
m.socket('chest', 'chest', (0, 32, -4))
m.socket('overhead', 'root', (2, 72, -2))
m.socket('feet', 'root', (0, 0, 2))
m.socket('muzzle', 'block_hand', (cx, cy + 7, cz))
m.socket('claw_l', 'claw_l2', (sx, wy - HA - 11, sz))
m.socket('stick_cut', 'stick', (14.6, S0 - 12.5, 0))
m.socket('mouth', 'jaw', (0, 25, -27))
hold = chest.bone('slab_hold', (0, 8, -13))
m.socket('slab', 'slab_hold', (0, 8, -13))
m.socket('grab', 'root', (0, 78.5, 4))

# =============================================================== animation tools
from scipy.spatial.transform import Rotation as Rn
from scipy.spatial.transform import Slerp

LEGS = {s: ['thigh_' + s, 'shin_' + s, 'foot_' + s] for s in 'lr'}
SPINE = ('hips', 'torso', 'chest', 'neck', 'head')
BIND = {b.name: np.array(b.rot) for b in m.bones}


def grid(c):
    return np.linspace(0, c.length, max(int(round(c.length * 60)), 12) + 1)


def eased(c, keys, ts):
    """Interpolates [(t, vector, ease)] like a one-shot track of the kit (also in loops: repeat the first key at the end)."""
    keep, c.loop = c.loop, False
    out = c._interp({round(float(t), 5): (np.broadcast_to(np.asarray(v, float), 3).copy(), e) for t, v, e in keys}, ts)
    c.loop = keep
    return out


def hand(c, side, keys=None, path=None, wob=None, level=0.0, reach=3.0, after=None, home=True):
    """Animates one arm from the way its hand travels.
    keys = [(t, wrist, grip(fingers, palm), space, ease, pole)]; space 'w' = world, 'c' = carried by the chest (coordinates
    are written as if the chest stood in its bind pose). path = fn(ts) -> (positions, rotations) in the world instead of keys.
    wob = fn(ts) -> extra offset in chest space, level = 0..1 how much the hand keeps its attitude to the horizon.
    after = clip this one continues, home = the clip ends in the rest pose (then the angles end near zero, never a turn away)."""
    ts = grid(c)
    M = c._world('chest', ts)
    M[:, :3, :3] /= np.linalg.norm(M[:, :3, :3], axis=1, keepdims=True)
    C = M @ np.linalg.inv(C0)
    pole = np.tile(np.array(POLE[side], float), (len(ts), 1))
    if path:
        P, R = path(ts)
    else:
        K = [tuple(k) + ('w' if side == 'l' else 'c', 'smooth', POLE[side])[len(k) - 3:] for k in keys]
        Ck = c._world('chest', [k[0] for k in K]) @ np.linalg.inv(C0)
        W, L, RW, RL = [], [], [], []
        for k, Q in zip(K, Ck):
            p, r = np.append(np.asarray(k[1], float), 1), np.asarray(k[2], float)
            Qi = np.linalg.inv(Q)
            W.append((k[0], (p if k[3] == 'w' else Q @ p)[:3], k[4]))
            L.append((k[0], (Qi @ p if k[3] == 'w' else p)[:3], k[4]))
            RW.append(r if k[3] == 'w' else Q[:3, :3] @ r)
            RL.append(Qi[:3, :3] @ r if k[3] == 'w' else r)
        w = eased(c, [(k[0], float(k[3] == 'c'), 'smooth') for k in K], ts)[:, :1]
        pw, pl = eased(c, W, ts), eased(c, L, ts)
        P = pw * (1 - w) + (np.einsum('nij,nj->ni', C[:, :3, :3], pl + (wob(ts) if wob else 0)) + C[:, :3, 3]) * w
        if len(K) > 1:
            i = np.clip(eased(c, [(k[0], j, k[4]) for j, k in enumerate(K)], ts)[:, 0], 0, len(K) - 1)
            a, b = Slerp(np.arange(len(K)), Rn.from_matrix(np.array(RW)))(i), Slerp(np.arange(len(K)), Rn.from_matrix(np.array(RL)))(i)
        else:
            a, b = Rn.from_matrix(np.repeat(RW, len(ts), 0)), Rn.from_matrix(np.repeat(RL, len(ts), 0))
        b = Rn.from_matrix(C[:, :3, :3]) * b
        # carried hands may stay level with the horizon like a waiter's tray
        R = (b * Rn.from_rotvec((b.inv() * a).as_rotvec() * (1 - w))).as_matrix()
        if level:
            flat = Rn.from_matrix(np.repeat([K[0][2]], len(ts), 0))
            g = Rn.from_matrix(R)
            R = (g * Rn.from_rotvec((g.inv() * flat).as_rotvec() * level * w)).as_matrix()
        pole = eased(c, [(k[0], k[5], k[4]) for k in K], ts)
    pole = np.einsum('nij,nj->ni', C[:, :3, :3], pole)
    names = ['arm_' + side, 'fore_' + side, 'hand_' + side]
    n = len(ts)
    first = [BIND[names[0]], BIND[names[2]]] if after is None else [m.clips[after].fixed[(x, 'rot')][1][-1] + BIND[x] for x in (names[0], names[2])]

    def run(order, ref):
        res = [None] * n
        for i in order:
            res[i] = solve_arm(M[i], side, P[i], R[i], pole[i], ref)
            ref = [res[i][0], res[i][2]]
        return res
    fw = run(range(n), first)
    off = np.array([np.clip(r[4].T @ r[3], -reach, reach) for r in fw])
    worst = max(np.linalg.norm(r[3]) for r in fw)
    A = [np.array([r[j] for r in fw]) for j in (0, 1, 2)]
    if home:                                                       # solve backwards from the rest pose and join both halves
        bw = run(range(n - 1, -1, -1), [BIND[names[0]], BIND[names[2]]])
        B = [np.array([r[j] for r in bw]) for j in (0, 1, 2)]
        for j in (0, 2):
            if np.abs(A[j] - B[j]).max() > 1:
                i = int(n * .55)
                TT = np.insert(ts, i + 1, ts[i] + .0004)
                A[j] = np.concatenate([A[j][:i + 1], B[j][i:]])
                c.keys.setdefault((names[j], 'rot'), {})[round(float(ts[i] + .0004), 5)] = (np.zeros(3), 'linear')     # only asks for a sample here
                c.fixed[(names[j], 'rot')] = (TT, A[j] - BIND[names[j]])
                A[j] = None
    for nm, v in zip(names, A):
        if v is not None:
            c.fixed[(nm, 'rot')] = (ts, v - BIND[nm])
    if np.abs(off).max() > .02:
        c.fixed[(names[2], 'pos')] = (ts, off)
    if worst > reach + .5:
        print('  %s: hand %s is %.1f units out of reach' % (c.name, side, worst))
    return c


def carry(c, bone, W, weight=None):
    """Moves `bone` along world matrices W (one per grid step). weight 0..1 blends from its normal place in the parent."""
    ts = grid(c)
    b = m[bone]
    L = np.linalg.inv(c._world(b.parent.name, ts)) @ W
    B = np.eye(4)
    B[:3, :3] = rot3(b.rot)
    piv = np.array(b.pivot)
    pos = np.einsum('nij,j->ni', L[:, :3, :3], piv) + L[:, :3, 3] - piv
    R = Rn.from_matrix(L[:, :3, :3])
    if weight is not None:
        w = weight(ts)[:, None]
        pos = pos * w
        r0 = Rn.from_matrix(np.repeat([B[:3, :3]], len(ts), 0))
        R = r0 * Rn.from_rotvec((r0.inv() * R).as_rotvec() * w)
    ref, rot = np.array(b.rot), []
    for r in R.as_matrix():
        ref = euler_near(r, ref)
        rot.append(ref - b.rot)
    c.fixed[(bone, 'rot')], c.fixed[(bone, 'pos')] = (ts, np.array(rot)), (ts, pos)


def standing(at, yaw=0.0, tilt=(0, 0)):
    """World matrix (relative to the bone's own pivot) for a thing whose foot stands at `at`."""
    def mk(bone):
        M = np.eye(4)
        M[:3, :3] = rot3((tilt[0], yaw, tilt[1]))
        M[:3, 3] = np.asarray(at, float) - M[:3, :3] @ np.array(m[bone].pivot)
        return M
    return mk


def ramp01(*pts):
    """Piecewise smooth 0..1 weight through (t, value) points."""
    T, V = zip(*pts)

    def fn(ts):
        i = np.clip(np.searchsorted(T, ts, side='right') - 1, 0, len(T) - 2)
        T_, V_ = np.array(T, float), np.array(V, float)
        x = np.clip((ts - T_[i]) / np.maximum(T_[i + 1] - T_[i], 1e-6), 0, 1)
        x = x * x * (3 - 2 * x)
        return V_[i] + (V_[i + 1] - V_[i]) * x
    return fn


def plant_legs(c, **kw):
    for s in 'lr':
        c.plant(LEGS[s], bend=(8, -16), **kw)


def tail_rests(c, k=1.0):
    """The tail lies on the ground whatever the hips do."""
    def fn(ts):
        r, p = c.value('hips', 'rot', ts), c.value('hips', 'pos', ts)
        return np.stack([-r[:, 0] * k + p[:, 1] * 2.0, -r[:, 1] * .5, -r[:, 2] * k], -1)
    c.add('tail1', fn)


def lids(c, keys):
    """[(t, k, ease)]: 0 = his usual half mast, 1 = shut, -1 = as awake as he gets."""
    for s, full in (('l', 1.5), ('r', 1.12)):
        dt = .02 if s == 'r' else 0
        last = keys[-1][0]
        c.scale('lid_' + s, [(k[0] + (dt if 0 < k[0] < last - .05 else 0), (1, 1 + (full * k[1] if k[1] > 0 else .62 * k[1]), 1),
                              k[2] if len(k) > 2 else 'in_out_sine') for k in keys])


def blink_keys(*ts, base=0.0):
    """A blink takes him half a second."""
    out = []
    for t in ts:
        out += [(t, base), (t + .19, 1, 'in_out_quad'), (t + .27, 1, 'linear'), (t + .5, base, 'in_out_sine')]
    return out


def block_gone(c, t0, t1, pop=.09):
    """The held block leaves the paw at t0 and a new one is there again at t1."""
    if t0 <= 0:
        k = [(0, 0.01, 'linear')]
    else:
        k = [(0, 1, 'linear'), (t0, 1, 'linear'), (t0 + .012, 0.01, 'linear')]
    if t1 is not None:
        k += [(t1, 0.01, 'linear'), (t1 + pop, 1.12, 'out_quad'), (min(t1 + pop + .08, c.length), 1, 'in_out_sine')]
        if k[-1][0] < c.length:
            k.append((c.length, 1, 'linear'))
    else:
        k.append((c.length, 0.01, 'linear'))
    c.scale('block_hand', k)


def fingers(c, side, keys):
    """[(t, curl, spread, ease)] added to the bind curl of the three claws; the outer claws arrive a touch later."""
    for i, dt in ((1, .0), (2, .015), (3, .03)):
        c.rot('claw_%s%d' % (side, i), [(min(k[0] + (dt if 0 < k[0] < c.length - .1 else 0), c.length), (k[1], 0, k[2] * (i - 2) * (-1 if side == 'l' else 1)), k[3] if len(k) > 3 else 'smooth') for k in keys])
        c.rot('clawtip_%s%d' % (side, i), [(min(k[0] + (dt if 0 < k[0] < c.length - .1 else 0), c.length), (k[1] * .5, 0, 0), k[3] if len(k) > 3 else 'smooth') for k in keys])


def R0(t, ease='smooth'):
    return (t, HOLD_AT, HOLD, 'c', ease)


def L0(t, ease='smooth'):
    return (t, LEFT_AT, KNUCKLES, 'w', ease)


def chew(c, a, b, T=.62):
    """Side to side, like somebody with all the time in the world."""
    c.sway('jaw', 'x', .75, T, channel='pos', start=a, end=b)
    c.sway('jaw', 'y', .30, T / 2, channel='pos', phase=.25, start=a, end=b)
    c.sway('jaw', 'x', 2.2, T / 2, phase=.1, start=a, end=b)
    c.sway('straw1', 'x', 9, T, phase=.15, start=a, end=b).sway('straw1', 'y', 7, T, phase=.3, start=a, end=b)


# =============================================================== idle: breathing, chewing, a look at the tenant upstairs
c = m.clip('idle', 4.8, loop=True)
c.sway('torso', 'x', 1.0, 2.4).sway('chest', 'x', 1.3, 2.4, phase=.08).sway('chest', 'y', .35, 2.4, channel='pos', phase=.05)
c.sway('hips', 'y', .3, 2.4, channel='pos', phase=.5).sway('hips', 'z', .7, 4.8)
c.scale('torso', [(0, 1), (1.2, (1.018, 1.01, 1.02)), (2.4, 1), (3.6, (1.018, 1.01, 1.02)), (4.8, 1)])
c.rot('neck', [(0, (0, 0, 0)), (1.9, (0, 0, 0)), (2.45, (7, -10, 0)), (3.2, (7, -10, 0)), (3.95, (0, 0, 0))])
c.rot('head', [(0, (0, 0, 0)), (1.0, (-1.5, 3, 1)), (1.9, (0, 1, 0)), (2.5, (13, -24, -9), 'in_out_cubic'), (3.2, (12, -22, -8)), (4.0, (-2, 0, 1), 'in_out_cubic')])
c.sway('head', 'x', -1.2, 2.4, phase=.15)
lids(c, [(0, 0)] + blink_keys(.7) + [(2.1, 0), (2.5, -.7), (2.8, -.7), (3.0, 1), (3.1, 1), (3.35, 0), (4.8, 0)])
c.pos('brow_r', {0: (0, 0, 0), 2.2: (0, 0, 0), 2.55: (0, .7, 0), 3.0: (0, .5, 0), 3.4: (0, 0, 0)})
c.pos('brow_l', {0: (0, 0, 0), 2.2: (0, 0, 0), 2.6: (0, .4, 0), 3.0: (0, .3, 0), 3.4: (0, 0, 0)})
chew(c, .0, 2.0)
chew(c, 3.5, 4.78)
c.pos('tenant_body', [(0, (0, 0, 0)), (2.5, (0, 0, 0)), (2.95, (0, 0, -.6)), (3.03, (0, -.2, 3.2), 'in_quad'), (3.9, (0, -.2, 3.2)), (4.4, (0, 0, 0))])
c.scale('tenant_body', [(0, 1), (2.95, 1), (3.05, (.8, .3, .6), 'in_quad'), (3.9, (.8, .3, .6)), (4.4, 1)])
c.rot('tenant_eye_l', [(0, (0, 0, 0)), (1.2, (10, 0, 10)), (1.8, (0, 0, 0)), (2.5, (-16, 0, -14)), (2.95, (-20, 0, -14)), (4.8, (0, 0, 0))])
c.rot('tenant_eye_r', [(0, (0, 0, 0)), (1.4, (-8, 0, 12)), (2.0, (0, 0, 0)), (2.6, (-20, 0, -18)), (2.95, (-24, 0, -18)), (4.8, (0, 0, 0))])
for i, t in ((3, 3.95), (2, 4.08), (1, 4.21)):                                                     # drumming on the tray
    c.rot('claw_r%d' % i, [(0, (0, 0, 0)), (t, (0, 0, 0)), (t + .09, (-20, 0, 0), 'out_quad'), (t + .16, (5, 0, 0), 'in_quad'), (t + .3, (0, 0, 0))])
c.rot('tail3', {0: (0, 0, 0), 3.3: (0, 0, 0), 3.7: (4, 14, 0), 4.2: (0, -8, 0), 4.8: (0, 0, 0)})
c.rot('tail4', {0: (0, 0, 0), 3.4: (0, 0, 0), 3.85: (10, 22, 0), 4.35: (0, -14, 0), 4.8: (0, 0, 0)})
tail_rests(c)
plant_legs(c)
hand(c, 'l', [L0(0), L0(4.8)])
hand(c, 'r', [R0(0), R0(4.8)], level=.6, wob=lambda t: np.stack([0 * t, .5 * np.sin(2 * np.pi * (t / 2.4 - .16)), 0 * t], -1))


# =============================================================== locomotion: a three-legged lope. The fist lands, the hill rolls over it, the hind legs catch up
def fist_path(phase, duty, lift, d, S):
    def fn(ts):
        ph = (ts / T_RUN - phase) % 1.0
        D = S * duty
        x = np.clip((ph - duty) / (1 - duty), 0, 1)
        k = -S * (1 - duty) * .8
        h = 2 * x**3 - 3 * x**2 + 1, x**3 - 2 * x**2 + x, -2 * x**3 + 3 * x**2, x**3 - x**2
        s = np.where(ph < duty, D * (.5 - ph / duty), -D / 2 * h[0] + k * h[1] + D / 2 * h[2] + k * h[3])
        y = np.where(ph < duty, 0, lift * np.sin(np.pi * x ** .8))
        P = LEFT_AT + np.stack([s * d[0], y, s * d[1]], -1)
        swing = np.where(ph < duty, 0, np.sin(np.pi * x))
        R = np.stack([rot3((a * d[1] * -1, 0, a * d[0] * .6)) @ KNUCKLES for a in -32 * swing])
        return P, R
    return fn


T_RUN = .62
S_RUN = m.stride * 16
c = m.clip('run', T_RUN, loop=True)
c.sway('hips', 'y', 1.9, T_RUN, phase=.45, bias=-1.2, channel='pos').sway('hips', 'z', 1.2, T_RUN, phase=.3, channel='pos')
c.sway('hips', 'x', 6.5, T_RUN, phase=.42, bias=-2).sway('hips', 'z', 3.5, T_RUN, phase=.1).sway('hips', 'y', 4, T_RUN, phase=.85)
c.sway('torso', 'x', 4.5, T_RUN, phase=.52, bias=-1).sway('torso', 'z', 2, T_RUN, phase=.2)
c.sway('chest', 'x', 4, T_RUN, phase=.60, bias=-1).sway('chest', 'z', 3.5, T_RUN, phase=.0, bias=1).sway('chest', 'y', 5, T_RUN, phase=.30)
c.sway('neck', 'x', -5, T_RUN, phase=.52, bias=3).sway('head', 'x', -7, T_RUN, phase=.56, bias=4).sway('head', 'z', -4, T_RUN, phase=.05).sway('head', 'y', -4, T_RUN, phase=.3)
c.sway('jaw', 'x', 2.5, T_RUN, phase=.7, bias=-3)
c.sway('straw1', 'x', 8, T_RUN, phase=.9, bias=14)
c.sway('tail1', 'y', 5, T_RUN, phase=.1).sway('tail2', 'y', 7, T_RUN, phase=.22).sway('tail3', 'y', 9, T_RUN, phase=.34).sway('tail4', 'y', 11, T_RUN, phase=.46)
c.sway('tail2', 'x', 4, T_RUN, phase=.7, bias=1).sway('tail3', 'x', 5, T_RUN, phase=.85)
c.sway('tenant_eye_l', 'x', 12, T_RUN, phase=.2, bias=14).sway('tenant_eye_r', 'x', 12, T_RUN, phase=.3, bias=14)
tail_rests(c, .9)
c.step(LEGS['r'], phase=.44, duty=.46, lift=5, toe=20, bend=(8, -16))
c.step(LEGS['l'], phase=.62, duty=.46, lift=5, toe=20, bend=(8, -16))
hand(c, 'l', path=fist_path(.0, .44, 9, (0, -1), S_RUN))
fingers(c, 'l', [(0, 0, 0), (.30, 10, 0), (.42, 46, 8), (.52, 30, 6), (.62, 0, 0)])
hand(c, 'r', [R0(0), R0(T_RUN)], level=.75, wob=lambda t: np.stack([0 * t, 1.6 * np.sin(2 * np.pi * (t / T_RUN - .72)), .8 * np.sin(2 * np.pi * (t / T_RUN - .5))], -1))


# run_back: the same lope rolled backwards, chin tucked in, watching you over the fringe
c = m.clip_from('run_back', 'run', reverse=True)
c.sway('neck', 'x', 1.5, T_RUN, phase=.1, bias=-5).sway('head', 'x', 1.5, T_RUN, phase=.2, bias=3)
c.sway('brow_l', 'y', .1, T_RUN, bias=-.4, channel='pos').sway('brow_r', 'y', .1, T_RUN, bias=-.4, channel='pos')


def strafe(name, k):
    """Sideways he goes like a gorilla: fist out, swing the whole hill over it. k = -1 left, 1 right."""
    c = m.clip(name, T_RUN, loop=True)
    c.sway('hips', 'y', 1.8, T_RUN, phase=.42, bias=-2.4, channel='pos').sway('hips', 'x', 1.6, T_RUN, phase=.30, channel='pos')
    c.sway('hips', 'z', 5.5, T_RUN, phase=.40, bias=-3.5 * k).sway('hips', 'x', 3, T_RUN, phase=.45, bias=1).sway('hips', 'y', 3, T_RUN, phase=.2, bias=-5 * k)
    c.sway('torso', 'z', 3.5, T_RUN, phase=.48, bias=-1.5 * k).sway('chest', 'z', 5, T_RUN, phase=.55, bias=1).sway('chest', 'x', 3, T_RUN, phase=.7)
    c.sway('chest', 'y', 4, T_RUN, phase=.3, bias=3 * k).sway('neck', 'z', -3, T_RUN, phase=.5, bias=2 * k).sway('head', 'z', -6, T_RUN, phase=.55, bias=3 * k).sway('head', 'x', -3, T_RUN, phase=.7, bias=2)
    c.sway('jaw', 'x', 2, T_RUN, phase=.7, bias=-2)
    c.sway('tail1', 'y', 4, T_RUN, phase=.3, bias=9 * k).sway('tail2', 'y', 5, T_RUN, phase=.4, bias=8 * k).sway('tail3', 'y', 7, T_RUN, phase=.5, bias=8 * k)
    tail_rests(c, .9)
    d = 'left' if k < 0 else 'right'
    a, b = ('l', 'r') if k < 0 else ('r', 'l')
    c.step(LEGS[a], phase=.36, duty=.40, lift=4.5, direction=d, toe=10, bend=(8, -16))
    c.step(LEGS[b], phase=.56, duty=.40, lift=4.5, direction=d, toe=10, bend=(8, -16))
    hand(c, 'l', path=fist_path(.0 if k < 0 else .08, .36, 8, (k, 0), S_RUN))
    fingers(c, 'l', [(0, 0, 0), (.24, 6, 0), (.40, 40, 8), (.52, 24, 6), (.62, 0, 0)])
    hand(c, 'r', [R0(0), R0(T_RUN)], level=.7, wob=lambda t: np.stack([0 * t, 1.5 * np.sin(2 * np.pi * (t / T_RUN - .7)), 0 * t], -1))


strafe('strafe_l', -1)
strafe('strafe_r', 1)

# air: he does not fall, he swims. Badly
UP_ = (0, 1, 0)
c = m.clip('air', 1.0, loop=True)
c.sway('hips', 'x', 2.5, 1, bias=-9).sway('hips', 'z', 3, 1, phase=.2).sway('hips', 'y', .6, .5, channel='pos', bias=1.5)
c.sway('torso', 'x', 3, .5, phase=.1, bias=8).sway('chest', 'x', 3, .5, phase=.2, bias=8).sway('chest', 'z', 4, 1, phase=.3)
c.sway('neck', 'x', 3, .5, phase=.4, bias=5).sway('head', 'x', 3, .5, phase=.5, bias=-6).sway('head', 'z', 5, 1, phase=.1).sway('jaw', 'x', 2, .5, bias=-10)
lids(c, [(0, -1), (1.0, -1)])
for s in 'lr':
    c.sway('brow_' + s, 'y', .2, .5, bias=1.0, channel='pos')
    q = 0 if s == 'l' else .5
    c.sway('thigh_' + s, 'x', 24, 1, phase=q, bias=14).sway('shin_' + s, 'x', 18, 1, phase=q + .2, bias=-34).sway('foot_' + s, 'x', 14, 1, phase=q + .35, bias=-24)
c.chain(['tail1', 'tail2', 'tail3', 'tail4'], 'y', 6, 1, lag=.12, grow=1.25).sway('tail1', 'x', 4, 1, bias=-20).sway('tail2', 'x', 5, 1, phase=.1, bias=-8)
c.sway('straw1', 'x', 10, .5, bias=26)
c.sway('tenant_body', 'z', .3, .5, bias=1.2, channel='pos').sway('tenant_eye_l', 'x', 14, .25, bias=-10).sway('tenant_eye_r', 'x', 14, .25, phase=.3, bias=-10)
hand(c, 'l', [(0, (-24, 30, -24), grip((-.25, .1, -1), (.1, -1, 0)), 'c', 'smooth', (-1, .3, .3)), (.30, (-30, 24, -10), grip((-.8, -.3, -.5), (.2, -.6, 1)), 'c', 'smooth', (-1, .4, .3)),
              (.55, (-25, 14, -2), grip((-.4, -1, .1), (.2, 0, 1)), 'c', 'smooth', (-1, .3, .4)), (.78, (-19, 22, -14), grip((-.1, -.6, -1), (.1, -1, .4)), 'c', 'smooth', (-1, -.2, .4)),
              (1.0, (-24, 30, -24), grip((-.25, .1, -1), (.1, -1, 0)), 'c', 'smooth', (-1, .3, .3))])
fingers(c, 'l', [(0, 84, 10), (.4, 70, 6), (.7, 50, 2), (1.0, 84, 10)])
hand(c, 'r', [R0(0), R0(1.0)], level=.8, wob=lambda t: np.stack([.6 * np.sin(2 * np.pi * t), 1.4 * np.sin(4 * np.pi * t) + 1, 0 * t], -1))

# land: 900 pounds of wet rug
c = m.clip('land', 0.55)
m.pose('squash', {'hips': dict(rot=(-3, 0, -2), pos=(0, -6.5, 1)), 'torso': (-9, 0, 0), 'chest': dict(rot=(-9, 0, 2), pos=(0, -2, 0)), 'neck': (-6, 0, 0), 'head': (16, 0, 3), 'jaw': (-9, 0, 0),
                  'brow_l': dict(pos=(0, -.8, 0)), 'brow_r': dict(pos=(0, -.8, 0)), 'tail1': (-12, 0, 0), 'tail2': (6, 0, 0)})
c.key(0, 'squash', 'linear', amount=.35).key(.09, 'squash', 'out_cubic').key(.30, 'squash', 'in_out_sine', amount=-.16).key(.55, 'rest', 'in_out_sine')
c.scale('chest', [(0, 1), (.09, (1.06, .92, 1.05), 'out_quad'), (.28, (.98, 1.03, .99)), (.55, 1)])
lids(c, [(0, -.6), (.09, 1), (.2, 1), (.42, 0), (.55, 0)])
plant_legs(c)
hand(c, 'l', [(0, LEFT_AT + [-2, 3, -2], KNUCKLES, 'w'), (.07, LEFT_AT + [-2.5, 0, -2], KNUCKLES, 'w', 'in_quad'), (.38, LEFT_AT + [-2.5, 0, -2], KNUCKLES, 'w'), (.47, LEFT_AT + [-1, 2, -1], KNUCKLES, 'w'), L0(.55)])
hand(c, 'r', [R0(0), (.12, HOLD_AT + [1, -7, -1], HOLD, 'c', 'out_quad'), (.32, HOLD_AT + [0, 2, 0], HOLD, 'c'), R0(.55)], level=.8)
c.mark('thud', .07)

# dodge: he has never dodged in his life, so he falls on his belly and slides
c = m.clip('dodge', 0.7)
m.pose('flop0', {'hips': dict(rot=(8, 0, 0), pos=(0, 1.5, 3)), 'torso': (10, 0, 0), 'chest': (8, 0, 0), 'neck': (4, 0, 0), 'head': (-16, 0, 0), 'jaw': (-4, 0, 0), 'tail1': (-4, 0, 0), 'tail2': (0, 0, 0), 'tail3': (0, 0, 0),
                 'brow_l': dict(pos=(0, 1, 0)), 'brow_r': dict(pos=(0, 1, 0)), 'root': dict(pos=(0, 0, 0))})
m.pose('flop', {'hips': dict(rot=(-20, 0, 5), pos=(0, -7.5, -4)), 'torso': (-10, 0, 0), 'chest': (0, 0, 6), 'neck': (14, 0, 0), 'head': (18, 0, 8), 'jaw': (-15, 0, 0), 'tail1': (24, 6, 0), 'tail2': (10, 10, 0), 'tail3': (6, 10, 0),
                'brow_l': dict(pos=(0, .8, 0)), 'brow_r': dict(pos=(0, .8, 0)), 'root': dict(pos=(0, 0, 0))})
c.key(0, 'rest').key(.07, 'flop0', 'out_cubic').key(.20, 'flop', 'in_quad').key(.44, 'flop', 'out_quad', amount=1.06).key(.70, 'rest', 'in_out_cubic')
c.scale('chest', [(0, 1), (.07, (.97, 1.05, .98)), (.20, (1.07, .90, 1.06), 'in_quad'), (.32, (.99, 1.02, 1)), (.7, 1)])
c.pos('root', [(0, (0, 0, 0)), (.20, (0, 0, 0)), (.27, (0, 1.2, 0), 'out_quad'), (.34, (0, 0, 0), 'in_quad'), (.7, (0, 0, 0))])
lids(c, [(0, 0), (.07, -1), (.18, -1), (.24, 1), (.42, 1), (.6, 0), (.7, 0)])
for s, k in (('l', -1), ('r', 1)):
    c.rot('thigh_' + s, [(0, (0, 0, 0)), (.07, (-8, 0, 0)), (.20, (-58, 0, 13 * k), 'in_quad'), (.44, (-62, 0, 16 * k)), (.62, (12, 0, 2 * k)), (.7, (0, 0, 0))])
    c.rot('shin_' + s, [(0, (0, 0, 0)), (.20, (-14, 0, 0)), (.44, (-10, 0, 0)), (.62, (-22, 0, 0)), (.7, (0, 0, 0))])
    c.rot('foot_' + s, [(0, (0, 0, 0)), (.20, (-52, 0, 0)), (.44, (-60, 0, 0)), (.62, (8, 0, 0)), (.7, (0, 0, 0))])
hand(c, 'l', [L0(0), (.08, (-21, 14, -22), grip((0, -.3, -1), (0, -1, 0)), 'w'), (.20, (-19, 4.5, -34), grip((.1, 0, -1), (0, -1, 0)), 'w', 'in_quad', (-1, .5, .3)), (.44, (-21, 4.5, -29), grip((-.1, 0, -1), (0, -1, 0)), 'w', 'out_quad', (-1, .5, .3)), L0(.68), L0(.7)])
fingers(c, 'l', [(0, 0, 0), (.09, 84, 12), (.44, 84, 14), (.66, 0, 0), (.7, 0, 0)])
hand(c, 'r', [R0(0), (.08, HOLD_AT + [0, 3, 0], HOLD, 'c'), (.22, HOLD_AT + [2, 3, 2], HOLD, 'c', 'in_quad', (1, -.2, .2)), (.44, HOLD_AT + [2, 5, 3], HOLD, 'c', 'smooth', (1, -.2, .2)), R0(.7)], level=.9)
c.mark('thud', .20)

# =============================================================== primary: the whole back throws, then the paw scoops up the next piece of ground
c = m.clip('primary', 0.6)
m.pose('wind', {'torso': (17, -13, 0), 'chest': (17, -22, 5), 'neck': (-9, 14, 0), 'head': (-17, 18, -6), 'jaw': (0, 0, 0), 'brow_l': dict(pos=(0, -.9, 0)), 'brow_r': dict(pos=(0, -.9, 0))})
m.pose('hurl', {'torso': (-15, 11, 0), 'chest': (-22, 26, -5), 'neck': (14, -12, 0), 'head': (14, -15, 5), 'jaw': (-20, 0, 0), 'brow_l': dict(pos=(0, -.4, 0)), 'brow_r': dict(pos=(0, -.4, 0))})
c.key(0, 'rest').key(.14, 'wind', 'out_cubic').key(.19, 'wind', 'linear', amount=1.06).key(.28, 'hurl', 'in_quad').key(.35, 'hurl', 'out_quad', amount=1.12).key(.60, 'rest', 'in_out_sine')
lids(c, [(0, 0), (.12, .45), (.2, .45), (.26, -1), (.38, -.4), (.6, 0)])
hand(c, 'l', [L0(0), (.08, (-21, 12, -18), grip((-.1, -.7, -.7), (.1, -.7, .8)), 'w', 'out_quad'), (.17, (-22, 33, -31), grip((-.05, .25, -1), (.1, -1, -.2)), 'c', 'out_quad', (-1, -.4, .2)),
              (.27, (-25, 20, -14), grip((-.3, -1, -.4), (.2, -.2, 1)), 'c', 'in_quad', (-1, .1, .5)), (.34, LEFT_AT, KNUCKLES, 'w', 'in_quad'), L0(.6)])
fingers(c, 'l', [(0, 0, 0), (.15, 88, 14), (.22, 80, 10), (.33, 0, 0), (.6, 0, 0)])
hand(c, 'r', [R0(0), (.14, (17, 49, 11), grip((.35, .15, 1), (-.15, 1, -.1)), 'c', 'out_cubic', (1, .1, -.5)), (.19, (17, 49.5, 12.5), grip((.35, .1, 1), (-.15, 1, -.1)), 'c', 'linear', (1, .1, -.5)),
              (.225, (16, 62, -2), grip((.05, .9, .55), (0, .75, -.8)), 'c', 'linear', (1, -.2, -.2)), (.255, (13, 58, -26), grip((0, 1, -.35), (0, -.3, -1)), 'c', 'linear', (1, .2, 0)),
              (.29, (11, 40, -33), grip((0, .1, -1), (0, -1, -.2)), 'c', 'linear', (1, .3, .2)),
              (.36, (9, 11, -27), grip((.1, -.9, -.5), (.1, -.4, .9)), 'w', 'out_quad', (1, .3, .4)), (.43, (15, 10, -18), grip((.1, -.35, -1), (-.1, .9, -.2)), 'w', 'smooth', (1, .1, .4)), R0(.60)])
fingers(c, 'r', [(0, 0, 0), (.20, -8, 0), (.26, 34, 12, 'in_quad'), (.34, 40, 10), (.42, -6, 0), (.6, 0, 0)])
block_gone(c, .25, .40)
c.mark('fire', .25).mark('scoop', .40)

# =============================================================== secondary: come here. One claw, no hurry
c = m.clip('secondary', 0.55)
m.pose('call', {'torso': (7, 5, 0), 'chest': (9, 13, 2), 'neck': (-4, -8, 0), 'head': (-4, -9, 9), 'jaw': (-7, 0, 0), 'brow_l': dict(pos=(0, 1.1, 0)), 'brow_r': dict(pos=(0, .2, 0))})
m.pose('come', {'torso': (12, 2, 0), 'chest': (15, 4, 0), 'neck': (-7, -3, 0), 'head': (-10, -4, 12), 'jaw': (-2, 0, 0), 'brow_l': dict(pos=(0, 1.4, 0)), 'brow_r': dict(pos=(0, .4, 0))})
c.key(0, 'rest').key(.16, 'call', 'out_cubic').key(.35, 'come', 'in_out_sine').key(.55, 'rest', 'in_out_sine')
lids(c, [(0, 0), (.14, -.3), (.24, .1), (.36, .8), (.44, .8), (.55, 0)])
hand(c, 'l', [L0(0), (.15, (-16, 32, -36), grip((.05, .45, -1), (.1, 1, .5)), 'c', 'out_cubic', (-1, -.6, 0)), (.22, (-16, 32, -36), grip((.05, .35, -1), (.1, 1, .4)), 'c', 'smooth', (-1, -.6, 0)),
              (.36, (-17, 33, -25), grip((.1, 1, -.2), (.1, .3, 1)), 'c', 'in_out_quad', (-1, -.6, 0)), (.47, (-21, 14, -17), grip((0, -.7, -.7), (.2, -.7, .8)), 'w', 'in_out_quad'), L0(.55, 'in_quad')])
c.rot('claw_l2', [(0, (0, 0, 0)), (.15, (92, 0, 0), 'out_cubic'), (.22, (94, 0, 0)), (.35, (8, 0, 0), 'in_out_quad'), (.55, (0, 0, 0))])
c.rot('clawtip_l2', [(0, (0, 0, 0)), (.15, (20, 0, 0), 'out_cubic'), (.22, (24, 0, 0)), (.33, (-44, 0, 0), 'in_out_quad'), (.55, (0, 0, 0))])
for i in (1, 3):
    c.rot('claw_l%d' % i, [(0, (0, 0, 0)), (.15, (16, 0, 0)), (.36, (4, 0, 0)), (.55, (0, 0, 0))])
c.mark('fire', .24)

# =============================================================== reload: the paw goes in up to the wrist. One, two, three
DIG = np.array([20, 8.2, -17])
CLAWS_DOWN = grip((.05, -1, -.22), (-.15, -.2, 1))
c = m.clip('reload', 1.3)
m.pose('high', {'torso': (12, -8, 0), 'chest': (12, -13, 6), 'neck': (-6, 6, 0), 'head': (-20, 5, -5), 'jaw': (-4, 0, 0), 'brow_l': dict(pos=(0, .8, 0)), 'brow_r': dict(pos=(0, .8, 0))})
m.pose('dug', {'torso': (-14, 5, 0), 'chest': (-16, 6, -13), 'neck': (4, 4, 0), 'head': (4, 8, -8), 'jaw': (-3, 0, 0), 'brow_l': dict(pos=(0, -1, 0)), 'brow_r': dict(pos=(0, -1, 0))})
m.pose('tug', {'torso': (-6, 1, 0), 'chest': (-5, -4, -7), 'neck': (2, 2, 0), 'head': (-6, 6, -12), 'jaw': (-9, 0, 0), 'brow_l': dict(pos=(0, -1, 0)), 'brow_r': dict(pos=(0, -1, 0))})
c.key(0, 'rest').key(.13, 'high', 'out_cubic').key(.24, 'dug', 'in_quart').key(.36, 'dug', 'out_quad', amount=.92)
c.key(.45, 'tug', 'out_cubic', amount=.8).key(.54, 'dug', 'in_out_sine', amount=.94).key(.64, 'tug', 'out_cubic').key(.73, 'dug', 'in_out_sine').key(.86, 'dug', 'out_quad', amount=.85)
c.key(1.05, 'high', 'out_back', amount=.95).key(1.3, 'rest', 'in_out_sine')
c.shake('chest', (1.5, 0, 2), freq=13, start=.24, end=.44)
lids(c, [(0, 0), (.1, -.4), (.24, .7), (.4, .4), (.45, .9), (.55, .4), (.64, .9), (.74, .4), (.84, 1), (1.0, -.7), (1.3, 0)])
hand(c, 'l', [L0(0), L0(1.3)])
P_ = 'w'
hand(c, 'r', [R0(0), (.13, (22, 52, -8), grip((0, .6, -1), (0, -1, -.5)), 'c', 'out_cubic', (1, .1, .3)), (.24, DIG, CLAWS_DOWN, 'w', 'in_quart', (1, .2, .5)), (.36, DIG, CLAWS_DOWN, 'w', 'smooth', (1, .2, .5)),
              (.45, DIG + [0, 5, 1], grip((0, -1, .1), (-.15, .2, 1)), 'w', 'out_cubic', (1, .2, .5)), (.54, DIG + [-3, 0, 1.5], CLAWS_DOWN, 'w', 'in_quad', (1, .2, .5)),
              (.64, DIG + [-3, 5.5, 2.5], grip((0, -1, .1), (-.15, .2, 1)), 'w', 'out_cubic', (1, .2, .5)), (.73, DIG + [1, 0, -2], CLAWS_DOWN, 'w', 'in_quad', (1, .2, .5)),
(.79, DIG + [1, 1.5, -2], grip((.1, -.45, -1), (-.1, 1, -.4)), 'w', 'smooth', (1, .1, .5)), (.87, DIG + [1, 4, -2], grip((.05, -.2, -1), (-.1, 1, -.2)), 'w', 'smooth', (1, .1, .5)), (1.05, HOLD_AT + [0, 5, -1], HOLD, 'c', 'out_back'), (1.16, HOLD_AT + [0, -1.6, 0], HOLD, 'c'), R0(1.3)])
fingers(c, 'r', [(0, 0, 0), (.13, 40, 14), (.24, 18, 10), (.36, 0, 6), (.45, -18, 0), (.54, 14, 8), (.64, -18, 0), (.73, 14, 8), (.84, -8, 0), (1.3, 0, 0)])
block_gone(c, 0, .755, .08)
c.mark('hit', .24).mark('dig', .45).mark('dig', .64).mark('dig', .78).mark('ready', 1.1)

# =============================================================== a1: tears out a clump three blocks wide and hugs it like a wardrobe
SLAB_UP = 9.0                                                    # height of the clump's underside while he carries it
HUG_L, HUG_R = np.array([-25.5, 24, -15]), np.array([25.5, 22, -16])
GL, GR = grip((.35, .1, -1), (1, 0, .3)), grip((-.35, .25, -1), (-1, 0, -.3))
m.pose('hug', {'stick_rope': (-22, 0, 0), 'torso': (23, 0, 0), 'chest': (22, 0, -3.5), 'neck': (-14, 0, 0), 'head': (-16, 0, 6), 'jaw': (-4, 0, 0), 'brow_l': dict(pos=(0, -.6, 0)), 'brow_r': dict(pos=(0, .3, 0))})


def slab_track(c, keys):
    """[(t, foot of the clump in the world, (pitch, yaw, roll), ease)] -> slab_hold"""
    ts = grid(c)
    P = eased(c, [(k[0], k[1], k[3]) for k in keys], ts)
    A = eased(c, [(k[0], k[2], k[3]) for k in keys], ts)
    W = np.tile(np.eye(4), (len(ts), 1, 1))
    for i in range(len(ts)):
        W[i, :3, :3] = rot3(A[i])
        W[i, :3, 3] = P[i] - W[i, :3, :3] @ np.array(m['slab_hold'].pivot)
    carry(c, 'slab_hold', W)


def slab_seen(c, t0, t1):
    k = []
    if t0 > 0:
        k += [(0, .01, 'linear'), (t0, .01, 'linear'), (t0 + .012, 1, 'linear')]
    else:
        k += [(0, 1, 'linear')]
    if t1 is not None:
        k += [(t1, 1, 'linear'), (t1 + .012, .01, 'linear')]
    k.append((c.length, k[-1][1], 'linear'))
    c.scale('slab_hold', k)


SLAB = np.array([0, SLAB_UP, -37.0])
c = m.clip('a1', 0.5)
m.pose('dive', {'torso': (-18, 0, 0), 'chest': (-22, 0, -3), 'neck': (10, 0, 0), 'head': (22, 0, 0), 'jaw': (-3, 0, 0), 'brow_l': dict(pos=(0, -1, 0)), 'brow_r': dict(pos=(0, -1, 0))})
m.pose('gather', {'torso': (14, 0, 0), 'chest': (16, 0, 0), 'neck': (-4, 0, 0), 'head': (-14, 0, 0), 'jaw': (-6, 0, 0), 'brow_l': dict(pos=(0, .8, 0)), 'brow_r': dict(pos=(0, .8, 0))})
c.key(0, 'rest').key(.08, 'gather', 'out_quad').key(.17, 'dive', 'in_cubic').key(.24, 'dive', 'out_quad', amount=.92).key(.41, 'hug', 'out_cubic', amount=1.12).key(.50, 'hug', 'in_out_sine')
lids(c, [(0, 0), (.08, -.4), (.18, .6), (.28, .9), (.42, -.3), (.5, .1)])
hand(c, 'l', [L0(0), (.08, (-23, 34, -20), grip((-.1, .2, -1), (.2, -1, 0)), 'w', 'out_quad'), (.17, (-20, 7, -25), grip((.1, -1, -.2), (.5, -.1, 1)), 'w', 'in_cubic', (-1, .3, .4)),
              (.24, (-20, 6.5, -24), grip((.1, -1, -.1), (.6, 0, 1)), 'w', 'smooth', (-1, .3, .4)), (.41, HUG_L + [0, 3, 0], GL, 'w', 'out_cubic', (-1, .1, .3)), (.5, HUG_L, GL, 'w', 'smooth', (-1, .1, .3))], home=False)
hand(c, 'r', [R0(0), (.08, (24, 50, -10), grip((0, .5, -1), (0, -1, -.5)), 'c', 'out_quad'), (.17, (20, 7, -25), grip((-.1, -1, -.2), (-.5, -.1, 1)), 'w', 'in_cubic', (1, .3, .4)),
              (.24, (20, 6.5, -24), grip((-.1, -1, -.1), (-.6, 0, 1)), 'w', 'smooth', (1, .3, .4)), (.41, HUG_R + [0, 3, 0], GR, 'w', 'out_cubic', (1, .1, .3)), (.5, HUG_R, GR, 'w', 'smooth', (1, .1, .3))], home=False)
fingers(c, 'l', [(0, 0, 0), (.08, 84, 14), (.17, 88, 12), (.26, 60, 8), (.5, 62, 12)])
fingers(c, 'r', [(0, 0, 0), (.08, 30, 14), (.17, 16, 12), (.26, -10, 8), (.5, -6, 12)])
slab_track(c, [(0, (0, -30, -38), (0, 0, 0), 'linear'), (.17, (0, -30, -38), (0, 0, 0), 'linear'), (.24, (0, -25, -38), (0, 0, 0), 'in_quad'), (.41, SLAB + [0, 4, 0], (9, 0, 0), 'out_cubic'), (.5, SLAB, (5, 0, 0), 'smooth')])
slab_seen(c, .17, None)
block_gone(c, .02, None)
c.shake('chest', (1.5, 0, 1.5), freq=14, start=.17, end=.32).mark('hit', .17).mark('lift', .41)

T_HUG = T_RUN * 2
c = m.clip('a1_loop', T_HUG, loop=True)
c.key(0, 'hug', 'linear')
c.sway('torso', 'z', 3.5, T_HUG, phase=.05).sway('torso', 'x', 1.5, T_RUN, phase=.2).sway('chest', 'z', 2.5, T_HUG, phase=.12).sway('chest', 'x', 1.8, T_RUN, phase=.35).sway('chest', 'y', .4, T_RUN, channel='pos', phase=.3)
c.sway('head', 'z', -5, T_HUG, phase=.18).sway('head', 'x', 2.5, T_RUN, phase=.45).sway('head', 'y', 7, T_HUG, phase=.55).sway('jaw', 'x', 3, T_RUN, phase=.4, bias=-3)
lids(c, [(0, .1), (.5, .1), (.72, .7), (.86, .7), (1.0, .1), (T_HUG, .1)])
ts = grid(c)
q = 2 * np.pi * ts / T_HUG
bob = np.stack([1.2 * np.sin(q - .6), .7 * np.sin(2 * q - 2.2), 0 * q], -1)
slab_track(c, [(t, SLAB + b, (5 + 1.2 * np.sin(2 * a - 2.6), 0, 2.4 * np.sin(a - .9)), 'linear') for t, b, a in zip(ts, bob, q)])
c.scale('slab_hold', [(0, 1), (T_HUG, 1)])
c.scale('block_hand', [(0, .01), (T_HUG, .01)])


def hug_path(at, R, k):
    def fn(t):
        S = c._world('slab_hold', t)
        off = np.append(at - SLAB, 1)
        base = rot3((5, 0, 0))
        piv = np.array(m['slab_hold'].pivot)
        loc = base.T @ (at - SLAB) + piv
        return np.einsum('nij,j->ni', S[:, :3, :3], loc) + S[:, :3, 3], np.einsum('nij,jk->nik', S[:, :3, :3], base.T @ R)
    return fn


POLE_KEEP = dict(POLE)
POLE.update(l=(-1, .1, .3), r=(1, .1, .3))
fingers(c, 'l', [(0, 62, 12), (T_HUG, 62, 12)])
fingers(c, 'r', [(0, -6, 12), (T_HUG, -6, 12)])
hand(c, 'l', path=hug_path(HUG_L, GL, -1), after='a1', home=False)
hand(c, 'r', path=hug_path(HUG_R, GR, 1), after='a1', home=False)
POLE.update(POLE_KEEP)

c = m.clip('a1_end', 0.55)
m.pose('cock', {'stick_rope': (-30, 0, 0), 'torso': (33, 0, 0), 'chest': (32, 0, -3.5), 'neck': (-10, 0, 0), 'head': (-22, 0, 4), 'jaw': (-2, 0, 0), 'brow_l': dict(pos=(0, -1, 0)), 'brow_r': dict(pos=(0, -1, 0))})
m.pose('shove', {'torso': (-13, 0, 0), 'chest': (-15, 0, 0), 'neck': (12, 0, 0), 'head': (10, 0, 0), 'jaw': (-24, 0, 0), 'brow_l': dict(pos=(0, .4, 0)), 'brow_r': dict(pos=(0, .4, 0))})
c.key(0, 'hug').key(.12, 'cock', 'out_cubic').key(.22, 'shove', 'in_cubic').key(.30, 'shove', 'out_quad', amount=1.1).key(.55, 'rest', 'in_out_sine')
lids(c, [(0, .1), (.12, .5), (.22, -1), (.36, -.3), (.55, 0)])
slab_track(c, [(0, SLAB, (5, 0, 0), 'linear'), (.12, SLAB + [0, 5, 6], (20, 0, 0), 'out_cubic'), (.21, SLAB + [0, 13, -14], (-12, 0, 0), 'in_quad'), (.55, SLAB + [0, 13, -14], (-12, 0, 0), 'linear')])
slab_seen(c, 0, .21)
hand(c, 'l', [(0, HUG_L, GL, 'w', 'smooth', (-1, .1, .3)), (.12, HUG_L + [0, 8, 9], grip((.35, .4, -1), (1, 0, .3)), 'w', 'out_cubic', (-1, .1, .3)), (.215, (-18, 33, -35), grip((.1, .6, -1), (.3, -.7, -.9)), 'w', 'in_quad', (-1, .1, .2)),
              (.29, (-19, 20, -33), grip((0, -.4, -1), (.1, -1, .2)), 'w', 'smooth', (-1, .1, .2)), (.42, LEFT_AT + [0, 1, 0], KNUCKLES, 'w', 'in_quad'), L0(.55)], after='a1')
hand(c, 'r', [(0, HUG_R, GR, 'w', 'smooth', (1, .1, .3)), (.12, HUG_R + [0, 8, 9], grip((-.35, .4, -1), (-1, 0, -.3)), 'w', 'out_cubic', (1, .1, .3)), (.215, (18, 33, -35), grip((-.1, .6, -1), (-.3, -.7, -.9)), 'w', 'in_quad', (1, .1, .2)),
              (.30, (17, 12, -26), grip((0, -.7, -.7), (-.1, -.6, .9)), 'w', 'smooth', (1, .2, .4)), (.37, (18, 11, -17), grip((.1, -.35, -1), (-.1, .9, -.2)), 'w', 'smooth', (1, .1, .4)), R0(.55)], after='a1')
fingers(c, 'l', [(0, 62, 12), (.12, 62, 12), (.215, 100, 16), (.40, 6, 0), (.55, 0, 0)])
fingers(c, 'r', [(0, -6, 12), (.12, -6, 12), (.215, 36, 16), (.36, -4, 0), (.55, 0, 0)])
block_gone(c, 0, .36, .07)
c.mark('fire', .21)

# =============================================================== a2: the bookkeeping. A cross draw to the stick, one cut, and the splinter goes to the debtor
c = m.clip('a2', 0.75)
m.pose('reach', {'torso': (6, -12, 0), 'chest': (8, -30, 0), 'neck': (-6, -2, 0), 'head': (-13, -14, -8), 'jaw': (0, 0, 0), 'brow_l': dict(pos=(0, -1, 0)), 'brow_r': dict(pos=(0, -.8, 0))})
m.pose('flick', {'torso': (-2, 13, 0), 'chest': (-6, 36, 0), 'neck': (4, -18, 0), 'head': (4, -26, 6), 'jaw': (-12, 0, 0), 'brow_l': dict(pos=(0, .8, 0)), 'brow_r': dict(pos=(0, .4, 0))})
c.key(0, 'rest').key(.18, 'reach', 'out_cubic').key(.30, 'reach', 'linear', amount=1.05).key(.42, 'flick', 'in_cubic').key(.52, 'flick', 'out_quad', amount=1.08).key(.75, 'rest', 'in_out_sine')
lids(c, [(0, 0), (.16, .5), (.30, .6), (.40, -.8), (.55, -.2), (.75, 0)])
def swing_to(c, target, t):
    """Angles for the stick's rope so that the stick points at `target` in the world at time t."""
    W = c._world('torso', np.array([t]))[0] @ np.append(np.array(m['stick_rope'].pivot), 1)
    v = c._world('torso', np.array([t]))[0][:3, :3].T @ unit(np.asarray(target, float) - W[:3])
    return np.array([np.degrees(np.arctan2(-v[2], np.hypot(v[0], v[1]))), 0, np.degrees(np.arctan2(v[0], -v[1]))]) - np.array(m['stick_rope'].rot)


OUT = swing_to(c, (15.5, 14, -20), .25)
c.rot('stick_rope', [(0, (0, 0, 0)), (.18, OUT, 'out_cubic'), (.26, OUT + [2, 0, 0]), (.31, OUT + [-13, 0, 3], 'out_quad'), (.44, (-24, 0, 12)), (.58, (13, 0, -3)), (.75, (0, 0, 0))])
c.rot('stick', [(0, (0, 0, 0)), (.18, (0, -24, 5), 'out_cubic'), (.26, (0, -24, 5)), (.31, (-10, -24, 0), 'out_quad'), (.44, (14, 0, 4)), (.75, (0, 0, 0))])
hand(c, 'l', [L0(0), (.10, (-12, 16, -30), grip((.5, -.4, -.8), (.7, -.4, .8)), 'w', 'out_quad', (-1, -.2, .3)), (.19, (4.5, 24.5, -17.5), grip((1, -.3, .15), (.3, 1, .4)), 'w', 'out_cubic', (-.6, -.6, -.5)),
              (.25, (5, 25.5, -17), grip((1, -.3, .1), (.3, 1, .4)), 'w', 'smooth', (-.6, -.6, -.5)), (.305, (5.5, 14.5, -17), grip((.95, -.6, .1), (.5, .7, .4)), 'w', 'in_quad', (-.6, -.6, -.5)),
              (.36, (-6, 26, -31), grip((.3, .1, -1), (.7, .4, .5)), 'w', 'linear', (-.8, -.3, 0)), (.41, (-24, 36, -29), grip((-.5, .3, -1), (.5, .4, -.2)), 'w', 'linear', (-1, -.2, 0)),
              (.50, (-34, 38, -13), grip((-1, .45, -.35), (-.2, .3, -1)), 'w', 'out_quad', (-1, -.4, 0)), (.66, (-23, 9, -13), grip((-.1, -1, -.3), (.35, -.3, 1)), 'w', 'in_out_quad'), L0(.75, 'in_quad')])
for i in (1, 2, 3):                                                                                # one claw does the cutting
    p_ = 86 if i == 2 else 26
    c.rot('claw_l%d' % i, [(0, (0, 0, 0)), (.17, (p_, 0, 0)), (.33, (p_, 0, 0)), (.41, (88, 0, 16 * (2 - i)), 'out_quad'), (.52, (80, 0, 16 * (2 - i))), (.68, (0, 0, 0)), (.75, (0, 0, 0))])
    c.rot('clawtip_l%d' % i, [(0, (0, 0, 0)), (.17, (20 if i == 2 else -20, 0, 0)), (.33, (20 if i == 2 else -20, 0, 0)), (.41, (34, 0, 0), 'out_quad'), (.68, (0, 0, 0)), (.75, (0, 0, 0))])
hand(c, 'r', [R0(0), (.18, HOLD_AT + [2, 2, 2], HOLD, 'c'), (.42, HOLD_AT + [2, -1, 0], HOLD, 'c'), R0(.75)], level=.75)
c.mark('cut', .29).mark('fire', .40)

# =============================================================== a3: the carpet
c = m.clip('a3', 0.8)
m.pose('grab_c', {'hips': dict(rot=(-7, 0, 0), pos=(0, -2.5, -4)), 'torso': (-14, 0, 0), 'chest': (-16, 0, -3), 'neck': (12, 0, 0), 'head': (26, 0, 0), 'jaw': (-2, 0, 0), 'brow_l': dict(pos=(0, -.9, 0)), 'brow_r': dict(pos=(0, -.9, 0)), 'tail2': (0, 0, 0)})
m.pose('taut', {'hips': dict(rot=(-2, 0, 0), pos=(0, -5, 3)), 'torso': (-7, 0, 0), 'chest': (-12, 0, -3), 'neck': (10, 0, 0), 'head': (20, 0, 0), 'jaw': (-8, 0, 0), 'brow_l': dict(pos=(0, -1.2, 0)), 'brow_r': dict(pos=(0, -1.2, 0)), 'tail2': (0, 0, 0)})
m.pose('yank', {'stick_rope': (-40, 0, 0), 'hips': dict(rot=(17, 0, 0), pos=(0, -4, 7)), 'torso': (25, 0, 0), 'chest': (24, 0, 0), 'neck': (-10, 0, 0), 'head': (-30, 0, 0), 'jaw': (-20, 0, 0), 'brow_l': dict(pos=(0, .6, 0)), 'brow_r': dict(pos=(0, .6, 0)), 'tail2': (6, 0, 0)})
c.key(0, 'rest').key(.14, 'grab_c', 'in_quad').key(.36, 'taut', 'in_out_sine').key(.46, 'yank', 'in_cubic').key(.56, 'yank', 'out_quad', amount=1.07).key(.80, 'rest', 'in_out_sine')
c.shake('chest', (1.2, 0, 1.6), freq=17, start=.14, end=.46, decay=.3).shake('head', (0, 0, 2.2), freq=19, start=.14, end=.46, decay=.3)
lids(c, [(0, 0), (.14, .2), (.30, 1), (.42, 1), (.48, -.8), (.62, -.3), (.8, 0)])
FARL, FARR = np.array([-13, 6.5, -35.0]), np.array([13, 6.5, -36.0])
hand(c, 'l', [L0(0), (.07, (-18, 18, -28), grip((0, .1, -1), (0, -1, 0)), 'w', 'out_quad'), (.14, FARL, grip((.1, -.75, -.8), (0, -.6, .8)), 'w', 'in_quad', (-1, .3, .2)), (.36, FARL + [0, .5, 3], grip((.1, -.9, -.3), (0, -.2, 1)), 'w', 'smooth', (-1, .3, .2)),
              (.46, (-16, 25, -17), grip((.2, -.2, -1), (0, -1, .3)), 'w', 'in_cubic', (-1, .1, .5)), (.55, (-20, 31, -8), grip((.1, .1, -1), (.2, -1, 0)), 'w', 'out_quad', (-1, .1, .5)), (.72, LEFT_AT + [0, 1.5, 0], KNUCKLES, 'w', 'in_quad'), L0(.8)])
hand(c, 'r', [R0(0), (.07, (18, 30, -28), grip((0, .1, -1), (0, -1, 0)), 'w', 'out_quad'), (.14, FARR, grip((-.1, -.75, -.8), (0, -.6, .8)), 'w', 'in_quad', (1, .3, .2)), (.36, FARR + [0, .5, 3], grip((-.1, -.9, -.3), (0, -.2, 1)), 'w', 'smooth', (1, .3, .2)),
              (.46, (16, 25, -17), grip((-.2, -.2, -1), (0, -1, .3)), 'w', 'in_cubic', (1, .1, .5)), (.55, (21, 31, -9), grip((-.1, .1, -1), (-.2, -1, 0)), 'w', 'out_quad', (1, .1, .5)), R0(.8)])
fingers(c, 'l', [(0, 0, 0), (.09, 90, 16), (.14, 78, 12), (.36, 40, 6), (.46, 20, 2), (.58, 20, 2), (.72, 0, 0), (.8, 0, 0)])
fingers(c, 'r', [(0, 0, 0), (.09, 24, 16), (.14, 14, 12), (.36, -20, 6), (.46, -50, 2), (.58, -50, 2), (.8, 0, 0)])
block_gone(c, .02, .66, .06)
tail_rests(c)
plant_legs(c)
c.mark('grab', .14).mark('fire', .46)

# =============================================================== ult: rumble, rumble, and up it goes
c = m.clip('ult', 1.2)
m.pose('root_in', {'hips': dict(rot=(-8, 0, 0), pos=(0, -4.5, -3)), 'torso': (-15, 0, 0), 'chest': (-20, 0, -3.5), 'neck': (6, 0, 0), 'head': (14, 0, 0), 'jaw': (0, 0, 0), 'brow_l': dict(pos=(0, -1.2, 0)), 'brow_r': dict(pos=(0, -1.2, 0)), 'tail1': (0, 0, 0), 'tail2': (0, 0, 0)})
m.pose('strain', {'hips': dict(rot=(2, 0, 0), pos=(0, -5, 2)), 'torso': (-4, 0, 0), 'chest': (-5, 0, -3.5), 'neck': (2, 0, 0), 'head': (-10, 0, 5), 'jaw': (-7, 0, 0), 'brow_l': dict(pos=(0, -1.3, 0)), 'brow_r': dict(pos=(0, -1.3, 0)), 'tail1': (0, 0, 0), 'tail2': (0, 0, 0)})
m.pose('atlas', {'stick_rope': (-44, 0, 0), 'hips': dict(rot=(19, 0, 0), pos=(0, 2.4, 1)), 'torso': (24, 0, 0), 'chest': (17, 0, -3.5), 'neck': (-10, 0, 0), 'head': (-12, 0, 0), 'jaw': (-24, 0, 0), 'brow_l': dict(pos=(0, .4, 0)), 'brow_r': dict(pos=(0, .4, 0)), 'tail1': (0, 0, 0), 'tail2': (8, 0, 0)})
c.key(0, 'rest').key(.10, 'gather', 'out_quad', only=('torso', 'chest', 'neck', 'head')).key(.24, 'root_in', 'in_cubic').key(.34, 'root_in', 'out_quad', amount=.95).key(.86, 'strain', 'in_out_sine')
c.key(.94, 'root_in', 'in_out_sine', amount=.75).key(1.06, 'atlas', 'in_cubic').key(1.13, 'atlas', 'out_quad', amount=1.09).key(1.2, 'atlas', 'in_out_sine')
rumble = ramp01((0, 0), (.24, .3), (.86, 1), (1.0, 1), (1.12, .35), (1.2, .35))
for b, a, f in (('chest', (.9, 0, 1.6), 15), ('head', (1.4, 0, 2.2), 18), ('hips', (0, 0, .7), 13)):
    c.add(b, lambda t, a=np.array(a), f=f: rumble(t)[:, None] * a * np.stack([np.sin(2 * np.pi * f * t), 0 * t, np.sin(2 * np.pi * f * 1.17 * t + 1)], -1))
lids(c, [(0, 0), (.1, -.4), (.24, .4), (.4, .8), (.86, 1), (1.0, 1), (1.08, -1), (1.2, -.5)])
UL, UR = np.array([-18, 69.5, -3.0]), np.array([18, 70, -3.0])
PUP_L, PUP_R = grip((-.35, .1, -1), (.05, 1, .1)), grip((.35, .1, -1), (-.05, 1, .1))
DL, DR = np.array([-18, 6.5, -20.0]), np.array([19, 6.5, -20.0])
hand(c, 'l', [L0(0), (.12, (-24, 40, -20), grip((-.1, .5, -1), (.1, -1, -.4)), 'w', 'out_quad'), (.24, DL, grip((.1, -1, -.1), (.3, 0, 1)), 'w', 'in_cubic', (-1, .3, .3)), (.86, DL + [0, 1.5, 1], grip((.1, -1, 0), (.3, .1, 1)), 'w', 'smooth', (-1, .3, .3)),
              (.94, DL, grip((.1, -.6, -.7), (.2, .8, -.6)), 'w', 'smooth', (-1, .3, .3)), (1.0, (-23, 34, -21), grip((0, -.1, -1), (.1, 1, 0)), 'w', 'in_quad', (-1, .1, .2)), (1.06, UL, PUP_L, 'w', 'linear', (-1, .1, 0)), (1.2, UL, PUP_L, 'w', 'smooth', (-1, .1, 0))], home=False)
hand(c, 'r', [R0(0), (.12, (24, 48, -16), grip((0, .5, -1), (-.1, -1, -.4)), 'w', 'out_quad'), (.24, DR, grip((-.1, -1, -.1), (-.3, 0, 1)), 'w', 'in_cubic', (1, .3, .3)), (.86, DR + [0, 1.5, 1], grip((-.1, -1, 0), (-.3, .1, 1)), 'w', 'smooth', (1, .3, .3)),
              (.94, DR, grip((-.1, -.6, -.7), (-.2, .8, -.6)), 'w', 'smooth', (1, .3, .3)), (1.0, (23, 34, -21), grip((0, -.1, -1), (-.1, 1, 0)), 'w', 'in_quad', (1, .1, .2)), (1.06, UR, PUP_R, 'w', 'linear', (1, .1, 0)), (1.2, UR, PUP_R, 'w', 'smooth', (1, .1, 0))], home=False)
fingers(c, 'l', [(0, 0, 0), (.12, 88, 14), (.24, 84, 10), (.5, 60, 6), (.94, 50, 6), (1.06, 86, 18), (1.2, 82, 18)])
fingers(c, 'r', [(0, 0, 0), (.12, 24, 14), (.24, 16, 10), (.5, -10, 6), (.94, -16, 6), (1.06, 16, 18), (1.2, 12, 18)])
block_gone(c, .02, None)
tail_rests(c)
plant_legs(c)
c.mark('dig', .24).mark('lift', .95).mark('fire', 1.06)

c = m.clip('ult_loop', 1.2, loop=True)
c.key(0, 'atlas', 'linear')
c.sway('hips', 'y', .5, .6, channel='pos', phase=.1).sway('torso', 'x', 1.6, 1.2).sway('chest', 'z', 2.2, .6, phase=.1).sway('chest', 'x', 1.0, .3, phase=.3).sway('hips', 'z', 1.0, 1.2, phase=.3)
c.sway('head', 'z', 2.5, .15).sway('head', 'x', 1.2, .12).sway('head', 'y', 6, 1.2, phase=.2).sway('jaw', 'x', 1.6, .2, bias=5).sway('tail2', 'y', 5, 1.2).sway('tail3', 'y', 7, 1.2, phase=.12)
lids(c, [(0, -.5), (.2, -.4), (.42, 1), (.62, 1), (.8, -.5), (1.2, -.5)])
q = lambda f, p: (lambda t: np.sin(2 * np.pi * (f * t + p)))
shake_l = lambda t: np.stack([.35 * q(20 / 1.2, 0)(t), .5 * q(15 / 1.2, .2)(t) + .9 * q(2 / 1.2, .1)(t) - .5, 0 * t], -1)
shake_r = lambda t: np.stack([.35 * q(18 / 1.2, .4)(t), .5 * q(16 / 1.2, 0)(t) - .9 * q(2 / 1.2, .1)(t) - .5, 0 * t], -1)
w0 = {s: a for s, a in (('l', UL), ('r', UR))}
hand(c, 'l', path=lambda t: (UL + shake_l(t), np.repeat([PUP_L], len(t), 0)), after='ult', home=False)
hand(c, 'r', path=lambda t: (UR + shake_r(t), np.repeat([PUP_R], len(t), 0)), after='ult', home=False)
fingers(c, 'l', [(0, 82, 18), (1.2, 82, 18)])
fingers(c, 'r', [(0, 12, 18), (1.2, 12, 18)])
c.scale('block_hand', [(0, .01), (1.2, .01)])
tail_rests(c)
plant_legs(c)

c = m.clip('ult_end', 0.75)
m.pose('slam', {'hips': dict(rot=(-13, 0, 0), pos=(0, -5.5, -4)), 'torso': (-19, 0, 0), 'chest': (-22, 0, 0), 'neck': (16, 0, 0), 'head': (24, 0, 0), 'jaw': (-13, 0, 0), 'brow_l': dict(pos=(0, -1, 0)), 'brow_r': dict(pos=(0, -1, 0)), 'tail1': (0, 0, 0), 'tail2': (-3, 0, 0)})
c.key(0, 'atlas').key(.09, 'atlas', 'out_quad', amount=1.12).key(.21, 'slam', 'in_cubic').key(.30, 'slam', 'out_quad', amount=.9).key(.75, 'rest', 'in_out_sine')
lids(c, [(0, -.5), (.09, -1), (.21, 1), (.34, 1), (.55, 0), (.75, 0)])
hand(c, 'l', [(0, UL, PUP_L, 'w', 'smooth', (-1, .1, 0)), (.09, UL + [0, 2, 4], grip((-.2, .7, -.7), (0, .6, -.7)), 'w', 'out_quad', (-1, .1, 0)), (.16, (-20, 46, -30), grip((0, .1, -1), (0, -1, 0)), 'w', 'linear', (-1, .2, .1)),
              (.21, (-17, 4.5, -26), grip((0, -.1, -1), (0, -1, 0)), 'w', 'in_quad', (-1, .5, .3)), (.42, (-17, 4.5, -26), grip((0, -.1, -1), (0, -1, 0)), 'w', 'smooth', (-1, .5, .3)), (.58, LEFT_AT + [0, 4, -5], KNUCKLES, 'w'), L0(.68), L0(.75)], after='ult')
hand(c, 'r', [(0, UR, PUP_R, 'w', 'smooth', (1, .1, 0)), (.09, UR + [0, 2, 4], grip((.2, .7, -.7), (0, .6, -.7)), 'w', 'out_quad', (1, .1, 0)), (.16, (20, 46, -30), grip((0, .1, -1), (0, -1, 0)), 'w', 'linear', (1, .2, .1)),
              (.21, (17, 4.5, -26), grip((0, -.1, -1), (0, -1, 0)), 'w', 'in_quad', (1, .5, .3)), (.40, (17, 4.5, -26), grip((0, -.1, -1), (0, -1, 0)), 'w', 'smooth', (1, .5, .3)), (.52, (18, 12, -20), grip((.1, -.35, -1), (-.1, .9, -.2)), 'w', 'smooth', (1, .1, .4)), R0(.75)], after='ult')
fingers(c, 'l', [(0, 82, 18), (.21, 86, 18), (.42, 78, 14), (.6, 0, 0), (.75, 0, 0)])
fingers(c, 'r', [(0, 12, 18), (.21, 16, 18), (.42, 6, 10), (.75, 0, 0)])
block_gone(c, 0, .50, .07)
c.shake('chest', (2.5, 0, 2), freq=11, start=.21, end=.5)
tail_rests(c)
plant_legs(c)
c.mark('hit', .21)

# =============================================================== grab: a sloth finally does what sloths do
c = m.clip('grab', 1.1, loop=True)
m.pose('hang', {'stick_rope': (-70, 0, 0), 'hips': dict(rot=(56, 0, 0), pos=(0, 9, -7)), 'torso': (14, 0, 0), 'chest': (12, 0, -3.5), 'neck': (-24, 0, 0), 'head': (-24, 0, 0), 'jaw': (-9, 0, 0), 'brow_l': dict(pos=(0, 1.1, 0)), 'brow_r': dict(pos=(0, 1.1, 0))})
c.key(0, 'hang', 'linear')
c.sway('hips', 'x', 8, 1.1).sway('hips', 'z', 6, 1.1, phase=.25).sway('torso', 'x', 4, 1.1, phase=.08).sway('chest', 'z', 4, 1.1, phase=.2).sway('head', 'z', -6, 1.1, phase=.3).sway('head', 'x', -5, 1.1, phase=.2).sway('jaw', 'x', 2, .55)
for s, k in (('l', 0), ('r', .5)):                                                                  # he pedals, slowly and to no effect
    c.sway('thigh_' + s, 'x', 21, 1.1, phase=k + .2, bias=-37).sway('shin_' + s, 'x', 16, 1.1, phase=k + .38, bias=-24).sway('foot_' + s, 'x', 12, 1.1, phase=k + .55, bias=-40)
    c.sway('thigh_' + s, 'z', 3, 1.1, phase=k, bias=7 if s == 'r' else -7)
c.sway('tail1', 'x', 6, 1.1, phase=.2, bias=-16).chain(['tail1', 'tail2', 'tail3', 'tail4'], 'y', 7, 1.1, phase=.1, lag=.12, grow=1.3).sway('tail2', 'x', 6, 1.1, phase=.3, bias=-6)
c.sway('straw1', 'x', 12, .55, bias=10)
lids(c, [(0, -.6), (.5, -.6), (.7, .9), (.8, .9), (1.0, -.6), (1.1, -.6)])
GRAB = np.array([0, 78.5, 4.0])                                                                   # centre of the flying block
hand(c, 'l', [(t, GRAB + [-10.5, -6.5, 0], grip((.12, 1, -.12), (1, -.1, 0)), 'w', 'linear', (-1, -.2, -.1)) for t in (0, 1.1)], home=False)
hand(c, 'r', [(t, GRAB + [10.5, -7.0, 0], grip((-.12, 1, .12), (-1, -.1, 0)), 'w', 'linear', (1, -.2, -.1)) for t in (0, 1.1)], home=False)
fingers(c, 'l', [(0, 66, 6), (1.1, 66, 6)])
fingers(c, 'r', [(0, 0, 6), (1.1, 0, 6)])
c.scale('block_hand', [(0, .01), (1.1, .01)])


# =============================================================== hit: a hill does not flinch, but the furniture on it does
c = m.clip('hit', 0.36)
c.key(0, 'rest').key(.06, {'torso': (7, 6, 0), 'chest': (9, 8, 5), 'neck': (-5, 0, 0), 'head': (-14, 9, 12), 'jaw': (-15, 0, 0), 'brow_l': dict(pos=(0, -1, 0)), 'brow_r': dict(pos=(0, .5, 0))}, 'out_quad').key(.17, {'torso': (-3, -2, 0), 'chest': (-4, -3, -3), 'neck': (2, 0, 0), 'head': (7, -4, -5), 'jaw': (-4, 0, 0)}, 'in_out_quad').key(.36, 'rest', 'in_out_sine')
lids(c, [(0, 0), (.05, 1, 'out_quad'), (.15, 1), (.28, 0), (.36, 0)])
hand(c, 'l', [L0(0), L0(.36)])
hand(c, 'r', [R0(0), (.07, HOLD_AT + [3, 3, 3], grip((-.3, .4, -1), (.2, 1, .35)), 'c', 'out_quad'), (.19, HOLD_AT + [-2, -3, -1], grip((-.1, -.15, -1), (-.3, 1, -.1)), 'c'), R0(.36)])
c.pos('tenant_body', [(0, (0, 0, 0)), (.07, (0, .8, 0), 'out_quad'), (.15, (0, -.3, 2.6)), (.36, (0, 0, 0))])
c.scale('tenant_body', [(0, 1), (.07, (1, 1.3, 1)), (.15, (.8, .4, .7)), (.36, 1)])

# =============================================================== stun: he simply falls asleep standing up. The tenant is the one who worries
c = m.clip('stun', 2.4, loop=True)
DOZE = {'hips': dict(rot=(-3, 0, 0), pos=(0, -2.5, 0)), 'torso': (-6, 0, 0), 'chest': (-8, -2, -5), 'neck': (-9, 0, 0), 'head': (-9, 3, 11), 'jaw': (-6, 0, 0), 'brow_l': dict(pos=(0, -.6, 0)), 'brow_r': dict(pos=(0, .5, 0)), 'tail1': (0, 0, 0)}
m.pose('doze', DOZE)
m.pose('deeper', {**DOZE, 'hips': dict(rot=(-5, 0, 0), pos=(0, -3.8, 0)), 'torso': (-9, 0, 2), 'chest': (-13, -3, -9), 'neck': (-13, 0, 0), 'head': (-19, 4, 17), 'jaw': (-15, 0, 0)})
m.pose('snort', {**DOZE, 'torso': (-2, 0, -1), 'chest': (-3, 0, -2), 'neck': (-2, 0, 0), 'head': (4, -2, 3), 'jaw': (-2, 0, 0), 'brow_l': dict(pos=(0, .6, 0)), 'brow_r': dict(pos=(0, .9, 0))})
c.key(0, 'doze').key(1.45, 'deeper', 'in_out_sine').key(1.62, 'snort', 'out_back').key(1.85, 'snort', 'linear', amount=.94).key(2.4, 'doze', 'in_out_sine')
c.sway('hips', 'z', 1.8, 2.4).sway('chest', 'z', 1.5, 2.4, phase=.15)
lids(c, [(0, 1), (1.55, 1), (1.64, .35, 'out_quad'), (1.8, .5), (2.05, 1), (2.4, 1)])
c.rot('straw1', [(0, (0, 0, 0)), (.5, (16, 0, 0)), (1.0, (-4, 0, 0)), (1.45, (20, 0, 0)), (1.62, (-34, 14, 0), 'out_quad'), (1.95, (12, -6, 0)), (2.4, (0, 0, 0))])
SAG = grip((-.10, -.12, -1), (-.42, 1, -.10))
hand(c, 'l', [L0(0), L0(2.4)])
hand(c, 'r', [(0, HOLD_AT + [2, -6, -1], SAG, 'c'), (1.45, HOLD_AT + [3, -11, -2], grip((-.02, -.30, -1), (-.62, 1, -.30)), 'c', 'in_out_sine'), (1.64, HOLD_AT + [1, 0, 0], grip((-.2, .22, -1), (.1, 1, .2)), 'c', 'out_back'), (2.4, HOLD_AT + [2, -6, -1], SAG, 'c')])
c.pos('tenant_body', [(0, (0, 0, 0)), (.9, (0, 0, .5)), (1.45, (0, 0, 1.4)), (1.62, (0, 1.4, .6), 'out_quad'), (1.78, (0, -.2, 2.4), 'in_quad'), (2.4, (0, 0, 0))])
c.scale('tenant_body', [(0, 1), (1.45, 1), (1.62, (.9, 1.35, .9), 'out_quad'), (1.78, (.9, .5, .75), 'in_quad'), (2.4, 1)])
c.rot('tenant_eye_l', [(0, (0, 0, 0)), (.8, (-34, 0, -16)), (1.45, (-46, 0, -20)), (1.64, (16, 0, 14)), (2.4, (0, 0, 0))])
c.rot('tenant_eye_r', [(0, (0, 0, 0)), (.7, (-30, 0, -20)), (1.45, (-42, 0, -26)), (1.66, (16, 0, -14)), (2.4, (0, 0, 0))])
tail_rests(c)
plant_legs(c)

# =============================================================== death: the hill comes down, but the borrowed block is given back first
c = m.clip('death', 2.4)
m.pose('struck', {'hips': dict(rot=(5, 0, 0), pos=(0, 1.5, 1)), 'torso': (12, 0, 0), 'chest': (12, 5, 5), 'neck': (-6, 0, 0), 'head': (-16, 5, 6), 'jaw': (-20, 0, 0), 'brow_l': dict(pos=(0, .9, 0)), 'brow_r': dict(pos=(0, .9, 0)), 'tail1': (0, 0, 0), 'tail2': (0, 0, 0)})
m.pose('bellyflop', {'hips': dict(rot=(-4, 0, 3), pos=(0, -10.5, -1)), 'torso': (-9, 0, 0), 'chest': (-7, 4, 5), 'neck': (3, 0, 0), 'head': (5, 5, 5), 'jaw': (-13, 0, 0), 'brow_l': dict(pos=(0, -1, 0)), 'brow_r': dict(pos=(0, -1, 0)), 'tail1': (0, 0, 0), 'tail2': (3, 0, 0)})
m.pose('careful', {'hips': dict(rot=(-4, 0, 3), pos=(0, -10.8, -1)), 'torso': (-9, -3, 0), 'chest': (-5, -9, -4), 'neck': (3, -8, 0), 'head': (5, -21, -6), 'jaw': (-2, 0, 0), 'brow_l': dict(pos=(0, .2, 0)), 'brow_r': dict(pos=(0, .7, 0)), 'tail1': (0, 0, 0), 'tail2': (3, 0, 0)})
m.pose('gone', {'hips': dict(rot=(-4, 0, 3), pos=(0, -11.5, -1)), 'torso': (-11, 0, 0), 'chest': (-9, 0, 2), 'neck': (1, -4, 0), 'head': (-1, -9, 13), 'jaw': (-5, 0, 0), 'brow_l': dict(pos=(0, -.7, 0)), 'brow_r': dict(pos=(0, -.5, 0)), 'tail1': (0, 0, 0), 'tail2': (3, 0, 0)})
c.key(0, 'rest').key(.13, 'struck', 'out_cubic').key(.24, 'struck', 'linear', amount=.94).key(.46, 'bellyflop', 'in_cubic').key(.56, 'bellyflop', 'out_quad', amount=.88).key(.68, 'bellyflop', 'in_quad')
c.key(1.0, 'careful', 'in_out_sine').key(1.52, 'careful', 'linear').key(1.72, 'careful', 'in_out_sine', amount=.9).key(2.12, 'gone', 'in_quad').key(2.22, 'gone', 'out_quad', amount=.95).key(2.4, 'gone', 'in_out_sine')
lids(c, [(0, 0), (.1, -1), (.44, -.6), (.5, 1), (.72, .4), (1.0, .2), (1.5, .3), (1.62, .8), (1.8, .5), (2.06, 1), (2.4, 1)])
hand(c, 'l', [L0(0), (.13, LEFT_AT + [-3, 5, -3], KNUCKLES, 'w', 'out_quad'), (.3, LEFT_AT + [-2, 0, -4], KNUCKLES, 'w', 'in_quad'), (.46, (-28, 4, -20), grip((-.25, -.15, -1), (0, -1, .1)), 'w', 'in_quad', (-1, .4, .4)),
              (.56, (-29, 5, -21), grip((-.3, .1, -1), (0, -1, -.1)), 'w', 'out_quad', (-1, .4, .4)), (.68, (-29, 3.8, -21), grip((-.3, -.08, -1), (0, -1, .08)), 'w', 'in_quad', (-1, .4, .4)), (2.4, (-29, 3.8, -21), grip((-.3, -.08, -1), (0, -1, .08)), 'w', 'smooth', (-1, .4, .4))], home=False)
fingers(c, 'l', [(0, 0, 0), (.3, 0, 0), (.46, 84, 14), (.7, 78, 12), (2.4, 78, 12)])
LAY = np.array([27.0, 0, -17.0])                                                                    # where the block goes back
UPR = grip((-.18, 0, -1), (0, 1, 0))
hand(c, 'r', [R0(0), (.13, (25, 53, -2), HOLD, 'w', 'out_cubic'), (.24, (25, 52, -2), HOLD, 'w'), (.46, (25, 30, -9), UPR, 'w', 'in_quad'), (.53, (25, 27.5, -9), UPR, 'w', 'out_quad'), (.68, (25, 31, -9), UPR, 'w'), (1.0, (26, 30, -10), UPR, 'w'),
              (1.46, (26, 5.5, -12), UPR, 'w', 'in_out_quad', (1, .4, .3)), (1.56, (26, 5.0, -12), UPR, 'w', 'smooth', (1, .4, .3)), (1.86, (27, 5.4, 1), grip((.1, -.05, -1), (0, 1, -.1)), 'w', 'in_out_sine', (1, .5, .1)), (2.1, (27, 3.6, 1), grip((.12, -.1, -1), (.2, 1, -.1)), 'w', 'in_quad', (1, .5, .1)),
              (2.4, (27, 3.6, 1), grip((.12, -.1, -1), (.2, 1, -.1)), 'w', 'smooth', (1, .5, .1))], home=False)
fingers(c, 'r', [(0, 0, 0), (1.4, 0, 0), (1.6, 24, 6), (1.86, 0, 2), (2.1, 34, 4), (2.4, 34, 4)])
carry(c, 'block_hand', np.repeat([standing(LAY, 6)('block_hand')], len(grid(c)), 0), ramp01((0, 0), (1.40, 0), (1.56, 1), (2.4, 1)))
c.pos('tenant_body', [(0, (0, 0, 0)), (.12, (0, 0, 0)), (.3, (0, -.2, 2.8)), (1.6, (0, -.2, 2.8)), (1.95, (0, 0, -.4)), (2.4, (0, 0, -.4))])
c.scale('tenant_body', [(0, 1), (.12, 1), (.3, (.8, .3, .6)), (1.6, (.8, .3, .6)), (1.95, (1, 1.12, 1)), (2.4, 1)])
c.rot('tenant_eye_l', [(0, (0, 0, 0)), (1.6, (0, 0, 0)), (2.0, (-6, 0, 16)), (2.35, (-48, 0, 22)), (2.4, (-48, 0, 22))])
c.rot('tenant_eye_r', [(0, (0, 0, 0)), (1.6, (0, 0, 0)), (2.05, (-6, 0, 18)), (2.35, (-44, 0, 26)), (2.4, (-44, 0, 26))])
c.shake('chest', (2, 0, 2.5), freq=9, start=.46, end=.8)
tail_rests(c)
plant_legs(c)
c.mark('thump', .46).mark('laid', 1.48).mark('end', 2.4)

# =============================================================== spawn: that mossy boulder was somebody
c = m.clip('spawn', 1.5)
m.pose('boulder', {'hips': dict(rot=(-9, 0, 0), pos=(0, -9.5, 1)), 'torso': (-14, 0, 0), 'chest': (-22, 0, 0), 'neck': (-24, 0, 0), 'head': (-30, 0, 0), 'jaw': (0, 0, 0), 'brow_l': dict(pos=(0, -1.2, 0)), 'brow_r': dict(pos=(0, -1.2, 0)), 'tail1': (0, 30, 0), 'tail2': (0, 34, 0), 'tail3': (0, 34, 0), 'tail4': (0, 30, 0)})
m.pose('peek', {'hips': dict(rot=(-7, 0, 0), pos=(0, -9, 0)), 'torso': (-10, 0, 0), 'chest': (-14, 0, 0), 'neck': (4, 0, 0), 'head': (13, 8, 9), 'jaw': (0, 0, 0), 'brow_l': dict(pos=(0, 1.1, 0)), 'brow_r': dict(pos=(0, -1.1, 0)), 'tail1': (0, 24, 0), 'tail2': (0, 28, 0), 'tail3': (0, 28, 0), 'tail4': (0, 24, 0)})
m.pose('yawn', {'hips': dict(rot=(17, 0, 0), pos=(0, 2.2, 0)), 'torso': (22, 0, 0), 'chest': (20, 0, -4), 'neck': (-4, 0, 0), 'head': (3, 0, -5), 'jaw': (-44, 0, 0), 'brow_l': dict(pos=(0, 1, 0)), 'brow_r': dict(pos=(0, 1, 0)), 'tail1': (0, 0, 0), 'tail2': (8, 0, 0), 'tail3': (0, 0, 0), 'tail4': (0, 0, 0), 'stick_rope': (-40, 0, 0)})
c.key(0, 'boulder').key(.18, 'boulder', 'linear').key(.36, 'peek', 'out_cubic').key(.50, 'peek', 'linear').key(.58, 'boulder', 'in_out_sine', amount=.42).key(.80, 'yawn', 'in_out_cubic').key(.98, 'yawn', 'out_quad', amount=1.07).key(1.24, {'torso': (-7, 0, 0), 'chest': (-7, 0, -4), 'head': (3, -4, -4), 'neck': (0, 0, 0), 'jaw': (-6, 0, 0)}, 'in_out_cubic').key(1.5, 'rest', 'in_out_sine')
c.shake('hips', (0, 0, 2.2), freq=12, start=.04, end=.34, decay=1).shake('chest', (2, 0, 2.5), freq=14, start=.04, end=.34, decay=1).shake('head', (0, 0, 3), freq=15, start=.76, end=1.02, decay=1)
lids(c, [(0, 1), (.30, 1), (1.5, 1)])
for s, k in (('l', [(0, 1), (.30, 1), (.38, -.7, 'out_quad'), (.52, -.6), (.66, 1), (1.06, 1), (1.22, -.3), (1.5, 0)]), ('r', [(0, 1), (1.10, 1), (1.24, -.3), (1.5, 0)])):          # one eye first
    full = 1.5 if s == 'l' else 1.12
    c.keys.pop(('lid_' + s, 'scale'), None)
    c.scale('lid_' + s, [(a[0], (1, 1 + (full * a[1] if a[1] > 0 else .62 * a[1]), 1), a[2] if len(a) > 2 else 'in_out_sine') for a in k])
CURL_L, CURL_R = np.array([-15, 4.6, -17.0]), np.array([15, 4.6, -18.0])
IN_L, IN_R = grip((.8, -.1, -.6), (0, -1, 0)), grip((-.8, -.1, -.6), (0, -1, 0))
hand(c, 'l', [(0, CURL_L, IN_L, 'w', 'smooth', (-1, .4, .1)), (.56, CURL_L, IN_L, 'w', 'smooth', (-1, .4, .1)), (.70, (-29, 30, -13), grip((-.5, .4, -1), (.4, -1, -.2)), 'w', 'in_quad', (-1, .2, .2)), (.82, (-32, 60, -1), grip((-.6, 1, 0), (.3, .2, -1)), 'w', 'out_quad', (-1, .1, .2)),
              (.98, (-33, 60, 2), grip((-.7, 1, .1), (.3, .2, -1)), 'w', 'smooth', (-1, .1, .2)), (1.12, (-29, 32, -14), grip((-.2, -.5, -1), (.2, -1, .3)), 'w', 'in_quad', (-1, .2, .2)), (1.22, LEFT_AT, KNUCKLES, 'w', 'in_quad'), L0(1.5)])
hand(c, 'r', [(0, CURL_R, IN_R, 'w', 'smooth', (1, .4, .1)), (.56, CURL_R, IN_R, 'w', 'smooth', (1, .4, .1)), (.70, (29, 30, -13), grip((.5, .4, -1), (-.4, -1, -.2)), 'w', 'in_quad', (1, .2, .2)), (.82, (32, 61, -1), grip((.6, 1, 0), (-.3, .2, -1)), 'w', 'out_quad', (1, .1, .2)),
              (.98, (33, 61, 2), grip((.7, 1, .1), (-.3, .2, -1)), 'w', 'smooth', (1, .1, .2)), (1.10, (25, 26, -18), grip((.1, -.7, -1), (-.1, -1, .6)), 'w', 'in_quad', (1, .2, .3)), (1.19, (20, 7, -18), grip((.1, -.45, -1), (-.1, 1, -.4)), 'w', 'in_quad', (1, .2, .5)), R0(1.5, 'out_back')])
fingers(c, 'l', [(0, 84, 0), (.56, 84, 0), (.82, 96, 20), (1.0, 98, 22), (1.16, 20, 4), (1.24, 0, 0), (1.5, 0, 0)])
fingers(c, 'r', [(0, 14, 0), (.56, 14, 0), (.82, 34, 20), (1.0, 36, 22), (1.18, 10, 4), (1.5, 0, 0)])
block_gone(c, 0, 1.17, .08)
tail_rests(c)
plant_legs(c)
c.mark('peek', .36).mark('yawn', .82).mark('dig', 1.18)

# =============================================================== select: he pays his debt back. For about two seconds
T_SEL = 7.4
c = m.clip('select', T_SEL, loop=True)
S_ = {'neck': (0, 0, 0), 'jaw': (0, 0, 0), 'brow_l': dict(pos=(0, 0, 0)), 'brow_r': dict(pos=(0, 0, 0)), 'hips': (0, 0, 0), 'tail1': (0, 0, 0)}
m.pose('s_look', {**S_, 'torso': (1, 0, 0), 'chest': (2, -2, -2), 'neck': (6, -10, 0), 'head': (13, -25, -9), 'brow_r': dict(pos=(0, .7, 0)), 'brow_l': dict(pos=(0, .4, 0))})
m.pose('s_put', {**S_, 'hips': dict(rot=(-4, -2, 0), pos=(0, -3.5, -2)), 'torso': (-9, -6, 0), 'chest': (-8, -11, -10), 'neck': (2, -6, 0), 'head': (-2, -17, -7), 'jaw': (-1, 0, 0), 'brow_l': dict(pos=(0, .2, 0)), 'brow_r': dict(pos=(0, .4, 0))})
m.pose('s_smile', {**S_, 'torso': (3, -2, 0), 'chest': (4, -3, -4), 'neck': (0, -5, 0), 'head': (-5, -14, -8), 'jaw': (-7, 0, 0), 'brow_l': dict(pos=(0, .9, 0)), 'brow_r': dict(pos=(0, .9, 0))})
m.pose('s_left', {**S_, 'torso': (0, 5, 0), 'chest': (-3, 8, -2), 'neck': (0, 14, 0), 'head': (-2, 32, 4), 'brow_l': dict(pos=(0, -.9, 0)), 'brow_r': dict(pos=(0, .4, 0))})
m.pose('s_right', {**S_, 'torso': (0, -4, 0), 'chest': (-4, -7, -4), 'neck': (0, -14, 0), 'head': (-3, -34, -4), 'brow_l': dict(pos=(0, .4, 0)), 'brow_r': dict(pos=(0, -.9, 0))})
m.pose('s_swipe', {**S_, 'hips': dict(rot=(-3, 0, 0), pos=(0, -3, -1)), 'torso': (-9, -5, 0), 'chest': (-9, -8, -11), 'neck': (6, 4, 0), 'head': (14, 14, 2), 'brow_l': dict(pos=(0, -.6, 0)), 'brow_r': dict(pos=(0, -.6, 0))})
m.pose('s_innocent', {**S_, 'torso': (4, 2, 0), 'chest': (6, 4, 4), 'neck': (4, 8, 0), 'head': (13, 22, 10), 'jaw': (-3, 0, 0), 'brow_l': dict(pos=(0, 1.3, 0)), 'brow_r': dict(pos=(0, 1.3, 0))})
c.key(0, 'rest').key(.30, 'rest').key(.78, 's_look', 'in_out_cubic').key(1.25, 's_look', 'linear', amount=.97).key(1.95, 's_put', 'in_out_cubic').key(2.12, 's_put', 'linear')
c.key(2.55, 's_smile', 'in_out_cubic').key(3.35, 's_smile', 'linear', amount=.96).key(3.66, 's_left', 'in_out_cubic').key(4.02, 's_left', 'linear', amount=.97).key(4.38, 's_right', 'in_out_cubic').key(4.72, 's_right', 'linear', amount=.97)
c.key(4.90, 's_swipe', 'in_cubic').key(5.10, 's_innocent', 'out_back').key(6.35, 's_innocent', 'linear', amount=.93).key(7.05, 'rest', 'in_out_cubic').key(T_SEL, 'rest')
c.rot('head', [(0, (0, 0, 0)), (2.72, (0, 0, 0)), (2.88, (-9, 0, 0), 'in_out_quad'), (3.08, (0, 0, 0), 'in_out_quad'), (T_SEL, (0, 0, 0))])
lids(c, [(0, 0), (.4, 0), (.8, -.8), (1.2, -.5), (1.6, 0), (2.1, .3), (2.55, .2), (2.74, 1), (3.12, 1), (3.35, .1), (3.6, .45), (4.72, .45), (4.86, -1, 'out_quad'), (5.05, -1), (5.35, .1), (5.8, .1), (5.98, 1), (6.06, 1), (6.3, .1), (6.8, 0), (T_SEL, 0)])
chew(c, .02, .64)
chew(c, 5.42, 7.28)
hand(c, 'l', [L0(0), L0(T_SEL)])
HOME = np.array([25.0, 0, -21.0])
UPS = grip((-.2, 0, -1), (0, 1, 0))
PAT = grip((-.35, -.12, -1), (0, -1, 0))
hand(c, 'r', [R0(0), R0(1.15), (1.35, HOLD_AT + [1, 2, 0], HOLD, 'c'), (1.90, (25, 5.6, -15.5), UPS, 'w', 'in_out_cubic', (1, .3, .4)), (2.02, (25, 4.6, -15), UPS, 'w', 'smooth', (1, .3, .4)), (2.22, (30, 6, -4), grip((.1, -.1, -1), (-.2, 1, 0)), 'w', 'in_quad', (1, .3, .3)),
              (2.46, (31, 27, -8), grip((-.2, .3, -1), (-.3, -1, -.3)), 'w', 'smooth', (1, .1, .3)), (2.60, (26, 21.5, -13), PAT, 'w', 'in_quad', (1, .2, .3)), (2.74, (27, 25.5, -12), PAT, 'w', 'out_quad', (1, .2, .3)), (2.88, (26, 21.5, -13), PAT, 'w', 'in_quad', (1, .2, .3)), (3.02, (27, 24.5, -12), PAT, 'w', 'out_quad', (1, .2, .3)),
              (3.40, (28, 6.5, -3), grip((.2, -1, -.05), (-.3, 0, 1)), 'w', 'in_out_sine', (1, .3, .5)), (4.70, (28, 6.5, -4), grip((.2, -1, -.05), (-.3, 0, 1)), 'w', 'smooth', (1, .3, .5)), (4.80, (29, 4.6, -5), grip((-.1, 0, -1), (-.1, 1, 0)), 'w', 'in_quad', (1, .3, .3)), (4.88, (25, 4.6, -15), UPS, 'w', 'in_quad', (1, .3, .4)),
              (5.10, HOLD_AT + [1, 4.5, 1], HOLD, 'c', 'out_cubic'), (5.30, HOLD_AT + [0, -1, 0], HOLD, 'c'), R0(5.5), R0(T_SEL)])
fingers(c, 'r', [(0, 0, 0), (1.8, 0, 0), (2.02, 26, 4), (2.2, 10, 4), (2.46, 36, 12), (2.60, 24, 8), (2.74, 34, 12), (2.88, 24, 8), (3.02, 34, 12), (3.4, -16, 0), (4.7, -16, 0), (4.8, 26, 6), (4.88, 26, 6), (5.0, 0, 0), (T_SEL, 0, 0)])
carry(c, 'block_hand', np.repeat([standing(HOME, 8)('block_hand')], len(grid(c)), 0), ramp01((0, 0), (1.84, 0), (1.98, 1), (4.86, 1), (4.93, 0), (T_SEL, 0)))
c.scale('block_hand', [(0, 1), (1.93, 1), (2.0, (1.06, .90, 1.06), 'out_quad'), (2.14, 1), (2.58, 1), (2.63, (1.05, .93, 1.05), 'out_quad'), (2.74, 1), (2.86, 1), (2.91, (1.05, .93, 1.05), 'out_quad'), (3.02, 1), (4.88, 1), (4.97, (.92, 1.16, .92), 'out_quad'), (5.12, (1.05, .92, 1.05)), (5.3, 1), (T_SEL, 1)])
# the ledger: the first peg is out, clicks home when the ground is back, and has to come out again
c.pos('peg1', [(0, (0, 3, 0)), (2.06, (0, 3, 0), 'linear'), (2.13, (0, -.2, 0), 'in_quad'), (2.2, (0, .15, 0)), (2.26, (0, 0, 0)), (4.93, (0, 0, 0), 'linear'), (5.0, (0, 3.9, 0), 'out_quad'), (5.1, (0, 2.6, 0)), (5.2, (0, 3, 0)), (T_SEL, (0, 3, 0))])
c.rot('yoke_l', [(0, (0, 0, 0)), (2.12, (0, 0, 0)), (2.16, (0, 0, 3), 'out_quad'), (2.3, (0, 0, 0)), (4.94, (0, 0, 0)), (4.99, (0, 0, -4), 'out_quad'), (5.14, (0, 0, 0)), (T_SEL, (0, 0, 0))])
# the tenant goes home, says goodbye, and is borrowed again
c.pos('tenant_body', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.5, (0, -.1, 2.0)), (2.1, (0, -.1, 2.0)), (2.35, (0, 0, -.6)), (2.60, (0, -.3, .5), 'in_quad'), (2.74, (0, 0, 0)), (2.88, (0, -.3, .5), 'in_quad'), (3.0, (0, 0, -.6)), (4.88, (0, 0, -.6)), (4.98, (0, 1.6, 0), 'out_quad'), (5.5, (0, .8, 0)), (5.7, (0, 0, -.3)), (6.9, (0, 0, 0)), (T_SEL, (0, 0, 0))])
c.scale('tenant_body', [(0, 1), (1.2, 1), (1.5, (.85, .5, .7)), (2.1, (.85, .5, .7)), (2.35, 1), (4.88, 1), (4.98, (.85, 1.6, .85), 'out_quad'), (5.5, (.9, 1.4, .9)), (5.75, 1), (T_SEL, 1)])
for s, k in (('l', 1), ('r', -1)):
    c.rot('tenant_eye_' + s, [(0, (0, 0, 0)), (.6, (0, 0, 0)), (.95, (-26, 0, 26)), (1.3, (-26, 0, 26)), (1.5, (0, 0, 0)), (2.4, (14, 0, 22)), (3.1, (14, 0, 22)), (3.5, (0, 0, 14 * k)), (4.1, (0, 0, -8 * k)), (4.88, (0, 0, 0)), (4.98, (30, 0, 26 * k), 'out_quad'), (5.5, (26, 0, 24 * k)), (5.8, (-34, 0, 30)), (6.5, (-34, 0, 30)), (7.0, (0, 0, 0)), (T_SEL, (0, 0, 0))])
c.rot('tail3', [(0, (0, 0, 0)), (2.5, (0, 0, 0)), (2.8, (5, 12, 0)), (3.2, (5, -12, 0)), (3.5, (0, 0, 0)), (5.5, (0, 0, 0)), (5.9, (0, 16, 0)), (6.4, (0, -10, 0)), (6.9, (0, 0, 0)), (T_SEL, (0, 0, 0))])
tail_rests(c)
plant_legs(c)
c.mark('put', 1.96).mark('click', 2.12).mark('pat', 2.60).mark('pat', 2.88).mark('snatch', 4.90).mark('pop', 4.97)

# =============================================================== victory: the seal act
T_VIC = 4.0
c = m.clip('victory', T_VIC, loop=True)
m.pose('v_dip', {'hips': dict(rot=(-3, 0, 0), pos=(0, -4, 0)), 'torso': (-7, 0, 0), 'chest': (-7, -3, -5), 'neck': (4, 0, 0), 'head': (12, -10, -5), 'jaw': (0, 0, 0), 'brow_l': dict(pos=(0, .6, 0)), 'brow_r': dict(pos=(0, .6, 0)), 'tail1': (0, 0, 0), 'tail2': (0, 0, 0), 'stick_rope': (0, 0, 0)})
m.pose('v_seal', {'hips': dict(rot=(15, 0, 0), pos=(0, 1.8, 0)), 'torso': (20, 0, 0), 'chest': (17, 0, -3.5), 'neck': (12, 0, 0), 'head': (24, 0, 2), 'jaw': (-3, 0, 0), 'brow_l': dict(pos=(0, 1, 0)), 'brow_r': dict(pos=(0, 1, 0)), 'tail1': (0, 0, 0), 'tail2': (10, 0, 0), 'stick_rope': (-40, 0, 0)})
c.key(0, 'rest').key(.24, 'v_dip', 'in_out_sine').key(.52, 'v_seal', 'out_cubic').key(.86, 'v_seal', 'linear', amount=.97).key(.95, 'v_seal', 'out_quad', amount=.86).key(1.15, 'v_seal', 'in_out_sine')
c.key(2.62, 'v_seal', 'linear').key(2.80, 'v_seal', 'in_out_sine', amount=.78).key(2.94, 'v_seal', 'out_cubic', amount=1.1).key(3.35, 'v_dip', 'in_out_cubic', amount=.8).key(4.0, 'rest', 'in_out_sine')
teeter = ramp01((0, 0), (.95, 0), (1.25, 1), (2.45, 1), (2.75, 0), (4.0, 0))
for b, ax, a, f, p in (('hips', 2, 5, .8, 0), ('torso', 2, -4, .8, .06), ('chest', 2, 7, .8, .14), ('head', 2, -9, .8, .20), ('head', 1, 7, .8, .3), ('chest', 0, 3, 1.6, .1), ('hips', 1, 4, .8, .2)):
    e = np.eye(3)[ax] * a
    c.add(b, lambda t, e=e, f=f, p=p: (teeter(t) * np.sin(2 * np.pi * (f * (t - .95) + p)))[:, None] * e)
lids(c, [(0, 0), (.24, -.5), (.6, -.9), (.92, -.9), (.97, 1, 'out_quad'), (1.15, .2), (1.5, .75), (2.5, .75), (2.8, -.9), (3.3, -.6), (3.6, .9), (3.75, .9), (4.0, 0)])
hand(c, 'l', [L0(0), L0(.22), (.52, (-31, 33, -13), grip((-.8, -.1, -.7), (0, -1, 0)), 'w', 'out_quad', (-1, .2, .2)), (1.0, (-36, 40, -8), grip((-1, .3, -.3), (0, -1, 0)), 'w', 'smooth', (-1, 0, .2)), (1.55, (-35, 34, -8), grip((-1, .1, -.3), (0, -1, 0)), 'w', 'in_out_sine', (-1, 0, .2)),
              (2.15, (-35, 42, -8), grip((-1, .4, -.3), (0, -1, 0)), 'w', 'in_out_sine', (-1, 0, .2)), (2.75, (-36, 34, -8), grip((-1, .1, -.3), (0, -1, 0)), 'w', 'in_out_sine', (-1, 0, .2)), (3.0, (-33, 30, -14), grip((-.7, -.1, -.7), (0, -1, 0)), 'w', 'smooth', (-1, .2, .2)), (3.34, LEFT_AT, KNUCKLES, 'w', 'in_quad'), L0(3.5), L0(4.0)])
hand(c, 'r', [R0(0), (.24, HOLD_AT + [1, -9, -2], HOLD, 'c', 'in_out_sine'), (.44, HOLD_AT + [1, 8, -4], HOLD, 'c', 'out_quad'), (.62, (33, 50, -8), grip((.6, .4, -.7), (-.4, 1, 0)), 'w', 'smooth', (1, 0, .2)), (1.0, (36, 40, -8), grip((1, .3, -.3), (0, -1, 0)), 'w', 'smooth', (1, 0, .2)), (1.55, (35, 43, -8), grip((1, .4, -.3), (0, -1, 0)), 'w', 'in_out_sine', (1, 0, .2)),
              (2.15, (35, 34, -8), grip((1, .1, -.3), (0, -1, 0)), 'w', 'in_out_sine', (1, 0, .2)), (2.70, (35, 38, -9), grip((.8, .1, -.5), (-.3, 1, 0)), 'w', 'in_out_sine', (1, 0, .2)), (3.1, HOLD_AT + [1, 5, -1], HOLD, 'c'), (3.24, HOLD_AT + [0, 3, -1], HOLD, 'c'), (3.42, HOLD_AT + [1, -7, -2], HOLD, 'c', 'out_quad'), R0(4.0)])
fingers(c, 'l', [(0, 0, 0), (.22, 0, 0), (.5, 84, 18), (2.9, 88, 20), (3.3, 0, 0), (4.0, 0, 0)])
fingers(c, 'r', [(0, 0, 0), (.4, 0, 0), (.6, 24, 16), (2.6, 24, 20), (3.1, 10, 10), (3.28, 0, 0), (4.0, 0, 0)])
ts = grid(c)
own = c._world('block_hand', ts)
piv = np.array(m['block_hand'].pivot)
foot_ = np.einsum('nij,j->ni', own[:, :3, :3], piv) + own[:, :3, 3]                                  # where the palm is
NOSE = c._world('head', ts)
tip = np.einsum('nij,j->ni', NOSE[:, :3, :3], np.array([0, 29.2, -29.0])) + NOSE[:, :3, 3]
T0_, T1_, T2_, T3_ = .44, .92, 2.90, 3.24
i0, i1, i2, i3 = (int(np.argmin(np.abs(ts - t))) for t in (T0_, T1_, T2_, T3_))
P_, Y_ = foot_.copy(), np.zeros((len(ts), 3))
for i, t in enumerate(ts):
    if i0 <= i <= i1:
        x = (i - i0) / (i1 - i0)
        P_[i] = foot_[i0] * (1 - x) + tip[i1] * x + np.array([0, 4 * 17 * x * (1 - x), 0])
        Y_[i] = (0, 360 * x, 0)
    elif i1 < i <= i2:
        P_[i] = tip[i]
        s_ = teeter(np.array([t]))[0]
        Y_[i] = (4 * s_ * np.sin(2 * np.pi * 1.6 * (t - .9)), 360 + 40 * s_ * np.sin(2 * np.pi * .4 * (t - 1.25)), 11 * s_ * np.sin(2 * np.pi * (.8 * (t - .95) + .32)))
    elif i2 < i <= i3:
        x = (i - i2) / (i3 - i2)
        P_[i] = tip[i2] * (1 - x) + foot_[i3] * x + np.array([0, 4 * 13 * x * (1 - x), 0])
        Y_[i] = (0, 360 - 360 * x, 0)
W = np.stack([standing(p, y[1], (y[0], y[2]))('block_hand') for p, y in zip(P_, Y_)])
carry(c, 'block_hand', W, ramp01((0, 0), (T0_ - .001, 0), (T0_ + .02, 1), (T3_ - .02, 1), (T3_ + .001, 0), (4.0, 0)))
c.scale('block_hand', [(0, 1), (.40, 1), (.50, (.93, 1.12, .93), 'out_quad'), (.92, 1), (.97, (1.1, .84, 1.1), 'out_quad'), (1.1, (.97, 1.04, .97)), (1.2, 1), (2.90, 1), (2.98, (.94, 1.1, .94)), (3.22, 1), (3.28, (1.08, .88, 1.08), 'out_quad'), (3.42, 1), (4.0, 1)])
for s, k in (('l', 1), ('r', -1)):                                                                 # it is quite a ride up there
    c.rot('tenant_eye_' + s, [(0, (0, 0, 0)), (.44, (0, 0, 0)), (.6, (-40, 0, 10 * k)), (.92, (30, 0, 10 * k)), (1.2, (0, 0, 16 * k)), (1.6, (0, 0, 24)), (2.2, (0, 0, -24)), (2.8, (0, 0, 16 * k)), (3.0, (-40, 0, 10 * k)), (3.3, (26, 0, 10 * k)), (3.7, (0, 0, 0)), (4.0, (0, 0, 0))])
c.scale('tenant_body', [(0, 1), (.44, 1), (.6, (.9, 1.35, .9)), (.94, (1.1, .6, 1.1)), (1.15, 1), (2.9, 1), (3.05, (.9, 1.35, .9)), (3.28, (1.1, .6, 1.1)), (3.5, 1), (4.0, 1)])
c.sway('tail3', 'y', 12, 4.0 / 5).sway('tail4', 'y', 15, 4.0 / 5, phase=.12)
tail_rests(c)
plant_legs(c)
c.mark('toss', T0_).mark('nose', T1_).mark('flip', T2_).mark('catch', T3_)

# =============================================================== emote: "zaraz oddam". Which block? This block? What block
INDEX = 1                                                        # the claw next to his head; the middle one alone would be rude
c = m.clip('emote', 2.8)
m.pose('e_up', {'hips': dict(rot=(8, 0, 0), pos=(0, 0, 2)), 'torso': (13, 5, 0), 'chest': (13, 9, 0), 'neck': (-6, -4, 0), 'head': (-14, -5, 7), 'jaw': (-6, 0, 0), 'brow_l': dict(pos=(0, 1, 0)), 'brow_r': dict(pos=(0, 1, 0)), 'tail1': (0, 0, 0), 'tail2': (0, 0, 0), 'stick_rope': (-18, 0, 0)})
c.key(0, 'rest').key(.16, {'torso': (-4, 0, 0), 'chest': (-4, 0, -5), 'head': (4, -10, -4)}, 'in_out_quad').key(.52, 'e_up', 'out_cubic').key(2.10, 'e_up', 'linear').key(2.8, 'rest', 'in_out_cubic')
no = ramp01((0, 0), (.5, 0), (.7, 1), (1.65, 1), (1.85, 0), (2.8, 0))
c.add('head', lambda t: (no(t) * np.sin(2 * np.pi * (t - .62) / .58))[:, None] * np.array([0, 13, -5]))
c.rot('head', [(0, (0, 0, 0)), (1.78, (0, 0, 0)), (1.96, (-13, 0, -4), 'in_out_quad'), (2.16, (3, 0, 0), 'in_out_quad'), (2.4, (0, 0, 0)), (2.8, (0, 0, 0))])
lids(c, [(0, 0), (.2, .3), (.5, -.3), (.9, .35), (1.6, .35), (1.84, 1), (2.12, 1), (2.35, 0), (2.8, 0)])
WAG = [(.52, -.1), (.74, .55), (1.03, -.55), (1.32, .55), (1.61, -.45), (1.85, 0), (2.12, 0)]
hand(c, 'l', [L0(0), L0(.12), (.34, (-29, 28, -20), grip((-.1, .2, -1), (.4, -1, 0)), 'w', 'in_out_quad', (-1, -.3, .2))]
     + [(t, (-23.5 + 2.5 * w, 39 - abs(w) * 1.5, -21), grip((w, 1, -.12), (.15, 0, -1)), 'w', 'in_out_sine', (-1, -.6, .1)) for t, w in WAG]
     + [(2.42, (-28, 20, -17), grip((-.2, -.6, -1), (.3, -1, .4)), 'w', 'in_out_quad', (-1, 0, .3)), L0(2.62, 'in_quad'), L0(2.8)])
for i in (1, 2, 3):
    p_ = 90 if i == INDEX else 2
    c.rot('claw_l%d' % i, [(0, (0, 0, 0)), (.16, (0, 0, 0)), (.5, (p_, 0, 0), 'out_quad'), (2.1, (p_, 0, 0)), (2.45, (0, 0, 0)), (2.8, (0, 0, 0))])
    c.rot('clawtip_l%d' % i, [(0, (0, 0, 0)), (.16, (0, 0, 0)), (.5, (24 if i == INDEX else -10, 0, 0), 'out_quad'), (2.1, (24 if i == INDEX else -10, 0, 0)), (2.45, (0, 0, 0)), (2.8, (0, 0, 0))])
BEHIND = grip((.1, .1, -1), (0, 1, .1))
hand(c, 'r', [R0(0), (.12, HOLD_AT + [2, 1, 2], HOLD, 'c'), (.42, (31, 27, 4), BEHIND, 'w', 'in_out_quad', (1, .1, -.1)), (.56, (29, 21, 15), BEHIND, 'w', 'out_quad', (1, .3, .2)), (2.12, (29, 21, 15), BEHIND, 'w', 'smooth', (1, .3, .2)), (2.38, (31, 30, 3), BEHIND, 'w', 'in_quad', (1, .1, -.1)), (2.62, HOLD_AT + [0, 2, 0], HOLD, 'c', 'out_quad'), R0(2.8)])
c.pos('tenant_body', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.8, (0, .4, -1.2)), (2.1, (0, .4, -1.2)), (2.4, (0, 0, 0)), (2.8, (0, 0, 0))])
c.scale('tenant_body', [(0, 1), (.5, 1), (.8, (.9, 1.4, .9)), (2.1, (.9, 1.4, .9)), (2.4, 1), (2.8, 1)])
for s, k in (('l', 1), ('r', -1)):
    c.rot('tenant_eye_' + s, [(0, (0, 0, 0)), (.7, (0, 0, 20)), (1.03, (0, 0, -20)), (1.32, (0, 0, 20)), (1.6, (0, 0, -14)), (1.95, (0, 0, 10 * k)), (2.8, (0, 0, 0))])
tail_rests(c)
plant_legs(c)
c.mark('wag', .74).mark('wag', 1.32).mark('nod', 1.96)
m.save()
