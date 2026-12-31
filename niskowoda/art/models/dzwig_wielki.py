"""Wielki dzwig: a harbour crane built as a crane bird. It stands on a salt tower like on one leg, and like every crane on guard it holds
a weight that it drops when somebody comes: here it is an anchor. Double: the second neck sleeps and holds a boat as the counterweight.
The treadwheel is driven by a crab, which walks sideways and therefore looks at you all the time."""
from kotwica_lib import *

m = Model('dzwig_wielki', gradient=.7)
root = m.bone('root')

# ------------------------------------------------------------------------------------------------ own materials
SILVER = ramp(['#3c3a44', '#55535b', '#706d70', '#8e8a85', '#aca598', '#c9c1af', '#ded6c4'])                 # sea-washed shingles
COPPER = ramp(['#3a242a', '#5a3431', '#7a4839', '#9a6247', '#b8805c', '#d3a47c'])
CRAB = ramp(['#4a2f4c', '#6f4463', '#94607a', '#b5808f', '#d0a3a6', '#e6c7bf'])
TEAL = ramp(['#2f444a', '#43605f', '#5d7f78', '#7f9e92', '#a5bcab', '#c8d6c3'])
shingle = mat.scales(SILVER, size=(6, 5), second=TIMBER_PALE, level=.55, detail=.75)
silver = mat.wood(SILVER, plank=5, knots=.12, detail=.6, level=.56)
silver_big = mat.wood(SILVER, plank=0, knots=0, detail=.7, level=.58)
teal = mat.wood(TEAL, plank=5, knots=.05, detail=.6, level=.55)
copper = Metal(COPPER, shine=.6, hammered=.3, patina=VERDI, patina_share=.16, level=.52)
crabm = mat.shell(CRAB, gloss=.5, level=.56)
crab_pale = mat.shell(CRAB.mix('#f0dcc8', .5), gloss=.2, level=.62)


def peel(share=.30, size=4):
    """Lime wash that comes off the timber."""
    def fn(t):
        n = t.noise(size, size * 1.6, size, salt=31) + .35 * (t.border == 0)
        off = n > np.interp(share, [0, .3, .6, 1], [2, .42, .05, -1])
        t.set(off, ramp=TIMBER, add=-.10)
        t.add(off & ~np.roll(off, 1, 0), -.08)
    return fn


limed = mat.wood(SILVER.tweak(dl=.06), plank=0, knots=0, detail=.6, level=.68)

# ================================================================ the leg: a salt tower with four props
base = root.bone('base', (0, 0, 0))
drum(base, 0, 0, 0, 5, 76, WALL_LOW, cut=15, share=True, drop='down', third=False)
drum(base, 0, 0, 5, 5, 66, WALL_LOW, cut=13, yaw=1.5, share=True, drop='down', third=False)
t1 = root.bone('tower1', (0, 10, 0), (0, 0, .5))
drum(t1, 0, 0, 9, 27, 53, WALL, cut=11, drop='down')
drum(t1, 0, 0, 34, 5, 57, wood_big, cut=12, share=True, yaw=-1)
t2 = t1.bone('tower2', (0, 38, 0), (0, 0, -1))
drum(t2, 0, 0, 38, 22, 45, WALL_CALM, cut=9, drop='down')
drum(t2, 0, 0, 57, 4, 52, CAP, cut=11, share=True)
for (sx, sz), n in {(-1, -1): 'fl', (1, -1): 'fr', (-1, 1): 'bl', (1, 1): 'br'}.items():
    p = root.bone('prop_' + n, (28 * sx, 10, 28 * sz))
    lk = m['prop_%sl' % n[0]].cubes if sx > 0 else [None] * 3
    p.limb((18.5 * sx, 60, 18.5 * sz), (28 * sx, 9, 28 * sz), (7, 7), wood_big, roll=45, grow=1.5, like=lk[0], mirror=sx > 0)
    p.cube((28 * sx - 6, 8, 28 * sz - 6), (12, 7, 12), STONE_LOW, rot=(0, 45, 0), like=lk[1])
    p.limb((25.6 * sx, 22, 25.6 * sz), (27 * sx, 15, 27 * sz), (9, 9), verd_riv, roll=45, like=lk[2])
