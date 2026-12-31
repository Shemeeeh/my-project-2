"""Mala latarnia: a short, slightly crooked salt-brick lighthouse. Its lamp is one big sleepy bronze eye under a tin hat."""
from _budowle import *

m = Model('latarnia_mala', gradient=.75)
root = m.bone('root')

# ================================================================ plinth: two worn steps, sea growth, a door
base = root.bone('base', (0, 0, 0))
drum(base, 0, 0, 0, 6, 46, WALL_LOW, cut=10, yaw=2, drop='down')
drum(base, 0, 0, 6, 8, 40, WALL, cut=8, yaw=-1, drop='down')
base.cube((-7.5, 5, -25), (15, 4, 7), STONE_LOW, rot=(0, 3, 0))                     # doorstep
base.cube((-6, 8.6, -23), (12, 5, 6), STONE)
for x, y, z, sx, sy, sz, ry, mt in ((19, 0, -19, 9, 8, 7, 24, STONE_LOW), (24.5, 0, -13, 5, 5, 6, -12, STONE_LOW), (20, 0, 20, 8, 6, 8, 35, STONE_LOW)):
    base.cube((x - sx / 2, y, z - sz / 2), (sx, sy, sz), mt, rot=(4, ry, -5))
barnacles(base, ((17.5, 8.2, -16.5, 2, 10, 20), (14.6, 8.8, -19.4, 1, 0, -20), (-22.4, 4, 8, 2, 0, 80), (-22, 6.4, 11, 1, 20, 60), (22.6, 4.6, -10, 2, 0, -80)))
for x, z, h, w, ry in ((21, -9, 11, 5, 80), (-18, -17.5, 13, 5, 35), (-21.5, 14, 10, 5, -70)):
    base.plane((x - w / 2, 0, z), (w, h, 0), kelp, rot=(-8, ry, 0), pivot=(x, 0, z))
# the keeper's shed, leaning on the tower for company
shed = base.bone('shed', (14, 8, 4), (0, 0, -1.5))
shed.cube((13, 6, -6), (12, 14.5, 19), wood_pale)
shed.cube((12, 20.6, -8), (17, 2, 23), verd_calm, rot=(0, 0, -17), pivot=(14, 23, 4))
shed.cube((13, 19, -5.5), (5, 4, 18), wood_big)
shed.cube((24, 12, -1), (2, 7, 7), wood_big)
shed.cube((24.4, 13, 0), (2, 5, 5), glass_dark)
shed.cube((19, 24, 7), (3, 9, 3), iron)
shed.cube((18.4, 31, 6.4), (4.2, 2, 4.2), iron, rot=(0, 0, 8))
# mooring bollard with a hawser
drum(base, -17.5, 13, 6, 10, 7, iron, cut=1.5)
base.cube((-22, 15.5, 8.5), (9, 2.5, 9), iron, rot=(0, 20, 0))
drum(base, -17.5, 13, 8, 3.6, 9, rope, cut=2, yaw=12)

# ================================================================ crooked neck
s1 = root.bone('shaft1', (0, 14, 0))
drum(s1, 0, 0, 13, 27, 33, WALL, faces={'ends': HOLLOW})
s2 = s1.bone('shaft2', (0, 40, 0), (0, 5, 2.4))
drum(s2, 0, 0, 39.5, 24.5, 27, WALL, faces={'ends': HOLLOW})
s3 = s2.bone('shaft3', (0, 64, 0), (0, -9, -5.2))
drum(s3, 0, 0, 63.5, 21, 22, WALL_CALM, faces={'ends': HOLLOW})
drum(s2, 0, 0, 38.6, 3, 35, wood_big, cut=8, yaw=2, rot=(0, 2, 1))                  # timber hoops where the courses slipped
drum(s3, 0, 0, 62.6, 2.6, 29, verd, cut=7, rot=(1.2, 4, -1))

