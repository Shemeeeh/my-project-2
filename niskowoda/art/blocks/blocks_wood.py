"""Wet harbour timber, tarred boards, the wood of wrecked galleons."""
from blocks_lib import *

# --------------------------------------------------------------------------------------------------- harbour timber
# four boards of 4 px; the tone of a board that runs over the border is the same in all variants
TONE = [0, .6, -.5, .3]
#        board: end joint column or None, nails beside it
BOARDS = [((None, 0), (None, 0), (10, 0), (None, 0)), ((None, 0), (6, 0), (None, 0), (None, 0)), ((12, 0), (None, 0), (None, 0), (5, 0)), ((None, 0), (None, 0), (None, 0), (None, 0))]
GRAIN = [  # (board, x, row in board, length, step)
    [(0, 7, 1, 5, -1), (0, 0, 2, 3, -1), (1, 2, 1, 6, -1), (1, 10, 0, 4, 1), (2, 3, 1, 5, 1), (2, 13, 1, 4, -1), (3, 5, 1, 7, -1), (3, 14, 0, 4, 1)],
    [(0, 3, 1, 7, -1), (0, 12, 0, 3, 1), (1, 0, 1, 5, -1), (1, 10, 1, 4, -1), (2, 1, 1, 4, -1), (2, 8, 1, 6, -1), (3, 5, 1, 4, 1), (3, 10, 1, 4, -1)],
    [(0, 2, 1, 6, -1), (0, 14, 1, 3, 1), (1, 5, 1, 8, -1), (1, 0, 0, 3, 1), (2, 2, 1, 5, 1), (2, 10, 1, 4, -1), (3, 1, 1, 5, -1), (3, 11, 1, 4, 1)],
    [(0, 1, 1, 4, 1), (0, 8, 1, 6, -1), (1, 5, 1, 6, -1), (1, 13, 0, 3, 1), (2, 8, 1, 6, -1), (2, 0, 1, 3, 1), (3, 3, 1, 9, -1)],
]
KNOT = [(1, 7), (3, 12), (2, 7), (0, 5)]


def planks(v, mat='timber', base=3, wet=True, knots=True):
    c = Canvas(mat, base); c.soft = True
    for b in range(4):
        y = 4 * b
        c.rect(0, y, 16, 3, base + TONE[b])
        for x in range(16):
            c.add(x, y, .8); c.px(x, y + 3, 1)
        r = rng('board', v, b)
        for x in (3 + int(r.integers(4)), 9 + int(r.integers(5))): c.add(x, y, -.8)
        j, _ = BOARDS[v][b]
        if j is not None:
            for k in range(3): c.px(j, y + k, 1.5)
            c.add(j + 1, y + 1, .5); c.add(j + 1, y + 2, .5)
            for x in (j - 2, j + 2): c.px(x, y + 1, 2, 'iron')
    for b, x, row, n, s in GRAIN[v]:
        for k in range(n):
            if BOARDS[v][b][0] is not None and (x + k) % 16 in [(BOARDS[v][b][0] + d) % 16 for d in (-2, 0, 2)]: continue
            c.add(x + k, 4 * b + row, .6 * s if s > 0 else -.7)
    if knots:
        b, x = KNOT[v]
        c.px(x, 4 * b + 1, 1.5, mat); c.px(x + 1, 4 * b + 1, 2, mat); c.add(x + 1, 4 * b, -.6); c.add(x, 4 * b + 2, -.8); c.add(x - 1, 4 * b + 1, -.6)
    return c


def beam_side(v, mat='timber'):
    """squared post: lit left arris, long drying checks"""
    c = Canvas(mat, 3); c.soft = True
    prof = [4.6, 4, 3.5, 3, 3, 3.4, 3, 3, 3, 3.4, 3, 3, 2.6, 3, 2.4, 1.4]
    for x in range(16): c.rect(x, 0, 1, 16, prof[x])
    checks = [[(5, 1, 7), (10, 8, 6), (12, 2, 4)], [(4, 9, 6), (8, 1, 8), (11, 11, 4)], [(6, 5, 7), (12, 7, 6), (9, 0, 3)]][v]
    for x, y, n in checks:
        for k in range(n): c.px(x, y + k, 1.5 if 0 < k < n - 1 else 2.2); c.add(x + 1, y + k, .6)
    for x, y, n in [[(2, 3, 5), (7, 10, 4), (13, 9, 5)], [(2, 9, 5), (6, 3, 4), (13, 2, 6)], [(3, 1, 4), (10, 11, 4), (2, 10, 4)]][v]:
        for k in range(n): c.add(x, y + k, .5)
    return c


