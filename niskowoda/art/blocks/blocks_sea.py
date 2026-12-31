"""The halted wave: water that stopped in the middle of falling. Still on purpose: no animation."""
from blocks_lib import *


def caustic(key, n, sx=1., sy=.55, thr=.55):
    """light net on standing water: gaps of a stretched distance diagram, drawn as calm open curves"""
    k, v = key
    P = rng('ca', k).random((n + 4, 2)) * 16                              # stones of the net near the border are common property
    near = (np.minimum(P, 16 - P) < 3.6).any(1)
    P = np.concatenate([P[near], rng('ca', k, v).random((max(n - 2, 2), 2)) * 8 + 4])
    ys, xs = np.mgrid[0:16, 0:16] + .5
    d = np.sort(np.stack([np.hypot(((np.abs(xs - p[0]) + 8) % 16 - 8) * sx, ((np.abs(ys - p[1]) + 8) % 16 - 8) * sy) for p in P]), 0)
    e = d[1] - d[0]
    return e < thr, e


def water(mat, lv, alpha, v, key, n=5, d=.5):
    c = Canvas(mat, lv); c.soft = True; c.a[:] = alpha
    c.on(shared(key, v, (3, 4), .3, 10), d=-.5)
    m, e = caustic((key, v), n)
    c.on(clean(m, 4), d=d)
    r = rng('streak', key, v)
    for i in range(2):                                                    # long threads of light, falling
        x, y, h = int(r.integers(16)), int(r.integers(16)), 5 + int(r.integers(6))
        for k in range(h): c.add(x + (k > h * .6), y + k, .5)
    return c


def lace(v):
    """a net of foam with round windows of water"""
    c = Canvas('foam', 3.6); c.soft = True; c.a[:] = 250
    f = patches(('lace', v), 4, .3, 6); c.on(f, d=.6)
    for i, (x, y, R) in enumerate(pack(('lace', v), [3.4, 3, 2.6, 2.3, 2.3, 1.9, 1.9, 1.6, 1.6, 1.3, 1.3, 1.1, 1.1, .8, .8, .8], .55, 900)):
        m, d, s = disc(x, y, R)
        c.on(m, lv=3.2, mat='water', a=205)
        c.on(m & (edge(m, 0, -1) | edge(m, -1, 0)), lv=2.4)                 # shadow the net throws into the window
        c.on(~m & shift(m, 0, 1), d=.8); c.on(~m & shift(m, 0, -1) & (c.m == MID['foam']), d=-.9)
    c.on((c.m == MID['foam']) & (c.l < 2), lv=2)
    return c


def bubbles(v):
    """heaped foam: soft round heads"""
    c = Canvas('foam', 2.6); c.soft = True; c.a[:] = 252
    for i, (x, y, R) in enumerate(pack(('bub', v), [3.6, 3.2, 3, 2.6, 2.6, 2.2, 2.2, 1.8, 1.8, 1.5, 1.5, 1.2, 1.2, 1.2], -.55, 900)):
        m, d, s = disc(x, y, R)
        c.on(m, lv=4.4); c.l[m] -= np.clip(s[m], -1, 1) * 1.5
    c.l = np.clip(c.l, 1.5, 6)
    return c


def crest(v):
    """foam above, tongues of foam running down into the water"""
    c = lace(v); b = bubbles(v)
    L = [6, 7, 8, 7, 6, 5, 6, 8, 10, 11, 9, 7, 6, 5, 5, 6]
    for x in range(16):
        n = L[(x + 7 * v) % 16] if v < 2 else L[15 - x]
        for y in range(n): c.m[y, x], c.l[y, x], c.a[y, x] = b.m[y, x], b.l[y, x], 252
        c.px(x, n, max(c.l[n, x] - 1.2, 1.5) if c.m[n, x] == MID['foam'] else 1.8)
        c.px(x, n - 1, 3.2, 'foam')
    return c


def build(S):
    n = lambda i: f'_{i}' if i else ''
    T = lambda name, cs: [S.texture(name + n(i), c) for i, c in enumerate(cs)]
    S.cur = 'wave'
    kw = dict(kind='glass', render='translucent', translucent=True, sound='glass', hardness=5)
    kv = {k: v for k, v in kw.items() if k not in ('kind', 'translucent')}
    S.upright('wave_abyss', 'Zatrzymana fala: głębia', 'Halted Wave: Abyss', T('wave_abyss', [water('deep', 2, 238, i, 'abyss', 4) for i in range(3)]), **kv)
    S.upright('wave_deep', 'Zatrzymana fala: toń', 'Halted Wave: Deep', T('wave_deep', [water('deep', 3.5, 222, i, 'deep', 5) for i in range(4)]), **kv)
    S.upright('wave_mid', 'Zatrzymana fala: półcień', 'Halted Wave: Half-Light', T('wave_mid', [water('water', 2, 210, i, 'mid', 5, .6) for i in range(4)]), **kv)
    S.upright('wave_glass', 'Zatrzymana fala: szkło', 'Halted Wave: Glass', T('wave_glass', [water('water', 3, 200, i, 'glass', 5, .7) for i in range(4)]), **kv)
    S.upright('wave_pale', 'Zatrzymana fala: przebłysk', 'Halted Wave: Glimmer', T('wave_pale', [water('water', 3.9, 190, i, 'pale', 6, .8) for i in range(4)]), **kv)
    S.cube('wave_lace', 'Zatrzymana fala: koronka', 'Halted Wave: Foam Lace', T('wave_lace', [lace(i) for i in range(3)]), **kw)
    top = T('wave_foam', [bubbles(i) for i in range(3)])
    S.cube('wave_foam', 'Zatrzymana piana', 'Halted Foam', top, **kw)
    S.cube('wave_crest', 'Zatrzymana fala: grzywa', 'Halted Wave: Crest', [{'side': s, 'top': top[i], 'bottom': NS + 'wave_lace'} for i, s in enumerate(T('wave_crest', [crest(i) for i in range(3)]))], model='cube_bottom_top', **kw)
