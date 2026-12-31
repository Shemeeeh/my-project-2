"""Maly dzwig: a timber harbour crane on a salt-brick drum. It casts its anchor like a fishing rod.
The operator's cabin is an old privy with a heart in the door. A gull supervises."""
from _budowle import *

m = Model('dzwig_maly', gradient=.7)
root = m.bone('root')

# ================================================================ the drum it turns on
base = root.bone('base', (0, 0, 0))
drum(base, 0, 0, 0, 7, 47, WALL_LOW, cut=11, share=True, drop='down', third=False)
drum(base, 0, 0, 6.5, 11, 40, WALL, cut=10, drop='down')
drum(base, 0, 0, 12.4, 3, 43, wood_big, cut=11, rot=(.8, 2, -.8))
disc(base, (0, 18.6, 0), 17, 3, verd_calm)
for x, y, z, sx, sy, sz, ry in ((22, 0, -18, 9, 8, 8, 24), (-23, 0, 16, 8, 6, 9, 50), (-25, 0, 8, 5, 4, 5, 10)):
    base.cube((x - sx / 2, y, z - sz / 2), (sx, sy, sz), STONE_LOW, rot=(5, ry, -4), solid=False)
barnacles(base, ((20.6, 8.2, -15.6, 2, 10, 20), (23.4, 4.4, 5, 2, 0, -80), (23.2, 6, 8, 1, 0, -70), (-20.4, 10.6, -5, 2, 0, 80)))
for x, z, h, w, ry in ((-9, -24.4, 13, 5, 6), (8, 24, 11, 5, 10), (24.4, -4, 9, 5, 84)):
    base.plane((x - w / 2, 0, z), (w, h, 0), kelp, rot=(-8, ry, 0), pivot=(x, 0, z))
base.cube((-3.5, 7.5, -21.6), (7, 7, 2), iron, solid=False)                           # mooring ring
cutout(base, (0, 7, -22), """
.#####.
##...##
#.....#
#.....#
#.....#
##...##
.#####.
""", iron, axis='x', rot=(-14, 0, 0))

# ================================================================ jib = yaw by code. Everything above turns with it
jib = root.bone('jib', (0, 20, 0))
jib.cube((-17, 20, -21), (34, 3, 45), wood)
for x in (-15, 11):
    jib.cube((x, 18.4, -23), (4, 4.4, 50), wood_big)
jib.cube((-18.5, 19, 21.5), (37, 4.6, 4), wood_big, rot=(0, 1, 0))
# A-frame
mast = jib.bone('mast', (0, 23, 6))
MT = (0, 113, 5)
for s in (-1, 1):
    mast.limb((3.6 * s, 114, 5), (14 * s, 22, 3), (5, 5), wood_big, grow=1.5, seed=11 if s < 0 else 12)
    mast.limb((3 * s, 110, 6), (12.6 * s, 24, 24), (3, 3), wood_big, grow=1)
mast.cube((-13, 48, 1.2), (26, 4, 4), wood_big, rot=(0, 0, 1.5))
mast.cube((-9.4, 83, 1.6), (18.8, 3.6, 3.6), wood_big, rot=(0, 0, -2))
mast.cube((-6, 110, 1.6), (12, 5, 7), verd)
roundel_x = lambda b, c, r, w, mt, **k: disc(b, c, r, w, mt, axis='x', **k)
roundel_x(mast, (0, 116.5, 5), 5, 3, brass)
for x, y, z in ((-12.2, 50, 3.6), (12.2, 50.6, 3.6)):                                  # lashings
    mast.box((x, y, z), (6.4, 5.4, 6.4), rope, rot=(0, 0, 7 if x > 0 else -7))
for s in (-1, 1):                                                                     # back stays
    mast.limb((4 * s, 113, 6), (15 * s, 24, 25), (1.2, 1.2), rope_dark, grow=0)

# winch
jib.cube((-11, 23, 9), (3, 13, 7), wood_big)
jib.cube((8, 23, 9), (3, 13, 7), wood_big)
win_ = jib.bone('winch', (0, 33, 12.5))
roundel_x(win_, (0, 33, 12.5), 4.4, 16, rope)
for x in (-7, 7):
    roundel_x(win_, (x, 33, 12.5), 6.4, 1.8, verd)
