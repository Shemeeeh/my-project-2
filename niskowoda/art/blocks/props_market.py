"""Flooded market: a tidy town square that spent a century at the bottom of the bay."""
import sys
from props_palette import *                                            # noqa: F401,F403

stripe_r = mat.cloth(CANVAS, folds=.25, weave=0, stripes=REDP, stripe_every=8, stripe_width=4, flow='x')


def striped(a, b, axis='x', w=4.0, **kw):
    """Awning cloth: stripes by position, so they run through neighbouring blocks and over the edge."""
    k = 'xyz'.index(axis)

    def fn(t):
        t.set(np.floor((t.pos[..., k] + 1e-3) / w) % 2 == 1, ramp=b)
        t.add(np.abs((t.pos[..., k] % w) - .5) < .5, -.5 * t.mat.st)
        t.add(1, t.noise(5, 5, 5, salt=2) * .4 * t.mat.st)
    return mat.custom(a, fn=fn, **{'level': .55, 'edge': .6, **kw})


@prop('market_stall', 'market', 'Stragan', 'Market stall', shape=(0, 0, 2, 16, 11, 14), place='floor')
def market_stall(p, v):
    cl = striped(CANVAS, REDP)
    p.cube((0, 9.6, 1.6), (16, 1.4, 12.8), pale)
    for x in (.2, 14):
        p.cube((x, 0, 2.2), (1.8, 9.6, 1.8), pale1), p.cube((x, 0, 12), (1.8, 30, 1.8), pale1)
        p.cube((x + .3, 9.6, 2.4), (1.2, 16, 1.2), pale1)
    p.cube((0, 3, 1.4), (16, 7, .5), mat.cloth(TEALP, folds=.8, weave=.2, ragged=2, rag_width=3))
    g = p.group((8, 30.4, 13), (-22, 0, 0))                             # the roof sags to the front
    g.cube((-.2, 29.8, -1.6), (16.4, 1, 16), cl)
    f = p.group((8, 24.4, -1.2), (6, 0, 0))
    for i in range(4):
        f.cube((i * 4 + .1, 21.2 + (i % 2) * .5, -1.9), (3.8, 3.4, .7), cl)
    # goods: sponges, a cabbage that floated in, two shells nobody wants
    sp = mat.moss('#cda965', size=1.8)
    p.box((3.4, 12.4, 6), (4, 2.8, 3.4), sp, rot=(0, 24, 0)), p.box((3, 12, 10.4), (3.4, 2, 3), sp, rot=(0, -30, 0)), p.box((3.6, 14.6, 7.4), (3, 1.8, 2.6), sp, rot=(6, 60, 0))
    cb = mat.kelp('#8a9f62', rib=False, wet=0)
    p.box((8.6, 13, 6.4), (4, 4, 4), cb, rot=(0, 20, 0)), p.box((8.6, 12.7, 6.4), (5, 3, 3), cb, rot=(10, 65, 0))
    p.cube((10.8, 11, 9), (4.4, 1.6, 3.6), oak), p.box((13, 13, 10.6), (2.6, 2.4, 2.6), shellc, rot=(20, 30, 10)), p.box((11.8, 12.8, 9.8), (1.8, 1.6, 1.8), starp, rot=(0, 40, 20))
    s = p.group((13.4, 11, 4), (0, -12, 0))                              # price tag
    s.cube((11.6, 11, 4), (3.4, 3.4, .5), mat.plain('#454b4a'), rot=(-12, 0, 0)).art('north', '.ww\nw..\n.ww', {'w': '#d8d2bc'}, at=(0, 0))


@prop('awning', 'market', 'Markiza', 'Awning', sound='wool', shape=(0, 6, 2, 16, 15, 16), solid=False, variants=2, place='wall')
def awning(p, v):
    cl = striped(CANVAS, (REDP, TEALP)[v])
    p.cube((0, 13.6, 14.4), (16, 1.6, 1.6), oak1)
    g = p.group((8, 14.4, 15), (-(26, 24)[v], 0, 0))
    g.cube((0, 14, -1.4), (16, .9, 17), cl)
    for i in range(4):
        q = p.group((i * 4 + 2, 7.6, -.4), ((6, 14, 2, 9)[i], 0, 0))
        q.cube((i * 4 + .05, 3.6 + (i + v) % 2 * .5, -.7), (3.9, 3.9, .6), cl)
    for x in (.3, 14.7):
        p.limb((x + .5, 7.6, .4), (x + .5, 4.6, 15.6), .9, iron0)
    if v == 0:
        weed(p, (11, 8, -1), 7, kelp, 3, (4, 4))
    else:
        c = p.group((4, 11, 6), (-24, 0, 0))                             # a sprat that came down with the tide
        c.fish((5, 12.2, 7), 7, silver, yaw=60, roll=80)


@prop('merchant_scales', 'market', 'Waga kupiecka', "Merchant's scales", sound='metal', shape=(1, 0, 4, 15, 14, 12), solid=False)
def merchant_scales(p, v):
    p.cube((4, 0, 5), (8, 1.4, 6), maho), p.cube((4.6, 1.4, 5.6), (6.8, .8, 4.8), maho)
    p.post((8, 8, 8), 1, 12, brass, cut=.5)
    p.round_((8, 14.4, 8), 1.4, brass)
    b = p.group((8, 13, 8), (0, 0, -13))                                  # the bell is heavier than a herring, always was
    b.cube((.6, 12.5, 7.4), (14.8, 1.2, 1.2), brass)
    b.cube((7.4, 11.6, 6.9), (1.2, 3, 2.2), brass)
    for x, dy in ((1.6, 1.4), (14.4, -1.6)):
        y = 12.6 + dy
        for s in (-1, 1):
            p.limb((x, y, 8), (x + s * 2.6, y - 7, 8), .4, brass, grow=0)
            p.limb((x, y, 8), (x, y - 7, 8 + s * 2.6), .4, brass, grow=0)
        p.post((x, y - 7.2, 8), 3, .8, brass)
    bell(p, (14.4, 4.4, 8), 4.4, bellm, clapper=False)
    p.fish((1.6, 8, 8), 8, mat.scales(SILVER, size=(3, 2), detail=.6), belly=gull_, yaw=20, roll=74)


