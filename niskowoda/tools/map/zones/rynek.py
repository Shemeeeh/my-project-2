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
        s.right = CW[OPP[out]]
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

    def display(s, u0, u1, y, things, h=2, lamp=True, back=WALLPAPER):
        """Shop window: a niche behind glass with something left in it. Glass keeps the wall closed."""
        s.fill(u0, y, u1, y + h - 1, back, -2), s.fill(u0, y, u1, y + h - 1, 'air', -1)
        s.fill(u0, y, u1, y + h - 1, 'glass_pane', 0)
        if lamp:
            s.fill(u0, y + h, u1, y + h, LAMP, -1)
        for k, q in enumerate(things):
            if q:
                s.prop(u0 + k, y, q, -1)

    def awnings(s, u0, u1, y, d=1):
        for u in range(u0, u1 + 1):
            s.prop(u, y, '~awning', d)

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


def umbrella(w, x, y, z, c, r=1, handle=1):
    """Open umbrella of wool stairs, its handle hanging down."""
    for i in range(r + 1):
        k, yy = r - i, y + i
        if k == 0:
            w.set(x, yy, z, f'{c}_wool_slab')
            break
        for a in range(-k, k + 1):
            w.set(x + a, yy, z - k, f'{c}_wool_stairs[facing=south]'), w.set(x + a, yy, z + k, f'{c}_wool_stairs[facing=north]')
            w.set(x - k, yy, z + a, f'{c}_wool_stairs[facing=east]'), w.set(x + k, yy, z + a, f'{c}_wool_stairs[facing=west]')
        if k > 1:
            w.fill(x - k + 1, yy, z - k + 1, x + k - 1, yy, z + k - 1, 'air')
    w.fill(x, y - handle, z, x, y + r - 1, z, 'iron_chain')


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
    F.awnings(1, 3, 68)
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
    F.window(1, 79, 2, 3, lit=True, shut='mangrove_trapdoor'), F.window(5, 79, 2, 3, shut='mangrove_trapdoor')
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
    """The two covered ways through the city wall. Geometry as in the layout; only the skin is ours."""
    floor = Fam(n('~paving'), n('~paving_slab'), n('~paving_stairs'), sub=n('~cobbles'))
    skin = By(lambda x, y, z: np.where((x + z) % 6 == 0, 1, np.where(noise.fbm(x, y, z, 4, 2, 5) > .7, 2, 0)), [BRICK, n('~salt_brick'), n('~salt_brick_mossy')])
    a, b = PASSAGE_N
    c = (a + b + 1) / 2
    w.fill(a - 1, Y, -36, b + 1, 83, -17, skin, where=INNER), w.fill(-99, Y, -17, -85, 72, -11, skin, where=INNER)
    w.fill(a - 1, KANAL, 17, b + 1, 72, 30, skin, where=INNER), w.fill(-99, Y, 17, -85, 72, 23, skin, where=INNER)
    w.tunnel(a, -36, b, -36, FALO, 5, 'z', 'round', 2, band=n('~bronze_plate'), where='solid')
    w.ramp([(c, -36, FALO), (c, -14.5, 65), (-91, -13.5, 64.5), (-84, -13.5, 64)], 5, floor, base=Y - 1, clear=6)
    w.clear(a, FALO, -36, b, FALO + 5, -36)
    w.tunnel(MASS_X1, -16, MASS_X1, -12, Y, 5, 'x', 'round', 2, band=n('~bronze_plate'), where='solid')
    a, b = PASSAGE_S
    w.ramp([(c, 31, KANAL), (c, 20, 63.5), (-91, 20.5, 64), (-84, 20.5, 64)], 5, floor, base=KANAL - 1, clear=6)
    w.tunnel(MASS_X1, 18, MASS_X1, 22, Y, 5, 'x', 'round', 2, band=n('~bronze_plate'), where='solid')
    for lx, ly, lz in ((-94, 78, -28), (-94, 72, -18), (-89, 69, 20), (-89, 69, -14)):
        w.prop(lx, ly, lz, 'lantern', hanging='true')
    for lx, ly, lz in ((-97, 74, -30), (-91, 70, -23), (-97, 68, -17), (-91, 64, 27), (-97, 67, 21)):
        w.fill(lx, ly, lz, lx, ly, lz, LAMP, where='solid')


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
    S.window(1, 70, 2, 3, lit=True, thin=True), S.window(10, 70, 2, 3, thin=True)
    N.window(2, 76, 2, 3, lit=True, shut='mangrove_trapdoor'), N.window(9, 76, 2, 3, shut='mangrove_trapdoor')
    N.window(2, 70, 2, 3, thin=True), N.window(9, 70, 2, 3, thin=True)
    E.window(1, 76, 2, 3, shut='mangrove_trapdoor'), E.window(8, 76, 2, 3, lit=True, shut='mangrove_trapdoor')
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
                    q.set(u, y, LAMP if r < 2.6 else '~bronze_plate')
        q.fill(0, 91, 6, 91, f'{SALT.stairs}[facing=@in,half=top]', 1, where='air')
    dx, dz = lean.shift(91)
    w.hip(-43, -22 + dz, -37, -16 + dz, 92, PLUM, over=1, steep=2, fill=INNER)
    w.fill(-40, 102, -19 + dz, -40, 104, -19 + dz, 'lightning_rod')


