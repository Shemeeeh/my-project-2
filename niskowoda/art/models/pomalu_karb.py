"""The splinter Pomalu flicks at his debtor: a chip of the tally stick with one fresh, glowing notch. 10 long, flies along -Z, centre on the origin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('pomalu_karb', gradient=.3)
PALE = ramp('#e2c791', dark=0.28, light=0.11, cool=20)
STICK = PALE.mix('#8a6a4c', .28)
CUT, NEW = '#5b4335', ('#f4faf0', 'glow')
bark = mat.wood(STICK, plank=0, knots=.4, axis='z', level=.56)
raw = mat.wood(PALE, plank=0, knots=0, axis='z', level=.74)                       # where it was split off
rope = mat.rope('#b0966a', level=.58)

b = m.bone('root').bone('karb', (0, 0, 0))
b.cube((-1.5, -1.2, 1.4), (3, 2.4, 3.6), bark)                                    # thick end
b.cube((-1.5, -1.2, -.2), (3, 1.4, 1.6), bark, tone=-.04)                         # the notch: half the wood is gone
core = b.cube((-1.3, .1, -.3), (2.6, .5, 1.8), raw)
core.art('up', 'KKK\nKKK', {'K': NEW}, at=(0, 0)).art('ew', 'KK', {'K': NEW}, at=(0, 0))
b.cube((-1.5, -1.2, -2.8), (3, 2.4, 2.6), bark)
b.cube((-1.2, -1, -4), (2.2, 1.9, 1.3), raw, rot=(0, 6, 0))                       # point, torn along the grain
b.cube((-.9, -.8, -5.4), (1.3, 1.4, 1.6), raw, rot=(0, 10, 0))
b.cube((.3, -.4, -4.8), (.9, .9, 2), raw, rot=(0, -8, 0))
b.cube((-1.1, -.6, 4.8), (1, 1.2, 1.4), raw, rot=(0, -12, 0))
b.cube((.2, -1, 4.8), (1, .9, .9), raw, rot=(0, 14, 0))
b.box((0, 0, 3.4), (3.6, 3, 1), rope, rot=(0, 0, 4))                              # a turn of the string it hung on
b.box((1.4, -1.6, 4), (1, 1, 2.4), rope, rot=(30, 20, 0))
m.socket('trail', 'root', (0, 0, 4))
c = m.clip('idle', .5, loop=True)
c.rot('karb', [(0, (0, 0, 0), 'linear'), (.25, (0, 0, 180), 'linear'), (.4999, (0, 0, 360), 'linear')])
m.save()
