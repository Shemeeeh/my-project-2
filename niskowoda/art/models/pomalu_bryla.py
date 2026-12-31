"""The clump Pomalu tears out with both hands: 48 x 32 x 48, the flat top is sea floor, the underside is ragged and hangs down in roots.

Pivot: centre of the bottom. In the game code wraps the top layer (y 16..32) in the real blocks he has taken, so everything
that must stay visible either sticks out above 32, below 16, or further out than 24.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('pomalu_bryla', gradient=1.0)
MUD = ramp('#6f523e', dark=0.22, light=0.17, cool=320, shift=6, sat_dark=.95, tint=.2)
CLAY = ramp('#9a7454', dark=0.24, light=0.15, cool=330, shift=10)
SAND = ramp('#cdb285', dark=0.28, light=0.13, cool=350, shift=18)
IVORY = ramp('#dfcfa9', dark=0.32, light=0.11, cool=20, shift=18, sat_dark=1.25, tint=0.08)
GRASS = ramp('#7ba45a', dark=0.22, light=0.17, cool=140, shift=8)
ROOT = ramp('#a88a66', dark=0.30, light=0.14, cool=330, shift=10)
CORAL = ramp('#b0607a', dark=.28, light=.16)
mud = mat.mud(MUD, wet=.4, level=.44)
mud2 = mat.mud(MUD.tweak(dl=.07, dc=.95), wet=.3, level=.52)
clay = mat.mud(CLAY, wet=.2, level=.54)
sand = mat.plain(SAND, level=.62, detail=.7)
shell = mat.shell(IVORY, gloss=.7, level=.62)
stone = mat.stone('#8b8a82', size=5, cracks=.3, level=.55)
rootw = mat.driftwood(ROOT, level=.55)
bone_m = mat.bone(IVORY, level=.66, cracks=.4)


def blades(t):
    h = (.4 + .6 * t.rnd(t.u, salt=5)) * t.h
    y = t.h - 1 - t.v
    t.cut((y > h) | (t.u % 2 == 1) & (y > 1))
    t.add(1, np.interp(y / t.h, [0, 1], [-.2, .25]))


blade = mat.custom(GRASS, fn=blades, level=.5)
hair = mat.custom(ROOT.tweak(dl=-.06), fn=lambda t: t.cut((t.rnd(t.u, salt=5) * t.h < t.v - t.h * .3) | (t.u % 3 == 1) & (t.v > 1)), level=.46)

b = m.bone('root').bone('bryla', (0, 16, 0))
# ---- the top layer: sand, silt with shells
b.cube((-23.8, 25, -23.8), (47.6, 6.9, 47.6), sand)
b.cube((-23.4, 16, -23.4), (46.8, 9, 46.8), mud2)
m.decal(band('y', 24, 25.4), level=-.16)
# ---- the lower layer: clay core, corners missing, blocks of mud that almost let go
b.cube((-20.5, 9, -23), (41, 7.4, 46), clay)
b.cube((-23, 9.6, -17.5), (46, 6.8, 35), clay)
b.cube((-16, 3.4, -19), (31, 7, 37), mud)
b.cube((-20, 4.4, -12), (39, 6, 25), mud)
for p, s, r in (((-12, 9, -21), (15, 8, 7), (6, 4, -3)), ((8, 7, -20.6), (13, 10, 8), (-5, -6, 4)), ((20.4, 8, 4), (7, 9, 15), (0, 5, -6)), ((21, 10, -13), (6, 8, 9), (4, 0, 5)),
                ((-21, 8, 9), (7, 10, 13), (0, -5, 7)), ((-20.8, 10, -9), (6, 8, 11), (-3, 6, -5)), ((3, 8, 21), (17, 9, 6), (-7, 3, 3)), ((-13, 7, 20), (9, 8, 7), (5, 8, 0))):
    b.box(p, s, mud if s[1] > 8 else mud2, rot=r)
b.cube((-10, -1, -11), (17, 6, 16), mud, rot=(0, 9, 0))
b.cube((1, .6, 1), (13, 5, 13), mud2, rot=(0, -12, 0))
b.cube((-5, -4.4, -6), (9, 5, 9), mud, rot=(0, 22, 0))
b.cube((-15, .4, 4), (9, 5, 9), mud, rot=(0, 30, 0))
# ---- things that slept in the ground: stones, a cockle, a rib, somebody's fork
for p, s, r in (((-15.5, 11.5, -24), (7, 5, 4), (0, 8, 12)), ((24, 12, 12), (4, 6, 7), (10, 0, 0)), ((13, 10.6, 24), (8, 6, 4), (0, -6, -8)), ((5.5, 3, -19.6), (5, 4, 4), (0, 20, 20))):
    b.box(p, s, stone, rot=r)
b.box((3, 12.4, -24.4), (7, 5.4, 2.4), shell, rot=(-8, 0, -14))
b.box((3, 12.2, -25.6), (4.4, 3.4, 1.4), shell, rot=(-8, 0, -14), tone=.06)
b.box((-24.4, 13, 0), (2.4, 5, 6), shell, rot=(0, 0, 12))
for i, (z, h) in enumerate(((-3, 9), (.4, 10.5), (3.8, 9.4))):                      # three ribs of something that swam here
    b.cube((23.2, 15 - h, z), (1.8, h, 1.6), bone_m, rot=(0, 0, 12 + 3 * i), pivot=(23.5, 15, z))
    b.cube((21.4, 13.6 - h, z), (3, 1.6, 1.6), bone_m, rot=(0, 0, 12 + 3 * i), pivot=(23.5, 15, z))
b.limb((-7, 15, -23), (-4, 6.5, -27.6), (1, 1), mat.brass('#b08a4a', patina='#5f8a78', patina_share=.35))    # the fork
b.box((-3.6, 5.6, -28), (3.4, 1, 1), mat.brass('#b08a4a', patina='#5f8a78', patina_share=.35), rot=(0, 0, 14))
for dx in (-1.2, 0, 1.2):
    b.limb((-3.6 + dx, 5.6 + dx * .3, -28), (-2.8 + dx, 2.4 + dx * .3, -29.4), (.6, .6), mat.brass('#b08a4a', patina='#5f8a78', patina_share=.35))
# ---- thick roots: out of the side, down, and torn
for pts in ([(-22, 14, 14), (-27.5, 10, 16), (-28, 2, 15), (-25.6, -3, 17)], [(17, 13, -22), (21, 7, -27.4), (19.6, -.5, -27)], [(12, 5, 10), (15.6, -3, 13.4), (13.4, -9, 12.6)], [(-10, 4, -12), (-14.6, -4, -15.4), (-13, -9.6, -13.4)],
            [(6, 14, 22.6), (4, 7, 28), (7.4, .6, 28.4)], [(-2, -3, 0), (-3.6, -9, 2), (-1, -13.4, 1)]):
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        w = 3.4 - i * .95
        b.limb(p, q, (w, w), rootw, grow=.6)
# ---- hair roots around the lower edge
for x, y, z, r, w, h in ((-8, 9, -23.6, 0, 12, 9), (12, 9, -23, 4, 14, 8), (0, 8, 23.6, 180, 16, 9), (-15, 9, 22, 186, 9, 7), (23.4, 9, 9, 90, 13, 9), (22, 9, -12, 92, 11, 7), (-23.4, 9, 6, -90, 14, 9), (-22, 9, -10, -92, 10, 7),
                       (-7, 0, -8, 30, 12, 8), (6, 1, 6, 110, 11, 8), (2, -3, -3, -50, 9, 7)):
    b.plane((x - w / 2, y - h, z), (w, h, 0), hair, rot=(0, r, 0), pivot=(x, y, z))
# ---- what lives on top
for x, z, r, w, h in ((-15, 13, 20, 12, 10), (-14, 14, 108, 11, 9), (-18, 8, 60, 8, 7), (14, -14, -30, 9, 8), (15, -13, 62, 8, 7), (17, 16, 12, 9, 6), (-5, -18, 5, 9, 6), (-17, -16, 48, 8, 6)):
    b.plane((x - w / 2, 32, z), (w, h, 0), blade, rot=(0, r, 0), pivot=(x, 32, z))
b.box((9, 34, 13), (3, 6, 3), mat.shell(CORAL, gloss=.4, level=.55), rot=(6, 14, 0))
b.box((11.6, 36.4, 12.6), (4, 2.4, 2.4), mat.shell(CORAL, gloss=.4, level=.62), rot=(0, 10, 28))
b.box((6.8, 37, 14), (2.2, 5, 2.2), mat.shell(CORAL, gloss=.4, level=.62), rot=(-12, 0, 16))
b.box((-4, 32.8, 4), (8, 3, 6), stone, rot=(4, 24, 0))
b.box((3, 32.6, -6), (4.4, 2, 3.4), shell, rot=(0, 34, 6))
m.socket('chest', 'bryla', (0, 16, 0))
m.socket('top', 'bryla', (0, 32, 0))
c = m.clip('idle', 2, loop=True)
c.sway('bryla', 'z', .5, 2).sway('bryla', 'x', .4, 2, phase=.3)
m.save()
