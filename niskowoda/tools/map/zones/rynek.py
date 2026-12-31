"""The sunken market between the lanes. Four streets and three squares per half, every house with its own story:
  Zegarmistrzowska (north)   the leaning clock house: each half shows another wrong time
  Parasolnicza (north gate)  the umbrella works under its own giant umbrella, umbrellas drying across the street
  Piekarska (south)          the bakery whose dough went on rising for 80 years and lifted the roof
  Plac Meduzy (west)         tram no. 4 came in through the depot roof, a fishing boat stopped at the tram stop instead
  Sadzawka (middle)          the fountain with the mechanical herring; the small squares are the bell camps
Collision below y 67 is the greybox; everything new is above, inside walls or flush with the floor."""
import math
import numpy as np
from scipy.ndimage import distance_transform_edt
from nkmap import Fam, Mix, noise
from nkmap.paint import By
from nkmap.layout import *
from nkmap.parts import way_marks
from nkmap.world import OPP, CW, DIRS

NAME = 'rynek'
BOUNDS = (-99, 61, -36, -1, 111, 30)
ORDER = 40
BIOME = 'rynek'
Y = RYNEK


# == materials =========================================================================================================
def n(s):
    """'~salt_brick' -> 'niskowoda:salt_brick'"""
    return s.replace('~', 'niskowoda:') if isinstance(s, str) else s


def nfam(b, base=None, fence=None, wall=None):
    base = base or b
    return Fam(n('~' + b), n(f'~{base}_slab'), n(f'~{base}_stairs'), n(wall) or 'stone_brick_wall', n(fence) or 'spruce_fence')


SALT, TIMBER, TAR = nfam('salt_brick', wall='~salt_brick_wall'), nfam('timber_planks', 'timber', '~timber_fence'), nfam('tarred_planks', 'tarred')
HULL, PLUM, TEAL = nfam('hull_planks', 'hull'), nfam('roof_plum'), nfam('roof_teal')
BRONZE, VERDI, PAVE = nfam('bronze_plate', 'bronze'), nfam('verdigris_plate', 'verdigris'), nfam('paving')
SLATE = nfam('cathedral_bricks', 'cathedral', wall='~cathedral_wall')
LAMP, SEALAMP, MEDUSA = n('~lamp_lens'), n('~lamp_seafoam'), n('~lamp_medusa')
DARK, INNER, BRICK = n('~crypt_tiles'), n('~old_brick'), n('~old_brick')
TRIM = Mix({n('~salt_brick'): 6, n('~salt_brick_cracked'): 1.2, n('~salt_brick_shells'): .5}, 4, 301)
PLINTH = Mix({n('~cobbles'): 5, n('~mussel_bed'): 1.1, n('~paving'): 2}, 3, 302)
DOUGH = Mix({'mushroom_stem': 2, n('~plaster_ivory'): 5, 'white_terracotta': 1.6}, 4, 303)
CRUST = Mix({n('~sea_sand'): 5, 'stripped_jungle_wood': 1, n('~plaster_ivory'): 2}, 3, 304)
CREAM = {n('~' + c): n('~sailcloth') for c in ('teal_cloth', 'brick_cloth', 'rose_cloth')}      # awning cloth: colour -> its light stripe
DIAL = 'ochre_froglight'
PANEL = Mix({n('~plaster_ivory'): 3, n('~plaster_ivory_peeled'): 1}, 3, 306)
WALLPAPER = Mix({n('~plaster_rose'): 5, n('~plaster_rose_peeled'): 1.5}, 3, 305)


def plaster(c, seed=0, y0=Y, foot=True, wear=1.0):
    """Coloured plaster that peels in blotches, more near the ground: stone plinth, frayed foot, calm wall."""
    names = [n(f'~plaster_{c}'), n(f'~plaster_{c}_peeled'), BRICK, n(f'~plaster_{c}_foot')] + PLINTH.blocks

    def pick(x, y, z):
        v = noise.fbm(x, np.asarray(y) * 1.2, z, 5, 2, seed + 7) + .22 * (noise.white(x, y, z, seed + 8) - .5)
        low = np.clip((y - y0) / 9., 0, 1)
        i = np.where(v > .60 + .16 * low + .3 * (1 - wear), 1, 0)
        i = np.where(v > .77 + .10 * low + .3 * (1 - wear), 2, i)
        if foot:
            i = np.where(y == y0 + 1, np.where(i == 2, 2, 3), i)
            i = np.where(y <= y0, 4 + PLINTH.pick(x, y, z), i)
        return i
    return By(pick, names)


def bricks(seed=0, y0=Y):
    """Works and gates: old brick on a wet plinth."""
    names = [BRICK, n('~salt_brick_mossy'), 'mossy_cobblestone'] + PLINTH.blocks

    def pick(x, y, z):
        return np.where(y <= y0, 3 + PLINTH.pick(x, y, z), 0)
    return By(pick, names)