# the door, the stair, the porthole above it
t1.cube((-9, 9, -30), (18, 26, 6), CAP, drop='south down')
door = t1.cube((-6, 9.5, -31), (12, 21, 2), wood_nailed)
door.art('north', """
.##########.
............
............
............
............
.........oo.
.........oo.
............
............
.##########.
""", {'#': (IRON, 3), 'o': (BRASS, 4)}, at=(0, 5))
base.cube((-11, 0, -44), (22, 5, 9), STONE_LOW, rot=(0, 2, 0), solid=False)
base.cube((-9, 5, -39), (18, 4.6, 9), STONE, rot=(0, -1.5, 0), solid=False)
porthole(t2, (0, 47, -22.6), 'north', r=5)
for x, y, z, sx, sy, sz, ry in ((36, 0, -30, 11, 9, 9, 28), (-37, 0, 28, 10, 8, 11, 50), (-40, 0, 17, 6, 5, 6, 10), (31, 0, 36, 8, 6, 8, 15)):
    base.cube((x - sx / 2, y, z - sz / 2), (sx, sy, sz), STONE_LOW, rot=(5, ry, -4), solid=False)
barnacles(base, ((34, 9.2, -27.5, 2, 10, 20), (-37.4, 3, -8, 2, 0, 80), (-37.8, 3.4, -4, 1, 0, 70), (37.6, 3, 6, 2, 0, -80)))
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
top.cube((-17, 64, -42), (34, 5, 4), wood_big)

# ---- the house: the body of the bird
house = top.bone('house', (0, 72, 2), (0, 0, -.8))
house.cube((-13, 72, -17), (26, 30, 40), wood)
for x in (-14, 11):
    for z in (-18, 20):
        house.cube((x, 72, z), (3, 31, 4), wood_big)
house.cube((-14.5, 100, -19), (29, 4, 44), wood_big)
house.cube((-10, 103, -16), (20, 11, 38), silver, only='ns')
house.cube((-5.4, 113, -16), (10.8, 9, 38), silver, only='ns')
porthole(house, (7, 88, -17), 'north', r=4)
roofs = {}
for s, n in ((-1, 'l'), (1, 'r')):
    r = house.bone('roof_' + n, (0, 128, 2))
    r.box((11.0 * s, 111.5, 3), (3, 37, 50), shingle, rot=(0, 0, 33 * s), drop='down')
    r.box((17.4 * s, 100.8, 3.5), (2.4, 11, 53), shingle, rot=(0, 0, 25 * s), tone=-.03)
    roofs[n] = r
house.cube((-3, 125.4, -24), (6, 3.6, 54), verd_calm)
king = house.bone('king', (0, 126, 4))
king.cube((-3.5, 122, .5), (7, 27, 7), wood_big)
king.cube((-4.6, 144, -.6), (9.2, 5, 9.2), verd)
disc(king, (0, 152, 4), 5, 3, brass, axis='x')
KP = (0, 153, 4)

