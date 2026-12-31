"""Sea life: whatever stayed when the water left. Most of it is offended, some of it is asleep."""
import sys
from props_palette import *                                            # noqa: F401,F403


def tips(r, tip=1.0, **kw):
    """Coral skin: dark foot, pale growing tips by height inside the cube."""
    def fn(t):
        if t.side:
            k = 1 - (t.v + .5) / t.h
            t.add(1, (k - .55) * .42)
            t.add(t.v == 0, tip * t.mat.st)
            t.add(t.rnd(t.ring, t.v, salt=3) > .86, -.8 * t.mat.st)
        elif t.face == 'up':
            t.add(1, .9 * tip * t.mat.st)
    return mat.custom(r, fn=fn, **{'level': .5, 'edge': .2, 'contact': .3, **kw})


def _fan(seed, w, h, dens=.62):
    """Sea fan as a drawing: veins that fork from the foot, a net between them."""
    r = np.random.default_rng(seed)
    a = np.full((h, w), '.')
    c = (w - 1) / 2

    def walk(x, y, ang, n, thick):
        for _ in range(n):
            x += np.sin(ang)
            y -= np.cos(ang)
            i, j = int(round(y)), int(round(x))
            if not (0 <= i < h and 0 <= j < w) or np.hypot((x - c) / (w / 2), (y - h * .52) / (h * .52)) > 1.02:
                return
            a[i, j] = 'v'
            ang += r.uniform(-.16, .16) + (x - c) * .006
            if thick and r.random() < .42:
                walk(x, y, ang + r.choice([-1, 1]) * r.uniform(.5, .9), n, thick - 1)
    for s in np.linspace(-.95, .95, 5):
        walk(c + s * .6, h - 1, s, 2 * h, 3)
    b = a.copy()
    for i in range(h):
        for j in range(w):
            d = np.hypot((j - c) / (w / 2), (i - h * .47) / (h * .5))
            if a[i, j] == '.' and d < .96 + r.uniform(-.1, .06):
                n = sum(a[max(i + y, 0) % h, (j + x) % w] == 'v' for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + y < h and 0 <= j + x < w)
                if n and r.random() < dens:
                    b[i, j] = 'n'
    b[h - 2:, int(c):int(c) + 2] = 'v'
    return [''.join(x) for x in b]


@prop('coral_fan', 'sealife', 'Wachlarz koralowy', 'Sea fan', sound='coral_block', shape=(2, 0, 4, 14, 14, 12), solid=False, variants=2)
def coral_fan(p, v):
    r = (CORAL_L, CORAL_R)[v]
    m = mat.custom(r, fn=lambda t: t.add(1, (.5 - (t.v + .5) / t.h) * .34), level=.52, edge=0, contact=.2)
    pal = {'v': '+1', 'n': '-1'}
    p.box((8, .8, 8), (5, 1.6, 4), stone, rot=(0, 20, 0)), p.box((9.4, .6, 9.4), (3, 1.2, 3), stone, rot=(0, -30, 0))
    for (x, z, w, h, yaw, lean, s) in (((8, 8, 16, 15, 14, 3, 3), (9.6, 10, 10, 9, -28, -8, 5), (5, 6.4, 8, 7, 44, 10, 11)), ((8, 8.4, 14, 14, -18, -4, 21), (5.4, 6.8, 11, 11, 24, 9, 8), (11, 6, 7, 6, -50, 12, 17)))[v]:
        q = p.group((x, 1, z), (lean, yaw, 0))
        q.card((x - w / 2, 1, z), _fan(s, w, h), pal, m)
        q.cube((x - 1, .6, z - .7), (2, 2.4, 1.4), m)


@prop('coral_antler', 'sealife', 'Koral rogaty', 'Staghorn coral', sound='coral_block', shape=(2, 0, 2, 14, 13, 14), solid=False, variants=2)
def coral_antler(p, v):
    m = tips((CORAL_A, CORAL_M)[v], 1.2)
    p.box((8, .9, 8), (6, 1.8, 5), m, rot=(0, 24, 0)), p.box((8.6, 1, 7.6), (4, 2, 6), m, rot=(0, -14, 0))
    r = np.random.default_rng((5, 12)[v])
    for i in range(5):
        a = 2 * np.pi * (i + r.uniform(-.2, .2)) / 5
        o = np.array([np.cos(a), 0, np.sin(a)])
        b = np.array([8, 1.4, 8]) + o * 1.4
        k = b + o * r.uniform(1.6, 3) + [0, r.uniform(4, 6), 0]
        p.limb(k, b, 2.2, m, grow=.3)
        e = k + o * r.uniform(.4, 2.2) + [0, r.uniform(3, 5.4), 0]
        p.limb(e, k, 1.7, m, grow=.2)
        s = np.array([-o[2], 0, o[0]]) * r.choice([-1, 1])
        f = k + s * r.uniform(2, 3.2) + [0, r.uniform(2, 3.6), 0]
        p.limb(f, k, 1.4, m, grow=.2)


