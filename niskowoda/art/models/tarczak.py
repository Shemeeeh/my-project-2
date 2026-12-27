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
head.cube((-1.5, 17.2, -8.8), (3, 2.8, 2), skin, rot=(-10, 0, 0)).art('north', 'n.n', {'n': (BACK, 1)}, at=(0, 1))
m.decal(-band('y', 0, 20.4, tilt=(0, .12)), ramp=BACK, bones='head', space='bone', mats=[skin])
jaw = head.bone('jaw', (0, 16.2, -1.5), (3, 0, 0))                    # the lower lip sticks out: herrings always look offended
jaw.cube((-2.8, 14.4, -7), (5.6, 2.2, 6), belly).paint('up', lambda t: t.set(t.u > -1, ramp=MAW, level=.3, lock=True))
jaw.cube((-2.1, 14.8, -9.8), (4.2, 2.4, 3.4), belly, rot=(5, 0, 0)).paint('up', lambda t: t.set((t.v > 0) & (t.u > 0) & (t.u < t.w - 1), ramp=MAW, level=.4, lock=True))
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
tc = fish.bone('team_cloth', (0, 15.5, 4))
tc.cube((-4.2, 13.8, -3.4), (8.4, 2.6, 9), rag, rot=(7, 0, 4))
tc.cube((-1.6, 13.4, 5.4), (3.2, 3, 1.5), rag, rot=(0, 0, 8))
tc.plane((-3.2, 7, 6.6), (4, 7, 0), torn, rot=(14, 0, -10))
m.spring('team_cloth', stiffness=130, damping=10, gravity=0, drag=.4, max=10)
pn = f.bone('team_cloth_2', (9, 17, -2.2), (0, 0, 0))
pn.plane((9, 15.4, -2.2), (0, 4, 7), mat.cloth(RAG, folds=0, weave=0, level=.68, flow='z'), rot=(0, 0, 0)).paint('west', lambda t: t.cut((t.pos[..., 2] > 3) & (abs(t.v - 1.5) < 1)))
m.spring('team_cloth_2', stiffness=70, damping=6, gravity=.1, drag=1, max=40)

m.look('head', .5, .4)
m.socket('head', 'head', (0, 19, -2))
m.socket('chest', 'body', (0, 10, 0))
m.socket('overhead', 'root', (0, 28, 0))
m.socket('muzzle', 'fork', (9, 24, -2.8))
m.socket('feet', 'root', (0, 0, 0))

c = m.clip('idle', 3.2, loop=True)
c.sway('body', 'y', .3, 1.6, channel='pos')
m.save()
