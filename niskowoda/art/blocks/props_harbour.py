"""Harbour props: what is left on the quay when the sea walks out in the middle of a working day."""
import sys
from props_palette import *                                            # noqa: F401,F403


@prop('bollard', 'harbour', 'Poler', 'Bollard', sound='metal', shape=(3, 0, 3, 13, 14, 13), variants=2)
def bollard(p, v):
    m = mat.iron(IRON, patina=RUST, patina_share=.16, hammered=.4)
    p.cyl((8, 1, 8), 6.5, 2, m)
    p.cyl((8, 2.6, 8), 5, 1.4, m, twist=22.5)
    p.cyl((8, 7, 8), 3.6, 9, m)
    p.cyl((8, 12, 8), 5, 2.6, m)
    p.box((8, 13.6, 8), (6, 1.4, 6), m)
    if v == 0:                                                       # two turns of rope, the end dropped on the stones
        for y, r, a in ((5, 5.0, (4, 0, 3)), (7.2, 4.9, (-3, 10, -4))):
            p.group((8, y, 8), a).cyl((8, y, 8), r, 2, rope)
        p.rope([(12, 7, 6), (13.6, 4.5, 4.6), (14.4, 1, 3), (11, .9, .6), (6, .9, 1.2)], 1.7, rope)
        p.rope([(6, .9, 1.2), (4, .8, -.6)], 1.3, mat.rope(ROPE, ragged=0))
    else:                                                            # someone knitted it a hat for the winter
        w = mat.wool('#4f7f7d', folds=0, weave=1.4, stripes=CREAMP, stripe_every=3)
        p.cyl((8, 12.4, 8), 5.5, 2.4, mat.wool(CREAMP, folds=0, weave=1.2), twist=22.5)
        g = p.group((8, 13, 8), (6, 0, -7))
        g.cyl((8, 15, 8), 4.8, 3.6, w)
        g.cyl((8, 17.4, 8), 3.3, 2, w, twist=22.5)
        g.group((8, 19, 8), (0, 30, 0)).round_((8, 19.6, 8), 1.7, mat.fur(CREAMP, clump=(2, 2)))
        p.rope([(4.4, 11.6, 5), (3.4, 9, 4), (3.6, 6.4, 3.8)], .9, rope1)
        p.box((3.6, 5.8, 3.7), (1.8, 2, 1.8), mat.fur(CREAMP, clump=(2, 2)), rot=(10, 20, 0))


FISH_ST = '''
    ...####...
    .########k
    ##o#######
    .########k
    ...####...
'''
BELL_ST = '''
    ...##...
    ..####..
    ..####..
    .######.
    ........
    ...##...
'''
INK = '#4d5a66'


def _stencil(c, face, art, flip=False, at='center'):
    c.art(face, art, {'#': (ramp(INK), '+0'), 'k': (ramp(INK), '+0'), 'x': (REDP, '+0')}, at=at, flip=flip)


@prop('crate_oranges', 'harbour', 'Skrzynka pomarańczy', 'Crate of oranges', shape=(1, 0, 2, 15, 11, 14))
def crate_oranges(p, v):
    g = p.group((8, 0, 8), (0, 4, 0))
    crate(g, (1, 0, 2), (14, 7, 12))
    m = mat.shell(ORANGE, gloss=.5, level=.62)

    def pores(t):
        t.add((t.rnd(t.u, t.v, salt=4) < .10) & (t.border > 0), -1.0 / len(ORANGE))
    g.cube((2.2, 4, 3.2), (11.6, 2, 9.6), mat.plain(ORANGE.tweak(dl=-.10, dc=.85)))
    for i, (x, y, z, a) in enumerate(((4.4, 7, 5.4, 10), (11.4, 7, 5.6, 62), (4.8, 7.2, 10.6, 50), (11, 7.2, 10.8, 20), (7.9, 9.2, 8, 35))):
        q = g.group((x, y, z), (a * .3, a, a * .2))
        for b in q.round_((x, y, z), 2.5, m):
            b.paint('all', pores)
        if i in (1, 4):
            q.box((x, y + 2.5, z), (1, .6, 1), mat.plain('#5f6a3a'))
    leaf = mat.kelp('#7c9448', rib=True)
    g.cube((8, 11.8, 5.4), (3, 0, 5), leaf, rot=(24, 30, 10), solid=False)
    g.cube((5, 9.6, 3.4), (3, 0, 4), leaf, rot=(-16, 60, -18), solid=False)
    r = p.group((2.6, 2.2, -.4), (0, 25, 20))                          # one tried to leave
    for b in r.round_((2.6, 2.2, -.4), 2.2, m):
        b.paint('all', pores)


@prop('crate_bells', 'harbour', 'Skrzynka dzwonków', 'Crate of bells', shape=(1, 0, 2, 15, 12, 14))
def crate_bells(p, v):
    g = p.group((8, 0, 8), (0, -6, 0))
    c = crate(g, (1, 0, 2), (14, 7.4, 12), oak, oak1, gap=.6)
    straw = mat.fur('#d0b676', clump=(2, 5), density=.7)
    g.cube((2, 4, 3), (12, 2.8, 10), straw)
    sc = mat.fur('#d0b676', clump=(2, 5), ragged=3, flow='-y')
    g.cube((2.4, 4.4, 1.7), (5, 4, 0), sc, rot=(-14, 0, 4), solid=False)
    g.cube((8.6, 3.6, 1.6), (4, 4.6, 0), sc, rot=(-10, 0, -5), solid=False)
    for x, y, z, w, r, m in ((5, 7, 6, 6, (-8, 0, 16), brass), (11, 7, 10, 6, (10, 30, -12), brassg), (11.2, 6.8, 4.6, 4.4, (-30, 0, -10), copper), (4.4, 6.8, 11.2, 4.4, (24, 20, 10), copper)):
        bell(g.group((x, y, z), r), (x, y, z), w, m, clapper=False)
    l = g.group((12.8, 3, 1), (0, 0, -8))                              # a label on a string: do not ring
    l.cube((10.6, .8, .9), (4.4, 5, .5), paper).art('north', """
        x..x
        .xx.
        .xx.
        x..x
    """, {'x': (REDP, '+0')}, at=(0, 1))
    l.rope([(12.8, 5.6, 1.2), (12.6, 7.8, 1.6)], .5, rope1)


