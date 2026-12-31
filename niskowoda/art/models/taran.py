"""Taran: the bow of the good ship Ola, walking home on its own oars. The figurehead is a ram and takes the job literally.
Somebody still lives in the hold; only the eyes are ever seen."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('taran', stride=3.0, tex=(256, 128))

# ---------------------------------------------------------------- palette: tarred bottom, sea-foam paint, a cream ram with brass horns
TAR = ramp('#6b584b', dark=.20, light=.16, shift=12)
FOAM = ramp('#8fb0a0', dark=.28, light=.14, shift=16, cool=230)
OAK = ramp('#a3825c', dark=.30, light=.14, shift=12)
LIME = ramp('#e2d8bf', dark=.32, light=.09, shift=14, cool=300)
GILT = ramp('#b08f55', dark=.32, light=.18, shift=14)
IRON = metal_ramp('#6d6f76')
RUST = ramp('#8a6246', dark=.2, light=.12, shift=10)
CREAM = ramp('#ecdfc4', dark=.26, light=.07)
DARK = ramp('#3a3034', n=4, dark=.12, light=.10)
WEED = ramp('#7f9440', dark=.24, light=.18, shift=24)
INK = '#241f2b'
RAG = ramp(['#8b8b8b', '#a4a4a4', '#bababa', '#cfcfcf', '#e0e0e0', '#efefef'])        # plain grey on purpose: code tints it


def flaked(under, share):
    """Old paint: patches where the wood shows, with a dark lower lip so the paint has thickness."""
    def fn(t):
        n = t.noise(4.5, 2.6, 6, salt=11) + .35 * (t.border == 0)
        k = n > np.interp(share, [0, .1, .25, .5], [1.2, .85, .55, .1])
        t.set(k, ramp=under, add=-.08)
        up = np.zeros_like(k)
        up[1:] = k[1:] & ~k[:-1]
        t.add(up, -.16)
    return fn


def planked(under, share, every=4.5):
    chips = flaked(under, share) if share else lambda t: None

    def fn(t):
        chips(t)
        if t.side and t.w > 6:
            r = t.v % every
            t.add((r < 1) & (t.v > 0), -.2)
            t.add((r >= 1) & (r < 2), .09)
    return fn


tar = mat.wood(TAR, plank=4, knots=0, detail=.5, axis='z', level=.6)
foam = mat.custom(FOAM, level=.58, fn=planked(OAK, .16))
foam_clean = mat.custom(FOAM, level=.60, fn=planked(OAK, 0), detail=.6)
oak = mat.wood(OAK, plank=0, knots=0, detail=.6, level=.5)
deck = mat.wood(OAK, plank=4, knots=0, detail=.6, axis='z', level=.5)
lime = mat.custom(LIME, level=.66, fn=flaked(OAK, .12))
lime_clean = mat.shell(LIME, gloss=0, level=.66, detail=.6)
iron = mat.iron(IRON, shine=.4, hammered=.5, patina=RUST, patina_share=.16)
iron_clean = mat.iron(IRON, shine=.4, hammered=.3)
gloom = mat.plain(DARK, level=.35)
rope = mat.rope('#b89a68')
rag = mat.cloth(RAG, folds=.8, weave=0, level=.66)
torn = mat.cloth(RAG, folds=.6, weave=0, level=.66, ragged=3)
barn = mat.bone('#d9d0ba')
kelp = mat.kelp(WEED, wavy=True)


def ridges(t):
    a, b, end = t.grain('y')
    t.add(a % 3 == 0, -.22)
    t.add(a % 3 == 1, .08)
    flaked(GILT.tweak(dl=-.10), .10)(t)


horn = mat.custom(GILT, level=.56, fn=ridges)

root = m.bone('root')
hull = root.bone('hull', (0, 16, 4), (3, 0, 2))

# ---------------------------------------------------------------- the hull: two strakes a side, aft and fore, and a dark hold
hull.cube((-5, 13, -7), (10, 10, 22), gloom)
hull.cube((-8.8, 22.3, -5.4), (17.6, 1.4, 20.4), deck)
hull.cube((-4, 22.2, -12), (8, 1.4, 7), deck)
hull.cube((-2, 8.6, -12), (4, 3, 31), oak)
NAME = """
###.#..###
#.#.#..#.#
#.#.#..###
#.#.#..#.#
###.##.#.#
"""
for s, k in (('l', -1), ('r', 1)):
    hull.cube((6 * k - .8, 9.5, -6.4), (1.6, 9.4, 25.4 if k < 0 else 23), tar, rot=(0, 0, -36 * k))
    hull.cube((9.3 * k - .8, 15.6, -6.6), (1.6, 9, 24 if k < 0 else 26), foam, rot=(0, 0, -7 * k))
    hull.cube((4.6 * k - .8, 9.6, -17), (1.6, 9.4, 13), tar, rot=(0, 33 * k, -24 * k))
    bow = hull.cube((5.4 * k - .8, 15.6, -18), (1.6, 9.4, 15), foam_clean, rot=(0, 36 * k, -4 * k))
    bow.art('west' if k < 0 else 'east', NAME, {'#': (TAR, 1)}, at=(3 if k < 0 else 2, 1))
    hull.cube((9.6 * k - 1.2, 24.2, -7), (2.4, 1.4, 25), lime, rot=(0, 0, -7 * k))
    hull.cube((5.5 * k - 1.2, 24.6, -18), (2.4, 1.4, 14.6), lime, rot=(0, 36 * k, 0))
# the frames of the lost half, still reaching for it
for x, y, h, z, rx, rz in ((-9.4, 15, 15, 15.6, -8, 8), (9.4, 14, 12, 16.4, -14, -10), (-4.6, 9.5, 8, 18, -30, 30), (4.8, 9.5, 7, 18, -34, -32)):
    hull.cube((x - 1, y, z), (2, h, 2), oak, rot=(rx, 0, rz))
eyes = hull.bone('oczy', (-1.6, 17.5, 15))
for x, r in ((-4.2, 4), (.8, 3)):
    eyes.cube((x - r / 2, 17.5 - r / 2, 14.6), (r, r, 1), mat.plain(ramp('#f5e6bd', dark=.2, light=.04), level=.72, detail=0)).art('south', '.oK.\n.KK.' if r == 4 else 'oK.\nKK.', {'K': INK, 'o': '#6a6470'}, at=(0, 1))

# ---------------------------------------------------------------- stem and the carved neck
hull.limb((0, 26, -16.5), (0, 9.5, -12), (3.4, 4), oak, grow=1)
hull.limb((0, 20, -17.5), (0, 11, -15.4), (4, 3), iron, grow=.5)
neck = hull.bone('neck', (0, 22, -13), (-22, 0, 0))
neck.cube((-4, 18, -17), (8, 14, 8), lime)
neck.cube((-3, 19, -18.4), (6, 9, 3), lime_clean, rot=(8, 0, 0))
neck.cube((-3.4, 26, -11), (6.8, 6, 4), lime, rot=(-10, 0, 0))

# ---------------------------------------------------------------- the ram
head = neck.bone('head', (0, 30, -13), (30, 4, -4))
head.cube((-4.5, 27.5, -21), (9, 9, 10), lime)
head.cube((-3.6, 26, -27.5), (7.2, 7, 8), lime, rot=(-6, 0, 0))
head.cube((-2.9, 28.6, -28.6), (5.8, 3, 2), mat.shell('#6b5a55', gloss=.4, level=.5), rot=(-6, 0, 0)).art('north', """
......
n.dd.n
.d..d.
""", {'n': INK, 'd': '-1'}, at=('center', 0))
jaw = head.bone('jaw', (0, 27, -19), (0, 0, 0))
jaw.cube((-2.6, 24.4, -26.5), (5.2, 2.4, 8), lime_clean)
head.cube((-3.8, 32.4, -22.6), (7.6, 6.2, 2), mat.iron(IRON, shine=.4, hammered=0, level=.5), rot=(22, 0, 0)).art('north', """
o......o
.....d..
..dd....
...d..h.
......h.
o......o
""", {'o': (RUST, 4), 'd': '-1', 'h': '+1'}, at=(0, 0))
head.cube((-3.4, 36, -19), (6.8, 1.6, 6), iron_clean, rot=(-4, 0, 0))
for s, k in (('l', -1), ('r', 1)):
    e = head.bone('oko_' + s, (4.4 * k, 32, -19.6), (0, -12 * k, 0))
    q = e.cube((4.6 * k - .8, 30.4, -22), (1.6, 4, 4.4), mat.plain(CREAM, level=.75, detail=0))
    q.art('east' if k > 0 else 'west', """
    ....
    .KK.
    .KK.
    .d..
    """, {'K': INK, 'd': '#5d6a68'}, at=(0, 0), flip=k < 0)
    q.art('north', '.\nK\nK\n.', {'K': INK}, at=(0 if k > 0 else 1, 0))
    l = e.bone('powieka_' + s, (4.4 * k, 34.4, -19.6), (0, 0, -14 * k))
    l.cube((4.7 * k - 1.2, 33.4, -22.5), (2.4, 1.4, 5.4), lime_clean)
    ear = head.bone('ucho_' + s, (4.4 * k, 34, -13.5), (0, 0, 0))
    ear.limb((4.2 * k, 33.6, -13.4), (10 * k, 29.6, -13.6), (1.4, 3.4), lime_clean, grow=.3)
    P = [(3.6, 36, -17.6), (6.8, 39.6, -14), (9.6, 38.4, -8.8), (11.2, 33.4, -6.8), (12.2, 28.6, -9.6), (12.8, 27.8, -14.6), (13.2, 30.6, -18.4)]
    T = [5.6, 5.4, 5, 4.2, 3.4, 2.2]
    for a, b, t in zip(P, P[1:], T):
        head.limb((a[0] * k, a[1], a[2]), (b[0] * k, b[1], b[2]), t, horn, grow=.7)

# ---------------------------------------------------------------- six oars for legs
for i, z in enumerate((-3.6, 5, 13.5)):
    n = 'wioslo_l%d' % (i + 1)
    zf = z + (-1.5, 0, 2)[i]
    a = hull.bone(n, (-9.6, 18.5, z))
    a.limb((-8.4, 20.6, z), (-15.6, 9.2, zf), 2.6, oak, grow=.5)
    b = a.bone('pioro_l%d' % (i + 1), (-15.4, 9.6, zf))
    b.limb((-15.3, 10, zf), (-16.8, 1, zf), (1.8, 6), mat.wood(OAK, plank=0, knots=0, detail=.6, level=.56), grow=1)
    m.foot(b.bone('koniec_l%d' % (i + 1), (-16.8, 1, zf)), (-16.8, 0, zf))
    m.mirror(n)
m.decal(band('y', 6.4, 8.2), ramp=IRON, bones=['pioro_%s%d' % (s, i) for s in 'lr' for i in (1, 2, 3)])
m.decal(below(2.4, rough=1), ramp=CREAM, level=-.05, bones=['pioro_%s%d' % (s, i) for s in 'lr' for i in (1, 2, 3)])

# ---------------------------------------------------------------- mast stump with a flag, anchor for a tail, passengers
hull.cube((-1.5, 23, 3), (3, 13, 3), oak, rot=(-6, 0, -5))
hull.cube((-2, 23.4, 2.5), (4, 2.4, 4), rope, rot=(-6, 0, -5))
f2 = hull.bone('team_cloth_2', (1, 35, 5.4))
f2.plane((1, 28, 5.6), (0, 7, 11), mat.cloth(RAG, folds=0, weave=0, level=.68, flow='z', ragged=3), rot=(0, 14, 0), pivot=(1, 35, 5.4))
m.spring('team_cloth_2', stiffness=46, damping=5, gravity=.2, drag=1, max=50)
tc = neck.bone('team_cloth', (0, 25, -12))
tc.cube((-4.8, 22.6, -18), (9.6, 3.4, 11), rag, rot=(-7, 0, 3))
tc.cube((3.7, 21, -15.6), (1.2, 4, 3.6), torn, rot=(0, 0, 8))
tc.cube((-4.9, 21, -15), (1.2, 4, 3.6), torn, rot=(0, 0, -7))
m.spring('team_cloth', stiffness=120, damping=9, gravity=0, drag=.4, max=8)
line_ = hull.chain('lina', 3, (6, 21.6, 16.4), (1.4, 1.4, 4), rope, axis='z', first=(35, 8, 0), curve=(13, 0, 0), overlap=.4,
                   spring=dict(stiffness=70, damping=6, gravity=.5, drag=.5, max=50))
an = line_[-1].bone('kotwica', (6, 21.6, 28.4), (0, 0, 0))
an.cube((5.2, 20.8, 28), (1.6, 1.6, 8.4), iron)
an.cube((3, 20.9, 29.4), (6, 1.4, 1.4), iron_clean)
an.cube((2.2, 20.7, 34.6), (7.6, 1.8, 1.8), iron)
an.cube((1.6, 20.8, 31.8), (1.8, 1.6, 3.4), iron_clean, rot=(0, -14, 0))
an.cube((8.6, 20.8, 31.8), (1.8, 1.6, 3.4), iron_clean, rot=(0, 14, 0))
m.spring('kotwica', stiffness=60, damping=6, gravity=.6, drag=.3, max=45)
for p, r in (((-10.6, 13.6, 4), 2.6), ((9.4, 13, -3), 2.2)):
    hull.cube((p[0] - r / 2, p[1], p[2]), (r, r, r), barn, rot=(0, 25, 12))
m.floating.add('lina1')
hull.plane((11.2, 12, 3), (0, 12, 4), kelp, rot=(0, 0, 4))

m.decal(ball((0, 26.6, -16.5), (4, 3.4, 4)), ramp=LIME, level=.1, bones=['hull'], space='bone')
m.look('head', .5, .4)
m.look('neck', .2, .1)
m.socket('head', 'head', (0, 33, -18))
m.socket('chest', 'hull', (0, 18, 0))
m.socket('overhead', 'root', (0, 45, 0))
m.socket('muzzle', 'head', (0, 36, -23))
m.socket('feet', 'root', (0, 0, 0))

# ================================================================ animation
LEGS = [(q, i) for i in (1, 2, 3) for q in 'lr']


def chain_of(q, i):
    return ['wioslo_%s%d' % (q, i), 'pioro_%s%d' % (q, i), 'koniec_%s%d' % (q, i)]


def legs(c, mode='plant', which=LEGS, **kw):
    for q, i in which:
        k = -1 if q == 'l' else 1
        getattr(c, mode)(chain_of(q, i), axes=['xz', 'z'], bend=[(0, 0, 6 * k), (0, 0, -10 * k)], **kw)


def chew(c, t, n=3, d=.34):
    """Goats grind sideways."""
    for i in range(n):
        a = t + i * d
        c.rot('jaw', [(a, (0, 0, 0)), (a + d * .3, (-9, -7, 0), 'out_sine'), (a + d * .65, (-5, 8, 0), 'in_out_sine'), (a + d, (0, 0, 0), 'in_sine')])


def lids(c, *keys):
    for s_, k in (('l', 1), ('r', -1)):
        c.scale('powieka_' + s_, [(t, (1, v, 1), e) for t, v, e in keys])


def peep(c, *ts):
    """The lodger in the hold blinks."""
    for t in ts:
        c.scale('oczy', [(t, 1, 'linear'), (t + .05, (1, .12, 1), 'linear'), (t + .10, (1, .12, 1), 'linear'), (t + .16, 1, 'linear')])


# idle: rides an ocean that is not there any more, chews, remembers something, forgets it
c = m.clip('idle', 5.2, loop=True)
c.sway('hull', 'y', .7, 2.6, channel='pos').sway('hull', 'z', 2.2, 5.2, phase=.1).sway('hull', 'x', 1.6, 2.6, phase=.3)
c.sway('neck', 'x', 2.5, 2.6, phase=.45).sway('neck', 'z', -1.6, 5.2, phase=.2)
c.key(0, {'head': (0, 0, 0)}).key(2.2, {'head': (-3, 0, 2)}).key(2.65, {'head': (12, 24, -7)}, 'out_back').key(3.7, {'head': (12, 27, -8)}).key(4.4, {'head': (-6, -3, 3)}, 'in_out_sine')
chew(c, .3, 4)
chew(c, 4.3, 2)
for s_, k in (('l', -1), ('r', 1)):
    c.rot('ucho_' + s_, [(0, (0, 0, 0)), (2.5, (0, 0, 0)), (2.62, (0, 0, 26 * k), 'out_quad'), (2.8, (0, 0, -8 * k)), (2.95, (0, 0, 16 * k) if k > 0 else (0, 0, 0)), (3.2, (0, 0, 0))])
lids(c, (1.7, 1, 'linear'), (1.78, 3.2, 'out_quad'), (1.86, 3.2, 'linear'), (2.0, 1, 'in_out_sine'), (2.6, 1, 'linear'), (2.7, .5, 'out_quad'), (3.7, .5, 'linear'), (3.8, 3.2, 'out_quad'), (3.95, 3.2, 'linear'), (4.2, 1, 'in_out_sine'))
c.rot('oczy', [(0, (0, 0, 0))]).pos('oczy', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.12, (2.6, 0, 0), 'out_quad'), (2.9, (2.6, 0, 0)), (3.0, (-.6, 1, 0), 'out_quad'), (4.6, (-.6, 1, 0)), (4.75, (0, 0, 0), 'out_quad')])
peep(c, .9, 1.9, 2.15, 4.0)
legs(c)

# run: six oars in a wave, the hull wallows behind them
c = m.clip('run', .75, loop=True)
c.sway('hull', 'y', .9, .375, bias=-3, channel='pos').sway('hull', 'z', 4.2, .75, phase=.1).sway('hull', 'x', 3, .375, phase=.2, bias=-1).sway('hull', 'y', 3, .75, phase=.35)
c.sway('hull', 'z', 1.0, .375, phase=.6, channel='pos')
c.sway('neck', 'x', 7, .375, phase=.42, bias=-5).sway('neck', 'z', -3.4, .75, phase=.25).sway('head', 'x', 5, .375, phase=.62, bias=3).sway('head', 'y', -3, .75, phase=.4)
c.sway('jaw', 'x', 4, .375, phase=.2, bias=-4).sway('ucho_l', 'z', 13, .375, phase=.3).sway('ucho_r', 'z', -13, .375, phase=.3).sway('oczy', 'y', .7, .375, phase=.5, channel='pos')
for (q, i), ph in {('l', 1): 0, ('l', 2): .67, ('l', 3): .34, ('r', 1): .5, ('r', 2): .17, ('r', 3): .84}.items():
    legs(c, 'step', [(q, i)], phase=ph, duty=.35, lift=5.5, toe=0)

REST = {'hull': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'neck': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'head': (0, 0, 0), 'jaw': (0, 0, 0), 'ucho_l': (0, 0, 0), 'ucho_r': (0, 0, 0)}
m.pose('home', REST)

# attack: leans back until the timbers creak, thinks about it, then the whole ship arrives at once
m.pose('haul', {'hull': dict(rot=(9, 0, -3), pos=(0, -1.6, 7.6)), 'neck': dict(rot=(30, 4, 0), pos=(0, .5, 1)), 'head': (14, 0, 6), 'jaw': (-6, 0, 0), 'ucho_l': (0, 0, 24), 'ucho_r': (0, 0, -24)})
m.pose('ram', {'hull': dict(rot=(-9, 0, 2), pos=(0, -1.8, -8.6)), 'neck': dict(rot=(-34, -3, 0), pos=(0, 0, -3.4)), 'head': (-18, 0, -4), 'jaw': (0, 0, 0), 'ucho_l': (0, 0, -34), 'ucho_r': (0, 0, 34)})
m.pose('ring', {'hull': dict(rot=(1, 0, -2), pos=(0, -.8, -2.6)), 'neck': dict(rot=(-12, 5, 0), pos=(0, 0, 0)), 'head': (6, -10, 10), 'jaw': (-20, 0, 0), 'ucho_l': (0, 0, 10), 'ucho_r': (0, 0, -10)})
c = m.clip('attack', 1.5)
c.key(0, 'home').key(.40, 'haul', 'out_cubic').key(.60, 'haul', 'linear', amount=1.10).key(.70, 'ram', 'in_quart').key(.78, 'ram', 'linear', amount=.97).key(1.02, 'ring', 'out_quad').key(1.5, 'home', 'in_out_sine')
c.shake('neck', (5, 0, 5), freq=14, start=.70, end=1.1).shake('head', (0, 9, 9), freq=9, start=.74, end=1.4).shake('hull', (1.6, 0, 1.4), freq=17, start=.42, end=.62)
lids(c, (0, 1, 'linear'), (.45, .7, 'out_quad'), (.62, .7, 'linear'), (.68, 3.2, 'linear'), (.92, 3.2, 'linear'), (1.1, 1.8, 'out_quad'), (1.5, 1, 'in_out_sine'))
peep(c, .72, .95)
legs(c)
c.mark('windup', .10).mark('hit', .70)

# attack_2: rears up on the back oars and drops the anchor end of the argument
m.pose('rear', {'hull': dict(rot=(23, 0, 3), pos=(0, 2.4, 4)), 'neck': dict(rot=(22, -6, 0), pos=(0, 0, 0)), 'head': (-14, 0, -8), 'jaw': (-22, 0, 0), 'ucho_l': (0, 0, 28), 'ucho_r': (0, 0, -28)})
m.pose('drop', {'hull': dict(rot=(-9, 0, -2), pos=(0, -3.4, -4.6)), 'neck': dict(rot=(-34, 4, 0), pos=(0, -1, 0)), 'head': (-22, 0, 5), 'jaw': (0, 0, 0), 'ucho_l': (0, 0, -30), 'ucho_r': (0, 0, 30)})
c = m.clip('attack_2', 1.5)
c.key(0, 'home').key(.14, {'hull': dict(rot=(-5, 0, 0), pos=(0, -2, -1)), 'neck': (-14, 0, 0)}, 'out_quad').key(.44, 'rear', 'out_cubic').key(.58, 'rear', 'linear', amount=1.06).key(.70, 'drop', 'in_cubic')
c.key(.80, 'drop', 'out_quad', amount=.9).key(1.5, 'home', 'in_out_sine')
c.shake('hull', (2, 0, 2.4), freq=12, start=.70, end=1.15).shake('head', (6, 0, 7), freq=10, start=.72, end=1.25)
lids(c, (0, 1, 'linear'), (.4, .5, 'out_quad'), (.62, .5, 'linear'), (.70, 3.2, 'linear'), (.85, 3.2, 'linear'), (1.05, 1, 'in_out_sine'))
peep(c, .2, .74)
legs(c, which=LEGS[2:])
legs(c, 'step', LEGS[:2], phase=.70 / 1.5, duty=1 - .52 / 1.5, stride=0, lift=13, toe=0)
c.mark('windup', .14).mark('hit', .70)

# hit: a ship this size only notices with the head
c = m.clip('hit', .40)
c.key(0, 'home').key(.07, {'hull': dict(rot=(2.4, 0, -3.4), pos=(0, -.8, 1.6)), 'neck': (14, 0, -7), 'head': (-10, 14, 10), 'jaw': (-14, 0, 0), 'ucho_l': (0, 0, 26), 'ucho_r': (0, 0, -26)}, 'out_quart').key(.40, 'home', 'out_back')
lids(c, (0, 1, 'linear'), (.05, 3.2, 'linear'), (.2, 3.2, 'linear'), (.34, 1, 'in_out_sine'))
peep(c, .04)
legs(c)

# death: all oars out at once, belly down, a last slow list to port; the lodger closes its eyes
c = m.clip('death', 1.15)
WRECK = {'hull': dict(rot=(-4, 0, 13), pos=(0, -8.2, -1)), 'neck': dict(rot=(-44, 8, 0), pos=(0, -2.5, 0)), 'head': (10, -12, 24), 'jaw': (-24, 0, 6), 'ucho_l': (0, 0, -20), 'ucho_r': (0, 0, 30)}
SPLAY = {('l', 1): (-30, -26, 26), ('l', 2): (-38, -20, -4), ('l', 3): (-26, -34, -30), ('r', 1): (14, 34, 34), ('r', 2): (26, 26, 0), ('r', 3): (18, 36, -22)}
for (q, i), (a, b, y) in SPLAY.items():
    k = -1 if q == 'l' else 1
    WRECK['wioslo_%s%d' % (q, i)] = (0, y * k * -1, a)
    WRECK['pioro_%s%d' % (q, i)] = (0, 0, b)
    REST['wioslo_%s%d' % (q, i)] = (0, 0, 0)
    REST['pioro_%s%d' % (q, i)] = (0, 0, 0)
m.pose('home6', REST)
m.pose('wreck', WRECK)
c.key(0, 'home6').key(.14, {'hull': dict(rot=(8, 0, -5), pos=(0, 1.4, 2)), 'neck': dict(rot=(26, 0, 0), pos=(0, 0, 0)), 'head': (18, 0, -10), 'jaw': (-30, 0, 0)}, 'out_cubic')
c.key(.46, 'wreck', 'in_quad').key(.56, {'hull': dict(rot=(-2, 0, 9), pos=(0, -6.6, -1)), 'neck': dict(rot=(-26, 8, 0), pos=(0, -2, 0)), 'head': (0, -8, 10)}, 'out_quad')
c.key(.70, {'hull': WRECK['hull'], 'neck': WRECK['neck'], 'head': WRECK['head']}, 'in_quad')
c.shake('hull', (0, 0, 1.6), freq=8, start=.70, end=1.15).shake('head', (0, 0, 5), freq=7, start=.72, end=1.1)
lids(c, (0, 1, 'linear'), (.10, .5, 'linear'), (.62, 1, 'linear'), (1.05, 3.2, 'in_out_sine'))
c.scale('oczy', [(0, 1), (.5, 1, 'linear'), (.55, (1, .12, 1), 'linear'), (.62, 1, 'linear'), (.85, 1, 'linear'), (1.05, (1, .5, 1), 'in_out_sine'), (1.12, (1, .02, 1), 'linear')])
c.mark('thud', .46).mark('thud', .70)

# spawn: two horns surface like a wreck at low tide, then the rest is heaved out
c = m.clip('spawn', 1.2)
c.pos('root', [(0, (0, -50, 0)), (.22, (0, -31, 0), 'out_cubic'), (.42, (0, -29, 0)), (.50, (0, -31, 0), 'in_out_sine'), (.84, (0, 5, 0), 'out_cubic'), (1.0, (0, 0, 0), 'in_quad'), (1.2, (0, 0, 0))])
c.shake('root', (0, 0, 4), freq=8, start=0, end=.45)
c.key(0, 'home').key(.45, {'neck': (18, 0, 0), 'head': (16, 0, 0)}).key(.84, {'hull': (10, 0, 0), 'neck': (24, 0, 0), 'head': (10, 0, 0), 'jaw': (-24, 0, 0)}, 'out_quad')
c.key(1.02, {'hull': dict(rot=(-5, 0, 0), pos=(0, -2.6, 0)), 'neck': (-20, 0, 0), 'head': (-12, 0, 0), 'jaw': (0, 0, 0)}, 'in_quad').key(1.2, 'home', 'out_back')
for q, i in LEGS:
    k = -1 if q == 'l' else 1
    c.rot('wioslo_%s%d' % (q, i), [(0, (0, 0, -22 * k)), (.5, (0, 0, -22 * k)), (.84, (0, 0, 16 * k), 'out_quad'), (.98, (0, 0, 0), 'in_quad'), (1.03, (0, 0, 10 * k), 'out_quad'), (1.2, (0, 0, 0))])
lids(c, (0, 3.2, 'linear'), (.24, 3.2, 'linear'), (.34, 1, 'out_quad'), (1.2, 1, 'linear'))
c.mark('peek', .22).mark('land', 1.0)
m.save()
