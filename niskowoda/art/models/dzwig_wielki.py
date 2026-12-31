"""Wielki dzwig: a harbour crane built as a crane bird. It stands on a salt tower like on one leg, and like every crane on guard it holds
a weight that it drops when somebody comes: here it is an anchor. Double: the second neck sleeps and holds a boat as the counterweight.
The treadwheel is driven by a crab, which walks sideways and therefore looks at you all the time."""
from kotwica_lib import *
from nk.geom import euler as _euler

m = Model('dzwig_wielki', gradient=.7)
root = m.bone('root')

# ------------------------------------------------------------------------------------------------ own materials
SILVER = ramp(['#3f3c44', '#5a565a', '#77736f', '#959087', '#b2ab9b', '#cfc7b3', '#e3dcc9'])                 # sea-washed shingles
COPPER = ramp(['#3a242a', '#5a3431', '#7a4839', '#9a6247', '#b8805c', '#d3a47c'])
CRAB = ramp(['#4a2f4c', '#6f4463', '#97607c', '#ba8392', '#d6aaa9', '#ecd0c4'])
TEAL = ramp(['#2f444a', '#43605f', '#5d7f78', '#7f9e92', '#a5bcab', '#c8d6c3'])
shingle = mat.scales(SILVER, size=(6, 6), second=TIMBER_PALE, level=.56, detail=1.05)
plume = mat.scales(SILVER, size=(5, 5), level=.60, detail=.8, flow='-y')
silver = mat.wood(SILVER, plank=5, knots=.12, detail=.6, level=.56)
silver_big = mat.wood(SILVER, plank=0, knots=0, detail=.6, level=.60)
skull = mat.wood(SILVER, plank=0, knots=0, detail=.6, level=.62, axis='z')
teal = mat.wood(TEAL, plank=5, knots=.05, detail=.6, level=.55, axis='y')
teal_x = mat.wood(TEAL, plank=5, knots=.05, detail=.6, level=.55)
copper = Metal(COPPER, shine=.6, hammered=.3, patina=VERDI, patina_share=.10, level=.52)
crabm = mat.shell(CRAB, gloss=.5, level=.56)
limed = mat.wood(CRUST, plank=0, knots=0, detail=.6, level=.62)
tread = mat.wood(TIMBER_PALE, plank=0, knots=0, detail=.8, level=.66, ao=.6)
eye_glass = lens(core=2.1, rings=1.6, radius=6, center=None)
eye_dead = lens(core=1.5, rings=1.5, radius=5, center=None, dim=.35)
linen = mat.linen(CLOTH, folds=.3, weave=0, level=.8)
NIGHT = mat.custom(CLOTH, level=.72, fn=lambda t: t.set((np.floor(t.lpos[..., 1] / 3).astype(int) % 2 == 0) if t.side else np.full(t.lpos.shape[:-1], bool(t.n[1] < .5)), ramp=TEAL, add=.02))


def peel(share=.30, size=4):
    """Lime wash that comes off the timber."""
    def fn(t):
        n = t.noise(size, size * 1.6, size, salt=31) + .3 * (t.border == 0)
        off = n > np.interp(share, [0, .3, .6, 1], [2, .42, .05, -1])
        t.set(off, ramp=TIMBER, add=-.08)
    return fn


# ================================================================ the leg: a salt tower with four props
base = root.bone('base', (0, 0, 0))
drum(base, 0, 0, 0, 5, 76, WALL_LOW, cut=15, share=True, drop='down', third=False)
drum(base, 0, 0, 5, 5, 66, WALL_LOW, cut=13, yaw=1.5, share=True, drop='down', third=False)
t1 = root.bone('tower1', (0, 10, 0), (0, 0, .5))
drum(t1, 0, 0, 9, 27, 53, WALL, cut=11, drop='down')
drum(t1, 0, 0, 34, 5, 57, wood_big, cut=12, share=True, yaw=-1)
t2 = t1.bone('tower2', (0, 38, 0), (0, 0, -1))
drum(t2, 0, 0, 38, 22, 45, WALL_CALM, cut=9, drop='down')
TOPM = salt(ao=0, contact=0, crust=0, show=.75, level=.60)                                # seen only when the mill is off
drum(t2, 0, 0, 57, 4, 52, CAP, cut=11, share=True, faces={'up': TOPM})
for (sx, sz), n in {(-1, -1): 'fl', (1, -1): 'fr', (-1, 1): 'bl', (1, 1): 'br'}.items():
    p = root.bone('prop_' + n, (28 * sx, 10, 28 * sz))
    lk = m['prop_%sl' % n[0]].cubes if sx > 0 else [None] * 3
    p.limb((18.5 * sx, 60, 18.5 * sz), (28 * sx, 9, 28 * sz), (7, 7), wood_big, roll=45, grow=1.5, like=lk[0], mirror=sx > 0)
    p.cube((28 * sx - 6, 8, 28 * sz - 6), (12, 7, 12), STONE_LOW, rot=(0, 45, 0), like=lk[1])
    p.limb((25.6 * sx, 22, 25.6 * sz), (27 * sx, 15, 27 * sz), (9, 9), verd_riv, roll=45, like=lk[2])