# door
s1.cube((-7, 13, -18.6), (3, 17, 4), STONE, rot=(0, 0, -.8))
s1.cube((4, 13, -18.6), (3, 17, 4), STONE)
s1.cube((-6.5, 29.6, -19), (13, 4, 4), CAP, rot=(0, 0, 2))
s1.cube((-2, 32.4, -19.4), (4, 4, 4), STONE)
door = s1.cube((-4, 13, -17.9), (8, 17, 2), wood_nailed)
door.art('north', """
.######.
........
........
.....oo.
.....oo.
........
........
........
........
.######.
""", {'#': (IRON, 3), 'o': (BRASS, 4)}, at=(0, 3))
# windows: each looks another way
porthole(s2, (3, 53, -13.5), 'north', r=4)
porthole(s1, (-16.5, 28, 1), 'west', r=4)
porthole(s2, (1, 51, 13.5), 'south', r=4)
s2.cube((-1, 47.2, -15.4), (8, 1.6, 3), STONE)
# a lifebuoy nobody came back for
buoy = s2.bone('buoy', (14.4, 60, 1), (0, 0, -5))
cutout(buoy, (15.2, 53, 1), """
...vvooov...
..vvvooovv..
.vvvooooovv.
vvvo....ovvv
ooo......ooo
oo........oo
oo........oo
ooo......ooo
vvvo....ovvv
.vvvooooovv.
..vvvooovv..
...vvooov...
""", mat.plain(CRUST, level=.80, contact=0, ao=0), axis='z', pal={'v': (VERDI, -.38)})
buoy.cube((13.6, 58, .4), (2.6, 3, 1), rope)
cutout(buoy, (13.9, 52.4, 1), '\n'.join('...######...' if r in (0, 11) else '.##########.' if r in (2, 9) else '..########..' if r in (1, 10) else '############' for r in range(12)), void, axis='z')
m.spring('buoy', stiffness=50, damping=4, gravity=.6, max=16, inertia=.5)

# ladder at the back, one rung short
def rungs(t):
    t.cut(~((t.v % 5 == 2) & (t.v != 27)))
back = s1.bone('ladder', (0, 14, 20), (4.2, 0, 1.5))
for x in (-5, 4):
    back.cube((x, 13, 19), (1.4, 72, 1.6), wood_pale)
back.plane((-4, 13, 19.8), (8.4, 72, 0), mat.custom(TIMBER_PALE, fn=rungs, level=.6))

# ================================================================ gallery
top = s3.bone('top', (0, 84, 0), (0, 4, 2.2))
drum(top, 0, 0, 79.5, 4, 26, verd, cut=5)
top.cube((-16, 83, -23.5), (32, 3, 47), wood)
top.cube((-23.5, 83.02, -16), (47, 3, 32), wood)
top.cube((-20, 82.6, -20), (40, 2.2, 40), wood_big)
for a in range(8):                                                                  # brackets
    q = np.radians(22.5 + 45 * a)
    d = np.array([np.sin(q), 0, -np.cos(q)])
    top.limb(tuple(d * 21.5 + [0, 83, 0]), tuple(d * 11 + [0, 68, 0]), (2.4, 2.4), wood_big, grow=.2)
P = [(16, -22.8), (22.8, -16), (22.8, 16), (16, 22.8), (-16, 22.8), (-22.8, 16), (-22.8, -16), (-16, -22.8)]
for i, (x, z) in enumerate(P):
    lean = (0, 0, 0) if i != 7 else (-13, 0, 9)
    top.cube((x - .8, 85.5, z - .8), (1.6, 9.4, 1.6), verd_raw, rot=lean, pivot=(x, 86, z))
rail = Lace(VERDI, kind='bars', every=5, bent=.12)
for z in (-22.8, 22.8):
    top.plane((-15.5, 86, z), (31, 8, 0), rail)
for x in (-22.8, 22.8):
    top.plane((x, 86, -15.5), (0, 8, 31), rail)
for i in (0, 2, 4):                                                                 # corner rails; the fourth one is gone
    (x0, z0), (x1, z1) = P[i], P[i + 1]
    top.limb((x0, 93.6, z0), (x1, 93.6, z1), (1, 1), verd_raw, grow=.3)
