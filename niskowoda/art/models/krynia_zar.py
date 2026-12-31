"""What flies out of Krynia's barrel: a lump of live embers that cools on the way. Flies along -Z, centre of the head on the origin."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('krynia_zar', gradient=.2)
CRUST = ramp(['#1f1920', '#33292f', '#4b3d42', '#685558', '#8c7672'])
EMB = ramp(['#7a1420', '#a8182a', '#d8471f', '#f58a3a', '#ffcf7a'])
HEAT = ('#a8182a', '#e2501f', '#ffb45a')


def molten(t):
    """Hottest in the front and in the middle of every face, cherry red towards the tail."""
    n = t.noise(2.4, salt=2)
    mid = 1 - np.clip(np.sqrt((t.bpos[..., 0] ** 2 + t.bpos[..., 1] ** 2)) / 5, 0, 1)
    back = np.clip((t.bpos[..., 2] + 5) / 20, 0, 1)
    h = .62 - back * .70 + n * .55 + mid * .55
    for lim, col, g in ((-9, HEAT[0], .7), (.42, HEAT[1], .95), (.86, HEAT[2], 1)):
        t.color(h > lim, col, glow=g)


glow = mat.custom(EMB, fn=molten, level=.7, ao=0, contact=0)
crust = mat.stone(CRUST, size=3, cracks=.35, level=.46, detail=.8, edge=1.5)
root = m.bone('root')
core = root.bone('rdzen', (0, 0, 0), (10, 14, 6))
core.cube((-3, -3, -3.6), (6, 6, 7.4), glow)
core.cube((-3.7, -2, -2.8), (7.4, 4, 5.6), glow)
core.cube((-2, -3.7, -2.8), (4, 7.4, 5.6), glow)
# slabs of dark crust ride on the melt; the gaps between them stay open
for p, s, r in (((.6, 3.7, -1.2), (4.6, 1.5, 5), (6, 18, 5)), ((-2.6, 3.0, 2.4), (3.2, 1.6, 3.6), (-14, -12, 24)), ((3.9, .6, .4), (1.5, 4.4, 4.8), (8, 6, 10)), ((3.0, -3.0, -1.6), (3.4, 1.6, 3.4), (0, 24, 38)),
                ((-3.9, -.4, -.6), (1.5, 4.8, 4.4), (-10, 4, -8)), ((-1.2, -3.8, .6), (4.4, 1.5, 4.8), (4, -14, -8)), ((-2.4, 1.8, -3.5), (2.8, 2.6, 1.4), (10, 20, -12)), ((1.9, -1.4, -3.9), (2.4, 2.8, 1.3), (-12, -14, 16))):
    core.box(p, s, crust, rot=r)
tail = root.bone('ogon', (0, 0, 4), (-8, -10, 20))
tail.cube((-2.2, -2.2, 3.4), (4.4, 4.4, 5), glow)
tail.box((1.4, 1.9, 6.2), (3, 1.4, 3.8), crust, rot=(8, 20, 10))
tail.box((-1.6, -1.6, 7), (2.4, 2.4, 3.6), crust, rot=(-6, 30, 24))
tip = tail.bone('koniec', (0, 0, 8.4), (10, 16, 0))
tip.cube((-1.3, -1.3, 8), (2.6, 2.6, 4), glow)
tip.box((.5, .8, 11.4), (2, 1.6, 2.4), crust, rot=(20, 40, 12))
bits = root.bone('iskry', (0, 0, 2))
for i, (p, s) in enumerate((((4.8, 3, 3.4), 1.5), ((-4.8, -2.8, 5.4), 1.3), ((-3.4, 3.8, 9), 1.1), ((3, -3.2, 11), 1))):
    bits.box(p, (s, s, s), glow if i % 2 else crust, rot=(30, 20 * i, 15))
m.floating.update(('ogon', 'koniec', 'iskry'))
m.socket('trail', 'koniec', (0, 0, 12))

c = m.clip('idle', .8, loop=True)
c.scale('rdzen', [(0, (1.06, .95, 1)), (.2, (.97, 1.05, 1.04)), (.4, (.95, 1.06, 1)), (.6, (1.05, .97, 1.04))]).sway('rdzen', 'z', 9, .8).sway('rdzen', 'x', 6, .4, phase=.2)
c.sway('ogon', 'z', 22, .8, phase=.3).sway('ogon', 'y', 9, .8, phase=.1).sway('koniec', 'y', 16, .4, phase=.4).scale('ogon', [(0, 1), (.2, (.9, 1.08, 1.12)), (.4, 1), (.6, (1.08, .9, 1.12))])
c.rot('iskry', [(0, (0, 0, 0), 'linear'), (.267, (0, 0, -120), 'linear'), (.533, (0, 0, -240), 'linear'), (.7999, (0, 0, -360), 'linear')])
m.save()