# == drawing on walls ==================================================================================================
class Face:
    """A wall seen from outside: u runs to the right, y up, d outwards (0 = the wall itself, -1 = one in, 1 = one out).
    Block texts may use ~ for our namespace and @out @in @l @r @ax for directions."""

    def __init__(s, w, x, z, out, width):
        s.w, s.x, s.z, s.out, s.W = w, x, z, out, width
        s.right, s.n_out = CW[OPP[out]], out
        s.r, s.n = DIRS[s.right], DIRS[out]
        s.sub = (('@out', out), ('@in', OPP[out]), ('@ax', 'x' if s.r[0] else 'z'), ('@nx', 'z' if s.r[0] else 'x'),
                 ('@l', OPP[s.right]), ('@r', s.right), ('~', 'niskowoda:'))

    def t(s, b):
        if isinstance(b, str):
            for k, v in s.sub:
                b = b.replace(k, v)
        return b

    def p(s, u, d=0):
        return s.x + s.r[0] * u + s.n[0] * d, s.z + s.r[1] * u + s.n[1] * d

    def fill(s, u0, y0, u1, y1, b, d0=0, d1=None, where=None):
        (x0, z0), (x1, z1) = s.p(u0, d0), s.p(u1, d0 if d1 is None else d1)
        return s.w.fill(min(x0, x1), y0, min(z0, z1), max(x0, x1), y1, max(z0, z1), s.t(b), where=where)

    def set(s, u, y, b, d=0, where=None):
        return s.fill(u, y, u, y, b, d, where=where)

    def prop(s, u, y, name, d=1, facing='@out'):
        x, z = s.p(u, d)
        s.w.prop(x, y, z, n(name), facing=s.t(facing))

    # -- parts ----------------------------------------------------------------------------------------------------------
    def cornice(s, y, fam=SALT, u0=0, u1=None, d=1, cap=True):
        u1 = s.W - 1 if u1 is None else u1
        s.fill(u0, y, u1, y, f'{fam.stairs}[facing=@in,half=top]', d, where='air')
        if cap:
            s.fill(u0, y + 1, u1, y + 1, fam.slab, d, where='air')

    def band(s, y, b, u0=0, u1=None):
        s.fill(u0, y, s.W - 1 if u1 is None else u1, y, b)

    def quoins(s, y0, y1, b=TRIM, w=1):
        for y in range(y0, y1 + 1):
            k = w + (y // 2) % 2 - 1
            for u in ([0, s.W - 1] if k == 0 else [0, 1, s.W - 2, s.W - 1]):
                s.set(u, y, b, where='solid')

    def window(s, u, y, w=2, h=3, lit=False, arch=False, sill=SALT, head=SALT, shut=None, thin=False, bars=None, deep=1):
        """Recessed window. lit: True, or a lamp block. shut: trapdoor name for shutters."""
        g = 0 if thin else -deep
        if not thin:
            s.fill(u, y, u + w - 1, y + h - 1, DARK, -deep - 1)
            s.fill(u, y, u + w - 1, y + h - 1, 'air', 0, -deep)
        if lit:
            s.fill(u, y, u + w - 1, y + h - 1, LAMP if lit is True else lit, g)
        else:
            s.fill(u, y, u + w - 1, y + h - 1, bars or 'glass_pane', g)
        if arch and w >= 2 and not thin:
            s.set(u, y + h - 1, f'{sill.stairs}[facing=@l,half=top]'), s.set(u + w - 1, y + h - 1, f'{sill.stairs}[facing=@r,half=top]')
        if sill:
            s.fill(u, y - 1, u + w - 1, y - 1, f'{sill.slab}[type=top]', 1, where='air')
        if head:
            s.fill(u, y + h, u + w - 1, y + h, head.slab, 1, where='air')
        if shut:
            for q in (u - 1, u + w):
                s.fill(q, y, q, y + h - 1, f'{shut}[facing=@out,open=true]', 1, where='air')

    def bay(s, u, y, h=3, roof=PLUM, frame='~timber_beam', lit=False, corbel=TIMBER):
        """Oriel, 3 wide, 1 deep: glass in front and on the corners, its own small roof."""
        s.fill(u, y - 1, u + 2, y - 1, f'{corbel.stairs}[facing=@in,half=top]', 1)
        s.fill(u, y, u + 2, y + h - 1, frame, 1)
        s.fill(u + 1, y + 1, u + 1, y + h - 1, LAMP if lit else 'glass_pane', 1)
        if not lit:
            s.fill(u + 1, y + 1, u + 1, y + h - 1, DARK)
        s.fill(u, y + h, u + 2, y + h, f'{roof.stairs}[facing=@in]', 1)

    def balcony(s, u0, u1, y, slab=SALT, rail='~timber_fence'):
        s.fill(u0, y, u1, y, f'{slab.stairs}[facing=@in,half=top]', 1)
        s.fill(u0, y + 1, u1, y + 1, rail, 1)

    def door(s, u, y=Y, kind='spruce_door', w=1):
        for k in range(w):
            hinge = 'left' if k == 0 else 'right'
            for half, yy in (('lower', y), ('upper', y + 1)):
                s.set(u + k, yy, f'{kind}[facing=@in,half={half},hinge={hinge}]')
            s.fill(u + k, y, u + k, y + 1, DARK, -1)

    def display(s, u0, u1, y, things, h=2, lamp=True, back=None):
        """Shop window: a niche behind glass with something left in it. Glass keeps the wall closed."""
        s.fill(u0, y, u1, y + h - 1, back or PANEL, -2), s.fill(u0, y, u1, y + h - 1, 'air', -1)
        for u in range(u0, u1 + 1):                            # the back of the case is a wall of the room behind
            k = noise.white(s.p(u)[0], y, s.p(u)[1], 311)
            (x, z), q = s.p(u, -3), ('hymn_board', 'life_ring', 'deck_barometer', 'starfish_wall', 'porthole')[int(k * 5)]
            s.w.fill(x, y + u % 2, z, x, y + u % 2, z, n(f'~{q}[facing={OPP[s.n_out]}]'), where='air')
        s.fill(u0, y + h, u1, y + h, '~timber_planks', -2)
        s.fill(u0, y, u1, y + h - 1, 'glass_pane', 0)
        if lamp:
            s.fill(u0, y + h, u1, y + h, LAMP, -1)
        for k, q in enumerate(things):
            if q:
                s.prop(u0 + k, y, q, -1)

    def awnings(s, u0, u1, y, d=1):
        for u in range(u0, u1 + 1):
            s.prop(u, y, '~awning', d)

    def awn(s, u0, u1, y, c='niskowoda:teal_cloth', deep=2):
        """Striped cloth roof over a shop front; its lowest edge is at y."""
        for u in range(u0, u1 + 1):
            for d in range(1, deep + 1):
                s.set(u, y + deep - d, f'{c if (u - u0) % 2 == 0 else CREAM[c]}_stairs[facing=@in]', d, where='air')

    def niche(s, u, y, name, h=2, d=0, facing='@out'):
        """Hole for one solid prop: looks open, still blocks."""
        s.fill(u, y, u, y + h - 1, 'air', d), s.prop(u, y, name, d, facing)

    def dial(s, u, y, r, d=0, face=DIAL, ring='~bronze_trim'):
        k = int(r) + 1
        for a in range(-k, k + 1):
            for b in range(-k, k + 1):
                q = math.hypot(a, b)
                if q <= r:
                    s.set(u + a, y + b, ring if q > r - 1 else face, d)

    def hands(s, u, y, r, hour, minute, d=0, b='~tarred_planks'):
        for ang, size in ((hour * 30, r * .62), (minute * 6, r)):       # broken clocks: the hour hand need not agree
            for k in range(int(size) + 1):
                s.set(u + round(math.sin(math.radians(ang)) * k), y + round(math.cos(math.radians(ang)) * k), b, d)

    def picture(s, u, y, rows, key, d=1):
        """Pixel sign, rows from the top."""
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in key:
                    s.set(u + i, y + len(rows) - 1 - j, key[ch], d)

    def lamp(s, u, y, d=1):
        """Bracket lamp on a wall."""
        s.set(u, y + 1, '~timber_fence', d), s.set(u, y, 'lantern[hanging=true]', d)


def faces(w, box):
    x0, x1, z0, z1 = box
    return {'south': Face(w, x0, z1, 'south', x1 - x0 + 1), 'north': Face(w, x1, z0, 'north', x1 - x0 + 1),
            'west': Face(w, x0, z0, 'west', z1 - z0 + 1), 'east': Face(w, x1, z1, 'east', z1 - z0 + 1)}


def ring(w, box, y, fam=SALT, cap=False, d=1, skip=()):
    """Cornice around a whole house."""
    x0, x1, z0, z1 = box
    for k, f in faces(w, (x0 - d + 1, x1 + d - 1, z0 - d + 1, z1 + d - 1)).items():
        if k in skip:
            continue
        f.fill(-1, y, f.W, y, f'{fam.stairs}[facing=@in,half=top]', 1, where='air')
        if cap:
            f.fill(-1, y + 1, f.W, y + 1, fam.slab, 1, where='air')


class Lean:
    """A world that is sheared: every level y is moved by (dx, dz) = shift(y). For towers and tilted roofs."""

    def __init__(s, w, shift):
        s.w, s.shift = w, shift

    def fill(s, x0, y0, z0, x1, y1, z1, b, where=None):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            dx, dz = s.shift(y)
            s.w.fill(x0 + dx, y, z0 + dz, x1 + dx, y, z1 + dz, b, where=where)

    def set(s, x, y, z, b):
        s.fill(x, y, z, x, y, z, b)

    def prop(s, x, y, z, *a, **k):
        dx, dz = s.shift(y)
        s.w.prop(x + dx, y, z + dz, *a, **k)


def roof(w, box, y, fam, axis='x', over=1, end=1, steep=1, inner=INNER, gable=None, lift=None, rake=None, skip=None):
    """Gable roof with a solid core (hidden faces are free). lift(a) shifts slices along the ridge up, skip(a, l) leaves holes."""
    x0, x1, z0, z1 = box
    a0, a1, l0, l1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1)
    lo, hi = (('south', 'north') if axis == 'x' else ('east', 'west'))
    top = y

    def cell(a, yy, p, q, b):
        if p > q:
            return
        w.fill(*((a, yy, p, a, yy, q) if axis == 'x' else (p, yy, a, q, yy, a)), n(b))
    for a in range(a0 - end, a1 + end + 1):
        up = lift(a) if lift else 0
        out = a < a0 or a > a1
        for i in range((l1 - l0 + 2 * over + 2) // 2):
            p, q = l0 - over + i, l1 + over - i
            for s in range(steep):
                yy, last = y + i * steep + s + up, s == steep - 1
                if not out and i >= 1:
                    cell(a, yy, max(p, l0), min(q, l1), gable if (gable is not None and a in (a0, a1)) else inner)
                elif not out and up:
                    cell(a, yy, l0, l1, inner)
                top = max(top, yy)
                if skip and skip(a, p):
                    pass
                elif p == q:
                    cell(a, yy, p, p, fam.slab if last else fam.block)
                else:
                    cell(a, yy, p, p, f'{fam.stairs}[facing={lo}]' if last else fam.block)
                if q > p and not (skip and skip(a, q)):
                    cell(a, yy, q, q, f'{fam.stairs}[facing={hi}]' if last else fam.block)
                if out and rake and i:
                    cell(a, yy, p + 1, p + 1, f'{rake.stairs}[facing={hi},half=top]') if q - p > 2 else None
                    cell(a, yy, q - 1, q - 1, f'{rake.stairs}[facing={lo},half=top]') if q - p > 2 else None
    return top


def chimney(w, x, z, y0, y1, sx=2, sz=2, b=None, pots=True):
    w.fill(x, y0, z, x + sx - 1, y1, z + sz - 1, b or BRICK)
    w.walls(x - 1, y1 - 1, z - 1, x + sx, y1 - 1, z + sz, f'{SALT.slab}[type=top]')
    if pots:
        for k in range(max(sx, sz)):
            w.set(x + (k if sx >= sz else 0), y1 + 1, z + (k if sz > sx else 0), 'flower_pot' if k % 2 else 'stone_brick_wall')


def umbrella(w, x, y, z, c, c2='niskowoda:sailcloth', r=2, handle=2):
    """Open umbrella hanging from a line at y + 2: two-coloured quarters, scalloped rim, its handle down."""
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            if abs(a) == r and abs(b) == r and r > 1:
                continue
            k = c if (abs(a) > abs(b)) or (a == b and a) else c2
            if max(abs(a), abs(b)) == r:
                f = ('east' if a < 0 else 'west') if abs(a) >= abs(b) else ('south' if b < 0 else 'north')
                w.fill(x + a, y, z + b, x + a, y, z + b, f'{k}_stairs[facing={f}]', where='air')
            else:
                w.fill(x + a, y + 1, z + b, x + a, y + 1, z + b, f'{k}_slab' if (a or b) else f'{c}_slab', where='air')
    w.fill(x, y - handle + 1, z, x, y, z, 'iron_chain')


def garland(w, p0, p1, sag, b='iron_chain', lamps=0, lamp='lantern[hanging=true]', items=()):
    """Chain between two walls, 5 or more above the floor, with lamps or things hanging from it."""
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    along_x = abs(x1 - x0) >= abs(z1 - z0)
    m = max(abs(x1 - x0), abs(z1 - z0))
    prev, spots = None, []
    for i in range(m + 1):
        t = i / m
        x, z = round(x0 + (x1 - x0) * t), round(z0 + (z1 - z0) * t)
        y = round(y0 + (y1 - y0) * t - 4 * sag * t * (1 - t))
        if prev is not None and y != prev:
            for yy in range(min(y, prev), max(y, prev) + 1):
                w.fill(x, yy, z, x, yy, z, f'{b}[axis=y]', where='air')
        else:
            w.fill(x, y, z, x, y, z, f'{b}[axis={"x" if along_x else "z"}]', where='air')
        prev = y
        spots.append((x, y, z))
    for k in range(lamps):
        x, y, z = spots[int((k + 1) * m / (lamps + 1))]
        w.fill(x, y - 1, z, x, y - 1, z, lamp, where='air')
    return spots


# == the city wall: a row of narrow houses, 15 deep ====================================================================
def gable_front(F, y, style, mat, cap=SALT, u0=0, u1=None):
    """Showpiece gable standing on the front wall from level y; returns its top."""
    u1 = F.W - 1 if u1 is None else u1
    a, b = u0, u1
    if style == 'step':
        while b - a >= 1:
            F.fill(a, y, b, y + 1, mat)
            F.set(a, y + 2, cap.slab), F.set(b, y + 2, cap.slab)
            y, a, b = y + 2, a + 1, b - 1
        F.fill(a, y, b, y, mat), F.fill(a, y + 1, b, y + 1, cap.block), F.fill(a, y + 2, b, y + 2, cap.slab)
        return y + 2
    if style == 'bell':
        prof = [0, 0, 1, 2, 2, 2, 3]
        for i, k in enumerate(prof):
            if b - k <= a + k:
                break
            F.fill(a + k, y + i, b - k, y + i, mat)
            if i and prof[i] > prof[i - 1]:
                F.set(a + k - 1, y + i, f'{cap.stairs}[facing=@r]'), F.set(b - k + 1, y + i, f'{cap.stairs}[facing=@l]')
        k = prof[-1]
        F.fill(a + k, y + 7, b - k, y + 7, cap.block), F.fill(a + k, y + 8, b - k, y + 8, cap.slab)
        F.fill(a + k - 1, y + 7, a + k - 1, y + 7, f'{cap.stairs}[facing=@r]'), F.fill(b - k + 1, y + 7, b - k + 1, y + 7, f'{cap.stairs}[facing=@l]')
        return y + 8
    while a <= b:                                           # plain pointed
        F.fill(a, y, b, y, mat)
        y, a, b = y + 1, a + 1, b - 1
    return y


def rowhouse(w, z0, z1, eave, c, rf, style, seed, lit=(), shut=None):
    """One burgher house of the wall: mass, plaster front, gable, roof running back to the base."""
    W = z1 - z0 + 1
    F = Face(w, -85, z1, 'east', W)
    mat = plaster(c, seed) if c else bricks(seed)
    w.fill(-99, Y, z0, -86, eave, z1, INNER)
    F.fill(0, Y, W - 1, eave, mat)
    roof(w, (-99, -86, z0, z1), eave + 1, rf, 'x', over=0, end=0, gable=INNER)
    top = gable_front(F, eave + 1, style, mat)
    F.quoins(Y + 2, eave, w=1)
    F.cornice(70, cap=False), F.cornice(eave, cap=False)
    return F, top


def city_wall(w):
    # 1 -- "Pod Trzema Sledziami", ivory, stepped gable, at the breakwater
    F, top = rowhouse(w, -36, -29, 84, 'ivory', PLUM, 'step', 11)
    for y, lit in ((72, (0, 1)), (77, (1, 0)), (81, (0, 0))):
        F.window(1, y, 2, 3, lit=bool(lit[0]), shut='warped_trapdoor' if y < 80 else None)
        F.window(5, y, 2, 3, lit=bool(lit[1]), shut='warped_trapdoor' if y < 80 else None)
    F.window(3, 87, 2, 3, arch=True, lit=True)
    F.display(1, 3, 65, ('~clock_no_hands', '~merchant_scales', '~gramophone')), F.door(5, kind='warped_door', w=2)
    F.awn(1, 3, 68, 'niskowoda:brick_cloth')
    N = Face(w, -85, -36, 'north', 15)                          # flank towards Falochron
    N.fill(0, FALO, 14, 84, plaster('ivory', 12, FALO))
    N.cornice(84, cap=False)
    # 2 -- rose house, timber oriels
    F, top = rowhouse(w, -28, -20, 82, 'rose', TEAL, 'bell', 21)
    F.bay(1, 72, 4, PLUM, lit=True), F.bay(5, 72, 4, PLUM)
    F.window(1, 78, 3, 3), F.window(5, 78, 3, 3, lit=True)
    F.window(4, 85, 1, 3, lit=True, sill=None, head=None)
    F.door(4, kind='dark_oak_door')
    # 3 -- Brama Polnocna: the way up to Falochron
    F, _ = gatehouse(w, -19, -9, 88, 31, PLUM)
    # 4 -- the house the boat ran into
    F, top = rowhouse(w, -8, -1, 83, 'teal', PLUM, 'step', 41)
    F.window(1, 79, 2, 3, lit=True, shut='dark_oak_trapdoor'), F.window(5, 79, 2, 3, shut='dark_oak_trapdoor')
    F.window(3, 86, 2, 3, arch=True)
    F.display(0, 1, 65, ('~suitcases', '~umbrella'))
    # 5 -- the mussel farm
    F, top = rowhouse(w, 0, 7, 86, 'ivory', TEAL, 'bell', 51)
    mussel_farm(w, F)
    # 6 -- rose, narrow, with a workshop hoist
    F, top = rowhouse(w, 8, 14, 81, 'rose', PLUM, 'plain', 61)
    for u in (1, 4):
        F.window(u, 72, 2, 3, lit=u == 4, shut='pale_oak_trapdoor'), F.window(u, 77, 2, 3, lit=u == 1)
    F.window(3, 83, 1, 2, sill=None, head=None, lit=True)
    F.door(3, kind='pale_oak_door')
    # 7 -- Brama Poludniowa: the way down to the canal
    F, _ = gatehouse(w, 15, 25, 84, 71, TEAL)
    # 8 -- round corner tower over the quay
    F, top = rowhouse(w, 26, 30, 82, 'teal', TEAL, 'plain', 81)
    F.window(1, 72, 3, 3, lit=True), F.window(1, 78, 3, 3)
    F.display(1, 3, 65, ('~pot_plant', '~crate_oranges', '~pot_plant'))
    w.put((-99, 84, -36, -85, 111, -36), None, 'barrier', 'air'), w.put((-99, 84, 30, -85, 111, 30), None, 'barrier', 'air')
    # chimneys, lone and leaning on each other
    for x, z, y0, y1, a, b in ((-92, -31, 86, 95, 2, 2), (-90, -21, 84, 92, 2, 3), (-94, -3, 86, 95, 2, 2), (-90, 5, 88, 97, 3, 2), (-91, 9, 84, 91, 2, 2)):
        chimney(w, x, z, y0, y1, a, b)


def gatehouse(w, z0, z1, eave, seed, rf):
    """Brick gate tower, passage 5 wide and 5 high in its middle, bronze band, pointed roof."""
    W, c = z1 - z0 + 1, (z0 + z1) // 2
    F = Face(w, -85, z1, 'east', W)
    w.fill(-99, Y, z0, -86, eave, z1, INNER)
    F.fill(0, Y, W - 1, eave, bricks(seed))
    for u in (0, 1, W - 2, W - 1):                              # corner piers in salt stone
        F.fill(u, Y + 1, u, eave, TRIM)
    for y in (73, 79, eave):
        F.cornice(y, cap=False)
    F.fill(3, 75, W - 4, 77, n('~cathedral_carved'))            # frieze of bells over the arch
    for u in range(3, W - 3, 2):
        F.window(u, 81, 1, 3, lit=u == 5, sill=None, head=None)
    # pyramid roof over the front part of the tower
    w.hip(-96, z0, -85, z1, eave + 1, rf, over=1, steep=2, fill=INNER)
    return F, eave


def passages(w):
    """The two covered ways through the city wall. Geometry as in the layout; only the skin is ours. Whoever walks to a match
    leaves something in the niches of the north way, for luck. What the sea brought back stands in the south one: lost property."""
    floor = Fam(n('~paving'), n('~paving_slab'), n('~paving_stairs'), sub=n('~cobbles'))
    names = [BRICK, n('~salt_brick'), n('~cobbles'), n('~plaster_teal'), n('~plaster_teal_peeled'), n('~hull_trim'), n('~plaster_ivory'), n('~plaster_ivory_peeled'), n('~timber_planks'), n('~salt_brick_mossy')]

    def skin(feet):
        """Plinth, sea-green dado up to the hand rail, ivory above, a rib of salt stone every 6 blocks; it climbs with the way."""
        def pick(x, y, z):
            x, y, z = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, z)))
            h, v = y - np.floor(feet(x, z) + .01), noise.fbm(x, y, z, 4, 2, 5)
            i = np.where(h < 1, 2, np.where(h < 3, np.where(v > .62, 4, 3), np.where(h < 4, 5, np.where(h >= 6, 8, np.where(v > .72, 0, np.where(v > .58, 7, 6))))))
            along = np.where((z > -17) & (z < 23), x, z)
            return np.where(along % 6 == 0, np.where((h < 2) & (v > .5), 9, 1), i).astype(int)
        return By(pick, names)
    north, south = lambda x, z: np.clip(76 - 11 * (z + 36) / 21.5, 64, 76), lambda x, z: np.clip(58 + 5.5 * (31 - z) / 11, 58, 64)
    a, b = PASSAGE_N
    c = (a + b + 1) / 2
    w.fill(a - 1, Y, -36, b + 1, 83, -17, skin(north), where=INNER), w.fill(-99, Y, -17, -85, 72, -11, skin(north), where=INNER)
    w.fill(a - 1, KANAL, 17, b + 1, 72, 30, skin(south), where=INNER), w.fill(-99, Y, 17, -85, 72, 23, skin(south), where=INNER)
    w.tunnel(a, -36, b, -36, FALO, 5, 'z', 'round', 2, band=n('~bronze_plate'), where='solid')
    w.ramp([(c, -36, FALO), (c, -14.5, 65), (-91, -13.5, 64.5), (-84, -13.5, 64)], 5, floor, base=Y - 1, clear=6)
    w.clear(a, FALO, -36, b, FALO + 5, -36)
    w.tunnel(MASS_X1, -16, MASS_X1, -12, Y, 5, 'x', 'round', 2, band=n('~bronze_plate'), where='solid')
    a, b = PASSAGE_S
    w.ramp([(c, 31, KANAL), (c, 20, 63.5), (-91, 20.5, 64), (-84, 20.5, 64)], 5, floor, base=KANAL - 1, clear=6)
    w.tunnel(MASS_X1, 18, MASS_X1, 22, Y, 5, 'x', 'round', 2, band=n('~bronze_plate'), where='solid')
    luck = (('candle_cluster', 'saint_fish', 'candle_cluster'), ('bottle_ship', 'clock_no_hands', 'message_bottles'), ('coral_antler', 'crate_bells', 'candle_cluster'),
            ('sea_urchins', 'votive_ship', 'candle_cluster'), ('pot_plant', 'merchant_scales', 'bottle_ship'))
    lost = (('umbrella', 'suitcases', 'message_bottles'), ('candle_cluster', 'gramophone', 'crate_cat'))
    for k, (x, z, feet, goods, way) in enumerate(((a - 1, -33, north, luck[0], 'east'), (b + 1, -33, north, luck[1], 'west'), (a - 1, -27, north, luck[2], 'east'), (b + 1, -27, north, luck[3], 'west'),
                                                  (a - 1, -21, north, luck[4], 'east'), (a - 1, 27, south, lost[0], 'east'), (b + 1, 27, south, lost[1], 'west'))):
        lo = int(math.floor(max(feet(x, z - 1), feet(x, z + 1), feet(x, z)) + .01)) + 2
        back = x + (-1 if way == 'east' else 1)
        w.fill(x, lo - 1, z - 2, x, lo + 3, z + 2, n('~salt_brick')), w.fill(back, lo, z - 1, back, lo + 2, z + 1, n(('~plaster_rose', '~verdigris_tiles', '~roof_plum')[k % 3]))
        w.fill(x, lo, z - 1, x, lo + 2, z + 1, 'air'), w.set(back, lo + 2, z, LAMP)
        for i, g in enumerate(goods):
            w.prop(x, lo, z - 1 + i, n('~' + g), facing=way)
        for dz, f in ((-1, 'north'), (1, 'south')):              # round shoulders
            w.set(x, lo + 2, z + dz, n(f'~salt_brick_stairs[facing={f},half=top]'))
    for lx, ly, lz in ((-94, 78, -28), (-94, 72, -18), (-89, 69, 20), (-89, 69, -14)):
        w.prop(lx, ly, lz, 'lantern', hanging='true')


