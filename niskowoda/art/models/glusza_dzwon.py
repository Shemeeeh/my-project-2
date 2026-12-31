"""The bell Glusza throws: her own head, 30 wide, 32 high, standing on its mouth. Pivot at the mouth centre."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glusza_lib import *

K = 1.5
O = (0, 0, 0)
m = Model('glusza_dzwon', gradient=.8)
root = m.bone('root')
bell = root.bone('bell', (0, 0, 0))
parts = bell_body(bell, O, K)
bell_marks(m, bell, O, parts, K)
bell.cube((-9.4, 26.6, -2.1), (20, 4.5, 4.5), timber, rot=(0, 10, 5))
bell.cube((9.6, 27.6, -4), (5, 2, 2), timber, rot=(0, 10, 16))
bell.cube((9.4, 26.6, -.4), (3, 1.4, 1.6), timber, rot=(0, 14, -4))
bell.cube((-2, 26.2, -2.7), (2.4, 5.6, 5.7), iron, rot=(0, 10, 5))
c = m.clip('idle', 2.4, loop=True)
c.sway('bell', 'z', 0.4, 2.4)
m.save()