# the door, the stair, portholes
t1.cube((-9, 9, -30), (18, 26, 6), CAP, drop='south down')
door = t1.cube((-6, 9.5, -31), (12, 21, 2), wood_nailed)
door.art('north', """
.##########.
............
............
....oooo....
...o####o...
...o####o...
....oooo....
.........bb.
.........bb.
............
............
............
.##########.
""", {'#': (IRON, 2), 'o': (BRASS, 3), 'b': (BRASS, 5)}, at=(0, 4))
base.cube((-11, 0, -44), (22, 5, 9), STONE_LOW, rot=(0, 2, 0), solid=False)
base.cube((-9, 5, -39), (18, 4.6, 9), STONE, rot=(0, -1.5, 0), solid=False)
PORT = '''
..vvvvvv..
.vVVVVVVv.
vVggggggVv
vVg#g#ggVv
vVgg#g#gVv
vVggggggVv
vV#g#gggVv
vVggggggVv
.vVVVVVVv.
..vvvvvv..
'''
PORTP = {'v': (VERDI, 2), 'V': (VERDI, 4), 'g': '#26394a', '#': '#5f8f92', '.': 'cut'}
def port(b, c, d):
    """One-cube porthole with cut corners."""
    s = (1.6, 10, 10) if d in ('east', 'west') else (10, 10, 1.6)
    k = b.box(c, s, mat.plain(VERDI, level=.4), drop='up down')
    k.art(d, PORT, PORTP, at=(0, 0))
    k.paint('ns' if d in ('east', 'west') else 'ew', lambda t: t.cut((t.v < 2) | (t.v > 7)))
    return k
port(t2, (23, 48, 0), 'east')
port(t2, (-23, 48, 0), 'west')
for x, y, z, sx, sy, sz, ry in ((36, 0, -30, 11, 9, 9, 28), (-37, 0, 28, 10, 8, 11, 50), (-39, 0, 17, 6, 5, 6, 10), (28, 0, 32.5, 8, 6, 8, 15)):
    base.cube((x - sx / 2, y, z - sz / 2), (sx, sy, sz), STONE_LOW, rot=(5, ry, -4), solid=False)
barnacles(base, ((34, 9.2, -27.5, 2, 10, 20), (-37.4, 3, -8, 2, 0, 80), (37.6, 3, 6, 2, 0, -80)))
for x, z, h, w, ry in ((-20, -37, 15, 6, 8), (38, 12, 13, 6, 80), (-32, 30, 14, 6, -40)):
    base.plane((x - w / 2, 0, z), (w, h, 0), kelp, rot=(-8, ry, 0), pivot=(x, 0, z))

# ================================================================ jib = yaw by code. sway = the whole mill leaning on its pin
jib = root.bone('jib', (0, 61, 0))
disc(jib, (0, 63, 0), 29, 4, verd_riv)
top = jib.bone('sway', (0, 65, 0))
for x in (-13, 13):
    top.cube((x - 3, 64.6, -40), (6, 6, 80), wood_big)
for z in (-23, 23):
    top.cube((-27, 65.4, z - 3), (69, 6, 6), wood_big, rot=(0, 0, .5))
top.cube((-20, 71, -34), (40, 2.4, 70), wood)
top.cube((-18, 63.6, -43), (36, 5, 4), wood_big, rot=(0, 0, -.6))

# ---- the house: the body of the bird
house = top.bone('house', (0, 72, 2), (0, 0, -.8))
house.cube((-13, 72, -17), (26, 30, 40), wood)
for x in (-14, 11):
    for z in (-18, 20):
        house.cube((x, 72, z), (3, 31, 4), wood_big)
house.cube((-14.5, 100, -19), (29, 4, 44), wood_big)
GABLE = mat.wood(SILVER, plank=4, knots=.1, detail=.6, level=.56, axis='y')
house.cube((-10, 103, -16), (20, 11, 38), GABLE, only='ns')
house.cube((-5.4, 113, -16), (10.8, 9, 38), GABLE, only='ns')
port(house, (0, 91, 23.4), 'south')
for s, n in ((-1, 'l'), (1, 'r')):
    r = house.bone('roof_' + n, (0, 128, 2))
    r.box((11.0 * s, 111.5, 3), (3, 37, 50), shingle, rot=(0, 0, 33 * s), drop='down')
    r.box((17.6 * s, 100.6, 3.5), (2.4, 12, 53), shingle, rot=(0, 0, 24 * s), tone=-.03)
    for z in (-23.4, 29.4):                                                          # crossed bargeboards, as on every hut on this coast
        r.limb((-5.5 * s, 136.5, z), (20.5 * s, 96.5, z), (4.6, 2.4), teal_x if z < 0 else silver_big, grow=0, inflate=.05 * (s > 0))
m['roof_l'].cube((-3, 125.4, -22), (6, 3.6, 50), verd_calm)                            # ridge cap, falls with the left half
king = house.bone('king', (0, 126, 4))
king.cube((-3.5, 122, .5), (7, 27, 7), wood_big)
king.cube((-4.6, 144, -.6), (9.2, 5, 9.2), verd)
disc(king, (0, 152, 4), 5, 3, brass, axis='x')
KP = (0, 153, 4)
# stove pipe
pipe = m['roof_l'].bone('pipe', (-10, 110, 16))
pipe.cube((-12, 108, 14), (4, 21, 4), iron)
pipe.cube((-13, 127, 13), (6, 2, 6), iron_rust, rot=(4, 0, 9))
pipe.cube((-12.6, 116, 13.4), (5.2, 2, 5.2), copper)

