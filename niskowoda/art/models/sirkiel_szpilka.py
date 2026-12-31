"""A big brass map pin stuck through a scrap of the chart: here the chord ends. Origin = the point on the floor; the line is tied at y 10.6."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('sirkiel_szpilka', gradient=.35)
BRASS = ramp(['#2c2329', '#543c31', '#836239', '#b08a48', '#d9b86a', '#f8e6a8'])
STEEL = ramp(['#343a45', '#566069', '#7f8a8e', '#a9b1ae', '#d0d3c8', '#f0eee0'])
PAPER = ramp(['#7d6d5c', '#a5937a', '#cdbb9a', '#e6d8b8', '#f4ecd2', '#fdf8e6'])
LEAD = ramp(['#1c1a22', '#2a2830', '#3b3a42', '#55555c', '#7b7c80'])
INK = '#28303d'
RUST = '#8a4a3c'
brass = mat.brass(BRASS, shine=.55, hammered=.06, level=.55, edge=1.5, contact=.8)
steel = mat.iron(STEEL, shine=.5, hammered=0, level=.8, grad=0, ao=.4, contact=.4)
paper = mat.plain(PAPER, level=.66, ragged=0)
lead = mat.wool(LEAD, level=.45)

root = m.bone('root')
scrap = root.bone('scrap', (0, 0, 0), (0, 24, 0))                             # torn out of the chart: a coast, a dashed course and the cross
scrap.cube((-4, 0, -3), (8, .4, 6), paper, ).art('up', """
..k.....
.kk...r.
.k...r..
kk..r...
....r.r.
.....r..
""", {'k': INK, 'r': RUST}, at=(0, 0))
scrap.cube((-3, 0, -4), (5, .35, 1.2), paper)
scrap.cube((-1, 0, 2.8), (4, .35, 1.3), paper)
for x, z, w, rx, rz in ((3.6, -2.6, 2.6, 0, 34), (-5.6, .4, 2.2, 0, -28)):     # corners curl up
    scrap.cube((x, .1, z), (w, .4, 2.6), paper, rot=(rx, 0, rz), pivot=(x if x > 0 else x + w, .2, z))
pin = root.bone('pin', (0, 0, 0), (3, 0, -5))                                 # driven in at speed, never quite upright
pin.cube((-.5, -.6, -.5), (1, 8.4, 1), steel)
pin.cylinder((0, 7.9, 0), 2.3, 1, brass)
pin.cylinder((0, 8.8, 0), 1.5, 1.2, brass)
pin.cylinder((0, 10.2, 0), 1.0, 2, brass, sides=6)
pin.cylinder((0, 10.4, 0), 1.45, 1, lead, twist=20)                           # two turns of the graphite line
pin.box((1.4, 10.1, -.9), (1.2, 1, 1), lead, rot=(0, 35, 30))
pin.cylinder((0, 12, 0), 2.5, 1.6, brass)
pin.cylinder((0, 13.1, 0), 1.8, .9, brass)
pin.box((0, 13.6, 0), (2.2, .8, .8), brass, rot=(0, 30, 0))                   # a slot-headed crest, the family likeness
tag = pin.bone('tag', (1.8, 9.9, -1), (0, 35, 14))                            # the measured length, filled in by hand
tag.cube((1.5, 9.2, -1.25), (.6, 1, .5), lead)
tag.cube((.4, 5.4, -1.2), (3, 4, .4), paper).art('north south', """
.r.
k.k
kk.
k.k
""", {'k': INK, 'r': RUST}, at=(0, 0))
m.spring('tag', stiffness=45, damping=5, gravity=.6, max=50)
m.decal(ball((-1.2, 7.7, -1.2), (1.6, .9, 1.6)), ramp=ramp(['#2f4a49', '#44675f', '#5d8375', '#7f9f8c', '#a6bfa6']), bones=['pin'], mats=[brass], halo=-.06)
m.socket('line', 'pin', (0, 10.4, 0))
c = m.clip('idle', 2.4, loop=True)
c.sway('tag', 'z', 5, 1.2).sway('tag', 'x', 4, 2.4, phase=.2)
c = m.clip('spawn', .45)                                                      # driven in, hums
c.pos('pin', [(0, (0, 11, 0)), (.08, (0, -1.4, 0), 'in_quad'), (.13, 0, 'out_quad')]).shake('pin', (4, 0, 9), freq=15, start=.08, end=.45, decay=6)
c.scale('scrap', [(0, (.6, 1, .6)), (.08, (1.12, 1, 1.12), 'out_quad'), (.2, 1)]).rot('scrap', [(0, (0, -30, 0)), (.1, 0, 'out_quad')])
c.mark('hit', .08)
m.save()
