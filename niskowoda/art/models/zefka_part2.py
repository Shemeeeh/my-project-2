# ================================================================ GRUDA
FACE = -5.5                                                             # his front
STONE2 = STONE.tweak(dl=.03)
stone = mat.stone(STONE, size=6.0, cracks=0.10, level=0.56, detail=0.5)
stone_hi = mat.stone(STONE2, size=6.0, cracks=0.0, level=0.62, detail=0.35)
gruda = m.bone('gruda', None, (0, 0, 0))                                # stands on the ground, code owns it
gq = gruda.bone('g_ball', (0, 8, 0))                                     # rolls, falls and hops around his middle
gh = gq.bone('g_hip', (0, 4.2, 0))
gb = gh.bone('g_body', (0, 4.2, 0), (0, 0, 3))
# one calm boulder: wide hips, narrow crown, no two edges parallel
gb.cube((-6.5, 2.8, -4.4), (13, 6.4, 9), stone, rot=(0, 3, 0))
gb.cube((-5.2, 2.9, -5), (10.4, 5.8, 10.6), stone, rot=(0, -4, 0))
front = gb.cube((-5.5, 3.4, -5.5), (11, 9, 6.6), stone)
back = gb.cube((-5, 6.2, -1.4), (10, 7, 6.4), stone, rot=(-8, 3, -2))
gb.cube((-4.0, 12.2, -3.2), (7.6, 1.8, 6), stone_hi, rot=(-2, 14, 4))
gb.cube((-4.8, 2, -4), (9.6, 1.4, 8), stone, tone=-.08)
gb.cube((2.8, 7.6, .4), (3.6, 3.4, 4.4), stone_hi, rot=(-14, 28, -24))
# goggles, drawn on with chalk
front.art('north', """
.###...###.
#===#.#===#
#===###===#
#===#.#===#
.###...###.
""", {'#': CHALK, '=': '-1'}, at=(0, 1))
# brow: one heavy ledge, his whole opinion of the world
br = gb.bone('g_brow', (0, 11.8, -4.6), (7, 0, -7))
br.cube((-5.9, 11.0, -7.5), (11.8, 2.6, 4.2), stone_hi, rot=(0, 2, 0))
br.cube((-5.2, 12.4, -6.8), (5, 1.8, 3.6), stone_hi, rot=(0, 9, 5))
for s, side in ((-1, 'l'), (1, 'r')):
    q = gb.bone('g_pupil_' + side, (3 * s, 9.1, FACE - .1))
    q.cube((3 * s - 1, 8.0, FACE - .4), (2, 2.2, .6), mat.flat(INK), drop='south').art('north', "o.", {'o': '#fbf3df'}, at=(0, 0))
    l = gb.bone('g_lid_' + side, (3 * s, 10.8, FACE))
    l.cube((3 * s - 1.6, 10.5, FACE - .55), (3.2, .5, 1), stone, tone=-.05)
    h = gb.bone('g_happy_' + side, (3 * s, 9.1, FACE))                  # happy shut eye, hidden in the stone: push out by 1.2
    h.cube((3 * s - 1.5, 7.6, FACE + .6), (3, 3, .3), stone, drop='south').art('north', """
...
.#.
#.#
""", {'#': '#3a3140'})
no = gb.bone('g_nose', (0, 8, FACE))
no.cube((-1.3, 5.7, -7.6), (2.6, 2.3, 2.6), pebble, rot=(-10, 0, 6))
mo = gb.bone('g_mouth', (0, 5, FACE))
mo.plane((-4, 3.9, FACE - .1), (8, 2, 0), mat.flat('#3a3140')).art('north', """
.######.
##....##
""", {'#': '#3a3140', '.': 'cut'})
sm = gb.bone('g_smile', (0, 5, FACE))                                   # hidden inside the stone, clips push it out by 1.0
sm.plane((-4, 3.4, FACE + .6), (8, 3, 0), mat.flat('#3a3140')).art('north', """
##....##
#CCCCCC#
.######.
""", {'#': '#3a3140', 'C': '#f3e6c8', '.': 'cut'})
ja = gb.bone('g_jaw', (0, 4, -4))
ja.cube((-3.6, 2.7, -7.0), (7.2, 1.5, 3), stone_hi, rot=(-6, 0, 3))
ja.cube((1.7, 3.9, -6.8), (1, 1, 1), mat.bone(CREAM, cracks=0), rot=(0, 0, 8))       # one lower tooth
# moss quiff and a gull feather: his flying licence
pad = gb.bone('g_moss', (0, 14, 0), (0, 0, 2))
pad.cube((-3.0, 13.3, -2.4), (5.8, 1.3, 5.4), moss, rot=(-2, 16, 4))
pad.cube((-5.7, 11.6, -.6), (2.2, 2.2, 4.4), moss, rot=(0, 6, 20))
pad.cube((-5.9, 8.8, .6), (1, 3.6, 2.6), moss, rot=(0, 0, 3))
pad.chain('g_tuft', 3, (.2, 14.2, -.6), lambda i: ((3.6, 2.8, 1.8)[i], (3.0, 2.4, 1.6)[i], 1.4), moss, axis='y', first=(16, 0, -10), curve=(24, 0, -14), overlap=.4,
          spring=dict(stiffness=90, damping=6, gravity=0.0, drag=1.2, max=40))