@prop('crate_fish', 'harbour', 'Skrzynka ryb na lodzie', 'Fish on ice', shape=(0, 0, 2, 16, 8, 14))
def crate_fish(p, v):
    g = p.group((8, 0, 8), (0, -3, 0))
    crate(g, (.5, 0, 2), (15, 6, 12), teal, teal1, rows_=2, gap=.8)
    ice = mat.stone(ramp('#cfdcdc', dark=.2, light=.1), size=3, cracks=0, level=.62)
    g.cube((1.6, 2, 3), (12.8, 3.6, 10), ice)
    for x, y, z, s, r in ((3, 5.6, 4.6, 3, (10, 30, 14)), (12.6, 5.7, 11, 3.4, (20, 50, -10)), (12.4, 5.4, 4.2, 2.6, (0, 20, 30)), (3.4, 5.8, 11.2, 2.6, (30, 10, 0)), (8, 5.6, 8, 3, (12, 40, 8))):
        g.box((x, y, z), (s, s, s), ice, rot=r)
    f = mat.scales(SILVER, size=(3, 2), detail=.6)
    g.fish((5.2, 7, 7), 13, f, belly=gull_, yaw=16, roll=82, pitch=4)
    g.fish((10, 7.4, 8.4), 13, mat.scales(HERR, size=(3, 2), detail=.6), belly=gull_, yaw=-12, roll=-78, pitch=-3)
    pk = mat.scales(ramp('#b98a7c'), size=(3, 2), detail=.6)
    g.fish((13.2, 7.6, 12), 9, pk, belly=gull_, yaw=200, pitch=-38, roll=10)      # the one that dived back in
    lemon = mat.shell('#d9bf5c', gloss=.6)
    g.box((7.4, 8.2, 3.6), (3, 2, 3), lemon, rot=(8, 30, 14))


@prop('crate', 'harbour', 'Skrzynia', 'Crate', shape=(1, 0, 1, 15, 14, 15), variants=3)
def crate_(p, v):
    m, k = ((pale, pale1), (oak, oak1), (grey, grey1))[v]
    g = p.group((8, 0, 8), (0, (3, 0, -5)[v], 0))
    if v == 1:                                                       # a small one stands on a wide one
        a = g.cube((1.5, .4, 1.5), (13, 7, 13), m)
        _stencil(a, 'north', FISH_ST, at=(2, 1))
        for x in (1, 13):
            for z in (1, 13):
                g.cube((x, 0, z), (2, 8, 2), k)
        g.cube((.8, 7.6, .8), (14.4, 1, 14.4), m)
        h = g.group((7, 8, 8), (0, 20, 0))
        b = h.cube((2.6, 8.6, 4), (10, 6, 7.4), teal)
        b.art('north', BELL_ST, {'#': (CREAMP, '+0')}, at=(1, 0))
        for x in (2.2, 11.2):
            h.cube((x, 8.6, 3.5), (1.8, 6.2, 1.6), teal1)
            h.cube((x, 8.6, 10.4), (1.8, 6.2, 1.6), teal1)
        h.cube((2, 14.6, 3.2), (11.4, .9, 9), teal)
        for x in (4.6, 9.8):
            h.rope([(x, 14.6, 2.6), (x + .4, 16.4, 5), (x + .4, 16.4, 9), (x, 14.6, 12.6)], .9, rope1)
        return
    if v == 0:
        g.cube((2, .2, 2), (12, 12.6, 12), m)
        for x in (1, 12.5):
            for z in (1, 12.5):
                g.cube((x, 0, z), (2.5, 13, 2.5), k)
        for y in (0, 10.4):
            g.cube((3.5, y, 1.3), (9, 2.6, 1.2), k), g.cube((3.5, y, 13.5), (9, 2.6, 1.2), k)
            g.cube((1.3, y, 3.5), (1.2, 2.6, 9), k), g.cube((13.5, y, 3.5), (1.2, 2.6, 9), k)
        g.limb((12.2, 10.2, 1.9), (3.8, 2.8, 1.9), (2.2, .8), k)
        g.limb((14.1, 10.2, 12.2), (14.1, 2.8, 3.8), (.8, 2.2), k)
        g.cube((.7, 13, .7), (14.6, 1, 14.6), m)
        g.cube((4, 13.8, .5), (2.4, .7, 15), k), g.cube((10, 13.8, .4), (2.4, .7, 15.2), k)
        return
    top = 11.6                                                       # slats, darkness, and somebody in there
    for x in (1, 12.5):
        for z in (1, 12.5):
            g.cube((x, 0, z), (2.5, top, 2.5), k)
    for y, h in ((.2, 3), (4, 2.4), (8.8, 2.6)):
        g.cube((3.2, y, 1.7), (9.6, h, 1), m), g.cube((3.2, y, 13.3), (9.6, h, 1), m)
        g.cube((1.7, y, 3.2), (1, h, 9.6), m), g.cube((13.3, y, 3.2), (1, h, 9.6), m)
    g.cube((3, .3, 3), (10, 10.6, 10), mat.plain(['#201f2a', '#2a2836', '#343242'], detail=0)).art('north', """
        oo...oo
        ok...ok
    """, {'o': '#e8dfc0', 'k': '#2a2830'}, at=('center', 2))
    h = g.group((1, 11.6, 8), (0, 5, 9))
    h.cube((.8, 11.6, .8), (14.4, 1, 14.4), m)
    h.cube((3.6, 12.4, .6), (2.4, .7, 14.8), k), h.cube((10, 12.4, .5), (2.4, .7, 15), k)