# ---- the gallery of a galleon on its left
gal = house.bone('gallery', (-13, 74, 3), (0, 0, 1))
gal.cube((-29, 76, -8), (17, 23, 24), teal)
gal.cube((-31, 74, -10), (19, 4, 28), wood_big)
gal.cube((-31, 97, -11), (19, 3, 30), wood_big)
gal.cube((-32, 99, -11), (20, 2.4, 30), verd_calm, rot=(0, 0, 14), pivot=(-13, 100, 0))
WIN = """
oooooooooooooooooooo
o####o####o####o###o
o#+##o#+##o#+##o#+#o
o+###o+###o+###o+##o
o####o####o####o###o
oooooooooooooooooooo
o####o####o####o###o
o##+#o##+#o##+#o#+#o
o#+##o#+##o#+##o+##o
o####o####o####o###o
oooooooooooooooooooo
"""
gal.cube((-30.2, 82, -7), (2, 11, 20), mat.plain(BRASS, level=.5), drop='east').art('west', WIN, {'o': (BRASS, 2), '#': '#26394a', '+': '#7fb0ad'}, at=(0, 0))
gal.limb((-13, 62, -4), (-28, 75, -4), (3, 3), wood_big)
gal.limb((-13, 62, 12), (-28, 75, 12), (3, 3), wood_big, like=gal.cubes[-1])

# ================================================================ the treadwheel
AX = np.array([0, 106, 0.])
X0, X1, R = 20.0, 38.0, 30.0
axle = top.bone('axle', tuple(AX))
wheel = axle.bone('wheel', tuple(AX))
def wring(x, th, w, r, mt):
    out = []
    side = 2 * r * np.tan(np.pi / 12)
    for i in range(12):
        out.append(wheel.cube((x - w / 2, AX[1] - r, -side / 2), (w, th, side), mt, rot=(30 * i, 0, 0), pivot=(x, AX[1], 0), like=out[i % 3] if i > 2 else None))
    return out
wring(X0 + 1.5, 4, 3, R, wood_big)
wring(X1 - 1.5, 4, 3, R, wood_big)
bd = []
for i in range(12):
    bd.append(wheel.cube((X0 + 3, AX[1] - R + .8, -5.5), (X1 - X0 - 6, 1.6, 11), silver_big, rot=(30 * i + 15, 0, 0), pivot=(X0, AX[1], 0), like=bd[i % 3] if i > 2 else None))
for x, tw in ((X0 + 1.4, 45), (X1 - 1.4, 0)):
    for i in range(4):
        wheel.cube((x - 1, AX[1] - 26.5, 7.5), (2, 53, 3), wood_pale, rot=(90 * i + tw, 0, 0), pivot=(x, AX[1], 0), like=wheel.cubes[36] if len(wheel.cubes) > 36 else None, inflate=.02 * (i % 2))
disc(wheel, (28.5, AX[1], 0), 3.6, 28, wood_big, axis='x')
frame = top.bone('wheel_frame', (40, 70, 0))
for s in (-1, 1):
    frame.limb((41, 108, 1.5 * s), (41, 69, 21 * s), (4, 4), wood_big, grow=1.5)
frame.box((41, 107, 0), (6, 8, 9), verd_riv)
disc(frame, (44, 106, 0), 3, 2, brass, axis='x')

# ---- the crab. orbit turns it with the wheel, crab is its own body
orbit = top.bone('orbit', tuple(AX))
CY = 78.4
cr = orbit.bone('crab', (29, CY, 0))
cr.soft((25, CY + 3.4, -7), (8, 7, 14), crabm, r=1, axes='x')
cr.cube((25.6, CY + 9.6, -5.6), (6.6, 1.6, 11.2), crabm, tone=.04)
cr.cube((31.6, CY + 4, -5), (2, 3, 10), crab_pale)
cr.cube((24.8, CY + 7.4, -7.3), (8.6, 1.8, 14.6), mat.linen(CLOTH, folds=.3, weave=0, level=.8))              # sweatband
eyes = cr.bone('crab_eyes', (31, CY + 10, 0))
for s, n in ((-1, 'l'), (1, 'r')):
    e = eyes.bone('crab_eye_' + n, (31, CY + 10, 2.6 * s), (6 * s, 0, 0))
    e.cube((30.4, CY + 10, 2.6 * s - .6), (1.2, 3.4, 1.2), crabm)
    e.cube((29.4, CY + 13, 2.6 * s - 1.5), (3, 3, 3), mat.plain('#efe6d6', level=.7)).art('east', '.#.\n.#.\n...', {'#': '#2a2030'}, at=(0, 0))
    a = cr.bone('crab_claw_' + n, (32, CY + 6, 6 * s), (0, 0, 0))
    a.box((34, CY + 5, 7.4 * s), (3, 3, 3), crabm)
    a.box((36, CY + 6.5, 6 * s), (3, 5, 5), crabm, rot=(12 * s, 0, 0))
    for i in range(3):
        l = cr.bone('crab_leg%d_%s' % (i + 1, n), (27 + 2.6 * i, CY + 5, 6 * s))
        x = 27 + 2.6 * i
        l.limb((x, CY + 5, 6 * s), (x, CY + 6.6, 10.4 * s), (1.8, 1.8), crabm, grow=.5)
        l.limb((x, CY + 7, 10.2 * s), (x, CY, 12.4 * s), (1.4, 1.4), crab_pale, grow=0)

