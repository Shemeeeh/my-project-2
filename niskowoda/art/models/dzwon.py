"""Dzwon: the Great Bell, the heart of a base. Four halted waves of salt stone close over it like a crown and hold a bronze ring;
the bell swings in that ring over a basin with the last of the sea. In Polish the clapper of a bell is its "serce", its heart:
so a real one hangs in it, pale and beating. The bell breaks in four quarters, one after another, until the heart hangs bare."""
from _budowle import *

m = Model('dzwon', gradient=.55)
root = m.bone('root')
R15 = np.tan(np.radians(15))

# ================================================================ metal of the bell
BELL = ramp(['#2d2230', '#4c343a', '#70493c', '#976a44', '#bb8f55', '#d9b878', '#f1dfa8'])
RAW = ramp(['#6e4336', '#a06c40', '#cf9d58', '#ecc987', '#fbe9b8'])
bellm = mat.brass(BELL, patina=VERDI, patina_share=.17, hammered=.22, shine=.75, level=.56)
lipm = mat.brass(BELL, patina=VERDI, patina_share=.03, hammered=.15, shine=.9, level=.63)
inner = mat.brass(ramp(['#1f1a26', '#33272f', '#4b3636', '#66493d', '#84634a']), patina=VERDI, patina_share=.30, hammered=.3, shine=.2, level=.42)
rawm = mat.brass(RAW, patina=None, hammered=.5, shine=.4, level=.6, ao=.3)

FONT = dict(zip('NISKOWDAMRZEPGCU', ('##. #.# #.# #.# #.#', '### .#. .#. .#. ###', '### #.. ### ..# ###', '#.# #.# ##. #.# #.#', '### #.# #.# #.# ###', '#.# #.# ### ### #.#',
                                     '##. #.# #.# #.# ##.', '### #.# ### #.# #.#', '#.# ### ### #.# #.#', '### #.# ##. #.# #.#', '### ..# .#. #.. ###', '### #.. ##. #.. ###',
                                     '### #.# ### #.. #..', '### #.. #.# #.# ###', '### #.. #.. #.. ###', '#.# #.# #.# #.# ###')))
FONT[' '] = '... ... ... ... ...'


def word(s):
    """Three letters, 13 texels wide, one empty row above and below."""
    r = ['.' + '.'.join(FONT[c].split()[j] for c in s) + '.' for j in range(5)]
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
TIERS = [  # name, y0, y1, r0, r1, thickness, outer material
    ('lip', 27, 32, 36, 36, 6, lipm),
    ('bow', 31.6, 40, 34.6, 30, 5, bellm),
    ('low', 39.6, 50, 30, 25.6, 4.4, bellm),
    ('rope', 49, 53, 26.2, 26.2, 4.6, lipm),
    ('panel', 52.6, 76.6, 24.4, 23.8, 4, bellm),
    ('text', 76, 83, 24.4, 24.4, 4.4, lipm),
    ('shoulder', 82.6, 91, 23.2, 18.4, 4.4, bellm),
    ('top', 90, 98, 18.4, 9.6, 4, bellm)]
T = {t[0]: t for t in TIERS}


def stave(b, a, tier, x=None, sink=0.0, mt=None, y=None, **kw):
    """One plank of the shell. a = angle round the bell, x = (lo, hi) part of its width, y = (lo, hi) part of its height (from its foot)."""
    n, y0, y1, r0, r1, th, mo = tier
    L = np.hypot(y1 - y0, r0 - r1)
    tilt = np.degrees(np.arctan2(r0 - r1, y1 - y0))
    w = 2 * max(r0, r1) * R15 + .1
    lo, hi = x or (-w / 2, w / 2)
    ya, yb = y or (0, L)
    c = np.array([0, (y0 + y1) / 2, -(r0 + r1) / 2])
    F = rot3((tilt, a, 0))
    ry = rot3((0, a, 0))
    p = ry @ c + F @ np.array([(lo + hi) / 2, (ya + yb) / 2 - L / 2, th / 2])
    return b.box(p, (hi - lo, yb - ya, th - 2 * sink), mt or mo, rot=(tilt, a, 0), **kw)


