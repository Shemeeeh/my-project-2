"""A corner of the moon, torn off with a forehead. Moon crust outside, crate boards under it, packing straw inside: it IS a box.

40 x 30 x 38 units, stands on the ground, the outer corner points to the front right (-Z, +X), the break is left, back and top.
"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('hopsa_odlamek', gradient=.7)
MOON = ramp(['#4d4a68', '#77738f', '#a3a0b0', '#c9c5c4', '#e4dfd2', '#f5f0e0'])
DUST = MOON.tweak(dl=-.07, dc=1.2)
WOOD = ramp('#b0804c', dark=.27, light=.14)
WOOD2 = WOOD.tweak(dl=-.05, dh=-6)
STRAW = ramp('#d8b765', n=5, dark=.24, light=.13)
IRON = metal_ramp('#5a5666')
RUST = ramp('#8a5238')
INK = '#54343a'
crust = mat.plain(MOON, level=.62, detail=.6)
cut = mat.stone(MOON, size=3, cracks=.2, level=.46, detail=.7)                      # broken crust: chips and facets
board = mat.wood(WOOD, plank=0, nails='#4a4652', knots=.4, level=.56)
splint = mat.wood(WOOD, plank=3, knots=0, level=.60, ragged=4, rag_width=2)
board2 = mat.wood(WOOD2, plank=6, knots=.3, level=.52)
straw = mat.hair(STRAW, sheen=.5, strand=2)
wisp = mat.hair(STRAW, sheen=.5, strand=1, ragged=4, rag_width=1)
iron = mat.iron(IRON, patina=RUST, patina_share=.2, hammered=.3, level=.55)

root = m.bone('root')
ch = root.bone('odlamek', (0, 6, 0), (0, 0, 0))
OUT = {'north': crust, 'east': crust, 'down': crust, 'south': cut, 'west': cut, 'up': cut}


def slab(b, frm, size, **kw):
    return b.cube(frm, size, crust, faces=OUT, **kw)


# ---- floor of the box: crust, boards, straw. The broken edges end at different lengths, like a torn sandwich
F1 = slab(ch, (-17, 0, -19), (37, 6, 24))
F2 = slab(ch, (-11, 0, 5), (31, 6, 9))
F3 = slab(ch, (-3, 0, 14), (23, 6, 5))
F4 = slab(ch, (-20, 1, -15), (3, 5, 13))
for i, (x, z1, w) in enumerate(((-18.5, 5, 6), (-12.5, 9, 6), (-6.5, 12, 6), (-.5, 18.6, 6), (5.5, 16, 5.5), (11, 20.5, 5))):
    ch.cube((x, 6, -15), (w - .3, 2.6, z1 + 15), board, tone=(.04, -.05, .02, -.03, .05, -.02)[i], rot=((0, 0, 0), (0, 0, 1), (0, 0, 0), (-1.5, 0, 0), (0, 0, 0), (-1, 1, 0))[i])
# ---- the two outer walls with torn tops
W1 = slab(ch, (6, 6, -19), (14, 24, 5))
W2 = slab(ch, (-6, 6, -19), (12, 19, 5))
W3 = slab(ch, (-15, 6, -19), (9, 12, 5))
W4 = slab(ch, (-19, 6, -18.6), (4, 6, 4.4))
E1 = slab(ch, (15, 6, -14), (5, 21, 12))
E2 = slab(ch, (15, 6, -2), (5, 15, 9))
E3 = slab(ch, (15, 6, 7), (5, 8, 8))
slab(ch, (7.5, 29.6, -18.6), (6, 4, 4), rot=(0, 0, 4))
slab(ch, (15.4, 26.4, -12.6), (4, 3.4, 5), rot=(3, 0, 0))
slab(ch, (-4, 24.4, -18.7), (4, 3, 4), rot=(0, 0, -5))
# boards behind the crust stick out higher than the stone, splintered
for x, w, h, t in ((-16, 5.5, 17, .03), (-10.3, 5.5, 24, -.04), (-4.6, 5.5, 22, .02), (1.1, 5.5, 29, -.02), (6.8, 5.5, 26, .05)):
    ch.cube((x, 8, -14.2), (w, h, 2.4), splint, tone=t, rot=(0, 0, (x % 3 - 1) * 1.2))
for z, w, h, t in ((-11.5, 5.5, 23, -.03), (-5.8, 5.5, 25, .04), (-.1, 5.5, 17, 0), (5.6, 5.5, 13, .05)):
    ch.cube((12.4, 8, z), (2.6, h, w), splint, tone=t, rot=((z % 3 - 1) * 1.4, 0, 0))
# the batten that held the corner of the crate together
ch.cube((-13, 15, -11.9), (24.6, 4, 1.6), board2, rot=(0, 0, 2))

# ---- packing straw, and what was packed in it
st = ch.bone('sloma', (0, 8, 0))
st.soft((-9, 8, -11.5), (21, 5, 17), straw, r=2)
st.cube((-4, 11, -10), (14, 4, 11), straw, rot=(4, 14, 3))
for p, s, r in (((-14, 8.5, -8), (8, 0, 9), (0, 20, -8)), ((-6, 9, 3), (11, 0, 8), (10, -8, 0)), ((3, 13, -4), (9, 0, 8), (24, 30, 0)), ((-3, 14.5, -12), (8, 0, 9), (-20, 60, 0)),
                ((8, 9, 6), (0, 6, 9), (12, 10, -20)), ((-12, 8, 1), (0, 6, 8), (30, -20, 24))):
    st.plane(p, s, wisp, rot=r)
MINI = (-.5, 13.4, -6)
mi = st.bone('ksiezyczek', (-.5, 13, -6), (12, 24, -9))                             # a smaller moon. Of course
mini = mi.cube((-4.5, 12.4, -10), (8, 8, 8), crust)
mi.cube((-4.7, 17.6, -10.2), (8.4, 1, 8.4), crust, tone=-.10)
mi.cube((-1.6, 16.4, -10.7), (2.2, 2.6, 1), mat.brass('#cf9b3c', shine=.4, hammered=0))

# ---- iron corner: this was somebody's crate
for f, s in (((10.4, 1.4, -19.9), (10.4, 9, 1.4)), ((19.4, 1.4, -19.8), (1.4, 9, 10))):
    ch.cube(f, s, iron)
for p in ((12, 3, -20.5), (12, 8, -20.5), (17.4, 8, -20.5), (17.4, 3, -20.5)):
    ch.cube(p, (1.4, 1.4, 1), iron, tone=.12)
for p in ((20.3, 3, -17), (20.3, 8, -17), (20.3, 3, -12.2), (20.3, 8, -12.2)):
    ch.cube(p, (1, 1.4, 1.4), iron, tone=.12)

# ---- craters: square, of course. Dark lip above, light lip below
def crater(w, h):
    """Pixel crater: # floor, D deep shadow under the upper lip, l lit lower lip."""
    g = [['.'] * (w + 2) for _ in range(h + 2)]
    for y in range(h + 2):
        for x in range(w + 2):
            inx, iny = 1 <= x <= w, 1 <= y <= h
            if inx and iny:
                g[y][x] = 'D' if y == 1 or x == 1 else '#'
            elif inx and y == h + 1 or iny and x == w + 1:
                g[y][x] = 'l'
            elif inx and y == 0 or iny and x == 0:
                g[y][x] = 'k'
    for x, y in ((1, 1), (w, 1), (1, h), (w, h)):
        if w > 3 and h > 3:
            g[y][x] = {(1, 1): 'k'}.get((x, y), 'l' if (x, y) == (w, h) else '.')
    return '\n'.join(''.join(r) for r in g)


