"""Procarz: a prawn living under an umbrella somebody lost on the pier. It slings wet pebbles with a braid of seaweed.
The umbrella is its house, its coat and, when things go wrong, its enemy: it turns inside out."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *

m = Model('procarz', stride=1.7)

# ---------------------------------------------------------------- palette: bottle-green oilcloth, sandy prawn, pale wood
OIL = ramp('#33695a', dark=.20, light=.20, shift=18, cool=250)
LINING = ramp('#6f9a80', dark=.24, light=.14, shift=16, cool=230)
STRIPE = ramp('#d8cba8', dark=.24, light=.08)
PRAWN = ramp('#e2c4a4', dark=.32, light=.10, shift=16, cool=330)
VEIN = ramp('#b48e6b', dark=.22, light=.12, shift=12, cool=330)
GUM = ramp('#5d5a55', dark=.2, light=.2, shift=12)
WOOD = ramp('#b58a5a', dark=.28, light=.14, shift=12)
WEED = ramp('#7f9440', dark=.24, light=.18, shift=24)
INK = '#241f2b'
RAG = ramp(['#8b8b8b', '#a4a4a4', '#bababa', '#cfcfcf', '#e0e0e0', '#efefef'])        # plain grey on purpose: code tints it

shell = mat.shell(PRAWN, gloss=.2, level=.62, detail=.2, contact=.6)
cane = mat.wood(WOOD, plank=0, knots=0, detail=.2, level=.56, axis='y')
wire = mat.iron('#7b8083', shine=.4, hammered=0, level=.55)
eye = mat.plain(ramp('#f5e6bd', dark=.2, light=.04), level=.72, detail=0)
weed = mat.kelp(WEED, wet=0, rib=False, detail=.5)
pebble = mat.stone('#8d9595', size=3, cracks=0, level=.5, detail=.5)
rag = mat.cloth(RAG, folds=.8, weave=0, level=.66)
torn = mat.cloth(RAG, folds=0, weave=0, level=.68, flow='z', ragged=2)

root = m.bone('root')
body = root.bone('body', (0, 7, 0), (-5, 0, 0))


# ---------------------------------------------------------------- the prawn
def rings(t):
    t.set((np.floor(t.bpos[..., 1]) % 3 == 0), ramp=VEIN, add=.02)


body.cube((-1.8, 6, -1.6), (3.6, 7, 3.6), mat.custom(PRAWN, fn=rings, level=.55))
head = body.bone('head', (0, 12.5, 0), (4, 6, -3))
head.cube((-2.4, 11.5, -4.2), (4.8, 4.6, 5.4), shell).art('north', '''
.mmm.
m...m
''', {'m': (VEIN, 0)}, at=(0, 2))
head.cube((-.8, 15.2, -8), (1.6, 1.4, 5), mat.shell(VEIN, gloss=0, level=.55), rot=(9, 0, 0))          # the rostrum, a nose of sorts
m.decal(band('y', 11, 12.4), ramp=VEIN, bones='head', space='bone', mats=[shell])
for s, k, r in (('l', -1, 4), ('r', 1, 3)):
    e = head.bone('eye_' + s, (2.2 * k, 14.4, -3.4), (0, -20 * k, 9 * k))
    q = e.box((3 * k, 14 + r / 2, -4.4), (r, r, 3), eye)
    q.art('north', """
    ....
    ..oK
    ..KK
    ....
    """ if k < 0 else """
    ...
    oK.
    KK.
    """, {'K': INK, 'o': '#6a6470'}, at=(0, 0))
    q.paint('all', lambda t: t.set(t.bpos[..., 2] > -4.4, ramp=PRAWN, add=-.08, lock=True))         # a socket for the white ball
    w = head.chain('wasik_%s' % s, 2, (1.2 * k, 12.4, -4), lambda i: (.6, .6, 6.5), mat.shell(VEIN, gloss=0, level=.6), axis='-z',
                   first=(38, -34 * k, 0), curve=(-46, -14 * k, 0), spring=dict(stiffness=70, damping=5, gravity=.1, drag=1, max=40))

# ---------------------------------------------------------------- the umbrella: six panels, each hinged at the top
top = body.bone('parasol', (0, 20.5, .6), (-3, 0, 5))
top.cube((-1.5, 19.6, -.9), (3, 2, 3), mat.cloth(OIL, folds=0, weave=0, level=.6))
top.cube((-.5, 21, .1), (1, 5, 1), wire)
top.cube((-.5, 11, 1.3), (1, 9, 1), cane)
OPEN = [47, 45, 27, 22, 26, 49]


def panel(i, upper):
    def fn(t):
        front = t.face == 'north'
        if t.face == 'south':
            t.set(t.u > -1, ramp=LINING, add=.04)
            t.add((t.u == t.w - 1), .16)
        elif front:
            t.add(t.u == 0, .17)                                             # the rib under the cloth
            t.add(t.u == 1, -.08)
        if upper:
            return
        n = t.h
        if front or t.face == 'south':
            t.set(t.v == n - 3, ramp=STRIPE, add=.05, lock=True)
            mid = (t.u > 0) & (t.u < t.w - 1)
            t.cut(mid & (t.v == n - 1))                                      # scalloped hem, the rib tips stick out
            t.set(~mid & (t.v == n - 1), ramp=STRIPE, lock=True)
        elif t.side:
            t.cut(t.v >= n - 1)
        if front and i == 3:                                                 # somebody cared once: a mended patch
            q = ramp('#b7a07a', shift=10)
            p = (t.u >= 1) & (t.u <= 3) & (t.v >= 0) & (t.v <= 2)
            t.set(p, ramp=q, level=.62, lock=True)
            t.set(p & (t.u == 2) & (t.v == 1), ramp=q, level=.35, lock=True)
        if i == 4 and (front or t.face == 'south'):
            x = t.u if front else t.w - 1 - t.u
            t.cut((x == 3) & (t.v > 3) | (x == 4) & (t.v > 5))
    return fn


oil = mat.cloth(OIL, folds=0, weave=0, level=.60, detail=.3, contact=.6)
for i, a in enumerate(OPEN):
    p = top.bone('dach%d' % (i + 1), (0, 20.5, .6), (a, 60 * i, 0))
    p.cube((-1.6, 15.2, -.6), (3.2, 5.6, .8), oil).paint('all', panel(i, True))
    if i == 0:                                                               # the front one is turned up like the brim of a sou'wester
        p = p.bone('daszek', (0, 15.6, -.4), (112, 0, 0))
        p.cube((-3, 10.4, -.9), (6, 5.4, .8), oil, drop='down').paint('all', panel(i, False))
    else:
        p.cube((-3, 8.8, -.9), (6, 7, .8), oil, drop='down').paint('all', panel(i, False))

# the handle hangs out behind like a tail
h = body.bone('raczka', (0, 12, 2.4), (-9, 0, 0))
h.cube((-.6, 3.2, 1.8), (1.2, 9, 1.2), cane)
h.cube((-.6, 2, 2.2), (1.2, 1.4, 3.4), cane)
h.cube((-.6, 3, 4.8), (1.2, 2, 1.2), cane)

# ---------------------------------------------------------------- arms and the sling
a = body.bone('arm_r', (1.8, 10.8, -.5))
a.limb((1.6, 10.8, -.5), (6.4, 9, -1.4), 1.2, shell, grow=.3)
f = a.bone('fore_r', (6.4, 9, -1.4))
f.limb((6.4, 9, -1.4), (8.6, 13, -4), 1.2, shell, grow=.4)
wr = f.bone('wir', (8.6, 13, -4))                                        # swivel: clips keep it upright while the sling spins
s1 = wr.bone('proca1', (8.6, 13, -4))
s1.cube((8.1, 9.6, -4.4), (1, 3.8, .8), weed)
s2 = s1.bone('proca2', (8.6, 9.8, -4))
s2.cube((8.1, 6.2, -4.4), (1, 3.8, .8), weed)
s3 = s2.bone('proca3', (8.6, 6.6, -4))
s3.cube((7.1, 3.2, -5.5), (3, 1.4, 3), weed)
s3.cube((8.1, 4.4, -5.4), (1, 2.6, .6), weed)
pb = s3.bone('kamien', (8.6, 4.6, -4))
pb.cube((7.5, 4, -5), (2.2, 2.2, 2.2), pebble, rot=(8, 24, 0))
m.spring(['proca1', 'proca2', 'proca3'], stiffness=110, damping=8, gravity=.4, drag=.8, max=32)
a = body.bone('arm_l', (-1.8, 10.8, -.5))
a.limb((-1.6, 10.8, -.5), (-5, 8, -2), 1.2, shell, grow=.3)
f = a.bone('fore_l', (-5, 8, -2))
f.limb((-5, 8, -2), (-2.6, 10.2, -5.6), 1.2, shell, grow=.4)

# ---------------------------------------------------------------- legs: long, thin, embarrassed
for s, k in (('l', -1), ('r', 1)):
    t = body.bone('thigh_' + s, (1.3 * k, 7, 0))
    t.limb((1.3 * k, 7, 0), (2.4 * k, 4, -1.6), 1.3, shell, grow=.4)
    q = t.bone('shin_' + s, (2.4 * k, 4, -1.6))
    q.limb((2.4 * k, 4, -1.6), (2.1 * k, .8, .2), 1.1, shell, grow=.3)
    b = q.bone('foot_' + s, (2.1 * k, .8, .2))
    b.cube((2.1 * k - 1.2, 0, -3), (2.4, 1.3, 4.4), mat.rubber(GUM, level=.52))
    m.foot(b, (2.1 * k, 0, 0))

for q, bs in (((6.4, 9, -1.4), ['arm_r', 'fore_r']), ((-5, 8, -2), ['arm_l', 'fore_l']), ((2.4, 4, -1.6), ['thigh_r', 'shin_r']), ((-2.4, 4, -1.6), ['thigh_l', 'shin_l'])):
    m.decal(ball(q, 1.5), ramp=VEIN, bones=bs, space='bone')                 # knees and elbows of a very old prawn

# ---------------------------------------------------------------- team rag on the ferrule
tc = top.bone('team_cloth', (0, 22.4, .6))
tc.cube((-1.7, 21, -1.1), (3.4, 2.2, 3.4), rag, rot=(0, 18, 0))
tc.plane((0, 20.6, 1.6), (0, 4, 9), torn, rot=(-16, 10, 38), pivot=(0, 22.4, 1.4))
tc.plane((0, 20.6, 1.6), (0, 3, 7), torn, rot=(-28, -16, -44), pivot=(0, 22.4, 1.4))
m.spring('team_cloth', stiffness=50, damping=5, gravity=.15, drag=1, max=45)

m.look('head', .5, .4)
m.look('parasol', .25, .15)
m.socket('head', 'head', (0, 15, -2))
m.socket('chest', 'body', (0, 10, 0))
m.socket('overhead', 'root', (0, 28, 0))
m.socket('muzzle', 'kamien', (8.6, 4.6, -4))
m.socket('feet', 'root', (0, 0, 0))


# ================================================================ animation
from nk.geom import rot3, euler


def upright(*rots):
    """Rotation for the swivel that cancels everything above it, so the sling spins in a level circle."""
    R = np.eye(3)
    for r in rots:
        R = R @ rot3(r)
    return tuple(float(v) for v in euler(R.T))


LEGS = (['thigh_l', 'shin_l', 'foot_l'], ['thigh_r', 'shin_r', 'foot_r'])
DACH = ['dach%d' % i for i in range(1, 7)]
BEND = [(26, 0, 0), (-46, 0, 0)]


def plant(c):
    for q in LEGS:
        c.plant(q, bend=[14, -24])


def blink(c, *ts):
    for t in ts:
        for b in ('eye_l', 'eye_r'):
            c.scale(b, [(t, 1, 'linear'), (t + .05, (1.1, .12, 1), 'out_quad'), (t + .10, (1.1, .12, 1), 'linear'), (t + .2, 1, 'in_out_sine')])


def flare(c, keys):
    """Open the panels by so many degrees: [(t, angle, ease)]. The turned-up brim follows half as far."""
    for i, b in enumerate(DACH):
        k = .45 if i == 0 else 1
        c.rot(b, [(t + (.012 * (i % 3) if 0 < t < c.length - .05 else 0), (a * k, 0, 0), e) for t, a, e in keys])


# idle: holds out a claw to see if it still rains. It is a habit
c = m.clip('idle', 4.4, loop=True)
c.sway('body', 'y', .3, 1.1, bias=-.2, channel='pos').sway('body', 'z', 1.6, 4.4).sway('body', 'x', 1.0, 2.2, phase=.2)
c.sway('parasol', 'z', 2, 2.2, phase=.3).sway('parasol', 'x', 1.5, 1.1, phase=.4)
for i, b in enumerate(DACH):
    c.sway(b, 'x', 1.6 if i else .8, 2.2, phase=i / 6)
c.sway('proca1', 'z', 5, 2.2, phase=.1).sway('arm_r', 'z', 2, 2.2)
c.rot('head', [(0, (0, 0, 0)), (.9, (3, -11, 0)), (1.3, (3, -11, 0)), (1.8, (13, 14, 6), 'in_out_cubic'), (2.9, (15, 16, 6)), (3.3, (-12, 10, -4), 'in_out_cubic'), (3.7, (-10, 8, -4)), (4.1, (0, 0, 0))])
c.rot('parasol', [(0, (0, 0, 0)), (1.3, (0, 0, 0)), (1.8, (17, -4, 0), 'in_out_cubic'), (2.9, (18, -4, 0)), (3.4, (0, 0, 0))])
c.rot('arm_l', [(0, (0, 0, 0)), (1.35, (0, 0, 0)), (1.8, (0, 26, -34), 'out_back'), (2.9, (0, 24, -32)), (3.35, (0, 0, 0), 'in_out_cubic')])
c.rot('fore_l', [(0, (0, 0, 0)), (1.35, (0, 0, 0)), (1.85, (-20, 44, 0), 'out_back'), (2.2, (-14, 44, 8)), (2.5, (-22, 44, -6)), (2.9, (-20, 42, 0)), (3.4, (0, 0, 0), 'in_out_cubic'), (3.6, (-14, 0, 0)), (3.8, (0, 0, 0)), (4.0, (-14, 0, 0)), (4.2, (0, 0, 0))])
blink(c, .7, 1.95, 3.1, 3.3)
plant(c)

# run: a wader late for something, the umbrella pumping like a jellyfish
c = m.clip('run', .425, loop=True)
c.sway('body', 'y', .9, .2125, bias=-.6, phase=.05, channel='pos').sway('body', 'x', 3, .2125, bias=-13).sway('body', 'z', 4, .425).sway('body', 'y', 7, .425, phase=.25)
c.sway('head', 'x', 4, .2125, bias=10, phase=.2).sway('head', 'y', -5, .425, phase=.3)
c.sway('parasol', 'x', 4, .2125, bias=9, phase=.3).sway('parasol', 'z', -4, .425, phase=.15)
for i, b in enumerate(DACH):
    c.sway(b, 'x', 6 if i else 3, .2125, bias=11 if i in (1, 5) else 7 if i else 0, phase=.35 + .03 * i)
c.sway('raczka', 'x', 6, .2125, bias=6, phase=.3).sway('arm_r', 'y', 16, .425, bias=6).sway('fore_r', 'x', 8, .425, phase=.2).sway('arm_l', 'y', 14, .425, bias=-4).sway('fore_l', 'x', 8, .425, phase=.2)
c.sway('proca1', 'x', 10, .2125, bias=-24, phase=.3).sway('proca1', 'z', 6, .425)
for k, q in enumerate(LEGS):
    c.step(q, phase=k * .5, duty=.44, lift=4, toe=30, bend=BEND)

HOME = {'body': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'head': (0, 0, 0), 'parasol': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'daszek': (0, 0, 0)}
HOME.update({b: (0, 0, 0) for b in ('arm_r', 'fore_r', 'wir', 'arm_l', 'fore_l', 'raczka')})
m.pose('home', HOME)

# attack: the braid whistles twice round the umbrella, then lets go. fire = .40
m.pose('whirl', {'body': dict(rot=(9, -20, -5), pos=(0, -.9, 1)), 'head': (6, 16, 4), 'parasol': (8, 0, 18), 'arm_r': (0, 8, 62), 'fore_r': (10, 0, 6), 'wir': upright((4, -20, -5), (0, 8, 62), (10, 0, 6)), 'arm_l': (0, 30, -14), 'fore_l': (0, 20, 0),
                 'raczka': (-10, 0, 0)})
m.pose('throw', {'body': dict(rot=(-22, 26, 5), pos=(0, -.4, -2.6)), 'head': (18, -20, 0), 'parasol': (18, 0, 8), 'arm_r': (0, 40, 58), 'fore_r': (-20, 10, -30), 'wir': upright((-27, 26, 5), (0, 40, 58), (-20, 10, -30)), 'arm_l': (0, -30, -30), 'fore_l': (-30, 0, 0),
                 'raczka': (24, 0, 0)})
c = m.clip('attack', 1.0)
c.key(0, 'home').key(.12, 'whirl', 'out_cubic').key(.32, 'whirl', 'linear', amount=1.06).key(.40, 'throw', 'in_quart').key(.52, 'throw', 'out_quad', amount=.92).key(1.0, 'home', 'in_out_sine')
c.rot('proca1', [(0, (0, -720, 0)), (.10, (84, -600, 0), 'in_out_sine'), (.36, (88, -60, 0), 'linear'), (.42, (96, 0, 0), 'out_quad'), (.50, (70, 0, 0), 'in_quad'), (.64, (6, 0, 0), 'in_quad'), (.76, (-20, 0, 0), 'out_quad'), (.90, (6, 0, 0)), (1.0, (0, 0, 0))])
c.scale('kamien', [(0, 1), (.40, 1, 'hold'), (.41, .01, 'linear'), (.78, .01, 'linear'), (.92, 1.15, 'out_back'), (1.0, 1)])
flare(c, [(0, 0, 'smooth'), (.12, 16, 'out_quad'), (.34, 24, 'linear'), (.44, 52, 'out_quart'), (.60, 10, 'in_out_sine'), (.74, 16, 'in_out_sine'), (1.0, 0, 'in_out_sine')])
c.mark('whirl', .10).mark('fire', .40)
plant(c)

# attack_2: a lazy underhand lob
m.pose('back', {'body': dict(rot=(4, -34, 4), pos=(0, -1.2, 1.2)), 'head': (0, 28, 0), 'parasol': (0, 0, 6), 'arm_r': (0, -52, -16), 'fore_r': (-60, 0, -10), 'wir': (0, 40, 20), 'arm_l': (0, 34, -20), 'fore_l': (0, 10, 0), 'raczka': (0, 0, 0)})
m.pose('lob', {'body': dict(rot=(8, 30, -4), pos=(0, 1.2, -1.6)), 'head': (10, -22, 0), 'parasol': (10, 0, -6), 'arm_r': (0, 50, 40), 'fore_r': (26, 0, 0), 'wir': upright((3, 30, -4), (0, 50, 40), (26, 0, 0)), 'arm_l': (0, -34, -10), 'fore_l': (-20, 0, 0), 'raczka': (18, 0, 0)})
c = m.clip('attack_2', 1.0)
c.key(0, 'home').key(.20, 'back', 'out_cubic').key(.30, 'back', 'linear', amount=1.08).key(.40, 'lob', 'in_cubic').key(.54, 'lob', 'out_quad', amount=.9).key(1.0, 'home', 'in_out_sine')
c.rot('proca1', [(0, (0, 0, 0)), (.24, (-74, 0, 0), 'out_quad'), (.31, (-78, 0, 0)), (.41, (104, 0, 0), 'in_quad'), (.52, (128, 0, 0), 'out_quad'), (.70, (0, 0, 0), 'in_quad'), (.82, (-18, 0, 0)), (1.0, (0, 0, 0))])
c.scale('kamien', [(0, 1), (.40, 1, 'hold'), (.41, .01, 'linear'), (.78, .01, 'linear'), (.92, 1.15, 'out_back'), (1.0, 1)])
flare(c, [(0, 0, 'smooth'), (.28, -5, 'out_quad'), (.46, 34, 'out_quart'), (.64, 6, 'in_out_sine'), (1.0, 0, 'in_out_sine')])
c.mark('fire', .40)
plant(c)

# hit: the house slams shut
c = m.clip('hit', .38)
c.key(0, HOME, only=['body', 'head', 'parasol', 'arm_l', 'arm_r', 'daszek'])
c.key(.07, {'body': dict(rot=(10, 0, -7), pos=(0, -1.6, 1.4)), 'head': (-14, 0, 8), 'parasol': dict(rot=(-10, 0, 10), pos=(0, -2.6, -.6)), 'daszek': (-14, 0, 0), 'arm_l': (0, 40, -30), 'arm_r': (0, -30, 24)}, 'out_quart')
c.key(.38, HOME, 'out_back', only=['body', 'head', 'parasol', 'arm_l', 'arm_r', 'daszek'])
flare(c, [(0, 0, 'smooth'), (.06, -6, 'out_quart'), (.20, 12, 'out_quad'), (.38, 0, 'in_out_sine')])
plant(c)

# death: one gust turns the umbrella inside out and takes the prawn for its last flight
c = m.clip('death', 1.15)
UP = {'body': dict(rot=(12, 0, 8), pos=(0, 7, 1)), 'head': (26, 0, 0), 'parasol': dict(rot=(0, 0, -10), pos=(0, 2.5, 0)), 'arm_l': (0, 0, -70), 'fore_l': (0, 0, -20), 'arm_r': (0, 0, 74), 'fore_r': (0, 0, 10), 'wir': (0, 0, -80), 'raczka': (-10, 0, 0),
      'thigh_l': (-30, 0, -10), 'shin_l': (-20, 0, 0), 'foot_l': (-40, 0, 0), 'thigh_r': (22, 0, 14), 'shin_r': (-40, 0, 0), 'foot_r': (-40, 0, 0)}
FLAT = {'body': dict(rot=(94, 0, -8), pos=(0, -4.6, 2)), 'head': (-16, 0, 14), 'parasol': dict(rot=(-14, 0, -16), pos=(0, 2, -1)), 'arm_l': (0, 10, -34), 'fore_l': (30, 0, -40), 'arm_r': (0, -10, 20), 'fore_r': (10, 0, 40), 'wir': (-20, 0, 0), 'raczka': (24, 0, 0),
        'thigh_l': (44, 0, -16), 'shin_l': (-70, 0, 0), 'foot_l': (10, 0, 0), 'thigh_r': (10, 0, 14), 'shin_r': (-14, 0, 0), 'foot_r': (20, 0, 0)}
c.key(0, {k: (0, 0, 0) if not isinstance(v, dict) else dict(rot=(0, 0, 0), pos=(0, 0, 0)) for k, v in UP.items()})
c.key(.10, {'body': dict(rot=(6, 0, -6), pos=(0, -2, .5)), 'parasol': dict(rot=(8, 0, 0), pos=(0, -1, 0))}, 'out_quad')
c.key(.34, UP, 'out_cubic').key(.46, UP, 'linear', amount=1.03).key(.74, FLAT, 'in_quad').key(.84, {'body': dict(rot=(86, 0, -6), pos=(0, -3.6, 2))}, 'out_quad').key(.94, {'body': FLAT['body']}, 'in_quad')
OUT = [150, 122, 112, 60, 106, 128]                                           # where every panel ends up, measured from closed
for i, b in enumerate(DACH):
    a = 128 - OPEN[i]
    c.rot(b, [(0, (0, 0, 0)), (.10, (-10, 0, 0), 'out_quad'), (.20 + .012 * i, (30, 0, 0), 'in_quad'), (.27 + .012 * i, (a, 0, 0), 'out_back'), (.5, (a - 8, 0, 0)), (.78, (OUT[i] - OPEN[i] - 30, 0, 0), 'in_quad'), (.95, (OUT[i] - OPEN[i] - 24, 0, 0))])
c.rot('daszek', [(0, (0, 0, 0)), (.24, (-112, 0, 0), 'out_quad'), (1.15, (-112, 0, 0))])
c.rot('proca1', [(0, (0, 0, 0)), (.34, (-30, 0, 0)), (.74, (-50, 0, 20), 'in_quad'), (1.15, (-62, 0, 20))])
c.scale('kamien', [(0, 1), (.36, 1, 'hold'), (.37, .01, 'linear'), (1.15, .01)])
c.shake('thigh_l', (12, 0, 0), freq=6, start=.76, end=1.15).shake('fore_r', (0, 0, 14), freq=5, start=.76, end=1.12).mark('gust', .24).mark('thud', .74)

# spawn: a closed umbrella drills itself out of the sand, opens, and there is a prawn in it
c = m.clip('spawn', 1.2)
c.pos('root', [(0, (0, -28, 0)), (.18, (0, -20, 0), 'out_cubic'), (.30, (0, -20, 0)), (.58, (0, -6, 0), 'in_out_sine'), (.72, (0, 2.6, 0), 'out_quad'), (.82, (0, 0, 0), 'in_quad'), (1.2, (0, 0, 0))])
c.rot('root', [(0, (0, -500, 0)), (.58, (0, -60, 0), 'out_sine'), (.76, (0, 0, 0), 'out_quad'), (1.2, (0, 0, 0))])
flare(c, [(0, -21, 'smooth'), (.60, -21, 'linear'), (.76, 44, 'out_quart'), (.90, -6, 'in_out_sine'), (1.03, 6, 'in_out_sine'), (1.2, 0, 'in_out_sine')])
c.rot('daszek', [(0, (-112, 0, 0)), (.62, (-112, 0, 0)), (.86, (0, 0, 0), 'out_back'), (1.2, (0, 0, 0))])
c.key(0, {'arm_r': (0, -30, -58), 'fore_r': (0, 0, -50), 'arm_l': (0, 30, 50), 'fore_l': (0, 0, 40), 'head': (-18, 0, 0)}).key(.62, {'arm_r': (0, -30, -58), 'fore_r': (0, 0, -50), 'arm_l': (0, 30, 50), 'fore_l': (0, 0, 40), 'head': (-18, 0, 0)})
c.key(.86, {'arm_r': (0, 0, 20), 'fore_r': (0, 0, 10), 'arm_l': (0, 0, -30), 'fore_l': (0, 0, -20), 'head': (14, 0, 0)}, 'out_back').key(1.2, {'arm_r': (0, 0, 0), 'fore_r': (0, 0, 0), 'arm_l': (0, 0, 0), 'fore_l': (0, 0, 0), 'head': (0, 0, 0)}, 'in_out_sine')
c.scale('head', [(0, .55), (.60, .55, 'linear'), (.76, 1.12, 'out_quad'), (.88, 1, 'in_out_sine'), (1.2, 1)])
c.squash('body', [(0, 1), (.72, 1.06), (.86, .84, 'out_quad'), (1.0, 1.05), (1.2, 1)]).mark('peek', .16).mark('pop', .66).mark('land', .82)
blink(c, .95)
m.save()
