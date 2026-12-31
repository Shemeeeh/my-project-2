"""Bursztyn: the money of the match. Resin that has not made up its mind yet, with a seahorse who was not consulted.
idle = still soft (half price), hard = set (full price, and anybody can steal it)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *
from nk.geom import rot3

m = Model('bursztyn', gradient=.5)
AMBER = ramp(['#8a4312', '#b8631a', '#d98826', '#eda93c', '#f8c863', '#ffe6a0'])
HORSE = ramp(['#2e1712', '#4a2418', '#6d3820', '#8f5029'])
GOLD = '#ffd77a'
SPARK = '#fff3c4'

# blocks turned against each other; whatever lies inside a neighbour is cut away, so the glass is a single skin: (corner, size, rotation)
LUMPS = [((-4, -.4, -3), (8, 5.2, 6), (0, 0, 0)), ((-3, -.4, -4), (6, 5.2, 8), (0, 0, 0)), ((-2.7, 3, -2.6), (5.4, 6, 5.2), (7, 16, -9))]


def within(t, i):
    out = np.zeros((t.h, t.w), bool)
    for j, (a, s, r) in enumerate(LUMPS):
        if j != i:
            h = np.array(s) / 2
            q = (t.bpos - np.array(a) - h) @ rot3(r)
            out |= (np.abs(q) < h - .05).all(-1)
    return out


def resin(i):
    """Honey: dark and thick below, thin and bright above, clear in the middle of every face."""
    def fn(t):
        y = np.clip(t.bpos[..., 1] / 9, 0, 1)
        t.add(1, .30 * (y - .5))
        t.alpha[:] = .38 + .22 * (1 - y)
        if t.face == 'up':
            t.alpha[:] = .58
            t.add(1, .06)
        elif t.side:
            lip = t.v == 0
            t.alpha = np.where(lip, .62, t.alpha)
            t.add(lip, .14)
        t.cut(within(t, i))
    return mat.custom(AMBER, fn=fn, level=.56, ao=0, contact=0, glow=.6, edge=0, face=.5)


root = m.bone('root')
lump = root.bone('bryla', (0, 0, 0), (0, -24, 0))

# ---------------------------------------------------------------- the seahorse: 1 unit = 1 texel, so every cube is a decision
horse = lump.bone('konik', (0, 4.5, 0), (0, 40, 0))
ink = mat.shell(HORSE, gloss=.2, level=.45, ao=0, contact=0)
horse.cube((-.7, 6, -.9), (1.4, 1.7, 1.8), ink, rot=(10, 0, 0)).art('ew', 'o', {'o': '#f7e7bd'}, at=(0, 0))        # head, one shocked eye each side
horse.cube((-.4, 5.9, -2.9), (.8, .8, 2.2), ink, rot=(10, 0, 0))                                                  # snout
horse.limb((0, 6.4, .4), (0, 4.6, -.2), (1.1, 1.2), ink, grow=.3)                                                 # neck
horse.cube((-.8, 2.9, -1.3), (1.6, 2.2, 2), ink, rot=(-8, 0, 0))                                                  # belly
horse.cube((-.2, 3.6, .6), (.4, 1.6, 1.4), mat.shell(HORSE, level=.8, ao=0, contact=0), rot=(-20, 0, 0))          # back fin
horse.limb((0, 3.1, .2), (0, 1.1, .5), .9, ink, grow=.2)                                                          # tail
horse.limb((0, 1.1, .5), (0, .8, -1.1), .8, ink, grow=.2)
horse.limb((0, .8, -1.1), (0, 1.7, -1.3), .7, ink, grow=.1)

shell = lump.bone('zywica', (0, 0, 0))
for i, (a, s, r) in enumerate(LUMPS):
    shell.cube(a, s, resin(i), rot=r, solid=False, drop='down')

# ---------------------------------------------------------------- only while soft: a sagging skirt and a slow drip
goo = lump.bone('kaluza', (0, 0, 0))
drip = mat.custom(AMBER, level=.42, ao=0, contact=0, fn=lambda t: t.alpha.__setitem__(slice(None), .62), glow=.2)
goo.cube((-5, 0, -4), (10, 1.2, 7), drip, solid=False)
goo.cube((-3.5, -.06, -5), (7, 1, 10), drip, solid=False)
goo.cube((3.8, .3, -.6), (1.6, 2.6, 1.6), drip, solid=False, rot=(0, 0, 14))
goo.cube((-2.4, .3, -4.4), (2, 3.6, 1.4), drip, solid=False, rot=(9, 0, 0))

# ---------------------------------------------------------------- only when hard: reflections on the set surface, and one star
cut = lump.bone('fasety', (0, 4.5, 0))
SHINE = """
...XX
..XX.
.xX..
xx...
"""
glint = mat.plain(ramp(['#e39a34', '#f4bf57', '#ffe08e', '#fff3c4']), level=.7, detail=0)


def reflection(corner, size, art, **kw):
    q = cut.plane(corner, size, glint, **kw)
    q.paint('all', lambda t: t.cut(np.ones((t.h, t.w), bool)))
    q.art('all', art, {'x': (GOLD, 'glow'), 'X': (SPARK, 'glow')}, at=(0, 0))


for i, (a, s, r) in enumerate(LUMPS):
    mid = [a[k] + s[k] / 2 for k in range(3)]
    for side in (-1, 1):
        if (i, side) != (2, 1):
            reflection((mid[0] - 2.5 + .4 * side, mid[1] - 2 + .5 * i, mid[2] + side * (s[2] / 2 + .12)), (5, 4, 0), SHINE, rot=r, pivot=tuple(mid))
star = root.bone('blask', (2.6, 9, -3), (0, -20, 0))
STAR = """
..x..
..x..
xxXxx
..x..
..x..
"""
for r in ((0, 0, 0), (0, 90, 0)):
    q = star.plane((.1, 6.5, -3), (5, 5, 0), mat.plain(ramp(GOLD, dark=.1, light=.05), level=.8), rot=r, pivot=(2.6, 9, -3))
    q.paint('all', lambda t: t.cut(np.ones((t.h, t.w), bool)))
    q.art('all', STAR, {'x': (GOLD, 'glow'), 'X': (SPARK, 'glow')}, at=(0, 0))
m.glassy('zywica', 'kaluza')
m.floating.add('blask')
m.socket('overhead', 'root', (0, 13, 0))
m.socket('chest', 'root', (0, 4.5, 0))

OFF = .01
# soft: it breathes, sags, and the seahorse turns to see who is coming
c = m.clip('idle', 2.4, loop=True)
c.scale('bryla', [(0, (1.12, .80, 1.10)), (.5, (1.02, .94, 1.0)), (1.15, (1.13, .78, 1.12)), (1.75, (1.0, .97, 1.03))])
c.sway('bryla', 'z', 3.5, 2.4, phase=.1).sway('bryla', 'x', 2.6, 1.2, phase=.3)
c.sway('konik', 'y', 24, 2.4, phase=.2).sway('konik', 'z', 7, 1.2).sway('konik', 'y', .35, 1.2, channel='pos', phase=.4)
c.scale('kaluza', [(0, (1.06, 1, 1.06)), (.6, (.96, 1.2, .97)), (1.2, (1.08, .9, 1.06)), (1.8, (.98, 1.15, 1.0))])
c.scale('fasety', [(0, OFF, 'linear'), (2.3, OFF, 'linear')]).scale('blask', [(0, OFF, 'linear'), (2.3, OFF, 'linear')])

# hard: set, weightless, a little smug
c = m.clip('hard', 6, loop=True)
c.rot('bryla', [(0, (0, 0, 7), 'linear'), (1.5, (0, 90, 0), 'linear'), (3, (0, 180, -7), 'linear'), (4.5, (0, 270, 0), 'linear'), (5.9999, (0, 360, 7), 'linear')])
c.sway('bryla', 'y', .8, 3, channel='pos', bias=2.2).scale('bryla', [(0, 1), (3, 1)])
c.rot('konik', [(0, (0, 0, 0)), (3, (0, 0, 0))]).pos('konik', [(0, (0, 0, 0)), (3, (0, 0, 0))])
c.scale('kaluza', [(0, OFF, 'linear'), (5.9, OFF, 'linear')]).scale('fasety', [(0, 1, 'linear'), (5.9, 1, 'linear')])
c.scale('blask', [(0, OFF), (.35, OFF, 'linear'), (.55, .9, 'out_quad'), (.95, OFF, 'in_quad'), (2.7, OFF, 'linear'), (2.85, .7, 'out_quad'), (3.2, OFF, 'in_quad'), (4.2, OFF, 'linear'), (4.4, .85, 'out_quad'), (4.85, OFF, 'in_quad'), (5.9, OFF, 'linear')])
c.rot('blask', [(.35, (0, 0, 0), 'linear'), (.95, (0, 0, 60), 'linear'), (2.7, (0, 0, 0), 'linear'), (3.2, (0, 0, -40), 'linear'), (4.2, (0, 0, 10), 'linear'), (4.85, (0, 0, 70), 'linear'), (5.9, (0, 0, 0), 'linear')])
c.pos('blask', [(0, (0, 2, 0), 'hold'), (2.2, (-6, 0, 1), 'hold'), (3.6, (-2, 3, 1), 'hold'), (5.4, (0, 2, 0), 'hold')])
m.save()
