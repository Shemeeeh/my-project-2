"""Cathedral: roofless, full of light, and still very polite about it."""
import sys
from props_palette import *                                            # noqa: F401,F403

bronze = mat.brass(metal_ramp('#8f7048', dark=.28, light=.20), patina=VERD, patina_share=.42, contact=.5, hammered=.5)
gilt = mat.brass(metal_ramp('#b39452', dark=.30, light=.18), contact=.4, hammered=.2)
LEAD = '#3e3f4a'


@prop('candle_cluster', 'cathedral', 'Ogarki', 'Burnt-down candles', sound='wool', light=9, shape=(2, 0, 2, 14, 8, 14), solid=False, variants=3)
def candle_cluster(p, v):
    if v == 0:                                                       # grown together into one hill of wax
        p.box((8, .5, 8), (11, 1, 9), wax, rot=(0, 18, 0)), p.box((7.6, 1.3, 8), (7, 1.4, 7), wax, rot=(0, -10, 0))
        for x, z, h, r, l in ((8, 8.6, 8, 1.4, 1), (4.8, 7.4, 4.6, 1.2, 1), (10.8, 6.4, 3, 1.3, 0), (6.4, 11.2, 5.6, 1, 1), (11.4, 10.2, 6.2, 1.1, 1)):
            candle(p, (x, .8, z), h, r, l)
    elif v == 1:                                                     # in a scallop
        for i in range(5):
            p.group((8, 0, 12), (0, (i - 2) * 24, 0)).cube((6.2, .4, 3), (3.6, 1 + (i % 2) * .3, 9), shellc, rot=(5, 0, 0))
        p.box((8, 1, 12), (4, 1.6, 2), shellc)
        for x, z, h, r, l in ((8, 7, 5, 1.4, 1), (5, 8.4, 3.2, 1.1, 1), (10.8, 8.2, 2.4, 1.2, 0)):
            candle(p, (x, 1.4, z), h, r, l)
    else:                                                            # in a sardine tin
        g = p.group((8, 0, 8), (0, -16, 0))
        g.cube((2.6, 0, 5), (10.8, 1, 7), tin)
        for z in (5, 11.4):
            g.cube((2.6, .6, z), (10.8, 2, .6), tin)
        for x in (2.6, 12.8):
            g.cube((x, .6, 5.1), (.6, 1.9, 6.8), tin)
        g.cube((3, 1, 5.4), (10, 1, 6.2), wax)
        l = g.group((13.4, 2.4, 8.5), (0, 0, -58))
        l.cube((9, 2.3, 5.2), (4.4, .5, 6.6), tin), l.post((8.6, 3, 8.5), 1.2, 6.8, tin, axis='z')
        for x, z, h, r, lit in ((5, 7.6, 5.2, 1.2, 1), (8, 9.4, 3.4, 1.2, 1), (10.6, 7.2, 6.4, 1.1, 1)):
            candle(g, (x, 1.6, z), h, r, lit)


@prop('votive_stand', 'cathedral', 'Stojak na znicze', 'Votive stand', sound='metal', light=10, shape=(0, 0, 3, 16, 14, 13))
def votive_stand(p, v):
    for x in (.6, 14):
        p.limb((x + .7, 14, 12), (x + .7, 0, 12.4), 1.2, iron0), p.limb((x + .7, 8, 4), (x + .7, 0, 3.4), 1.2, iron0), p.limb((x + .7, 14, 12), (x + .7, 8, 4), 1, iron0)
    cols = (SEAGLASS, CORAL_R, CREAMP, SEAGLASS, CORAL_L)
    k = 0
    for r, (y, z) in enumerate(((7.6, 4.6), (10.4, 8), (13.2, 11.4))):
        p.cube((.6, y, z - 1.6), (14.8, .8, 3.4), iron0)
        for i in range(4 - r % 2):
            x = 2.6 + i * 3.6 + (r % 2) * 1.8
            lit = k in (1, 4, 5, 8, 10)
            c = mat.plain(cols[(k * 3 + r) % 5], level=.55)
            p.cube((x - 1.1, y + .8, z - 1.1), (2.2, 2, 2.2), c)
            if lit:
                p.cube((x - .6, y + 2.8, z - .6), (1.2, 1.5, 1.2), flame, emit=15)
            k += 1
    p.cube((5, 1, 5), (6, 5, 5), mat.wood(DARK, plank=0)), p.cube((6.6, 5.8, 6.8), (2.8, .5, .6), iron0)
    p.cube((.8, 2.4, 11.6), (14.4, .8, .8), iron0)