cutout(win_, (13, 33, 12.5), """
.....#.#.#.....
...#########...
..###..#..###..
.###...#...###.
.##....#....##.
###....#....###
##.....#.....##
###############
##.....#.....##
###....#....###
.##....#....##.
.###...#...###.
..###..#..###..
...#########...
.....#.#.#.....
""", iron, axis='z')
win_.cube((10, 32, 11.5), (3.6, 2, 2), iron)
win_.cube((13, 39, 11.6), (6, 1.8, 1.8), wood_pale)
mast.limb((0, 117, .5), (0, 34, 8.6), (1.4, 1.4), rope, grow=0)

# the cabin: a privy somebody rescued from a garden
cab = jib.bone('cabin', (-19, 23, 12), (1, 4, 4))
cab.cube((-26, 22, 4), (15, 33, 16), wood_pale)
cab.cube((-28, 54, 1.4), (19, 2, 21), verd_calm, rot=(-13, 0, 0), pivot=(-18, 54, 12))
cab.cube((-27, 50, 3), (17, 4, 18), wood_big)
cab.cube((-27.4, 34, 6), (2, 9, 9), wood_big)
cab.cube((-27.9, 35, 7), (2, 7, 7), glass_dark)
cd = cab.bone('cabin_door', (-24.4, 23, 3.4), (0, -14, 0))
cd.cube((-24.4, 23.6, 2.4), (12, 27, 1.6), mat.wood(TIMBER_PALE.mix('#5a8f86', .38), plank=4, knots=.1, detail=.5, nails=IRON)).art('north', """
.##.##.
#######
#######
.#####.
..###..
...#...
""", {'#': '#1f1b24'}, at=('center', 4))
cd.cube((-14.4, 35, 1.2), (1.6, 3.4, 1.6), brass)
cab.cube((-24, 23.4, 3.9), (11, 27, .3), void, only='north')
cab.cube((-14.5, 57, 15), (2.6, 9, 2.6), iron)
cab.cube((-15.2, 65, 14.4), (4, 1.6, 4), iron, rot=(0, 0, 10))
# deck clutter: barrel and a coil
drum(jib, 11, -13, 23, 12, 10, wood_pale, cut=2.5)
drum(jib, 11, -13, 25.4, 1.4, 10.6, iron, cut=2.5, share=True, drop='up down')
drum(jib, 11, -13, 31, 1.4, 10.6, iron, cut=2.5, share=True, drop='up down')
drum(jib, -9, -14, 23, 3, 11, rope, cut=3)
drum(jib, -9, -14, 25.6, 2.4, 8, rope_dark, cut=2, yaw=20)

# counterweight: tied salt blocks
wgt = jib.bone('weight', (0, 24, 25))
wgt.cube((-13, 12, 25.4), (26, 3, 14), verd_riv)
wgt.cube((-12, 15, 26), (12, 9, 12), STONE, rot=(0, 2, 0))
wgt.cube((.6, 15, 25.6), (11, 8, 12.6), STONE, rot=(0, -3, 0))
wgt.cube((-8, 23.6, 26.4), (15, 8, 11), STONE, rot=(0, 6, 2))
wgt.cube((-10.6, 14, 25), (2, 18.4, 14.4), rope_dark)
wgt.cube((6.4, 14, 25), (2, 18, 14.4), rope_dark)
for x in (-11, 9.6):
    wgt.cube((x, 14, 24), (1.6, 10, 1.6), iron)

# ================================================================ boom, hinged at its foot
F = np.array([0, 27, -15.])
T = np.array([0, 134, -58.])
boom = jib.bone('boom', tuple(F))
at_ = lambda f, x=0, d=0: tuple(F + (T - F) * f + [x, 0, 0] + np.array([0, 43, 107]) / 115.3 * d)
wb = lambda f: 10 - 7.2 * f
boom2 = boom.bone('boom2', at_(.5))
half = lambda f: boom if f < .5 else boom2
for s in (-1, 1):
    boom.limb(at_(.5, s * wb(.5)), at_(0, s * wb(0)), (4.4, 4.4), wood_big, grow=1.2, seed=21 + s)
    boom2.limb(at_(1, s * wb(1)), at_(.5, s * wb(.5)), (3.6, 3.6), wood_big, grow=1.2, seed=31 + s)
