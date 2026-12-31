"""Pustelnik's missile: a chunk torn out of the cathedral wall with a carved face that did not expect to fly today.
Centred on the origin, so it may tumble in any direction. About 22 units across."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pustelnik_lib import *

m = Model('pustelnik_kamien', stride=1.6, gradient=.5)
wall = mat.brick(STONE, size=(8, 5), mortar=MORTAR, chipped=.25, detail=.8, level=.50, contact=.5)
carved = mat.stone(TRIM.tweak(dl=-.01), size=9, cracks=.05, detail=.3, level=.68, contact=.6)
core = mat.stone(INNER.mix('#857a72', .45), size=4, cracks=.3, detail=.8, level=.50)



def shard(t):
    t.set((t.u + t.v) % 5 > 2, ramp=ramp('#a5606a', dark=.2, light=.14, n=4))
    t.color((t.u == 3) | (t.v == 4), LEAD)
    t.cut(t.v < [5, 4, 2, 1, 1, 0][0] - t.u)


root = m.bone('root')
b = root.bone('rock', (0, 0, 0), (6, 0, -7))
# the wall: courses of ashlar broken off in steps
b.cube((-9, -8, -2), (18, 14, 9), wall)
b.cube((-6.5, -11, -1.4), (12, 4, 8), wall)
b.cube((6.6, -5, -1), (5, 6, 7), wall)
b.cube((-11.6, -2, -.6), (4, 5, 6.6), wall)
b.cube((-7, 5, -.5), (9.5, 4, 7), wall)
b.box((3, -1, 7), (11, 9, 4), core, rot=(8, 6, 12))                                        # rubble filling at the back
b.box((-5, 3, 7), (7, 6, 3), core, rot=(-6, 0, -20))
# string course above the head
b.cube((-8.6, 4.6, -5), (15, 3, 5), trim, rot=(0, 0, 2))
# the face: a stone cherub that did not expect this
f = b.cube((-6, -7.6, -6.4), (12, 12.4, 5), carved)
b.cube((-5, -9.2, -6), (10, 3, 4.4), carved)
f.art('north', """
............
............
.owwo..owwo.
owkkw..wkkwo
owkkw..wkkwo
.owwo..owwo.
............
............
c...oooo...c
...okkkko...
...okkkko...
....kkkk....
""", {'k': '#2b2430', 'w': '+1.6', 'o': '-1.6', 'c': '+0.9'}, at=(0, 0))
b.box((0, -1.9, -7.2), (2.4, 3.2, 2.4), carved, rot=(-10, 0, 0))                              # nose
for k in (-1, 1):
    b.box((k * 4.7, -3.6, -6.6), (3.6, 3.2, 2.4), carved, rot=(0, k * -14, k * 8))            # cheeks
    b.box((k * 3.5, 4.0, -6.8), (4.4, 1.3, 1.8), carved, rot=(0, 0, k * -20))                 # brows, up in fright
for i, (x, y, L, r) in enumerate(((-8.6, 1.6, 9, 38), (-9.2, -1.4, 8, 14), (-8.6, -4.2, 6, -10))):    # the one wing it has left
    b.box((x - 2, y, -4.2 + .5 * i), (L, 3, 1.6), carved, rot=(0, 14, -r))
# a corner of the window went along
b.box((8, 6.6, 1.4), (2.4, 6, 3.4), trim, rot=(0, 0, -5))
b.plane((2.6, 5.6, 1.6), (6, 8, 0), mat.plain(ramp('#5f8f88', dark=.2, light=.14, n=4), level=.6)).paint('north', shard)
b.plane((9.4, -8, 1), (0, 10, 8), ivy(.95, .8))
m.decal(spots(4, .22, 5) & facing((0, 1, 0), .7), ramp=MOSS)
m.socket('trail', 'rock', (0, 0, 6))
c = m.clip('idle', .9, loop=True)
c.rot('rock', [(0, (0, 0, 0)), (.3, (-120, 20, 10), 'linear'), (.6, (-240, -10, -8), 'linear'), (.8995, (-360, 0, 0), 'linear'), (.9, (0, 0, 0), 'hold')], 'linear')
m.save()