@prop('coral_table', 'sealife', 'Koral stołowy', 'Table coral', sound='coral_block', shape=(1, 0, 1, 15, 9, 15))
def coral_table(p, v):
    r = CORAL_M

    def skin(t):
        if t.face == 'up':
            d = np.hypot(t.pos[..., 0] - 8, t.pos[..., 2] - 8)
            t.add((np.floor(d) % 3 == 0), -.7 * t.mat.st)
            t.add(t.rnd(t.gu, t.gv, salt=4) > .8, 1.1 * t.mat.st)
        elif t.side:
            t.add(t.v == 0, 1.2 * t.mat.st)
    m = mat.custom(r, fn=skin, level=.54, edge=.4, contact=.4)
    p.post((8, 2.6, 8), 2, 5.4, m, cut=.6), p.box((8, .8, 8), (6.4, 1.6, 5.6), m, rot=(0, 16, 0))
    g = p.group((8, 5, 8), (3, 0, -4))
    g.box((8, 5.6, 8), (8, 1.4, 8), m, rot=(0, 20, 0))
    g.cyl((8, 7, 8), 7, 1.6, m, step=.16)
    q = p.group((12, 9, 11), (0, 0, 8))
    q.cyl((10.6, 9.6, 10.4), 3.8, 1.3, m, twist=12, step=.12), q.box((10.4, 8.4, 10.2), (3, 1.4, 3), m)
    q = p.group((3, 3.6, 5), (4, 0, 10))
    q.cyl((3.6, 3.4, 4.6), 3, 1.2, m, twist=30, step=.12)
    p.limb((3.8, 3, 4.8), (7, 1, 7), 1.6, m)
    p.fish((5.4, 9.6, 6.4), 4.6, mat.shell('#c9b05e'), yaw=130, pitch=4, roll=80)          # sunbathing, by accident


@prop('coral_brain', 'sealife', 'Koral mózgowy', 'Brain coral', sound='coral_block', shape=(2, 0, 2, 14, 9, 14), variants=2)
def coral_brain(p, v):
    r = (ramp('#a9a072', dark=.26, light=.18), CORAL_L)[v]

    def folds(t):
        n = t.noise(3.0, 3.0, 3.0, salt=9)
        k = np.abs(n) < .15
        t.add(k, -1.5 * t.mat.st)
        t.add(~k & (n > .5), .7 * t.mat.st)
        t.lock |= k
    m = mat.custom(r, fn=folds, level=.58, edge=0, contact=.5, ao=.8)
    q = p.group((8, 0, 8), (0, (18, -24)[v], (4, -5)[v]))
    q.box((8, 3.4, 8), (12, 6, 9), m), q.box((8, 3.4, 8), (9, 6.2, 12), m), q.box((8, 4.6, 8), (9.4, 6.6, 9.2), m), q.box((8, 1.2, 8), (10.8, 2.4, 10.8), m)
    if v == 0:
        x, y, z = 12.6, 0, 3.6
        p.box((x, 1.4, z), (4.6, 2.8, 3.6), m, rot=(0, 30, 0)), p.box((x, 1.7, z), (3.4, 3.2, 4.4), m, rot=(0, 30, 0))
        s = mat.plain('#c9836a')                                        # glasses: every brain wants them
        for d in (-1, 1):
            c = q.cube((8 + d * 2.4 - 1.6, 3.4, 1.4), (3.2, 3, .5), mat.plain('#3a3a44'), solid=False)
            c.art('north south', '###\n#w#\n###', {'#': '#3a3a44', 'w': '#cfe0da'}, at=(0, 0))
        q.cube((7.2, 4.6, 1.5), (1.6, .6, .4), mat.plain('#3a3a44'))
        del s, y
    else:
        coral_twigs(p, (12.4, 0, 4), 6, tips(CORAL_A), 3, 4, 1.4)
        barnacles(p, [(3, 0, 3.4, 2.4), (4.4, 0, 1.8, 1.6)])