@prop('hymn_board', 'cathedral', 'Tablica z numerami pieśni', 'Hymn board', shape=(2, 1, 14, 14, 16, 16), solid=False, place='wall')
def hymn_board(p, v):
    g = p.group((8, 14, 15), (0, 0, -4))
    g.cube((2.4, .6, 14.6), (11.2, 13, 1.2), dark)
    for x in (1.6, 13):
        g.cube((x, .2, 14), (1.4, 13.8, 1.8), maho)
    for y in (.2, 4.6, 9, 13):
        g.cube((2.8, y, 14.1), (10.4, 1, 1.6), maho)
    t = g.group((8, 14, 14.9), (0, 0, 45))
    t.box((8, 14, 14.9), (6, 6, 1.2), maho)
    g.box((8, 15.4, 14.2), (1.8, 1.8, .8), gilt, rot=(0, 0, 45))
    num = {'3': '##.\n..#\n##.\n..#\n##.', '1': '.#.\n##.\n.#.\n.#.\n###', '7': '###\n..#\n.#.\n.#.\n.#.', '0': '.#.\n#.#\n#.#\n#.#\n.#.', '8': '.#.\n#.#\n.#.\n#.#\n.#.'}
    for r, (y, s) in enumerate(((10, '137'), (5.6, '08 '), (1.2, '3 1'))):
        for i, ch in enumerate(s):
            if ch == ' ':
                continue
            a = -24 if (r, i) == (1, 1) else 0
            c = g.cube((9.4 - i * 3.2, y + (a and -1), 14.1 - (a and .4)), (3, 3.2, .5), mat.paper('#d8ccb0'), rot=(0, 0, a))
            c.art('north', '\n'.join(num[ch].split('\n')[:5:2] if 0 else [num[ch].split('\n')[j] for j in (0, 2, 4)]), {'#': '#4b4347'}, at=(0, 0))
    s = mat.shell(SHELLC, gloss=.4)
    g.box((4.6, 3.2, 13.6), (2.4, 2.4, 1.6), s, rot=(0, 0, 20)), g.box((4.7, 3.3, 13.3), (1.2, 1.2, 1.6), brassg, rot=(0, 0, 20)), g.cube((5.4, 1.6, 13.4), (2.8, .8, 1), mat.plain('#b7a88e'))


def _pew_end(g, x, m):
    g.cube((x, 0, 3), (1.8, 12, 11), m), g.cube((x - .2, 11.6, 2.6), (2.2, 1.2, 11.6), m), g.cube((x, 12, 9.6), (1.8, 7, 4.4), m)
    g.post((x + .9, 19.4, 11.8), 2, 2.1, m, axis='x', cut=1)


FISHK = """
    ..###..#
    .######.
    ..###..#
"""


@prop('church_pew', 'cathedral', 'Ławka kościelna', 'Pew', shape=(0, 0, 3, 16, 18, 14))
def church_pew(p, v):
    for x in (0, 14.2):
        _pew_end(p, x, oak1)
    for x, f in ((0, 'west'), (14.2, 'east')):
        p.cube((x + (-.3 if f == 'west' else 1.5), 4.4, 5), (.6, 5, 8), oak1).art(f, FISHK, {'#': '-2'}, at=(0, 1))
    p.cube((1.6, 7.4, 3.4), (12.8, 1.4, 8.4), oak), p.cube((1.6, 8.6, 11.4), (12.8, 9.2, 1.2), mat.wood(OAK, plank=4, axis='x'), rot=(-5, 0, 0), pivot=(8, 8.6, 12))
    p.cube((1.6, 17.4, 11.6), (12.8, 1.2, 2.4), oak1), p.cube((1.6, 1.6, 12), (12.8, 1.2, 1.2), oak1)
    p.cube((2.6, 8.8, 4), (6, 1, 6.6), mat.wool('#7d6a78', folds=0, weave=.4), rot=(0, 4, 0))           # cushion for the faithful
    b = p.group((12, 9, 7), (0, 24, 0))
    b.cube((10.6, 8.8, 5), (2.8, 1.2, 4), mat.leather('#4f5a4c')), b.cube((10.8, 9, 4.8), (2.4, .8, 4), paper)