# ---- the gallery of a galleon on its left
gal = house.bone('gallery', (-13, 74, 3), (0, 0, 1))
gal.cube((-29, 76, -8), (17, 23, 24), teal)
gal.cube((-31, 74, -10), (19, 4, 28), wood_big)
gal.cube((-32, 98.6, -11), (20, 2.6, 30), verd_calm, rot=(0, 0, 14), pivot=(-13, 100, 0))
gal.cube((-30.6, 95.6, -9), (18, 2.4, 26), wood_big)
WIN = """
oooooooooooooooooooo
o###o####o####o####o
o##+o###+o###+o####o
o#+#o##+#o##+#o####o
o###o####o####o####o
oooooooooooooooooooo
o###o####o####o###+o
o###o###+o####o##+#o
o###o##+#o####o####o
o###o####o####o####o
oooooooooooooooooooo
"""
gal.cube((-30.2, 83, -6), (2, 11, 20), mat.plain(BRASS, level=.5), drop='east').art('west', WIN, {'o': (BRASS, 2), '#': '#26394a', '+': '#6fa3a2'}, at=(0, 0))
gal.cube((-31, 80.6, -7.4), (3, 2.4, 22.8), silver_big)
gal.limb((-13, 62, -4), (-28, 75, -4), (3, 3), wood_big)
gal.limb((-13, 62, 12), (-28, 75, 12), (3, 3), wood_big, like=gal.cubes[-1])
# a lantern at its corner, the only light of the house
lt = gal.bone('lantern', (-31.5, 98, -12.4))
gal.cube((-33, 97.4, -14), (4, 1.6, 4), iron)
lt.cube((-33, 92, -13.9), (3, 6, 3), verd)
lt.cube((-33.3, 87.4, -14.2), (3.6, 4.8, 3.6), mat.custom(LIGHT, fn=lambda t: t.color((t.u > 0) & (t.u < t.w - 1) & t.side, '#d8f3e2', glow=.8), level=.4))
lt.cube((-33.8, 86, -14.7), (4.6, 1.6, 4.6), verd)
m.spring('lantern', stiffness=30, damping=3, gravity=.6, max=30, inertia=.5)

# ================================================================ the treadwheel
AX = np.array([0, 106, 0.])
X0, X1, R = 20.0, 38.0, 30.0
axle = top.bone('axle', tuple(AX))
wheel = axle.bone('wheel', tuple(AX))
def wring(x, th, w, r, mt):
    out = []
    side = 2 * r * np.tan(np.pi / 12)
    for i in range(12):
        out.append(wheel.cube((x - w / 2 + .03 * (i % 2), AX[1] - r, -side / 2), (w, th, side), mt, rot=(30 * i, 0, 0), pivot=(x, AX[1], 0), like=out[i % 3] if i > 2 else None))
    return out
wring(X1 - 1.5, 4.6, 3, R + .4, wood_big)
bd = []
for i in range(12):
    bd.append(wheel.cube((X0, AX[1] - R + 1, -6.4), (X1 - X0 - 3, 1.8, 12.8), tread, rot=(30 * i + 15, 0, 0), pivot=(X0, AX[1], 0), like=bd[i % 3] if i > 2 else None))
for b_ in bd[:3]:
    b_.paint('down', lambda t: t.add(t.u < 2, -.26)).paint('up', lambda t: t.add(t.u < 2, -.2))
sp = []
for i in range(4):
    sp.append(wheel.cube((X0 + .2, AX[1] - 26, 8.5), (2.2, 52, 3), wood_pale, rot=(90 * i, 0, 0), pivot=(X0, AX[1], 0), like=sp[0] if sp else None, inflate=.03 * (i % 2)))
for i in range(2):
    wheel.cube((X1 - 2.6, AX[1] - 27, -1.6), (2.2, 54, 3.2), wood_pale, rot=(90 * i + 45, 0, 0), pivot=(X0, AX[1], 0), like=wheel.cubes[-1] if i else None, inflate=.03 * i)
wheel.cylinder((28.5, AX[1], 0), 4, 28, wood_big, sides=4, axis='x')
wheel.box((X1 - 1.4, AX[1], 0), (3.4, 10, 10), verd_riv, rot=(45, 0, 0))
# the outer bearing hangs in a goal, so that the driver stays in sight
frame = top.bone('wheel_frame', (40, 70, 0))
for s in (-1, 1):
    frame.limb((41, 109, 25 * s), (41, 68, 25 * s), (4, 5), wood_big, grow=0)
    frame.limb((41, 96, 23 * s), (41, 104, 14 * s), (3, 3), wood_big, grow=1)
frame.cube((39.2, 103.4, -29), (3.8, 5.2, 58), wood_big)
frame.box((41.4, 106, 0), (6, 8, 9), verd_riv)
frame.box((45, 106, 0), (3, 4.4, 4.4), brass, rot=(45, 0, 0))

