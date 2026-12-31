"""What flies out of Krynia's square bucket: a lump of water that has not decided on a shape yet. Flies along -Z, centre of the head on the origin."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('krynia_woda', gradient=.25)
WATER = ramp(['#2f6f74', '#4c9594', '#74b8b0', '#a3d6cb', '#d3f1e6'])                       # the same water as in the bucket
FOAM, LIGHT = '#e9fbf2', '#f6fff4'


def ball(b, c, w, h, l, thin=.42, shine=True):
    """Three crossed slabs, only their outer skin is kept: clear in the middle of a face, thick and foamy towards the edges."""
    c, k = np.array(c, float), .62
    slabs = [np.array(s, float) for s in ((w, h * k, l * k), (w * k, h, l * k), (w * k, h * k, l), (w * .86, h * .86, l * k), (w * .86, h * k, l * .86), (w * k, h * .86, l * .86))]
    for i, s in enumerate(slabs):
        def skin(t, i=i):
            p = t.bpos - c
            hide = np.zeros((t.h, t.w), bool)
            for j, q in enumerate(slabs):
                if j != i:
                    hide |= (np.abs(p) < q / 2 - .04).all(-1)
            d = np.sqrt(((p / (np.array([w, h, l]) / 2)) ** 2).sum(-1))
            t.alpha[:] = np.interp(d, [.95, 1.05, 1.25], [thin, .62, .86])
            t.add(d > 1.1, .16)
            t.add(p[..., 1] < -h * .22, -.16)
            t.cut(hide)
        q = b.cube(c - s / 2, s, mat.custom(WATER, fn=skin, level=.62, ao=0, contact=0, edge=.4), solid=False)
        if shine and i == 2:
            q.art('north', 'oo.\no..', {'o': LIGHT}, at=(1, 1))
        if shine and i == 1:
            q.art('up', '.oo\n..o', {'o': FOAM}, at=(1, 1))
    return b


root = m.bone('root')
head = ball(root.bone('czolo', (0, 0, 0), (0, 0, 8)), (0, 0, 0), 8, 7.4, 8.4)
mid = ball(root.bone('srodek', (0, 0, 3), (6, -8, -14)), (.5, .3, 5.8), 5.8, 5.6, 7.4, shine=False)
tail = ball(mid.bone('ogon', (0, 0, 8), (-8, 14, 0)), (-.6, .5, 10.8), 3.4, 3.2, 6, shine=False)
foam = mat.custom(WATER, fn=lambda t: t.alpha.__setitem__(slice(None), .92), level=.95, ao=0, contact=0)
for p, s, r in (((0, 3.9, -.6), (3.4, 1.1, 2.6), (-16, 0, 8)), ((2.2, 3.4, 2.2), (2, 1, 2.4), (-24, 20, -18)), ((-2.6, 3.2, 2.6), (1.8, 1, 2), (-20, -24, 26)), ((4.1, .4, 1.8), (1, 2, 2.4), (0, 22, 0)), ((-4.1, -.6, 2), (1, 1.8, 2.2), (0, -22, 0))):
    head.box(p, s, foam, rot=r, solid=False)                                                # the crest, torn back by the wind
drop = mat.custom(WATER, fn=lambda t: t.alpha.__setitem__(slice(None), .86), level=.78, ao=0, contact=0)
bits = root.bone('krople', (0, 0, 2))
for p, s in (((4.6, 2.8, 2), 1.8), ((-4.4, -2.6, 4.5), 1.6), ((-3.2, 3.6, 8), 1.3), ((3.2, -2.8, 10), 1.2), ((.4, 2.8, 15.6), 1)):
    b = bits.box(p, (s, s, s * 1.5), drop, rot=(12, 20, 30), solid=False)
m.glassy('czolo', 'srodek', 'ogon', 'krople')
m.floating.update(('srodek', 'ogon', 'krople'))
m.socket('trail', 'ogon', (0, 0, 15))

c = m.clip('idle', .6, loop=True)                                                           # a wobble that runs from the brow to the tail
c.scale('czolo', [(0, (1.12, .90, .98)), (.15, (.98, 1.04, 1.06)), (.3, (.90, 1.13, .98)), (.45, (1.02, .97, 1.05))])
c.scale('srodek', [(0, (1.02, .98, 1.10)), (.15, (1.14, .88, .98)), (.3, (.98, 1.02, 1.08)), (.45, (.88, 1.14, .98))])
c.scale('ogon', [(0, (.86, 1.16, 1)), (.15, (1, 1, 1.2)), (.3, (1.16, .86, 1)), (.45, (1, 1, 1.2))])
c.sway('czolo', 'z', 7, .6).sway('srodek', 'y', 8, .6, phase=.2).sway('ogon', 'y', 16, .6, phase=.4).sway('ogon', 'x', 12, .6, phase=.1)
c.rot('krople', [(0, (0, 0, 0), 'linear'), (.2, (0, 0, 120), 'linear'), (.4, (0, 0, 240), 'linear'), (.5999, (0, 0, 360), 'linear')])
m.save()
