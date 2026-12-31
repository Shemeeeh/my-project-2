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

SOFT = dict(contact=.55, ao=.7)
fur = mat.fur(MINT, second=MINT2, detail=.45, second_share=.10, level=.56, **SOFT)
fur_calm = mat.fur(MINT, detail=.2, level=.56, **SOFT)
fur_dark = mat.fur(TEAL, detail=.3)
fur_light = mat.fur(MINT2, detail=.2, level=.58, **SOFT)
fringe = mat.fur(MINT2, detail=.2, level=.55, ragged=2, **SOFT)
cheek = mat.fur(CREAM.mix('#bfe6cf', .22), detail=.1, level=.66)
belly = mat.fur(CREAM.mix('#a8e0c4', .35), detail=.25, level=.56)
choc = mat.fur(CHOC, second=CHOC2, detail=.45, second_share=.12)
choc_calm = mat.fur(CHOC, detail=.2)
choc_light = mat.fur(CHOC2.tweak(dl=.05), detail=.2)
cream = mat.fur(CREAM, detail=.2, level=.60)
sole = mat.plain(CREAM, level=.66, grad=.4)
under = mat.plain(CREAM, level=.86, grad=0, face=.2, ao=.2, contact=.2)
eye = mat.plain(ramp('#fbf3e0', dark=.2, light=.03), level=.92, grad=.2, face=.3, contact=.5, ao=.5)
thread = mat.rope(MUST)
plaster = mat.linen(PAD.mix('#f3dcc0', .55), folds=0, weave=0, level=.6)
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
for x, z, w, d in ((-3.7, 2.2, 7.4, 5.8), (-4.3, -3, 8.6, 6), (-5.5, -6, 11, 4.6)):
    so.cube((x, 0, z), (w, 1.2, d), sole, faces={'down': under})
TOES = [(4.0, 3.6, 4.6, 3.6, -8), (1.05, 2.6, 5.2, 3.0, -2), (-1.45, 2.4, 4.8, 2.7, 5), (-3.65, 2.2, 4.0, 2.5, 13), (-5.4, 2.0, 3.0, 2.2, 24)]
for i, (x, w, L, h, ry) in enumerate(TOES):
    t = foot.bone('toe%d' % (i + 1), (x, 1.6, -5), (0, ry, 0))
    t.cube((x - w / 2, .7, -5 - L), (w, h, L + 1.4), choc_calm)
    t.cube((x - w / 2 + .3, .9 + h * .62, -5 - L - .35), (w - .6, h * .42, 1.2), cream, rot=(-10, 0, 0))            # nail
    c = t.cube((x - w / 2 + .1, 0, -5 - L + .3), (w - .2, 1, L), sole, faces={'down': under})
    c.paint('down', lambda q: q.set((q.v >= q.h - 3) & (q.u >= (q.w > 3)) & (q.u < q.w - (q.w > 3)), ramp=PAD, level=.72, lock=True))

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
# shingles of fur break the long flat back; each hangs a little away from the body
chest.cube((-2.5, 18.2, 8.6), (5, 3.6, .9), fringe, rot=(3, 0, 2))
torso.cube((-2.1, 14.6, 7.0), (4.2, 3.4, .9), fringe, rot=(6, 0, -3))
for s in (-1, 1):                                                                        # loose fur over the ribs
    chest.box((4.2 * s, 19.8, 5.2), (1, 3.4, 4), fur_calm, rot=(-14, 0, 9 * s))

# ---- head, bowed
head = neck.bone('head', (0, 24, -3), (-13, 0, 0))
SKULL = head.soft((-5.2, 17.4, -11.4), (10.4, 8.8, 8.8), fur, r=1, axes='xy')
head.cube((-4, 25.6, -10.6), (8, 1, 6.6), fur_light, rot=(4, 0, 0))
lok = head.bone('kosmyk1', (-1.4, 26.4, -7.6), (-26, 0, 8))                              # cowlick: a small question of its own
lok.cube((-2.4, 26, -8.3), (2, 3, 1.4), fur_light)
lok.cube((-.9, 26, -7.9), (1.4, 2, 1.2), fur_calm, rot=(8, 0, -20))
lk2 = lok.bone('kosmyk2', (-1.4, 28.8, -7.6), (-64, 0, 6))
lk2.cube((-2.2, 28.4, -8.1), (1.6, 2.6, 1.1), fur_light)
for ry in (38, -52):                                                                     # plaster: this head has met the moon before
    head.cube((-.2, 26.3, -10), (4.2, .6, 1.5), plaster, rot=(4, ry, 0)).art('up', '....\n....', {})
for s in (-1, 1):                                                                        # ruff behind the cheeks
    head.box((5.5 * s, 20.4, -5.2), (1.2, 5, 3), fur_light, rot=(-18, -14 * s, -10 * s))
head.cube((-1, 20.4, -12.5), (2, 3.4, 2), fur_light, rot=(16, 0, 0))                 # bridge between the eyes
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
    p.cube((x - 1 - .5 * s, y + .8, -11.98), (2, 3 if s < 0 else 2.6, .3), black, rot=(0, -9 * s, 0), pivot=piv) \
        .art('north', 'o.\n..\n.g', {'o': '#fffaf0', 'g': '#8a5a63'})
    l = head.bone('lid_' + n, (x, y + h + .35, -11.4))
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
    gl.cube((x - 1.5 - .4 * s, y + .7, -12.08), (3, 3.2, .4), mat.flat('#cfeef2', glow=1.0), rot=(0, -9 * s, 0), pivot=(x, y + h / 2, -11.4)) \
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


EL = ear('l', -1, [(28, 14, 8), (2, 0, 7), (6, 0, 9), (12, 0, 13), (22, 0, 14)])
ER = ear('r', 1, [(24, -14, -12), (4, 0, -8), (-34, 0, -14), (-66, 0, -8), (-30, 0, 0)])

# ---- a bottle cap on a mustard thread: her first treasure from the bottom of the sea
b2 = EL[1]
b2.cube((-3.4 - 2.3, 29.4, -5.5), (4.6, 1.1, 1.8), thread)
wis = b2.bone('wisior1', (-5.8, 29.8, -4.8))
wis.cube((-6.2, 27.4, -5.2), (.8, 2.8, .8), thread)
cap = wis.bone('wisior2', (-5.8, 27.4, -4.8))
cap.cylinder((-5.8, 25.2, -4.8), 2.3, .8, crown, sides=8, axis='z')
cap.cube((-7.3, 23.7, -5.4), (3, 3, 1.2), mat.plain(NIGHT, level=.5)).art('ns', '.m\nmm', {'m': '#efe6cd'}, at=(0, 0))

# ---- plume on the nape: rises, breaks like a wave and flicks its cream tip
KW = (2.6, 4.2, 5.2, 4.6, 3)
KR = [(-26, 0, 0), (34, 0, 0), (38, 0, 0), (22, 0, 0), (-48, 0, 0)]
kita = chest.chain('kita', 5, (0, 26.6, 2.4), lambda i: (KW[i], KW[i] * .66, 3.5), lambda i: (fur_dark, choc, choc, choc, cream)[i], axis='z',
                   curve=lambda i: KR[i], overlap=.7)
for i, dx, dy, w, h, L, r, k in ((1, 2, 0, 1.8, 2, 4.2, (-4, 34, 0), 0), (1, -1.7, .7, 1.8, 1.6, 4.4, (4, -28, 0), 1), (2, -2.6, .2, 2, 2, 4.4, (-4, -36, 0), 0),
                                 (2, .7, 1.7, 2.6, 1.2, 4.2, (20, 10, 0), 1), (3, 2.3, .2, 2, 2, 4, (0, 32, 0), 0), (3, -1.7, .8, 2, 1.4, 4, (12, -24, 0), 1),
                                 (4, 1.3, .2, 1.4, 1.4, 3.2, (0, 20, 0), 2)):
    x, y, z = kita[i].pivot
    kita[i].cube((x + dx - w / 2, y + dy - h / 2, z + .4), (w, h, L), (choc_calm, choc_light, cream)[k], rot=r)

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

# ================================================================ props, hidden until a clip needs them (see the timeline marks)
pk = EL[4].bone('prop_kapsel', (-3.4, 43, -5.4))                                         # a3: lies in the ears like in a spoon
pk.cylinder((-2.6, 42.6, -6.4), 4, 1.3, crown, sides=8, axis='z')
pk.cube((-5.1, 40.1, -7.25), (5, 5, .6), mat.plain(NIGHT, level=.5)).art('north', """
..m..
.mmo.
.mom.
.mmm.
.....
""".replace('..m..', '.....', 1), {'m': '#efe6cd', 'o': '#c9bfae'})
ks = root.bone('prop_ksiezyc', (0, 48, -13), (0, 18, 0))                                 # select: the moon, a box with a lid
ks.cube((-5, 43, -18), (10, 7, 10), moon, faces={'up': mat.plain(NIGHT, level=.2)})
for x, y, w, h in ((-3.6, 44.4, 3, 2), (1.2, 46.2, 2, 2), (2.4, 43.6, 2, 1)):
    pass