@prop('table_overturned', 'market', 'Przewrócony stół', 'Overturned table', shape=(0, 0, 3, 16, 14, 15))
def table_overturned(p, v):
    g = p.group((8, 0, 10), (7, 0, 3))
    g.cube((0, .2, 10.4), (16, 13, 1.6), oak)
    g.cube((1.6, 1.8, 9.4), (12.8, 1.6, 1), oak1), g.cube((1.6, 10, 9.4), (12.8, 1.6, 1), oak1)
    for x, y, L in ((1.4, 1.4, 10), (13, 1.4, 10), (1.4, 10.2, 10)):
        g.cube((x, y, 10.4 - L), (1.8, 1.8, L), oak1)
    g.cube((13, 10.2, 6.6), (1.8, 1.8, 3.8), oak1).paint('sides up down', lambda t: None)
    p.cube((9, .1, -2), (1.8, 1.8, 6.4), oak1, rot=(0, 38, 0))
    c = mat.cloth(CREAMP, folds=.4, weave=0, stripes=SLATE, stripe_every=4, ragged=2)
    g.cube((3.6, 3.6, 12.1), (9, 10, .4), c), g.cube((3.6, 13.3, 9.2), (9, .4, 3.2), c), g.cube((3.6, 8.6, 8.9), (9, 4.8, .4), c, rot=(-7, 0, 0))
    starfish(g.group((9.6, 6.4, 10.4), (-90, 0, 0)), (9.6, 6.4, 10.4), 2.8, star, twist=14)
    p.post((3.4, 1.3, 1), 1.4, 2.4, mat.tile('#d5cdb8', size=None), axis='x', cut=.6)
    p.cube((4.6, .1, -1.4), (2.6, .5, 1.4), mat.plain('#7a6250'), rot=(0, 20, 0))


def _chair(g, m, seat=9):
    for x in (3, 11.4):
        g.cube((x, 0, 3), (1.6, seat, 1.6), m)
        g.cube((x, 0, 11.6), (1.6, 20.4, 1.6), m, rot=(-4, 0, 0), pivot=(8, seat, 12))
    g.cube((2.6, seat, 2.4), (10.8, 1.4, 11), m)
    b = g.group((8, seat, 12), (-4, 0, 0))
    b.cube((4.6, 17, 11.8), (6.8, 2.6, 1.1), m), b.cube((4.6, 13.4, 11.9), (6.8, 1.4, .9), m)
    g.cube((4.6, 3.6, 3.3), (6.8, 1, 1), m), g.cube((3.3, 4.6, 4.6), (1, 1, 7), m), g.cube((11.7, 4.6, 4.6), (1, 1, 7), m)


@prop('chair_mussels', 'market', 'Krzesło obrośnięte małżami', 'Mussel chair', shape=(2, 0, 2, 14, 10, 14), variants=2)
def chair_mussels(p, v):
    m = (oak1, mat.wood(TEALP, plank=0, knots=0, detail=.8))[v]
    if v == 0:
        g = p.group((8, 0, 8), (-3, 8, 4))
        _chair(g, m)
        mussels(g, [(4, 10.6, 4.4), (5.6, 10.6, 3.4), (4.8, 10.8, 6.4), (6.8, 10.6, 5.2), (3.6, 10.6, 8), (3.4, 6, 3), (3.2, 3.2, 3.4), (4.6, 4.8, 3.2)], p.rng, 1.0)
        barnacles(g, [(9.6, 10.4, 9.8, 2.4), (11.4, 10.4, 7.4, 1.8)])
        weed(g, (11.6, 19.4, 11.2), 9, kelp, 3, (4, -6))
    else:                                                            # tipped on its back, now a reef
        t = p.group((8, 0, 8), (0, 24, 0))
        _chair(t.group((8, 1.4, 12), (86, 0, 0), (0, 0, -3.4)), m)
        mussels(t, [(5, 1.2, 9.4), (6.6, 1, 8), (4.4, 1, 7.4), (10.6, 1, 8.6)], p.rng, 1.2)
        coral_twigs(t, (9.4, 1.6, 10), 10, mat.plain(CORAL_R), 3, 3)


@prop('clock_no_hands', 'market', 'Zegar bez wskazówek', 'Clock without hands', shape=(3, 0, 4, 13, 24, 13))
def clock_no_hands(p, v):
    g = p.group((8, 0, 8), (-2, 0, 5))
    g.cube((3, 0, 4.4), (10, 6, 8), maho), g.cube((2.6, -.2, 4), (10.8, 1.6, 8.8), maho), g.cube((2.8, 5.6, 4.2), (10.4, 1, 8.4), maho)
    g.cube((4, 6, 5.4), (8, 13, 6.6), maho)
    g.cube((5, 7.4, 5), (6, 10.4, .8), mat.plain(['#272932', '#30333d', '#3b3f4a'], detail=0))              # the glass is long gone
    for x in (4.4, 10.6):
        g.cube((x, 7, 4.8), (1, 11.2, .8), maho)
    g.cube((5, 17.4, 4.8), (6, .9, .8), maho), g.cube((5, 6.8, 4.8), (6, .9, .8), maho)
    g.cube((3, 19, 4), (10, 9, 8.6), maho), g.cube((2.4, 18.4, 3.6), (11.2, 1.2, 9.4), maho)
    f = g.cube((4, 20, 3.5), (8, 8, .8), mat.plain('#d8cfb4', level=.66))
    f.art('north', """
        ..#..#..
        .#....#.
        #......#
        ...oo...
        ...oo...
        #......#
        .#....#.
        ..#..#..
    """, {'#': '#5a4a3e', 'o': '#2b2a33'})
    for i in range(4):
        g.group((8, 24, 3.6), (0, 0, 90 * i)).cube((3.6, 27.6, 3.1), (8.8, .9, 1.2), brass)
    g.cube((2.4, 27.8, 3.6), (11.2, 1.2, 9.2), maho), g.cube((5, 28.8, 5), (6, 1.8, 6), maho)
    g.round_((8, 31, 8), 1.1, brass)
    h = g.group((8, 17, 4.6), (0, 0, -12))                                # the pendulum is a herring now
    h.cube((7.8, 13.6, 4.5), (.5, 4, .5), brass)
    h.group((8, 11, 4.6), (90, 0, 0)).fish((8, 11, 4.4), 7, silver, belly=gull_)

    barnacles(g.group((8, 8, 5.4), (-90, 0, 0)), [(4.4, 8, 10.6, 1.8), (3.8, 8.3, 13.4, 2.2)])


