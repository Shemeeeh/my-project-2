"""Sir Kiel: a navigator's dividers from a drowned galleon. A Greek lambda with a face. See sirkiel.md for the programmer."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk import anim
anim.TOL['rot'] = .05                                                        # legs of 2.5 blocks: a tenth of a degree is visible at the points

m = Model('sirkiel', stride=3.6)

# ---------------------------------------------------------------- palette: tarnished brass, bone, graphite. Verdigris is the only colour.
BRASS = ramp(['#2c2329', '#543c31', '#836239', '#b08a48', '#d9b86a', '#f8e6a8'])
DARKB = ramp(['#231d26', '#3b2d2f', '#574236', '#765c41', '#9b7f57', '#c4aa79'])
BONE = ramp(['#584b45', '#877763', '#b3a383', '#d9caa6', '#efe3c4', '#fbf5e0'])
STEEL = ramp(['#343a45', '#566069', '#7f8a8e', '#a9b1ae', '#d0d3c8', '#f0eee0'])
BLUED = ramp(['#1b1c26', '#262b37', '#354049', '#4c5a60', '#72817f', '#a3aea4'])
GRAPH = ramp(['#1c1a22', '#2a2830', '#3b3a42', '#55555c', '#7b7c80'])
VERDI = ramp(['#2f4a49', '#44675f', '#5d8375', '#7f9f8c', '#a6bfa6'])
CLOTH = ramp('#2f2934', n=5, dark=.13, light=.15)
INK = '#241d26'

brass = mat.brass(BRASS, hammered=.08, shine=.45, level=.45, edge=1.5, contact=.8)
clean = mat.brass(BRASS, shine=.55, hammered=0, level=.6, edge=1.5, contact=.8)
dark = mat.brass(DARKB, shine=.3, hammered=.12, level=.42)
bone = mat.bone(BONE, cracks=0, level=.80, detail=.4, ao=.6)
face_ = mat.bone(BONE, cracks=0, level=.80, detail=.3, ao=.45, contact=.5, grad=.5)
steel = mat.iron(STEEL, shine=.5, hammered=0, level=.82, grad=0, ao=.5, contact=.4)
blued = mat.iron(BLUED, shine=.5, hammered=0, level=.36)
graph = mat.iron(GRAPH, shine=.8, hammered=.2, level=.42, grad=0)
ink = mat.iron(BLUED, shine=.3, hammered=0, level=.2, face=.6)
cloth = mat.wool(CLOTH, detail=.6, level=.5)
rag = mat.wool(CLOTH, detail=.6, ragged=2, level=.5)
limpet = mat.bone(ramp('#b9b2a2', dark=.3, light=.14), cracks=0)

H = 38.4                                                                      # height of the hinge
root = m.bone('root')
body = root.bone('body', (0, 0, 0))                                           # actions lean and recoil here
sway = body.bone('sway', (0, H, 0))                                           # walking bobs here
hips = sway.bone('hips', (0, H, 0), (0, -20, 0))                              # turns the plane of the compass


def part(b, side, o0, o1, s0, s1, z, mt, **kw):
    """Box on a leg. o = distance outwards from the straight inner edge, s = distance down from the hinge."""
    z0, z1 = z if isinstance(z, tuple) else (-z, z)
    if 'rot' in kw:
        kw['rot'] = (kw['rot'][0], kw['rot'][1] * side, kw['rot'][2] * side)
    return b.cube((o0 if side > 0 else -o1, H - s1, z0), (o1 - o0, s1 - s0, z1 - z0), mt, **kw)


SCALE = """
.%
..
%%
..
.%
..
%%
..
.%
..
"""                                                                           # engraved on the ivory inlay, one stroke per degree
KNEE = 21.0
TIP = 1.0                                                                     # both points sit this far from the inner edge


def rub(side):
    """The straight inner edge is polished by three hundred years of closing."""
    def fn(t):
        inner = t.w - 1 if (side > 0) == (t.n[2] < 0) else 0
        t.add(t.u == inner, .2)
        t.add(t.u == t.w - 1 - inner, -.08)
    return fn


for n, side, tilt in (('l', -1, -15), ('r', 1, 16)):                          # the right one is one degree out. It cannot be repaired.
    leg = hips.bone('leg_' + n, (0, H, 0), (0, 0, tilt))
    snap = leg.bone('snap_' + n, (0, H, 0))
    snap.cylinder((0, H, side * 1.0), 3.1, 1.8, brass, axis='z')              # cheek of the hinge
    part(snap, side, 0, 3.8, 3.1, 9.6, 1.7, brass).paint('north south', rub(side))
    part(snap, side, .6, 4.8, 4.4, 8, 1.2, clean)                             # shoulder
    part(snap, side, 0, 3.2, 9, 20, 1.3, brass).paint('north south', rub(side))
    ivory = part(snap, side, .7, 2.7, 9.4, 18.4, 1.55, bone)
    ivory.art('north south', SCALE, {'%': '-2'}, at=(0, 0), flip=side < 0)
    snap.cylinder((side * 1.9, H - KNEE, 0), 1.95, 3.6, clean, sides=6, axis='z', twist=15)
    snap.box((side * 1.9, H - KNEE, 0), (1.2, 1.2, 4.4), dark, rot=(0, 0, 20))
    shin = snap.bone('shin_' + n, (side * 1.9, H - KNEE, 0))
    flex = shin.bone('flex_' + n, (side * 1.9, H - KNEE, 0))
    if n == 'l':
        part(flex, side, .1, 2.7, 22, 29.4, 1.15, brass).paint('north south', rub(side))
        part(flex, side, -.2, 2.9, 28.8, 30.2, 1.5, clean)
        part(flex, side, .3, 1.8, 30, 34.6, .75, steel)
        part(flex, side, .5, 1.5, 34.4, 38, .5, steel)
        part(flex, side, .75, 1.25, 37.8, 40, .25, steel)
        m.foot(flex, (-TIP, H - 40, 0))
    else:
        part(flex, side, .7, 2.2, 22, 30, .75, steel)                         # the holder slides down this rod when the lead gets short
        hold = flex.bone('holder_r', (1.4, H - 30, 0))
        part(hold, side, 0, 3, 23, 29.6, 1.45, brass).paint('north south', rub(side))
        part(hold, side, -.25, 3.25, 24.4, 25.6, 1.7, clean)
        part(hold, side, 3, 4.6, 24.5, 25.5, .5, dark)                        # clamp screw
        part(hold, side, .2, 2.4, 29.3, 31.2, 1.1, dark)
        part(hold, side, .4, 2, 31, 32.6, .8, clean)
        lead = hold.bone('lead', (TIP, H - 32, 0))
        part(lead, side, .3, 1.8, 31.4, 37.6, .75, graph)
        part(lead, side, .5, 1.5, 37.4, 39.2, .5, graph)
        part(lead, side, .75, 1.25, 39, 40, .25, graph)
        m.foot(lead, (TIP, H - 40, 0))
        part(snap, side, -.35, 3.6, 11.6, 15.6, 1.85, dark, rot=(0, 0, -5)).art('north south', """
