"""Slimak: the great sea snail. Her shell is full of amber, and the amber is full of things the sea took by mistake.
Gentle, slow, wears a cow bell. 3.4 blocks long, 2.6 high. Players walk her to their pond."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.geom import FACES, euler
import numpy as np

m = Model('slimak', stride=1.3)

# ---------------------------------------------------------------- palette: sea-foam body, cream frills, pearl ribs, amber
FOAM = ramp('#7fa79b', dark=0.27, light=0.16)
DEEP = FOAM.tweak(dl=-.12, dh=14)
CREAM = ramp('#ecdabc', dark=0.28, light=0.09)
BLUSH = ramp('#d89a90', dark=0.22, light=0.12)
PEARL = ramp('#e2cdb2', dark=0.33, light=0.12)
AMBER = ramp(['#8a4312', '#b8631a', '#d98826', '#eda93c', '#f8c863', '#ffe6a0'])
RESIN = ramp(['#6e2f12', '#944512', '#bd641a', '#dc8a2a', '#f2b04a'])
BRASS = metal_ramp('#a87f3c')
INK = '#2b1d2a'

skin = mat.skin(FOAM, level=.60)
belly = mat.skin(CREAM, level=.66)
pearl = mat.bone(PEARL, cracks=.15, level=.64)
resin = mat.plain(RESIN, level=.56, detail=1.6, glow=.30)
eye = mat.plain(ramp('#f7eedd', dark=0.20, light=0.04), level=.70)
brass = mat.brass(BRASS, shine=.5, hammered=.1)
rope = mat.rope('#a0705a')
moss = mat.moss('#7c8f4c')


def amber_fn(t):
    """Honey: clear in the middle of a pane, thick near the ribs, a few bubbles."""
    t.alpha[:] = .36
    n = t.noise(9, salt=3)
    t.add(n > .3, .10)
    t.glow[:] = .12
    b = t.rnd(t.u, t.v, salt=5) < .008
    t.set(b, level=.95, lock=True)
    t.alpha = np.where(b, .9, t.alpha)


amber = mat.custom(AMBER, fn=amber_fn, level=.60, ao=.15, contact=.2)


# ---------------------------------------------------------------- helpers: free quads and bars, given by points
def basis(ex, ey):
    ex = ex / np.linalg.norm(ex)
    ey = ey - ex * (ex @ ey)
    ey = ey / np.linalg.norm(ey)
    return np.stack([ex, ey, np.cross(ex, ey)], 1)


def pane(bone, a, b, c, d, mat_, glint=False):
    """Flat quad a b c d (seen from outside: a top left, b top right, c bottom right, d bottom left) as one card, cut to shape."""
    P = np.array([a, b, c, d], float)
    ctr = P.mean(0)
    B = basis((P[0] + P[3]) - (P[1] + P[2]), (P[0] + P[1]) - (P[2] + P[3]))     # +x to the left as seen from outside
    q = (P - ctr) @ B
    w, h = np.ptp(q[:, 0]), np.ptp(q[:, 1])
    off = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2, 0])
    q = q[:, :2] - off[:2]
    ctr = ctr + B @ off
    W, H = np.ceil(w - .3), np.ceil(h - .3)
    p = bone.plane((ctr[0] - W / 2, ctr[1] - H / 2, ctr[2]), (W, H, 0), mat_, rot=[round(float(v), 3) for v in euler(B)])

    def cut(t):
        x, y = t.w / 2 - t.u - .5, t.h / 2 - t.v - .5
        k = np.zeros((t.h, t.w), bool)
        for i in range(4):
            e = q[(i + 1) % 4] - q[i]
            k |= (e[0] * (y - q[i][1]) - e[1] * (x - q[i][0])) / max(np.linalg.norm(e), 1e-6) < -.55
        t.cut(k)
        rim = np.zeros((t.h, t.w), bool)                                 # thicker honey along the ribs
        for i in range(4):
            e = q[(i + 1) % 4] - q[i]
            rim |= (e[0] * (y - q[i][1]) - e[1] * (x - q[i][0])) / max(np.linalg.norm(e), 1e-6) < 1.1
        t.add(rim, -.06)
        t.alpha = np.where(rim & ~k, .46, t.alpha)
        if glint:
            g = (t.u + t.v == t.w // 2) | (t.u + t.v == t.w // 2 + 1) & (t.v > 1)
            g &= (t.v > 0) & (t.v < 5)
            t.set(g & ~k, level=.99, lock=True)
            t.alpha = np.where(g & ~k, .85, t.alpha)
    p.paint('north', cut)
    return p


def bar(bone, a, b, up, tw, th, mat_, grow=.4, **kw):
    """Beam from a to b; `up` is the direction its thickness th points to."""
    a, b, up = (np.array(v, float) for v in (a, b, up))
    B = basis(b - a, up)
    ctr = (a + b) / 2
    return bone.box(ctr, (np.linalg.norm(b - a) + 2 * grow, th, tw), mat_, rot=[round(float(v), 3) for v in euler(B)], **kw)


# ---------------------------------------------------------------- foot in five pieces, each can swell on its own
root = m.bone('root')
FOOT = [(-14, 9, 13, 5), (-6, 10, 16, 6), (3, 10, 16, 6.4), (12, 9, 13, 5), (20, 6, 9, 3.6)]            # z start, length, width, height
for i, (z, L, w, h) in enumerate(FOOT):
    f = root.bone('foot%d' % (i + 1), (0, 0, z + L / 2))
    f.cube((-w / 2, 0, z), (w, h * .62, L), skin)
    if i not in (1, 2):
        f.cube((-w / 2 + 2, h * .5, z + (.6 if i else 1)), (w - 4, h * .5 + (.6 if i % 2 else .3), L), skin, rot=((0, 0, 0, -5, -10)[i], 0, 0))
tip = m['foot5']
tip.cube((-3, 0, 25.4), (6, 2, 3.4), skin, drop='down')
m.decal(below(1.1), ramp=CREAM, bones=['foot%d' % i for i in range(1, 6)])
for x, z, r in ((-4.6, -3, 1.3), (4.4, 1.6, 1.0), (-3.4, 13, 1.1), (4.8, 15, 1.4), (-1.8, 22.4, .9), (2.6, 20, .8), (-5.4, 7, .9)):   # a few soft spots on her back
    m.decal(ball((x, 5.4, z), (r, 4, r)) & facing((0, 1, 0), .8), ramp=DEEP, level=-.03, bones=['foot%d' % i for i in range(1, 6)])


def ruffle(t):
    """Free edge of the mantle: soft waves, a cream hem, a row of dots."""
    ph = (t.u + t.seed) % 6
    left = t.h - 1 - t.v
    k = (ph == 0) | (ph == 5)
    t.cut(left < np.where(k, 1, 0))
    t.set(left <= np.where(k, 2, 1), ramp=CREAM, add=.02)
    t.set((left == 3) & (ph == 2), ramp=DEEP, add=-.05, lock=True)


for i, (z, L, w, h) in enumerate(FOOT[:4]):
    for s, k in (('l', -1), ('r', 1)):
        d = (5.6, 6.6, 6.8, 5.6)[i]
        fr = m['foot%d' % (i + 1)].bone('frill_%s%d' % (s, i + 1), (k * (w / 2 - 1.6), h * .7, z + L / 2), (0, (6, 0, 0, -9)[i] * k, k * (52, 48, 46, 50)[i]))
        p = fr.plane((k * (w / 2 - 1.6), h * .7 - d, z - .7 * (i > 0)), (0, d, L + (1.4 if i else .8)), skin)
        p.drop = set(FACES) - {'east' if k > 0 else 'west'}
        p.paint('east' if k > 0 else 'west', ruffle)
        m.spring(fr.name, stiffness=70, damping=6, gravity=.1, drag=.8, max=25)

bib = m['foot1'].bone('frill_f', (0, 4.2, -13.6), (44, 0, 0))
p = bib.plane((-6, -.6, -13.6), (12, 4.8, 0), skin)
p.paint('north', ruffle)
m.spring('frill_f', stiffness=70, damping=6, gravity=.1, drag=.6, max=20)

# ---------------------------------------------------------------- neck like a swan, face like a kind aunt
body = root.bone('body', (0, 5, 2))
body.cube((-6, 2.6, -8), (12, 5.6, 21.4), skin)                           # hump that carries the shell
neck = body.bone('neck', (0, 5, -11), (0, 0, 3))
neck.cube((-5.5, .8, -15), (11, 7, 8), skin, rot=(-4, 0, 0))
neck.cube((-5, 5.6, -17), (10, 6.4, 8), skin, rot=(-9, 0, 0))
neck.cube((-4.5, 10.6, -19.6), (9, 6, 8), skin, rot=(-12, 0, 0))
m.decal(ball((0, 9, -18), (3.4, 9.4, 5)) & facing((0, 0, -1), .3), ramp=CREAM, bones='neck', rim=-.05)
head = neck.bone('head', (0, 15, -18), (4, -6, -5))
head.soft((-5.5, 13.4, -25), (11, 7.4, 9), skin, r=1, axes='yz')
snout = head.cube((-4.5, 12.8, -27), (9, 5, 4), belly)
snout.art('north', """
x.......x
.#.....#.
..#####..
""", {'#': '#8c4d4c', 'x': (BLUSH, '+0')}, at=('center', 1))
head.cube((-4.9, 17.2, -26.4), (9.8, 2, 3), skin, rot=(14, 0, 0))
head.cube((-3, 20.2, -22.6), (6, 1, 5), skin, rot=(-4, 0, 0))
for s, k, L1, L2, tilt in (('l', -1, 5.4, 5, 15), ('r', 1, 4.4, 4.4, -20)):
    a = head.bone('stalk_%s1' % s, (k * 3, 20, -21), (10, 0, tilt))
    a.cube((k * 3 - 1.25, 19, -22.25), (2.5, L1 + 1.5, 2.5), skin)
    b = a.bone('stalk_%s2' % s, (k * 3, 20 + L1, -21), (-8, 0, -tilt * .5))
    b.cube((k * 3 - 1, 20 + L1, -22), (2, L2 + .5, 2), skin)
    y = 20 + L1 + L2
    e = b.bone('eye_' + s, (k * 3, y, -21), (-4, 8 * k, -tilt * .3))
    e.cube((k * 3 - 2.5, y, -23.8), (5, 5, 5), eye).art('north', """
    .oKK.
    .KKK.
    .KKK.
    .KKg.
    """ if s == 'l' else """
    .oKK.
    .KKK.
    .KKg.
    """, {'K': INK, 'o': '#fffaf0', 'g': '#8a5a52'}, at=(0, 1))
    e.cube((k * 3 - 2, y - .9, -23.3), (4, 1.4, 4), skin)
    l = e.bone('lid_' + s, (k * 3, y + 5.3, -21))
    h = .9 if s == 'l' else 1.7
    l.cube((k * 3 - 2.5, y + 5 - h, -23.8), (5, h, 5), skin, inflate=.3)
    q = head.chain('feeler_%s' % s, 2, (k * 3.6, 14.6, -26.4), lambda i: ((1.4, 1.4, 3), (1, 1, 2.6))[i], lambda i: (skin, belly)[i], axis='-z',
                   first=(-34, -34 * k, 0), curve=(30, 10 * k, 0), overlap=.3)
    m.spring([x.name for x in q], stiffness=80, damping=6, gravity=.1, drag=.8, max=35)
m.spring(['stalk_l1', 'stalk_r1'], stiffness=70, damping=6, gravity=0, drag=.6, max=16)
m.spring(['stalk_l2', 'stalk_r2'], stiffness=90, damping=6, gravity=0, drag=.4, max=16)

# cow bell on a rope, because somebody has to find her in the fog
collar = neck.bone('collar', (0, 10.6, -15), (-10, 0, 0))
collar.cube((-5.2, 10, -19), (10.4, 1.5, 8.6), rope, inflate=.2)
cb = collar.bone('cowbell', (0, 10, -20), (10, 0, 0))
cb.cube((-1.5, 6.6, -21.4), (3, 2.6, 2.6), brass)
cb.cube((-2, 4.6, -21.9), (4, 2.2, 3.6), brass)
cb.cube((-.5, 3.7, -20.6), (1, 1.2, 1), mat.iron('#4b4650'))
m.spring('cowbell', stiffness=30, damping=3, gravity=.8, max=50)
m.floating.add('cowbell')

# ---------------------------------------------------------------- the shell: a spiral of amber panes between pearl ribs
shell = body.bone('shell', (0, 12, 5), (-4, 0, 0))
C = np.array([0, 22.0, 5.0])
N = 9
PHI = np.radians(np.linspace(-38, 286, N + 1))                            # 0 = front, 90 = up, 180 = back
SWIRL = np.radians(24)                                                    # ribs lean like the arms of a whirlpool
Rout = 18.4 * np.exp(-.062 * (PHI - PHI[0]))
Rin = 7.2 * np.exp(-.03 * (PHI - PHI[0]))
Wout, Win = 5.6 * np.exp(-.05 * (PHI - PHI[0])), 10.4 * np.exp(-.03 * (PHI - PHI[0]))


def pt(i, r, x, lag=0.0):
    return C + np.array([x, r * np.sin(PHI[i] - lag), -r * np.cos(PHI[i] - lag)])


glass = shell.bone('glass')
m.glassy('glass')
for i in range(N):
    j = i + 1
    A, B_ = pt(i, Rout[i], 0), pt(j, Rout[j], 0)
    ex = np.array([1., 0, 0])
    # roof pane: seen from outside with the higher node on top
    pane(glass, A + ex * Wout[i], A - ex * Wout[i], B_ - ex * Wout[j], B_ + ex * Wout[j], amber)
    for k in (-1, 1):
        a, b = pt(i, Rout[i], k * Wout[i]), pt(j, Rout[j], k * Wout[j])
        c, d = pt(j, Rin[j], k * Win[j], SWIRL), pt(i, Rin[i], k * Win[i], SWIRL)
        q = (a, b, c, d) if k > 0 else (b, a, d, c)
        pane(glass, *q, amber, glint=i in (1, 4) if k < 0 else i in (1, 6))
for i in range(N + 1):
    if i in (N,):
        continue
    n = np.array([0, np.sin(PHI[i]), -np.cos(PHI[i])])
    if i % 2:
        continue                                                       # odd joints are only a growth line in the glass
    T = 2.6 if i == 0 else 1.8
    a, b = pt(i, Rout[i] + .3, -Wout[i]), pt(i, Rout[i] + .3, Wout[i])
    bar(shell, a, b, n, T, T, pearl, grow=.5)
    for k in (-1, 1):
        o, q = pt(i, Rout[i] + .1, k * (Wout[i] + .2)), pt(i, Rin[i] - .4, k * (Win[i] + .2), SWIRL)
        bar(shell, o, q, np.array([k * .85, 0, 0]) + n * .5, T, T * .8, pearl, grow=.3)

# a wall of old cloudy resin in the middle plane: it glows softly and shows the keepsakes on both sides


def cloudy(t):
    y, z = t.bpos[..., 1] - C[1], -(t.bpos[..., 2] - C[2])
    r, a = np.hypot(y, z), np.degrees(np.arctan2(y, z))
    a = np.where(a < -38, a + 360, a)
    lim = 18.4 * np.exp(-.062 * np.radians(a + 38)) * np.cos(np.radians(((a + 38) % 36) - 18)) / np.cos(np.radians(18)) * .955
    t.cut((r > lim - .6) | (a > 286))
    k = np.clip((r - 6) / 10, 0, 1)
    swirl_ = ((a / 36 - r / 26) % 1)                                     # soft arms that follow the ribs
    t.lvl = .50 + .36 * k + .035 * np.sin(2 * np.pi * swirl_) + .06 * t.noise(7, salt=2)
    t.glow[:] = np.where(t.alpha > 0, .35, 0)


for face_, dx in (('west', -.05), ('east', .05)):
    p = shell.plane((dx, C[1] - 19, C[2] - 19), (0, 38, 38), mat.plain(RESIN, detail=0))
    p.drop = set(FACES) - {face_}
    p.paint(face_, cloudy)

# hub: thick old resin inside, the pearly coil outside
hub = shell.bone('hub')
hub.cylinder(C + [0, 0, 0], 6.2, 17, resin, sides=8, axis='x')


def coil(t):
    """Two turns of a spiral on the round end of the hub."""
    y, z = t.pos[..., 1] - C[1], t.pos[..., 2] - C[2]
    y, z = t.bpos[..., 1] - C[1], t.bpos[..., 2] - C[2]
    r, a = np.hypot(y, z), np.arctan2(y, -z)
    s = (r / 2.9 + a / (2 * np.pi)) % 1
    t.add(s < .30, -.20)
    t.add((s > .5) & (s < .85), .09)


for k in (-1, 1):
    for c in hub.cylinder(C + [k * 9.2, 0, 0], 6.4, 2.6, pearl, sides=8, axis='x'):
        c.paint('east' if k > 0 else 'west', coil)
    for c in hub.cylinder(C + [k * 10.6, 0, 0], 4, 2, pearl, sides=8, axis='x'):
        c.paint('east' if k > 0 else 'west', coil)
    hub.box(C + [k * 11.6, .2, 0], (2, 3, 3), pearl, rot=(20, 0, 0))

# ---------------------------------------------------------------- what the sea took by mistake, one keepsake per pane
flatm = mat.plain(CREAM, level=.55, detail=0)
ART = {
    'ship': """
    ......#k....
    ..ccc.#.....
    .cccc.#ccc..
    .cccc.#cccc.
    ccccc.#ccccc
    ......#.....
    bbbbbbbbbbbb
    .bBBBBBBBBb.
    ..bbbbbbbb..
    """, 'fishbone': """
    kk...k.k.k..kkk.
    .kk..k.k.k.kk.kk
    ..kkkkkkkkkkkokk
    .kk..k.k.k.kkkk.
    kk...k.k.k..kk..
    """, 'watch': """
    ..BBB..
    ..B.B..
    .bbbbb.
    bccBccb
    bccBccb
    bccBBcb
    bcccccb
    .bbbbb.
    """, 'horse': """
    ..pp..
    pppop.
    ..pppp
    ..pPPp
    ..pPPp
    ...pp.
    p..pp.
    p..p..
    .ppp..
    """, 'key': """
    .sss.
    .s.s.
    .sss.
    ..s..
    ..s..
    ..s..
    ..sss
    ..s..
    ..sss
    """, 'spoon': """
    .ss.
    sSSs
    sSSs
    .ss.
    .s..
    .s..
    .s..
    .s..
    """}
INKS = {'#': '#4a2a22', 'c': '#fbf0d6', 'k': '#fbf0d6', 'o': '#4a2a22', 'b': '#5a2c20', 'B': '#3c1f20', 's': '#4a2a22', 'S': '#fbf0d6', 'p': '#5e2238', 'P': '#8d4746'}
# name, side, angle on the spiral, radius, turn
for name, k, ang, r, turn in (('ship', 1, 60, 11.2, 4), ('watch', 1, 132, 10.2, 24), ('key', 1, 202, 9.8, 80),
                              ('horse', -1, 60, 10.6, 6), ('fishbone', -1, 130, 11, 44), ('spoon', -1, 204, 10, 76)):
    rows_ = [q.strip() for q in ART[name].strip().split('\n')]
    if k > 0:
        rows_ = [q[::-1] for q in rows_]
    phi = np.radians(ang)
    y, z = C[1] + r * np.sin(phi), C[2] - r * np.cos(phi)
    h, w = len(rows_), len(rows_[0])
    card = hub.plane((k * 3.2, y - h / 2, z - w / 2), (0, h, w), flatm, rot=(turn, -7 * k, 0))
    face_ = 'east' if k > 0 else 'west'
    card.drop = set(FACES) - {face_}
    card.paint(face_, lambda t, R=rows_: t.cut(np.array([[c == '.' for c in q] for q in R])))
    card.art(face_, rows_, INKS, at=(0, 0))

# a little garden on the roof
top = pt(4, Rout[4], 0)
for (x, y, z), size, r in (((-4.2, 37.2, 5.6), (7, 2, 6), (12, 8, 3)), ((1.4, 37.4, 3.2), (4, 1.6, 4), (-4, 20, -8))):
    shell.cube((x, y, z), size, moss, rot=r)
for x, y, z, q in ((4, 38, 7.6, 2), (2.2, 38, 9.6, 1.4)):
    shell.box((x, y, z), (q, q, q), pearl, rot=(20, 30, 10))

m.look('head', .5, .4)
m.look('neck', .2, .1)
m.look('stalk_l2', .3, .3)
m.look('stalk_r2', .3, .3)
m.socket('head', 'head', (0, 18, -21))
m.socket('chest', 'body', (0, 10, -8))
m.socket('overhead', 'root', (0, 47, 2))
m.socket('muzzle', 'head', (0, 14, -28))
m.socket('feet', 'root', (0, 0, 0))
# ================================================================ animation
FEET = ['foot%d' % i for i in range(1, 6)]
MID = [z + L / 2 for z, L, w, h in FOOT]


def ripple(c, T, amp, lag=.17):
    """The mantle edge flutters from nose to tail, both sides a little out of step."""
    for i in range(4):
        for s, k in (('l', -1), ('r', 1)):
            c.sway('frill_%s%d' % (s, i + 1), 'z', amp * k, T, phase=lag * i + (.08 if k > 0 else 0))
    c.sway('frill_f', 'x', amp, T, phase=-.1)


def blink(c, *ts):
    for t, who in ts:
        for s, k in (('l', 5.0), ('r', 2.7)):
            if s in who:
                c.scale('lid_' + s, [(t, 1, 'linear'), (t + .12, (1, k, 1), 'out_quad'), (t + .22, (1, k, 1), 'linear'), (t + .44, 1, 'in_out_sine')])


# idle: she looks at the sky, pulls one eye in because something tickled it, and sighs
c = m.clip('idle', 6.0, loop=True)
c.sway('body', 'y', .35, 3.0, channel='pos').sway('body', 'x', .8, 3.0, phase=.2)
c.sway('shell', 'x', 1.0, 3.0, phase=.35).sway('shell', 'z', 1.2, 6.0, phase=.1)
c.rot('neck', [(0, (0, 0, 0)), (1.4, (5, 10, 0)), (2.5, (6, 12, 1)), (3.7, (-3, -9, -1)), (4.8, (-3, -8, 0))])
c.rot('head', [(0, (0, 0, 0)), (1.6, (7, 8, 5)), (2.5, (8, 8, 6)), (3.9, (-5, -8, -5)), (4.9, (-3, -8, -4))])
c.rot('stalk_l1', [(0, (0, 0, 0)), (.9, (-8, 0, 7)), (1.8, (6, 0, -6)), (3.2, (5, 0, 4)), (4.5, (-6, 0, 8))])
c.rot('stalk_r1', [(0, (0, 0, 0)), (1.1, (6, 0, 6)), (2.1, (-6, 0, 8)), (3.6, (-4, 0, -6)), (4.7, (7, 0, -3))])
c.scale('stalk_r1', [(0, 1), (2.75, 1), (2.86, (1.15, .45, 1.15), 'out_quad'), (3.1, (1.15, .42, 1.15)), (3.7, (.95, 1.08, .95), 'in_out_sine'), (4.0, 1)])
c.scale('stalk_l1', [(0, 1), (2.9, 1), (3.02, (1.05, .85, 1.05), 'out_quad'), (3.5, 1)])
c.rot('eye_l', [(0, (0, 0, 0)), (2.7, (0, 0, 0)), (2.95, (0, -34, 0), 'out_back'), (3.6, (0, -30, 0)), (4.0, (0, 0, 0))])
c.sway('feeler_l1', 'x', 9, 1.5).sway('feeler_r1', 'x', 9, 1.5, phase=.4).sway('feeler_l1', 'y', 6, 3.0).sway('feeler_r1', 'y', 6, 3.0, phase=.2)
for i, f in enumerate(FEET):
    c.sway(f, 'y', .035, 3.0, phase=.12 * i, channel='scale')
ripple(c, 3.0, 5)
blink(c, (.5, 'lr'), (2.72, 'r'), (4.5, 'lr'), (5.0, 'l'))

# run: one long wave runs through the foot from tail to head, the mantle flutters after it
c = m.clip('run', 1.2, loop=True)
for i, f in enumerate(FEET):
    ph = -.21 * i
    c.sway(f, 'y', .17, 1.2, phase=ph, bias=.06, channel='scale').sway(f, 'z', .7, 1.2, phase=ph + .2, channel='pos').sway(f, 'x', .025, 1.2, phase=ph + .5, channel='scale')
c.sway('body', 'y', .5, 1.2, phase=.0, bias=.3, channel='pos').sway('body', 'x', 1.6, 1.2, phase=.2).sway('body', 'z', .5, 1.2, phase=.1, channel='pos')
c.sway('shell', 'x', 2.2, 1.2, phase=.42).sway('shell', 'z', 1.6, 1.2, phase=.3)
c.sway('neck', 'x', 3.4, 1.2, phase=.35, bias=-7).sway('neck', 'z', .9, 1.2, phase=.55, channel='pos').sway('head', 'x', 3, 1.2, phase=.55, bias=6)
c.sway('stalk_l1', 'x', 4, 1.2, phase=.65, bias=5).sway('stalk_r1', 'x', 4, 1.2, phase=.75, bias=5).sway('stalk_l2', 'x', 4, 1.2, phase=.8).sway('stalk_r2', 'x', 4, 1.2, phase=.9)
c.sway('feeler_l1', 'x', 8, .6).sway('feeler_r1', 'x', 8, .6, phase=.3)
ripple(c, .6, 11, -.21)

# hide: everything soft goes home, the shell sits down and the mantle seals the edge
IN = {'body': dict(pos=(0, -4.4, 0), rot=(3, 0, 0)), 'neck': dict(pos=(0, 2.4, 6.4), rot=(24, 0, 0), scale=.42), 'head': dict(rot=(-30, 0, 0)), 'shell': dict(rot=(1, 0, -3), pos=(0, .2, 0)),
      'stalk_l1': dict(rot=(-6, 0, -10), scale=(1, .5, 1)), 'stalk_r1': dict(rot=(-6, 0, 10), scale=(1, .5, 1)), 'collar': dict(scale=1.0)}
for i, f in enumerate(FEET):
    IN[f] = dict(pos=(0, 0, (4 - MID[i]) * .44), scale=(.94, .62, .60))
for i in range(4):
    IN['frill_l%d' % (i + 1)], IN['frill_r%d' % (i + 1)] = (0, 0, -22), (0, 0, 22)
IN['frill_f'] = (26, 0, 0)
OUT = {b: ({ch: (1 if ch == 'scale' else 0) for ch in v} if isinstance(v, dict) else (0, 0, 0)) for b, v in IN.items()}
m.pose('in', IN), m.pose('out', OUT)
c = m.clip('hide', .55, hold=True)
c.key(0, 'out').key(.07, {'stalk_l1': dict(rot=(-14, 0, 6), scale=(.9, 1.15, .9)), 'stalk_r1': dict(rot=(-14, 0, -6), scale=(.9, 1.15, .9)), 'neck': dict(pos=(0, .8, -.6), rot=(4, 0, 0), scale=1)}, 'out_quad')
c.key(.30, 'in', 'in_out_cubic').key(.55, 'in')
c.shake('shell', (2.5, 0, 4), freq=9, start=.28, end=.55)
c.scale('lid_l', [(0, 1), (.05, (1, .5, 1)), (.2, (1, 5, 1), 'in_quad'), (.55, (1, 5, 1))]).scale('lid_r', [(0, 1), (.05, (1, .5, 1)), (.2, (1, 2.7, 1), 'in_quad'), (.55, (1, 2.7, 1))])

# hide_loop: a trembling lamp, once per loop one eye comes out to check
c = m.clip('hide_loop', 3.0, loop=True)
c.key(0, 'in')
c.scale('lid_l', {0: (1, 5, 1)})
c.scale('lid_r', [(0, (1, 2.7, 1)), (1.2, (1, 2.7, 1)), (1.4, (1, .9, 1), 'out_quad'), (1.75, (1, .9, 1)), (1.82, (1, 2.5, 1)), (1.92, (1, .9, 1)), (2.2, (1, .8, 1)), (2.32, (1, 2.7, 1), 'in_quad')])
c.scale('stalk_r1', [(0, (1, .5, 1)), (1.05, (1, .5, 1)), (1.4, (1.1, 2.3, 1.1), 'out_back'), (2.25, (1.1, 2.2, 1.1)), (2.36, (1, .4, 1), 'in_quad'), (2.7, (1, .5, 1))])
c.rot('eye_r', [(0, (0, 0, 0)), (1.45, (0, 0, 0)), (1.6, (0, 30, 0), 'out_quad'), (1.8, (0, 30, 0)), (2.0, (0, -34, 0), 'in_out_cubic'), (2.24, (0, -34, 0)), (2.4, (0, 0, 0))])
c.sway('shell', 'z', 1.1, .25).sway('shell', 'x', .7, 1.5)

# happy: she stretches up, both eyes wave, the bell rings
c = m.clip('happy', .8)
c.key(0, 'rest')
c.pos('body', [(0, 0), (.12, (0, -1.4, 0), 'out_quad'), (.30, (0, 3.0, 0), 'out_cubic'), (.46, (0, -.8, 0), 'in_quad'), (.58, (0, 1.2, 0), 'out_quad'), (.8, 0, 'in_out_sine')])
c.rot('shell', [(0, 0), (.14, (4, 0, 0)), (.30, (-5, 0, 7), 'out_quad'), (.48, (3, 0, -8)), (.64, (0, 0, 4)), (.8, 0)])
c.rot('neck', [(0, 0), (.12, (-10, 0, 0), 'out_quad'), (.30, (20, 0, 0), 'out_back'), (.62, (14, 0, 0)), (.8, 0, 'in_out_sine')]).rot('head', [(0, 0), (.28, (10, 0, -9), 'out_quad'), (.44, (10, 0, 10)), (.60, (8, 0, -7)), (.8, 0)])
c.scale('stalk_l1', [(0, 1), (.12, (1.1, .7, 1.1)), (.30, (.92, 1.25, .92), 'out_back'), (.8, 1)]).scale('stalk_r1', [(0, 1), (.14, (1.1, .7, 1.1)), (.34, (.92, 1.3, .92), 'out_back'), (.8, 1)])
c.rot('stalk_l1', [(0, 0), (.28, (0, 0, 14)), (.42, (0, 0, -12)), (.56, (0, 0, 12)), (.8, 0)]).rot('stalk_r1', [(0, 0), (.30, (0, 0, -14)), (.44, (0, 0, 12)), (.58, (0, 0, -12)), (.8, 0)])
c.scale('lid_l', [(0, 1), (.18, (1, 3.4, 1), 'out_quad'), (.58, (1, 3.4, 1)), (.8, 1)]).scale('lid_r', [(0, 1), (.18, (1, 2.2, 1), 'out_quad'), (.58, (1, 2.2, 1)), (.8, 1)])
for i, f in enumerate(FEET):
    c.scale(f, [(0, 1), (.12, (1.06, .82, 1.02)), (.30, (.95, 1.16, 1), 'out_quad'), (.46, (1.06, .88, 1.02)), (.8, 1)])
for i in range(4):
    for s, k in (('l', -1), ('r', 1)):
        c.rot('frill_%s%d' % (s, i + 1), [(0, 0), (.14, (0, 0, -10 * k)), (.32 + .02 * i, (0, 0, 30 * k), 'out_quad'), (.5 + .02 * i, (0, 0, -8 * k)), (.8, 0)])
c.mark('ring', .30)

# hit: a flinch. She never fights back
c = m.clip('hit', .4)
c.key(0, 'rest').key(.07, 'in', 'out_quart', amount=.42).key(.4, 'out', 'in_out_sine')
c.scale('lid_l', [(0, 1), (.06, (1, 4.6, 1), 'out_quad'), (.2, (1, 4.6, 1)), (.4, 1)]).scale('lid_r', [(0, 1), (.06, (1, 2.6, 1), 'out_quad'), (.2, (1, 2.6, 1)), (.4, 1)])
c.shake('shell', (3, 0, 4), freq=11, start=.05)

# spawn: a lamp left on the shore. It rocks, a foot flows out of it, then the neck, then two sleepy eyes
c = m.clip('spawn', 1.8)
c.key(0, 'in').key(.5, 'in', only=['body', 'shell', 'frill_f'] + FEET + ['frill_%s%d' % (s, i) for s in 'lr' for i in range(1, 5)])
c.key(1.0, 'out', 'out_back', only=['body', 'shell', 'frill_f'] + FEET + ['frill_%s%d' % (s, i) for s in 'lr' for i in range(1, 5)])
c.key(.75, 'in', only=['neck', 'head', 'collar']).key(1.25, 'out', 'out_back', only=['neck', 'head', 'collar'])
c.key(1.0, 'in', only=['stalk_l1', 'stalk_r1']).key(1.4, 'out', 'out_back', only=['stalk_l1', 'stalk_r1']).key(1.8, 'out')
c.scale('lid_l', [(0, (1, 5, 1)), (1.25, (1, 5, 1)), (1.6, 1, 'out_back'), (1.8, 1)]).scale('lid_r', [(0, (1, 2.7, 1)), (1.35, (1, 2.7, 1)), (1.7, 1, 'out_back'), (1.8, 1)])
c.shake('shell', (4, 0, 6), freq=5, start=.05, end=.7, decay=2)
m.save()
