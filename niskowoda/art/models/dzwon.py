"""Dzwon: the Great Bell, the heart of a base. Four halted waves of salt stone close over it like a crown and hold a bronze ring;
the bell swings in that ring over a basin with the last of the sea. In Polish the clapper of a bell is its "serce", its heart:
so a real one hangs in it, pale and beating. The bell breaks in four quarters, one after another, until the heart hangs bare."""
from _budowle import *

m = Model('dzwon', gradient=.55)
root = m.bone('root')
R15 = np.tan(np.radians(15))
from nk.paint import hash01                                              # noqa
from nk.geom import rot3                                                # noqa

# ================================================================ metal of the bell
BELL = ramp(['#2d2230', '#4c343a', '#70493c', '#976a44', '#bb8f55', '#d9b878', '#f1dfa8'])
RAW = ramp(['#6e4336', '#a06c40', '#cf9d58', '#ecc987', '#fbe9b8'])
BY = 4                                                                  # the lip hangs at 27 + BY


def gleam(t, k=1.0):
    """Cast bronze: every plank of the shell is one calm tone, one plank in three carries the reflection of the sky."""
    st = 1 / len(BELL)
    a = round(np.degrees(np.arctan2(-t.n[0], -t.n[2])) / 30) % 3
    t.add(1, .055 * t.key * k)
    x = (t.u + .5) / t.w
    if a == 2 and t.w > 6:
        t.add(np.abs(x - .52) < .20, 1.0 * st * k)
        t.add(np.abs(x - .52) < .07, .7 * st * k)
    if a == 1 and t.w > 6:
        t.add(x > .62, -.8 * st * k)
    t.add(t.noise(9, 5, 9, salt=2) > .55, -.55 * st)


def drip(t, lo, hi, salt=0, share=.7):
    """Verdigris that ran down from the edge above."""
    c = t.u // 2
    L = lo + (hi - lo) * t.rnd(c, salt=40 + salt) ** 2.2
    on = (t.v < L) & (t.rnd(c, salt=41 + salt) < share)
    t.set(on, ramp=VERDI, add=-.06)
    t.add(on & (t.v + 1 >= L), .12)


LITTLE = np.array([list(r) for r in ('...#....', '..###...', '..###..#', '..###...', '.#####..', '...#....')]) == '#'


def bow(t):
    gleam(t)
    if t.face == 'north':
        t.add(t.v == t.h - 2, -.13)
        drip(t, 0, 5, 1, .35)


