"""Pustelnik: the hermit who took the cathedral tower when the sea left, and wears it. An old bishop of a crab:
aubergine shell, a carapace that grew into a mitre, a beard of mouthparts, a street lamp for a crosier.
On its back the tower still keeps the time, the bell still hangs, the stork still lives on top. 9 blocks wide, 10 high."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pustelnik_lib import *

m = Model('pustelnik', stride=3.2, gradient=1.0)

# ---------------------------------------------------------------- palette
CHIT = ramp('#6d3f58', dark=0.25, light=0.18)
CHIT_D = CHIT.tweak(dl=-.08, dh=-8)
WINE = ramp('#a35a52', dark=0.26, light=0.15)
IVORY = ramp('#e3d2b4', dark=0.32, light=0.11)
BELLY = ramp('#c79d8f', dark=0.28, light=0.13)
VERDI = ramp('#5f9583', dark=0.26, light=0.16)
BRONZE = metal_ramp('#9a7038')
RUST = '#8a5238'
OAK = ramp('#6d5646', dark=.24, light=.16)
MOON = ramp('#e6ebe6', dark=.24, light=.04)
AMBER = ramp(['#8a4312', '#b8631a', '#e0902c', '#f5b548', '#ffd97e', '#ffeeb8'])
INK = '#241a2b'

shell = mat.shell(CHIT, gloss=.45, level=.52, detail=.8, contact=.5)
shell_f = mat.shell(CHIT, gloss=.4, level=.54, freckles=CHIT.tweak(dl=.14, dc=.8), share=.07, contact=.5)
joint = mat.shell(WINE, gloss=.3, level=.50, contact=.5)
belly = mat.skin(BELLY, level=.52, contact=.5)
ivory = mat.bone(IVORY, level=.60, cracks=.1)
horn = mat.shell(CHIT_D, gloss=.3, level=.40)
barn = mat.bone('#d2c6ae', level=.60)
eye = mat.plain(MOON, level=.68)
iron = mat.iron('#4b4650', hammered=.2, patina=RUST, patina_share=.16)
oak = mat.driftwood(OAK)
copper = mat.copper(VERDI, detail=.5)
bronze = mat.brass(BRONZE, patina=VERDI, patina_share=.10, hammered=.0, shine=.4, contact=.5)
enamel = mat.plain(ramp('#e9dfc8', dark=.28, light=.07), level=.66)
lamp_m = mat.plain(AMBER, level=.72, glow=.8)
moss = mat.moss(MOSS)
V = lambda *a: np.array(a, float)

root = m.bone('root')
body = root.bone('body', (0, 34, 0))

# ================================================================ THE CRAB
# ---------------------------------------------------------------- carapace: a dark dome of overlapping plates with ivory studs
body.cube((-25, 27, -34), (50, 17, 50), shell_f)
body.cube((-20, 21, -32), (40, 8, 44), belly)
body.cube((-21, 42, -33), (42, 7, 24), shell_f, rot=(7, 0, 0))
for k in (-1, 1):
    body.cube((k * 28 - 6, 29, -31), (12, 12, 26), shell, rot=(0, k * 8, k * -20))
    body.cube((k * 26 - 7, 28, -4), (14, 12, 24), shell, rot=(0, k * -8, k * -16))
    for x, y, z, q in ((30, 41, -28, 5), (32.5, 40, -16, 6), (31, 40, 2, 5), (21, 48, -27, 4.5)):
        body.box((k * x, y, z), (q, q, q), ivory, rot=(45, k * 20, 35))
for x, y, z, q, r in ((-23, 45, -13, 6, 14), (-27.5, 43, -9, 4, 30), (24, 46, -17, 5, 24)):
    body.cube((x - q / 2, y, z - q / 2), (q, q * .8, q), barn, rot=(4, r, 6))
    body.cube((x - q / 4, y + q * .7, z - q / 4), (q / 2, 1, q / 2), inner, rot=(4, r, 6))

# ---------------------------------------------------------------- head
head = body.bone('head', (0, 37, -34))
head.cube((-13, 27, -47), (26, 17, 15), shell)
head.cube((-10, 25, -48), (20, 9, 6), belly)
# the mitre: two pointed plates one behind the other
for z, y, d, mt in ((-49, 42, 4, shell), (-43.5, 44, 4, joint)):
    head.cube((-8.5, y, z), (17, 12, d), mt)
    q = 17 / np.sqrt(2)
    head.box((0, y + 12, z + d / 2), (q, q, d - .1), mt, rot=(0, 0, 45))
for side in (-1, 1):                                                                 # ivory piping along the gable
    bar(head, (side * 8.8, 53, -49.6), (0, 63.4, -49.6), (side, 1, 0), 2, 1.5, ivory, grow=.6)
head.cube((-9, 41.5, -50), (18, 3, 5.6), ivory)
head.cube((-1.5, 44, -49.6), (3, 16, 2), ivory)
fish = head.cube((-5, 47, -50.2), (10, 6, 1), bronze)
fish.art('north', """
..###...#.
.#####.##.
#o#######.
#########.
.#####.##.
..###...#.
""", {'#': '+0.5', 'o': INK, '.': 'cut'}, at=(0, 0))
fish.drop = {'up', 'down', 'east', 'west', 'south'}
# eyes on stalks under heavy brows
for s, k, L, tilt in (('l', -1, 15, 16), ('r', 1, 12, -20)):
    st = head.bone('stalk_' + s, (k * 9, 42, -45), (8, 0, tilt))
    st.cube((k * 9 - 2.5, 40, -47.5), (5, L - 2, 5), joint)
    y = 40 + L - 3
    e = st.bone('eye_' + s, (k * 9, y, -45), (-6, 12 * k, -tilt * .55))
    b = e.cube((k * 9 - 5, y, -51), (10, 10, 10), eye)
    b.art('north', """
    ...KKKK...
    ..KKKKKK..
    ..KKoKKK..
    ..KKKKKK..
    ..KKKKKK..
    ..KKKKgK..
    ...KKKK...
    """, {'K': INK, 'o': '#fffaf0', 'g': '#7d6a86'}, at=(0, 2))
    e.cube((k * 9 - 4, y - 1.6, -50), (8, 2.4, 8), joint)
    l = e.bone('lid_' + s, (k * 9, y + 10.5, -45))
    d = 2.8 if s == 'l' else 4
    l.cube((k * 9 - 5, y + 10 - d, -51), (10, d, 10), shell, inflate=.5)
    br = e.bone('brow_' + s, (k * 9, y + 10, -46))
    br.cube((k * 9 - 6.5, y + 9.4, -53.4), (13, 3.4, 11), shell, rot=(7, 0, 9 * k))
    br.cube((k * 9 - 6, y + 9, -54), (12, 1.6, 2), ivory, rot=(7, 0, 9 * k))
m.spring(['stalk_l', 'stalk_r'], stiffness=90, damping=9, gravity=0, drag=.3, max=14)
# the beard: two jointed mouth legs and a fringe of long pale bristles
for s, k in (('l', -1), ('r', 1)):
    a = head.bone('jaw_%s1' % s, (k * 6, 31, -47), (0, 0, 0))
    bar(a, (k * 6.5, 32, -48), (k * 9.5, 22, -52), (0, 0, -1), 4.5, 4, joint)
    b = a.bone('jaw_%s2' % s, (k * 9.5, 22, -52))
    bar(b, (k * 9.5, 23, -52), (k * 5.5, 11, -51), (0, 0, -1), 3.6, 3, joint)
    bar(b, (k * 5.5, 11.6, -51), (k * 3.6, 7, -49.6), (0, 0, -1), 2.4, 2, ivory, grow=.2)
bristle = mat.hair(IVORY.tweak(dl=-.02), level=.58, ragged=6, detail=.8)
for i, (x, L, z, r) in enumerate(((-6.5, 15, -48.6, -7), (-2.2, 20, -49.4, -2), (2.4, 18, -49, 3), (6.8, 14, -48.4, 8))):
    b = head.bone('beard%d' % (i + 1), (x, 30, z), (-6, 0, r))
    b.plane((x - 3, 30 - L, z), (6, L, 0), bristle)
    m.spring(b.name, stiffness=34, damping=4.5, gravity=.35, drag=.8, max=32)
# antennae
for s, k in (('l', -1), ('r', 1)):
    q = head.chain('antenna_%s' % s, 5, (k * 4.5, 41, -48), lambda i: (2.4 - i * .35, 2.4 - i * .35, 15), lambda i: (joint, joint, shell, ivory, ivory)[i], axis='-z',
                   first=(52, -40 * k, 0), curve=(-12, -9 * k, 0), overlap=.6)
    m.spring([b.name for b in q], stiffness=38, damping=5, gravity=.05, drag=.7, max=34, inertia=.8)

# ---------------------------------------------------------------- six legs, knees as high as a first floor
LEG = [((-20, 33, -25), (-50, 59, -39), (-63, 26, -52), (-69, 0, -56)),
       ((-22, 32, -6), (-54, 66, -4), (-67, 28, -4), (-73, 0, -4)),
       ((-20, 32, 13), (-49, 58, 32), (-61, 25, 46), (-67, 0, 52))]
for i, (h, kn, an, toe) in enumerate(LEG):
    h, kn, an, toe = (V(*q) for q in (h, kn, an, toe))
    a = body.bone('leg_l%d' % (i + 1), h)
    bar(a, h, kn, (-1, 1, 0), 13, 11, shell, grow=1)
    bar(a, h * .45 + kn * .55 + V(-2.6, 3.4, 0), kn + V(-2, 3.4, 0), (-1, 1, 0), 9, 8, shell_f, grow=1.5)
    bar(a, h * .82 + kn * .18, h * .55 + kn * .45, (-1, 1, 0), 14.4, 12.4, joint, grow=0)
    b = a.bone('shin_l%d' % (i + 1), kn)
    b.box(kn, (11, 11, 11), joint, rot=(0, 0, 45))
    b.box(kn + V(-6.5, 6.5, 0), (5, 5, 5), ivory, rot=(45, 0, 20))
    bar(b, kn, an, (-1, -.2, 0), 10, 10, shell, grow=1)
    bar(b, kn * .7 + an * .3 + V(-2.6, 0, 0), kn * .12 + an * .88 + V(-2.2, 0, 0), (-1, -.2, 0), 7, 7.6, shell_f, grow=0)
    c = b.bone('tip_l%d' % (i + 1), an)
    c.box(an, (8.6, 8.6, 8.6), joint, rot=(0, 0, 30))
    bar(c, an, an * .42 + toe * .58, (-1, 0, 0), 7, 7, shell, grow=.6)
    bar(c, an * .5 + toe * .5, toe + V(0, .4, 0), (-1, 0, 0), 4.4, 4.4, horn, grow=0)
    m.foot(c, toe)
    m.mirror(a.name)

# ---------------------------------------------------------------- the crusher: its right claw, a door with a grudge
a = body.bone('arm_r', (19, 33, -32))
bar(a, (18, 33, -31), (42, 43, -45), (0, 1, 0), 14, 13, shell, grow=1)
bar(a, (24, 41, -36), (42, 47.6, -46), (0, 1, 0), 10, 6, shell_f, grow=1)
f = a.bone('fore_r', (43, 43, -46))
f.box((43, 43, -46), (14, 14, 14), joint, rot=(20, 30, 40))
bar(f, (43, 42, -46), (45, 34, -62), (0, 1, 0), 14, 14, shell, grow=1)
bar(f, (43.6, 40, -50), (44.2, 37.4, -55), (0, 1, 0), 16.4, 16.4, iron, grow=0)
cl = f.bone('claw_r', (45, 34, -63), (-24, 24, 0))
cl.box((45, 34, -64), (13, 13, 10), joint)
cl.cube((32.5, 20, -92), (25, 27, 28), shell_f)
cl.cube((35, 45, -90), (20, 5, 22), shell, rot=(4, 0, 0))
cl.cube((54.6, 23.5, -89), (5, 20, 21), shell, rot=(0, -5, 0))
cl.cube((30.4, 23.5, -89), (5, 20, 21), shell, rot=(0, 5, 0))
for x, y, z, q in ((38, 50, -74, 6), (47, 51, -82, 7), (52, 49, -73, 5), (59.6, 38, -80, 5), (59.4, 30, -73, 4)):
    cl.box((x, y, z), (q, q, q), ivory, rot=(45, 20, 35))
bar(cl, (45, 28, -90), (45, 25, -105), (0, 1, 0), 19, 13, shell, grow=1)                 # fixed finger below
bar(cl, (45, 25.6, -104), (44, 31, -118), (0, 1, 0), 12, 9, horn, grow=1)
for z, x in ((-96, 40.5), (-99, 49), (-105, 44)):
    cl.cube((x - 2, 31.6, z - 2), (4.5, 5, 4.5), ivory, rot=(0, 10, 8))
p = cl.bone('pinch_r', (45, 42, -90), (18, 0, 0))
p.box((45, 42, -90), (17, 11, 11), joint, rot=(45, 0, 0))
bar(p, (45, 43, -90), (45, 47, -106), (0, 1, 0), 16, 12, shell_f, grow=1)
bar(p, (45, 46.4, -105), (44, 38, -119), (0, 1, 0), 11, 9, horn, grow=1.4)
bar(p, (45, 50.4, -92), (45, 53, -104), (0, 1, 0), 8, 4, shell, grow=0)
for z, x in ((-99, 45), (-106, 41.5)):
    p.cube((x - 2, 36.8, z - 2), (4.5, 5, 4.5), ivory, rot=(0, 14, -6))
q = f.chain('chain', 5, (50, 32, -52), lambda i: ((3, 1.2), (1.2, 3))[i % 2] + (5,), iron, axis='-y', first=(0, 0, 0), overlap=.6)
m.spring([b.name for b in q], stiffness=14, damping=3, gravity=.9, max=60)

# ---------------------------------------------------------------- the left claw keeps the crosier: a street lamp, roots and all
a = body.bone('arm_l', (-19, 33, -32))
bar(a, (-18, 33, -31), (-39, 41, -43), (0, 1, 0), 11, 10, shell, grow=1)
f = a.bone('fore_l', (-40, 41, -44))
f.box((-40, 41, -44), (11, 11, 11), joint, rot=(20, -30, 40))
bar(f, (-40, 40, -44), (-42, 34, -58), (0, 1, 0), 10, 10, shell_f, grow=1)
cl = f.bone('claw_l', (-42, 34, -59))
cl.cube((-49.5, 26, -74), (15, 17, 15), shell_f)
cl.cube((-47, 41, -72), (10, 3.4, 11), shell, rot=(3, 0, 0))
cl.box((-48.6, 44, -66), (4.4, 4.4, 4.4), ivory, rot=(45, 20, 35))
bar(cl, (-47.6, 32, -73), (-47, 32, -84), (0, 1, 0), 5, 8, horn, grow=.6)
p = cl.bone('pinch_l', (-36.6, 34, -74))
bar(p, (-36.6, 34, -73), (-37, 34, -85), (0, 1, 0), 5, 8, horn, grow=.6)
lp = cl.bone('lamp', (-42, 34, -78.5), (3, 0, 5))
X, Z = -42, -78.5
lp.cube((X - 2, 6, Z - 2), (4, 96, 4), iron)
lp.cube((X - 3.5, 8, Z - 3.5), (7, 12, 7), iron)
lp.cube((X - 3, 46, Z - 3), (6, 3, 6), iron)
lp.cube((X - 3, 84, Z - 3), (6, 3, 6), iron)
lp.box((X, 5, Z), (12, 7, 11), rough, rot=(8, 20, 10))                                     # a lump of pavement still on it
lp.box((X + 4, 2.4, Z + 2), (7, 5, 7), rough, rot=(0, 50, -14))
pts = [(X, 101, Z), (X + 3, 111, Z), (X + 12, 117, Z), (X + 21, 114, Z), (X + 24, 106, Z)]   # the crook
for u, v in zip(pts[:-1], pts[1:]):
    bar(lp, u, v, (0, 0, 1), 3.4, 3.4, iron, grow=.9)
bar(lp, (X, 92, Z), (X + 9, 103, Z), (0, 0, 1), 2, 2, iron)
bar(lp, (X + 9, 103, Z), (X + 13, 116, Z), (0, 0, 1), 2, 2, iron)
ln = lp.bone('lantern', (X + 24, 105, Z))
ln.cube((X + 23, 102, Z - 1), (2, 4, 2), iron)
ln.cube((X + 18, 99, Z - 6), (12, 3, 12), iron)
ln.box((X + 24, 102.6, Z), (7, 2.6, 7), iron)
ln.cube((X + 19.5, 87, Z - 4.5), (9, 12, 9), lamp_m)
ln.cube((X + 19, 85, Z - 5), (10, 2, 10), iron)
m.spring('lantern', stiffness=16, damping=2.2, gravity=.8, max=40, inertia=.8)
# rubble for the throw: hidden until the engine shows it
rb = m['claw_r'].bone('rubble', (45, 37, -108))
rb.box((45, 37, -110), (20, 16, 18), ashlar, rot=(14, 20, 10))
rb.box((50, 44, -104), (11, 10, 11), rough, rot=(30, 50, 20))
rb.box((38, 31, -114), (9, 9, 9), rough, rot=(10, 30, 40))
m.hide('rubble')

# ================================================================ THE TOWER
CX, CZ = 0, 14
tw = body.bone('tower', (0, 44, CZ), (7, 0, 5))
B = lambda b, x0, y0, z0, w, h, d, mt, **kw: b.cube((CX + x0, y0, CZ + z0), (w, h, d), mt, **kw)
B(tw, -22, 41, -22, 44, 11, 44, ashlar)
for x, y, z, s, r in ((-20, 40, -19, (12, 9, 11), (10, 14, 12)), (19, 41, -20, (11, 10, 12), (-8, 30, -14)), (22, 40, 8, (9, 10, 14), (0, 12, -10)),
                      (-22, 41, 12, (9, 9, 13), (6, -10, 16)), (6, 40, 22, (14, 9, 8), (-12, 8, 4)), (-14, 42, 22, (11, 8, 8), (10, -16, -8))):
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


# the clock
def dial(t):
    x, y = t.bpos[..., 0] - CX, t.bpos[..., 1] - 94.5
    r, a = np.hypot(x, y), np.degrees(np.arctan2(x, y)) % 360
    d = np.abs((a + 15) % 30 - 15) * np.pi / 180 * r                                         # distance to the next hour line
    big = np.abs((a + 45) % 90 - 45) * np.pi / 180 * r
    t.set((r > 6.1) & (r < 8.7) & ((d < .55) | (big < 1.05)), color=None, level=.10, lock=True)
    t.set((r > 9.1), ramp=BRONZE, level=.5, lock=True)
    t.add((r < 5.2) & (r > 4.4), -.14)
    t.set(line([(-9, 98.5, 0), (-4, 96, 0), (-2.6, 99, 0), (.6, 101.6, 0)], .5)(t) if False else np.zeros_like(r, bool), level=.2)


frame_ = tw.cylinder((CX, 94.5, CZ - 17.6), 11.4, 3, trim, axis='z')
face_ = tw.cylinder((CX, 94.5, CZ - 19), 10, 1.4, enamel, axis='z')
for c_ in face_:
    c_.paint('north', dial)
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
yk = tw.cube((CX - 15, 127.4, CZ - 2), (30, 4, 4), oak)
bell = tw.bone('bell', (CX, 128, CZ))
bell.cube((CX - 2, 124, CZ - 3), (4, 5, 6), iron)
bell.cylinder((CX, 123.2, CZ), 4.6, 3, bronze)
bell.cylinder((CX, 118.6, CZ), 6.2, 7, bronze)
bell.cylinder((CX, 113.6, CZ), 7.6, 3.4, bronze)
bell.cylinder((CX, 111.4, CZ), 8.8, 2, bronze)
cp = bell.bone('clapper', (CX, 121, CZ))
cp.cube((CX - .75, 110, CZ - .75), (1.5, 9, 1.5), iron)
cp.cube((CX - 2, 107.4, CZ - 2), (4, 4, 4), iron)
m.spring('bell', stiffness=20, damping=1.6, gravity=.7, max=38, inertia=.7)
m.spring('clapper', stiffness=14, damping=1.6, gravity=.9, max=30)

# corner pinnacles, one lost
for kx, kz in ((-1, -1), (1, -1), (-1, 1)):
    B(tw, kx * 17 - 3, 135, kz * 17 - 3, 6, 7, 6, small)
    tw.taper((CX + kx * 17 - 3.6, 142, CZ + kz * 17 - 3.6), (7.2, 9, 7.2), trim, to=.25, steps=3)
B(tw, 17 - 3, 135, 17 - 3, 6, 3, 6, rough, rot=(0, 14, 8))

# the spire: verdigris copper, snapped off, and the stork that moved in
def tiles(t, x, y):
    row = ((t.h - 1 - t.v) // 4)
    t.add(((t.h - 1 - t.v) % 4 == 0), -.12)
    t.add(((t.h - 1 - t.v) % 4 == 3), .06)
    t.add(((t.u + row * 3) % 6 == 0) & ((t.h - 1 - t.v) % 4 != 3), -.07)
    t.set(t.noise(5, salt=9) > .62, ramp=ramp(RUST, dark=.2, light=.14))


y0, y1, r0, r1 = 135.6, 155, 15.4, 6.2
cor = lambda sx, sz, r, y: V(CX + sx * r, y, CZ + sz * r)
for (ax, az), (bx, bz) in (((1, -1), (-1, -1)), ((1, 1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1))):
    top_l, top_r = 1.5 * (ax * 1.3 + az), 1.5 * (bx * 1.3 + bz)
    pane(tw, cor(ax, az, r1, y1 + top_l), cor(bx, bz, r1, y1 + top_r), cor(bx, bz, r0, y0), cor(ax, az, r0, y0), copper, after=tiles)
for sx, sz in ((1, -1), (-1, -1), (1, 1), (-1, 1)):
    bar(tw, cor(sx, sz, r0 - .2, y0), cor(sx, sz, r1 - .2, y1 + 1.5 * (sx * 1.3 + sz) + 1.5), (sx, .4, sz), 1.8, 1.8, copper)
B(tw, -5, 140, -5, 10, 14, 10, inner)
m.save()
