"""What the builders of the town still asked for: sand between wet and dry, cloth for sails and awnings, organ pipes, books that
spent 80 years under water, and a ceiling full of tiny lights for the crypt."""
from blocks_lib import *
from blocks_ground import big_slab, calm, grains, strata, ROT
from blocks_wood import planks
from blocks_stone import crypt, emissive_cube


def damp(v):
    c = calm('damp', 3.4, 'damp', v, .24, .16); grains(c, ('damp', v), 5)
    for x, y in patch_edge(v): c.px(x, y, 3, 'sand')                       # first dry grains
    return c


def patch_edge(v):
    r = rng('dry', v)
    return [(int(r.integers(16)), int(r.integers(16))) for _ in range(5)]


# ------------------------------------------------------------------------------------------------------------ cloth
def cloth(mat, v, lv=4., seam=True):
    """canvas in panels: a lapped seam with stitches every 16 texels, soft folds that run down"""
    c = Canvas(mat, lv); c.soft = True
    for x in range(16):
        d = .32 * math.sin((x + v * 5) / 16 * 2 * math.pi) + .16 * math.sin((x * 2 + v * 3) / 16 * 2 * math.pi + 1)
        for y in range(16): c.add(x, y, d)
    c.on(patches((mat, 'weather', v), 4, .16, 8), d=-.5)
    for y in range(16):
        for x in range(16):
            if (x * 3 + y * 5) % 16 == 0: c.add(x, y, -.35)                # coarse weave
    if seam:
        for y in range(16):
            c.add(0, y, -1); c.add(1, y, .6)
            if y % 4 == 1: c.add(1, y, -1.2)
    if v == 2:                                                             # somebody mended it
        c.rect(6, 5, 6, 6, d=-.6)
        for i in range(6):
            if i % 2 == 0: c.add(6 + i, 5, -1); c.add(6 + i, 10, -1); c.add(6, 5 + i, -1); c.add(11, 5 + i, -1)
    return c


# ------------------------------------------------------------------------------------------------------ organ pipes
ROUND = (1.0, 2.6, 4.2, 5.6, 5.0, 4.0, 3.0, 1.8)


def pipes(mouth=False, v=0):
    """two tin pipes side by side"""
    c = Canvas('tin', 3); c.soft = True
    for k in range(2):
        for i, l in enumerate(ROUND):
            for y in range(16): c.px(k * 8 + i, y, l)
        for y in (3, 4) if (k + v) % 2 else (10,):                         # tarnish follows the metal around
            for i in range(1, 7): c.add(k * 8 + i, y, -.45)
        if mouth:
            m = k * 8
            for j, row in enumerate(('..44..', '.4554.', '455554', '111111', '011110', '666666', '.5555.', '..33..')):
                for i, ch in enumerate(row):
                    if ch != '.': c.px(m + 1 + i, 4 + j, float(ch), 'bronze' if j in (5, 6) else 'tin')
    return c


def pipe_end():
    c = Canvas('tar', 1.4); c.soft = True
    for k in (0, 8):
        for q in (0, 8):
            for y in range(8):
                for x in range(8):
                    r = math.hypot(x - 3.5, y - 3.5)
                    if 2.7 < r < 4.1: c.px(k + x, q + y, 5 if x + y < 7 else 3.2, 'tin')
                    elif r <= 2.7: c.px(k + x, q + y, .5, 'tar')
    return c


# ------------------------------------------------------------------------------------------------------------ books
SPINES = [('plum', 3), ('glaze', 2.6), ('barrel', 3.4), ('moss', 2.6), ('bone', 3), ('hull', 3.4), ('paint', 2.6), ('mauve', 3), ('sand', 2.6)]


def books(v):
    """two shelves; swollen spines, one leans, one is missing, one became a home"""
    c = Canvas('timber', 1); c.soft = True; r = rng('books', v)
    for s in range(2):
        y0 = s * 8
        c.rect(0, y0 + 7, 16, 1, 3.4, 'timber'); c.rect(0, y0, 16, 7, .4, 'tar')
        x = 0; gap = int(r.integers(4, 11))
        while x < 16:
            w = int(r.choice([2, 2, 3])); w = min(w, 16 - x)
            if x <= gap < x + w and (v + s) % 2 == 0:
                if v == 0: c.stamp('.6.\n565\n454', x, y0 + 4, mat='shell')
                x += w; continue
            m, l = SPINES[int(r.integers(len(SPINES)))]; top = int(r.integers(0, 3)); h = 7 - top
            c.rect(x, y0 + top, w, h, l, m)
            for j in range(h): c.add(x, y0 + top + j, .7); c.add(x + w - 1, y0 + top + j, -1.1)
            c.add(x, y0 + top, .5)
            if w > 1:
                b = y0 + top + 2
                for i in range(w - 1): c.px(x + i, b, 4.6, 'bronze' if r.integers(2) else 'bone')
                if r.integers(2) and h > 5: c.px(x, b + 2, 4, 'bone')
            x += w
        if v == 2 and s == 0:                                              # weed found its way in
            for x, n in ((3, 4), (4, 6), (11, 3)):
                for j in range(n): c.px(x, y0 + j, 3 + (j % 2) * .8, 'kelp')
    for y in range(16): c.add(0, y, -.4)
    return c


# ------------------------------------------------------------------------------------------------------------ stars
STARS = [[(3, 4, 6), (11, 2, 3), (8, 9, 4), (14, 12, 5), (5, 13, 2)], [(12, 5, 6), (6, 2, 3), (2, 10, 4), (9, 13, 2)],
         [(7, 7, 6), (13, 3, 2), (3, 13, 5), (10, 14, 3), (2, 2, 3)], [(4, 6, 4), (12, 11, 6), (9, 3, 2)]]


