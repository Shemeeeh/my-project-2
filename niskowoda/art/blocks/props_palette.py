"""Shared materials of the props, so ninety things made one by one still look like one town.

Everything here has been under water: wood is bleached at the edges, iron is brown where the water sat, brass went green.
Nothing glows gold (that is amber's privilege). Lamps burn 'sea fire', a pale mint light kept in jars."""
from props_kit import *                                              # noqa: F401,F403
from nk.paint import hash01                                        # noqa: E402,F401

# ---- ramps
def brown(c, **k):
    """Wood, leather, rust: shadows stay brown instead of running to wine red."""
    return ramp(c, **{'shift': 11, 'sat_dark': .86, 'tint': .28, **k})


OAK = brown('#a07c55', dark=.27, light=.15)
PALE = brown('#b9a688', dark=.26, light=.13)              # sun and salt bleached
GREY = brown('#98907f', dark=.27, light=.15)
DARK = brown('#684c3b', dark=.22, light=.15)
TAR = brown('#46414a', dark=.18, light=.18)
MAHO = brown('#7d4a3a', dark=.24, light=.16)              # piano, clock, sewing table
TEALP = ramp('#5d8a86', dark=.24, light=.16)             # flaking boat paint
CREAMP = brown('#d6c9a8', dark=.28, light=.10, shift=18, sat_dark=1.1)
REDP = brown('#9c5148', dark=.24, light=.16)              # brick red paint, far from the team coral
OLIVE = ramp('#7c8450', dark=.24, light=.17)
SLATE = ramp('#566274', dark=.22, light=.18)

IRON = metal_ramp('#4c505a')
IRONL = metal_ramp('#737a84')
RUST = brown('#8c5438', dark=.22, light=.15)
BRASS = metal_ramp('#a88442', dark=.30, light=.20)
VERD = ramp('#6aa08e', dark=.24, light=.16)
COPPER = metal_ramp('#a4684a')
TIN = metal_ramp('#9aa3a6', light=.18)

ROPE = brown('#c0a272', dark=.30, light=.14)
CANVAS = brown('#d8cbab', dark=.27, light=.10, shift=18, sat_dark=1.1)
SEAGLASS = ramp('#8fc0b0', dark=.24, light=.14)
STONE = ramp('#a39c92', dark=.27, light=.15)
MARBLE = ramp('#cfc7b8', dark=.30, light=.11)
SOOT = ramp('#4a4346', dark=.16, light=.16)

KELP = ramp('#76853f', dark=.26, light=.19, shift=32)
KELPB = ramp('#8a7436', dark=.26, light=.19, shift=30)
MOSS = ramp('#8a9a52', dark=.25, light=.17)
MUSSEL = ramp('#454a66', dark=.18, light=.24, cool=300, warm=250)
SHELLC = brown('#e0cdb0', dark=.28, light=.09, shift=18, sat_dark=1.1)
STAR = brown('#cf8a56', dark=.27, light=.15)
STARP = ramp('#b9707c', dark=.25, light=.16)
CORAL_R = ramp('#c08088', dark=.26, light=.16)           # old rose
CORAL_A = ramp('#d0a06c', dark=.27, light=.15)           # apricot
CORAL_L = ramp('#9a86ac', dark=.25, light=.17)           # lilac
CORAL_M = ramp('#90b8a2', dark=.25, light=.15)           # mint
SILVER = ramp('#9fb0b6', dark=.30, light=.18, cool=250)  # herring
HERR = ramp('#5c7686', dark=.22, light=.20)
BONE_ = ramp('#ddd2ba', dark=.33, light=.09, cool=30, shift=20, sat_dark=1.4, tint=.1)
FLAME = ramp(['#8fdcc8', '#b4efd6', '#d6fbe4', '#f2fff4'])
WAX = ramp('#e2d6b8', dark=.24, light=.08, cool=40, shift=18)
ORANGE = ramp('#e09448', dark=.20, light=.13, cool=20, shift=20, tint=.05)

# ---- materials
oak = mat.wood(OAK, plank=4)
oak1 = mat.wood(OAK, plank=0, knots=.1)                 # one solid piece: legs, frames
pale = mat.wood(PALE, plank=4)
pale1 = mat.wood(PALE, plank=0, knots=.1)
grey = mat.wood(GREY, plank=4)
grey1 = mat.wood(GREY, plank=0, knots=.15)
dark = mat.wood(DARK, plank=4)
dark1 = mat.wood(DARK, plank=0, knots=.1)
tar1 = mat.wood(TAR, plank=0, knots=0)
maho = mat.wood(MAHO, plank=0, knots=.12, detail=.7)
drift = mat.driftwood('#a89c88')
teal = mat.wood(TEALP, plank=4, knots=0, detail=.7)
teal1 = mat.wood(TEALP, plank=0, knots=0, detail=.7)
cream1 = mat.wood(CREAMP, plank=0, knots=0, detail=.6, level=.6)
red1 = mat.wood(REDP, plank=0, knots=0, detail=.6)

