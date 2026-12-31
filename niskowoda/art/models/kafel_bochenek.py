"""Kafel's loaf: round country bread, 12 units, crossed cut, flour on top, steam rising from the open crust. Origin = middle of the loaf, 3.4 units above its foot."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('kafel_bochenek', gradient=.6)
CRUST = ramp(['#5e3222', '#8a4d2c', '#b57239', '#d5964c', '#ecb869', '#f7d797'])
CRUMB = ramp(['#c79a62', '#e6c78d', '#f5e2b4', '#fdf3d6'])
FLOUR = ramp('#f2e6cf', dark=.16, light=.05, cool=40)
STEAM = ramp('#f3e9db', dark=.1, light=.04)


def baked(t):
    """Dark round the foot, golden on the shoulders, a dusting of flour on top."""
    y = t.bpos[..., 1]
    if t.side:
        t.add(y < -2.3, -.18)
        t.add((y > -.6) & (y < 1), .06)
    t.set((y > 1.6) & (t.noise(1.7, salt=8) > .42), ramp=FLOUR, level=.62)
    t.add(t.noise(2.4, salt=2) > .62, -.07)


def steam(t):
    x = (t.u + .5) / t.w - .5
    y = 1 - (t.v + .5) / t.h
    s = np.abs(x - .2 * np.sin(y * 6.5)) < .17 * (1.15 - y)
    t.cut(~s)
    t.alpha[:] = np.where(s, .62 * (1 - y) + .08, 0)


crust = mat.custom(CRUST, level=.60, fn=baked, ao=.6, contact=.5, edge=.7, name='crust')
crumb = mat.bone(CRUMB, level=.66, ao=.2, contact=.2)
root = m.bone('root')
b = root.bone('chleb', (0, -3, 0), (0, 14, 0))
b.cube((-4, -3.4, -6), (8, 4, 12), crust)
b.cube((-6, -3.35, -4), (12, 4, 8), crust)
b.cube((-5.2, -3.3, -5.2), (10.4, 4.6, 10.4), crust)
b.cube((-3.4, .5, -4.8), (6.8, 1.6, 9.6), crust)
b.cube((-4.8, .5, -3.4), (9.6, 1.6, 6.8), crust)
# the crossed cut opened in the oven: pale crumb, and four petals of crust lifting away from it
b.cube((-3.6, 1.4, -3.6), (7.2, 1.3, 7.2), crumb, solid=False)
for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    k = (0, .5, -.2, .3)[i]
    b.cube((min(sx * .7, sx * 4.2), 1.3, min(sz * .7, sz * 4.2)), (3.5, 2.1 + k, 3.5), crust, rot=(sz * -11, 0, sx * 11), solid=False, tone=(.05, 0, .03, .06)[i])
    b.cube((min(sx * .8, sx * 3), 3 + k, min(sz * .8, sz * 3)), (2.2, 1, 2.2), crust, rot=(sz * -14, 0, sx * 14), solid=False, tone=.08)
b.cube((-6.5, -2.4, 1), (1.2, 1.8, 2.6), crust, rot=(0, 0, 14), tone=-.05)                    # where it touched its neighbour
p = root.bone('para', (0, 3, 0))
clear = mat.custom(STEAM, fn=steam, level=.8, ao=0, contact=0, face=0, grad=0, edge=0)
for a, x in ((20, -.8), (110, 1)):
    p.plane((x - 2.5, 3.4, 0), (5, 8, 0), clear, rot=(0, a, 0), pivot=(0, 0, 0))
m.glassy('para')
m.socket('trail', 'root', (0, 0, 0))

c = m.clip('idle', 1.6, loop=True)                                     # breathes warmth: rises a little, steam climbs and thins out
c.squash('chleb', {0: 1, .5: 1.07, 1.05: .97})
c.sway('chleb', 'z', 2.5, 1.6)
c.pos('para', [(0, (0, -2.2, 0), 'linear'), (1.5999, (0, 2.6, 0), 'linear')])
c.rot('para', [(0, (0, 0, 0), 'linear'), (1.5999, (0, 180, 0), 'linear')])
c.scale('para', [(0, (.5, .3, .5)), (.5, (1, 1, 1), 'out_quad'), (1.15, (1.1, 1.05, 1.1)), (1.5999, (.5, .3, .5), 'in_quad')])
m.save()