#..#
....
....
#..#
""", {'#': '+3'}, at=(0, 0))                                                  # the bent place, hammered straight. Nearly.

# ---------------------------------------------------------------- hinge: yoke, a wing nut worn like a bow tie, a knurled wheel behind
yoke = hips.bone('yoke', (0, H, 0))
for z in (-2.8, 1.9):
    yoke.cube((-1.5, H - 1.7, z), (3, 5, .9), dark)
yoke.cube((-1.8, H + 2.8, -2.8), (3.6, 1.2, 5.6), dark)
screw = hips.bone('screw', (0, H, 0))
wing = screw.bone('wing', (0, H, -3.4))
wing.cylinder((0, H, -3.4), 1.3, 1.6, clean, sides=6, axis='z')
for s in (-1, 1):
    wing.box((s * 2.2, H, -3.5), (2.4, 1.6, .8), clean)
    wing.box((s * 3.7, H, -3.55), (1.6, 3.2, .7), clean, rot=(0, s * 14, 0))
screw.cylinder((0, H, 3.3), 2.5, 1.1, clean, axis='z')
screw.box((0, H, 3.4), (1, 3.6, 1.2), dark)

# ---------------------------------------------------------------- neck and the protractor, pleated and worn as a ruff
Y = H + 3.8
neck = hips.bone('neck', (0, Y, 0), (0, 20, 0))                              # walking turns it back to the front
stem = neck.bone('stem', (0, Y, 0))                                           # actions bend it
stem.cylinder((0, Y + 1.4, 0), 1.2, 4, dark, sides=6)
C = (0, Y + .7, .8)
collar = stem.bone('collar', C, (46, 0, 0))
TICK = """
,,,
#.%
...
...
"""
for i in range(-6, 7):                                                        # one pleat every 15 degrees
    collar.cube((-1.35, C[1] + 5.9, C[2] - .5), (2.7, 4, 1), bone, rot=(0, 15 if i % 2 else -15, 15 * i), pivot=C,
                faces={'up': brass}).art('north south', TICK if i % 3 else TICK.replace('...', '#..'), {',': (BRASS, '-1'), '#': INK, '%': '-2'}, at=(0, 0))
collar.box((0, C[1] - .2, C[2]), (19.6, 1.9, 1.5), brass)
collar.cylinder(C, 1.8, 2, clean, sides=6, axis='z')
pointer = collar.bone('pointer', C)
for z in (-1.2, 1.2):
    pointer.box((0, C[1] + 3.8, C[2] + z), (1, 7.6, .5), blued)
    pointer.box((0, C[1] + 5.6, C[2] + z), (1.8, 1.8, .4), blued, rot=(0, 0, 45))
glow = pointer.bone('tick_glow', C)
glow.box((0, C[1] + 8, C[2]), (1, 3, 2.2), mat.flat('#d6fff2', glow=1.0))
m.hide('tick_glow')

# ---------------------------------------------------------------- head: an ivory mask in a brass hood
Q = Y + 2.6
head = stem.bone('head', (0, Q, 0), (0, 0, 2))
head.cube((-2, Q - .3, -1.8), (4, 1.6, 3.8), dark)
head.soft((-3.6, Q + .9, -2.6), (7.2, 7.4, 6), brass, r=1, axes='xyz')
mask = head.cube((-4, Q + 2, -4), (8, 4.6, 1.8), face_)
head.cube((-3.5, Q + 6.4, -3.7), (7, 2, 1.8), face_, rot=(6, 0, 0))
head.cube((-3, Q - .2, -4.1), (6, 2.4, 1.8), face_)
head.cube((-1.5, Q - 1.7, -4.3), (3, 1.7, 1.6), face_, rot=(5, 0, 0))
for s in (-1, 1):
    head.cylinder((s * 3.9, Q + 4.6, .8), 1.7, 1.2, brass, sides=6, axis='x')
    head.box((s * 4.4, Q + 4.6, .8), (.8, 1.4, 1.4), dark, rot=(45, 0, 0))
head.cube((-.5, Q + 2.3, -5.5), (1, 4.6, 1.8), face_, rot=(17, 0, 0))         # a gnomon for a nose
head.cube((-.5, Q + 1.9, -6.3), (1, 1.2, 2.4), face_)
E = (2.1, Q + 4.7)
eye_r = head.bone('eye_r', (E[0], E[1], -4))
eye_r.box((E[0], E[1], -4), (4, 4, .7), face_).art('north', """
.ww.
wKKw
wKKw
.ww.
""", {'w': '#fbf6e6', 'K': INK}, at=(0, 0))
eye_l = head.bone('eye_l', (-2, Q + 4.3, -4))
eye_l.cube((-3.5, Q + 3.4, -4.3), (3, 2, .6), face_).art('north', """
KKK
wKw
""", {'w': '#fbf6e6', 'K': INK}, at=(0, 0))
lid = head.bone('lid_l', (-2, Q + 6.4, -4))
lid.cube((-3.7, Q + 4.7, -4.7), (3.3, 1.7, 1), brass)
mono = head.bone('monocle', (4.7, E[1], -4.4))
mono.ring((E[0], E[1], -4.8), 2.6, 1, .8, clean, sides=8, axis='z')
mono.cube((4.4, E[1] - .6, -5.1), (1, 1.2, 1.1), dark)
glass = mono.bone('glass', (E[0], E[1], -4.8))
glass.box((E[0], E[1], -4.8), (3.8, 3.8, .2), mat.glass('#b4dcd2', alpha=.08, rim=.16, glint=False))
m.glassy('glass')
brow = head.bone('brow', (0, Q + 7, -4))
brow.cube((-4.6, Q + 6.7, -4.9), (9.2, .9, 1.3), ink, rot=(0, 0, 8))
for n, s in (('l', -1), ('r', 1)):
    cal = head.bone('caliper_' + n, (0, Q + 1.3, -4.6))
    p = [(0, Q + 1.2, -4.8), (s * 3.2, Q + 1.7, -4.9), (s * 4.7, Q - .4, -4.7), (s * 3.7, Q - 2.6, -4.5)]
    for a, b, t in zip(p, p[1:], (.9, .8, .7)):
        cal.limb(a, b, (t, t), blued, grow=.3)
head.box((0, Q + 1.2, -4.9), (1.4, 1.4, 1.2), clean, rot=(0, 0, 45))
head.cube((-3.2, Q + 8, -2.2), (6.4, .9, 5.2), dark)
head.cube((-2.5, Q + 2, 3.1), (5, 5.6, .7), brass).art('south', """
.....
.###.
.....
.###.
.....
.###.
""", {'#': (DARKB, 0)}, at=(0, 0))                                               # a grille, calm: nobody may mistake his back for his front
knob = head.bone('knob', (0, Q + 8.8, .4), (-4, 0, 6))
knob.cylinder((0, Q + 9.1, .4), 1, 1.2, dark, sides=6)
knob.cylinder((0, Q + 10.6, .4), 1.7, 2.2, clean)
knob.cylinder((0, Q + 11.9, .4), 1, .7, dark, sides=6)

ch = mono.chain('link', 5, (5, E[1] - .5, -4.6), lambda i: (1, .3, 1.6) if i % 2 else (.3, .8, 1.6), lambda i: clean if i % 2 else dark, axis='-y', first=(4, 0, 6), curve=(0, 0, 1), overlap=.3,
                spring=dict(stiffness=34, damping=4.5, gravity=.7, drag=1.0, max=55))
bob = ch[-1]
f = ch[-1].pivot
bob.cube((f[0] - .8, f[1] - 2.6, f[2] - .8), (1.6, 1.3, 1.6), clean)
bob.cube((f[0] - .5, f[1] - 3.8, f[2] - .5), (1, 1.4, 1), steel)

# ---------------------------------------------------------------- mourning band
sl = m['snap_l']
part(sl, -1, -.3, 4.5, 5.2, 7.8, 2, cloth)
part(sl, -1, 4.3, 5.7, 5.5, 7.4, 1, cloth, rot=(0, 0, 12))
for k, (nn, x, z, seg, first) in enumerate((('tail_a', -5.2, .4, 5, (-14, 0, -20)), ('tail_b', -5, -.6, 4, (8, 0, -34)))):
    sl.chain(nn, seg, (x, H - 6.4, z), (0, 2.6 - .4 * k, 3.4), lambda i, s=seg: rag if i == s - 1 else cloth, axis='-y', first=first, curve=(-3, 0, 5), overlap=.2,
             spring=dict(stiffness=38, damping=8, gravity=.35, drag=.8, max=24, inertia=.3))

# verdigris only where sea water sat: under the knees, in the hinge, at the root of the needle
for c, r, bones in (((-8.4, 15.6, -1), (3, 1.3, 5), ['flex_l']), ((10.2, 14.2, 1.4), (2.2, 1.1, 1.6), ['holder_r']),
                    ((1.6, 41.4, 2), (3, 1.6, 3), ['yoke', 'snap_l', 'snap_r']), ((-9, 42.8, -1), (2, 1.4, 3), ['collar']), ((-3.4, 51.4, 4), (1.8, 2.6, 3), ['head'])):
    m.decal(ball(c, r), ramp=VERDI, bones=bones, mats=[brass, dark, clean], halo=-.06)
for p, k, r in (((2.2, 40.6, 2.4), 1.4, 20), ((1.1, 41.7, 2.5), 1, -15), ((1.3, 39.7, 2.4), 1, 40)):      # barnacles where nobody ever looks
    m['yoke'].cube(p, (k, k, k), limpet, rot=(0, r, 12))

m.look('head', .7, .6)
m.look('stem', .2, .15)
m.aim('stem')
m.socket('muzzle', 'lead', (TIP, H - 40, 0))
m.socket('head', 'head', (0, Q + 4.5, -1))
m.socket('chest', 'hips', (0, H, 0))
m.socket('overhead', 'root', (0, 62, 0))
m.socket('feet', 'root', (0, 0, 0))
m.socket('needle', 'flex_l', (-TIP, H - 40, 0))


# ================================================================ animation
# Layers: root > body (actions) > sway > hips > legs + neck (walking). snap_* and flex_* sit inside leg_* and shin_*, so a shot can
# close the legs while the walk below goes on. Feet are nailed down with the little solver here: straight legs first, knee only if needed.
LOCO = ['sway', 'hips', 'neck', 'leg_l', 'leg_r', 'shin_l', 'shin_r']
ACT = ['body', 'stem', 'head', 'snap_l', 'snap_r', 'flex_l', 'flex_r']
REACH = 39.95
SIDE = {'l': -1, 'r': 1}
P0 = {'l': np.array(m['flex_l'].at((-TIP, H - 40, 0))), 'r': np.array(m['lead'].at((TIP, H - 40, 0)))}
for q in P0.values():
    q[1] = 0
YAW = m['hips'].rot[1]


def curve(c, keys):
    """Scalar or vector keys [(t, value, ease)] -> function of time with the clip's own easing."""
    k = {}
    for e in keys:
        k[round(float(e[0]), 5)] = (np.broadcast_to(np.asarray(e[1], float), 3).copy(), e[2] if len(e) > 2 else 'smooth')
    return lambda ts: c._interp(k, np.asarray(ts, float)) if len(k) > 1 or c.loop else np.tile(k[min(k)][0], (len(ts), 1))


