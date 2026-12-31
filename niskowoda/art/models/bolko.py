"""Bolko: a glassblower's apprentice, all knees, elbows, air and words."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bolko_lib import *

m = Model('bolko', stride=3.0)

# ---------------------------------------------------------------- palette: burnt skin, faded red, old leather; sea glass is the accent
SKIN = skin_ramp('#d99e78', dark=.28, light=.12)
BURN = skin_ramp('#c06e52', dark=.24, light=.10)
PALE = skin_ramp('#f0cba8', dark=.20, light=.05)
HAIR = ramp(['#5b3436', '#91563a', '#c27f45', '#dfa858', '#f0cc82', '#fae8b8'])
SINGE = ramp('#4c363a', dark=.14, light=.16)
SHIRT = ramp('#a8594f', dark=.26, light=.17)
LEATHER = ramp('#74503a', dark=.24, light=.20)
STRAP = ramp('#4f3632', dark=.16, light=.17)
PANTS = ramp('#4c5a68', dark=.24, light=.16)
BOOT = ramp('#4b3632', dark=.17, light=.18)
SOCK = ramp('#c9b48c', dark=.26, light=.12)
MITT = ramp('#cbb994', dark=.30, light=.12)
BRASS = metal_ramp('#94713a')
IRON = metal_ramp('#5d6069')
INK = '#2a1d2a'

skin = mat.skin(SKIN)
palm = mat.skin(SKIN, contact=0, ao=.25)                                                     # hand and forearm leave the hip a lot: no baked shadow
burn = mat.skin(BURN, level=.62)
hair = mat.hair(HAIR, level=.58, sheen=.25, detail=.9)
singe = mat.hair(SINGE, level=.45)
shirt = mat.linen(SHIRT, folds=.55, detail=.8)
roll = mat.linen(SHIRT, folds=.2, level=.62)
apron = mat.leather(LEATHER, stitch='#b98f62', detail=.7)
apron_in = mat.leather(LEATHER.mix('#d8b98a', .45), detail=.4, level=.6)
strap = mat.leather(STRAP, detail=.4)
pants = mat.cloth(PANTS, folds=.7, weave=.2)
boot = mat.leather(BOOT, detail=.7)
sole = mat.plain(ramp('#33282b', n=5, dark=.12, light=.12))
sock = mat.wool(SOCK, stripes='#a8594f', stripe_every=3)
sock2 = mat.wool(ramp('#6d8a86', dark=.24, light=.14))
brass = mat.brass(BRASS, shine=.6)
iron = mat.iron(IRON, shine=.5, hammered=.3)
mitt = mat.linen(MITT, folds=.2, detail=.6)
eye = mat.plain(ramp('#f2e9d8', dark=.18, light=.04), level=.72, detail=0)
dark = mat.plain(ramp('#4a2028', n=4, dark=.12, light=.08), level=.35, detail=0)
tooth = mat.plain(ramp('#f1e6c8', dark=.2, light=.05), level=.75, detail=0)
rope = mat.rope('#c0a070')

# ---------------------------------------------------------------- hands first: everything of the arms follows from where they hold on
HY = 28.2                                     # underside of the skull
LIPS = (0, HY + .2, -6.6)
REST_PIPE = ((5.4, 28.8, -5.8), 36, -33)
REST_LEFT = ((-3.5, 20.6, .4), (.62, -.55, -.55), (.55, .2, .8), (-1, -.05, .75))
G0 = 12
hands = Hands((3.3, 25.9, .6), (-3.3, 25.9, .6), 9.4, 9.2, REST_PIPE, REST_LEFT, G0, LIPS)
hands.m = m

root = m.bone('root')
body = root.bone('body', (0, 16, -.8))
hips = body.bone('hips', (0, 19.2, -.8))
hips.cube((-2.3, 17.2, -2.3), (4.6, 3.2, 3.1), pants)
hips.cube((-1.9, 16.0, -.6), (3.8, 2.6, 2.1), pants, rot=(14, 0, 0))                         # trousers of an older brother
hips.cube((-2.7, 19.7, -2.7), (5.4, 1.4, 3.9), strap)

# ---------------------------------------------------------------- torso: narrow, hips first, shoulders last, a chest on its own bone
torso = hips.bone('torso', (0, 20.2, -.8), (12, 0, -4))
torso.cube((-1.9, 19.8, -2.0), (3.8, 3.6, 2.7), shirt)
air = torso.bone('chest_air', (0, 22.4, -.6))
breath = air.bone('chest_breath', (0, 22.4, -.6))
breath.cube((-2.6, 22.2, -2.7), (5.2, 4.4, 3.9), shirt)
breath.cube((-2.1, 23.4, .6), (4.2, 3.4, 1.4), shirt, rot=(10, 0, 0))                        # rounded shoulders
bib = breath.cube((-2.2, 20.4, -3.8), (4.4, 6, .9), apron, rot=(6, 0, 2))
breath.cube((-1.2, 21.0, -4.6), (2.8, 2.5, .9), apron, rot=(4, 0, -4))                       # pocket with tongs
breath.cube((-.8, 22.6, -4.4), (.7, 2.8, .5), iron, rot=(0, 0, -12))
breath.cube((.4, 22.6, -4.4), (.7, 2.1, .5), iron, rot=(0, 0, 8))
for s in (-1, 1):
    breath.cube((s * 1.75 - .45, 25.7, -3), (.9, 1.2, 4.3), strap, rot=(-3, 0, -8 * s))       # straps over the shoulders
torso.cube((-1.5, 26, -1.9), (3, 1.2, 2.8), mat.linen(SHIRT, level=.6), rot=(-10, 0, 0))     # collar
torso.cube((.4, 25.3, -3), (1.6, 1.7, .7), roll, rot=(-12, 0, 34))
torso.cube((-2.1, 25.4, -3), (1.6, 1.7, .7), roll, rot=(-12, 0, -26))

for s in (-1, 1):
    m.decal(line([torso.at((s * 1.8, 26, 2)), torso.at((-s * 1.7, 20, .8))], .62) & facing((0, .1, 1), .3), ramp=STRAP, level=.06, bones=['chest_breath', 'torso'])

# ---------------------------------------------------------------- neck and head
neck = torso.bone('neck', (0, 26.2, -.4), (-34, 0, 0))
neck.cube((-.95, 25.4, -1.4), (1.9, 4.2, 1.9), skin)
neck.cube((-.5, 26.8, -1.9), (1, 1, .8), skin)                                             # Adam's apple
head = neck.bone('head', (0, HY - .2, -.6), (25, 6, 7))
skull = head.cube((-3.5, HY, -4.6), (7, 8, 7), skin)
skull.art('north', """
.......
.......
.ppppp.
p.....p
p.....p
pppppp.
b.....b
b#####b
""", {'p': (PALE, '+0'), 'b': (BURN, '+0'), '#': '#4a2028'}, at=(0, 0))
for f in ('east', 'west'):
    a = """