@prop('bathtub', 'market', 'Wanna z ogrodem', 'Bathtub garden', sound='metal', shape=(0, 0, 2, 16, 11, 14))
def bathtub(p, v):
    e = mat.plain('#d9d3c4', level=.62, gloss=.5)
    g = p.group((8, 0, 8), (0, 5, 0))
    x0, x1, z0, z1 = -3, 19, 2.4, 13.6
    g.cube((x0 + 2, 2.6, z0 + 1.6), (x1 - x0 - 4, 2, z1 - z0 - 3.2), e)
    for z in (z0, z1 - 1.2):
        g.cube((x0 + 1, 3.6, z), (x1 - x0 - 2, 6.6, 1.2), e)
    for x in (x0, x1 - 1.2):
        g.cube((x, 3.7, z0 + 1), (1.2, 6.8, z1 - z0 - 2), e)
    r = mat.plain('#e4dfd2', level=.66)
    for z in (z0 - .7, z1 - .7):
        g.cube((x0 + .4, 10, z), (x1 - x0 - .8, 1.2, 1.4), r)
    g.cube((x0 - .7, 10.5, z0), (1.5, 1.2, z1 - z0), r), g.cube((x1 - .7, 10.1, z0), (1.5, 1.2, z1 - z0), r)
    for x in (x0 + 2.4, x1 - 4.2):
        for z in (z0 + .8, z1 - 2.6):
            g.cube((x, 0, z), (1.8, 3.4, 1.8), bellm)
    g.cube((x0 + 1, 7.4, z0 + 1), (x1 - x0 - 2, 1.4, z1 - z0 - 2), mat.mud('#5d4c40'))
    lf, lf2 = mat.kelp('#74924e', wet=.2), mat.kelp('#91a45c', wet=.2)
    leaf_ring(g, (12, 8.8, 8.2), 6, 11, 4, lf, 50, 4)
    leaf_ring(g, (12, 9, 8.2), 3, 9, 3, lf2, 74, 9)
    y = mat.plain('#dcbc58', level=.6)                                   # the duck has seen things
    d = g.group((1.6, 9, 6), (0, 60, -6)).group((1.6, 8.6, 6), (0, 0, 0), (0, 0, 0))
    d.cube((-.6, 8.4, 4.4), (4, 2.8, 5), y), d.cube((0, 10.6, 3.4), (2.8, 2.8, 3), y).art('ew', 'k', {'k': eye_}, at=(1, 0))
    d.cube((.5, 11, 2.4), (1.8, .9, 1.2), mat.plain('#b8683c')), d.cube((.6, 10, 9), (1.6, 1.6, 1.4), y)
    g.rope([(18.4, 9, 9), (18.4, 13.4, 9), (16, 13.4, 9), (16, 12, 9)], 1.1, bellm)


@prop('piano_wreck', 'market', 'Wrak pianina', 'Piano wreck', shape=(0, 0, 3, 16, 20, 14))
def piano_wreck(p, v):
    g = p.group((8, 0, 8), (0, 0, -3))
    x0, w = -4, 24
    g.cube((x0, 1, 6.6), (w, 20, 7), maho)
    g.cube((x0 - .5, 0, 5.8), (1.6, 13, 8.4), maho), g.cube((x0 + w - 1.1, 0, 5.8), (1.6, 13, 8.4), maho)
    g.cube((x0 + .2, 9, .8), (w - .4, 1.6, 6), maho)                       # key bed
    for x in (x0, x0 + w - 1.6):
        g.cube((x, 0, 1), (1.6, 9, 1.6), maho), g.cube((x, 10.4, 1), (1.6, 2.4, 5.6), maho)
    k = g.cube((x0 + 1.6, 10.6, 1.4), (w - 3.2, 1.1, 4.8), mat.plain('#ddd3bb', level=.66))
    gone = (3, 4, 9, 14, 15, 19)

    def keys(t):
        i = t.u if t.face == 'up' else t.w - 1 - t.u
        t.add(i % 2 == 1, -.16)
        m = np.isin(i, gone)
        t.set(m, ramp=MAHO, level=.18)
        if t.face == 'up':
            t.color((t.v < 3) & np.isin(i % 7, (1, 3, 5)) & ~m, '#34313c')
    k.paint('up north', keys)
    g.cube((x0 + 7.4, 12, 1.2), (1, 1, 4.8), mat.plain('#ddd3bb'), rot=(-22, 8, 6))      # one key still tries
    g.group((8, 13.4, 6.6), (24, 0, 0)).cube((x0 + 1.4, 12.6, 6), (w - 2.8, 5.4, .9), maho)
    h = g.group((8, 21, 13.4), (-16, 0, 4))                                # the lid stands open, the inside is a garden
    h.cube((x0 - .6, 20.8, 5.4), (w + 1.2, 1.2, 8.6), maho)
    pa = g.cube((x0 + 6.6, 14.4, 5), (6, 5.4, .4), paper, rot=(-14, 0, 5))
    pa.art('north', '######\n.#..#.\n######\n#..#..\n######', {'#': '#8f8068'}, at=(0, 0))
    leaf_ring(g, (x0 + 4, 21, 9), 4, 8, 3, kelp, 60, 2)
    weed(g, (x0 + 20, 20.6, 6.2), 13, kelp, 4, (3, 2)), weed(g, (x0 + 16.6, 10, .6), 7, kelpb, 3, (3, -4))
    mussels(g, [(x0 + 1.6, 1.4, 5.4), (x0 + 3, 1, 4.8), (x0 + 2.4, 3, 5.8), (x0 + 21, 1.2, 5.2)], p.rng, 1.1)
    for x in (x0 + 9, x0 + 12):
        g.cube((x, .8, 4), (1.4, .8, 3), brass)


def _lantern_head(g, c, lit=15):
    """Four-sided street lantern, c = middle of its foot."""
    x, y, z = c
    g.box((x, y + .6, z), (4.4, 1.2, 4.4), iron0)
    sea_fire(g, (x, y + 1.2, z), 5, 6.4, lit)
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.limb((x + sx * 3.3, y + 7.8, z + sz * 3.3), (x + sx * 2.3, y + .8, z + sz * 2.3), .9, iron0)
    g.box((x, y + 8, z), (8, 1.1, 8), iron0), g.box((x, y + 9.2, z), (5.4, 1.4, 5.4), iron0), g.box((x, y + 10.6, z), (2.4, 1.6, 2.4), iron0)