@prop('anemone', 'sealife', 'Ukwiał', 'Anemone', sound='slime_block', shape=(3, 0, 3, 13, 8, 13), solid=False, variants=3)
def anemone(p, v):
    r = (CORAL_R, SEAGLASS, CORAL_L)[v]
    body, tn = mat.custom(r, fn=lambda t: t.add(t.ring % 3 == 0, -.7 * t.mat.st) if t.side else None, level=.42, edge=0), tips(r, 1.6)
    p.cyl((8, 1.6, 8), 3, 3.2, body), p.box((8, .4, 8), (7, .8, 7), body, rot=(0, 24, 0))
    if v < 2:
        n = (13, 11)[v]
        for i in range(n):
            a, inner = 360 / n * i, i % 3 == 0
            q = p.group((8, 3, 8), (0, a, 0)).group((8, 3, 6), ((-14, -34)[not inner] + (i * 5 % 9), 0, 0))
            L = (5.6, 4.4)[i % 2] + (v == 1) * .8
            z = 7.2 if inner else 6
            q.cube((7.4, 2.8, z - .6), (1.2, L * .6, 1.2), tn)
            q.group((8, 2.8 + L * .6, z), (24 if v == 0 else -26, 0, 0)).cube((7.5, 2.7 + L * .6, z - .5), (1, L * .5, 1), tn)
        if v == 0:                                                   # rent paid in compliments
            p.fish((9, 8.4, 6.4), 5, mat.scales('#cf8a52', size=(2, 2), detail=.4), belly=gull_, yaw=64, pitch=14)
    else:                                                            # closed for the season
        p.box((8, 3.8, 8), (5.6, 2.4, 5.6), body, rot=(0, 20, 0)), p.box((8, 5, 8), (3.4, 1.6, 3.4), body, rot=(0, 40, 0))
        for i in range(5):
            p.group((8, 5, 8), (0, 72 * i, 0)).cube((7.5, 5.2, 6.6), (1, 2, 1), tn, rot=(12, 0, 0))
        g = p.group((8, 4, 4), (-6, 0, -5))                              # a sign, very small
        g.cube((5.2, .6, 3.2), (5.6, 3.4, .5), mat.wood(PALE, plank=0, knots=0)).art('north', '......\n.#.##.\n......', {'#': '#4b4347'}, at=(0, 0))
        g.cube((7.6, 0, 3.8), (.8, 3, .5), oak1)


@prop('tube_sponge', 'sealife', 'Gąbka rurkowa', 'Tube sponge', sound='wool', shape=(3, 0, 3, 13, 12, 13), variants=2)
def tube_sponge(p, v):
    r = (ramp('#bfa15c', dark=.26, light=.16), CORAL_L)[v]

    def pores(t):
        if t.side:
            t.add(t.rnd(t.ring, t.v, salt=3) > .84, -1.3 * t.mat.st)
            t.add(t.v == 0, 1.1 * t.mat.st)
    m = mat.custom(r, fn=pores, level=.55, edge=.2, contact=.6)
    hole = mat.custom(r, fn=lambda t: t.add(np.hypot(t.lpos[..., 0] - t.cube.center()[0], t.lpos[..., 2] - t.cube.center()[2]) < 1.2, -.5), level=.72, edge=0)
    p.box((8, .8, 8), (9, 1.6, 7), m, rot=(0, 20, 0))
    T = (((8, 8, 12.4, 2.4), (4.8, 6.4, 8, 2), (11.4, 6, 6, 2), (10.6, 11, 9.4, 2), (5.6, 11.2, 4.6, 1.8)), ((7.4, 8.6, 9.6, 2.4), (11, 6.2, 13, 2.2), (4.6, 5.6, 5.4, 1.9), (10.4, 11.6, 6, 2)))[v]
    for i, (x, z, h, w) in enumerate(T):
        q = p.group((x, 0, z), ((z - 8) * 2.4, i * 40, (8 - x) * 2.4))
        q.post((x, h / 2, z), w, h, m, cap=hole, cut=.8)
        q.post((x, h - .6, z), w + .4, 1.4, m, cap=hole, cut=.8)
    if v == 0:                                                       # someone looks out of the tallest one
        s = mat.shell('#7f9b94')
        q = p.group((8, 13, 8), (0, 30, 0))
        q.cube((7, 12, 7), (2, 2.4, 2), s), q.cube((6.8, 14, 6), (2.4, 1.6, 2.8), s).art('ew', 'k.', {'k': eye_}, at=(1, 0))


@prop('giant_clam', 'sealife', 'Olbrzymia małża', 'Giant clam', sound='calcite', shape=(1, 0, 2, 15, 9, 14), variants=2)
def giant_clam(p, v):
    sh = mat.custom(SHELLC, fn=lambda t: (t.add((t.v if t.side else t.v) % 3 == 0, -.7 * t.mat.st), t.add(t.noise(5, salt=2) > .4, .5 * t.mat.st)), level=.55, edge=.7)
    li = mat.custom((SEAGLASS, CORAL_L)[v], fn=lambda t: t.add(np.abs(t.noise(2.4, salt=5)) < .16, 1.3 * t.mat.st), level=.5, edge=0)
    g = p.group((8, 0, 8), (0, (10, -16)[v], 0))
    g.cube((2, 0, 4), (12, 2.6, 8), sh), g.cube((3.4, 1.8, 3.6), (9.2, .9, 8), li)
    u = g.group((8, 2.4, 12), ((-46, -12)[v], 0, 0))
    for i in range(5):                                               # wavy lips: the ribs of both shells mesh
        x = 1.3 + i * 2.7
        h = (0, .7, 1, .7, 0)[i]
        g.cube((x, .4 + (i % 2) * .3, 2.6 - h), (2.6, 3 + (i % 2) * .8, 3 + h), sh, rot=(-10, 0, 0))
        u.cube((x, 2.6 - (i % 2) * .2, 2.4 - h), (2.6, 2.8, 9.8 + h), sh)
    u.cube((2.4, 1.8, 4), (11.2, 1.2, 7.8), li)
    if v == 0:
        g.box((8, 4, 7), (3, 3, 3), mat.shell('#e6dfd6', gloss=1.4, level=.7), rot=(0, 20, 0)), g.box((8, 4, 7), (3.4, 2, 2), mat.shell('#e6dfd6', gloss=1.4, level=.7), rot=(0, 20, 0))
    else:                                                            # shut, with somebody's glove in it
        c = mat.wool(REDP, folds=0)
        g.cube((9.6, 3.2, -1.4), (3, 1, 4), c, rot=(-22, 0, 0)), g.cube((9.2, 2, -2.4), (.8, .9, 1.8), c, rot=(-22, 0, 0)), g.cube((10.6, 1.8, -2.8), (.8, .9, 2.2), c, rot=(-22, 0, 0)), g.cube((12, 2, -2.4), (.8, .9, 1.8), c, rot=(-22, 0, 0))
        barnacles(u, [(5, 5.3, 8, 2.4), (10, 5.3, 5.4, 1.8)])


