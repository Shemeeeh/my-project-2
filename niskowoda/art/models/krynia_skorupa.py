"""Basalt that has set around somebody: seven slabs in a ring, hot in the cracks. Radius 10, 28 high, origin between the feet.
Bones: plyta1..7 (slab + what is stuck to it), zyly1..7 (the glowing inside; code hides them when the rock protects a friend)."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('krynia_skorupa', gradient=.55)
ROCK = ramp(['#221d25', '#373038', '#4e464c', '#6a6163', '#8c8280', '#b0a59d'])             # the wall's basalt, a little warmer
CUT = ROCK.tweak(dl=.07)
HEAT = ('#a8182a', '#e2501f', '#ffb45a')
rock = mat.stone(ROCK, size=4, cracks=.30, level=.50, detail=.9, edge=1.6)
grain = mat.stone(CUT, size=3, cracks=.1, level=.60, detail=.6, edge=1.4)


def ribs(t):
    """Basalt cools into columns: fine upright grooves."""
    t.add((t.u + (t.v // 5)) % 3 == 0, -.10)
    t.add(t.noise(4, salt=3) > .25, .08)
    t.add(t.v == 0, .12)


def hot(t):
    n = t.noise(2.2, salt=1)
    t.color(np.ones((t.h, t.w), bool), HEAT[0], glow=.75)
    t.color(n > -.12, HEAT[1], glow=.95)
    t.color(n > .30, HEAT[2], glow=1)


column = mat.custom(ROCK, fn=ribs, level=.50, edge=1.6)
melt = mat.custom(ramp(['#7a1420', '#a8182a', '#d8471f', '#f58a3a', '#ffcf7a']), fn=hot, ao=0, contact=0)
root = m.bone('root')
# angle from the front (to the right), distance, foot, height, width, thickness, lean outwards, roll
SLABS = [(14, 8.6, 2.2, 13, 8.2, 2.6, 7, 5), (66, 9.0, 0, 21, 7.4, 2.8, 5, -5), (118, 8.8, 5, 19, 7.8, 2.4, 9, 7), (168, 9.2, .4, 25, 8.4, 3, 5, -4), (214, 8.8, 3, 17, 7, 2.4, 9, -8), (262, 9.2, 0, 23, 7.6, 2.8, 4, 5), (316, 8.6, 5.5, 14.5, 7.6, 2.4, 9, -7)]
CLIP = {}
for i, (a, r, y, h, w, d, lean, roll) in enumerate(SLABS, 1):
    A = math.radians(a)
    b = root.bone('plyta%d' % i, (math.sin(A) * r, y + h / 2, -math.cos(A) * r), (0, -a, 0))
    s = b.bone('bok%d' % i, b.pivot, (-lean, 0, roll))
    x, my, z = b.pivot
    o = np.array(b.pivot)
    # the slab is built facing -Z around its own middle: a broad column, a shorter one beside it, a broken top, a foot that ran and set
    s.cube((x - w / 2, y, z - d / 2), (w * .62, h, d), rock if i % 2 else column, seed=i)
    s.cube((x + w * .10, y + h * .06, z - d / 2 + .7), (w * .40, h * .78, d * .9), column if i % 2 else rock, seed=i + 9)
    s.cube((x - w * .38, y + h * .90, z - d / 2 + .3), (w * .36, h * .10 + 2.2, d * .7), grain, rot=(4, 0, 9 * (1 if i % 2 else -1)), seed=i)
    s.box((x - w * .10, y + h * .34, z - d / 2 - .4), (w * .5, h * .26, 1.5), grain, rot=(0, 10, 14 * (1 if i % 2 else -1)), seed=i + 3)
    s.box((x + w * .26, y + h * .70, z - d / 2 + .1), (w * .30, h * .16, 1.4), grain, rot=(8, -12, -10), seed=i + 5)
    if y < 1:
        s.box((x + .3, y + 1.1, z - d / 2 - .9), (w * .9, 2.2, 2.6), rock, rot=(-14, 6, 0), seed=i)
    v = s.bone('zyly%d' % i, b.pivot)
    v.cube((x - w * .44, y + 1, z + d / 2 - .7), (w * .88, h * .86, 1), melt, seed=i)                   # the inner side still glows
    v.box((x + w * .125, y + h * .44, z - d / 2 + .52), (1.3, h * .72, 1), melt, seed=i)                 # so does the joint between both columns
    m.floating.update((b.name, s.name, v.name))
    CLIP[i] = (a, A, r, y, h)
m.socket('chest', 'root', (0, 17, 0))

c = m.clip('spawn', .35)                                                                    # slabs shoot up one after the other and slam shut
for i, (a, A, r, y, h) in CLIP.items():
    t = .03 * ((i * 3) % 7)
    n = 'plyta%d' % i
    out = np.array((math.sin(A), 0, -math.cos(A)))
    c.pos(n, [(0, tuple(out * 7 + (0, -y - h * .5, 0)), 'linear'), (t, tuple(out * 7 + (0, -y - h * .5, 0)), 'linear'), (t + .09, tuple(out * 5 + (0, 2.4, 0)), 'out_quad'), (t + .15, tuple(out * -1.1), 'in_quad'), (.35, (0, 0, 0), 'out_quad')])
    c.scale(n, [(0, .2), (t, .2), (t + .09, 1.08, 'out_quad'), (.35, 1)])
    c.rot(n, [(0, (24, 0, 0)), (t + .09, (16, 0, 0)), (t + .15, (-5, 0, 0), 'in_quad'), (.35, (0, 0, 0))])
c = m.clip('idle', 2, loop=True)                                                            # it works: every slab strains at its own moment
for i, (a, A, r, y, h) in CLIP.items():
    n = 'plyta%d' % i
    out = np.array((math.sin(A), 0, -math.cos(A)))
    p = (i * .37) % 1 * 1.5 + .1
    c.pos(n, [(0, 0), (p, 0), (p + .08, tuple(out * 1.0), 'out_quad'), (p + .2, tuple(out * -.2)), (p + .3, 0)])
    c.rot(n, [(0, 0), (p, 0), (p + .08, (3, 0, 2.5 * (-1) ** i), 'out_quad'), (p + .3, 0)])
    c.sway('zyly%d' % i, 'x', .06, 1, phase=i * .3, channel='scale')
c = m.clip('death', .55)                                                                    # swells for a blink, then bursts and falls
for i, (a, A, r, y, h) in CLIP.items():
    n = 'plyta%d' % i
    out = np.array((math.sin(A), 0, -math.cos(A)))
    far = 20 + (i * 5) % 9
    c.pos(n, [(0, 0), (.05, tuple(out * 2.4), 'out_quad'), (.24, tuple(out * far * .72 + (0, 9 + i % 3 * 2, 0)), 'out_quad'), (.55, tuple(out * far * 1.25 + (0, -y - 6, 0)), 'in_quad')])
    c.rot(n, [(0, 0), (.05, (-6, 0, 0)), (.55, (150 + 20 * i, 40 * (-1) ** i, 60 * (-1) ** (i // 2)), 'linear')])
    c.scale(n, [(0, 1), (.05, 1.06), (.36, .8), (.55, .02, 'in_quad')])
c.mark('hit', .05)
m.save()
