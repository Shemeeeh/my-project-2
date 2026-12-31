"""Wreck: a brig that has been sinking politely for two hundred years and is a little embarrassed to be dry."""
import sys
from props_palette import *                                            # noqa: F401,F403
from props_harbour import net_cut                                       # noqa: F401

hull = mat.wood(DARK, plank=4, axis='z')
bz = mat.brass(metal_ramp('#7d6a48', dark=.28, light=.22), patina=VERD, patina_share=.3, contact=.4, hammered=.4)


@prop('ship_cannon', 'wreck', 'Armata z lokatorem', 'Cannon with a tenant', sound='metal', shape=(2, 0, 0, 14, 12, 16))
def ship_cannon(p, v):
    for x in (2.2, 11.8):                                               # stepped cheeks
        p.cube((x, 2, 3), (2, 5.4, 12), oak1), p.cube((x, 7, 3), (2, 2.6, 8), oak1), p.cube((x, 9, 3.4), (2, 1.2, 4), oak1)
    p.cube((3.6, 2.6, 4), (8.8, 1.8, 10.4), oak)
    for z in (4.6, 12.8):
        p.cube((.8, 1.2, z - .6), (14.4, 1.3, 1.3), oak1)
        for x in (1.2, 13.4):
            p.post((x + .7, 1.9, z), 1.9, 1.8, dark1, axis='x', cut=1)
    g = p.group((8, 9.6, 6.4), (4, 0, 0))
    m = mat.iron(IRON, hammered=.5, shine=.6, patina=RUST, patina_share=.12)
    g.cyl((8, 9.6, 11), 3.2, 6.4, m, axis='z'), g.cyl((8, 9.6, 4.6), 2.8, 7, m, axis='z'), g.cyl((8, 9.6, -1.4), 2.3, 6, m, axis='z')
    g.cyl((8, 9.6, 8), 3.5, 1.2, m, axis='z'), g.cyl((8, 9.6, 1.2), 3, 1, m, axis='z')
    g.cyl((8, 9.6, -5), 2.9, 1.8, m, axis='z', cap=mat.custom(m.r, fn=lambda t: t.set(np.hypot(t.pos[..., 0] - 8, t.pos[..., 1] - 9.4) < 1.9, ramp=ramp('#1c1f28'), add=-.1)))
    g.round_((8, 9.6, 15.2), 1.3, m), g.cube((3, 8.8, 7.4), (10, 1.6, 1.6), m)
    s = mat.shell('#b8735c', freckles='#d9a48a', gloss=.6)                 # the tenant: small, orange, has a lease
    o = g.group((8, 9.4, -6.2), (0, 0, 0))
    o.cube((6.6, 8.5, -7.2), (2.8, 2, 1.8), s)
    for d in (-1, 1):
        o.cube((8 + d * .8 - .5, 10.2, -7.4), (1, 1.1, 1), gull_).art('north', 'k', {'k': eye_}, at=(0, 0))
    o.rope([(7, 8.6, -6.6), (6, 6.4, -7.4), (6.4, 4.6, -6.4)], .9, s), o.rope([(9, 8.6, -6.6), (10.6, 7.2, -7.4), (11.6, 8, -6.4)], .9, s)
    p.rope([(12.8, 6, 14.6), (14.8, .8, 17), (10, .6, 18.4), (6, .6, 17)], 1, rope1)


@prop('ship_wheel', 'wreck', 'Koło sterowe', "Ship's wheel", shape=(1, 0, 4, 15, 20, 12))
def ship_wheel(p, v):
    p.cube((4, 0, 6), (8, 1.4, 6), dark1), p.cube((5.4, 1.2, 7), (5.2, 11, 4), dark1), p.cube((4.8, 11.6, 6.6), (6.4, 3.4, 5), dark1), p.cube((5.2, 4, 6.6), (5.6, 1, 4.8), dark1)
    g = p.group((8, 13, 5), (0, 0, 14))
    g.ring((8, 13, 4.6), 6.4, 1.6, 1.6, maho, axis='z')
    for i in range(4):
        if i != 1:
            g.group((8, 13, 4.6), (0, 0, 45 * i)).cube((7.4, 3.4, 4), (1.2, 19.2, 1.2), oak1)
        else:                                                         # one spoke short, hence the reef
            g.group((8, 13, 4.6), (0, 0, 45)).cube((7.4, 3.4, 4), (1.2, 9, 1.2), oak1)
    g.cyl((8, 13, 4.4), 2, 2.6, maho, axis='z', cap=bellm), g.box((8, 13, 2.9), (1.4, 1.4, .8), brass)
    q = g.group((14.2, 14.4, 4), (0, 0, 0))
    starfish(q.group((3.6, 17.4, 3.6), (-90, 0, 0)), (3.6, 17.4, 3.6), 3, star, twist=10, thick=1)
    weed(p, (12.4, 11.4, 3.4), 8, kelp, 3, (4, 4))
    mussels(p, [(5, 1.4, 6.2), (6.4, 1.4, 5.6), (4.6, .6, 8)], p.rng, .9)