# ================================================================ front neck and head: it is awake
A, B, C, H = (np.array(v, float) for v in ((0, 78, -27), (0, 126, -46), (0, 172, -56), (0, 197, -57)))
top.cube((-13, 72, -34), (5, 13, 13), verd_riv)
top.cube((8, 72, -34), (5, 13, 13), verd_riv, like=top.cubes[-1])
disc(top, (0, 79, -27), 4, 30, iron, axis='x')
boom = top.bone('boom', tuple(A))
b2 = boom.bone('boom2', tuple(B))
b3 = b2.bone('boom3', tuple(C))
def neck(b, p, q, w0, w1, k=1.0, sheave=True, side=True):
    """One vertebra of a neck: a mast, lime-washed cheeks, a bronze collar and a sheave at the upper joint."""
    d = (q - p) / np.linalg.norm(q - p)
    w = (w0 + w1) / 2
    out = [b.limb(tuple(q), tuple(p), (w, w + 1), wood_big, grow=1.5 * k)]
    if side:
        for s in (-1, 1):
            out.append(b.limb(tuple(q - d * 4 + [s * w / 2, 0, 0]), tuple(p + d * 7 + [s * w / 2, 0, 0]), (2, w * .56), limed, like=out[1] if s > 0 else None, mirror=s > 0))
            if s < 0:
                out[-1].paint('all', peel())
    c = p + d * (np.linalg.norm(q - p) - 1.5)
    out.append(b.limb(tuple(c + d * 2.5), tuple(c - d * 2.5), (w1 + 4, w1 + 5), verd, grow=0))
    return out
neck(boom, A, B, 13, 11.5)
neck(b2, B, C, 11.5, 10)
neck(b3, C, H, 9.5, 9, side=False)
for b, p in ((boom, B), (b2, C)):
    disc(b, tuple(p + [0, 1, 9]), 5, 3, brass, axis='x')
boom.limb(tuple(A + [0, 26, 0]), tuple(A + [0, 20, 0]), (15, 15), rope, grow=0, rot=None) if False else None

def head_of(b, h, k, awake, s_):
    """The figurehead: skull, copper crown, taper of the face, bill. h = joint with the neck, faces -z before the bone's own turn."""
    X = lambda x, y, z: (h[0] + x * k, h[1] + y * k, h[2] + z * k)
    S = lambda *v: tuple(max(round(x * k * 2) / 2, 1) for x in v)
    def cb(x, y, z, sx, sy, sz, mt, o=b, **kw):
        s = S(sx, sy, sz)
        return o.box(X(x + sx / 2, y + sy / 2, z + sz / 2), s, mt, **kw)
    cb(-7, -2, -13, 14, 14, 18, silver_big)
    cb(-5.5, 11, -11, 11, 3, 14, silver_big, tone=.03)
    cb(-5, 12.6, -13, 10, 2.6, 11, copper, rot=(6, 0, 0))
    cb(-5.5, -1, -19, 11, 11, 8, silver_big)
    up = cb(-4.5, 1, -29, 9, 7, 12, wood_big)
    cb(-3.5, 1.8, -39, 7, 5, 12, wood_big)
    cb(-2.6, 2, -47, 5.2, 4, 10, verd_raw)
    return X, cb
