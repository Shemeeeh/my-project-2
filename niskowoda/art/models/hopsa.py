"""Hopsa: one leg, one giant foot, one question. Side view = a hopping question mark.

The arched back and the bowed head are the hook, the thin springy shin is the stem, the foot is the dot.
Even her footprint is a question mark (look at the sole). She thinks the square moon is a box. She is right.
"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('hopsa', stride=1.7)

# ================================================================ palette: pale mint, bitter chocolate, cream + mustard thread
MINT = ramp('#8fd3b6')
MINT2 = MINT.tweak(dl=.03, dc=.8, dh=-18)
TEAL = MINT.tweak(dl=-.10, dc=1.05, dh=8)
CHOC = ramp('#63402f', dark=.21, light=.17)
CHOC2 = CHOC.tweak(dl=.05, dc=1.1, dh=8)
CREAM = ramp('#f0dfba', dark=.27, light=.07)
PAD = ramp('#bf8573', n=5, dark=.2, light=.12)
MUST = ramp('#cf9b3c', n=5, dark=.25, light=.14)
NIGHT = ramp('#4a4470', n=5, dark=.16, light=.16)
MOON = ramp('#d9d6cf', dark=.26, light=.10)
INK = '#2a1a24'
INK2 = '#55343c'

fur = mat.fur(MINT, second=MINT2, detail=.5, second_share=.10)
fur_calm = mat.fur(MINT, detail=.2)
fur_dark = mat.fur(TEAL, detail=.3)
fur_light = mat.fur(MINT2, detail=.2, level=.58)
cheek = mat.fur(CREAM.mix('#bfe6cf', .30), detail=.15, level=.62)
belly = mat.fur(CREAM.mix('#a8e0c4', .35), detail=.25, level=.56)
choc = mat.fur(CHOC, second=CHOC2, detail=.45, second_share=.12)
choc_calm = mat.fur(CHOC, detail=.2)
cream = mat.fur(CREAM, detail=.2, level=.60)
sole = mat.plain(CREAM, level=.66, grad=.4)
eye = mat.plain(ramp('#f7eed9', dark=.2, light=.05), level=.70, grad=.3, face=.5)
thread = mat.rope(MUST)
crown = mat.brass(MUST, shine=.5, hammered=0, level=.6)
moon = mat.stone(MOON, size=3.2, cracks=0, detail=.5, level=.6)

# ================================================================ skeleton + form
root = m.bone('root')
body = root.bone('body', (0, 14, 1))                 # flips and arcs turn around this one
hips = body.bone('hips', (0, 13, 2))


def seg(b, p, q, w, d, mt, grow=.4, **kw):
    return b.limb(p, q, (w, d), mt, grow=grow, **kw)


# ---- the leg: a spring with three joints
s1 = hips.bone('shin1', (0, 12.6, 2.2))
seg(s1, (0, 13, 2.4), (0, 9.8, -.8), 3, 3, fur_calm)
s2 = s1.bone('shin2', (0, 9.8, -.8))
seg(s2, (0, 9.8, -.8), (0, 7, 3), 2.2, 2.2, fur_calm, grow=.9)
s3 = s2.bone('shin3', (0, 7, 3))
seg(s3, (0, 7, 3), (0, 4, 1.4), 2.2, 2.2, choc_calm, grow=.9)

# ---- the foot: heel, instep, ball, five toes, a sole that can spread
foot = s3.bone('foot', (0, 4.2, 1.4))
foot.soft((-3.4, 1, 2.4), (6.8, 3.8, 5.2), choc, r=.7)
foot.cube((-3.8, 1, -3), (7.6, 4.2, 6.5), choc, rot=(-8, 0, 0))
foot.cube((-5.1, 1, -5.6), (10.2, 3, 4.6), choc, rot=(-3, 0, 2))
foot.cube((-2.2, 4.2, -.4), (4.4, 1.8, 3.8), choc_calm, rot=(-6, 0, 0))
foot.cube((1.2, 3.8, 4.6), (1.6, 2, 2.6), choc_calm, rot=(24, 12, -14))                  # heel tuft
foot.cube((-2.2, 3.6, 5.2), (1.8, 2.2, 2.4), choc_calm, rot=(38, -10, 10))
so = foot.bone('sole', (0, .2, 0))
SOLES = [so.cube((-3.7, 0, 2.2), (7.4, 1.2, 5.8), sole), so.cube((-4.3, 0, -3), (8.6, 1.2, 6), sole), so.cube((-5.5, 0, -6), (11, 1.2, 4.6), sole)]
TOES = [(4.0, 3.6, 4.6, 3.6, -8), (1.05, 2.6, 5.2, 3.0, -2), (-1.45, 2.4, 4.8, 2.7, 5), (-3.65, 2.2, 4.0, 2.5, 13), (-5.4, 2.0, 3.0, 2.2, 24)]
for i, (x, w, L, h, ry) in enumerate(TOES):
    t = foot.bone('toe%d' % (i + 1), (x, 1.6, -5), (0, ry, 0))
    t.cube((x - w / 2, .7, -5 - L), (w, h, L + 1.4), choc_calm)
    t.cube((x - w / 2 + .3, .9 + h * .62, -5 - L - .35), (w - .6, h * .42, 1.2), cream, rot=(-10, 0, 0))            # nail
    c = t.cube((x - w / 2 + .1, 0, -5 - L + .3), (w - .2, 1, L), sole)
    c.paint('down', lambda q: q.set((q.v >= q.h - 3) & (q.v < q.h - 0) & (q.u >= (q.w > 3)) & (q.u < q.w - (q.w > 3)), ramp=PAD, level=.55))

# ---- the hook: hips, belly, back, nape. Every link of the arch is two crossed boxes, so its corners are stepped
def link(b, p, q, w, d, mt, grow=.5, **kw):
    seg(b, p, q, w, d - 1.4, mt, grow=grow, **kw)
    seg(b, p, q, w - 1.8, d, mt, grow=grow + .1, **kw)


link(hips, (0, 16.4, 4.2), (0, 12.4, 2.4), 5.4, 5.4, fur, grow=.3)
hips.cube((-2, 10.4, .2), (4, 2.6, 3.8), fur_calm, rot=(10, 0, 0))
torso = hips.bone('torso', (0, 15, 3.4))
link(torso, (0, 20.4, 5.7), (0, 15.8, 4), 7.4, 6.8, fur)
seg(torso, (0, 20, 2.0), (0, 14.4, .9), 4.6, 1.4, belly, grow=0)
chest = torso.bone('chest', (0, 20, 5))
link(chest, (0, 24.2, 4.4), (0, 20.2, 5.8), 8.8, 7.4, fur, grow=.7)
link(chest, (0, 25.4, .2), (0, 24, 4.6), 7.8, 6.6, fur, grow=.7)
neck = chest.bone('neck', (0, 25, 0))
seg(neck, (0, 23.8, -4.4), (0, 25.2, .2), 6.4, 5.6, fur, grow=.8)
# hackles: two tufts under the plume keep the back from being a wall
chest.box((.5, 20.6, 9.2), (3, 1.5, 3.4), fur_light, rot=(-58, 8, 0))
torso.box((-.4, 17.4, 8), (2.4, 1.3, 3), fur_light, rot=(-66, -10, 0))
for s in (-1, 1):                                                                        # loose fur over the ribs
    chest.box((4.2 * s, 20.2, 5.4), (1, 3.6, 3.4), fur_calm, rot=(-14, 0, 9 * s))
    torso.box((3.5 * s, 16, 4.2), (1, 3, 2.8), fur_calm, rot=(-18, 0, 12 * s))

# ---- head, bowed
head = neck.bone('head', (0, 24, -3), (-13, 0, 0))
SKULL = head.soft((-5.2, 17.4, -11.4), (10.4, 8.8, 8.8), fur, r=1, axes='xy')
head.cube((-4, 25.6, -10.6), (8, 1, 6.6), fur_light, rot=(4, 0, 0))
for p, s, r in (((-1.6, 26, -9.8), (2.6, 1.2, 4.4), (28, 16, 10)), ((.6, 26, -8.8), (2, 1.1, 3.4), (36, -14, -8))):       # cowlick
    head.cube(p, s, fur_light, rot=r)
for s in (-1, 1):                                                                        # ruff behind the cheeks
    head.box((5.5 * s, 21, -5.4), (1.2, 5, 3), fur_light, rot=(-16, -14 * s, -10 * s))
    head.box((5.2 * s, 18.4, -4.6), (1.2, 3.6, 2.4), fur_calm, rot=(-26, -18 * s, -16 * s))
head.cube((-1.3, 20.6, -12.6), (2.6, 4.4, 2), fur_light, rot=(14, 0, 0))                 # bridge between the eyes
snout = head.bone('snout', (0, 20, -10.8))
snout.cube((-2, 18.2, -13.4), (4, 3, 3), cream)
nose = snout.bone('nose', (0, 19.6, -13), (10, 0, 0))
nose.cube((-1.4, 18.6, -15.8), (2.8, 2.2, 3.2), cream)
tip = nose.cube((-1, 19.2, -16.8), (2, 1.8, 1.5), choc_calm)
jaw = head.bone('jaw', (0, 18.2, -8.6))
jaw.cube((-1.6, 16.9, -12.6), (3.2, 1.5, 4), cream).art('north', """
.##.
.##.
""", {'#': INK2}, at='center')
head.cube((.5, 17.5, -13.1), (1, 1.2, .6), eye, rot=(0, 0, 4))                           # the one tooth

pup = head.bone('pupils', (0, 22.8, -12))
black = mat.plain(ramp('#3a2230', n=4, dark=.10, light=.10), level=.3)
for s, h, y in ((-1, 5, 20.8), (1, 4, 21.4)):
    n = 'l' if s < 0 else 'r'
    x = 3.2 * s
    e = head.bone('eye_' + n, (x, y + h / 2, -11.2))
    piv = (x, y + h / 2, -11.4)
    e.cube((x - 2, y, -11.9), (4, h, 2), eye, rot=(0, -9 * s, 0), pivot=piv)
    p = pup.bone('pupil_' + n, (x, y + h / 2, -11.9))
    p.cube((x - 1 - .5 * s, y + .8, -12.1), (2, 3 if s < 0 else 2.6, .4), black, rot=(0, -9 * s, 0), pivot=piv) \
        .art('north', 'o.\n..\n.g', {'o': '#fffaf0', 'g': '#8a5a63'})
    l = head.bone('lid_' + n, (x, y + h + .1, -11.4))
    l.cube((x - 2, y + h - .5, -11.9), (4, .6, 2), fur_calm, inflate=.25, rot=(0, -9 * s, 0), pivot=piv)
    b = head.bone('brow_' + n, (x, y + h + 1.4, -11.4))
    b.cube((x - 1.8, y + h + (1.1 if s < 0 else .5), -12.1), (3.6, 1, 1.2), choc_calm, rot=(0, -9 * s, (-14 if s < 0 else -9)))
    # cheeks: code scales cheek_x with the ammo, clips only ever touch pouch_x
    c = head.bone('cheek_' + n, (3 * s, 19.6, -7.6))
    q = c.bone('pouch_' + n, (3 * s, 19.6, -7.6))
    for k in q.soft((4.5 * s - 2.3, 15.9, -11.9), (4.6, 5, 6.2), cheek, r=1, axes='xz'):
        pass
gl = pup.bone('pupils_glow', (0, 22.8, -12))
for s, h, y in ((-1, 5, 20.8), (1, 4, 21.4)):
    x = 3.2 * s
    gl.cube((x - 1.5 - .4 * s, y + .6, -12.3), (3, 3, .4), mat.flat('#cfeef2', glow=1.0), rot=(0, -9 * s, 0), pivot=(x, y + h / 2, -11.4)) \
        .art('north', '..c\n...\nc..', {'c': ('#9fcbd8', 'glow')})
m.hide('pupils_glow')


# ---- ears: wide paddles on thin stalks, the left one wide awake, the right one folded over
def ear(n, s, curve):
    W = (2, 4, 5.4, 5, 3)
    ch = head.chain('ear_%s' % n, 5, (3.4 * s, 25, -4.6), lambda i: (W[i], 1.1, 3.6), choc, axis='y', curve=lambda i: curve[i], overlap=.4)
    for i, b in enumerate(ch):
        k = b.cubes[0]
        if i:
            k.paint('north', lambda q, i=i: q.set((q.u >= 1) & (q.u < q.w - 1) & ((q.v > 0) | (i < 4)), ramp=PAD, add=.05))
    return ch


EL = ear('l', -1, [(30, 14, 2), (2, 0, 6), (6, 0, 9), (14, 0, 14), (22, 0, 14)])
ER = ear('r', 1, [(24, -14, -6), (4, 0, -8), (-34, 0, -14), (-66, 0, -8), (-30, 0, 0)])

# ---- a bottle cap on a mustard thread: her first treasure from the bottom of the sea
b2 = EL[1]
b2.cube((-3.4 - 2.3, 29.4, -5.5), (4.6, 1.1, 1.8), thread)
wis = b2.bone('wisior1', (-5.8, 29.8, -4.8))
wis.cube((-6.2, 27.4, -5.2), (.8, 2.8, .8), thread)
cap = wis.bone('wisior2', (-5.8, 27.4, -4.8))
cap.cylinder((-5.8, 25.2, -4.8), 2.3, .8, crown, sides=8, axis='z')
cap.cube((-7.3, 23.7, -5.4), (3, 3, 1.2), mat.plain(NIGHT, level=.5)).art('ns', '.m\nmm', {'m': '#efe6cd'}, at=(0, 0))

# ---- plume on the nape: rises, breaks like a wave and flicks its cream tip
KW = (3, 5, 6.2, 5.4, 3)
KR = [(12, 0, 0), (-26, 0, 0), (-40, 0, 0), (-30, 0, 0), (44, 0, 0)]
kita = chest.chain('kita', 5, (0, 26.6, 2.4), lambda i: (KW[i], KW[i] * .66, 3.4), lambda i: (fur_dark, choc, choc, choc, cream)[i], axis='z',
                   curve=lambda i: KR[i], overlap=.7)
for i, dx, dy, w, h, L, r in ((1, 2.2, -.4, 2.2, 2, 4, (-6, 22, 0)), (2, -2.6, -.6, 2.2, 2.2, 4.2, (-8, -20, 0)), (2, .4, 1.8, 3, 1.4, 4, (16, 6, 0)),
                              (3, 2.2, 0, 2, 2, 3.8, (0, 18, 0)), (3, -.6, 1.4, 2.6, 1.2, 3.6, (18, -8, 0))):
    x, y, z = kita[i].pivot
    kita[i].cube((x + dx - w / 2, y + dy - h / 2, z + .6), (w, h, L), choc_calm, rot=r)

# ---- balancing arms: held out like a tightrope walker's
arm = chest.bone('arm_l', (-3.8, 22.6, 1.8))
arm.limb((-3.4, 22.8, 1.8), (-7.4, 21.2, 2), (2.2, 2.2), fur_calm, grow=.4)
fore = arm.bone('fore_l', (-7.4, 21.2, 2))
fore.limb((-7.4, 21.2, 2), (-10.4, 21.6, 0), (1.8, 1.8), fur_calm, grow=.5)
hand = fore.bone('hand_l', (-10.4, 21.6, 0))
hand.cube((-12.4, 20.9, -1.6), (2.6, 1.7, 2.6), choc_calm, rot=(0, 0, -16))
for z, ry in ((-1.9, 16), (-.7, 0), (.5, -18)):
    hand.cube((-14, 21.7, z), (2, .9, .9), choc_calm, rot=(0, ry, -34))
m.mirror('arm_l')

# ================================================================ hand painting
def stencil(art, x0, z0, ch='#', right=-1):
    """Pixel art laid on the ground plane: columns run along -x (seen from below, toes up), rows along +z."""
    rows = [r for r in art.strip('\n').split('\n')]
    g = np.array([[c == ch for c in r.ljust(max(map(len, rows)))] for r in rows])

    def f(t):
        c = np.floor((t.pos[..., 0] - x0) * right).astype(int)
        r = np.floor(t.pos[..., 2] - z0).astype(int)
        ok = (c >= 0) & (c < g.shape[1]) & (r >= 0) & (r < g.shape[0])
        out = np.ones(c.shape)
        out[ok] = np.where(g[r[ok], c[ok]], -1, 1)
        return out
    return Shape(f)


Q = """
.######.
########
###..###
##....##
.....###
...####.
...###..
...##...
........
...##...
...###..
"""
m.decal(stencil(Q, 4, -5.6) & facing((0, -1, 0), .7), ramp=PAD, level=.08, bones='sole')
# three square freckles on her back (little moons), and blush on the cheeks
for x, y in ((-2.6, 22.6), (1.4, 20.4), (-1.2, 18.0)):
    m.decal(Shape(lambda t, x=x, y=y: np.maximum(np.abs(t.pos[..., 0] - x) - 1, np.abs(t.pos[..., 1] - y) - 1)) & facing((0, .1, 1), .4), ramp=CREAM, level=.06, bones=['chest', 'torso'])
for n in 'lr':
    for k in m['pouch_' + n].cubes:
        if k.size[2] > 6 or True:
            k.art('north', '..', {})
m.spotlight((0, 21, -12), 11, .07)

# ================================================================ rig
m.socket('muzzle', 'nose', (0, 19.6, -16.2))
m.socket('head', 'head', (0, 22, -7))
m.socket('chest', 'chest', (0, 20, 3))
m.socket('overhead', 'root', (0, 44, 0))
m.socket('feet', 'root', (0, 0, 0))
c = m.clip('idle', 3, loop=True)
c.sway('body', 'y', .3, 3, channel='pos')
m.save()