pole = mat.iron(IRON, hammered=.2, shine=.5)


@prop('street_lamp', 'market', 'Latarnia uliczna', 'Street lamp', sound='metal', light=14, shape=(4, 0, 4, 12, 24, 12))
def street_lamp(p, v):
    p.cyl((8, 1, 8), 3.8, 2, pole), p.post((8, 3.2, 8), 2.4, 2.6, pole)
    p.cyl((8, 11, 8), 1.5, 16, pole)
    p.post((8, 14.4, 8), 2, 1.2, pole)
    p.cube((3.6, 16.2, 7.5), (8.8, 1, 1), pole)
    _lantern_head(p, (8, 19, 8))
    mussels(p, [(5.6, 2.2, 5.6), (6.8, 2.2, 5), (5, .6, 6.4)], p.rng, .8)


@prop('street_lamp_pole', 'market', 'Słup latarni', 'Lamp pole', sound='metal', shape=(6, 0, 6, 10, 16, 10))
def street_lamp_pole(p, v):
    p.m.gradient = 0
    p.cyl((8, .8, 8), 3.8, 1.6, pole), p.post((8, 2.6, 8), 2.4, 2, pole)
    p.cyl((8, 8, 8), 1.5, 16, pole, step=.02), p.post((8, 11, 8), 2, 1.2, pole)


@prop('street_lamp_bent', 'market', 'Latarnia zgięta falą', 'Lamp bent by a wave', sound='metal', light=11, shape=(4, 0, 4, 12, 24, 12))
def street_lamp_bent(p, v):
    p.cyl((8, 1, 8), 3.8, 2, pole), p.post((8, 3.2, 8), 2.4, 2.6, pole)
    pts = [(8, 3, 8), (8.2, 13, 8), (9.6, 19, 8), (12.6, 24, 8), (17, 26.2, 8), (21, 25, 8)]
    p.rope(pts, 2.4, pole, grow=.45)
    p.group((8.2, 13, 8), (0, 0, -4)).post((8.2, 12.6, 8), 2, 1.3, pole)
    g = p.group((21, 25, 8), (0, 0, -158))
    _lantern_head(g, (21, 25.6, 8), 12)
    weed(p, (14.6, 24.6, 7), 11, kelp, 4, (3, 3)), weed(p, (10.6, 20.6, 9.2), 8, kelpb, 3, (-4, 4))
    mussels(p, [(5.6, 2.2, 5.6), (6.8, 2.2, 5), (10.6, .8, 5), (9.6, 5, 6.4)], p.rng, .9)
    barnacles(p.group((8, 9, 6.8), (-90, 0, 0)), [(8, 9, 6.6, 1.8), (8.8, 9, 9, 1.4)])


@prop('post_box', 'market', 'Skrzynka pocztowa', 'Post box', sound='metal', shape=(2, 0, 3, 14, 20, 13))
def post_box(p, v):
    m = mat.iron(brown('#a85c4b', dark=.24, light=.16), hammered=.2, shine=.4, contact=.5)
    g = p.group((8, 0, 8), (0, 0, -3))
    g.cube((3.4, 0, 4), (9.2, 2, 8.4), iron0), g.cube((5, 2, 5.4), (6, 5, 5.6), iron0)
    g.cube((2.6, 6.6, 3.2), (10.8, 11.6, 9.6), m)
    for dy, q, h in ((18.2, 0, 1.6), (19.6, 1.6, 1.4)):
        g.cube((2 + q, dy, 2.6 + q * .8), (12 - 2 * q, h, 10.8 - 1.6 * q), m)
    f = g.cube((3.6, 7.2, 2.7), (8.8, 6.6, .8), m)
    f.art('north', """
        .........
        ..###...#
        .#...#.##
        .#...####
        .#...#.##
        ..###...#
    """, {'#': (CREAMP, '+0')}, at=(0, 0))
    g.cube((3.6, 16.6, 2), (8.8, 1.2, 1.6), m), g.cube((4.4, 14.4, 3), (7.2, 2.2, .4), mat.plain('#2f2b35'))
    for x, a, z, y in ((4.8, 7, 2.2, 13.2), (8, -9, 1.8, 13.8)):              # post that never left
        l = g.group((x + 1.6, 15, 2.8), (10, 0, a))
        l.cube((x, y, z), (3.4, 3.2, .4), paper).art('north', '..o\n...\naa.', {'a': '#a89a80', 'o': (REDP, '+0')}, at=(0, 0))
    starfish(g.group((9.4, 21, 7.4), (0, 0, -8)), (9.4, 20.8, 7.4), 4.6, star, twist=20)
    weed(g, (3.2, 18.4, 2.4), 9, kelp, 3, (4, 3))
    barnacles(g, [(4.4, 1.8, 3.2, 2), (11.6, 1.8, 3.4, 1.6)])


@prop('tram_stop', 'market', 'Przystanek tramwaju', 'Tram stop', sound='metal', shape=(6, 0, 6, 10, 24, 10))
def tram_stop(p, v):
    g = p.group((8, 0, 8), (0, 0, 6))
    g.box((8, 1, 8), (7, 2, 7), stone, rot=(0, 12, 0))
    g.post((8, 15, 8), 1, 28, iron0, cut=.4)
    s = g.group((8, 23, 7), (0, 0, 0))
    s.cube((1.6, 18.6, 6), (12.8, 10, 1), mat.iron(CREAMP, hammered=0, shine=.1, level=.6, patina=RUST, patina_share=.12)).art('north', """
        ############
        #....##....#
        #...#..#...#
        #.########.#
        #.#oo##oo#.#
        #.#oo##oo#.#
        #.########.#
        #.##.##.##.#
        #...#..#...#
        ############
    """, {'#': (SLATE, '+0'), 'o': (CREAMP, '+1')}, at=(0, 0))
    s.cube((1.2, 28.4, 5.8), (13.6, .9, 1.4), iron0), s.cube((1.2, 17.9, 5.8), (13.6, .9, 1.4), iron0)
    g.cube((4.6, 10, 6.4), (6.8, 6.4, .8), iron0)
    t = g.cube((5.1, 10.4, 6), (5.8, 5.4, .5), paper)                      # times of high and low water
    t.art('north', '##.##.\n......\n#.#.##\n##..#.\n.wwww.', {'#': '#85765e', 'w': '#5d8580'}, at=(0, 0))
    g.cube((8.6, 9, 5.8), (2.4, 3, 0), paper, rot=(-20, 0, 10), solid=False)
    p.cube((-.6, 0, 3), (4, .5, 5), paper, rot=(0, 34, 0))
    mussels(p, [(5.4, 2, 5.4), (6.8, 2.2, 4.8), (4.8, 1, 7.6), (9.6, 1.6, 4.8)], p.rng, 1.0)
    weed(g, (13, 18, 5.6), 8, kelp, 3, (4, -8))