boom.cube((-12, 24, -18), (24, 5, 5), verd_riv)
for f, k in ((.14, 1), (.32, -1), (.5, 1), (.68, -1), (.84, 1)):
    w = wb(f)
    half(f).limb(at_(f + .008 * k, w), at_(f - .008 * k, -w), (2.8, 2.8), wood_pale, grow=.8)
for f0, f1, s in ((.16, .30, 1), (.34, .48, -1), (.52, .66, 1), (.70, .82, -1)):
    half(f0).limb(at_(f1, s * wb(f1)), at_(f0, -s * wb(f0)), (1.6, 1.6), wood_big, grow=0)
for f in (.5,):
    for s in (-1, 1):
        boom.limb(at_(f + .025, s * wb(f)), at_(f - .025, s * wb(f)), (6, 6), rope, grow=0)
boom2.box(tuple(T), (9, 7, 9), verd, rot=(-20, 0, 0))
roundel_x(boom2, tuple(T + [0, 1, -5]), 5, 2.4, brass)
rope_bone(boom2, 'lift1', T + [0, 1.5, 3], (0, 115, 4), 1.3, rope_dark, side=3.4)         # topping lifts, kept tight by taut()
rope_bone(boom2, 'lift2', T + [0, 5.5, -1], (0, 119.5, 3), 1.5, rope)

# ================================================================ chain, hook, anchor
HX, HZ = 0, -65
p = boom2
for i in range(4):
    y = 134 - 8.6 * i
    b = p.bone('chain%d' % (i + 1), (HX, y, HZ))
    chainlinks(b, (HX, y + 1, HZ), 2, step=4.3, size=3.4, th=1.4)
    m.spring(b.name, stiffness=30 - 3 * i, damping=5, gravity=.6, drag=.8, max=26, inertia=.35)
    p = b
hook = p.bone('hook', (HX, 100, HZ))
hook.cube((HX - 3.5, 93, HZ - 2.5), (7, 8, 5), verd)
hook.box((HX, 97, HZ), (3, 5, 6), brass, rot=(45, 0, 0))
hook.cube((HX - 1, 88.5, HZ - 1), (2, 5, 2), iron)
hook.cube((HX - 1, 87, HZ - 3), (2, 2, 6), iron)
hook.cube((HX - 1, 87, HZ - 4.6), (2, 5, 2), iron)
m.spring('hook', stiffness=26, damping=4.4, gravity=.6, max=24, inertia=.35)
an = hook.bone('anchor', (HX, 88, HZ))
anchor(an, HX, 55, HZ, barnacle=True)
fallen = root.bone('jib_fallen', (0, 20, 0)).bone('anchor_fallen', (HX, 72, HZ))                                      # the same anchor for the death clip only
anchor(fallen, HX, 55, HZ, barnacle=True)
for a, b_ in zip(an.cubes, fallen.cubes):
    b_.like = a

# ================================================================ the supervisor
g = gull(m, jib, 1, 121.6, 5, yaw=-24)

# ================================================================ team cloth
banner(m, mast, 'team_cloth', 0, 82, 3.4, 13, 36, segs=3, emblem=EMBLEM_ANCHOR, gravity=.5)
fl = mast.bone('team_cloth_flag', (0, 58, 12), (0, 0, 0))
mast.limb((-13.4, 84, 13), (-13.4, 58, 13), (1.2, 1.2), wood_pale, grow=0)
r = fl.chain('team_cloth_f', 4, (-13.4, 78, 13.8), (0, 10, 7), lambda i: cloth, axis='z', first=(6, 14, 0), curve=(3, -6, 0), overlap=.1,
             spring=dict(stiffness=24, damping=3, gravity=.12, drag=1.6, max=45, inertia=.8))
r[-1].cubes[0].paint('west', lambda t: t.cut(t.u > 6 - np.abs(t.v - 4.5) * .9))

# ================================================================ paint
tide(m, 12, 5, bones=['base'])
m.decal(below(27, 5, 4), ramp=TIMBER.mix('#4c5a44', .35), bones=['jib', 'mast'], mats=[wood_big], lock=False)
m.decal(spots(5, .18, 4) & facing((0, 1, 0)), ramp=MOSS, bones=['cabin'], mats=[verd_calm], lock=False)

