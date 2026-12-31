"""Plaszczka: the manta that runs the ferry. Two leather seats, an embroidered blanket, a lamp, a bell for "next stop, please".
4.5 blocks from wing tip to wing tip, 5 long with the tail. Her right wing wears the Great Wagon in spots: it is a licensed cab."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.geom import FACES, euler
import numpy as np

m = Model('plaszczka', stride=5.0)

# ---------------------------------------------------------------- palette: petrol back, cream belly, burgundy wool, tan leather, brass
PETROL = ramp('#3f606a', dark=0.22, light=0.17)
NIGHT = PETROL.tweak(dl=-.07, dh=10)
CREAM = ramp('#eaddc4', dark=0.28, light=0.09)
WINE = ramp('#80364a', dark=0.22, light=0.14)
TAN = ramp('#a06f47', dark=0.26, light=0.15)
BRASS = metal_ramp('#b08a48')
AMBER = ramp(['#8a4312', '#b8631a', '#e0902c', '#f5b548', '#ffd97e', '#ffeeb8'])
INK = '#241b2a'

back = mat.skin(PETROL, level=.53, detail=.7, contact=.35, ao=.7)
belly = mat.skin(CREAM, level=.62, detail=.6)
wool = mat.wool(WINE, level=.50, detail=.6)
fringe = mat.wool(CREAM, level=.60, ragged=2)
hide_ = mat.leather(TAN, level=.55)
hide_d = mat.leather(TAN.tweak(dl=-.13, dc=.9), level=.48)
brass = mat.brass(BRASS, shine=.5, hammered=.0)
eye = mat.plain(ramp('#f7eedd', dark=0.20, light=0.04), level=.70)
lamp = mat.plain(AMBER, level=.72, glow=.75)
rope = mat.rope('#b8a27a')
enamel = mat.plain(CREAM, level=.70)


def bar(bone, a, b, up, tw, th, mat_, grow=.4, **kw):
    """Beam from a to b; `up` is the direction its thickness th points to, tw its width."""
    a, b, up = (np.array(v, float) for v in (a, b, up))
    ex = (b - a) / np.linalg.norm(b - a)
    ey = up - ex * (ex @ up)
    ey /= np.linalg.norm(ey)
    B = np.stack([ex, ey, np.cross(ex, ey)], 1)
    return bone.box((a + b) / 2, (np.linalg.norm(b - a) + 2 * grow, th, tw), mat_, rot=[round(float(v), 3) for v in euler(B)], **kw)


root = m.bone('root')
body = root.bone('body', (0, 13, 0))

# ---------------------------------------------------------------- body
UND = {'down': belly}
body.cube((-7.5, 9.8, -13), (15, 6.4, 25), back, faces=UND)
body.soft((-5.5, 15.4, -12), (11, 2.6, 24), back, r=1.5, axes='yz')
body.cube((-5.5, 10.4, 10.6), (11, 5, 5), back, faces=UND, rot=(3, 0, 0))
body.cube((-3.5, 11, 15), (7, 3.8, 4), back, faces=UND, rot=(4, 0, 0))

# ---------------------------------------------------------------- head: a wide friendly letter box
head = body.bone('head', (0, 13, -12), (2, 0, -2))
h = head.cube((-8, 9.6, -18.6), (16, 6, 7), back, faces=UND)
h.art('north', """
................
................
...#........#...
...##########...
""", {'#': INK}, at=('center', 0))
head.cube((-6.5, 8.6, -18), (13, 2, 5), belly)                                     # chin
head.cube((-6.5, 14.6, -17.8), (13, 2, 7), back, rot=(9, 0, 0))                    # forehead
for s, k in (('l', -1), ('r', 1)):
    e = head.bone('eye_' + s, (k * 8.6, 13.6, -15.6), (0, -10 * k, 6 * k))
    b = e.cube((k * 8.9 - 2.5, 11.4, -18.6), (5, 5, 5), eye)
    art = """
    .oKK.
    .KKK.
    .KKK.
    .KKg.
    """
    b.art('north', art, {'K': INK, 'o': '#fffaf0', 'g': '#7d5a48'}, at=(0, 1), flip=k > 0)
    b.art('east' if k > 0 else 'west', """
    KKK..
    KKK..
    KKK..
    KKg..
    """, {'K': INK, 'g': '#7d5a48'}, at=(0, 1), flip=k < 0)
    l = e.bone('lid_' + s, (k * 8.9, 16.8, -16.1))
    d = 1.2 if s == 'l' else .75
    l.cube((k * 8.9 - 2.5, 16.5 - d, -18.6), (5, d, 5), back, inflate=.3)
    e.cube((k * 8.9 - 2.5, 10.6, -18.4), (5, 1, 4.6), back, inflate=.1)            # lower lid
    q = head.chain('horn_%s' % s, 3, (k * 6.3, 11.8, -17.8), lambda i: (1.5, 5 - i * .75, 4.4 - i * .6), back, axis='-z',
                   first=(-7, -7 * k, 6 * k), curve=(-9, 19 * k, 3 * k), overlap=.6)
    m.spring([x.name for x in q], stiffness=90, damping=8, gravity=.05, drag=.6, max=22)
m.decal(facing((-1, 0, 0), .5), ramp=CREAM, bones=['horn_r1', 'horn_r2', 'horn_r3'], space='bone')
m.decal(facing((1, 0, 0), .5), ramp=CREAM, bones=['horn_l1', 'horn_l2', 'horn_l3'], space='bone')

# ---------------------------------------------------------------- wings: a thick leading edge and a thin membrane, three hinges a side
XS = [7, 17, 27, 36.4]
LEAD = [-13.4, -10.2, -3, 9.4]
TRAIL = [14, 11.4, 9.6, 13.4]
TH = [3.4, 2.5, 1.6]


def edge(x, zs):
    return np.interp(np.abs(x), XS, zs)


def membrane(i, k):
    lo, hi = XS[i] - (.8 if i else 1.2), XS[i + 1]

    def cut(t):
        x, z = np.abs(t.bpos[..., 0]), t.bpos[..., 2]
        wave = 1.1 * np.abs(np.sin((x - 7) * np.pi / 5.0)) - .4                     # scallops of the trailing edge
        a, b = edge(x, LEAD), edge(x, TRAIL) + (wave if i < 2 else 0)
        t.cut((z < a) | (z > b))
        t.set((z > b - 1.05) & (z <= b), ramp=PETROL if t.n[1] > 0 else CREAM, add=.14 if t.n[1] > 0 else -.10)
        t.add((z > b - 2.1) & (z <= b - 1.05), -.06)
        ray = np.abs((x * .5 - (z - a) * .16) % 4 - 2) < .30                        # soft fin rays
        t.add(ray & (z > a + 4), .035 if t.n[1] > 0 else -.05)
    return lo, hi, cut


for s, k in (('l', -1), ('r', 1)):
    par = body
    for i in range(3):
        w = par.bone('wing_%s%d' % (s, i + 1), (k * XS[i], 13.4, 0), (0, 0, k * (7, -8, -11)[i]))
        lo, hi, cut = membrane(i, k)
        z0, z1 = np.floor(min(LEAD[i], LEAD[i + 1])), np.ceil(max(TRAIL[i], TRAIL[i + 1]) + 1)
        W = np.ceil(hi - lo)
        c = w.cube((lo if k > 0 else -lo - W, 13.1, z0), (W, .6, z1 - z0), back, faces={'down': belly}, drop='sides')
        c.drop = set(FACES) - {'up', 'down'}
        c.paint('up', cut)
        c.paint('down', cut)
        t = TH[i]
        A, B_ = np.array([k * XS[i], 13.4, LEAD[i]]), np.array([k * XS[i + 1], 13.4, LEAD[i + 1]])
        bar(w, A + [0, 0, .7], B_ + [0, 0, .7], (0, 1, 0), t, t * .9, back, grow=.5, faces=UND)
        if i < 2:                                                                   # muscle under the skin, thinner towards the tip
            bar(w, A + [0, 0, 5.4 - i], B_ + [-k * i, .1 - .2 * i, 5.4 - i], (0, 1, 0), 7 - 2.4 * i, (2.2, 1.5)[i], back, grow=.2, faces=UND, solid=False)
        if i == 0:
            bar(w, A + [0, 0, 13], B_ + [-k * 2, 0, 11.4], (0, 1, 0), 8, 1.4, back, grow=.2, faces=UND, solid=False)
        par = w
    m.decal(ball((k * 14.6, 15, -4.6), (3.6, 5, 3.4)) & facing((0, 1, 0), .6), ramp=CREAM, bones=['wing_%s1' % s], level=-.05)   # white shoulders of a manta
WAGON = [(12.5, 3.5, 1.1), (15.4, 1.2, .9), (19.6, 5, .9), (17.4, 7, 1.0), (22, .6, .8), (25, -1, .9), (30.4, 3.4, 1.0)]
CROWN = [(12, 6, .9), (15.6, 3.6, 1.1), (18.6, 6.4, .8), (22.2, 2.6, 1.0), (25.8, 5.6, .9), (31.4, 6.6, .8)]
for pts, k, s in ((WAGON, 1, 'r'), (CROWN, -1, 'l')):
    for x, z, r in pts:
        m.decal(ball((k * x, 13.6, z), (r, 3, r)) & facing((0, 1, 0), .6), ramp=CREAM, level=-.02, bones=['wing_%s%d' % (s, i) for i in (1, 2, 3)], space='bone')
for k in (-1, 1):                                                                     # gills
    for i in range(4):
        m.decal(line([(k * 3, 9.8, -8 + i * 2.6), (k * 6, 9.8, -9 + i * 2.6)], .5) & facing((0, -1, 0), .5), ramp=PETROL, level=-.05, bones='body')

# ---------------------------------------------------------------- tail
q = body.chain('tail', 7, (0, 13, 18.4), lambda i: ((3.2, 2.6, 2, 1.6, 1.25, 1, 1)[i], (2.6, 2.2, 1.8, 1.5, 1.25, 1, 1)[i], 5.6), back, axis='z', first=(4, 0, 0), curve=(1.5, 1.5, 0), overlap=.4)
m.spring([b.name for b in q], stiffness=46, damping=6, gravity=.05, drag=.7, max=20, inertia=.8)
fin = body.plane((0, 14.4, 14.6), (0, 5, 7), back, rot=(0, 0, 4))
for f in ('east', 'west'):
    fin.paint(f, lambda t: t.cut(t.v < np.abs(t.bpos[..., 2] - 19.4) * .9 - .5))
rb = m['tail5'].bone('ribbon', (0, 13.4, 43), (0, 0, 0))
rb.cube((-1.2, 12.3, 42.2), (2.4, 2.4, 1.8), wool)
for s, k in (('l', -1), ('r', 1)):
    p = rb.bone('ribbon_' + s, (0, 13.4, 43.4), (6, 26 * k, 14 * k))
    p.plane((0, 11.9, 43.4), (0, 3, 7), mat.wool(WINE, level=.52, ragged=2, flow='z'))
m.spring(['ribbon_l', 'ribbon_r'], stiffness=30, damping=4, gravity=.3, drag=1, max=40)

# ---------------------------------------------------------------- saddle
sad = body.bone('saddle', (0, 17.6, 1))
sad.cube((-6.5, 17.4, -10.5), (13, 1.2, 23), wool, inflate=.15)
FLOWER = """
...........................
....m........c........m....
...mcm..g...cyc...g..mcm...
....m..g.g.cyryc.g.g..m....
..g.g.g...g.cyc.g...g.g.g..
...ggg.....ggcgg.....ggg...
"""
for s, k in (('l', -1), ('r', 1)):
    f = sad.bone('flap_' + s, (k * 6.6, 18.2, 1), (0, 0, k * -23))
    x0 = 6.6 if k > 0 else -13.1
    c = f.cube((x0, 17.7, -10.5), (6.5, .5, 23), wool)
    INKS = {'c': (CREAM, '+0'), 'm': '#d9a441', 'y': '#d9a441', 'r': (WINE, '+1'), 'g': '#9aa86c'}
    rows = [r for r in FLOWER.strip().split('\n')]
    rows = [r[2:25] for r in rows]
    cols = [''.join(r[j] for r in rows) for j in range(23)]                          # turned a quarter: the flowers stand on the hem
    art_ = [c_[::-1] if k > 0 else c_ for c_ in cols]
    c.art('up', '\n'.join(art_), INKS, at=(0, 0))
    p = f.plane((13 if k > 0 else -16, 17.95, -10.5), (3, 0, 23), mat.wool(CREAM, level=.60, ragged=3, flow='x' if k > 0 else '-x'))
    m.spring('flap_' + s, stiffness=80, damping=8, gravity=.1, drag=.6, max=12)
m.decal(band('z', -9.6, -8.6) & facing((0, 1, 0), .4), ramp=ramp('#d9a441', dark=.2, light=.1), bones='saddle')
m.decal(band('z', 10.6, 11.6) & facing((0, 1, 0), .4), ramp=ramp('#d9a441', dark=.2, light=.1), bones='saddle')
for z, n in ((-5.6, 1), (4.4, 2)):
    sad.soft((-4, 18.4, z), (8, 2.4, 7.4), hide_, r=1)
    sad.cube((-3.6, 20, z + 6.2), (7.2, 5.4, 1.4), hide_, rot=(9, 0, 0))
    for k in (-1, 1):
        sad.cube((k * 4 - .7, 20.2, z + 2.4), (1.4, 1.4, 4.6), hide_d, rot=(-8, 0, 0))
    m.socket('seat%d' % n, 'saddle', (0, 20.8, z + 3.2))
# brass rail in front of the first seat, with the bell
for k in (-1, 1):
    sad.limb((k * 3.6, 18.4, -7.4), (k * 3.6, 24, -8.8), (1, 1), brass)
sad.limb((-4.6, 24, -8.8), (4.6, 24, -8.8), (1.2, 1.2), hide_d)
bell = sad.bone('bell', (4.6, 23.6, -9), (0, 0, 0))
bell.cube((3.6, 21.2, -10), (2, 2.2, 2), brass)
bell.cube((3.1, 20, -10.5), (3, 1.4, 3), brass)
bell.cube((4.35, 19.2, -9.25), (.5, 1, .5), hide_d)
m.spring('bell', stiffness=34, damping=2.6, gravity=.8, max=45)
# lamp on a shepherd's crook, left front
sad.limb((-5.6, 18, -8), (-7, 31, -10), (1, 1), brass)
sad.limb((-7, 31, -10), (-6.8, 32.6, -14), (1, 1), brass, grow=.4)
lan = sad.bone('lantern', (-6.8, 32, -14))
lan.cube((-7.3, 30.4, -14.5), (1, 1.6, 1), brass)
lan.cube((-8.8, 29.4, -16), (4, 1, 4), brass, rot=(0, 0, 0))
lan.cube((-8.3, 25.6, -15.5), (3, 3.9, 3), lamp)
lan.cube((-8.8, 24.8, -16), (4, 1, 4), brass)
m.spring('lantern', stiffness=26, damping=2.6, gravity=.7, max=45, inertia=.8)
# luggage and number plate
lug = sad.bone('luggage', (0, 18.4, 14), (0, -5, 2))
lug.cube((-6.5, 17.6, 13.2), (13, 6.4, 4), hide_d)
for x in (-5, 3.6):
    lug.cube((x, 17.4, 13), (1.4, 6.8, 4.4), hide_, inflate=.12)
lug.cylinder((0, 25.4, 15.2), 1.7, 12, mat.wool(ramp('#8b9a6d', dark=.25, light=.14)), axis='x', sides=4)
plate = lug.cube((-7.5, 16.6, 17.4), (15, 7, .6), enamel, rot=(5, 0, -3))
plate.art('south', """
o.............o
.###..#..#.#.#.
..#..#.#.#.#.#.
..#..###..#..#.
..#..#.#.#.#.#.
..#..#.#.#.#.#.
o.............o
""", {'o': '#a8813f', '#': (WINE, '-1')}, at=(0, 0))
# life ring on the right, a stowaway below
ring_ = lug.bone('lifering', (7, 24, 15.2), (0, 0, 8))
for a, mt in (((1, 3, 5, 7), enamel), ((0, 2, 4, 6), wool)):
    ring_.ring((7.6, 20.6, 15.2), 3.4, 1.4, 1.4, mt, axis='x', skip=a)
m.spring('lifering', stiffness=60, damping=5, gravity=.4, max=18)
rem = body.bone('remora', (-3.4, 9.6, 2), (4, 24, 0))
rem.cube((-4.6, 8, .6), (2.4, 1.8, 6), mat.skin(ramp('#8c8f8a', dark=.24, light=.14)), faces=UND)
rem.cube((-4.2, 8.3, 6), (1.6, 1.3, 3), mat.skin(ramp('#8c8f8a', dark=.24, light=.14)))
rem.plane((-3.4, 7.4, 8.4), (0, 3, 2.4), mat.skin(ramp('#8c8f8a', dark=.24, light=.14)))
m.spring('remora', stiffness=40, damping=4, gravity=0, drag=1, max=25)
m.socket('head', 'head', (0, 18, -14))
m.socket('chest', 'body', (0, 13, -6))
m.socket('overhead', 'body', (0, 40, 0))
m.socket('muzzle', 'head', (0, 12, -20))
m.socket('feet', 'root', (0, 0, 0))
m.socket('lamp', 'lantern', (-6.8, 27.5, -14))
m.look('head', .35, .3)
m.floating.update({'root', 'body', 'bell', 'lantern', 'ribbon'})

# ================================================================ animation
W = {k: ['wing_%s%d' % (s, i) for i in (1, 2, 3)] for s, k in (('l', -1), ('r', 1))}


def wings(a, b, c_, x=0.0):
    """Pose helper: angle of the three wing joints, positive = up, x = leading edge up."""
    out = {}
    for k in (-1, 1):
        for n, v in zip(W[k], (a, b, c_)):
            out[n] = (x if n.endswith('1') else 0, 0, v * k)
    return out


def flap(c, T, amps, bias, lag, twist=0.0, phase=0.0):
    for k in (-1, 1):
        for i, n in enumerate(W[k]):
            c.sway(n, 'z', amps[i] * k, T, phase=phase + lag * i, bias=bias[i] * k)
            if twist:
                c.sway(n, 'x', twist, T, phase=phase + lag * i - .25)


def blink(c, *ts):
    for t in ts:
        for s_, k in (('l', 3.5), ('r', 5.4)):
            c.scale('lid_' + s_, [(t, 1, 'linear'), (t + .10, (1, k, 1), 'out_quad'), (t + .18, (1, k, 1), 'linear'), (t + .36, 1, 'in_out_sine')])


# idle: hovers over the stop, wing edges ripple, one look over the shoulder: "anybody else?"
HOVER = (-4, -7, -10)
c = m.clip('idle', 5.0, loop=True)
c.sway('body', 'y', .9, 2.5, phase=.05, channel='pos').sway('body', 'z', 1.2, 5.0).sway('body', 'x', .9, 2.5, phase=.3)
flap(c, 2.5, (4.5, 6.5, 10), HOVER, .15, 1.5, .25)
c.chain(['tail%d' % i for i in range(1, 8)], 'x', 2.2, 2.5, lag=.09, grow=1.08).chain(['tail%d' % i for i in range(1, 8)], 'y', 2.4, 5.0, lag=.07, grow=1.05)
c.rot('head', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.8, (3, 15, 5)), (2.7, (3, 15, 6)), (3.4, (-2, -5, -2)), (4.2, (0, 0, 0))])
for s_, k in (('l', -1), ('r', 1)):
    c.sway('horn_%s1' % s_, 'y', 6 * k, 2.5, phase=.1).sway('horn_%s2' % s_, 'y', 8 * k, 2.5, phase=.2).sway('horn_%s3' % s_, 'y', 10 * k, 2.5, phase=.3)
blink(c, .7, 2.0, 3.3)

# fly: slow wide strokes; the wave starts at the shoulder and leaves over the tip, the body rides it like a boat
c = m.clip('fly', 2.4, loop=True)
c.sway('body', 'y', 2.4, 2.4, phase=.56, channel='pos').sway('body', 'x', 2.6, 2.4, phase=.38, bias=-3).sway('body', 'z', 1.2, 2.4, phase=.1)
flap(c, 2.4, (21, 19, 26), (5, 3, 2), .13, 3.0)
c.sway('head', 'x', 3, 2.4, phase=.72, bias=3)
c.chain(['tail%d' % i for i in range(1, 8)], 'x', 3.0, 2.4, phase=.55, lag=.08, grow=1.06, bias=.6)
for s_, k in (('l', -1), ('r', 1)):
    c.sway('horn_%s1' % s_, 'x', 5, 2.4, phase=.7, bias=7).sway('horn_%s2' % s_, 'y', 8 * k, 2.4, phase=.8, bias=8 * k).sway('horn_%s3' % s_, 'y', 9 * k, 2.4, phase=.9, bias=10 * k)
    c.sway('flap_' + s_, 'z', 17 * k, 2.4, phase=.01, bias=15 * k)
blink(c, 1.5)

# start: sinks a little, both wings go up like a sail, one great stroke and she is gone
TAIL = lambda a: {'tail%d' % i: (a, 0, 0) for i in range(1, 6)}
SNUG = {n: (0, 0, 0) for n in ('flap_l', 'flap_r')}
m.pose('hover', {'body': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'head': (0, 0, 0), **wings(*HOVER), **TAIL(0), **SNUG})
m.pose('load', {'body': dict(rot=(7, 0, 0), pos=(0, -4.4, 1.5)), 'head': (-6, 0, 0), **wings(40, 26, 24, 6), **TAIL(-5), 'flap_l': (0, 0, -47), 'flap_r': (0, 0, 47)})
m.pose('push', {'body': dict(rot=(10, 0, 0), pos=(0, 9, -3)), 'head': (6, 0, 0), **wings(-30, -26, 4, -5), **TAIL(5), **SNUG})
m.pose('away', {'body': dict(rot=(-2, 0, 0), pos=(0, 4, -1)), 'head': (3, 0, 0), **wings(8, -10, -22), **TAIL(2), 'flap_l': (0, 0, -14), 'flap_r': (0, 0, 14)})
c = m.clip('start', 1.3)
c.key(0, 'hover').key(.42, 'load', 'in_out_sine').key(.52, 'load', 'linear', amount=1.05).key(.80, 'push', 'in_out_cubic').key(1.3, 'away', 'in_out_sine')
c.mark('flap', .62)
blink(c, .12)

# land: rears up, brakes with cupped wings, settles over the stop with one soft wave
m.pose('glide', {'body': dict(rot=(-3, 0, 0), pos=(0, 0, 0)), 'head': (3, 0, 0), **wings(5, 3, 2), **TAIL(0), 'flap_l': (0, 0, -13), 'flap_r': (0, 0, 13)})
m.pose('brake', {'body': dict(rot=(19, 0, 0), pos=(0, 5, 3)), 'head': (-12, 0, 0), **wings(26, 12, 22, 10), **TAIL(-7), 'flap_l': (0, 0, -33), 'flap_r': (0, 0, 33)})
m.pose('sink', {'body': dict(rot=(4, 0, 0), pos=(0, -4.6, 0)), 'head': (-4, 0, 0), **wings(9, 14, 24, 2), **TAIL(3), 'flap_l': (0, 0, -16), 'flap_r': (0, 0, 16)})
m.pose('float', {'body': dict(rot=(-1.5, 0, 0), pos=(0, 1.4, 0)), 'head': (1, 0, 0), **wings(-10, -14, -18), **TAIL(-1), **SNUG})
c = m.clip('land', 1.4)
c.key(0, 'glide').key(.38, 'brake', 'out_cubic').key(.56, 'brake', 'linear', amount=1.04).key(.84, 'sink', 'in_out_sine').key(1.12, 'float', 'in_out_sine').key(1.4, 'hover', 'in_out_sine')
c.mark('touch', .84)
blink(c, .86)

# ding: somebody wants to get off. The bell swings, she looks back
c = m.clip('ding', .9)
c.rot('bell', [(0, 0), (.08, (0, 0, 46), 'out_quad'), (.24, (0, 0, -38)), (.40, (0, 0, 28)), (.56, (0, 0, -16)), (.9, 0)])
c.rot('head', [(0, 0), (.3, (6, 16, 6), 'out_back'), (.6, (6, 15, 6)), (.9, 0, 'in_out_sine')])
c.mark('ring', .08)
m.save()