head = b3.bone('head', tuple(H), (6, 0, 0))
XH, cbh = head_of(head, H, 1.0, True, '')
beak = head.bone('beak', XH(0, 0, -15))
cbh(-3.5, -2.6, -31, 7, 3.4, 15, wood_big, o=beak)
cbh(-2.5, -1.8, -44, 5, 2.6, 14, wood_big, o=beak)
for s, n in ((-1, 'l'), (1, 'r')):
    e = head.bone('eye_' + n, XH(7.4 * s, 5.4, -7))
    disc(e, XH(7.4 * s, 5.4, -7), 5.4, 2.4, brass, axis='x')
    e.box(XH(8.3 * s, 5.4, -7), (1.6, 6, 6), glass_dark).art('ew', '......\n.oo...\n.oo...\n......\n......\n......', {'o': '#d8efe2'}, at=(0, 0))
    l = head.bone('lid_' + n, XH(7.4 * s, 11, -7), (0, 0, 0))
    l.box(XH(8.4 * s, 10.4, -7.4), (3, 3, 12), verd, rot=(10, 0, 0))
crest = head.bone('crest', XH(0, 11, 3), (0, 0, 0))
for i, (a, z) in enumerate(((-62, 0), (-40, 14), (-40, -14), (-18, 24), (-18, -24))):
    crest.box(XH(0, 17, 3), (1.2, 13, 1.2), brass, rot=(-a * .9, 0, z), pivot=XH(0, 11, 3))
disc(head, XH(0, 3, -45), 4, 6.4, brass, axis='x')

# ---- the scarf: team cloth
sc = b3.bone('team_cloth_scarf', tuple(C + [0, 14, 0]))
drum(sc, 0, C[2] - .6, C[1] + 11, 6, 15, cloth, cut=3, share=True, third=False)
def tail(n, x, first, L, curve):
    sc.chain('team_cloth_' + n, 4, (x, C[1] + 14, C[2] + 7), (6, 0, L), lambda i: cloth if i < 3 else cloth_ztail, axis='z', first=first, curve=curve, overlap=.2,
             spring=dict(stiffness=22, damping=3, gravity=.22, drag=1.6, max=45, inertia=.8))
cloth_ztail = mat.custom(CLOTH, level=.8, grad=.4, fn=lambda t: t.cut(t.lpos[..., 2].max() - t.lpos[..., 2] < 2.6 - np.abs(t.lpos[..., 0] - t.lpos[..., 0].mean())))
tail('sa', 3.4, (24, 16, 0), 11, (-8, 0, 0))
tail('sb', -3.4, (40, -12, 0), 9, (-9, 0, 0))

# ---- the running rope: from the king post over the sheaves
rope_bone(boom, 'lift1', B + [0, 6, 9], KP, 1.4, rope, side=0)
rope_bone(b3, 'lift2', H + [0, 6, 6], (0, 155.5, 2), 1.4, rope_dark, side=3)

# ---- chain, hook, anchor
TIP = np.array(head.at(XH(0, 3, -47)))
HX, HY, HZ = 0.0, float(TIP[1]) - 3, float(TIP[2]) - 2.5
p = top.bone('drop', (HX, HY, HZ)) if False else head
HL = np.array(XH(0, 1, -49.5))                                                       # in cube coordinates of the head
lev = head.bone('level', tuple(HL), (-6, 0, 0))                                      # takes the bind pitch of the head away
p = lev
for i in range(4):
    y = HL[1] - 8.6 * i
    b = p.bone('chain%d' % (i + 1), (HL[0], y, HL[2]))
    chainlinks(b, (HL[0], y + 1, HL[2]), 2, step=4.3, size=3.4, th=1.4)
    m.spring(b.name, stiffness=30 - 3 * i, damping=5, gravity=.6, drag=.8, max=26, inertia=.35)
    p = b