# ---- the crab. orbit turns it with the wheel, crab is its own body
orbit = top.bone('orbit', tuple(AX))
CY = 78.6
cr = orbit.bone('crab', (29, CY, 0))
cr.cube((23.5, CY + 4, -8), (10.5, 6.6, 16), crabm)
cr.cube((24.5, CY + 3, -9.4), (8.5, 6, 18.8), crabm)
cr.cube((24.4, CY + 9.6, -6.6), (8.6, 2.6, 13.2), crabm, tone=.05)
face = cr.cube((33, CY + 3.2, -6), (2, 4, 12), mat.shell(CRAB, gloss=.2, level=.72))
face.art('east', '............\n............\n..#......#..\n...######...', {'#': '-3'}, at=(0, 0))
cr.cube((23.9, CY + 7.6, -9.7), (10.6, 2.2, 19.4), linen)                              # sweatband
eyes = cr.bone('crab_eyes', (31.5, CY + 11, 0))
for s, n in ((-1, 'l'), (1, 'r')):
    e = eyes.bone('crab_eye_' + n, (31.5, CY + 11, 3.4 * s), (7 * s, 0, 0))
    e.cube((30.8, CY + 10.6, 3.4 * s - .8), (1.6, 4.4, 1.6), crabm)
    e.cube((29.8, CY + 14.4, 3.4 * s - 2), (4, 4, 4), mat.plain('#efe6d6', level=.7)).art('east', '....\n.oo.\n.o#.\n....' if s > 0 else '....\n.oo.\n.#o.\n....', {'#': '#fffaf0', 'o': '#2a2030'}, at=(0, 0))
    a = cr.bone('crab_claw_' + n, (32, CY + 5, 7.5 * s))
    k = 1 if s > 0 else .8
    a.box((33.4, CY + 4.4, 10.4 * s), (3, 3, 5), crabm)
    a.box((35.4, CY + 7, 11.2 * s), (3.4, 6.4 * k, 5.4 * k), crabm, rot=(10 * s, 0, 0))
    a.box((35.4, CY + 11.6 * k, 13.0 * s), (2.4, 4, 1.8), limed, rot=(-12 * s, 0, 0))
    a.box((35.4, CY + 11.2 * k, 9.4 * s), (2, 3, 1.4), limed, rot=(22 * s, 0, 0))
    for i in range(3):
        l = cr.bone('crab_leg%d_%s' % (i + 1, n), (25.4 + 3.3 * i, CY + 5, 8 * s))
        x = 25.4 + 3.3 * i
        l.limb((x, CY + 5, 8 * s), (x, CY + 8.6, 13 * s), (2, 2), crabm, grow=.5)
        l.limb((x, CY + 9, 12.8 * s), (x, CY + 2.4, 15.6 * s), (1.6, 1.6), limed, grow=0)

# ================================================================ front neck and head: it is awake
A, B, C, H = (np.array(v, float) for v in ((0, 78, -27), (0, 124, -43), (0, 168, -51), (0, 189, -50)))
top.cube((-13.5, 72, -34), (5, 13, 13), verd_riv)
top.cube((8.5, 72, -34), (5, 13, 13), verd_riv, like=top.cubes[-1])
top.box((0, 79, -27.4), (30, 5, 5), iron, rot=(45, 0, 0))
boom = top.bone('boom', tuple(A))
b2 = boom.bone('boom2', tuple(B))
b3 = b2.bone('boom3', tuple(C))
def neck(b, p, q, w0, w1, k=1.0, side=True):
    """One vertebra of a neck: a mast, lime-washed cheeks, a bronze collar at the upper joint."""
    d = (q - p) / np.linalg.norm(q - p)
    w = (w0 + w1) / 2
    out = [b.limb(tuple(q), tuple(p), (w, w + 1), wood_big, grow=1.5 * k)]
    if side:
        for s in (-1, 1):
            out.append(b.limb(tuple(q - d * 4 + [s * w / 2, 0, 0]), tuple(p + d * 7 + [s * w / 2, 0, 0]), (2, w * .6), limed, like=out[1] if s > 0 else None, mirror=s > 0))
            if s < 0:
                out[-1].paint('all', peel())
    c = p + d * (np.linalg.norm(q - p) - 1.5)
    out.append(b.limb(tuple(c + d * 2.5), tuple(c - d * 2.5), (w1 + 4, w1 + 5), verd, grow=0))
    return out
neck(boom, A, B, 14, 12.5)
neck(b2, B, C, 12.5, 11)
neck(b3, C, H, 11, 11, side=False)
for b, p in ((boom, B), (b2, C)):
    b.cylinder(tuple(p + [0, 1, 9.6]), 5, 3, brass, sides=6, axis='x')
# breast feathers: shingles that lap over the foot of the neck
d1 = (B - A) / np.linalg.norm(B - A)
n1 = np.array([0, d1[2], -d1[1]])                                                    # forward normal of the neck
rx1 = -float(np.degrees(np.arctan2(-d1[2], d1[1])))
for f, w, L, dep in ((15.5, 20.4, 17, 20), (26.5, 18.4, 15, 18.4), (36, 16.6, 12, 17)):
    boom.box(tuple(A + d1 * f + n1 * 1.2), (w, L, dep), plume, rot=(rx1 - 2.5, 0, 0))