@prop('pew_broken', 'cathedral', 'Złamana ławka', 'Broken pew', shape=(0, 0, 3, 16, 11, 14))
def pew_broken(p, v):
    _pew_end(p.group((0, 0, 8), (0, 0, 6)), 0, grey1)
    f = p.group((16, 0, 8), (0, 0, -78)).group((14.2, 0, 8), (0, 0, 0), (-1.6, -.2, 0))
    f.cube((14.2, 0, 3), (1.8, 12, 11), grey1), f.cube((14.2, 12, 9.6), (1.8, 7, 4.4), grey1)
    g = p.group((1.6, 8, 8), (0, 0, -25))
    g.cube((1.4, 7.4, 3.6), (13.4, 1.4, 3.8), grey1).paint('up', _snap), g.cube((1.4, 7.4, 7.8), (10, 1.4, 3.8), grey1).paint('up', _snap)
    g.cube((1.4, 12.6, 11.6), (11, 4.4, 1.2), grey1, rot=(-5, 0, 0)), g.cube((1.4, 17.4, 11.4), (14, 1.2, 2.2), grey1), g.cube((1.4, 9, 11.4), (13.4, 3, 1.2), grey1, rot=(-5, 0, 3))
    p.cube((2, .2, -1), (10, 1.3, 3.2), grey1, rot=(0, 24, 0)), p.cube((9, 1, .6), (7, 1.2, 2.6), grey1, rot=(0, -30, 6))
    b = p.group((5, 1.4, 1), (4, -36, 0))                                 # page 137, face down in the wet
    b.cube((2.6, 1.6, -1), (2.6, .6, 4), paper, rot=(0, 0, 16)), b.cube((5.2, 1.6, -1), (2.6, .6, 4), paper, rot=(0, 0, -16)), b.cube((2.4, 2, -1.2), (5.6, .5, 4.4), mat.leather('#4f5a4c'))
    mussels(p, [(1.6, 1, 4), (.8, 3, 4.4), (2, .6, 6), (.6, 5, 5)], p.rng, 1.0)
    barnacles(p.group((1.6, 8, 8), (0, 0, -25)), [(4, 8.7, 5.4, 2.2), (6.4, 8.7, 6.4, 1.6)])


def _snap(t):
    """Fresh broken end: pale splinters."""
    n = (t.rnd(t.v, salt=3) * 3).astype(int)
    t.add(t.u > t.w - 2 - n, 1.6 * t.mat.st)


@prop('bell_fallen', 'cathedral', 'Upadły dzwon', 'Fallen bell', sound='metal', shape=(0, 0, 0, 16, 15, 16))
def bell_fallen(p, v):
    g = p.group((8, 9, 8), (0, -28, 0)).group((8, 9, 8), (58, 0, 8), (0, -.6, 0))
    x, z = 8, 8

    def mouth(t):
        q = t.lpos - np.array(t.cube.center())
        d = np.maximum(np.abs(q[..., 0]), np.abs(q[..., 2]))
        d = np.hypot(q[..., 0], q[..., 2]) * .5 + d * .5
        t.set(d < 8.6, ramp=['#1d2029', '#262a33', '#30353e', '#3b4148'], add=-.12)
        t.add((d >= 8.6) & (d < 9.6), -.18)
    cap = mat.custom(bronze.r, fn=mouth)
    g.cyl((x, -.6, z), 11, 3, bronze, cap=cap)
    g.cyl((x, 3.2, z), 9.7, 5, bronze), g.cyl((x, 8.6, z), 8.5, 6.4, bronze), g.cyl((x, 13, z), 7, 3, bronze), g.cyl((x, 15.2, z), 4.6, 2, bronze)
    for a in (0, 90):
        q = g.group((x, 16, z), (0, a, 0))
        q.rope([(x - 2.6, 15.8, z), (x - 2.2, 19.4, z), (x + 2.2, 19.4, z), (x + 2.6, 15.8, z)], 1.5, bronze)
    g.cube((x - 1, -5, z - 1), (2, 6, 2), iron0, rot=(12, 0, 0)), g.round_((x, -6, z + 1), 2.2, iron0)
    P = [g.at(q) for q in ((x + 4, -2.2, z - 10.5), (x + 2.4, 2, z - 10), (x + 4.2, 5, z - 9), (x + 1.6, 9, z - 8.6), (x + 2.2, 11.4, z - 8.2))]
    p.decal(line(P, 1.0), color='#23262e')                                # the crack that ended its career
    p.decal(line(P, 1.9), level=.13)
    q = g.group((x, 6, z), (0, 0, 0))
    for i in (0, 1, 2, 3, 4, 5, 6, 7):
        c = q.group((x, 8.6, z), (0, 45 * i, 0)).cube((x - 1.5, 7, z + 8.2), (3, 3, .7), bronze)
        c.art('south', '.#.\n###\n.#.', {'#': '+1'}, at=(0, 0)) if i % 2 else c.art('south', '#.#\n.#.\n#.#', {'#': '+1'}, at=(0, 0))
    leaf_ring(p, (14.4, 0, 13), 4, 8, 3, kelp, 60, 3)
    starfish(p, (2.4, 0, -.6), 3.6, starp, twist=30)
    barnacles(p, [(16, 0, 3, 2.6), (17.6, 0, 5, 1.8)])


