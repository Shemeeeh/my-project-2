"""Wielka latarnia: the older sister. A gothic salt-brick tower on four legs, flying buttresses, a lace collar,
and on top two lenses of different size worn like spectacles under a wide verdigris hat."""
from _budowle import *

m = Model('latarnia_wielka', gradient=.7)
root = m.bone('root')

# ================================================================ steps and the inner stair
base = root.bone('base', (0, 0, 0))
drum(base, 0, 0, 0, 6, 80, WALL_LOW, cut=13, share=True, drop='down', third=False)
drum(base, 0, 0, 6, 6, 73, WALL, cut=12, yaw=1, share=True, drop='down', third=False)
core = root.bone('core', (0, 11, 0))
drum(core, 0, 0, 11, 64, 25, salt(show=.5, level=.52), cut=6, share=True, faces={'ends': HOLLOW})
base.cube((-8, 0, -44), (16, 5, 9), STONE_LOW, rot=(0, -2, 0), solid=False)
base.cube((-7, 5.5, -40.5), (14, 5, 8), STONE, rot=(0, 1, 0), solid=False)
dr = core.cube((-5, 12, -13.6), (10, 22, 2), wood_nailed)
dr.art('north', """
.########.
..........
..........
..........
.......o..
.......o..
..........
..........
..........
..........
.########.
""", {'#': (IRON, 3), 'o': (BRASS, 4)}, at=(0, 5))
core.cube((-7, 33, -15), (14, 4, 4), CAP)
for x, y, z, sx, sy, sz, ry in ((36, 0, -33, 11, 9, 9, 28), (-37, 0, 30, 10, 7, 11, 50), (-41, 0, 20, 6, 5, 6, 10), (33, 0, 37, 8, 6, 8, 15)):
    base.cube((x - sx / 2, y, z - sz / 2), (sx, sy, sz), STONE_LOW, rot=(5, ry, -4), solid=False)
barnacles(base, ((34, 9.4, -30.5, 2, 10, 20), (30.5, 7, -36, 1, 0, -20), (-39.6, 4.4, 6, 3, 0, 80), (-39.4, 7, 10, 1, 20, 60), (39.6, 4.6, 8, 2, 0, -80)))
for x, z, h, w, ry in ((38, -20, 13, 6, 80), (-30, -34, 15, 6, 35), (-38, 26, 12, 6, -70), (26, 37, 14, 6, 10)):
    base.plane((x - w / 2, 0, z), (w, h, 0), kelp, rot=(-8, ry, 0), pivot=(x, 0, z))

# ================================================================ four legs with pinnacles and flying buttresses
NAMES = {(-1, -1): 'fl', (1, -1): 'fr', (-1, 1): 'bl', (1, 1): 'br'}
for (sx, sz), n in NAMES.items():
    x, z = 28 * sx, 28 * sz
    p = root.bone('pier_' + n, (x, 11, z), (.8 * sz, 0, -.8 * sx))
    lk = m['pier_%sl' % n[0]].cubes if sx > 0 else [None] * 12
    L = lambda i: dict(like=lk[i], mirror=sx > 0)
    p.cube((x - 10, 10, z - 10), (20, 9, 20), STONE, drop='down', **L(0))
    p.cube((x - 8, 18, z - 8), (16, 55, 16), WALL, drop='up down', **L(1))
    p.cube((x - 9.5, 48, z - 9.5), (19, 4, 19), CAP, **L(2))
    p.cube((x - 9.5, 72, z - 9.5), (19, 4, 19), CAP, **L(3))
    p.cube((x - 6, 76, z - 6), (12, 13, 12), WALL_CALM, drop='up down', **L(4))
    p.cube((x - 7.5, 88, z - 7.5), (15, 3, 15), verd, **L(5))
    p.cube((x - 5, 90.8, z - 5), (10, 5, 10), verd_calm, **L(6))
    p.cube((x - 2.5, 95.6, z - 2.5), (5, 6 if n != 'br' else 3, 5), verd_calm)
    if n != 'br':                                                                    # one finial was lost long ago
        p.cube((x - 1.5, 101.4, z - 1.5), (3, 4, 3), brass, rot=(0, 45, 0))
    f = root.bone('fly_' + n, (19 * sx, 99, 19 * sz))
    f.limb((13 * sx, 113, 13 * sz), (24 * sx, 86, 24 * sz), (6, 6), STONE, roll=45 * sx * sz, grow=1)

