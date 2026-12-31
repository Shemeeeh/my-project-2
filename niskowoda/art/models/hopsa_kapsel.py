"""Hopsa's treasure: a crown cap 12 units wide. The picture (a square moon over the sea, half worn off) looks towards -Z."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('hopsa_kapsel', gradient=.5)
BRASS = ramp('#d3a146', n=7, dark=.30, light=.18)
NIGHT = ramp('#453f68', n=5, dark=.14, light=.16)
SEA = ramp('#3f7f86', n=4, dark=.14, light=.14)
MOON = ramp('#efe6cd', n=4, dark=.18, light=.04)
CORK = ramp('#c39a6b', n=5, dark=.2, light=.12)
brass = mat.brass(BRASS, shine=.7, hammered=0, level=.60)
teeth = mat.brass(BRASS, shine=.3, hammered=0, level=.56)
print_ = mat.plain(NIGHT, level=.55)

root = m.bone('root')
cap = root.bone('kapsel', (0, 0, 0))
cap.cylinder((0, 0, -.2), 4.9, 2.2, brass, sides=12, axis='z')
face = cap.cube((-3.5, -3.5, -1.75), (7, 7, 1), print_)
cap.cube((-2.5, -4.3, -1.65), (5, 8.6, 1), print_, faces={'north': print_})
cap.cube((-4.3, -2.5, -1.65), (8.6, 5, 1), print_)
face.art('north', """
NNNNNNb
Nmmmm.B
NmommnN
NmmmonN
.mmmmNN
sswsssb
SsSSwbB
""", {'N': (NIGHT, 2), 'n': (NIGHT, 3), 'm': (MOON, 3), 'o': (MOON, 1), 's': (SEA, 2), 'S': (SEA, 1), 'w': (SEA, 3), 'b': (BRASS, 5), 'B': (BRASS, 3), '.': (NIGHT, 1)}, at=(0, 0))
cap.cylinder((0, 0, -1.0), 5.1, 1.0, brass, sides=12, axis='z')          # the rounded shoulder round the picture
for i in range(16):                                                      # the crimped skirt flares away from the picture
    a = 360 / 16 * i
    if i == 5:
        cap.cube((-1.0, 3.7, -1.1), (2, 1.3, 2.6), teeth, rot=(-26, 0, a), pivot=(0, 0, 0), solid=False)    # here the opener bent it
    else:
        cap.cube((-1.0, 4.1, -.9), (2, 1.5, 2.6), teeth, rot=(11 if i % 2 else 5, 0, a), pivot=(0, 0, 0), tone=.07 if i % 2 else -.07, solid=False)
cap.cylinder((0, 0, 1.0), 4.0, .6, mat.plain(CORK, level=.5), sides=8, axis='z')
m.socket('trail', 'root', (0, 0, 0))

c = m.clip('idle', 2.4, loop=True)                                       # on a head or a wall: hangs a little loose, glints
c.sway('kapsel', 'z', 7, 2.4).sway('kapsel', 'y', 5, 1.2, phase=.2).sway('kapsel', 'x', 3, 2.4, phase=.3)
c = m.clip('fly', .24, loop=True)                                        # spins like a coin while it flies
c.rot('kapsel', [(0, (0, 0, 0), 'linear'), (.08, (0, 120, 0), 'linear'), (.16, (0, 240, 0), 'linear'), (.2399, (0, 360, 0), 'linear')])
c = m.clip('stick', .4)                                                  # clack
c.squash('kapsel', [(0, .45), (.05, .6), (.12, 1.2, 'out_quad'), (.2, .94), (.3, 1)], axis='z')
c.rot('kapsel', [(0, (0, 0, -70)), (.1, (12, -14, 20), 'out_quad'), (.18, (-8, 10, -9)), (.27, (4, -4, 4)), (.4, (0, 0, 0))])
c = m.clip('drop', .6)                                                   # shaken off, or used up
c.pos('kapsel', [(0, (0, 0, 0)), (.18, (3, 7, -5), 'out_quad'), (.6, (7, -22, -9), 'in_quad')])
c.rot('kapsel', [(0, (0, 0, 0), 'linear'), (.6, (420, 90, 60), 'linear')])
c.scale('kapsel', [(0, 1), (.45, 1), (.6, .05, 'in_quad')])
m.save()
