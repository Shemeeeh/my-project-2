"""Shared materials of the props, so ninety things made one by one still look like one town.

Everything here has been under water: wood is bleached at the edges, iron is brown where the water sat, brass went green.
Nothing glows gold (that is amber's privilege). Lamps burn 'sea fire', a pale mint light kept in jars."""
from props_kit import *                                              # noqa: F401,F403

# ---- ramps
OAK = ramp('#a07c55', dark=.27, light=.15)
PALE = ramp('#b9a688', dark=.26, light=.13)              # sun and salt bleached
GREY = ramp('#98907f', dark=.27, light=.15)
DARK = ramp('#684c3b', dark=.22, light=.15)
TAR = ramp('#46414a', dark=.18, light=.18)
MAHO = ramp('#7d4a3a', dark=.24, light=.16)              # piano, clock, sewing table
TEALP = ramp('#5d8a86', dark=.24, light=.16)             # flaking boat paint
CREAMP = ramp('#d6c9a8', dark=.28, light=.10)
REDP = ramp('#9c5148', dark=.24, light=.16)              # brick red paint, far from the team coral
OLIVE = ramp('#7c8450', dark=.24, light=.17)
SLATE = ramp('#566274', dark=.22, light=.18)

IRON = metal_ramp('#4c505a')
IRONL = metal_ramp('#737a84')
RUST = ramp('#8c5438', dark=.22, light=.15)
BRASS = metal_ramp('#a88442', dark=.30, light=.20)
VERD = ramp('#6aa08e', dark=.24, light=.16)
COPPER = metal_ramp('#a4684a')
TIN = metal_ramp('#9aa3a6', light=.18)

ROPE = ramp('#c0a272', dark=.30, light=.14)
CANVAS = ramp('#d8cbab', dark=.27, light=.10)
SEAGLASS = ramp('#8fc0b0', dark=.24, light=.14)
STONE = ramp('#a39c92', dark=.27, light=.15)
MARBLE = ramp('#cfc7b8', dark=.30, light=.11)
SOOT = ramp('#4a4346', dark=.16, light=.16)

KELP = ramp('#76853f', dark=.26, light=.19, shift=32)
KELPB = ramp('#8a7436', dark=.26, light=.19, shift=30)
MOSS = ramp('#8a9a52', dark=.25, light=.17)
MUSSEL = ramp('#454a66', dark=.18, light=.24, cool=300, warm=250)
SHELLC = ramp('#e0cdb0', dark=.28, light=.09)
STAR = ramp('#cf8a56', dark=.27, light=.15)
STARP = ramp('#b9707c', dark=.25, light=.16)
CORAL_R = ramp('#c08088', dark=.26, light=.16)           # old rose
CORAL_A = ramp('#d0a06c', dark=.27, light=.15)           # apricot
CORAL_L = ramp('#9a86ac', dark=.25, light=.17)           # lilac
CORAL_M = ramp('#90b8a2', dark=.25, light=.15)           # mint
SILVER = ramp('#9fb0b6', dark=.30, light=.18, cool=250)  # herring
HERR = ramp('#5c7686', dark=.22, light=.20)
BONE_ = ramp('#ddd2ba', dark=.33, light=.09, cool=30, shift=20, sat_dark=1.4, tint=.1)
FLAME = ramp(['#7fc4b4', '#a9e2cc', '#cdf5df', '#eefff2'])
WAX = ramp('#e2d6b8', dark=.24, light=.08, cool=40, shift=18)
ORANGE = ramp('#dc8a3c', dark=.26, light=.14, cool=10, shift=22)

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
star = mat.shell(STAR, gloss=0, bumps=.5)
starp = mat.shell(STARP, gloss=0, bumps=.5)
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


def starfish(g, c, r, m, twist=0.0, thick=1.0):
    """Five arms on a flat ground, c = the middle of its underside."""
    x, y, z = c
    for i in range(5):
        q = g.group(c, (0, 72 * i + twist, 0))
        q.cube((x - r * .19, y, z - r), (r * .38, thick * .8, r * .55), m)
        q.cube((x - r * .28, y, z - r * .5), (r * .56, thick, r * .55), m)
    g.box((x, y + thick * .6, z), (r * .5, thick * 1.2, r * .5), m, rot=(0, twist, 0))


def weed(g, top, L, m=None, w=2, lean=(0, 0), bend=12):
    """A limp ribbon of weed hanging from `top`, two cards long."""
    x, y, z = top
    q = g.group(top, (lean[0], 0, lean[1]))
    a = L * .55
    q.cube((x - w / 2, y - a, z), (w, a, 0), m or kelp, solid=False)
    q = q.group((x, y - a, z), (bend, 0, -bend * .4))
    q.cube((x - w / 2, y - L, z), (w, L - a, 0), m or mat.kelp(KELP, ragged=2), solid=False)