def _brolly(g, c, r, a, b, rise=5.0):
    """Open umbrella, c = where the ribs meet, opening towards -Y. Eight cut cards; each runs a texel under its neighbour."""
    x, y, z = c
    w = 2 * r * np.tan(np.pi / 8) + 1.2
    L = np.hypot(r, rise)
    for i in range(8):
        q = g.group(c, (0, 45 * i, 0)).group(c, (-np.degrees(np.arctan2(rise, r)), 0, 0))
        k = q.cube((x - w / 2, y + (i % 2) * .05, z - L), (w, 0, L), (a, b)[i % 2], solid=False)

        def cut(t):
            d = (t.h - .5 - t.v) / t.h * t.w / 2                                # half width of the triangle at this row
            half = np.abs(t.u - (t.w - 1) / 2)
            t.cut(half > d + .9)
            t.cut((t.v == 0) & (half < t.w * .22))
            t.add(half < .6, .5 * t.mat.st)
        k.paint('up', cut)
    g.group(c, (0, 0, 0)).box((x, y + .6, z), (1.4, 2.6, 1.4), dark1)


@prop('umbrella', 'market', 'Zgubiony parasol', 'Lost umbrella', sound='wool', shape=(1, 0, 1, 15, 9, 15), solid=False, variants=2)
def umbrella(p, v):
    if v == 0:                                                       # on its side, rolling a little when the wind comes
        a, b = mat.cloth(OLIVE, folds=0, weave=0), mat.cloth(CREAMP, folds=0, weave=0, level=.6)
        g = p.group((7, 7.6, 11), (112, 0, 14))
        c = (7, 7.6, 11)
    else:                                                            # upside down: a boat, and it has a captain
        a, b = mat.cloth(CORAL_L.tweak(dl=-.08), folds=0, weave=0), mat.cloth(SLATE, folds=0, weave=0)
        g = p.group((8, .6, 8), (174, 20, 8))
        c = (8, .6, 8)
    _brolly(g, c, 9.4, a, b)
    x, y, z = c
    g.cube((x - .4, y - 14, z - .4), (.8, 14, .8), iron0)
    if v == 0:
        g.cube((x - .7, y - 17, z - .7), (1.4, 3.4, 1.4), oak1)
        g.rope([(x, y - 17, z), (x, y - 18.6, z + 1.4), (x, y - 17.2, z + 2.8)], 1.3, oak1)
    else:
        g.cube((x - .7, y - 16, z - .7), (1.4, 3.4, 1.4), oak1), g.rope([(x, y - 16, z), (x, y - 17.6, z + 1.4), (x, y - 16.2, z + 2.8)], 1.3, oak1)
        s = mat.shell('#a86a50', freckles=CREAMP, gloss=.6)
        p.box((11, 3.6, 6), (4, 2.4, 3), s, rot=(4, 24, -6))
        for d in (-1, 1):
            p.cube((11 + d - .4, 4.6, 4.4), (.8, 1.8, .8), s), p.cube((11 + d - .6, 6, 4.1), (1.2, 1.2, 1.2), gull_).art('north', 'k', {'k': eye_}, at=(0, 0))


@prop('sewing_machine', 'market', 'Maszyna do szycia sieci', 'Net sewing machine', shape=(0, 0, 3, 16, 12, 13))
def sewing_machine(p, v):
    for x in (.8, 13.6):
        p.limb((x + .8, 10, 4), (x + .8, 0, 6.4), 1.1, iron0), p.limb((x + .8, 10, 12), (x + .8, 0, 9.6), 1.1, iron0)
        p.cube((x + .1, 0, 3.6), (1.4, 1, 8.8), iron0)
    p.cube((1.6, 4.4, 9.6), (12.8, .9, .9), iron0), p.cube((4.4, 1.4, 5), (7.2, .7, 5), iron0, rot=(10, 0, 0))
    p.cube((0, 10, 3), (16, 1.4, 10), maho)
    p.group((2, 5, 9), (0, 0, 0)).ring((2.6, 5.4, 10.6), 3.4, .7, .8, iron0, axis='x')
    b = mat.shell(ramp('#3d3f49', dark=.14, light=.24), gloss=.9)
    p.cube((3, 11.4, 6), (10, 1.2, 4), b)
    p.cube((10, 12.4, 6.6), (2.8, 5, 2.8), b)
    a = p.cube((3.8, 16, 6.8), (8.8, 2.8, 2.4), b)
    a.art('ns', '.oo.o..\no..ooo.', {'o': '#a8874a'}, at=(1, 0))
    p.cube((3.4, 13.4, 6.7), (2, 5.2, 2.6), b), p.cube((4.1, 11.8, 7.6), (.6, 2.4, .6), tin)
    p.post((13.6, 16.6, 8), 2.4, 1, b, axis='x', cut=1), p.post((8, 19.4, 8), .8, 2, mat.plain(REDP), cut=.3)
    n = net_c
    p.cube((-.4, 12.3, 3), (8, 0, 9), n, rot=(0, 0, 4), solid=False)
    p.cube((-.6, 1.4, 3), (0, 11, 9), n, rot=(0, 0, -5), solid=False)
    p.cube((-4.6, .4, 3.4), (6, 0, 8), n, rot=(0, 10, 0), solid=False)
    p.box((14.2, 12.2, 10.6), (2, 1.6, 2), mat.wool(CORAL_R, folds=0), rot=(0, 30, 0))


