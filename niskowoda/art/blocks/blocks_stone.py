"""Cathedral stone, stained glass and the crypt."""
from blocks_lib import *


# ----------------------------------------------------------------------------------------------------- cathedral
VEIN = [[[(1, 4), (4, 4), (6, 5), (10, 5)], [(8, 11), (11, 10), (14, 10)]],
        [[(5, 2), (8, 3), (10, 3)], [(1, 9), (3, 9), (6, 10)], [(10, 13), (13, 13)]],
        [[(9, 7), (12, 6), (14, 6)], [(2, 13), (5, 12), (7, 12)]],
        [[(2, 2), (4, 2)], [(6, 8), (9, 8), (11, 9)]]]


def slate(v, mat='cath', lv=3):
    """dark smooth stone with long quiet strata"""
    c = Canvas(mat, lv); c.soft = True
    c.on(shared('slate', v, (5, 2), .26, 8), d=-.5)
    c.on(shared('slateh', v, (6, 2), .14, 6), d=.5)
    for i, p in enumerate(VEIN[v]):
        t = c.line(p, d=1 if i == 0 else .5)
        for x, y in t[1:-1:2]: c.add(x, y + 1, -.5)
    return c


CATH_LAY = [((15,), (7,)), ((15,), (4, 11)), ((7, 15), (7,)), ((9, 15), (6,))]