@prop('cutlery_chest', 'wreck', 'Skrzynia sztućców', 'Chest of cutlery', shape=(0, 0, 2, 16, 9, 14))
def cutlery_chest(p, v):
    g = p.group((8, 0, 8), (0, 7, 0))
    m = mat.wood(OAK, plank=3)
    g.cube((1, 0, 3.4), (14, 1, 9.2), m)
    for z in (3, 12):
        g.cube((.6, .1, z), (14.8, 7.4, 1.2), m)
    for x in (.8, 14):
        g.cube((x, .2, 4), (1.2, 7.2, 8.2), m)
    for x in (2.4, 11.6):
        g.cube((x, 0, 2.7), (2, 7.7, .8), iron0)
    g.cube((6.8, 4.4, 2.4), (2.4, 3, .8), brass).art('north', '.\n#\n.', {'#': '#23262f'}, at=(1, 0))
    l = g.group((8, 7.4, 13), (-108, 0, 0))                                # lid thrown back
    l.cube((.6, 7.4, 2.8), (14.8, 1.4, 10.4), m), l.cube((1.2, 8.6, 4), (13.6, 1.4, 8), m)
    for x in (2.4, 11.6):
        l.cube((x, 7.2, 2.5), (2, 3.2, 11), iron0)
    g.cube((1.8, 4, 4), (12.4, 2.4, 8.2), mat.iron(metal_ramp('#6e7780'), hammered=1.6, shine=.6))
    s = mat.iron(SILVER, hammered=0, shine=.9, contact=.3)

    def spoon(q, x, y, z, L):
        q.cube((x - .4, y, z), (.8, .6, L), s), q.cube((x - 1.2, y, z - 2.6), (2.4, .6, 3), s).paint('up', lambda t: t.add((t.u > 0) & (t.v > 0), -.18))

    def fork(q, x, y, z, L):
        q.cube((x - .4, y, z), (.8, .6, L), s), q.cube((x - 1.5, y, z - 3), (3, .6, 3.2), s).paint('up down', lambda t: t.cut((t.u % 2 == 1) & ((t.v < 2) if t.face == 'up' else (t.v > t.h - 3))))
    spoon(g.group((4, 6.6, 8), (18, 30, 0)), 4, 6.6, 7, 5), fork(g.group((8, 6.6, 8), (28, -20, 0)), 8, 6.8, 6, 5.4), spoon(g.group((11, 6.6, 9), (12, -70, 0)), 11, 6.8, 8, 5)
    fork(g.group((5, 7, 9), (66, 14, 0)), 5, 7.6, 5, 6), fork(g.group((12, 7, 7), (54, 50, 0)), 12, 7.6, 5, 6), spoon(g.group((9, 7, 10), (74, -10, 0)), 9.4, 7.4, 6, 6)
    c = g.group((3.6, 7, 10), (0, 0, 14))
    c.post((3.8, 8.6, 9.8), 1.7, 3.4, bellm, cut=.5), c.post((3.8, 6.8, 9.8), .7, 2, bellm)              # one cup that belongs to somebody else
    spoon(p.group((3, 0, 0), (0, 70, 0)), 3, .1, 1.6, 5)


