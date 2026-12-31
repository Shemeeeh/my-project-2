"""BAZA: the bell foundry of Niskowoda, home of a team.

A timber basilica on a dark stone foot. In the middle the Bell on its hoist, above it an open crown steeple that lets the
sky fall straight down on it. North aisle = fire (furnace, casting pit), south aisle = water (the room the sea forgot).
The spawn room is the workers' canteen under an overturned fishing boat. Two yards lead to twin-towered gates, where
two bronze divers strike the hour. West: tidy and proud. East: a merry mess (all in decorate(), collision is the same).

Rule of thumb in here: everything between the floor and 2 blocks above it keeps the plane of the greybox walls, relief
starts at +2 (recesses) and +5 (what sticks out)."""
import math
import numpy as np
from nkmap import noise
from nkmap.layout import *
from nkmap.paint import Mix, Grad, By, Fam, Paint
from nkmap.states import db
from nkmap.world import DIRS, OPP, CW, CCW, World

NAME = 'baza'
BOUNDS = (-146, 57, -62, -100, 143, 62)
ORDER = 70
BIOME = 'baza'

N = 'niskowoda:'
Y = BAZA                      # 66
BX, BZ = BELL[0], BELL[2]     # -115.5, 0.5
YN = [(-101, F_AXIS, FALO), (-109, -40.5, 72.5), (-112, -24, BAZA)]
YS = [(-101, K_AXIS, KANAL), (-109, 39.5, 61), (-112, 25, BAZA)]


def have(name, other):
    """Custom block if the block artists have shipped it already."""
    return N + name if N + name in db.custom else other


# -- materials ---------------------------------------------------------------------------------------------------------------
STONE = Fam(N + 'cathedral_stone', N + 'cathedral_slab', N + 'cathedral_stairs', N + 'cathedral_wall')
DARK = Mix({N + 'cathedral_bricks': 6, N + 'cathedral_stone': 1.6}, 5, 501)
WET = Mix({N + 'crypt_stone': 5, N + 'cathedral_bricks': 3, N + 'sea_moss': .5}, 4, 502)
BRICK = N + 'old_brick'
CARVED, ROSE, PILLAR = N + 'cathedral_carved', N + 'cathedral_rosette', N + 'cathedral_pillar'
WOOD = Fam(N + 'timber_planks', N + 'timber_slab', N + 'timber_stairs', None, N + 'timber_fence')
TAR = Fam(N + 'tarred_planks', N + 'tarred_slab', N + 'tarred_stairs', None, N + 'timber_fence')
HULL = Fam(N + 'hull_planks', N + 'hull_slab', N + 'hull_stairs', None, N + 'timber_fence')
TILE = Fam(N + 'roof_teal', N + 'roof_teal_slab', N + 'roof_teal_stairs')
IVORY = Mix({N + 'plaster_ivory': 7, N + 'plaster_ivory_peeled': 1.3}, 3, 503)
TEAL = Mix({N + 'plaster_teal': 7, N + 'plaster_teal_peeled': 1}, 3, 504)
BRONZE = Fam('waxed_exposed_cut_copper', 'waxed_exposed_cut_copper_slab', 'waxed_exposed_cut_copper_stairs')
PATINA = Fam('waxed_weathered_cut_copper', 'waxed_weathered_cut_copper_slab', 'waxed_weathered_cut_copper_stairs')
PLATE, PLATE_OLD = 'waxed_exposed_copper', 'waxed_weathered_copper'
CHAIN = 'iron_chain'
FLOOR = Fam(Mix({N + 'cathedral_stone': 7, N + 'crypt_tiles': 1.2}, 9, 505), N + 'cathedral_slab', N + 'cathedral_stairs', N + 'cathedral_wall', sub=N + 'cathedral_bricks')
YARD = Fam(Mix({N + 'paving': 6, N + 'cobbles': 1.5}, 6, 506), N + 'paving_slab', N + 'paving_stairs', None, sub=N + 'old_brick')


def beam(ax):
    return f'{N}timber_beam[axis={ax}]'


def rib(ax):
    return f'{N}hull_rib[axis={ax}]'