# fog bell on a bracket
top.cube((18.6, 97, -22), (1.4, 1.4, 8), iron, rot=(0, -45, 0), pivot=(19.3, 97, -19.3))
top.cube((18.5, 85.5, -20.1), (1.6, 13, 1.6), iron, rot=(0, -45, 0))
fb = top.bone('fogbell', (20.8, 97, -20.8), (0, 45, 0))
fb.cube((18.8, 90, -22.8), (4, 5, 4), brass)
fb.cube((18.1, 88.6, -23.5), (5.4, 2, 5.4), brass)
fb.cube((20.2, 87, -21.4), (1.2, 2, 1.2), iron)
fb.cube((20.2, 94.6, -21.4), (1.2, 3, 1.2), rope)
m.spring('fogbell', stiffness=30, damping=2.4, gravity=.7, max=40)

# ================================================================ the eye. lamp_head = yaw by code, lamp = everything clips move
head = top.bone('lamp_head', (0, 88, 0), (0, -5, -1.4))
drum(head, 0, 0, 86, 2.6, 23, bronze, cut=6)
head.cube((-17.5, 88, -4), (35, 3, 8), verd_riv)
for s in (-1, 1):
    x = 16 * s
    head.cube((x - 1.5, 88, -4), (3, 14, 8), verd)
    head.cube((x - 1.5, 101, -3), (3, 23.5, 6), verd)
    for a in (0, 45):                                                               # hinge pin
        head.box((x + 1.2 * s, 106, 0), (2.6 - a * .001, 6.4, 6.4), brass, rot=(a, 0, 0))
Y = 106
lamp = head.bone('lamp', (0, Y, 0), (3, 0, 0))
disc(lamp, (0, Y, 0), 11.6, 15, verd_calm, axis='z')
roundel(lamp, 0, Y, 9, 7, 3.4, verd)
roundel(lamp, 0, Y, 5, 10, 2.4, brass)
lamp.cube((-2.5, Y - 2.5, 11), (5, 5, 3.4), iron, rot=(0, 0, 20))
lamp.cube((-14.6, Y - 2, -2), (29.2, 4, 4), iron)
lamp.limb((8, Y + 9, 6), (12, Y + 17, 11), (2.4, 2.4), bronze, grow=0)               # crooked smoke pipe
lamp.cube((10.2, Y + 15.6, 9.2), (4, 4, 4), bronze, rot=(20, 0, -20))
C = (0, Y, 0)
rim = lamp.ring((0, Y, -8), 12.4, 3.4, 3, brass, axis='z')
glassm = lens(core=4.1, rings=2.2, radius=10.4, center=C)
lamp.cube((-10, Y - 6, -9.6), (20, 12, 2), glassm)
lamp.cube((-6, Y - 10, -9.6), (12, 20, 2), glassm)
lamp.cube((-8, Y - 8, -9.58), (16, 16, 2), glassm)
iris = lamp.bone('iris', (0, Y, -10))
iris.cube((-5, Y - 5, -10.9), (10, 10, 1.4), glassm)
# lids: a visor that opens like a helmet. The upper one hangs a little: this lighthouse never slept enough
def lid(name, angles, w, mt, r=16.6, tone=0.0, lip=None):
    b = lamp.bone(name, (0, Y, 0))
    for i, a in enumerate(angles):
        b.cube((-w / 2, Y - 3.6, -r), (w, 7.2, 1.8), mt, rot=(a, 0, 0), pivot=(0, Y, 0), tone=tone + .03 * (i % 2))
    e, s = lip
    b.cube((-w / 2 - .4, Y - .9, -r - .7), (w + .8, 1.8, 2.8), brass, rot=(e, 0, 0), pivot=(0, Y, 0))
    return b
lid('lid_up', (47, 70, 93), 26, verd, lip=(35, 0))
lid('lid_lo', (-52, -75), 25, verd, tone=-.05, lip=(-40, 0))
# light burst, only seen in attack
def burst(t):
    x, y = t.u - (t.w - 1) / 2, t.v - (t.h - 1) / 2
    r, a = np.hypot(x, y), np.arctan2(y, x)
    ray = np.abs(np.sin(a * 4 + .3)) ** 6
    on = r < 6 + 22 * ray * (.55 + .45 * np.abs(np.sin(a * 2 + 1)))
    t.color(on, '#c9f5e4', glow=.65)
    t.color(on & (r < 5 + 13 * ray), '#eafff5', glow=.9)
    t.color(r < 6, '#fbfff8', glow=1.0)
    t.cut(~on)