def times(c):
    return np.linspace(0, c.length, max(int(round(c.length * 60)), 12) + 1)


def solve(c, n, target, axis='z', bow=1):
    """Turn leg n so that its point is at target(ts) (model space, absolute). axis z: the knee bows sideways, x: forwards."""
    ts = times(c)
    sd = SIDE[n]
    M = np.linalg.inv(c._world('hips', ts))
    t = np.einsum('nij,nj->ni', M, np.concatenate([target(ts), np.ones((len(ts), 1))], 1))[:, :3] - np.array(m['hips'].pivot)
    K, T = np.array([sd * 1.9, -KNEE, 0]), np.array([sd * TIP, -40., 0])
    bs = np.linspace(0, 150, 1501)
    r = np.radians(bs) * (-sd if axis == 'z' else -1) * bow
    d = T - K
    if axis == 'z':
        v = np.stack([K[0] + d[0] * np.cos(r) - d[1] * np.sin(r), K[1] + d[0] * np.sin(r) + d[1] * np.cos(r), 0 * r], -1)
    else:
        v = np.stack([K[0] + d[0] + 0 * r, K[1] + d[1] * np.cos(r), d[1] * np.sin(r)], -1)
    L = np.linalg.norm(v, axis=1)
    i0 = int(L.argmax())
    D = np.linalg.norm(t, axis=1)
    miss = (D - L[i0]).max()
    if miss > .35:
        print('  %s: leg %s is %.1f short at %.2f s' % (c.name, n, miss, ts[int((D - L[i0]).argmax())]))
    b = np.interp(-D, -L[i0:], bs[i0:])
    j = np.interp(b, bs, r)
    V = np.stack([np.interp(b, bs, v[:, k]) for k in range(3)], -1)
    rho, a = np.hypot(V[:, 1], V[:, 2]), np.arctan2(V[:, 2], -V[:, 1])
    rx = a - np.arcsin(np.clip(t[:, 2] / rho, -1, 1))
    y = V[:, 1] * np.cos(rx) - V[:, 2] * np.sin(rx)
    rz = np.unwrap(np.arctan2(t[:, 1], t[:, 0]) - np.arctan2(y, V[:, 0]))
    rz = (np.degrees(rz) - m['leg_' + n].rot[2])
    rz -= 360 * np.round(rz[0] / 360)
    z = np.zeros(len(ts))
    c.fixed[('leg_' + n, 'rot')] = (ts, np.stack([np.degrees(rx), z, rz], -1))
    c.fixed[('shin_' + n, 'rot')] = (ts, np.stack([z, z, np.degrees(j)] if axis == 'z' else [np.degrees(j), z, z], -1))


def feet(c, l=((0, (0, 0, 0)),), r=((0, (0, 0, 0)),), **kw):
    """Both points on tracks, given as offsets from where they stand at rest."""
    for n, k in (('l', l), ('r', r)):
        f = curve(c, k)
        solve(c, n, lambda ts, f=f, n=n: P0[n] + f(ts), **kw)
    return c


def compass(c, angle, lift=((0, 0),)):
    """Open and close straight legs: angle of each leg from the vertical, the hinge follows so that the points stay on the floor."""
    a, y = curve(c, angle), curve(c, lift)
    c.add('leg_l', lambda ts: np.stack([0 * ts, 0 * ts, 15 - a(ts)[:, 0]], -1))
    c.add('leg_r', lambda ts: np.stack([0 * ts, 0 * ts, a(ts)[:, 0] - 16], -1))
    c.add('sway', lambda ts: np.stack([0 * ts, 40 * np.cos(np.radians(a(ts)[:, 0])) - H + y(ts)[:, 0], 0 * ts], -1), 'pos')
    return c


def whole(c):
    """Full-body clip: also silence every walking and action bone it does not use."""
    have = {b for b, ch in c.channels() if ch == 'rot'}
    for b in LOCO + ACT:
        if b not in have:
            c.rot(b, {0: (0, 0, 0)})
    if ('sway', 'pos') not in c.channels():
        c.pos('sway', {0: (0, 0, 0)})
    if ('body', 'pos') not in c.channels():
        c.pos('body', {0: (0, 0, 0)})
    return c


def tick(c, bone, steps, d=.07, ease='out_back', channel='rot', home=None):
    """Clockwork: stands dead still, then jumps. steps = [(t, value)]."""
    q, last = [(0, steps[0][1] if home is None else home)], steps[0][1] if home is None else home
    for t, v in steps if home is not None else steps[1:]:
        q += [(t, last, 'linear'), (t + d, v, ease)]
        last = v
    getattr(c, channel)(bone, q)
    return c


def click(c, *ts, amp=16, d=.05):
    """The caliper opens and shuts: his only way of clearing his throat."""
    for t in ts:
        for n, s in (('l', -1), ('r', 1)):
            c.rot('caliper_' + n, [(t, (0, 0, 0), 'linear'), (t + d, (0, 0, s * amp), 'out_quad'), (t + d * 1.8, (0, 0, s * amp), 'linear'), (t + d * 2.8, (0, 0, 0), 'in_quad')])
    return c


def blink(c, *ts, hold=.06):
    for t in ts:
        c.scale('lid_l', [(t, 1, 'linear'), (t + .05, (1, 2.1, 1), 'out_quad'), (t + .05 + hold, (1, 2.1, 1), 'linear'), (t + .16 + hold, 1, 'in_out_sine')])
    return c


# ---------------------------------------------------------------- idle: he does not breathe. He measures.
c = m.clip('idle', 5.0, loop=True)
c.sway('sway', 'x', .5, 5, channel='pos', bias=-.2).sway('stem', 'z', .7, 5, phase=.1).sway('stem', 'x', .6, 2.5, phase=.3)
tick(c, 'head', [(0, (0, 0, 0)), (.50, (0, -11, 0)), (.80, (0, -22, 0)), (1.10, (0, -33, 0)), (2.10, (0, 0, 0)), (2.75, (-16, -14, 0)), (3.55, (-16, -20, 4)), (4.20, (-6, -8, 0)), (4.50, (0, 0, 0))])
c.pos('monocle', [(0, 0), (1.45, 0, 'linear'), (1.55, (0, 0, -.9), 'out_quad'), (1.75, (0, 0, -.3), 'in_out_sine'), (1.9, (0, 0, -.3), 'linear'), (2.0, 0)])
c.rot('brow', [(0, 0), (1.4, 0, 'linear'), (1.5, (0, 0, 3), 'out_back'), (2.0, (0, 0, 3), 'linear'), (2.15, 0), (3.3, 0, 'linear'), (3.36, (0, 0, -3), 'out_back'), (4.2, (0, 0, -3)), (4.4, 0)])
blink(c, 1.9, 4.42)
click(c, 2.35, 3.62, amp=13)
c.pos('sway', [(0, 0), (2.85, 0), (3.14, (2.6, -1.7, .9), 'in_out_sine'), (3.75, (2.6, -1.7, .9), 'linear'), (3.92, (1.2, -1.4, .4)), (4.08, 0, 'in_out_sine')])
feet(c, r=[(0, 0), (2.85, 0), (3.02, (3.2, 3.2, 1.2), 'in_out_sine'), (3.14, (4.8, 0, 1.8), 'in_cubic'), (3.75, (4.8, 0, 1.8), 'linear'), (3.9, (2, 2.6, .8), 'in_out_sine'), (4.02, 0, 'in_cubic')])