@prop('figurehead', 'wreck', 'Galion', 'Figurehead', shape=(3, 0, 2, 13, 24, 16), place='against')
def figurehead(p, v):
    sk = mat.wood(brown('#c79a78', dark=.2, light=.14), plank=0, knots=0, detail=.5)
    dr, hr = mat.wood(TEALP, plank=0, knots=0, detail=.9, axis='y'), mat.wood(brown('#a86446', dark=.24), plank=2, knots=0, axis='y')
    p.cube((5, 0, 11), (6, 16, 5), dark), p.cube((4.4, 14, 11.6), (7.2, 3, 4.4), dark1)
    g = p.group((8, 4, 14), (17, 0, 0))                                    # leaning out over the waves
    g.cube((4.6, 1.4, 7.4), (6.8, 7.4, 6), dr), g.cube((5.2, 8, 8), (5.6, 4.6, 5), dr), g.cube((4.4, 12.2, 7.8), (7.2, 5, 5), dr), g.cube((5, 13, 6.8), (6, 3, 1.4), dr)
    g.cube((4.2, 1, 7), (7.6, 1.4, 6.6), gold_), g.cube((5, 11.4, 7.6), (6, 1.2, 5.2), gold_), g.cube((5.6, 16.4, 8), (4.8, 1.4, 4), sk)
    g.cube((6.8, 17.4, 8.8), (2.4, 2, 2.4), sk)
    h = g.group((8, 19.4, 10), (-13, 0, 0))
    f = h.cube((5.4, 19, 7), (5.2, 6, 5.4), sk)
    f.art('north', '......\n......\n.ww.ww\n.ew.we\n......\n..rr..', {'w': (sk.r, '+1'), 'e': '#4a5a5e', 'r': '#a8584c'}, at=(-0, 0))
    h.cube((4.8, 23, 6.6), (6.4, 2.8, 6.4), hr), h.cube((4.6, 14, 10.2), (6.8, 10, 3), hr), h.cube((4.4, 17, 8), (1.2, 7, 4), hr), h.cube((10.4, 17, 8), (1.2, 7, 4), hr)
    h.cube((4.4, 24.8, 6.2), (7.2, 1.4, 6.8), gold_)
    for x in (5, 7.4, 9.8):
        h.cube((x, 26, 6.4), (1.2, 1.6, 1.2), gold_)
    g.limb((4.4, 16.4, 10), (3.4, 11.6, 6.4), 2, sk, grow=.4), g.limb((3.4, 12, 6.4), (6.4, 10.6, 3.6), 1.8, sk, grow=.4)
    g.limb((11.6, 16.4, 10), (12.6, 11.6, 6.4), 2, sk, grow=.4), g.limb((12.6, 12, 6.4), (9.6, 10.6, 3.6), 1.8, sk, grow=.4)
    g.fish((8, 11.4, 2.6), 9, silver, yaw=90, roll=-10, belly=gull_)            # everybody expected a trident
    barnacles(p, [(5, 15.8, 12, 1.6)])
    mussels(p, [(5.6, .6, 10.6), (7, .8, 10.4), (9.4, 1.6, 10.6)], p.rng, 1)


gold_ = mat.wood(ramp('#b39657', dark=.26, light=.16), plank=0, knots=0, detail=.4)


@prop('hammock', 'wreck', 'Hamak rozgwiazdy', 'Starfish hammock', sound='wool', shape=(0, 3, 3, 16, 10, 13), solid=False)
def hammock(p, v):
    c = mat.cloth(CANVAS, folds=.35, weave=.2, stripes=SEAGLASS, stripe_every=5, stripe_width=1, flow='x', contact=.3)
    xs, ys = (-7, -2.6, 3, 8, 13, 18.6, 23), (13.4, 9, 5.8, 4.8, 5.8, 9, 13.4)
    for i in range(1, 5):
        a, b = np.array([xs[i], ys[i]]), np.array([xs[i + 1], ys[i + 1]])
        d = b - a
        L = np.hypot(*d) + .6
        q = p.group((*((a + b) / 2), 8), (0, 0, np.degrees(np.arctan2(d[1], d[0]))))
        m = (a + b) / 2
        w = (8, 11, 11, 8)[i - 1]
        q.cube((m[0] - L / 2, m[1], 8 - w / 2), (L, .8, w), c)
    for s, x0, x1 in ((0, -2.6, -8), (1, 18.6, 24)):
        for z in (4.6, 8, 11.4):
            p.limb((x1, 14.4, 8), (x0, 9.2, z), .7, rope1, grow=.1)
        p.ring((x1, 14.4, 8), 1.4, .6, .6, iron0, sides=4, axis='z')
    pl = mat.wool(CREAMP, folds=0, stripes=CORAL_L, stripe_every=3)
    p.group((2, 8, 8), (0, 0, -30)).cube((-.6, 8, 5.4), (4, 1.8, 5.4), pl)
    s = p.group((8, 5.8, 8), (0, 8, 0))
    x, y, z = 8.4, 6.2, 8
    m = star
    for i, (a, t) in enumerate(((90, 30), (18, 6), (162, 6), (-52, -4), (-128, -4))):                 # sound asleep
        q = s.group((x, y, z), (0, a, 0)).group((x, y, z), (t * .4, 0, 0))
        q.cube((x - 1.7, y - .4, z - 5.4), (3.4, 2, 5.4), m), q.cube((x - 1, y - .3, z - 7), (2, 1.5, 2), m)
    s.cube((5.8, 5.9, 5.6), (5.2, 2.2, 4.8), m).art('up', 'k.k\n...', {'k': '#5a3a30'}, at=(1, 1))
    s.cube((8.6, 7, 2), (4, .9, 11), mat.wool(SEAGLASS, folds=0, stripes=CREAMP, stripe_every=3), rot=(0, 0, 12))