from nk.geom import rot3                                                # noqa


# ================================================================ steps, basin with the last of the sea
base = root.bone('base', (0, 0, 0))
drum(base, 0, 0, 0, 4, 108, WALL_LOW, cut=22, share=True, drop='down', third=False)
drum(base, 0, 0, 4, 4, 88, WALL, cut=18, yaw=1, share=True, drop='down', third=False)
hoop(base, (0, 10, 0), 28, 8, 6, STONE)
hoop(base, (0, 14.4, 0), 28.6, 1.6, 7, verd_raw)
water = root.bone('water', (0, 10, 0))


def sea(t):
    if t.face != 'up':
        return
    r = np.hypot(t.lpos[..., 0], t.lpos[..., 2])
    lv = .26 + .12 * (np.floor(r / 4.5) % 2 == 0) + .10 * (np.abs(r - 13.5) < .7)
    t.set(np.ones_like(r, bool), ramp=ramp(['#16303c', '#1f4650', '#2f6468', '#4d8c88', '#8cc4b8', '#cdeee0']), level=0)
    t.lvl = lv
    t.lock[:] = True


disc(water, (0, 9.6, 0), 23.4, 1.4, mat.custom(VERDI, fn=sea), drop='down sides')

# ================================================================ four halted waves
PTS = [(60, 8), (61.5, 28), (59.5, 50), (54.5, 71), (47, 90), (38.5, 106), (31, 120), (22.5, 131), (13, 137), (6.5, 133.5)]
DEP = [18, 17, 16, 14.5, 13, 12, 11, 9, 7]
WID = [16, 16, 15, 14, 13, 12, 11, 9, 7]
NAMES = {'fl': 45, 'fr': -45, 'bl': 135, 'br': -135}
ribm = salt(course=7, length=13, show=.55, crust=.3)
for n, a in NAMES.items():
    arm = root.bone('arm_' + n, (0, 0, 0), (0, a, 0))
    lo = arm.bone('rib_' + n, (0, 4, -60))
    up = lo.bone('ribu_' + n, (0, 71, -54.5))
    src = [m['rib_fl'].cubes, m['ribu_fl'].cubes] if n != 'fl' else None
    L = lambda b, i: dict(like=src[b is up][i]) if src else {}
    lo.cube((-12, 0, -71), (24, 9, 22), STONE_LOW, **L(lo, 0))
    lo.cube((-10, 8.6, -69.6), (20, 5, 19.4), STONE, **L(lo, 1))
    for i in range(9):
        b = lo if i < 3 else up
        p, q = PTS[i], PTS[i + 1]
        b.limb((0, q[1], -q[0]), (0, p[1], -p[0]), (WID[i], DEP[i]), ribm if i < 7 else CAP, grow=1.6, **L(b, len(b.cubes)))
    banner(m, up, 'team_cloth' if n == 'fl' else 'team_cloth_' + n, 0, 96, -66, 13, 40, segs=3)
    up.limb((0, 98, -69), (0, 95, -47), (3, 3), bronze)
    up.box((0, 97, -66), (17, 2.4, 2.4), wood_big)

# ================================================================ bronze ring, hoist chain
ring_ = root.bone('ring', (0, 116, 0))
hoop(ring_, (0, 116, 0), 32, 6, 5, verd_calm)
for s in (-1, 1):
    ring_.box((29 * s, 117, 0), (8, 10, 13), bronze)
hoist = root.bone('hoist', (0, 160, 0))
hoist.cube((-4.5, 130, -4.5), (9, 9, 9), verd_calm, rot=(0, 45, 0))
hoist.cube((-3, 138, -3), (6, 4, 6), brass)
chainlinks(hoist, (0, 163, 0), 5, step=4.4, size=4, th=1.6)

# ================================================================ the bell
bell = root.bone('bell', (0, 114, 0))
bell.cube((-25, 108, -6), (50, 12, 12), wood_big)
bell.cube((-15, 119.6, -5), (30, 6, 10), wood_big)
bell.cube((-31, 112, -2), (62, 4, 4), iron)
for x in (-18, -7, 7, 18):
    bell.cube((x - 1.5, 107.2, -6.8), (3, 13.6, 13.6), iron)