flare = lamp.bone('flare', (0, Y, -13))
flare.plane((-24, Y - 24, -13), (48, 48, 0), mat.custom(LIGHT, fn=burst))
# tin hat on the yoke, dented
hat = head.bone('hat', (0, 124, 0), (0, 8, 4))
disc(hat, (0, 125, 0), 23, 2.2, verd)
disc(hat, (0, 127.6, 0), 17.6, 3.4, verd_calm, tone=.03, drop='down')
disc(hat, (.4, 130.6, .2), 12, 3.4, verd_calm, tone=.05, drop='down')
drum(hat, .8, .4, 131.6, 4.4, 12, verd_calm, cut=3, yaw=20)
hat.cube((-2.2, 135, -2.6), (6, 3, 6), brass, rot=(0, 30, 6))
hat.cube((-.7, 136, -.7), (1.4, 9, 1.4), iron)
vane = hat.bone('vane', (0, 141, 0), (0, 32, 0))
cutout(vane, (0, 143, 0), """
.......####.........
##...##########.....
###.#############...
################e##.
###.###############.
##...############...
#......#######......
.........##.........
""", verd_raw, pal={'e': '#2c2630'})
vane.cube((-.7, 141, -.7), (1.4, 3, 1.4), iron)

# ================================================================ banners for the team tint
banner(m, top, 'team_cloth', -12, 83.5, -24.6, 13, 42, segs=3)
top.cube((-20, 83.6, -25.4), (15, 1.6, 1.6), wood_big)
tb = banner(m, top, 'team_cloth_b', 12, 83.5, 24.6, 13, 42, segs=3)
top.cube((4.5, 83.6, 23.8), (15, 1.6, 1.6), wood_big)

# ================================================================ paint across cubes
tide(m, 17, 5, bones=['base', 'shaft1', 'shed'])
m.decal(below(74, 6, 3) & -below(60, 0), ramp=SALT.mix('#6fa08c', .28), bones=['shaft3'], mats=[WALL_CALM], lock=False)      # verdigris runs under the collar
m.decal(line([(6, 47, -13.5), (6.4, 42, -13.5), (5.8, 37, -16.5)], .7), ramp=SALT.mix('#7a6a5c', .4), mats=[WALL], lock=False)

# ================================================================ damage layers
k1 = s1.bone('crack1', (0, 14, 0))
drum(k1, 0, 0, 14, 25, 33, crack_salt(cracks=2, holes=1, reach=.95), third=False, inflate=.16, drop='up down')
rubble(k1, [(11, 16, -21.5, 6, 5, 5, 10, 30, 14, STONE), (15, 7, -22, 7, 5, 6, 0, 20, 24, STONE_LOW), (-13, 16, 20, 5, 4, 6, 0, 40, 10, STONE)])
k2 = s2.bone('crack2', (0, 40, 0))
drum(k2, 0, 0, 41.8, 21, 27, crack_salt(cracks=2, holes=2, reach=1, seedling=3), third=False, inflate=.16, drop='up down')
k2.cube((-12, 51, -15), (7, 5, 4), STONE, rot=(12, 14, -9))
k2.cube((11.6, 45, 5), (4, 5, 8), STONE, rot=(0, 10, 12))
k2.limb((-19, 40, -10), (-24, 31, -13), (2.6, 2.6), wood_big)                         # sprung hoop end
k3 = s3.bone('crack3', (0, 64, 0))
drum(k3, 0, 0, 65, 15, 22, crack_salt(cracks=3, holes=2, reach=1, seedling=5), third=False, inflate=.16, drop='up down')
k3.cube((-12.5, 72, -8), (5, 6, 9), STONE, rot=(0, -12, 14))
k3.cube((-3, 66, 9.5), (9, 5, 4), STONE, rot=(-14, 8, 0))
k3.limb((12, 83, -23), (17, 71, -29), (2.6, 2), wood_big)                             # deck plank hanging down
k3.limb((22, 83, 10), (27, 74, 13), (2.6, 2), wood_big)