@prop('organ_pipes', 'cathedral', 'Piszczałki organów', 'Organ pipes', sound='metal', shape=(0, 0, 8, 16, 24, 16), place='against', variants=2)
def organ_pipes(p, v):
    p.cube((0, 0, 8.6), (16, 6, 7), maho), p.cube((0, 5.6, 8), (16, 1.4, 8), maho), p.cube((0, 0, 8.2), (16, 1.4, 7.6), maho)
    p.cube((0, 18 - v, 13.6), (16, 1.4, 1.4), maho)
    a = mat.iron(TIN, hammered=0, shine=.8, patina=VERD, patina_share=.14)
    b = mat.iron(metal_ramp('#a89a72', light=.18), hammered=0, shine=.8, patina=VERD, patina_share=.14)
    hs = ((24, 20.6, 17.4, 20, 23.4), (18, 21.4, 24, 21.8, 12))[v]
    for i, h in enumerate(hs):
        x = 1.7 + i * 3.15
        m = (a, b)[i % 2]
        z = 11.4 - (i % 2) * .5
        p.box((x, 7.6, z), (1.2, 1.6, 1.2), m)
        q = p.group((x, 8, z), (0, 0, 0))
        q.post((x, 8 + h / 2, z), 1.5, h, m, cut=.6)
        c = q.cube((x - 1.5, 10, z - 1.75), (3, 3, .5), m)
        c.art('north', '+++\n###\n#-#', {'#': '#2a2c35', '+': '+1', '-': '-1'}, at=(0, 0))
    if v == 0:
        p.fish((7.9, 26.8, 10.6), 6, mat.shell('#c98f5c', gloss=.7), pitch=82, yaw=20, belly=gull_)         # soloist
    else:
        g = p.group((14.4, 20, 11.4), (0, 0, -38))                           # this one gave up on the high notes
        g.post((14.4, 23, 11.2), 1.5, 6.4, a, cut=.6)
        weed(p, (4.6, 18, 9), 9, kelp, 3, (3, 5))
    p.cube((1.4, 1.8, 8.2), (13.2, 3.2, .6), maho).art('north', '#..#..#..#..#\n.##.##.##.##.\n#..#..#..#..#', {'#': '+1'}, at=(0, 0))