fe = pad.bone('g_feather1', (-2.2, 14.2, 2.0), (34, 0, 18))
fe.cube((-2.45, 14.2, 1.75), (.5, 2, .5), paper_c)
fe.plane((-3.4, 15.4, 2.0), (2.4, 3, 0), paper_c)
f2 = fe.bone('g_feather2', (-2.2, 18.3, 2.0), (14, 0, 6))
f2.plane((-3.4, 18.3, 2.0), (2.4, 3, 0), paper_c).art('north', "x..\n...", {'x': 'cut'}).art('north', "###", {'#': (STONE, 1)}, at=(0, 0))
m.spring(['g_feather1', 'g_feather2'], stiffness=80, damping=5, gravity=0.0, drag=1.4, max=45)
# the cord the child tied around him, knotted at the back
ro = gb.bone('g_rope', (0, 4.6, 0))
PTS = [(-3.6, 2.5, -5.5), (-6.9, 3.3, -4.4), (-6.8, 5.0, 4.2), (-5.4, 5.3, 5.4), (5.4, 5.3, 5.4), (6.8, 5.0, 4.2), (6.9, 3.3, -4.4), (3.6, 2.5, -5.5)]
for a, b in zip(PTS, PTS[1:]):
    ro.limb(a, b, (.9, .9), cord, grow=.2)
ro.box((1.4, 5.3, 6.0), (2.2, 2, 1.4), cord, rot=(0, 0, 38))
for i, (x, rz) in enumerate(((1.0, -24), (2.0, 22))):
    ro.chain('g_end%d_' % (i + 1), 2, (x, 4.9, 6.2), (.8, .8, 2.2 - .5 * i), cord, axis='-y', first=(-14, 0, rz), curve=(6, 0, -rz * .4), overlap=.2,
             spring=dict(stiffness=60, damping=5, gravity=.3, max=50))


# arms: straight up, hanging on to the winder like a trapeze artist
def arm(side, sh, el, ha):
    s = -1 if side == 'l' else 1
    a = gb.bone('g_arm_' + side, sh)
    a.limb(sh, el, (2.2, 2.4), stone, grow=.6)
    f = a.bone('g_fore_' + side, el)
    f.limb(el, ha, (2.6, 2.6), stone_hi, grow=.2)
    h = f.bone('g_hand_' + side, ha)
    h.box((ha[0], ha[1] + .2, ha[2] + .2), (3, 2.8, 3.2), pebble, rot=(0, 0, 4 * s))
    h.box((ha[0], ha[1] - .1, ha[2] - 1.7), (2.6, 2.2, 1), pebble, rot=(6, 0, 4 * s))
    return h


ARM = {'l': ((-6.4, 8.8, -1.4), (-8.6, 13.0, -2.6), (-6.2, 17.6, -3.4)), 'r': ((6.4, 8.8, -1.4), (8.8, 13.4, -2.4), (6.2, 18.6, -3.2))}
arm('l', *ARM['l'])
hr = arm('r', *ARM['r'])
bar = hr.bone('g_bar', ARM['r'][2])
A, B = np.array(ARM['l'][2]), np.array(ARM['r'][2])
D = (B - A) / np.linalg.norm(B - A)
MID = (A + B) / 2
bar.limb(B + D * 2.8, A - D * 2.8, (1.3, 1.3), bamboo)
bar.limb(MID + D * 2.1, MID - D * 2.1, (2.6, 2.6), cord, roll=20)       # the wound-up spare line
bar.limb(MID + D * 1.3, MID - D * 1.1, (3.3, 3.3), cord, roll=50)
# the whole stone goes up a little so that the feet get daylight (typed low, easier to read against the ground)
UP = 1.5
for q in gq.tree():
    q.pivot = (q.pivot[0], q.pivot[1] + UP, q.pivot[2])
    for c_ in q.cubes:
        c_.frm = (c_.frm[0], c_.frm[1] + UP, c_.frm[2])
        c_.pivot = (c_.pivot[0], c_.pivot[1] + UP, c_.pivot[2])
ARM = {k: tuple((p[0], p[1] + UP, p[2]) for p in v) for k, v in ARM.items()}
MID = MID + (0, UP, 0)
# legs: short, bare, embarrassed
t = gh.bone('g_thigh_l', (-2.7, 5.8, .4))
t.limb((-2.7, 6, .4), (-3, 3.3, -.8), (2.3, 2.3), stone, grow=.4)
k = t.bone('g_shin_l', (-3, 3.3, -.8))
k.limb((-3, 3.3, -.8), (-3.1, 1, .3), (1.8, 1.8), pebble, grow=.4)
f = k.bone('g_foot_l', (-3.1, 1, .3))
f.cube((-4.6, 0, -2.2), (3, 1.4, 3.8), pebble)
for i in range(3):
    f.cube((-4.7 + 1.1 * i, 0, -3.2 + (.1, 0, .3)[i]), (1, 1 + (.3 if i == 2 else 0), 1.4), pebble, tone=.06)
m.foot(f, (-3.1, 0, -.4))
m.mirror('g_thigh_l')
# chalk: the strap runs round to the back, where he drew himself a pair of wings
m.decal(band('y', 8.6 + UP, 9.6 + UP) & -facing((0, 0, -1)) & -facing((0, 1, 0)) & -facing((0, 0, 1)) & -spots(2.2, .15, 4), color=CHALK, bones='g_body')
back.art('south', """
##......##
###....###
#.##..##.#
##.#..#.##
.##....##.
..#....#..
""", {'#': CHALK}, at=(0, 1))