crown = bell.bone('crown', (0, 98, 0))
disc(crown, (0, 97.4, 0), 11, 3, lipm)
for a in (0, 60, 120, 180, 240, 300):
    q = rot3((0, a, 0))
    crown.limb(tuple(q @ np.array([0, 108.6, -3.4])), tuple(q @ np.array([0, 97.6, -7.6])), (3.4, 3.4), lipm, grow=.6)
G = np.random.default_rng(5)
for k in (1, 2, 3, 4):
    q = bell.bone('quarter%d' % k, (0, 98, 0))
    lo_, hi_ = q.bone('q%d_lo' % k, tuple(rot3((0, YAW[k], 0)) @ np.array([0, 38, -32]))), q.bone('q%d_hi' % k, tuple(rot3((0, YAW[k], 0)) @ np.array([0, 66, -24])))
    for j, da in enumerate((-30, 0, 30)):
        a = YAW[k] + da
        for t in TIERS:
            b = lo_ if t[0] in ('lip', 'bow', 'low') else hi_
            c = stave(b, a, t, faces={'south': inner, 'down': lipm if t[0] == 'lip' else inner})
            if t[0] == 'panel':
                c.paint('north', panelm)
                c.art('north', SCENES[k][j], pal_rel, at=(1, 1))
            elif t[0] == 'text':
                c.art('north', word(TEXT[k][3 * j:3 * j + 3]), {'#': (BELL, 1)}, at=(0, 0))
            elif t[0] == 'shoulder':
                c.paint('north', scallops)
            elif t[0] == 'rope':
                c.paint('north', twist)
    # broken edges: teeth of fresh metal that are buried in the wall of the neighbour until he is gone
    for s in (-1, 1):
        for t in TIERS:
            w = 2 * max(t[3], t[4]) * R15
            H = np.hypot(t[2] - t[1], t[3] - t[4])
            y, b = 0.0, (lo_ if t[0] in ('lip', 'bow', 'low') else hi_)
            if t[0] == 'rope':
                continue
            while y < H - 1:
                h = min(float(G.integers(3, 9)), H - y)
                ln = float(G.integers(1, 7))
                x = (w / 2 - ln, w / 2) if s > 0 else (-w / 2, -w / 2 + ln)
                stave(b, YAW[k] + 60 * s, t, x=x, sink=.7, mt=rawm, y=(y, y + h), solid=False)
                y += h

# ================================================================ the heart
cl = bell.bone('clapper', (0, 93, 0))
cl.limb((0, 94, 0), (0, 32, 0), (3.4, 3.4), iron)
cl.box((0, 93, 0), (8, 5, 5), iron)
heart = cl.bone('heart', (0, 25, 0))


def heartm(t):
    x, y = t.lpos[..., 0], t.lpos[..., 1] - 25
    r = np.hypot(x * .9, y)
    lv = np.clip(.95 - r * .055, .3, 1)
    t.set(np.ones_like(r, bool), ramp=LIGHT, level=0)
    t.lvl = lv
    t.glow = np.clip(1.1 - r * .07, .25, 1)
    t.lock[:] = True


hm = mat.custom(LIGHT, fn=heartm)
heart.cube((-7.5, 25, -4.5), (7, 8, 9), hm)
heart.cube((.5, 25, -4.5), (7, 8, 9), hm)
heart.cube((-7, 21, -4.5), (14, 6, 9), hm)
heart.cube((-5, 18, -3.5), (10, 4, 7), hm)
heart.cube((-3, 15.6, -2.5), (6, 4, 5), hm)
heart.cube((-1, 13.6, -1.5), (2, 3, 3), bronze)
heart.box((0, 32, 0), (4, 5, 4), bronze)
m.spring('clapper', stiffness=10, damping=.9, gravity=.8, drag=.2, max=14, inertia=1)