def clock_hands(w, x, z, east, hours, minutes):
    pass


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
    N.awnings(1, 2, 68), N.awnings(10, 11, 68)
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


# == pond, squares, stalls =============================================================================================
def pond(w):
    cx, cz, r = POOL
    w.disc(cx, cz, Y - 1, r + 2.6, n('~paving_large'))
    w.disc(cx, cz, Y - 1, r + 1.5, n('~mosaic_currents')), w.disc(cx, cz, Y - 1, r, 'water')
    w.disc(cx, cz, Y - 2, r, Mix({n('~wet_sand'): 3, n('~glass_gravel'): 2, n('~shell_sand'): 1}, 4, 131))
    w.disc(cx, cz, Y - 2, 4.6, n('~mosaic_plain')), w.disc(cx, cz, Y - 2, 3.5, n('~verdigris_tiles'))
    for x, z in ((-52, -3), (-47, -9), (-47, 3), (-41, -5)):
        w.set(x, Y - 2, z, SEALAMP)
    # four posts of the old fountain; what is left of them carries the herring
    posts = ((-54, -10, 72), (-39, -10, 71), (-54, 3, 71), (-39, 3, 72))
    for x, z, top in posts:
        w.fill(x, Y, z, x + 1, top, z + 1, TRIM), w.fill(x, Y, z, x + 1, Y, z + 1, PLINTH)
        w.fill(x, top + 1, z, x + 1, top + 1, z + 1, n('~bronze_trim'))
        w.walls(x - 1, top, z - 1, x + 2, top, z + 2, f'{SALT.slab}[type=top]', where='air')
    for (x, z, top), sx, sz in zip(posts, (1, -1, 1, -1), (1, 1, -1, -1)):          # bronze arms to the gear ring under the belly
        w.curve([(x + 1, top + 1.5, z + 1), (x + 1 + 2.5 * sx, top + 3.2, z + 1 + 2 * sz), (x + 1 + 5 * sx, top + 2.4, z + 1 + 4.4 * sz)], n('~bronze_plate'), .8)
    w.cylinder(cx, cz, 74, 74, 3.6, n('~bronze_tiles'), t=1.2)
    herring(w, cx, cz)


def herring(w, cx, cz):
    """Nineteen blocks of clockwork fish in mid leap: plates, gills, one lamp for an eye, a key in its flank."""
    spine = np.array([(-57, 75.0), (-53, 78.2), (-48, 80.6), (-43, 80.4), (-39, 78.0), (-36.4, 75.2)])
    xs = np.linspace(-57, -36, 200)
    ys = np.interp(xs, spine[:, 0], spine[:, 1])
    from scipy.interpolate import make_interp_spline
    ys = make_interp_spline(spine[:, 0], spine[:, 1], k=3)(xs)
    t = (xs + 57) / 21
    hh = np.interp(t, [0, .12, .35, .62, .85, 1], [.8, 1.0, 2.5, 2.9, 2.2, .9])         # half height along the body
    ww = np.interp(t, [0, .12, .35, .62, .85, 1], [.5, .7, 1.6, 2.0, 1.6, .7])

    def look(X, f):
        return np.interp(X + .5, xs, f)

    def body(X, Y_, Z):
        return ((Y_ + .5 - look(X, ys)) / look(X, hh)) ** 2 + ((Z + .5 - cz) / look(X, ww)) ** 2 <= 1

    def skin(x, y, z):
        rel = (y + .5 - look(x, ys)) / look(x, hh)
        return np.where(rel < -.35, 2, np.where(rel > .55, 1, np.where((x % 4) == 0, 3, 0)))
    w.put((-57, 70, -7, -36, 86, 1), body, By(skin, [n('~bronze_tiles'), n('~verdigris_plate'), n('~plaster_ivory'), n('~bronze_trim')]))
    for z in (-5, -2):                                          # eyes
        w.fill(-39, 78, z, -39, 78, z, LAMP)
    # tail fin, dorsal fin, the winding key
    w.put((-62, 69, -4, -56, 81, -3), lambda X, Y_, Z: (np.abs(Y_ + .5 - 75.4) <= (-X - 55) * .95) & (np.abs(Y_ + .5 - 75.4) >= (-X - 59.4) * 1.5), n('~verdigris_plate'))
    w.put((-50, 82, -4, -44, 87, -3), lambda X, Y_, Z: Y_ <= 82 + (X + 51) * .6, n('~verdigris_plate'))


def geysers(w):
    """Patina green means: this one throws you up to Falochron."""
    for (gx, gy, gz), _, _ in GEYSERS:
        w.disc(gx, gz, Y - 1, 4.3, n('~mosaic_plain')), w.disc(gx, gz, Y - 1, 3.2, n('~verdigris_tiles'))
        w.disc(gx, gz, Y - 2, 1.6, SEALAMP), w.disc(gx, gz, Y - 1, 1.6, n('~verdigris_grate'))