@prop('crate_cat', 'harbour', 'Kot na skrzyni', 'Cat asleep on a crate', shape=(1, 0, 1, 15, 9, 15), sound='wood')
def crate_cat(p, v):
    g = p.group((8, 0, 8), (0, -4, 0))
    g.cube((2, 0, 2), (12, 8, 12), oak)
    for x in (1, 12.5):
        for z in (1, 12.5):
            g.cube((x, 0, z), (2.5, 8.4, 2.5), oak1)
    for y in (0, 6):
        g.cube((3.5, y, 1.3), (9, 2.4, 1), oak1), g.cube((3.5, y, 13.7), (9, 2.4, 1), oak1)
        g.cube((1.3, y, 3.5), (1, 2.4, 9), oak1), g.cube((13.7, y, 3.5), (1, 2.4, 9), oak1)
    g.cube((1.8, 8.3, 2.2), (12.6, .8, 11.4), mat.wool('#66788a', folds=0, stripes=CREAMP, stripe_every=6, flow='x', ragged=0), rot=(0, 7, 0))
    F = ramp('#bb8354', dark=.26, light=.15)
    fur = mat.fur(F, clump=(3, 4), density=.4)
    y = 9
    def tabby(t):
        s = (np.floor((t.pos[..., 0] * .9 + t.pos[..., 2] * .35)) % 4 < 1)
        t.add(s & (t.v < max(t.h - 1, 1) if t.side else s), -.26)
    for b in g.soft((3.2, y, 5), (9.6, 4.6, 7.6), fur, r=1, axes='y') + [g.cube((4.4, y + .8, 4.2), (7, 3.2, 9.2), fur)]:
        b.paint('sides up', tabby)
    cream = mat.fur(CREAMP, clump=(2, 3), density=.3, level=.62)
    h = g.group((5, y + 2, 4.4), (0, 16, 5))
    hd = h.cube((2, y, 1.4), (6, 4.4, 5), fur)
    hd.art('north', '''
        ......
        ......
        kk..kk
        ..nn..
    ''', {'k': '#54342a', 'n': '#c98a80'}, at=(0, 0))
    h.cube((3, y, .7), (4, 1.8, 1.4), cream).art('north', '.nn.', {'n': '#b9746c'}, at=(0, 0))
    for x, a in ((2, 8), (5.8, -8)):
        h.cube((x, y + 4, 3.4), (2.2, 2.2, 1), fur, rot=(-8, 0, a))
    g.cube((8.6, y, 2.6), (3.4, 1.7, 3), cream, rot=(0, -20, 0))
    t = [(12.6, y + 1, 10), (13, y + 1, 6), (11.4, y + .9, 3.2), (8.6, y + .9, 2.2)]
    g.rope(t, 1.9, fur, grow=.5)
    g.limb((8.8, y + .9, 2.2), (6.8, y + .9, 2.4), 1.8, cream, grow=.3)


def _barrel(g, c, m, r=6.2, h=15, axis='y', cap=None, hoop=iron):
    """Bulging barrel: belly, two narrower ends, two real hoops; the end hoops are paint."""
    k = 'xyz'.index(axis)
    def at(d):
        q = list(c)
        q[k] += d
        return q
    g.cyl(at(0), r, h * .46, m, axis=axis, step=.06)
    ends = g.cyl(at(0), r - .7, h, m, axis=axis, cap=cap)
    for d in (-h * .27, h * .27):
        g.cyl(at(d), r + .1, 1.3, hoop, axis=axis, step=.06)
    n = max(int(round(h)), 1)
    for b in ends:
        def rim(t):
            a, _, end = t.grain(axis)
            if not end:
                t.set((a < 1) | (a >= n - 1), ramp=IRON, add=-.08)
        b.paint('all', rim)


@prop('barrel', 'harbour', 'Beczka', 'Barrel', shape=(1.5, 0, 1.5, 14.5, 15, 14.5), variants=2)
def barrel_(p, v):
    r = (OAK, GREY)[v]
    m = mat.wood(r, plank=3, knots=.08)
    _barrel(p, (8, 7.5, 8), m, cap=lid(r.tweak(dl=.03), 3, 'x', cross=(1.5, None)[v]), hoop=(iron, ironr)[v])
    if v == 0:
        p.post((11, 15.2, 5), 1, 1.4, dark1, cut=.5)
        p.cube((2.6, 14.9, 8.6), (4, .8, 3), moss, rot=(0, 22, 0))
        p.cube((2.2, 13.4, 9), (1, 2, 2), moss, rot=(0, 22, 0))
    else:                                                            # brine and herring, tails up
        p.box((8, 15.0, 8), (8, .5, 8), mat.plain('#5a7470', gloss=0), rot=(0, 22.5, 0))
        for i, (x, z, a, b) in enumerate(((5.8, 6, 14, 20), (10.4, 5.8, -12, 70), (8.4, 9.4, 4, 130), (5.4, 10.8, 18, 200), (11, 10.4, -20, 300))):
            q = p.group((x, 15, z), (a, b, a * .6))
            s = (herr, silver)[i % 2]
            q.cube((x - 1, 14, z - 1.5), (2, 4 + i % 3 * .7, 3), s, faces={'north': gull_})
            q.card((x, 17.6 + i % 3 * .7, z - 2.5), """
                #...#
                ##.##
                .###.
            """, {}, s, face='east')


