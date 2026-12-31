"""Tarczak: a herring that never left its barrel. It carries the lid as a shield and a table fork as a spear.
Somebody painted a terrible face on the lid. The herring is not that face. The herring is behind it, and it is worried."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('tarczak', stride=1.3)

# ---------------------------------------------------------------- palette: warm barrel, cold fish, chalk mark
OAK = ramp('#a17a52', dark=.30, light=.14, shift=12)
LID = ramp('#5f4c44', dark=.22, light=.17, shift=14)
HOOP = metal_ramp('#77757a')
SILVER = ramp('#bfcac3', dark=.34, light=.11, cool=230)
BACK = ramp('#4c7378', dark=.24, light=.18, cool=240)
CREAM = ramp('#ecdfc4', dark=.26, light=.07)
CHALK = '#f1e8d2'
INK = '#241f2b'
RAG = ramp(['#8b8b8b', '#a4a4a4', '#bababa', '#cfcfcf', '#e0e0e0', '#efefef'])        # plain grey on purpose: code tints it

oak = mat.wood(OAK, plank=3, knots=0, detail=.6, axis='y')
lid = mat.wood(LID, plank=0, knots=0, detail=.7, level=.5, axis='y')
batten = mat.wood(OAK, plank=0, knots=0, detail=.6, level=.42)
skin = mat.shell(SILVER, gloss=0, level=.6, detail=.6)
belly = mat.shell(CREAM, gloss=0, level=.62, detail=.5)
fin = mat.custom(BACK, level=.62, fn=lambda t: t.add(t.grain('auto')[1] % 2 == 1, -.17))
back = mat.shell(BACK, gloss=.5, level=.58, detail=.6)
eye = mat.plain(ramp('#f5e6bd', dark=.2, light=.04), level=.72, detail=0)
steel = mat.iron('#9a9fa2', shine=.4, hammered=0, level=.56)
rubber = mat.rubber('#66785a', gloss=.6)
leather = mat.leather(ramp('#8a6a50', shift=12), wear=.8)
rag = mat.cloth(RAG, folds=.8, weave=0, level=.66)
torn = mat.cloth(RAG, folds=.6, weave=0, level=.64, ragged=2)
barn = mat.bone('#d9d0ba')

root = m.bone('root')
body = root.bone('body', (0, 5, 1), rot=(-4, 0, 3))

# ---------------------------------------------------------------- barrel
barrel = body.bone('barrel', (0, 5, 1))
BRINE = ramp('#3d3238', n=4, dark=.12, light=.08)


def rim(t):
    """The open top: end grain at the edge, darkness and brine inside."""
    r = np.hypot(t.bpos[..., 0], t.bpos[..., 2] - 1)
    t.set(r < 4.1, ramp=BRINE, level=.3, lock=True)


for c in barrel.cylinder((0, 9.7, 1), 5.1, 11.4, oak):
    c.paint('up', rim)
barrel.cylinder((0, 9.6, 1), 5.8, 6.6, oak)
for y in (4.6, 13.0):
    m.decal(band('y', y, y + 1.1), ramp=HOOP, level=-.02, bones='barrel', space='bone')
barrel.cube((4.4, 10.2, 2.5), (2, 2, 2), barn, rot=(0, 20, -8))

# ---------------------------------------------------------------- the herring: all chin and worry
fish = barrel.bone('fish', (0, 11, 1.5), (4, 0, 0))
fish.cube((-3, 10, -2), (6, 8, 6.5), skin, faces={'south': back, 'north': belly})
head = fish.bone('head', (0, 16, 1.5), (9, 8, -5))
MAW = ramp('#4a3339', n=4, dark=.12, light=.08)
head.cube((-3, 15.8, -4.6), (6, 6.2, 8), skin)
head.cube((-2.5, 16.8, -7.2), (5, 4.4, 4), skin, rot=(-6, 0, 0)).paint('down', lambda t: t.set(t.u > -1, ramp=MAW, level=.4, lock=True))
head.cube((-1.5, 17.2, -8.8), (3, 2.8, 2), skin, rot=(-10, 0, 0))
m.decal(-band('y', 0, 20.4, tilt=(0, .12)), ramp=BACK, bones='head', space='bone', mats=[skin])
jaw = head.bone('jaw', (0, 16.2, -1.5), (3, 0, 0))                    # the lower lip sticks out: herrings always look offended
jaw.cube((-2.7, 14.7, -7), (5.4, 1.9, 6), belly).paint('up', lambda t: t.set(t.u > -1, ramp=MAW, level=.3, lock=True))
jaw.cube((-2.1, 15.2, -9.8), (4.2, 2, 3.6), belly, rot=(5, 0, 0)).paint('up', lambda t: t.set((t.v > 0) & (t.u > 0) & (t.u < t.w - 1), ramp=MAW, level=.4, lock=True))
head.plane((0, 21, -1.6), (0, 4, 6), fin, rot=(-4, 0, 0)).art('west', """
xxxx.x
xxx..x
x.....
......
""", {'x': 'cut'}, at=(0, 0))
for s, k in (('l', -1), ('r', 1)):
    e = head.bone('eye_' + s, (3 * k, 19.3, -2.6), (0, -16 * k, 0))
    q = e.cube((2.3 * k - 1.2, 17.2, -5), (2.4, 4.2, 4.2), eye)
    q.art('east' if k > 0 else 'west', """
    ....
    .oK.
    .KK.
    ....
    """, {'K': INK, 'o': '#6a6470'}, at=(0, 0), flip=k < 0)
    q.art('north', """
    .
    K
    K
    """, {'K': INK}, at=(1 if k < 0 else 0, 0))
    l = e.bone('lid_' + s, (3 * k, 21.4, -3), (0, 0, -17 * k))
    l.cube((2.3 * k - 1.4, 20.7, -5.4), (2.8, 1, 4.8), back)
    g = head.bone('gill_' + s, (3 * k, 18, .5), (0, 12 * k, 0))
    g.cube((3 * k - .5, 15.4, 0), (1, 5, 3.4), skin)

# ---------------------------------------------------------------- pectoral fins do the work of arms
a = barrel.bone('arm_l', (-3.5, 15, .5))
a.limb((-3.4, 14.4, .5), (-6.6, 15.4, -4.6), (1.4, 3), back, grow=.5)
hl = a.bone('hand_l', (-6.6, 15.4, -4.6))
hl.limb((-6.6, 15.6, -4.6), (-5.4, 13.4, -9.4), (3, 1.2), fin, grow=.4)
b = barrel.bone('arm_r', (3.5, 15, .5))
b.limb((3.4, 14.4, .5), (7.8, 13, -1.6), (1.4, 3), back, grow=.5)
hr = b.bone('hand_r', (7.8, 13, -1.6))
hr.limb((7.4, 13.4, -1), (9.4, 12, -4), (1.4, 3), fin, grow=.4)

# ---------------------------------------------------------------- the lid, planks by eye, one of them snapped
GRID = np.array([list(r) for r in """
--------------
-##--------##-
-####----####-
-#####--#####-
-##--#--#--##-
--####--####--
--------------
-############-
-#-##-##-##-#-
-#-##-##-##-#-
--##########--
""".split()])
sh = hl.bone('shield', (-3.5, 12, -9.2), (3, 6, 4))
SX, SY = -7.5, 14.6                                                        # upper left corner of the painting


def paint_face(t):
    x = np.floor(-(t.bpos[..., 0] - (SX + 14))).astype(int)
    y = np.floor(SY - t.bpos[..., 1]).astype(int)
    ok = (x >= 0) & (x < 14) & (y >= 0) & (y < GRID.shape[0])
    k = ok & (GRID[np.clip(y, 0, GRID.shape[0] - 1), np.clip(x, 0, 13)] == '#')
    t.color(k, CHALK)
    t.color(k & (t.v > t.h * .55) & (t.rnd(x, y // 2, salt=3) < .18), '#d5c6a6')


for x, w, y0, y1, dz in ((-7.5, 2, 5.2, 12.2, 0), (-5.5, 3, 3.2, 14.2, .15), (-2.5, 4, 2.2, 15.2, 0), (1.5, 3, 2.9, 13.2, .15), (4.5, 2, 5.4, 12.6, 0)):
    p = sh.cube((x, y0, -10.6 + dz), (w, y1 - y0, 1.2), lid, inflate=.04)
    p.paint('north', paint_face)
sh.cube((-6.5, 5.2, -9.5), (12, 1.6, 1), batten)
sh.cube((-6.5, 11, -9.5), (12, 1.6, 1), batten)

# ---------------------------------------------------------------- a table fork, carried like an uhlan's lance
f = hr.bone('fork', (9, 12.6, -2.8), (4, 0, -5))
f.cube((8.4, 5.5, -3.4), (1.2, 14.5, 1.2), steel)
f.cube((6.5, 19.6, -3.3), (5, 1.5, 1), steel)
f.cube((6.5, 21, -3.3), (5, 4, 1), steel).paint('ns', lambda t: t.cut(t.u % 2 == 1)).paint('up', lambda t: t.cut(t.u % 2 == 1))

# ---------------------------------------------------------------- odd boots
for s, x, mt in (('l', -2.6, rubber), ('r', 2.6, leather)):
    b = root.bone('boot_' + s, (x, 5, 1), (0, 6 if s == 'l' else -9, 0))
    b.cube((x - 1.8, 1.4, -.8), (3.6, 5.2, 3.8), mt)
    b.cube((x - 2, 0, -4), (4, 3.2, 7.2), mt)
    m.foot(b, (x, 0, 0))
m.decal(band('y', -1, 1), ramp='#d2bf98', level=.1, bones=['boot_l', 'boot_r'])

# ---------------------------------------------------------------- team rag: scarf round the neck, pennon on the fork
tc = barrel.bone('team_cloth', (0, 15.5, 4))
tc.cube((-4.3, 13.9, -3.4), (8.6, 2.6, 9), rag, rot=(3, 0, 4))
tc.cube((-1.6, 13.4, 5.4), (3.2, 3, 1.5), rag, rot=(0, 0, 8))
tc.plane((-3.2, 7, 6.6), (4, 7, 0), torn, rot=(14, 0, -10))
m.spring('team_cloth', stiffness=130, damping=10, gravity=0, drag=.4, max=10)
pn = f.bone('team_cloth_2', (9, 17, -2.2), (0, 0, 0))
pn.plane((9, 15.4, -2.2), (0, 4, 7), mat.cloth(RAG, folds=0, weave=0, level=.68, flow='z'), rot=(0, 0, 0)).paint('west', lambda t: t.cut((t.pos[..., 2] > 3) & (abs(t.v - 1.5) < 1)))
m.spring('team_cloth_2', stiffness=42, damping=5, gravity=.45, drag=1, max=75)

m.look('head', .5, .4)
m.socket('head', 'head', (0, 19, -2))
m.socket('chest', 'body', (0, 10, 0))
m.socket('overhead', 'root', (0, 28, 0))
m.socket('muzzle', 'fork', (9, 24, -2.8))
m.socket('feet', 'root', (0, 0, 0))


# ================================================================ animation
def blink(c, *ts):
    for t in ts:
        for b in ('lid_l', 'lid_r'):
            c.scale(b, [(t, 1, 'linear'), (t + .05, (1, 4.2, 1), 'out_quad'), (t + .11, (1, 4.2, 1), 'linear'), (t + .2, 1, 'in_out_sine')])


def gulp(c, t, deep=16):
    c.rot('jaw', [(t, (0, 0, 0)), (t + .09, (-deep, 0, 0), 'out_quad'), (t + .2, (3, 0, 0), 'in_out_sine'), (t + .3, (0, 0, 0))])


# idle: stands at attention, loses its nerve, ducks behind the lid, peeps over it, pretends nothing happened
c = m.clip('idle', 4.0, loop=True)
c.sway('body', 'y', .25, 1.0, channel='pos').sway('body', 'z', 1.2, 4.0)
c.sway('fish', 'x', 1.5, 2.0, phase=.2).sway('fork', 'z', 1.5, 2.0, phase=.3)
D = dict(rot=(6, 0, 0), pos=(0, -4.2, 0))
c.key(0, {'fish': {'pos': (0, 0, 0), 'rot': (0, 0, 0)}, 'head': (0, 0, 0), 'arm_l': (0, 0, 0), 'hand_l': (0, 0, 0), 'eye_l': (0, 0, 0), 'eye_r': (0, 0, 0)})
c.key(1.1, {'fish': {'pos': (0, 0, 0), 'rot': (0, 0, 0)}, 'head': (2, -18, 0), 'arm_l': (0, 0, 0), 'hand_l': (0, 0, 0)})
c.key(1.6, {'fish': {'pos': (0, 0, 0), 'rot': (0, 0, 0)}, 'head': (0, -16, 0), 'arm_l': (0, 0, 0), 'hand_l': (0, 0, 0)})
c.key(1.78, {'fish': D, 'head': (-8, 0, 0), 'arm_l': (6, 0, 0), 'hand_l': (8, 0, 0)}, 'out_cubic')
c.key(2.25, {'fish': D, 'head': (-8, 0, 0), 'arm_l': (6, 0, 0), 'hand_l': (8, 0, 0)})
c.key(2.7, {'fish': dict(rot=(3, 0, 0), pos=(0, -2.2, 0)), 'head': (4, 22, 4), 'arm_l': (4, 0, 0), 'hand_l': (4, 0, 0)}, 'out_back')
c.key(3.1, {'fish': dict(rot=(3, 0, 0), pos=(0, -2.0, 0)), 'head': (4, 20, 4), 'arm_l': (4, 0, 0), 'hand_l': (4, 0, 0)})
c.key(3.6, {'fish': {'pos': (0, 0, 0), 'rot': (0, 0, 0)}, 'head': (0, 0, 0), 'arm_l': (0, 0, 0), 'hand_l': (0, 0, 0)}, 'in_out_sine')
gulp(c, .5)
gulp(c, 1.62, 26)
gulp(c, 3.2)
blink(c, .85, 2.3, 2.62, 3.55)

# run: tiny furious steps, the barrel rolls from boot to boot
c = m.clip('run', .325, loop=True)
c.sway('body', 'z', 8, .325, phase=.0).sway('body', 'y', .9, .1625, bias=.4, phase=.1, channel='pos').sway('body', 'y', 6, .325, phase=.25).sway('body', 'x', 2, .1625, bias=-9)
c.sway('fish', 'z', -6, .325, phase=.12).sway('fish', 'y', .5, .1625, phase=.35, channel='pos').sway('head', 'z', -5, .325, phase=.2).sway('head', 'x', 4, .1625, bias=9, phase=.3)
c.sway('jaw', 'x', 5, .1625, bias=-6).sway('arm_l', 'x', 4, .1625, bias=5).sway('hand_l', 'x', 4, .1625, phase=.2)
c.sway('arm_r', 'x', 6, .1625, bias=6).sway('hand_r', 'x', 6, .1625, bias=-20, phase=.25).sway('fork', 'z', 5, .325, phase=.25)
for s_, ph in (('l', 0), ('r', .5)):
    c.step(['boot_' + s_], phase=ph, duty=.5, lift=3.2, toe=26, mode='slide')

REST = {b: dict(rot=(0, 0, 0), pos=(0, 0, 0)) for b in ('body', 'fish', 'boot_l', 'boot_r')}
REST.update({b: (0, 0, 0) for b in ('head', 'jaw', 'arm_l', 'hand_l', 'arm_r', 'hand_r', 'shield')})
m.pose('home', REST)

# attack: eyes shut, fork first
m.pose('aim', {'body': dict(rot=(9, -24, 0), pos=(0, -1, 3.2)), 'fish': dict(rot=(4, 0, 0), pos=(0, -2.6, 0)), 'head': (-4, 16, 0), 'arm_r': (0, -42, 6), 'hand_r': (-84, 58, 0),
               'arm_l': (8, 10, 0), 'hand_l': (4, 0, 0), 'boot_r': dict(pos=(0, 0, 2.5), rot=(0, 0, 0)), 'jaw': (4, 0, 0), 'boot_l': dict(pos=(0, 0, -1), rot=(0, 0, 0)), 'shield': (0, 0, 0)})
m.pose('jab', {'body': dict(rot=(-17, 26, 3), pos=(0, .6, -6)), 'fish': dict(rot=(-14, 0, 0), pos=(0, 1.4, 0)), 'head': (14, -14, -6), 'arm_r': (0, 58, 4), 'hand_r': (-76, -82, 0),
               'arm_l': (6, 14, 0), 'hand_l': (6, -44, 0), 'boot_r': dict(pos=(0, 1.4, -1), rot=(-34, 0, 0)), 'boot_l': dict(pos=(0, 0, -6.5), rot=(0, 0, 0)), 'jaw': (-30, 0, 0), 'shield': (0, 0, 0)})
c = m.clip('attack', .95)
c.key(0, 'home').key(.20, 'aim', 'out_cubic').key(.32, 'aim', 'linear', amount=1.10).key(.40, 'jab', 'in_quart').key(.52, 'jab', 'out_quad', amount=.9).key(.95, 'home', 'in_out_sine')
c.shake('fork', (0, 0, 9), freq=16, start=.40, end=.8).mark('hit', .40)
for b in ('lid_l', 'lid_r'):
    c.scale(b, [(0, 1), (.24, 1, 'linear'), (.30, (1, 4.2, 1), 'out_quad'), (.55, (1, 4.2, 1), 'linear'), (.68, 1, 'in_out_sine')])

# attack_2: the lid does the talking
m.pose('tuck', {'body': dict(rot=(6, 30, 0), pos=(0, -1.8, 3.4)), 'fish': dict(rot=(8, 0, 0), pos=(0, -4.6, 0)), 'head': (-10, -20, 0), 'arm_l': (4, 26, 0), 'hand_l': (6, 14, 0),
                'arm_r': (0, -20, -10), 'hand_r': (-14, 0, -8), 'boot_l': dict(pos=(0, 0, 3), rot=(0, 0, 0)), 'boot_r': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'jaw': (0, 0, 0), 'shield': (0, 0, 0)})
m.pose('bash', {'body': dict(rot=(-14, -30, -4), pos=(0, 2.4, -7.5)), 'fish': dict(rot=(-8, 0, 0), pos=(0, 1.6, 0)), 'head': (10, 24, 6), 'arm_l': (16, -12, 0), 'hand_l': (10, 26, 0),
                'arm_r': (0, -46, -16), 'hand_r': (-30, 0, -24), 'boot_l': dict(pos=(0, 2.6, -7), rot=(20, 0, 0)), 'boot_r': dict(pos=(0, 1.4, -3), rot=(-40, 0, 0)), 'jaw': (-34, 0, 0), 'shield': (6, 14, 6)})
m.pose('thud', {'body': dict(rot=(-4, -14, 0), pos=(0, -1.2, -6)), 'boot_l': dict(pos=(0, 0, -6), rot=(0, 0, 0)), 'boot_r': dict(pos=(0, 0, -4), rot=(0, 0, 0))}, base='bash')
c = m.clip('attack_2', .95)
c.key(0, 'home').key(.22, 'tuck', 'out_cubic').key(.31, 'tuck', 'linear', amount=1.08).key(.40, 'bash', 'in_cubic').key(.52, 'thud', 'in_quad').key(.62, 'thud', 'out_quad', amount=.92).key(.95, 'home', 'in_out_sine')
c.shake('shield', (7, 0, 9), freq=15, start=.40, end=.85).mark('hit', .40)

# hit: everything that can hide, hides
c = m.clip('hit', .38)
c.key(0, 'home').key(.07, {'body': dict(rot=(12, 0, 7), pos=(0, .4, 2.2)), 'fish': dict(rot=(4, 0, 0), pos=(0, -4, 0)), 'head': (-12, 0, -10), 'jaw': (-26, 0, 0), 'arm_l': (10, 8, 0), 'arm_r': (-30, 0, 0), 'hand_r': (-10, 0, 0)}, 'out_quart')
c.key(.38, 'home', 'out_back', only=['body', 'fish', 'head', 'jaw', 'arm_l', 'arm_r', 'hand_r'])

# death: the barrel falls on its back, the herring spills out for one last gulp, the painted face looks at the moon
c = m.clip('death', 1.15)
c.key(0, 'home').key(.12, {'body': dict(rot=(-8, 0, -8), pos=(0, 2.5, 0)), 'fish': dict(rot=(-6, 0, 0), pos=(0, 3.5, 0)), 'head': (20, 0, 10), 'jaw': (-40, 0, 0), 'arm_l': (-10, -20, 0), 'hand_l': (0, 0, 0),
                                   'arm_r': (0, 0, 40), 'hand_r': (0, 0, 0), 'boot_l': dict(pos=(0, 2, 0), rot=(-14, 0, 0)), 'boot_r': dict(pos=(0, 2.4, 0), rot=(16, 0, 0)), 'shield': (0, 0, 0)}, 'out_cubic')
DOWN = {'body': dict(rot=(88, 0, 4), pos=(0, .6, 4)), 'fish': dict(rot=(0, 0, 0), pos=(0, .5, 1)), 'head': (66, 0, 12), 'jaw': (-34, 0, 0), 'arm_l': (-14, 20, 0), 'hand_l': (-34, 0, 0),
        'arm_r': (14, -30, -38), 'hand_r': (12, 0, -42), 'boot_l': dict(pos=(-1, 2.2, 1), rot=(74, 14, 0)), 'boot_r': dict(pos=(1, .8, 1), rot=(84, -18, 0)), 'shield': (4, 0, 12)}
m.pose('down', DOWN)
c.key(.52, 'down', 'in_quad').key(.64, {'body': dict(rot=(80, 0, -3), pos=(0, 1.8, 4))}, 'out_quad').key(.76, {'body': DOWN['body']}, 'in_quad')
c.rot('jaw', [(.60, (-34, 0, 0)), (.70, (0, 0, 0)), (.82, (-28, 0, 0), 'out_quad'), (.95, (0, 0, 0)), (1.03, (-10, 0, 0)), (1.12, (0, 0, 0))])
for b in ('lid_l', 'lid_r'):
    c.scale(b, [(0, 1), (.8, 1, 'linear'), (1.05, (1, 4.2, 1), 'in_out_sine')])
c.shake('boot_l', (14, 0, 0), freq=5, start=.52, end=1.15).shake('boot_r', (-16, 0, 0), freq=6, start=.52, end=1.15).shake('hand_l', (9, 0, 8), freq=7, start=.52, end=1.1).mark('thud', .52)

# spawn: the fork first, then two eyes, then a decision
c = m.clip('spawn', 1.2)
c.key(0, 'home').pos('root', [(0, (0, -27, 0)), (.18, (0, -13.5, 0), 'out_cubic'), (.55, (0, -12, 0)), (.64, (0, -13.2, 0), 'in_out_sine'), (.84, (0, 3.6, 0), 'out_cubic'), (.96, (0, 0, 0), 'in_quad'), (1.2, (0, 0, 0))])
c.rot('root', [(0, (0, -30, 0)), (.18, (0, -10, 0)), (.55, (0, 0, 0)), (1.2, (0, 0, 0))]).shake('root', (0, 0, 5), freq=9, start=0, end=.4)
c.rot('head', [(0, (10, 0, 0)), (.2, (6, 34, 0)), (.32, (6, 34, 0)), (.44, (6, -34, 0)), (.55, (6, -30, 0)), (.7, (0, 0, 0)), (1.2, (0, 0, 0))])
c.squash('body', [(0, 1), (.84, 1.08), (.99, .78, 'out_quad'), (1.1, 1.07), (1.2, 1)]).shake('barrel', (0, 9, 0), freq=11, start=.9, end=1.2)
c.rot('boot_l', [(0, (0, 0, 0)), (.7, (0, 0, 0)), (.82, (-30, 0, 0)), (.96, (0, 0, 0))]).rot('boot_r', [(0, (0, 0, 0)), (.7, (0, 0, 0)), (.82, (26, 0, 0)), (.96, (0, 0, 0))])
c.mark('peek', .18).mark('land', .96)
blink(c, .3, .5)
m.save()
