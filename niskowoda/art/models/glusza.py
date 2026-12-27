"""Glusza: a drowned bell that grew legs out of hunger."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glusza_lib import *

m = Model('glusza', stride=2.6)
root = m.bone('root')

# ---------------------------------------------------------------- hips and spine: a thin S behind the bell
hips = root.bone('hips', (0, 21, 5))
hips.cube((-2.5, 19.4, 3), (5, 3, 4), wet)
for s in (-1, 1):
    hips.cube((s * 2.4 - 1, 19.6, 2.6), (2, 4, 3), bone, rot=(-14, 0, -24 * s))
spine = hips.bone('spine', (0, 22, 5.5))
spine.limb((0, 28.6, 8), (0, 21.6, 5), (1.8, 1.8), wet)
for y, z, r in ((23.6, 5.9, -20), (26.2, 7.0, -20)):
    spine.box((0, y, z), (3, 1.6, 2.6), bone, rot=(r + 40, 0, 0))
    spine.box((0, y + .1, z + 2.0), (1, 1, 2.4), bone, rot=(35, 0, 0))
chest = spine.bone('chest', (0, 28.5, 8))
chest.limb((0, 33, 8.4), (0, 28, 7.6), (2.2, 2.2), wet)
chest.cube((-4, 30, 6.6), (8, 2.4, 3), wet)
for s in (-1, 1):
    chest.cube((s * 2.7 - 1.5, 28.6, 9.0), (3, 4.4, 1), bone, rot=(-12, -10 * s, 14 * s))
neck = chest.bone('neck', (0, 32.5, 8.4))
neck.limb((0, 36, 6.4), (0, 32.4, 8.4), (2, 2), wet)

# ---------------------------------------------------------------- the bell
bell = neck.bone('bell', (0, 35, 7), (42, 0, 9))
O = (0, 23, 0)
parts = bell_body(bell, O)
bell.cube((-5.5, 41.6, -1.5), (13, 3, 3), timber, rot=(0, 8, 5))
for phi, L in ((180, 4.5), (150, 3.6), (212, 3.8), (118, 3), (243, 3), (0, 3.4), (32, 3), (-34, 3.6), (75, 2.6)):
    fang(bell, O, phi, 7.8, 1.6, L, 1.7, 38, tooth, tip=True)
inner = bell.bone('teeth_in', (0, 27, 0))
for i in range(8):
    fang(inner, O, 45 * i + 20, 6.9, 5.4, 2.6, 1.3, 66, tooth_in, tip=False)
sock = bell.bone('eye_base', (0, 30, 2.2), (-46, 0, 0))
eye = sock.bone('eye', (0, 30, 2.2))
eye.cube((-2.5, 27.5, 0.6), (5, 5, 2), mat.flat(EYE_W, glow=1))

# tongue
t = bell.chain('tongue', 6, (0, 28.5, 4.6), lambda i: (2.6 - .2 * i, 1.5, 3.4), flesh, axis='-y', first=(-58, 0, -6), curve=lambda i: [(0, 0, 0), (16, 0, 0), (8, 0, 0), (-4, 0, 0), (-4, 0, 0), (0, 0, 0)][i], overlap=.3)
heart(t[-1], (0, 28.5 - 3.4 * 6 + 1, 4.6))

# ---------------------------------------------------------------- limbs
def leg(s):
    n = 'lr'[s > 0]
    hip, knee, hock, sole = (3 * s, 20.4, 5), (8.5 * s, 18, -5), (6.5 * s, 8.5, 6), (8 * s, 1.2, 1)
    a = hips.bone('thigh_' + n, hip)
    a.limb(knee, hip, (2.2, 2.2), wet, grow=.6)
    b = a.bone('shin_' + n, knee)
    b.limb(knee, hock, (1.8, 1.8), wet, grow=.6)
    b.box(knee, (3, 3, 3), bone, rot=(20, 0, 12 * s))
    c = b.bone('meta_' + n, hock)
    c.limb(hock, sole, (1.4, 1.4), bone, grow=.3)
    f = c.bone('foot_' + n, sole)
    for i in (-1, 0, 1):
        f.cube((sole[0] + i * 1.5 - .5, 0, -4), (1, 1, 5.4), bone, rot=(0, -14 * i, 0), pivot=(sole[0], .5, 1))
    m.foot(f, (sole[0], 0, 0))


def arm(s):
    n = 'lr'[s > 0]
    sh, el, br, wr, kn = (4.5 * s, 31, 8), (14 * s, 37, 12), (18 * s, 25, 6), (14.5 * s, 12, 2), (15 * s, 8, 0)
    a = chest.bone('arm_' + n, sh)
    a.limb(el, sh, (1.8, 1.8), wet, grow=.5)
    b = a.bone('fore_' + n, el)
    b.limb(el, br, (1.6, 1.6), wet, grow=.4)
    b.box(el, (2.4, 2.4, 2.4), bone, rot=(20, 30, 10))
    c = b.bone('wrist_' + n, br)
    c.limb(br, wr, (1.6, 1.6), wet, grow=.4)
    h = c.bone('hand_' + n, wr)
    h.limb(wr, kn, (2.6, 1.4), wet, grow=.3)
    for i, dx in enumerate((-1.1, 0, 1.1)):
        q = h.bone('finger_%s%d' % (n, i + 1), (kn[0] + dx, 8, 0))
        mid, tip = (kn[0] + dx * 2.2, 4.4, -1.6), (kn[0] + dx * 2.6, 0.3, -.6)
        q.limb((kn[0] + dx, 8, 0), mid, 1, wet, grow=.2)
        e = q.bone('tip_%s%d' % (n, i + 1), mid)
        e.limb(mid, tip, 1, bone, grow=.2)


for s in (-1, 1):
    leg(s), arm(s)
m.socket('head', 'bell', (0, 30, 0)); m.socket('chest', 'chest', (0, 30, 8)); m.socket('overhead', 'root', (0, 54, 0)); m.socket('muzzle', 'bell', (0, 23, 0)); m.socket('feet', 'root', (0, 0, 0))
m.save()
