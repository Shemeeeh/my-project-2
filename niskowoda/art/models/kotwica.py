"""Kotwica: the anchor that the cranes drop. It lands on its crown, digs in and stays for a while as cover.
Bind pose = standing in the ground, this is also what the code draws without a clip."""
from kotwica_lib import *

m = Model('kotwica', gradient=.6)
root = m.bone('root')
an = root.bone('anchor', (0, 0, 0), (-2, 0, 3))
Y0 = -2.6                                                                             # the crown has dug itself in
anchor_iron(an, 0, Y0, 0, ring=False)
r = an.bone('ring', (0, Y0 + 29.4, 0), (0, 0, -16))
hoop(r, (0, Y0 + 32.2, 0), 4.0, 1.8, 1.6, iron, axis='z')
# the end of the chain that snapped
ln = [(4.6, Y0 + 33.0), (5.2, Y0 + 28.8), (5.2, Y0 + 24.6), (5.2, Y0 + 20.4)]
p = an
for i, (x, y) in enumerate(ln):
    b = p.bone('chain%d' % (i + 1), (x, y, 0), (0, 0, (14, -10, -8, 12)[i]))
    chainlinks(b, (x, y + .8, 0), 1, step=4.2, size=3.4, th=1.4, k0=i)
    m.spring(b.name, stiffness=40, damping=5, gravity=.5, max=40, inertia=.6)
    p = b
# weed that came along, a starfish that did not let go
w1 = an.bone('weed1', (-1.5, Y0 + 28, -7), (6, 24, -4))
w1.plane((-3.5, Y0 + 14, -7), (4, 14, 0), kelp)
w2 = an.bone('weed2', (-9, Y0 + 7, 2.4), (-14, 0, 8))
w2.plane((-10.5, Y0 + .4, 2.8), (3, 7, 0), kelp)
STAR = """
..#..
.###.
#####
.###.
#...#
"""
star = mat.plain(ramp(['#6f4463', '#97607c', '#ba8392', '#d6aaa9']), level=.55)
sf = an.box((-.3, Y0 + 9.6, -2.9), (5, 5, 1), star, rot=(0, 0, 14), solid=False)       # on the shank, right where one looks
sf.art('ns', STAR, {'#': '+0', '.': 'cut'}, at=(0, 0)).hide('ew ends')
anchor_rust(m, 'anchor', Y0)
m.socket('chest', 'anchor', (0, 17, 0))
m.socket('head', 'anchor', (0, 30, 0))
m.socket('ring', 'ring', (0, Y0 + 36, 0))
m.socket('feet', 'root', (0, 0, 0))
m.floating.update(('chain1', 'chain2', 'chain3', 'chain4', 'weed1', 'weed2'))

c = m.clip('idle', 4.0, loop=True)
c.sway('weed1', 'x', 5, 4.0).sway('weed2', 'x', 6, 2.0, phase=.2)
for i in range(1, 5):
    c.sway('chain%d' % i, 'z', 2.0, 4.0, phase=.1 * i)

# fall: hangs from its ring, sways, weed and chain stream upwards
c = m.clip('fall', .6, loop=True)
c.sway('anchor', 'z', 3, .6).sway('anchor', 'x', 2, .3)
c.rot('chain1', {0: (0, 0, 150)}).rot('weed1', {0: (150, 0, 0)}).rot('weed2', {0: (-130, 0, 0)})
c.sway('chain2', 'z', 14, .3).sway('chain3', 'z', 16, .3, phase=.2).sway('chain4', 'z', 18, .3, phase=.4)
c.sway('weed1', 'x', 12, .3).sway('weed2', 'x', 12, .3, phase=.3)

# land .9 s: time 0 = touches the ground
c = m.clip('land', .9)
c.pos('anchor', [(0, (0, 2, 0)), (.05, (0, -5, 0), 'out_quart'), (.10, (0, -5, 0)), (.24, (0, .8, 0), 'out_quad'), (.36, (0, 0, 0), 'in_quad'), (.9, (0, 0, 0))])
c.rot('anchor', [(0, (0, 0, 0)), (.06, (4, 0, -7), 'out_quart'), (.9, (0, 0, 0), 'out_elastic')])
c.squash('anchor', [(0, 1.06), (.05, .92, 'out_quart'), (.2, 1.03), (.36, 1), (.9, 1)])
c.rot('ring', [(0, (0, 0, 16)), (.07, (0, 0, 30), 'out_quad'), (.9, (0, 0, 0), 'out_bounce')])
c.rot('chain1', [(0, (0, 0, 150)), (.06, (0, 0, 150)), (.34, (0, 0, -14), 'in_quad'), (.5, (0, 0, 16), 'out_quad'), (.68, (0, 0, -5)), (.9, (0, 0, 0))])
for i, k in ((2, 26), (3, 32), (4, 36)):
    c.rot('chain%d' % i, [(0, (0, 0, 0)), (.2, (0, 0, k), 'out_quad'), (.42, (0, 0, -k * .5)), (.62, (0, 0, k * .3)), (.9, (0, 0, 0))])
c.rot('weed1', [(0, (150, 0, 0)), (.08, (150, 0, 0)), (.42, (-18, 0, 0), 'in_quad'), (.62, (10, 0, 0)), (.9, (0, 0, 0))])
c.rot('weed2', [(0, (-130, 0, 0)), (.08, (-120, 0, 0)), (.36, (16, 0, 0), 'in_quad'), (.6, (-8, 0, 0)), (.9, (0, 0, 0))])
c.mark('impact', 0.03)

m.save()