# rubble for the death clip
rb = root.bone('rubble', (0, 0, 0))
pile(rb, 5, 27, 13, 12, [rubble_m, rubble_low, rubble_m, rubble_wood, rubble_m], size=(8, 17))

# ================================================================ rig
m.socket('muzzle', 'lamp', (0, Y, -14))
m.socket('head', 'lamp', (0, Y, 0))
m.socket('chest', 'shaft2', (0, 52, 0))
m.socket('overhead', 'root', (0, 152, 0))
m.socket('feet', 'root', (0, 0, 0))
m.hide('crack1', 'crack2', 'crack3')
m.floating.update(('top', 'shed', 'fogbell'))

# ================================================================ clips
def blink(c, *ts, deep=1.0):
    for t in ts:
        c.rot('lid_up', [(t, (0, 0, 0), 'linear'), (t + .09, (-46 * deep, 0, 0), 'out_quad'), (t + .15, (-46 * deep, 0, 0)), (t + .42, (0, 0, 0), 'in_out_sine')])
        c.rot('lid_lo', [(t, (0, 0, 0), 'linear'), (t + .09, (30 * deep, 0, 0), 'out_quad'), (t + .15, (30 * deep, 0, 0)), (t + .42, (0, 0, 0), 'in_out_sine')])


# idle 8 s: nods off, catches itself, blinks twice, looks up as if nothing happened
c = m.clip('idle', 8.0, loop=True)
gone(c, 'flare', 'rubble')
c.rot('lid_up', [(0, (-4, 0, 0)), (1.0, (-4, 0, 0)), (3.4, (-30, 0, 0), 'in_out_sine'), (3.75, (-34, 0, 0)), (3.9, (6, 0, 0), 'out_back'), (4.5, (0, 0, 0)), (4.6, (-46, 0, 0), 'out_quad'), (4.66, (-46, 0, 0)),
                 (4.8, (0, 0, 0), 'out_quad'), (4.88, (-46, 0, 0), 'out_quad'), (4.94, (-46, 0, 0)), (5.2, (2, 0, 0), 'in_out_sine'), (7.0, (0, 0, 0))])
c.rot('lid_lo', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (3.4, (12, 0, 0), 'in_out_sine'), (3.75, (14, 0, 0)), (3.9, (-5, 0, 0), 'out_back'), (4.5, (0, 0, 0)), (4.6, (30, 0, 0), 'out_quad'), (4.66, (30, 0, 0)),
                 (4.8, (0, 0, 0), 'out_quad'), (4.88, (30, 0, 0), 'out_quad'), (4.94, (30, 0, 0)), (5.2, (0, 0, 0), 'in_out_sine')])
c.rot('lamp', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (3.5, (-13, 0, 0), 'in_out_sine'), (3.75, (-14, 0, 0)), (3.95, (9, 0, 0), 'out_back'), (4.6, (4, 0, 0)), (5.6, (7, 0, 0)), (7.2, (0, 0, 0), 'in_out_sine')])
c.sway('hat', 'z', .7, 4.0).sway('hat', 'x', .5, 8 / 3)
c.rot('vane', [(0, (0, 0, 0)), (2.0, (0, 26, 0)), (3.2, (0, -18, 0)), (5.4, (0, 48, 0)), (6.6, (0, 12, 0))])
c.sway('top', 'z', .25, 8.0)

m.clip_from('run', 'idle')                                                            # buildings do not walk; kept so nothing is missing