c1 = B + (C - B) * .42
b2.limb(tuple(c1 + (C - B) * .07), tuple(c1 - (C - B) * .07), (14, 15), rope, grow=0)

head = b3.bone('head', tuple(H), (5, 0, 0))
XH = lambda x, y, z: (H[0] + x, H[1] + y, H[2] + z)
def hb_(b, x, y, z, sx, sy, sz, mt, **kw):
    return b.cube(XH(x, y, z), (sx, sy, sz), mt, **kw)
hb_(head, -8, -3, -10.4, 16, 15, 15.4, skull)
hb_(head, -6, -2, 4, 12, 12, 4, silver_big)
hb_(head, -6.4, 11.4, -14, 12.8, 3.2, 18, silver_big, tone=.03)
hb_(head, -5.4, 13.6, -16, 10.8, 2.6, 15, copper, rot=(7, 0, 0))
hb_(head, -5.4, -2.6, -21.6, 10.8, 14.2, 12, wood_big)
for s in (-1, 1):                                                                    # the white stripe from the eye down to the neck
    c = head.box(XH(8.0 * s, .6, 3), (1.8, 7, 12), limed, rot=(-32, 0, 0), like=head.cubes[-1] if s > 0 else None, mirror=s > 0)
    if s < 0:
        c.paint('all', peel(.2))
hb_(head, -5, 1.4, -32, 10, 8, 12, wood_big, rot=(-3, 0, 0)).art('ew', '..##.\n.###.\n.....', {'#': '#231c22'}, at=(4, 2))
hb_(head, -4, 1.2, -43.5, 8, 6, 13, wood_big, rot=(-6, 0, 0))
hb_(head, -3, .6, -55, 6, 4, 13, verd_raw, rot=(-9, 0, 0))
hb_(head, -1.5, 7.9, -42, 3, 1.6, 24, copper, rot=(-7, 0, 0))                          # ridge of the bill
beak = head.bone('beak', XH(0, 0, -17), (-2, 0, 0))
hb_(beak, -4, -3.4, -34, 8, 4, 18, wood_big)
hb_(beak, -3, -2.8, -47, 6, 2.8, 14, wood_big, rot=(-2, 0, 0))
EY = 34                                                                               # the eyes look half forward: whoever stands in the lane sees both
for s, n in ((-1, 'l'), (1, 'r')):
    q = XH(7.8 * s, 5.0, -13)
    e = head.bone('eye_' + n, q, (0, EY * s, 0))
    disc(e, q, 7.2, 2.6, brass, axis='x')
    e.box((q[0] - 1.6 * s, q[1] - .6, q[2]), (4, 11, 11), wood_big, solid=False)
    e.box((q[0] + 1.1 * s, q[1], q[2]), (1.6, 10, 10), eye_glass, only='ew').paint('ew', lambda t: t.cut((t.u + t.v < 2) | (9 - t.u + t.v < 2) | (t.u + 9 - t.v < 2) | (18 - t.u - t.v < 2)))
    l = e.bone('lid_' + n, (q[0] + 1 * s, q[1] + 5.8, q[2]), (-9, 0, 0))
    l.box((q[0] + 1 * s, q[1], q[2]), (3.6, 11.6, 12.4), verd)
    e.box((q[0] + .8 * s, q[1] + 6.8, q[2] - .4), (5, 2.6, 16.4), verd_calm, rot=(-10, 0, 0))
crest = head.bone('crest', XH(0, 12, 4))
for i, (a, z, L) in enumerate(((66, 0, 15), (44, 15, 15), (44, -15, 15), (20, 27, 13), (20, -27, 13), (24, 0, 17))):
    crest.box(XH(0, 12 + L / 2, 4), (1.6, L, 1.6), brass if i != 5 else copper, rot=(a, 0, z), pivot=XH(0, 12, 4))
disc(head, XH(0, 1.0, -54.4), 3.6, 4.6, brass, axis='x')

# ---- the scarf: team cloth
sc = b3.bone('team_cloth_scarf', tuple(C + [0, 9, 0]))
drum(sc, 0, C[2] + .3, C[1] + 6, 6, 17, cloth, cut=3, share=True, third=False)
cloth_ztail = mat.custom(CLOTH, level=.8, grad=.4, fn=lambda t: t.cut(t.lpos[..., 2].max() - t.lpos[..., 2] < 2.6 - np.abs(t.lpos[..., 0] - t.lpos[..., 0].mean())))
def tail(n, x, first, L, curve):
    sc.chain('team_cloth_' + n, 4, (x, C[1] + 9, C[2] + 8), (7, 0, L), lambda i: cloth if i < 3 else cloth_ztail, axis='z', first=first, curve=curve, overlap=.2,
             spring=dict(stiffness=22, damping=3, gravity=.22, drag=1.6, max=45, inertia=.8))
tail('sa', 3.8, (30, 26, 0), 11, (-9, 0, 0))
tail('sb', -3.8, (46, -20, 0), 9, (-9, 0, 0))

# ---- the running rope: from the king post over the sheaves
rope_bone(boom, 'lift1', B + [0, 6, 9.6], KP, 1.4, rope)
rope_bone(b3, 'lift2', H + [0, 6, 7], (0, 155.5, 2), 1.4, rope_dark, side=3)

