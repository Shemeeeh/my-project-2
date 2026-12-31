"""Pomalu's soft clod: what he throws where the ground must not be touched. Mud, a cockle, two pebbles, sea grass that comes along. Centre on the origin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('pomalu_gruda', gradient=.5)
MUD = ramp('#6f523e', dark=0.22, light=0.17, cool=320, shift=6, sat_dark=.95, tint=.2)
SAND = ramp('#cdb285', dark=0.28, light=0.13, cool=350, shift=18)
IVORY = ramp('#dfcfa9', dark=0.32, light=0.11, cool=20, shift=18, sat_dark=1.25, tint=0.08)
GRASS = ramp('#7ba45a', dark=0.22, light=0.17, cool=140, shift=8)
mud = mat.mud(MUD, wet=.4, level=.46)
mud2 = mat.mud(MUD.tweak(dl=.07, dc=.95), wet=.3, level=.52)
sand = mat.plain(SAND, level=.62)
shell = mat.shell(IVORY, gloss=.7, level=.62)
stone = mat.stone('#8b8a82')


def blades(t):
    h = (.45 + .55 * t.rnd(t.u, salt=5)) * t.h
    y = t.h - 1 - t.v
    t.cut((y > h) | (t.u % 2 == 1) & (y > 1))
    t.add(1, np.interp(y / t.h, [0, 1], [-.2, .25]))


blade = mat.custom(GRASS, fn=blades, level=.5)
root_m = mat.custom(MUD.tweak(dl=.12, dc=.7), fn=lambda t: t.cut(t.rnd(t.u, salt=5) * t.h < t.v - t.h * .35), level=.45)

b = m.bone('root').bone('gruda', (0, 0, 0))
b.box((0, -.4, 0), (10, 6.6, 9.4), mud, rot=(0, 0, 6))
b.box((.6, .2, -.6), (7.4, 9.4, 7), mud, rot=(4, 24, -5))
b.box((-1, .4, .6), (6.6, 6, 11), mud2, rot=(-8, -14, 9))
b.box((3.2, -2.6, 2), (4.4, 3.6, 5), mud, rot=(12, 30, 0))
b.box((-3, 3, -2.2), (4.6, 3, 4.6), mud2, rot=(-14, 18, 12))
b.box((1, 4.4, 1), (6.6, 1.6, 6), sand, rot=(-3, 12, -7))                        # what is left of the sandy top
b.box((-5, -.6, -2.2), (1.2, 3.6, 4), shell, rot=(0, 16, 10))                    # a cockle, ribs outside
b.box((-5.4, -.4, -2.2), (1, 2, 2.6), shell, rot=(0, 16, 10), tone=.05)
b.box((2.6, .8, -4.6), (3, 2.2, 1.6), stone, rot=(0, -12, 14))
b.box((4.9, .6, .4), (1.4, 2, 2.2), stone, rot=(0, 10, 0), tone=.06)
b.box((-1.6, -3.6, -3), (2, 2, 2), shell, rot=(20, 40, 0))
for x, z, r, w, h in ((-.6, 1.4, 20, 6, 5), (1.8, 0, 105, 5, 4)):
    b.plane((x - w / 2, 5, z), (w, h, 0), blade, rot=(-10, r, 4), pivot=(x, 5, z))
for x, z, r, w, h in ((-1, 1, 25, 6, 5), (2, -1, 115, 5, 4)):
    b.plane((x - w / 2, -4 - h, z), (w, h, 0), root_m, rot=(8, r, 0), pivot=(x, -4, z))
m.socket('trail', 'root', (0, 0, 0))
c = m.clip('idle', .9, loop=True)
c.rot('gruda', [(0, (0, 0, 0), 'linear'), (.45, (180, 40, 0), 'linear'), (.8999, (360, 0, 0), 'linear')])
m.save()
