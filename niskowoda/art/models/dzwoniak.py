"""Dzwoniak: something small and pale that moved into a cracked church bell and now carries it like a skirt.
Camp guard, 1.8 blocks high. The bell reads MORZE ODDAJ DOM (sea, give the house back)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.geom import euler, rot3
import numpy as np

m = Model('dzwoniak', stride=0.9)

# ---------------------------------------------------------------- palette: brown bronze, sea-green rust, a pale pink tenant
BRONZE = metal_ramp('#94683a')
VERDI = ramp('#66967f', n=5, dark=0.15, light=0.12, shift=14)
PALE = ramp('#e2bfa6', dark=0.30, light=0.10)
ROSE = ramp('#b8746f', dark=0.26, light=0.14)
OAK = ramp('#6d5646', dark=0.24, light=0.16)
INK = '#2a1b2b'
bell_m = mat.brass(BRONZE, patina=VERDI, patina_share=0.14, hammered=0.12, shine=0.3, contact=.35, edge=1)
bell_c = mat.brass(BRONZE, shine=0.4, hammered=0.0, contact=.35)
bell_f = mat.brass(BRONZE, shine=0.0, hammered=0.0, detail=.6, level=.54, contact=.5)
hollow = mat.plain(ramp('#3b2a30', n=5, dark=0.14, light=0.12), level=0.28, edge=0.3)
crab = mat.shell(PALE, gloss=0.4, level=0.60)
crab_r = mat.shell(ROSE, gloss=0.3)
crab_s = mat.skin(ramp('#d99c93', dark=.26, light=.12))
eye = mat.plain(ramp('#f4ead6', dark=0.22, light=0.05), level=0.66)
oak = mat.driftwood(OAK)
iron = mat.iron('#4d4a55', hammered=0.2)
rope = mat.rope('#b59a70')
moss = mat.moss('#7c8c4a')
barn = mat.bone('#d9cdb4')



def ring8(bone, y0, r0, y1, r1, w, thick, mat_, skip=(), **kw):
    """Ring of 8 staves that lean from radius r0 at y0 to r1 at y1: the flare of a bell. Stave 0 looks at +x, 2 at the front."""
    L, t = np.hypot(r0 - r1, y1 - y0), np.degrees(np.arctan2(r0 - r1, y1 - y0))
    out = {}
    for i in range(8):
        if i in skip:
            continue
        a = np.radians(45 * i)
        q = (r0 + r1) / 2 - thick / 2
        rot_ = euler(rot3((0, 45 * i, 0)) @ rot3((0, 0, t)))
        out[i] = bone.box((q * np.cos(a), (y0 + y1) / 2, 1 - q * np.sin(a)), (thick, L, w), mat_, rot=[round(float(v), 3) for v in rot_], **kw)
    return out


root = m.bone('root')
body = root.bone('body', (0, 6, 0))

# ---------------------------------------------------------------- the tenant
body.cube((-5, 3.4, -7), (10, 5, 7), crab_r)
body.cube((-4, 3.8, -.6), (8, 5.4, 5), crab_s, rot=(-10, 0, 3))         # the soft naked back that hermits are ashamed of
body.cube((-2.6, 4.4, 3.6), (5, 4, 4), crab_s, rot=(-34, 12, 0))
face = body.bone('head', (0, 7, -6))
face.cube((-3.5, 4.2, -10), (7, 4.6, 5), crab)
face.cube((-2, 3.6, -10.8), (4, 2.4, 1.2), crab_r).art('north', """
#..#
.##.
""", {'#': INK}, at=('center', 0))
for s, x, y, k, lid, tilt in (('l', -2.5, 10.8, 5, 1.2, 9), ('r', 2.6, 9.2, 4, 1.8, -14)):
    st = face.bone('stalk_' + s, (x, 8.6, -8.4), (0, 0, tilt))
    st.cube((x - .75, 8, -9.1), (1.5, y - 7, 1.5), crab_r)
    e = st.bone('eye_' + s, (x, y, -8.8))
    b = e.cube((x - k / 2, y + .2, -11.4), (k, k, k), eye)
    b.art('north', """
    .oKK.
    .KKK.
    .KKK.
    .KKg.
    """ if s == 'l' else """
    oKK.
    KKK.
    KKg.
    """, {'K': INK, 'o': '#fffaf0', 'g': '#8a4f63'}, at=(0, 1))
    l = e.bone('lid_' + s, (x, y + k + .4, -8.8))
    l.cube((x - k / 2, y + .2 + k - lid, -11.4), (k, lid, k), crab, inflate=0.3)
m.spring(['stalk_l', 'stalk_r'], stiffness=150, damping=9, gravity=0, drag=0.4, max=22)
for s, k in (('l', -1), ('r', 1)):                                      # shrimp whiskers
    face.chain('whisk_%s' % s, 2, (k * 2.6, 6.8, -9.6), lambda i: (.8, .8, 6 - i * .5), crab_r, axis='-z', first=(58, -30 * k, 0), curve=(-32, -18 * k, 0),
               spring=dict(stiffness=50, damping=4, gravity=.1, max=50))

# ---------------------------------------------------------------- the bell. The hole at the front is the crack: the front door
bell = body.bone('bell', (0, 12, 1), (-3, 0, 5))
dark = {'west': hollow, 'down': hollow}
ring8(bell, 4.4, 12.6, 7.4, 10.9, 10.4, 2.4, bell_c, skip=(2,), faces=dark)
ring8(bell, 7.2, 10.9, 12, 8.7, 9.2, 1.8, bell_m, skip=(2,), faces=dark)
waist = ring8(bell, 11.8, 8.8, 22, 7.5, 7, 1.6, bell_f, skip=(2,), faces=dark)
bell.cylinder((0, 22.6, 1), 7, 2, bell_c)
bell.box((0, 24, 1), (9, 1.6, 9), bell_c, rot=(0, 22, 0))
bell.cube((-4.4, 20.4, -3.4), (8.8, 1, 8.8), hollow)                           # ceiling inside
waist[2] = bell.cube((-3.5, 18.8, -7.2), (7, 3.4, 1.6), bell_f, rot=(7, 0, 0))
bell.cube((2.4, 12, -8.2), (1.8, 7.4, 1.6), bell_f, rot=(7, 0, 5))           # jagged edges
bell.cube((-4.3, 15.6, -8), (1.8, 3.8, 1.6), bell_f, rot=(7, 0, -12))
# cast relief: herrings and anchors taking turns under the shoulder
HERRING = ["......", "..##.#", ".#o###", "..##.#", "-.--.-"]
ANCHOR = ["..#..", ".###.", "..#..", "#.#.#", ".###.", "-.-.-"]
for i, w in waist.items():
    if i == 2:
        continue
    w.art('north' if i == 2 else 'east', HERRING if i % 2 else ANCHOR, {'#': '+1.7', 'o': '-1', '-': '-1.2'}, at=('center', 2 if i != 2 else -1))
m.decal(band('y', 14.6, 15.4), level=-.13, bones='bell', space='bone')
m.decal(band('y', 13.8, 14.6), level=.10, bones='bell', space='bone')
m.decal(line([(1.0, 18.4, -7.6), (2.2, 19.6, -7), (.9, 20.6, -7), (1.9, 22, -6.8), (1.0, 23, -6.4)], .55), ramp=hollow.r, level=-.2, bones='bell', space='bone')
# verdigris runs down from the shoulder
for x, z, a, b in ((6.5, 4, 23, 13), (-7.2, 3, 23.6, 8), (-3, 9.4, 23, 10), (4, 9, 24, 15), (-6.4, -3, 15, 6), (8, -5, 11, 5)):
    m.decal(line([(x, a, z), (x * 1.2, b, 1 + (z - 1) * 1.2)], .9), ramp=VERDI, bones='bell', space='bone')
bell.cube((-7.6, 21.6, -2), (6, 1.8, 6), moss, rot=(0, 14, 10))          # moss keeps to its left shoulder
bell.cube((-8.8, 17.4, -.6), (1.6, 5, 4), moss, rot=(0, -8, 5))
for x, y, z, k in ((9.4, 7.4, 4, 2.2),):
    bell.cube((x, y, z), (k, k, k), barn, rot=(0, 20, -14))

# headstock: a broken oak beam with iron straps, worn at a rakish angle
yoke = bell.bone('yoke', (0, 25, 1), (0, 16, -5))
yoke.cube((-9, 25.4, -1), (17, 3.6, 4), oak)
yoke.cube((7.6, 25.8, -.6), (2.6, 1.5, 2.6), oak, rot=(0, 0, 9))
yoke.cube((-4, 24, -1.4), (1.8, 5.4, 4.8), iron)
yoke.cube((2.2, 24, -1.4), (1.8, 5.4, 4.8), iron)
yoke.cube((-8.5, 25.1, -1.3), (1.8, 4.2, 4.6), rope)
rp = yoke.chain('rope', 4, (-8.6, 26, 3.4), lambda i: (1.3, 1.3, 4.4), rope, axis='-y', first=(16, 0, -14), curve=(-3, 0, 2), overlap=.3,
                spring=dict(stiffness=44, damping=5, gravity=.7, max=55, inertia=.7))

# clapper, seen only when the bell goes up
cl = bell.bone('clapper', (0, 20, 1))
cl.cube((-.5, 9, .5), (1, 11.6, 1), iron)
cl.cube((-1.5, 6.6, -.5), (3, 3, 3), iron)
m.spring('clapper', stiffness=20, damping=2.0, gravity=.8, max=40)

# ---------------------------------------------------------------- legs peep out from under the lip, knees up
for i, (z, kx, kz, fx, fz) in enumerate(((-5, 12.5, -7, 14.5, -10), (0, 14, 1, 16.5, 1), (5, 12, 9, 14, 12))):
    l = body.bone('leg_l%d' % (i + 1), (-5, 4, z))
    l.limb((-kx, 5.4, kz), (-4, 3.6, z), (2.4, 2.4), crab, grow=.5)
    l.limb((-kx, 5.8, kz), (-fx, 0, fz), (1.5, 1.5), crab_r, grow=0)
    m.foot(l, (-fx, 0, fz))
    m.mirror('leg_l%d' % (i + 1))

# ---------------------------------------------------------------- nervous fists
a = body.bone('arm_l', (-4, 5.5, -7))
a.limb((-4, 4.6, -7), (-8.4, 3.6, -13.5), (2, 2), crab_r, grow=.4)
h = a.bone('claw_l', (-8.4, 3.6, -13.5), (14, 18, 16))
h.cube((-10.9, 2.8, -15.6), (5, 4, 3.6), crab)
h.cube((-7.2, 6, -15.2), (2, 4.2, 2.8), crab_r, rot=(0, 0, -10))
up = h.bone('pinch_l', (-10, 6.4, -13.8), (0, 0, 0))
up.cube((-11.8, 5.8, -15.4), (2.8, 4.2, 3.2), crab, rot=(0, 0, 8))
up.cube((-11.4, 9.2, -15), (2, 4, 2.4), crab, rot=(0, 0, -30))
m.mirror('arm_l', share=False)
m['claw_r'].rot = (26, -8, -4)

m.look('head', .5, .35)
m.look('stalk_l', .35, .4)
m.look('stalk_r', .35, .4)
m.socket('head', 'head', (0, 11, -9))
m.socket('chest', 'body', (0, 8, 0))
m.socket('overhead', 'root', (0, 36, 0))
m.socket('muzzle', 'root', (0, 1, -12))
m.socket('feet', 'root', (0, 0, 0))

# ================================================================ animation
LEGS = ['leg_%s%d' % (s, i) for s in 'lr' for i in (1, 2, 3)]


def stand(c):
    for b in LEGS:
        c.plant([b], mode='slide')


def blink(c, *ts):
    for t in ts:
        for s, k, o in (('l', 3.6, 0), ('r', 2.2, .02)):
            c.scale('lid_' + s, [(t, 1, 'linear'), (t + .05 + o, (1, k, 1), 'out_quad'), (t + .10 + o, (1, k, 1), 'linear'), (t + .2, 1, 'in_out_sine')])


ZERO = {b: {'rot': (0, 0, 0), 'pos': (0, 0, 0)} for b in ('body', 'bell', 'head', 'arm_l', 'arm_r')}
ZERO.update({b: (0, 0, 0) for b in ('claw_l', 'claw_r', 'pinch_l', 'pinch_r', 'stalk_l', 'stalk_r')})
m.pose('zero', ZERO)

# idle: the bell sits on its knees; it looks left, looks right, tugs the bell down, hides for a moment
c = m.clip('idle', 4.4, loop=True)
c.sway('body', 'y', .3, 2.2, channel='pos').sway('bell', 'z', .8, 4.4).sway('bell', 'x', .7, 2.2, phase=.3)
c.rot('stalk_l', [(0, (0, 0, 0)), (.7, (0, 0, 0)), (.9, (-4, 26, 6), 'out_back'), (1.6, (-4, 24, 6)), (1.85, (2, -20, -4), 'in_out_cubic'), (2.6, (2, -18, -4)), (2.8, (0, 0, 0))])
c.rot('stalk_r', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.05, (-4, 20, 4), 'out_back'), (1.6, (-4, 18, 4)), (2.0, (4, -26, -6), 'out_back'), (2.6, (4, -24, -6)), (2.85, (0, 0, 0))])
c.key(3.0, 'zero', only=['bell', 'head']).key(3.16, {'bell': dict(rot=(-5, 0, 0), pos=(0, .8, 0)), 'head': dict(pos=(0, .4, .6))}, 'out_quad')
c.key(3.3, {'bell': dict(rot=(9, 0, 0), pos=(0, -2.4, -.6)), 'head': dict(pos=(0, -1.6, 2.4))}, 'in_quad').key(3.8, {'bell': dict(rot=(8, 0, 0), pos=(0, -2.2, -.6)), 'head': dict(pos=(0, -1.4, 2.2))}, 'linear')
c.key(4.2, 'zero', only=['bell', 'head'])
c.rot('claw_l', [(0, (0, 0, 0)), (3.0, (0, 0, 0)), (3.16, (-10, 0, -14)), (3.3, (14, 0, 12), 'in_quad'), (3.8, (12, 0, 10)), (4.2, (0, 0, 0))])
c.rot('claw_r', [(0, (0, 0, 0)), (3.0, (0, 0, 0)), (3.16, (-10, 0, 14)), (3.3, (14, 0, -12), 'in_quad'), (3.8, (12, 0, -10)), (4.2, (0, 0, 0))])
c.rot('pinch_l', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.3, (0, 0, -16), 'out_quad'), (1.4, (0, 0, 0)), (1.5, (0, 0, -16), 'out_quad'), (1.65, (0, 0, 0))])
blink(c, .4, 1.72, 3.95)
stand(c)

# run: lifts the bell like a skirt and scuttles
c = m.clip('run', 0.45, loop=True)
c.sway('body', 'y', .8, .225, bias=.8, channel='pos').sway('body', 'z', 4.5, .45).sway('body', 'x', 2, .225, phase=.3, bias=-5)
c.sway('bell', 'y', .7, .225, phase=.3, bias=2.2, channel='pos').sway('bell', 'z', 6, .45, phase=.22).sway('bell', 'x', 3, .225, phase=.45, bias=-6)
c.sway('arm_l', 'z', 4, .225, bias=-6).sway('arm_r', 'z', 4, .225, phase=.5, bias=6)
c.sway('claw_l', 'x', 9, .225, phase=.2, bias=10).sway('claw_r', 'x', 9, .225, phase=.7, bias=10)
c.sway('head', 'x', 2, .225, phase=.2, bias=8).sway('stalk_l', 'x', 5, .225, phase=.3, bias=-8).sway('stalk_r', 'x', 5, .225, phase=.45, bias=-8)
for i, b in enumerate(LEGS):
    c.step([b], phase=(.0, .5, .1, .5, .0, .6)[i], duty=.5, lift=3.2, mode='slide', toe=0)

# attack: crawls under, heaves the bell overhead with both fists, wobbles, and slams it down on the target
ACT = ['body', 'bell', 'head', 'arm_l', 'arm_r', 'claw_l', 'claw_r', 'stalk_l', 'stalk_r', 'pinch_l', 'pinch_r']
m.pose('duck', {'body': dict(rot=(4, 0, 0), pos=(0, -1.6, 1)), 'bell': dict(rot=(8, 0, -3), pos=(0, -2, 0)), 'head': dict(pos=(0, -1, 2)), 'arm_l': (0, 10, 0), 'arm_r': (0, -10, 0),
                'claw_l': (30, 0, 10), 'claw_r': (30, 0, -10), 'stalk_l': (14, 0, 0), 'stalk_r': (14, 0, 0), 'pinch_l': (0, 0, 0), 'pinch_r': (0, 0, 0)})
m.pose('heave', {'body': dict(rot=(16, 0, 0), pos=(0, 1.6, 3)), 'bell': dict(rot=(22, 0, -4), pos=(0, 8.6, 3)), 'head': dict(rot=(-6, 0, 0), pos=(0, .5, 0)), 'arm_l': dict(rot=(58, 0, 6), pos=(0, 3, -1)), 'arm_r': dict(rot=(58, 0, -6), pos=(0, 3, -1)),
                 'claw_l': (18, 0, -8), 'claw_r': (18, 0, 8), 'stalk_l': (-14, 0, 8), 'stalk_r': (-14, 0, -8), 'pinch_l': (0, 0, -18), 'pinch_r': (0, 0, 18)})
m.pose('slam', {'body': dict(rot=(-13, 0, 0), pos=(0, -1.8, -5)), 'bell': dict(rot=(-2, 0, 4), pos=(0, -3.4, -2)), 'head': dict(rot=(8, 0, 0), pos=(0, -2, 3)), 'arm_l': dict(rot=(-6, -16, 0), pos=(0, 0, 0)), 'arm_r': dict(rot=(-6, 16, 0), pos=(0, 0, 0)),
                'claw_l': (-20, 0, 0), 'claw_r': (-20, 0, 0), 'stalk_l': (30, 0, 0), 'stalk_r': (34, 0, 0), 'pinch_l': (0, 0, 0), 'pinch_r': (0, 0, 0)})
c = m.clip('attack', 1.6)
c.key(0, 'zero').key(.18, 'duck', 'out_quad').key(.46, 'heave', 'out_back').key(.66, 'heave', 'linear', amount=1.07).key(.8, 'slam', 'in_quart')
c.key(.9, 'slam', 'out_quad', amount=.8).key(1.1, 'slam', 'smooth', amount=.85).key(1.6, 'zero', 'in_out_sine')
c.shake('bell', (0, 0, 3), freq=13, start=.44, end=.72, decay=.5).shake('bell', (4, 0, 7), freq=11, start=.8, end=1.5)
c.squash('bell', [(0, 1), (.74, 1.0), (.8, 1.0, 'linear'), (.83, .84, 'out_quad'), (.94, 1.06), (1.06, 1)])
c.mark('hit', .8)
stand(c)

# attack_2: a quick shove with the fists, used up close
m.pose('jab0', {'body': dict(rot=(3, 16, 0), pos=(0, -.6, 1.6)), 'arm_l': (12, 30, 0), 'claw_l': (10, 0, 0), 'pinch_l': (0, 0, 26), 'stalk_l': (10, 0, 0), 'stalk_r': (10, 0, 0), 'bell': (4, 0, -5)})
m.pose('jab1', {'body': dict(rot=(-5, -20, 0), pos=(0, .4, -3.4)), 'arm_l': (4, -26, 0), 'claw_l': (-34, 0, 0), 'pinch_l': (0, 0, -30), 'stalk_l': (-12, 0, 0), 'stalk_r': (-12, 0, 0), 'bell': (-5, 0, 7)})
c = m.clip('attack_2', .7)
c.key(0, 'zero').key(.22, 'jab0', 'out_cubic').key(.34, 'jab1', 'in_quart').key(.42, 'jab1', 'out_quad', amount=.85).key(.7, 'zero', 'in_out_sine', only=['body', 'bell', 'arm_l', 'claw_l', 'pinch_l', 'stalk_l', 'stalk_r'])
c.shake('bell', (3, 0, 4), freq=11, start=.34).mark('hit', .34)
stand(c)

# hit: the bell takes it and rings
c = m.clip('hit', .4)
c.key(0, 'zero').key(.06, {'body': dict(rot=(8, 0, 4), pos=(0, -.8, 1.6)), 'bell': dict(rot=(6, 8, -8), pos=(0, -.8, 0)), 'head': dict(pos=(0, -1, 2.4)), 'stalk_l': (24, 0, 10), 'stalk_r': (28, 0, -10)}, 'out_quart')
c.key(.4, 'zero', 'out_back').shake('bell', (4, 0, 6), freq=13, start=.06)
stand(c)

# death: throws both fists up, the bell drops over it like a lid, one claw still sticks out, twitches, and gives up
c = m.clip('death', 1.5)
FLAT = {b: dict(pos=((2.5 if '_l' in b else -2.5), 0, 0), rot=(0, 0, 14 if '_l' in b else -14)) for b in LEGS}
c.key(0, 'zero').key(.2, 'heave', 'out_cubic', amount=.62)
c.key(.46, {'body': dict(rot=(-2, 0, 0), pos=(0, -3.2, -1)), 'bell': dict(rot=(4, -14, 6), pos=(0, -1.4, -1)), 'head': dict(rot=(-20, 0, 0), pos=(0, -1.6, 5)), 'stalk_l': (54, 0, 0), 'stalk_r': (60, 0, 0),
            'arm_l': (-2, 30, 0), 'claw_l': (20, 0, 60), 'pinch_l': (0, 0, -10), 'arm_r': (4, -10, 0), 'claw_r': (-40, 20, 0), 'pinch_r': (0, 0, -20)}, 'in_quart')
c.key(.44, {b: (0, 0, 0) for b in ()}).shake('bell', (5, 0, 10), freq=8, start=.46, end=1.5, decay=5)
c.rot('claw_r', [(.8, (-40, 20, 0)), (.92, (-14, 20, 0), 'out_quad'), (1.05, (-36, 20, 0)), (1.16, (-20, 20, 0), 'out_quad'), (1.4, (-52, 24, -10), 'in_quad')])
c.key(1.5, {'pinch_r': (0, 0, 34)}, 'in_quad')
for b in LEGS:
    c.pos(b, [(0, 0), (.2, 0), (.46, FLAT[b]['pos'], 'in_quad')]).rot(b, [(0, 0), (.2, 0), (.46, FLAT[b]['rot'], 'in_quad')])

# spawn: an abandoned bell lies there; it shivers, grows knees, then eyes
c = m.clip('spawn', 1.3)
SHUT = {'body': dict(pos=(0, -4, 0)), 'bell': dict(rot=(3, 0, -5), pos=(0, 0, 0)), 'head': dict(rot=(-10, 0, 0), pos=(0, -2, 6)), 'stalk_l': (60, 0, 0), 'stalk_r': (64, 0, 0),
        'arm_l': dict(rot=(0, 40, 0), pos=(3, 0, 7)), 'arm_r': dict(rot=(0, -40, 0), pos=(-3, 0, 7)), 'claw_l': (0, 40, 0), 'claw_r': (0, -40, 0)}
Z2 = {k: ({q: (0, 0, 0) for q in v} if isinstance(v, dict) else (0, 0, 0)) for k, v in SHUT.items()}
c.key(0, SHUT).key(.42, SHUT).key(.62, {k: v for k, v in Z2.items() if k in ('body', 'bell')}, 'out_back')
c.key(.6, {k: v for k, v in SHUT.items() if k not in ('body', 'bell')}).key(.86, {k: v for k, v in Z2.items() if k not in ('body', 'bell')}, 'out_back').key(1.3, Z2)
c.shake('bell', (3, 0, 7), freq=9, start=.08, end=.5, decay=2)
for b in LEGS:
    k = 1 if '_l' in b else -1
    c.pos(b, [(0, (7 * k, 3, 0)), (.42, (7 * k, 3, 0)), (.6, 0, 'out_back')])
    c.scale(b, [(0, .3), (.42, .3), (.58, 1, 'out_quad')])
m.save()