def beam_end(mat='timberend', rim='timber'):
    c = Canvas(mat, 3)
    for y in range(16):
        for x in range(16):
            r = max(abs(x - 7.2), abs(y - 7.8)) * .55 + math.hypot(x - 7.2, y - 7.8) * .45
            k = int(r / 1.45)
            c.px(x, y, (2, 4, 3, 4, 3, 4)[min(k, 5)])
    for p in ([(8, 7), (11, 5), (13, 4)], [(6, 9), (4, 12)], [(7, 6), (6, 3)]): c.line(p, 1)
    for i in range(16):
        for x, y in ((i, 0), (0, i)): c.px(x, y, 4, rim)
        for x, y in ((i, 15), (15, i)): c.px(x, y, 1, rim)
    return c


TRAP = '''
5555555555555555
5444144441444413
5344143441434413
2222222222222221
5544444444444443
4333333333333332
1444144441444411
5444144341444413
5444134441443413
5434144441444413
1444144441444411
5544444444444443
4333333333333332
2222122221222221
5444144441344413
4333133331333312'''


def trapdoor():
    c = Canvas('timber', 3); c.stamp(TRAP, 0, 0, mat='timber')
    for y in (4, 11):                                                   # two battens with nails and a rope pull
        for x in (2, 7, 12): c.px(x, y + (0 if y == 4 else 0), 5, 'iron'); c.px(x, y + 1, 1, 'iron')
    c.stamp('''
.rr.
r..r
r..r
.RR.''', 6, 7, {'r': ('rope', 4), 'R': ('rope', 3)})
    return c


# ----------------------------------------------------------------------------------------------------- tarred boards
def tarred(v, vertical=True):
    """upright boards, brushed with pitch: thick, glossy on the edge, runs of tar"""
    c = Canvas('tar', 2); c.soft = True
    edges = [0, 4, 8, 12]
    tone = [0, .5, -.3, .3]
    for b, x in enumerate(edges):
        c.rect(x, 0, 3, 16, 2.5 + tone[b])
        for y in range(16): c.add(x, y, 1); c.px(x + 3, y, .4); c.add(x + 2, y, -.5)
    r = rng('tar', v)
    for b, x in enumerate(edges):                                        # gloss: broken bright streaks on the lit arris
        y, n = int(r.integers(16)), 2 + int(r.integers(3))
        if (b + v) % 2 == 0:
            for k in range(n): c.px(x, y + k, 4.5 if k else 5)
        y = int(r.integers(16))
        for k in range(3 + int(r.integers(4))): c.add(x + 1, y + k, -.6 if (b + v) % 3 else .6)
    j = [(1, 5), None, (2, 10), None][v]                                  # a butt joint now and then
    x = edges[j[0]] if j else 0
    for k in range(3 if j else 0): c.px(x + k, j[1], .4); c.add(x + k, j[1] + 1, .8)
    if j: c.px(x + 1, j[1] - 2, 3.5, 'iron'); c.px(x + 1, j[1] + 3, 3.5, 'iron')
    if not vertical:
        c.m, c.l = np.rot90(c.m).copy()[::-1], np.rot90(c.l).copy()[::-1]
    return c