@prop('ship_lantern', 'wreck', 'Latarnia rufowa', 'Stern lantern', sound='metal', light=13, shape=(3, 0, 3, 13, 18, 13))
def ship_lantern(p, v):
    g = p.group((8, 0, 8), (0, 12, 5))
    g.cyl((8, 1.2, 8), 4.4, 1.6, bz), g.cyl((8, 2.8, 8), 3, 2, bz)
    sea_fire(g, (8, 3.8, 8), 5.6, 8, 15)
    for i in range(6):
        g.group((8, 0, 8), (0, 60 * i, 0)).limb((8, 12.6, 3.8), (8, 3.6, 5), .9, bz)
    g.cyl((8, 8.6, 8), 4.5, .7, bz, cap=None)
    g.cyl((8, 12.8, 8), 5.4, 1.2, bz), g.cyl((8, 14.2, 8), 4, 1.8, bz), g.post((8, 15.8, 8), 2, 1.8, bz), g.round_((8, 17.4, 8), 1.1, bz)
    g.group((8, 17, 8), (0, 40, 0)).ring((8, 19.4, 8), 1.8, .6, .7, iron0, sides=6, axis='z')
    mussels(p, [(4, 1, 5), (5.4, .8, 4), (3.6, .6, 7)], p.rng, .9)


@prop('map_table', 'wreck', 'Stół z mapą', 'Map table', shape=(0, 0, 2, 16, 11, 14))
def map_table(p, v):
    p.cube((-1, 9.4, 1.4), (18, 1.6, 13.2), dark)
    for x in (.2, 13.8):
        for z in (2.4, 11.6):
            p.cube((x, 0, z), (2, 9.4, 2), dark1)
    p.cube((.6, 7.6, 2.8), (14.8, 1.9, 10.4), dark1), p.cube((1, 2, 7), (14, 1.2, 1.6), dark1)
    c = p.cube((.6, 11, 2.4), (14, .5, 11), mat.paper('#dccdaa'), rot=(0, 4, 0))
    c.art('up', """
        ..............
        .ss.....ss....
        .sss..s..ss.r.
        .ssss.ss.....r
        .sss..ss....r.
        .ss..k....d...
        .....kk..d....
        ..k.kkk.d..ss.
        ..kkkkkd...sss
        ...kkk....sss.
        ..........ss..
    """, {'s': '#8fb0a4', 'k': '#a88a5c', 'r': '#a8483e', 'd': '#6b5748'}, at=(0, 0))
    for x, a in ((-.4, 0), (13.8, 0)):
        p.cube((x, 11.2, 2.4), (1.4, 1.3, 11.4), mat.paper('#dccdaa'), rot=(0, 4, a), pivot=(8, 11, 8))
    p.cyl((3.4, 12.2, 11), 1.9, 1.2, brass, cap=mat.plain('#e6dfcc')), p.cube((3.1, 12.7, 9.8), (.6, .4, 2.4), mat.plain('#a8483e'), rot=(0, 35, 0))      # it points at lunch
    g = p.group((11, 11.6, 6), (0, 30, 0))
    g.limb((11, 16.4, 6), (9.6, 11.6, 6), .7, brass), g.limb((11, 16.4, 6), (12.6, 11.6, 6), .7, brass), g.box((11, 16.6, 6), (1.2, 1.2, 1.2), brass)
    candle(p, (12.6, 11.4, 12), 3, 1, False)
    s = mat.shell(SHELLC, gloss=.5)
    p.group((6, 11.5, 4), (0, 30, 0)).box((6, 12.2, 4), (2.8, 1.4, 2.4), s)
    p.group((8, 11.5, 13), (0, -8, 0)).cube((6, 11, 13.4), (3.6, 6, .3), mat.paper('#dccdaa'), rot=(-10, 0, 0), only='all') if False else None
    q = p.group((8, 0, 8), (0, 20, 0))
    q.post((13, 1.2, 1.4), 1.1, 9, mat.paper('#dccdaa'), axis='z'), q.cube((11.8, 0, 4.6), (2.5, 2.4, 1), mat.plain(REDP))