@prop('saint_fish', 'cathedral', 'Święty z rybą', 'Saint with a fish', sound='stone', shape=(2, 0, 2, 14, 24, 14))
def saint_fish(p, v):
    m = mat.stone(MARBLE, size=8, cracks=.1, detail=.4, contact=.6, moss=MOSS, moss_share=.06)
    rb = mat.cloth(MARBLE, folds=1, weave=0, contact=.6)
    p.cube((2.4, 0, 2.4), (11.2, 2, 11.2), stone), p.cube((3.4, 2, 3.4), (9.2, 3, 9.2), stone), p.cube((2.8, 5, 2.8), (10.4, 1, 10.4), stone)
    g = p.group((8, 6, 8), (0, -6, 2))
    g.cube((4, 6, 4.8), (8, 8, 7), rb), g.cube((4.6, 13, 5.2), (6.8, 6, 6), rb), g.cube((4, 18.4, 5.6), (8, 5, 5.2), rb)
    g.cube((5.2, 6, 4.2), (3, 11, 1.2), rb, rot=(0, 0, -3)), g.cube((9, 6, 4.4), (2.4, 14, 1), rb, rot=(0, 0, 4))
    g.cube((3.6, 14.4, 4.8), (8.8, 1.2, 6.8), mat.rope(MARBLE, pitch=3, detail=.6))
    g.cube((6.6, 23.2, 6.6), (2.8, 1.4, 3), m), g.cube((6.8, 24.4, 6.8), (1.6, 1, 2.2), m, rot=(0, 0, 14))      # neck, broken
    g.limb((11.8, 22.6, 7.6), (13, 17.4, 6), (2.8, 3.2), rb, grow=.5), g.limb((13, 17.8, 6), (10, 16.6, 2.6), (2.6, 2.6), rb, grow=.4)
    g.limb((4.2, 22.6, 7.6), (3, 18, 6), (2.8, 3.2), rb, grow=.5), g.limb((3, 18.4, 6), (6, 16.8, 2.4), (2.6, 2.6), rb, grow=.4)
    g.cube((5.4, 15.6, 1.4), (2, 1.6, 2), m), g.cube((9, 15.4, 1.6), (2, 1.6, 2), m)
    g.fish((8, 18.2, 2.2), 13, m, yaw=90, pitch=0, roll=-6, tall=1.15)
    h = g.group((8, 29, 9.6), (-14, 0, 0))                                  # the halo stayed at its post
    h.ring((8, 29, 9.6), 4, 1.1, .7, gilt, axis='z')
    g.limb((8, 26, 9.8), (8, 20, 10.6), .7, iron0)


SHARDS = (TEALP, CORAL_R, ramp('#c2a45e', dark=.26, light=.14), SLATE, CREAMP, ramp('#6f8f5e', dark=.24, light=.16), CORAL_L)


def _shard(g, x, z, w, d, r, i, y=0.05, tilt=(0, 0)):
    m = mat.plain(r, level=.55)

    def lead(t):
        t.set((t.u == 0) if i % 2 else (t.v == t.h - 1), ramp=ramp(LEAD), level=.45)
        k = (t.u + t.v == max(t.w, t.h) - 2 + i % 3)
        t.add(k, 1.8 * t.mat.st)
        t.lock |= k
    g.group((x, y, z), (tilt[0], i * 53, tilt[1])).cube((x - w / 2, y, z - d / 2), (w, .6, d), m).paint('up down', lead)


@prop('glass_shards', 'cathedral', 'Odłamki witraża', 'Stained glass shards', sound='glass', shape=(1, 0, 1, 15, 3, 15), solid=False, variants=3)
def glass_shards(p, v):
    r = p.rng
    pts = [[(4, 4), (9.4, 3), (13, 7), (6.4, 9), (11, 11.6), (3.4, 12.6), (8, 13.4)], [(3, 6), (7.4, 4.4), (12, 3.6), (10.4, 9), (5, 11), (13, 12.6)], [(5, 3), (11, 4.6), (3.4, 8.4), (13, 10), (7.4, 13)]][v]
    for i, (x, z) in enumerate(pts):
        w, d = ((4, 3), (2, 4), (3, 3), (5, 2), (2, 2), (3, 5))[(i + v) % 6]
        _shard(p, x, z, w, d, SHARDS[(i * 3 + v * 2) % 7], i + v, .05 + (i % 3) * .12, (float(r.uniform(-7, 7)), float(r.uniform(-7, 7))))
    if v == 0:                                                       # a hand, still pointing up
        g = p.group((9, 0, 7.6), (-24, 20, 6))
        c = g.cube((5.6, -.4, 7.4), (7, 9, .8), mat.plain(TEALP, level=.5))
        a = """
            LLLLLLL
            L..f..L
            L..f..L
            L.ff..L
            L.fffLL
            LLfffrr
            LrrfrrL
            L.rrr.L
            LLLLLLL
        """
        for f in ('north', 'south'):
            c.art(f, a, {'L': LEAD, 'f': (brown('#cfa98a'), '+1'), 'r': (CORAL_R, '+0')}, at=(0, 0), flip=f == 'south')
    elif v == 1:                                                     # half a bell
        g = p.group((7, 0, 8), (68, 10, 0))
        c = g.cube((3.6, .2, 8), (8, 8, .7), mat.plain(SLATE, level=.5))
        c.art('north south', """
            LLLLLLLL
            L..yy..L
            L.yyyy.L
            L.yyyy.L
            LyyyyyyL
            LLLyyLLL
            LrrLLttL
            LLLLLLLL
        """, {'L': LEAD, 'y': (SHARDS[2], '+0'), 'r': (CORAL_R, '+0'), 't': (TEALP, '+1')}, at=(0, 0))