# ================================================================ damage layers
k1 = root.bone('crack1', (0, 0, 0))
drum(k1, 0, 0, 7, 10, 40, crack_salt(cracks=3, holes=2, reach=1.2, course=5), cut=10, third=False, inflate=.18, drop='up down')
drum(k1, 0, 0, 0.2, 6.4, 47, crack_salt(cracks=2, holes=0, reach=1.2, seedling=4), cut=11, third=False, inflate=.18, drop='up down')
rubble(k1, [(12, 9, -23, 9, 7, 7, 10, 30, 14, STONE), (17, 3, -27, 7, 5, 6, 0, 20, 24, STONE_LOW), (-24, 8, -8, 7, 6, 8, 0, 40, 10, STONE), (10, 4, 26, 8, 6, 6, 12, 10, 20, STONE_LOW)])
k2 = mast.bone('crack2', (0, 20, 0))
for s in (-1, 1):
    k2.limb((3.6 * s, 114, 5), (14 * s, 22, 3), (5, 5), split(lo=.1, hi=.75, wide=1.7), grow=1.5, inflate=.12)
k2.cube((-6, 21, -27), (4, 2.4, 10), wood, rot=(24, 10, 6))                            # sprung planks
k2.cube((4, 20.6, -25.6), (4, 2.4, 9), wood, rot=(34, -14, 0))
k2.box((13, 62, 3), (7, 6, 7), rope, rot=(0, 0, 7))                                    # a splint and rope: held together by hope
k2.limb((16, 72, 6), (18, 52, 6), (2, 2), wood_pale, grow=0)
k2.limb((-17, 24, -22), (-26, 15, -26), (3, 2.4), wood_big)
k3 = boom.bone('crack3', tuple(F))
k3b = k3
for s in (-1, 1):
    k3.limb(at_(.5, s * wb(.5)), at_(0, s * wb(0)), (4.4, 4.4), split(lo=.25, hi=.95, wide=2), grow=1.2, inflate=.12)
    k3b.limb(at_(1, s * wb(1)), at_(.5, s * wb(.5)), (3.6, 3.6), split(lo=.05, hi=.6, wide=1.7), grow=1.2, inflate=.12)
k3.limb(at_(.60, wb(.6) + 1), at_(.52, wb(.6) + 9), (2, 2), wood_pale)                 # splinters
k3.limb(at_(.42, -wb(.42) - 1), at_(.36, -wb(.42) - 8), (2, 2), wood_pale)
k3.limb(at_(.73, wb(.73)), tuple(np.array(at_(.73, wb(.73))) + [2, -17, 0]), (2.6, 2.6), wood_pale)
k3.limb(at_(.9, -wb(.9)), tuple(np.array(at_(.9, -wb(.9))) + [-3, -26, 2]), (1.2, 1.2), rope_dark)

rb = root.bone('rubble', (0, 0, 0))
pile(rb, 21, 25, 10, 10, [rubble_m, rubble_low, rubble_wood], size=(8, 15))

# ================================================================ rig
m.socket('muzzle', 'hook', (HX, 88, HZ))
m.socket('anchor', 'anchor', (HX, 55, HZ))
m.socket('head', 'jib', (0, 112, 4))
m.socket('chest', 'jib', (0, 60, 4))
m.socket('overhead', 'root', (0, 152, 0))
m.socket('feet', 'root', (0, 0, 0))
m.hide('crack1', 'crack2', 'crack3')
m.floating.update(('anchor_fallen', 'boom2', 'mast', 'boom', 'chain3', 'hook', 'team_cloth_f1', 'anchor', 'winch', 'chain1', 'gull', 'team_cloth'))

# ================================================================ clips
def flap(c, t0, t1, hz=5.5, amp=46):
    for s, k in (('l', 1), ('r', -1)):
        c.add('gull_wing_' + s, lambda t, k=k: np.stack([0 * t, 0 * t, k * -(70 + amp * np.sin(2 * np.pi * hz * (t - t0))) * np.clip((t - t0) / .08, 0, 1) * np.clip((t1 - t) / .12, 0, 1)], -1))