ring_ = root.bone('spandrel', (0, 62, 0))
for a in (0, 90, 180, 270):
    kw = dict(rot=(0, a, 0))
    L = lambda i: dict(like=ring_.cubes[i]) if a else {}
    ring_.cube((-21, 61, -34), (42, 12, 12), WALL, pivot=(0, 67, 0), drop='up south ew', **L(0), **kw)
    ring_.cube((-21, 50, -33), (9, 12, 10), STONE, pivot=(0, 56, 0), tone=-.03, drop='up', **L(1), **kw)
    ring_.cube((-14, 56, -33.3), (9, 6, 10.6), STONE, pivot=(0, 59, 0), drop='up', **L(2), **kw)
    ring_.cube((12, 50, -33), (9, 12, 10), STONE, pivot=(0, 56, 0), tone=-.03, drop='up', **L(3), **kw)
    ring_.cube((5, 56, -33.3), (9, 6, 10.6), STONE, pivot=(0, 59, 0), drop='up', **L(4), **kw)
    ring_.cube((-3.5, 57, -35.4), (7, 11, 6), CAP, pivot=(0, 62.5, 0), **L(5), **kw)
ring_.cube((-28, 70, -28), (56, 4, 56), WALL_CALM, drop='down')

# ================================================================ the tower
s1 = root.bone('shaft1', (0, 74, 0), (0, 2, .8))
drum(s1, 0, 0, 74, 33, 41, WALL, cut=9, faces={'ends': HOLLOW})
drum(s1, 0, 0, 73.8, 4, 46, CAP, cut=10, drop='down', share=True)
s2 = s1.bone('shaft2', (0, 107, 0), (0, -3, -1.8))
drum(s2, 0, 0, 106.5, 40, 34, WALL_CALM, cut=8, faces={'ends': HOLLOW})
drum(s2, 0, 0, 105.4, 3.4, 43, verd, cut=9, share=True)
WIN = """
...oooo...
..oo##oo..
.oo####oo.
.o##+###o.
oo#+####oo
o#+##|##.o
o####|###o
o####|###o
o####|+##o
oooooooooo
o###+|###o
o##+#|###o
o#+##|###o
o####|##+o
o####|#+#o
oooooooooo
o###+|###o
o##+#|###o
o####|###o
o####|###o
"""
lancet = mat.custom(VERDI, level=.5, fn=lambda t: None)
def win(b, x, y, z, face):
    size = (10, 20, 2.4) if face in ('north', 'south') else (2.4, 20, 10)
    c = b.box((x, y, z), size, lancet, drop='up down', solid=False)
    G = '#1d2a36'
    c.art(face, WIN, {'o': (VERDI, 4), '#': '#26394a', '+': '#7fb0ad', '|': (VERDI, 2), '.': 'cut'}, at=(0, 0))
    c.paint('ew' if face in ('north', 'south') else 'ns', lambda t: t.cut(t.v < 4))
    f = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[face]
    b.box((x + f[0] * .4, y - 11.4, z + f[1] * .4), (13, 3, 4) if f[0] == 0 else (4, 3, 13), CAP)
win(s1, 0, 91, -20.6, 'north')
win(s1, 20.6, 92, 0, 'east')
win(s1, -20.6, 92, 0, 'west')
win(s1, 0, 91, 20.6, 'south')
# a clock that stopped with the sea. Its hand sometimes tries to go back
for zz, nm in ((-1, 'f'), (1, 'b')):
    z = 17.4 * zz
    dial = s2.cube((-11, 116, z - 1.4), (22, 22, 2.8), mat.plain(CRUST, level=.72), only='north south', solid=False)
    def marks(t):
        x, y = t.u - 10.5, t.v - 10.5
        r = np.hypot(x, y)
        a = np.degrees(np.arctan2(y, x)) % 30
        o = np.maximum(np.maximum(np.abs(x), np.abs(y)), (np.abs(x) + np.abs(y)) * .72)
        rim = o > 8.6
        t.set(rim, ramp=BRASS, level=.52, lock=True)
        t.add(rim & (o < 9.6), -.18)
        t.add(rim & (y < -x) & (o > 9.6), .20)
        t.set((r > 5.8) & (r < 8.2) & ((np.abs(x) < 1) | (np.abs(y) < 1)), ramp=TIMBER, level=.2, lock=True)
        t.set((r > 6.8) & (r < 8.0) & (np.minimum(a, 30 - a) < 5) & (np.abs(x) > 1) & (np.abs(y) > 1), ramp=TIMBER, level=.5, lock=True)
        t.set(r < 1.6, ramp=BRONZE, level=.6, lock=True)
        t.cut(o > 10.7)
    dial.paint('ns', marks)
    h = s2.bone('hand_' + nm, (0, 127, z + 1.6 * zz), (0, 0, 35 * -zz))
    h.box((0, 130, z + 1.6 * zz), (2, 8, 1), iron)
    h2 = s2.bone('minute_' + nm, (0, 127, z + 2.2 * zz), (0, 0, -70 * -zz))
    h2.box((0, 130.4, z + 2.3 * zz), (1.2, 10, .8), iron)