# ---------------------------------------------------------------- walking: one point stays, the whole instrument turns on it, like stepping off miles on a chart
def gait(c, d, w=6.5, arc=11, lift=2.6, duty=.54, follow=.3, low=0, lean=(0, 0), S=None, soft=1.5):
    """d = direction of travel. w = distance of each track from the middle line, arc = how far the free leg swings around."""
    S = S or m.stride * 16
    f, r = np.array([d[0], 0, d[1]], float), np.array([-d[1], 0, d[0]], float)

    def foot(n, ts):
        ph = (ts / c.length - (0 if n == 'l' else .5)) % 1.0
        D = S * duty
        x = np.clip((ph - duty) / (1 - duty), 0, 1)
        k = -S * (1 - duty)
        s = np.where(ph < duty, D * (.5 - ph / duty), -D / 2 * (2 * x**3 - 3 * x**2 + 1) + k * (x**3 - 2 * x**2 + x) + D / 2 * (-2 * x**3 + 3 * x**2) + k * (x**3 - x**2))
        b = np.where(ph < duty, 0, np.sin(np.pi * x) ** 1.2)
        up = np.where(ph < duty, 0, np.sin(np.pi * x ** .85) ** .55)
        side = (1 if n == 'r' else -1) * (w + arc * b)
        return f * s[:, None] + r * side[:, None] + np.array([0, 1, 0]) * (lift * up)[:, None], ph < duty

    def hinge(ts):
        """Height that keeps the standing legs straight, smoothed over the loop."""
        g = np.arange(240) / 240 * c.length
        a, da = foot('l', g)
        b, db = foot('r', g)
        mid = (a + b) / 2 * follow
        mid[:, 1] = 0
        hh = [np.where(on, 0, 0) + p[:, 1] + np.sqrt(np.maximum(REACH ** 2 - ((p - mid)[:, [0, 2]] ** 2).sum(1), 1)) for p, on in ((a, da), (b, db))]
        h = np.minimum(*hh)
        ker = np.exp(-.5 * (np.arange(-40, 41) / (240 * .02 * soft)) ** 2)
        low_ = np.array([np.roll(h, i) for i in range(-6, 7)]).min(0)
        h = np.convolve(np.concatenate([low_, low_, low_]), ker / ker.sum(), 'same')[240:480] - low
        out = mid.copy()
        out[:, 1] = h - H
        return np.stack([np.interp(ts, np.append(g, c.length), np.append(out[:, i], out[0, i])) for i in range(3)], -1)

    def yaw(ts):
        g = np.arange(241) / 240 * c.length
        v = foot('r', g)[0] - foot('l', g)[0]
        a = np.degrees(np.unwrap(np.arctan2(-v[:, 2], v[:, 0])))
        return np.interp(ts, g, a - 360 * np.round(a.mean() / 360)) - YAW

    c.add('sway', hinge, 'pos')
    c.rot('sway', {0: (lean[0], 0, lean[1])})
    c.add('hips', lambda ts: np.stack([0 * ts, yaw(ts), 0 * ts], -1))
    c.add('neck', lambda ts: np.stack([0 * ts, -yaw(ts), 0 * ts], -1))
    for n in 'lr':
        solve(c, n, lambda ts, n=n: foot(n, ts)[0])
    return c


def stride_face(c, lean=0):
    """The head sails on, level and silent. Only the instruments report every step."""
    L = c.length
    for t in (0, L / 2):
        c.mark('step', t)
    c.sway('stem', 'x', 1.6, L / 2, phase=.1, bias=lean).sway('head', 'x', 1.2, L / 2, phase=.3, bias=-lean * .8)
    for n, s in (('l', -1), ('r', 1)):
        c.rot('caliper_' + n, [(0, (0, 0, s * 9)), (L * .16, 0, 'in_quad'), (L * .44, 0, 'linear'), (L * .5, (0, 0, s * 9), 'out_quad'), (L * .66, 0, 'in_quad'), (L * .94, 0, 'linear')])
    return c


c = m.clip('run', .72, loop=True)
stride_face(gait(c, (0, -1), lean=(-7, 0)), lean=-3)
c = m.clip('run_back', .72, loop=True)
stride_face(gait(c, (0, 1), w=-6.5, arc=-11, lean=(6, 0)), lean=4)
c = m.clip('strafe_l', .72, loop=True)
stride_face(gait(c, (-1, 0), w=0, arc=13, follow=.35, lean=(0, 6)))
c = m.clip('strafe_r', .72, loop=True)
stride_face(gait(c, (1, 0), w=0, arc=13, follow=.35, lean=(0, -6)))
c = m.clip('crossing', 1.0, loop=True)
stride_face(gait(c, (0, -1), w=11, arc=20, lift=25, duty=.56, follow=.35, low=.5, lean=(-4, 0), soft=5), lean=-2)


# ---------------------------------------------------------------- in the air he is a dart; on the ground a tripod short of one leg
c = m.clip('air', 1.0, loop=True)
compass(c, [(0, 5), (.5, 8), (1.0, 5)], [(0, 1.5)])
c.sway('hips', 'y', 16, 1.0).sway('neck', 'y', -16, 1.0).rot('sway', {0: (5, 0, 0)}).sway('sway', 'z', 2.5, 1.0, phase=.2)
c.rot('leg_r', {0: (-14, 0, 0)}).rot('shin_r', {0: (-16, 0, 0)}).rot('leg_l', {0: (4, 0, 0)}).sway('leg_r', 'x', 4, .5)
c.rot('stem', {0: (-6, 0, 0)}).rot('head', {0: (-14, 0, 0)}).sway('head', 'z', 1.5, .5).sway('collar', 'x', 5, .5, bias=9)
c.rot('caliper_l', {0: (0, 0, -10)}).rot('caliper_r', {0: (0, 0, 10)})
whole(c)

c = m.clip('land', .40)
compass(c, [(0, 7), (.06, 27, 'out_quad'), (.13, 25, 'linear'), (.24, 13, 'in_out_sine'), (.30, 16.2, 'out_quad'), (.40, 15.5)], [(0, 1.5), (.05, -1, 'out_quad'), (.13, -.6), (.2, .4), (.3, 0), (.4, 0)])
c.rot('stem', [(0, (-4, 0, 0)), (.09, (-15, 0, 0), 'out_quad'), (.22, (6, 0, 0)), (.40, 0)]).rot('head', [(0, (-8, 0, 0)), (.12, (-22, 0, 3), 'out_quad'), (.27, (8, 0, 0)), (.40, 0)])
c.rot('collar', [(0, (8, 0, 0)), (.08, (-16, 0, 0), 'out_quad'), (.2, (10, 0, 0)), (.40, 0)]).rot('monocle', [(0, 0), (.08, 0, 'linear'), (.15, (0, -34, 0), 'out_quad'), (.3, 0, 'in_quad')])
c.mark('step', .05)
whole(c)

# dodge: a small circle drawn at a dead run, the face never turns
c = m.clip('dodge', .50)
c.rot('body', [(0, 0), (.09, (-15, 0, 0), 'out_quad'), (.34, (-12, 0, 0)), (.50, 0)])
c.rot('hips', [(0, 0), (.05, (0, -22, 0), 'out_quad'), (.40, (0, 368, 0), 'in_out_sine'), (.46, (0, 360, 0)), (.4601, 0, 'hold'), (.50, 0)])
c.add('neck', lambda ts, h=curve(c, [(0, 0), (.05, -22, 'out_quad'), (.40, 368, 'in_out_sine'), (.46, 360), (.4601, 0, 'hold'), (.5, 0)]): np.stack([0 * ts, -h(ts)[:, 0], 0 * ts], -1))
c.rot('leg_l', [(0, 0), (.08, (0, 0, 13), 'out_quad'), (.36, (0, 0, 13), 'linear'), (.48, 0)]).rot('leg_r', [(0, 0), (.08, (0, 0, -9), 'out_quad'), (.20, (0, 0, 34)), (.34, (0, 0, 26)), (.45, (0, 0, -3)), (.50, 0)])
c.pos('sway', [(0, 0), (.06, (0, -2, 0), 'out_quad'), (.15, (0, 3.2, 0)), (.34, (0, 2.6, 0)), (.45, (0, -.6, 0)), (.5, 0)])
c.rot('stem', [(0, 0), (.12, (12, 0, 0)), (.38, (8, 0, 0)), (.50, 0)]).rot('collar', [(0, 0), (.2, (22, 0, 0)), (.42, (-8, 0, 0)), (.5, 0)])
whole(c)

# ---------------------------------------------------------------- charge: a spring being loaded. Everything points at the target.
AIMED = {'body': dict(rot=(-9, 0, 0), pos=(0, -3.4, 0)), 'stem': (-19, 5, 0), 'head': (22, -5, -3), 'collar': (-20, 0, 0), 'snap_l': (0, 0, -23), 'snap_r': (0, 0, 23), 'flex_l': (0, 0, 46), 'flex_r': (0, 0, -46),
         'brow': dict(rot=(0, 0, -5), pos=(0, -.6, 0)), 'caliper_l': (0, 0, -13), 'caliper_r': (0, 0, 13)}
m.pose('aimed', AIMED)
c = m.clip('charge', 1.2, loop=True)
c.key(0, 'aimed')
c.scale('lid_l', {0: (1, 1.35, 1)})
for b, s, p in (('snap_l', -1, 0), ('snap_r', 1, .3), ('flex_l', 1, .1), ('flex_r', -1, .45)):
    c.sway(b, 'z', .7 * s, .1, phase=p).sway(b, 'z', 1.6 * s, .6, phase=p)
c.sway('stem', 'x', 1.2, .6, phase=.1).sway('stem', 'z', .5, .1)
tick(c, 'monocle', [(0, (0, 0, -1.5)), (.25, (0, 0, -2.1)), (.45, (0, 0, -1.6)), (.95, (0, 0, -1.5))], channel='pos')
tick(c, 'head', [(0, (22, -5, -3)), (.40, (20, -8, -3)), (.62, (24, -2, -3)), (1.0, (22, -5, -3))], d=.05)