@prop('censer', 'cathedral', 'Kadzielnica', 'Censer', sound='metal', light=5, shape=(4, 0, 4, 12, 16, 12), solid=False, place='hanging')
def censer(p, v):
    g = p.group((8, 16, 8), (6, 0, 9))
    for a in (30, 150, 270):
        q = g.group((8, 0, 8), (0, a, 0))
        q.limb((8, 15.4, 8), (8, 5, 5), .6, gilt)
    g.limb((8, 16, 8), (8, 10.6, 8), .6, iron0), g.box((8, 14.8, 8), (2.4, .8, 2.4), gilt)
    g.cyl((8, 3.2, 8), 3.6, 3, gilt), g.post((8, 1.3, 8), 2.2, 1.4, gilt), g.box((8, .4, 8), (2.4, .9, 2.4), gilt)
    fire = mat.plain(FLAME, level=.62, ao=0)
    g.box((8, 5.4, 8), (4.4, 1.6, 4.4), fire, emit=13)
    for a in range(4):
        g.group((8, 5, 8), (0, 90 * a, 0)).cube((6.9, 4.4, 4.7), (2.2, 2.4, .8), gilt)
    g.post((8, 7.2, 8), 2.8, 1.6, gilt), g.post((8, 8.8, 8), 1.7, 1.8, gilt, cut=.6), g.box((8, 10.2, 8), (1.4, 1.4, 1.4), gilt, rot=(0, 45, 0))
    for (x, y, z), s in (((10.4, 12, 6.6), 1.6), ((11.4, 14.2, 7.6), 1.1)):                                  # not smoke, bubbles
        g.box((x, y, z), (s, s, s), mat.plain('#c3dcd4', level=.7), rot=(20, 30, 0))


@prop('lectern_book', 'cathedral', 'Pulpit z mokrą księgą', 'Lectern', shape=(3, 0, 4, 13, 17, 13))
def lectern_book(p, v):
    p.cube((3.4, 0, 4), (9.2, 1.6, 8.6), dark1), p.cube((4.6, 1.4, 5.4), (6.8, 1.2, 5.8), dark1)
    p.cube((6.6, 2.4, 7), (2.8, 10, 2.8), dark1), p.cube((5.8, 6, 6.4), (4.4, 1.4, 4), dark1), p.cube((5.2, 11.4, 6), (5.6, 1.6, 4.6), dark1)
    g = p.group((8, 13, 8), (28, 0, 0))
    g.cube((1.6, 13, 3), (12.8, 1.2, 10), dark), g.cube((1.6, 14, 2.6), (12.8, 1.4, 1), dark1)
    g.cube((2.2, 14.2, 3.8), (11.6, .6, 8.6), mat.leather('#7d4f42'))
    tx = """
        r##.###
        ##.####
        .......
        ####.##
        .......
        ##.###.
        ####.##
        ###.###
    """
    for s in (-1, 1):
        q = g.group((8, 14.8, 8), (0, 0, s * 7))
        c = q.cube((8 if s > 0 else 2.8, 14.6, 4), (5.2, 1.2, 8), paper)
        c.art('up', '\n'.join(r[3 if s < 0 else 0:][:4] for r in paint_rows(tx)), {'#': '#9b8d74', 'r': (REDP, '+0')}, at=(1, 0))
    g.group((13, 15.6, 6), (0, 0, 30)).cube((12.4, 15.4, 4.2), (3.6, .4, 7.4), paper)                     # pages curl as they dry
    g.cube((7.6, 9.6, 2.4), (.9, 5.6, .4), mat.plain(REDP))
    s = mat.shell('#c08a78', gloss=.7)                                    # bookmark, alive
    b = g.group((10.4, 16.2, 10), (0, 40, 0))
    for i, (w, h) in enumerate(((1.8, 1.8), (1.6, 1.6), (1.3, 1.3), (1, .8))):
        b.cube((10.4 - w / 2, 15.8 - i * .1, 8.6 + i * 1.5), (w, h, 1.7), s)
    b.rope([(10.2, 17, 8.8), (9.6, 18.6, 6.4)], .3, s, grow=0), b.rope([(10.8, 17, 8.8), (12, 18.4, 6.8)], .3, s, grow=0)


def paint_rows(a):
    from nk.paint import rows
    return rows(a)