def _urchin(p, c, r, m, n=13, seed=0, L=1.0):
    x, y, z = c
    p.box(c, (r * 1.9, r * 1.4, r * 1.4), m), p.box(c, (r * 1.4, r * 1.4, r * 1.9), m), p.box(c, (r * 1.4, r * 1.8, r * 1.4), m)
    rg = np.random.default_rng(seed)
    for i in range(n):
        e = np.degrees(np.arcsin(np.clip((i + .5) / n * 1.15 - .12, -1, 1)))
        q = p.group(c, (0, 137.5 * i, 0)).group(c, (float(e), 0, 0))
        q.cube((x - .35, y - .35, z - r * .8 - L * r * rg.uniform(.75, 1.05)), (.7, .7, L * r), m)


@prop('sea_urchins', 'sealife', 'Jeżowce', 'Sea urchins', sound='calcite', shape=(2, 0, 2, 14, 5, 14), solid=False, variants=2)
def sea_urchins(p, v):
    a = mat.plain(ramp('#544060', dark=.18, light=.28), level=.46)
    b = mat.plain(ramp('#7f5a52', dark=.2, light=.24), level=.5)
    if v == 0:
        _urchin(p, (6.6, 2.4, 8.6), 2.8, a, 14, 1, 1.0), _urchin(p, (12, 1.6, 4.6), 1.8, b, 9, 2, .8)
    else:
        _urchin(p, (9, 2.2, 7), 2.6, b, 13, 3, 1.0)
        t = mat.stone('#b5a9a0', cracks=0, detail=0, contact=.3)               # an empty one, very elegant
        p.group((4.4, 1.3, 11), (6, 20, -8)).round_((4.4, 1.5, 11), 1.9, t, tall=.75)
        barnacles(p, [(12.6, 0, 12, 1.8)])


@prop('sea_stars', 'sealife', 'Rozgwiazdy', 'Starfish', sound='coral_block', shape=(1, 0, 1, 15, 2, 15), solid=False, variants=3)
def sea_stars(p, v):
    if v == 0:
        starfish(p, (7.4, 0, 8.6), 6.2, star, 12), starfish(p, (13.2, 0, 3.4), 2.6, starp, 40)
    elif v == 1:
        starfish(p, (6, 0, 6.4), 4.4, starp, -8), starfish(p, (11.4, 0, 11.4), 3.6, mat.shell(CORAL_L, gloss=0, contact=.4, level=.55), 30)
        barnacles(p, [(12.4, 0, 4, 2)])
    else:                                                            # one has decided to leave
        g = p.group((8, 5.4, 8), (0, 24, 0)).group((8, 5.6, 8), (-82, 0, 0))
        starfish(g, (8, 5, 8), 5.4, star, 36)
        g.cube((6.6, 6.6, 6.4), (1, .7, 1), mat.plain('#4b3630')), g.cube((8.6, 6.6, 6.4), (1, .7, 1), mat.plain('#4b3630'))
        st = p.group((8, 0, 8), (0, 24, 0))
        st.limb((12.6, 11, 7.4), (13.8, 0, 6.6), .8, oak1), st.cube((11, 10, 8), (3.6, 3.2, 2.8), mat.wool(REDP, folds=0, stripes=CREAMP, stripe_every=3), rot=(0, 0, 14))


@prop('starfish_wall', 'sealife', 'Rozgwiazda na ścianie', 'Wall starfish', sound='coral_block', shape=(2, 2, 14, 14, 14, 16), solid=False, variants=2, place='wall')
def starfish_wall(p, v):
    m = (star, starp)[v]
    q = p.group((8, 8, 16), (-90, 0, 0))
    starfish(q, (8, 8, 16), (6, 5)[v], m, (-14, 20)[v])
    if v == 0:
        starfish(q.group((3.4, 8, 20), (0, 0, 0)), (3.2, 8, 21.6), 2.4, starp, 10)
    else:
        q2 = p.group((12.8, 11.6, 16), (-90, 0, 0))
        barnacles(q2, [(12.8, 11.6, 16, 2.6), (13.8, 11.6, 13.8, 1.8), (3, 11.6, 24, 2.2)])