def _net3(t):
    x, y = t.u % 3 == 0, t.v % 3 == 0
    t.cut(~(x | y))
    t.add(x & y, -1.2 * t.mat.st)


net_c = mat.custom(ramp('#8d9a80', dark=.22, light=.16), fn=_net3, level=.56, edge=0, contact=0)


@prop('bicycle_coral', 'market', 'Rower z rafą', 'Reef bicycle', sound='metal', shape=(0, 0, 5, 16, 16, 11))
def bicycle_coral(p, v):
    g = p.group((8, 0, 8), (7, 0, 0))
    fr = mat.iron(ramp('#5f8580', dark=.22, light=.18), hammered=0, shine=.4, patina=RUST, patina_share=.2)
    ty = mat.rubber('#4b474c', contact=.3)
    B, F = (-.6, 6.6, 8), (16.8, 6.6, 8)
    for c in (B, F):
        g.ring(c, 6.6, 1.2, 1.3, ty, axis='z', twist=22.5)
        g.card((c[0] - 5.5, c[1] - 5.5, 8), """
            #....#....#
            ##...#...##
            .##..#..##.
            ..##.#.##..
            ...#####...
            ###########
            ...#####...
            ..##.#.##..
            .##..#..##.
            ##...#...##
            #....#....#
        """, {}, tin)
    S, K, H = (5, 14.6, 8), (6.6, 6, 8), (13.8, 14.8, 8)
    for a, b in ((S, K), (H, K), (H, (5.4, 13, 8)), (K, B), ((5.2, 12.6, 8), B), ((13.4, 17, 8), F)):
        g.limb(a, b, 1.2, fr, grow=.3)
    g.cube((2.4, 15, 6.6), (5.4, 1.4, 2.8), mat.leather('#7a5540'))
    g.limb((13, 18.6, 2.4), (13, 18.6, 13.6), 1, tin), g.cube((11.4, 18.1, 1.4), (2.6, 1.2, 1.4), dark1), g.cube((11.4, 18.1, 13.2), (2.6, 1.2, 1.4), dark1)
    g.post((6.6, 6, 8), 2, 1.8, iron0, axis='z', cut=1), g.cube((6, 2.8, 5.6), (2.6, .8, 1.8), dark1), g.cube((4.8, 8.6, 8.8), (2.6, .8, 1.8), dark1)
    g.cube((15.2, 14, 5.2), (6, 4.6, 5.6), mat.wood('#b39a72', plank=2, axis='x'))
    c = mat.plain(CORAL_R)
    for a, b in (((16, 24, 6.4), (18, 17, 8)), ((18.6, 26, 8.4), (18.2, 17, 8)), ((21, 23.4, 7), (18.4, 17, 8)), ((17.4, 23, 10.4), (18, 17, 8)), ((20.6, 26.4, 9.8), (18.8, 21, 8.4))):
        g.limb(a, b, 1.6, c, grow=.2)
    c = mat.plain(CORAL_A)
    for a, b in (((-2, 18, 7), (0, 12.8, 8)), ((1, 19, 9), (0, 12.8, 8)), ((2.4, 17, 7.2), (.2, 12.8, 8))):
        g.limb(a, b, 1.5, c, grow=.2)
    barnacles(g, [(8.6, 14.2, 8, 1.8), (10.6, 14.4, 8, 1.4)])


@prop('suitcases', 'market', 'Walizki', 'Suitcases', sound='wool', shape=(1, 0, 2, 15, 15, 14))
def suitcases(p, v):
    st = {'#': (CREAMP, '+0'), 'r': (REDP, '+0'), 't': (TEALP, '+0')}

    def case(g, x, y, z, w, h, d, r, belt=None):
        m = mat.leather(r, stitch=None)
        c = g.cube((x, y, z), (w, h, d), m)
        for a in (x - .2, x + w - 1.6):
            for b in (z - .2, z + d - 1.6):
                g.cube((a, y - .1, b), (1.8, h + .2, 1.8), mat.leather(brown(r).tweak(dl=-.12)))
        g.cube((x + w / 2 - 2, y + h * .5 - .4, z - 1.2), (4, 1, .8), dark1)
        for s in (-2.4, 1.4):
            g.cube((x + w / 2 + s, y + h * .5 - .8, z - .8), (1, 1.4, 1), brass)
        if belt:
            g.cube((x + 2.4, y - .15, z - .3), (1.4, h + .3, d + .6), belt)
        return c
    a = case(p.group((8, 0, 8), (0, 5, 0)), 1.4, 0, 2.6, 13.4, 5.4, 10.8, '#7d5a42')
    a.art('north', 'rr.\nr#.\n.tt', st, at=(9, 1))
    b = case(p.group((8, 0, 8), (0, -9, 0)), 2.4, 5.5, 3.2, 11, 4.6, 9.4, '#6f7c6c', belt=mat.leather('#5d4434'))
    b.art('north', 'tt\n##', st, at=(8, 1))
    g = p.group((8, 10, 8), (0, 20, 0)).group((8, 10, 12), (-7, 0, 0))       # overpacked
    case(p.group((8, 0, 8), (0, 20, 0)), 3.6, 10.2, 3.8, 9, 2, 8, '#a08a64')
    g.cube((3.6, 12.6, 3.8), (9, 1.8, 8), mat.leather('#a08a64'))
    p.group((8, 0, 8), (0, 20, 0)).cube((9.6, 9.4, 3), (2.4, 3.4, .4), mat.wool(CREAMP, folds=0, stripes=REDP, stripe_every=2), rot=(6, 0, -8))
    weed(p.group((8, 0, 8), (0, 20, 0)), (5.4, 12.4, 3.4), 6, kelp, 3, (4, 4))