# primary: both points clap together, the graphite leg flicks the shot away, and the shock climbs to the hat
m.pose('shut', {'body': dict(rot=(1, 0, 0), pos=(0, 1.6, -1)), 'stem': (-9, 3, 0), 'head': (-6, -3, 0), 'collar': (-22, 0, 0), 'snap_l': (-4, 0, 13), 'snap_r': (22, 26, -13), 'flex_l': (0, 0, 0), 'flex_r': (40, 0, 0),
                'brow': dict(rot=(0, 0, -5), pos=(0, -.6, 0)), 'caliper_l': (0, 0, 6), 'caliper_r': (0, 0, -6)})
m.pose('recoil', {'body': dict(rot=(5, 0, 0), pos=(0, 3.4, 3.2)), 'stem': (17, -6, 0), 'head': (13, 5, 4), 'collar': (24, 0, 0), 'snap_l': (6, 0, 11), 'snap_r': (38, 30, -8), 'flex_l': (-6, 0, 0), 'flex_r': (10, 0, 0),
                  'brow': dict(rot=(0, 0, 7), pos=(0, .5, 0)), 'caliper_l': (0, 0, -22), 'caliper_r': (0, 0, 22)})
m.pose('spread', {'body': dict(rot=(-1, 0, 0), pos=(0, -.9, 0)), 'stem': (-5, 1, 0), 'head': (-6, 0, 0), 'collar': (-8, 0, 0), 'snap_l': (0, 0, -4), 'snap_r': (0, 0, 4), 'flex_l': (0, 0, 3), 'flex_r': (0, 0, -3),
                  'brow': dict(rot=(0, 0, -2), pos=(0, -.2, 0)), 'caliper_l': (0, 0, 3), 'caliper_r': (0, 0, -3)})
c = m.clip('primary', .35)
c.key(0, 'aimed', amount=.6).key(.05, 'shut', 'in_quad').key(.10, 'recoil', 'out_cubic').key(.15, 'recoil', 'linear', amount=.9).key(.25, 'spread', 'in_out_sine').key(.35, 'rest', 'in_out_sine')
c.rot('monocle', [(0, 0), (.06, 0, 'linear'), (.13, (0, -38, 0), 'out_quad'), (.24, (0, -30, 0)), (.31, 0, 'in_quad')]).pos('monocle', [(0, (0, 0, -1.2)), (.05, 0, 'in_quad')])
c.pos('knob', [(0, 0), (.06, 0, 'linear'), (.11, (0, 1.1, 0), 'out_quad'), (.2, 0, 'in_quad')]).shake('snap_r', (0, 0, 4), freq=22, start=.12, end=.33).mark('fire', .05)

# secondary: the wing nut whips round half a turn and bites
c = m.clip('secondary', .30)
c.rot('wing', [(0, 0), (.06, (0, 0, 24), 'out_quad'), (.14, (0, 0, -188), 'in_quad'), (.19, (0, 0, -180), 'out_quad'), (.1901, 0, 'hold')])
c.pos('wing', [(0, 0), (.06, (0, 0, -.8), 'out_quad'), (.14, 0, 'in_quad')])
c.key(0, 'rest').key(.07, {'stem': (9, 0, -7), 'head': (8, 0, -8), 'snap_l': (0, 0, -9), 'snap_r': (0, 0, 9), 'flex_l': (0, 0, 13), 'flex_r': (0, 0, -13), 'collar': (10, 0, 0), 'body': dict(rot=(2, 0, 0), pos=(0, -1.2, 0))}, 'out_quad')
c.key(.14, {'stem': (-15, 0, 4), 'head': (-14, 0, 9), 'snap_l': (0, 0, 7), 'snap_r': (0, 0, -7), 'flex_l': (0, 0, 0), 'flex_r': (0, 0, 0), 'collar': (-20, 0, 0), 'body': dict(rot=(-3, 0, 0), pos=(0, 1.0, 0))}, 'in_quad')
c.key(.19, {'stem': (-10, 0, 2), 'head': (-9, 0, 5), 'snap_l': (0, 0, 5), 'snap_r': (0, 0, -5), 'flex_l': (0, 0, 0), 'flex_r': (0, 0, 0), 'collar': (10, 0, 0), 'body': dict(rot=(-2, 0, 0), pos=(0, .8, 0))}).key(.30, 'rest', 'out_sine')
click(c, .13, amp=18)
c.mark('lock', .14)

# reload: he looks at the point, and a hand nobody can see clicks the button on his head three times
c = m.clip('reload', 1.80)
HOLD = {'snap_r': (30, 24, 7), 'flex_r': (16, 0, 0), 'body': dict(rot=(0, 0, 3), pos=(-1.2, 0, 0)), 'stem': (-8, -12, -5), 'head': (-16, -20, -9), 'collar': (-6, 0, 0)}
m.pose('inspect', HOLD)
c.key(0, 'rest').key(.30, 'inspect', 'out_back').key(1.42, 'inspect', 'linear').key(1.58, {'snap_r': (-6, 0, -1), 'flex_r': (0, 0, 0), 'body': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'stem': (5, 0, 0), 'head': (7, 0, 0), 'collar': (6, 0, 0)}, 'in_cubic')
c.key(1.80, 'rest', 'in_out_sine')
c.rot('monocle', [(0, 0)]).pos('monocle', [(0, 0), (.3, 0), (.42, (0, 0, -1.6), 'out_back'), (1.4, (0, 0, -1.6), 'linear'), (1.55, 0)])
kn, he, le, st = [(0, 0)], [(0, 0)], [(0, 0)], [(0, 0)]
for t in (.55, .95, 1.35):
    kn += [(t - .07, 0, 'linear'), (t, (0, -1.9, 0), 'in_cubic'), (t + .05, (0, -1.9, 0), 'linear'), (t + .13, (0, .5, 0), 'out_quad'), (t + .2, 0)]
    he += [(t - .04, 0, 'linear'), (t + .02, (0, -.9, 0), 'out_quad'), (t + .16, 0, 'out_back')]
    le += [(t, 0, 'linear'), (t + .03, (0, -.8, 0), 'out_quad'), (t + .14, 0)]
    c.shake('snap_r', (5, 0, 3), freq=16, start=t, end=t + .25)
    c.mark('click', t)
c.pos('knob', kn).pos('head', he).pos('holder_r', le)
click(c, 1.46, amp=14)
blink(c, .42, 1.52)
c.mark('done', 1.57)

# ---------------------------------------------------------------- a1: needle in, the rest of him goes round it. The centre is on his LEFT.
c = m.clip('a1', .60)
c.rot('sway', [(0, 0), (.06, (4, 0, -8), 'out_quad'), (.13, (-4, 0, 20), 'in_quad'), (.34, (-7, 0, 27)), (.48, (-3, 0, 18)), (.56, (2, 0, -5)), (.60, 0)])
c.pos('sway', [(0, 0), (.06, (3, .6, 0), 'out_quad'), (.13, (-2, -11, 0), 'in_quad'), (.34, (3, -13.5, 0)), (.48, (1, -9, 0)), (.56, (0, -1, 0)), (.60, 0)])
c.rot('hips', [(0, 0), (.13, (0, 14, 0), 'out_quad'), (.34, (0, 5, 0)), (.5, (0, 6, 0)), (.60, 0)]).rot('neck', [(0, 0), (.13, (0, -14, 0), 'out_quad'), (.34, (0, -5, 0)), (.5, (0, -6, 0)), (.6, 0)])
c.rot('stem', [(0, 0), (.13, (-6, 16, -8), 'out_quad'), (.34, (-4, 24, -14)), (.5, (4, 6, -6)), (.6, 0)]).rot('head', [(0, 0), (.13, (0, 14, -8), 'out_quad'), (.34, (0, 24, -8)), (.5, (0, 8, 4)), (.6, 0)])
c.rot('collar', [(0, 0), (.2, (20, 0, 0)), (.5, (10, 0, 0)), (.57, (-12, 0, 0)), (.6, 0)])
feet(c, l=[(0, 0), (.06, (4, 9, 1), 'out_quad'), (.13, (-15, -1, 3.6), 'in_quad'), (.34, (-13, -1, 3.6)), (.46, (-13, -1, 3.6), 'linear'), (.54, (-3, 2.5, 1)), (.58, 0, 'in_quad')],
     r=[(0, 0), (.08, (1, 1, 0)), (.18, (16, 0, 1)), (.34, (20, 0, 5)), (.46, (14, 0, 2)), (.54, 0, 'out_quad')])
whole(c)
c.mark('plant', .13).mark('hit', .34).mark('release', .48)

