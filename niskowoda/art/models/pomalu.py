"""Pomalu: a giant marine sloth who borrows the ground and always gives it back.

A hill on three limbs with a cube above it. The left knuckles carry the weight, the right paw carries somebody's floor.
Sections: palette, body, arms, head, back (yoke, pegs, sponge), tally stick, fronds, rig, hand IK, clips.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
import numpy as np

m = Model('pomalu', stride=3.1)

# =============================================================== palette: olive grey, ivory, wet brown; sponge as the accent
OLIVE = ramp('#6f7152', dark=0.27, light=0.17, shift=30)
WRACK = ramp('#7f7d3f', dark=0.28, light=0.19, shift=30)
DEEP = ramp('#5a5a3e', dark=0.22, light=0.15, shift=30)
IVORY = ramp('#dccba4', dark=0.32, light=0.11, cool=20, shift=18, sat_dark=1.25, tint=0.08)
CLAW = ramp('#e8dcbc', dark=0.40, light=0.08, cool=20, shift=20, sat_dark=1.3, tint=0.08)
BROWN = ramp('#5b4034', dark=0.20, light=0.20, cool=330, shift=16)
WOOD = ramp('#9c8264', dark=0.30, light=0.15, cool=330, shift=18)
PALEWOOD = ramp('#d8bd8c', dark=0.28, light=0.12, cool=20)
SPONGE = ramp('#d79a45', dark=0.28, light=0.16, cool=10, shift=22)
GRASS = ramp('#79a95c', dark=0.26, light=0.17)
SAND = ramp('#c9ab7c', dark=0.28, light=0.13, cool=350, shift=18)
MUD = ramp('#6a4b3b', dark=0.24, light=0.16, cool=320, shift=16)
INK = '#241a1e'

fur = mat.fur(OLIVE, second=DEEP, second_share=.16, clump=(4, 6), density=.38, detail=.8)
fur_dark = mat.fur(DEEP, clump=(4, 6), density=.35, detail=.7, level=.48)
face = mat.fur(IVORY, clump=(3, 4), density=.22, detail=.5, level=.66, ao=.75)
skin = mat.shell(BROWN, gloss=.5, level=.5)
claw = mat.bone(CLAW, level=.70, cracks=.5)
wood = mat.driftwood(WOOD, level=.6)
rope = mat.rope('#a98f62', level=.55)

# =============================================================== body: a hill, high at the shoulders, low at the tail
root = m.bone('root')
hips = root.bone('hips', (0, 18, 9))
hips.soft((-10.5, 9, 4), (21, 15, 15), fur, r=1.5, axes='xz', rot=(16, 0, 0))
hips.cube((-9, 8, 5), (18, 5, 11), fur_dark)
torso = hips.bone('torso', (0, 19, 8))
torso.box((0, 26, 3), (23, 17, 19), fur, rot=(30, 0, 0))
torso.box((0, 21, -2), (17, 12, 14), fur_dark, rot=(24, 0, 0))
chest = torso.bone('chest', (0, 30, 1))
chest.box((0, 34, -3), (25, 15, 14), fur, rot=(12, 0, 0))
chest.box((0, 40.2, 0), (18, 8, 13), fur, rot=(8, 0, 3))
chest.box((0, 28.5, -8.5), (17, 13, 7), fur_dark, rot=(-12, 0, 0))

# =============================================================== arms: built hanging straight down, then folded by the IK below
UP, LO, HA = 17.0, 16.0, 5.5                      # upper arm, forearm, wrist to knuckles
SH = np.array([12.5, 34.0, -4.0])                 # right shoulder
sx, sy, sz = -SH[0], SH[1], SH[2]
arm = chest.bone('arm_l', (sx, sy, sz))
arm.box((sx, sy - .5, sz), (11, 11, 11), fur, rot=(0, 0, 8))
arm.box((sx, sy - 10, sz), (8.5, 15, 8.5), fur)
fore = arm.bone('fore_l', (sx, sy - UP, sz))
fore.box((sx, sy - UP - 5.5, sz), (9.5, 13, 9.5), fur)
fore.box((sx, sy - UP - 13, sz), (7, 8, 7), skin)
hand = fore.bone('hand_l', (sx, sy - UP - LO, sz))
wy = sy - UP - LO
hand.box((sx, wy - 2.2, sz), (9, 6.5, 6.5), skin)
for i, dx in enumerate((-3, 0, 3)):
    k = hand.bone('claw_l%d' % (i + 1), (sx + dx, wy - HA + .8, sz), (0, 0, -dx * 2.5))
    k.cube((sx + dx - 1.25, wy - HA - 4.2, sz - 1.5), (2.5, 5.5, 3), claw)
    q = k.bone('clawtip_l%d' % (i + 1), (sx + dx, wy - HA - 3.6, sz), (-28, 0, 0))
    q.cube((sx + dx - 1, wy - HA - 7.6, sz - 1.25), (2, 4.2, 2.5), claw)
    q.cube((sx + dx - .5, wy - HA - 10.4, sz - .6), (1, 3.4, 1.5), claw, rot=(-16, 0, 0), pivot=(sx + dx, wy - HA - 7.4, sz))
m.mirror('arm_l')
hand_r = m['hand_r']
block = hand_r.bone('block_hand', (SH[0], wy - 2.6, sz + 3.0), (90, 0, 0))
clod = block.bone('clod_hand')
cx, cy, cz = SH[0], wy - 2.6, sz + 3.0
clod.box((cx, cy + 7, cz), (14, 14, 14), mat.mud(MUD))

# =============================================================== hind legs
leg = hips.bone('thigh_l', (-8.5, 20, 9))
leg.limb((-8.5, 21, 9), (-10, 10, 2.5), (9, 10), fur, grow=1)
shin = leg.bone('shin_l', (-10, 10, 2.5))
shin.limb((-10, 11, 2.5), (-10, 2.5, 8), (7, 7), fur_dark, grow=.8)
foot = shin.bone('foot_l', (-10, 3, 8), (0, -8, 0))
foot.cube((-14, 0, -1), (8, 4, 12), skin)
m.foot('foot_l', (-10, 0, 5))
m.mirror('thigh_l')

# =============================================================== tail
tail = hips.chain('tail', 4, (0, 13, 17), lambda i: ((12, 10, 7), (9.5, 8, 7), (7, 6, 7), (4.5, 4, 7))[i], fur, axis='z',
                  curve=lambda i: ((24, 0, 0), (2, 5, 0), (-14, 7, 0), (-10, 8, 0))[i], overlap=1.5)

# =============================================================== head
neck = chest.bone('neck', (0, 33, -7))
neck.limb((0, 34, -5), (0, 31, -14), (13, 12), fur, grow=.5)
head = neck.bone('head', (0, 31.5, -12), (-4, 0, 0))
head.soft((-7, 25, -22), (14, 12, 11), fur, r=1, axes='xyz')
head.cube((-6, 24.5, -23), (12, 10, 2), face)
head.cube((-4.5, 23.5, -28.5), (9, 6, 7), face)
head.cube((-3, 27.6, -29.5), (6, 3, 3), skin)
jaw = head.bone('jaw', (0, 25, -19))
jaw.cube((-4, 21.6, -27.4), (8, 2.4, 9), face)

# =============================================================== yoke and pegs
for j, (nm, x, rz) in enumerate((('yoke_l', -8, 17), ('yoke_m', 0, 0), ('yoke_r', 8, -17))):
    y = chest.bone(nm, (x, 43.5, 3), (18, 0, rz))
    y.cube((x - 4.5, 43, .5), (9, 2, 5), wood)
    for k in (0, 1):
        p = y.bone('peg%d' % (j * 2 + k + 1), (x - 2 + 4 * k, 44, 3))
        p.cube((x - 3 + 4 * k, 41.5, 2), (2, 7, 2), wood)


# =============================================================== hand IK (arms are animated by where the hands go)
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


def frame(fingers, palm):
    """World rotation of a hand whose fingers point along `fingers` and whose palm looks along `palm`."""
    Y = -unit(fingers)
    Z = np.asarray(palm, float)
    Z = unit(Z - Y * (Z @ Y))
    return np.stack([np.cross(Y, Z), Y, Z], 1)


def solve_arm(M, side, wrist, R_hand, pole, ref):
    """M = world matrix of the chest. pole = direction the elbow points. ref = (arm, fore, hand) total angles nearby."""
    k = 1 if side == 'r' else -1
    S = (M @ np.append(SH * [k, 1, 1], 1))[:3]
    d = np.asarray(wrist, float) - S
    L = np.linalg.norm(d)
    l = np.clip(L, 6.0, (UP + LO) * .995)
    d = d / max(L, 1e-6)
    ca = (UP ** 2 + l ** 2 - LO ** 2) / (2 * UP * l)
    p = np.asarray(pole, float)
    p = unit(p - d * (p @ d))
    E = S + UP * (d * ca + p * np.sqrt(max(1 - ca * ca, 0)))
    W = S + d * l
    Y = (S - E) / UP
    f = (W - E) / LO
    Z = f - Y * (f @ Y)
    Z = -unit(Z) if np.linalg.norm(Z) > 1e-4 else unit(np.cross(Y, [1, 0, 0]))
    R = np.stack([np.cross(Y, Z), Y, Z], 1)
    bend = np.degrees(np.arccos(np.clip(-f @ Y, -1, 1)))
    a = euler_near(M[:3, :3].T @ R, ref[0])
    Rf = R @ euler_mat((bend, 0, 0))
    h = euler_near(Rf.T @ R_hand, ref[2])
    return a, np.array([bend, 0, 0]), h, L - l


from nk.geom import rot3 as euler_mat
KNUCKLES = frame((.05, -1, -.05), (.25, 0, 1))              # left fist on the ground
HOLD_AT, HOLD = np.array([20.5, 43.0, -4.5]), frame((-.12, .10, -1), (-.10, 1, .08))
bind = dict(l=solve_arm(np.eye(4), 'l', (-16.5, 5.4, -11), KNUCKLES, (-1, .1, .35), ((-20, 0, 0), 0, (0, 0, 0))),
            r=solve_arm(np.eye(4), 'r', HOLD_AT, HOLD, (1, -.55, -.35), ((60, 0, 30), 0, (0, 0, 0))))
for s in 'lr':
    for b, r in zip(('arm_', 'fore_', 'hand_'), bind[s]):
        m[b + s].rot = tuple(np.round(r, 3))
    print(s, [np.round(x, 1).tolist() for x in bind[s][:3]], 'miss %.2f' % bind[s][3])
for i in (1, 2, 3):
    m['claw_l%d' % i].rot = (-78 - 6 * i, 0, m['claw_l%d' % i].rot[2])
    m['claw_r%d' % i].rot = (-14, 0, m['claw_r%d' % i].rot[2])
    m['clawtip_r%d' % i].rot = (-62, 0, 0)

m.foot('hand_l', (sx, wy - HA, sz))
m.socket('head', 'head', (0, 31, -18))
m.socket('chest', 'chest', (0, 31, -8))
m.socket('overhead', 'root', (0, 70, -4))
m.socket('feet', 'root', (0, 0, 0))
m.socket('muzzle', 'block_hand', (cx, cy + 7, cz))
c = m.clip('idle', 4.0, loop=True)
c.sway('chest', 'x', 1, 4)
m.save()