kl = [mat.kelp(KELP, ragged=2, wet=.3), mat.kelp(KELPB, ragged=2, wet=.3), mat.kelp(ramp('#8a9a4c', dark=.26, light=.18), ragged=2, wet=.3)]


def _blade(p, x, z, h, w, yaw, lean, m, sway=16):
    """A standing ribbon in two or three bends."""
    q = p.group((x, 0, z), (0, yaw, 0)).group((x, 0, z), (lean, 0, 0))
    n = 2 if h < 13 else 3
    y = 0.0
    plain = mat.kelp(m.r if hasattr(m, 'r') else KELP, wet=.2)
    for i in range(n):
        d = h / n
        q.cube((x - w / 2, y, z), (w, d, 0), m if i == n - 1 else plain, solid=False)
        y += d
        q = q.group((x, y, z), (sway if i % 2 == 0 else -sway * 1.4, 0, 0))


@prop('kelp_tuft', 'sealife', 'Kępka morszczynu', 'Kelp tuft', sound='wet_grass', shape=(2, 0, 2, 14, 12, 14), solid=False, variants=3)
def kelp_tuft(p, v):
    r = p.rng
    n = (8, 6, 7)[v]
    p.box((8, .5, 8), (4, 1, 4), kelpb, rot=(0, 30, 0))
    for i in range(n):
        a = 2 * np.pi * i / n
        d = 1.4 + (i % 2) * 1.6
        _blade(p, 8 + np.cos(a) * d, 8 + np.sin(a) * d, float(r.uniform(6, 11) + (v == 1) * 3), (2, 3, 3)[i % 3], float(np.degrees(-a) + 90 + r.uniform(-25, 25)), float(-8 - (i % 2) * 14), kl[(i + v) % 3])
    if v == 2:
        for x, y, z in ((6, 4.4, 5.4), (10.6, 6, 7), (8.4, 7.4, 10.4)):
            p.box((x, y, z), (1.6, 1.6, 1.6), mat.shell('#a7a452', gloss=1), rot=(20, 30, 0))


@prop('kelp_tall', 'sealife', 'Wysoki wodorost', 'Tall kelp', sound='wet_grass', shape=(4, 0, 4, 12, 24, 12), solid=False, variants=2)
def kelp_tall(p, v):
    st = mat.kelp(KELPB, rib=False)
    pts = ([(8, 0, 8), (8.8, 8, 7.6), (7.4, 16, 8.6), (9, 24, 8), (10.6, 28, 7)], [(8, 0, 8), (7, 9, 8.6), (8.4, 18, 7.4), (7, 25, 8.2), (4.6, 29, 9)])[v]
    p.rope(pts, 1.2, st)
    p.box((8, .6, 8), (4.4, 1.2, 4), st, rot=(0, 30, 0))
    n = 12
    for i in range(n):
        y = 3.4 + i * 1.95
        x = float(np.interp(y, [q[1] for q in pts], [q[0] for q in pts])), float(np.interp(y, [q[1] for q in pts], [q[2] for q in pts]))
        q = p.group((x[0], y, x[1]), (0, 137.5 * i + v * 50, 0)).group((x[0], y, x[1]), (28 - i * 1.6, 0, 0))
        L = 7.4 - abs(i - 5) * .45
        q.cube((x[0] - 1.5, y, x[1] - L), (3, 0, L), kl[i % 3], solid=False)
        if i % 3 == 1:
            q.box((x[0], y + .2, x[1] - 1.2), (1.5, 1.5, 1.8), mat.shell('#a7a452', gloss=1))


@prop('mussel_clump', 'sealife', 'Kępa małży', 'Mussel clump', sound='calcite', shape=(3, 0, 3, 13, 5, 13), solid=False, variants=2)
def mussel_clump(p, v):
    r = p.rng
    p.box((8, .5, 8), (7, 1, 6), mussel, rot=(0, 20, 0))
    n = (11, 8)[v]
    pts = []
    for i in range(n):
        a, d = 137.5 * i, .95 * np.sqrt(i) * (1.3, 1.5)[v]
        pts.append((8 + d * np.cos(np.radians(a)), 1.2 - d * .16, 8 + d * np.sin(np.radians(a))))
    mussels(p, pts, r, 1.45)
    if v == 0:                                                       # one open, the rest are gossiping about it
        g = p.group((4, 1, 3.4), (0, 40, 0))
        for s in (-1, 1):
            g.cube((2.6, .6, 1.4), (2.8, .8, 4), mussel, rot=(s * -16 + 2, 0, 0), pivot=(4, 1, 5.4))
        g.cube((3, 1, 2), (2, .7, 2.6), mat.plain('#d69a6a'))
    else:
        barnacles(p, [(12.4, 0, 6, 2.4), (11, 0, 12.4, 1.8), (3.8, 0, 11, 2)])