# a2: a court bow with the leg drawn back, and the line comes out of the floor with it
c = m.clip('a2', .80)
c.rot('hips', [(0, 0), (.36, (0, 54, 0), 'in_out_sine'), (.45, (0, 54, 0), 'linear'), (.62, (0, -8, 0), 'in_out_quad'), (.80, 0)]).rot('neck', [(0, 0), (.36, (0, -54, 0), 'in_out_sine'), (.45, (0, -54, 0), 'linear'), (.62, (0, 8, 0), 'in_out_quad'), (.80, 0)])
c.pos('sway', [(0, 0), (.16, (0, -.6, 1.5), 'out_quad'), (.36, (0, -7, 0), 'in_out_sine'), (.44, (0, -7, 0), 'linear'), (.60, (.6, -4.6, 5), 'in_out_sine'), (.68, (.6, -3, 3.4)), (.80, 0)])
c.rot('stem', [(0, 0), (.16, (12, 0, 0), 'out_quad'), (.38, (-46, -10, 0), 'in_out_quad'), (.45, (-48, -10, 0), 'linear'), (.62, (14, 6, 0), 'in_out_sine'), (.80, 0)])
c.rot('head', [(0, 0), (.18, (12, 0, 0), 'out_quad'), (.41, (-26, -8, 0), 'in_out_quad'), (.47, (-24, -8, 0), 'linear'), (.66, (13, 10, 5), 'in_out_sine'), (.80, 0)])
c.rot('collar', [(0, 0), (.2, (12, 0, 0)), (.4, (-20, 0, 0)), (.52, (16, 0, 0)), (.8, 0)]).rot('sway', [(0, 0), (.38, (-8, 0, 0)), (.62, (5, 0, 0)), (.8, 0)])
feet(c, l=[(0, 0)], r=[(0, 0), (.20, (-3, 5, -14), 'in_out_sine'), (.36, (-6, 0, -28), 'in_quad'), (.45, (-6, 0, -28), 'linear'), (.62, (8, 0, 9), 'in_out_quad'), (.67, (8, 0, 9), 'linear'), (.74, (4, 1.6, 4)), (.80, 0, 'in_quad')], axis='z')
click(c, .43, amp=12)
whole(c)
c.mark('fire', .45).mark('drawn', .62)

# a3: flick. The eraser leaves the point of the graphite at the top of the kick
c = m.clip('a3', .60)
c.pos('sway', [(0, 0), (.14, (-3, -2.6, -2), 'out_quad'), (.24, (-7, .6, 3), 'in_out_quad'), (.32, (-7, .6, 3), 'linear'), (.48, (1, -1.2, 0)), (.60, 0)])
c.rot('hips', [(0, 0), (.14, (0, -14, 0), 'out_quad'), (.24, (0, 72, 0), 'in_out_quad'), (.32, (0, 80, 0)), (.48, (0, -4, 0)), (.60, 0)]).rot('neck', [(0, 0), (.14, (0, 14, 0), 'out_quad'), (.24, (0, -72, 0), 'in_out_quad'), (.32, (0, -80, 0)), (.48, (0, 4, 0)), (.60, 0)])
c.rot('stem', [(0, 0), (.14, (-20, 8, 0), 'out_quad'), (.25, (24, -8, 0), 'in_out_quad'), (.34, (22, -8, 0)), (.50, (-5, 0, 0)), (.60, 0)]).rot('head', [(0, 0), (.14, (10, -8, 0), 'out_quad'), (.28, (-14, 8, 5), 'in_out_quad'), (.36, (-12, 8, 5)), (.52, (-6, 0, 0)), (.60, 0)])
c.rot('collar', [(0, 0), (.14, (-16, 0, 0)), (.28, (24, 0, 0)), (.48, (-8, 0, 0)), (.6, 0)])
feet(c, l=[(0, 0)], r=[(0, 0), (.14, (4, 9, 16), 'out_quad'), (.19, (0, 5, -12), 'in_quad'), (.24, (-12, 27, -40), 'linear'), (.31, (-14, 31, -40), 'out_quad'), (.41, (-5, 12, -28), 'in_out_sine'), (.48, 0, 'in_quad')], axis='x')
whole(c)
c.mark('fire', .24)

# ---------------------------------------------------------------- ult: the circle. The needle is the exact middle of him, the head refuses to take part
CX, CZ = -P0['l'][0], -P0['l'][2]


def turning(c, keys, back):
    """Whirl everything around the needle, which stands in the exact centre of the entity. keys = body yaw in degrees."""
    c.rot('body', [(t, (0, v, 0), e) for t, v, e in keys])
    f = curve(c, [(t, v, e) for t, v, e in keys])
    c.add('neck', lambda ts: np.stack([0 * ts, -f(ts)[:, 0], 0 * ts], -1))
    return c


def compass_turn(c, angle, centre, lift=((0, 0),)):
    """Like compass(), but the needle walks to the middle of the entity (centre 0..1) and stays there while the angle changes."""
    a, w, y = curve(c, angle), curve(c, centre), curve(c, lift)
    c.add('leg_l', lambda ts: np.stack([0 * ts, 0 * ts, 15 - a(ts)[:, 0]], -1))
    c.add('leg_r', lambda ts: np.stack([0 * ts, 0 * ts, a(ts)[:, 0] - 16], -1))

    def pos(ts):
        r, k = np.radians(a(ts)[:, 0]), w(ts)[:, :1]
        p = k * np.array([CX, 0, CZ]) + k * OUT * (40 * np.sin(r) - 40 * np.sin(np.radians(15.5)))[:, None]
        p[:, 1] = 40 * np.cos(r) - H + y(ts)[:, 0]
        return p
    c.add('sway', pos, 'pos')


OUT = P0['r'] - P0['l']
OUT = OUT / np.linalg.norm(OUT)
c = m.clip('ult', 1.80)
turning(c, [(0, 0, 'linear'), (.20, -24, 'out_quad'), (1.20, 1080, 'in_quad'), (1.60, 1080, 'linear'), (1.6001, 0, 'hold')], 1.6)
compass_turn(c, [(0, 15.5), (.12, 11, 'out_quad'), (.21, 21, 'in_quad'), (.7, 25), (1.17, 33), (1.22, 20, 'out_quad'), (1.58, 20, 'linear'), (1.68, 13), (1.80, 15.5)],
             [(0, 0), (.20, 1, 'in_out_sine'), (1.60, 1, 'linear'), (1.80, 0, 'in_out_sine')], [(0, 0), (.12, 5, 'out_quad'), (.20, -1, 'in_quad'), (1.60, -1, 'linear'), (1.71, 2.4, 'out_quad'), (1.80, 0, 'in_quad')])
c.rot('stem', [(0, 0), (.14, (6, 0, 0)), (.22, (-6, 0, 0), 'in_quad'), (1.19, (7, 0, 0)), (1.22, (-9, 0, 0), 'out_quad'), (1.34, 0, 'settle'), (1.8, 0)])
c.rot('head', [(0, 0), (.14, (8, 0, 0)), (.24, (-10, 0, 0), 'in_quad'), (1.0, (-5, 0, 0)), (1.2, (-5, 0, 0)), (1.45, (-5, 0, 0), 'linear'), (1.50, (3, 0, 9), 'out_back'), (1.66, (3, 0, 9), 'linear'), (1.74, 0, 'out_back')])
c.rot('collar', [(0, 0), (.25, (-10, 0, 0)), (1.18, (30, 0, 0), 'in_quad'), (1.25, (-14, 0, 0), 'out_quad'), (1.4, 0, 'settle'), (1.8, 0)])
click(c, 1.5, amp=18)
whole(c)
c.mark('start', .20).mark('hit', 1.20)

# ---------------------------------------------------------------- hit: struck like a tuning fork
c = m.clip('hit', .34)
c.key(0, 'rest').key(.05, {'body': dict(rot=(3, 0, 2), pos=(0, 0, 1.6)), 'stem': (14, -9, 5), 'head': (12, -10, 6), 'collar': (-18, 0, 0), 'brow': (0, 0, 8), 'caliper_l': (0, 0, -24), 'caliper_r': (0, 0, 24)}, 'out_quart')
c.key(.34, 'rest', 'out_cubic').shake('stem', (3, 0, 9), freq=17, start=.05).shake('head', (0, 0, 7), freq=19, start=.05).shake('snap_l', (0, 0, 3.5), freq=21, start=.04).shake('snap_r', (0, 0, 3.5), freq=20, start=.04)
c.rot('monocle', [(0, 0), (.03, 0, 'linear'), (.10, (0, -66, 14), 'out_quad'), (.2, (0, -50, 8)), (.31, 0, 'in_quad')])

