"""A splinter of Sir Kiel's lead: six-sided, snapped slantwise, shining only where it broke. Flies along -Z, centre on the origin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('sirkiel_grafit', gradient=.3)
LEAD = ramp(['#17151d', '#262430', '#3a3a45', '#575a63', '#8b9094', '#cfd4d2'])
lead = mat.iron(LEAD, shine=.8, hammered=.2, level=.34, grad=0, ao=0, contact=0)
broken = mat.iron(LEAD, shine=.9, hammered=0, level=.86, grad=0, ao=0, contact=0)
root = m.bone('root')
b = root.bone('grafit', (0, 0, 0))
# solid=False: the steps are thinner than one texel, so nothing may be culled away
b.cube((-.9, -.6, -.9), (1.8, 1.2, 2.4), lead, solid=False)                   # the hexagon
b.cube((-.6, -.95, -.7), (1.2, 1.9, 2), lead, solid=False)
b.cube((-.5, -.5, -1.9), (1, 1, 1.4), lead, solid=False)                      # sharpened
b.cube((-.25, -.25, -2.6), (.5, .5, 1), broken, solid=False)                  # the point caught the light
b.cube((-.95, -.1, 1), (1, .8, 1.4), broken, solid=False, rot=(0, -14, 0))    # slanting break
b.cube((.05, -.7, .9), (.9, .9, .9), broken, solid=False, rot=(0, 18, 0))
b.cube((-.3, .55, -.4), (.5, .5, 1.6), broken, solid=False)                   # one bright flake along the back
m.socket('trail', 'root', (0, 0, 2))
c = m.clip('idle', .4, loop=True)
c.rot('grafit', [(0, (0, 0, 0), 'linear'), (.1333, (0, 0, 120), 'linear'), (.2667, (0, 0, 240), 'linear'), (.3999, (0, 0, 360), 'linear')])
m.save()