kw = ks.bone('ks_wieko', (0, 50, -8))
kw.cube((-5, 50, -18), (10, 3, 10), moon)
kw.cube((-1, 49.4, -18.5), (2, 1.6, .8), crown)
kz = ks.bone('ks_maly', (0, 46, -13))                                                    # ... and inside the moon there is a smaller moon
kz.cube((-2, 45.6, -15), (4, 4, 4), moon)
m.hide('prop_kapsel', 'prop_ksiezyc')
m.floating |= {'prop_ksiezyc', 'prop_kapsel'}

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
.####.
######
##..##
##..##
....##
..####
..##..
..##..
......
..##..
..##..
"""
Q = '\n'.join(r[::-1] for r in Q.strip('\n').split('\n')[::-1])                     # upright for whoever follows her: in the air the toes hang down
m.decal(stencil(Q, 3.2, -4.1) & facing((0, -1, 0), .7), ramp=PAD, level=-.10, bones='sole')
CRATER = """
.ddd.
dddDl
dddDl
.lll.
"""
for b, f, at in (('prop_ksiezyc', 'north', (1, 1)), ('prop_ksiezyc', 'north', (6, 3)), ('prop_ksiezyc', 'east', (4, 2)), ('prop_ksiezyc', 'west', (1, 2)),
                 ('ks_wieko', 'up', (2, 1)), ('ks_wieko', 'up', (5, 5))):
    m[b].cubes[0].art(f, CRATER, {'d': '-1', 'D': '-2', 'l': '+1'}, at=at)
# blush on the cheeks
BLUSH = PAD.mix('#f2dcc0', .5)
for n, fl in (('l', False), ('r', True)):
    wide, deep = m['pouch_' + n].cubes[0], m['pouch_' + n].cubes[1]
    for k in (wide, deep):
        k.art('north', 'pp\npp', {'p': (BLUSH, '+0')}, at=(1, 0) if fl else (-2, 0))
m.spotlight((0, 21, -12), 11, .07)

# ================================================================ rig
m.spring([b.name for b in EL + ER], stiffness=74, damping=8, gravity=.12, drag=1, max=38)
for i, k in enumerate((95, 70, 60, 50, 45)):
    m.spring('kita%d' % (i + 1), stiffness=k, damping=6.5, gravity=.12, drag=1.1, max=34)
m.spring(['wisior1', 'wisior2'], stiffness=34, damping=4, gravity=.8, drag=.8, max=75)
m.spring(['kosmyk1', 'kosmyk2'], stiffness=130, damping=9, gravity=0, drag=.6, max=35)
m.spring(['pouch_l', 'pouch_r'], stiffness=190, damping=9, gravity=0, drag=.2, max=11)                    # stuffed cheeks wobble
m.spring(['hand_l', 'hand_r'], stiffness=150, damping=10, gravity=0, drag=.4, max=24)
m.look('head', .55, .55)
m.look('neck', .15, .2)
m.look('chest', .15, .1)
m.aim('neck')
m.foot('foot', (0, 0, 0))
m.socket('muzzle', 'nose', (0, 19.8, -17))
m.socket('head', 'head', (0, 22, -7))
m.socket('chest', 'chest', (0, 20, 3))
m.socket('overhead', 'root', (0, 46, 0))
m.socket('feet', 'root', (0, 0, 0))
m.socket('odlamek', 'root', (0, -17, -9))                       # ult_loop: origin of the model hopsa_odlamek, she looks into it from above
m.socket('sole', 'foot', (0, 0, 0))                              # dust, stamp and umbrella effects
m.socket('cheek_l', 'pouch_l', (-5, 18, -9))
m.socket('cheek_r', 'pouch_r', (5, 18, -9))

# ================================================================ animation helpers
LEG = ['shin1', 'shin2', 'shin3', 'foot']
TOE = ['toe%d' % i for i in range(1, 6)]
SPLAY = (-1, -.45, .1, .6, 1.1)                                   # how far each toe turns out when the foot spreads


def track(c, keys, dflt=0.0):
    """keys = number, triple, [(t, value, ease)] or a function -> function of time giving (n,3)."""
    if callable(keys):
        return keys
    if isinstance(keys, (tuple, int, float)):
        return lambda t: np.tile(np.broadcast_to(np.asarray(keys, float), 3), (len(t), 1))
    d = {round(float(k[0]), 5): (np.broadcast_to(np.asarray(k[1], float), 3).copy(), k[2] if len(k) > 2 else 'smooth') for k in keys}
    return lambda t: c._interp(d, t)


def leg(c, pos=0.0, rot=0.0, follow=0.0, bend=(0, 0, 0)):
    """The spring leg: IK from the hips to a foot that has its own track in model space (sole point, offset from the bind pose).
    pos and rot are lists of tracks that are summed; follow 0..1 lets the foot hang on the body instead of on the ground.
    Call it last. Foot scale is respected, so a squashed foot stays on the floor."""
    ts = np.linspace(0, c.length, max(int(round(c.length * 60)), 6) + 1)
    pos, rot = ([track(c, k)(ts) for k in (x if isinstance(x, list) and x and (callable(x[0]) or isinstance(x[0], list)) else [x])] for x in (pos, rot))
    pos, rot = sum(pos), sum(rot)
    F = m['foot']
    Rf, piv = nkrot(rot), np.array(F.pivot)
    sc = c.value('foot', 'scale', ts)
    base = c._world('hips', ts)
    sole = np.tile(np.array([0, 0, 0.0]), (len(ts), 1)) + pos
    joint = sole + np.einsum('nij,nj->ni', Rf, sc * piv)
    if follow:                                                    # the foot target rides on the body
        B0 = np.linalg.inv(m['hips'].matrix())
        X = base @ B0
        J2 = np.einsum('nij,nj->ni', X[:, :3, :3], joint) + X[:, :3, 3]
        joint = joint * (1 - follow) + J2 * follow
        if follow == 1:
            Rf = X[:, :3, :3] @ Rf
    L = [m[b] for b in LEG[:3]]
    dof = [(0, 0), (0, 2), (1, 0), (2, 0)]
    guess = np.tile(np.array([bend[0], 0, bend[1], bend[2]], float), (len(ts), 1))

    def fk(th):
        M = base
        for i, b in enumerate(L):
            r = np.zeros((len(ts), 3))
            for k, (j, a) in enumerate(dof):
                if j == i:
                    r[:, a] = th[:, k]
            M = M @ c._about(b.pivot, r + np.array(b.rot))
        return np.einsum('nij,j->ni', M[:, :3, :3], piv) + M[:, :3, 3], M
    th = guess.copy()
    for it in range(40):
        p, _ = fk(th)
        e = joint - p
        J = np.stack([(fk(th + np.eye(4)[k] * .5)[0] - p) / .5 for k in range(4)], -1)
        lam = 3e-4
        A = np.einsum('nji,njk->nik', J, J) + np.eye(4) * lam
        g = np.einsum('nji,nj->ni', J, e) + lam * .3 * (guess - th)
        th = th + np.clip(np.linalg.solve(A, g[..., None])[..., 0], -20, 20)
        th[:, 1] = np.clip(th[:, 1], -50, 50)
    p, M = fk(th)
    for i, b in enumerate(L):
        r = np.zeros((len(ts), 3))
        for k, (j, a) in enumerate(dof):
            if j == i:
                r[:, a] = th[:, k]
        c.fixed[(b.name, 'rot')] = (ts, r)
    Li = np.linalg.inv(M)
    from nk.anim import eulerb, _unwrap
    Q = Li[:, :3, :3]
    c.fixed[('foot', 'rot')] = (ts, _unwrap(eulerb(Q @ Rf)))
    miss = np.einsum('nij,nj->ni', Q, joint - p)
    if np.abs(miss).max() > .02:
        c.fixed[('foot', 'pos')] = (ts, np.clip(miss, -2.5, 2.5))
        if np.abs(miss).max() > 1.2:
            print('  %s: leg short by %.1f at %.2f s' % (c.name, np.abs(miss).max(), ts[np.abs(miss).max(1).argmax()]))
    return c


def nkrot(r):
    from nk.anim import rot3b
    return rot3b(r)


def boing(t0, amp, freq=6.0, decay=7.0, axis=1, end=None):
    """A spring after an impact at t0: amp * decaying cosine. For squash, bob, ears."""
    a = np.zeros(3)
    if np.ndim(amp):
        a = np.asarray(amp, float)
    else:
        a[axis] = amp

    def fn(t):
        x = np.clip(t - t0, 0, None)
        e = np.exp(-decay * x) * np.cos(2 * np.pi * freq * x) * np.clip((t - t0 + .05) / .05, 0, 1)
        if end is not None:
            e = e * np.clip((end - t) / .1, 0, 1)
        return e[:, None] * a
    return fn


def arc(t0, t1, h):
    """Ballistic arc of height h between two moments, on y."""
    def fn(t):
        x = np.clip((t - t0) / (t1 - t0), 0, 1)
        return np.stack([0 * x, h * 4 * x * (1 - x), 0 * x], -1)
    return fn


def bump(t0, t1, v, p=1.0):
    """0 -> v -> 0 between two moments."""
    def fn(t):
        x = np.clip((t - t0) / (t1 - t0), 0, 1)
        return (np.sin(np.pi * x) ** p)[:, None] * np.asarray(v, float)
    return fn


def blink(c, *ts):
    for t in ts:
        for n, k in (('l', 5), ('r', 4.1)):
            c.scale('lid_' + n, [(max(t - .001, 0), 1, 'linear'), (t + .05, (1, k, 1), 'out_quad'), (t + .10, (1, k, 1), 'linear'), (t + .19, 1, 'out_sine')])


def lids(c, keys):
    """keys = [(t, l, r)]: 0 open .. 1 shut."""
    c.scale('lid_l', [(t, (1, 1 + 4 * a, 1), 'in_out_sine') for t, a, _ in keys])
    c.scale('lid_r', [(t, (1, 1 + 3.1 * b, 1), 'in_out_sine') for t, _, b in keys])


def spread(c, keys):
    """Toes: keys = [(t, spread, lift[, ease])]; spread in degrees for the outer toes, lift tips them up."""
    for n, k in zip(TOE, SPLAY):
        c.rot(n, [(q[0], (q[2] * (1 - .12 * abs(k)), q[1] * k, 0), q[3] if len(q) > 3 else 'smooth') for q in keys])


def squash(c, keys):
    """The foot flattens, the soft sole flattens more. keys = [(t, k[, ease])], k = height."""
    c.scale('foot', [(q[0], (1 + (1 - q[1]) * .45, q[1], 1 + (1 - q[1]) * .30)) + tuple(q[2:]) for q in keys])
    c.scale('sole', [(q[0], (1 + (1 - q[1]) * .25, 1 - (1 - q[1]) * .8, 1 + (1 - q[1]) * .2)) + tuple(q[2:]) for q in keys])


def ears(c, keys):
    """Whole-ear gestures. keys = [(t, back_l, out_l, back_r, out_r[, ease])], spread over the five bones."""
    W = (.34, .2, .18, .16, .12)
    for i, w in enumerate(W):
        c.rot('ear_l%d' % (i + 1), [(q[0], (q[1] * w, 0, q[2] * w), q[5] if len(q) > 5 else 'smooth') for q in keys])
        c.rot('ear_r%d' % (i + 1), [(q[0], (q[3] * w, 0, -q[4] * w), q[5] if len(q) > 5 else 'smooth') for q in keys])


def brows(c, keys):
    """keys = [(t, up_l, tilt_l, up_r, tilt_r[, ease])]; tilt + = outer end up (surprise), - = angry."""
    c.pos('brow_l', [(q[0], (0, q[1], 0)) + tuple(q[5:]) for q in keys])
    c.rot('brow_l', [(q[0], (0, 0, -q[2])) + tuple(q[5:]) for q in keys])
    c.pos('brow_r', [(q[0], (0, q[3], 0)) + tuple(q[5:]) for q in keys])
    c.rot('brow_r', [(q[0], (0, 0, q[4])) + tuple(q[5:]) for q in keys])


def look_at(c, keys):
    c.pos('pupils', [(q[0], (q[1], q[2], -.16 * abs(q[1])), q[3] if len(q) > 3 else 'out_cubic') for q in keys])


def arms(c, keys):
    """keys = [(t, raise_l, fwd_l, raise_r, fwd_r[, ease])]: raise lifts the arm sideways, fwd swings it forward. Elbows follow."""
    for n, a, s in (('l', 1, -1), ('r', 3, 1)):
        c.rot('arm_' + n, [(q[0], (0, q[a + 1] * s, q[a] * s)) + tuple(q[5:]) for q in keys])
        c.rot('fore_' + n, [(q[0], (0, q[a + 1] * .5 * s, q[a] * .45 * s)) + tuple(q[5:]) for q in keys])

# ================================================================ idle: she cannot stand. Balance, balance, hop-hop, look around, drum the toes
c = m.clip('idle', 3.6, loop=True)
H1, H2, H3 = (1.15, 1.37), (1.49, 1.67), (3.12, 3.30)            # three tiny hops
hops = [arc(*H1, 3.2), arc(*H2, 2.0), arc(*H3, 1.8)]
for f in hops:
    c.add('root', f, 'pos')
c.add('hips', bump(1.0, 1.17, (0, -2.0, 0)), 'pos').add('hips', boing(H1[1], -1.5, 5, 11), 'pos').add('hips', boing(H2[1], -2.0, 4, 6, end=2.6), 'pos')
c.add('hips', bump(2.98, 3.13, (0, -1.6, 0)), 'pos').add('hips', boing(H3[1], -1.7, 4, 9, end=3.6), 'pos')
c.sway('hips', 'y', .28, 1.8, channel='pos', phase=.1)
c.rot('body', [(0, (0, 0, 0)), (.45, (0, 0, 6)), (.95, (2, 0, -6.5)), (1.4, (-2, 0, 2)), (1.9, (0, 0, -1)), (2.45, (0, 0, 4)), (2.95, (0, 0, -4)), (3.35, (0, 0, 1))])
c.rot('chest', [(0, (0, 0, 0)), (.5, (-2, 0, -5)), (1.0, (-3, 0, 5)), (1.6, (2, 0, 0)), (2.0, (0, 10, 0)), (2.7, (0, 10, -3)), (3.05, (-2, 0, 0))])
c.rot('head', [(0, (0, 0, 2)), (.55, (0, 3, -6)), (1.05, (-3, -2, 8)), (1.3, (7, 0, 0), 'out_cubic'), (1.72, (-5, 0, 0)), (2.0, (3, 24, 14), 'out_back'), (2.55, (2, 22, 15)),
               (2.85, (-10, -12, -10), 'in_out_cubic'), (3.1, (-10, -12, -9)), (3.32, (3, 0, 2), 'out_cubic')])
arms(c, [(0, 4, 0, -8, 0), (.45, -22, 4, 26, -4), (.95, 30, -6, -20, 8), (1.18, -10, 0, -8, 0), (1.32, 34, -4, 34, -4, 'out_cubic'), (1.52, -8, 0, -8, 0), (1.62, 24, 0, 24, 0, 'out_cubic'),
         (1.95, -14, 12, -10, 10), (2.45, -10, 10, 14, 0), (2.9, 14, 0, -14, 4), (3.2, 24, 0, 24, 0, 'out_cubic'), (3.4, -4, 0, -6, 0)])
c.sway('fore_l', 'z', 9, .3, phase=.1).sway('fore_r', 'z', 9, .3, phase=.3)
ears(c, [(0, 0, 0, 0, 0), (.7, 4, 4, 2, 2), (1.2, 10, 4, 10, 4), (1.75, -4, 0, -4, 2), (1.98, -16, -6, -26, -12, 'out_back'), (2.6, -14, -4, -22, -10), (2.95, 2, 6, -4, 4), (3.3, 6, 2, 6, 2)])
c.add('ear_r3', bump(2.2, 2.34, (26, 0, 0)), 'rot').add('ear_r3', bump(2.38, 2.5, (20, 0, 0)), 'rot')          # flick, flick
look_at(c, [(0, 0, 0), (1.85, 0, 0), (1.95, -.8, .2), (2.55, -.8, .2), (2.78, .6, -.8), (3.1, .6, -.8), (3.25, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (1.3, .5, 6, .5, 6), (1.75, 0, 0, 0, 0), (2.0, 1.0, 14, -.2, -6, 'out_back'), (2.6, .9, 12, -.2, -5), (2.95, 0, 0, 0, 0)])
blink(c, .7, 1.86, 3.36)
c.rot('nose', [(0, (0, 0, 0)), (2.1, (0, 0, 0)), (2.2, (10, 8, 0)), (2.3, (-4, -8, 0)), (2.4, (10, 6, 0)), (2.52, (0, 0, 0))])
spread(c, [(0, 0, 0), (.45, 4, -3), (.95, 4, -3), (1.17, 0, 0), (1.26, -4, -14), (1.38, 14, 8, 'out_quad'), (1.5, 0, 0), (1.68, 12, 6, 'out_quad'), (1.95, 0, 0), (3.12, 0, -4), (3.31, 10, 6, 'out_quad'), (3.5, 0, 0)])
for i, n in enumerate(TOE):                                       # bored: the toes drum like fingers
    for k in range(2):
        a = 2.15 + k * .38 + i * .055
        c.add(n, bump(a, a + .16, (24, 0, 0)), 'rot')
squash(c, [(0, 1), (1.36, 1), (1.42, .82, 'out_quad'), (1.52, 1), (1.66, 1), (1.72, .80, 'out_quad'), (1.9, 1), (3.29, 1), (3.35, .86, 'out_quad'), (3.5, 1)])
leg(c, hops, [[(0, (0, 0, 0)), (1.14, (0, 0, 0)), (1.24, (-16, 0, 0)), (1.37, (0, 0, 0)), (1.49, (0, 0, 0)), (1.57, (-10, 0, 0)), (1.67, (0, 0, 0)), (3.12, (0, 0, 0)), (3.2, (-9, 0, 0)), (3.3, (0, 0, 0))]])


# ================================================================ on the ground between two hops: catch, sink, shove. One hop per loop
def hopstep(name, L, d, lean, body):
    """d = travel direction (x, z). The foot is down for 58 % of the loop and moves exactly with the ground."""
    c = m.clip(name, L, loop=True)
    S, du = m.stride * 16, .56
    d = np.array(d, float)

    def foot(t):
        ph = (t / L) % 1.0
        x = np.clip((ph - du) / (1 - du), 0, 1)
        D = S * du
        s = np.where(ph < du, D * (.5 - ph / du), -D / 2 + D * (x * x * (3 - 2 * x)))
        return np.stack([d[0] * s, np.where(ph < du, 0, 4.6 * np.sin(np.pi * x)), d[1] * s], -1)
    c.pos('root', {0: (0, 0, 0)})
    c.pos('hips', [(0, (0, -.6, 0)), (.24 * L, (-d[0] * .6, -3.6, -d[1] * .4), 'out_sine'), (.55 * L, (d[0] * 1.5, 1.6, d[1] * 1.5), 'in_out_sine'), (.8 * L, (d[0], 1.6, d[1]), 'smooth')])
    body(c, L, d)
    squash(c, [(0, .95), (.16 * L, .78, 'out_quad'), (.42 * L, 1), (.75 * L, 1.06)])
    f, r = -d[1], d[0]
    toe = [(0, (10 * f, 0, 8 * r)), (.12 * L, (0, 0, 0)), (.44 * L, (0, 0, 0)), (.58 * L, (-34 * f, 0, -20 * r)), (.8 * L, (-14 * f, 0, -10 * r))]
    leg(c, foot, [toe])
    return c


def run_body(c, L, d):
    c.rot('body', [(0, (-9, 0, 0)), (.3 * L, (-15, 0, 0)), (.6 * L, (-8, 0, 0))])
    c.rot('torso', [(0, (2, 0, 0)), (.26 * L, (-10, 0, 0)), (.6 * L, (9, 0, 0))])
    c.rot('chest', [(0, (4, 0, 2)), (.32 * L, (-9, 0, 0)), (.66 * L, (9, 0, -2))])
    c.rot('head', [(0, (12, 0, 0)), (.16 * L, (18, 0, -2)), (.42 * L, (2, 0, 0)), (.72 * L, (12, 0, 2))])
    arms(c, [(0, 18, -20, 18, -20), (.28 * L, -34, 26, -34, 26), (.62 * L, 34, -34, 34, -34)])
    ears(c, [(0, 16, -2, 24, -4), (.3 * L, 2, 2, 8, 2), (.65 * L, 26, -4, 34, -4)])
    c.sway('kita1', 'x', 9, L, phase=.2).sway('kita3', 'x', 10, L, phase=.35)
    brows(c, [(0, .3, 6, .3, 6)])
    spread(c, [(0, 2, 16), (.16 * L, 12, 4), (.5 * L, 0, 0), (.6 * L, -4, 26), (.8 * L, -4, -10)])


def back_body(c, L, d):
    c.rot('body', [(0, (9, 0, 0)), (.3 * L, (13, 0, 0)), (.6 * L, (7, 0, 0))])
    c.rot('torso', [(0, (0, 0, 0)), (.26 * L, (-10, 0, 0)), (.6 * L, (4, 0, 0))])
    c.rot('chest', [(0, (-6, -8, 0)), (.32 * L, (-14, -8, 2)), (.66 * L, (-3, -8, -2))])
    c.rot('head', [(0, (-2, -20, 6)), (.16 * L, (6, -22, 4)), (.42 * L, (-8, -20, 6)), (.72 * L, (0, -20, 8))])           # checks over the shoulder
    arms(c, [(0, 26, 24, 26, 24), (.28 * L, -10, 34, -18, 30), (.62 * L, 40, 14, 44, 12)])
    ears(c, [(0, -14, 4, -8, 2), (.3 * L, -22, 6, -20, 4), (.65 * L, -8, 0, -2, 0)])
    look_at(c, [(0, .9, 0)])
    brows(c, [(0, .8, 12, .5, 10)])
    spread(c, [(0, 2, -12), (.16 * L, 12, 6), (.5 * L, 0, 0), (.6 * L, 4, 26), (.8 * L, 2, 14)])


def side_body(c, L, d):
    k = -d[0]
    c.rot('body', [(0, (-3, 0, 9 * k)), (.3 * L, (-5, 0, 14 * k)), (.6 * L, (-2, 0, 7 * k))])
    c.rot('torso', [(0, (0, 0, 2 * k)), (.26 * L, (-8, 0, 5 * k)), (.6 * L, (4, 0, -5 * k))])
    c.rot('chest', [(0, (0, 0, -3 * k)), (.32 * L, (-5, 0, 2 * k)), (.66 * L, (3, 0, -8 * k))])
    c.rot('head', [(0, (4, 6 * k, -8 * k)), (.16 * L, (9, 6 * k, -10 * k)), (.42 * L, (-2, 6 * k, -14 * k)), (.72 * L, (4, 6 * k, -6 * k))])
    arms(c, [(0, 6, 0, 30, 0), (.28 * L, -30, 8, 8, 8), (.62 * L, 16, -8, 46, -8)])
    ears(c, [(0, 4, -14, 4, 16), (.3 * L, -4, -4, 0, 8), (.65 * L, 10, -22, 8, 22)])
    look_at(c, [(0, .6 * d[0], 0)])
    spread(c, [(0, 2, 10), (.16 * L, 13, 4), (.5 * L, 0, 0), (.6 * L, -4, 14), (.8 * L, -4, -6)])


hopstep('run', .32, (0, -1), 0, run_body)
hopstep('run_back', .34, (0, 1), 0, back_body)
hopstep('strafe_l', .32, (-1, 0), 0, side_body)
m.clip_from('strafe_r', 'strafe_l', mirror=True)

# ================================================================ in the air
# hang: curled into a ball around the question, foot tucked, sole turned to whoever is behind her
AIR = {'body': (-6, 0, 0), 'torso': (-9, 0, 0), 'chest': (-8, 0, 0), 'neck': (4, 0, 0), 'head': (16, 0, 0)}
c = m.clip('air', 1.2, loop=True)
c.key(0, AIR)
c.sway('body', 'x', 2.5, 1.2).sway('body', 'z', 2.5, 1.2, phase=.25).sway('chest', 'x', 2, .6, phase=.1).sway('head', 'z', 4, 1.2, phase=.4)
arms(c, [(0, 34, -14, 34, -14), (.15, 6, -4, 10, -4), (.3, 38, -14, 34, -14), (.45, 8, -4, 8, -4), (.6, 34, -14, 38, -14), (.75, 10, -4, 6, -4), (.9, 36, -14, 34, -14), (1.05, 8, -4, 8, -4)])
ears(c, [(0, 10, 6, 18, 6), (.6, 16, 10, 24, 10)])
brows(c, [(0, .5, 8, .5, 8)])
spread(c, [(0, -6, -26), (.6, -3, -20)])
c.sway('toe1', 'x', 8, .6).pos('pupils', {0: (0, -.4, 0)})
leg(c, [[(0, (0, 6.6, 3.2)), (.6, (0, 6.0, 2.8))]], [[(0, (-56, 0, 0)), (.6, (-49, 0, 0))]], follow=1, bend=(26, -18, -12))
# fall: the foot reaches for the ground, everything else is late
c = m.clip('fall', .8, loop=True)
c.key(0, {'body': (4, 0, 0), 'torso': (6, 0, 0), 'chest': (4, 0, 0), 'neck': (0, 0, 0), 'head': (-14, 0, 0)})
c.sway('body', 'z', 2.5, .8).sway('head', 'z', 3, .4, phase=.3).sway('hips', 'y', .3, .4, channel='pos', bias=2.4)
arms(c, [(0, 58, 6, 52, 6), (.1, 38, 0, 62, 0), (.2, 58, 6, 40, 6), (.3, 38, 0, 60, 0), (.4, 56, 6, 38, 6), (.5, 40, 0, 60, 0), (.6, 58, 6, 40, 6), (.7, 40, 0, 60, 0)])
ears(c, [(0, -26, -6, -14, -6), (.4, -20, -2, -8, -2)])
c.key(0, {'kita1': (-24, 0, 0), 'kita2': (-14, 0, 0), 'kita3': (-12, 0, 0)}).sway('kita3', 'x', 7, .4)
look_at(c, [(0, 0, -.9)])
brows(c, [(0, .7, 10, .4, 8)])
spread(c, [(0, 13, 26), (.4, 9, 20)])
leg(c, [[(0, (0, -3.2, -.6)), (.4, (0, -2.8, -.6))]], [[(0, (7, 0, 0)), (.4, (3, 0, 0))]], follow=1)

# ================================================================ land: 0.1 s of pancake, one bounce, cheeks full again
c = m.clip('land', .4)
c.pos('hips', [(0, (0, 0, 0)), (.07, (0, -5.4, .4), 'out_quad'), (.10, (0, -5.2, .4)), (.20, (0, 1.7, 0), 'in_out_sine'), (.29, (0, -.6, 0)), (.4, (0, 0, 0))])
c.rot('torso', [(0, (4, 0, 0)), (.08, (-22, 0, 0), 'out_quad'), (.20, (10, 0, 0), 'in_out_sine'), (.31, (-3, 0, 0)), (.4, (0, 0, 0))])
c.rot('chest', [(0, (4, 0, 0)), (.10, (-15, 0, 0), 'out_quad'), (.22, (9, 0, 0), 'in_out_sine'), (.33, (-2, 0, 0)), (.4, (0, 0, 0))])
c.rot('head', [(0, (-10, 0, 0)), (.11, (4, 0, 5), 'out_quad'), (.23, (14, 0, -3), 'in_out_sine'), (.33, (-3, 0, 0)), (.4, (0, 0, 0))])
c.squash('chest', [(0, 1.04), (.08, .84, 'out_quad'), (.2, 1.08, 'in_out_sine'), (.3, .98), (.4, 1)])
arms(c, [(0, 50, 0, 50, 0), (.09, -38, 6, -34, 10, 'out_quad'), (.22, 34, -6, 40, -6, 'in_out_sine'), (.4, 0, 0, 0, 0)])
ears(c, [(0, -18, 0, -8, 0), (.10, 8, 10, 8, 12), (.24, -10, -4, -4, -4), (.4, 0, 0, 0, 0)])
squash(c, [(0, 1.05), (.05, .55, 'out_quad'), (.09, .58), (.18, 1.10, 'in_out_sine'), (.27, .97), (.4, 1)])
spread(c, [(0, 8, 22), (.05, 26, 12, 'out_quad'), (.10, 24, 8), (.20, -4, -6), (.4, 0, 0)])
c.scale('pouch_l', [(0, 1), (.09, (1.1, .72, 1.1)), (.17, (1.28, 1.3, 1.22), 'out_back'), (.28, .96), (.4, 1)])
c.scale('pouch_r', [(0, 1), (.10, (1.1, .72, 1.1)), (.19, (1.28, 1.3, 1.22), 'out_back'), (.30, .96), (.4, 1)])
lids(c, [(0, 0, 0), (.07, .7, .8), (.13, .7, .8), (.2, 0, 0), (.4, 0, 0)])
brows(c, [(0, .4, 0, .4, 0), (.08, -.5, -8, -.5, -8), (.2, 1, 12, .9, 10), (.4, 0, 0, 0, 0)])
c.mark('hit', .03)
leg(c)

# ================================================================ dodge: a pirouette, the ears open like a rotor
c = m.clip('dodge', .45)
c.rot('body', [(0, (0, 0, 0)), (.07, (-8, -34, 0), 'out_quad'), (.36, (-10, 336, 0), 'in_out_sine'), (.4495, (0, 360, 0), 'out_sine'), (.45, (0, 0, 0), 'linear')])
c.pos('root', [(0, 0), (.06, 0), (.2, (0, 5.5, 0), 'out_quad'), (.36, 0, 'in_quad'), (.45, 0)])
c.pos('hips', [(0, 0), (.06, (0, -4, 0), 'out_quad'), (.15, (0, 1, 0)), (.37, (0, -3.4, 0), 'in_quad'), (.45, 0)])
c.rot('torso', [(0, 0), (.07, (-16, 0, 0)), (.2, (-10, 0, 0)), (.37, (-14, 0, 0)), (.45, 0)])
c.rot('chest', [(0, 0), (.07, (-10, 14, 0)), (.2, (-14, 0, 0)), (.38, (-4, -14, 0)), (.45, 0)])
c.rot('head', [(0, 0), (.07, (-10, 24, 0)), (.2, (-14, 10, 0)), (.38, (6, -20, 0)), (.45, 0)])
arms(c, [(0, 0, 0, 0, 0), (.07, -20, 40, -30, -30), (.17, 40, -8, 40, -8), (.33, 34, -10, 34, -10), (.45, 0, 0, 0, 0)])
ears(c, [(0, 0, 0, 0, 0), (.07, 14, -6, 14, -6), (.18, 26, 74, 30, 70, 'out_cubic'), (.33, 24, 66, 28, 62), (.45, 0, 0, 0, 0)])
c.add('ear_r4', bump(.08, .42, (46, 0, 0)), 'rot')
lids(c, [(0, 0, 0), (.08, 1, 1), (.33, 1, 1), (.42, 0, 0)])
spread(c, [(0, 0, 0), (.08, 12, 4), (.2, -4, -30), (.35, 12, 14), (.45, 0, 0)])
squash(c, [(0, 1), (.06, .75), (.14, 1), (.36, 1), (.39, .75), (.45, 1)])
leg(c, [[(0, 0), (.08, 0), (.21, (0, 8.5, 1), 'out_quad'), (.35, 0, 'in_quad'), (.45, 0)]],
    [[(0, 0), (.08, (0, -20, 0)), (.2, (-46, 130, 0)), (.35, (6, 325, 0)), (.42, (0, 360, 0)), (.4495, (0, 360, 0)), (.45, 0, 'linear')]])

# ================================================================ primary: spit. The snout is the pipe, the cheeks are the bellows
c = m.clip('primary', .12)
c.pos('head', [(0, 0), (.03, (0, .3, -2.2), 'out_quad'), (.07, (0, 0, .9), 'in_out_sine'), (.12, 0)])
c.rot('head', [(0, 0), (.03, (-6, 0, 0), 'out_quad'), (.07, (5, 0, 0), 'in_out_sine'), (.12, 0)])
c.scale('nose', [(0, 1), (.03, (.84, .84, 1.6), 'out_quad'), (.075, (1.12, 1.12, .8), 'in_out_sine'), (.12, 1)])
c.rot('nose', [(0, 0), (.03, (-6, 0, 0)), (.08, (8, 0, 0)), (.12, 0)])
for n in 'lr':
    c.scale('pouch_' + n, [(0, 1), (.03, (.72, .78, 1.06), 'out_quad'), (.075, (1.18, 1.14, 1), 'in_out_sine'), (.12, 1)])
c.scale('lid_r', [(0, (1, 1.8, 1)), (.03, (1, 2.8, 1)), (.12, (1, 1.8, 1))])
c.pos('brow_l', [(0, (0, .2, 0)), (.03, (0, .8, 0)), (.12, (0, .2, 0))]).pos('brow_r', [(0, (0, -.5, 0)), (.03, (0, -.8, 0)), (.12, (0, -.5, 0))])
c.mark('fire', .03)

# ================================================================ secondary: the stamp. Knee to the chin, then a nail from heaven
c = m.clip('secondary', .3)
c.rot('body', [(0, 0), (.06, (-10, 0, 0), 'out_quad'), (.12, (6, 0, 0), 'in_quad'), (.3, (3, 0, 0))])
c.rot('torso', [(0, 0), (.06, (-22, 0, 0), 'out_quad'), (.12, (16, 0, 0), 'in_quad'), (.3, (12, 0, 0))])
c.rot('chest', [(0, 0), (.06, (-18, 0, 0), 'out_quad'), (.13, (12, 0, 0), 'in_quad'), (.3, (10, 0, 0))])
c.rot('head', [(0, 0), (.06, (-12, 0, 0), 'out_quad'), (.14, (-26, 0, 0), 'in_quad'), (.3, (-24, 0, 0))])
c.scale('chest', [(0, 1), (.06, (1.08, .88, 1.08)), (.12, (.93, 1.16, .93), 'in_quad'), (.3, (.96, 1.08, .96))])
c.pos('hips', [(0, 0), (.06, (0, 1.5, 0)), (.12, (0, 4.4, 0), 'in_quad'), (.3, (0, 3.8, 0))])
arms(c, [(0, 0, 0, 0, 0), (.06, -40, 30, -40, 30, 'out_quad'), (.13, 74, 0, 74, 0, 'in_quad'), (.3, 66, 0, 66, 0)])
ears(c, [(0, 0, 0, 0, 0), (.06, 30, 6, 30, 6), (.13, -34, -8, -22, -8, 'in_quad'), (.3, -28, -8, -16, -8)])
c.key(.06, {'kita1': (10, 0, 0)}).key(.13, {'kita1': (-46, 0, 0), 'kita2': (-20, 0, 0), 'kita3': (-20, 0, 0)}, 'in_quad').key(.3, {'kita1': (-40, 0, 0), 'kita2': (-16, 0, 0), 'kita3': (-14, 0, 0)})
lids(c, [(0, 0, 0), (.05, .55, .7), (.13, 0, .2), (.3, 0, .2)])
brows(c, [(0, 0, 0, 0, 0), (.05, -1, -16, -.8, -16), (.3, -.8, -14, -.6, -14)])
look_at(c, [(0, 0, 0), (.06, 0, -.9), (.3, 0, -.9)])
spread(c, [(0, 0, 0), (.06, -8, -34, 'out_quad'), (.12, 22, 30, 'in_quad'), (.3, 18, 22)])
c.scale('foot', [(0, 1), (.12, 1.0), (.14, (1.14, 1.14, 1.14), 'out_quad'), (.3, (1.1, 1.1, 1.1))])
c.mark('fire', .12)
leg(c, [[(0, 0), (.065, (0, 7, 1.5), 'out_quad'), (.12, (0, -4.2, -.4), 'in_quad'), (.3, (0, -3.6, -.4))]],
    [[(0, 0), (.065, (-30, 0, 0), 'out_quad'), (.12, (4, 0, 0), 'in_quad'), (.3, (3, 0, 0))]], follow=1, bend=(10, -10, 0))

# ================================================================ reload: stuffs both cheeks, crunch, crunch
c = m.clip('reload', .5)
c.rot('head', [(0, 0), (.1, (17, 0, 0), 'out_quad'), (.2, (-9, 0, 5), 'in_out_sine'), (.29, (5, 0, -5)), (.38, (-4, 0, 3)), (.5, 0)])
c.rot('chest', [(0, 0), (.1, (6, 0, 0)), (.22, (-5, 0, 0)), (.5, 0)])
arms(c, [(0, 0, 0, 0, 0), (.08, -16, 56, -16, 56, 'out_quad'), (.15, 6, 88, 6, 88), (.26, 2, 84, 10, 86), (.34, 10, 86, 2, 84), (.5, 0, 0, 0, 0)])
c.rot('jaw', [(0, 0), (.08, (-30, 0, 0), 'out_quad'), (.16, (4, 0, 0)), (.23, (-12, 0, 0)), (.29, (3, 0, 0)), (.35, (-9, 0, 0)), (.42, 0)])
for n, a, b in (('l', 1.32, 1.1), ('r', 1.14, 1.3)):
    c.scale('pouch_' + n, [(0, 1), (.08, .82), (.17, 1.34, 'out_back'), (.26, a), (.34, b), (.42, 1.05), (.5, 1)])
c.rot('snout', [(0, 0), (.08, (12, 0, 0)), (.17, (-6, 0, 0)), (.26, (0, 0, 5)), (.34, (0, 0, -5)), (.5, 0)])
lids(c, [(0, 0, 0), (.09, .9, .9), (.17, .9, .9), (.24, 0, 0), (.5, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.1, .9, 8, .9, 8), (.3, .3, 10, .3, 10), (.5, 0, 0, 0, 0)])
c.mark('fire', .17)

# ================================================================ bounce: thanks for the head!
c = m.clip('bounce', .3)
c.pos('hips', [(0, (0, -1.5, 0)), (.05, (0, -5, 0), 'out_quad'), (.13, (0, 3.2, 0), 'in_out_sine'), (.3, (0, .6, 0))])
c.rot('body', [(0, 0), (.05, (-6, 0, 0)), (.14, (8, 0, -5), 'in_out_sine'), (.3, (-2, 0, 0))])
c.rot('torso', [(0, 0), (.05, (-22, 0, 0), 'out_quad'), (.14, (20, 0, 0), 'in_out_sine'), (.3, (-6, 0, 0))])
c.rot('chest', [(0, 0), (.06, (-12, 0, 0), 'out_quad'), (.15, (16, 0, 0), 'in_out_sine'), (.3, (-6, 0, 0))])
c.rot('head', [(0, (-8, 0, 0)), (.06, (-12, 0, 0)), (.17, (22, 0, 14), 'in_out_sine'), (.3, (12, 0, 4))])
arms(c, [(0, 20, 0, 20, 0), (.05, -44, 10, -44, 10, 'out_quad'), (.15, 78, -10, 78, -10, 'in_out_sine'), (.3, 34, -14, 34, -14)])
ears(c, [(0, 0, 0, 0, 0), (.05, -8, 0, -4, 0), (.15, 40, 4, 44, 4), (.3, 12, 6, 18, 6)])
squash(c, [(0, .9), (.04, .6, 'out_quad'), (.12, 1.12), (.3, 1)])
spread(c, [(0, 14, 16), (.04, 26, 6), (.13, -6, -34), (.3, -6, -24)])
lids(c, [(0, .3, .3), (.05, .8, .8), (.14, 0, 0), (.3, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.14, 1.1, 14, 1, 12), (.3, .5, 8, .5, 8)])
c.rot('jaw', [(0, 0), (.05, 0), (.14, (-26, 0, 0)), (.24, (-20, 0, 0)), (.3, 0)])
c.mark('hit', .04)
leg(c, [[(0, (0, 1.5, 0)), (.05, (0, 5, 0), 'out_quad'), (.13, (0, -3.4, .8), 'in_out_sine'), (.3, (0, 4.6, 2.4))]],
    [[(0, 0), (.06, (0, 0, 0)), (.14, (-52, 0, 0)), (.3, (-42, 0, 0))]], follow=1, bend=(10, -10, 0))

# ================================================================ a1 the umbrella: flat on her back, foot up, hands on the shin like on a handle
LIE = {'body': dict(rot=(78, 0, 0), pos=(0, -7.4, 3)), 'torso': (-10, 0, 0), 'chest': (-12, 0, 0), 'neck': (-14, 0, 0), 'head': (-32, 0, 0),
       'kita1': (-66, 26, 0), 'kita2': (-24, 0, 0), 'kita3': (-20, 0, 0), 'kita4': (-10, 0, 0)}
UP, UPR = (0, 20.2, -2.4), (148, 0, 0)                            # sole point and foot angle: covers from the front edge to over the head
c = m.clip('a1', .25)
c.key(0, 'rest').key(.05, {'body': dict(rot=(-10, 0, 0), pos=(0, -1.5, 0)), 'torso': (-14, 0, 0), 'chest': (-8, 0, 0), 'neck': (0, 0, 0), 'head': (6, 0, 0)}, 'out_quad')
c.key(.17, LIE, 'in_quad', amount=1.04).key(.21, LIE, 'out_quad', amount=.96).key(.25, LIE)
arms(c, [(0, 0, 0, 0, 0), (.08, 60, 0, 60, 0), (.17, 20, -10, 20, -10), (.25, -58, 62, -58, 62, 'out_back')])
ears(c, [(0, 0, 0, 0, 0), (.08, -20, 0, -20, 0), (.17, 30, 40, 20, 44, 'in_quad'), (.25, 16, 34, 10, 40)])
lids(c, [(0, 0, 0), (.1, 0, 0), (.16, .9, .9), (.25, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.1, 1, 12, 1, 12), (.25, .3, 4, .3, 4)])
look_at(c, [(0, 0, 0), (.25, 0, .5)])
spread(c, [(0, 0, 0), (.1, 4, 26), (.18, 20, 0, 'in_quad'), (.25, 15, 6)])
c.scale('foot', [(0, 1), (.12, .95), (.19, (1.22, 1, 1.18), 'out_back'), (.25, (1.15, 1, 1.12))])
c.mark('hit', .17)
leg(c, [[(0, 0), (.05, (0, .5, -1)), (.11, (0, 11, -15), 'in_out_sine'), (.18, (0, UP[1] + 1, UP[2]), 'out_quad'), (.25, UP)]],
    [[(0, 0), (.05, (14, 0, 0)), (.11, (84, 0, 0), 'in_out_sine'), (.18, (154, 0, 0), 'out_quad'), (.25, UPR)]])

c = m.clip('a1_loop', 1.0, loop=True)
c.key(0, LIE)
c.sway('body', 'x', 2.2, 1.0).sway('body', 'z', 2, 1.0, phase=.25).sway('head', 'z', 4, 1.0, phase=.4).sway('head', 'y', 9, 1.0, phase=.1)
arms(c, [(0, -58, 62, -58, 62), (.5, -55, 65, -61, 60)])
ears(c, [(0, 16, 34, 10, 40), (.5, 20, 38, 14, 36)])
look_at(c, [(0, -.6, .4), (.42, -.6, .4), (.5, .7, .4), (.92, .7, .4)])
brows(c, [(0, .3, 4, .3, 4), (.5, .6, 8, .1, 0)])
blink(c, .46)
spread(c, [(0, 15, 6), (.5, 12, 8)])
for i, n in enumerate(TOE):
    c.add(n, bump(.12 + i * .07, .30 + i * .07, (-20, 0, 0)), 'rot')
c.scale('foot', [(0, (1.15, 1, 1.12)), (.5, (1.17, .97, 1.14))])
leg(c, [[(0, UP), (.25, (.7, UP[1] + .5, UP[2])), (.5, UP), (.75, (-.7, UP[1] + .4, UP[2]))]], [[(0, UPR), (.5, (UPR[0] + 5, 0, 3))]])

c = m.clip('a1_end', .35)
c.key(0, LIE).key(.07, LIE, 'out_quad', amount=1.1)
c.key(.14, {'body': dict(rot=(66, 0, 0), pos=(0, -3.4, 1)), 'torso': (14, 0, 0), 'chest': (10, 0, 0), 'neck': (0, 0, 0), 'head': (8, 0, 0)}, 'in_out_quad')
c.key(.25, {'body': dict(rot=(20, 0, 0), pos=(0, 1.5, 0)), 'torso': (-16, 0, 0), 'chest': (-14, 0, 0), 'neck': (-6, 0, 0), 'head': (-12, 0, 0)}, 'in_out_sine').key(.35, 'rest', 'out_sine')
arms(c, [(0, -58, 62, -58, 62), (.07, -66, 70, -66, 70), (.14, 30, -24, 30, -24, 'in_out_quad'), (.25, 50, 0, 50, 0), (.35, 0, 0, 0, 0)])
ears(c, [(0, 16, 34, 10, 40), (.14, 40, 20, 34, 24), (.25, -16, 0, -10, 0), (.35, 0, 0, 0, 0)])
lids(c, [(0, 0, 0), (.06, .8, .8), (.13, 0, 0), (.35, 0, 0)])
brows(c, [(0, .3, 4, .3, 4), (.07, -1, -14, -1, -14), (.15, 1, 14, 1, 14), (.35, 0, 0, 0, 0)])
spread(c, [(0, 15, 6), (.07, 24, 22), (.14, 10, -30, 'in_out_quad'), (.25, 6, 10), (.35, 0, 0)])
c.scale('foot', [(0, (1.15, 1, 1.12)), (.07, (1.25, .75, 1.2)), (.14, (.95, 1.25, .95), 'in_out_quad'), (.25, 1), (.35, 1)])
c.mark('fire', .13)
leg(c, [[(0, UP), (.07, (0, 13.5, -3)), (.14, (0, 23.4, -2), 'in_out_quad'), (.25, (0, 7, -12), 'in_out_sine'), (.32, (0, .2, -1), 'in_quad'), (.35, 0)]],
    [[(0, UPR), (.07, (150, 0, 0)), (.14, (158, 0, 0)), (.25, (50, 0, 0), 'in_out_sine'), (.33, (4, 0, 0)), (.35, 0)]])

# ================================================================ a2 what have you got there? Nose first, everything else is dragged along
c = m.clip('a2', 1.0)
c.key(0, 'rest').key(.09, {'body': dict(rot=(-6, 0, 0), pos=(0, -4.6, 1)), 'torso': (-20, 0, 0), 'chest': (-14, 0, 0), 'neck': (-6, 0, 0), 'head': (12, 0, 0)}, 'out_quad')
FLY = {'body': dict(rot=(-56, 0, 0), pos=(0, 5, 0)), 'torso': (18, 0, 0), 'chest': (16, 0, 0), 'neck': dict(rot=(14, 0, 0), pos=(0, .4, -1.6)), 'head': dict(rot=(24, 0, 0), pos=(0, 0, -1.2))}
c.key(.17, FLY, 'in_out_quad', amount=1.12).key(.3, FLY).key(.78, FLY, 'linear', amount=.94)
c.key(1.0, {'body': dict(rot=(4, 0, 0), pos=(0, 3, 0)), 'torso': (0, 0, 0), 'chest': (4, 0, 0), 'neck': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'head': dict(rot=(-10, 0, 0), pos=(0, 0, 0))}, 'in_out_sine')
c.rot('snout', [(0, 0), (.2, (8, 0, 0))] + [(.26 + i * .07, ((10, -4)[i % 2], (7, -7)[i // 2 % 2], 0)) for i in range(8)] + [(.9, 0)])
c.scale('nose', [(0, 1), (.2, (1, 1, 1.25)), (.8, (1, 1, 1.25)), (1.0, 1)])
arms(c, [(0, 0, 0, 0, 0), (.09, -40, -30, -40, -30, 'out_quad'), (.18, -8, 74, -8, 74, 'in_out_quad'), (.32, 14, 66, -16, 80), (.46, -16, 80, 14, 66), (.6, 14, 66, -16, 80), (.74, -10, 78, 8, 68), (1.0, 40, 0, 40, 0)])
ears(c, [(0, 0, 0, 0, 0), (.09, -14, 0, -14, 0), (.19, 52, -6, 74, -8, 'in_out_quad'), (.78, 46, -2, 66, -4), (1.0, -16, 0, -8, 0)])
c.key(.2, {'kita1': (-20, 0, 0), 'kita2': (-18, 0, 0), 'kita3': (-20, 0, 0)}).key(1.0, {'kita1': (-16, 0, 0), 'kita2': (-8, 0, 0), 'kita3': (-6, 0, 0)}).sway('kita3', 'x', 8, .22, start=.2, end=.9)
lids(c, [(0, 0, 0), (.08, .5, .5), (.16, 0, 0), (1.0, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.18, 1.2, 14, -.1, -4), (.8, 1.1, 14, 0, -2), (1.0, .5, 6, .3, 6)])
look_at(c, [(0, 0, 0), (.15, 0, -.4), (.36, -.6, -.4), (.56, .6, -.5), (.8, 0, -.8), (1.0, 0, -.6)])
squash(c, [(0, 1), (.08, .72, 'out_quad'), (.15, 1.08), (.3, 1), (1.0, 1)])
spread(c, [(0, 0, 0), (.08, 16, 4), (.15, -6, -36), (.3, 4, -20), (.45, 10, -4), (.6, 4, -22), (.78, 8, -6), (1.0, 14, 24)])
c.mark('fire', .13)
leg(c, [[(0, 0), (.10, 0), (.17, (0, 9.5, 11), 'in_out_quad'), (.3, (0, 13, 15)), (.78, (0, 12.4, 14.6)), (1.0, (0, 0, -1), 'in_out_sine')]],
    [[(0, 0), (.10, (-8, 0, 0)), (.17, (-74, 0, 0), 'in_out_quad'), (.3, (-104, 0, 0)), (.78, (-98, 0, 0)), (1.0, (7, 0, 0), 'in_out_sine')]])

# optional: the look into somebody's pocket after landing
c = m.clip('a2_end', .6)
c.key(0, 'rest').key(.12, {'body': (-14, 0, 0), 'torso': (8, 0, 0), 'chest': (-6, 0, 0), 'neck': dict(rot=(-8, 0, 0), pos=(0, -1, -2)), 'head': dict(rot=(-4, 0, 22), pos=(0, -1, -1.5))}, 'out_back')
c.key(.30, {'body': (-16, 0, 0), 'torso': (8, 0, 0), 'chest': (-6, 0, 0), 'neck': dict(rot=(-8, 0, 0), pos=(0, -1, -2)), 'head': dict(rot=(-6, 0, -20), pos=(0, -1, -2))}, 'in_out_back')
c.key(.44, {'body': (8, 0, 0), 'torso': (6, 0, 0), 'chest': (10, 0, 0), 'neck': dict(rot=(4, 0, 0), pos=(0, 0, 0)), 'head': dict(rot=(10, 0, 0), pos=(0, 0, 0))}, 'out_back').key(.6, 'rest')
c.pos('hips', [(0, (0, -3, 0)), (.14, (0, -2.5, 0)), (.32, (0, -3, 0)), (.44, (0, 1.6, 0), 'out_quad'), (.6, 0)])
arms(c, [(0, 0, 0, 0, 0), (.12, -20, 60, -44, 20), (.3, -44, 20, -20, 60), (.44, 60, 0, 60, 0, 'out_back'), (.6, 0, 0, 0, 0)])
ears(c, [(0, 0, 0, 0, 0), (.12, -16, 0, 24, 14), (.3, 24, 10, -20, 0), (.44, -30, 0, -26, 0, 'out_back'), (.6, 0, 0, 0, 0)])
c.rot('snout', [(0, 0), (.1, (10, 0, 0)), (.16, (-6, 0, 0)), (.22, (10, 0, 0)), (.28, (-6, 0, 0)), (.34, (10, 0, 0)), (.44, 0)])
brows(c, [(0, 0, 0, 0, 0), (.12, 1.2, 14, -.4, -8), (.3, -.4, -8, 1.2, 14), (.44, 1.4, 16, 1.4, 16), (.6, 0, 0, 0, 0)])
look_at(c, [(0, 0, 0), (.1, -.4, -.8), (.28, .4, -.8), (.42, 0, 0)])
squash(c, [(0, .85), (.1, 1), (.6, 1)])
spread(c, [(0, 12, 8), (.12, 6, -6), (.34, 6, -6), (.46, 0, 12), (.6, 0, 0)])
c.mark('hit', .12)
leg(c)

# ================================================================ a3 the cap: both ears lie back like a spoon ... and let go
c = m.clip('a3', .5)
c.rot('chest', [(0, 0), (.17, (13, 0, 0), 'out_cubic'), (.21, (14, 0, 0)), (.27, (-16, 0, 0), 'in_quad'), (.34, (-10, 0, 0)), (.5, 0)])
c.rot('neck', [(0, 0), (.17, (8, 0, 0), 'out_cubic'), (.27, (-10, 0, 0), 'in_quad'), (.5, 0)])
c.rot('head', [(0, 0), (.17, (20, 0, 0), 'out_cubic'), (.21, (22, 0, 0)), (.27, (-26, 0, 0), 'in_quad'), (.35, (-14, 0, 6)), (.42, (4, 0, -6)), (.5, 0)])
ears(c, [(0, 0, 0, 0, 0), (.10, 62, -30, 66, -26, 'out_quad'), (.17, 86, -34, 90, -30, 'out_sine'), (.21, 92, -34, 96, -30, 'linear'), (.27, -84, -20, -84, -18, 'in_quad'),
         (.31, -112, -6, -118, -6, 'out_quad'), (.4, -40, 6, -30, 6), (.5, 0, 0, 0, 0)])
for n, v in (('ear_r3', (34, 0, 12)), ('ear_r4', (58, 0, 8)), ('ear_r5', (24, 0, 0)), ('ear_l4', (-8, 0, -8)), ('ear_l5', (-14, 0, -10))):    # the folded ear stands to attention
    c.add(n, track(c, [(0, 0), (.10, v, 'out_quad'), (.27, v), (.40, 0)]), 'rot')
arms(c, [(0, 0, 0, 0, 0), (.17, -30, 34, 50, -30, 'out_cubic'), (.27, 40, -50, -24, 40, 'in_quad'), (.5, 0, 0, 0, 0)])
lids(c, [(0, 0, 0), (.14, .3, .9), (.24, .3, .9), (.30, 1, 1), (.40, 0, 0), (.5, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.15, .8, 8, -1, -12), (.27, -.6, -10, -1, -12), (.42, 1, 12, .8, 10), (.5, 0, 0, 0, 0)])
c.scale('prop_kapsel', [(0, .25), (.09, 1, 'out_back'), (.5, 1)]).rot('prop_kapsel', [(0, 0), (.27, 0), (.28, (0, 0, 40))])
c.mark('show prop_kapsel', 0).mark('fire', .26).mark('hide prop_kapsel', .26)

# ================================================================ ult: open the moon
c = m.clip('ult', .5)
LOW = {'body': dict(rot=(-4, 0, 0), pos=(0, 0, 0)), 'torso': (-24, 0, 0), 'chest': dict(rot=(-20, 0, 0), scale=(1.06, .88, 1.06)), 'neck': (-6, 0, 0), 'head': (28, 0, 0)}
SHOOT = {'body': dict(rot=(6, 0, 0), pos=(0, 4, 0)), 'torso': (18, 0, 0), 'chest': dict(rot=(30, 0, 0), scale=(.90, 1.20, .90)), 'neck': (30, 0, 0), 'head': (30, 0, 0)}
c.key(0, 'rest').key(.14, LOW, 'out_cubic').key(.27, LOW, 'linear', amount=1.08).key(.34, SHOOT, 'in_quad').key(.5, SHOOT, 'out_quad', amount=.92)
c.pos('hips', [(0, 0), (.14, (0, -5.2, 0), 'out_cubic'), (.27, (0, -5.7, 0), 'linear'), (.34, (0, 3.4, 0), 'in_quad'), (.5, (0, 3, 0))])
c.shake('chest', (2.5, 0, 3), freq=16, start=.10, end=.27, decay=.6)
arms(c, [(0, 0, 0, 0, 0), (.14, -34, -44, -34, -44, 'out_cubic'), (.27, -40, -52, -40, -52), (.34, -74, 8, -74, 8, 'in_quad'), (.5, -70, 0, -70, 0)])
ears(c, [(0, 0, 0, 0, 0), (.14, 26, 10, 26, 10), (.27, 34, 14, 34, 14), (.34, 60, -10, 80, -10, 'in_quad'), (.5, 70, -12, 92, -12)])
c.key(.14, {'kita1': (-8, 0, 0)}).key(.34, {'kita1': (30, 0, 0), 'kita2': (10, 0, 0)}, 'in_quad').key(.5, {'kita1': (34, 0, 0), 'kita2': (12, 0, 0)})
lids(c, [(0, 0, 0), (.06, 1, 1), (.14, 1, 1), (.18, 0, 0), (.5, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.14, -.8, -16, -.6, -14), (.27, -.9, -18, -.7, -16), (.36, .9, 8, .9, 8), (.5, .8, 6, .8, 6)])
look_at(c, [(0, 0, 0), (.16, 0, .7), (.5, 0, .6)])
squash(c, [(0, 1), (.13, .74, 'out_cubic'), (.27, .66, 'linear'), (.33, 1.15, 'in_quad'), (.5, 1.05)])
spread(c, [(0, 0, 0), (.14, 18, 4), (.27, 24, 2), (.34, -8, -40, 'in_quad'), (.5, -8, -34)])
c.mark('show pupils_glow', .16).mark('fire', .30)
leg(c, [[(0, 0), (.29, 0), (.35, (0, 5, 1), 'in_quad'), (.5, (0, 6, 2.5))]], [[(0, 0), (.28, 0), (.34, (-58, 0, 0), 'in_quad'), (.5, (-70, 0, 0))]])

# ult_loop: she rides the broken corner of the moon down, nose over the edge. The chunk (hopsa_odlamek) hangs on socket `odlamek`
DIVE = {'body': dict(rot=(-104, 0, 0), pos=(0, 21.5, 4)), 'torso': (10, 0, 0), 'chest': (14, 0, 0), 'neck': (6, 0, 0), 'head': (18, 0, 0),
        'kita1': (-30, 0, 0), 'kita2': (-24, 0, 0), 'kita3': (-20, 0, 0)}
c = m.clip('ult_loop', .5, loop=True)
c.key(0, DIVE)
c.sway('body', 'z', 3, .5).sway('body', 'x', 2, .25, phase=.1).sway('head', 'z', 4, .25, phase=.3).sway('head', 'x', 3, .5)
c.sway('kita1', 'z', 10, .25).sway('kita2', 'z', 12, .25, phase=.15).sway('kita4', 'z', 14, .25, phase=.3)
arms(c, [(0, 6, 34, 6, 34), (.25, 2, 38, 10, 30)])
ears(c, [(0, 74, 10, 100, 12), (.12, 60, 16, 88, 18), (.25, 78, 8, 104, 8), (.37, 62, 14, 90, 16)])
brows(c, [(0, .9, 10, .9, 10)])
look_at(c, [(0, 0, .3)])
c.key(0, {'jaw': (-24, 0, 0)}).sway('jaw', 'x', 5, .25)
spread(c, [(0, 10, 10), (.25, 16, -6)])
leg(c, [[(0, (0, 33, 19)), (.12, (1.4, 32.4, 19)), (.25, (0, 33, 19)), (.37, (-1.4, 32.4, 19))]], [[(0, (-128, 0, 6)), (.25, (-120, 0, -6))]])

# ult_end: a head stand nobody ordered, then the world turns without her
c = m.clip('ult_end', .7)
HEADST = {'body': dict(rot=(-158, 0, 0), pos=(0, .5, 0)), 'torso': (0, 0, 0), 'chest': dict(rot=(6, 0, 0), scale=1), 'neck': (0, 0, 0), 'head': (-24, 0, 0)}
c.key(0, HEADST).key(.05, {**HEADST, 'body': dict(rot=(-160, 0, 0), pos=(0, -1.8, 0)), 'chest': dict(rot=(-16, 0, 0), scale=(1.12, .78, 1.12))}, 'out_quad')
c.key(.14, {**HEADST, 'body': dict(rot=(-150, 0, 0), pos=(0, 1.2, 0)), 'chest': dict(rot=(8, 0, 0), scale=(.96, 1.08, .96))})
c.key(.32, {'body': dict(rot=(-30, 0, 8), pos=(0, 1, 1)), 'torso': (-14, 0, 0), 'chest': dict(rot=(-14, 0, 0), scale=1), 'neck': (-8, 0, 0), 'head': (-20, 0, 14)}, 'in_quad')
c.key(.40, {'body': dict(rot=(10, 0, -10), pos=(0, 0, 0)), 'torso': (-4, 0, 0), 'chest': dict(rot=(4, 0, -6), scale=1), 'neck': (0, 0, 0), 'head': (4, 0, -20)}, 'out_quad')
c.key(.52, {'body': dict(rot=(-7, 0, 9), pos=(0, 0, 0)), 'torso': (0, 0, 0), 'chest': dict(rot=(-4, 0, 6), scale=1), 'neck': (0, 0, 0), 'head': (-4, 0, 18)}).key(.7, 'rest')
c.pos('hips', [(0, 0), (.32, (0, -4.6, 0)), (.36, (0, -5, 0)), (.46, (0, 1, 0)), (.56, (0, -.8, 0)), (.7, 0)])
arms(c, [(0, 40, 20, 40, 20), (.05, 70, 0, 70, 0, 'out_quad'), (.2, 30, 0, 30, 0), (.34, -30, 0, -30, 0), (.44, 60, 0, -20, 0), (.54, -20, 0, 60, 0), (.7, 0, 0, 0, 0)])
ears(c, [(0, 60, 10, 80, 10), (.05, -40, 30, -30, 30, 'out_quad'), (.3, 30, 6, 40, 6), (.38, -30, 20, -40, 26), (.5, 24, 30, 30, 30), (.7, 0, 0, 0, 0)])
lids(c, [(0, 0, 0), (.04, 1, 1), (.3, 1, 1), (.38, .2, .6), (.5, .6, .2), (.62, 0, 0), (.7, 0, 0)])
brows(c, [(0, .8, 10, .8, 10), (.05, -1, -10, -1, -10), (.4, 1.2, 16, -.6, -10), (.52, -.6, -10, 1.2, 16), (.7, 0, 0, 0, 0)])
for n, s in (('l', 1), ('r', -1)):
    c.add('pupil_' + n, lambda t, s=s: np.stack([s * .8 * np.sin(2 * np.pi * 4 * (t - .34)), .9 * np.cos(2 * np.pi * 4 * (t - .34)) - .9 * (t < .34) * 0, -.12 + 0 * t], -1)
          * (np.clip((t - .30) / .06, 0, 1) * np.clip((.68 - t) / .1, 0, 1))[:, None], 'pos')
squash(c, [(0, 1), (.30, 1), (.345, .62, 'out_quad'), (.45, 1.08), (.55, 1), (.7, 1)])
spread(c, [(0, 10, 10), (.05, 24, 20, 'out_quad'), (.2, 4, -20), (.30, 8, 20), (.345, 22, 8), (.5, 0, -4), (.7, 0, 0)])
c.mark('hit', .02).mark('hide pupils_glow', .05).mark('step', .32)
leg(c, [[(0, (0, 27.5, 1)), (.05, (0, 25, 2), 'out_quad'), (.16, (0, 25.5, 6)), (.25, (0, 13, 13), 'in_quad'), (.32, (0, 0, 1), 'linear'), (.7, 0)]],
    [[(0, (-168, 0, 0)), (.05, (-176, 0, 0)), (.16, (-150, 0, 0)), (.25, (-70, 0, 0), 'in_quad'), (.32, 0, 'linear'), (.7, 0)]])

# ================================================================ hit, stun, death, spawn
c = m.clip('hit', .3)
c.rot('chest', [(0, 0), (.045, (13, 0, 9), 'out_quad'), (.13, (-6, 0, -5)), (.3, 0)])
c.rot('head', [(0, 0), (.05, (20, 14, 16), 'out_quad'), (.15, (-9, -6, -9)), (.23, (3, 0, 3)), (.3, 0)])
c.scale('chest', [(0, 1), (.045, (1.06, .92, 1.06), 'out_quad'), (.13, (.98, 1.04, .98)), (.3, 1)])
arms(c, [(0, 0, 0, 0, 0), (.05, 58, -10, 46, -20, 'out_quad'), (.16, -14, 8, -14, 8), (.3, 0, 0, 0, 0)])
ears(c, [(0, 0, 0, 0, 0), (.05, -34, 22, -30, 30, 'out_quad'), (.16, 16, 0, 16, 0), (.3, 0, 0, 0, 0)])
lids(c, [(0, 0, 0), (.035, 1, 1), (.12, 1, 1), (.18, .2, .2), (.3, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.05, -.9, -16, -.7, -16), (.2, .4, 8, .4, 8), (.3, 0, 0, 0, 0)])
c.rot('jaw', [(0, 0), (.05, (-26, 0, 0)), (.18, (-8, 0, 0)), (.3, 0)])

c = m.clip('stun', 1.2, loop=True)
c.key(0, {'torso': (-8, 0, 0), 'chest': (-8, 0, 0), 'neck': (-6, 0, 0), 'head': (-8, 0, 0), 'jaw': (-22, 0, 0)})
c.sway('body', 'x', 9, 1.2).sway('body', 'z', 9, 1.2, phase=.25).sway('chest', 'x', 7, 1.2, phase=.12).sway('chest', 'z', 7, 1.2, phase=.37)
c.sway('head', 'x', 11, 1.2, phase=.24).sway('head', 'z', 14, 1.2, phase=.49).sway('hips', 'y', .7, .6, bias=-1.8, channel='pos').sway('jaw', 'x', 6, .6)
arms(c, [(0, -50, 10, -40, 0), (.3, -58, 0, -30, 14), (.6, -40, -8, -52, 6), (.9, -30, 6, -60, -4)])
ears(c, [(0, 22, 46, 24, 40), (.3, 6, 62, 10, 30), (.6, 26, 40, 30, 46), (.9, 40, 26, 40, 62)])
lids(c, [(0, .45, .3), (.6, .3, .55)])
brows(c, [(0, .9, 14, -.2, 6), (.6, 0, 8, .8, 14)])
for n, s in (('l', 1), ('r', -1)):
    c.add('pupil_' + n, lambda t, s=s: np.stack([s * .85 * np.sin(2 * np.pi * t / .6), .35 + .8 * np.cos(2 * np.pi * t / .6), 0 * t - .14], -1), 'pos')
spread(c, [(0, 8, 2), (.3, 14, 10), (.6, 8, 2), (.9, 14, 10)])
leg(c, 0, [[(0, (0, 0, 0)), (.3, (3, 0, 3)), (.6, 0), (.9, (-3, 0, -3))]])

# death: the question gets its answer. "?" straightens into "!" and falls over
STIFF = {'torso': (-10, 0, 0), 'chest': dict(rot=(26, 0, 0), scale=(.95, 1.1, .95)), 'neck': (34, 0, 0), 'head': (-22, 0, 0)}
c = m.clip('death', 1.8)
c.key(0, 'rest').key(.07, {'torso': (6, 0, 0), 'chest': dict(rot=(12, 0, 8), scale=(1.05, .92, 1.05)), 'neck': (4, 0, 0), 'head': (16, 0, 18)}, 'out_quad')
c.key(.24, {'torso': (-10, 0, 8), 'chest': dict(rot=(-10, 0, 8), scale=1), 'neck': (0, 0, 0), 'head': (0, 0, -16)}).key(.42, {'torso': (-8, 0, -10), 'chest': dict(rot=(-8, 0, -10), scale=1), 'neck': (0, 0, 0), 'head': (-4, 0, 16)})
c.key(.56, STIFF, 'out_back').key(1.8, STIFF)
FALL = track(c, [(0, 0), (.72, 0), (1.05, 90, 'in_cubic'), (1.13, 84, 'out_quad'), (1.22, 90, 'in_quad'), (1.8, 90)])


def topple(t):                                                    # the whole stiff body turns over the heel
    a = np.radians(FALL(t)[:, 0])
    y, z = 14.0, 1 - 7.4
    return np.stack([0 * a, y * np.cos(a) - z * np.sin(a) - y + 4.6 * np.clip(a / (np.pi / 2), 0, 1) ** 2, y * np.sin(a) + z * np.cos(a) - z], -1)


c.add('body', FALL, 'rot') if False else c.add('body', lambda t: FALL(t) * np.array([1, 0, 0]), 'rot').add('body', topple, 'pos')
c.rot('body', [(0, 0), (.24, (3, 0, 13)), (.42, (3, 0, -15)), (.56, 0), (1.8, 0)])
arms(c, [(0, 0, 0, 0, 0), (.07, 50, 0, 50, 0, 'out_quad'), (.18, -40, 30, 50, -30), (.28, 50, -30, -40, 30), (.38, -40, 30, 50, -30), (.48, 40, 0, 40, 0), (.56, -62, 0, -62, 0, 'out_back'),
         (1.0, -62, 0, -62, 0), (1.1, 10, 10, 10, 10, 'out_quad'), (1.25, -14, -8, -10, -8), (1.8, -14, -8, -10, -8)])
ears(c, [(0, 0, 0, 0, 0), (.07, -30, 20, -30, 26), (.3, 20, 20, 10, 30), (.56, -30, -14, -20, -8, 'out_back'), (.85, -36, -14, -26, -8), (1.05, -50, 0, -40, 0), (1.16, 24, 40, 30, 46, 'out_quad'), (1.8, 16, 52, 22, 58)])
for n, v in (('ear_r3', (34, 0, 12)), ('ear_r4', (58, 0, 8)), ('ear_r5', (24, 0, 0))):
    c.add(n, track(c, [(0, 0), (.44, 0), (.56, v, 'out_back'), (1.0, v), (1.2, (6, 0, 0))]), 'rot')
c.key(0, {'kita1': (0, 0, 0), 'kita2': (0, 0, 0), 'kita3': (0, 0, 0)}).key(.6, {'kita1': (0, 0, 0), 'kita2': (0, 0, 0), 'kita3': (0, 0, 0)}).key(1.06, {'kita1': (-60, 30, 0), 'kita2': (-30, 10, 0), 'kita3': (-24, 0, 0)}, 'in_quad').key(1.8, {'kita1': (-60, 34, 0), 'kita2': (-30, 10, 0), 'kita3': (-24, 0, 0)})
lids(c, [(0, 0, 0), (.05, .9, .9), (.14, 0, 0), (1.06, 0, 0), (1.12, 1, 1), (1.36, 1, 1), (1.44, 1, .1), (1.56, 1, .1), (1.66, 1, 1), (1.8, 1, 1)])     # one eye checks if anyone is watching
brows(c, [(0, 0, 0, 0, 0), (.1, 1, 12, 1, 12), (.56, 1.5, 18, 1.5, 18), (1.05, 1.5, 18, 1.5, 18), (1.2, 0, -8, 0, -8), (1.44, 0, -8, .8, 8), (1.66, 0, -8, 0, -8), (1.8, 0, -8, 0, -8)])
look_at(c, [(0, 0, 0), (.56, 0, .6), (1.1, 0, 0), (1.44, .4, -.8), (1.8, .4, -.8)])
c.rot('jaw', [(0, 0), (.08, (-24, 0, 0)), (.4, (-10, 0, 0)), (.56, (-30, 0, 0)), (1.1, (-30, 0, 0)), (1.2, (-8, 0, 0)), (1.8, (-8, 0, 0))])
squash(c, [(0, 1), (.5, 1), (.58, 1.1, 'out_back'), (1.04, 1), (1.09, .8, 'out_quad'), (1.2, 1), (1.8, 1)])
spread(c, [(0, 0, 0), (.2, 14, -6), (.42, 14, -6), (.56, -6, 4), (1.05, -6, 0), (1.10, 20, 10, 'out_quad'), (1.3, 0, -4), (1.8, 6, -14)])
c.add('toe1', bump(1.36, 1.46, (44, 0, 0)), 'rot').add('toe1', bump(1.50, 1.58, (30, 0, 0)), 'rot')
c.mark('hit', 1.05)


def foot_death(t):                                                # the foot goes over with her, heel on the ground
    a = np.radians(FALL(t)[:, 0])
    z = -7.4
    return np.stack([0 * a, -z * np.sin(a) + 2.2 * np.clip(a / (np.pi / 2), 0, 1) ** 2, z * np.cos(a) - z], -1)


leg(c, foot_death, [lambda t: FALL(t) * np.array([1, 0, 0])])

# spawn: arrives by gravity, then shakes the sea out of her fur
c = m.clip('spawn', 1.3)
c.pos('root', [(0, (0, 80, 0)), (.26, 0, 'in_quad'), (.94, 0), (1.03, (0, 2.6, 0), 'out_quad'), (1.12, 0, 'in_quad'), (1.3, 0)])
c.pos('hips', [(0, (0, 2.5, 0)), (.25, (0, 2.5, 0)), (.31, (0, -5.6, 0), 'out_quad'), (.38, (0, -5.4, 0)), (.49, (0, 2.2, 0), 'in_out_sine'), (.58, (0, -1, 0)), (.92, (0, -2.2, 0)), (1.03, (0, .8, 0)), (1.15, (0, -2, 0)), (1.3, 0)])
c.rot('torso', [(0, (10, 0, 0)), (.25, (10, 0, 0)), (.31, (-24, 0, 0), 'out_quad'), (.49, (10, 0, 0)), (.6, (-8, 0, 0)), (.92, (-8, 0, 0)), (1.3, 0)])
c.rot('chest', [(0, (8, 0, 0)), (.25, (8, 0, 0)), (.32, (-18, 0, 0), 'out_quad'), (.5, (10, 0, 0)), (.6, (-10, 0, 0)), (.92, (-8, 0, 0)), (1.3, 0)])
c.scale('chest', [(0, (.94, 1.12, .94)), (.25, (.94, 1.12, .94)), (.31, (1.1, .8, 1.1), 'out_quad'), (.49, (.97, 1.06, .97)), (.6, 1), (1.3, 1)])
c.rot('head', [(0, (-20, 0, 0)), (.25, (-20, 0, 0)), (.33, (2, 0, 0)), (.5, (14, 0, 0)), (.6, (-4, 0, 0)), (1.0, (6, 0, 0)), (1.3, 0)])
WET = lambda t: (np.clip((t - .56) / .08, 0, 1) * np.clip((.94 - t) / .12, 0, 1))[:, None]
for b, a, ph in (('body', (0, 13, 0), 0), ('chest', (0, 14, 6), .12), ('head', (0, 16, 20), .28), ('kita1', (0, 26, 0), .3), ('kita3', (0, 24, 0), .5)):
    c.add(b, lambda t, a=a, ph=ph: np.sin(2 * np.pi * (9 * (t - .56) - ph))[:, None] * np.array(a, float) * WET(t), 'rot')
for n, s in (('l', 1), ('r', -1)):
    c.add('ear_%s1' % n, lambda t, s=s: np.sin(2 * np.pi * (9 * (t - .56) - .3))[:, None] * np.array([0, 0, 44.]) * WET(t) + np.array([0, 0, 20. * s]) * WET(t), 'rot')
arms(c, [(0, 70, 0, 70, 0), (.25, 70, 0, 70, 0), (.32, -36, 0, -36, 0, 'out_quad'), (.5, 40, 0, 40, 0), (.62, -30, 10, -30, 10), (.92, -30, 10, -30, 10), (1.04, 50, 0, 50, 0), (1.3, 0, 0, 0, 0)])
ears(c, [(0, -34, -8, -26, -8), (.25, -34, -8, -26, -8), (.33, 10, 16, 10, 20, 'out_quad'), (.5, -8, 0, -8, 0), (1.0, -10, 0, -8, 0), (1.3, 0, 0, 0, 0)])
lids(c, [(0, 0, 0), (.24, 0, 0), (.3, 1, 1), (.4, 1, 1), (.48, 0, 0), (.56, 1, 1), (.92, 1, 1), (1.0, 0, 0), (1.3, 0, 0)])
brows(c, [(0, 1, 12, 1, 12), (.3, -.8, -12, -.8, -12), (.5, 1, 12, 1, 12), (.62, -.6, -12, -.6, -12), (.95, .9, 12, .6, 8), (1.3, 0, 0, 0, 0)])
squash(c, [(0, 1.08), (.25, 1.08), (.29, .5, 'out_quad'), (.37, .55), (.48, 1.08), (.58, 1), (.93, 1), (1.12, 1), (1.16, .8), (1.3, 1)])
spread(c, [(0, 12, 24), (.25, 12, 24), (.29, 28, 14, 'out_quad'), (.38, 26, 8), (.5, -4, -6), (.62, 8, -8), (.92, 8, -8), (1.03, 0, -10), (1.15, 14, 6), (1.3, 0, 0)])
c.mark('hit', .26)
leg(c, [lambda t: c.value('root', 'pos', t)], [[(0, (6, 0, 0)), (.24, (4, 0, 0)), (.26, 0), (1.3, 0)]])

# ================================================================ select: is anybody in there? (starts and ends in the rest pose; prop_ksiezyc is shown for the whole clip)
c = m.clip('select', 7.4)
UPLOOK = {'torso': (8, 0, 0), 'chest': (16, 0, 0), 'neck': (12, 0, 0), 'head': (22, 0, 0)}
Z = (0, 0, 0)
REST = {'torso': Z, 'chest': Z, 'neck': Z, 'head': Z}
c.key(0, 'rest').key(.35, REST)
c.key(.62, {'torso': (4, 0, 0), 'chest': (4, 0, 5), 'neck': (4, 0, 0), 'head': (4, -8, 14)}, 'out_back')                        # one ear has heard something
c.key(1.0, {**UPLOOK, 'head': (22, 0, -10)}, 'in_out_cubic')
c.key(1.30, {'torso': (6, 0, 0), 'chest': (4, 0, 0), 'neck': (4, 0, 0), 'head': (22, 0, 0)}, 'in_out_sine')                      # knock knock with the long ear
for t in (1.42, 1.62):
    c.key(t, {'torso': (6, 0, 0), 'chest': (0, 0, 0), 'neck': (-4, 0, 0), 'head': (0, 0, 0)}, 'in_quad').key(t + .10, {'torso': (6, 0, 0), 'chest': (6, 0, 0), 'neck': (6, 0, 0), 'head': (18, 0, 0)}, 'out_quad')
c.key(1.98, {'torso': (6, 0, 0), 'chest': (4, 0, -8), 'neck': (6, 0, 0), 'head': (10, 16, -24)}, 'out_back').key(2.36, {'torso': (6, 0, 0), 'chest': (4, 0, -9), 'neck': (6, 0, 0), 'head': (10, 18, -27)})   # listens
c.key(2.52, {'torso': (-6, 0, 0), 'chest': (2, 0, 6), 'neck': (0, 0, 0), 'head': (30, 0, 8)}, 'out_back').key(2.80, {'torso': (-6, 0, 0), 'chest': (2, 0, 5), 'neck': (0, 0, 0), 'head': (30, 0, 7)})     # somebody knocked back
c.key(3.08, {'torso': (-24, 0, 0), 'chest': (-18, 0, 0), 'neck': (-4, 0, 0), 'head': (30, 0, 0)}, 'out_cubic').key(3.30, {'torso': (-26, 0, 0), 'chest': (-20, 0, 0), 'neck': (-4, 0, 0), 'head': (32, 0, 0)}, 'linear')
c.key(3.42, {'torso': (14, 0, 0), 'chest': (20, 0, 0), 'neck': (16, 0, 0), 'head': (-16, 0, 0)}, 'in_quad').key(3.56, {'torso': (12, 0, 0), 'chest': (16, 0, 0), 'neck': (10, 0, 0), 'head': (-34, 0, 0)}, 'out_quad')
c.key(3.66, {'torso': (-4, 0, 0), 'chest': (-8, 0, 0), 'neck': (-10, 0, 0), 'head': (-24, 0, 0)}, 'out_quad').key(3.92, {'torso': (-14, 0, 0), 'chest': (-10, 0, 0), 'neck': (0, 0, 0), 'head': (4, 0, 0)}, 'in_out_sine')
c.key(4.16, {'torso': (6, 0, 0), 'chest': (10, 0, 0), 'neck': (8, 0, 0), 'head': (16, 0, 10)}, 'out_back')
SEE = {'torso': (4, 0, 6), 'chest': (12, 0, 8), 'neck': (8, 0, 0), 'head': (6, 10, 14)}                                          # see? a box
c.key(4.46, SEE, 'out_back').key(4.72, {**SEE, 'head': (0, 10, 12)}).key(4.92, SEE).key(5.10, {**SEE, 'head': (2, 10, 12)}).key(5.26, SEE)
c.key(5.36, {'torso': (-12, 0, -2), 'chest': (-14, 0, -2), 'neck': (-10, 0, 0), 'head': (-16, 0, -6)}, 'out_quad')               # bonk
c.key(5.58, {'torso': (2, 0, 2), 'chest': (4, 0, 2), 'neck': (0, 0, 0), 'head': (4, 0, 8)}, 'in_out_sine')
c.key(5.98, {**UPLOOK, 'head': (18, 0, -6)}, 'in_out_cubic').key(6.24, {**UPLOOK, 'head': (18, 0, -6)})
c.key(6.52, {'torso': (0, 0, 0), 'chest': (2, 0, 0), 'neck': (0, 0, 0), 'head': (2, 0, 16)}, 'out_back').key(6.86, {'torso': (0, 0, 0), 'chest': (2, 0, 0), 'neck': (0, 0, 0), 'head': (2, 0, 15)})
c.key(7.25, REST, 'in_out_sine').key(7.4, REST)

J1, J2, J3 = (3.36, 3.92), (4.98, 5.18), (6.96, 7.14)
hop = [arc(*J1, 17.5), arc(*J3, 2.2), track(c, [(3.36, 0), (3.60, (0, 0, -4.5), 'out_quad'), (3.92, 0, 'in_out_sine')])]
for f in hop:
    c.add('root', f, 'pos')
c.pos('hips', [(0, 0), (.62, (0, .6, 0)), (1.0, (0, 1.6, .6)), (1.42, (0, 2.4, -2.4)), (1.52, (0, 1.8, -1.6)), (1.62, (0, 2.4, -2.4)), (1.98, (0, 1.8, -2)), (2.36, (0, 1.8, -2)), (2.52, (0, -2.4, 1), 'out_quad'), (2.80, (0, -2.2, 1)),
              (3.08, (0, -5.2, 0), 'out_cubic'), (3.30, (0, -5.8, 0), 'linear'), (3.40, (0, 2.6, 0), 'in_quad'), (3.66, (0, 2, 0)), (3.90, (0, 1.6, 0)), (3.99, (0, -4.6, 0), 'out_quad'), (4.16, (0, .8, 0)), (4.30, (0, -.4, 0)),
              (4.46, (0, 1, 0)), (5.26, (0, .8, 0)), (5.36, (0, -5.4, 0), 'out_quad'), (5.56, (0, .8, 0), 'in_out_sine'), (5.7, 0), (6.0, (0, 1, 0)), (6.8, 0), (6.94, (0, -1.6, 0)), (7.05, (0, .6, 0)), (7.21, (0, -1.6, 0), 'out_quad'), (7.4, 0)])
arms(c, [(0, 0, 0, 0, 0), (.62, 10, 0, 24, 0), (1.0, -30, 40, -30, 40), (1.42, -20, -20, -20, -20), (1.7, -20, -10, -20, -10), (1.98, 20, 20, 74, 24, 'out_back'), (2.36, 20, 20, 76, 24),
         (2.52, 66, 0, 66, 0, 'out_back'), (2.80, 60, 0, 60, 0), (3.08, -34, -44, -34, -44), (3.30, -40, -54, -40, -54), (3.42, -60, 10, -60, 10, 'in_quad'), (3.60, 40, 0, 40, 0), (3.90, 66, 0, 66, 0), (4.0, -30, 0, -30, 0, 'out_quad'),
         (4.20, 10, 0, 10, 0), (4.44, -10, 20, 88, 50, 'out_back'), (4.72, -10, 20, 76, 56), (4.92, -10, 20, 88, 50), (5.10, -10, 20, 76, 56), (5.26, -10, 20, 88, 50), (5.36, 60, 0, 40, 0, 'out_quad'),
         (5.6, -30, 10, -30, 10), (6.24, -30, 10, -30, 10), (6.52, 52, 30, 52, 30, 'out_back'), (6.86, 48, 30, 48, 30), (7.05, 30, 0, 30, 0), (7.4, 0, 0, 0, 0)])
ears(c, [(0, 0, 0, 0, 0), (.35, 0, 0, 0, 0), (.60, -18, -8, 0, 0, 'out_back'), (1.0, -20, -6, -26, -6), (1.30, 16, 0, -20, -4), (1.42, -52, 0, -20, -4, 'in_quad'), (1.52, 2, 0, -20, -4, 'out_quad'), (1.62, -52, 0, -20, -4, 'in_quad'), (1.74, 4, 0, -16, -4, 'out_quad'),
         (1.98, -44, -22, 14, 10, 'out_back'), (2.36, -46, -24, 16, 10), (2.52, -26, -16, -50, -14, 'out_back'), (2.80, -24, -14, -46, -12), (3.08, 26, 10, 26, 10), (3.30, 34, 14, 34, 14), (3.42, 80, -8, 90, -8, 'in_quad'), (3.58, 60, 30, 60, 34),
         (3.80, -34, 10, -30, 12), (4.0, 24, 14, 24, 16, 'out_quad'), (4.2, -14, 0, -14, 0), (4.46, -10, -6, -34, -20, 'out_back'), (5.26, -10, -6, -30, -18), (5.36, 50, 50, 50, 56, 'out_quad'), (5.6, -16, 10, -10, 14), (6.0, 6, 0, 6, 2), (6.52, 20, 24, 20, 26), (6.86, 20, 24, 20, 26), (7.4, 0, 0, 0, 0)])
for a, b in ((1.44, 1.56), (1.64, 1.76)):
    c.add('ear_l5', bump(a, b, (-30, 0, 0)), 'rot')
look_at(c, [(0, 0, 0), (.4, 0, 0), (.55, -.5, .8), (1.0, 0, .9), (1.9, 0, .8), (2.0, .9, .2), (2.36, .9, .2), (2.46, 0, .9), (3.3, 0, .9), (3.5, 0, 0), (4.1, 0, .9), (4.30, 0, .9), (4.42, .1, 0), (5.02, .1, 0), (5.10, 0, .9), (5.3, 0, .9), (5.5, 0, 0), (5.8, 0, .9), (6.3, 0, .9), (6.42, 0, 0), (7.4, 0, 0)])
lids(c, [(0, 0, 0), (.20, 0, 0), (.25, 1, 1), (.33, 0, 0), (1.80, 0, 0), (1.98, .5, .9), (2.30, .5, .9), (2.42, 0, 0), (2.88, 0, 0), (3.05, .35, .35), (3.34, .35, .35), (3.50, 1, 1), (4.02, 1, 1), (4.12, 0, 0), (4.5, 0, 0), (4.6, .25, 0), (5.0, .25, 0),
         (5.1, 0, 0), (5.33, 0, 0), (5.36, 1, 1), (5.56, 1, 1), (5.68, 0, 0), (6.3, 0, 0), (6.44, .35, .3), (6.58, .35, .3), (6.62, 1, 1), (6.72, .35, .3), (6.88, .3, .3), (7.0, 0, 0), (7.4, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.5, 0, 0, 0, 0), (.62, 1, 12, -.2, -4, 'out_back'), (1.0, .8, 10, .8, 10), (1.9, .2, 0, .2, 0), (2.0, -.4, -8, 1, 10), (2.36, -.4, -8, 1, 10), (2.5, 1.5, 18, 1.5, 18, 'out_back'), (2.84, 1.3, 16, 1.3, 16),
          (3.08, -.7, -18, -.6, -16), (3.34, -.9, -20, -.8, -18), (3.6, -.4, 0, -.4, 0), (4.12, 1.4, 16, 1.4, 16), (4.46, 1.6, 12, .1, -6, 'out_back'), (5.05, 1.6, 12, .1, -6), (5.2, 1.4, 16, 1.4, 16), (5.37, -.9, -10, -.8, -10), (5.7, .4, 8, .4, 8), (6.3, .4, 8, .4, 8),
          (6.5, -.3, -2, -.3, -2), (6.9, -.3, -2, -.3, -2), (7.4, 0, 0, 0, 0)])
c.rot('jaw', [(0, 0), (2.44, 0), (2.52, (-22, 0, 0)), (2.9, (-14, 0, 0)), (3.05, 0), (4.08, 0), (4.18, (-26, 0, 0)), (4.9, (-20, 0, 0)), (5.2, (-26, 0, 0)), (5.35, (0, 0, 0)), (6.3, 0), (6.5, (-8, 0, 0)), (6.9, (-8, 0, 0)), (7.2, 0), (7.4, 0)])
squash(c, [(0, 1), (3.0, .82), (3.30, .70, 'linear'), (3.39, 1.12, 'in_quad'), (3.6, 1.04), (3.91, 1), (3.98, .62, 'out_quad'), (4.14, 1.06), (4.3, 1), (5.31, 1), (5.37, .74, 'out_quad'), (5.55, 1.04), (5.7, 1), (7.13, 1), (7.19, .84, 'out_quad'), (7.4, 1)])
spread(c, [(0, 0, 0), (1.0, 0, -6), (1.42, -4, -10), (1.98, -2, -8), (2.36, -2, -8), (2.52, 16, 22, 'out_back'), (2.80, 14, 14), (3.10, 14, 4), (3.30, 22, 2), (3.40, -8, -36, 'in_quad'), (3.70, 8, -6), (3.88, 12, 24), (3.98, 24, 6, 'out_quad'), (4.2, 0, 0),
           (4.46, 6, 0), (5.3, 6, 0), (5.37, 22, 24, 'out_quad'), (5.6, 0, 0), (6.2, 0, 0), (6.94, 0, 0), (7.03, -4, -12), (7.17, 10, 6), (7.4, 0, 0)])
for a in (4.52, 4.70, 4.88):                                      # proud: the big toe taps
    c.add('toe1', bump(a, a + .15, (30, 0, 0)), 'rot')
c.sway('kita3', 'z', 6, 1.85)
# the moon itself
c.sway('prop_ksiezyc', 'y', .8, 3.7, channel='pos').sway('prop_ksiezyc', 'z', 2.5, 3.7, phase=.25)
for t, k in ((1.43, 1.0), (1.63, 1.2)):
    c.add('prop_ksiezyc', boing(t, (-7 * k, 0, 3), 5, 9, end=2.2), 'rot').add('prop_ksiezyc', boing(t, (0, .5, -1.2 * k), 5, 9, end=2.2), 'pos')
for t in (2.38, 2.50):                                             # knock, knock. From the inside
    c.add('prop_ksiezyc', boing(t, (0, 1.6, 0), 9, 16, end=3.2), 'pos').add('ks_wieko', bump(t, t + .10, (16, 0, 0)), 'rot')
c.add('prop_ksiezyc', track(c, [(3.555, 0), (3.60, (0, 5.5, -1), 'out_quad'), (3.86, (0, -1.2, 0)), (4.1, 0)]), 'pos')
c.add('prop_ksiezyc', track(c, [(3.555, 0), (3.61, (-16, 0, 6), 'out_quad'), (3.82, (8, 0, -5)), (4.05, (-4, 0, 2)), (4.3, 0)]), 'rot')
c.squash('prop_ksiezyc', [(0, 1), (3.555, 1), (3.585, .72, 'out_quad'), (3.70, 1.14), (3.84, 1), (5.99, 1), (6.02, .82, 'out_quad'), (6.14, 1.06), (6.26, 1), (7.4, 1)])
c.add('prop_ksiezyc', boing(6.0, (0, -1.4, 0), 5, 8, end=7.2), 'pos')
c.add('ks_wieko', track(c, [(3.565, 0), (3.66, (128, 0, 0), 'out_quad'), (3.82, (96, 0, 0)), (3.98, (112, 0, 0)), (4.2, (106, 0, 0)), (5.90, (104, 0, 0)), (6.00, 0, 'in_cubic'), (6.05, (14, 0, 0), 'out_quad'), (6.12, 0, 'in_quad'), (7.4, 0)]), 'rot')
c.pos('ks_maly', [(0, 0), (3.565, 0), (3.90, (0, 14, 1), 'out_cubic'), (4.30, (0, 11.5, 0), 'in_out_sine'), (4.75, (2.5, 13, 3)), (5.06, (.5, 13.4, 8.0)), (5.32, (.3, -14.6, 8.0), 'in_quad'), (5.36, (.3, -16.4, 8.0), 'out_quad'), (5.44, (.3, -12, 8), 'linear'),
                  (5.72, (0, 13, 3.5), 'out_quad'), (5.96, (0, 0, 0), 'in_quad'), (7.4, 0)])
c.rot('ks_maly', [(0, 0), (3.565, 0), (3.9, (0, 200, 0), 'out_cubic'), (5.06, (0, 330, 10)), (5.32, (0, 360, 20)), (5.72, (-180, 360, 0), 'linear'), (5.96, (-360, 360, 0), 'linear'), (7.4, (-360, 360, 0))])
c.scale('ks_maly', [(0, 1), (5.32, 1), (5.36, (1.3, .6, 1.3), 'out_quad'), (5.46, (.9, 1.15, .9)), (5.6, 1), (7.4, 1)])
c.mark('show prop_ksiezyc', 0).mark('knock', 1.43).mark('knock', 1.63).mark('knock', 2.39).mark('knock', 2.51).mark('hit', 3.57).mark('step', 3.92).mark('hit', 5.35).mark('lid', 6.0).mark('hide prop_ksiezyc', 7.4)
leg(c, hop, [[(0, 0), (3.32, 0), (3.42, (-58, 0, 0), 'in_quad'), (3.62, (-30, 0, 0)), (3.84, (12, 0, 0)), (3.92, 0), (6.96, 0), (7.04, (-11, 0, 0)), (7.14, 0), (7.4, 0)]])

# ================================================================ victory: please stand still for the photo
c = m.clip('victory', 5.0, loop=True)
PHOTO = {'body': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'torso': (6, 0, 0), 'chest': dict(rot=(20, 0, 0), scale=(1.03, 1.05, 1.03)), 'neck': (8, 0, 0), 'head': (-12, 0, 8), 'kita1': (0, 0, 0), 'kita2': (0, 0, 0), 'kita3': (0, 0, 0), 'kita4': (0, 0, 0)}
c.key(0, PHOTO).key(.75, {**PHOTO, 'body': dict(rot=(0, 0, 3), pos=(0, 0, 0)), 'head': (-12, 0, 6)})
W = [(1.0, (-3, 0, -7), 8), (1.24, (7, 0, 9), -10), (1.46, (-9, 0, -12), 14), (1.68, (12, 0, 14), -16)]
for t, r, h in W:
    c.key(t, {'body': dict(rot=r, pos=(0, 0, 0)), 'torso': (0, 0, -r[2] * .5), 'chest': dict(rot=(6, 0, -r[2] * .8), scale=1), 'neck': (0, 0, 0), 'head': (-4 - r[0], 0, h)}, 'in_out_sine')
c.key(1.88, {'body': dict(rot=(16, 0, 0), pos=(0, .5, 1)), 'torso': (10, 0, 0), 'chest': dict(rot=(14, 0, 0), scale=1), 'neck': (6, 0, 0), 'head': (-10, 0, 0)})
c.key(2.14, LIE, 'in_quad', amount=1.05).key(2.22, LIE, 'out_quad', amount=.93).key(2.32, LIE).key(3.45, LIE)
c.key(3.62, LIE, 'out_quad', amount=1.1).key(3.72, {'body': dict(rot=(66, 0, 0), pos=(0, -3.4, 1)), 'torso': (14, 0, 0), 'chest': (10, 0, 0), 'neck': (0, 0, 0), 'head': (8, 0, 0)}, 'in_out_quad')
c.key(3.92, {'body': dict(rot=(16, 0, 0), pos=(0, 2, 0)), 'torso': (-16, 0, 0), 'chest': (-14, 0, 0), 'neck': (-6, 0, 0), 'head': (-10, 0, 0), 'kita1': (0, 0, 0), 'kita2': (0, 0, 0), 'kita3': (0, 0, 0), 'kita4': (0, 0, 0)}, 'in_out_sine')
c.key(4.14, {'body': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'torso': (-14, 0, 0), 'chest': (-12, 0, 0), 'neck': (0, 0, 0), 'head': (10, 0, 0)}, 'out_quad').key(4.42, {**PHOTO, 'chest': dict(rot=(24, 0, 0), scale=(1, 1.08, 1)), 'head': (-14, 0, 12)}, 'out_back')
c.shake('chest', (1.2, 0, 1.6), freq=13, start=.35, end=1.0, decay=0)
c.sway('body', 'z', 1.0, 5 / 12)
c.pos('hips', [(0, (0, 1, 0)), (.7, (0, 1.2, 0)), (1.24, (0, -.8, 0)), (1.68, (0, -1.4, 0)), (1.9, 0), (3.9, (0, 1, 0)), (4.02, (0, .6, 0)), (4.12, (0, -4.6, 0), 'out_quad'), (4.34, (0, 1.6, 0), 'in_out_sine')])
arms(c, [(0, -40, -40, -40, -40), (.7, -40, -38, -40, -38), (1.0, 40, 0, -20, 0), (1.12, -20, 40, 60, -40), (1.24, 60, -40, -20, 40), (1.36, -20, 40, 70, -40), (1.46, 70, -40, -20, 40), (1.58, -20, 40, 80, -40), (1.68, 80, -40, -20, 40), (1.88, 84, 20, 84, 20, 'out_back'),
         (2.10, 84, 30, 84, 30), (2.22, 30, 10, 30, 10, 'out_quad'), (2.5, 6, 20, 6, 20), (2.62, 4, 20, -76, 40), (2.78, 4, 20, -50, 60), (2.94, 4, 20, -80, 30), (3.10, 4, 20, -50, 60), (3.26, 4, 20, -80, 30), (3.45, 0, 20, 0, 20), (3.62, -40, 40, -40, 40), (3.74, 40, -24, 40, -24, 'in_out_quad'), (3.95, 60, 0, 60, 0),
         (4.12, -20, 0, -20, 0, 'out_quad'), (4.44, -42, -44, -42, -44, 'out_back')])
ears(c, [(0, -14, -14, -14, -14), (.7, -14, -14, -14, -14), (1.0, 0, 6, 10, 6), (1.24, 14, 14, -10, 14), (1.46, -14, 14, 16, 14), (1.68, 16, 16, -12, 16), (1.9, -40, 0, -40, 0, 'out_quad'), (2.14, -30, 10, -24, 10), (2.26, 34, 40, 30, 46, 'out_quad'), (2.6, 16, 34, 10, 40), (3.45, 16, 34, 10, 40),
         (3.72, 40, 20, 34, 24), (3.95, -16, 0, -10, 0), (4.13, 26, 16, 26, 18, 'out_quad'), (4.42, -18, -16, -18, -16, 'out_back')])
look_at(c, [(0, 0, 0), (.4, 0, 0), (.48, -.8, 0), (.62, -.8, 0), (.7, .8, 0), (.86, .8, 0), (.95, 0, -.6), (1.7, 0, -.4), (1.9, 0, .9), (2.15, 0, .6), (2.5, 0, 0), (3.4, 0, 0), (3.6, 0, .6), (4.0, 0, -.6), (4.3, 0, 0)])
lids(c, [(0, .1, .1), (.44, .1, .1), (.5, 0, 0), (2.10, 0, 0), (2.15, 1, 1), (2.38, 1, 1), (2.48, .1, .1), (2.96, .1, .1), (3.02, 1, .1), (3.18, 1, .1), (3.26, .1, .1), (3.5, .1, .1), (3.6, .8, .8), (3.72, 0, 0), (4.10, 0, 0), (4.14, 1, 1), (4.28, .1, .1)])
brows(c, [(0, .5, 8, .5, 8), (.6, .5, 8, .5, 8), (.9, .9, 14, .9, 14), (1.7, 1.2, 18, 1.2, 18), (1.92, 1.6, 18, 1.6, 18), (2.2, -.8, -10, -.8, -10), (2.5, .5, 8, .5, 8), (3.4, .5, 8, .5, 8), (3.62, -.8, -14, -.8, -14), (3.75, 1, 12, 1, 12), (4.4, .5, 8, .5, 8)])
c.rot('jaw', [(0, (-20, 0, 0)), (.8, (-20, 0, 0)), (1.0, (-6, 0, 0)), (1.86, (-30, 0, 0)), (2.12, (-30, 0, 0)), (2.2, 0), (2.5, (-18, 0, 0)), (3.4, (-18, 0, 0)), (3.62, 0), (4.1, 0), (4.4, (-20, 0, 0))])
UPV = (0, 20.2, -2.4)
hop = track(c, [(0, 0), (1.92, 0), (2.02, (0, 9, -13), 'in_out_sine'), (2.20, (0, 19.5, -7), 'out_quad'), (2.36, (0, 18.6, -5.5)), (3.45, (0, 18.6, -5.5)), (3.62, (0, 14.5, -3)), (3.73, (0, 24, -3), 'in_out_quad'), (3.92, (0, 7.5, -12), 'in_out_sine'), (4.05, 0, 'in_quad')])
turn = track(c, [(0, 0), (.98, 0), (1.12, (0, 0, -6)), (1.24, (0, 0, 7)), (1.46, (0, 0, -9)), (1.68, (0, 0, 10)), (1.84, (10, 0, 0)), (1.92, (24, 0, 0)), (2.02, (74, 0, 0), 'in_out_sine'), (2.20, (108, 0, 0), 'out_quad'), (2.5, (104, 0, 4)), (2.75, (104, 0, -7)), (3.0, (104, 0, 7)), (3.25, (104, 0, -6)), (3.45, (106, 0, 0)),
                   (3.62, (148, 0, 0)), (3.73, (156, 0, 0)), (3.92, (50, 0, 0), 'in_out_sine'), (4.04, 0)])
squash(c, [(0, 1), (1.9, 1), (2.2, 1.05), (3.5, 1), (3.62, .8), (3.73, 1.15), (4.04, 1), (4.10, .62, 'out_quad'), (4.28, 1.06), (4.42, 1)])
spread(c, [(0, 0, 0), (.6, 0, 0), (.9, 8, -10), (1.24, 14, -12), (1.68, 18, -12), (1.86, 8, 24), (2.2, 20, 10), (2.4, 16, 4), (3.45, 16, 4), (3.62, 22, 20), (3.73, 6, -30), (3.95, 6, 14), (4.10, 20, 8, 'out_quad'), (4.4, 0, 0)])
for k in range(2):                                                # and a wave for the photographer, one toe after the other
    for i, n in enumerate(TOE):
        c.add(n, bump(2.5 + k * .48 + i * .07, 2.68 + k * .48 + i * .07, (-34, 0, 0)), 'rot')
c.mark('photo', .3).mark('hit', 2.14).mark('fire', 3.72).mark('step', 4.05)
leg(c, [hop], [turn])

# ================================================================ emote: hello, foot. Hello, Hopsa
c = m.clip('emote', 3.0)
DOWN = {'torso': (-28, 0, 0), 'chest': (-20, 0, 0), 'neck': (-4, 0, 0), 'head': (24, 0, 0)}                       # chin on the toes, eyes up front
c.key(0, 'rest').key(.14, {'torso': (6, 0, 0), 'chest': (8, 0, 0), 'neck': (4, 0, 0), 'head': (2, 0, 6)}, 'out_quad').key(.42, DOWN, 'in_out_cubic')
for t in (.56, .72, .88):
    c.key(t, {**DOWN, 'chest': (-22, 0, 4), 'head': (20, 0, 4)}).key(t + .08, DOWN)
c.key(1.14, {**DOWN, 'head': (18, 8, -20)}, 'out_back').key(1.34, {**DOWN, 'head': (17, 9, -23)})                               # nobody at home?
c.key(1.43, {'torso': (-20, 0, 0), 'chest': (-8, 0, -4), 'neck': (6, 0, 0), 'head': (44, 0, -14)}, 'out_quad').key(1.56, {**DOWN, 'head': (30, 0, 6)}, 'in_out_sine')     # the big toe answers: on the chin
c.key(1.66, {'torso': (-18, 0, 0), 'chest': (-6, 0, 4), 'neck': (8, 0, 0), 'head': (42, 0, 12)}, 'out_quad').key(1.86, {'torso': (-12, 0, 0), 'chest': (-2, 0, 0), 'neck': (4, 0, 0), 'head': (18, 0, 0)}, 'in_out_sine')
c.key(2.02, {'torso': (-20, 0, 0), 'chest': (-14, 0, 0), 'neck': (0, 0, 0), 'head': (14, 0, 0)}, 'in_out_sine').key(2.18, {'torso': (14, 0, 0), 'chest': (20, 0, 0), 'neck': (10, 0, 0), 'head': (8, 0, 12)}, 'out_quad').key(2.44, {'torso': (6, 0, 0), 'chest': (10, 0, 0), 'neck': (4, 0, 0), 'head': (0, 0, -10)})
c.key(2.56, {'torso': (-18, 0, 0), 'chest': (-14, 0, 0), 'neck': (-4, 0, 0), 'head': (6, 0, 0)}, 'out_quad').key(2.74, {'torso': (4, 0, 0), 'chest': (5, 0, 0), 'neck': (0, 0, 0), 'head': (2, 0, 4)}).key(3.0, 'rest')
hop = arc(2.06, 2.48, 13)
c.add('root', hop, 'pos')
c.rot('body', [(0, 0), (2.06, 0), (2.44, (0, 360, 0), 'in_out_sine'), (2.4495, (0, 360, 0), 'linear'), (2.45, 0, 'linear'), (3.0, 0)])
c.pos('hips', [(0, 0), (.14, (0, 1, 0)), (.42, (0, -4.4, 1.8)), (1.36, (0, -4.6, 1.8)), (1.44, (0, -3, 1.4), 'out_quad'), (1.56, (0, -4, 1.6)), (1.66, (0, -2.2, 1), 'out_quad'), (1.86, (0, .6, 0)), (2.02, (0, -4.6, 0)), (2.10, (0, 2.2, 0), 'in_quad'), (2.46, (0, 1.4, 0)), (2.55, (0, -4.8, 0), 'out_quad'), (2.72, (0, 1, 0)), (3.0, 0)])
arms(c, [(0, 0, 0, 0, 0), (.14, 20, 0, 20, 0), (.42, 10, -20, 0, 60), (.50, 10, -20, 24, 60), (.56, 10, -20, -34, 74, 'in_quad'), (.64, 10, -20, 24, 60), (.72, 10, -20, -34, 74, 'in_quad'), (.80, 10, -20, 24, 60), (.88, 10, -20, -34, 74, 'in_quad'), (1.0, 10, -20, 14, 40), (1.16, -20, 30, 6, 50),
         (1.36, -20, 30, 6, 50), (1.44, 60, 0, 60, 0, 'out_quad'), (1.56, 20, 10, 20, 10), (1.66, 70, 0, 70, 0, 'out_quad'), (1.86, -30, 60, -30, 60), (2.02, -30, -40, -30, -40), (2.16, 84, 10, 84, 10, 'out_quad'), (2.44, 70, 0, 70, 0), (2.56, -24, 0, -24, 0, 'out_quad'), (2.74, 30, 0, 30, 0), (3.0, 0, 0, 0, 0)])
ears(c, [(0, 0, 0, 0, 0), (.14, -10, 0, -10, 0), (.42, 20, 6, 24, 6), (1.0, 20, 6, 24, 6), (1.18, 0, -12, 40, 26, 'out_back'), (1.36, 0, -12, 42, 28), (1.45, -40, 10, -40, 10, 'out_quad'), (1.60, 10, -10, 10, -10), (1.70, -40, 0, -40, 0, 'out_quad'), (1.86, -20, -8, -16, -8), (2.02, 24, 10, 24, 10), (2.2, 40, 20, 40, 24), (2.44, -34, 0, -30, 0), (2.56, 30, 16, 30, 18, 'out_quad'), (2.74, -10, 0, -10, 0), (3.0, 0, 0, 0, 0)])
look_at(c, [(0, 0, 0), (.2, 0, -.7), (1.0, .4, -.9), (1.36, .4, -.9), (1.5, .7, -.9), (1.72, .7, -.9), (1.82, 0, 0), (3.0, 0, 0)])
lids(c, [(0, 0, 0), (1.05, 0, 0), (1.18, .15, .5), (1.36, .15, .5), (1.43, 1, 1), (1.52, 0, 0), (2.06, 0, 0), (2.14, .8, .8), (2.44, .8, .8), (2.52, 1, 1), (2.70, 0, 0), (3.0, 0, 0)])
brows(c, [(0, 0, 0, 0, 0), (.42, .3, 4, .3, 4), (1.18, .8, 8, -.4, -8), (1.40, .8, 8, -.4, -8), (1.52, 1.5, 18, 1.5, 18, 'out_back'), (1.9, 1.5, 18, 1.5, 18), (2.2, 1, 14, 1, 14), (3.0, 0, 0, 0, 0)])
c.rot('jaw', [(0, 0), (1.44, 0), (1.54, (-24, 0, 0)), (1.8, (-12, 0, 0)), (1.95, (-16, 0, 0)), (2.12, (-30, 0, 0)), (2.5, (-26, 0, 0)), (2.7, (-12, 0, 0)), (3.0, 0)])
squash(c, [(0, 1), (1.9, 1), (2.02, .74), (2.09, 1.1, 'in_quad'), (2.46, 1), (2.53, .62, 'out_quad'), (2.70, 1.06), (3.0, 1)])
spread(c, [(0, 0, 0), (1.5, 0, 0), (1.64, 10, 14), (1.9, 2, 0), (2.02, 14, 4), (2.12, -6, -34, 'in_quad'), (2.34, 14, 10), (2.53, 22, 8, 'out_quad'), (2.75, 0, 0), (3.0, 0, 0)])
for t in (1.35, 1.58):                                            # the big toe knocks back
    c.add('toe1', track(c, [(t - .001, 0), (t + .07, (58, 0, 0), 'out_quad'), (t + .115, (-3, 0, 0), 'in_quad'), (t + .15, 0)]), 'rot')
c.mark('knock', .57).mark('knock', .73).mark('knock', .89).mark('knock', 1.41).mark('knock', 1.64).mark('step', 2.48)
leg(c, [hop], [[(0, 0), (2.03, 0), (2.10, (-46, 0, 0), 'in_quad'), (2.28, (-24, 0, 0)), (2.42, (8, 0, 0)), (2.48, 0), (3.0, 0)], lambda t: c.value('body', 'rot', t) * np.array([0, 1, 0]) * ((t > 2.06) & (t < 2.449))[:, None]])
m.save()