def mussel_farm(w, F):
    """Nobody moved in again, so the mussels did: ropes from every beam, and a price list nobody updates."""
    F.fill(0, 71, 7, 80, By(lambda x, y, z: (noise.fbm(x, y, z, 3, 2, 52) + (y - 71) * .035 < .62).astype(int), [n('~plaster_ivory_peeled'), n('~mussel_bed')]))
    for u in (1, 3, 5):
        F.window(u, 73, 2 if u != 3 else 1, 5, sill=None, head=None, bars='~fishing_net' if u != 3 else None, lit=u == 3 and SEALAMP)
    for u, y0 in ((0, 72), (2, 69), (4, 71), (5, 74), (7, 70)):              # beams with mussel ropes
        F.set(u, 79, '~timber_beam[axis=@nx]', 1), F.set(u, 79, '~timber_beam[axis=@nx]', 2)
        F.fill(u, y0 + 2, u, 78, 'iron_chain', 2), F.fill(u, y0, u, y0 + 3, '~mussel_bed', 2)
    F.fill(0, 80, 7, 80, f'{TAR.stairs}[facing=@in]', 2), F.fill(0, 81, 7, 81, f'{TAR.stairs}[facing=@in]', 1)
    F.window(2, 83, 1, 3, lit=SEALAMP), F.window(5, 83, 1, 3)
    F.window(3, 89, 2, 2, lit=True, sill=None, head=None)
    F.display(1, 2, 65, ('~lobster_pot', '~crate_fish')), F.door(4, kind='spruce_door'), F.display(6, 6, 65, ('~lobster_pot',))


# == the four big houses ===============================================================================================
def shell(w, box, top, mat, ceil, inner=None):
    x0, x1, z0, z1 = box
    w.fill(x0, Y, z0, x1, top, z1, mat)
    w.fill(x0 + 1, ceil + 1, z0 + 1, x1 - 1, top, z1 - 1, INNER)
    w.fill(x0 + 1, Y, z0 + 1, x1 - 1, ceil, z1 - 1, 'air')
    if ceil < top:
        w.fill(x0 + 1, ceil + 1, z0 + 1, x1 - 1, ceil + 1, z1 - 1, n('~timber_planks'))
        for x in range(x0 + 2, x1, 3):
            w.fill(x, ceil, z0 + 1, x, ceil, z1 - 1, n('~timber_beam[axis=z]'))


def lookout_house(w, box, up_z, doors):
    """What the greybox froze in both pond houses: cellar, stair, five doors, the window to the cathedral."""
    x0, x1, z0, z1 = box
    a, b = up_z
    w.fill(x0 + 8, Y, a, x1 - 1, 67, b, BRICK), w.fill(x0 + 8, 68, a, x1 - 1, 68, b, n('~timber_planks'))
    w.stairs(x0 + 3, Y, a, 'east', b - a + 1, 5, Fam(BRICK, TIMBER.slab, TIMBER.stairs), base=Y, clear=6)
    inner = z1 if doors == 'n' else z0
    w.tunnel(-39, inner, -35, inner, Y, 3, 'z', 'round', 1.5)
    for xx in (x0, x1):
        dz = z1 - 4 if doors == 'n' else z0 + 2
        w.tunnel(xx, dz, xx, dz + 2, Y, 3, 'x', 'round', 1)
    zz = a + 1
    w.set(x1, 70, zz, SALT.slab), w.set(x1, 70, zz + 1, SALT.slab), w.set(x1, 70, zz + 2, SALT.slab)
    w.clear(x1, 71, zz, x1, 73, zz + 2)