@prop('barrel_lying', 'harbour', 'Beczka z kranikiem', 'Tapped barrel', shape=(1, 0, 0, 15, 14, 16))
def barrel_lying(p, v):
    m = mat.wood(OAK, plank=3, knots=.08)
    g = p.group((8, 7, 8), (0, 0, 9))
    _barrel(g, (8, 7.7, 8), m, axis='z', cap=lid(OAK.tweak(dl=.03), 3, 'x', cross=7.8), h=15.4)
    for z in (3, 11.4):
        for s in (-1, 1):
            p.group((8 + s * 4.6, 0, z), (0, 0, s * -24)).cube((8 + s * 4.6 - 1.6, -.2, z), (3.4, 3.8, 2), dark1)
        p.cube((1.6, 0, z + .2), (12.8, 1.2, 1.6), dark1)
    p.cube((7.2, 4, -1.6), (1.6, 1.6, 2.4), brass)
    p.cube((7.4, 2.9, -1.6), (1.2, 1.4, 1.2), brass)
    p.cube((6.2, 5.8, -1.1), (3.6, .8, .8), brass, rot=(0, 0, 14))
    p.cube((7.6, 1.9, -1.3), (.6, 1, .6), mat.plain('#9cc0b6'), solid=False)                 # one drop, forever
    t = mat.iron(TIN, hammered=.5)
    p.post((8, 1.2, -1.2), 2, 2.3, t, cap=mat.plain('#6f9a90'))
    p.cube((9.8, .7, -1.5), (1.4, 1.4, .7), t)


@prop('barrel_broken', 'harbour', 'Rozbita beczka', 'Broken barrel', shape=(2, 0, 2, 14, 9, 14))
def barrel_broken(p, v):
    m = mat.wood(GREY, plank=3, knots=.1)
    r = 6
    w = 2 * r * np.tan(np.pi / 8)
    hs = (4, 9, 12, 13.5, 11, 12.6, 7, 3)
    for i, h in enumerate(hs):
        q = p.group((8, 0, 8), (0, 45 * i + 180, 0)).group((8, 0, 8 + r), (5 if i % 3 else 9, 0, (2, -3, 0)[i % 3]))
        c = q.cube((8 - w / 2, 0, 8 + r - 1.2), (w, h, 1.2), m)
        c.paint('ns', _splinter)
    p.group((8, 3, 8), (3, 0, -2)).ring((8, 2.8, 8), 6.6, 1.3, .7, ironr)
    g = p.group((8, 8, 8), (15, 0, 11))                                # the upper hoop hangs from the last three staves
    g.ring((8, 7.4, 8), 6.9, 1.2, .6, ironr, skip=(6,))
    p.cube((2.6, .2, 2.6), (10.8, .7, 10.8), dark, rot=(0, 22, 0))
    p.cube((-1, 0, 1), (12, 1, 3.4), m, rot=(0, 28, 3))
    sh = mat.shell('#a3604c', freckles=CREAMP, gloss=.6)                # tenant
    p.box((8, 2.8, 5.4), (6, 2.6, 4), sh, rot=(-6, 10, 0))
    for x in (6.6, 9.2):
        p.cube((x, 4, 3.2), (.7, 2, .7), sh)
        p.cube((x - .4, 5.6, 2.8), (1.5, 1.5, 1.4), gull_).art('north', '.k', {'k': eye_}, at=(0, 0))
    p.box((4.4, 2.2, 2.4), (2.6, 2.2, 3), sh, rot=(0, -25, 10))