# stun: the hinge has come loose and north is everywhere
c = m.clip('stun', 1.6, loop=True)
c.sway('sway', 'y', 1.6, .8, channel='pos', bias=-8).sway('sway', 'x', 3.4, 1.6, channel='pos').sway('sway', 'z', 1.8, 1.6, phase=.25, channel='pos').sway('sway', 'z', -7, 1.6).sway('sway', 'x', 3, 1.6, phase=.25)
c.sway('hips', 'y', 9, 1.6, phase=.1).sway('neck', 'y', -9, 1.6, phase=.1)
c.sway('stem', 'x', 11, 1.6, phase=.25, bias=-6).sway('stem', 'z', 13, 1.6, phase=.08).sway('head', 'x', 13, 1.6, phase=.42, bias=-9).sway('head', 'z', 15, 1.6, phase=.22).sway('head', 'y', 10, .8, phase=.1)
c.sway('collar', 'x', 9, .8, phase=.3, bias=-8).sway('collar', 'z', 7, 1.6, phase=.3).sway('pointer', 'z', 48, .8, sharp=.6).sway('pointer', 'z', 14, .4, phase=.2)
c.sway('wing', 'z', 40, .8, phase=.15).sway('monocle', 'z', 13, .8, phase=.2, bias=76).sway('monocle', 'y', 6, 1.6, bias=-24)
c.sway('caliper_l', 'z', 12, .4, bias=-8).sway('caliper_r', 'z', 12, .533, bias=10).scale('lid_l', {0: (1, 1.8, 1)}).rot('brow', {0: (0, 0, -7)})
feet(c, l=[(0, (-8, 0, -2)), (.35, (-8, 0, -2), 'linear'), (.48, (-6, 2.4, -1)), (.60, (-9, 0, -1), 'in_quad'), (1.3, (-9, 0, -1), 'linear'), (1.45, (-8, 1, -2)), (1.55, (-8, 0, -2))],
     r=[(0, (8, 0, 2)), (.75, (8, 0, 2), 'linear'), (.92, (5, 5, -2)), (1.08, (10, 0, 1), 'in_quad'), (1.4, (10, 0, 1), 'linear')])
whole(c)

# death: the wing nut gives up. He goes down in perfect splits, upright to the last, and is still one degree out.
c = m.clip('death', 2.40)
compass(c, [(0, 15.5), (.10, 11, 'out_quad'), (.30, 14), (.42, 15.5, 'linear'), (.62, 24, 'in_sine'), (.70, 25, 'linear'), (1.02, 85.8, 'in_quad'), (1.12, 82.5, 'out_quad'), (1.22, 85.8, 'in_quad')])
c.rot('wing', [(0, 0), (.10, 0, 'linear'), (.42, (0, 0, -900), 'in_quad'), (.62, (0, 60, -1100), 'linear'), (.80, (80, 60, -1140), 'linear'), (1.0, (90, 60, -1160)), (1.15, (90, 60, -1170))])
c.pos('wing', [(0, 0), (.10, 0, 'linear'), (.42, (0, 0, -3.4), 'in_quad'), (.50, (1, -3, -7), 'linear')])
c.rot('stem', [(0, 0), (.07, (14, 0, 6), 'out_quad'), (.3, (3, 0, 0)), (.45, 0), (.98, (5, 0, 0)), (1.08, (-15, 0, 0), 'out_quad'), (1.24, (2, 0, 0)), (1.36, 0)])
c.rot('head', [(0, 0), (.07, (12, -8, 8), 'out_quad'), (.3, 0), (.44, 0, 'linear'), (.49, (-22, 0, 0), 'out_back'), (.66, (-22, 0, 0), 'linear'), (.71, (4, 0, 0), 'out_back'), (1.02, (7, 0, 0)), (1.12, (-20, 0, 0), 'out_quad'), (1.3, (4, 0, 0)), (1.40, 0),
               (1.62, 0, 'linear'), (1.67, (0, 0, -13), 'out_back'), (2.02, (0, 0, -13), 'linear'), (2.12, (-9, 0, -13), 'in_quad')])
c.rot('collar', [(0, 0), (.08, (-18, 0, 0), 'out_quad'), (.3, 0), (1.0, (16, 0, 0)), (1.1, (-36, 0, 0), 'out_quad'), (1.25, (-20, 0, 0)), (1.40, (-26, 0, 0)), (1.6, (-24, 0, 0))])
c.rot('monocle', [(0, 0), (.06, 0, 'linear'), (.12, (0, -30, 0), 'out_quad'), (.24, 0, 'in_quad'), (1.84, 0, 'linear'), (1.98, (0, -26, 104), 'in_quad'), (2.08, (0, -22, 72), 'out_quad'), (2.18, (0, -24, 94), 'in_quad'), (2.26, (0, -24, 88))])
c.scale('lid_l', [(0, 1), (2.02, 1, 'linear'), (2.20, (1, 2.15, 1), 'in_out_sine')])
for n, s in (('l', -1), ('r', 1)):
    c.rot('caliper_' + n, [(0, 0), (.08, (0, 0, s * 26), 'out_quad'), (.3, 0), (2.12, 0, 'linear'), (2.22, (0, 0, -s * 13), 'in_quad'), (2.30, (0, 0, -s * 9))])
whole(c)
c.mark('unscrew', .42).mark('hit', 1.02)

# spawn: thrown into the floor like a dart from far above, hums, then opens
c = m.clip('spawn', 1.40)
compass(c, [(0, 1.5), (.86, 1.5, 'linear'), (1.02, 19, 'out_back'), (1.12, 15, 'out_quad'), (1.2, 15.5)], [(0, 64), (.20, -3.2, 'in_quad'), (.24, -3.9, 'out_quad'), (.86, -3.2, 'linear'), (.95, 2.6, 'out_quad'), (1.04, 0, 'in_quad'), (1.40, 0)])
c.shake('sway', (3, 0, 11), freq=9, start=.20, end=.95, decay=4.5)
c.rot('stem', [(0, (-4, 0, 0)), (.22, (-4, 0, 0), 'linear'), (.86, 0), (1.04, (6, 0, 0)), (1.14, (-6, 0, 0)), (1.3, 0)]).pos('stem', [(0, (0, -3.2, 0)), (.86, (0, -3.2, 0), 'linear'), (.98, (0, 1, 0), 'out_quad'), (1.1, 0)])
c.rot('collar', [(0, (-44, 0, 0)), (.94, (-44, 0, 0), 'linear'), (1.04, (16, 0, 0), 'out_quad'), (1.16, (-6, 0, 0)), (1.28, 0)]).rot('hips', [(0, (0, -200, 0)), (.20, (0, -22, 0), 'linear'), (.86, (0, -22, 0), 'linear'), (1.05, 0, 'out_back')])
c.rot('neck', [(0, (0, 200, 0)), (.20, (0, 22, 0), 'linear'), (.86, (0, 22, 0), 'linear'), (1.05, 0, 'out_back')])
c.rot('head', [(0, (-20, 0, 0)), (.90, (-20, 0, 0), 'linear'), (1.06, (6, 0, 0), 'out_back'), (1.18, (0, 0, 0)), (1.24, (0, -10, 0), 'out_back'), (1.32, (0, -10, 0), 'linear'), (1.37, 0, 'out_back')])
c.scale('lid_l', [(0, (1, 2.15, 1)), (1.10, (1, 2.15, 1), 'linear'), (1.2, 1, 'out_back')])
whole(c)
c.mark('hit', .20).mark('open', .95)

# ---------------------------------------------------------------- select: the one degree
c = m.clip('select', 7.0, loop=True)
c.rot('head', [(0, 0), (.45, 0, 'linear'), (.52, (-7, -7, 0), 'out_back'), (.80, (-7, -7, 0), 'linear'), (.87, (-15, -15, 0), 'out_back'), (1.10, (-15, -15, 0), 'linear'), (1.17, (-23, -21, -5), 'out_back'),
               (2.45, (-23, -21, -5), 'linear'), (2.75, (9, 0, 0), 'in_out_sine'), (3.42, (10, 0, 0)), (3.47, (-12, 5, 8), 'out_quart'), (3.60, (4, -3, -4)), (3.8, (0, 0, 0)), (4.55, (0, 0, 0), 'linear'),
               (5.05, (-5, 0, 11), 'in_out_sine'), (6.05, (-5, 0, 11), 'linear'), (6.12, (0, 0, 0), 'out_back'), (6.75, (0, 0, 0))])