@prop('barnacle_patch', 'sealife', 'Pąkle', 'Barnacle patch', sound='calcite', shape=(2, 0, 2, 14, 3, 14), solid=False, variants=2)
def barnacle_patch(p, v):
    r = p.rng
    m = mat.stone('#cfc4b2', size=20, cracks=0, detail=.3, contact=.6)
    pt = [(7.6, 7.4, 4.4), (11.6, 9.6, 3.2), (4.2, 10.4, 3.2), (9.4, 12.4, 2.4), (11.2, 4.6, 2.6), (4.6, 4.8, 2.4), (13.6, 6.6, 1.8), (6.8, 13.4, 1.8), (2.4, 7.4, 1.6)]
    for x, z, s in pt[v * 2:]:
        if v:
            x, z = 15.4 - z, x
        q = p.group((x, 0, z), (0, float(r.uniform(0, 90)), 0))
        q.cube((x - s / 2, 0, z - s / 2), (s, s * .42, s), m)
        c = q.cube((x - s * .36, s * .3, z - s * .36), (s * .72, s * .45, s * .72), m)
        if s > 3:
            c.art('up', 'oo\noo' if s > 4 else 'o', {'o': '#4e4146'}, at='center')
            q.cube((x - .3, s * .7, z - 1.2), (.6, .8, .6), mat.plain('#8c7a72')) if s > 4 else None


@prop('driftwood', 'sealife', 'Drewno wyrzucone na brzeg', 'Driftwood', shape=(0, 0, 4, 16, 6, 12), solid=False, variants=2)
def driftwood(p, v):
    m = drift
    if v == 0:
        p.rope([(-3.4, 1.6, 10), (3, 1.9, 8.6), (9, 2.6, 7.4), (14, 4.6, 7.6), (18, 8.4, 8.8)], 3.2, m, grow=.6)
        p.limb((6.4, 8, 5), (7.6, 2.6, 7.6), 1.8, m), p.limb((4.6, 10.4, 4.2), (6.4, 7.8, 5), 1.2, m), p.limb((12, 1, 13), (10, 2.4, 7.8), 1.6, m), p.limb((14.4, 8.6, 5.4), (14, 4.8, 7.4), 1.4, m)
        weed(p, (15.4, 6, 6.6), 6, kelp, 3, (3, -4)), barnacles(p, [(1, 3.4, 9, 2)])
    else:                                                            # looks like a horse from one side; it knows
        p.limb((3, 8.4, 8), (12.6, 7.6, 8), (4, 3.6), m, grow=.6)
        for a, b in (((3.4, 0, 6), (4, 7.6, 7)), ((4.6, 0, 10.6), (4, 7.6, 9)), ((12.6, 0, 6.4), (12, 7.2, 7.2)), ((11.4, 0, 10.4), (12, 7.2, 8.8))):
            p.limb(b, a, 1.6, m, grow=.3)
        p.limb((.4, 14.4, 7.6), (3, 9, 8), 2.4, m, grow=.6), p.limb((-3.4, 12.8, 7), (.8, 14.6, 7.6), 2, m, grow=.6)
        p.limb((.8, 17, 7.2), (.6, 14.8, 7.6), .9, m), p.limb((16.4, 5, 8.6), (13, 8.6, 8), 1.2, kelpb), weed(p, (2.2, 13.4, 8.4), 6, kelp, 3, (0, 12))


@prop('whale_rib', 'sealife', 'Żebro wieloryba', 'Whale rib', sound='bone_block', shape=(9, 0, 5, 16, 24, 11), variants=2)
def whale_rib(p, v):
    """Half an arch; put a second one opposite (facing south) and the pair makes a gate three blocks wide."""
    if v == 0:
        pts = [(12.6, -.6, 8), (14.6, 7, 8), (14, 15, 8), (10.6, 22.4, 8), (4.6, 27.8, 8), (-3, 30.6, 8), (-9.6, 30.8, 8)]
        T = (4.4, 4.2, 3.8, 3.4, 2.8, 2.2)
    else:                                                            # snapped, a gull finished the rest
        pts = [(12.6, -.6, 8), (14.6, 7, 8), (14, 15, 8), (11.4, 21, 8), (8.4, 24.4, 8)]
        T = (4.4, 4.2, 3.6, 2.6)
    for a, b, t in zip(pts, pts[1:], T):
        p.limb(b, a, (t, t * .8), bone_, grow=.7)
    p.box((12.6, 1, 8), (6.4, 2, 5.6), mat.moss(MOSS), rot=(0, 14, 0))
    mussels(p, [(10, 1.8, 6.4), (11.4, 2.2, 5.4), (15.4, 1.6, 6)], p.rng, 1.1), barnacles(p.group((14.6, 8, 5.9), (-90, 0, 0)), [(14.2, 8, 5, 2), (15, 8, 7.6, 1.6)])
    if v == 0:
        weed(p, (3.6, 26, 7), 9, kelp, 3, (4, 3))
    else:
        weed(p, (12.6, 17.6, 6), 8, kelpb, 3, (3, 5))