c = m.clip('idle', 8.0, loop=True)
gone(c, 'rubble', 'anchor_fallen')
taut(c, 'lift1', 'mast', (0, 115, 4))
taut(c, 'lift2', 'mast', (0, 119.5, 3))
c.sway('boom', 'x', .7, 4.0).sway('boom', 'z', .3, 8.0)
c.sway('chain1', 'z', 2.2, 4.0).sway('chain1', 'x', 1.6, 8 / 3)
c.sway('anchor', 'y', 14, 8.0)
c.rot('winch', [(0, (0, 0, 0)), (2.0, (0, 0, 0)), (2.5, (-22, 0, 0), 'in_out_cubic'), (3.2, (-22, 0, 0)), (3.5, (0, 0, 0), 'out_bounce')])
c.rot('cabin_door', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (2.4, (0, -46, 0), 'in_out_sine'), (3.4, (0, -52, 0)), (4.0, (0, 13, 0), 'in_quad'), (4.12, (0, 6, 0), 'out_quad'), (4.24, (0, 13, 0), 'in_quad'), (4.9, (0, 10, 0)), (7.0, (0, 0, 0))])
c.sway('cabin', 'z', .5, 4.0, phase=.3)
c.sway('weight', 'x', .8, 4.0, phase=.2)
c.rot('gull_head', [(0, (0, 0, 0)), (.7, (0, 40, 0), 'out_back'), (1.6, (0, 40, 0)), (1.8, (10, -34, 0), 'out_back'), (2.4, (10, -34, 0)), (3.95, (-18, -30, 0)), (4.06, (24, 66, 0), 'out_quart'), (5.0, (20, 66, 0)),
                    (5.4, (0, 0, 0)), (5.8, (-24, 0, 18), 'out_back'), (6.0, (-20, 0, 18)), (6.2, (-30, 0, 18)), (6.4, (-20, 0, 18)), (7.0, (0, 0, 0))])
c.pos('gull', [(0, (0, 0, 0)), (3.98, (0, 0, 0)), (4.1, (0, 2.4, 0), 'out_quad'), (4.24, (0, 0, 0), 'in_quad')])
c.rot('gull', [(0, (0, 0, 0)), (4.4, (0, 0, 0)), (4.7, (0, 26, 0)), (7.4, (0, 26, 0)), (7.8, (0, 0, 0))])
c.scale('gull_wing_l', {0: 1}).rot('gull_wing_l', {0: (0, 0, 0)}).rot('gull_wing_r', {0: (0, 0, 0)})
for i in range(1, 5):
    c.sway('team_cloth_f%d' % i, 'y', 7 + 3 * i, 2.0, phase=.18 * i)
m.clip_from('run', 'idle')

# attack 3.6 s: hauls back, casts (release at 0.80 s, the thrown anchor should land at 1.20 s), then reels in a fresh one
c = m.clip('attack', 3.6)
c.rot('boom', [(0, (0, 0, 0)), (.50, (9, 0, 0), 'in_out_cubic'), (.60, (9.6, 0, 0)), (.80, (-13, 0, 0), 'in_quart'), (1.0, (6, 0, 0), 'out_quad'), (1.25, (-3, 0, 0)), (1.5, (1.5, 0, 0)), (1.8, (0, 0, 0)),
               (2.7, (0, 0, 0)), (2.95, (-2.5, 0, 0)), (3.6, (0, 0, 0), 'out_back')])