c.rot('stem', [(0, 0), (1.05, 0), (1.35, (-13, -9, -4)), (2.40, (-14, -9, -4)), (2.80, (8, 0, 0)), (3.42, (9, 0, 0)), (3.48, (-9, 3, 6), 'out_quart'), (3.66, (5, 0, -3)), (3.85, 0), (4.5, 0), (5.1, (-7, 0, 0)), (6.05, (-7, 0, 0)), (6.3, (4, 0, 0)), (6.6, 0)])
c.rot('collar', [(0, 0), (2.4, 0), (2.8, (10, 0, 0)), (3.42, (12, 0, 0)), (3.50, (-24, 0, 0), 'out_quart'), (3.66, (12, 0, 0)), (3.85, 0), (6.3, (6, 0, 0)), (6.6, 0)])
c.pos('sway', [(0, 0), (1.55, 0), (2.35, (-4.4, .5, -1.6)), (3.42, (-4.4, .5, -1.6)), (3.48, (3.4, -2.6, 1), 'out_quart'), (3.7, (2.6, -1.8, 1)), (3.9, (2.4, -1.6, .8)), (6.25, (2.4, -1.6, .8), 'linear'), (6.5, 0)])
tick(c, 'pointer', [(0, (0, 0, 0)), (1.30, (0, 0, -9)), (1.42, (0, 0, -18)), (1.80, (0, 0, -13)), (2.00, (0, 0, -8)), (2.18, (0, 0, -4)), (2.34, (0, 0, 0)), (3.42, (0, 0, -46)), (3.56, (0, 0, -6)), (3.70, (0, 0, -30)), (3.86, (0, 0, -18)), (6.42, (0, 0, 0))], d=.09)
c.shake('snap_r', (0, 0, 9), freq=9, start=3.42, end=4.5, decay=4).shake('snap_r', (0, 0, .9), freq=13, start=1.6, end=2.4, decay=.2).shake('stem', (0, 0, 3), freq=11, start=3.42, end=4.3)
c.rot('monocle', [(0, 0), (3.42, 0, 'linear'), (3.52, (0, -40, 40), 'out_quad'), (3.66, (0, -24, 104), 'in_quad'), (3.82, (0, -22, 70), 'out_quad'), (3.98, (0, -22, 94), 'in_out_sine'), (4.14, (0, -22, 80)), (4.30, (0, -22, 86)), (5.92, (0, -22, 86), 'linear'), (6.06, 0, 'in_quad')])
c.pos('monocle', [(0, 0), (1.2, 0, 'linear'), (1.32, (0, 0, -1.8), 'out_back'), (2.40, (0, 0, -1.8), 'linear'), (2.55, 0)])
c.scale('lid_l', [(0, 1), (2.70, 1, 'linear'), (2.85, (1, 2.15, 1), 'in_out_sine'), (3.42, (1, 2.15, 1), 'linear'), (3.46, (1, .35, 1), 'out_quad'), (4.5, (1, .35, 1), 'linear'), (5.0, 1), (5.50, 1, 'linear'), (5.58, (1, 2.1, 1)), (5.66, (1, 2.1, 1), 'linear'), (5.78, 1), (6.4, 1)])
c.rot('brow', [(0, 0), (1.17, 0, 'linear'), (1.25, (0, 0, -4), 'out_back'), (2.4, (0, 0, -4)), (2.8, (0, 0, 4)), (3.42, (0, 0, 4)), (3.47, (0, 0, -8), 'out_quad'), (4.5, (0, 0, -8), 'linear'), (5.05, (0, 0, -5)), (6.05, (0, 0, -5), 'linear'), (6.15, 0, 'out_back')])
click(c, 1.45, 2.95, 6.30, amp=16)
feet(c, r=[(0, 0), (1.55, 0, 'linear'), (2.35, (-9.5, 0, -3.4), 'in_out_sine'), (3.42, (-9.5, 0, -3.4), 'linear'), (3.47, (8, 0, 3), 'out_quart'), (3.60, (3, 0, 1.2)), (3.74, (6, 0, 2.3)), (3.9, (4.8, 0, 1.8)), (6.22, (4.8, 0, 1.8), 'linear'), (6.34, (2.2, 2.6, .8)), (6.44, 0, 'in_quad')])
whole(c)
c.mark('twang', 3.42)

# victory: heels together, a bow in three equal parts, and the monocle leaves at the lowest one
c = m.clip('victory', 4.2, loop=True)
compass(c, [(0, 15.5), (.22, 18, 'out_quad'), (.30, 1.2, 'in_cubic'), (3.45, 1.2, 'linear'), (3.60, 18, 'out_back'), (3.72, 15.5)], [(0, 0), (.30, 1.4, 'out_quad'), (.38, 0, 'in_quad'), (3.45, 0, 'linear'), (3.53, 1.8, 'out_quad'), (3.62, 0, 'in_quad')])
tick(c, 'stem', [(0, (0, 0, 0)), (.32, (7, 0, 0)), (.70, (-14, 0, 0)), (1.00, (-32, 0, 0)), (1.30, (-52, 0, 0)), (2.62, (13, 0, 0)), (2.80, (4, 0, 0)), (3.60, (0, 0, 0))], d=.10)
tick(c, 'head', [(0, (0, 0, 0)), (.34, (8, 0, 0)), (.73, (-4, 0, 0)), (1.03, (-9, 0, 0)), (1.33, (-18, 0, 0)), (1.95, (-10, -26, -14)), (2.25, (6, -30, -20)), (2.60, (-14, 0, 0)), (2.72, (14, 0, 0)), (2.90, (7, 0, 0)), (3.62, (0, 0, 0))], d=.09)
c.rot('collar', [(0, 0), (.3, (-12, 0, 0)), (.42, (8, 0, 0)), (.6, 0), (1.38, 0, 'linear'), (1.46, (-16, 0, 0), 'out_quad'), (1.7, 0), (2.62, 0, 'linear'), (2.72, (-26, 0, 0), 'out_quad'), (2.86, (14, 0, 0)), (3.05, 0)])
c.rot('monocle', [(0, 0), (1.42, 0, 'linear'), (1.58, (0, -34, 110), 'in_quad'), (1.74, (0, -30, 48), 'out_quad'), (1.92, (0, -30, 92), 'in_out_sine'), (2.08, (0, -30, 62)), (2.24, (0, -30, 80)), (2.4, (0, -30, 72)), (2.62, (0, -30, 74), 'linear'), (2.74, (0, -20, 60)), (2.84, 0, 'in_cubic')])
c.scale('lid_l', [(0, 1), (.70, 1, 'linear'), (.8, (1, 2.1, 1)), (1.45, (1, 2.1, 1), 'linear'), (1.52, (1, .4, 1), 'out_quad'), (2.62, (1, .4, 1), 'linear'), (2.74, (1, 2.1, 1)), (3.2, (1, 2.1, 1), 'linear'), (3.4, 1)])
c.shake('head', (0, 0, 4), freq=12, start=2.84, end=3.2)
click(c, .34, 3.1, 3.3, amp=18)
whole(c)
c.mark('heels', .30).mark('drop', 1.44).mark('back', 2.84)

# emote: he draws a circle. It has four corners. He would rather not discuss it.
c = m.clip('emote', 4.0)
q = [(0, 0, 'linear'), (.22, -10, 'out_quad')]
for i, t in enumerate((.36, .62, .88, 1.14)):
    q += [(t, 90 * i if i else -10, 'linear'), (t + .11, 90 * i + 97, 'in_out_quad'), (t + .17, 90 * i + 90, 'out_quad')]
turning(c, q + [(1.34, 360, 'linear'), (1.3401, 0, 'hold')], 1.34)
compass_turn(c, [(0, 15.5), (.12, 12, 'out_quad'), (.23, 19, 'in_quad'), (1.34, 19, 'linear'), (1.45, 13), (1.56, 16.5), (1.64, 15.5)],
             [(0, 0), (.23, 1, 'in_out_sine'), (1.34, 1, 'linear'), (1.55, 0, 'in_out_sine')], [(0, 0), (.13, 3.4, 'out_quad'), (.23, -.8, 'in_quad'), (1.34, -.8, 'linear'), (1.45, 2.6, 'out_quad'), (1.55, 0, 'in_quad')])
tick(c, 'head', [(0, (0, 0, 0)), (.24, (-8, 0, 0)), (1.58, (4, 0, 0)), (1.80, (-24, 0, 0)), (2.02, (-24, 24, 0)), (2.17, (-34, 24, 0)), (2.32, (-34, -24, 0)), (2.47, (-24, -24, 0)), (2.62, (-26, 0, 0)), (3.05, (0, 0, 0)), (3.44, (0, 0, 12)), (3.80, (0, 0, 0))], d=.07)
c.rot('stem', [(0, 0), (.24, (-3, 0, 0)), (1.6, (4, 0, 0)), (1.84, (-16, 0, 0)), (2.7, (-16, 0, 0)), (3.05, (5, 0, 0)), (3.7, (5, 0, 0)), (4.0, 0)])
c.rot('collar', [(0, 0), (1.55, 0), (1.9, (-14, 0, 0)), (2.7, (-14, 0, 0)), (3.05, (10, 0, 0)), (3.4, 0)])
c.pos('monocle', [(0, 0), (1.84, 0, 'linear'), (1.94, (0, 0, -1.8), 'out_back'), (2.66, (0, 0, -1.8), 'linear'), (2.76, 0)])
c.scale('lid_l', [(0, 1), (3.10, 1, 'linear'), (3.30, (1, 2.1, 1)), (3.42, (1, 2.1, 1), 'linear'), (3.6, (1, 1.5, 1)), (4.0, 1)])
c.rot('brow', [(0, 0), (2.62, 0, 'linear'), (2.68, (0, 0, -7), 'out_back'), (3.05, (0, 0, -7), 'linear'), (3.4, (0, 0, 3)), (4.0, 0)])
click(c, 2.72, 3.52, amp=16)
whole(c)
for t in (.47, .73, .99, 1.25):
    c.mark('corner', t)

if __name__ == '__main__':
    m.save()
