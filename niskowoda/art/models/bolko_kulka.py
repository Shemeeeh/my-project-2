"""The marble Bolko spits: a hard little ball of sea glass with a cherry-hot thread wound into it. Centre on the origin."""
from bolko_lib import *

m = Model('bolko_kulka', gradient=.3)
R = 3
HOT = Ramp(['#5a2731', '#8e3a40', '#c4614f', '#ee9a70', '#ffd3a4'])


def glass(t):
    """Light falls through from above and gathers at the bottom; a thread runs round it like in a toy marble."""
    p = t.bpos
    t.lvl[:] = .50 + .16 * p[..., 1] / R + .16 * (p[..., 1] < -1.2)
    a = np.arctan2(p[..., 2], p[..., 0])
    k = p[..., 1] - 1.5 * np.sin(a + .8)
    t.set(np.abs(k) < .62, ramp=HOT, level=.72)
    t.set(np.abs(k - 1.25) < .42, level=.86)
    t.set((t.border == 0) & (t.w > 2) & (t.h > 2), add=.10)


g = mat.custom(SEA, fn=glass, level=.6, ao=0, contact=0, edge=.5, grad=0, face=.5)
root = m.bone('root')
ball = root.bone('kula', (0, 0, 0), (0, 20, 14))
q = 1.15
for s in ((R, R - q, R - q), (R - q, R, R - q), (R - q, R - q, R)):
    ball.box((0, 0, 0), [2 * v for v in s], g)
ball.box((0, 0, 0), [2 * (R - .55)] * 3, g)
for at, r in (((-1.35, 1.35, -R - .05), 0), ((1.3, 1.5, R + .05), 0)):
    ball.box(at, (1.3, 1.3, .3), mat.plain(SEA, level=.99, ao=0, contact=0))
m.socket('mid', 'kula', (0, 0, 0))
m.socket('rim', 'kula', (R, 0, 0))
c = m.clip('idle', .6, loop=True)
c.rot('kula', [(0, (0, 0, 0), 'linear'), (.2, (120, 0, 0), 'linear'), (.4, (240, 0, 0), 'linear'), (.5999, (360, 0, 0), 'linear')])
m.save()