iron = mat.iron(IRON, patina=RUST, patina_share=.18)
iron0 = mat.iron(IRON, hammered=.3)
ironr = mat.iron(IRON, patina=RUST, patina_share=.5)
tin = mat.iron(TIN, hammered=.3)
brass = mat.brass(BRASS, patina=VERD, patina_share=.16)
brassg = mat.brass(BRASS, patina=VERD, patina_share=.45)
bellm = mat.brass(BRASS, contact=.35, ao=.6, edge=.8, patina=VERD, patina_share=.10)          # stacked tiers without stripes
bellg = mat.brass(BRASS, contact=.35, ao=.6, edge=.8, patina=VERD, patina_share=.42)
copper = mat.copper(COPPER, patina=VERD, patina_share=.35)

rope = mat.rope(ROPE)
rope1 = mat.rope(ROPE.tweak(dl=-.05), pitch=3, detail=.8)
canvas = mat.cloth(CANVAS, folds=.5, weave=.2)
stone = mat.stone(STONE, size=5, cracks=.25)
marble = mat.stone(MARBLE, size=7, cracks=.35, detail=.6)
kelp = mat.kelp(KELP)
kelpb = mat.kelp(KELPB)
moss = mat.moss(MOSS)
mussel = mat.shell(MUSSEL, gloss=.9)
shellc = mat.shell(SHELLC, gloss=.3)
star = mat.shell(STAR, gloss=0, contact=.4, level=.58)
starp = mat.shell(STARP, gloss=0, contact=.4, level=.58)
bone_ = mat.bone(BONE_)
wax = mat.plain(WAX, level=.62)
flame = mat.plain(FLAME, level=.72, ao=0, contact=0)
paper = mat.paper('#dccfae')
silver = mat.shell(SILVER, gloss=.8)
herr = mat.shell(HERR, gloss=.5)
eye_ = '#23262f'
SEA = ramp('#6fa39c', dark=.2, light=.2)


# ---- small guests, used all over the town
def mussels(g, pts, rng, size=1.0, m=None):
    """A clump of mussels: tapered dark shells standing at odd angles. pts = [(x, y, z), ...]"""
    for i, (x, y, z) in enumerate(pts):
        r = (float(rng.uniform(-35, 35)), float(rng.uniform(0, 180)), float(rng.uniform(-35, 35)))
        q = g.group((x, y, z), r)
        s = size * (1 if i % 3 else 1.25)
        q.cube((x - s, y - .4, z - .6 * s), (2 * s, 2.6 * s, 1.2 * s), m or mussel)


def barnacles(g, pts, m=None):
    """Tiny volcanoes on a face. pts = [(x, y, z, size)], they sit on the floor side of y."""
    for x, y, z, s in pts:
        c = g.cube((x - s / 2, y, z - s / 2), (s, s * .7, s), m or shellc)
        if s >= 3:
            c.art('up', 'o' if s < 4 else 'oo\noo', {'o': '#5b4c4e'}, at='center')


