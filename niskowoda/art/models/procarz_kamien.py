"""The slinger's pebble: a flat grey beach stone with one white ring, the kind you pick up and never throw. Centre on the origin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('procarz_kamien', gradient=.2)
SLATE = ramp('#7f8b8e', dark=.26, light=.18, shift=18)
QUARTZ = ramp('#efe6d2', dark=.2, light=.05)


def wet(t):
    """Dark and shiny: a hard little highlight where the sky sits."""
    n = t.noise(3, salt=3)
    t.add(n > .7, -.05)
    if t.face == 'up' and t.w >= 3:
        k = (t.v == 0) & (t.u >= 1) & (t.u <= 2)
        t.set(k, level=.98, lock=True)


stone = mat.custom(SLATE, level=.52, fn=wet, ao=0, contact=0)
root = m.bone('root')
b = root.bone('kamien', (0, 0, 0), (8, 20, 12))
b.cube((-2.5, -1.3, -1.6), (5, 2.6, 3.2), stone)
b.cube((-1.9, -1.9, -1.2), (3.8, 3.8, 2.4), stone)
b.cube((-1.9, -1.1, -2.2), (3.8, 2.2, 4.4), stone)
m.decal(band('x', .2, 1.2), ramp=QUARTZ, level=.05, bones=['kamien'], space='bone')
m.socket('trail', 'root', (0, 0, 2))
c = m.clip('idle', .6, loop=True)
c.rot('kamien', [(0, (0, 0, 0), 'linear'), (.2, (-120, 0, 0), 'linear'), (.4, (-240, 0, 0), 'linear'), (.5999, (-360, 0, 0), 'linear')])
m.save()
