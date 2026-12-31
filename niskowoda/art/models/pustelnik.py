"""Pustelnik: the hermit who took the cathedral tower when the sea left, and wears it. An old bishop of a crab:
aubergine shell, an ivory mitre, a beard, a street lamp for a crosier. On its back the tower still keeps the time,
the bell still hangs, the stork still lives on top. 9 blocks wide, 10 high (and a stork)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pustelnik_lib import *

m = Model('pustelnik', stride=3.2, gradient=.9)

# ---------------------------------------------------------------- palette
CHIT = ramp('#74435f', dark=0.25, light=0.19)
CHIT_D = CHIT.tweak(dl=-.08, dh=-8)
FRECK = CHIT.tweak(dl=.15, dc=.75)
WINE = ramp('#ab6052', dark=0.27, light=0.15)
IVORY = ramp('#e6d7ba', dark=0.33, light=0.10)
BELLY = ramp('#c79d8f', dark=0.28, light=0.13)
VERDI = ramp('#5f9583', dark=0.26, light=0.16)
BRONZE = metal_ramp('#9a7038')
RUST = '#8a5238'
OAK = ramp('#6d5646', dark=.24, light=.16)
STRAW = ramp('#a08858', dark=.28, light=.15)
MOON = ramp('#e6ebe6', dark=.24, light=.04)
AMBER = ramp(['#8a4312', '#b8631a', '#e0902c', '#f5b548', '#ffd97e', '#ffeeb8'])
FEATHER = ramp('#e9e6dd', dark=.28, light=.06)
ROSE = ramp('#a5606a', dark=.26, light=.15)
ENAMEL = ramp('#33584f', dark=.18, light=.16)
INK = '#241a2b'
BEAK = '#b3532f'

shell = mat.shell(CHIT, gloss=.45, level=.54, detail=.8, contact=.5)
shell_f = mat.shell(CHIT, gloss=.4, level=.57, freckles=FRECK, share=.07, contact=.5)
joint = mat.shell(WINE, gloss=.3, level=.52, contact=.5)
belly = mat.skin(BELLY, level=.50, contact=.5)
ivory = mat.bone(IVORY, level=.62, cracks=.1)
mitre_m = mat.bone(IVORY, level=.66, cracks=.0, detail=.6)
horn = mat.shell(CHIT_D, gloss=.3, level=.40)
barn = mat.bone('#d2c6ae', level=.60)
eye = mat.plain(MOON, level=.68)
iron = mat.iron('#4b4650', hammered=.2, patina=RUST, patina_share=.16)
oak = mat.driftwood(OAK)
straw = mat.driftwood(STRAW, level=.52)
copper = mat.copper(VERDI, detail=.5)
bronze = mat.brass(BRONZE, patina=VERDI, patina_share=.10, hammered=.0, shine=.4, contact=.5)
enamel = mat.plain(ramp('#e9dfc8', dark=.28, light=.07), level=.66)
sign_m = mat.plain(ENAMEL, level=.5, gloss=.4)
lamp_m = mat.plain(AMBER, level=.72, glow=.8)
feather = mat.plain(FEATHER, level=.66)
black = mat.plain(ramp('#3a3440', dark=.12, light=.14), level=.5)
beak = mat.plain(BEAK, level=.55)
cloth = mat.cloth(ROSE, folds=.7, level=.55)
cloth_end = mat.cloth(ROSE, folds=.7, level=.55, ragged=5)
V = lambda *a: np.array(a, float)
SIDES = (('l', -1), ('r', 1))

root = m.bone('root')
body = root.bone('body', (0, 34, 0))


def barnacle(bone, x, y, z, q, rot=(0, 0, 0)):
    c = bone.box((x, y, z), (q, q * .8, q), barn, rot=rot)
    c.paint('up', hollow(INNER))
    return c


# ================================================================ THE CRAB
# ---------------------------------------------------------------- carapace: a dark dome of overlapping plates with ivory studs
def growth(cx, cz, step=7):
    """Growth lines: wide arcs around the back of the shell, like the rings of a tree."""
    def fn(t):
        r = np.hypot((t.bpos[..., 0] - cx), (t.bpos[..., 2] - cz) * 1.15) + .8 * t.noise(5, salt=3)
        k = r % step
        t.add(k < 1, -.09)
        t.add((k >= 1) & (k < 2), .06)
    return fn


body.cube((-25, 27, -34), (50, 17, 50), shell_f).paint('up', growth(0, 14))
body.cube((-20, 21, -32), (40, 8, 44), belly)
body.cube((-14, 29, 14), (28, 13, 20), belly, rot=(-14, 0, 0))                          # the soft tail that holds the tower
body.cube((-21, 42, -34), (42, 7, 25), shell_f, rot=(7, 0, 0)).paint('up', growth(0, 14))
for k in (-1, 1):
    body.cube((k * 28 - 6, 29, -31), (12, 12, 26), shell, rot=(0, k * 8, k * -20))
    body.cube((k * 26 - 7, 28, -4), (14, 12, 24), shell, rot=(0, k * -8, k * -16))
    for x, y, z, q in ((30, 41, -28, 6), (32.5, 40, -15, 5), (30, 40, 3, 6)):
        body.box((k * x, y, z), (q, q, q), ivory, rot=(45, k * 20, 35))
barnacle(body, -22, 48, -15, 7, (4, 14, 6))
barnacle(body, -16.5, 48.4, -11, 4.5, (0, 40, -4))
barnacle(body, 24, 47, -19, 5, (4, 24, -10))

# ---------------------------------------------------------------- head
head = body.bone('head', (0, 37, -34))
head.cube((-14, 28, -48), (28, 15, 16), shell)
head.cube((-10.5, 24, -50), (21, 10, 7), belly).art('north', """
...ddddddddddddddd...
....ddddddddddddd....
.....ddddddddddd.....
""", {'d': '-1.6'}, at=('center', 2))
head.cube((-15.5, 40.6, -50.5), (31, 4, 15), shell_f, rot=(5, 0, 0)).paint('up', growth(0, 6, 5))      # the brim
for k in (-1, 1):
    head.cube((k * 12.4 - 3.5, 28.5, -51), (7, 10, 9), joint, rot=(0, k * -14, k * 9))          # cheeks
    head.box((k * 14, 45, -48.6), (5, 5, 5), ivory, rot=(45, k * 16, 35))

# the mitre, a little askew: ivory in front, wine behind
mt = head.bone('mitre', (0, 44, -44), (-5, 0, -3))
front = mt.cube((-7.5, 45, -49.5), (15, 15, 3), mitre_m)
q = 15 / np.sqrt(2)
mt.box((0, 60, -48), (q, q, 2.9), mitre_m, rot=(0, 0, 45))
mt.cube((-6.5, 45, -47), (13, 14, 3), inner)
mt.cube((-8.5, 45, -44.5), (17, 18, 3), joint)
q = 17 / np.sqrt(2)
mt.box((0, 63, -43), (q, q, 2.9), joint, rot=(0, 0, 45))
for side in (-1, 1):                                                                 # bronze piping along the gable
    bar(mt, (side * 7.9, 60, -49.2), (0, 68.2, -49.2), (side, 1, 0), 2.6, 1.6, bronze, grow=.5)
bd = mt.cube((-9, 43.5, -51), (18, 4, 10), bronze)
bd.art('north', """
..................
..ww..ii..ww..ii..
..ww..ii..ww..ii..
..................
""", {'w': (WINE, 3), 'i': (IVORY, 4)}, at=(0, 0))
front.art('north', """
.....w.www.w...
.....w.wgw.w...
.....w.www.w...
.....w.wgw.w...
...............
...............
...............
...............
...............
...............
.....w.www.w...
.....w.wgw.w...
.....w.www.w...
.....w.wgw.w...
.....w.www.w...
""".replace('w.w', 'wwW').replace('W.w', 'Www').replace('Www', 'www').replace('wwW', 'www').replace('W', 'w'), {'w': (WINE, '-0.5'), 'g': (BRONZE, 5)}, at=(-1, 0))
fish = mt.cube((-6, 50, -50.3), (12, 6, 1), bronze)
fish.art('north', """
...#####...#
.########.##
##o#########
#+##########
.########.##
...#####...#
""", {'#': '+0.5', 'o': INK, '+': '-1', '.': 'cut'}, at=(0, 0))
fish.drop = {'up', 'down', 'east', 'west', 'south'}
barnacle(mt, 8.4, 58, -44, 4, (0, 10, -70))

# eyes on stalks under heavy brows: big, wet, tired
EYE = """
............
...tttttt...
..tTTTTTTt..
.tTKKKKKKTt.
.tKKooKKKKt.
.tKKooKKKKt.
.tKKKKKKKKt.
.tKKKKKKKKt.
.tTKKKKgKTt.
..tTTggTTt..
...tttttt...
............
"""
IRIS = {'t': '#6f9c8e', 'T': '#46766f', 'K': INK, 'o': '#fffaf0', 'g': '#5c4f6e'}
for s, k, L, tilt in (('l', -1, 14, 12), ('r', 1, 11, -15)):
    x, y = k * 12.5, 43 + L - 2
    st = head.bone('stalk_' + s, (x, 43, -44), (6, 0, tilt))
    c = st.cube((x - 3, 41, -47), (6, L, 6), joint)
    c.paint('sides', lambda t: t.add((t.v % 4 == 0), -.13))
    e = st.bone('eye_' + s, (x, y, -44), (-4, 8 * k, -tilt * .6))
    b = e.cube((x - 6, y, -50), (12, 12, 12), eye)
    b.art('north', EYE, IRIS, at=(0, 0))
    e.cube((x - 5, y - 1.8, -50.8), (10, 3.6, 11), joint)                              # the bag under the eye
    l = e.bone('lid_' + s, (x, y + 12.5, -44))
    d = 2.6 if s == 'l' else 3.8
    l.cube((x - 6, y + 12 - d, -50), (12, d, 12), shell, inflate=.5)
    br = e.bone('brow_' + s, (x, y + 12, -45))
    br.cube((x - 7.5, y + 11.6, -53), (15, 4, 13), shell_f, rot=(8, 0, 8 * k))
    br.cube((x - 7, y + 11, -54), (14, 2, 2.4), ivory, rot=(8, 0, 8 * k))
m.spring(['stalk_l', 'stalk_r'], stiffness=90, damping=9, gravity=0, drag=.3, max=14)
# the beard: two jointed mouth legs like a moustache, and a fringe of long pale bristles
for s, k in SIDES:
    a = head.bone('jaw_%s1' % s, (k * 6, 32, -49))
    bar(a, (k * 5.5, 33, -50.5), (k * 12, 22.5, -54), (0, 0, -1), 5.4, 4.6, joint, grow=.4)
    b = a.bone('jaw_%s2' % s, (k * 12, 22.5, -54))
    bar(b, (k * 12.4, 23.5, -54), (k * 9, 11, -53), (0, 0, -1), 4.4, 3.8, joint, grow=.3)
    bar(b, (k * 9.2, 11.6, -53), (k * 5.6, 6, -51.6), (0, 0, -1), 2.8, 2.4, ivory, grow=.2)
bristle = mat.hair(IVORY.tweak(dl=-.02), level=.60, ragged=7, detail=.8)
bristle2 = mat.hair(IVORY.tweak(dl=-.07, dc=1.1), level=.52, ragged=7, detail=.8)
for i, (x, w, L, z, r, mt_) in enumerate(((-6.2, 7, 17, -51.2, -6, bristle), (-1.6, 7, 23, -52.4, -2, bristle), (3.4, 7, 20, -51.8, 3, bristle), (7.4, 6, 15, -51, 8, bristle),
                                          (0.6, 12, 25, -49.8, 1, bristle2))):
    b = head.bone('beard%d' % (i + 1), (x, 31, z), (-6, 0, r))
    b.plane((x - w / 2, 31 - L, z), (w, L, 0), bristle if mt_ is bristle else bristle2)
    m.spring(b.name, stiffness=34, damping=4.5, gravity=.35, drag=.8, max=32)
# antennae
for s, k in SIDES:
    q = head.chain('antenna_%s' % s, 4, (k * 12, 40, -50), lambda i: (2.6 - i * .5, 2.6 - i * .5, 19), lambda i: (joint, shell, ivory, ivory)[i], axis='-z',
                   first=(16, -52 * k, 0), curve=lambda i: (8 - 7 * i, -7 * k, 0) if i else (16, -52 * k, 0), overlap=.6)
    m.spring([b.name for b in q], stiffness=38, damping=5, gravity=.05, drag=.7, max=34, inertia=.8)

# ---------------------------------------------------------------- six legs, knees as high as a first floor
LEG = [((-20, 33, -25), (-50, 59, -39), (-63, 26, -52), (-69, 0, -56)),
       ((-22, 32, -6), (-54, 66, -4), (-67, 28, -4), (-73, 0, -4)),
       ((-20, 32, 13), (-49, 58, 32), (-61, 25, 46), (-67, 0, 52))]
for i, (h, kn, an, toe) in enumerate(LEG):
    h, kn, an, toe = (V(*q) for q in (h, kn, an, toe))
    a = body.bone('leg_l%d' % (i + 1), h)
    bar(a, h, kn, (-1, 1, 0), 13, 11, shell, grow=1).paint('up ns down', rings((.16, 11, WINE, .02), (.34, 1, None, -.2), (.86, 2, FRECK, .08)))
    bar(a, h * .52 + kn * .48 + V(-2.6, 3.4, 0), kn + V(-2.4, 3.6, 0), (-1, 1, 0), 8.6, 8, shell_f, grow=1.5).paint('up ns', rings((.12, 1.6, FRECK, .06), (.62, 1.4, FRECK, .05)))
    b = a.bone('shin_l%d' % (i + 1), kn)
    b.box(kn, (11.4, 11.4, 11.4), joint, rot=(0, 0, 45))
    b.box(kn + V(-5.6, 7.4, 0), (5.6, 5.6, 5.6), ivory, rot=(45, 0, 22))
    bar(b, kn, an, (-1, -.2, 0), 9.6, 9.6, shell, grow=1).paint('up ns down', rings((.84, 2, FRECK, .07), (.92, 5, WINE, .02)))
    bar(b, kn * .74 + an * .26 + V(-2.4, 0, 0), kn * .18 + an * .82 + V(-2, 0, 0), (-1, -.2, 0), 6.8, 7.4, shell_f, grow=0).paint('up ns', rings((.3, 1.4, FRECK, .05), (.7, 1.4, FRECK, .05)))
    c = b.bone('tip_l%d' % (i + 1), an)
    c.box(an, (8.4, 8.4, 8.4), joint, rot=(0, 0, 30))
    mid = an * .52 + toe * .48 + V(-1.6, 0, 0)
    bar(c, an, mid, (-1, 0, 0), 6.6, 6.6, shell, grow=.8).paint('up ns down', rings((.9, 2.4, IVORY, .04)))
    bar(c, mid + V(0, 1, 0), toe + V(0, .6, 0), (-1, 0, 0), 4, 4, horn, grow=0)
    m.foot(c, toe)
    m.mirror(a.name)

# ---------------------------------------------------------------- the crusher: its right claw, a door with a grudge
a = body.bone('arm_r', (19, 33, -32))
bar(a, (18, 33, -31), (42, 43, -45), (0, 1, 0), 14, 13, shell, grow=1).paint('up ns down', rings((.2, 10, WINE, .02), (.42, 1, None, -.2)))
bar(a, (26, 41.6, -37), (42, 47.8, -46), (0, 1, 0), 9, 6, shell_f, grow=1)
f = a.bone('fore_r', (43, 43, -46))
f.box((43, 43, -46), (14, 14, 14), joint, rot=(20, 30, 40))
bar(f, (43, 42, -46), (45, 34, -62), (0, 1, 0), 14, 14, shell, grow=1)
bar(f, (43.6, 40, -50), (44.2, 37.4, -55), (0, 1, 0), 16.4, 16.4, iron, grow=0)
cl = f.bone('claw_r', (45, 34, -63), (-24, 24, 0))
cl.box((45, 34, -64), (13, 13, 10), joint)
cl.cube((33, 23, -90), (25, 21, 25), shell_f)                                            # the palm: three boxes, no flat sides
cl.cube((36, 19, -88), (18, 29, 21), shell)
cl.cube((35, 24.5, -93), (21, 18, 32), shell)
for x, y, z, q in ((40, 48, -72, 5.5), (47, 49, -80, 7.5), (54.5, 44, -73, 5), (57.6, 38, -83, 6), (58, 31, -74, 4.5)):
    cl.box((x, y, z), (q, q, q), ivory, rot=(45, 20, 35))
barnacle(cl, 32.4, 36, -78, 6, (0, 10, 82))
F = [V(45, 28, -90), V(45.6, 23, -104), V(45, 26, -115), V(43.6, 32, -122)]               # fixed finger below, curling up
for (u, v), (w, h_), mt_ in zip(zip(F[:-1], F[1:]), ((18, 12), (13, 9), (7, 6)), (shell, joint, ivory)):
    bar(cl, u, v, (0, 1, 0), w, h_, mt_, grow=1.2)
for z, x, w in ((-97, 41, 5), (-101, 49, 5.5), (-109, 45, 4.5)):
    cl.cube((x - w / 2, 27, z - w / 2), (w, 5.5, w), ivory, rot=(0, 10, 8))
p = cl.bone('pinch_r', (45, 41, -90), (20, 0, 0))
p.box((45, 41, -90), (16, 11, 11), joint, rot=(45, 0, 0))
F = [V(45, 42, -90), V(44.6, 48.5, -104), V(44.8, 46, -115), V(45.6, 39, -122)]
for (u, v), (w, h_), mt_ in zip(zip(F[:-1], F[1:]), ((15, 11), (11, 9), (6.4, 6)), (shell_f, joint, ivory)):
    bar(p, u, v, (0, 1, 0), w, h_, mt_, grow=1.2)
for z, x, w in ((-100, 45.5, 5.5), (-108, 43, 4.5)):
    p.cube((x - w / 2, 39, z - w / 2), (w, 5.5, w), ivory, rot=(0, 14, -6))
q = f.chain('chain', 4, (50, 32, -52), lambda i: ((3, 1.2), (1.2, 3))[i % 2] + (5.5,), iron, axis='-y', first=(0, 0, 0), overlap=.6)
m.spring([b.name for b in q], stiffness=14, damping=3, gravity=.9, max=60)

# ---------------------------------------------------------------- the left claw keeps the crosier: a street lamp, roots and all
a = body.bone('arm_l', (-19, 33, -32))
bar(a, (-18, 33, -31), (-39, 41, -43), (0, 1, 0), 11, 10, shell, grow=1).paint('up ns down', rings((.2, 9, WINE, .02), (.42, 1, None, -.2)))
f = a.bone('fore_l', (-40, 41, -44))
f.box((-40, 41, -44), (11, 11, 11), joint, rot=(20, -30, 40))
bar(f, (-40, 40, -44), (-42, 34, -58), (0, 1, 0), 10, 10, shell_f, grow=1)
cl = f.bone('claw_l', (-42, 34, -59))
cl.cube((-50, 27, -74), (15, 14, 15), shell_f)
cl.cube((-48, 24.6, -73), (11, 19, 12), shell)
cl.box((-48.6, 44, -66), (5, 5, 5), ivory, rot=(45, 20, 35))
bar(cl, (-47.6, 33, -73), (-47.4, 33, -81), (0, 1, 0), 5, 8, joint, grow=.6)
bar(cl, (-47.4, 33, -81), (-44.6, 33, -86), (0, 1, 0), 3.6, 6, ivory, grow=.4)
p = cl.bone('pinch_l', (-36.6, 34, -74))
bar(p, (-36.6, 34, -73), (-36.4, 34, -81), (0, 1, 0), 5, 8, joint, grow=.6)
bar(p, (-36.4, 34, -81), (-39.2, 34, -86), (0, 1, 0), 3.6, 6, ivory, grow=.4)
lp = cl.bone('lamp', (-42, 34, -78.5), (3, 0, 5))
X, Z = -42, -78.5
lp.cube((X - 2, 6, Z - 2), (4, 96, 4), iron)
lp.cube((X - 3.5, 8, Z - 3.5), (7, 13, 7), iron)
lp.cube((X - 3, 46, Z - 3), (6, 3, 6), iron)
lp.cube((X - 3, 84, Z - 3), (6, 3, 6), iron)
lp.box((X, 5, Z), (12, 7, 11), rough, rot=(8, 20, 10))                                     # a lump of pavement still on it
lp.box((X + 4, 2.4, Z + 2), (7, 5, 7), rough, rot=(0, 50, -14))
sg = lp.cube((X - 27, 58, Z - .6), (25, 9, 1.2), sign_m, rot=(0, 0, -4))
sg.art('ns', """
iiiiiiiiiiiiiiiiiiiiiiiii
i.......................i
i.iii.i.i.i..i.iii.i.i..i
i.i.i.i.i.ii.i.i...i.i..i
i.ii...i..i.ii.ii..ii...i
i.i.i..i..i..i.i...i.i..i
i.i.i..i..i..i.iii.i.i..i
i.......................i
iiiiiiiiiiiiiiiiiiiiiiiii
""", {'i': (IVORY, 4)}, at=(0, 0))
pts = [(X, 101, Z), (X + 3, 111, Z), (X + 12, 117, Z), (X + 21, 114, Z), (X + 24, 106, Z)]   # the crook
for u, v in zip(pts[:-1], pts[1:]):
    bar(lp, u, v, (0, 0, 1), 3.4, 3.4, iron, grow=.9)
bar(lp, (X, 92, Z), (X + 9, 103, Z), (0, 0, 1), 2, 2, iron)
bar(lp, (X + 9, 103, Z), (X + 13, 116, Z), (0, 0, 1), 2, 2, iron)
ln = lp.bone('lantern', (X + 24, 105, Z))
ln.cube((X + 23, 102, Z - 1), (2, 4, 2), iron)
ln.cube((X + 18, 99, Z - 6), (12, 3, 12), iron)
ln.box((X + 24, 102.6, Z), (7, 2.6, 7), iron)
ln.cube((X + 21, 87, Z - 3), (6, 12, 6), inner)                                              # what is left when the light goes out
ln.cube((X + 19, 85, Z - 5), (10, 2, 10), iron)
lt = ln.bone('light', (X + 24, 93, Z))
lt.cube((X + 19.5, 87, Z - 4.5), (9, 12, 9), lamp_m)
m.spring('lantern', stiffness=16, damping=2.2, gravity=.8, max=40, inertia=.8)
# rubble for the throw: scaled to nothing by `idle`, only `throw` shows it
rb = m['claw_r'].bone('rubble', (45, 36, -112))
rb.box((45, 36, -112), (20, 16, 18), ashlar, rot=(14, 20, 10))
rb.box((50, 43, -106), (11, 10, 11), rough, rot=(30, 50, 20))
m.floating.add('rubble')

# ================================================================ THE TOWER
CX, CZ = 0, 14
tw = body.bone('tower', (0, 44, CZ), (7, 0, 5))
B = lambda b, x0, y0, z0, w, h, d, mt, **kw: b.cube((CX + x0, y0, CZ + z0), (w, h, d), mt, **kw)
base = B(tw, -22, 41, -22, 44, 11, 44, ashlar)
for x, y, z, s, r in ((-20, 40, -19, (12, 9, 11), (10, 14, 12)), (19, 41, -20, (11, 10, 12), (-8, 30, -14)), (22, 40, 8, (9, 10, 14), (0, 12, -10)),
                      (-22, 41, 12, (9, 9, 13), (6, -10, 16)), (6, 40, 22, (14, 9, 8), (-12, 8, 4))):
    tw.box((CX + x, y, CZ + z), s, rough, rot=r)
shaft = B(tw, -18, 51, -18, 36, 30, 36, ashlar)
B(tw, -20.5, 51, -20.5, 41, 3, 41, trim)
for kx in (-1, 1):                                                                         # stepped corner buttresses
    for kz in (-1, 1):
        B(tw, kx * 18.5 - 4.5, 50, kz * 18.5 - 4.5, 9, 29, 9, small)
        B(tw, kx * 18.5 - 3.6, 78.6, kz * 18.5 - 3.6, 7.2, 2.6, 7.2, trim, rot=(kz * 9, 0, kx * -9))
        B(tw, kx * 17.5 - 3, 79, kz * 17.5 - 3, 6, 26, 6, small)
B(tw, -20, 81, -20, 40, 3, 40, trim)
clock_s = B(tw, -17, 83, -17, 34, 22, 34, ashlar)
B(tw, -20, 105, -20, 40, 4, 40, trim)
STAINED = [ramp('#7d9a94', dark=.2, light=.12), ramp('#8c4a55', dark=.2, light=.12), ramp('#c9b98f', dark=.2, light=.1), None, ramp('#5f7d8a', dark=.2, light=.12)]
for f_, k in (('north', -8), ('north', 8), ('east', -8 + CZ), ('east', 8 + CZ), ('west', -8 + CZ), ('west', 8 + CZ), ('south', -9), ('south', 9)):
    lancet(shaft, f_, k, 57, 7, 20, STAINED if f_ != 'south' else None)
for f_ in ('east', 'west'):
    lancet(clock_s, f_, CZ, 87, 8, 15, None)
shaft.paint('north', scar([(12.8, 80), (12.6, 74), (14, 69), (12.7, 63)]))
clock_s.paint('north', scar([(-13, 104), (-11.5, 98), (-13.5, 93), (-12, 87), (-13, 84)], .8))
clock_s.paint('north', gaps((13, 99, 4, 3)))
clock_s.paint('west', scar([(CZ + 13, 104), (CZ + 10, 97), (CZ + 12, 91), (CZ + 8, 84)], .8))
clock_s.paint('west', gaps((CZ - 11, 86, 5, 4), axis=2))
clock_s.paint('south', gaps((-12, 90, 5, 4), (12.5, 97, 4, 3)))
shaft.paint('east', gaps((CZ + 1, 62, 5, 3), axis=2))


# the clock
def dial(t):
    x, y = t.bpos[..., 0] - CX, t.bpos[..., 1] - 94.5
    r, a = np.hypot(x, y), np.degrees(np.arctan2(x, y)) % 360
    d = np.abs((a + 15) % 30 - 15) * np.pi / 180 * r                                         # distance to the next hour line
    big = np.abs((a + 45) % 90 - 45) * np.pi / 180 * r
    t.set((r > 6.1) & (r < 8.7) & ((d < .55) | (big < 1.05)), ramp=INNER, level=.10, lock=True)
    t.set((r > 9.1), ramp=BRONZE, level=.5, lock=True)
    t.add((r < 5.2) & (r > 4.4), -.14)
    t.cut(r > 10.6)


tw.cylinder((CX, 94.5, CZ - 17.6), 11.4, 3, trim, axis='z')
tw.plane((CX - 11, 83.5, CZ - 19.6), (22, 22, 0), enamel).paint('north', dial)
hh = tw.bone('hand_hour', (CX, 94.5, CZ - 20), (0, 0, 50))
hh.cube((CX - 1, 93.5, CZ - 20.6), (2, 6.5, .7), iron)
hm = tw.bone('hand_min', (CX, 94.5, CZ - 20.6), (0, 0, -20))
hm.cube((CX - .75, 93, CZ - 21.3), (1.5, 9.5, .7), iron)
hm.cube((CX - 1.5, 93, CZ - 21.6), (3, 3, .7), bronze)

# belfry: four pillars, pointed arches, the real bell
for kx in (-1, 1):
    for kz in (-1, 1):
        B(tw, kx * 15 - 4, 108, kz * 15 - 4, 8, 25, 8, small)
        for along in (0, 1):                                                                # one half of a pointed arch towards each neighbour
            u = V(CX + kx * 11.4, 121, CZ + kz * 15)
            v = V(CX, 131, CZ + kz * 15)
            if along:
                u, v = V(CX + kx * 15, 121, CZ + kz * 11.4), V(CX + kx * 15, 131, CZ)
            bar(tw, u, v, (0, 1, 0), 5, 3.4, trim, grow=.8)
B(tw, -20, 132, -20, 40, 4, 40, trim)
tw.cube((CX - 15, 127.4, CZ - 2), (30, 4, 4), oak)
bell = tw.bone('bell', (CX, 128, CZ))
bell.cube((CX - 2, 124, CZ - 3), (4, 5, 6), iron)
bell.cylinder((CX, 121.4, CZ), 5, 5, bronze)
bell.cylinder((CX, 116, CZ), 6.6, 7, bronze)
for c in bell.cylinder((CX, 111.6, CZ), 8.8, 2.6, bronze):
    c.paint('sides', lambda t: t.add(t.v == 1, -.12))
cp = bell.bone('clapper', (CX, 121, CZ))
cp.cube((CX - .75, 110, CZ - .75), (1.5, 9, 1.5), iron)
cp.cube((CX - 2, 107.4, CZ - 2), (4, 4, 4), iron)
m.spring('bell', stiffness=20, damping=1.6, gravity=.7, max=38, inertia=.7)
m.spring('clapper', stiffness=14, damping=1.6, gravity=.9, max=30)

# corner pinnacles, one lost
for kx, kz in ((-1, -1), (1, -1), (-1, 1)):
    B(tw, kx * 17 - 3, 135, kz * 17 - 3, 6, 8, 6, small)
    B(tw, kx * 17 - 3.6, 142.6, kz * 17 - 3.6, 7.2, 2, 7.2, trim)
    B(tw, kx * 17 - 2, 144.4, kz * 17 - 2, 4, 6, 4, trim, rot=(0, 45, 0))
B(tw, 17 - 3, 135, 17 - 3, 6, 3, 6, rough, rot=(0, 14, 8))


# the spire: verdigris copper, snapped off, and the stork that moved in
def tiles(t, x, y):
    row = ((t.h - 1 - t.v) // 4)
    t.add(((t.h - 1 - t.v) % 4 == 0), -.12)
    t.add(((t.h - 1 - t.v) % 4 == 3), .06)
    t.add(((t.u + row * 3) % 6 == 0) & ((t.h - 1 - t.v) % 4 != 3), -.07)
    t.set(t.noise(5, salt=9) > .62, ramp=ramp(RUST, dark=.2, light=.14))


y0, y1, r0, r1 = 135.6, 151, 15.4, 6.6
cor = lambda sx, sz, r, y: V(CX + sx * r, y, CZ + sz * r)
for (ax, az), (bx, bz) in (((1, -1), (-1, -1)), ((1, 1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1))):
    top_l, top_r = 1.0 * (ax * 1.3 + az), 1.0 * (bx * 1.3 + bz)
    pane(tw, cor(ax, az, r1, y1 + top_l), cor(bx, bz, r1, y1 + top_r), cor(bx, bz, r0, y0), cor(ax, az, r0, y0), copper, after=tiles)
for sx, sz in ((1, -1), (-1, -1), (1, 1), (-1, 1)):
    bar(tw, cor(sx, sz, r0 - .2, y0), cor(sx, sz, r1 - .2, y1 + sx * 1.3 + sz + .5), (sx, .4, sz), 1.8, 1.8, copper)
B(tw, -5.6, 137, -5.6, 11.2, 14, 11.2, inner)


def twigs(t):
    a = (t.u * 2 + t.v * 3 + (t.rnd(t.u // 4, t.v // 2, salt=3) * 5).astype(int)) % 6
    t.add(a == 0, -.16)
    t.add(a == 3, .12)
    t.lock[:] = True


for r in (0, 45):
    n = tw.box((CX, 151.4, CZ), (17 - r / 30, 4.6 - r / 200, 17 - r / 30), straw, rot=(0, r + 8, 0))
    n.paint('sides', twigs).paint('up', lambda t: t.add(t.border > 2, -.16))
bar(tw, (CX - 11, 152.6, CZ + 4), (CX + 3, 154, CZ - 10), (0, 1, 0), 1, 1, straw)
sk = tw.bone('stork', (CX + 1, 153.6, CZ), (0, 32, 0))
sk.cube((CX + .4, 153, CZ - .6), (1.2, 8, 1.2), beak)
sk.cube((CX - 3, 157, CZ - 2), (1.1, 4, 1.1), beak, rot=(40, 0, 0))
sk.box((CX, 162.4, CZ), (6, 5.4, 10), feather, rot=(12, 0, 0))
sk.box((CX, 161, CZ + 6.4), (4, 2.6, 5), black, rot=(18, 0, 0))
nk_ = sk.bone('stork_neck', (CX, 163.6, CZ - 3.6), (-8, 0, 0))
nk_.cube((CX - 1.2, 162.6, CZ - 5), (2.4, 7, 2.4), feather)
hd = nk_.bone('stork_head', (CX, 169, CZ - 3.8))
hd.cube((CX - 1.7, 168.4, CZ - 6), (3.4, 3.4, 4), feather).art('ew', """
....
.K..
....
""", {'K': INK}, at=(0, 0))
hd.cube((CX - .6, 169, CZ - 13), (1.2, 1.4, 7.2), beak)
for s, k in SIDES:
    w = sk.bone('wing_%s' % s, (CX + k * 3, 164.4, CZ - 1))
    w.cube((CX + k * 3.5 - .6, 160.4, CZ - 4), (1.2, 4.4, 12), feather, rot=(12, 0, 0)).paint('all', lambda t: t.set(t.lpos[..., 2] > CZ + 2.4 - .5 * (t.lpos[..., 1] - 160), ramp=black.r, level=.45, lock=True))

# ---------------------------------------------------------------- ivy, from the root of the tower up to the clock
for (x, y, z), s, dn, th, sd in (((-23.6, 50, CZ - 23.5), (13, 40, 0), .92, .9, 1), ((-23.5, 50, CZ - 23.4), (0, 34, 24), .85, .9, 2), ((-20.9, 82, CZ - 20), (0, 22, 13), .8, 1.0, 3),
                                 ((12.4, 50, CZ + 23.5), (11, 26, 0), .9, .8, 4)):
    # grows upwards: thin end on top
    fn = ivy_fn(dn, th)
    def up(t, fn=fn):
        t.v = t.h - 1 - t.v
        fn(t)
        t.v = t.h - 1 - t.v
    tw.plane((CX + x, y, z), s, mat.custom(IVY, fn=lambda t: None, level=.5, ao=0, contact=0, edge=0), seed=sd).paint('north west', lambda t, d=dn, h=th: vine(t, d, h))
for i, (x, z, w) in enumerate(((-9, CZ - 20.3, 8), (13, CZ - 20.4, 6))):
    a = tw.bone('ivy%d1' % (i + 1), (CX + x, 106, z))
    a.plane((CX + x - w / 2, 96, z), (w, 10, 0), ivy(1.1, .2))
    b = a.bone('ivy%d2' % (i + 1), (CX + x, 96, z))
    b.plane((CX + x - w / 2, 85 + 3 * i, z), (w, 11 - 3 * i, 0), ivy(1.0, 1.0))
    m.spring([a.name, b.name], stiffness=26, damping=4, gravity=.5, drag=.8, max=40)

# ---------------------------------------------------------------- a torn banner on the back
BELL_ART = """
...i...
..iii..
..iii..
..iii..
.iiiii.
iiiiiii
...i...
"""
tw.cube((CX - 10, 103.6, CZ + 20), (20, 1.6, 1.6), oak)
flag = tw.chain('banner', 3, (CX, 104, CZ + 21), (15, 0, 14), lambda i: (cloth, cloth, cloth_end)[i], axis='-y')
for i, b in enumerate(flag):
    c = b.cubes[0]
    c.paint('north', lambda t, i=i: t.set((t.u == 1) | (t.u == t.w - 2) | (t.v == 1 if i == 0 else False), ramp=IVORY, add=.02, lock=True))
flag[1].cubes[0].art('north', BELL_ART, {'i': (IVORY, '+0')}, at=('center', 1))
m.spring([b.name for b in flag], stiffness=22, damping=3.6, gravity=.45, drag=1.0, max=48)

# ================================================================ PAINT THAT IGNORES BORDERS
m.decal(spots(5, .30, 3) & facing((0, 1, 0), .8) & band('y', 46, 160), ramp=MOSS, bones=['tower'], mats=[trim, rough, ashlar])
m.decal(below(9, rough=2.5), level=-.06, bones=['tip_l1', 'tip_l2', 'tip_l3'])
m.spotlight((0, 52, -52), 30, .07)

# ================================================================ RIG
m.socket('head', 'head', (0, 48, -52))
m.socket('muzzle', 'claw_r', (45, 36, -112))
m.socket('slam', 'claw_r', (45, 20, -106))
m.socket('chest', 'body', (0, 34, -36))
m.socket('overhead', 'body', (0, 84, -44))
m.socket('tower_bell', 'bell', (CX, 112, CZ))
m.socket('lamp', 'lantern', (X + 24, 93, Z))
m.socket('feet', 'root', (0, 0, 0))
m.look('head', yaw=.35, pitch=.3)

from pustelnik_anim import animate
animate(m)
m.save()