@prop('town_bench', 'market', 'Ławka z kapeluszem', 'Bench with a hat', shape=(0, 0, 3, 16, 8, 14))
def town_bench(p, v):
    sl = mat.wood(TEALP, plank=0, knots=0, detail=.8)
    for x in (-3, 17):
        p.cube((x, 0, 3.6), (1.8, 7, 1.6), iron0), p.cube((x, 0, 11.4), (1.8, 7.4, 1.6), iron0), p.cube((x, 6.4, 3.4), (1.8, 1.2, 9.6), iron0)
        p.cube((x, 7, 11.6), (1.8, 11, 1.4), iron0, rot=(-9, 0, 0), pivot=(8, 7, 12.4))
        p.cube((x - .1, 11.4, 3.2), (2, 1, 8.6), iron0), p.cube((x + .2, 7, 3.6), (1.4, 5, 1.2), iron0)
    for z in (3.2, 6.2, 9.2):
        p.cube((-4.4, 7.5, z), (24.8, 1.1, 2.4), sl)
    b = p.group((8, 7, 12.4), (-9, 0, 0))
    b.cube((-4.4, 10.4, 11), (24.8, 2.4, 1), sl), b.cube((-4.4, 14.4, 11), (24.8, 2.4, 1), sl)
    h = mat.wool('#5f5a56', folds=0)
    p.cyl((14, 9, 7), 3.6, .8, h), p.post((14, 10.8, 7), 2.3, 3.2, h), p.cube((11.6, 9.4, 4.6), (4.8, .9, 4.8), mat.wool(REDP, folds=0))
    n = p.group((3, 8.6, 6.4), (0, 14, 0))                                 # yesterday's paper, or the paper of a hundred years ago
    n.cube((0, 8.6, 3.8), (6, .5, 5.2), paper).art('up', '######\n......\n##.ttt\n#..ttt\n##....', {'#': '#85765e', 't': '#9aa49a'}, at=(0, 0))
    n.cube((5.8, 6, 3.8), (.4, 2.8, 5), paper, rot=(0, 0, 12))
    barnacles(p, [(-2, 8.4, 8.6, 2.2), (-.4, 8.4, 10, 1.6)])


@prop('gramophone', 'market', 'Gramofon z ukwiałem', 'Gramophone', shape=(2, 0, 2, 14, 10, 14))
def gramophone(p, v):
    g = p.group((8, 0, 8), (0, 10, 0))
    g.cube((2.4, 0, 3), (11.2, 1.2, 11), maho), g.cube((3, 1.2, 3.6), (10, 4.4, 9.8), maho), g.cube((2.6, 5.4, 3.2), (10.8, .9, 10.6), maho)
    g.cyl((7.4, 6.6, 7.6), 4, .8, mat.plain('#2f2d38', gloss=.4))
    g.box((7.4, 7.1, 7.6), (2.4, .5, 2.4), mat.plain(REDP), rot=(0, 22, 0))
    g.rope([(13, 3.4, 8), (15.4, 3.4, 8), (15.4, 1.6, 8)], .9, brass)
    g.rope([(11.4, 6, 12), (11.4, 11, 12), (10.4, 13.4, 10.6), (8.8, 14.6, 8.4)], 1.4, brass)
    g.rope([(11, 9, 11.8), (9, 8, 9.4)], .9, brass)
    h = g.group((8.8, 14.6, 8.4), (-68, 18, 0))
    x, y, z = 8.8, 14.6, 8.4
    for i in range(8):                                                 # flower of brass
        q = h.group((x, y, z), (0, 45 * i, 0))
        q.group((x, y + .4, z + 1), (32, 0, 0)).cube((x - 1.9, y, z + .4), (3.8, 6.6, .7), bellg)
        q.group((x, y + 5.4, z + 4.6), (62, 0, 0)).cube((x - 2.6, y + 5, z + 4.3), (5.2, 2.6, .7), bellm)
    an = mat.plain(CORAL_R, level=.6)
    for i in range(6):                                                 # its new singer
        a = 60 * i
        h.group((x, y + 4, z), (22 * np.cos(np.radians(a)), 0, 22 * np.sin(np.radians(a)))).cube((x - .6 + np.cos(np.radians(a)), y + 2, z - .6 - np.sin(np.radians(a))), (1.2, 6.2, 1.2), an)
    h.cube((x - .6, y + 2, z - .6), (1.2, 7, 1.2), an)


@prop('mannequin', 'market', 'Manekin krawcowej', 'Dress form', sound='wool', shape=(4, 0, 4, 12, 24, 12))
def mannequin(p, v):
    g = p.group((8, 0, 8), (0, -8, -3))
    li = mat.linen(CANVAS, folds=0, weave=.5, contact=.25, edge=.6)
    for i in range(3):
        g.group((8, 0, 8), (0, 120 * i + 20, 0)).limb((8, 4, 8), (8, .5, 2.6), 1.4, dark1, grow=.4)
    g.cube((7.1, 3, 7.1), (1.8, 9, 1.8), dark1)
    g.cube((3.8, 10.6, 5), (8.4, 3, 6.4), li), g.cube((4.8, 13, 5.8), (6.4, 4, 4.8), li)              # hips, waist
    b = g.group((8, 17, 8), (-4, 0, 0))
    b.cube((3.9, 16.4, 5.2), (8.2, 6, 5.6), li), b.cube((4.4, 17.4, 4.3), (7.2, 3, 2), li), b.cube((3, 20.4, 6), (10, 2.6, 4.2), li)
    b.cube((6.5, 22, 6.6), (3, 2.8, 3), li), b.cube((6.2, 24.6, 6.3), (3.6, 1, 3.6), dark1), b.cube((7.4, 25.4, 7.5), (1.2, 1.2, 1.2), dark1)
    g.cyl((8, 11, 8), 4.9, 1.2, mat.wool(TEALP, folds=0))
    for i in range(8):                                                 # the latest fashion from the seabed
        q = g.group((8, 10, 8), (0, 45 * i, 0))
        q.cube((5.8, 2.4 + (i * 3 % 4), 3.4), (4.4, 8 - (i * 3 % 4), 0), mat.kelp((KELP, KELPB)[i % 2], ragged=2), rot=(13, 0, 0), pivot=(8, 10, 3.4), solid=False)
    pe = mat.rope('#e6e2d4', pitch=2)
    b.rope([(4, 22.8, 5.8), (6, 20.2, 3.9), (10, 20.2, 3.9), (12, 22.8, 5.8)], 1, pe)
    starfish(b.group((10, 18.6, 4.2), (-90, 0, 0)), (10, 18.6, 4.2), 1.8, star, thick=.7)