Y = HL[1] - 34.4
hook = p.bone('hook', (0, Y, HL[2]))
hook.cube((-4, Y - 9, HL[2] - 3), (8, 10, 6), verd)
disc(hook, (0, Y - 4, HL[2]), 3.4, 9, brass, axis='x')
hook.cube((-1, Y - 13.5, HL[2] - 1), (2, 5, 2), iron)
hook.cube((-1, Y - 15, HL[2] - 3), (2, 2, 6), iron)
hook.cube((-1, Y - 15, HL[2] - 4.6), (2, 5, 2), iron)
m.spring('hook', stiffness=26, damping=4.4, gravity=.6, max=24, inertia=.35)
AY = Y - 15 - 32
an = hook.bone('anchor', (0, Y - 14, HL[2]))
anchor_iron(an, 0, AY, HL[2])
fallen = root.bone('anchor_fallen', (0, AY + 17, -100))
anchor_iron(fallen, 0, AY, -100)
for a, b_ in zip(an.cubes, fallen.cubes):
    b_.like = a

# ================================================================ back neck: it sleeps and holds the boat
A2, B2, H2 = (np.array(v, float) for v in ((0, 78, 30), (0, 116, 48), (0, 146, 53)))
disc(top, (0, 79, 30), 3.4, 24, iron, axis='x')
top.cube((-10, 72, 24), (4, 11, 11), verd_riv)
top.cube((6, 72, 24), (4, 11, 11), verd_riv, like=top.cubes[-1])
bb = top.bone('boomb', tuple(A2))
bb2 = bb.bone('boomb2', tuple(B2))
neck(bb, A2, B2, 10.5, 9.5)
neck(bb2, B2, H2, 9, 8, side=False)
disc(bb, tuple(B2 + [0, 1, -8]), 4, 3, brass, axis='x')
hb = bb2.bone('headb', tuple(H2), (22, 180, 0))
XB, cbb = head_of(hb, H2, .72, False, 'b')
beakb = hb.bone('beakb', XB(0, 0, -15))
cbb(-3.5, -2.6, -31, 7, 3.4, 15, wood_big, o=beakb)
cbb(-2.5, -1.8, -44, 5, 2.6, 14, wood_big, o=beakb)
for s, n in ((-1, 'l'), (1, 'r')):
    disc(hb, XB(7.2 * s, 5.4, -7), 3.8, 2, brass, axis='x')
    hb.box(XB(8.1 * s, 5.4, -7), (1.4, 4, 4), glass_dark)
    l = hb.bone('lidb_' + n, XB(7.4 * s, 11, -7))
    l.box(XB(8.6 * s, 5.8, -7), (2, 7, 8), verd)
rope_bone(bb2, 'lift3', H2 + [0, 6, -5], (0, 155.5, 6), 1.3, rope_dark, side=2.6)

# ---- the boat
T2 = np.array(hb.at(XB(0, 1, -48)))
BZ, BY = float(T2[2]), float(T2[1])
hl = np.array(XB(0, 1, -48))
lvb = hb.bone('levelb', tuple(hl), (0, 0, 0))
# the bone's frame is turned: undo the bind turn so that the boat can be typed in plain model space
Rm = np.linalg.inv(hb.matrix()[:3, :3])
from nk.geom import euler as _euler
lvb.rot = tuple(float(v) for v in _euler(Rm))
D = hl                                                                                # model point T2 is typed as hl
V = lambda x, y, z: (D[0] + x, D[1] + y, D[2] + z)
sl = lvb.bone('sling', V(0, 0, 0))
m.spring('sling', stiffness=24, damping=4, gravity=.6, drag=.8, max=24, inertia=.35)
sl.box(V(0, -4, 0), (5, 7, 4), verd)
sl.limb(V(0, -7, 0), V(0, -28, -15), (1.4, 1.4), rope)
sl.limb(V(0, -7, 0), V(0, -28, 15), (1.4, 1.4), rope)
boat = sl.bone('boat', V(0, -28, 0), (2, 0, 3))
def bx(x, y, z, sx, sy, sz, mt, **kw):
    return boat.cube(V(x, y, z), (sx, sy, sz), mt, **kw)