def clock_house(w):
    box = x0, x1, z0, z1 = -43, -31, -27, -16
    shell(w, box, 80, plaster('teal', 91), 73)
    lookout_house(w, box, (-26, -22), 'n')
    f = faces(w, box)
    for q in f.values():
        q.quoins(Y + 1, 80)
    ring(w, box, 74), ring(w, box, 80)
    S, N, W, E = f['south'], f['north'], f['west'], f['east']
    # floors: tall shop windows, a workshop, the attic
    S.display(1, 2, 65, ('~clock_no_hands', '~merchant_scales')), S.display(10, 11, 65, ('~gramophone', '~clock_no_hands'))
    S.awn(0, 2, 69, 'niskowoda:brick_cloth'), S.awn(10, 12, 69, 'niskowoda:brick_cloth')
    S.window(1, 70, 2, 3, lit=True, thin=True), S.window(10, 70, 2, 3, thin=True)
    N.window(2, 76, 2, 3, lit=True, shut='dark_oak_trapdoor'), N.window(9, 76, 2, 3, shut='dark_oak_trapdoor')
    N.window(2, 70, 2, 3, thin=True), N.window(9, 70, 2, 3, thin=True)
    E.window(1, 76, 2, 3, shut='dark_oak_trapdoor'), E.window(8, 76, 2, 3, lit=True, shut='dark_oak_trapdoor')
    W.window(1, 76, 2, 3, lit=True), W.window(1, 70, 2, 3, thin=True)
    roof(w, box, 81, PLUM, 'z', gable=plaster('teal', 92, 0, False), rake=TIMBER)
    N.window(5, 82, 3, 3, lit=True, arch=True, head=None)
    # workshop, open to the pond since the corner fell out
    w.put((-36, 75, -21, -30, 88, -15), lambda X, Y_, Z: (X + Z * .8 + noise.fbm(X, Y_, Z, 3, 2, 93) * 5 > -44.5) & (Y_ < 86), 'air')
    w.fill(-36, 74, -21, -31, 74, -16, n('~timber_planks'), where='air')
    w.fill(-36, 75, -21, -32, 79, -21, WALLPAPER, where='solid'), w.fill(-37, 75, -20, -37, 79, -17, WALLPAPER, where='solid')
    for x, z, p, d in ((-36, -20, '~clock_no_hands', 'south'), (-35, -20, '~clock_no_hands', 'south'), (-33, -20, '~clock_no_hands', 'south'),
                       (-36, -18, '~cafe_table', 'south'), (-36, -17, '~chair_mussels', 'east')):
        w.prop(x, 75, z, n(p), facing=d)
    # the tower: leans over the pond, 1 out every 5 up
    lean = Lean(w, lambda y: (0, min(3, max(0, (y - 76) // 5))))
    t = (-43, -37, -22, -16)
    lean.fill(-43, 75, -22, -37, 91, -16, INNER)
    for k, q in faces(lean, t).items():
        q.fill(0, 75, 6, 82, plaster('teal', 95, 0, False)), q.fill(0, 83, 6, 91, bricks(96, 0))
        q.quoins(75, 91)
        if k != 'east':
            q.window(3, 77, 1, 4, lit=k == 'west', sill=None, head=None)
        q.fill(0, 82, 6, 82, f'{SALT.stairs}[facing=@in,half=top]', 1, where='air')
        for y in range(84, 91):                              # the dial, lit from inside, one deep in a bronze ring
            for u in range(7):
                r = math.hypot(u - 3, y - 87)
                if r <= 3.3:
                    q.set(u, y, DIAL if r < 2.6 else '~bronze_plate')
        q.fill(0, 91, 6, 91, f'{SALT.stairs}[facing=@in,half=top]', 1, where='air')
    dx, dz = lean.shift(91)
    w.hip(-43, -22 + dz, -37, -16 + dz, 92, PLUM, over=1, steep=2, fill=INNER)
    w.fill(-40, 102, -19 + dz, -40, 104, -19 + dz, 'lightning_rod')


def bakery(w):
    box = x0, x1, z0, z1 = -43, -31, 6, 16
    shell(w, box, 80, plaster('rose', 101), 74)
    lookout_house(w, box, (11, 15), 's')
    f = faces(w, box)
    N, S, W, E = f['north'], f['south'], f['west'], f['east']
    for q in f.values():
        q.quoins(Y + 1, 74)
    ring(w, box, 69, cap=False, skip=('east',))
    N.display(1, 2, 65, ('~market_stall', '~crate')), N.display(10, 11, 65, ('~crate', '~market_stall'))
    N.awn(0, 2, 68, 'niskowoda:rose_cloth', 3), N.awn(10, 12, 68, 'niskowoda:rose_cloth', 3)
    N.window(1, 71, 2, 3, lit=True, thin=True), N.window(10, 71, 2, 3, thin=True)
    W.window(6, 70, 3, 3, thin=True), S.window(2, 71, 2, 3, thin=True, lit=True), S.window(8, 71, 2, 3, thin=True)
    # 80 years of rising: the dough fills the upper floor, leans out over the walls and carries the roof
    cx, cz = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2

    def blob(X, Y_, Z):
        t = np.clip((Y_ + .5 - 74.5) / 8., 0, 1)
        g = 2.6 * np.sin(np.pi * t) ** .7 + 1.5 * (noise.fbm(X, Y_ * 1.4, Z, 4.5, 2, 103) - .5)
        dx, dz = np.abs(X + .5 - cx) - 6.5, np.abs(Z + .5 - cz) - 5.5
        d = np.hypot(np.maximum(dx + 2.5, 0), np.maximum(dz + 2.5, 0)) - 2.5
        return (d <= g) & (Y_ >= 75) & (Y_ <= 83)
    w.put((x0 - 3, 75, z0 - 3, x1 + 3, 83, z1 + 3), blob, DOUGH)
    for q, u, y0 in ((N, 3, 72), (N, 4, 71), (N, 8, 73), (W, 2, 72), (W, 3, 70), (S, 5, 71), (S, 6, 73)):       # drips
        q.fill(u, y0, u, 76, DOUGH, 1, where='air')
    tilt = lambda a: (a - x0) // 5
    roof(w, box, 82, TEAL, 'x', over=1, steep=1, lift=tilt, gable=plaster('rose', 104, 0, False), rake=TIMBER)
    # the oven chimney kept its hat of bread
    w.fill(-35, 80, 12, -33, 95, 14, BRICK), ring(w, (-35, -33, 12, 14), 94)
    w.ellipsoid(-33.5, 97.5, 13.5, 2.9, 2.6, 2.9, CRUST)
    w.ellipsoid(-35.2, 95.6, 14.6, 1.5, 1.8, 1.5, DOUGH, where='air')
    pretzel(N, 6, 77)


def pretzel(F, u, y):
    """The sign: 9 wide, 7 high, hung in front of the dough."""
    b = 'stripped_jungle_wood'
    rows = ['.##...##.', '#..#.#..#', '#..###..#', '#..#.#..#', '.##...##.', '..#####..']
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch == '#':
                F.set(u - 4 + i, y + 5 - j, b, 4)


def umbrella_works(w):
    box = x0, x1, z0, z1 = -81, -67, -26, -17
    shell(w, box, 76, bricks(111), 73)
    zc = (z0 + z1) // 2
    w.tunnel(x1, zc - 1, x1, zc + 2, Y, 3, 'x', 'round', 2)
    w.tunnel(-76, z0, -72, z0, Y, 3, 'z', 'round', 2.5), w.tunnel(-76, z1, -72, z1, Y, 3, 'z', 'round', 2.5)
    for a, b in ((-78, -77), (-71, -70)):
        w.fill(a, Y, zc, b, 73, zc + 1, n('~timber_beam'))
    f = faces(w, box)
    for k, q in f.items():
        for u in ([0, 4, 10, 14] if k in ('north', 'south') else [0, 1, 6, 7]):
            q.fill(u if u < 9 else u, Y + 1, u, 76, TRIM, where='solid')
        q.cornice(76, u0=-1, u1=q.W)
    for k in ('north', 'south'):
        q = f[k]
        for u in (1, 11):
            q.window(u, 69, 3, 5, lit=(k == 'south') == (u == 1), thin=True, arch=False)
        q.fill(5, 72, 9, 74, n('~plaster_ivory')), q.fill(5, 71, 9, 71, f'{TIMBER.slab}[type=top]', 1)
    S = f['south']
    S.display(1, 3, 65, ('~umbrella', '~umbrella', '~mannequin')), S.display(11, 13, 65, ('~sewing_machine', None, '~umbrella'))
    f['north'].display(1, 3, 65, ('~mannequin', None, '~sewing_machine')), f['north'].display(11, 13, 65, ('~umbrella', '~umbrella', None))
    f['east'].window(2, 71, 2, 3, thin=True), f['east'].window(6, 71, 2, 3, thin=True, lit=True)
    # saw-tooth roof: three glass fronts to the east
    for k in range(3):
        a = x0 + 5 * k
        for i in range(5):
            w.fill(a + i, 77, z0, a + i, 77 + i, z1, INNER)
            w.fill(a + i, 78 + i, z0 - 1, a + i, 78 + i, z1 + 1, f'{PLUM.stairs}[facing=east]')
            for z in (z0, z1):
                w.fill(a + i, 77, z, a + i, 77 + i, z, bricks(112, 0))
        w.fill(a + 4, 78, z0 + 1, a + 4, 81, z1 - 1, LAMP if k == 1 else 'light_gray_stained_glass')
    # the biggest umbrella of the town, open since the day the rain stopped mattering
    big_umbrella(w, -73.5, -21.0, 87, 7.6)


def big_umbrella(w, cx, cz, y, r):
    def dome(X, Y_, Z):
        d = np.hypot(X + .5 - cx, Z + .5 - cz)
        a = np.arctan2(Z + .5 - cz, X + .5 - cx)
        rim = r - .9 * np.abs(np.cos(4 * a))                     # scallops
        h = y + 4.6 * (1 - (d / r) ** 2) - 1.2 * (d > rim - 1)
        return (d <= rim) & (Y_ <= h) & (Y_ > h - 1.4)

    def sector(x, y_, z):
        a = np.arctan2(z + .5 - cz, x + .5 - cx) + math.pi / 8
        return (np.floor(a / (math.pi / 4)).astype(int) % 2 == 0).astype(int)
    w.put((cx - 9, y - 4, cz - 9, cx + 9, y + 7, cz + 9), dome, By(sector, [n('~plaster_ivory'), n('~roof_plum')]))
    px, pz = math.floor(cx), math.floor(cz)
    w.fill(px, 78, pz, px, y + 4, pz, n('~timber_beam')), w.fill(px, y + 5, pz, px, y + 6, pz, 'lightning_rod')


def tram_depot(w):
    box = x0, x1, z0, z1 = -81, -67, 6, 15
    shell(w, box, 73, bricks(121), 72)
    zc = (z0 + z1) // 2
    w.tunnel(x1, zc - 1, x1, zc + 2, Y, 3, 'x', 'round', 2)
    w.tunnel(-76, z0, -72, z0, Y, 3, 'z', 'round', 2.5), w.tunnel(-76, z1, -72, z1, Y, 3, 'z', 'round', 2.5)
    for a, b in ((-78, -77), (-71, -70)):
        w.fill(a, Y, zc, b, 72, zc + 1, n('~hull_rib'))
    f = faces(w, box)
    for k, q in f.items():
        for u in ([0, 4, 10, 14] if k in ('north', 'south') else [0, 9]):
            q.fill(u, Y + 1, u, 73, TRIM, where='solid')
        q.cornice(73, u0=-1, u1=q.W)
    for k in ('north', 'south'):
        q = f[k]
        for u in (1, 11):
            q.window(u, 68, 3, 4, lit=(k == 'north') == (u == 1), thin=True, sill=None if k == 'north' else SALT)
    f['south'].display(1, 3, 65, ('~suitcases', '~town_bench', None)), f['south'].display(11, 13, 65, (None, '~bicycle_coral', None))
    f['east'].window(1, 69, 1, 3, thin=True, lit=True), f['east'].window(8, 69, 1, 3, thin=True)
    roof(w, box, 74, TEAL, 'x', gable=bricks(122, 0), rake=TIMBER)
    tram(w)


def tram(w):
    """Number 4, eighty years late, through the depot roof with its nose over the square."""
    x0, x1 = -76, -73
    for z in range(-2, 15):
        b = 71 + int(math.floor((z + 2) * .3))
        w.fill(x0 - 1, b, z, x1 + 1, b + 7, z, 'air')
        nose, tail = z <= -1, z >= 14
        a0, a1 = (x0 + 1, x1 - 1) if z == -2 else (x0, x1)
        w.fill(a0, b + 1, z, a1, b + 1, z, n('~tarred_planks'))
        if z in (1, 2, 9, 10):
            w.set(x0, b, z, n('~cathedral_pillar[axis=x]')), w.set(x1, b, z, n('~cathedral_pillar[axis=x]'))
        w.fill(a0, b + 2, z, a1, b + 5, z, 'air' if not (nose or tail) else n('~plaster_ivory'))
        for x in (a0, a1):
            w.set(x, b + 2, z, n('~hull_trim'))
            post = z % 3 == 1 or tail
            w.fill(x, b + 3, z, x, b + 4, z, n('~plaster_ivory') if post else 'glass_pane')
            w.set(x, b + 5, z, n('~plaster_ivory'))
        if nose or tail:
            w.fill(a0, b + 2, z, a1, b + 2, z, n('~hull_trim'))
        if z == -2:
            w.fill(a0, b + 2, z, a1, b + 2, z, LAMP)
            w.fill(a0, b + 3, z, a1, b + 4, z, 'light_gray_stained_glass')
            w.fill(x0, b + 1, z, x1, b + 1, z, n('~bronze_trim'))
        if z == -1:
            w.fill(x0 + 1, b + 3, z, x1 - 1, b + 4, z, DARK)
        if z % 4 == 0 and not (nose or tail):
            w.fill(x0 + 1, b + 5, z, x1 - 1, b + 5, z, LAMP)
        w.fill(a0, b + 6, z, a0, b + 6, z, f'{TAR.stairs}[facing=east]'), w.fill(a1, b + 6, z, a1, b + 6, z, f'{TAR.stairs}[facing=west]')
        w.fill(a0 + 1, b + 6, z, a1 - 1, b + 6, z, TAR.block)
    w.curve([(-74, 81, 7), (-74, 84, 4), (-74, 88, 3)], 'iron_chain', .5)


# == small things ======================================================================================================
class Half:
    """The finished map seen from one team: 'b' mirrors x and facings, so decorate() can use west-half coordinates."""

    def __init__(s, w, side):
        s.w, s.b = w, side == 'b'

    def _t(s, b):
        if s.b and isinstance(b, str):
            b = b.replace('=east', '=#').replace('=west', '=east').replace('=#', '=west')
        return b

    def fill(s, x0, y0, z0, x1, y1, z1, b, where=None):
        if s.b:
            x0, x1 = -1 - x1, -1 - x0
        return s.w.fill(x0, y0, z0, x1, y1, z1, s._t(b), where=where)

    def set(s, x, y, z, b):
        s.fill(x, y, z, x, y, z, b)

    def prop(s, x, y, z, name, facing=None, **k):
        s.w.prop(-1 - x if s.b else x, y, z, name, facing=OPP[facing] if s.b and facing in ('east', 'west') else facing, **k)

    def get(s, x, y, z):
        return s.w.get(-1 - x if s.b else x, y, z)


def put(w, x, z, name, facing='south', y=Y):
    w.prop(x, y, z, n('~' + name), facing=facing)


def on_roof(w, x, z, name, facing='south', base=None):
    """Something lives up there: the ridge block under it becomes a full one."""
    t = int(np.ravel(w.top(x, z, x, z))[0])
    if base:
        w.set(x, t, z, n(base))
    w.prop(x, t + 1, z, n('~' + name), facing=facing)


def street_lamp(w, x, z, facing='south', bent=False, h=1):
    w.fill(x, Y, z, x, Y + h - 1, z, n('~street_lamp_pole'))
    put(w, x, z, 'street_lamp_bent' if bent else 'street_lamp', facing, Y + h)


# == the nine blockers: every one a small building of its own ==========================================================
def kiosk_roof(w, x0, x1, z0, z1, y, fam):
    return w.hip(x0, z0, x1, z1, y, fam, over=1, steep=1, fill=TIMBER.block)


def clock_kiosk(w):
    """Repairs while you wait. He is still waiting. The shop sign is a pocket watch, seven blocks across."""
    x0, x1, z0, z1 = -51, -50, -36, -32
    f = faces(w, (x0, x1, z0, z1))
    w.fill(x0, Y, z0, x1, Y, z1, PLINTH), w.fill(x0, Y + 1, z0, x1, Y + 4, z1, n('~hull_planks'))
    for z in (z0, z1):
        w.fill(x0, Y + 1, z, x1, Y + 4, z, n('~timber_beam'))
    f['west'].niche(1, 65, '~clock_no_hands'), f['west'].niche(3, 65, '~clock_no_hands'), f['east'].niche(2, 65, '~clock_no_hands')
    for k in ('west', 'east'):
        f[k].fill(1, 67, 3, 67, LAMP)
        f[k].fill(0, 68, 4, 68, '~hull_trim')
    f['south'].fill(0, 65, 1, 66, '~timber_planks'), f['south'].fill(0, 67, 1, 67, LAMP)
    kiosk_roof(w, x0, x1, z0, z1, 69, PLUM)
    w.fill(x0 - 1, 69, z0, x0 - 1, 69, z1 + 1, 'air')            # the jump from the breakwater lands here
    w.fill(x0, 70, -33, x1, 71, -33, n('~bronze_plate'))
    for x, k in ((x0, 'west'), (x1, 'east')):
        q = Face(w, x, -36 if k == 'west' else -30, k, 7)
        q.dial(3, 74, 3.4, ring='~bronze_plate')
    w.fill(x0, 78, -33, x1, 78, -33, n('~bronze_plate')), w.fill(x0, 79, -34, x1, 79, -32, n('~bronze_trim'))


def umbrella_rack(w):
    """The rain cover rental: bolts of cloth, two dress forms, and the sample that nobody managed to fold."""
    x0, x1, z0, z1 = -60, -59, -34, -29
    f = faces(w, (x0, x1, z0, z1))
    w.fill(x0, Y, z0, x1, Y, z1, n('~timber_planks')), w.fill(x0, Y + 1, z0, x1, Y + 5, z1, n('~timber_planks'))
    for z in (z0, z1):
        w.fill(x0, Y, z, x1, Y + 5, z, n('~timber_beam'))
    f['west'].niche(1, 65, '~mannequin'), f['west'].niche(4, 65, '~mannequin')
    f['east'].niche(2, 65, '~sewing_machine', 1), f['east'].niche(3, 65, '~mannequin')
    for q in (f['west'], f['east']):
        for u, c in zip(range(1, 5), ('niskowoda:brick_cloth', 'niskowoda:rose_cloth', 'niskowoda:teal_cloth', 'niskowoda:rose_cloth')):
            q.fill(u, 68, u, 68, c)
        q.fill(1, 67, 4, 67, LAMP)
        q.fill(0, 69, 5, 69, '~timber_beam[axis=z]')
    cloth(w, -59, -30, 71, 3.6, 2.4, ('~plaster_ivory', '~roof_plum'))              # one block of air to the breakwater: no way down over the cloth
    w.fill(-59, 70, -30, -59, 72, -30, n('~timber_beam')), w.fill(-59, 74, -30, -59, 74, -30, 'lightning_rod')


def cloth(w, cx, cz, y, r, h, cols, seg=8):
    """Round umbrella skin with sectors; cx, cz may lie on a block edge."""
    def skin(X, Y_, Z):
        d = np.hypot(X + .5 - cx, Z + .5 - cz)
        a = np.arctan2(Z + .5 - cz, X + .5 - cx)
        rim = r - .6 * np.abs(np.cos(seg / 2 * a))
        t = y + h * (1 - (d / r) ** 2)
        return (d <= rim) & (Y_ <= t) & (Y_ > t - 1.25)
    k = math.ceil(r) + 1
    w.put((cx - k, y - 1, cz - k, cx + k, y + math.ceil(h) + 1, cz + k), skin,
          By(lambda x, y_, z: (np.floor((np.arctan2(z + .5 - cz, x + .5 - cx) + math.pi / seg) / (2 * math.pi / seg)).astype(int) % len(cols)), [n(c) for c in cols]))


def shrine(w):
    """The candle seller's wayside saint. People still bring wax; the fish on his arm is newer."""
    x0, x1, z0, z1 = -27, -26, -29, -26
    f = faces(w, (x0, x1, z0, z1))
    w.fill(x0, Y, z0, x1, Y, z1, PLINTH), w.fill(x0, Y + 1, z0, x1, Y + 5, z1, TRIM)
    q = f['west']
    q.fill(1, 65, 2, 67, LAMP, -1)
    q.niche(1, 65, '~saint_fish', 3), q.niche(2, 65, '~votive_stand', 3)
    q.set(1, 67, f'{SALT.stairs}[facing=@l,half=top]'), q.set(2, 67, f'{SALT.stairs}[facing=@r,half=top]')
    q.fill(0, 69, 3, 69, '~cathedral_carved'), f['east'].fill(0, 69, 3, 69, '~cathedral_carved')
    for k in ('west', 'north', 'south'):
        f[k].awnings(0, f[k].W - 1, 68)
    for i, (x, z) in enumerate(((-27, -29), (-27, -28), (-26, -27), (-27, -26), (-26, -29), (-26, -26))):       # no roof, only wax: one can land here
        put(w, x, z, 'candle_cluster', ('west', 'north', 'south')[i % 3], 70)


def oven(w):
    """The street oven of Piekarska. Somebody kept the fire in all the time; ask no questions, take a roll."""
    x0, x1, z0, z1 = -53, -52, 16, 20
    f = faces(w, (x0, x1, z0, z1))
    w.fill(x0, Y, z0, x1, Y, z1, PLINTH), w.fill(x0, Y + 1, z0, x1, Y + 4, z1, BRICK)
    q = f['west']
    q.fill(1, 65, 3, 66, 'magma_block'), q.fill(2, 67, 2, 67, 'magma_block')
    q.set(1, 66, f'{SALT.stairs}[facing=@l,half=top]'), q.set(3, 66, f'{SALT.stairs}[facing=@r,half=top]')
    q.set(1, 67, SALT.block), q.set(3, 67, SALT.block), q.fill(1, 68, 3, 68, SALT.block)
    q.fill(0, 64, 4, 64, SALT.block)
    e = f['east']
    e.niche(1, 65, '~market_stall'), e.niche(3, 65, '~market_stall'), e.fill(1, 67, 3, 67, LAMP)
    for u in (0, 2, 4):
        e.fill(u, 65, u, 68, '~timber_beam')
    f['south'].fill(0, 65, 1, 66, '~cask_salt'), f['north'].fill(0, 65, 1, 66, '~cask_salt')
    w.fill(x0, 69, z0, x1, 69, z1, SALT.slab)
    w.fill(x0, 69, z0 + 1, x1, 70, z1 - 1, BRICK), w.fill(x0, 71, z0 + 1, x1, 71, z1 - 1, SALT.slab)
    w.fill(x0, 71, 18, x1, 75, 18, BRICK), w.fill(x0, 76, 18, x1, 76, 18, f'{SALT.slab}'), w.fill(x0, 77, 18, x0, 77, 18, 'flower_pot')


def boat_shed(w):
    """Skipper Wawrzyn stood his boat on its stern and lived in it. Rent: none. View: down."""
    x0, x1, z0, z1 = -68, -67, 21, 25
    for y in range(Y, 76):
        k = 0 if y < 69 else 1 if y < 73 else 2
        w.fill(x0, y, z0 + k, x0, y, z1 - k, n('~hull_planks'))
        w.fill(x1, y, z0 + k, x1, y, z1 - k, n('~hull_planks') if y >= 70 else 'air')
        for z in (z0 + k, z1 - k):
            w.fill(x0, y, z, x1, y, z, 'warped_planks')
        w.set(x0, y, 23, n('~hull_rib'))
        if y >= 67:
            w.fill(x0 - 1, y, 23, x0 - 1, y, 23, n('~hull_rib') if y < 75 else 'air')
    for y in (69, 73):                                         # stepped bow, softened
        k = 0 if y == 69 else 1
        for x in (x0, x1):
            w.set(x, y, z0 + k, f'{HULL.stairs}[facing=south]'), w.set(x, y, z1 - k, f'{HULL.stairs}[facing=north]')
    w.fill(x1, 67, 22, x1, 67, 24, f'{HULL.slab}[type=top]')
    for z, q in ((22, 'oars'), (23, 'anchor_leaning'), (24, 'oars')):
        put(w, x1, z, q, 'east')
    put(w, x1, 22, 'pot_plant', 'east', 68), put(w, x1, 24, 'gramophone', 'east', 68)
    w.set(x1, 69, 23, 'lantern[hanging=true]')
    w.fill(x0, 76, 23, x0, 77, 23, 'iron_chain')


def tram_kiosk(w):
    """Ticket office of line 4. The board has shown the next tram for eighty years; it was right, only the time was missing."""
    x0, x1, z0, z1 = -83, -82, -9, -5
    f = faces(w, (x0, x1, z0, z1))
    w.fill(x0, Y, z0, x1, Y, z1, PLINTH), w.fill(x0, Y + 1, z0, x1, Y + 5, z1, n('~hull_planks'))
    q = f['east']
    for u in (0, 4):
        w.fill(x0, 65, z1 - u, x1, 69, z1 - u, n('~timber_beam'))
    q.fill(1, 65, 3, 65, '~hull_trim'), q.fill(1, 66, 3, 67, LAMP, -1), q.fill(1, 66, 3, 67, 'glass_pane'), q.fill(1, 68, 3, 68, '~timber_planks')
    f['west'].fill(1, 66, 3, 67, '~plaster_ivory')
    q.prop(2, 68, '~hymn_board', 1), q.fill(0, 69, 4, 69, '~hull_trim')
    for k in ('north', 'south'):
        f[k].fill(0, 65, 1, 66, '~plaster_ivory'), f[k].fill(0, 67, 1, 67, LAMP), f[k].fill(0, 68, 1, 68, '~hull_trim')
        f[k].prop(0, 65, '~hymn_board', 1), f[k].prop(1, 66, '~deck_barometer', 1)
    kiosk_roof(w, x0, x1, z0, z1, 70, TEAL)
    w.fill(x1, 72, z0, x1, 79, z1, n('~tarred_planks')), w.fill(x1, 79, z0, x1, 79, z1, n('~hull_trim'))
    q.picture(1, 73, ('#.#', '#.#', '###', '..#', '..#'), {'#': LAMP}, 0)


def cask_stack(w):
    """Herring, flour, salt, herring. The top one is taken."""
    x0, x1, z0, z1 = -33, -32, 18, 21
    w.fill(x0, Y, z0, x1, Y + 3, z1, n('~cask[axis=x]'))
    for x, y, z, b in ((x0, 65, 19, '~cask_herring'), (x1, 64, 18, '~cask_salt'), (x0, 66, 21, '~cask_salt'), (x1, 66, 20, '~cask_herring'),
                       (x0, 64, 21, '~net_bale'), (x1, 65, 21, '~net_bale'), (x0, 67, 18, '~cask_salt')):
        w.set(x, y, z, n(b))
    w.fill(x0, 67, z1, x1, 67, z1, 'air'), w.fill(x0, 67, z0, x1, 67, z0, n('~timber_slab'))
    for z in (z0, z1):
        w.set(x0, 65, z, n('~cask[axis=y]')), w.set(x1, 66, z, n('~cask[axis=z]'))
    put(w, x0, 21, 'crate_cat', 'west', 67), put(w, x0, 19, 'barrel_lying', 'west', 68), put(w, x1, 21, 'barrel_broken', 'east', 67), put(w, x1, 20, 'rope_coil', 'south', 68)


def hearth(w):
    """All that is left of number 9 is the fireplace, and it is on."""
    x0, x1, z0, z1 = -28, -27, 8, 11
    f = faces(w, (x0, x1, z0, z1))
    w.fill(x0, Y, z0, x1, Y + 6, z1, BRICK), w.fill(x0, Y, z0, x1, Y, z1, PLINTH)
    q = f['west']
    q.fill(1, 64, 2, 65, 'air'), q.fill(1, 64, 2, 64, 'campfire[facing=@out]'), q.fill(1, 64, 2, 65, 'polished_blackstone_bricks', -1)
    for u in (0, 3):
        q.fill(u, 64, u, 65, SALT.block)
    q.fill(0, 66, 3, 66, SALT.block), q.fill(0, 66, 3, 66, f'{SALT.slab}[type=top]', 1)
    q.fill(0, 67, 3, 69, WALLPAPER)
    q.prop(0, 67, '~candle_cluster', 1), q.prop(1, 67, '~bottle_ship', 1), q.prop(3, 67, '~candle_cluster', 1), q.prop(2, 68, '~deck_barometer', 1)
    q.fill(0, 70, 3, 70, SALT.block)
    e = f['east']
    e.fill(0, 65, 3, 69, By(lambda x, y, z: (noise.fbm(x, y, z, 3, 2, 171) > .5).astype(int), [n('~plaster_ivory_peeled'), BRICK]))
    w.set(x0, 71, z0, f'{SALT.stairs}[facing=south]'), w.set(x1, 71, z0, f'{SALT.stairs}[facing=south]')
    w.set(x0, 71, z1, f'{SALT.stairs}[facing=north]'), w.set(x1, 71, z1, f'{SALT.stairs}[facing=north]')
    chimney(w, x0, z0 + 1, 71, 79, 2, 2)


def post_office(w):
    """Letters of the last eighty years, sorted by tide."""
    x0, x1, z0, z1 = -28, -27, -14, -11
    f = faces(w, (x0, x1, z0, z1))
    w.fill(x0, Y, z0, x1, Y, z1, PLINTH), w.fill(x0, Y + 1, z0, x1, Y + 4, z1, n('~timber_planks'))
    for z in (z0, z1):
        w.fill(x0, Y + 1, z, x1, Y + 4, z, TRIM)
    q = f['west']
    q.niche(1, 65, '~post_box'), q.niche(2, 65, '~post_box')
    for k in ('west', 'east'):
        f[k].fill(1, 67, 2, 67, LAMP), f[k].fill(0, 68, 3, 68, '~hull_trim')
    f['east'].prop(1, 65, '~hymn_board', 1), f['east'].prop(2, 66, '~hymn_board', 1)
    kiosk_roof(w, x0, x1, z0, z1, 69, PLUM)
    w.fill(x0, 70, -13, x1, 70, -12, PLUM.block)
    put(w, x0, -13, 'gull_post', 'west', 71), put(w, x1, -12, 'gull_nest', 'east', 71)


# == goods, stalls =====================================================================================================
def counter(w, x0, z0, x1, z1, base, goods, facing):
    """1.5 high cover as a market table: a row of full blocks with produce on top."""
    w.fill(x0, Y, z0, x1, Y, z1, n(base) if isinstance(base, str) else base)
    k = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            put(w, x, z, goods[k % len(goods)], facing[k % len(facing)] if isinstance(facing, (list, tuple)) else facing, Y + 1)
            k += 1




def stall(w, box, front, cloth_, goods, sign):
    """Market stall with a tent roof, a lit back wall and its trade as a big sculpture on top."""
    F = faces(w, box)[front]
    W = F.W
    F.fill(0, 64, W - 1, 64, '~hull_trim', 0, -1), F.fill(0, 64, W - 1, 64, f'{TIMBER.block}', -1)
    F.fill(0, 65, W - 1, 66, '~timber_planks', -1), F.fill(1, 66, W - 2, 66, LAMP, -1)
    for u, g in enumerate(goods):
        F.fill(u, 65, u, 67, 'air'), F.prop(u, 65, '~' + g, 0)
    for u in (0, W - 1):
        F.fill(u, 65, u, 69, '~timber_beam', -1)
        F.fill(u, 66, u, 69, 'iron_chain')
    F.fill(1, 67, W - 2, 69, 'air', 0, -1)
    F.fill(W // 2, 68, W // 2, 69, 'iron_chain'), F.set(W // 2, 67, 'lantern[hanging=true]')
    for u in range(-2, W + 2):
        c = cloth_ if u % 2 else CREAM[cloth_]
        F.fill(u, 68, u, 71, 'air', -3, 2)
        F.set(u, 68, f'{c}_stairs[facing=@in]', 2), F.set(u, 69, f'{c}_stairs[facing=@in]', 1)
        F.fill(u, 70, u, 70, f'{c}_slab', -1, 0)
        F.set(u, 69, f'{c}_stairs[facing=@out]', -2), F.set(u, 68, f'{c}_stairs[facing=@out]', -3)
    for u in (0, W - 1):
        F.fill(u, 68, u, 69, '~timber_beam', -1), F.fill(u, 68, u, 69, 'iron_chain')
    for u in range(-1, W + 1):                                  # beam that carries the cloth
        F.set(u, 69, '~timber_beam[axis=@ax]', -1)
    F.fill(1, 70, 1, 72, '~timber_beam', 0, 0) if W < 4 else None
    sign(F, W / 2, F.fill)
    B = faces(w, box)[OPP[front]]
    B.prop(0, 65, '~hymn_board', 1), B.prop(W - 1, 66, '~life_ring', 1)


def big_herring(F, mid, put):
    """The catch of the day, eleven blocks long: scales on the back, a pale belly, a bronze gill, an eye that glows."""
    for u in range(-7, 10):
        for y in range(72, 80):
            for d in range(-3, 3):
                a, b, c = u + .5 - mid, y + .5 - 75.4, d + .5
                k = 1 - max(0, -a) * .055                                # thinner towards the tail
                body = (a / 5.2) ** 2 + (b / (2.35 * k)) ** 2 + (c / (1.75 * k)) ** 2 <= 1
                tail = -7.2 < a < -4 and abs(b) < (-a - 3.4) * .95 and abs(b) > (-a - 5.6) * .9 and abs(c) < 1
                fin = -1.6 < a < 2 and 1.6 < b < 3.4 - .5 * abs(a - .8) and abs(c) < 1
                if not (body or tail or fin):
                    continue
                m = '~verdigris_plate' if fin or tail else '~bronze_trim' if 2.2 < a < 3.1 else '~roof_teal' if b > -.1 else '~plaster_ivory'
                if 3.1 < a < 4.1 and 0 < b < 1.1 and abs(c) > 1:
                    m = LAMP
                put(u, y, u, y, m, d)


def big_loaf(F, mid, put):
    """Bread as it should be: round, brown on top, floury below, cut four times."""
    for u in range(-7, 10):
        for y in range(72, 79):
            for d in range(-3, 3):
                a, b, c = u + .5 - mid, y + .5 - 73.6, d + .5
                if b < -1.4 or (abs(a) / 5.4) ** 2.4 + (abs(b) / 2.9) ** 2 + (abs(c) / 2.6) ** 2.2 > 1:
                    continue
                cut = (a * 1.1 + c * .8 + .4) % 3.2 < 1.05 and b > .5
                put(u, y, u, y, '~plaster_ivory' if cut else CRUST if b < -.4 else 'stripped_jungle_wood', d)


def stalls(w):
    stall(w, (-61, -60, -22, -20), 'east', 'niskowoda:teal_cloth', ('crate_fish', 'lobster_pot', 'crate_fish'), big_herring)
    stall(w, (-60, -58, 18, 19), 'north', 'niskowoda:rose_cloth', ('crate_oranges', 'market_stall', 'crate_bells'), big_loaf)


def covers(w):
    """The 1.5 high things are tables, and everything on them is for sale."""
    counter(w, -52, -16, -51, -15, '~cask_herring', ('crate_fish', 'lobster_pot', 'crate_oranges', 'crate_fish'), ('west', 'south', 'east', 'east'))
    counter(w, -52, 9, -51, 10, '~timber_planks', ('crate_cat', 'crate_oranges', 'cutlery_chest', 'crate_bells'), ('west', 'west', 'east', 'east'))
    counter(w, -30, 3, -29, 4, '~hull_planks', ('crate_bells', 'cutlery_chest', 'crate_cat', 'crate_bells'), ('west', 'south', 'east', 'east'))
    counter(w, -57, -8, -56, -6, '~hull_trim', ('lobster_pot', 'giant_clam', 'crate_fish'), 'west')
    counter(w, -60, -17, -56, -17, TRIM, ('pot_plant', 'coral_brain', 'pot_plant', 'pot_plant', 'crate_oranges'), 'north')
    counter(w, -62, 9, -62, 14, '~timber_planks', ('crate_oranges', 'crate_cat', 'market_stall', 'market_stall', 'crate_oranges', 'crate_bells'), 'east')


# == pond ==============================================================================================================
def pond(w):
    cx, cz, r = POOL
    w.disc(cx, cz, Y - 1, r + 2.6, n('~paving_large'))
    w.disc(cx, cz, Y - 1, r + 1.5, n('~mosaic_currents')), w.disc(cx, cz, Y - 1, r, 'water')
    w.disc(cx, cz, Y - 2, r, Mix({n('~wet_sand'): 3, n('~glass_gravel'): 2, n('~shell_sand'): 1}, 4, 131))
    w.disc(cx, cz, Y - 2, 4.6, n('~mosaic_plain')), w.disc(cx, cz, Y - 2, 3.5, n('~verdigris_tiles'))
    for x, z in ((-52, -3), (-47, -9), (-47, 3), (-41, -5)):
        w.set(x, Y - 2, z, SEALAMP)
    # the four posts of the fountain are lanterns now; four chains hold the herring, or it would be gone
    for x, z, top in ((-54, -10, 72), (-39, -10, 71), (-54, 3, 71), (-39, 3, 72)):
        w.fill(x, Y, z, x + 1, top - 2, z + 1, TRIM), w.fill(x, Y, z, x + 1, Y, z + 1, PLINTH)
        w.fill(x, Y + 1, z, x + 1, Y + 1, z + 1, n('~salt_brick_mossy')), w.fill(x, Y + 4, z, x + 1, Y + 4, z + 1, n('~bronze_trim'))
        w.walls(x - 1, top - 2, z - 1, x + 2, top - 2, z + 2, f'{SALT.slab}[type=top]', where='air')
        w.fill(x, top - 1, z, x + 1, top, z + 1, LAMP)
        w.walls(x - 1, top + 1, z - 1, x + 2, top + 1, z + 2, BRONZE.slab, where='air'), w.fill(x, top + 1, z, x + 1, top + 1, z + 1, n('~bronze_plate'))
    for (x, z, top), (fx, fy, fz) in zip(((-54, -10, 72), (-39, -10, 71), (-54, 3, 71), (-39, 3, 72)), ((-48, 77, -9), (-45, 77, -9), (-48, 77, 0), (-45, 77, 0))):
        garland(w, (x + (fx > x), top + 2, z + (fz > z)), (fx, fy, fz), 0)       # taut: it pulls
    herring(w, cx)


def herring(w, cx):
    """A clockwork herring in mid leap, nose to the sea. It has tried to get home for eighty years; the key is in its back."""
    from scipy.interpolate import make_interp_spline
    zs = np.linspace(-13.6, 4.2, 240)                           # nose .. tail
    kz, ky = np.array([-13.6, -10, -5, 0, 4.2]), np.array([76.0, 78.0, 79.3, 78.6, 76.6])
    ys = make_interp_spline(kz, ky, k=3)(zs)
    t = (zs + 13.6) / 17.8
    hh = np.interp(t, [0, .08, .25, .45, .7, .9, 1], [.7, 1.5, 2.6, 3.0, 2.2, 1.2, .8])
    ww = np.interp(t, [0, .08, .25, .45, .7, .9, 1], [.8, 1.3, 2.0, 2.1, 1.5, .9, .7])

    def look(Z, f):
        return np.interp(Z + .5, zs, f)

    def rel(y, z):
        return (y + .5 - look(z, ys)) / look(z, hh)

    def body(X, Y_, Z):
        mouth = (Z <= -12) & (np.abs(Y_ + .5 - look(Z, ys) + .4) < .55)
        return (Z >= -14) & (Z <= 3) & (rel(Y_, Z) ** 2 + ((X + .5 - cx) / look(Z, ww)) ** 2 <= 1.02) & ~mouth

    def skin(x, y, z):
        q = rel(y, z)
        i = np.where(q > .12, 0, 1)                            # dark scaled back, pale belly
        i = np.where((z == -9) | ((z == 1) & (q < .6)), 2, i)
        return np.where((z < -9) & (q > -.1), 3, i)
    w.put((-49, 70, -14, -44, 84, 4), body, By(skin, [n('~roof_teal'), n('~plaster_ivory'), n('~bronze_trim'), n('~bronze_plate')]))
    for x, o in ((-48, -49), (-45, -44)):                       # eyes: a lamp in a dark ring
        w.fill(x, 76, -13, x, 79, -10, n('~tarred_planks'), where='solid'), w.fill(o, 76, -13, o, 79, -10, n('~tarred_planks'), where='solid')
        w.fill(x, 77, -12, x, 78, -11, DIAL), w.fill(o, 77, -12, o, 78, -11, DIAL, where='solid')
    # tail fork, small back fin, breast fins
    w.put((-47, 70, 3, -46, 84, 8), lambda X, Y_, Z: (np.abs(Y_ + .5 - 76.6) <= (Z - 1.4) * .9) & (np.abs(Y_ + .5 - 76.6) >= (Z - 4.6) * 1.5), n('~roof_teal'))
    w.put((-47, 78, -1, -46, 84, 3), lambda X, Y_, Z: (Y_ + .5 <= look(Z, ys) + look(Z, hh) + 1.0 + .5 * (Z + 1)), n('~roof_teal'), 'air')
    for x, d in ((-49, -1), (-44, 1)):
        w.fill(min(x, x + d), 76, -8, max(x, x + d), 76, -7, BRONZE.slab, where='air')
    # the key stands upright on its back, where the whole town can see that nobody has wound it
    w.fill(-47, 82, -6, -46, 84, -6, n('~bronze_plate'))
    w.fill(-47, 85, -9, -46, 88, -3, n('~bronze_plate')), w.fill(-47, 86, -8, -46, 87, -7, 'air'), w.fill(-47, 86, -5, -46, 87, -4, 'air')
    for z, f in ((-9, 'south'), (-3, 'north')):
        w.fill(-47, 88, z, -46, 88, z, f'{BRONZE.stairs}[facing={f}]'), w.fill(-47, 85, z, -46, 85, z, f'{BRONZE.stairs}[facing={f},half=top]')


def geysers(w):
    """Patina green means: this one throws you up to Falochron."""
    for (gx, gy, gz), _, _ in GEYSERS:
        w.disc(gx, gz, Y - 1, 4.3, n('~mosaic_plain')), w.disc(gx, gz, Y - 1, 3.2, n('~verdigris_tiles'))
        w.disc(gx, gz, Y - 2, 1.6, SEALAMP), w.disc(gx, gz, Y - 1, 1.6, n('~verdigris_grate'))


def jelly_square(w):
    """Plac Meduzy: a round arcade, half of it still standing, jellyfish lamps, and the jellyfish of the mosaic."""
    mx, mz = CAMPS[2][1][0], CAMPS[2][1][2]
    w.disc(mx, mz, Y - 1, 10.4, n('~paving_large')), w.disc(mx, mz, Y - 1, 9.5, n('~cobbles')), w.disc(mx, mz, Y - 1, 8.5, n('~paving_large'))

    def jelly(X, Y_, Z):
        p, q = X + .5 - mx, Z + .5 - mz
        rim = -.6 + .7 * np.abs(np.sin(p * 1.05))
        dome = ((p / 5.4) ** 2 + ((q + .8) / 5.6) ** 2 <= 1) & (q < rim)
        arms = np.zeros(np.broadcast(p, q).shape, bool)
        for k in (-3.6, -1.8, 0, 1.8, 3.6):
            arms |= (np.abs(p - k - .8 * np.sin(q * .9 + k)) < .62) & (q >= -.6) & (q < 7.6 - .35 * k * k)
        return dome | arms

    def tone(x, y, z):
        p, q = x + .5 - mx, z + .5 - mz
        inner = (p / 4.3) ** 2 + ((q + .8) / 4.4) ** 2 <= 1
        return np.where((q > -.6) | inner, 0, 1)
    w.put((-80, Y - 1, -12, -62, Y - 1, 6), jelly, By(tone, [n('~dead_coral_mauve'), n('~mosaic_plain')]))
    # greybox posts, now columns of one height with an entablature between neighbours
    posts = [(-63, -7, -63, -7), (-69, -12, -69, -12), (-75, -12, -74, -12), (-80, -7, -79, -7), (-80, 0, -79, 0), (-75, 5, -74, 5), (-68, 5, -68, 5), (-63, 0, -63, 0)]
    tops = [71, 70, 71, 70, 67, 71, 67, 71]
    for (a, b, c, d), t in zip(posts, tops):
        w.fill(a, Y, b, c, t, d, n('~cathedral_pillar')), w.fill(a, Y, b, c, Y, d, PLINTH)
        w.fill(a, Y + 1, b, c, Y + 1, d, n('~cathedral_carved'))
        if t >= 70:                                             # bronze collar and a capital
            w.fill(a, 69, b, c, 69, d, n('~bronze_trim')), ring(w, (a, c, b, d), t, SLATE)
        if t < 70:                                              # broken ones carry a reef
            for x in range(a, c + 1):
                put(w, x, b, 'coral_antler' if x % 2 else 'coral_fan', 'south', t + 1)

    def arc(X, Y_, Z):
        q = np.hypot(X + .5 - mx, Z + .5 - mz)
        a = np.degrees(np.arctan2(Z + .5 - mz, X + .5 - mx)) % 360
        return (np.abs(q - 9.1) < .85) & (((a > 205) & (a < 352 + 8 * (Y_ - 72))) | (a > 356) | (a < 22))
    w.put((-82, 72, -14, -60, 73, 8), arc, Mix({n('~cathedral_carved'): 1}, 3, 1))
    w.put((-82, 73, -14, -60, 73, 8), arc, SLATE.slab)
    for a in (222, 246, 272, 300, 326, 8):                      # jellyfish lamps, a skirt and three threads each
        x, z = math.floor(mx + 9.1 * math.cos(math.radians(a))), math.floor(mz + 9.1 * math.sin(math.radians(a)))
        medusa(w, x, 71, z)


def medusa(w, x, y, z, L=1):
    """Hanging jellyfish lamp; y is the level of the first chain link."""
    w.fill(x, y - L + 1, z, x, y, z, 'iron_chain', where='air')
    w.fill(x, y - L, z, x, y - L, z, MEDUSA, where='air')


def stuck_boat(w):
    """'Halina', herring boat. She only wanted to ask for directions."""
    for x in range(-91, -78):
        yb = 72 + max(0, int((x + 90) * .3))
        if x > -85:
            w.fill(x, yb, -4, x, yb + 5, -1, 'air')
        else:
            w.fill(x, yb + 2, -4, x, yb + 4, -1, 'air')
        tip = x + 79                                            # 0 at the stem
        if tip == 0:
            w.fill(x, yb + 1, -3, x, yb + 4, -2, n('~hull_rib'))
            continue
        a, b = (-4, -1) if tip < -2 else (-3, -2)
        w.fill(x, yb, -3, x, yb, -2, n('~tarred_planks'))
        w.fill(x, yb + 1, a, x, yb + 1, b, n('~hull_planks'))
        for z in (a, b):
            w.fill(x, yb + 1, z, x, yb + 2, z, n('~hull_planks')), w.set(x, yb + 3, z, n('~hull_trim'))
        if tip >= -2:
            w.fill(x, yb + 2, -3, x, yb + 2, -2, n('~hull_planks')), w.fill(x, yb + 3, -3, x, yb + 3, -2, n('~hull_trim'))
    # torn wall around her, wheelhouse, mast with washing
    w.put((-85, 71, -6, -85, 80, 1), lambda X, Y_, Z: (np.hypot((Z + 2) / 1.2, (Y_ - 75.5)) + 1.4 * noise.fbm(X, Y_, Z, 3, 2, 181) < 4.4), BRICK, 'solid')
    w.fill(-84, 76, -4, -82, 79, -1, n('~plaster_ivory')), w.fill(-84, 78, -3, -82, 78, -2, LAMP), w.fill(-83, 78, -4, -83, 78, -1, LAMP)
    w.fill(-85, 80, -5, -81, 80, 0, HULL.slab)
    w.fill(-81, 77, -3, -81, 88, -3, n('~timber_beam')), w.fill(-81, 85, -5, -81, 85, 0, n('~timber_fence')), w.fill(-81, 89, -3, -81, 89, -3, 'lantern')
    for z in (-5, -4, -2, -1):
        w.prop(-81, 84, z, n('~sail_torn'), facing='east')


# == the street: lamps, chains, cloth ==================================================================================
def streets(w):
    # Zegarmistrzowska: the breakwater wall is a wall of stopped clocks
    F = Face(w, -84, -36, 'south', 60)
    F.dial(3, 72, 2.5), F.dial(18, 72, 3.4)
    F.fill(7, 67, 14, 67, '~timber_slab[type=top]'), F.fill(7, 71, 14, 71, '~hull_trim'), F.fill(7, 70, 14, 70, LAMP)
    for u, p in ((7, 'clock_no_hands'), (8, 'clock_no_hands'), (9, 'gramophone'), (10, 'clock_no_hands'), (12, 'clock_no_hands'), (13, 'merchant_scales'), (14, 'clock_no_hands')):
        F.prop(u, 68, '~' + p, 0)
    for u in (6, 15):                                           # pilasters with a carved head
        F.fill(u, 64, u, 71, TRIM), F.set(u, 64, '~cobbles'), F.set(u, 70, '~cathedral_carved'), F.set(u, 72, f'{SALT.slab}')
    for u, y, p in ((8, 65, 'deck_barometer'), (10, 65, 'hymn_board'), (13, 65, 'deck_barometer'), (1, 66, 'porthole'), (22, 66, 'deck_barometer'), (25, 65, 'hymn_board')):
        F.prop(u, y, '~' + p, 0)
    for u in (11, 24, 36, 46, 54):
        F.lamp(u, 69 if u == 11 else 70, 1 if u == 11 else 0)
    # Parasolnicza: umbrellas drying between the works and the wall
    for x, z, y, c, c2 in ((-82, -33, 73, 'niskowoda:brick_cloth', 'niskowoda:sailcloth'), (-81, -29, 72, 'niskowoda:teal_cloth', 'niskowoda:sailcloth'), (-69, -30, 73, 'niskowoda:brick_cloth', 'niskowoda:sailcloth'), (-65, -31, 74, 'niskowoda:rose_cloth', 'niskowoda:sailcloth')):
        garland(w, (x, y + 2, -36), (x, y + 2, -27), 0)
        umbrella(w, x, y, z, c, c2)
    for x, z, c, c2 in ((-78, -24, 'niskowoda:rose_cloth', 'niskowoda:sailcloth'), (-74, -21, 'niskowoda:brick_cloth', 'niskowoda:sailcloth'), (-70, -24, 'niskowoda:teal_cloth', 'niskowoda:sailcloth'), (-78, -19, 'niskowoda:rose_cloth', 'niskowoda:sailcloth'), (-70, -19, 'niskowoda:brick_cloth', 'niskowoda:sailcloth')):      # in the works
        umbrella(w, x, 71, z, c, c2, 2 if x == -74 else 1, 1)
    for x, z in ((-74, -24), (-79, -21), (-69, -21), (-74, -18)):
        w.fill(x, 71, z, x, 72, z, 'iron_chain', where='air'), w.fill(x, 70, z, x, 70, z, 'lantern[hanging=true]', where='air')
    # chains with lamps over the squares
    for p0, p1, sag, k in (((-84, 74, 3), (-80, 72, 5), .5, 1), ((-66, 73, -16), (-54, 72, -10), 1.5, 3), ((-66, 73, 8), (-54, 72, 4), 1.2, 2),
                           ((-44, 74, 17), (-52, 74, 18), 1, 2), ((-54, 74, 18), (-66, 73, 15), 1.5, 3), ((-44, 75, -24), (-50, 74, -32), .5, 1),
                           ((-30, 74, -12), (-26, 74, -12), 0, 1), ((-37, 74, -15), (-37, 73, -10), .5, 1), ((-37, 74, 5), (-37, 73, 4), 0, 0),
                           ((-30, 74, 12), (-25, 75, 12), .5, 1), ((-84, 74, 16), (-81, 73, 16), 0, 0), ((-84, 75, 24), (-68, 75, 23), 2, 3)):
        pts = garland(w, p0, p1, sag, lamps=k)
        if p0 in ((-44, 74, 17), (-84, 75, 24), (-66, 73, 8)):   # washing, still not dry
            for i, (x, y, z) in enumerate(pts[1:-1]):
                if i % 4 in (0, 1) and w.get(x, y - 1, z) == 'minecraft:air':
                    w.prop(x, y - 1, z, n('~sail_torn'), facing='south')
    # tram depot: lamps under the roof
    for x, z in ((-79, 10), (-74, 8), (-74, 13), (-69, 10)):
        w.fill(x, 70, z, x, 71, z, 'iron_chain', where='air'), w.fill(x, 69, z, x, 69, z, 'lantern[hanging=true]', where='air')
    # rooms of the clock house and the bakery
    for x, z in ((-36, -19), (-41, -19), (-34, 8), (-40, 9)):
        w.fill(x, 71, z, x, 72, z, 'iron_chain', where='air'), w.fill(x, 70, z, x, 70, z, 'lantern[hanging=true]', where='air')


def wall_things(w):
    """Everything that hangs on or sticks out of house fronts."""
    C = Face(w, -85, 30, 'east', 67)                            # whole front of the city wall: u = 30 - z
    u = lambda z: 30 - z
    for z in (-32, -20, -8, 1, 8, 14, 26):
        C.lamp(u(z), 70 if z not in (1, 8) else 68)
    C.awn(u(29), u(27), 68, 'niskowoda:brick_cloth')
    for z, y, p in ((-25, 66, 'hymn_board'), (-21, 67, 'life_ring'), (10, 66, 'porthole'), (13, 66, 'porthole'), (2, 67, 'starfish_wall'), (4, 66, 'starfish_wall'), (-34, 69, 'deck_barometer')):
        C.prop(u(z), y, '~' + p)
    K = faces(w, (-43, -31, -27, -16))
    for k, us in (('south', (3, 9)), ('north', (3, 9)), ('west', (5,)), ('east', (6,))):
        for q in us:
            K[k].lamp(q, 69)
    K['west'].dial(7, 71, 1.6), K['west'].set(5, 73, '~bronze_plate', 1), K['east'].prop(4, 67, '~deck_barometer'), K['west'].prop(9, 67, '~deck_barometer')
    B = faces(w, (-43, -31, 6, 16))
    for k, us in (('south', (4, 8)), ('north', (3, 9)), ('west', (4,)), ('east', (7,))):
        for q in us:
            B[k].lamp(q, 67)
    U, D = faces(w, (-81, -67, -26, -17)), faces(w, (-81, -67, 6, 15))
    U['south'].awn(1, 3, 67, 'niskowoda:brick_cloth'), U['south'].awn(11, 13, 67, 'niskowoda:brick_cloth'), U['north'].awn(1, 3, 67, 'niskowoda:brick_cloth'), U['north'].awn(11, 13, 67, 'niskowoda:brick_cloth')
    D['east'].window(4, 75, 2, 2, lit=True, sill=None), D['east'].fill(2, 71, 7, 71, '~hull_trim'), D['east'].fill(2, 72, 7, 72, '~plaster_ivory')
    D['south'].awn(1, 3, 67, 'niskowoda:teal_cloth'), D['south'].awn(11, 13, 67, 'niskowoda:teal_cloth'), D['north'].awn(11, 13, 67, 'niskowoda:teal_cloth')
    for q, us in ((U['east'], (1, 8)), (D['east'], (1, 8)), (D['north'], (4,)), (D['south'], (4, 10)), (U['north'], (4, 10)), (U['south'], (4, 10))):
        for a in us:
            q.lamp(a, 69)


FLOOR_PROPS = (
    # city wall, x -84
    (-84, -30, 'barrel', 'east'), (-84, -28, 'pot_plant', 'east'), (-84, -21, 'bicycle_coral', 'east'), (-84, -8, 'crate', 'east'), (-84, -6, 'suitcases', 'east'),
    (-84, 1, 'lobster_pot', 'east'), (-84, 4, 'barrel_lying', 'east'), (-84, 5, 'lobster_pot', 'east'), (-84, 9, 'pot_plant', 'east'), (-84, 13, 'crate_bells', 'east'), (-84, 25, 'pot_plant', 'east'),
    # works and depot
    (-77, -27, 'crate', 'north'), (-71, -27, 'barrel', 'north'), (-77, -16, 'town_bench', 'south'), (-71, -16, 'suitcases', 'south'), (-66, -25, 'crate', 'east'), (-66, -18, 'pot_plant', 'east'),
    (-77, 5, 'tram_stop', 'north'), (-71, 5, 'suitcases', 'north'), (-77, 16, 'cannonballs', 'south'), (-71, 16, 'barrel', 'south'), (-66, 7, 'town_bench', 'east'), (-66, 14, 'post_box', 'east'),
    # clock house and bakery
    (-40, -15, 'clock_no_hands', 'south'), (-34, -15, 'pot_plant', 'south'), (-44, -25, 'clock_no_hands', 'west'), (-44, -20, 'piano_wreck', 'west'), (-34, -28, 'clock_no_hands', 'north'), (-30, -25, 'crate', 'east'), (-30, -17, 'pot_plant', 'east'),
    (-40, 5, 'cafe_table', 'north'), (-34, 5, 'crate_oranges', 'north'), (-44, 8, 'barrel', 'west'), (-44, 14, 'suitcases', 'west'), (-40, 17, 'crate_cat', 'south'), (-34, 17, 'barrel', 'south'), (-30, 15, 'pot_plant', 'east'),
    # breakwater wall
    (-81, -36, 'crate_bells', 'south'), (-75, -36, 'town_bench', 'south'), (-60, -36, 'suitcases', 'south'), (-42, -36, 'barrel', 'south'), (-35, -36, 'crate', 'south'),
    # quay
    (-46, 24, 'gull_post', 'south'), (-50, 24, 'lobster_pot', 'south'), (-55, 24, 'anchor_leaning', 'north'),
)


def floor_props(w):
    for x, z, p, d in FLOOR_PROPS:
        if w.solid(x, Y - 1, z, x, Y - 1, z).all() and not w.solid(x, Y, z, x, Y, z).any():
            put(w, x, z, p, d)
    for x, z, d, bent in ((-84, -17, 'east', False), (-84, -11, 'east', False), (-84, 17, 'east', False), (-84, 23, 'east', True), (-66, 16, 'east', False),
                          (-44, -28, 'west', False), (-30, -15, 'east', True), (-30, 5, 'east', False), (-44, 17, 'west', True)):
        street_lamp(w, x, z, d, bent)


def roof_life(w):
    for x, z, p, d in ((-37, -20, 'gull_nest', 'west'), (-92, 1, 'gull_post', 'east'), (-70, 10, 'gull_nest', 'south'), (-79, 11, 'gull_post', 'north')):
        on_roof(w, x, z, p, d, '~timber_planks')


def rails(w):
    """Line 4 ran through both works. It still does, in the paving."""
    for x in (-76, -73):
        w.fill(x, Y - 1, -26, x, Y - 1, 20, n('~cathedral_pillar[axis=z]'))
    w.fill(-75, Y - 1, -26, -74, Y - 1, 20, n('~cobbles'))


# == floors ============================================================================================================
def floors(w):
    """Calm paving; towards the walls it breaks up into cobbles, gravel and wet sand, one close tone after the other."""
    x0, z0, x1, z1 = -84, -36, -1, 30
    s = w.solid(x0 - 1, Y, z0 - 1, x1, Y + 1, z1).any(axis=0)
    d = distance_transform_edt(~s)

    def pick(x, y, z):
        q = d[np.asarray(z) - z0 + 1, np.asarray(x) - x0 + 1]
        a, b = x * .8 + z * .6, z * .8 - x * .6               # turned, so that no patch edge follows the block grid
        big = noise.fbm(a, 0, b, 13, 2, 142)
        i = np.where(big + .16 * (noise.white(x, 0, z, 143) - .5) > .56, 1, 0)
        wet = noise.fbm(a, 0, b, 6, 2, 141) + .20 * (noise.white(x, 0, z, 144) - .5) - np.clip(q - 1, 0, 6) * .085
        i = np.where(wet > .30, 2, i)                          # cobbles
        i = np.where(wet > .48, 3, i)                          # gravel
        i = np.where(wet > .58, 4, i)                          # wet sand
        return np.where(wet > .92, 5, i)
    w.put((x0, Y - 1, z0, x1, Y - 1, z1), None, By(pick, [n('~paving'), n('~paving_large'), n('~cobbles'), n('~glass_gravel'), n('~wet_sand'), n('~shell_sand')]), where=n('~paving'))


def build(w, rng):
    w.fill(-84, Y - 1, -36, -1, Y - 1, 30, n('~paving'))
    city_wall(w)
    passages(w)
    clock_house(w), bakery(w), umbrella_works(w), tram_depot(w)
    pond(w), jelly_square(w), geysers(w)
    clock_kiosk(w), umbrella_rack(w), shrine(w), oven(w), boat_shed(w), tram_kiosk(w), cask_stack(w), hearth(w), post_office(w)
    covers(w), stalls(w), stuck_boat(w)
    streets(w), wall_things(w), floor_props(w), roof_life(w)
    rails(w), floors(w)


# == what differs between the two halves ===============================================================================
def recoat(w):
    """The east half painted its houses in other colours, after a quarrel in the town council."""
    P, R, C = 'niskowoda:plaster_', 'niskowoda:roof_', {n('~teal_cloth'): n('~rose_cloth'), n('~brick_cloth'): n('~teal_cloth'), n('~rose_cloth'): n('~brick_cloth')}
    for box, tab in (((-43, -27, -31, -16), {P + 'teal': P + 'rose', R + 'plum': R + 'teal'}), ((-46, 3, -28, 19), {P + 'rose': P + 'teal', R + 'teal': R + 'plum'}),
                     ((-81, -27, -66, -16), {R + 'plum': R + 'teal'}), ((-82, 5, -66, 16), {R + 'teal': R + 'plum'}),
                     ((-99, -36, -85, -20), {P + 'ivory': P + 'teal', P + 'rose': P + 'ivory', R + 'plum': R + 'teal', R + 'teal': R + 'plum'}),
                     ((-99, -8, -85, 14), {P + 'teal': P + 'rose', P + 'rose': P + 'teal', R + 'plum': R + 'teal', R + 'teal': R + 'plum'})):
        x0, z0, x1, z1 = box
        w.recolor((-1 - x1, 66 if x0 == -46 else Y, z0, -1 - x0, 110, z1), tab)
    w.recolor((25, 66, -36, 83, 76, 25), C)                    # cloth: awnings and umbrellas


def decorate(w, rng):
    recoat(w)
    way_marks(w, ((-83, Y - 1, -14), (-83, Y - 1, 20), (-67, Y - 1, -35)))
    for side, times in (('a', ((9, 0), (3, 30), (3, 0), (12, 45))), ('b', ((6, 15), (12, 45), (9, 30), (6, 15)))):
        h = Half(w, side)
        clocks(h, times)
        litter(w, h, side)


def clocks(h, t):
    """Every clock stopped at another minute, and the two teams do not even agree about the wrong ones."""
    F = Face(h, -84, -36, 'south', 60)
    F.hands(3, 72, 1.6, *t[0]), F.hands(18, 72, 2.4, *t[1])
    for x, k, z in ((-51, 'west', -36), (-50, 'east', -30)):
        Face(h, x, z, k, 7).hands(3, 74, 2.4, *t[2])
    dz = min(3, max(0, (87 - 76) // 5))
    for k, q in faces(h, (-43, -37, -22 + dz, -16 + dz)).items():
        q.hands(3, 87, 2.4, *t[3])


def litter(w, h, side):
    """What the sea left along the walls: only things without collision, never on the open floor."""
    x0, z0, x1, z1 = -84, -36, -25, 25
    W = w
    a0, a1 = (x0, x1) if side == 'a' else (-1 - x1, -1 - x0)
    s = W.solid(a0 - 1, Y, z0 - 1, a1 + 1, Y + 1, z1 + 1).any(axis=0)
    d = distance_transform_edt(~s)[1:-1, 1:-1]
    air = W.region(a0, Y, z0, a1, Y, z1)[0] == 0
    ground = W.pal.occludes()[W.region(a0, Y - 1, z0, a1, Y - 1, z1)[0]]
    seed = 900 if side == 'a' else 950
    X, Z = np.meshgrid(np.arange(a0, a1 + 1), np.arange(z0, z1 + 1))
    v, p = noise.fbm(X, 0, Z, 5, 2, seed), noise.white(X, 0, Z, seed + 1)
    ok = air & ground & (d <= 1.5) & (p < .05 + .5 * np.clip((v - .5) * 3, 0, 1))
    low = ('shells_scatter', 'sea_stars', 'barnacle_patch', 'mussel_clump', 'sea_moss_carpet', 'tide_puddle', 'shells_scatter', 'sea_urchins')
    high = ('kelp_tuft', 'sea_grass', 'coral_fan', 'anemone', 'rope_coil', 'umbrella', 'driftwood')
    for iz, ix in zip(*np.nonzero(ok)):
        x, z = int(X[iz, ix]), int(Z[iz, ix])
        q = noise.white(x, 1, z, seed)
        names = high if q > (.72 if side == 'a' else .6) else low
        k = names[int(noise.white(x, 2, z, seed) * len(names))]
        W.prop(x, Y, z, n('~' + k), facing=('north', 'south', 'east', 'west')[int(noise.white(x, 3, z, seed) * 4)])