# ---- chain, hook, anchor
HL = np.array(XH(0, -.6, -56.4))                                                       # in cube coordinates of the head
lev = head.bone('level', tuple(HL), (-5, 0, 0))                                      # takes the bind pitch of the head away
p = lev
for i in range(4):
    y = HL[1] - 8.6 * i
    b = p.bone('chain%d' % (i + 1), (HL[0], y, HL[2]))
    chainlinks(b, (HL[0], y + 1, HL[2]), 2, step=4.3, size=3.4, th=1.4)
    m.spring(b.name, stiffness=34 - 3 * i, damping=8, gravity=.9, drag=.5, max=13, inertia=.2)
    p = b
Y, HZ = HL[1] - 34.4, HL[2]
hook = p.bone('hook', (0, Y, HZ))
hook.cube((-4, Y - 9, HZ - 3), (8, 10, 6), verd)
hook.box((0, Y - 4, HZ), (9, 5, 5), brass, rot=(45, 0, 0))
hook.cube((-1, Y - 13.5, HZ - 1), (2, 5, 2), iron)
hook.cube((-1, Y - 15, HZ - 3), (2, 2, 6), iron)
hook.cube((-1, Y - 15, HZ - 4.6), (2, 5, 2), iron)
m.spring('hook', stiffness=26, damping=7, gravity=.9, drag=.4, max=14, inertia=.2)
AY = Y - 15 - 32
an = hook.bone('anchor', (0, Y - 14, HZ))
anchor_iron(an, 0, AY, HZ, rich=False)
anchor_rust(m, an.name, AY)
FZ = float(np.array(head.at(tuple(HL)))[2])
LITE = (4, 8, 10, 14, 16, 20, 23)
fallen = jib.bone('anchor_fallen', (0, AY + 17, FZ))                                  # the same anchor for the death clip only
anchor_iron(fallen, 0, AY, FZ, rich=False)
anchor_rust(m, fallen.name, AY)
for a, b_ in zip(an.cubes, fallen.cubes):
    b_.like, b_.solid = a, False
fallen.cubes[:] = [c for i, c in enumerate(fallen.cubes) if i not in LITE]                # seen for a moment only

# ================================================================ back neck: it sleeps and holds the boat
A2, B2, H2 = (np.array(v, float) for v in ((0, 78, 30), (0, 118, 47), (0, 150, 52)))
top.box((0, 79, 30), (24, 4.4, 4.4), iron, rot=(45, 0, 0))
top.cube((-10.5, 72, 24), (4, 11, 11), verd_riv)
top.cube((6.5, 72, 24), (4, 11, 11), verd_riv, like=top.cubes[-1])
bb = top.bone('boomb', tuple(A2))
bb2 = bb.bone('boomb2', tuple(B2))
neck(bb, A2, B2, 11, 10)
neck(bb2, B2, H2, 10, 9, side=False)
bb.cylinder(tuple(B2 + [0, 1, -8.4]), 4, 3, brass, sides=6, axis='x')
hb = bb2.bone('headb', tuple(H2), (-27, 180, 0))
XB = lambda x, y, z: (H2[0] + x, H2[1] + y, H2[2] + z)
def cbb(b, x, y, z, sx, sy, sz, mt, **kw):
    return b.cube(XB(x, y, z), (sx, sy, sz), mt, **kw)
cbb(hb, -5.5, -2, -10, 11, 11, 14, skull)
cbb(hb, -4.4, -1.4, -15, 8.8, 9, 6, wood_big)
cbb(hb, -3.4, 1, -23, 6.8, 6, 9, wood_big, rot=(-2, 0, 0))
cbb(hb, -2.4, 1, -34, 4.8, 4.6, 12, verd_raw, rot=(-4, 0, 0))
beakb = hb.bone('beakb', XB(0, 0, -12))
cbb(beakb, -2.8, -2, -28, 5.6, 3.4, 17, wood_big)
for s, n in ((-1, 'l'), (1, 'r')):
    hb.box(XB(5.6 * s, 4, -5.4), (2, 7.4, 7.4), brass, rot=(45, 0, 0))
    hb.box(XB(6.2 * s, 4, -5.4), (1.6, 6, 6), eye_dead, only='ew')
    l = hb.bone('lidb_' + n, XB(6.2 * s, 8, -5.4))
    l.box(XB(6.4 * s, 4, -5.4), (3, 8, 8), verd).art('ew', '........\n........\n........\n........\n#......#\n.######.\n..#..#..\n........', {'#': '-3'}, at=(0, 0))
# the nightcap
cap = hb.bone('cap', XB(0, 8, -2), (-6, 0, 4))
drum(cap, 0, H2[2] - 3, H2[1] + 7, 4, 13, linen, cut=3, share=True, third=False)
drum(cap, 0, H2[2] - 2.6, H2[1] + 10.6, 5, 10.6, NIGHT, cut=2, share=True, third=False)
cp1 = cap.bone('cap1', XB(0, 14, -2), (14, 0, -52))
cp1.cube(XB(-4, 12.4, -6), (8, 9, 8), NIGHT)
cp2 = cp1.bone('cap2', XB(0, 20, -2), (10, 0, -66))
cp2.cube(XB(-2.8, 18.6, -4.8), (5.6, 10, 5.6), NIGHT)
cp2.box(XB(0, 30.6, -2), (4.6, 4.6, 4.6), linen, rot=(20, 40, 10))
m.spring('cap2', stiffness=40, damping=4, gravity=.5, max=40, inertia=.8)
rope_bone(bb2, 'lift3', H2 + [0, 4, -5], (0, 155.5, 6), 1.3, rope_dark, side=2.6)