def low(t):
    gleam(t)
    if t.face == 'north':
        drip(t, 1, 7, 2, .75)
        x, y = (t.u - (t.w - 16) // 2) % 8, t.v - (t.h - 7)
        on = (y >= 0) & (y < 6)
        q = np.zeros_like(on)
        q[on] = LITTLE[y[on], x[on]]
        t.set(on, ramp=VERDI, add=-.16, lock=True)
        t.set(q, ramp=BELL, level=.80, lock=True)
        t.add(y == -1, .16)


def lip(t):
    gleam(t, 1.2)
    if t.face == 'north':
        t.add(t.v == 0, .1)
        t.add(t.v == t.h - 1, -.1)


bell_mat = lambda f, **kw: mat.custom(BELL, fn=f, **{**dict(level=.56, contact=.35, ao=.55, edge=.8, grad=.7), **kw})
bellm = bell_mat(gleam)
lipm = bell_mat(lip, level=.66)
bowm = bell_mat(bow)
lowm = bell_mat(low)
inner = mat.brass(ramp(['#1f1a26', '#33272f', '#4b3636', '#66493d', '#84634a']), patina=VERDI, patina_share=.34, hammered=.3, shine=.2, level=.40)
rawm = mat.brass(RAW, patina=None, hammered=.5, shine=.4, level=.62, ao=.3)

FONT = dict(zip('NISKOWDAMRZEPGCU', ('##. #.# #.# #.# #.#', '### .#. .#. .#. ###', '### #.. ### ..# ###', '#.# #.# ##. #.# #.#', '### #.# #.# #.# ###', '#.# #.# ### ### #.#',
                                     '##. #.# #.# #.# ##.', '### #.# ### #.# #.#', '#.# ### ### #.# #.#', '### #.# ##. #.# #.#', '### ..# .#. #.. ###', '### #.. ##. #.. ###',
                                     '### #.# ### #.. #..', '### #.. #.# #.# ###', '### #.. #.. #.. ###', '#.# #.# #.# #.# ###')))
FONT[' '] = '... ... ... ... ...'


def word(s):
    """Three letters on one plank, 13 texels wide, one empty row above and below. N is one texel wider so that it has its diagonal."""
    F = {**FONT, 'N': '#..# ##.# #.## #..# #..#'}
    r = [('.' + '.'.join(F[c].split()[j] for c in s) + '..')[:13] for j in range(5)]
    return '\n'.join(['.' * 13] + r + ['.' * 13])


SCENES = {1: ("""
...........
.....#.....
....###....
...#####...
...#o#o#...
...#o#o#...
..#######..
...oo#oo...
....o#o....
....o#o....
....ooo....
....o#o....
....o#o....
...oo#oo...
...oo#oo...
...ooooo...
...oo#oo...
..ooo#ooo..
..#######..
.oo..oo..oo
o..oo..oo..
...........
""", """
...#####...
..#ooooo#..
..#o#ooo#..
..#ooo#o#..
..#o#ooo#..
..#ooooo#..
...#####...
...........
.....#.....
.....#.....
....###....
....###....
...##o##...
...#-#-#...
.#.#-#-#.#.
.#.#####.#.
###########
#-#-###-#-#
#-#-###-#-#
#####-#####
##-##-##-##
##-##-##-##
""", """
...........
..#...#....
.#.#.#.#...
....#......
...........
.......#...
......###..
.....##o##.
....##ooo##
.....ooooo.
.....#-#-#.
...#.ooooo.
..###o-o-o.
.##o##oooo.
##ooo##-o-.
.ooooo.ooo.
.#-#-#.ooo.
.ooooo.o-o.
.o---o.o-o.
.o---o.ooo.
oo..oo..oo.
..oo..oo..o
"""), 2: ("""
...........
..##.......
.####.#....
#-#####....
.####.#....
..##.......
...........
......##...
.....####.#
....#-#####
.....####.#
......##...
...........
.oo...oo...
o..o.o..o.o
...oo...oo.
..##.......
.####.#....
#-#####....
.####.#....
..##.......
...........
""", """
.....#.....
.....##....
.....###...
.....#.....
..oo.#.oo..
.oooo#oooo.
.oooo#oooo.
.oooo#oooo.
..oo.#.oo..
.ooo.#.ooo.
ooooo#ooooo
ooooo#ooooo
ooooo#ooooo
.....#.....
#....#....#
###########
.#-#-#-#-#.
..#######..
oo..oo..oo.
..oo..oo..o
oo..oo..oo.
...........
""", """
...........
...#####...
..#######..
.##-###-##.
.#########.
.#o#o#o#o#.
..#.#.#.#..
..o.o.#.o..
..o.#.o.#..
...oo.o.o..
...o..#..o.
..o...o..o.
..o..o..o..
...o.o..o..
...o..o....
..o...o....
...........
.oo...oo...
o..o.o..o.o
...oo...oo.
...........
...........
"""), 3: ("""
...........
...........
...........
...........
...........
...........
...........
....####...
..########.
.###...o###
###..##..##
##..#..#.##
##..#....#.
###..#.##..
####.......
#####......
######.....
o#######..#
oo########o
ooo######oo
o.ooo.ooo.o
...........
""", """
...........
...........
...#####...
..#######..
.###...###.
###..#..##.
##..###..##
##.##.#..##
##.##....#.
##..##..##.
###..####..
####.......
#####......
#####......
######.....
o######....
oo#######.#
ooo#######o
oooo#####oo
ooooooooooo
o.ooo.ooo.o
...........
""", """
..######...
.########..
####..####.
###..#..###
##..###..##
##.##.##.##
##.##..#.##
##..#....#.
##..##..##.
###..####..
###........
####.......
####....#..
#####..###.
######.#-#.
######.###.
o######....
oo#######.#
ooo#######o
oooo#####oo
o.ooo.ooo.o
...........
"""), 4: ("""
.....#.....
.....#.....
.....#.....
.....#.....
..#..#.....
..##.#.....
...###.....
.##..#.....
.##.##.....
.####......
.ooo.......
.ooo.......
.ooo.......
.ooo.......
.o.oo......
.o..o......
.o..oo.....
.o...o.....
##...##....
ooooooooooo
.o.o.o.o.o.
...........
""", """
#....#....#
.#...#...#.
..#.....#..
.....#.....
....###....
...##o##...
...#ooo#...
..##ooo##..
..#ooooo#..
..#ooooo#..
.##ooooo##.
.#########.
###########
.....o.....
...#o.o#...
...#####...
....###....
#....#....#
.#.......#.
...........
ooooooooooo
...........
""", """
.....#.....
.....#.....
.....#.....
.....#.....
.....#..#..
.....#.##..
.....###...
.....#..##.
.....##.##.
......####.
.......ooo.
......oooo.
.....ooooo.
.....ooooo.
.....ooooo.
.......o.o.
.......o.o.
.......o.o.
......##.##
ooooooooooo
.o.o.o.o.o.
...........
""")}
TEXT = {1: 'NISKOWODA', 3: 'MORZE SPI', 4: 'DZWON GRA', 2: 'DOM CZUWA'}
YAW = {1: 0, 2: -90, 3: 90, 4: 180}


def panelm(t):
    """Cameo: green ground, a raised frame of bare bronze."""
    if t.face != 'north':
        return
    fr = (t.u == 0) | (t.u == t.w - 1)
    t.set(~fr, ramp=VERDI, add=-.10)
    t.add((t.v == 0) & ~fr, -.12)
    t.add(fr, .10)
    t.lock[:] = True


def scallops(t):
    if t.face != 'north':
        return
    x = np.abs(t.u - (t.w - 1) / 2)
    d = t.v + (x / (t.w / 2)) ** 2 * 4
    t.set(d < t.h - 4.2, ramp=VERDI, add=-.02)
    t.add(np.abs(d - (t.h - 4)) < .7, .20)
    t.add((np.abs(d - (t.h - 2.8)) < .6), -.14)


def twist(t):
    if t.face != 'north':
        return
    k = (t.u + t.v * 1) % 4
    t.add(k == 0, -.22)
    t.add(k == 2, .12)


pal_rel = {'#': (BELL, 5), 'o': (BELL, 4), '-': (BELL, 0)}
TIERS = [(n, a + BY, b + BY, *r) for n, a, b, *r in [  # name, y0, y1, r0, r1, thickness, outer material
    ('lip', 27, 32, 36, 36, 6, lipm),
    ('bow', 31.6, 40, 34.6, 30, 5, bowm),
    ('low', 39.6, 50, 30, 25.6, 4.4, lowm),
    ('rope', 49, 53, 26.2, 26.2, 4.6, lipm),
    ('panel', 52.6, 76.6, 24.4, 23.8, 4, bellm),
    ('text', 76, 83, 24.4, 24.4, 4.4, lipm),
    ('shoulder', 82.6, 91, 23.2, 18.4, 4.4, bellm),
    ('top', 90, 98, 18.4, 9.6, 4, bellm)]]
T = {t[0]: t for t in TIERS}
LOW = ('lip', 'bow', 'low')


def stave(b, a, tier, x=None, sink=0.0, mt=None, y=None, off=(0, 0, 0), proud=0.0, **kw):
    """One plank of the shell. a = angle round the bell, x = (lo, hi) part of its width, y = (lo, hi) part of its height (from its foot).
    proud = a thin plate in front of it, that many units deep."""
    n, y0, y1, r0, r1, th, mo = tier
    e = round(a / 30) % 2
    y0, y1 = y0 + .04 * e, y1 - .04 * e
    L = np.hypot(y1 - y0, r0 - r1)
    tilt = np.degrees(np.arctan2(r0 - r1, y1 - y0))
    w = 2 * max(r0, r1) * R15 + .1
    lo, hi = x or (-w / 2, w / 2)
    ya, yb = y or (0, L)
    z0, z1 = (-proud, .4) if proud else (sink, th - sink)
    F = rot3((tilt, a, 0))
    p = rot3((0, a, 0)) @ np.array([0, (y0 + y1) / 2, -(r0 + r1) / 2]) + F @ np.array([(lo + hi) / 2, (ya + yb) / 2 - L / 2, (z0 + z1) / 2])
    q = p + np.array(off)
    c = b.box(q, (hi - lo, yb - ya, z1 - z0), mt or mo, rot=(tilt, a, 0), **kw)
    if r0 - r1 > 1:                                                     # planks get narrower upwards, so the shell closes without ridges
        ox, oy = q[0] - (lo + hi) / 2, q[1] - (ya + yb) / 2
        c.paint('ns', lambda t: t.cut(np.abs(t.lpos[..., 0] - ox) > (r0 + (r1 - r0) * (t.lpos[..., 1] - oy) / L) * R15 + .45))
    return c


# ================================================================ steps, basin with the last of the sea
base = root.bone('base', (0, 0, 0))
drum(base, 0, 0, 0, 4, 108, WALL_LOW, cut=22, share=True, drop='down', third=False)
drum(base, 0, 0, 4, 4, 88, WALL, cut=18, yaw=1, share=True, drop='down', third=False)
hoop(base, (0, 10, 0), 28, 5, 6, STONE)
hoop(base, (0, 12.6, 0), 28.6, 1.6, 7, bronze)
water = root.bone('water', (0, 10, 0))
SEA = ramp(['#16303c', '#1d414c', '#2a5a5f', '#437f7e', '#7db8ad', '#cdeee0'])


def sea(t):
    if t.face != 'up':
        return
    x, z = t.lpos[..., 0], t.lpos[..., 2]
    r = np.hypot(x, z)
    q = r + 1.2 * np.sin(np.arctan2(z, x) * 5)
    t.lvl = np.where(r > 18, .42, np.where(r > 11, .27, .10))
    t.lvl = np.where((np.abs(q - 15) < .6) | (np.abs(q - 8) < .5), .60, t.lvl)
    t.lvl = np.where((np.abs(q - 20.4) < .6) & (np.sin(np.arctan2(z, x) * 4 + 1) > -.2), .74, t.lvl)
    t.lock[:] = True


disc(water, (0, 10.4, 0), 23.4, 1.4, mat.custom(SEA, fn=sea), drop='down sides')

# ================================================================ four halted waves
WAVE = ramp(['#49535a', '#626f70', '#828f89', '#a1ab9f', '#c0c5b5', '#dadccb'])


DEEP = ramp(['#2f434a', '#41595e', '#577073', '#728a87', '#94a89e', '#b9c7b7'])


def wave(t):
    """Stone carved as water: deep below, strata that follow the flow, and foam that hangs in scallops from the back, more and more towards the crest."""
    st = 1 / 6
    d = t.lpos[..., 2] - t.cube.lo[2]                                   # distance from the back of the wave
    x, y = t.lpos[..., 0], t.lpos[..., 1]
    h = np.clip((t.bpos[..., 1] - 12) / 118, 0, 1)
    if not t.side:
        return
    t.add(1, (t.rnd(0, salt=1) - .5) * .5 * st + t.noise(8, 11, 8, salt=2) * .35 * st)
    deep = t.bpos[..., 1] < 52 + 7 * np.sin(d / 3.5 + x / 3) + 6 * t.noise(6, salt=7)
    t.set(deep, ramp=DEEP)
    k = np.floor(y / 8.0).astype(int)
    bow_ = np.sqrt(np.clip(1 - ((y / 8.0) % 1 * 2 - 1) ** 2, 0, 1))      # one scallop
    amp = .55 + .9 * hash01(k, 7)
    D = t.cube.size[2]
    if t.face in ('east', 'west'):
        for q0, a_ in ((.44, -.9), (.74, -.8)):
            q = d - D * q0 - 1.4 * np.sin(y / 7.5 + 3 * q0)
            on = t.noise(5, 11, 5, salt=int(q0 * 100)) > -.45
            t.add((np.abs(q) < .5) & on, a_ * st)
            t.add((np.abs(q + 1) < .5) & on, .6 * st)
        f = 1.4 + h * 2 + (1.0 + 4.2 * h) * bow_ * amp
        foam, edge_ = d < f, (d >= f) & (d < f + 1)
        t.add(d > D - 1.4, -.5 * st)
    else:
        W = t.w / 2
        if t.face == 'south':
            f = np.full_like(d, -9)
        else:
            f = W * (.22 + 1.05 * h) + (bow_ - .5) * 2.2 * amp
        foam, edge_ = np.abs(x) < f, (np.abs(x) >= f) & (np.abs(x) < f + 1)
        for s in (-1, 1):
            q = x - s * (t.w * .20 + 1.1 * np.sin(y / 6.0 + s))
            t.add((np.abs(q) < .55) & (t.noise(4, 9, 4, salt=8 + s) > -.4), -.9 * st)
    t.set(foam, ramp=CRUST, add=.04)
    t.add(edge_, -.16)
    t.add(t.v == t.h - 1, -.9 * st)
    t.add(t.v == 0, .4 * st)


wavem = mat.custom(WAVE, fn=wave, level=.60, ao=.9, edge=.7)
foamm = mat.custom(CRUST, fn=lambda t: t.add(t.noise(3, salt=3) < -.3, -.12), level=.64, edge=1)
PTS = [(60.5, 8), (63.5, 27), (63, 49), (59, 70), (51, 90.5), (41, 108), (31, 122), (20.5, 131.5), (8, 136)]
DEP = [25, 21, 17.5, 15, 13, 12, 12.5, 11]
WID = [13, 12, 11, 10, 9.6, 9.4, 9.4, 8.4]
BRANCH = [(59, 62), (65, 77), (68, 89), (73, 96), (79, 97), (83.5, 92)]
EMBLEM_HEART = '''
.##.##.
#######
#######
#######
.#####.
..###..
...#...
'''
NAMES = {'fl': 45, 'fr': -45, 'bl': 135, 'br': -135}


def seg_rot(p, q):
    return float(np.degrees(np.arctan2(-(q[0] - p[0]) * -1, q[1] - p[1])))


for n, a in NAMES.items():
    arm = root.bone('arm_' + n, (0, 0, 0), (0, a, 0))
    lo = arm.bone('rib_' + n, (0, 4, -60))
    up = lo.bone('ribu_' + n, (0, 71, -58.5))
    src = [m['rib_fl'].cubes, m['ribu_fl'].cubes] if n != 'fl' else None
    L = lambda b: dict(like=src[b is up][len(b.cubes)]) if src else {}
    lo.cube((-12, 0, -76), (24, 7, 33), STONE_LOW, **L(lo))
    lo.cube((-9.6, 6.8, -75), (19.2, 4, 29.6), STONE, **L(lo))
    for i in range(8):
        b = lo if i < 3 else up
        p, q = PTS[i], PTS[i + 1]
        b.limb((0, q[1], -q[0]), (0, p[1], -p[0]), (WID[i], DEP[i]), wavem, grow=1.6 if i < 7 else .6, **L(b))
    # a younger wave leaves the back and breaks outwards: it carries the banner
    for i, (w, thick) in enumerate(((10, 10), (9, 8.5), (8.4, 7.4), (7.4, 6), (6, 4.4))):
        p, q = BRANCH[i], BRANCH[i + 1]
        up.limb((0, q[1], -q[0]), (0, p[1], -p[0]), (w, thick), wavem if i < 2 else foamm, grow=1.1, **L(up))
    # the fingers of the crest reach for the bell
    for r, y, h, w, rx in ((30, 117, 8, 4, -46), (22.5, 123.5, 7.5, 3.6, -34), (14.5, 128, 6, 3, -20)):
        up.box((0, y - 2, -r + 1), (7.4 - (30 - r) * .1, h, w), foamm, rot=(rx, 0, 0), **L(up))
        up.box((1.4 if r != 22.5 else -1.4, y - 5.4, -r + 4.4), (3.4, h * .8, w - 1), foamm, rot=(rx - 14, 0, 0), **L(up))
    banner(m, up, 'team_cloth' if n == 'fl' else 'team_cloth_' + n, 0, 93, -79, 10, 42, segs=3, emblem=EMBLEM_HEART)
    up.box((0, 94, -79), (14, 2.2, 2.2), bronze, **L(up))

# ================================================================ small life on the steps
ripple = root.bone('ripple', (0, 11.9, 0))


def ring_px(t):
    r = np.hypot(t.lpos[..., 0], t.lpos[..., 2])
    k = (np.abs(r - 20) < .9) | (np.abs(r - 15) < .5) & (t.noise(3, salt=4) > -.3)
    t.cut(~k)
    t.set(k, ramp=SEA, level=.95, lock=True)
    t.glow = np.where(k, .35, 0.0)


ripple.cube((-22, 11.9, -22), (44, .2, 44), mat.plain(SEA, level=.9), only='up', solid=False).paint('up', ring_px)
for n, sp in (('fl', [(-9, 7.4, -73, 3, 0, 8), (-6, 7.2, -75, 2, 9, 0), (11.6, 3, -60, 3, 0, -80), (11.4, 6, -55, 2, 0, -80), (-7.6, 11, -72, 2, 0, 0)]),
              ('fr', [(8, 7.4, -74, 3, 6, 0), (11.6, 4, -66, 3, 0, -80), (-11.6, 3, -52, 2, 0, 80), (-11.7, 5, -56, 3, 0, 80)]),
              ('bl', [(-9, 7.4, -58, 3, 0, 0), (9.4, 7.4, -73, 2, 0, 0), (4, 3.4, -76, 3, -80, 0), (0, 2, -76, 2, -80, 0)]),
              ('br', [(9, 7.4, -72, 3, 0, 0), (-3, 4, -76, 3, -80, 0), (-6.4, 2.6, -76, 2, -80, 0)])):
    barnacles(m['arm_' + n], sp)


def handbell(b, x, y, z, k=1.0, yaw=0, mt=None):
    """What people of the town leave here: a hand bell with a wooden grip."""
    mt = mt or lipm
    b.box((x, y + .9 * k, z), (5.4 * k, 1.8 * k, 5.4 * k), mt, rot=(0, yaw, 0))
    b.box((x, y + 3.2 * k, z), (4 * k, 3 * k, 4 * k), mt, rot=(0, yaw, 0))
    b.box((x, y + 6.4 * k, z), (1.4 * k, 3.8 * k, 1.4 * k), wood_big, rot=(0, yaw, 0))


handbell(base, -25, 8, -38, 1.15, 12)
handbell(base, -18, 8, -40.4, .85, -25, bellm)
handbell(base, 36, 8, 27, 1.0, 50)
handbell(base, 30, 8, 33, 1.25, 20, bellm)
handbell(base, -39, 8, 16, .9, 30)
crab = root.bone('crab', (25, 8, -39))                                  # a hermit crab that found the best shell of the town
CR = mat.plain(ramp(['#4c343a', '#7a4d45', '#a36c58', '#c49378', '#dcb99c']), level=.55)
shell_ = crab.bone('crab_bell', (25, 10, -36))
for (y, w, h), mt in zip(((1.0, 7.6, 2), (3.4, 6, 3), (5.6, 4, 1.8), (7, 1.6, 1.6)), (lipm, bellm, bellm, brass)):
    shell_.box((25, 9.2 + y, -36.6 + y * .42), (w, h, w), mt, rot=(24, 0, 0))
crab.cube((22.6, 9, -42.4), (4.8, 2.6, 4), CR)
for sx in (-1, 1):
    crab.cube((25 + sx * 1.3 - .5, 11.4, -42), (1, 2.2, 1), CR)
    crab.cube((25 + sx * 1.3 - .7, 13.2, -42.4), (1.4, 1.4, 1.4), mat.plain('#241d28', level=.5)).art('north', '#', {'#': '#e9e6df'}, at=(0, 0))
    crab.box((25 + sx * 4, 9.4, -43.4), (2.6, 2, 3.4), CR, rot=(0, 18 * sx, 0))
    for i in range(2):
        crab.box((25 + sx * 3.8, 8.8, -40.4 + i * 1.9), (3.6, 1, 1), CR, rot=(0, 0, -20 * sx))
gull(m, m['ribu_br'], 0, 99, -77, yaw=80)

# ================================================================ bronze ring, hoist chain
PY = 117
ring_ = root.bone('ring', (0, PY, 0))
ring_.ring((0, PY, 0), 32, 5, 4, verd, sides=8)
ring_.ring((0, PY + 2.4, 0), 32.7, 1.6, 5, bronze, sides=8)
for s in (-1, 1):
    ring_.box((29 * s, PY + 1, 0), (8, 10, 12), bronze)
hoist = root.bone('hoist', (0, 160, 0))
hoist.cube((-4.5, 131, -4.5), (9, 9, 9), verd, rot=(0, 45, 0))
hoist.cube((-3, 127.6, -3), (6, 4, 6), brass)
hoist.cube((-3, 139, -3), (6, 4, 6), brass)
chainlinks(hoist, (0, 164, 0), 5, step=4.4, size=4, th=1.6)

# ================================================================ the bell
bell = root.bone('bell', (0, PY, 0))
head_w = mat.wood(TIMBER, plank=0, knots=0, detail=.8, level=.64, ao=.35)
bell.cube((-25, PY - 6, -6), (50, 12, 12), head_w)
bell.cube((-15, PY + 5.6, -5), (30, 5, 10), head_w)
bell.cube((-31, PY - 2, -2), (62, 4, 4), iron)
for x in (-18, -7, 7, 18):
    bell.cube((x - 1.5, PY - 6.8, -6.8), (3, 13.6, 13.6), iron)
crown = bell.bone('crown', (0, 98 + BY, 0))
disc(crown, (0, 97.4 + BY, 0), 11, 3, lipm)
for a in (0, 60, 120, 180, 240, 300):
    q = rot3((0, a, 0))
    crown.limb(tuple(q @ np.array([0, 109 + BY, -3.4])), tuple(q @ np.array([0, 97.6 + BY, -7.6])), (3.4, 3.4), lipm, grow=.6)
RELIEF = {1: [(1, 2, 0, 7, 7), (1, 3, 8, 5, 8)], 2: [(1, 2, 4, 9, 9), (2, 2, 1, 9, 6)], 3: [(2, 2, 0, 8, 5), (1, 3, 2, 7, 4)], 4: [(1, 3, 5, 7, 8)]}   # panel, u, v, w, h: parts that stand out
G = np.random.default_rng(5)
SH, TEETH = {}, {'lip': (5.2,), 'bow': (9.4,), 'low': (4.6, 6.6), 'panel': (7, 10, 7), 'text': (7,), 'shoulder': (9.4,), 'top': (11.6,)}
for k in (1, 2, 3, 4):
    A0 = rot3((0, YAW[k], 0))
    q = bell.bone('quarter%d' % k, (0, 98 + BY, 0))
    lo_ = q.bone('q%d_lo' % k, tuple(A0 @ np.array([0, 38 + BY, -32])))
    hi_ = q.bone('q%d_hi' % k, tuple(A0 @ np.array([0, 66 + BY, -24])))
    for j, da in enumerate((-30, 0, 30)):
        a = YAW[k] + da
        for t in TIERS:
            b = lo_ if t[0] in LOW else hi_
            fm = {'south': inner, 'down': lipm if t[0] == 'lip' else inner}
            if j != 1:
                fm['east' if j == 0 else 'west'] = rawm
            c = SH[k, j, t[0]] = stave(b, a, t, faces=fm)
            slope = t[3] - t[4] > 1
            c.hide([f for f, jj in (('east', 0), ('west', 2)) if j != jj or slope])
            if t[0] == 'panel':
                c.paint('north', panelm)
                c.art('north', SCENES[k][j], pal_rel, at=(1, 1))
            elif t[0] == 'text':
                c.art('north', word(TEXT[k][3 * j:3 * j + 3]), {'#': (BELL, 1)}, at=(0, 0))
            elif t[0] == 'shoulder':
                c.paint('north', scallops)
            elif t[0] == 'rope':
                c.paint('north', twist)
    for j, u, v, w, h in RELIEF[k]:
        rows_ = [x[u:u + w] for x in SCENES[k][j].strip('\n').split('\n')[v:v + h]]
        c = stave(hi_, YAW[k] + (j - 1) * 30, T['panel'], x=(6.5 - 1 - u - w, 6.5 - 1 - u), y=(24 - 1 - v - h, 24 - 1 - v), proud=.9, mt=bellm, solid=False)
        g = np.array([list(x) for x in rows_]) == '.'
        c.art('north', '\n'.join(rows_), pal_rel, at=(0, 0))
        c.paint('north', lambda t, g=g: t.cut(g[:t.h, :t.w]))
        c.hide('ends')
        c.hide('ew')
    # broken edges: teeth of fresh metal, buried in the wall of the neighbour until he is gone
    for s in (-1, 1):
        for t in TIERS:
            if t[0] not in TEETH:
                continue
            w, y = 2 * max(t[3], t[4]) * R15, .12
            for i, h in enumerate(TEETH[t[0]]):
                ln = [5.5, 2.5, 4, 1.5, 3, 6, 2][(i + 3 * k + (s > 0) * 2 + len(t[0])) % 7]
                stave(lo_ if t[0] in LOW else hi_, YAW[k] + 60 * s, t, x=(w / 2 - ln, w / 2 + .3) if s > 0 else (-w / 2 - .3, -w / 2 + ln), sink=.7, mt=rawm, y=(y, y + h - .1), solid=False)
                y += h

# ================================================================ the heart
cl = bell.bone('clapper', (0, 93 + BY, 0))
cl.limb((0, 94 + BY, 0), (0, 32, 0), (3.4, 3.4), iron)
cl.box((0, 93 + BY, 0), (8, 5, 5), iron)
heart = cl.bone('heart', (0, 24, 0))


def heartm(t):
    x, y = t.lpos[..., 0], t.lpos[..., 1] - 24
    r = np.hypot(x * .9, y)
    lv = np.clip(.95 - r * .055, .3, 1)
    t.set(np.ones_like(r, bool), ramp=LIGHT, level=0)
    t.lvl = lv
    t.glow = np.clip(1.1 - r * .07, .25, 1)
    spark = (np.abs(x + 4.6) < 1.1) & (np.abs(y - 5.4) < .6) | (np.abs(x + 5.2) < .6) & (np.abs(y - 4.4) < .6)
    t.lvl = np.where(spark & (t.face == 'north'), 1.0, t.lvl)
    t.lock[:] = True


hm = mat.custom(LIGHT, fn=heartm)
heart.cube((-8, 24, -4.5), (7.4, 8, 9), hm)
heart.cube((.6, 24, -4.5), (7.4, 8, 9), hm)
heart.cube((-7, 20, -4.6), (14, 6, 9.2), hm)
heart.cube((-5, 17, -3.5), (10, 4, 7), hm)
heart.cube((-3, 14.6, -2.5), (6, 4, 5), hm)
heart.cube((-1.5, 12.6, -1.5), (3, 3, 3), brass)
heart.box((0, 32, 0), (5, 5, 5), brass)
m.spring('clapper', stiffness=8, damping=.9, gravity=.8, drag=.2, max=19, inertia=1)

# ================================================================ damage layers: cracked waves, and the fallen quarter lies in front of the steps
MID = {k: (tuple(rot3((0, YAW[k], 0)) @ np.array([0, 38 + BY, -30])), tuple(rot3((0, YAW[k], 0)) @ np.array([0, 72 + BY, -20]))) for k in YAW}


def landed(k, nm, x, z, rot, sink=1.2):
    """Where a half of quarter k comes to rest: (position of its middle, world rotation), its lowest corner `sink` under the ground."""
    from nk.anim import eulerb
    A0, low = rot3((0, YAW[k], 0)), 1e9
    R = A0 @ rot3(rot) @ A0.T                                           # rot is written for the front quarter; the others are turned with their side
    rot = tuple(eulerb(R[None])[0])
    mid = np.array(MID[k][nm == 'b'])
    for (kk, j, t), c in SH.items():
        if kk == k and (t in LOW) == (nm == 'a'):
            for q in np.ndindex(2, 2, 2):
                w = np.array(c.center()) + rot3(c.rot) @ ((np.array(q) - .5) * np.array(c.size))
                low = min(low, (R @ (w - mid))[1])
    p = A0 @ np.array([x, 0, z])
    return (p[0], -low - sink, p[2]), rot


REST = {}
for k in (1, 2, 3):
    s = 1 if k != 2 else -1
    REST[k] = (landed(k, 'a', -9 * s, -72, (-100, 8 * s, 0)), landed(k, 'b', 27 * s, -86, (78, -32 * s, 6 * s)))
for k, ns in ((1, ('fl', 'br')), (2, ('fr', 'bl')), (3, ('bl', 'fl', 'fr', 'br'))):
    c = root.bone('crack%d' % k, (0, 0, 0))
    sc = c.bone('scars%d' % k, (0, 0, 0))
    for n in ns:
        F = rot3((0, NAMES[n], 0))
        for i in ((1, 4) if k < 3 else (2,)):
            src = m[('rib_' if i < 3 else 'ribu_') + n].cubes[2 + i if i < 3 else i - 3]
            sc.box(tuple(F @ np.array(src.center())), src.size, crack_salt(cracks=2, holes=1, core=DARK, reach=1, course=7, seedling=k * 5 + i), rot=(src.rot[0], NAMES[n], 0), inflate=.2, drop='up down')
    for (to, ro), mid, parts, nm in zip(REST[k], MID[k], (LOW, ('rope', 'panel', 'text', 'shoulder', 'top')), ('a', 'b')):
        b = c.bone('shard%d%s' % (k, nm), to, ro)
        for j in (0, 1, 2):
            for t in parts:
                stave(b, YAW[k] + (j - 1) * 30, T[t], off=np.array(to) - np.array(mid), like=SH[k, j, t], solid=False)
rb = root.bone('rubble', (0, 0, 0))
pile(rb, 8, 46, 14, 14, [rubble_m, rubble_low, rubble_m, rubble_verd], size=(9, 20))
rb.cubes[:] = [c for c in rb.cubes if np.hypot(c.center()[0] - 6, c.center()[2] + 18) > 20]           # the heart lies here

# ================================================================ rig
m.socket('muzzle', 'bell', (0, 30 + BY, -36))
m.socket('heart', 'heart', (0, 23, 0))
m.socket('head', 'bell', (0, 90, 0))
m.socket('chest', 'root', (0, 62, 0))
m.socket('overhead', 'root', (0, 152, 0))
m.socket('feet', 'root', (0, 0, 0))
m.hide('crack1', 'crack2', 'crack3')
m.floating.update(['bell', 'clapper', 'heart', 'hoist', 'water', 'ring', 'ripple', 'gull', 'crab', 'crab_bell'] + ['q%d_%s' % (k, x) for k in range(1, 5) for x in ('lo', 'hi')] + ['team_cloth', 'team_cloth_fr', 'team_cloth_bl', 'team_cloth_br'])
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dzwon_clips.py')).read())
m.save()