.......
.......
......p
.....pp
......p
.....bb
....bbb
.....bb
"""
    skull.art(f, a, {'p': (PALE, '+0'), 'b': (BURN, '+0')}, at=(0, 0), flip=f == 'east')
head.cube((-2.4, HY - .5, -4.2), (4.8, 1.1, 4), dark)                                      # mouth, seen when the jaw drops
for x, w, h in ((.45, 1.15, 1.35), (-1.6, 1.15, 1.2)):
    head.cube((x, HY + 1.0 - h, -4.95), (w, h, .6), tooth, rot=(0, 0, 3 if x > 0 else -6))
nose = head.bone('nose', (0, HY + 2.8, -4.4))
nose.cube((-.8, HY + 1.7, -6.3), (1.6, 1.6, 2.1), burn, rot=(16, 0, 0))
jaw = head.bone('jaw', (0, HY + .2, -.4), (-13, 0, 2))                                       # hangs open: he is never quite finished talking
jaw.cube((-2.8, HY - 1.75, -4.7), (5.6, 2, 5.1), mat.skin(SKIN, contact=0, ao=.4))
jaw.cube((-1.25, HY - 2.1, -5.15), (2.5, 1.3, 1.3), skin, rot=(-6, 0, 0))
tongue = jaw.bone('tongue', (0, HY - .6, -1.6))
tongue.cube((-1.2, HY - .75, -3.9), (2.4, .9, 3), mat.skin('#b4545a', level=.6))
for s, n in ((-1, 'cheek_l'), (1, 'cheek_r')):
    ch = head.bone(n, (s * 2.7, HY + .9, -3.2))
    ch.cube((s * 2.95 - .85, HY - .1, -4.75), (1.7, 2.1, 2.3), burn, rot=(0, 10 * s, 0))
    ear = head.bone('ear' + n[5:], (s * 3.4, HY + 3, -.2), (0, -34 * s, 6 * s))
    ear.cube((3.2 if s > 0 else -5.6, HY + 1.6, -.7), (2.4, 3, .9), skin, faces={'south': burn})
    ear.cube((5.0 if s > 0 else -6.0, HY + 2.1, -.9), (1, 2.3, 1.2), burn)
LIP_OUT = (0, -2.6, -3.6)                                                                 # the pout waits inside the skull; clips bring it out
lips = head.bone('lips', (0, HY + 2.5, -1.4))
lp = lips.cube((-1.4, HY + 1.2, -1.4), (2.8, 2.6, 1.8), mat.skin(BURN, ao=0, contact=0, level=.6))
lp.art('north', '#', {'#': '#4a2028'})
# red face for the great blow: two shells that wait inside the head
hot = mat.skin(ramp(['#8a2f33', '#a63f3a', '#bb4f43', '#cc6552']), ao=0, contact=0, level=.55)
for n, y, h in (('flush_low', 0, 4.4), ('flush_high', 4, 4)):
    b = head.bone(n, (0, HY + 3, -1.1))
    b.cube((-3.5, HY + y, -4.6), (7, h, 5.4), hot, inflate=-.12, drop='up down south')

for s, n in ((-1, 'l'), (1, 'r')):
    c = s * 1.8
    top = 6.3 if s > 0 else 5.9
    head.cube((c - 1.5, HY + 2.7, -5.0), (3, 3.4, .9), eye)
    pu = head.bone('pupil_' + n, (c, HY + 4.2, -5))
    q = pu.cube((c - 1 - .15 * s, HY + 3.2, -5.2), (2, 2, .4), mat.flat(INK))
    q.art('north', 'o.\n..', {'o': '#fff6e4'})
    li = head.bone('lid_' + n, (c, HY + top, -4.6))
    li.cube((c - 1.6, HY + top - .5, -5.35), (3.2, 6.35 - top + .5, 1), mat.skin(SKIN, level=.55, ao=.4))
    br = head.bone('brow_' + n, (c, HY + 7, -5), (0, 0, -7 if s > 0 else 15))
    br.cube((c - 1.55, HY + 6.5, -5.5), (3.1, 1, .9), mat.hair(HAIR.tweak(dl=-.16), level=.42, detail=0))

# ---------------------------------------------------------------- hair: a small explosion that nobody combed out
head.cube((-3.75, HY + 2.4, .3), (7.5, 5.9, 2.4), hair)
head.cube((-3.8, HY + 7, -4.0), (7.6, 1.5, 6.4), hair)
head.cube((-3.85, HY + 4.6, -1.8), (7.7, 3, 2.4), hair)
for s in (-1, 1):
    head.cube((s * 3.4 - .5, HY + 3.9, -2.5), (1, 1.2, 1.3), hair)                 # sideburns, first attempt


def tuft(name, piv, spikes, **sp):
    """spikes = lists of (point, width): bent, pointed locks. A negative last width = singed tip."""
    b = head.bone(name, (piv[0], piv[1] + HY, piv[2]))
    for i, sk in enumerate(spikes):
        for j, ((p0, w0), (p1, w1)) in enumerate(zip(sk, sk[1:])):
            last = j == len(sk) - 2
            q0, q1 = np.array(p0, float) + (0, HY, 0), np.array(p1, float) + (0, HY, 0)
            w = w0 * .55 + abs(w1) * .45
            b.limb(q1, q0, (w, w * .85), singe if last and w1 < 0 else hair, grow=.25, roll=12 * (-1) ** (i + j))
    m.spring(name, **{**dict(stiffness=95, damping=7, gravity=.02, drag=.8, max=30), **sp})


tuft('hair_front', (0, 7.6, -2.6), [
    [((1.0, 7.4, -3.0), 2.6), ((-.4, 10.2, -4.2), 1.9), ((-3.0, 11.6, -4.4), -1)],
    [((-1.8, 7.4, -3.0), 2.3), ((-3.6, 9.2, -3.8), 1.4), ((-5.2, 9.4, -3.6), 1)]])
tuft('hair_crown', (0, 7.8, 0), [
    [((1.6, 7.6, -.6), 2.7), ((1.4, 10.8, .4), 2.0), ((-.8, 13.0, 1.6), 1)],
    [((-1.6, 7.6, 0), 2.6), ((-3.6, 10.2, 1.4), 1.8), ((-6.0, 11.0, 2.8), -1)]])
tuft('hair_back', (0, 6.6, 2.0), [
    [((1.6, 6.4, 1.4), 2.6), ((1.8, 8.4, 4.4), 1.8), ((.2, 10.2, 6.4), 1)],
    [((-1.6, 5.6, 1.6), 2.6), ((-2.6, 6.4, 4.4), 1.7), ((-4.6, 7.4, 6.2), -1)],
    [((.4, 3.4, 1.8), 2.4), ((.8, 2.6, 3.8), 1.4), ((.4, 2.8, 5.2), 1)]])
tuft('hair_side', (3.4, 6.6, 0), [[((3.2, 6.4, -.6), 2.0), ((4.8, 8.2, .2), 1.3), ((5.2, 10, 1), 1)]])

# ---------------------------------------------------------------- goggles: hinge at the back of the strap, so they can fall over the eyes
gog = head.bone('goggles', (0, HY + 7.4, 2.4), (5, 0, -5))
gog.cube((-4.05, HY + 7.2, -4.8), (8.1, 1.2, 7.6), strap)
frame = mat.leather(STRAP.tweak(dl=.03), level=.6, detail=.4)
for s in (-1, 1):
    c = (s * 1.9, HY + 8.6, -5.2)
    gog.cylinder(c, 1.85, 2.0, frame, sides=8, axis='z')
    gog.cube((c[0] - 1.25, c[1] - 1.25, -6.5), (2.5, 2.5, .6), mat.plain(SEA, level=.5, detail=0)).art('north', 'oo.\no..\n..d', {'o': '#f0fbf0', 'd': 1}, at=(0, 0))
gog.cube((-.5, HY + 8.3, -5.7), (1, .9, .9), brass)
m.spring('goggles', stiffness=190, damping=9, gravity=0, drag=.2, max=7, inertia=.8)


# ---------------------------------------------------------------- arms
def arm(side, S, E, W):
    k = 1 if side == 'r' else -1
    a = torso.bone('arm_' + side, S)
    S, E, W = map(np.array, (S, E, W))
    d = unit(E - S)
    a.limb(S - d * .7, S + d * 6.2, (2.2, 2.2), shirt, roll=8 * k)
    a.limb(S + d * 4.6, S + d * 6.8, (2.8, 2.8), roll, roll=-12 * k)
    a.limb(S + d * 6.4, E, (1.6, 1.6), skin, grow=.3)
    f = a.bone('fore_' + side, E)
    e = unit(W - E)
    f.limb(E - e * .9, E + e * 1.3, (2.3, 2.3), burn if k > 0 else skin, roll=12)                # knobbly elbow
    f.limb(E, W, (1.6, 1.6), skin, grow=.2)
    return f


fr_ = arm('r', hands.Sr, hands.Er0, hands.Wr0)
fl_ = arm('l', hands.Sl, hands.El0, hands.Wl0)
w = hands.Wr0
hr = fr_.bone('hand_r', w, euler(hands.Uhr0))
gx, gy, gz = hands.grip0
hr.cube((gx - 1.7, gy - 1.7, gz - 1.7), (3.4, 3.2, 3.6), mitt)
hr.cube((gx - 1.9, w[1] - 2.0, w[2] - 1.6), (3.8, 2.6, 3.6), mitt, rot=(-14, 0, 0))              # flared cuff
hr.cube((gx - 2.0, gy - .4, gz - 1.5), (1.4, 2.0, 3.2), mitt, rot=(0, 0, -14))
hr.cube((gx + .5, gy + .2, gz - 1.4), (1.3, 1.5, 3), mitt, rot=(0, 0, 12))
w = hands.Wl0
hl = fl_.bone('hand_l', w, euler(hands.Uhl0))
hl.cube((w[0] - .7, w[1] - 2.8, w[2] - 1.4), (1.4, 3.2, 2.8), palm)
th = hl.bone('thumb_l', (w[0] + .2, w[1] - .8, w[2] - 1.2), (0, 0, 0))
th.cube((w[0] - .4, w[1] - 2.9, w[2] - 2.2), (1.0, 2.2, 1.0), palm, rot=(-24, 0, 0))
fi = hl.bone('fing_l', (w[0], w[1] - 2.6, w[2]))
fi.cube((w[0] - .55, w[1] - 5, w[2] - .4), (1.1, 2.6, 1.8), palm)
ix = hl.bone('index_l', (w[0], w[1] - 2.6, w[2] - 1))
ix.cube((w[0] - .5, w[1] - 5.4, w[2] - 1.4), (1.0, 3, 1.0), palm)

ix.cube((w[0] - .6, w[1] - 4.6, w[2] - 1.5), (1.2, 1.3, 1.2), mat.linen('#e9dfc4', folds=0, contact=0, ao=.2))              # yesterday's burn

# ---------------------------------------------------------------- the pipe: 2.4 blocks of iron, always warm at the far end
p = (gx, gy, gz)
pipe = hr.bone('pipe', p, (0, 0, -hands.a0))
Z0 = gz + G0                      # mouthpiece
TIP = Z0 - Hands.LEN


def rod(z0, z1, r, mt, b=None, **kw):
    """z0, z1 measured from the mouthpiece."""
    return (b or pipe).cube((gx - r / 2, gy - r / 2, Z0 - z1), (r, r, z1 - z0), mt, **kw)


rod(0, 1.6, 1.4, brass)
rod(1.0, 2.2, 2.0, brass)
rod(1.6, 34, 1.2, iron)
rod(7, 17.5, 1.7, mat.wood('#8a6846', plank=0, axis='z'))
for z in (6.4, 17):
    rod(z, z + 1.2, 2.2, brass)
for z in (19.5, 20.8, 22.1):
    rod(z, z + .9, 1.8, rope)
rod(30, 31.4, 1.9, iron)
CHERRY = Ramp(['#33232d', '#452530', '#5a2731', '#6f2a35', '#83303a'])
tip = pipe.bone('tip_glow', (gx, gy, TIP + 1))


def warm(t):
    z = np.clip((t.pos_z - 0) / 4.4, 0, 1)
    t.lvl[:] = .92 - .75 * z
    t.glow[:] = np.where(z < .55, .35, 0)


hotm = mat.custom(CHERRY, fn=lambda t: warm(t), ao=0)


def typed_z(t, z0):
    t.pos_z = t.lpos[..., 2] - z0
    return t


warm_fn = warm
hotm.fn = lambda t: warm_fn(typed_z(t, TIP))
rod(34, 38.4, 1.5, hotm, tip)
rod(36.6, 38.4, 2.2, hotm, tip)
bub = pipe.bone('bubble', (gx, gy, TIP + .3))
BR = 8.75
big_ball(bub, (gx, gy, TIP - BR + .5), BR, spin=(gy, gz))
bub.cube((gx - 1.4, gy - 1.4, TIP - 1.4), (2.8, 2.8, 2), pane('square', alpha=.6, rim=.8))
m.glassy('bubble')
m.spring('bubble', stiffness=120, damping=6, gravity=.15, drag=.4, max=12)


# ---------------------------------------------------------------- legs: stilts in boots two sizes too big
def leg(side, H, K, A, toe, sockm, cuff):
    k = 1 if side == 'r' else -1
    H, K, A = map(np.array, (H, K, A))
    t = hips.bone('thigh_' + side, H)
    t.limb(H, K, (2.2, 2.4), pants, grow=.4)
    s = t.bone('shin_' + side, K)
    d = unit(A - K)
    s.limb(K - d * 1.2, K + d * 1.7, (2.9, 2.9), pants, roll=6 * k)                               # knees like door knobs
    s.limb(K, K + d * cuff, (1.8, 2.0), pants)
    s.limb(K + d * (cuff - 1.3), K + d * cuff, (2.5, 2.6), mat.cloth(PANTS, folds=0, level=.62), roll=-7 * k)
    s.limb(K + d * 3, A, (1.3, 1.3), sockm, grow=.3)
    f = s.bone('foot_' + side, A, (0, -toe * k, 0))
    x, y, z = A
    f.cube((x - 1.4, 1.4, z - 1.4), (2.8, 3, 3), boot, rot=(5, 0, 0))
    f.cube((x - 1.55, .6, z - 4.6), (3.1, 2, 6.4), boot)
    f.cube((x - 1.8, .65, z - 7.4), (3.6, 2.4, 3.4), boot, rot=(-7, 0, 0))
    f.cube((x - 1.75, 0, z - 7), (3.5, .8, 9), sole)
    m.foot(f, (x, 0, z - 2))
    return t, s, f


leg('r', (1.4, 18.8, -.8), (2.2, 11.0, -2.2), (2.4, 3.0, .6), 10, sock, 5.2)
leg('l', (-1.4, 18.8, -.8), (-3.6, 11.4, -3.8), (-4.6, 3.0, -1.6), 24, sock2, 3.2)

# ---------------------------------------------------------------- apron: two flaps, the right one tucked into the belt
ap = hips.bone('apron_l1', (-1.2, 20.2, -2.8), (4, 0, -3))
ap.cube((-3.1, 11.2, -3.7), (3.9, 9.4, .9), apron)
ap.cube((-3.6, 12.2, -3.4), (.9, 8, 2.8), apron, rot=(0, 16, 0), pivot=(-3.1, 16, -3.2))              # wraps round the side
ap2 = ap.bone('apron_l2', (-1.2, 11.5, -3.2), (-6, 0, 1))
ap2.cube((-3.4, 5.6, -3.8), (4.3, 6.2, .9), mat.leather(LEATHER, detail=.8, ragged=2, rag_width=2), drop='down')
ar = hips.bone('apron_r1', (1.4, 20.2, -2.8), (7, 0, 3))
ar.cube((.7, 14.6, -3.7), (2.7, 6, .9), apron, rot=(0, 0, 4))
ar.cube((.9, 15, -4.3), (2.5, 4.8, .8), apron_in, rot=(-5, 0, -16))                                 # folded up, pale inside out
m.spring('apron_l1', stiffness=90, damping=9, gravity=.12, drag=.7, max=25)
m.spring('apron_l2', stiffness=60, damping=7, gravity=.2, drag=1, max=35)
m.spring('apron_r1', stiffness=90, damping=8, gravity=.12, drag=.7, max=22)
# bow at the back
hips.cube((-.9, 19.6, .9), (1.8, 1.6, 1), strap)
for s, n in ((-1, 'tie_l'), (1, 'tie_r')):
    hips.cube((s * 1.8 - 1.3, 19.9, 1.1), (2.6, 1.4, .7), strap, rot=(0, 0, 24 * s))
    hips.chain(n, 2, (s * .6, 19.8, 1.6), lambda i: (1.1, .6, 4.4 - i), strap, first=(-8, 0, 9 * s), curve=(4, 0, 3 * s),
               spring=dict(stiffness=45, damping=5, gravity=.4, drag=1.2, max=60))


# ---------------------------------------------------------------- three glass floats: solid colour, one window of light each
def float_glass(t):
    t.add(1, .10 * t.n[1] - .22 * (t.v / max(t.h - 1, 1)) * t.side)
    if t.side and t.w >= 3:
        t.set((t.u == t.w // 2) | (t.v == t.h // 2 + 1) & (t.h > 3), ramp=rope.r, level=.62 - .25 * (t.v / t.h), lock=True)
        t.set((t.v == 0) & (t.u == 1) | (t.v == 1) & (t.u == 0) & (t.h > 2), level=.97, lock=True)


def fl_oat(i, at, cord, r, dl, dh, rr):
    b = hips.bone('float%d' % i, at, rr)
    x, y, z = at
    b.cube((x - .4, y - cord - .4, z - .4), (.8, cord + .6, .8), rope)
    b.cube((x - .8, y - cord - .8, z - .8), (1.6, 1, 1.6), rope)
    c = y - cord - r - .3
    gm = mat.custom(SEA.tweak(dl=dl, dh=dh), fn=float_glass, level=.62, edge=.7)
    q = r * .42
    for g in ((r, r - q, r - q), (r - q, r, r - q), (r - q, r - q, r)):
        b.box((x, c, z), [2 * v for v in g], gm)
    m.spring('float%d' % i, stiffness=38, damping=3.2, gravity=.8, drag=.8, max=60)


fl_oat(1, (-2.8, 20, -.4), 2.8, 2.3, -.04, 0, (0, 0, -8))
fl_oat(2, (-1.4, 19.9, 1.2), 4.8, 1.7, -.14, 14, (-6, 0, 0))
fl_oat(3, (2.4, 19.9, .4), 2.0, 1.4, .02, -20, (-4, 0, 8))

# ---------------------------------------------------------------- rig
m.look('head', .7, .6)
m.look('torso', .25, .2)
m.aim('torso')
m.socket('muzzle', 'pipe', (gx, gy, TIP))
m.socket('head', 'head', (0, 31, -1))
m.socket('chest', 'chest_breath', (0, 23, -2))
m.socket('overhead', 'root', (0, 46, 0))
m.socket('feet', 'root', (0, 0, 0))
m.spotlight((0, 31, -6), 8, .06)

# the bubble he hangs from (a3, float): off until code shows it. It stays put, he swings below it
BALL_N = (-3.4, 43.5, -1.5)                                                                # where his left hand closes round the glass loop
bal = root.bone('balloon', BALL_N)
bal.cube((BALL_N[0] - 1.8, BALL_N[1] - .5, BALL_N[2] - .5), (3.6, 1, 1), mat.glass(SEA, alpha=.85, rim=.95))
for q in (-2.1, 1.1):
    bal.cube((BALL_N[0] + q, BALL_N[1] - .5, BALL_N[2] - .5), (1, 3.2, 1), mat.glass(SEA, alpha=.85, rim=.95))
bal.cube((BALL_N[0] - 2.4, BALL_N[1] + 2.4, BALL_N[2] - 1.4), (4.8, 1.4, 2.8), mat.glass(SEA, alpha=.7, rim=.9))
big_ball(bal, (BALL_N[0], BALL_N[1] + 17, BALL_N[2]), 14)
m.glassy('balloon')
m.hide('balloon')
m.floating.add('balloon')
m.socket('balloon', 'balloon', (BALL_N[0], BALL_N[1] + 17, BALL_N[2]))
m.socket('hand_l', 'index_l', (hands.Wl0[0], hands.Wl0[1] - 5, hands.Wl0[2] - 1))
m.socket('breath', 'head', (0, HY + .2, -6.4))

if __name__ == '__main__':
    from bolko_anim import animate
    animate(m, hands)
    m.save()
    for n in m.notes:
        print('note:', n)
