"""Sir Kiel's eraser: two tones of rubber, a printed paper sleeve from before the war, and somebody has bitten it. Centre on the origin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('sirkiel_gumka', gradient=.3)
PINK = ramp(['#6e4448', '#96605c', '#bd8172', '#d9a48c', '#ecc3a6', '#f7dcc2'])
SLATE = ramp(['#2f3a45', '#435460', '#5a6f78', '#768b8f', '#97a9a6', '#bccabf'])
PAPER = ramp(['#7d6d5c', '#a5937a', '#cdbb9a', '#e6d8b8', '#f4ecd2', '#fdf8e6'])
INK = '#28303d'
RUST = '#8a4a3c'
pink = mat.plain(PINK, gloss=.25, level=.56, detail=.5, edge=.8)
slate = mat.plain(SLATE, gloss=.1, level=.52, detail=.8, edge=.8)
raw = mat.plain(SLATE, gloss=0, level=.8, detail=.3)                           # fresh rubber where the teeth went in
paper = mat.plain(PAPER, level=.7)

root = m.bone('root')
b = root.bone('gumka', (0, 0, 0))
# pink end: rubbed round and lopsided
b.soft((-4, -1.7, -2.6), (4.4, 3.4, 5.2), pink, r=.6, axes='yz')
b.cube((-5, -1.6, -1.4), (1.6, 2.4, 3.6), pink)
b.cube((-4.7, -1.2, -2.2), (1.4, 2.6, 4.4), pink)
# slate end: hard, for ink; one corner is missing
b.cube((.2, -1.7, -2.6), (2.4, 3.4, 5.2), slate)
b.cube((2.2, -1.7, -.2), (2.8, 3.4, 2.8), slate)
b.cube((2.2, -1.7, -1.4), (1.6, 3.4, 1.6), slate)
b.cube((2.1, -1.4, -1.9), (1, 2.4, 1), raw, rot=(0, 20, 0))                   # tooth marks: upper jaw ...
b.cube((3.4, -1.4, -.8), (1, 2.2, 1), raw, rot=(0, 20, 0))
b.cube((2.6, .7, -1.7), (1, .8, 1), raw, rot=(0, 45, 0))                      # ... and one tooth that did not get through
# the sleeve, torn on the slate side
top = """
rrrr
....
.kk.
kkkk
.kk.
rrrr
"""
b.cube((-2.6, -2.1, -3), (4, 4.2, 6), paper).art('up', """
rrrr
.k..
kkk.
.k.k
kkkk
rrrr
""", {'r': RUST, 'k': INK}, at=(0, 0)).art('down', """
rrrr
....
kkkk
k.kk
....
rrrr
""", {'r': RUST, 'k': INK}, at=(0, 0)).art('north south', """
rrrr
k.kk
kkk.
rrrr
""", {'r': RUST, 'k': INK}, at=(0, 0))
b.cube((1.2, -1.95, -2.85), (1, 3.9, 2.4), paper)                             # torn tongue
b.cube((1.2, 1.2, .6), (1.8, .95, 1.6), paper, rot=(0, 0, 14))                # a flap that has come unglued
m.decal(ball((-5.2, -1.4, 1), (1.7, 1.5, 2.6)), ramp=ramp('#5d565c', dark=.2, light=.12), bones=['gumka'], mats=[pink])      # graphite it has already eaten
m.socket('trail', 'root', (0, 0, 0))
c = m.clip('idle', 1.0, loop=True)
c.sway('gumka', 'z', 2.5, 1.0).sway('gumka', 'y', 3, 1.0, phase=.25)
c = m.clip('rub', .40, loop=True)                                             # scrubbing: leans and squashes to and fro
c.sway('gumka', 'z', 15, .4).sway('gumka', 'x', 2.6, .4, phase=.25, channel='pos')
c.scale('gumka', [(0, (1.05, .9, 1.05)), (.1, 1), (.2, (1.05, .9, 1.05)), (.3, 1)])
m.save()