def cut_stone(c, x, y, w, h, lv, key, mat='cath'):
    """drafted margin round a tooled face"""
    r = rng('cut', key)
    c.rect(x, y, w, h, lv, mat)
    for i in range(x, x + w): c.add(i, y, 1); c.add(i, y + h - 1, -1)
    for j in range(y + 1, y + h - 1): c.add(x, j, .6); c.add(x + w - 1, j, -.6)
    c.add(x, y + h - 1, -.6); c.add(x + w - 1, y, -1.4); c.add(x, y, .4)
    for k in range(max(1, w // 5)):         # chisel marks lean the same way everywhere
        i = x + 2 + k * 5 + int(r.integers(3)); j = y + 2 + int(r.integers(2))
        if i < x + w - 2:
            c.add(i, j, .6); c.add(i - 1, j + 1, .6)
            if r.integers(2): c.add(i, j + 1, -.6)


def cath_bricks(v):
    c = Canvas('cath', 1); c.soft = True
    top, low = CATH_LAY[v]
    x = 0
    tone = [(0, 0), (0, 0), (.5, -.5), (-.5, 0)][v]
    for i, j in enumerate(top):
        cut_stone(c, x, 0, j - x, 7, 3 + tone[i], ('t', v, i)); x = j + 1
    for i, j in enumerate(low[1:]):
        cut_stone(c, low[0] + 1, 8, j - low[0] - 1, 7, 3.5, ('l', v))
    j = low[-1]; n = 16 - j - 1 + low[0]
    c2 = c.copy(); cut_stone(c, j + 1, 8, n, 7, 3, 'seam')
    for i in (14, 15, 0, 1):
        for k in range(9, 14): c.px(i, k, 3)
    return c


ARCH = '''
5555555555555555
4444444444444444
2222222222222222
3444443223444443
3444430110344443
3444301551034443
3443015555103443
3430015543100343
3430055543300343
3430055543300343
3430155443310343
3430555544333043
3432222222222243
3443000430003443
3444555555555443
2222222222222222'''
ROSE = '''
5555555555555555
5444444444444443
5433333333333342
5433321111233342
5433210550123342
5432105544012342
5421105444011242
5410550110550142
5415544154544042
5415444044444042
5410440110440142
5421105544011242
5432105444012342
5433210440123342
5433321111233342
3222222222222222'''


def carved(a):
    c = Canvas('cath', 3); c.stamp(a, 0, 0, mat='cath'); return c


def shafts(v):
    prof = [1, 3, 5, 4, 3, 1, 2, 4, 5, 5, 4, 3, 1, 3, 5, 3]
    c = Canvas('cath', 3)
    for x in range(16): c.rect(x, 0, 1, 16, prof[x])
    for x in range(16): c.add(x, 15, -1); c.add(x, 0, .6 if prof[x] > 3 else 0)
    for x, y, n in (((2, 4, 3), (9, 9, 4), (14, 7, 2)), ((3, 10, 2), (8, 3, 3), (13, 11, 3)))[v]:
        for j in range(n): c.add(x, y + j, -1)
    return c


def shaft_end():
    c = Canvas('cath', 2)
    for y in range(16):
        for x in range(16):
            r = math.hypot(x - 7.5, y - 7.5)
            c.px(x, y, 4 if r < 2 else 3 if r < 5 else 4.6 if r < 6.2 and x + y < 15 else 3.4 if r < 6.2 else 3 if r < 7.4 else 2)
    return c


# -------------------------------------------------------------------------------------------------- stained glass
def glass_canvas(mat): c = Canvas(mat, 3); c.a[:] = 212; return c


def lead(c, pts):
    for x, y in pts: c.px(x, y, 1, 'lead', 255)


def frame(c):
    for i in range(16):
        for x, y in ((i, 0), (i, 15), (0, i), (15, i)): c.px(x, y, 2 if (x == 0 or y == 0) else 1, 'lead', 255)


def glass_bell():
    c = glass_canvas('glassdeep')
    for y in range(16):
        for x in range(16):
            u, w = (x + y - 7) // 4, (x - y + 8) // 4
            c.px(x, y, 3 + (u + w) % 2, ('glassdeep', 'glassmoss', 'glasscream', 'glassmoss')[(u * 3 + w) % 4])
            if (x + y - 7) % 4 == 0 or (x - y + 8) % 4 == 0: c.px(x, y, 2, 'lead', 235)
    a = '''
.....oooo.....
....oo66oo....
.....oooo.....
....o5544o....
...o565443o...
...o565443o...
..o55654433o..
..o55654433o..
..o55654433o..
.o5555544433o.
.oooooooooooo.
o665555544433o
oooooo54oooooo
.....o43o.....
......oo......'''
    c.stamp(a, 1, 1, {'o': ('lead', 1, 255), '6': ('glassrose', 6, 220), '5': ('glassrose', 4, 220), '4': ('glassplum', 4, 220), '3': ('glassplum', 3, 220)})
    frame(c); return c


def glass_wave():
    c = glass_canvas('glasscream')
    a = '''
ccccccrrrrrrrrrr
cccccorrrrrrrrrr
ccccorrrrooooorr
ooooorrroffffFoo
rrrrrrroffooFFff
rrrrrroffottoFFf
oorrroffottttoof
ffooooffottttttt
fffffffottttttoo
oofffootttttooee
ttoootttttooeeee
ttttttttooeeeoom
tttttoooeeeoommm
oooooeeeeoommmmm
eeeeeeeoommmmmmm
eeeeeoommmmmmmmm'''
    c.stamp(a, 0, 0, {'o': ('lead', 1, 255), 'c': ('glasscream', 5), 'r': ('glassrose', 4), 'f': ('glasscream', 6), 'F': ('glasscream', 4), 't': ('glassdeep', 5), 'e': ('glassdeep', 3), 'm': ('glassdeep', 2)})
    for x, y in ((10, 1), (12, 1), (2, 5), (1, 5)): c.px(x, y, 5, 'glassrose')
    for x, y in ((8, 9), (9, 9), (12, 7), (2, 11), (3, 11)): c.px(x, y, 6, 'glassdeep')
    frame(c); return c


def glass_moon():
    c = glass_canvas('glassplum')
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy); k = int((math.degrees(math.atan2(dy, dx)) + 360 + 22.5) % 360 // 45)
            if r < 3.7: c.px(x, y, 6 if dx + dy < 1.5 else 5, 'glasscream')
            elif r < 4.6: c.px(x, y, 1, 'lead', 255)
            elif r < 6.4: c.px(x, y, 4 if k % 2 else 5, 'glassdeep' if k % 2 else 'glassrose')
            elif r < 7.3: c.px(x, y, 1, 'lead', 255)
            else: c.px(x, y, 3, 'glassplum')
    for x, y in ((6, 6), (9, 8), (7, 9)): c.px(x, y, 4, 'glasscream')
    for a in range(8):
        t = math.radians(a * 45 + 22.5)
        c.px(round(7.5 + 5.4 * math.cos(t)), round(7.5 + 5.4 * math.sin(t)), 1, 'lead', 255)
    for x, y in ((1, 1), (14, 1), (1, 14), (14, 14)): c.px(x, y, 6, 'glasscream')
    for x, y in ((2, 1), (1, 2), (13, 1), (14, 2), (1, 13), (2, 14), (14, 13), (13, 14)): c.px(x, y, 5, 'glassplum')
    frame(c); return c


def lead_edge():
    c = Canvas('lead', 2)
    for y in range(16): c.px(7, y, 3); c.px(8, y, 1)
    return c


# --------------------------------------------------------------------------------------------------------- crypt
CROSS = [(11, 0, 9, 8), (13, 8, 6, 8)]                                       # stones over the border, same everywhere
CRYPT = [[(4, 0, 7, 8), (3, 8, 10, 4), (3, 12, 5, 4), (8, 12, 5, 4)],
         [(4, 0, 7, 4), (4, 4, 7, 4), (3, 8, 5, 8), (8, 8, 5, 8)],
         [(4, 0, 3, 8), (7, 0, 4, 8), (3, 8, 10, 8)],
         [(4, 0, 7, 8), (3, 8, 6, 8), (9, 8, 4, 5), (9, 13, 4, 3)]]


def rough(c, x, y, w, h, lv, key, mat):
    r = rng('rough', key)
    w, h = w - 1, h - 1
    c.rect(x, y, w, h, lv, mat)
    g = int(r.integers(max(w - 2, 1)))
    for i in range(w):
        if i not in (0, w - 1) and i != g + 1: c.add(x + i, y, 1)
        if i != g and h > 2: c.add(x + i, y + h - 1, -1)
    for j in range(1, h - 1): c.add(x + w - 1, y + j, -.6)
    for i, j in ((0, 0), (w - 1, 0), (w - 1, h - 1)): c.add(x + i, y + j, -.8)
    if w > 4 and h > 4:
        i, j = 1 + int(r.integers(w - 4)), 2 + int(r.integers(h - 4))
        c.stamp(('++.\n.++', '.++\n+..', '++\n.-')[int(r.integers(3))], x + i, y + j)


def crypt(v, mat='crypt'):
    c = Canvas(mat, 1); c.soft = True
    r = rng('crypt', v)
    for i, b in enumerate(CRYPT[v]): rough(c, *b, 3 + (0, .5, 0, -.5)[i % 4], (v, i), mat)
    for i, b in enumerate(CROSS): rough(c, *b, 3, ('x', i), mat)
    return c


# Living threads drift from border to border. They enter only at the middle of a side, so two glowing blocks join into one
# current, and a single one fades out at its edges. Loose motes swim along.
GLOW = [
    ([(0, 8), (2, 7), (4, 5), (6, 5), (8, 7), (10, 10), (12, 10), (14, 9), (15, 8)], [(3, 3), (5, 8), (9, 5), (13, 12), (11, 7), (1, 11), (8, 12)]),
    ([(8, 0), (7, 2), (5, 4), (5, 6), (7, 8), (10, 10), (10, 12), (9, 14), (8, 15)], [(3, 2), (8, 5), (4, 9), (12, 8), (13, 13), (7, 11), (10, 3)]),
    ([(0, 8), (2, 8), (4, 9), (5, 11), (7, 13), (8, 15)], [(2, 11), (6, 8), (8, 10), (10, 13), (4, 6), (11, 9), (12, 5), (13, 6)]),
    ([(8, 0), (9, 2), (11, 3), (12, 5), (13, 7), (15, 8)], [(13, 3), (9, 5), (10, 7), (7, 3), (6, 6), (12, 10), (4, 9), (3, 8)]),
]
PULSE = [1, 2, 3, 5, 3, 2, 2, 3, 4, 3, 2, 1]


def plankton(base, g):
    """-> (texture with the living threads, only the threads for the emissive layer)"""
    c = base.copy(); o = Canvas('plankton', 0); o.a[:] = 0
    path, motes = GLOW[g]
    t = Canvas().line(path, 0); glow = {}
    for i, q in enumerate(t):
        e = min(i, len(t) - 1 - i)
        glow[q] = min(PULSE[(i + g * 4) % len(PULSE)], 1 + e)
    for i, (x, y) in enumerate(motes):
        glow[x, y] = (5, 2, 3, 1)[i % 4]
        if i % 4 == 0: glow.setdefault((x + 1, y), 2); glow.setdefault((x, y + 1), 2)
    halo = {}
    for (x, y), l in glow.items():
        if l < 3: continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = ((x + dx) % 16, (y + dy) % 16)
            if q not in glow: halo[q] = 0
    for (x, y) in halo: c.px(x, y, 0, 'plankton'); c.add(x, y, 0)
    for (x, y), lv in glow.items():
        c.px(x, y, lv, 'plankton'); o.px(x, y, lv, 'plankton', 255)
    return c, o


CTILE = [[(0, 0, 8, 8), (8, 0, 8, 8), (0, 8, 8, 8), (8, 8, 8, 8)], [(0, 0, 16, 8), (0, 8, 8, 8), (8, 8, 8, 8)], [(0, 0, 8, 16), (8, 0, 8, 8), (8, 8, 8, 8)]]


def crypt_tile(v):
    c = Canvas('crypt', 1); c.soft = True; r = rng('ctile', v)
    for i, (x, y, w, h) in enumerate(CTILE[v]):
        lv = 3 + (0, .4, -.4, 0)[(i + v) % 4]
        c.rect(x, y, w - 1, h - 1, lv)
        for k in range(w - 1): c.add(x + k, y, 1 if k != 2 + i else 0)
        for k in range(1, h - 1): c.add(x + w - 2, y + k, -.6)
        for k in range(w - 1): c.add(x + k, y + h - 2, -.6)
        c.add(x + w - 2, y, -1)
        c.stamp(('++\n.+', '.+\n+.', '--', '+')[int(r.integers(4))], x + 1 + int(r.integers(3)), y + 2 + int(r.integers(2)))
    if v == 0: c.crack([(9, 1), (10, 3), (12, 4), (13, 6)], -1.4, 0)
    return c


def emissive_cube(S, id, pl, en, pairs, **kw):
    """solid cube with a second skin that ignores darkness (same trick as the vanilla grass block side)"""
    faces = lambda t: {f: {'texture': t, 'cullface': f} for f in ('down', 'up', 'north', 'south', 'west', 'east')}
    el = [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': faces('#all')},
          {'from': [0, 0, 0], 'to': [16, 16, 16], 'light_emission': 15, 'faces': faces('#glow')}]
    out = []
    for i, (a, b) in enumerate(pairs):
        out.append({'model': S.model(id + (f'_{i}' if i else ''), 'block', {'particle': a, 'all': a, 'glow': b}, el)})
    S.state(id, {'variants': {'': out if len(out) > 1 else out[0]}})
    S.item(id, NS + id)
    S.block(id, 'cube', pl, en, **kw)


def build(S):
    n = lambda i: f'_{i}' if i else ''
    S.cur = 'cathedral'
    kw = dict(sound='deepslate_bricks', hardness=3)
    st = [S.texture('cathedral_stone' + n(i), slate(i)) for i in range(4)]
    S.cube('cathedral_stone', 'Kamień katedry', 'Cathedral Stone', st, **kw)
    br = [S.texture('cathedral_bricks' + n(i), cath_bricks(i)) for i in range(4)]
    full = S.cube('cathedral_bricks', 'Ciosy katedry', 'Cathedral Ashlar', br, **kw)
    S.cube('cathedral_carved', 'Rzeźbiony kamień katedry', 'Carved Cathedral Stone', [S.texture('cathedral_carved', carved(ARCH))], **kw)
    S.cube('cathedral_rosette', 'Rozeta katedry', 'Cathedral Rosette', [S.texture('cathedral_rosette', carved(ROSE))], **kw)
    S.pillar('cathedral_pillar', 'Filar katedry', 'Cathedral Pillar', [S.texture('cathedral_pillar' + n(i), shafts(i)) for i in range(2)], [S.texture('cathedral_pillar_end', shaft_end())], **kw)
    S.stairs('cathedral_stairs', 'Schody katedry', 'Cathedral Stairs', br[:2], **kw)
    S.slab('cathedral_slab', 'Płyta katedry', 'Cathedral Slab', br[:3], full, **kw)
    S.wall('cathedral_wall', 'Murek katedry', 'Cathedral Wall', br[0], **kw)
    e = S.texture('stained_glass_edge', lead_edge())
    for k, f, pl, en in (('bell', glass_bell, 'Witraż z dzwonem', 'Bell Stained Glass'), ('wave', glass_wave, 'Witraż z falą', 'Wave Stained Glass'), ('moon', glass_moon, 'Witraż z księżycem', 'Moon Stained Glass')):
        S.pane(f'stained_glass_{k}', pl, en, S.texture(f'stained_glass_{k}', f()), e, sound='glass', hardness=.5, render='translucent')

    S.cur = 'crypt'
    kw = dict(sound='deepslate_tiles', hardness=3)
    cr = [S.texture('crypt_stone' + n(i), crypt(i)) for i in range(4)]
    S.cube('crypt_stone', 'Kamień krypty', 'Crypt Stone', cr, **kw)
    p = []
    for i in range(4):
        a, b = plankton(crypt(i), i)
        p.append((S.texture('crypt_plankton' + n(i), a), S.texture('crypt_plankton_glow' + n(i), b)))
    emissive_cube(S, 'crypt_plankton', 'Kamień krypty z planktonem', 'Plankton-Veined Crypt Stone', p, light=7, **kw)
    ti = [S.texture('crypt_tiles' + n(i), crypt_tile(i)) for i in range(3)]
    full = S.cube('crypt_tiles', 'Posadzka krypty', 'Crypt Tiles', ti, **kw)
    S.stairs('crypt_stairs', 'Schody krypty', 'Crypt Stairs', ti[:2], **kw)
    S.slab('crypt_slab', 'Płyta krypty', 'Crypt Slab', ti, full, **kw)
