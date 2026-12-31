"""Hopsa's seed: a fat striped sunflower seed, pointed end first. Flies along -Z, centre on the origin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('hopsa_pestka', gradient=.3)
SEED = ramp('#4a3340', dark=.14, light=.18)
STRIPE = ramp('#eddcb4', dark=.22, light=.08)
husk = mat.shell(SEED, gloss=.5, level=.52)
pale = mat.plain(STRIPE, level=.68)
root = m.bone('root')
b = root.bone('seed', (0, 0, 0))
# solid=False: the steps are thinner than one texel, so nothing may be culled away
b.cube((-1.5, -1, -1.1), (3, 2, 2.8), husk, solid=False)
b.cube((-1, -.7, -2.2), (2, 1.4, 4.6), husk, solid=False)
b.cube((-.5, -.45, -3.1), (1, .9, 1.2), pale, solid=False)                # the tip shows where it is going
b.cube((-.5, -1.2, -1.6), (1, 2.4, 3.5), pale, solid=False)               # the raised pale stripe over the back
b.cube((-1.7, -.5, -.7), (3.4, 1, 2), pale, solid=False)                  # and one on each flank
b.cube((-.5, -.45, 2.2), (1, .9, .7), husk, solid=False)
m.socket('trail', 'root', (0, 0, 2))
c = m.clip('idle', .3, loop=True)
c.rot('seed', [(0, (0, 0, 0), 'linear'), (.1, (0, 0, 120), 'linear'), (.2, (0, 0, 240), 'linear'), (.2999, (0, 0, 360), 'linear')])
m.save()
