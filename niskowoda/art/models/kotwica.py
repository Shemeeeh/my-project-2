"""Kotwica: the anchor that the cranes drop. It lands on its crown, digs in and stays for a while as cover.
Bind pose = standing in the ground, this is also what the code draws without a clip."""
from kotwica_lib import *

m = Model('kotwica', gradient=.6)
root = m.bone('root')
an = root.bone('anchor', (0, 0, 0), (-1.5, 0, 2.5))
anchor_iron(an, 0, -1.2, 0, ring=False)
r = an.bone('ring', (0, 28.6, 0), (24, 0, 0))
hoop(r, (0, 31.4, 0), 4.2, 1.6, 1.5, iron, axis='x')
# three links of the chain that snapped
ch = [an.bone('chain1', (0, 33.6, 1.6), (0, 0, 0))]
chainlinks(ch[0], (0, 34.4, 1.6), 1, step=4.4, size=3.2, th=1.2)
kb = an.bone('weed', (3, 26, -5), (4, 0, 6))
kb.plane((.4, 9, -5.4), (6, 18, 0), kelp)
m.socket('chest', 'anchor', (0, 17, 0))
m.socket('head', 'anchor', (0, 30, 0))
m.socket('feet', 'root', (0, 0, 0))
c = m.clip('idle', 4.0, loop=True)
c.sway('weed', 'x', 5, 4.0).sway('ring', 'x', 2, 4.0)
c = m.clip('land', .9)
c.pos('anchor', [(0, (0, 0, 0)), (.05, (0, -4, 0), 'out_quart'), (.2, (0, .6, 0), 'out_quad'), (.34, (0, 0, 0), 'in_quad')])
c.rot('anchor', [(0, (0, 0, 0)), (.06, (3, 0, -5), 'out_quart'), (.9, (0, 0, 0), 'out_elastic')])
c.mark('impact', 0.0)
m.save()
