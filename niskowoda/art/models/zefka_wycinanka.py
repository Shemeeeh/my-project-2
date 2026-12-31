"""Zefka's shot: a paper flower the size of a hand, four folded petals and four leaves on black paper. Faces -Z, spins around Z."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('zefka_wycinanka', gradient=.25)
NIGHT = ramp(['#1b1624', '#251e30', '#30273d', '#3d334d', '#51456a'])
FUCH = ramp('#d12f85', dark=.22, light=.18)
LIME = ramp('#a6c938', dark=.24, light=.13, shift=30)
CREAM = ramp('#eddfbf', dark=.22, light=.08)
APRI = ramp('#ec9a3c', n=5, dark=.22, light=.13)
soft = dict(ao=.2, contact=0, edge=.3)
night = mat.paper(NIGHT, level=.5, grain=.4, rim=0, **soft)
fuch, lime = mat.paper(FUCH, level=.62, grain=.25, rim=0, **soft), mat.paper(LIME, level=.62, grain=.25, rim=0, **soft)
cream, apri = mat.paper(CREAM, level=.82, grain=.2, rim=0, **soft), mat.paper(APRI, level=.66, grain=.2, rim=0, **soft)

root = m.bone('root')
f = root.bone('kwiat', (0, 0, 0))
# small black star behind the petals: the dark gaps make the colours sing
for a in (22, 67):
    f.plane((-3, -3, .15 + a / 500), (6, 6, 0), night, rot=(0, 0, a), pivot=(0, 0, 0))

LEAF = """
..L..
.LhL.
.LhL.
..l..
..l..
"""
PETAL = """
.F.F.
FFCFF
FCOCF
.dcd.
..d..
"""
for k in range(4):
    b = f.bone('lisc%d' % (k + 1), (0, 0, 0), (0, 0, 45 + 90 * k))
    b.plane((-2.5, .8, .2), (5, 5, 0), lime, rot=(13, 0, 0), pivot=(0, .8, .2)).art('north', LEAF, {'L': 3, 'l': 1, 'h': 5, '.': 'cut'})
    p = f.bone('platek%d' % (k + 1), (0, 0, 0), (0, 0, 90 * k))
    p.plane((-2.5, .3, -.3), (5, 5, 0), fuch, rot=(-17, 0, 0), pivot=(0, .3, -.3)).art('north', PETAL, {'F': 3, 'd': 1, 'C': (CREAM, 4), 'c': (FUCH, 5), 'O': (APRI, 3), '.': 'cut'})
f.box((0, 0, -.1), (2.4, 2.4, 1.2), cream, rot=(0, 0, 45))
f.box((0, 0, -.1), (1.2, 1.2, 2), apri)
m.socket('trail', 'root', (0, 0, 0))

c = m.clip('idle', .5, loop=True)
c.rot('kwiat', [(0, (0, 0, 0), 'linear'), (.1666, (0, 0, 120), 'linear'), (.3333, (0, 0, 240), 'linear'), (.4999, (0, 0, 360), 'linear')])
m.save()