def _splinter(t):
    """Broken upper end."""
    d = np.floor(t.rnd(t.u // 1, salt=3) * 3.2)
    t.cut((t.v < d) & (t.h > 5))


def net_cut(r, step=4, sag=True, **kw):
    """Square mesh that hangs: every second knot sits one texel lower, so the lines read as thread, not as checkers."""
    def fn(t):
        v = t.v + (np.array([0, 1, 1, 0])[t.u % 4] if sag else 0)
        x, y = t.u % step == 0, v % step == 0
        t.cut(~(x | y))
        t.add(x & y, -1.3 * t.mat.st)
    return mat.custom(r, fn=fn, **{'level': .56, 'edge': 0, 'contact': 0, **kw})


NET = ramp('#8d9a80', dark=.22, light=.16)
net = net_cut(NET, 3, False)


@prop('lobster_pot', 'harbour', 'Kosz na homary', 'Lobster pot', shape=(0, 0, 2, 16, 9, 14), variants=2)
def lobster_pot(p, v):
    g = p.group((8, 0, 8), (0, (5, -7)[v], 0))
    for z in (2.6, 11.6):
        g.cube((.4, 0, z), (15.2, 1.2, 1.8), grey1)
    g.cube((1, .1, 4), (14, .8, 8), mat.wood(GREY, plank=3))
    r = 5.6
    w = 2 * r * np.tan(np.pi / 8)
    for x in (.8, 7.2, 13.6):                                         # bent hazel hoops
        for i in (0, 4, 5, 6, 7):
            g.group((8, 3, 8), (45 * i, 0, 0)).cube((x, 3 - w / 2 - .2, 8 + r - 1.3), (1.6, w + .4, 1.3), oak1)
    for i in (0, 4, 5, 6, 7):                                        # netting between them
        g.group((8, 3, 8), (45 * i, 0, 0)).cube((1.6, 3 - w / 2, 8 + r - .5), (12.8, w, 0), net, solid=False)

    def funnel(t):
        t.cut((np.hypot(t.u - 4.5, t.v - 4.5) < 2.4) | (np.abs(t.u - 4.5) + (3.2 - t.v) > 5.6))
    e = mat.custom(NET, fn=lambda t: (t.cut(~((t.u % 3 == 0) | (t.v % 3 == 1))), funnel(t)), level=.5)
    for x in (1.4, 14.6):
        g.cube((x, 1, 3), (0, 8, 10), e, solid=False)
    g.post((8, 9.4, 8), 1.4, 5, mat.plain('#c08c56'), axis='z', cut=.6)
    if v == 0:                                                       # the lobster checks whether the sea is back
        s = mat.shell('#9a5a4a', freckles='#cf9a74', gloss=.7)
        g.cube((5, 1, 6), (7, 2.6, 4), s)
        a = g.group((2, 5, 6), (0, 10, 12))
        a.limb((-1.4, 8.4, 6.4), (4, 3, 7), 1.5, s)
        a.cube((-4.2, 7.6, 5), (4, 3.6, 2.4), s, rot=(0, 0, 24))
        a.cube((-5, 11.2, 5.1), (3.6, 1.6, 2), s, rot=(0, 0, -14))
        a.cube((-1.8, 10.4, 5.1), (1.6, 2.4, 2), s, rot=(0, 0, 24))
    else:                                                            # catch of the day
        b = mat.leather('#6d5548', stitch=None)
        g.cube((6.6, 1, 5.8), (4, 6.4, 4), b, rot=(0, 0, -7))
        g.cube((2.8, 1, 6), (6, 2.8, 3.8), b)
        g.cube((6.2, 7, 5.5), (4.8, 1.2, 4.6), mat.leather('#93795f'), rot=(0, 0, -7))
        g.rope([(14.4, 8, 4), (16, 4, 1.6), (13, .8, .4), (8, .7, -.2)], 1.2, rope)


@prop('net_rack', 'harbour', 'Suszarnia sieci', 'Drying nets', shape=(0, 0, 6, 16, 22, 10))
def net_rack(p, v):
    for x, a in ((0, 2), (14, -2)):
        p.cube((x, 0, 7), (2, 22, 2), grey1, rot=(a, 0, 0))
        p.cube((x + .2, 0, 3.4), (1.6, 1.6, 9.2), grey1)
    p.cube((-.6, 20, 7.2), (17.2, 1.6, 1.6), grey1, rot=(0, 0, 1.5))
    a, b = net_cut(NET, 4), net_cut(NET.tweak(dl=-.10, dh=20), 4)
    p.cube((1.5, 6.6, 6.4), (13, 14, 0), a, rot=(8, 0, 1), pivot=(8, 20.6, 6.6), solid=False)
    p.cube((3.5, 9.6, 9.6), (11, 11, 0), b, rot=(-13, 4, -2), pivot=(8, 20.6, 9.4), solid=False)
    fold = mat.cloth(NET, folds=1, weave=.8)                           # where it is bunched up over the bar
    p.cube((3, 18.6, 6.2), (8, 3.4, 3.8), fold, rot=(0, 0, 2))
    p.cube((8, 16.6, 5.8), (4, 4, 1.4), fold, rot=(6, 0, 5))
    fl = mat.plain('#c08c56')
    for i, (x, y) in enumerate(((2.8, 7.2), (6, 6), (9.6, 5.8), (13, 6.8))):
        p.group((x, y, 4.6), (0, 0, i * 15 - 22)).post((x, y, 4.7), 1.3, 2.6, fl, axis='x', cut=.6)
    gl = mat.plain(SEAGLASS, level=.6, gloss=1.0)
    p.group((3.8, 15, 5), (0, 0, 12)).round_((3.8, 15.4, 4.4), 1.9, gl)
    p.rope([(3.8, 20.6, 6.4), (3.8, 17, 4.6)], .7, rope1)
    s = p.group((11, 12.6, 5), (0, 0, 14))                               # a starfish that did not let go
    for i in range(5):
        s.group((11, 12.6, 5), (0, 0, 72 * i)).cube((10.2, 12.4, 4.4), (1.6, 3.4, 1), star)


@prop('fish_rack', 'harbour', 'Śledzie na sznurku', 'Herring on a line', shape=(0, 0, 5, 16, 20, 11))
def fish_rack(p, v):
    for x in (0, 14):
        for a in (-15, 15):
            p.cube((x + .2, 0, 7.2), (1.6, 21, 1.6), pale1, rot=(a, 0, 0), pivot=(x + 1, 18.6, 8))
    p.cube((-.8, 18, 7.4), (17.6, 1.2, 1.2), pale1, rot=(0, 0, -1))
    p.cube((1, 6, 4.2), (14, 1, 1), pale1), p.cube((1, 5.6, 10.8), (14, 1, 1), pale1)
    f = [(2.9, 9, HERR, 6), (6.1, 10, SILVER, -5), (9.3, 8.4, HERR, 3), (12.6, 9.6, SILVER, -8)]
    for i, (x, L, r, a) in enumerate(f):
        m = mat.scales(r, size=(3, 2), detail=.6)
        g = p.group((x, 18, 8), (0, a * 3, a))
        g.limb((x, 18.6, 8), (x, 16.8, 8), .5, rope1, grow=0)
        g.cube((x - .5, 15.8, 6.6), (1, 1.2, 2.8), m)
        g.cube((x - .9, 17 - L, 6.3), (1.8, L - 1.2, 3.4), m, faces={'north': gull_})
        g.cube((x - .7, 15 - L, 6.6), (1.4, 2.4, 2.9), m, faces={'north': gull_}).art('ew', 'k', {'k': eye_}, at=('center', 1))
        g.card((x, 16.6, 5.5), '''
            #...#
            ##.##
            .###.
        ''', {}, m, face='east')
    g = p.group((8, 6.6, 4.6), (0, 20, 0))                            # the neighbour's knife
    del g


@prop('rope_coil', 'harbour', 'Zwój liny', 'Coil of rope', sound='wool', shape=(1, 0, 1, 15, 5, 15), solid=False, variants=2)
def rope_coil(p, v):
    m = mat.rope(ROPE, pitch=4, detail=.75)
    if v == 0:
        for i, (y, r, t) in enumerate(((1, 6.6, 0), (3, 5.9, 22.5))):
            p.group((8, y, 8), ((0, 3)[i], 0, (0, -3)[i])).ring((8, y, 8), r, 2, 2.4, m, twist=t)
        p.rope([(12.4, 3.8, 7), (14.6, 2.4, 5.4), (15, .9, 3), (12.4, .9, .4)], 1.7, m)
        p.cube((9.8, .2, -1.4), (3, 1.4, 2), mat.fur(ROPE, clump=(1, 3)), rot=(0, -35, 0))
        p.box((8, .3, 8), (8, .5, 8), mat.plain('#5a5048'))
    else:
        for i, (c, r, y, a) in enumerate((((8.6, 8.4), 6.4, .9, 0), ((7.4, 7.6), 4.6, 2.4, 14))):
            p.group((c[0], y, c[1]), ((0, 5)[i], 0, (0, 4)[i])).ring((c[0], y, c[1]), r, 1.8, 2, m, twist=a)
        p.rope([(2.6, 1.2, 5), (0, .8, 2.6), (1.6, .8, -.4), (5, .8, 0)], 1.6, m)
        p.cube((3.6, 3.4, 5.6), (9, 1.4, 1.6), oak1, rot=(4, 22, 6))      # a cleat kept the end from running away
        p.cube((7, 1.4, 5.6), (2, 2.2, 1.6), oak1, rot=(0, 22, 0))


@prop('anchor_leaning', 'harbour', 'Stara kotwica', 'Old anchor', sound='metal', shape=(2, 0, 4, 14, 24, 14))
def anchor_leaning(p, v):
    m = mat.iron(IRON.tweak(dl=.03), patina=RUST, patina_share=.3, hammered=.7)
    g = p.group((8, 0, 9), (9, 0, 13))
    g.cube((6.6, 2, 7.6), (2.8, 23, 2.8), m)
    g.cube((6.1, 1, 7.2), (3.8, 4, 3.6), m)
    for s in (-1, 1):
        g.limb((8 + s * .5, 2.4, 9), (8 + s * 5.6, 3.6, 9), (2.8, 2.8), m, grow=.4)
        g.limb((8 + s * 5.2, 3.4, 9), (8 + s * 9.2, 9.6, 9), (2.4, 2.4), m, grow=.4)
        g.group((8 + s * 8, 8, 9), (0, 0, s * -32)).cube((8 + s * 8 - .8, 5.4, 5.8), (1.4, 6, 6.4), m)
    g.cube((-1.6, 20.2, 7.6), (19.2, 2.8, 2.8), mat.wood(DARK, plank=0, knots=.3), rot=(0, 5, 0))
    g.cube((4.6, 19.9, 7.2), (1.4, 3.4, 3.6), m), g.cube((10, 19.9, 7.2), (1.4, 3.4, 3.6), m)
    g.ring((8, 27.2, 9), 3.2, 1.3, 1.3, m, axis='z')
    p.rope([(6.4, 25.4, 5.6), (4, 20, 3.6), (3.4, 13, 4), (5.2, 7, 4.6), (3, 1, 3), (-1, .9, 2)], 1.5, rope)
    weed(g, (4.4, 20.4, 7.5), 9, kelp, 4, (4, 6))
    weed(g, (1.4, 20.4, 7.5), 6, kelpb, 3, (4, -8))
    barnacles(g.group((8, 5, 7), (-90, 0, 0)), [(7.2, 5, 7.6, 2.4), (9, 5.1, 6.2, 1.8)])


@prop('buoy_bell', 'harbour', 'Boja z dzwonem', 'Bell buoy', sound='metal', shape=(1, 0, 1, 15, 22, 15))
def buoy_bell(p, v):
    g = p.group((8, 0, 8), (-5, 0, -9))
    red = mat.iron(brown('#a05c4c', dark=.24, light=.16), patina=RUST, patina_share=.2, hammered=.3)
    cr = mat.iron(brown('#d3c8aa', dark=.28, light=.12), patina=RUST, patina_share=.16, hammered=.2, level=.55)
    g.cyl((8, 2.4, 8), 5.4, 4, ironr)
    g.cyl((8, 6, 8), 7.4, 4, red)
    g.cyl((8, 8.8, 8), 6.2, 2.2, cr)
    for a in range(4):
        g.group((8, 0, 8), (0, 90 * a + 45, 0)).limb((8, 25, 6.6), (8, 9, 1.8), 1.3, red)
    g.cube((5.6, 24.2, 5.6), (4.8, 1.4, 4.8), red)
    g.box((8, 27.2, 8), (3.6, 3.6, 3.6), cr, rot=(45, 0, 35))
    b = g.group((8, 24, 8), (3, 0, 9))                                  # the bell hangs true, the buoy does not
    b.limb((8, 24.6, 8), (8, 20, 8), 1, iron0)
    bell(b, (8, 12.8, 8), 7.4, brass)
    barnacles(g, [(12.2, 9.8, 5, 2.4), (4.4, 9.8, 12, 2)])
    weed(g, (3, 7.2, 1.4), 6, kelp, 4, (-8, 4))
    weed(g, (13.6, 6.6, 2), 5, kelpb, 3, (-10, -8))
    p.rope([(11, 1.4, 3.4), (14, .8, .6), (17, .8, 1.4)], 1.5, ironr)


@prop('oars', 'harbour', 'Wiosła', 'Oars', shape=(1, 0, 9, 15, 24, 16), place='against')
def oars(p, v):
    def oar(g, x, L, m, tip):
        g.cube((x - .8, 0, 13), (1.6, L - 9, 1.6), m)
        g.cube((x - 2, L - 10.4, 13.3), (4, 9, 1), m), g.cube((x - 1.5, L - 1.8, 13.35), (3, 1.8, .9), tip)
        g.cube((x - .5, L - 10, 13.05), (1, 8, 1.5), m)
        g.cube((x - 1.1, 8, 12.75), (2.2, 2.6, 2.1), mat.leather('#7a5a44'))
    oar(p.group((6, 0, 14), (4, 0, 14)), 6, 31, pale1, teal1)
    oar(p.group((9.6, 0, 13), (7, 0, -13)), 9.6, 30, oak1, cream1)
    g = p.group((8, 0, 13), (3, 0, -1))                                 # boat hook
    g.cube((7.6, 0, 14.4), (1.3, 25, 1.3), grey1)
    g.cube((7.4, 24.4, 14.2), (1.7, 3, 1.7), ironr)
    g.rope([(8.3, 27, 15), (10, 28.4, 15), (11.2, 27, 15), (11, 25.4, 15)], 1, ironr)
    for a, b in (((1, 8.4, 12), (15, 8.4, 11.6)),):
        p.rope([a, (8, 7.6, 11), b], 1.1, rope)
    p.ring((7.2, 2.5, 7.4), 3.4, 5, .9, mat.wood(GREY, plank=3), twist=10)
    p.box((7.2, 1.4, 7.4), (5, 1.4, 5), mat.plain('#6d9088'), rot=(0, 10, 0))          # bilge water, still in it


@prop('life_ring', 'harbour', 'Nadgryzione koło ratunkowe', 'Bitten life ring', sound='wool', shape=(1, 1, 12, 15, 15, 16), place='wall', solid=False)
def life_ring(p, v):
    g = p.group((8, 8, 14), (0, 0, 8))
    a, b = mat.plain(CREAMP, level=.62), mat.plain(TEALP, level=.5)
    r = 7.2
    w = 2 * r * np.tan(np.pi / 8)
    for i in range(8):
        if i == 3:                                                   # whoever did this was in a hurry
            continue
        q = g.group((8, 8, 14), (0, 0, 45 * i + 22.5))
        c = q.cube((8 - w / 2, 8 + r - 3.6, 12.6), (w, 3.6, 3), b if i in (1, 5, 7) else a)
        q.cube((8 - w / 2 + .5, 8 + r - 3, 12), (w - 1, 2.4, .8), b if i in (1, 5, 7) else a)
        if i in (2, 4):
            c.paint('all', _bite)
    for i in (0, 1, 3):
        q = g.group((8, 8, 14), (0, 0, 90 * i + 22.5))
        q.rope([(8, 15.4, 13.4), (12.6, 15.2, 13), (14.6, 12.6, 13.4)], .9, rope1)
    p.cube((7.2, 13.4, 13), (1.6, 1.6, 3), dark1, rot=(-12, 0, 0))
    g.box((12.6, 1.6, 14), (1.8, 1.4, 1.2), mat.paper('#c8a878'), rot=(20, 0, 30))


def _bite(t):
    """Cork shows where the paint is gone."""
    x = np.minimum(t.u, t.w - 1 - t.u)
    d = t.noise(2.2, salt=3) * 1.4 + 2.2
    far = np.abs(t.pos[..., 0] - 14) + np.abs(t.pos[..., 1] - 3.2)
    t.set(far < 4 + d * .7, ramp=mat.paper('#c39a68').r, add=-.05)
    del x


@prop('signpost', 'harbour', 'Drogowskaz', 'Signpost', shape=(6, 0, 6, 10, 24, 10))
def signpost(p, v):
    p.cube((6.8, 0, 6.8), (2.4, 27, 2.4), grey1, rot=(0, 0, 2))
    p.cube((6.2, 26.6, 6.2), (3.4, 1.2, 3.4), dark1, rot=(0, 8, 2))
    p.cube((5.8, 0, 5.8), (4.4, 1.6, 4.4), stone, rot=(0, 20, 0))
    ink = {'#': (brown('#4a4038', dark=.14), '+0'), 'w': (CREAMP, '+1')}

    def board(y, yaw, m, art, L=13, roll=0, back=False, at='center'):
        g = p.group((8, y, 8), (0, yaw, roll))
        x0 = 6.2 - (L - 5 if back else 0)
        c = g.cube((x0, y, 5.4), (L, 5, 1.3), m)
        g.box((6.2 + L if not back else x0, y + 2.5, 6.05), (3.5, 3.5, 1.25), m, rot=(0, 0, 45))
        c.art('north', art, ink, at=at)
        g.cube((7.4, y + 3.8, 5), (1, 1, .6), iron0)
    board(20.4, 8, teal1, """
        ...www..w
        .wwwwwwww
        .wwwwwwww
        ...www..w
    """, roll=-4, at=(1, 0))
    board(14, -28, cream1, """
        ...#...
        ..###..
        ..###..
        .#####.
        ...#...
    """, L=12, roll=3, back=True)
    g = p.group((8, 9, 5.4), (0, 12, -3))                                # "to the sea", and it points up
    c = g.cube((5, 3.6, 5), (6, 8, 1.2), pale1)
    g.box((8, 11.6, 5.6), (4.3, 4.3, 1.15), pale1, rot=(0, 0, 45))
    c.art('north', """
        .#..#.
        #.##.#
        ......
        .#..#.
        #.##.#
    """, ink, at=(0, 2))
    mussels(p, [(5.6, 1.4, 6.6), (6.4, 1.8, 5), (10, 1.4, 6)], p.rng, .9)


@prop('mooring_lamp', 'harbour', 'Latarenka na palu', 'Lamp on a pile', sound='wood', light=12, shape=(4, 0, 4, 12, 22, 12))
def mooring_lamp(p, v):
    d = mat.wood(DARK, plank=0, knots=.2)
    g = p.group((8, 0, 8), (0, 0, -4))
    g.cyl((8, 6.4, 8), 3, 12.8, d, cap=mat.wood(PALE, plank=0))
    g.cyl((8, 1.4, 8), 3.7, 2.8, mat.bark('#5a5348', moss=MOSS), twist=22.5)
    g.group((8, 9.4, 8), (4, 0, 3)).cyl((8, 9.4, 8), 3.6, 1.6, rope)
    g.group((8, 8, 8), (-3, 0, -3)).cyl((8, 7.8, 8), 3.5, 1.5, rope, twist=10)
    g.rope([(5, 7.6, 5.6), (4.4, 4.6, 5), (4.8, 2.4, 4.6)], 1.1, rope)
    h = p.group((8.8, 13, 8), (0, 12, 0))
    jar(h, (8.8, 12.6, 8), 5, 7.6)
    h.rope([(6.8, 21, 8), (6.8, 24, 8), (10.8, 24, 8), (10.8, 21, 8)], .7, iron0)
    mussels(g, [(5, 2.6, 6), (5.8, 1.6, 4.6), (10.4, 2.4, 5.2), (11.2, 1.2, 7), (4.6, 1, 7.6)], p.rng, .9)


@prop('gull_nest', 'harbour', 'Gniazdo mewy złodziejki', "Thieving gull's nest", sound='grass', shape=(1, 0, 1, 15, 5, 15), solid=False)
def gull_nest(p, v):
    tw = mat.fur('#a08a64', second=GREY, second_share=.35, clump=(2, 6), density=.8, flow='x')
    for i in range(8):
        q = p.group((8, 0, 8), (0, 45 * i + 10, 0))
        q.cube((4.6, .1 + (i % 2) * .4, 1.8), (6.8, 2.6 + (i * 5 % 3) * .5, 2.6), tw, rot=(-16, (i % 3 - 1) * 9, (i % 2 * 2 - 1) * 5))
    p.cyl((8, 1, 8), 4.8, 1.4, mat.fur('#cdbb90', clump=(2, 4), density=.5), twist=22.5)
    for (a, b, t) in (((-1, 2.6, 5), (8, 4, .8), .8), ((13, 3.2, 1.6), (16.4, 4.4, 9), .7), ((2, 3.4, 14.8), (11, 2.8, 16), .8)):
        p.limb(a, b, t, grey1)
    egg = mat.shell('#c3c2a4', freckles='#6b5c48', share=.3, gloss=.4, level=.62)
    for x, z, a in ((6, 7.6, 24), (9.6, 9, -40)):
        q = p.group((x, 3, z), (76, a, 0))
        q.box((x, 3, z), (2.4, 4, 3.4), egg), q.box((x, 2.9, z), (3.4, 3.2, 2.4), egg)
    s = p.group((10, 3, 5), (0, -24, -28))                               # the good silver
    t = mat.iron(TIN, hammered=0, shine=.6)
    s.cube((9.5, 2, 4.8), (1, 8, .6), t)
    s.cube((8.6, 9.6, 4.6), (2.8, 3.6, .9), t), s.cube((9.1, 9.2, 4.7), (1.8, 4.6, .7), t)
    p.box((5, 3.2, 11.2), (2, .7, 2), mat.plain('#7e98a6'), rot=(20, 30, 10))          # a button, in case
    p.cube((3.2, 3.8, 3.2), (5, 0, 3), mat.wool('#9c5f58', ragged=2, flow='x'), rot=(12, 40, 0), solid=False)


@prop('gull_post', 'harbour', 'Mewa na palu', 'Gull on a pile', shape=(4.5, 0, 4.5, 11.5, 14, 11.5))
def gull_post(p, v):
    d = mat.wood(GREY, plank=0, knots=.2)
    g = p.group((8, 0, 8), (0, 0, 3))
    g.cyl((8, 6.5, 8), 3.4, 13, d, cap=mat.wood(PALE, plank=0))
    g.cyl((8, 1.6, 8), 4, 3, mat.bark('#5a5348', moss=MOSS), twist=22.5)
    g.group((8, 10, 8), (3, 0, -5)).cyl((8, 10, 8), 4, 1.6, rope)
    g.cube((5, 12.8, 5.4), (3, .5, 2), mat.plain('#d9d4c4'), rot=(0, 30, 0))
    g.cube((5.4, 10.4, 4.5), (1, 2.6, .4), mat.plain('#d9d4c4'))
    _, h = gull(p, (7.6, 13.1, 8.4), yaw=-24, head=38)
    h.group((7.6, 22, 0), (0, 0, 12)).cube((5.6, 18.8, -1.6), (4, 1.6, 2.6), mat.shell('#c79a5e', gloss=.4))      # somebody's roll
    barnacles(g.group((8, 4, 4.4), (-90, 0, 0)), [(7, 4, 4.6, 2.2), (9.4, 4, 3.6, 1.6), (8.8, 4, 6.2, 1.4)])


if __name__ == '__main__':
    main(sys.argv[1:])