class Wall:
    """Local frame of a wall seen from the room: a runs along it, y up, d out of it into the room. d = 0 is the wall's
    own first block, 1 the air in front of it, -1 the block behind."""

    def __init__(self, w, side, plane):
        self.w, self.side, self.p = w, side, plane
        self.out = {'n': 'south', 's': 'north', 'w': 'east', 'e': 'west'}[side]
        self.into = OPP[self.out]
        self.ax = 'x' if side in 'ns' else 'z'
        self.plus, self.minus = ('east', 'west') if self.ax == 'x' else ('south', 'north')
        self.sg = 1 if side in 'nw' else -1

    def _box(self, a0, y0, d0, a1, y1, d1):
        p0, p1 = self.p + self.sg * d0, self.p + self.sg * d1
        return (a0, y0, p0, a1, y1, p1) if self.ax == 'x' else (p0, y0, a0, p1, y1, a1)

    def fill(self, a0, y0, d0, a1, y1, d1, b, where=None):
        self.w.put(self._box(a0, y0, d0, a1, y1, d1), None, b, where)

    def set(self, a, y, d, b, where=None):
        self.fill(a, y, d, a, y, d, b, where)

    def clear(self, *q):
        self.fill(*q, 'air')

    def mask(self, a0, y0, d0, a1, y1, d1, fn, b, where=None):
        """fn(A, Y) -> bool"""
        self.w.put(self._box(a0, y0, d0, a1, y1, d1), lambda X, Y_, Z: fn(X if self.ax == 'x' else Z, Y_), b, where)

    def st(self, a0, y, d, a1, fam, face, half='bottom'):
        """Stairs whose tall side looks `face`: in, out, plus or minus."""
        f = {'in': self.into, 'out': self.out, '+': self.plus, '-': self.minus}[face]
        self.fill(a0, y, d, a1, y, d, f'{fam.stairs}[facing={f},half={half}]')

    def prop(self, a, y, d, name, face='out', **kw):
        f = {'in': self.into, 'out': self.out, '+': self.plus, '-': self.minus}[face]
        b = self._box(a, y, d, a, y, d)
        self.w.prop(b[0], b[1], b[2], name, facing=f, **kw)

    # -- composite parts
    def arch(self, a0, a1, y0, spring, rise, d0, d1, b='air', band=None, style='round', where=None):
        """Arched field: straight to `spring`, then curved. band = voussoirs one block wide in the d1 layer."""
        c, hw = (a0 + a1 + 1) / 2, (a1 - a0 + 1) / 2

        def f(A, Y_, g=0):
            h = World.arch_profile((A + .5 - c) * hw / (hw + g), hw, style, rise) * (rise + g) / max(rise, .1)
            return (np.abs(A + .5 - c) <= hw + g) & (Y_ + .5 <= spring + h) & (Y_ >= y0)
        top = int(spring + rise) + 2
        if band:
            self.mask(a0 - 1, y0, d1, a1 + 1, top + 1, d1, lambda A, Y_: f(A, Y_, 1) & ~f(A, Y_), band)
        self.mask(a0, y0, d0, a1, top, d1, f, b, where)

    def cornice(self, a0, a1, y, fam=None, top=True):
        fam = fam or STONE
        self.st(a0, y, 1, a1, fam, 'in', 'top')
        if top:
            self.fill(a0, y + 1, 1, a1, y + 1, 1, fam.slab)

    def lamp(self, a, y, d=1):
        """Lantern on a bracket: y = height of the lantern."""
        self.st(a, y + 1, d, a, WOOD, 'in', 'top')
        self.prop(a, y, d, 'lantern', hanging='true')

    def window(self, a0, a1, y0, y1, glass=N + 'stained_glass_bell', lit=True, fam=None):
        """Recessed window: sill, lintel, panes one block back, warm light behind them."""
        fam = fam or STONE
        self.clear(a0, y0, 0, a1, y1, 0)
        self.fill(a0, y0, -1, a1, y1, -1, glass)
        if lit:
            self.fill(a0, y0, -2, a1, y1, -2, 'shroomlight')
        self.st(a0, y0 - 1, 1, a1, fam, 'in', 'top')
        self.st(a0, y1 + 1, 1, a1, fam, 'in', 'bottom')


# -- small building kit --------------------------------------------------------------------------------------------------------
def bell(w, cx, y, cz, r, h, plate=PLATE, fam=BRONZE, clapper=True, crown=True):
    """Voxel bell. cx, cz continuous centre, y = lowest block level (the lip), r = radius of the waist, h = height."""
    x0, x1, z0, z1 = (math.floor(v) for v in (cx - r - 2, cx + r + 2, cz - r - 2, cz + r + 2))
    for i in range(h):
        t = i / max(1, h - 1)
        rr = r * (1 - .12 * t) if t < .75 else r * (.86 - .5 * (t - .75) / .25)
        b = fam.block if i in (1, h - 2) else plate
        w.cylinder(cx, cz, y + i, y + i, rr, b, None if (r < 2 or i == h - 1) else 1.05)
    # flared lip: stairs leaning on the waist
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            dx, dz = x + .5 - cx, z + .5 - cz
            d = math.hypot(dx, dz)
            if r < d <= r + 1.0:
                f = ('west' if dx > 0 else 'east') if abs(dx) >= abs(dz) else ('north' if dz > 0 else 'south')
                w.set(x, y, z, f'{fam.stairs}[facing={f}]')
    if clapper and r >= 2:
        w.fill(math.floor(cx), y, math.floor(cz), math.floor(cx), y + h - 2, math.floor(cz), CHAIN)
        w.set(math.floor(cx), y - 1, math.floor(cz), 'anvil' if r > 2.4 else fam.block)
    if crown:
        w.set(math.floor(cx), y + h, math.floor(cz), fam.block)


def hang(w, x, z, y0, y1):
    w.fill(x, y0, z, x, y1, z, CHAIN)


def octa(cx, cz, X, Z):
    dx, dz = np.abs(X + .5 - cx), np.abs(Z + .5 - cz)
    return np.maximum(np.maximum(dx, dz), (dx + dz) / math.sqrt(2))


def lamp_chain(w, x, y, z, y1):
    """Lantern on a long chain."""
    hang(w, x, z, y + 1, y1)
    w.prop(x, y, z, 'lantern', hanging='true')


# -- the hall --------------------------------------------------------------------------------------------------------------------
def masses(w):
    """Walls as solid blocks, hall and yards cut out of them. Same walkable space as the greybox."""
    body = By(lambda x, y, z: np.where(y < Y + 2 + (noise.fbm(x, 0, z, 6, 2, 510) > .62), 0, 1), [DARK_ID, BRICK])
    w.fill(-140, 57, -30, -100, 87, 30, BRICK)
    w.fill(-124, 57, -54, -100, 83, -29, BRICK)
    w.fill(-124, 57, 29, -100, 83, 58, BRICK)
    w.fill(-101, 57, -62, -100, 83, -30, BRICK)
    w.fill(-101, 57, 28, -100, 83, 62, BRICK)
    w.fill(-140, 57, -30, -100, Y + 1, 30, DARK)
    w.clear(-136, Y, -26, -102, 143, 26)
    w.fill(-140, 88, -30, -100, 143, 30, 'air')
    w.fill(-136, Y - 1, -26, -102, Y - 1, 26, FLOOR.block)