def jelly_square(w):
    """Plac Meduzy: a round arcade, half of it still standing, jellyfish lamps, and the jellyfish of the mosaic."""
    mx, mz = CAMPS[2][1][0], CAMPS[2][1][2]
    w.disc(mx, mz, Y - 1, 10.4, n('~paving_large')), w.disc(mx, mz, Y - 1, 9.5, n('~mosaic_plain')), w.disc(mx, mz, Y - 1, 8.5, n('~paving_large'))
    # greybox posts, now columns of one height with an entablature between neighbours
    posts = [(-63, -7, -63, -7), (-69, -12, -69, -12), (-75, -12, -74, -12), (-80, -7, -79, -7), (-80, 0, -79, 0), (-75, 5, -74, 5), (-68, 5, -68, 5), (-63, 0, -63, 0)]
    tops = [71, 70, 71, 70, 67, 71, 67, 71]
    for (a, b, c, d), t in zip(posts, tops):
        w.fill(a, Y, b, c, t, d, n('~cathedral_pillar')), w.fill(a, Y, b, c, Y, d, PLINTH)

    def arc(X, Y_, Z):
        q = np.hypot(X + .5 - mx, Z + .5 - mz)
        a = np.degrees(np.arctan2(Z + .5 - mz, X + .5 - mx)) % 360
        return (np.abs(q - 9.1) < .85) & (((a > 205) & (a < 352 + 8 * (Y_ - 72))) | (a > 356) | (a < 22))
    w.put((-82, 72, -14, -60, 73, 8), arc, Mix({n('~cathedral_carved'): 1}, 3, 1))
    w.put((-82, 73, -14, -60, 73, 8), arc, SLATE.slab)


def stall(w, x0, x1, z0, z1, side, cloth, goods):
    """Solid 3-high market stall with a striped roof that shows from far away."""
    w.fill(x0, Y, z0, x1, Y + 2, z1, n('~timber_planks'))
    cols = (cloth, 'white')
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            k = (x if side in ('north', 'south') else z) % 2
            w.set(x, Y + 4, z, f'{cols[k]}_wool')


# == floors ============================================================================================================
def floors(w):
    """Calm paving; cobbles and drifts of sand only where walls stand, so the open middle stays quiet."""
    x0, z0, x1, z1 = -84, -36, -1, 30
    s = w.solid(x0 - 1, Y, z0 - 1, x1, Y + 1, z1).any(axis=0)
    d = distance_transform_edt(~s)

    def dist(x, z):
        return d[np.asarray(z) - z0 + 1, np.asarray(x) - x0 + 1]

    def pick(x, y, z):
        v = noise.fbm(x, 0, z, 7, 2, 141)
        q = dist(x, z)
        i = np.where(noise.fbm(x, 0, z, 11, 2, 142) > .52, 1, 0)
        i = np.where(q < 1.3 + 1.6 * (v - .4), 2, i)
        i = np.where((q < 3.6) & (v > .66), 3, i)
        return np.where((q < 2.4) & (v > .76), 4, i)
    w.put((x0, Y - 1, z0, x1, Y - 1, z1), None, By(pick, [n('~paving'), n('~paving_large'), n('~cobbles'), n('~wet_sand'), n('~sea_sand')]), where='~paving'.replace('~', 'niskowoda:'))


def blockers(w):
    house = plaster('ivory', 151)
    for x0, x1, z0, z1, h in ((-51, -50, -36, -32, 5), (-60, -59, -34, -29, 6), (-27, -26, -29, -26, 6), (-53, -52, 16, 20, 5),
                              (-68, -67, 21, 25, 6), (-83, -82, -9, -5, 6), (-33, -32, 18, 21, 4), (-28, -27, 8, 11, 7), (-28, -27, -14, -11, 5)):
        w.fill(x0, Y, z0, x1, Y + h - 1, z1, house)


def covers(w):
    """The 1.5 and 3 high things."""
    t = TIMBER
    for x0, z0, x1, z1 in ((-52, -16, -51, -15), (-52, 9, -51, 10), (-30, 3, -29, 4), (-57, -8, -56, -6)):
        w.fill(x0, Y, z0, x1, Y, z1, n('~crate')), w.fill(x0, Y + 1, z0, x1, Y + 1, z1, t.slab)
    for box in ((-60, -17, -56, -17), (-62, 9, -62, 14)):
        x0, z0, x1, z1 = box
        w.fill(x0, Y, z0, x1, Y, z1, TRIM), w.fill(x0, Y + 1, z0, x1, Y + 1, z1, SALT.slab)
    stall(w, -61, -60, -22, -20, 'east', 'cyan', ())
    stall(w, -60, -58, 18, 19, 'south', 'brown', ())


def build(w, rng):
    w.fill(-84, Y - 1, -36, -1, Y - 1, 30, n('~paving'))
    city_wall(w)
    passages(w)
    clock_house(w), bakery(w), umbrella_works(w), tram_depot(w)
    pond(w), jelly_square(w), geysers(w)
    blockers(w), covers(w)
    floors(w)
