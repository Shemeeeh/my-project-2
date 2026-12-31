"""One popped kernel out of Kafel's pot: four white puffs around the brown hull they burst out of. Centre on the origin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('kafel_prazona', gradient=.35)
PUFF = ramp(['#b98f6a', '#dcbf90', '#efdcb4', '#f8eed3', '#fdf8e8'])
BUTTER = ramp(['#c98a4e', '#eab769', '#f9d58e', '#fde8b4'])
HULL = ramp('#9a5b30', dark=.26, light=.16, cool=340)


def fluff(t):
    """Bright crown, warm butter in the folds near the hull."""
    y = t.pos[..., 1]
    t.set((y < -.6) & (t.noise(1.5, salt=3) > -.1), ramp=BUTTER, add=.02)
    if t.face == 'up':
        t.add(1, .1)


puff = mat.custom(PUFF, level=.72, fn=fluff, ao=.5, contact=.4, face=.8)
hull = mat.shell(HULL, gloss=.6, level=.5)

root = m.bone('root')
k = root.bone('ziarno', (0, 0, 0), (10, 25, -8))
k.cube((-1.3, -1.2, -1.3), (2.6, 2.4, 2.6), puff)
for p, d, r in (((-1.7, .5, -.3), (2, 1.8, 2), (0, 12, 24)), ((1.6, .6, -.5), (1.8, 2, 1.8), (10, -14, -20)), ((-.1, 1.5, .7), (2, 1.7, 1.8), (-16, 24, 4)),
                ((.1, .7, -1.8), (1.9, 1.7, 1.6), (12, 8, 12)), ((-.6, 1.6, -.9), (1.5, 1.5, 1.5), (20, 30, 0)), ((.9, -.3, 1.6), (1.6, 1.8, 1.4), (-18, 0, -14)),
                ((-1.3, -.7, 1.3), (1.5, 1.4, 1.4), (0, 40, 18)), ((1.3, -1, -1.2), (1.4, 1.3, 1.5), (0, -30, -10))):
    k.box(p, d, puff, rot=r)
k.box((-.2, -1.8, -.2), (1.9, 1.5, 1.8), hull, rot=(8, 20, -8))
k.box((-1.2, -1.5, -.9), (1, 1.6, 1.2), hull, rot=(14, 0, 30))
m.socket('trail', 'root', (0, 0, 0))

c = m.clip('idle', .8, loop=True)
c.rot('ziarno', [(0, (0, 0, 0), 'linear'), (.2, (-90, 60, 20), 'linear'), (.4, (-180, 130, 0), 'linear'), (.6, (-270, 230, -20), 'linear'), (.7999, (-360, 360, 0), 'linear')])
c.squash('ziarno', {0: 1, .4: 1.06})
m.save()