PAL = {'#': (DUST, '-1'), 'D': (DUST, '-2'), 'l': '+1', 'k': '-1'}
for c, f, w, h, at in ((F1, 'north', 7, 4, (22, 0)), (F1, 'north', 3, 2, (33, 1)), (W2, 'north', 7, 7, (2, 4)), (W2, 'north', 2, 2, (1, 14)), (W1, 'north', 4, 4, (8, 3)), (W1, 'north', 3, 3, (1, 10)),
                       (W3, 'north', 4, 3, (1, 5)), (E1, 'east', 6, 7, (3, 4)), (E1, 'east', 2, 2, (1, 15)), (E2, 'east', 4, 4, (3, 5)), (E3, 'east', 3, 2, (3, 2)), (F2, 'east', 4, 3, (2, 0)),
                       (F1, 'east', 3, 2, (3, 1)), (F1, 'down', 9, 8, (12, 6)), (F1, 'down', 5, 5, (26, 12)), (F1, 'down', 4, 3, (4, 3)), (F2, 'down', 6, 4, (9, 2)), (mini, 'north', 2, 2, (1, 3)), (mini, 'east', 3, 2, (2, 3)), (mini, 'up', 3, 3, (2, 2))):
    c.art(f, crater(w, h), PAL, at=at)