@prop('bottle_ship', 'wreck', 'Statek w butelce', 'Ship in a bottle', sound='glass', shape=(1, 0, 4, 15, 9, 12), solid=False)
def bottle_ship(p, v):
    gl = mat.glass('#a9ccc0', alpha=.30)
    for x in (4, 9.4):
        p.cube((x, 0, 4.6), (1.4, 1.6, 6.8), maho), p.cube((x, 1.4, 4.4), (1.4, 1.4, 1.4), maho), p.cube((x, 1.4, 10.2), (1.4, 1.4, 1.4), maho)
    s = mat.custom(SEA, fn=lambda t: t.add(np.abs(t.noise(2.4, salt=3)) < .18, 1.4 * t.mat.st), level=.5, edge=0)
    p.cube((2.6, 2.4, 5.4), (8.8, 1.6, 5.2), s)
    h = p.group((7, 4, 8), (0, 0, 4))
    h.cube((4.4, 3.8, 7), (5.2, 1.3, 2), dark1), h.cube((3.8, 4.6, 7.3), (6.4, .7, 1.4), oak1), h.cube((4, 5, 7.2), (1.6, 1, 1.6), dark1)
    w = mat.plain('#e4dcc6', level=.62)
    for x, H, a in ((5.4, 3, 2.4), (7.6, 3.4, 3)):
        h.cube((x, 4.4, 7.8), (.4, H + .5, .4), oak1), h.cube((x + .3, 5.2, 8 - a / 2), (.4, H - .8, a), w)
    # one glass skin, no inner walls: translucent faces behind each other sort badly
    p.cube((1.6, 1.6, 4.4), (10.6, 7.2, 7.2), gl, solid=False), p.cube((12.2, 3.4, 6.2), (1.2, 3.6, 3.6), gl, solid=False, drop='west')
    p.cube((13.4, 4, 6.8), (2.2, 2.4, 2.4), gl, solid=False, drop='west'), p.cube((14.8, 4.3, 7.1), (2, 1.8, 1.8), mat.wood(PALE, plank=0, knots=0))
    p.ring((14, 5.2, 8), 1.7, .5, .6, rope1, sides=4, axis='x')


@prop('cannonballs', 'wreck', 'Kule armatnie i jeżowiec', 'Cannonballs and an urchin', sound='metal', shape=(1, 0, 1, 15, 9, 15))
def cannonballs(p, v):
    m = mat.iron(IRON, hammered=.6, shine=.9, contact=.7)
    p.cube((.8, 0, .8), (14.4, 1.2, 1.4), oak1), p.cube((.8, 0, 13.8), (14.4, 1.2, 1.4), oak1), p.cube((.9, 0, 2), (1.4, 1.1, 12), oak1), p.cube((13.7, 0, 2), (1.4, 1.1, 12), oak1)
    b = [(5, 2.8, 5), (11, 2.8, 5), (5, 2.8, 11), (11, 2.8, 11), (8, 6.9, 8)]
    for i, (x, y, z) in enumerate(b):
        if i == 1:
            continue
        p.group((x, y, z), (0, 0, 0)).round_((x, y, z), 2.8, m)
    x, y, z = b[1]                                                     # it is hoping nobody counts
    u = mat.plain(ramp('#4f3a56', dark=.18, light=.26), level=.4)
    p.box((x, y - .1, z), (3.6, 3.6, 3.6), u, rot=(0, 20, 0))
    for i in range(9):
        a, e = 137.5 * i, (8, 34, 62, 20, 48, 80, 4, 28, 55)[i]
        q = p.group((x, y, z), (0, a, 0)).group((x, y, z), (e, 0, 0))
        q.cube((x - .3, y - .3, z - 4.4), (.6, .6, 3.4), u)
    p.cube((x - 1.4, y - .4, z - 2.1), (2.8, 1.2, .5), u).art('north', 'w.w', {'w': '#e8e2d0'}, at=(0, 0))