def stars(v):
    """the night sky under the earth: single lights in dark stone, the biggest with four rays"""
    c = crypt(v); c.l -= .5; o = Canvas('plankton', 0); o.a[:] = 0
    def dot(x, y, lv):
        c.px(x, y, lv, 'plankton'); o.px(x, y, lv, 'plankton', 255)
    for x, y, b in STARS[v]:
        if b >= 5:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): dot(x + dx, y + dy, 2)
            if b == 6:
                for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)): dot(x + dx, y + dy, 0)
        dot(x, y, b)
    return c, o


def stained(mat, v):
    c = big_slab(v)
    c.m[np.isin(c.m, [MID[k] for k in ('pave', 'paveblue', 'paverose')])] = MID[mat]
    return c


def boards(mat, v, lv=4.):
    """upright painted boards of a beach cabin; the paint gave up at the lower ends"""
    p = planks(v, mat, lv, wet=False); c = p.copy()
    c.m, c.l = p.m.T.copy(), p.l.T.copy()
    c.l[c.l <= 1.6] = 2.2                                                  # shallow joints, this is paint
    r = rng('chips', mat, v)
    nail = c.m == MID['iron']; c.m[nail] = MID[mat]; c.l[nail] = 1.8
    if v != 1:                                                             # one longer chip along the grain
        x, y = int(r.integers(4)) * 4 + 1, int(r.integers(8, 13))
        for j in range(3): c.px(x, y + j, 3.6, 'timber')
        c.px(x + 1, y + 1, 4, 'timber')
    return c


def build(S):
    n = lambda i: f'_{i}' if i else ''
    S.cur = 'extra'
    d = [S.texture('damp_sand' + n(i), damp(i)) for i in range(3)]
    ds = [S.texture('damp_sand_side' + n(i), strata(i, 'damp', 3.2)) for i in range(2)]
    S.cube('damp_sand', 'Wilgotny piasek', 'Damp Sand', [{'top': t, 'side': ds[i % 2], 'bottom': d[0]} for i, t in enumerate(d)], rot=ROT, model='cube_bottom_top', sound='sand', hardness=.8)
    for id, mat, lv, pl, en in (('sailcloth', 'sail', 4.2, ('Płótno żaglowe', 'Schody z płótna żaglowego', 'Płyta z płótna żaglowego'), ('Sailcloth', 'Sailcloth Stairs', 'Sailcloth Slab')),
                                ('teal_cloth', 'tealcloth', 3.4, ('Morskie płótno', 'Schody z morskiego płótna', 'Płyta z morskiego płótna'), ('Teal Cloth', 'Teal Cloth Stairs', 'Teal Cloth Slab')),
                                ('brick_cloth', 'brickcloth', 3.4, ('Ceglaste płótno', 'Schody z ceglastego płótna', 'Płyta z ceglastego płótna'), ('Brick Cloth', 'Brick Cloth Stairs', 'Brick Cloth Slab')),
                                ('rose_cloth', 'rosecloth', 3.6, ('Różowe płótno', 'Schody z różowego płótna', 'Płyta z różowego płótna'), ('Rose Cloth', 'Rose Cloth Stairs', 'Rose Cloth Slab'))):
        kw = dict(sound='wool', hardness=.8)
        t = [S.texture(id + n(i), cloth(mat, i, lv)) for i in range(3)]
        full = S.cube(id, pl[0], en[0], t, weights=[4, 4, 1], **kw)
        S.stairs(id + '_stairs', pl[1], en[1], t[:2], **kw)
        S.slab(id + '_slab', pl[2], en[2], t[:2], full, **kw)
    e = S.texture('organ_pipe_end', pipe_end())
    S.pillar('organ_pipe', 'Piszczałki organów', 'Organ Pipes', [S.texture('organ_pipe' + n(i), pipes(False, i)) for i in range(2)], [e], sound='copper', hardness=2)
    S.pillar('organ_pipe_mouth', 'Piszczałki organów z wargą', 'Organ Pipes with Mouths', [S.texture('organ_pipe_mouth', pipes(True))], [e], sound='copper', hardness=2)
    S.cube('drowned_books', 'Utopione książki', 'Drowned Books', [{'side': S.texture('drowned_books' + n(i), books(i)), 'end': NS + 'timber_planks'} for i in range(4)], model='cube_column', sound='wood', hardness=1.5)
    emissive_cube(S, 'crypt_stars', 'Kamień krypty z gwiazdami', 'Starlit Crypt Stone', [(S.texture('crypt_stars' + n(i), a), S.texture('crypt_stars_glow' + n(i), b)) for i, (a, b) in enumerate(stars(i) for i in range(4))], light=5, sound='deepslate_bricks', hardness=3)
    for id, mat, pl, en in (('paving_rose', 'stainrose', 'Płyty z różowym światłem', 'Rose-Lit Slabs'), ('paving_teal', 'stainteal', 'Płyty z morskim światłem', 'Sea-Lit Slabs'), ('paving_gold', 'staingold', 'Płyty ze złotym światłem', 'Gold-Lit Slabs')):
        S.cube(id, pl, en, [S.texture(id + n(i), stained(mat, i)) for i in range(3)], sound='stone', hardness=2)
    for id, mat, lv, pl, en in (('boards_cream', 'cream', 3.6, 'Kremowe deski kabiny', 'Cream Cabin Boards'), ('boards_teal', 'paint', 3.8, 'Morskie deski kabiny', 'Teal Cabin Boards'), ('boards_rose', 'rose', 3.8, 'Różowe deski kabiny', 'Rose Cabin Boards')):
        S.cube(id, pl, en, [S.texture(id + n(i), boards(mat, i, lv)) for i in range(3)], sound='wood', hardness=1.5)
