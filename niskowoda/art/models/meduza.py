"""Meduza: a sleepy jellyfish in a stolen lace collar. Two herrings live inside her bell and leave when she dies.
Camp creature, floats, 1.8 blocks high."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.geom import euler, rot3
import numpy as np

m = Model('meduza', stride=2.0)

# ---------------------------------------------------------------- palette: sea glass, dusty rose, cream lace, one mint glow
GLASS = ramp('#a9d2c4', dark=0.26, light=0.13)
ROSE = ramp('#c27c95', dark=0.28, light=0.17)
PLUM = ramp('#7d4a6e', dark=0.22, light=0.18)
CREAM = ramp('#eadbc2', dark=0.30, light=0.10)
FISH = ramp(['#2c4a5c', '#4d7180', '#8fb0b0', '#c9dbd0', '#eef3e4'])
INK = '#2c1c33'
MINT = '#b6f5dd'


def jelly(k_lo=.30, k_hi=.62, ribs=True):
    """Thin at the bottom, milky at the top, with pale meridians."""
    def fn(t):
        y = 1 - t.v / max(t.h - 1, 1)
        t.alpha[:] = k_lo + (k_hi - k_lo) * y
        if ribs and t.w >= 4:
            rib = (t.u == 0) | (t.u == t.w - 1)
            t.alpha = np.where(rib, .78, t.alpha)
            t.add(rib, .16)
    return mat.custom(GLASS, fn=fn, level=.62, ao=.2, contact=.2)


rose = mat.skin(ROSE)
plum = mat.skin(PLUM)
arm_m = mat.skin(ROSE, level=.72, ao=.4)
eye = mat.plain(ramp('#f6ecda', dark=0.20, light=0.04), level=.68)
fish = mat.shell(FISH, gloss=.0, level=.60)

FRONT = 2


def panels(bone, y0, r0, y1, r1, mat_, cz=0, trim=True, skip=()):
    """Eight flat panes leaning from radius r0 (y0) to r1 (y1), each cut to a trapezoid: a smooth dome without inner walls."""
    L, tilt = np.hypot(r0 - r1, y1 - y0), np.degrees(np.arctan2(r0 - r1, y1 - y0))
    L, k = max(round(L), 1), 2 * np.tan(np.pi / 8)
    w0, w1 = r0 * k, r1 * k
    W = int(np.ceil(max(w0, w1) - .25))
    out = {}

    def cut(t):
        y = 1 - (t.v + .5) / t.h
        half = (w0 + (w1 - w0) * y) / 2
        x = np.abs(t.u + .5 - t.w / 2)
        t.cut(x > half + .3)
        e = (x <= half + .3) & (x > half - .75)
        if t.bone.name in m.translucent:
            t.alpha = np.where(e, .8, t.alpha)
            t.add(e, .10)
    for i in range(8):
        if i in skip:
            continue
        a = np.radians(45 * i)
        q = (r0 + r1) / 2
        r = euler(rot3((0, 45 * i, 0)) @ rot3((0, 0, tilt)))
        p = bone.plane((q * np.cos(a), (y0 + y1) / 2 - L / 2, cz - q * np.sin(a) - W / 2), (0, L, W), mat_, rot=[round(float(v), 3) for v in r])
        p.drop = {'west', 'up', 'down', 'north', 'south'}
        if trim:
            p.paint('east', cut)
        out[i] = p
    return out


root = m.bone('root')
body = root.bone('body', (0, 20, 0), (-5, 0, 4))

# ---------------------------------------------------------------- glass bell
bell = body.bone('bell', (0, 18, 0))
glass = bell.bone('glass')
m.glassy('glass')
wall = panels(glass, 18, 10.4, 23, 9.8, jelly(.26, .40))
roof = panels(glass, 23, 9.8, 28, 6.1, jelly(.40, .62))


def glint(cells):
    def fn(t):
        k = np.zeros((t.h, t.w), bool)
        for u, v in cells:
            k |= (t.u == u) & (t.v == v)
        t.set(k, level=.99, lock=True)
        t.alpha = np.where(k, .92, t.alpha)
    return fn


roof[3].paint('east', glint([(3, 1), (2, 2), (3, 2), (2, 3), (1, 4), (5, 4)]))            # light on wet glass, only where the key light is
wall[3].paint('east', glint([(2, 0), (2, 1), (2, 2)]))
roof[0].paint('east', glint([(5, 2), (4, 3), (5, 3)]))
wall[6].paint('east', glint([(5, 1), (5, 2)]))
cap = glass.plane((-6, 28, -6), (12, 0, 12), mat.custom(GLASS, fn=lambda t: t.alpha.fill(.7), level=.72))


def cap_paint(t):
    x, z = np.abs(t.u - 5.5), np.abs(t.v - 5.5)
    t.cut(x + z > 8.6)
    d = np.hypot(x - 2.6, z - 2.6)                                      # the four rings every moon jelly wears
    ring_ = (d > .9) & (d < 2.1)
    t.set(ring_, ramp=ROSE, level=.66, lock=True)
    t.alpha = np.where(ring_, 1, t.alpha)


cap.paint('up', cap_paint)

# ---------------------------------------------------------------- what is inside: a rose clover, a throat, two lodgers
core = bell.bone('core', (0, 22, 0), (0, 45, 0))
for i, (dx, dz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    core.cube((dx * 1.9 - 1.5, 22.8, dz * 1.9 - 1.5), (3, 2.4, 3), rose, rot=(dz * 16, 0, -dx * 16))
core.box((0, 20.4, 0), (3.2, 5, 3.2), plum)
for s, r0, y, ph in (('a', 7.4, 24.4, 44), ('b', 7.8, 21.2, 230)):
    orbit = bell.bone('orbit_' + s, (0, y, 0), (0, ph, 0))
    f = orbit.bone('fish_' + s, (0, y, -r0 + .4), (0, 0, 0))
    f.cube((-2.5, y - 1, -r0), (5, 2, 1), fish).art('north', """
    -o---
    +++++
    """, {'o': INK, '-': 1, '+': 3}, at=(0, 0)).art('south', """
    ---o-
    +++++
    """, {'o': INK, '-': 1, '+': 3}, at=(0, 0))
    t = f.bone('fin_' + s, (-2.3, y, -r0 + .5))
    t.plane((-4.6, y - 1.5, -r0 + .5), (2.4, 3, 0), fish).art('north', """
    ..#
    .#.
    ..#
    """, {'.': '+0', '#': '+1'})
    m.floating.update({'orbit_' + s, 'fish_' + s, 'fin_' + s})

# ---------------------------------------------------------------- face: heavy lids, long lashes, a mouth like a button
face = bell.bone('head', (0, 20, -9))
lidm = mat.skin(ROSE.tweak(dl=-.04))
for s, k in (('l', -1), ('r', 1)):
    e = face.bone('eye_' + s, (k * 4.2, 21, -9), (0, -14 * k, -5 * k if s == 'l' else -8 * k))
    b = e.cube((k * 4.2 - 2.5, 18.4, -11), (5, 5, 2.4), eye)
    b.art('north', """
    .oKK.
    .oKKK
    .KKKK
    .KKg.
    """ if s == 'l' else """
    .oKK.
    KoKK.
    KKKK.
    .KKg.
    """, {'K': INK, 'o': '#fffaf0', 'g': '#8b4c74'}, at=(0, 1))
    lid = e.bone('lid_' + s, (k * 4.2, 23.8, -9.8))
    h = 1.1 if s == 'l' else 1.7
    lid.cube((k * 4.2 - 2.5, 23.6 - h, -11), (5, h, 2.4), lidm, inflate=.3)
    lash = lid.plane((k * 4.2 - 3.5, 23.6 - h - 1, -11.42), (7, 3, 0), mat.plain(PLUM, level=.18))
    lash.paint('north', lambda t, k=k: t.cut(~((t.v == 2) & (t.u > 0) & (t.u < t.w - 1) | (t.u == (0 if k > 0 else t.w - 1)) & (t.v == 1) | (t.u == (1 if k > 0 else t.w - 2)) & (t.v == 0))))
mouth = face.bone('mouth', (0, 18.4, -10.4))
mouth.cube((-1.5, 17.4, -11.4), (3, 2.4, 1.6), rose).art('north', """
###
.#.
""", {'#': INK}, at=('center', 0))

# ---------------------------------------------------------------- lace collar: eight springy scallops
LACE = """
########
#.#.#.#.
########
.##..##.
########
##.##.##
.##..##.
"""


def lace(t):
    r = [x for x in LACE.split('\n') if x]
    g = np.array([[c == '#' for c in x] for x in r])
    t.cut(~g[np.clip(t.v, 0, len(r) - 1), t.u % 8])
    t.add(t.v == 0, .12)
    t.add((t.v == 1) | (t.v == 5), -.10)


lacem = mat.linen(CREAM, folds=0, weave=0, level=.70) if hasattr(mat, 'linen') else mat.cloth(CREAM, folds=0, weave=0, level=.70)
for i in range(8):
    a = np.radians(45 * i)
    q = 10.2
    r = euler(rot3((0, 45 * i, 0)) @ rot3((0, 0, 26 + 6 * (i % 2))))
    b = bell.bone('lace_%d' % i, (q * np.cos(a), 18.4, -q * np.sin(a)), [round(float(v), 3) for v in r])
    p = b.plane((q * np.cos(a), 11.6, -q * np.sin(a) - 4), (0, 7, 8), lacem)
    p.drop = {'west', 'up', 'down', 'north', 'south'}
    p.paint('east', lace)
    m.spring(b.name, stiffness=46, damping=5, gravity=.05, drag=1.4, max=40)

# ---------------------------------------------------------------- four frilly arms and eight threads
def frill(t):
    ph = t.v + t.seed % 5
    edge = np.where((ph % 4) < 2, 0, 1)
    t.cut((t.u < edge) | (t.u > t.w - 1 - np.where(((ph + 2) % 4) < 2, 0, 1)))
    mid = np.abs(t.u + .5 - t.w / 2) < 1
    t.set((t.u == edge) | (t.u == t.w - 1 - edge), ramp=CREAM, add=-.04)


for i, (dx, dz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    arm = core.bone('oral%d' % i, (dx * 1.6, 18.4, dz * 1.6), (-dz * 9, 0, dx * 9))
    prev = arm
    for j in range(3):
        w, L = (6, 5, 4)[j], (6, 5.4, 5)[j]
        y = 18.4 - (0, 6, 11.4)[j]
        b = prev.bone('oral%d_%d' % (i, j + 1), (dx * 1.6, y, dz * 1.6), (dz * 5 * j, 34 if j else (0 if i % 2 else 90), 0))
        p = b.plane((dx * 1.6 - w / 2, y - L, dz * 1.6), (w, L, 0), arm_m)
        p.paint('north', frill)
        m.spring(b.name, stiffness=(34, 26, 20)[j], damping=4.2, gravity=.12, drag=1.6, max=55)
        prev = b
thread = mat.skin(ROSE.tweak(dl=.05), ao=.4)
for i in range(8):
    a = np.radians(45 * i + 22.5)
    ca, sa = np.cos(a), -np.sin(a)
    n = (3, 2, 3, 2, 2, 3, 2, 2)[i]
    ch = bell.chain('thread%d_' % i, n, (9.2 * ca, 18, 9.2 * sa), lambda j: ((1, .75, .5)[j + 3 - n if n == 3 else min(j + 1, 2)],) * 2 + ((5.6, 5, 4)[j],), thread, axis='-y',
                    first=(-20 * sa, 0, 20 * ca), curve=lambda j: (np.array([12 * sa, 0, -12 * ca]) if j else np.array([-20 * sa, 0, 20 * ca])),
                    overlap=.2, spring=dict(stiffness=26, damping=3.6, gravity=.12, drag=1.8, max=60))
    e = ch[-1].cubes[0]
    x, y, z = e.center()
    ch[-1].box((x, e.frm[1] + .2, z), (1.2, 1.2, 1.2), mat.flat(MINT, glow=.9) if hasattr(mat, 'flat') else thread, rot=(0, 45, 0))

m.floating.update({'core'} | {'thread%d_%d' % (i, j) for i in range(8) for j in (1, 2, 3)} | {'oral%d_%d' % (i, j) for i in range(4) for j in (1, 2, 3)})
m.look('head', .35, .3)
m.look('body', .25, .15)
m.socket('head', 'head', (0, 21, -9))
m.socket('chest', 'body', (0, 20, 0))
m.socket('overhead', 'root', (0, 36, 0))
m.socket('muzzle', 'mouth', (0, 18.4, -13))
m.socket('feet', 'root', (0, 0, 0))
# ================================================================ animation
LACE_B = ['lace_%d' % i for i in range(8)]


def flare(c, keys):
    """Lift all eight scallops by an angle, wherever they stand on the ring."""
    for i, b in enumerate(LACE_B):
        c.rot(b, [(k[0], (0, 0, k[1])) + tuple(k[2:]) for k in keys])


def pulse(c, t, T, k=1.0):
    """One swimming stroke: slow fill, quick squeeze, the lace is late."""
    c.scale('bell', [(t, (1, 1, 1)), (t + .42 * T, (1 + .07 * k, 1 - .06 * k, 1 + .07 * k), 'in_out_sine'), (t + .62 * T, (1 - .13 * k, 1 + .10 * k, 1 - .13 * k), 'in_out_cubic')])
    c.pos('body', [(t, (0, 0, 0)), (t + .46 * T, (0, -1.1 * k, 0), 'in_out_sine'), (t + .74 * T, (0, 1.5 * k, 0), 'in_out_sine')])


def fishes(c, T, k=1.0):
    """The lodgers swim to and fro along the glass and turn before the wall."""
    for s, off, w in (('a', 0, 118), ('b', .5 * T, 96)):
        if not k:                                                       # no time for sightseeing
            c.sway('orbit_' + s, 'y', 14, T, phase=off).sway('fin_' + s, 'y', 30, T / 4)
            continue
        at = lambda x: (x * T + off) % T
        c.rot('orbit_' + s, sorted([(at(0), (0, 0, 0)), (at(.42), (0, -w * k, 0), 'in_out_sine'), (at(.5), (0, -w * k, 0)), (at(.92), (0, 0, 0), 'in_out_sine')], key=lambda q: q[0]))
        c.rot('fish_' + s, sorted([(at(0), (0, 0, 0)), (at(.40), (0, 0, 0), 'linear'), (at(.5), (0, 180, 0), 'in_out_sine'), (at(.90), (0, 180, 0), 'linear')], key=lambda q: q[0]))
        c.sway('fin_' + s, 'y', 28, T / 16)


def blink(c, *ts):
    for t in ts:
        for s, k in (('l', 4.3), ('r', 2.8)):
            c.scale('lid_' + s, [(t, 1, 'linear'), (t + .10, (1, k, 1), 'out_quad'), (t + .2, (1, k, 1), 'linear'), (t + .42, 1, 'in_out_sine')])


# idle: breathes twice, the second time deeper, and nearly falls asleep in between
c = m.clip('idle', 4.8, loop=True)
pulse(c, 0, 2.2, .8), pulse(c, 2.4, 2.4, 1.0)
flare(c, [(0, 0), (1.0, 5), (1.5, -12, 'in_out_sine'), (2.4, 0), (3.5, 7), (4.0, -16, 'in_out_sine')])
c.sway('body', 'z', 2.5, 4.8).sway('body', 'x', 1.5, 2.4, phase=.2).sway('core', 'z', 3, 2.4, phase=.3)
c.rot('head', [(0, (0, 0, 0)), (1.7, (0, 0, 0)), (2.4, (-7, 0, 5), 'in_out_sine'), (2.62, (2, 0, -1), 'out_back'), (3.2, (0, 0, 0))])
c.scale('lid_l', [(0, 1), (1.7, 1), (2.4, (1, 3.6, 1), 'in_out_sine'), (2.6, (1, .8, 1), 'out_quad'), (3.1, 1)])
c.scale('lid_r', [(0, 1), (1.8, 1), (2.3, (1, 2.5, 1), 'in_out_sine'), (2.6, (1, .7, 1), 'out_quad'), (3.1, 1), (4.1, 1), (4.2, (1, 2, 1)), (4.4, 1)])
c.sway('mouth', 'y', .15, 2.4, channel='pos')
fishes(c, 4.8)

# run: leans into the current, one long stroke per loop, everything trails
c = m.clip('run', 1.0, loop=True)
c.scale('bell', [(0, (1, 1, 1)), (.40, (1.09, .92, 1.09), 'in_out_sine'), (.58, (.82, 1.16, .82), 'in_cubic'), (.8, (.95, 1.03, .95), 'out_quad')])
c.sway('body', 'x', 5, 1.0, phase=.15, bias=-26).sway('body', 'z', 3, 1.0, phase=.4).sway('body', 'y', 1.6, 1.0, phase=.5, channel='pos')
c.pos('root', [(0, (0, 0, 0)), (.45, (0, 0, 1.6)), (.7, (0, 0, -1.8), 'out_quad')])
flare(c, [(0, -6), (.4, 14, 'in_out_sine'), (.62, -34, 'out_quad')])
c.sway('head', 'x', 3, 1.0, bias=16)
for i in range(4):
    c.sway('oral%d' % i, 'x', 5, 1.0, phase=.1 * i, bias=14)
fishes(c, 1.0, .0)

# attack: swells like a held breath, puckers, and spits a bubble at 0.40
c = m.clip('attack', .95)
c.key(0, 'rest')
c.rot('body', [(0, 0), (.26, (15, 0, 0), 'out_cubic'), (.34, (17, 0, 0), 'linear'), (.40, (-16, 0, 0), 'in_quart'), (.52, (-10, 0, 0), 'out_quad'), (.95, 0, 'in_out_sine')])
c.pos('body', [(0, 0), (.26, (0, 1.4, 3), 'out_cubic'), (.34, (0, 1.6, 3.4), 'linear'), (.40, (0, 0, -1.6), 'in_quart'), (.50, (0, .6, 2.6), 'out_quad'), (.95, 0, 'in_out_sine')])
c.scale('bell', [(0, 1), (.26, (1.2, .90, 1.2), 'out_cubic'), (.34, (1.23, .88, 1.23), 'linear'), (.40, (.76, 1.22, .76), 'in_quart'), (.58, (1.07, .95, 1.07), 'out_quad'), (.95, 1, 'in_out_sine')])
c.scale('mouth', [(0, 1), (.26, (.6, .7, 1), 'out_cubic'), (.40, (1.7, 1.7, 1.9), 'in_quart'), (.6, (1.3, 1.3, 1.2)), (.95, 1, 'in_out_sine')])
c.scale('lid_l', [(0, 1), (.26, (1, 2.6, 1), 'out_cubic'), (.36, (1, 2.7, 1)), (.42, (1, .35, 1), 'out_quad'), (.95, 1)]).scale('lid_r', [(0, 1), (.26, (1, 1.8, 1), 'out_cubic'), (.36, (1, 1.9, 1)), (.42, (1, .3, 1), 'out_quad'), (.95, 1)])
flare(c, [(0, 0), (.26, 26, 'out_cubic'), (.34, 28), (.42, -44, 'out_quad'), (.62, 10), (.95, 0)])
c.mark('fire', .40)

# attack_2: lifts her skirts and spins the threads around herself
c = m.clip('attack_2', .9)
c.key(0, 'rest')
c.rot('body', [(0, 0), (.2, (0, 34, 0), 'out_cubic'), (.35, (0, -150, 0), 'in_quad'), (.52, (0, -330, 0), 'out_quad'), (.62, (0, -352, 0), 'out_quad'), (.9, (0, -360, 0), 'in_out_sine')])
c.pos('body', [(0, 0), (.2, (0, -2.4, 0), 'out_cubic'), (.35, (0, 2.4, 0), 'in_quad'), (.9, 0, 'in_out_sine')])
c.scale('bell', [(0, 1), (.2, (.86, 1.1, .86), 'out_cubic'), (.35, (1.16, .92, 1.16), 'in_quad'), (.9, 1, 'in_out_sine')])
flare(c, [(0, 0), (.2, -14), (.36, 40, 'out_quad'), (.55, 34), (.9, 0)])
for i in range(8):
    a_ = np.radians(45 * i + 22.5)
    v = np.array([np.sin(a_), 0, np.cos(a_)])
    c.rot('thread%d_1' % i, [(0, 0), (.2, -12 * v, 'out_cubic'), (.36, 58 * v, 'out_quad'), (.54, 48 * v), (.9, 0, 'in_out_sine')])
c.mark('hit', .35)

# hit: wobbles like a pudding
c = m.clip('hit', .45)
c.key(0, 'rest')
c.rot('body', [(0, 0), (.07, (13, 0, 7), 'out_quart'), (.45, 0, 'out_back')]).pos('body', [(0, 0), (.07, (0, -.6, 2.4), 'out_quart'), (.45, 0, 'in_out_sine')])
c.scale('bell', [(0, 1), (.07, (1.16, .82, 1.16), 'out_quart'), (.18, (.90, 1.10, .90)), (.30, (1.05, .96, 1.05)), (.45, 1)])
c.scale('lid_l', [(0, 1), (.06, (1, 4.3, 1), 'out_quad'), (.25, (1, 4, 1)), (.45, 1)]).scale('lid_r', [(0, 1), (.06, (1, .3, 1), 'out_quad'), (.25, (1, .4, 1)), (.45, 1)])

# death: the air goes out of the bell, it settles over the tentacles like a wet umbrella, the herrings swim off
c = m.clip('death', 2.0)
c.key(0, 'rest')
c.pos('body', [(0, 0), (.22, (0, 3.4, 0), 'out_cubic'), (.95, (0, -13.6, 0), 'in_quad'), (1.1, (0, -13.0, 0), 'out_quad'), (1.25, (0, -13.8, 0)), (2.0, (0, -14.2, 0))])
c.rot('body', [(0, 0), (.22, (-6, 0, 8), 'out_cubic'), (.95, (9, 26, -12), 'in_out_sine'), (2.0, (8, 30, -15))])
c.scale('bell', [(0, 1), (.22, (.84, 1.16, .84), 'out_cubic'), (.95, (1.16, .66, 1.16), 'in_quad'), (1.12, (1.24, .44, 1.24), 'out_quad'), (2.0, (1.28, .34, 1.28), 'out_sine')])
flare(c, [(0, 0), (.22, -20), (.95, 40, 'in_out_sine'), (1.3, 34), (2.0, 36)])
for i in range(8):
    a_ = np.radians(45 * i + 22.5)
    v = np.array([np.sin(a_), 0, np.cos(a_)])
    c.rot('thread%d_1' % i, [(0, 0), (.5, 0), (1.0, (62 + 8 * (i % 3)) * v, 'in_out_sine'), (2.0, (66 + 8 * (i % 3)) * v)])
for i, (dx, dz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    c.rot('oral%d' % i, [(0, 0), (.5, 0), (1.0, (-dz * 66, 0, dx * 66), 'in_out_sine'), (2.0, (-dz * 70, 0, dx * 70))])
for s, k in (('l', 4.3), ('r', 2.8)):
    c.scale('lid_' + s, [(0, 1), (.1, (1, .3, 1), 'out_quad'), (.5, (1, .5, 1)), (1.2, (1, k, 1), 'in_out_sine'), (2.0, (1, k, 1))])
for s, x, t0 in (('a', 1, .55), ('b', -1, .75)):                        # free at last: up and away through the open roof
    c.scale('fish_' + s, [(0, 1), (t0 + .3, 1), (t0 + .5, (1, 1.6, 1)), (2.0, (1, 1.8, 1))])
    c.pos('orbit_' + s, [(0, 0), (t0, (0, 0, 0)), (2.0, (x * 9, 58 + 10 * x, -14 * x), 'in_quad')])
    c.rot('orbit_' + s, [(0, 0), (t0, (0, -40, 0)), (2.0, (0, -40 - 200 * x, 0), 'in_out_sine')])
    c.rot('fish_' + s, [(0, 0), (t0, 0), (t0 + .4, (0, 0, 40)), (2.0, (0, 0, 52))])
    c.sway('fin_' + s, 'y', 34, .16)
    c.scale('orbit_' + s, [(0, 1), (1.7, 1), (2.0, .02, 'in_quad')])

# spawn: a wet rag on the floor, one deep breath, and the umbrella pops open
c = m.clip('spawn', 1.4)
c.key(0, 'rest')
c.pos('body', [(0, (0, -15, 0)), (.35, (0, -15, 0)), (.62, (0, -9, 0), 'in_out_sine'), (.95, (0, 2.6, 0), 'out_cubic'), (1.4, 0)])
c.scale('bell', [(0, (1.2, .24, 1.2)), (.35, (1.25, .22, 1.25)), (.60, (.62, 1.0, .62), 'in_out_sine'), (.80, (1.18, .92, 1.18), 'out_back'), (1.05, (.94, 1.06, .94)), (1.4, 1)])
flare(c, [(0, 40), (.35, 44), (.6, -40), (.82, 34, 'out_back'), (1.05, -8), (1.4, 0)])
for i in range(8):
    a_ = np.radians(45 * i + 22.5)
    v = np.array([np.sin(a_), 0, np.cos(a_)])
    c.rot('thread%d_1' % i, [(0, 66 * v), (.4, 66 * v), (.8, -6 * v, 'in_out_sine'), (1.4, 0)])
for i, (dx, dz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    c.rot('oral%d' % i, [(0, (-dz * 70, 0, dx * 70)), (.4, (-dz * 70, 0, dx * 70)), (.85, 0, 'in_out_sine')])
for s, k in (('l', 4.3), ('r', 2.8)):
    c.scale('lid_' + s, [(0, (1, k, 1)), (.85, (1, k, 1)), (1.05, (1, .5, 1), 'out_quad'), (1.4, 1)])
for s in 'ab':
    c.scale('orbit_' + s, [(0, .02), (.6, .02), (.85, 1, 'out_quad')])
m.save()