c.rot('winch', [(0, (0, 0, 0)), (.5, (150, 0, 0), 'in_out_cubic'), (.68, (150, 0, 0)), (.95, (-560, 0, 0), 'in_out_quad'), (1.5, (-720, 0, 0), 'out_cubic'), (1.7, (-720, 0, 0)), (2.9, (0, 0, 0), 'in_out_sine')])
c.rot('chain1', [(0, (0, 0, 0)), (.5, (14, 0, 0), 'in_out_sine'), (.62, (16, 0, 0)), (.82, (-34, 0, 0), 'in_quad'), (1.1, (20, 0, 0)), (1.5, (-9, 0, 0)), (1.9, (0, 0, 0))])
c.scale('anchor', [(0, 1), (.80, 1), (.90, .75, 'linear'), (.94, 0, 'linear'), (1.9, 0, 'linear'), (2.15, .3, 'out_quad'), (2.9, 1, 'out_back')])
c.pos('anchor', [(0, (0, 0, 0)), (.80, (0, 0, 0)), (.94, (0, 14, -46), 'linear'), (.96, (0, -50, 0), 'hold'), (1.9, (0, -50, 0), 'hold'), (2.85, (0, 1.5, 0), 'out_cubic'), (3.05, (0, 0, 0))])
c.rot('anchor', [(0, (0, 0, 0)), (.80, (-10, 0, 0)), (.94, (-60, 0, 0), 'linear'), (.96, (0, 90, 0), 'hold'), (1.9, (0, 90, 0), 'hold'), (3.2, (0, 0, 0), 'out_cubic')])
c.rot('weight', [(0, (0, 0, 0)), (.55, (-3, 0, 0)), (.85, (7, 0, 0), 'out_quart'), (1.4, (0, 0, 0), 'out_back')])
c.rot('cabin', [(0, (0, 0, 0)), (.55, (2, 0, 0)), (.86, (-6, 0, 1.5), 'out_quart'), (1.5, (0, 0, 0), 'out_elastic')])
c.rot('cabin_door', [(0, (0, 0, 0)), (.55, (0, 12, 0)), (.92, (0, -98, 0), 'out_quart'), (1.5, (0, 14, 0), 'in_quad'), (1.65, (0, -10, 0), 'out_quad'), (1.85, (0, 0, 0), 'in_quad')])
c.pos('gull', [(0, (0, 0, 0)), (.76, (0, 0, 0)), (1.15, (4, 24, 10), 'out_cubic'), (1.7, (6, 26, 12)), (2.4, (0, 0, 0), 'in_out_sine')])
c.rot('gull', [(0, (0, 0, 0)), (.76, (0, 0, 0)), (.95, (26, 30, 0), 'out_quad'), (1.8, (6, -20, 0)), (2.4, (0, 0, 0))])
c.rot('gull_head', [(0, (0, 0, 0)), (.5, (-10, 0, 0)), (.8, (-30, 0, 0)), (1.2, (-24, 20, 0)), (2.6, (0, 0, 0))])
flap(c, .78, 2.4)
taut(c, 'lift1', 'mast', (0, 115, 4))
taut(c, 'lift2', 'mast', (0, 119.5, 3))
c.mark('winch', .1).mark('drop', .80).mark('land', 1.20).mark('winch', 1.7).mark('ready', 2.95)
m.clip_from('attack_2', 'attack', speed=1.2)