# ================================================================ damage layers
for k, ns in ((1, ('fl', 'fr')), (2, ('fr', 'br')), (3, ('bl', 'fl'))):
    c = root.bone('crack%d' % k, (0, 0, 0))
    for n in ns:
        F = rot3((0, NAMES[n], 0))
        for i in ((1, 3) if k < 3 else (0, 2, 4)):
            p, q_ = PTS[i], PTS[i + 1]
            A, B = np.array([0, q_[1], -q_[0]]), np.array([0, p[1], -p[0]])
            r = (float(np.degrees(np.arctan2(A[2] - B[2], A[1] - B[1]))), NAMES[n], 0)
            c.box(tuple(F @ ((A + B) / 2)), (WID[i], np.linalg.norm(A - B) + 3.2, DEP[i]), crack_salt(cracks=2, holes=1, reach=1, seedling=k * 5 + i), rot=r, inflate=.2, drop='up down')
    sh = c.bone('shard%d' % k, tuple(rot3((0, YAW[k], 0)) @ np.array([0, 6, -62])), (0, YAW[k], 0))
    for j, da in enumerate((-30, 0, 30)):
        for t in ('lip', 'bow', 'low'):
            pass
rb = root.bone('rubble', (0, 0, 0))
pile(rb, 8, 46, 14, 14, [rubble_m, rubble_low, rubble_m, rubble_verd], size=(9, 20))

# ================================================================ rig
m.socket('muzzle', 'bell', (0, 30, -36))
m.socket('heart', 'heart', (0, 24, 0))
m.socket('head', 'bell', (0, 90, 0))
m.socket('chest', 'root', (0, 62, 0))
m.socket('overhead', 'root', (0, 152, 0))
m.socket('feet', 'root', (0, 0, 0))
m.hide('crack1', 'crack2', 'crack3')
m.floating.update(['bell', 'clapper', 'heart', 'hoist', 'water', 'ring'] + ['quarter%d' % k for k in range(1, 5)] + ['team_cloth', 'team_cloth_fr', 'team_cloth_bl', 'team_cloth_br'])

# ================================================================ clips (first simple set)
c = m.clip('idle', 8.0, loop=True)
gone(c, 'rubble')
c.sway('bell', 'x', 1.3, 4.0)
c.scale('heart', [(0, 1), (.12, 1.10, 'out_quad'), (.30, 1.0), (.42, 1.06, 'out_quad'), (.75, 1), (2.0, 1), (2.12, 1.10, 'out_quad'), (2.30, 1.0), (2.42, 1.06, 'out_quad'), (2.75, 1),
                  (4.0, 1), (4.12, 1.10, 'out_quad'), (4.30, 1.0), (4.42, 1.06, 'out_quad'), (4.75, 1), (6.0, 1), (6.12, 1.10, 'out_quad'), (6.30, 1.0), (6.42, 1.06, 'out_quad'), (6.75, 1)])
m.clip_from('run', 'idle')
c = m.clip('attack', 3.0)
c.rot('bell', [(0, (0, 0, 0)), (.55, (-15, 0, 0), 'in_out_sine'), (1.25, (16, 0, 0), 'in_out_sine'), (1.95, (-9, 0, 0), 'in_out_sine'), (2.5, (4, 0, 0), 'in_out_sine'), (3.0, (0, 0, 0), 'in_out_sine')])
c.mark('ring', .95)
m.clip_from('attack_2', 'attack')
c = m.clip('hit', .5)
c.rot('bell', [(0, (0, 0, 0)), (.05, (1.6, 0, 1.2), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c = m.clip('crack', 1.2)
c.rot('bell', [(0, (0, 0, 0)), (.08, (6, 0, 4), 'out_quart'), (1.2, (0, 0, 0), 'out_elastic')])
c = m.clip('death', 3.2)
c.pos('bell', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.7, (0, -20, 0), 'in_quad')])
c.scale('rubble', [(0, 0), (1.3, 0, 'linear'), (1.8, 1, 'out_quad')])
for n, a in NAMES.items():
    c.rot('rib_' + n, [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.6, (-80, 0, 0), 'in_quad')])
c = m.clip('spawn', 2.0)
c.pos('bell', [(0, (0, 60, 0)), (1.4, (0, 0, 0), 'out_bounce')])
m.save()