# -------------------------------------------------------------------------------------------------------- galleons
def hull(v):
    """broad strakes, treenails, oakum in the seams"""
    c = Canvas('hull', 3); c.soft = True
    for b, t in enumerate((0, .5)):
        y = 8 * b
        c.rect(0, y, 16, 7, 3 + t)
        for x in range(16):
            c.add(x, y, 1); c.add(x, y + 6, -.6); c.px(x, y + 7, .5)
        for x in ((3, 11) if b else (7,)): c.px(x + v % 3, y + 7, 2, 'rope'); c.px(x + 1 + v % 3, y + 7, 1, 'rope')       # oakum
    long_ = [[(1, 3, 9, 3, -.7), (5, 4, 13, 5, -.5), (0, 11, 7, 10, -.7), (9, 12, 15, 12, -.5)],
             [(4, 2, 12, 2, -.6), (0, 5, 6, 4, -.7), (3, 10, 10, 11, -.6), (8, 13, 14, 13, .5)],
             [(2, 4, 8, 3, -.7), (9, 5, 15, 5, .5), (5, 12, 13, 11, -.7), (0, 10, 3, 10, -.5)],
             [(6, 3, 14, 4, -.7), (0, 2, 4, 2, .5), (1, 12, 8, 12, -.6), (9, 10, 14, 10, -.7)]][v]
    for x0, y0, x1, y1, d in long_: c.line([(x0, y0), (x1, y1)], d=d)
    j = [(4, None), (None, 10), (12, 5), (None, None)][v]
    for b, x in enumerate(j):
        y = 8 * b
        if x is None: continue
        for k in range(7): c.px(x, y + k, 1)
        for k in range(1, 6): c.add(x + 1, y + k, .7)
        for dx in (-2, 2):
            for yy in (1, 5): c.px(x + dx, y + yy, 4, 'iron'); c.px(x + dx, y + yy + 1, 1)
    for b, x in enumerate(j):
        if x is None:
            x = (7, 13)[b] if v != 3 else (11, 5)[b]
            c.px(x, 8 * b + 3, 1)
    if v == 3: c.px(3, 4, 1); c.px(4, 4, 1); c.px(3, 5, 1.5); c.add(4, 3, -.6); c.add(2, 4, -.6); c.add(5, 5, .8)   # shipworm
    if v == 2:                                                             # a few barnacles
        for x, y in ((6, 14), (4, 13), (7, 12)): c.px(x, y, 5, 'bone'); c.px(x + 1, y, 3, 'bone')
    return c


def rib(v):
    c = beam_side((1, 2)[v], 'hull')
    for x in ((5,), (10,))[v]:
        c.px(x, 3 if v else 11, 4.5, 'iron'); c.px(x, (3 if v else 11) + 1, 3, 'iron'); c.px(x + 1, (3 if v else 11) + 1, 1); c.px(x + 1, 3 if v else 11, 3.5, 'iron')
    return c


def trim(v):
    """painted rubbing strake with a carved rope moulding, paint coming off"""
    c = Canvas('hull', 3); c.soft = True
    for y, (m, l) in enumerate([('hull', 4.5), ('hull', 3), ('hull', 1), ('cream', 5), ('cream', 4), ('cream', 3), ('paint', 1), ('paint', 4.6), ('paint', 4), ('paint', 4),
                                ('paint', 4), ('paint', 3.4), ('paint', 1.6), ('hull', 4), ('hull', 3), ('hull', 1)]):
        c.rect(0, y, 16, 1, l, m)
    for x in range(0, 16, 4):                                             # rope moulding
        c.px(x, 3, 3, 'cream'); c.px(x + 3, 4, 3, 'cream'); c.px(x + 2, 5, 2, 'cream'); c.px(x + 1, 3, 6, 'cream'); c.px(x + 3, 5, 2, 'cream'); c.px(x, 4, 5, 'cream')
    worn = [[0, 0, 1, 3, 3, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 3, 3, 4, 2, 0, 0], [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 2, 1, 0, 0, 0]][v]
    for x, n_ in enumerate(worn):                                         # paint gone from the lower edge up
        for k in range(n_): c.px(x, 12 - k, 3.4 if k else 2, 'hull')
        if n_: c.px(x, 12 - n_, 5, 'paint')
    r = rng('trim', v)
    for k in range(2):
        x, y = int(r.integers(14)), 8 + int(r.integers(3))
        if c.m[y, x] == MID['paint']:
            for i in range(3): c.add(x + i, y, .6)
    return c