DARK_ID = N + 'cathedral_bricks'


def hall_floor(w):
    """Calm dark slabs, a big bronze sea-chart rose round the Bell, ember channels under grates."""
    y = Y - 1
    w.cylinder(BX, BZ, y, y, 11.2, N + 'crypt_tiles', None)
    w.cylinder(BX, BZ, y, y, 11.2, BRONZE.block, 1.0)
    w.cylinder(BX, BZ, y, y, 8.3, PLATE, 1.0)
    w.cylinder(BX, BZ, y, y, 4.6, N + 'cathedral_rosette', None)
    w.cylinder(BX, BZ, y, y, 4.6, BRONZE.block, 1.0)

    def spoke(X, Y_, Z):
        dx, dz = X + .5 - BX, Z + .5 - BZ
        d = np.hypot(dx, dz)
        return (d > 4.6) & (d < 7.3) & ((np.abs(dx) < .6) | (np.abs(dz) < .6) | (np.abs(np.abs(dx) - np.abs(dz)) < .6))
    w.put((-124, y, -8, -108, y, 9), spoke, PLATE)
    # molten bronze runs under grates from the furnaces to the ring
    for z0, z1 in ((-18, -12), (12, 18)):
        w.fill(-121, y, z0, -120, y, z1, 'waxed_exposed_copper_grate')
        w.fill(-121, y - 1, z0, -120, y - 1, z1, 'lava')
        w.fill(-122, y, z0, -122, y, z1, N + 'cathedral_bricks')
        w.fill(-119, y, z0, -119, y, z1, N + 'cathedral_bricks')
    # manta docks
    for z in (-17, 17):
        w.cylinder(-131.5, z + .5, y, y, 3.5, N + 'mosaic_currents', None)
        w.cylinder(-131.5, z + .5, y, y, 3.5, PATINA.block, 1)


def pillars(w):
    """Four composite piers: stone foot, bronze collar, bundled timber above."""
    for px in (-126, -106):
        for pz in (-11, 9):
            w.fill(px - 1, Y, pz - 1, px + 3, Y, pz + 3, N + 'cathedral_stone')
            w.fill(px - 1, Y + 1, pz - 1, px + 3, Y + 1, pz + 3, STONE.slab)
            w.fill(px, Y, pz, px + 2, 75, pz + 2, N + 'cathedral_bricks')
            for a, b in ((0, 0), (2, 0), (0, 2), (2, 2)):
                w.fill(px + a, Y + 2, pz + b, px + a, 75, pz + b, PILLAR)
            w.fill(px, Y + 2, pz, px + 2, Y + 2, pz + 2, CARVED)
            w.fill(px - 1, 75, pz - 1, px + 3, 75, pz + 3, BRONZE.block)
            w.fill(px - 1, 76, pz - 1, px + 3, 76, pz + 3, BRONZE.slab)
            for i in range(-1, 4):
                for a, b, f in ((i, -1, 'south'), (i, 3, 'north'), (-1, i, 'east'), (3, i, 'west')):
                    w.set(px + a, 74, pz + b, f'{BRONZE.stairs}[facing={f},half=top]')
            w.fill(px, 76, pz, px + 2, 88, pz + 2, beam('y'))
            w.fill(px, 81, pz, px + 2, 81, pz + 2, TAR.block)