c = m.clip('hit', .5)
c.rot('jib', [(0, (0, 0, 0)), (.05, (.9, 0, .9), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('boom', [(0, (0, 0, 0)), (.07, (2, 0, 1), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('cabin', [(0, (0, 0, 0)), (.07, (2, 0, 4), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.pos('gull', [(0, (0, 0, 0)), (.1, (0, 3, 0), 'out_quad'), (.24, (0, 0, 0), 'in_quad')])
flap(c, .0, .3)
taut(c, 'lift1', 'mast', (0, 115, 4))
taut(c, 'lift2', 'mast', (0, 119.5, 3))

# death 3.0 s: the chain snaps and the anchor drops, the boom breaks in two, the mast falls over it. The privy survives the longest, the gull resigns
c = m.clip('death', 3.0)
c.rot('jib', [(0, (0, 0, 0)), (.08, (1.5, 0, -2), 'out_quart'), (.4, (0, 0, 1)), (1.15, (-3, 0, 4), 'in_quad')])
c.rot('mast', [(0, (0, 0, 0)), (.08, (1, 0, 0), 'out_quart'), (.45, (-1.5, 0, 0)), (.62, (2.5, 0, -1), 'out_quart'), (1.0, (5, 0, -4), 'in_quad')])
c.rot('boom', [(0, (0, 0, 0)), (.08, (3, 0, 0), 'out_quart'), (.4, (-3, 0, 0)), (.75, (-14, 0, 2), 'in_quad')])
c.rot('boom2', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.75, (-9, 0, 0), 'in_quad')])
c.scale('anchor', [(0, 1), (.30, 1, 'hold'), (.32, 0, 'linear')])
c.scale('anchor_fallen', [(0, 0), (.30, 0, 'hold'), (.32, 1, 'linear')])
c.scale('chain1', [(0, 1), (.9, 1), (1.2, 0, 'in_quad')])
c.rot('cabin_door', [(0, (0, 0, 0)), (1.0, (0, -30, 0)), (1.8, (0, -80, 0), 'out_quad'), (2.1, (0, -60, 0)), (2.7, (0, 14, 0), 'in_out_sine')])
c.rot('winch', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.5, (-900, 0, 0), 'out_quad')])
c.pos('base', [(0, (0, 0, 0)), (1.35, (0, 0, 0)), (1.6, (0, -6, 0), 'out_quad')])
c.scale('rubble', [(0, 0), (1.05, 0, 'linear'), (1.5, (1.05, 1.15, 1.05), 'out_quad'), (1.8, 1, 'in_out_sine')])
c.pos('gull', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (1.2, (10, 40, 30), 'out_quad'), (3.0, (90, 150, 190), 'in_quad')])
c.rot('gull', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.7, (20, -100, 0)), (3.0, (10, -140, -10))])
c.scale('gull', [(0, 1), (2.6, 1), (3.0, 0, 'in_quad')])
flap(c, .3, 3.1, hz=4)
tumble(c, 'anchor_fallen', .32, .72, (4, 5, -66), (-78, 0, 24), mid=(HX, 70, HZ), hop=2.5, rock=5, settle=1)
tumble(c, 'jib', 1.15, 1.62, (4, 9, 4), (7, 10, 9), mid=(0, 21, 0), hop=.8, rock=2)
tumble(c, 'mast', 1.00, 1.72, (20, 15, 27), (58, -52, 9), mid=(0, 66, 6), hop=2, rock=3, settle=2)
tumble(c, 'boom', .75, 1.22, (-8, 9, -40), (-62, 16, 3), mid=(0, 54, -26), hop=3, rock=4)
tumble(c, 'boom2', .75, 1.34, (-34, 7, -52), (-66, 74, -4), mid=(0, 107, -47), up=5, hop=3, rock=5)
tumble(c, 'cabin', 1.2, 1.95, (-36, 11, 14), (6, 26, 74), mid=(-18, 38, 12), up=6, hop=3, rock=6, settle=1.5)
tumble(c, 'weight', .9, 1.35, (0, 5, 44), (14, 8, -8), mid=(0, 20, 32), hop=2, rock=4)
bd = np.array([0, -107, 43.])                                                          # the lifts snap and drop onto the broken boom
taut(c, 'lift1', 'mast', (0, 115, 4), until=.62, loose=(-np.degrees(np.arctan2(-107, 43)), 4, 0), dur=.5)
taut(c, 'lift2', 'mast', (0, 119.5, 3), until=.62, loose=(-np.degrees(np.arctan2(-107, 43)) - 3, -7, 0), dur=.6)
for n in ('lift1', 'lift2'):
    ts_, v_ = c.fixed[(n, 'scale')]
    v_[:, 2] *= np.interp(ts_, [.62, 1.1], [1, .8])
c.mark('snap', .30).mark('impact', .72).mark('fall', .75).mark('impact', 1.22).mark('impact', 1.62).mark('dust', 1.5).mark('impact', 1.95).mark('creak', 2.7)

c = m.clip('spawn', 2.0)
c.pos('base', [(0, (0, -20, 0)), (.5, (0, 0, 0), 'out_back')])
c.pos('jib', [(0, (0, -60, 0)), (.3, (0, -60, 0)), (.95, (0, 1.5, 0), 'out_cubic'), (1.1, (0, 0, 0))])
c.scale('jib', [(0, (1, .3, 1)), (.3, (1, .3, 1)), (.95, (1, 1.03, 1), 'out_cubic'), (1.1, 1)])
c.rot('boom', [(0, (22, 0, 0)), (.9, (22, 0, 0)), (1.35, (-5, 0, 0), 'in_out_cubic'), (1.7, (1.5, 0, 0)), (2.0, (0, 0, 0))])
c.scale('anchor', [(0, 0), (1.1, 0, 'linear'), (1.6, 1, 'out_back')])
c.rot('winch', [(0, (0, 0, 0)), (.9, (0, 0, 0)), (1.8, (720, 0, 0), 'in_out_sine')])
c.pos('gull', [(0, (30, 60, 60)), (1.2, (12, 30, 22), 'linear'), (1.9, (0, 0, 0), 'out_quad')])
c.scale('gull', [(0, 0), (.4, 1)])
flap(c, -.1, 1.9)
taut(c, 'lift1', 'mast', (0, 115, 4))
taut(c, 'lift2', 'mast', (0, 119.5, 3))
m.save()