@prop('porthole', 'wreck', 'Bulaj', 'Porthole', sound='metal', light=4, shape=(1, 1, 13, 15, 15, 16), solid=False, place='wall')
def porthole(p, v):
    p.cube((3, 3, 15), (10, 10, .8), mat.plain('#27434a', level=.5), emit=4)
    w = p.cube((3, 3, 14.6), (10, 10, .3), mat.custom('#4f8a84', fn=lambda t: t.add(1, (t.v < 3) * .16 - (t.v > 6) * .16), level=.5, edge=0), emit=6)
    w.art('north', """
        ..........
        ....w.....
        ..........
        ...ffff..f
        ..fkffffff
        ..ffffffff
        ...ffff..f
        ..........
        .g...g..g.
        .gg.gg.gg.
    """, {'f': (brown('#cf8f58'), '+1'), 'k': '#232833', 'w': '#cfe8de', 'g': '#3f6b52'}, at=(0, 0))
    p.ring((8, 8, 14.4), 6.6, 2.2, 2.2, bz, axis='z')
    for i in range(8):
        if i % 2:
            p.group((8, 8, 14), (0, 0, 45 * i)).box((8, 13.4, 13.2), (1.2, 1.2, .8), brassg)
    g = p.group((14.4, 8, 13.6), (0, -106, 0))                               # its cover, open
    g.cube((13.8, 6.8, 12.8), (1.6, 2.4, 1.6), bz)
    weed(p, (5.4, 3.4, 13), 7, kelp, 3, (3, 5))


@prop('message_bottles', 'wreck', 'Butelki z listami', 'Messages in bottles', sound='glass', shape=(2, 0, 2, 14, 9, 14), solid=False)
def message_bottles(p, v):
    def bottle(g, x, z, c, h=5.4, note=True):
        m = mat.glass(c, alpha=.46)
        if note:
            g.cube((x - .9, .8, z - .9), (1.8, h - .6, 1.8), paper), g.cube((x - 1, h * .45, z - 1), (2, .8, 2), mat.plain(REDP))
        g.cube((x - 1.9, 0, z - 1.9), (3.8, h, 3.8), m, solid=False), g.cube((x - .9, h, z - .9), (1.8, 2.4, 1.8), m, solid=False, drop='down')
        g.cube((x - .7, h + 1.8, z - .7), (1.4, 1.6, 1.4), mat.wood(PALE, plank=0, knots=0))
    bottle(p.group((5, 0, 9), (0, 20, 3)), 5, 9, '#8fbfa8', 6), bottle(p.group((10.4, 0, 11), (0, -14, 0)), 10.4, 11, '#b4a27a', 5)
    bottle(p.group((10, 1.9, 5), (0, 34, 0)).group((10, 1.9, 5), (0, 0, 90), (0, 0, 0)).group((0, 0, 0), (0, 0, 0), (0, -2.6, 0)), 10, 5, '#9fb6c4', 5.4)
    n = p.group((5, 0, 4), (0, -24, 0))                                     # somebody answered
    n.cube((2.6, .1, 2.4), (5, .4, 3.6), paper, rot=(0, 0, 3)).art('up', '##.##\n###.#\n..ww.', {'#': '#8f8068', 'w': '#5d8580'}, at=(0, 0))