def nave_roof(w, rng):
    """Ridge along x over z -13..13, y 88..101; low pitched aisles outside of it. Tiles are missing where the sea took them."""
    X0, X1 = -141, -100
    miss = lambda X, Z, s: noise.fbm(X, 0, Z, 5, 2, s)
    for i in range(14):
        for sgn, f in ((-1, 'south'), (1, 'north')):
            z = sgn * (13 - i)
            y = 88 + i
            ok = lambda X, Y_, Z: (octa(BX, BZ, X, Z) > 6.5) & ((miss(X, Z, 520) < .66) | (X < -130) | (X > -103))
            if i == 13:
                w.put((X0, y, 0, X1, y, 0), ok, TILE.slab)
            else:
                w.put((X0, y, z, X1, y, z), ok, f'{TILE.stairs}[facing={f}]')
            w.put((X0 + 1, y - 1, z, X1, y - 1, z), lambda X, Y_, Z: ok(X, Y_, Z) | ((octa(BX, BZ, X, Z) > 6.5) & (X % 3 == 0)), WOOD.block)
    w.fill(X0, 102, 0, X1, 102, 0, N + 'cathedral_wall', where=lambda X, Y_, Z: (octa(BX, BZ, X, Z) > 7) & (X % 4 != 1))
    # purlins
    for z, y in ((-9, 90), (9, 90), (-4, 95), (4, 95), (0, 99)):
        w.put((-139, y, z, -101, y, z), lambda X, Y_, Z: octa(BX, BZ, X, Z) > 6.5, beam('x'))
    for x in (-136, -131, -125, -105, -102):
        truss(w, x)
    # girders and arched braces between the piers
    for z in (-10, 10):
        w.fill(-139, 85, z, -101, 87, z, beam('x'))
        w.fill(-127, 84, z, -102, 84, z, TAR.block)
        w.arch_rib(-123, z, -107, z, 77, 'z', WOOD.block, 'round', 6, 1)
        w.arch_rib(-122, z, -108, z, 77, 'z', beam('x'), 'round', 5, 1, where='air')
    # aisles: open rafters, tiles in patches
    for s in (-1, 1):
        for x in (-122, -118, -114, -110, -106, -102):
            for a in range(12, 28):
                y = 87 - (a - 12) // 4
                w.set(x, y, s * a, beam('z'))
                if a > 12 and (a - 12) % 4 == 0:
                    w.set(x, y + 1, s * a, WOOD.slab)
            w.fill(x, 82, s * 13, x, 82, s * 26, beam('z'))
            w.fill(x, 83, s * 20, x, 85, s * 20, beam('y'))
            w.line((x + .5, 83.5, s * 22 + .5), (x + .5, 85.5, s * 25 + .5), WOOD.block)
            w.line((x + .5, 83.5, s * 18 + .5), (x + .5, 86.5, s * 15 + .5), WOOD.block)
        for a in (16, 21, 25):
            w.fill(-122, 87 - (a - 12) // 4 + 1, s * a, -101, 87 - (a - 12) // 4 + 1, s * a, beam('x'))
        for a in range(14, 29):
            h = 88.5 - (a - 13) * .25
            y, half = int(h), ('top' if h - int(h) >= .5 else 'bottom')
            w.put((-123, y, s * a, -100, y, s * a), lambda X, Y_, Z: (miss(X, Z, 530 + s) < .50) | (X < -121) | (a > 26), f'{TILE.slab}[type={half}]')


def truss(w, x):
    """Hammer beam truss in the plane x."""
    for i in range(13):
        for s in (-1, 1):
            w.set(x, 86 + i, s * (13 - i), WOOD.block)
            w.set(x, 85 + i, s * (13 - i), f'{WOOD.stairs}[facing={"south" if s < 0 else "north"},half=top]')
    if abs(x + 115.5) < 7:
        return
    for s in (-1, 1):
        lo, hi = sorted((s * 12, s * 7))
        w.fill(x, 86, lo, x, 86, hi, beam('z'))
        w.set(x, 86, s * 6, f'{WOOD.stairs}[facing={"north" if s < 0 else "south"},half=top]')
        w.fill(x, 87, s * 7, x, 91, s * 7, beam('y'))
        w.set(x, 85, s * 7, BRONZE.block)
        w.curve([(x + .5, 80.5, s * 9 + .5), (x + .5, 83.5, s * 9 + .5 - s * .6), (x + .5, 86, s * 7 + .5)], WOOD.block, .5, where='air')
    w.fill(x, 94, -6, x, 94, 6, beam('z'))
    w.arch_rib(x, -5, x, 5, 87, 'x', WOOD.block, 'round', 6, 1, where='air')
    w.fill(x, 95, 0, x, 99, 0, beam('y'))


def crown(w):
    """Octagonal lantern over the Bell with an open crown of ribs, like a birdcage for a bell. The sky falls through it."""
    oc = lambda X, Z: octa(BX, BZ, X, Z)
    ang = lambda X, Z: np.degrees(np.arctan2(Z + .5 - BZ, X + .5 - BX))
    box = lambda y0, y1, r=9: (math.floor(BX - r), y0, math.floor(BZ - r), math.ceil(BX + r), y1, math.ceil(BZ + r))
    ring = lambda a, b: (lambda X, Y_, Z: (oc(X, Z) <= b) & (oc(X, Z) > a))
    w.put(box(88, 103), lambda X, Y_, Z: oc(X, Z) <= 5.6, 'air')
    # ring beam that carries it
    w.put(box(87, 88), ring(5.6, 7.6), WOOD.block)
    w.put(box(89, 89), ring(5.6, 7.6), BRONZE.block)
    w.put(box(86, 86), ring(5.6, 6.6), CARVED)
    # drum: posts at the eight corners, glass between
    corner = lambda X, Z: np.abs(((ang(X, Z) + 22.5) % 45) - 0) < 7.5
    post = lambda X, Z: (np.abs((ang(X, Z) % 45) - 22.5) < 6.5)
    w.put(box(90, 103), ring(5.6, 6.6), beam('y'))
    w.put(box(92, 101), lambda X, Y_, Z: ring(5.6, 6.6)(X, Y_, Z) & ~post(X, Z), 'air')
    w.put(box(92, 101), lambda X, Y_, Z: ring(5.6, 6.6)(X, Y_, Z) & ~post(X, Z) & (Y_ != 97), N + 'stained_glass_moon')
    w.put(box(97, 97), lambda X, Y_, Z: ring(5.6, 6.6)(X, Y_, Z) & ~post(X, Z), beam('y'))
    w.put(box(102, 103), ring(5.6, 7.6), STONE.block)
    w.put(box(104, 104), ring(5.6, 7.6), STONE.slab)
    w.put(box(103, 103), ring(5.6, 6.6), CARVED)
    # crown
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        c, s = math.cos(a), math.sin(a)
        P = [(BX + c * 6.6, 104.5, BZ + s * 6.6), (BX + c * 6.2, 108.5, BZ + s * 6.2), (BX + c * 4.2, 112.5, BZ + s * 4.2), (BX + c * 1.3, 114.5, BZ + s * 1.3)]
        w.curve(P, PATINA.block, .5)
        x, z = math.floor(BX + c * 7), math.floor(BZ + s * 7)
        w.fill(x, 104, z, x, 107, z, PILLAR)
        w.set(x, 108, z, N + 'cathedral_wall')
    w.cylinder(BX, BZ, 114, 115, 1.6, PATINA.block)
    w.cylinder(BX, BZ, 116, 118, .8, PATINA.block)
    w.cylinder(BX, BZ, 119, 119, 1.6, PLATE)
    x, z = math.floor(BX), math.floor(BZ)
    w.fill(x, 120, z, x, 125, z, 'lightning_rod')


def hoist(w):
    """Treadwheel in the roof and the chain that waits for the Bell. Free air below y 76."""
    x, z = math.floor(BX), math.floor(BZ)
    for zz in (-3, 3):
        w.fill(-127, 86, zz, -103, 86, zz, beam('x'))
    w.fill(x, 86, -7, x, 86, 7, BRONZE.block)
    w.fill(x, 87, -7, x, 87, 7, TAR.block)
    w.fill(x, 80, z, x, 85, z, CHAIN)
    for dx, dz in ((-1, 0), (1, 0)):
        w.fill(x + dx, 80, z, x + dx, 85, z, CHAIN)
    w.fill(x - 1, 78, z, x + 1, 79, z, BRONZE.block)
    w.set(x - 2, 79, z, f'{BRONZE.stairs}[facing=east,half=top]'), w.set(x + 2, 79, z, f'{BRONZE.stairs}[facing=west,half=top]')
    w.fill(x, 76, z, x, 77, z, 'waxed_copper_chain')
    # the wheel a man could walk in
    w.cylinder(BZ, 91.5, -121, -120, 4.6, WOOD.block, 1.05, axis='x')
    w.put((-121, 87, -4, -120, 96, 5), lambda X, Y_, Z: ((np.abs(Z) < 1) ^ (np.abs(Y_ - 91) < 1)) & (np.hypot(Z, Y_ - 91) < 4.2), beam('y'), 'air')
    w.fill(-122, 91, 0, -114, 91, 0, beam('x'))


def west_gable(w):
    """Gable behind the canteen: a moon window that looks at the halted wave."""
    v = Wall(w, 'w', -137)
    w.put((-140, 88, -13, -138, 100, 13), lambda X, Y_, Z: Y_ < 101 - np.abs(Z), BRICK)
    v.fill(-26, 66, -4, 26, 87, -4, BRICK)
    w.cylinder(BZ, 90.5, -140, -137, 5.6, STONE.block, 1.05, axis='x')
    w.cylinder(BZ, 90.5, -140, -137, 4.6, 'air', axis='x')
    w.cylinder(BZ, 90.5, -139, -139, 4.6, N + 'stained_glass_moon', axis='x')
    for zz, yy in ((0, None), (None, 90)):
        if zz is not None:
            w.fill(-139, 86, 0, -139, 94, 0, N + 'cathedral_pillar')
        else:
            w.fill(-139, 90, -4, -139, 90, 4, N + 'cathedral_pillar[axis=z]')


BELL_SHAPE = {0: 5.6, 1: 5.2, 2: 4.3, 3: 3.7, 4: 3.4, 5: 3.3, 6: 3.2, 7: 3.0, 8: 2.6, 9: 1.6}


def east_gable(w):
    """The face of the house towards the town: a bell of light."""
    w.put((-101, 84, -13, -100, 100, 13), lambda X, Y_, Z: Y_ < 101 - np.abs(Z), IVORY)
    w.fill(-101, 84, -14, -100, 86, 14, BRICK)
    for z in (-12, -8, 8, 12):
        w.fill(-101, 87, z, -100, 100 - abs(z), z, beam('y'))
    w.fill(-101, 87, -13, -100, 87, 13, beam('z'))
    w.fill(-101, 92, -8, -100, 92, 8, beam('z'))

    def shape(g):
        def m(X, Y_, Z):
            r = np.vectorize(lambda q: BELL_SHAPE.get(int(q), -1) if 0 <= q <= 9 else -9)(Y_ - 86)
            if g:
                r = np.maximum(np.maximum(r, np.vectorize(lambda q: BELL_SHAPE.get(int(q), -9))(Y_ - 87)), np.vectorize(lambda q: BELL_SHAPE.get(int(q), -9))(Y_ - 85)) + 1
            return np.abs(Z) <= r
        return m
    w.put((-101, 85, -8, -100, 97, 8), shape(1), STONE.block)
    w.put((-101, 86, -8, -101, 95, 8), shape(0), N + 'stained_glass_bell')
    w.put((-100, 86, -8, -100, 95, 8), shape(0), 'ochre_froglight')
    w.put((-100, 86, -8, -100, 95, 8), lambda X, Y_, Z: shape(0)(X, Y_, Z) & ((Z % 3 == 0) | ((Y_ - 86) % 4 == 3)), TAR.block)
    w.fill(-101, 85, -1, -100, 85, 1, 'ochre_froglight')


# -- walls of the hall ---------------------------------------------------------------------------------------------------------
def blind_arcade(v, bays, y0, spring, rise, back=BRICK, fill=None):
    """Recessed arches between pilasters, starting 2 above the floor."""
    for a0, a1 in bays:
        v.arch(a0, a1, y0 + 2, spring, rise, 0, 0, 'air', band=STONE.block)
        v.fill(a0, y0 + 2, -1, a1, spring + rise, -1, back)
        v.fill(a0, y0 + 1, 0, a1, y0 + 1, 0, STONE.block)


def pilaster(v, a, y0, y1, wide=2):
    v.fill(a, y0, 0, a + wide - 1, y1, 0, STONE.block)
    v.fill(a, y0 + 2, 0, a + wide - 1, y1 - 2, 0, PILLAR)
    v.fill(a, y1 - 1, 0, a + wide - 1, y1 - 1, 0, CARVED)
    v.st(a, y1, 1, a + wide - 1, STONE, 'in', 'top')


def hall_walls(w, rng):
    n, s, we, ea = Wall(w, 'n', -27), Wall(w, 's', 27), Wall(w, 'w', -137), Wall(w, 'e', -101)
    # upper storey: timber frame with plaster between, on a stone cornice at y 79
    for v, a0, a1 in ((n, -136, -102), (s, -136, -102), (we, -26, -12), (we, 12, 26), (ea, -26, 26)):
        v.fill(a0, 80, 0, a1, 85, 0, IVORY)
        v.fill(a0, 79, 0, a1, 79, 0, STONE.block)
        v.cornice(a0, a1, 79)
        v.fill(a0, 80, 0, a1, 80, 0, beam(v.ax))
        v.fill(a0, 86, 0, a1, 86, 0, beam(v.ax))
        for a in range(a0, a1 + 1, 4):
            v.fill(a, 81, 0, a, 85, 0, beam('y'))
    # lower storey: pilasters and blind arches with something in every one of them
    bays = [(-25, -22), (-19, -16)], [(16, 19), (22, 25)]
    blind_arcade(ea, bays[0], Y, 74, 2)
    blind_arcade(ea, bays[1], Y, 74, 2)
    for a in (-21, -14, 13, 20):
        pilaster(ea, a, Y, 78)
    for a in (-13, 12):
        pilaster(we, a, Y, 78)
    for v in (we,):
        for a0, a1 in ((-24, -16), (16, 24)):
            v.arch(a0, a1, Y + 4, 72, 4, 0, 0, 'air', band=STONE.block)
            v.fill(a0, Y + 4, -1, a1, 78, -1, 'air')
            v.arch(a0, a1, Y + 4, 72, 4, -1, -1, N + 'stained_glass_wave')
            v.arch(a0, a1, Y + 4, 72, 4, -3, -2, 'air')
            for a in (a0 + 3, a0 + 5):
                v.fill(a, Y + 4, -1, a, 77, -1, PILLAR)
            v.fill(a0, Y + 3, 0, a1, Y + 3, 0, STONE.block)
            v.st(a0, Y + 3 + 1, 0, a1, STONE, 'in')
    for a in (-122, -120):
        pass
    for v in (n, s):
        pilaster(v, -136, Y, 78, 2)
        pilaster(v, -122, Y, 78, 2)
    # lamps
    for v, aa in ((ea, (-20, -13, 14, 21)), (n, (-121, -135)), (s, (-121, -135)), (we, (-12, 13))):
        for a in aa:
            v.lamp(a, 72)


def portals(w):
    """The big arches between hall and yards."""
    for side in ('n', 's'):
        v = Wall(w, side, -27 if side == 'n' else 27)
        s = -1 if side == 'n' else 1
        v.fill(-120, 79, -3, -104, 86, 0, BRICK)
        v.arch(-118, -106, 73, 76, 6.5, -3, 0, 'air', band=None)
        for d in (0, -3):
            c, hw = -111.5, 6.5
            v.arch(-118, -106, 74, 76, 6.5, d, d, 'keep', band=STONE.block)
        v.arch(-117, -107, 76, 76, 5.5, -2, -1, 'keep', band=WOOD.block)
        for a in (-119, -105):
            v.fill(a, 73, 0, a, 78, 0, PILLAR)
        w.set(-112, 83, s * 26, CARVED), w.set(-113, 83, s * 26, CARVED)
        for a in (-119, -105):
            v.lamp(a, 73)


# -- canteen -----------------------------------------------------------------------------------------------------------------------
def canteen(w, rng):
    y = SPAWN
    # foot: brick arches with cellar windows
    w.fill(-137, Y, -11, -128, y - 1, 11, BRICK)
    w.fill(-137, Y, -11, -128, Y + 1, 11, DARK)
    w.fill(-137, y, -11, -128, 78, 11, IVORY)
    w.clear(-136, y, -9, -128, 80, 9)
    w.fill(-136, y - 1, -9, -128, y - 1, 9, WOOD.block)
    f = Wall(w, 'e', -128)                       # careful: seen from the bell side, x -128 looks east
    f.out, f.into, f.sg = 'east', 'west', 1
    for a0, a1 in ((-10, -7), (-5, -2), (2, 5), (7, 10)):
        f.arch(a0, a1, Y + 2, 69, 1, 0, 0, 'air', band=STONE.block)
        f.fill(a0, Y + 2, -1, a1, y - 1, -1, 'shroomlight')
        f.fill(a0, Y + 2, 0, a1, Y + 3, 0, 'iron_bars', where='air')
    for a in (-11, -6, -1, 0, 1, 6, 11):
        f.fill(a, Y, 0, a, y - 1, 0, PILLAR)
    f.fill(-11, y - 1, 0, 11, y - 1, 0, beam('z'))
    # parapet with posts, openings stay as they were
    w.fill(-128, y, -9, -128, y, 9, WOOD.block), w.fill(-128, y + 1, -9, -128, y + 1, 9, WOOD.slab)
    for a, b in ((-7, -4), (-1, 1), (4, 7)):
        w.clear(-128, y, a, -128, y + 1, b)
    for z in (-9, -3, 3, 9):
        w.fill(-128, y, z, -128, 77, z, beam('y'))
        w.set(-127, 77, z, f'{WOOD.stairs}[facing=west,half=top]')
    w.fill(-128, 78, -11, -128, 78, 11, beam('z'))
    for z, g in ((-8, 'south'), (-4, 'north'), (-2, 'south'), (2, 'north'), (4, 'south'), (8, 'north')):
        w.set(-128, 77, z, f'{WOOD.stairs}[facing={"north" if g == "south" else "south"},half=top]')
    # side doors to the docks
    for a, b in ((-11, -10), (10, 11)):
        w.clear(-134, y, a, -131, y + 4, b)
        w.fill(-135, y, a, -135, y + 5, b, beam('y')), w.fill(-130, y, a, -130, y + 5, b, beam('y'))
        w.fill(-135, y + 5, a, -130, y + 5, b, beam('x'))
    # -- the overturned boat -----------------------------------------------------------------------------------------------
    cx, y0 = -132.0, 78

    def hull(X, Y_, Z, g=0.0):
        t = np.clip(np.abs(Z) / 11.6, 0, 1)
        b = (6.4 - g) * (1 - t ** 3.2) ** .6
        h = (6.6 - g) * (1 - .22 * t ** 2)
        base = y0 - 1.4 * t ** 3
        dx = (X + .5 - cx) / np.maximum(b, .01)
        return (np.abs(dx) < 1) & (Y_ >= np.floor(base)) & (Y_ + .5 < base + h * np.sqrt(np.maximum(0, 1 - dx * dx)) + g * .0)
    box = (-140, 75, -12, -124, 87, 12)
    shell = lambda X, Y_, Z: hull(X, Y_, Z) & ~hull(X, Y_ + 1, Z, 1.0)
    w.put(box, hull, HULL.block)
    w.put((-136, 78, -10, -127, 87, 10), lambda X, Y_, Z: hull(X, Y_ + 1, Z, 1.0), 'air')
    w.put(box, lambda X, Y_, Z: hull(X, Y_, Z) & (Y_ <= 78) & (X > -128), N + 'hull_trim')
    w.put((-136, 78, -10, -127, 87, 10), lambda X, Y_, Z: hull(X, Y_ + 1, Z, 1.0) & ~hull(X, Y_ + 2, Z, 2.0) & (Z % 3 == 0), rib('y'))
    for z in range(-11, 12):                       # keel
        t = abs(z) / 11.6
        w.set(-132, int(y0 - 1.4 * t ** 3 + 6.6 * (1 - .22 * t * t)), z, rib('z'))
    w.fill(-132, 84, 8, -132, 85, 11, rib('z')), w.fill(-132, 86, 10, -132, 86, 11, HULL.slab)
    for z in (-6, 0, 6):                           # thwarts, now rafters with lamps
        w.fill(-136, 78, z, -129, 78, z, WOOD.block)
        w.prop(-131, 77, z, 'lantern', hanging='true')
    # -- back wall: bunks, coats, stove -------------------------------------------------------------------------------------
    v = Wall(w, 'w', -137)
    v.fill(-9, y, 0, 9, 80, 0, IVORY)
    v.fill(-9, y, 0, 9, y + 1, 0, WOOD.block)
    v.fill(-9, y + 6, 0, 9, y + 6, 0, beam('z'))
    for a0, a1 in ((-9, -6), (6, 9)):              # bunk niches: drawers, bed, bed
        v.clear(a0, y + 2, -1, a1, y + 5, 0)
        v.fill(a0, y + 2, -2, a1, y + 5, -2, WOOD.block)
        v.fill(a0, y, 0, a1, y, 0, 'barrel[facing=east]'), v.fill(a0, y + 1, 0, a1, y + 1, 0, WOOD.block)
        for yy, c in ((y + 2, 'green'), (y + 4, 'brown')):
            if yy > y + 2:
                v.fill(a0, yy - 1, -1, a1, yy - 1, 0, f'{WOOD.slab}[type=top]')
            v.fill(a0, yy, -1, a1 - 1, yy, 0, f'{c}_carpet'), v.fill(a1, yy, -1, a1, yy, 0, 'white_wool')
        v.fill(a0 - 0, y + 2, 0, a0, y + 5, 0, beam('y'))
    # stove in the middle
    v.fill(-2, y, 0, 2, 80, 0, BRICK)
    v.clear(-1, y + 1, 0, 1, y + 2, 0)
    v.fill(-1, y + 1, -1, 1, y + 2, -1, N + 'cathedral_bricks')
    v.set(0, y + 1, 0, 'campfire[lit=true]')
    v.set(-1, y + 1, 0, 'smoker[facing=east,lit=true]'), v.set(1, y + 1, 0, 'cauldron')
    v.fill(-1, y, 0, 1, y, 0, 'blast_furnace[facing=east,lit=true]')
    v.st(-2, y + 3, 1, 2, WOOD, 'in', 'top')
    v.prop(-2, y + 4, 1, 'candle', candles='3', lit='true')
    # coats on hooks
    for a, c in ((-5, 'brown'), (-4, 'green'), (-3, 'gray'), (3, 'light_gray'), (4, 'brown'), (5, 'black')):
        v.prop(a, y + 3, 1, f'{c}_wall_banner')
    v.fill(-5, y + 4, 1, -3, y + 4, 1, f'{WOOD.slab}[type=top]'), v.fill(3, y + 4, 1, 5, y + 4, 1, f'{WOOD.slab}[type=top]')


# -- fire and water: two rooms to look into -----------------------------------------------------------------------------------------
def casting_pit(w):
    """North-west: behind a railing the casting pit where the last mould still glows."""
    x0, x1, z0, z1 = -139, -122, -46, -31
    w.fill(x0 - 1, 57, z0 - 1, x1 + 1, 86, z1 + 1, BRICK)
    w.fill(x0, 60, z0, x1, 85, z1, 'air')
    w.fill(x0, 57, z0, x1, 60, z1, N + 'black_silt')
    v = Wall(w, 'n', -27)
    v.arch(-134, -124, Y + 2, 73, 4.5, -4, 0, 'air', band=STONE.block)
    v.fill(-134, Y, -4, -124, Y + 1, 0, N + 'cathedral_bricks')
    v.fill(-134, Y + 1, 0, -124, Y + 1, 0, STONE.slab)
    v.arch(-134, -124, Y + 2, 73, 4.5, -1, -1, 'barrier')
    # pit
    w.cylinder(-130.5, -38, 58, 61, 5.5, N + 'cathedral_bricks', 1)
    w.cylinder(-130.5, -38, 58, 60, 4.5, 'lava')
    w.cylinder(-130.5, -38, 60, 60, 4.5, 'magma_block', 1.2)


def forgotten_sea(w):
    """South-west: the room the sea forgot. A window full of water, coral and sunken bells."""
    x0, x1, z0, z1 = -137, -122, 31, 42
    w.fill(x0 - 1, 57, z0 - 1, x1 + 1, 84, z1 + 1, BRICK)
    v = Wall(w, 's', 27)
    w.fill(x0, 60, z0, x1, 80, z1, 'water')
    v.arch(-134, -124, Y + 2, 73, 4.5, -4, 0, 'air', band=STONE.block)
    v.arch(-134, -124, Y + 2, 73, 4.5, -4, -1, 'water')
    v.fill(-134, Y, -4, -124, Y + 1, 0, N + 'cathedral_bricks')
    v.fill(-134, Y + 1, 0, -124, Y + 1, 0, STONE.slab)
    v.arch(-134, -124, Y + 2, 73, 4.5, -1, -1, 'glass')


# -- furnaces, moulds, small covers -------------------------------------------------------------------------------------------------
def furnaces(w):
    for z0, s in ((-20, 1), (19, -1)):
        zf, zb = (z0 + 1, z0) if s > 0 else (z0, z0 + 1)          # front looks at the Bell
        w.fill(-123, Y, z0, -118, Y + 4, z0 + 1, N + 'cathedral_bricks')
        w.fill(-122, Y, zf, -119, Y + 2, zf, BRICK)
        w.fill(-121, Y, zf, -120, Y + 1, zf, 'iron_bars')
        w.fill(-121, Y, zb, -120, Y + 1, zb, 'shroomlight')
        for x in (-123, -118):
            w.fill(x, Y, z0, x, Y + 4, z0 + 1, PILLAR)
        # hood and stack
        lo, hi = (z0, z0 + 3) if s > 0 else (z0 - 2, z0 + 1)
        w.fill(-123, Y + 5, lo, -118, Y + 5, hi, BRONZE.block)
        w.fill(-122, Y + 6, lo, -119, 90, hi, BRICK)
        for y in (74, 80, 86):
            w.fill(-122, y, lo, -119, y, hi, TAR.block)
        w.fill(-121, 91, lo + (0 if s < 0 else 1), -119, 112, hi - (0 if s > 0 else 1), BRICK)
    for z0, z1 in ((-18, -15), (15, 18)):
        w.fill(-105, Y, z0, -103, Y + 3, z1, TAR.block)
        w.fill(-105, Y + 1, z0, -103, Y + 1, z1, BRONZE.block)
        w.fill(-105, Y + 3, z0, -103, Y + 3, z1, BRONZE.block)
    for x0, x1, a, b in ((-105, -102, -8, -8), (-105, -102, 8, 8), (-125, -123, -4, -3), (-125, -123, 3, 4)):
        w.fill(x0, Y, a, x1, Y, b, WOOD.block), w.fill(x0, Y + 1, a, x1, Y + 1, b, WOOD.slab)
    for z in (-17, 17):
        for zz in (z - 3, z + 3):
            w.fill(-136, Y, zz, -136, Y + 5, zz, beam('y'))
            w.prop(-136, Y + 6, zz, 'lantern')


# -- yards and gates ------------------------------------------------------------------------------------------------------------------
def yards(w):
    w.ramp(YN, 12, YARD, base=57, clear=34)
    w.ramp(YS, 12, YARD, base=56, clear=34)
    w.fill(-124, 84, -62, -100, 143, -31, 'air'), w.fill(-124, 84, 31, -100, 143, 62, 'air')


def gates(w):
    for zc, f in ((-45, FALO), (43, KANAL)):
        w.fill(-101, f - 1, zc - 4, -100, f - 1, zc + 4, BRONZE.block)
        w.clear(-101, f, zc - 4, -100, f + 6, zc + 4)
        for zz in (zc - 6, zc + 5):
            w.fill(-102, f, zz, -100, f + 9, zz + 1, N + 'cathedral_bricks')
        w.fill(-102, f + 7, zc - 5, -100, f + 9, zc + 5, BRONZE.block)


def build(w, rng):
    masses(w)
    yards(w)
    hall_walls(w, rng)
    portals(w)
    gates(w)
    hall_floor(w)
    pillars(w)
    nave_roof(w, rng)
    crown(w)
    hoist(w)
    west_gable(w)
    east_gable(w)
    canteen(w, rng)
    casting_pit(w)
    forgotten_sea(w)
    furnaces(w)