@prop('font_fish', 'cathedral', 'Kropielnica z rybką', 'Font with a fish', sound='stone', shape=(2, 0, 2, 14, 15, 14))
def font_fish(p, v):
    m = mat.stone(MARBLE, size=6, cracks=.2, detail=.6, contact=.6)
    p.cube((3, 0, 3), (10, 1.8, 10), stone), p.cyl((8, 2.8, 8), 4, 2.2, m), p.post((8, 6, 8), 2.4, 5.6, m), p.cyl((8, 9, 8), 4.4, 1.6, m)
    p.cyl((8, 11, 8), 6, 3.4, m)
    p.ring((8, 13.6, 8), 7, 2.2, 1.8, m)
    w = mat.custom(SEA, fn=lambda t: t.add(np.abs(t.noise(3.2, salt=3)) < .16, 1.3 * t.mat.st), level=.55, edge=0, ao=.4)
    p.cyl((8, 12.6, 8), 5.6, 1.2, w, step=.02)
    o = mat.scales('#d08a4c', size=(2, 2), detail=.6)
    p.fish((7, 13.4, 7.2), 6.4, o, yaw=50, pitch=8, belly=gull_), p.cube((10, 13.1, 9.4), (2.2, .4, 1.4), mat.plain('#cfe4da'), rot=(0, 30, 0))
    for i in (0, 2, 4, 6):
        p.group((8, 11, 8), (0, 45 * i, 0)).cube((6.4, 9.8, 1.6), (3.2, 3.2, .8), m).art('north', '#.#\n.#.\n#.#', {'#': '-2'}, at=(0, 0))
    weed(p, (12.6, 14.4, 2.8), 6, kelp, 3, (-6, -8))
    barnacles(p, [(4, 1.8, 4, 2.2), (11.6, 1.8, 3.8, 1.6)])


@prop('votive_ship', 'cathedral', 'Wotywny okręt', 'Votive ship', shape=(3, 0, 0, 13, 16, 16), solid=False, place='hanging')
def votive_ship(p, v):
    g = p.group((8, 16, 8), (0, 24, 4))
    for z in (2.4, 14):
        g.limb((8, 16, 8), (8, 5, z), .5, gilt)
    h = mat.wood(DARK, plank=2, knots=0, axis='z')
    g.cube((6, 1.6, 2), (4, 2.6, 12), h), g.cube((5.4, 3.6, 1), (5.2, 1.4, 14), mat.wood(OAK, plank=0, axis='z')), g.cube((6.6, .8, 3), (2.8, 1, 10), h)
    g.cube((5.6, 4.6, 11), (4.8, 2.2, 4), h), g.cube((6.8, 3.4, -.8), (2.4, 1.6, 2.4), h), g.limb((8, 4.6, 0), (8, 7, -4.4), .8, oak1)
    s = mat.cloth(CANVAS, folds=0, weave=0, level=.62)
    for z, h_, w in ((4.6, 9, 7), (9.4, 10, 8), (13.4, 6.4, 4.4)):
        g.cube((7.6, 4.4, z - .4), (.8, h_, .8), oak1)
        g.cube((8 - w / 2, 5.4, z - 1.4), (w, h_ * .42, .5), s, rot=(-8, 0, 0)), g.cube((8 - w * .36, 5.8 + h_ * .44, z - 1.2), (w * .72, h_ * .34, .5), s, rot=(-8, 0, 0))
        g.cube((8 - w / 2 - .4, 5.2 + h_ * .42, z - 1), (w + .8, .5, .5), oak1)
    g.card((8, 14.4, 9.6), """
        rrrrr
        rrrr.
        rrrrr
    """, {'r': (TEALP, '+0')}, mat.plain(TEALP), face='east')