m.decal(below(5, rough=2.2) & facing((0, 0, -1), .5), ramp=DUST, level=-.05, mats=[crust])

# ---- crumbs that do not want to fall down: weak gravity around the chunk
CR = [(-15, 21, -3, 2.4), (13, 34, 6, 2), (-7, 33, -16, 3), (22, 24, 3, 1.6), (4, 31, 9, 1.6), (-20, 14, -16, 1.8)]
for i, (x, y, z, s) in enumerate(CR):
    b = root.bone('okruch%d' % (i + 1), (x, y, z), (20 * i, 35 * i, 15))
    b.box((x, y, z), (s, s, s), crust if i % 3 else board)
    m.floating.add(b.name)
m.floating.add('ksiezyczek')
m.socket('ride', 'odlamek', (0, 26, -4))
m.socket('chest', 'odlamek', (0, 14, 0))
m.socket('overhead', 'root', (0, 44, 0))

c = m.clip('idle', 4, loop=True)
for i in range(len(CR)):
    n = 'okruch%d' % (i + 1)
    c.sway(n, 'y', 1.6 + .3 * (i % 3), 4, phase=i * .17, channel='pos').sway(n, 'x', .8, 4, phase=i * .29, channel='pos')
    c.rot(n, [(0, (0, 0, 0), 'linear'), (2, (0, 180 * (1 if i % 2 else -1), 0), 'linear'), (3.9999, (0, 360 * (1 if i % 2 else -1), 0), 'linear')])
c.sway('ksiezyczek', 'y', .5, 2, channel='pos').sway('ksiezyczek', 'z', 3, 4)
c = m.clip('fall', .5, loop=True)                                                   # hangs under Hopsa on the way down
c.sway('odlamek', 'z', 2.5, .5).sway('odlamek', 'x', 2, .25, phase=.2).sway('ksiezyczek', 'y', .8, .25, channel='pos')
for i in range(len(CR)):
    c.sway('okruch%d' % (i + 1), 'y', 2, .5, phase=i * .3, bias=3 + i, channel='pos')
c = m.clip('land', .6)
c.pos('odlamek', [(0, (0, 3, 0)), (.05, (0, -5, 0), 'in_quad'), (.16, (0, 1.4, 0), 'out_quad'), (.28, (0, -.4, 0)), (.6, 0)])
c.rot('odlamek', [(0, (0, 0, 0)), (.05, (5, 0, -4), 'in_quad'), (.16, (-4, 0, 5), 'out_quad'), (.3, (1.5, 0, -1.5)), (.6, (0, 0, 0))])
c.pos('ksiezyczek', [(0, 0), (.06, (0, 0, 0)), (.2, (1, 9, 0), 'out_quad'), (.36, 0, 'in_quad'), (.42, (0, 1.4, 0), 'out_quad'), (.5, 0, 'in_quad'), (.6, 0)])
for i, (x, y, z, s) in enumerate(CR):                                               # the crumbs jump out and then forget to come down
    c.pos('okruch%d' % (i + 1), [(0, (-x * .7, 10 - y, -z * .7)), (.05, (-x * .7, 10 - y, -z * .7)), (.25, (x * .3, 5, z * .3), 'out_cubic'), (.6, 0)])
c.mark('hit', .05)
c = m.clip('gone', .8)                                                              # crumbles into dust
c.pos('odlamek', [(0, 0), (.15, (0, 1.5, 0)), (.8, (0, -30, 0), 'in_quad')]).rot('odlamek', [(0, 0), (.8, (8, 0, 14), 'in_quad')]).shake('odlamek', (2, 0, 2), freq=14, start=0, end=.6, decay=1)
c.scale('odlamek', [(0, 1), (.4, 1), (.8, .55, 'in_quad')])
for i in range(len(CR)):
    c.pos('okruch%d' % (i + 1), [(0, 0), (.8, (0, 14 + 2 * i, 0), 'in_quad')]).scale('okruch%d' % (i + 1), [(0, 1), (.4, 1), (.8, .05)])
m.save()