bx(-6, -41, -14, 12, 3, 32, wood)
for s in (-1, 1):
    boat.box(V(6.6 * s, -36.5, 2), (2, 7, 35), wood, rot=(0, 0, -14 * s))
    boat.box(V(8.2 * s, -31.5, 1.5), (2, 5, 38), teal, rot=(0, 0, -10 * s))
bx(-7.5, -40, 18, 15, 11, 2, wood)
bx(-6, -39, -19, 12, 10, 6, wood)
bx(-3.4, -38, -23, 6.8, 10, 5, teal)
bx(-1.4, -39, -26, 2.8, 15, 4, wood_big)
bx(-8, -31, 6, 16, 1.6, 4, wood_pale)
boat.box(V(-1.5, -33, -6), (10, 9, 10), STONE, rot=(0, 12, 3))
boat.box(V(1, -34, 12), (9, 8, 9), STONE, rot=(4, -14, 0))
boat.limb(V(5, -24, -20), V(-3, -33, 17), (1.6, 1.6), wood_pale)

# ================================================================ the signal bell and the banners
gb = house.bone('gong', (17, 98, -22))
house.cube((13, 97.4, -23), (6, 2, 2), iron)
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
banner(m, top, 'team_cloth', 0, 64, -43, 18, 34, segs=3, emblem=EMBLEM_BIRD)
banner(m, gal, 'team_cloth_g', -31.6, 74, 4, 16, 30, segs=3, emblem=EMBLEM_BIRD, side=True)

# ================================================================ paint across cubes
tide(m, 17, 7, bones=['tower1', 'base'])

# ================================================================ damage layers
k1 = t1.bone('crack1', (0, 10, 0))
drum(k1, 0, 0, 10, 24, 53, crack_salt(cracks=3, holes=2, reach=1.1), cut=11, third=False, inflate=.18, drop='up down')
rubble(k1, [(16, 12, -36, 9, 7, 7, 10, 30, 14, STONE), (24, 8, -39, 7, 5, 6, 0, 20, 24, STONE_LOW), (-18, 12, 36, 8, 6, 8, 0, 40, 10, STONE), (-39, 4, -12, 7, 6, 8, 14, 10, 20, STONE_LOW)])
k2 = top.bone('crack2', (0, 72, 0))
k2.cube((-13, 73, -17), (26, 28, 40), split(lo=.1, hi=.9, wide=1.8), inflate=.14, rot=(0, 0, -.8), pivot=(0, 72, 2))
k2.box((8, 73.5, 26), (5, 2.4, 14), wood, rot=(20, 14, 5))
k2.box((-9, 74, -30), (5, 2.4, 12), wood, rot=(-18, -10, 4))
k3 = boom.bone('crack3', tuple(A))
k3.limb(tuple(B), tuple(A), (12.5, 13.5), split(lo=.15, hi=.95, wide=2), grow=1.2, inflate=.14)

rb = root.bone('rubble', (0, 0, 0))
pile(rb, 5, 36, 14, 14, [rubble_m, rubble_low, rubble_wood, rubble_m], size=(9, 20))

# ================================================================ rig
m.socket('muzzle', 'hook', (0, Y - 14, HL[2]))
m.socket('anchor', 'anchor', (0, AY, HL[2]))
m.socket('head', 'head', XH(0, 5, -7))
m.socket('chest', 'house', (0, 92, 0))
m.socket('overhead', 'root', (0, 228, 0))
m.socket('feet', 'root', (0, 0, 0))
m.hide('crack1', 'crack2', 'crack3')