# attack 1.45 s: wakes up, narrows its eye, burst exactly at 0.75 s (15 ticks after play)
c = m.clip('attack', 1.45)
c.rot('lid_up', [(0, (0, 0, 0)), (.12, (22, 0, 0), 'out_back'), (.28, (18, 0, 0)), (.62, (-26, 0, 0), 'in_out_cubic'), (.72, (-29, 0, 0)), (.78, (30, 0, 0), 'out_quart'), (1.05, (26, 0, 0)), (1.45, (0, 0, 0), 'in_out_sine')])
c.rot('lid_lo', [(0, (0, 0, 0)), (.12, (-12, 0, 0), 'out_back'), (.28, (-10, 0, 0)), (.62, (18, 0, 0), 'in_out_cubic'), (.72, (20, 0, 0)), (.78, (-16, 0, 0), 'out_quart'), (1.05, (-12, 0, 0)), (1.45, (0, 0, 0), 'in_out_sine')])
c.rot('lamp', [(0, (0, 0, 0)), (.16, (12, 0, 0), 'out_cubic'), (.62, (-9, 0, 0), 'in_out_cubic'), (.73, (-10, 0, 0)), (.82, (17, 0, 0), 'out_quart'), (1.45, (0, 0, 0), 'out_back')])
c.pos('lamp', [(0, (0, 0, 0)), (.62, (0, -.6, 1.2)), (.73, (0, -.8, 1.4)), (.80, (0, 1, 3.2), 'out_quart'), (1.45, (0, 0, 0), 'out_back')])
c.scale('iris', [(0, 1), (.2, .8, 'out_quad'), (.62, 1.25, 'in_out_sine'), (.73, 1.3), (.78, 1.75, 'out_quad'), (1.45, 1)])
c.pos('iris', [(0, (0, 0, 0)), (.73, (0, 0, -.6)), (.78, (0, 0, -1.4)), (1.45, (0, 0, 0))])
c.scale('flare', [(0, 0), (.60, 0, 'linear'), (.72, .22, 'in_quad'), (.79, 1.15, 'out_quart'), (.92, .85, 'linear'), (1.1, 0, 'in_quad'), (1.45, 0)])
c.rot('flare', [(0, (0, 0, 0)), (.7, (0, 0, -20)), (1.1, (0, 0, 35), 'out_quad')])
c.rot('hat', [(0, (0, 0, 0)), (.73, (3, 0, 0)), (.82, (-7, 0, 3), 'out_quart'), (1.45, (0, 0, 0), 'out_elastic')])
c.rot('top', [(0, (0, 0, 0)), (.73, (-.6, 0, 0)), (.82, (1.6, 0, 0), 'out_quart'), (1.45, (0, 0, 0), 'out_back')])
c.mark('charge', .3).mark('fire', .75)
c = m.clip_from('attack_2', 'attack', speed=1.3)