@prop('sail_torn', 'wreck', 'Podarty żagiel', 'Torn sail', sound='wool', shape=(0, 4, 6, 16, 16, 10), solid=False, place='line')
def sail_torn(p, v):
    p.cube((-3, 13.6, 7), (22, 2, 2), oak1)
    for x in (.6, 5.4, 10.2, 14.6):
        p.cube((x, 13, 6.6), (1, 3, 2.8), rope1)
    s = mat.cloth(CANVAS, folds=.8, weave=0, contact=.3)

    def rag(k):
        def f(t):
            x = t.u if t.face == 'north' else t.w - 1 - t.u
            d = np.array(k)[np.minimum(x * len(k) // t.w, len(k) - 1)]
            t.cut(t.v >= t.h - d)
            t.add((t.v == t.h - d - 1), -.5 * t.mat.st)
        return f
    g = p.group((8, 14, 8), (-7, 0, 0))
    g.cube((-1, 2, 7.6), (9, 12, .7), s).paint('ns', rag([0, 1, 0, 2, 5, 4, 7, 9, 3]))
    g.cube((8.4, 3, 7.7), (9, 11, .7), s).paint('ns', rag([6, 3, 5, 2, 2, 0, 1, 0, 3]))
    q = g.group((3, 2, 8), (15, 0, -3))
    q.cube((-1, -4, 7.5), (6, 7, .7), s).paint('ns', rag([4, 2, 3, 0, 1, 3]))
    q = g.group((13, 3, 8), (22, 0, 4))
    q.cube((11, -4, 7.7), (6, 7.6, .7), s).paint('ns', rag([5, 1, 0, 2, 3, 6]))
    g.cube((11.6, 7, 7.2), (3.6, 3.6, .6), mat.cloth(TEALP, folds=0, weave=0)).art('north', 'x.x.\n....\nx..x\n.x..', {'x': (CREAMP, '+0')}, at=(0, 0))
    p.rope([(-2, 14, 9.4), (-1.6, 6, 9.6), (-2.6, -2, 9)], .7, rope1)
    fish_ = g.group((3, 8.6, 7), (0, 0, 0))
    fish_.fish((3.6, 9.6, 7.1), 5, silver, yaw=90, pitch=18)


@prop('capstan', 'wreck', 'Kabestan', 'Capstan', shape=(1, 0, 1, 15, 14, 15))
def capstan(p, v):
    m = mat.wood(OAK, plank=0, knots=0, axis='y')
    p.cyl((8, .9, 8), 6.4, 1.8, dark1), p.cyl((8, 6, 8), 3.4, 9, m), p.cyl((8, 11.6, 8), 5.2, 3.6, dark1), p.cyl((8, 13.8, 8), 4.4, 1, brass)
    for i in range(4):
        p.group((8, 0, 8), (0, 45 * i + 22.5, 0)).cube((7.2, 1.7, 3.6), (1.6, 8.2, 8.8), m)
    g = p.group((8, 11.4, 8), (0, 30, 0))
    g.cube((7.2, 10.7, -8), (1.6, 1.6, 13), pale1)
    g = p.group((8, 11.4, 8), (0, 120, 0))
    g.cube((7.2, 10.7, -6.6), (1.6, 1.6, 12), pale1)
    for y, r in ((3.6, 4.6), (4.9, 4.7), (6.2, 4.6)):
        p.ring((8, y, 8), r, 1.3, 1.3, rope_, twist=y * 9)
    p.rope([(12.6, 4.6, 8), (16.6, 1, 9), (18.6, .6, 4)], 1.3, rope_)
    barnacles(p, [(3.6, 1.7, 4.4, 2.2), (2.8, 1.7, 7, 1.6)])


rope_ = mat.rope(ROPE, pitch=3)


@prop('deck_barometer', 'wreck', 'Barometr pokładowy', 'Ship barometer', shape=(4, 0, 13, 12, 16, 16), solid=False, place='wall')
def deck_barometer(p, v):
    g = p.group((8, 14, 15), (0, 0, 5))
    g.cube((5.6, .6, 14.6), (4.8, 15, 1.4), maho), g.cube((4.6, 1.4, 14.2), (6.8, 6.6, 1.6), maho), g.cube((5, 13, 14.3), (6, 1.4, 1.6), maho), g.box((8, 15.6, 15), (2, 2, 1.4), brass, rot=(0, 0, 45))
    g.ring((8, 4.8, 13.9), 3.4, .9, 1.4, brass, axis='z')
    d = g.cube((5.4, 2.2, 13.8), (5.2, 5.2, .5), mat.plain('#e0d7bf', level=.66))
    d.art('north', '.b.y.\nb...y\n.....\nr...y\n.r.r.', {'b': '#5d8580', 'y': '#a8874a', 'r': '#a8483e'}, at=(0, 0))
    g.cube((7.7, 4.6, 13.3), (.6, 2.8, .4), iron0, rot=(0, 0, 128), pivot=(8, 4.8, 13.5))                # "very, very dry"
    g.cube((7.2, 9, 14.1), (1.6, 3.6, .7), mat.plain('#cdd8cf')), g.cube((7.7, 9.2, 13.7), (.6, 2, .5), mat.plain('#a8483e'))


if __name__ == '__main__':
    main(sys.argv[1:])
