"""Dzwonnik: a hermit crab that stole a ship's bell. The kit's reference example, read it next to tools/nk/README.md."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('_example_crab', stride=0.9)

# ---------------------------------------------------------------- palette: terracotta crab, old brass, one teal accent
CHITIN = ramp('#c4623c', dark=0.30, light=0.18)
CREAM = ramp('#ecc99a', dark=0.26, light=0.10)
BRASS = metal_ramp('#ad8238')
VERDI = ramp('#5f9f8c', n=5, dark=0.24, light=0.14)
INK = '#2c1d2b'
crab = mat.shell(CHITIN, freckles=CREAM, share=0.10)
crab_plain = mat.shell(CHITIN, gloss=0.4)
belly = mat.shell(CREAM, gloss=0.0, level=0.45)
brass = mat.brass(BRASS, patina=VERDI, patina_share=0.22, hammered=0.15)
brass_clean = mat.brass(BRASS, shine=0.5)
hollow = mat.plain(ramp('#4a3230', n=5, dark=0.16, light=0.12), level=0.3)
rope = mat.rope('#b89a68')
eye = mat.plain(ramp('#f3e7cf', dark=0.22, light=0.05), level=0.62)
anem = mat.plain(ramp('#c76f86', n=5, dark=0.25, light=0.16))
moss = mat.moss('#7f9348')

# ---------------------------------------------------------------- body: wide, low, chin out
root = m.bone('root')
body = root.bone('body', (0, 5, 0))
body.soft((-5.5, 3, -8), (11, 5, 10), crab, r=1)
body.cube((-4.5, 2.4, -7.5), (9, 2, 9), belly)
body.cube((-4, 7.4, -7.6), (8, 1, 5), crab, rot=(5, 0, 0))              # brow plate catches the light
body.cube((-3, 3.4, -8.6), (6, 3, 1), belly).art('north', """
.####.
#.++.#
""", {'#': INK, '+': '#7c2f3a'}, at=('center', 1))
for s in (-1, 1):                                                       # mouth parts
    j = body.bone('jaw_l' if s < 0 else 'jaw_r', (2 * s, 4.2, -8.4))
    j.cube((2 * s - .5, 1.6, -9.2), (1, 2.6, 1), crab_plain, rot=(-8, 0, 10 * s))


# ---------------------------------------------------------------- eyes on stalks, one lid lazier than the other
def stalk(side, x, h, lid, tilt):
    b = body.bone('stalk_' + side, (x, 8, -6), (0, 0, tilt))
    b.cube((x - .75, 7.5, -6.75), (1.5, h + 1, 1.5), crab_plain)
    e = b.bone('eye_' + side, (x, 8 + h, -6))
    y = 8 + h
    ball = e.cube((x - 2, y, -8), (4, 4, 4), eye)
    ball.art('north', """
    .oKK
    .KKK
    .KKg
    """ if side == 'l' else """
    oKK.
    KKK.
    KKg.
    """, {'K': INK, 'o': '#fffaf0', 'g': '#7a4a63'}, at=(0, 1))
    l = e.bone('lid_' + side, (x, y + 4.3, -6))               # hinge on top: a blink is a stretch downwards
    l.cube((x - 2, y + 4 - lid, -8), (4, lid, 4), crab_plain, inflate=0.3)
    e.cube((x - 2, y - .5, -8), (4, 1, 4), crab_plain, inflate=0.25)


stalk('l', -2.8, 5, 1, 8)
stalk('r', 2.8, 3.5, 2, -10)
m.spring(['stalk_l', 'stalk_r'], stiffness=140, damping=9, gravity=0.0, drag=0.5, max=28)

# ---------------------------------------------------------------- the bell: worn like a hat on the back, far too big
bell = body.bone('bell', (0, 5, 3), (30, 0, -8))
bell.ring((0, 6, 4), 9, 2, 2, brass, sides=8)
bell.cylinder((0, 7.6, 4), 7.9, 1.6, brass)
bell.cylinder((0, 11.6, 4), 7, 6.6, brass)
bell.cylinder((0, 16, 4), 5.4, 2.4, brass)
bell.cylinder((0, 7.2, 4), 7.0, .6, hollow)
bell.cube((-2.5, 17.3, 3), (1, 3, 2), brass_clean)
bell.cube((1.5, 17.3, 3), (1, 3, 2), brass_clean)
bell.cube((-2.5, 19.6, 3), (5, 1, 2), brass_clean)
m.decal(band('y', 9.9, 10.8), level=-0.17, bones='bell', space='bone')           # one turned groove with a lit lip
m.decal(band('y', 10.8, 11.6), level=0.12, bones='bell', space='bone')
m.decal(line([(3.4, 4, -4), (3.0, 7.4, -4), (4.2, 9, -3.6), (3.2, 11, -3), (3.8, 12.4, -3)], 0.55), ramp=hollow.r, level=-0.15, bones='bell', space='bone')
for p, s, r in (((2.6, 16.6, 5), (4, 1, 4), (0, 20, -14)), ((4.4, 13.8, 5.6), (2, 3, 4), (0, 45, 8)), ((5.2, 11.6, 7), (1.6, 3, 3), (0, 45, 0)),
                ((3.6, 12.6, 8.6), (2, 2, 1.6), (0, 20, 0))):              # moss creeps down one side in overlapping pads
    bell.cube(p, s, moss, rot=r)
for x, y, z, k in ((-6.6, 9.8, 2, 2), (-6.2, 9.4, 5, 1), (-5.6, 11.6, .4, 1)):       # barnacles
    bell.cube((x - .5, y, z), (k + 1, k, k), belly, rot=(0, 0, 14))
# rope and clapper drag behind like a stolen lunch
bend = [(12, 8, 0), (36, 0, 0), (0, 0, 0), (-32, 6, 0), (-46, 6, 0)]
line_ = bell.chain('rope', 5, (0, 18, 5), (1.4, 1.4, 4), rope, axis='z', curve=lambda i: bend[i], overlap=.3,
                   spring=dict(stiffness=120, damping=8, gravity=0.0, max=28, inertia=0.6))
end = line_[-1].bone('clapper', (0, 18, 25))
end.cube((-.5, 17.5, 25), (1, 1, 2), mat.iron('#5b5762'))
end.cube((-1.5, 16.5, 26.5), (3, 3, 3), brass_clean)
end.cube((-1, 17, 29), (2, 2, 1), brass_clean)

# an anemone found a home on the shoulder: the only thing that glows
an = bell.bone('anemone', (-4.6, 15.5, 1), (-14, 0, 26))
an.cylinder((-4.6, 16.2, 1), 1.6, 2.4, anem)
for i, (dx, dz, rx, rz) in enumerate(((-1, -1, -26, 22), (1, -1, -22, -26), (1, 1, 24, -20), (-1, 1, 20, 28), (0, 0, 0, 0))):
    t = an.chain('tent%d_' % i, 3 if i in (0, 4) else 2, (-4.6 + dx * .8, 17, 1 + dz * .8), lambda k: (1, 1, 2), anem, axis='y', first=(rx, 0, rz), curve=(-rx * .5, 0, -rz * .5))
    t[-1].cubes[0].art('sides', '#', {'#': ('#a8f5dc', 'glow')}, at=(0, 0)).art('up', '#', {'#': ('#d6ffee', 'glow')})
    m.spring(t, stiffness=60, damping=5, gravity=0.0, drag=1.0, max=40)

# ---------------------------------------------------------------- legs
for i, (z, kx, kz, fx, fz) in enumerate(((-3.5, 9, -5, 11.5, -7), (-.5, 10, -.5, 13, -1), (2, 9, 3.5, 11.5, 6))):
    n = 'leg_l%d' % (i + 1)
    a = body.bone(n, (-4.5, 5, z))
    a.limb((-kx, 8.5, kz), (-4, 5, z), (2, 2), crab, grow=.4)
    b = a.bone('shin_l%d' % (i + 1), (-kx, 8.5, kz))
    b.limb((-kx, 9, kz), (-(kx + fx) / 2, 4, (kz + fz) / 2), (2, 2), crab, grow=.2)
    c = b.bone('tip_l%d' % (i + 1), (-(kx + fx) / 2, 4, (kz + fz) / 2))
    c.limb((-(kx + fx) / 2, 4.5, (kz + fz) / 2), (-fx, 0, fz), (1, 1), belly, grow=0)
    m.foot(c, (-fx, 0, fz))
    m.mirror(n)

# ---------------------------------------------------------------- claws: one to be proud of, one for soup
a = body.bone('arm_l', (-5, 5, -6))
a.limb((-5, 5, -6), (-9.5, 4.5, -8.5), (2.5, 2.5), crab_plain, grow=.5)
h = a.bone('claw_l', (-9.5, 4.5, -8.5), (24, -14, 6))
h.soft((-13, 1.5, -14.5), (7, 6, 6), crab, r=1)
h.cube((-12, 2, -15.5), (5, 5, 2), crab_plain)
up = h.bone('pinch_up_l', (-9.5, 6, -14.5), (16, 0, 0))
up.cube((-12, 4.6, -20), (5, 3, 6), crab)
up.cube((-11.5, 3.2, -22), (4, 3.4, 3), crab, rot=(-14, 0, 0))
for z in (-16, -18.2):
    up.cube((-10.5, 3.8, z), (1, 1, 1), belly)
lo = h.bone('pinch_lo_l', (-9.5, 3, -14.5), (-8, 0, 0))
lo.cube((-11.5, 1.2, -19.5), (4, 2, 6), belly)
lo.cube((-11, 2, -21), (3, 2, 2), belly, rot=(12, 0, 0))
a = body.bone('arm_r', (5, 5, -6))
a.limb((5, 5, -6), (8, 3.5, -9.5), (2, 2), crab_plain, grow=.4)
h = a.bone('claw_r', (8, 3.5, -9.5), (10, 20, 0))
h.cube((6.5, 2, -12.5), (3, 3, 4), crab)
up = h.bone('pinch_up_r', (8, 4.5, -12.5), (10, 0, 0))
up.cube((7, 3.5, -15.5), (2, 1.5, 3.5), crab_plain)
lo = h.bone('pinch_lo_r', (8, 2.5, -12.5), (-6, 0, 0))
lo.cube((7, 2, -15), (2, 1, 3), belly)

m.look('stalk_l', 0.5, 0.4)
m.look('stalk_r', 0.5, 0.4)
m.socket('head', 'body', (0, 8, -5))
m.socket('chest', 'body', (0, 6, 0))
m.socket('overhead', 'root', (0, 24, 0))
m.socket('muzzle', 'claw_l', (-8, 5, -18))

# ================================================================ animation
LEGS = [(s, i) for s in 'lr' for i in (1, 2, 3)]
def chain_of(s, i):
    return ['leg_%s%d' % (s, i), 'shin_%s%d' % (s, i), 'tip_%s%d' % (s, i)]


def gait(c, **kw):
    """Tripod gait: front and back of one side step together with the middle of the other."""
    for s, i in LEGS:
        k = 1 if s == 'l' else -1
        c.step(chain_of(s, i), phase=0.0 if (i % 2 == 1) == (s == 'l') else 0.5, axes=['yz', 'z'], bend=[(0, 0, -8 * k), (0, 0, 14 * k)], toe=0, **kw)


def blink(c, *ts):
    for t in ts:
        for s, k in (('l', 3), ('r', 1.7)):
            c.scale('lid_' + s, [(t, 1, 'linear'), (t + .05, (1, k, 1), 'out_quad'), (t + .10, (1, k, 1), 'linear'), (t + .2, 1, 'in_out_sine')])


# idle: breathing, a curious look around, claws rubbing together
c = m.clip('idle', 4.0, loop=True)
c.sway('body', 'y', 0.35, 2.0, channel='pos').sway('body', 'x', 1.2, 2.0, phase=.2)
c.sway('bell', 'x', 1.0, 2.0, phase=.32)
c.rot('stalk_l', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.45, (-6, 28, 8), 'out_back'), (2.3, (-6, 26, 8)), (2.6, (4, -14, -4), 'in_out_cubic'), (3.4, (4, -12, -4)), (3.8, (0, 0, 0))])
c.rot('stalk_r', [(0, (0, 0, 0)), (1.35, (0, 0, 0)), (1.65, (-4, 22, 6), 'out_back'), (2.3, (-4, 20, 6)), (2.75, (6, -24, -8), 'out_back'), (3.4, (6, -22, -8)), (3.8, (0, 0, 0))])
blink(c, 0.5, 2.38, 3.5)
c.sway('claw_l', 'x', 3, 2.0, phase=.1).sway('arm_l', 'y', 2, 4.0)
c.rot('pinch_up_l', [(0, (0, 0, 0)), (3.0, (0, 0, 0)), (3.1, (-14, 0, 0), 'in_quad'), (3.25, (4, 0, 0), 'out_back'), (3.35, (-14, 0, 0), 'in_quad'), (3.55, (0, 0, 0), 'out_back')])
c.rot('claw_r', [(0, (0, 0, 0)), (.3, (-10, 10, 0)), (.6, (6, 14, 0)), (.9, (-10, 10, 0)), (1.2, (0, 0, 0))])
c.sway('jaw_l', 'x', 9, .5).sway('jaw_r', 'x', 9, .5, phase=.35)
for s, i in LEGS:
    c.plant(chain_of(s, i), axes=['yz', 'z'], bend=[0, 0])

# run: low scuttle, the bell always late
c = m.clip('run', 0.5, loop=True)
c.sway('body', 'y', 0.7, .25, bias=-.8, channel='pos').sway('body', 'z', 4, .5).sway('body', 'y', 3, .5, phase=.25)
c.sway('body', 'x', 2.5, .25, phase=.3, bias=-4)
c.sway('bell', 'x', 5, .25, phase=.45, bias=6).sway('bell', 'z', 5, .5, phase=.2)
c.sway('claw_l', 'x', 7, .25, phase=.1, bias=10).sway('claw_r', 'x', 9, .25, phase=.6)
c.sway('pinch_up_l', 'x', 5, .25, phase=.3).sway('stalk_l', 'x', 4, .25, phase=.2, bias=8).sway('stalk_r', 'x', 4, .25, phase=.35, bias=8)
gait(c, duty=.5, lift=3)

# attack: hide, hold, then the whole crab behind one enormous snap
m.pose('coil', {'body': dict(rot=(9, 10, 0), pos=(0, -1.6, 3)), 'bell': (-7, 0, 0), 'arm_l': (4, 26, 0), 'claw_l': (22, 20, -6), 'pinch_up_l': (30, 0, 0),
                'pinch_lo_l': (-14, 0, 0), 'stalk_l': (24, 0, 0), 'stalk_r': (28, 0, 0), 'arm_r': (0, -14, 0)})
m.pose('snap', {'body': dict(rot=(-9, -14, 0), pos=(0, 1.2, -5)), 'bell': (14, 0, 0), 'arm_l': (-2, -30, 0), 'claw_l': (-14, -22, 4), 'pinch_up_l': (-20, 0, 0),
                'pinch_lo_l': (10, 0, 0), 'stalk_l': (-22, 0, 0), 'stalk_r': (-18, 0, 0), 'arm_r': (0, 18, 0)})
c = m.clip('attack', 0.8)
c.key(0, 'rest').key(.22, 'coil', 'out_cubic').key(.30, 'coil', 'linear', amount=1.08).key(.38, 'snap', 'in_quart').key(.48, 'snap', 'out_quad', amount=.85)
c.key(0.8, {b: ({'rot': (0, 0, 0), 'pos': (0, 0, 0)} if b == 'body' else (0, 0, 0)) for b in m.poses['snap'].d}, 'in_out_sine')
c.shake('bell', (4, 0, 5), freq=11, start=.38, end=.75).mark('hit', .38)
for s, i in LEGS:
    c.plant(chain_of(s, i), axes=['yz', 'z'], bend=[0, 0])

# hit, spawn, death: short, clear, and the bell always has the last word
c = m.clip('hit', 0.35)
c.key(0, 'rest').key(.06, {'body': dict(rot=(7, 0, 5), pos=(0, -1, 1.5)), 'stalk_l': (26, 0, 10), 'stalk_r': (30, 0, -10), 'claw_l': (10, 0, 0), 'bell': (-6, 0, 0)}, 'out_quart')
c.key(.35, {'body': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'stalk_l': (0, 0, 0), 'stalk_r': (0, 0, 0), 'claw_l': (0, 0, 0), 'bell': (0, 0, 0)}, 'out_back')
for s, i in LEGS:
    c.plant(chain_of(s, i), axes=['yz', 'z'], bend=[0, 0])

SHUT = {'body': dict(rot=(-6, 0, 0), pos=(0, -3.4, 0)), 'stalk_l': dict(rot=(60, 0, 0), pos=(0, -3, 2)), 'stalk_r': dict(rot=(64, 0, 0), pos=(0, -3, 2)),
        'arm_l': (0, -40, 0), 'claw_l': (-24, -24, 0), 'arm_r': (0, 40, 0), 'claw_r': (-10, 30, 0), 'bell': dict(rot=(-24, 0, 6), pos=(0, 1, -3))}
for s, i in LEGS:
    k = 1 if s == 'l' else -1
    SHUT['leg_%s%d' % (s, i)] = (0, 0, 24 * k)
    SHUT['shin_%s%d' % (s, i)] = (0, 0, 52 * k)
    SHUT['tip_%s%d' % (s, i)] = (0, 0, 40 * k)
m.pose('shut', SHUT)
c = m.clip('spawn', 1.0)
c.key(0, 'shut').key(.35, 'shut').shake('body', (0, 0, 5), freq=9, start=0, end=.4)
c.key(.62, 'shut', 'out_cubic', amount=-.12).key(1.0, 'shut', 'in_out_sine', amount=0)
c = m.clip('death', 1.1)
c.key(0, 'rest').key(.12, {'body': dict(rot=(12, 0, -8), pos=(0, 2, 2)), 'stalk_l': (-20, 0, 20), 'stalk_r': (-20, 0, -20)}, 'out_cubic')
c.key(.42, 'shut', 'in_cubic').shake('body', (3, 0, 12), freq=5, start=.42, end=1.1, decay=5)
m.save()
