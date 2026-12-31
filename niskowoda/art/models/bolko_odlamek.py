"""One splinter of glass, 6 units long: sticks in enemies, flies out of every burst, lies on the ground. Centre on the origin, the point looks up."""
from bolko_lib import *

m = Model('bolko_odlamek', gradient=.2)
FACE = """
..W...
..WW..
.wWa..
.waaW.
.waaW.
wWaab.
waaab.
waabbb
.bbb..
"""
SIDE = """
.w....
.ww...
.wab..
wWab..
waab..
.abb..
..bb..
"""
PAL = {'W': '#f3fdf2', 'w': '#d6f3e2', 'a': '#9fd8c3', 'b': '#5da496'}
ALPHA = {'W': 1, 'w': .95, 'a': .66, 'b': .85}


def shard(rows):
    rows = rows.strip('\n').split('\n')

    def fn(t):
        t.lvl[:] = .5
        for y in range(t.h):
            for x in range(t.w):
                ch = rows[y][x] if y < len(rows) and x < len(rows[y]) else '.'
                if ch == '.':
                    t.cut((t.u == x) & (t.v == y))
                else:
                    t.color((t.u == x) & (t.v == y), PAL[ch])
                    t.alpha = np.where((t.u == x) & (t.v == y), ALPHA[ch], t.alpha)
        t.lock[:] = True
    k = mat.custom(SEA, fn=fn, level=.6, ao=0, contact=0, edge=0, grad=0, face=0)
    k.opaque = False
    return k


root = m.bone('root')
b = root.bone('szklo', (0, 0, 0), (0, 0, 8))
b.plane((-3, -4.5, 0), (6, 9, 0), shard(FACE), rot=(0, 0, 0), pivot=(0, 0, 0))
b.plane((-3, -3.8, .1), (6, 7, 0), shard(SIDE), rot=(6, 68, 0), pivot=(0, 0, 0))
m.glassy('szklo')
c = m.clip('idle', 1, loop=True)
c.rot('szklo', [(0, (0, 0, 0), 'linear'), (.33, (0, 120, 0), 'linear'), (.66, (0, 240, 0), 'linear'), (.9999, (0, 360, 0), 'linear')])
m.save()