# ---- the boat. The bones above are turned: `levelb` undoes that, so the boat is typed in plain directions around D
D = np.array(XB(0, 2, -35))
lvb = hb.bone('levelb', tuple(D), tuple(float(v) for v in _euler(np.linalg.inv(hb.matrix()[:3, :3]))))
V = lambda x, y, z: (D[0] + x, D[1] + y, D[2] + z)
sl = lvb.bone('sling', V(0, 0, 0))
m.spring('sling', stiffness=22, damping=6, gravity=.9, drag=.4, max=14, inertia=.2)
sr = sl.bone('slingrope', V(0, -29, 0))
sr.box(V(0, -4, 0), (5, 7, 4), verd)
sr.limb(V(0, -7, 0), V(0, -27, -15), (1.4, 1.4), rope)
sr.limb(V(0, -7, 0), V(0, -27, 15), (1.4, 1.4), rope)
boat = sl.bone('boat', V(0, -27, 0), (2, 0, 3))
def bx(x, y, z, sx, sy, sz, mt, **kw):
    return boat.cube(V(x, y, z), (sx, sy, sz), mt, **kw)
bx(-6, -41, -14, 12, 3, 32, wood)
bx(-1, -42.6, -20, 2, 3, 39, wood_big)
for s in (-1, 1):
    boat.box(V(6.6 * s, -36.5, 2), (2, 7, 35), wood, rot=(0, 0, -14 * s))
    boat.box(V(8.4 * s, -31.4, 1.5), (2, 5, 38), teal_x, rot=(0, 0, -10 * s))
    boat.box(V(4.2 * s, -34.2, -20), (2, 11, 12), teal, rot=(0, 34 * s, -8 * s))
bx(-7.5, -40, 18, 15, 11, 2, teal)
bx(-1.6, -41, -26, 3.2, 17, 4, wood_big, rot=(-8, 0, 0))
bx(-8, -31.4, 7, 16, 1.6, 4, wood_pale)
boat.box(V(-1.5, -33, -4), (10, 10, 10), STONE, rot=(0, 12, 3))
boat.box(V(1, -34, 13), (9, 8, 8), STONE, rot=(4, -14, 0))
boat.limb(V(5.6, -23, -22), V(-3, -33, 16), (1.6, 1.6), wood_pale)
boat.box(V(5.9, -22.6, -23.6), (1, 3.4, 9), wood_pale, rot=(14, 13, 0))

# ================================================================ the signal bell and the banners
house.cube((13, 97.4, -23), (6, 2, 2), iron)
gb = house.bone('gong', (17, 98, -22))
gb.cube((16.4, 95, -22.6), (1.2, 3, 1.2), iron)
gb.cube((14.6, 91, -24.4), (4.8, 4, 4.8), brass)
gb.cube((13.6, 88.6, -25.4), (6.8, 2.6, 6.8), brass)
EMBLEM_BIRD = """
..###.......
.#.##.......
#..##.......
...##...###.
...#######.#
....######..
.....####...
......#.....
......#.#...
......###...
......#.....
.....###....
"""
banner(m, top, 'team_cloth', 0, 64, -43.4, 20, 30, segs=3, emblem=EMBLEM_BIRD)
banner(m, gal, 'team_cloth_g', -31.6, 74, 4, 16, 30, segs=3, emblem=EMBLEM_BIRD, side=True)

# ================================================================ paint across cubes
tide(m, 17, 7, bones=['tower1', 'base'])
m.decal(spots(5, .16, 4) & facing((0, 1, 0)), ramp=MOSS, bones=['gallery', 'house'], mats=[verd_calm], lock=False)
m.decal(below(76, 3, 3), ramp=TIMBER.mix('#4c5a44', .35), bones=['house'], mats=[wood], lock=False)

