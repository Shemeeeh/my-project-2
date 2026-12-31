"""Glusza's heart on its own, 8 units: the clapper that is also a tongue. Pivot in the middle of the heart."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glusza_lib import *

m = Model('glusza_serce', gradient=.6)
root = m.bone('root')
h = root.bone('heart', (0, 4, 0))
heart(h, (0, 5.4, 0), 0.92)
h.cube((-1.2, 4.9, -.6), (2.4, 1.4, 1.2), iron)
h.cube((-.5, 5.6, -.8), (1, 2.2, 1.6), iron)
c = m.clip('idle', 1.2, loop=True)                       # a slow double beat
c.scale('heart', [(0, 1), (.10, (1.12, .92, 1.12), 'out_quad'), (.22, (.97, 1.03, .97)), (.32, (1.07, .96, 1.07), 'out_quad'), (.55, 1), (1.2, 1)])
m.save()
