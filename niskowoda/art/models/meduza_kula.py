"""What Meduza throws: a blob of herself with a bit of thunder in it. Slow, wobbling, centre on the origin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('meduza_kula', gradient=.4)
GLASS = ramp('#97dcc6', dark=.24, light=.14)                 # same sea glass, dusty rose and mint as Meduza herself
ROSE = ramp('#c27c95', dark=.28, light=.17)
MINT = '#b6f5dd'
PALE = '#e9fff4'

SHELL = [((-4, -2.5, -4), (8, 5, 8)), ((-2.5, -4, -4), (5, 8, 8)), ((-4, -4, -2.5), (8, 8, 5))]                # a ball: three slabs


def jelly(i):
    """Only the outside of the three slabs is kept, so the ball is one clean skin: thin in the middle, thick at the edges."""
    def fn(t):
        inside = np.zeros((t.h, t.w), bool)
        for j, (a, s) in enumerate(SHELL):
            if j != i:
                q = np.array(a) + .05
                e = np.array(a) + np.array(s) - .05
                inside |= ((t.bpos > q) & (t.bpos < e)).all(-1)
        r = np.sqrt((t.bpos ** 2).sum(-1))
        y = t.bpos[..., 1] / 8 + .5
        t.alpha[:] = np.interp(r, [4, 4.6, 5.4], [.24, .32, .56])
        t.set(y < .30, ramp=ROSE, add=.12)
        t.add(r > 5.1, .10)
        if t.side and t.w >= 8:
            k = (t.u == 2) & (t.v == 2) | (t.u == 3) & (t.v == 1) | (t.u == 2) & (t.v == 1)
            t.set(k, level=.98, lock=True)
            t.alpha = np.where(k, .92, t.alpha)
        t.cut(inside)
    return mat.custom(GLASS, fn=fn, level=.66, ao=0, contact=0)


root = m.bone('root')
core = root.bone('rdzen', (0, 0, 0), (35, 45, 0))
core.cube((-2, -2, -2), (4, 4, 4), mat.skin(ROSE, level=.72, ao=0, contact=0)).art('all', """
.xx.
xXXx
xXXx
.xx.
""", {'X': (PALE, 'glow'), 'x': (MINT, 'glow')}, at=(0, 0))
arms = root.bone('czulki', (0, 0, 0), (0, 15, 0))
for a, b_, c_ in (((-1.6, -3.4, -1), (-2.6, -5.6, -1.6), (-2.2, -7.2, -1.2)), ((1.8, -3.4, -.4), (2.4, -5.2, -1), (3.4, -6.4, -.8)), ((.2, -3.4, 1.8), (-.2, -5.4, 2.8), (.6, -6.6, 3.4))):
    arms.limb(a, b_, 1.4, mat.skin(ROSE, level=.66, ao=0, contact=0), grow=.2)
    arms.limb(b_, c_, .9, mat.skin(ROSE, level=.5, ao=0, contact=0), grow=.2)
bolts = root.bone('iskry', (0, 0, 0), (0, 20, 14))
ZIG = """
...........
..x........
.xX........
...Xx......
....X......
.....X.....
......X....
......xX...
........Xx.
........x..
...........
"""
for r in ((0, 0, 0), (0, 90, 0)):
    q = bolts.plane((-5.5, -5.5, 0), (11, 11, 0), mat.plain(ramp(MINT, dark=.1, light=.05), level=.8), rot=r, pivot=(0, 0, 0))
    q.paint('all', lambda t: t.cut(np.ones((t.h, t.w), bool)))
    q.art('all', ZIG, {'x': (MINT, 'glow'), 'X': (PALE, 'glow')}, at=(0, 0))
skin = root.bone('galareta', (0, 0, 0), (6, 0, -8))
for i, (a, s) in enumerate(SHELL):
    skin.cube(a, s, jelly(i), solid=False)
m.glassy('galareta')
m.socket('trail', 'root', (0, 0, 3))

c = m.clip('idle', 1.2, loop=True)
c.scale('galareta', [(0, (1.10, .90, 1.04)), (.3, (.96, 1.08, .94)), (.6, (1.04, .92, 1.10)), (.9, (.94, 1.08, .98))])
c.sway('galareta', 'z', 9, 1.2).sway('galareta', 'x', 7, .6, phase=.3)
c.sway('czulki', 'y', 16, 1.2).sway('czulki', 'x', 12, .6, phase=.2)
c.rot('rdzen', [(0, (0, 0, 0), 'linear'), (.4, (0, 120, 0), 'linear'), (.8, (0, 240, 0), 'linear'), (1.1999, (0, 360, 0), 'linear')]).scale('rdzen', [(0, 1), (.15, 1.25, 'out_quad'), (.5, .92), (.7, 1.2, 'out_quad')])
c.rot('iskry', [(0, (0, 0, 0), 'hold'), (.12, (70, 40, 0), 'hold'), (.3, (20, 130, 60), 'hold'), (.62, (110, 200, 20), 'hold'), (.74, (160, 60, 90), 'hold')])
c.scale('iskry', [(0, 1, 'hold'), (.12, .9, 'hold'), (.22, .01, 'hold'), (.3, 1.05, 'hold'), (.42, .01, 'hold'), (.62, 1, 'hold'), (.74, .85, 'hold'), (.84, .01, 'hold'), (1.1, 1, 'hold')])
m.save()