# ================================================================ lace collar
top = s2.bone('top', (0, 146, 0), (0, 4, 1.2))
def corbels(t):
    if not t.side:
        return
    x = (t.u + (6 - t.w % 6) // 2) % 6
    dark = (x > 0) & (x < 5) & (t.v > 3) | (x > 1) & (x < 4) & (t.v == 3)
    t.set(dark, ramp=DARK, level=.35, lock=True)
    t.set(dark & (t.v >= t.h - 2), level=.6, lock=True)
drum(top, 0, 0, 142, 9, 44, mat.custom(SALT, fn=corbels, level=.7), cut=9, drop='up', share=True)
drum(top, 0, 0, 150.6, 4, 54, STONE, cut=12, share=True)
E = 26
lace = Lace(VERDI, kind='arch', every=7)
for z in (-E, E):
    top.plane((-14.5, 154, z), (29, 10, 0), lace)
for x in (-E, E):
    top.plane((x, 154, -14.5), (0, 10, 29), lace)
for a in (45, 135, 225, 315):
    top.plane((-8, 154, -30 + 2), (16, 10, 0), lace, rot=(0, a, 0), pivot=(0, 159, 0))
PP = [(14.8, -E), (E, -14.8), (E, 14.8), (14.8, E), (-14.8, E), (-E, 14.8), (-E, -14.8), (-14.8, -E)]
for x, z in PP:
    top.cube((x - 1, 153.6, z - 1), (2, 12.6, 2), verd_raw)
for i in range(0, 8, 2):
    top.box((PP[i][0], 167, PP[i][1]), (3, 3, 3), brass, rot=(0, 45, 0))

# ================================================================ spectacles. lamp_head = yaw by code, lamp = everything clips move
head = top.bone('lamp_head', (0, 154, 0), (0, -5, -.4))
drum(head, 0, 0, 153, 5, 27, bronze, cut=6)
drum(head, 0, 0, 157, 42, 13, verd_calm, cut=3)
head.cube((-8, 160, -8), (16, 3, 16), verd_riv)
RX, RY, LX, LY = 17.5, 180, -15.5, 177.5
lamp = head.bone('lamp', (0, 178, 0), (2, 0, -3))
lamp.box((1, 178, 0), (22, 11, 13), verd)
def eye(n, x, y, r, dep):
    b = lamp.bone('lens_' + n, (x, y, 0))
    disc(b, (x, y, 1), r - .8, dep, verd_calm, axis='z')
    hoop(b, (x, y, -dep / 2 - 1), r, 3.6, 3, brass, axis='z')
    roundel(b, x, y, round(r * .72), dep / 2 + .6, 2.6, verd)
    b.box((x, y, dep / 2 + 4.4), (r * .46, r * .46, 2.8), brass, rot=(0, 0, 20))
    q = r - 2
    z0 = -dep / 2 - 2
    g = lens(core=r * .30, rings=2.3, radius=q, center=(x, y, 0))
    k = round(q * .6)
    kk = round(q * .82)
    b.cube((x - q, y - k, z0), (2 * q, 2 * k, 2), g)
    b.cube((x - k, y - q, z0), (2 * k, 2 * q, 2), g)
    b.cube((x - kk, y - kk, z0 + .02), (2 * kk, 2 * kk, 2), g)
    i = b.bone('iris_' + n, (x, y, z0))
    i.cube((x - k + 1, y - k + 1, z0 - 1.2), (2 * k - 2, 2 * k - 2, 1.4), g)
    # brow: a hood with a lip, hinged above the glass
    h = b.bone('brow_' + n, (x, y, 0))
    for j, a in enumerate((42, 66)):
        h.cube((x - r * .92, y - r * .28, -r * 1.42), (r * 1.84, r * .56 + 1, 1.8), verd, rot=(a, 0, 0), pivot=(x, y, 0), tone=.03 * j)
    h.cube((x - r * .96, y - 1, -r * 1.42 - .8), (r * 1.92, 2, 3), brass, rot=(30, 0, 0), pivot=(x, y, 0))
    fl = b.bone('flare_' + n, (x, y, z0 - 3))
    s = round(r * 1.75) * 2
    fl.plane((x - s / 2, y - s / 2, z0 - 3), (s, s, 0), mat.custom(LIGHT, fn=burst))
def burst(t):
    x, y = t.u - (t.w - 1) / 2, t.v - (t.h - 1) / 2
    r, a = np.hypot(x, y) / (t.w / 2), np.arctan2(y, x)
    ray = np.abs(np.sin(a * 4 + .3)) ** 6
    on = r < .25 + .8 * ray * (.55 + .45 * np.abs(np.sin(a * 2 + 1)))
    t.color(on, '#c9f5e4', glow=.65)
    t.color(on & (r < .2 + .5 * ray), '#eafff5', glow=.9)
    t.color(r < .25, '#fbfff8', glow=1.0)
    t.cut(~on)
eye('r', RX, RY, 16, 15)
eye('l', LX, LY, 12.5, 13)
lamp.limb((RX - 12, RY + 6, -9.5), (LX + 9, LY + 6, -8.5), (3, 3), brass, grow=.5)       # the bridge of the spectacles
# the cord, so she never loses them
cd = [(0, 0, -40), (0, 0, 16), (0, 0, 16), (0, 0, 18), (0, 0, 20)]
lk = lamp.chain('cord', 5, (LX - 12.4, LY - 1, -7), (1.4, 1.4, 6), mat.rope('#b99a58', pitch=2), axis='-y', curve=lambda i: cd[i], overlap=.4,
                spring=dict(stiffness=26, damping=2.6, gravity=.5, max=40, inertia=.8))
lk[-1].box((LX - 12.4, LY - 32, -7), (3, 3, 3), brass, rot=(0, 45, 0))

# ================================================================ the hat
hat = head.bone('hat', (0, 199, 0), (2, 0, 3.5))
disc(hat, (0, 200, 0), 31, 2.2, verd)
disc(hat, (0, 202.4, 0), 23, 3, verd_calm, tone=.03, drop='down')
drum(hat, 0, 0, 203, 8, 30, verd_calm, cut=7, share=True, drop='down', third=False)
drum(hat, .6, 0, 210, 6, 20, verd_calm, cut=5, yaw=10, tone=.04)
tip = hat.bone('hat_tip', (.6, 215, 0), (-10, 0, -14))
tip.cube((-4.4, 214, -5), (10, 5, 10), verd_calm)
tip.cube((-2, 218.6, -2.6), (5.4, 5, 5.4), verd, rot=(-8, 0, -10))
tip.cube((-1, 222.6, -1.6), (3.4, 3.4, 3.4), brass, rot=(20, 45, 0))
# hat band and its two loose ends carry the team tint
bandm = mat.linen(CLOTH, folds=0, weave=0, level=.80, grad=.4)
rib = hat.bone('team_cloth_hat', (0, 206, 15))
drum(rib, 0, 0, 204.4, 3.6, 31.6, bandm, cut=7, share=True, drop='up down', third=False)
def tail_(n, x, first, L):
    rib.chain('team_cloth_' + n, 3, (x, 206, 15.6), (6, 0, L), lambda i: cloth if i < 2 else cloth_ztail, axis='z', first=first, curve=(-14, 0, 0), overlap=.2,
                  spring=dict(stiffness=22, damping=3, gravity=.22, drag=1.6, max=45, inertia=.8))
cloth_ztail = mat.custom(CLOTH, level=.8, grad=.4, fn=lambda t: t.cut(t.lpos[..., 2].max() - t.lpos[..., 2] < 2.6 - np.abs(t.lpos[..., 0] - t.lpos[..., 0].mean())))
tail_('ra', 3, (28, 12, 0), 11)
tail_('rb', -3, (36, -10, 0), 9)

# ================================================================ long banners
banner(m, top, 'team_cloth', -18, 151, -28.6, 15, 64, segs=4, emblem=EMBLEM_BELL)
top.cube((-27, 151.2, -29.4), (18, 1.8, 1.8), wood_big)
top.cube((-19, 151, -29), (2, 2, 6), wood_big)
banner(m, top, 'team_cloth_b', 18, 151, 28.6, 15, 64, segs=4, emblem=EMBLEM_BELL)
top.cube((9, 151.2, 27.6), (18, 1.8, 1.8), wood_big)
top.cube((17, 151, 23), (2, 2, 6), wood_big)

# ================================================================ paint across cubes
tide(m, 20, 7)
run = SALT.mix('#6fa08c', .30)
m.decal(below(105.5, 0) & -below(94, 9, 2.2), ramp=run, bones=['shaft1'], mats=[WALL], lock=False)
m.decal(below(88, 0) & -below(80, 6, 2.2), ramp=run, bones=['pier_' + n for n in NAMES.values()], mats=[WALL_CALM], lock=False)

# ================================================================ damage layers
k1 = s1.bone('crack1', (0, 74, 0))
drum(k1, 0, 0, 78, 27, 41, crack_salt(cracks=2, holes=2, reach=1), cut=9, third=False, inflate=.16, drop='up down')
rubble(k1, [(14, 13, -36, 9, 7, 7, 10, 30, 14, STONE), (22, 9, -41, 6, 5, 6, 0, 20, 24, STONE_LOW), (-16, 12, 38, 8, 6, 8, 0, 40, 10, STONE), (19, 82, -19, 7, 5, 6, 10, 20, 20, STONE)])
k2 = s2.bone('crack2', (0, 107, 0))
drum(k2, 0, 0, 109, 33, 34, crack_salt(cracks=3, holes=2, reach=1, seedling=3), cut=8, third=False, inflate=.16, drop='up down')
k2.cube((9, 117, -20), (9, 6, 6), STONE, rot=(14, 14, -12))
k2.cube((-20, 131, 4), (6, 6, 9), STONE, rot=(0, 10, 14))
k2.cube((5, 113, 14), (8, 5, 6), STONE, rot=(-14, -10, 6))
k3 = root.bone('crack3', (0, 62, 0))
for (sx, sz), n in NAMES.items():
    k3.cube((28 * sx - 8, 19, 28 * sz - 8), (16, 53, 16), crack_salt(cracks=2, holes=2, reach=1, seedling=7), drop='up down', like=k3.cubes[0] if k3.cubes else None, inflate=.4, rot=(.8 * sz, 0, -.8 * sx), pivot=(28 * sx, 11, 28 * sz))
for a in (0, 180):
    k3.cube((-21, 61, -34), (42, 12, 12), crack_salt(cracks=2, holes=2, reach=1, seedling=9), inflate=.18, rot=(0, a, 0), pivot=(0, 67, 0))
rubble(k3, [(-20, 12, -42, 10, 8, 9, 16, 34, 10, STONE), (30, 12, 40, 9, 7, 9, 8, 12, 20, STONE), (-42, 5, -14, 8, 8, 8, 20, 30, 14, STONE_LOW), (6, 60, -36, 8, 6, 5, 20, 14, 26, STONE)])

rb = root.bone('rubble', (0, 0, 0))
pile(rb, 8, 42, 16, 16, [rubble_m, rubble_low, rubble_m, rubble_m, rubble_verd], size=(10, 24))

# ================================================================ rig
m.socket('muzzle', 'lens_r', (RX, RY, -13))
m.socket('muzzle2', 'lens_l', (LX, LY, -12))
m.socket('head', 'lamp', (0, 179, 0))
m.socket('chest', 'shaft2', (0, 118, 0))
m.socket('overhead', 'root', (0, 232, 0))
m.socket('feet', 'root', (0, 0, 0))
m.hide('crack1', 'crack2', 'crack3')
m.floating.update(('top', 'crack3'))

# ================================================================ clips
c = m.clip('idle', 9.0, loop=True)
gone(c, 'flare_r', 'flare_l', 'rubble')
# she reads the horizon, line by line, peers over her glasses once
c.rot('lamp', [(0, (0, 0, 0)), (1.4, (3, 7, 0), 'in_out_sine'), (3.0, (3, -9, 1), 'in_out_sine'), (3.5, (5, 6, 0), 'in_out_cubic'), (5.0, (5, -8, 1), 'in_out_sine'), (5.6, (-15, 0, 4), 'in_out_cubic'),
                 (6.9, (-16, 2, 5)), (7.3, (8, 0, -2), 'out_back'), (8.1, (4, 0, 0)), (9.0, (0, 0, 0))])
BR = [(0, (0, 0, 0)), (5.3, (0, 0, 0)), (5.7, (16, 0, 0), 'out_back'), (6.9, (15, 0, 0)), (7.3, (-12, 0, 0), 'out_quad'), (7.5, (4, 0, 0), 'out_quad'), (8.2, (0, 0, 0))]
c.rot('brow_r', BR)
c.rot('brow_l', [(0, (0, 0, 0)), (2.0, (0, 0, 0)), (2.3, (12, 0, 0), 'out_back'), (3.2, (10, 0, 0)), (3.5, (0, 0, 0)), (5.4, (0, 0, 0)), (5.8, (13, 0, 0), 'out_back'), (6.9, (12, 0, 0)), (7.35, (-16, 0, 0), 'out_quad'), (8.4, (0, 0, 0))])
c.sway('hat', 'x', .8, 4.5).sway('hat_tip', 'z', 2.5, 3.0).sway('hat_tip', 'x', 2, 4.5, phase=.3)
for s, k in (('f', 1), ('b', -1)):
    c.rot('minute_' + s, [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.1, (0, 0, 7 * k), 'out_back'), (2.0, (0, 0, 7 * k)), (2.1, (0, 0, 14 * k), 'out_back'), (3.0, (0, 0, 14 * k)), (3.1, (0, 0, 21 * k), 'out_back'), (4.4, (0, 0, 21 * k)),
                          (4.7, (0, 0, -5 * k), 'in_cubic'), (4.85, (0, 0, 2 * k), 'out_quad'), (5.0, (0, 0, 0), 'in_quad')])