@prop('cafe_table', 'market', 'Stolik kawowy', 'Cafe table', shape=(1, 0, 1, 15, 12, 15))
def cafe_table(p, v):
    g = p.group((8, 0, 8), (2, 0, -3))
    p.cyl((8, .8, 8), 4, 1.6, iron0), g.post((8, 6, 8), 1, 10, iron0, cut=.4)

    def check(t):
        a, b = np.floor((t.pos[..., 0] + 1) / 3), np.floor((t.pos[..., 2] + 1) / 3)
        t.set((a + b) % 2 == 0, ramp=SLATE, add=.10)
    cl = mat.custom(CREAMP, fn=check, level=.6, edge=.5)
    g.cyl((8, 11.2, 8), 6.6, 1.2, cl, step=.06)
    for i in range(8):
        q = g.group((8, 11, 8), (0, 45 * i, 0))
        q.cube((5.3, 8.4 + (i * 3 % 4) * .4, 1.2), (5.4, 3 - (i * 3 % 4) * .4, .5), cl, rot=(6 + i % 3 * 3, 0, 0), pivot=(8, 11.4, 1.4))
    cr = mat.plain('#dcd6c6', level=.66)
    q = g.group((10.4, 12, 6), (0, 30, 0))
    q.post((10.4, 12.1, 6), 2, .6, cr), q.post((10.4, 13.2, 6), 1.3, 2, cr, cap=mat.plain('#5c4336'), cut=.4), q.cube((11.6, 12.8, 5.7), (1.2, 1.2, .6), cr)
    t = mat.tile('#cfd4c8', size=None, motif=['.#.\n###\n.#.'], ink='#55707a')
    o = g.group((5.6, 12, 9), (0, -36, 0))
    o.cube((3.8, 11.8, 7.2), (3.6, 3.6, 3.6), t), o.cube((4.4, 15.2, 7.8), (2.4, .9, 2.4), cr), o.cube((5.2, 16, 8.6), (.9, .9, .9), cr)
    o.limb((9.4, 15, 9), (7.2, 13, 9), 1, cr), o.cube((2.4, 12.8, 8.6), (1.4, 2, .8), cr)
    p.group((8, 12, 8), (0, 0, 0)).box((6, 12.2, 4.4), (1.6, .9, 1.2), mat.paper('#d8bf92'), rot=(0, 20, -3))
    mussels(p, [(5.6, 1.6, 5.8), (4.8, .6, 7.4), (6.8, 1.4, 4.8)], p.rng, .9)


@prop('pot_plant', 'market', 'Roślina w donicy', 'Potted plant', sound='stone', shape=(3, 0, 3, 13, 9, 13), variants=3)
def pot_plant(p, v):
    t = mat.plain(brown(('#b0705a', '#7f938c', '#b8a284')[v]), gloss=0)
    p.cyl((8, 3, 8), 4, 6, t), p.cyl((8, 6.8, 8), 4.9, 2, t), p.box((8, 7.7, 8), (6.8, .7, 6.8), mat.mud('#5d4c40'))
    if v == 0:                                                       # sea holly
        m = mat.kelp(ramp('#7f9a94', dark=.24, light=.18), wet=0)
        leaf_ring(p, (8, 7.8, 8), 6, 6, 4, m, 30, 1)
        fl = mat.plain(ramp('#8f9cbc', dark=.24, light=.18))
        for x, z, h, a in ((8, 8, 9, 10), (4.6, 9.6, 6, 40), (11.4, 7, 7, 70)):
            p.limb((x, 7.6 + h, z), (8 + (x - 8) * .2, 7.6, 8), .9, m)
            q = p.group((x, 7.6 + h, z), (6, a, (8 - x) * 3))
            q.post((x, 9.4 + h, z), 1.5, 3.4, fl, cut=.5)
            q.card((x - 3.5, 7.8 + h, z - 3.5), """
                ...#...
                .#.#.#.
                ..###..
                #######
                ..###..
                .#.#.#.
                ...#...
            """, {}, m, face='up')
    elif v == 1:                                                     # lemon tree
        lf = mat.moss('#7f9150', size=2.2, detail=.7, contact=.4, ao=.6)
        p.cube((7.2, 7, 7.2), (1.6, 8, 1.6), dark1, rot=(0, 0, 4))
        p.box((8.4, 18, 8), (9, 6.4, 8), lf, rot=(0, 12, 0)), p.box((8, 18.6, 8.2), (6.4, 9.6, 6.4), lf, rot=(0, 40, 6)), p.box((8.4, 17.2, 8), (7, 4.6, 11), lf, rot=(4, 0, 0))
        y = mat.shell('#e0c768', gloss=.6, level=.62)
        for x, yy, z in ((4, 15.2, 3.6), (11.8, 16.4, 2.8), (13.2, 19.6, 7), (6.6, 20.4, 3.6)):
            p.box((x, yy, z), (2.2, 2.8, 2.2), y, rot=(8, 30, 10))
    else:                                                            # snake plant and a snail, both in no hurry
        m = mat.kelp('#7b8f58', wet=0, rib=False)

        def rim(t):
            t.set((t.u == 0) | (t.u == t.w - 1), ramp=ramp('#c3b878'), add=.06)
            t.add((t.v % 5 < 2) & (t.u > 0) & (t.u < t.w - 1), -.16)
            t.cut((t.v == 0) & (np.abs(t.u - (t.w - 1) / 2) > .6))
        for i in range(8):
            a = 45 * i + 8
            h = (13, 8, 11, 9, 14, 7, 12, 9)[i]
            p.group((8, 7.6, 8), (0, a, 0)).cube((6.5, 7.6, 6.4 - i % 3 * .6), (3, h, 0), m, rot=((9, 16, 5, 20)[i % 4], 0, 0), pivot=(8, 7.6, 7), solid=False).paint('all', rim)
        s = mat.shell(SHELLC, gloss=.4)
        q = p.group((8, 8, 8), (0, 28, 0))
        bd = mat.plain('#b7a88e')
        q.cube((6.9, 7.8, 1.4), (1.8, 1.1, 5.4), bd), q.post((7.8, 10.2, 5), 1.9, 2, s, axis='x', cut=.8), q.box((7.8, 10.2, 5), (2.7, 1.8, 1.8), brassg)
        for d in (-.6, .5):
            q.cube((7.6 + d, 8.6, 1.5), (.5, 1.7, .5), bd)


if __name__ == '__main__':
    main(sys.argv[1:])