# hit 0.5 s: a flinch from the ground up
c = m.clip('hit', .5)
c.rot('shaft1', [(0, (0, 0, 0)), (.05, (.9, 0, .9), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('shaft2', [(0, (0, 0, 0)), (.07, (1.3, 0, 1.2), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('hat', [(0, (0, 0, 0)), (.09, (-6, 0, -5), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('lid_up', [(0, (0, 0, 0)), (.06, (-34, 0, 0), 'out_quad'), (.2, (-30, 0, 0)), (.5, (0, 0, 0), 'in_out_sine')])
c.rot('lid_lo', [(0, (0, 0, 0)), (.06, (22, 0, 0), 'out_quad'), (.2, (18, 0, 0)), (.5, (0, 0, 0), 'in_out_sine')])

# death 3.0 s: a crack, a long lean, then the neck folds, the head drops beside it, looks up at the moon and closes its eye
c = m.clip('death', 3.0)
c.rot('shaft1', [(0, (0, 0, 0)), (.08, (1.5, 0, 2), 'out_quart'), (.35, (0, 0, -1.5)), (1.0, (3, 0, 4), 'in_quad')])
c.rot('shaft2', [(0, (0, 0, 0)), (.1, (1, 0, 3), 'out_quart'), (.35, (0, 0, 0)), (1.0, (-3, 0, -9), 'in_quad')])
c.rot('shaft3', [(0, (0, 0, 0)), (.35, (0, 0, 2)), (1.0, (-6, 0, -14), 'in_quad')])
c.rot('top', [(0, (0, 0, 0)), (.35, (0, 0, 2)), (1.0, (-4, 0, -9), 'in_quad')])
c.rot('lamp', [(0, (0, 0, 0)), (.1, (14, 0, 0), 'out_back'), (.9, (-4, 0, 0)), (1.45, (20, 0, 0)), (1.75, (-14, 0, 0), 'out_quad'), (2.1, (2, 0, 0), 'out_back'), (3.0, (-3, 0, 0))])
c.rot('lid_up', [(0, (0, 0, 0)), (.1, (26, 0, 0), 'out_back'), (1.5, (20, 0, 0)), (1.70, (-46, 0, 0), 'out_quad'), (1.85, (-16, 0, 0), 'out_quad'), (2.2, (-12, 0, 0)), (2.9, (-46, 0, 0), 'in_out_sine')])
c.rot('lid_lo', [(0, (0, 0, 0)), (.1, (-10, 0, 0), 'out_back'), (1.70, (24, 0, 0), 'out_quad'), (1.9, (6, 0, 0)), (2.2, (6, 0, 0)), (2.9, (31, 0, 0), 'in_out_sine')])
c.rot('shed', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.42, (6, 0, 16), 'in_quad'), (1.55, (6, 0, 12), 'out_quad')])
c.pos('shed', [(0, (0, 0, 0)), (1.25, (0, 0, 0)), (1.5, (4, -11, 0), 'in_quad')])
c.pos('base', [(0, (0, 0, 0)), (1.35, (0, 0, 0)), (1.5, (0, -4, 0), 'out_quad')])
c.scale('rubble', [(0, 0), (1.05, 0, 'linear'), (1.5, (1.05, 1.15, 1.05), 'out_quad'), (1.8, 1, 'in_out_sine')])
c.scale('flare', [(0, 0)])
c.rot('team_cloth', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.6, (-62, 0, 0))])
c.rot('team_cloth_b', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.6, (62, 0, 0))])
tumble(c, 'shaft1', 1.0, 1.42, (-3, 2, 3), (7, 12, 9), mid=(0, 26, 0), hop=.6, rock=2)
tumble(c, 'shaft2', .96, 1.45, (-14, 5, 12), (24, 40, 62), mid=(0, 52, 0), hop=1.2, rock=4)
tumble(c, 'shaft3', .92, 1.52, (15, 5, 13), (62, -30, -40), mid=(0, 74, 0), hop=1.5, rock=5)
tumble(c, 'top', .90, 1.58, (15, 6, -9), (13, 24, -14), mid=(0, 84, 0), hop=1.4, rock=5)
tumble(c, 'lamp_head', .92, 1.66, (23, 11, -20), (46, 14, -16), mid=(0, 106, 0), up=6, hop=3, rock=8, settle=1.5)
tumble(c, 'hat', .95, 1.80, (-21, 6, -23), (-24, 40, 17), mid=(0, 126, 0), up=16, hop=5, rock=12, settle=2)
tumble(c, 'ladder', 1.0, 1.50, (-8, 3, 44), (84, 14, 0), mid=(0, 48, 19), hop=2, rock=4)
c.mark('crack', .05).mark('fall', .95).mark('impact', 1.45).mark('impact', 1.66).mark('dust', 1.5).mark('sigh', 2.9)

# spawn 1.8 s: rises out of the sea bed like a periscope, blinks at the light
c = m.clip('spawn', 1.8)
c.pos('base', [(0, (0, -15, 0)), (.5, (0, 0, 0), 'out_back')])
c.pos('shaft1', [(0, (0, -48, 0)), (.75, (0, 1.5, 0), 'out_cubic'), (.95, (0, 0, 0))])
c.pos('shaft2', [(0, (0, -25, 0)), (.4, (0, -25, 0)), (.98, (0, 1.5, 0), 'out_cubic'), (1.15, (0, 0, 0))])
c.pos('shaft3', [(0, (0, -21, 0)), (.65, (0, -21, 0)), (1.18, (0, 1.2, 0), 'out_cubic'), (1.35, (0, 0, 0))])
c.rot('lid_up', [(0, (-46, 0, 0)), (1.25, (-46, 0, 0)), (1.4, (16, 0, 0), 'out_back'), (1.5, (-46, 0, 0), 'out_quad'), (1.56, (-46, 0, 0)), (1.8, (0, 0, 0), 'out_quad')])
c.rot('lid_lo', [(0, (30, 0, 0)), (1.25, (30, 0, 0)), (1.4, (-6, 0, 0), 'out_back'), (1.5, (30, 0, 0), 'out_quad'), (1.56, (30, 0, 0)), (1.8, (0, 0, 0), 'out_quad')])
c.shake('base', (0, 0, 1.2), freq=11, start=0, end=.9)
m.save()