c.sway('top', 'z', .2, 9.0)
c.sway('team_cloth_ra1', 'x', 9, 2.25).sway('team_cloth_ra2', 'x', 12, 2.25, phase=.2).sway('team_cloth_ra3', 'x', 14, 2.25, phase=.4)
c.sway('team_cloth_rb1', 'x', 9, 1.8, phase=.3).sway('team_cloth_rb2', 'x', 12, 1.8, phase=.5).sway('team_cloth_rb3', 'x', 14, 1.8, phase=.7)
m.clip_from('run', 'idle')

# attack 1.5 s: straightens up, frowns, the big glass fires at 0.75, the small one answers at 0.90
c = m.clip('attack', 1.5)
c.rot('lamp', [(0, (0, 0, 0)), (.2, (13, 0, 3), 'out_cubic'), (.62, (-8, 0, -1), 'in_out_cubic'), (.74, (-9, 0, -1)), (.82, (12, -5, 0), 'out_quart'), (.89, (9, -3, 0)), (.97, (12, 6, 0), 'out_quart'), (1.5, (0, 0, 0), 'out_back')])
c.pos('lamp', [(0, (0, 0, 0)), (.74, (0, -1, 1.6)), (.82, (0, 1, 4), 'out_quart'), (1.5, (0, 0, 0), 'out_back')])
for n, t, k in (('r', .75, 1), ('l', .90, .8)):
    c.rot('brow_' + n, [(0, (0, 0, 0)), (.2, (20, 0, 0), 'out_back'), (.6, (-22, 0, 0), 'in_out_cubic'), (t - .02, (-25, 0, 0)), (t + .04, (30, 0, 0), 'out_quart'), (t + .25, (24, 0, 0)), (1.5, (0, 0, 0), 'in_out_sine')])
    c.scale('iris_' + n, [(0, 1), (.2, .8, 'out_quad'), (t - .1, 1.25, 'in_out_sine'), (t, 1.3), (t + .04, 1.6, 'out_quad'), (1.5, 1)])
    c.scale('flare_' + n, [(0, 0), (t - .13, 0, 'linear'), (t - .02, .22, 'in_quad'), (t + .04, 1.15, 'out_quart'), (t + .17, .85, 'linear'), (t + .33, 0, 'in_quad'), (1.5, 0)])
    c.rot('flare_' + n, [(0, (0, 0, 0)), (t - .05, (0, 0, -20 * k)), (t + .35, (0, 0, 35 * k), 'out_quad')])