def build(S):
    n = lambda i: f'_{i}' if i else ''
    S.cur = 'timber'
    kw = dict(sound='wood')
    t = [S.texture('timber_planks' + n(i), planks(i)) for i in range(4)]
    full = S.cube('timber_planks', 'Mokre deski portowe', 'Harbour Timber Planks', t, **kw)
    end = S.texture('timber_beam_end', beam_end())
    S.pillar('timber_beam', 'Belka portowa', 'Harbour Timber Beam', [S.texture('timber_beam' + n(i), beam_side(i)) for i in range(3)], [end], **kw)
    S.stairs('timber_stairs', 'Schody z mokrych desek', 'Harbour Timber Stairs', t[:2], **kw)
    S.slab('timber_slab', 'Płyta z mokrych desek', 'Harbour Timber Slab', t, full, **kw)
    fence(S, 'timber_fence', 'Płot portowy', 'Harbour Timber Fence', NS + 'timber_beam', end, t[0], **kw)
    S.trapdoor('timber_trapdoor', 'Klapa portowa', 'Harbour Trapdoor', S.texture('timber_trapdoor', trapdoor()), render='solid', **kw)

    up = [S.texture('tarred_planks' + n(i), tarred(i)) for i in range(4)]
    fl = [S.texture('tarred_planks_top' + n(i), tarred(i, False)) for i in range(2)]
    tx = [{'side': up[i], 'end': fl[i % 2]} for i in range(4)]
    full = S.cube('tarred_planks', 'Smołowane deski', 'Tarred Planks', tx, model='cube_column', **kw)
    st = [{'bottom': fl[i % 2], 'top': fl[i % 2], 'side': up[i]} for i in range(4)]
    S.stairs('tarred_stairs', 'Smołowane schody', 'Tarred Stairs', st[:2], **kw)
    S.slab('tarred_slab', 'Smołowana płyta', 'Tarred Slab', st, full, **kw)

    S.cur = 'wrack'
    t = [S.texture('hull_planks' + n(i), hull(i)) for i in range(4)]
    full = S.cube('hull_planks', 'Poszycie galeonu', 'Galleon Hull Planks', t, weights=[3, 3, 1, 3], **kw)
    S.pillar('hull_rib', 'Wręga galeonu', 'Galleon Rib', [S.texture('hull_rib' + n(i), rib(i)) for i in range(2)], [S.texture('hull_rib_end', beam_end('hull', 'hull'))], **kw)
    S.cube('hull_trim', 'Malowana listwa galeonu', 'Painted Galleon Trim', [{'side': S.texture('hull_trim' + n(i), trim(i)), 'end': t[i]} for i in range(3)], model='cube_column', **kw)
    S.stairs('hull_stairs', 'Schody z wraku', 'Galleon Hull Stairs', t[:2], **kw)
    S.slab('hull_slab', 'Płyta z wraku', 'Galleon Hull Slab', t, full, **kw)


def fence(S, id, pl, en, side, end, rail, **kw):
    """post with a sawn cap and a rope lashing, two rails"""
    rope = S.texture('rope_lashing', lashing())
    f = lambda uv, t, **k: {'uv': uv, 'texture': t, **k}
    post = [{'from': [6, 0, 6], 'to': [10, 16, 10], 'faces': {
                'down': f([6, 6, 10, 10], '#end', cullface='down'), 'up': f([6, 6, 10, 10], '#end', cullface='up'),
                **{d: f([4, 0, 8, 16], '#side') for d in ('north', 'south', 'west', 'east')}}},
            {'from': [5.5, 9, 5.5], 'to': [10.5, 12, 10.5], 'faces': {
                'down': f([5, 5, 10, 10], '#rope'), 'up': f([5, 5, 10, 10], '#rope'), **{d: f([5, 6, 10, 9], '#rope') for d in ('north', 'south', 'west', 'east')}}}]
    arm = [{'from': [7, y, 0], 'to': [9, y + 3, 6], 'faces': {
                'down': f([0, 13, 6, 15], '#rail', rotation=90), 'up': f([0, 4, 6, 6], '#rail', rotation=90), 'north': f([6, 6, 8, 9], '#end', cullface='north'),
                'west': f([0, v, 6, v + 3], '#rail'), 'east': f([0, v, 6, v + 3], '#rail')}} for y, v in ((12, 4), (5, 8))]
    tx = {'particle': rail, 'side': side, 'end': end, 'rope': rope, 'rail': rail}
    p, a = S.model(id + '_post', None, tx, post), S.model(id + '_side', None, tx, arm)
    mp = [{'apply': {'model': p}}] + [{'apply': {'model': a, **({'y': y} if y else {})}, 'when': {d: 'true'}} for d, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270))]
    S.state(id, {'multipart': mp})
    back = [{'from': [q['from'][0], q['from'][1], 10], 'to': [q['to'][0], q['to'][1], 16], 'faces': {('south' if k == 'north' else k): v for k, v in q['faces'].items()}} for q in arm]
    S.item(id, S.model(id + '_inventory', 'fence_inventory', {**tx, 'texture': rail}, post + arm + back))
    S.block(id, 'fence', pl, en, **kw)


def lashing():
    c = Canvas('rope', 3)
    for y in range(16):
        for x in range(16): c.px(x, y, (5, 4, 2)[(y + (x // 3)) % 3])
    return c