def starfish(g, c, r, m, twist=0.0, thick=1.4):
    """Five tapering arms lying flat with a pale ridge, c = the middle of its underside, r = reach."""
    x, y, z = c
    w = max(r * .5, 1.2)

    def ridge(t):
        if t.w >= 3 and t.h >= 2:
            k = (t.u == t.w // 2) & (t.v % 2 == 0)
            t.add(k, 1.6 * t.mat.st)
            t.lock |= k
    for i in range(5):
        q = g.group(c, (0, 72 * i + twist, 0))
        q.cube((x - w / 2, y, z - r * .66), (w, thick - .05 * i, r * .66), m).paint('up', ridge)
        q.cube((x - w * .3, y, z - r), (w * .6, thick * .72, r * .4), m)
    g.box((x, y + thick * .6, z), (w * .8, thick * 1.3, w * .8), m, rot=(0, twist + 36, 0))


def weed(g, top, L, m=None, w=2, lean=(0, 0), bend=12):
    """A limp ribbon of weed hanging from `top`, two cards long."""
    x, y, z = top
    q = g.group(top, (lean[0], 0, lean[1]))
    a = L * .55
    q.cube((x - w / 2, y - a, z), (w, a, 0), m or kelp, solid=False)
    q = q.group((x, y - a, z), (bend, 0, -bend * .4))
    q.cube((x - w / 2, y - L, z), (w, L - a, 0), m or mat.kelp(KELP, ragged=2), solid=False)


def lid(r, w=3.0, axis='x', cross=None):
    """Boards laid by position, so the crossed boxes of a round lid read as one disc."""
    k = 'xyz'.index(axis)

    def fn(t):
        c = t.pos[..., k] + .4
        n, f = np.floor(c / w), c % w
        t.add(1, (t.rnd(n, salt=0) * 0 + hash01(n, 77) - .5) * 1.3 * t.mat.st)
        t.add(f < .95, -1.5 * t.mat.st)
        if cross is not None:
            o = [i for i in range(3) if i != k and abs(t.n[i]) < .5][0]
            q = t.pos[..., o] - 8
            t.add(np.abs(q - cross) < 1.5, 1.1 * t.mat.st)
            t.add((q - cross < -1.5) & (q - cross > -2.6), -1.6 * t.mat.st)
    return mat.custom(r, fn=fn, level=.58, edge=.5)


# ---- things that appear more than once
def crate(g, frm, size, m=pale, post=pale1, rows_=2, gap=1.0, t=1.0, floor_=True):
    """Open slatted box. Boards run along x on the front and back, along z on the sides, posts stand inside the corners."""
    x, y, z = frm
    w, h, d = size
    b = (h - gap * (rows_ - 1)) / rows_
    out = []
    for i in range(rows_):
        yy = y + i * (b + gap)
        out.append(g.cube((x, yy, z), (w, b, t), m))
        out.append(g.cube((x, yy, z + d - t), (w, b, t), m))
        out.append(g.cube((x + .15, yy + .1, z + t), (t, b - .2, d - 2 * t), m))
        out.append(g.cube((x + w - t - .15, yy + .1, z + t), (t, b - .2, d - 2 * t), m))
    if floor_:
        g.cube((x + t, y + .2, z + t), (w - 2 * t, 1, d - 2 * t), m)
    for px in (x + t, x + w - t - 1.5):
        for pz in (z + t, z + d - t - 1.5):
            g.cube((px, y + .3, pz), (1.5, h + .2, 1.5), post)
    return out


def bell(g, c, w, m=bellm, clapper=True):
    """Small bell from stacked boxes, c = middle of its mouth, w = mouth width."""
    x, y, z = c
    a = g.box((x, y + w * .10, z), (w, w * .2, w), m)
    g.box((x, y + w * .42, z), (w * .78, w * .5, w * .78), m)
    g.box((x, y + w * .75, z), (w * .52, w * .22, w * .52), m)
    g.box((x, y + w * .95, z), (w * .2, w * .26, w * .2), iron0)
    if clapper:
        g.box((x, y - w * .06, z), (w * .22, w * .2, w * .22), iron0)
    return a


def sea_fire(g, c, w=4.0, h=5.0, emit=15):
    """The light of this town: a jar with pale fire. c = middle of its floor."""
    x, y, z = c
    g.cube((x - w / 2, y, z - w / 2), (w, h, w), flame, emit=emit).paint('sides', _fire)
    return g


def _fire(t):
    """Bright heart low in the jar, drifting plankton above it."""
    n = t.noise(1.8, 2.6, 1.8, salt=5)
    x = np.abs(t.u - (t.w - 1) / 2) / max(t.w / 2, 1)
    y = t.v / max(t.h - 1, 1)
    t.lvl = np.clip(.40 + .62 * (1 - np.hypot(x * .8, (y - .68) * 1.1)) * .8 + n * .10, .02, .98)


def jar(g, c, w=5.0, h=7.0, cage=iron0, emit=15, cap=True, bars=True):
    """Lamp: fire core, four posts, foot and hat of iron."""
    x, y, z = c
    g.box((x, y + .5, z), (w + 1, 1, w + 1), cage)
    sea_fire(g, (x, y + 1, z), w - 1, h - 2, emit)
    if bars:
        for sx in (-1, 1):
            for sz in (-1, 1):
                g.box((x + sx * (w / 2), y + h / 2, z + sz * (w / 2)), (.8, h - 1, .8), cage)
    if cap:
        g.box((x, y + h - .4, z), (w + 1.6, 1, w + 1.6), cage)
        g.box((x, y + h + .6, z), (w - 1, 1.2, w - 1), cage)
        g.box((x, y + h + 1.7, z), (w - 3, 1.2, w - 3), cage)


GULL = ramp('#ddd8cc', dark=.26, light=.09)
GULLW = ramp('#8d97a3', dark=.24, light=.16)
gull_ = mat.plain(GULL, level=.62)
gullw = mat.scales(GULLW, size=(4, 3), detail=.6)
beak = mat.plain(ramp('#cf9440', dark=.2, light=.12))


def coral_twigs(g, c, h, m, n=3, seed=0, thick=1.4):
    """A little branching coral, c = its foot."""
    rng = np.random.default_rng(seed)
    x, y, z = c
    for i in range(n):
        a = 2 * np.pi * (i / n + rng.uniform(-.08, .08))
        d = np.array([np.cos(a) * .5, 1, np.sin(a) * .5]) * h * rng.uniform(.5, .62)
        q = np.array([x, y, z]) + d
        g.limb(q, (x, y, z), thick, m, grow=.2)
        for s in (-1, 1):
            b = a + s * .9
            e = q + np.array([np.cos(b) * .5, .9, np.sin(b) * .5]) * h * rng.uniform(.3, .5)
            if s < 0 or i % 2 == 0:
                g.limb(e, q, thick * .72, m, grow=.15)


def leaf_ring(g, c, n, L, w, m, tilt=40, seed=0, y_up=0.0):
    """Rosette of leaves, each two cards long so it bends. tilt = 0 lies flat, 90 stands up."""
    rng = np.random.default_rng(seed)
    x, y, z = c
    for i in range(n):
        t = tilt + rng.uniform(-10, 10)
        q = g.group(c, (0, 360 / n * i + rng.uniform(-12, 12), 0)).group(c, (t, 0, 0))
        l = L * rng.uniform(.82, 1.12)
        q.cube((x - w / 2, y + y_up, z - l * .55), (w, 0, l * .55), m, solid=False)
        q.group((x, y + y_up, z - l * .55), (-t * .75 - 8, 0, 0)).cube((x - w / 2 + .5, y + y_up, z - l), (w - 1, 0, l * .45), m, solid=False)


def gull(g, c, yaw=0, head=0, sit=False):
    """Herring gull, about 10 long, looks to -Z. c = between its feet."""
    x, y, z = c
    g = g.group(c, (0, yaw, 0))
    b = 0 if sit else 3.5
    if not sit:
        for s in (-1, 1):
            g.cube((x + s * 1.4 - .4, y, z), (.8, 4, .8), beak)
            g.cube((x + s * 1.4 - 1, y, z - 1.8), (2, .5, 2.4), beak)
    t = g.group((x, y + b + 2, z), (8, 0, 0))
    t.cube((x - 2.5, y + b, z - 3.5), (5, 4, 7), gull_)
    t.cube((x - 2, y + b + .7, z - 4.3), (4, 3.3, 2), gull_)
    for s in (-1, 1):
        w = t.group((x + s * 2.6, y + b + 3, z - 2), (0, s * -5, s * 3))
        w.cube((x + s * 2.7 - .5, y + b + 1.2, z - 2.8), (1, 3, 7), gullw)
        w.cube((x + s * 2.5 - .5, y + b + 2.2, z + 3.6), (1, 1.6, 4), mat.plain('#3f4350'))
    t.cube((x - 1.5, y + b + 1.6, z + 3), (3, 1.4, 3.4), gull_)
    h = g.group((x, y + b + 4, z - 3.4), (0, head, 0))
    h.cube((x - 1.5, y + b + 2.8, z - 5), (3, 3.2, 3), gull_, rot=(-12, 0, 0))
    k = h.cube((x - 2, y + b + 5, z - 6), (4, 3.6, 4), gull_)
    k.art('ew', 'k', {'k': '#2b2a30'}, at=(1, 1))
    h.cube((x - .75, y + b + 5.8, z - 8.4), (1.5, 1.3, 2.6), beak, rot=(-6, 0, 0))
    return g, h

def candle(g, c, h, r=1.0, lit=True, emit=15, m=None):
    """Wax stump with a run of drips; the flame is sea fire."""
    x, y, z = c
    b = g.box((x, y + h / 2, z), (2 * r, h, 2 * r), m or wax)
    b.paint('sides', lambda t: t.add((t.v < 1 + t.rnd(t.ring, salt=2) * 4) & (t.rnd(t.ring, salt=6) > .4), 1.0 * t.mat.st))
    g.box((x + r * .8, y + h * .55, z - r * .5), (r, h * .5, r), m or wax)
    g.box((x, y + h + .3, z), (.4, .8, .4), iron0)
    if lit:
        g.box((x, y + h + 1.7, z), (1.1, 2.2, 1.1), flame, rot=(0, 45, 0), emit=emit)
        g.box((x, y + h + 3.1, z), (.6, 1.2, .6), flame, rot=(0, 20, 0), emit=emit)