c.rot('hat', [(0, (0, 0, 0)), (.73, (2, 0, 0)), (.82, (-6, 0, 2), 'out_quart'), (1.5, (0, 0, 0), 'out_elastic')])
c.rot('hat_tip', [(0, (0, 0, 0)), (.73, (4, 0, 0)), (.86, (-18, 0, 5), 'out_quart'), (1.5, (0, 0, 0), 'out_elastic')])
c.rot('top', [(0, (0, 0, 0)), (.73, (-.4, 0, 0)), (.82, (1.1, 0, 0), 'out_quart'), (1.5, (0, 0, 0), 'out_back')])
c.mark('charge', .3).mark('fire', .75).mark('fire2', .90)
m.clip_from('attack_2', 'attack', speed=1.3)

c = m.clip('hit', .5)
c.rot('shaft1', [(0, (0, 0, 0)), (.05, (.6, 0, .6), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('shaft2', [(0, (0, 0, 0)), (.07, (.8, 0, .7), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('hat', [(0, (0, 0, 0)), (.09, (-4, 0, -4), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('lamp', [(0, (0, 0, 0)), (.08, (-7, 4, 5), 'out_quart'), (.5, (0, 0, 0), 'out_back')])
for n in 'rl':
    c.rot('brow_' + n, [(0, (0, 0, 0)), (.06, (-22, 0, 0), 'out_quad'), (.2, (-20, 0, 0)), (.5, (0, 0, 0), 'in_out_sine')])

# death 3.4 s: one leg gives way, she leans, loses her hat, then everything folds. The glasses land last, a little apart
c = m.clip('death', 3.4)
c.rot('pier_fr', [(0, (0, 0, 0)), (.1, (0, 0, -2), 'out_quart'), (.8, (-4, 0, -7), 'in_quad')])
c.rot('shaft1', [(0, (0, 0, 0)), (.08, (1, 0, -1.4), 'out_quart'), (.35, (0, 0, 1)), (1.15, (-5, 0, -6), 'in_quad')])
c.rot('shaft2', [(0, (0, 0, 0)), (.1, (1, 0, -2), 'out_quart'), (.35, (0, 0, 1)), (1.15, (-4, 0, -6), 'in_quad')])
c.rot('top', [(0, (0, 0, 0)), (.35, (0, 0, 1)), (1.15, (-4, 0, -5), 'in_quad')])
c.rot('lamp', [(0, (0, 0, 0)), (.12, (12, 0, 8), 'out_back'), (1.0, (-6, 0, 4)), (1.7, (10, 0, 0)), (2.0, (-12, 0, 6), 'out_quad'), (2.4, (0, 0, 0), 'out_back')])
for n, d in (('r', 0), ('l', .25)):
    c.rot('brow_' + n, [(0, (0, 0, 0)), (.12, (24, 0, 0), 'out_back'), (1.7, (18, 0, 0)), (1.95, (-30, 0, 0), 'out_quad'), (2.15, (0, 0, 0), 'out_quad'), (2.5 + d, (0, 0, 0)), (3.1 + d, (-58, 0, 0), 'in_out_sine')])
    c.scale('flare_' + n, [(0, 0)])
    c.scale('iris_' + n, [(0, 1), (2.4 + d, 1), (3.1 + d, .3)])
c.pos('base', [(0, (0, 0, 0)), (1.6, (0, 0, 0)), (1.85, (0, -6, 0), 'in_quad')])
c.scale('rubble', [(0, 0), (1.3, 0, 'linear'), (1.8, (1.05, 1.15, 1.05), 'out_quad'), (2.1, 1, 'in_out_sine')])
for b in ('team_cloth', 'team_cloth_b'):
    c.rot(b, [(0, (0, 0, 0)), (1.4, (0, 0, 0)), (1.9, (-64 if b == 'team_cloth' else 64, 0, 0))])
tumble(c, 'spandrel', 1.10, 1.62, (4, 2, -3), (9, 18, -7), mid=(0, 62, 0), hop=1, rock=2)
tumble(c, 'pier_fr', .80, 1.45, (35, 4, -34), (-84, 24, -20), mid=(28, 46, -28), hop=2, rock=4)
tumble(c, 'pier_fl', 1.15, 1.75, (-36, 4, -28), (-40, -30, 78), mid=(-28, 46, -28), hop=2, rock=4)
tumble(c, 'pier_br', 1.15, 1.70, (36, 3, 24), (24, 60, -84), mid=(28, 46, 28), hop=2, rock=4)
tumble(c, 'pier_bl', 1.20, 1.80, (-28, 4, 34), (76, 24, 24), mid=(-28, 46, 28), hop=2, rock=4)
tumble(c, 'core', 1.35, 1.80, (6, -2, 14), (52, 20, 24), mid=(0, 42, 0), hop=.8, rock=3)
for n, t, to, ro in (('fr', .82, (40, 3, -12), (-80, 40, 10)), ('fl', 1.12, (-14, 3, -46), (-84, -50, 20)), ('br', 1.12, (14, 3, 44), (80, 70, -10)), ('bl', 1.16, (-44, 3, 8), (82, -20, 10))):
    tumble(c, 'fly_' + n, t, t + .72, to, ro, hop=3, rock=6)
tumble(c, 'shaft1', 1.10, 1.70, (-2, 6, 6), (-28, 20, -52), mid=(0, 90, 0), hop=1.2, rock=3)
tumble(c, 'shaft2', 1.05, 1.80, (20, 10, 6), (-66, -40, -30), mid=(0, 126, 0), hop=1.5, rock=4)
tumble(c, 'top', 1.02, 1.90, (6, 10, -18), (-14, 20, -12), mid=(0, 150, 0), hop=1.4, rock=4)
tumble(c, 'lamp_head', 1.05, 2.02, (-10, 13, -38), (52, -16, 14), mid=(0, 176, 0), up=8, hop=4, rock=7, settle=3)
tumble(c, 'hat', .75, 2.25, (44, 7, -26), (-28, 50, -16), mid=(0, 203, 0), up=30, hop=7, rock=12, settle=2)
c.mark('crack', .05).mark('fall', 1.05).mark('impact', 1.45).mark('impact', 1.75).mark('dust', 1.6).mark('impact', 2.02).mark('sigh', 3.2)

c = m.clip('spawn', 2.2)
for n in NAMES.values():
    c.scale('fly_' + n, [(0, 0), (1.15, 0, 'linear'), (1.45, 1, 'out_back')])
    d = {'fl': 0, 'fr': .08, 'bl': .16, 'br': .24}[n]
    c.pos('pier_' + n, [(0, (0, -112, 0)), (d + .01, (0, -112, 0)), (d + .75, (0, 2, 0), 'out_cubic'), (d + .9, (0, 0, 0))])
c.pos('spandrel', [(0, (0, -80, 0)), (.35, (0, -80, 0)), (1.05, (0, 1, 0), 'out_cubic'), (1.2, (0, 0, 0))])
c.pos('shaft1', [(0, (0, -110, 0)), (.4, (0, -110, 0)), (1.25, (0, 2, 0), 'out_cubic'), (1.4, (0, 0, 0))])
c.pos('shaft2', [(0, (0, -34, 0)), (.75, (0, -34, 0)), (1.45, (0, 1.5, 0), 'out_cubic'), (1.6, (0, 0, 0))])
c.pos('base', [(0, (0, -14, 0)), (.6, (0, 0, 0), 'out_cubic')])
c.pos('core', [(0, (0, -66, 0)), (.3, (0, -66, 0)), (1.0, (0, 0, 0), 'out_cubic')])
c.pos('hat', [(0, (0, -8, 0)), (1.5, (0, -8, 0)), (1.75, (0, 3, 0), 'out_quad'), (2.0, (0, 0, 0), 'in_quad')])
for n in 'rl':
    c.rot('brow_' + n, [(0, (-55, 0, 0)), (1.6, (-55, 0, 0)), (1.85, (18, 0, 0), 'out_back'), (2.2, (0, 0, 0))])
m.save()