# ================================================================ clips
LIFTS = (('lift1', KP), ('lift2', (0, 155.5, 2)), ('lift3', (0, 155.5, 6)))
def tight(c):
    for n, pt in LIFTS:
        taut(c, n, 'king', pt)
def legs(c, phase):
    """phase(t) = turns of the leg cycle"""
    for s, n in ((-1, 'l'), (1, 'r')):
        for i in range(3):
            c.add('crab_leg%d_%s' % (i + 1, n), lambda t, i=i, s=s: np.stack([(np.sin(2 * np.pi * (phase(t) + i / 3 + (.5 if s > 0 else 0))) * 20), 0 * t, 0 * t], -1))
c = m.clip('idle', 9.0, loop=True)
gone(c, 'rubble', 'anchor_fallen')
c.add('wheel', lambda t: np.stack([-360 * t / 9, 0 * t, 0 * t], -1))
legs(c, lambda t: 12 * t / 9)
c.sway('boom', 'x', .8, 4.5).sway('boom2', 'x', 1, 4.5, phase=.1)
c.rot('head', [(0, (0, 0, 0)), (1.5, (0, 14, 0)), (3, (0, 14, 0)), (4.5, (0, -16, 0)), (6.5, (0, -16, 0)), (8, (0, 0, 0))])
c.sway('headb', 'x', 3, 4.5)
tight(c)
m.clip_from('run', 'idle')
c = m.clip('attack', 3.6)
c.rot('boom', [(0, (0, 0, 0)), (.44, (12, 0, 0), 'in_out_cubic'), (.52, (13, 0, 0)), (.68, (-16, 0, 0), 'in_quart'), (.9, (6, 0, 0), 'out_quad'), (1.2, (-2, 0, 0)), (1.5, (0, 0, 0)), (3.6, (0, 0, 0))])
c.scale('anchor', [(0, 1), (.66, 1), (.74, .75, 'linear'), (.78, 0, 'linear'), (1.9, 0, 'linear'), (2.15, .3, 'out_quad'), (2.9, 1, 'out_back')])
c.rot('wheel', [(0, (0, 0, 0)), (.44, (-150, 0, 0), 'in_out_cubic'), (.6, (-150, 0, 0)), (1.5, (720, 0, 0), 'out_cubic'), (1.7, (720, 0, 0)), (3.1, (360, 0, 0), 'in_out_sine'), (3.6, (360, 0, 0))])
tight(c)
c.mark('winch', .1).mark('drop', .66).mark('land', 1.20).mark('winch', 1.7).mark('ready', 2.95)
m.clip_from('attack_2', 'attack', speed=1.2)
c = m.clip('hit', .5)
c.rot('sway', [(0, (0, 0, 0)), (.05, (.9, 0, .9), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
tight(c)
c = m.clip('death', 3.4)
c.pos('jib', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (2, (0, -260, 0), 'in_quad')])
c.pos('tower1', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (2, (0, -60, 0), 'in_quad')])
for n in ('fl', 'fr', 'bl', 'br'):
    c.pos('prop_' + n, [(0, (0, 0, 0)), (.6, (0, 0, 0)), (1.6, (0, -60, 0), 'in_quad')])
c.scale('rubble', [(0, 0), (1.05, 0, 'linear'), (1.5, (1.05, 1.15, 1.05), 'out_quad'), (1.8, 1, 'in_out_sine')])
c = m.clip('spawn', 2.2)
c.pos('jib', [(0, (0, -60, 0)), (1.2, (0, 0, 0), 'out_cubic')])
tight(c)
m.save()
print('tip', TIP, 'T2', T2, 'anchor', AY, 'cubes', len(m.cubes()))