@prop('whale_vertebra', 'sealife', 'Kręg wieloryba', 'Whale vertebra', sound='bone_block', shape=(1, 0, 2, 15, 10, 14), variants=2)
def whale_vertebra(p, v):
    end = mat.custom(BONE_, fn=lambda t: (t.add(np.hypot(t.lpos[..., 0] - t.cube.center()[0], t.lpos[..., 1] - t.cube.center()[1]) % 2 < .9, -.6 * t.mat.st)), level=.62, edge=.6)
    g = p.group((8, 0, 8), (0, (24, -30)[v], 0)).group((8, 4, 8), ((0, 0)[v], 0, (0, 104)[v]), ((0, 0, 0), (0, .8, 0))[v])
    g.cyl((8, 4.4, 8), 4.4, 9, bone_, axis='z', cap=end)
    g.limb((8, 14.6, 10), (8, 8, 7.6), (3, 1.8), bone_, grow=.5)                 # spine
    for s in (-1, 1):
        g.limb((8 + s * 9, 3.4, 9), (8 + s * 3.4, 4.6, 8), (1.6, 4), bone_, grow=.4)
        g.limb((8 + s * 2.8, 10.4, 5), (8 + s * 2.4, 7.6, 6.6), 1.8, bone_, grow=.4)
    if v == 0:                                                       # somebody uses it as a stool and left the tea
        cr = mat.plain('#dcd6c6', level=.66)
        p.box((3, .3, 1.6), (3.4, .6, 3.4), cr, rot=(0, 20, 0)), p.post((3, 1.7, 1.6), 1.3, 2.2, cr, cap=mat.plain('#7a5a3e'), cut=.4), p.cube((4.2, 1.2, 1.3), (1.1, 1.2, .6), cr)
    else:
        coral_twigs(p, (12.6, 0, 3), 6, tips(CORAL_R), 3, 6, 1.4)
    barnacles(p, [(13, 0, 12.6, 2.4), (14.6, 0, 11, 1.6)])