# ================================================================ damage layers. Code shows every bone whose name starts with crack1 / crack2 / crack3
def torn(share=.3, size=6, salt_=0, rafters=0):
    """Missing shingles: ragged dark holes with a pale broken rim, laths across them."""
    def fn(t):
        n = t.noise(size, salt=41 + salt_) - .10 * np.clip(3 - t.border, 0, 3)
        q = np.quantile(n, 1 - share)
        on = n > q
        up = np.roll(on, 1, 0); up[0] = False
        t.set(on, ramp=DARK, level=.34, lock=True)
        t.set(on & ~up, level=.10, lock=True)
        if rafters:
            lath = (t.v % rafters < 2) if t.w > t.h else (t.u % rafters < 2)
            t.set(on & lath, ramp=TIMBER_PALE, level=.42, lock=True)
        dn = np.roll(on, -1, 0); dn[-1] = False
        rim = ~on & (dn | np.roll(on, 1, 1) & (t.rnd(t.v // 3, salt=3) < .5))
        t.set(rim, ramp=SILVER, level=.92, lock=True)
        t.cut(~(on | rim))
    return mat.custom(DARK, fn=fn, level=.3, edge=0, contact=0, ao=0, grad=0)


k1 = t1.bone('crack1', (0, 10, 0))
drum(k1, 0, 0, 10, 24, 53, crack_salt(cracks=2, holes=1, reach=1.1), cut=11, third=False, inflate=.18, drop='up down')
rubble(k1, [(16, 12, -36, 9, 7, 7, 10, 30, 14, STONE), (25, 8, -39, 7, 5, 6, 0, 20, 24, STONE_LOW), (-18, 12, 36, 8, 6, 8, 0, 40, 10, STONE), (-39, 4, -12, 7, 6, 8, 14, 10, 20, STONE_LOW)])
k2 = top.bone('crack2', (0, 72, 0))
for s_ in (-1, 1):
    k2.box((11.0 * s_, 111.5, 3), (3, 37, 50), torn(.26, 7, s_, 7), rot=(0, 0, 33 * s_), only='west' if s_ < 0 else 'east', inflate=.35, solid=False)
k2.box((8, 73.8, 27), (5, 2.4, 15), wood, rot=(22, 14, 5))
k2.box((-8, 74.4, -33), (5, 2.4, 13), wood, rot=(-20, -12, 4))
k2.limb((24, 70, 34), (17, 62, 40), (3, 2.4), wood_big)
k2t = t2.bone('crack2_tower', (0, 38, 0))
drum(k2t, 0, 0, 38.5, 19, 45, crack_salt(cracks=2, holes=2, reach=1.1, seedling=3), cut=9, third=False, inflate=.18, drop='up down')
k3 = b2.bone('crack3', tuple(B))                                                      # the neck is splinted: two oars and a lot of rope
k3.limb(tuple(C), tuple(B), (11.8, 12.8), split(lo=.05, hi=.9, wide=2), grow=1.2, inflate=.14, solid=False)
c2 = B + (C - B) * .74
k3.limb(tuple(c2 + [7.6, 17, -1]), tuple(c2 + [7.0, -19, 3]), (2.4, 3), wood_pale)
k3.limb(tuple(c2 + [-7.4, 12, 3]), tuple(c2 + [-7.8, -21, -2]), (2.4, 3), wood_pale)
for f in (.62, .86):
    q = B + (C - B) * f
    k3.box(tuple(q), (18.6, 4.4, 15.4), rope, rot=(-10, 0, 5 if f < .7 else -4))
k3h = head.bone('crack3_head', XH(0, 0, 0))                                            # a cracked eye, a bill mended with a plate
LINE = """
...o......
...oo.....
....o..oo.
....oooo..
..ooo.o...
.oo...oo..
.......o..
.......oo.
..........
..........
"""
for s_ in (-1, 1):
    k3h.box(XH(8.9 * s_, 5.0, -13), (1.6, 10, 10), mat.custom(DARK, fn=lambda t: t.cut(np.ones_like(t.u, bool)), level=.1), only='west' if s_ < 0 else 'east', inflate=.12, solid=False, rot=(0, EY * s_, 0), pivot=XH(7.8 * s_, 5.0, -13)).art('ew', LINE, {'o': '#1f2a30'}, at=(0, 0))
k3h.box(XH(0, 4, -35), (9.4, 8.4, 4), rope_dark, rot=(-6, 0, 6))
k3t = t1.bone('crack3_tower', (0, 10, 0))
drum(k3t, 0, 0, 10.5, 23, 53, crack_salt(cracks=1, holes=2, reach=1.1, seedling=11), cut=11, third=False, inflate=.24, drop='up down')
rubble(k3t, [(-22, 13, -34, 10, 8, 9, 16, 34, 10, STONE), (33, 12, 33, 9, 7, 9, 8, 12, 20, STONE), (39, 5, -8, 8, 8, 8, 20, 30, 14, STONE_LOW)])

rb = root.bone('rubble', (0, 0, 0))
pile(rb, 5, 38, 10, 15, [rubble_m, rubble_low, rubble_wood, rubble_m], size=(9, 20))

# ================================================================ rig
m.socket('muzzle', 'hook', (0, Y - 14, HZ))
m.socket('anchor', 'anchor', (0, AY, HZ))
m.socket('head', 'head', XH(0, 5, -7))
m.socket('eye_l', 'eye_l', XH(-10.6, 5, -13))
m.socket('eye_r', 'eye_r', XH(10.6, 5, -13))
m.socket('crab', 'crab', (34, CY + 12, 0))
m.socket('chimney', 'pipe', (-10, 130, 16))
m.socket('chest', 'house', (0, 92, 0))
m.socket('overhead', 'root', (0, 230, 0))
m.socket('feet', 'root', (0, 0, 0))
m.hide('crack1', 'crack2', 'crack2_tower', 'crack3', 'crack3_head', 'crack3_tower')
m.floating.update(('boat', 'crack2', 'crack3', 'team_cloth', 'chain1', 'level', 'levelb', 'sling', 'lift1', 'lift2', 'lift3', 'crab'))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dzwig_wielki_clips.py')).read())
m.save()
print('cubes', len(m.cubes()), {b.name: len(b.cubes) for b in m.bones if len(b.cubes) > 7})