@prop('procession_banner', 'cathedral', 'Chorągiew procesyjna', 'Procession banner', sound='wool', shape=(5, 0, 5, 11, 24, 11))
def procession_banner(p, v):
    p.cube((4.4, 0, 4.4), (7.2, 1.6, 7.2), stone, rot=(0, 12, 0)), p.cube((5.6, 1.4, 5.6), (4.8, 2, 4.8), stone)
    g = p.group((8, 0, 8), (0, -8, -3))
    g.cube((7.4, 2, 7.8), (1.3, 28, 1.3), oak1), g.box((8, 30.6, 8.4), (2, 2, 2), gilt, rot=(45, 0, 45))
    g.cube((-.6, 27, 6.8), (17.2, 1.1, 1.1), gilt)
    for x in (-.8, 16):
        g.box((x + .4, 27.5, 7.3), (1.6, 1.8, 1.8), gilt)
    b = mat.cloth('#6e4a5c', folds=.35, weave=0, contact=.4)
    c = g.cube((.6, 11, 6.7), (14.8, 16, .6), b, rot=(4, 0, 0), pivot=(8, 27, 7))

    def hem(t):
        k = (np.array([0, 1, 2, 3, 2, 1, 0, 0]) * 1)[np.minimum(t.u % 15, 14) // 2 % 8]
        t.set((t.u == 0) | (t.u == t.w - 1) | (t.v == 0), ramp=gilt.r, level=.55)
        del k
    c.paint('ns', hem)
    c.art('north', """
        .....y.....
        ....yyy....
        ...yccc....
        ...ycccy...
        ...cccccy..
        ..ycccccy..
        ..ycccccy..
        ..ccccccc..
        .yyyyyyyyy.
        .....y.....
        t..t.t.t..t
        .tt.t.t.tt.
    """, {'y': (gilt.r, '+0'), 'c': (CREAMP, '+1'), 't': (SEAGLASS, '+0')}, at=('center', 2))
    for i, h in enumerate((4, 6, 4)):
        q = g.group((8, 27, 7), (4, 0, 0))
        q.cube((.7 + i * 5, 11 - h, 6.7), (4.6, h, .5), b).paint('ns', lambda t: t.set(t.v == t.h - 1, ramp=gilt.r, level=.55))
        q.cube((2.4 + i * 5, 9.4 - h, 6.5), (1.2, 2, .9), gilt)
    for x in (-.6, 15.6):
        g.limb((x + .5, 27, 7.4), (x + .5, 19, 7.4), .6, mat.rope(gilt.r, pitch=2)), g.cube((x - .1, 16.4, 6.8), (1.3, 2.8, 1.3), gilt)


@prop('offering_box', 'cathedral', 'Skarbonka z ochroną', 'Offering box', shape=(3, 0, 3, 13, 12, 13))
def offering_box(p, v):
    g = p.group((8, 0, 8), (0, 6, 0))
    g.cube((4.4, 0, 4.4), (7.2, 1.4, 7.2), dark1), g.cube((6.2, 1.2, 6.2), (3.6, 4, 3.6), dark1)
    b = g.cube((3.4, 5, 3.8), (9.2, 6, 8.4), dark)
    g.cube((3, 10.8, 3.4), (10, 1.2, 9.2), dark1)
    for x in (4.2, 10.2):
        g.cube((x, 4.9, 3.5), (1.4, 6.2, 9), iron0)
    g.cube((6.8, 6.2, 3), (2.4, 2.8, 1), brass).art('north', '.\n#', {'#': '#23262f'}, at=(1, 0))
    g.cube((6, 11.9, 5), (4, .4, 1), mat.plain('#26262f'))
    del b
    s = mat.shell('#9a5a4a', freckles='#cf9a74', gloss=.7)                  # security
    c = g.group((8, 12, 9), (0, -14, 0))
    c.cube((5.4, 13, 7.4), (5.4, 2.4, 3.8), s), c.cube((6, 14.8, 7.8), (4.2, 1, 3), s)
    for d in (-1, 1):
        c.cube((8.1 + d * 1.2 - .35, 15, 7), (.7, 1.8, .7), s), c.cube((8.1 + d * 1.2 - .7, 16.4, 6.6), (1.4, 1.4, 1.4), gull_).art('north', 'k', {'k': eye_}, at=(0, 0))
        c.limb((8.1 + d * 2.6, 14, 8), (8.1 + d * 4.6, 13.4, 5.6), 1.2, s), c.cube((8.1 + d * 4.4 - 1.2, 12.8, 3), (2.4, 2.2, 2.8), s, rot=(-10, d * 24, 0))
        for i in range(2):
            c.limb((8.1 + d * 2.4, 13.6, 9 + i * 1.6), (8.1 + d * 4.6, 12, 9.6 + i * 1.8), .8, s)
    p.cube((11, .1, 1.6), (1.8, .4, 1.8), brassg), p.cube((13.2, .1, 3.4), (1.8, .4, 1.8), copper)


if __name__ == '__main__':
    main(sys.argv[1:])