@prop('sea_grass', 'sealife', 'Trawa morska', 'Sea grass', sound='wet_grass', shape=(2, 0, 2, 14, 10, 14), solid=False, variants=3)
def sea_grass(p, v):
    r = np.random.default_rng(40 + v)

    def tuft(w, h):
        a = np.full((h, w), '.')
        for i in range(w):
            if r.random() < .84:
                n = int(r.integers(h // 2, h + 1)) - abs(i - w // 2) // 2
                s = r.choice([-1, 1])
                for k in range(max(n, 2)):
                    j = i + (s if k > n * .62 else 0)
                    if 0 <= j < w:
                        a[h - 1 - k, j] = 'abc'[i % 3] if k < n - 1 else 'd'
        return [''.join(x) for x in a]
    g_ = ramp(('#8ea27c', '#a39a63', '#7f9a88')[v], dark=.26, light=.2)
    m = mat.custom(g_, fn=lambda t: t.add(1, (.5 - (t.v + .5) / t.h) * .5), level=.5, edge=0, contact=.2)
    for i, (x, z, yaw) in enumerate(((8, 8, 20), (8, 8, 78), (8, 8, 138), (5, 11, 50), (11, 5, 100))):
        w, h = (12, 10 + v % 2 * 2) if i < 3 else (7, 7)
        q = p.group((x, 0, z), (0, yaw, 0)).group((x, 0, z), (float(r.uniform(-9, 9)), 0, 0))
        q.card((x - w / 2, 0, z), tuft(w, h), {'a': '-1', 'b': '+0', 'c': '+1', 'd': '+2'}, m)


@prop('shells_scatter', 'sealife', 'Muszle', 'Shells', sound='calcite', shape=(1, 0, 1, 15, 2, 15), solid=False, variants=3)
def shells_scatter(p, v):
    ribs = lambda r: mat.custom(r, fn=lambda t: t.add(t.u % 2 == 1, -.8 * t.mat.st) if t.face in ('up', 'north', 'south') else None, level=.62, edge=.3, contact=.4)

    def scallop(x, z, s, a, r):
        g = p.group((x, 0, z), (0, a, 0)).group((x, 0, z), (9, 0, 0))
        m = ribs(r)
        g.cube((x - s * .5, .2, z - s * .3), (s, .9, s * .55), m), g.cube((x - s * .34, .1, z - s * .5), (s * .68, 1, s), m), g.cube((x - s * .2, .2, z + s * .4), (s * .4, .7, s * .22), m)

    def spiral(x, z, s, a, r):
        g = p.group((x, 0, z), (0, a, 0))
        m = mat.shell(r, gloss=.5)
        for i, (w, L) in enumerate(((1, .5), (.76, .42), (.5, .4), (.26, .36))):
            zz = z + s * (-.5 + i * .4)
            g.box((x, s * w * .36, zz), (s * w * .8, s * w * .7, s * L), m, rot=(0, 0, 45 * (i % 2)))
        g.cube((x - s * .2, .3, z - s * .85), (s * .5, s * .3, s * .3), mat.plain('#c98f76'))
    if v == 0:
        scallop(5.4, 6, 5, 24, SHELLC), spiral(11.4, 10, 3.6, -40, CREAMP), scallop(12, 4, 3, 130, CORAL_R), spiral(4.4, 12.6, 2.2, 70, STARP)
    elif v == 1:
        spiral(6.4, 7, 4.4, 34, STARP), scallop(12, 11.6, 4, -30, CREAMP), scallop(11, 4.6, 2.6, 60, SHELLC)
        p.cube((3, .05, 12), (1.8, .4, 1.8), mat.plain('#8fc0b0'), rot=(0, 20, 0))
    else:                                                            # hermit crab in a thimble-sized bell
        g = p.group((8, 0, 8), (0, 28, 0))
        bell(g.group((8, 2.6, 9), (62, 0, 0)), (8, 2, 9), 4, bellm, clapper=False)
        s = mat.shell('#b5694e', gloss=.5)
        g.cube((6.9, .8, 5), (2.2, 1.6, 2.4), s)
        for d in (-1, 1):
            g.cube((8 + d * .8 - .35, 2, 5), (.7, 1.5, .7), s), g.cube((8 + d * .8 - .5, 3.2, 4.8), (1, 1, 1), gull_).art('north', 'k', {'k': eye_}, at=(0, 0))
            g.limb((8 + d * 3, .3, 4.4), (8 + d * 1, 1.4, 5.6), .8, s), g.cube((8 + d * 1.8 - .8, .2, 2.8), (1.6, 1.4, 1.8), s)
        scallop(13, 4, 3, 100, SHELLC), scallop(3, 12.4, 3.4, 10, CREAMP)


@prop('tide_puddle', 'sealife', 'Kałuża po odpływie', 'Tide puddle', sound='wet_grass', shape=(1, 0, 1, 15, 1, 15), solid=False, variants=2)
def tide_puddle(p, v):
    w = mat.custom(mix(SEA, SEAGLASS, .3), fn=lambda t: (t.add(np.abs(t.noise(5, 5, 3, salt=3)) < .12, 1.3 * t.mat.st), t.add(1, .04)), level=.52, edge=0, ao=.2, gloss=0) if 0 else \
        mat.custom(SEA, fn=lambda t: t.add(np.abs(t.noise(5, 5, 3, salt=3)) < .12, 1.4 * t.mat.st), level=.56, edge=0, ao=.2)
    sh = ("""
        ....rrrrrr......
        ..rrwwwwwwrr....
        .rwwwwwwwwwwrr..
        .rwwsswwwwwwwwr.
        rwwwwwwwwwwwwwr.
        rwwwwwwwwwsswwwr
        rwwwwwwwwwwwwwwr
        .rwwwwwwwwwwwwwr
        .rwwwwwwwwwwwwr.
        ..rwwwsswwwwwwr.
        ..rrwwwwwwwwrr..
        ....rrrwwwrr....
        .......rrr......
    """, """
        ......rrrrr.....
        ....rrwwwwwrr...
        ..rrwwwwwwwwwr..
        .rwwwwwsswwwwr..
        .rwwwwwwwwwrr...
        rwwwwwwwwwr.....
        rwwsswwwwr......
        rwwwwwwwwr......
        .rwwwwwwwwrr....
        .rrwwwwwwwwwr...
        ...rrwwwswwwwr..
        .....rrwwwwwr...
        .......rrrrr....
    """)[v]
    p.card((0, .25, 1.5), sh, {'r': (ramp('#cdbd98'), '+0'), 'w': (SEA, '+0'), 's': (SEA, '+2')}, w, face='up', drop='down')
    if v == 0:                                                       # too shallow, but home
        p.fish((8, .9, 7), 5.4, silver, yaw=40, roll=0, belly=gull_), starfish(p, (13.4, 0, 12), 2.2, starp, 20)
    else:                                                            # a paper boat with ambitions
        g = p.group((6, .4, 6), (0, 34, 4))
        g.cube((4.4, .2, 4), (3.2, 1.2, 5), paper)
        for s in (-1, 1):
            g.cube((6 + s * 1.4 - .3, .4, 3.4), (.6, 2, 6.2), paper, rot=(0, 0, -s * 14))
        g.cube((5.8, 1, 5), (.4, 3.6, 3), paper, rot=(0, 0, 0)).paint('ew', lambda t: t.cut(np.abs(t.u - (t.w - 1) / 2) > (t.v + 1) * .5))
        scallop = mat.shell(SHELLC)
        p.box((12.6, .6, 12), (2.4, 1.2, 2), scallop, rot=(0, 30, 6))


if __name__ == '__main__':
    main(sys.argv[1:])
