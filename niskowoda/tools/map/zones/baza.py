"""BAZA: the bell foundry of Niskowoda, home of a team.

A timber basilica on a dark stone foot. In the middle the Bell on its hoist, above it an open crown steeple that lets the
sky fall straight down on it. North aisle = fire (casting house: a ladle that has been pouring for 80 years), south aisle =
water (the room the sea forgot). East wall: the carillon, a family of bells. The spawn room is the workers' canteen under
an overturned fishing boat. North yard: the cracked Grandmother bell with a tenant, a new bell in slings, two bronze
divers who strike the hour on the gate. South yard: a wheel, a bottle kiln, a crooked house, a boat in slings, a tide clock.
West (tidy) and east (mess) differ only in decorate(): LEDGE_PROPS swaps props that block the same cells.

Rule of thumb in here: everything between the floor and 2 blocks above it keeps the plane of the greybox walls, relief
starts at +2 (recesses) and +5 (what sticks out). The yards have ledges at +3 to +5; `terrace` cuts them, `fence_off` closes
them with barrier where the old wall stood."""
import math
import numpy as np
from nkmap import noise
from nkmap.layout import *
from nkmap.paint import Mix, Grad, By, Fam, Paint
from nkmap.states import db
from nkmap.world import DIRS, OPP, World, X0, Y0, Z0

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
BRONZE = Fam(N + 'bronze_plate', N + 'bronze_slab', N + 'bronze_stairs')
PATINA = Fam(N + 'verdigris_tiles', N + 'verdigris_slab', N + 'verdigris_stairs')
PLATE, PLATE_OLD = N + 'bronze_plate', N + 'verdigris_plate'
TRIM, VTRIM, BTILES = N + 'bronze_trim', N + 'verdigris_trim', N + 'bronze_tiles'
PLUM = Fam(N + 'roof_plum', N + 'roof_plum_slab', N + 'roof_plum_stairs')
RET = Mix({N + 'cathedral_bricks': 5, N + 'cathedral_stone': 1.4, N + 'crypt_stone': 1.2}, 5, 508)      # retaining walls of the yards
LEDGE = Mix({N + 'cobbles': 5, N + 'paving': 2, N + 'black_silt': 1.5}, 4, 509)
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
        w.set(math.floor(cx), y - 1, math.floor(cz), STONE.wall if r > 2.4 else fam.block)
    elif 1.4 <= r < 2:                               # open mouth, dark inside, a clapper on a chain
        w.cylinder(cx, cz, y, y, r, 'air')
        w.fill(math.floor(cx), y + 1, math.floor(cz), math.floor(cx), y + h - 3, math.floor(cz), CHAIN)
        w.set(math.floor(cx), y, math.floor(cz), STONE.wall)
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
    w.cylinder(BX, BZ, y, y, 12.2, N + 'cathedral_bricks', None)
    w.cylinder(BX, BZ, y, y, 11.2, N + 'crypt_tiles', None)
    w.cylinder(BX, BZ, y, y, 11.2, BTILES, 1.0)
    w.cylinder(BX, BZ, y, y, 4.6, N + 'cathedral_rosette', None)
    w.cylinder(BX, BZ, y, y, 4.6, BTILES, 1.0)

    def star(X, Y_, Z):                              # eight long points of a compass, dark on dark
        dx, dz = X + .5 - BX, Z + .5 - BZ
        d, a = np.hypot(dx, dz), np.degrees(np.arctan2(dz, dx)) % 45
        return (d > 4.6) & (d < 10.2) & (np.minimum(a, 45 - a) < (10.4 - d) * 2.6)
    w.put((-127, y, -11, -104, y, 12), star, N + 'cathedral_stone')
    # molten bronze runs under grates from the furnaces to the ring
    for z0, z1 in ((-18, -12), (12, 18)):
        w.fill(-121, y, z0, -120, y, z1, N + 'bronze_grate')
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
            w.fill(px, 75, pz - 1, px + 2, 75, pz + 3, TRIM), w.fill(px - 1, 75, pz, px + 3, 75, pz + 2, TRIM)
            for a, b in ((-1, -1), (3, -1), (-1, 3), (3, 3)):
                w.prop(px + a, 73, pz + b, 'lantern', hanging='true')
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
        f.fill(a0, Y + 2, -1, a1, y - 2, -1, 'shroomlight')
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
        w.fill(-136, 78, z, -129, 78, z, beam('x'))
        w.prop(-130, 77, z, 'lantern', hanging='true'), w.prop(-135, 77, z, 'lantern', hanging='true')
    # the boat has no floor any more: from below you look up into her ribs
    w.fill(-136, 76, -9, -129, 77, 9, 'air', [N + 'hull_planks', N + 'hull_rib'])
    for z in (-9, 9):
        w.fill(-136, 78, z, -129, 80, z, HULL.block, 'air')
    # lamps in the rafters
    for z in (-6, 0, 6):
        for x in (-134, -131):
            w.set(x, 78, z, N + 'lamp_lens')
    for z in (-3, 3):
        w.fill(-136, 78, z, -129, 78, z, beam('x')), w.set(-132, 78, z, N + 'lamp_lens')
        w.prop(-130, 77, z, 'lantern', hanging='true')
    v = Wall(w, 'w', -137)
    v.fill(-9, y, 0, 9, 80, 0, IVORY)
    v.fill(-9, y, 0, 9, y + 1, 0, WOOD.block), v.fill(-9, y + 2, 0, 9, y + 2, 0, beam('z'))
    v.fill(-9, y + 6, 0, 9, y + 6, 0, beam('z'))
    v.fill(-9, y, -3, 9, 80, -3, BRICK), v.fill(-9, y, -2, 9, 80, -1, WOOD.block)
    # bunks: a drawer, a bed, a hammock above it, a porthole with the neighbour in it
    for a0, a1 in ((-9, -6), (6, 9)):
        v.clear(a0, y + 1, -1, a1, y + 5, 0), v.clear(a0, y + 2, -2, a1, y + 5, -2)
        v.fill(a0, y, 0, a1, y, 0, 'barrel[facing=east]'), v.fill(a0, y + 1, -2, a1, y + 1, 0, WOOD.block)
        v.fill(a0, y + 2, -3, a1, y + 6, -3, TEAL), v.fill(a0, y + 6, -2, a1, y + 6, 0, WOOD.block)
        v.fill(a0, y + 2, -2, a1, y + 2, -1, WOOD.slab)
        lo, hi = (a0, a1) if a0 < 0 else (a1, a0)
        v.set(lo, y + 2, -1, 'white_wool'), v.set(lo, y + 2, -2, 'white_wool')
        v.fill(a0, y + 1, 0, a1, y + 1, 0, beam('z'))
        v.prop((a0 + a1) // 2, y + 4, -2, N + 'hammock')
        v.prop(a0 + 1, y + 3, -2, N + 'porthole'), v.prop(a1, y + 5, -2, 'lantern', hanging='true'), v.prop(a0, y + 5, -1, 'lantern', hanging='true')
        for a in (a0, a1):
            v.fill(a, y + 1, 0, a, y + 5, 0, beam('y'))
        v.st(a0 + 1, y + 5, 0, a0 + 1, WOOD, '-', 'top'), v.st(a1 - 1, y + 5, 0, a1 - 1, WOOD, '+', 'top')
    # stove between tiles, kettle on it, the ship's wheel of the boat over the mantel
    v.fill(-2, y, 0, 2, 80, 0, N + 'verdigris_tiles'), v.fill(-1, y, -1, 1, y + 3, -1, BRICK)
    v.clear(-1, y + 1, 0, 1, y + 2, 0)
    v.fill(-1, y + 1, -1, 1, y + 2, -1, N + 'cathedral_bricks')
    v.set(0, y + 1, 0, 'campfire[lit=true]'), v.set(0, y + 2, -1, 'shroomlight')
    v.set(-1, y + 1, 0, 'smoker[facing=east,lit=true]'), v.set(1, y + 1, 0, 'smoker[facing=east,lit=true]')
    v.fill(-1, y, 0, 1, y, 0, 'blast_furnace[facing=east,lit=true]')
    v.fill(-2, y + 3, 0, 2, y + 3, 0, VTRIM)
    v.st(-2, y + 4, 1, 2, WOOD, 'in', 'top'), v.fill(-2, y + 4, 0, 2, y + 4, 0, WOOD.block)
    v.prop(-2, y + 5, 1, N + 'candle_cluster'), v.prop(2, y + 5, 1, N + 'bottle_ship'), v.prop(0, y + 5, 1, N + 'merchant_scales')
    v.prop(-1, y + 6, 1, N + 'starfish_wall'), v.prop(1, y + 6, 1, N + 'deck_barometer')
    v.fill(-1, y + 7, 0, 1, 80, 0, N + 'verdigris_tiles')
    # left of the stove the wardrobe, right of it the company store
    for a0, a1 in ((-5, -3), (3, 5)):
        v.clear(a0, y + 2, -1, a1, y + 5, 0), v.fill(a0, y + 2, -2, a1, y + 5, -2, IVORY if a0 < 0 else TEAL)
        v.fill(a0, y, 0, a1, y + 1, 0, N + 'cask[axis=x]'), v.fill(a0, y + 6, 0, a1, y + 6, 0, beam('z'))
        v.prop(a1, y + 5, -1, 'lantern', hanging='true')
    v.prop(-5, y + 2, -1, N + 'mannequin'), v.prop(-4, y + 2, -1, N + 'suitcases'), v.prop(-3, y + 2, -1, N + 'oars')
    v.prop(-4, y + 4, -1, N + 'life_ring'), v.prop(-5, y + 5, -1, N + 'umbrella')
    v.fill(3, y + 4, -1, 5, y + 4, -1, f'{WOOD.slab}[type=top]')
    v.prop(3, y + 2, -1, N + 'crate_bells'), v.prop(4, y + 2, -1, N + 'crate_oranges'), v.prop(5, y + 2, -1, N + 'cask_salt')
    v.prop(3, y + 5, -1, N + 'message_bottles'), v.prop(4, y + 5, -1, N + 'pot_plant')
    for a in (3, 4, 5):
        v.prop(a, y + 5, 1, N + 'awning')
    v.fill(3, y + 2, 0, 5, y + 2, 0, f'{WOOD.slab}[type=bottom]')
    # end walls: planked dado, a window to each dock already there, a shelf in every corner
    for side, z in (('n', -10), ('s', 10)):
        q = Wall(w, side, z)
        for a0, a1 in ((-136, -136), (-129, -129)):
            q.fill(a0, y, 0, a1, y + 1, 0, WOOD.block), q.fill(a0, y + 2, 0, a1, y + 2, 0, beam('x'))
        q.prop(-129, y + 4, 1, N + 'hymn_board' if side == 'n' else N + 'deck_barometer')
        q.fill(-134, 77, 0, -131, 77, 0, TRIM)
        for x in (-134, -131):
            q.prop(x, 75, 1, 'lantern', hanging='true'), q.set(x, 76, 1, WOOD.slab)
    # breakfast corner, never cleared away
    w.prop(-129, y, -9, N + 'clock_no_hands', facing='west'), w.prop(-129, y, 9, N + 'ship_lantern', facing='west')
    # a round rug, woven from old ropes
    w.cylinder(-132.5, .5, y, y, 3.4, 'brown_carpet', None, squash=(1, 1.5)), w.cylinder(-132.5, .5, y, y, 2.5, 'light_gray_carpet', None, squash=(1, 1.6))
    w.cylinder(-132.5, .5, y, y, 1.5, 'brown_carpet', None, squash=(1, 1.9)), w.cylinder(-132.5, .5, y, y, .6, 'white_carpet', None, squash=(1, 3))
    # what hangs under the hull
    for z, n in ((-3, 'votive_ship'), (3, 'votive_ship')):
        w.prop(-133, 77, z, N + n, facing='east')
    # laundry between the posts, seen from the hall
    w.fill(-127, 76, -8, -127, 76, -4, 'air')


# -- fire and water: two rooms to look into -----------------------------------------------------------------------------------------
def casting_pit(w):
    """North-west: behind a railing the casting house. A ladle on the crane pours the last bell, and has done so for 80 years."""
    x0, x1, z0, z1 = -139, -122, -46, -31
    w.fill(x0 - 1, 57, z0 - 1, x1 + 1, 86, z1 + 1, BRICK)
    w.fill(x0, Y, z0, x1, 85, z1, 'air')
    w.fill(x0, 57, z0, x1, Y - 1, z1, DARK)
    v = Wall(w, 'n', -27)
    v.arch(-134, -124, Y + 2, 73, 4.5, -4, 0, 'air', band=STONE.block)
    v.fill(-134, Y, -4, -124, Y + 1, 0, N + 'cathedral_bricks')
    v.fill(-134, Y + 1, 0, -124, Y + 1, 0, STONE.slab)
    v.arch(-134, -124, Y + 2, 73, 4.5, -1, -1, 'barrier')
    # pool of bronze, flush with the floor, with runners to the moulds
    w.cylinder(-129.5, -37.5, Y - 1, Y - 1, 4.4, 'lava')
    w.cylinder(-129.5, -37.5, Y - 1, Y - 1, 5.4, BTILES, 1.0)
    w.fill(-137, Y - 1, -39, -134, Y - 1, -38, 'lava'), w.fill(-130, Y - 1, -44, -129, Y - 1, -42, 'lava')
    # back wall: the great furnace, its mouth looks through the arch into the hall
    b = Wall(w, 'n', -46)
    b.fill(x0, Y, 0, x1, Y + 2, 0, DARK)
    b.arch(-133, -127, Y, 70, 3.5, 0, 0, 'air', band=None)
    b.arch(-133, -127, Y, 70, 3.5, -1, -1, By(lambda x, y, z: np.clip((y - Y + (noise.white(x, y, z, 3) * 2)) // 2.2, 0, 2), ['magma_block', 'shroomlight', 'ochre_froglight']))
    w.fill(-133, 57, -48, -127, 76, -48, BRICK)
    b.arch(-133, -127, Y, 70, 3.5, 1, 1, 'keep', band=TRIM)
    b.fill(-133, Y + 2, 0, -127, Y + 2, 0, 'iron_bars'), b.fill(-133, Y + 5, 0, -127, Y + 5, 0, 'iron_bars', 'air')
    for a in (-136, -135, -125, -124):
        b.fill(a, Y, 1, a, 84, 1, PILLAR)
    b.fill(-136, 76, 1, -124, 76, 1, CARVED), b.cornice(-136, -124, 77)
    b.fill(-133, 79, 0, -127, 83, 0, TEAL)
    # gallery with a rail along the west and north walls
    w.fill(x0, 76, z0, x0 + 2, 76, z1, WOOD.block)
    w.fill(x0 + 2, 77, z0 + 1, x0 + 2, 77, z1, WOOD.fence)
    for z in (-45, -39, -33):
        w.set(x0 + 2, 75, z, f'{WOOD.stairs}[facing=west,half=top]'), w.set(x0 + 1, 74, z, f'{WOOD.stairs}[facing=west,half=top]')
        w.prop(x0 + 3, 74, z, 'lantern', hanging='true'), w.set(x0 + 3, 75, z, WOOD.slab)
    for z, n in ((-43, 'cask_salt'), (-42, 'crate_bells'), (-36, 'barrel'), (-34, 'crate')):
        w.prop(x0, 77, z, N + n, facing='east')
    # west wall: shelves of finished bells
    for z in (-44, -41, -36, -33):
        w.fill(x0, Y, z, x0, Y, z, WOOD.block)
        w.prop(x0, Y + 1, z, N + 'bell_fallen', facing='east')
    # crane and ladle
    for z in (-45, -32):
        w.fill(-124, Y, z, -124, 83, z, beam('y'))
    w.fill(-124, 84, -46, -124, 84, -31, beam('z'))
    w.fill(-134, 84, -39, -123, 84, -39, beam('x')), w.fill(-134, 85, -39, -123, 85, -39, TAR.block)
    w.fill(-134, 84, -46, -134, 84, -31, beam('z'))
    cx, cz = -128.5, -38.5
    for dx, dz in ((-2, 0), (2, 0)):
        w.fill(math.floor(cx) + dx, 78, math.floor(cz) + dz, math.floor(cx) + dx, 83, math.floor(cz) + dz, CHAIN)
    w.cylinder(cx, cz, 74, 74, 1.6, BRICK), w.cylinder(cx, cz, 75, 77, 2.6, PLATE), w.cylinder(cx, cz, 76, 76, 2.6, TRIM, 1.0)
    w.cylinder(cx, cz, 77, 77, 1.6, 'ochre_froglight')
    w.set(-132, 76, -39, f'{BRONZE.stairs}[facing=east,half=top]'), w.set(-132, 77, -39, BRONZE.slab)
    w.fill(-133, Y + 3, -39, -133, 76, -39, 'shroomlight'), w.set(-133, 76, -39, 'ochre_froglight')
    # the mould that never gets full
    w.cylinder(-132.5, -38.5, Y - 1, Y + 2, 2.6, BRICK, None), w.cylinder(-132.5, -38.5, Y + 1, Y + 1, 2.6, TAR.block, 1.0)
    w.cylinder(-132.5, -38.5, Y + 2, Y + 2, 1.4, 'ochre_froglight')
    bell(w, -125.5, Y, -34.5, 2.3, 6, clapper=False), w.cylinder(-125.5, -34.5, Y + 1, Y + 1, 2.3, TRIM, 1.05)
    w.prop(-127, Y, -32, N + 'barrel', facing='south'), w.prop(-135, Y, -32, N + 'chair_mussels', facing='north')
    w.prop(-134, Y, -32, N + 'crate_cat', facing='south'), w.prop(-130, Y, -32, N + 'rope_coil')


def forgotten_sea(w):
    """South-west: the room the sea forgot. A window full of old tide: sunken bells, coral, jellyfish that work as lamps."""
    x0, x1, z0, z1 = -137, -122, 31, 42
    w.fill(x0 - 1, 57, z0 - 1, x1 + 1, 84, z1 + 1, BRICK)
    v = Wall(w, 's', 27)
    w.fill(x0, Y - 3, z0, x1, 80, z1, 'air')
    w.put((x0, Y - 4, z0, x1, 74, z1), lambda X, Y_, Z: Y_ < Y + .5 + (Z - 33) * .45 + 2.4 * noise.fbm(X, 0, Z, 5, 2, 540), Mix({N + 'sea_sand': 4, N + 'ribbed_sand': 3, N + 'shell_sand': 1}, 4, 541))
    # deep water painted on the walls: dark below, pale above
    sea = Grad([N + 'wave_abyss', N + 'wave_deep', N + 'wave_mid', N + 'wave_glass'], 66, 82, 'y', .18, 4, 542)
    w.fill(x0 - 1, Y - 3, z0, x0 - 1, 80, z1, 'prismarine_bricks'), w.fill(x1 + 1, Y - 3, z0, x1 + 1, 80, z1, 'prismarine_bricks')
    w.fill(x0, Y, z0, x0, 80, z1, sea, 'air'), w.fill(x1, Y, z0, x1, 80, z1, sea, 'air'), w.fill(x0, 80, z0, x1, 80, z1, N + 'wave_foam')
    w.fill(x0, Y, z1, x1, 80, z1, sea, 'air'), w.fill(x0, Y, z1 + 1, x1, 80, z1 + 1, By(lambda x, y, z: noise.fbm(x, y, 0, 3.5, 2, 9) > .62, ['prismarine_bricks', N + 'lamp_seafoam']))
    v.arch(-134, -124, Y + 2, 73, 4.5, -4, 0, 'air', band=STONE.block)
    v.fill(-134, Y, -4, -124, Y + 1, 0, N + 'cathedral_bricks')
    v.fill(-134, Y + 1, 0, -124, Y + 1, 0, STONE.slab)
    v.arch(-134, -124, Y + 2, 73, 4.5, -1, -1, 'barrier')
    v.fill(-134, Y + 2, -1, -124, Y + 2, -1, WOOD.fence, 'barrier')         # a hand rail, nets drawn aside like curtains
    v.mask(-134, 72, -2, -124, 78, -2, lambda A, Y_: Y_ > 78.5 - np.abs(A + 129) * 1.35 + noise.white(A, 0, 0, 545) * 1.5, N + 'fishing_net', 'air')
    v.fill(-134, Y + 1, -4, -124, Y + 1, -4, VTRIM)
    v.fill(-135, Y + 2, -3, -135, 78, -2, sea, 'solid'), v.fill(-123, Y + 2, -3, -123, 78, -2, sea, 'solid')
    for x in (-134, -129, -124):
        w.fill(x, 72, 34, x, 72, 34, 'light[level=15]', 'air'), w.fill(x, 72, 39, x, 72, 39, 'light[level=15]', 'air')
    # life
    bell(w, -127.5, Y + 2, 37.5, 2.6, 6, plate=PLATE_OLD, fam=PATINA, clapper=False)
    w.put((-131, Y + 2, 34, -124, Y + 8, 41), lambda X, Y_, Z: noise.fbm(X, Y_, Z, 2.2, 1, 544) > .62, N + 'sea_moss', [N + 'verdigris_plate', N + 'verdigris_tiles'])
    for x, y, z in ((-134, 76, 36), (-131, 74, 39), (-125, 77, 35), (-124, 73, 40), (-129, 79, 33), (-136, 72, 40), (-127, 76, 41), (-133, 78, 41), (-131, 77, 34)):
        w.set(x, y, z, N + 'lamp_medusa')
        for dx, dz, n in ((0, 0, 3), (0, 1, 2), (1, 0, 1)):
            w.fill(x + dx, y - n, z + dz, x + dx, y - 1, z + dz, N + 'fishing_net' if dx or dz else CHAIN, 'air')
    for x, z, n in ((-135, 33, 'kelp_tall'), (-134, 35, 'coral_fan'), (-133, 32, 'coral_brain'), (-132, 34, 'anemone'), (-131, 33, 'sea_stars'), (-130, 32, 'giant_clam'), (-129, 34, 'coral_antler'),
                    (-128, 32, 'tube_sponge'), (-126, 33, 'coral_antler'), (-125, 32, 'kelp_tall'), (-124, 34, 'coral_fan'), (-123, 33, 'anemone'), (-134, 39, 'kelp_tall'), (-132, 37, 'ship_wheel'),
                    (-123, 37, 'kelp_tall'), (-133, 38, 'coral_antler'), (-130, 36, 'chair_mussels'), (-136, 36, 'tube_sponge')):
        y = int(w.top(x, z, x, z, 76, 60)[0, 0]) + 1
        w.prop(x, y, z, N + n, facing='north')


# -- furnaces, moulds, small covers -------------------------------------------------------------------------------------------------
def furnaces(w):
    """Two hearths under bronze hoods. The mouth looks at the Bell."""
    for z0, s in ((-20, 1), (19, -1)):
        zf, zb = (z0 + 1, z0) if s > 0 else (z0, z0 + 1)
        f = 'south' if s > 0 else 'north'
        w.fill(-123, Y, z0, -118, Y + 4, z0 + 1, N + 'cathedral_bricks')
        w.fill(-122, Y, zb, -119, Y, zb, 'magma_block'), w.fill(-122, Y + 1, zb, -119, Y + 2, zb, 'shroomlight')
        w.fill(-122, Y, zf, -119, Y, zf, TRIM), w.fill(-122, Y + 1, zf, -119, Y + 2, zf, 'iron_bars')
        w.set(-122, Y + 2, zf, f'{STONE.stairs}[facing=west,half=top]'), w.set(-119, Y + 2, zf, f'{STONE.stairs}[facing=east,half=top]')
        w.fill(-122, Y + 3, zf, -119, Y + 3, zf, TRIM), w.fill(-123, Y + 4, z0, -118, Y + 4, z0 + 1, CARVED)
        for x in (-123, -118):
            w.fill(x, Y, z0, x, Y + 3, z0 + 1, PILLAR)
        # hood: a bronze funnel, then a round banded flue
        cz = z0 + 1 + s * 1
        lo, hi = (z0, z0 + 3) if s > 0 else (z0 - 2, z0 + 1)
        w.fill(-123, Y + 5, lo, -118, Y + 5, hi, TRIM)
        w.fill(-123, Y + 4, hi if s > 0 else lo, -118, Y + 4, hi if s > 0 else lo, f'{BRONZE.stairs}[facing={"north" if s > 0 else "south"},half=top]')
        for i, r in enumerate((3.3, 2.9, 2.5, 2.3)):
            w.cylinder(-120, cz, Y + 6 + i, Y + 6 + i, r, PLATE)
        w.cylinder(-120, cz, 76, 106, 2.2, BRICK)
        for y in (76, 82, 88, 96, 103):
            w.cylinder(-120, cz, y, y, 2.2, TRIM)
        w.cylinder(-120, cz, 106, 106, 3.0, STONE.block), w.cylinder(-120, cz, 107, 107, 3.0, STONE.slab, 1.2), w.cylinder(-120, cz, 100, 107, 1.0, 'air')
        # steam pipe to the wall
        zw = -26 if s > 0 else 26
        w.curve([(-121.5, 74.5, cz - s * 2), (-123.5, 76.5, cz - s * 3), (-123.5, 77.5, zw + .5)], PLATE_OLD, .5, where='air')
        for x in (-123, -118):
            w.prop(x, 73, zf + s, 'lantern', hanging='true'), w.set(x, 74, zf + s, f'{WOOD.stairs}[facing={"north" if s > 0 else "south"},half=top]')
    # tall cover: north a crated bell ready to leave, south a clay mould that is still warm
    w.fill(-105, Y, -18, -103, Y + 3, -15, WOOD.block)
    for x in (-105, -103):
        for z in (-18, -15):
            w.fill(x, Y, z, x, Y + 3, z, beam('y'))
    w.fill(-105, Y + 1, -17, -103, Y + 2, -16, PLATE), w.fill(-104, Y + 1, -18, -104, Y + 2, -15, PLATE)
    w.fill(-105, Y + 3, -18, -103, Y + 3, -15, beam('z')), w.fill(-104, Y + 3, -17, -104, Y + 3, -16, TRIM)
    w.set(-104, Y + 4, -17, f'{BRONZE.stairs}[facing=south]'), w.set(-104, Y + 4, -16, f'{BRONZE.stairs}[facing=north]')
    w.fill(-105, Y, 15, -103, Y + 3, 18, BRICK), w.fill(-105, Y, 15, -103, Y, 18, N + 'cathedral_bricks')
    w.fill(-105, Y + 2, 15, -103, Y + 2, 18, TRIM), w.fill(-104, Y + 3, 16, -104, Y + 3, 17, 'magma_block')
    for x in (-105, -103):
        w.fill(x, Y + 4, 15, x, Y + 4, 18, f'{STONE.stairs}[facing={"west" if x == -105 else "east"},half=bottom]')
    w.set(-104, Y + 4, 15, f'{STONE.stairs}[facing=north]'), w.set(-104, Y + 4, 18, f'{STONE.stairs}[facing=south]')
    # low cover: work benches with a tool chest on them
    for z, t in ((-8, ('cutlery_chest', None, None, 'crate_cat')), (8, ('cannonballs', None, 'cutlery_chest', None))):
        w.fill(-105, Y, z, -102, Y, z, WOOD.block), w.set(-104, Y, z, N + 'cask[axis=z]'), w.set(-103, Y, z, N + 'cask[axis=z]')
        for i, n in enumerate(t):
            w.set(-105 + i, Y + 1, z, WOOD.slab) if n is None else w.prop(-105 + i, Y + 1, z, N + n, facing='south' if z < 0 else 'north')
    for a, b in ((-4, -3), (3, 4)):
        w.fill(-125, Y, a, -123, Y, b, beam('x')), w.fill(-124, Y, a, -124, Y, b, TAR.block)
        w.fill(-125, Y + 1, a, -123, Y + 1, b, TAR.slab)
        w.prop(-124, Y + 1, a if a > 0 else b, N + 'cutlery_chest', facing='east'), w.prop(-125, Y + 1, b if a > 0 else a, N + 'cannonballs')
    # mooring posts of the manta docks
    for z in (-17, 17):
        for zz in (z - 3, z + 3):
            w.fill(-136, Y, zz, -136, Y + 5, zz, beam('y'))
            w.set(-136, Y, zz, TAR.block), w.set(-136, Y + 3, zz, N + 'rope_block[axis=y]')
            w.prop(-136, Y + 6, zz, 'lantern')


def carillon(w):
    """East wall: three glowing windows and in front of them the family of bells, from the great aunt down to the little ones."""
    v = Wall(w, 'e', -101)
    for c in (-11, -6, 0, 6, 11):
        v.arch(c - 1, c + 1, Y + 3, 75, 1.5, 0, 0, 'air', band=None)
        v.arch(c - 1, c + 1, Y + 3, 75, 1.5, 0, 0, N + 'stained_glass_bell')
        v.arch(c - 1, c + 1, Y + 3, 75, 1.5, -1, -1, 'ochre_froglight')
        v.st(c - 1, Y + 2, 0, c + 1, STONE, 'in', 'top')
    for a in (-9, -8, -4, -3, 3, 4, 8, 9):
        v.fill(a, Y + 2, 0, a, 77, 0, PILLAR)
    v.fill(-12, Y + 2, 0, 12, Y + 2, 0, STONE.block), v.fill(-12, 77, 0, 12, 77, 0, CARVED)
    # rack
    for z in (-8, -3, 3, 8):
        w.set(-102, 77, z, f'{WOOD.stairs}[facing=east,half=top]')
        w.fill(-105, 78, z, -102, 78, z, beam('x'))
        w.line((-102.5, 80.5, z + .5), (-104.5, 78.5, z + .5), WOOD.block, .45, 'air')
    w.fill(-104, 79, -9, -104, 79, 9, beam('z')), w.fill(-104, 84, -8, -104, 84, 8, beam('z'))
    for z in (-8, 8):
        w.fill(-104, 80, z, -104, 83, z, beam('y')), w.fill(-103, 84, z, -102, 84, z, beam('x'))
    for z, r, h, y in ((-5, 1.5, 5, 72), (0, 1.5, 6, 71), (5, 1.5, 5, 72)):
        bell(w, -103.5, y, z + .5, r, h, plate=PLATE, fam=BRONZE, clapper=False)
        w.cylinder(-103.5, z + .5, y + 1, y + 1, r, TRIM), w.fill(-104, y + h + 1, z, -104, 78, z, CHAIN)
    for i, z in enumerate((-6, -3, 0, 3, 6)):
        small_bell(w, -104, 81 if i % 2 else 80, z, 83)


def small_bell(w, x, y, z, top, fam=None, plate=None):
    """Three wide, two high, on a chain that ends at `top`."""
    fam, plate = fam or BRONZE, plate or PLATE
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx or dz:
                f = ('west' if dx > 0 else 'east') if abs(dx) >= abs(dz) else ('north' if dz > 0 else 'south')
                w.set(x + dx, y, z + dz, f'{fam.stairs}[facing={f}]')
    w.set(x, y, z, plate), w.set(x, y + 1, z, plate)
    if top > y + 1:
        w.fill(x, y + 2, z, x, top, z, CHAIN)


# -- yards and gates ------------------------------------------------------------------------------------------------------------------
def off(w, path):
    """fn(X, Z) -> blocks beyond the edge of a yard walkway, 0 and less on it."""
    return lambda X, Z: w.path_field(path, X + .5, Z + .5)[0] - 6


def terrace(w, path, box, T, keep):
    """Everything beside the walkway becomes a retaining wall with a ledge at T(X, Z), open sky above it. The old plane of
    the wall goes on as invisible barrier, so nobody jumps up there."""
    x0, z0, x1, z1 = box
    D0 = off(w, path)
    D = lambda X, Z: np.where(keep(X, Z), -9, D0(X, Z))              # rooms behind the yard stay as they are
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (Y_ < T(X, Z)), RET)
    F = lambda X, Z: w.path_field(path, X + .5, Z + .5)[1]
    A = lambda X, Z: w.path_field(path, X + .5, Z + .5)[2]
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (D(X, Z) <= 1.5) & (Y_ >= F(X, Z) + 1.6) & (Y_ < T(X, Z) - 1) & (T(X, Z) - F(X, Z) > 6.5), BRICK)
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (D(X, Z) <= 1.2) & (A(X, Z) % 6 < 1.3) & (Y_ < T(X, Z) - 1), PILLAR)
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (D(X, Z) <= 1.5) & (Y_ >= F(X, Z) + 4.5) & (((Y_ == 73) | (Y_ == 78) | (Y_ == 69)) & (T(X, Z) - F(X, Z) > 6.5)) & (Y_ < T(X, Z) - 1), CARVED)
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (D(X, Z) <= 1) & (T(X, Z) - F(X, Z) <= 6.5) & (Y_ == T(X, Z) - 2) & (A(X, Z) % 6 < 1.3), By(lambda x, y, z: (A(x, z) % 12 < 6).astype(int), [CARVED, N + 'lamp_lens']))
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (D(X, Z) <= 1) & (A(X, Z) % 6 < 1.3) & ((Y_ == 73) | (Y_ == 78) | (Y_ == 69)) & (Y_ >= F(X, Z) + 3) & (Y_ < T(X, Z) - 1), N + 'lamp_lens')
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 1) & (Y_ == T(X, Z) - 1), LEDGE)
    w.put((x0, 57, z0, x1, 143, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (Y_ >= T(X, Z)), 'air')
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (D(X, Z) <= 1) & (Y_ == T(X, Z) - 1), N + 'cathedral_stone')
    w.put((x0, 57, z0, x1, 90, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (D(X, Z) <= 1) & (Y_ == T(X, Z)), STONE.slab)


def fence_off(w, path, box):
    """Last step of a yard: barrier over the edge of the ledge."""
    x0, z0, x1, z1 = box
    D = off(w, path)
    w.put((x0, 60, z0, x1, 92, z1), lambda X, Y_, Z: (D(X, Z) > 0) & (D(X, Z) <= 1), 'barrier', 'air')


def lamp_post(w, x, y0, z, top):
    """Pier in the retaining wall that carries a lamp: y0 floor, top = level of the ledge."""
    w.fill(x, y0, z, x, top, z, PILLAR)
    w.set(x, top + 1, z, CARVED)
    w.set(x, top + 2, z, STONE.wall)
    w.prop(x, top + 3, z, 'lantern')


def bottle(w, cx, cz, y0, y1, r0, r1, mat=BRICK, bands=(5, 11, 16)):
    """Bottle kiln: belly, shoulders, neck."""
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        q = min(1, max(0, (t - .18) / .55))
        r = r1 + (r0 - r1) * .5 * (1 + math.cos(math.pi * q))
        w.cylinder(cx, cz, y, y, r, TAR.block if (y - y0) in bands else mat, 1.35)
    w.cylinder(cx, cz, y1, y1, r1 + .9, STONE.block, 1.5)
    w.cylinder(cx, cz, y1 + 1, y1 + 1, r1 + .9, STONE.slab, 1.2)


def frame_wall(v, a0, a1, y0, y1, plaster=IVORY, step=3, d=0, mid=None):
    """Timber frame with plaster fields."""
    v.fill(a0, y0, d, a1, y1, d, plaster)
    for a in list(range(a0, a1 + 1, step)) + [a1]:
        v.fill(a, y0, d, a, y1, d, beam('y'))
    for y in (y0, y1) + ((mid,) if mid else ()):
        v.fill(a0, y, d, a1, y, d, beam(v.ax))


def pane(v, a0, a1, y0, y1, glass=N + 'stained_glass_moon', d=0, sill=True):
    """Lit window flush with a thin wall."""
    v.fill(a0, y0, d, a1, y1, d, glass)
    v.fill(a0, y0, d - 1, a1, y1, d - 1, 'shroomlight')
    if sill:
        v.st(a0, y0 - 1, d + 1, a1, WOOD, 'in', 'top')


def diver(w, x, y, z, s):
    """Bronze diver, 5 wide and 8 high, looks east. s = side (+1 south, -1 north) on which the raised hammer is."""
    B = BTILES
    for dz in (-1, 1):
        w.set(x, y, z + dz, TAR.block)
        w.set(x + 1, y, z + dz, f'{TAR.stairs}[facing=west]')
        w.set(x, y + 1, z + dz, B)
    w.fill(x, y + 2, z - 1, x, y + 4, z + 1, B)
    w.fill(x, y + 2, z - 1, x, y + 2, z + 1, TAR.block)
    w.fill(x - 1, y + 3, z - 1, x - 1, y + 4, z + 1, PLATE_OLD)                # air bottles
    w.set(x + 1, y + 4, z, f'{BRONZE.stairs}[facing=west]')
    # head with a porthole
    w.fill(x - 1, y + 5, z - 1, x, y + 6, z + 1, PLATE)
    w.fill(x - 1, y + 7, z, x, y + 7, z, BRONZE.slab)
    w.set(x, y + 5, z - 1, f'{BRONZE.stairs}[facing=south]'), w.set(x, y + 5, z + 1, f'{BRONZE.stairs}[facing=north]')
    w.prop(x + 1, y + 6, z, N + 'porthole', facing='east')
    # arms: one down, one up with the hammer
    w.set(x, y + 4, z - 2 * s, B), w.set(x, y + 3, z - 2 * s, B), w.set(x, y + 2, z - 2 * s, f'{TAR.slab}[type=top]')
    w.set(x, y + 4, z + 2 * s, B), w.set(x, y + 5, z + 2 * s, B)
    w.set(x, y + 6, z + 2 * s, TAR.block)
    w.set(x, y + 7, z + 2 * s, beam('y'))
    w.fill(x, y + 8, z + 2 * s, x, y + 8, z + 3 * s, 'polished_deepslate')


def tower(w, path, z0, z1, base, mid, top, roof, win, seed, plaster=None):
    """Gate tower, x -106..-100. base..mid stone (only where nobody walks), mid..top brick shaft, bell loft above top."""
    D = off(w, path)
    x0, x1 = -106, -100
    w.put((x0, 57, z0, x1, mid - 1, z1), lambda X, Y_, Z: (D(X, Z) > 0) | (X > -103), RET)
    w.fill(x0, mid, z0, x1, top + 6, z1, BRICK)
    v, b = Wall(w, 'w', x1), Wall(w, 'e', x0)
    n, s = Wall(w, 's', z0), Wall(w, 'n', z1)       # outer faces that look north and south
    for q in (v, b):
        y0 = base + 2 if q is v else mid + 1
        q.fill(z0, base if q is v else mid, 0, z1, y0 - 1, 0, STONE.block)
        for a in (z0, z1):
            q.fill(a, y0, 0, a, top - 1, 0, PILLAR)
        q.clear(z0 + 1, y0, 0, z1 - 1, top - 2, 0)                  # sunk panel
        q.fill(z0 + 1, y0, -1, z1 - 1, top - 2, -1, BRICK)
        q.st(z0 + 1, top - 2, 0, z1 - 1, STONE, 'in', 'top')
        for y in range(y0 + 7, top - 5, 8):
            q.fill(z0 + 1, y, 0, z1 - 1, y, 0, STONE.block)
        q.fill(z0, top - 1, 0, z1, top - 1, 0, CARVED)
        for y in win:
            if y > y0 + 1:
                q.fill(z0 + 2, y, -1, z1 - 2, y + 2, -1, N + 'stained_glass_bell'), q.fill(z0 + 2, y, -2, z1 - 2, y + 2, -2, 'shroomlight')
                q.st(z0 + 2, y - 1, 0, z1 - 2, STONE, 'in', 'top')
    for q in (n, s):
        q.fill(x0, top - 1, 0, x1, top - 1, 0, CARVED)
        q.fill(x0, mid, 0, x1, mid, 0, STONE.block)
        q.st(x0, top - 1, 1, x1, STONE, 'in', 'top')
    # bell loft: timber cage with a small bell and a lamp
    w.fill(x0, top, z0 - 1, x1, top, z1 + 1, WOOD.block)
    w.fill(x0, top + 1, z0 - 1, x1, top + 6, z1 + 1, 'air')
    for x in (x0, -103, x1):
        for z in (z0 - 1, z1 + 1):
            w.fill(x, top + 1, z, x, top + 5, z, beam('y'))
    for x in (x0, x1):
        for z in ((z0 + z1) // 2, (z0 + z1) // 2 + 1):
            w.fill(x, top + 1, z, x, top + 5, z, beam('y'))
    for x in (x0, x1):
        w.fill(x, top + 1, z0, x, top + 1, z1, plaster or IVORY)
        w.fill(x, top + 5, z0, x, top + 5, z1, beam('z'))
    for z in (z0 - 1, z1 + 1):
        w.fill(x0, top + 1, z, x1, top + 1, z, plaster or IVORY)
        w.fill(x0, top + 5, z, x1, top + 5, z, beam('x'))
    cx, cz = -103, (z0 + z1 + 1) / 2
    bell(w, cx + .5, top + 1, cz, 1.6, 4, clapper=False)
    w.fill(x0 + 1, top + 5, z0, x1 - 1, top + 5, z1, WOOD.block)
    w.set(x0 + 1, top + 4, z0, 'shroomlight'), w.set(x1 - 1, top + 4, z1, 'shroomlight'), w.set(x1 - 1, top + 4, z0, 'shroomlight')
    y = w.hip(x0, z0 - 1, x1, z1 + 1, top + 6, roof, over=1, steep=2)
    w.fill(cx, y - 2, math.floor(cz), cx, y, math.floor(cz), PLATE)
    w.fill(cx, y + 1, math.floor(cz), cx, y + 3, math.floor(cz), 'lightning_rod')


BOX_N, BOX_S = (-124, -54, -101, -31), (-124, 31, -101, 57)


def yard_north(w, rng):
    """The cinder yard: casting house on the left, the cracked Grandmother bell in the corner, coal store, divers on the gate."""
    w.ramp(YN, 12, YARD, base=57, clear=34)

    def T(X, Z):
        return np.where((X > -108) & (Z > -43), 82, np.where((X > -113) & (Z < -43), 79, np.where(Z < -37, 76, 73)))
    w.fill(-124, 57, -60, -107, 78, -55, BRICK)
    w.fill(-124, 76, -60, -114, 143, -55, 'air')
    terrace(w, YN, BOX_N, T, lambda X, Z: (X <= -122) & (Z >= -47))
    w.fill(-124, 76, -54, -114, 76, -54, STONE.block), w.fill(-124, 77, -54, -114, 77, -54, STONE.slab)       # low wall to the sea
    for x in (-124, -119, -114):
        w.fill(x, 76, -54, x, 78, -54, PILLAR)
    casting_front(w)
    grandmother(w)
    coal_store(w)
    gate_north(w)
    for x, y0, z, t in ((-118, 68, -32, 73), (-116, 71, -39, 76), (-112, 72, -46, 76), (-107, 74, -49, 79)):
        lamp_post(w, x, y0, z, t)
    ledge_props(w)
    fence_off(w, YN, BOX_N)


def casting_front(w):
    v = Wall(w, 'w', -121)
    a0, a1 = -46, -31
    v.fill(a0, 73, 0, a1, 77, 0, DARK), v.fill(a0, 78, 0, a1, 82, 0, BRICK)
    # three tall lancets full of ember light
    for a in (-44, -40, -36):
        v.arch(a, a + 2, 76, 80, 1.5, 0, 0, 'iron_bars', band=None)
        v.arch(a, a + 2, 76, 80, 1.5, -1, -1, By(lambda x, y, z: np.clip((y - 76 + noise.white(x, y, z, 4) * 1.4) // 2.4, 0, 1), ['shroomlight', 'ochre_froglight']), band=None)
        v.arch(a, a + 2, 76, 80, 1.5, 1, 1, 'keep', band=STONE.block)
        v.st(a - 1, 75, 1, a + 3, STONE, 'in', 'top')
    for a in (-46, -32):
        v.fill(a, 73, 1, a + 1, 81, 1, STONE.block), v.fill(a, 75, 1, a + 1, 79, 1, PILLAR), v.fill(a, 82, 1, a + 1, 82, 1, CARVED)
    v.cornice(a0, a1, 83, top=False)
    v.fill(a0, 83, 0, a1, 83, 0, STONE.block)
    frame_wall(v, a0, a1, 84, 86, step=3)
    w.hip(-140, -47, -121, -30, 87, TILE, over=1, fill=None)
    w.cylinder(-130.5, -38, 86, 97, 5.0, 'air')
    bottle(w, -130.5, -38, 88, 109, 6.0, 2.3)


def grandmother(w):
    """She was cast too big, cracked on the first stroke and never rang. The night watchman moved in."""
    cx, cz, y = -117.5, -49.5, 78
    for z in (-53, -50, -47):
        w.fill(-122, 76, z, -114, 76, z, beam('x'))
    for x in (-121, -115):
        w.fill(x, 77, -54, x, 77, -46, beam('z'))
    bell(w, cx, y, cz, 3.7, 10, plate=PLATE_OLD, fam=PATINA, clapper=False)
    w.cylinder(cx, cz, y + 2, y + 2, 3.6, VTRIM, 1.05)
    w.cylinder(cx, cz, y, y, 3.0, WOOD.block)
    # the crack looks at the yard; light and a home behind it
    ang = lambda X, Z: np.degrees(np.arctan2(Z + .5 - cz, X + .5 - cx))
    w.put((-118, y + 1, -50, -112, y + 7, -44), lambda X, Y_, Z: (np.abs(ang(X, Z) - 45 - 7 * np.sin(Y_ * 1.9)) < 15 - (Y_ - y) * 1.2) & (np.hypot(X + .5 - cx, Z + .5 - cz) > 2.2), 'air')
    w.put((-118, y, -50, -112, y, -44), lambda X, Y_, Z: (np.abs(ang(X, Z) - 45) < 14) & (np.hypot(X + .5 - cx, Z + .5 - cz) > 3), WOOD.slab)
    w.fill(-119, y + 1, -51, -119, y + 3, -51, 'shroomlight')
    w.prop(-118, y + 1, -49, N + 'gramophone', facing='south')
    w.prop(-120, y + 1, -49, N + 'chair_mussels', facing='east')
    w.prop(-118, y + 7, -50, 'lantern', hanging='true')
    # gantry
    for z in (-54, -45):
        w.fill(-118, 76, z, -118, 91, z, beam('y'))
        w.set(-118, 89, z + (1 if z < -50 else -1), f'{WOOD.stairs}[facing={"north" if z < -50 else "south"},half=top]')
    w.fill(-118, 92, -56, -118, 92, -43, beam('z'))
    w.fill(-118, 91, -51, -118, 91, -48, BRONZE.block)
    w.fill(-118, 89, -50, -118, 90, -50, CHAIN)
    w.set(-118, 91, -43, CHAIN), w.prop(-118, 90, -43, 'lantern', hanging='true')
    w.fill(-124, 76, -46, -122, 76, -46, DARK_ID)


def coal_store(w):
    """Narrow gabled store between the corner and the gate; a hoist beam, a cart of bells never collected."""
    x0, x1, z1 = -113, -107, -53
    w.fill(x0, 66, -60, x1, 86, z1, BRICK)
    v = Wall(w, 'n', z1)
    v.fill(x0, 79, 0, x1, 80, 0, DARK)
    v.arch(-112, -108, 79, 81, 2, -3, 0, 'air', band=STONE.block)
    v.fill(-112, 79, -4, -108, 84, -4, WOOD.block)
    v.fill(-112, 81, -3, -108, 81, -3, WOOD.slab), v.set(-110, 83, -3, 'shroomlight')
    v.fill(-112, 79, -3, -108, 79, -3, 'coal_block'), v.fill(-112, 79, -2, -111, 79, -2, 'coal_block')
    v.prop(-108, 80, -3, N + 'crate_bells'), v.prop(-111, 82, -3, N + 'crate_bells'), v.prop(-109, 82, -3, N + 'cask_salt')
    v.prop(-109, 79, -1, N + 'barrel_lying')
    v.fill(x0, 85, 0, x1, 85, 0, STONE.block)
    v.cornice(x0, x1, 85, top=False)
    frame_wall(v, x0, x1, 86, 88, step=2)
    w.gable(x0, -60, x1, z1, 88, PLUM, axis='z', over=1, gable_wall=IVORY)
    pane(v, -111, -109, 87, 89, N + 'stained_glass_wave')
    w.fill(-110, 91, -56, -110, 91, -49, beam('z'))
    w.fill(-110, 88, -49, -110, 90, -49, CHAIN)
    w.set(-110, 87, -49, N + 'crate_bells[facing=south]')
    w.fill(-113, 79, -58, -113, 94, -57, BRICK), w.fill(-113, 95, -58, -113, 95, -57, TAR.block)


def gate_north(w):
    f, zc = FALO, -45
    w.put((-106, 66, -52, -102, 82, -38), None, RET, BRICK)
    tower(w, YN, -58, -53, SHELF, 82, 90, PATINA, (72, 79, 85), 1)
    tower(w, YN, -37, -32, FALO, 82, 90, PATINA, (85,), 2)
    D = off(w, YN)
    w.put((-104, 66, -52, -100, f + 10, -50), lambda X, Y_, Z: (D(X, Z) > 0) | (Y_ > f + 6) | (X > -103), RET)
    w.put((-104, 66, -40, -100, f + 10, -38), lambda X, Y_, Z: (D(X, Z) > 0) | (Y_ > f + 6) | (X > -103), RET)
    w.fill(-101, f - 1, -49, -100, f - 1, -41, BRONZE.block)
    w.clear(-101, f, -49, -100, f + 6, -41)
    gate_frame(w, f, zc)
    # the bridge with the bell and the two bronze divers who strike the hour
    w.fill(-104, f + 9, -52, -100, f + 10, -38, STONE.block)
    w.fill(-100, f + 9, -52, -100, f + 9, -38, CARVED)
    w.fill(-104, f + 9, -52, -104, f + 9, -38, CARVED)
    y = f + 11
    for x in (-104, -100):
        w.fill(x, y, -49, x, y, -41, STONE.slab)
    bell(w, -102.5, y + 1, -44.5, 1.5, 5), w.cylinder(-102.5, -44.5, y + 2, y + 2, 1.5, TRIM)
    w.fill(-103, y + 6, -45, -103, y + 7, -45, CHAIN)
    for x in (-103,):
        w.arch_rib(x, -48, x, -42, y + 3, 'x', PATINA.block, 'round', 5, 1.2)
        for z in (-48, -42):
            w.fill(x, y, z, x, y + 3, z, PILLAR)
    w.set(-103, y + 9, -45, PATINA.block)
    diver(w, -101, y, -51, 1)
    diver(w, -101, y, -39, -1)


def gate_frame(w, f, zc):
    """Portal round the 9 x 7 opening, both faces."""
    w.fill(-102, f + 7, zc - 5, -100, f + 8, zc + 5, BRONZE.block)
    for x, face in ((-100, 'e'), (-102, 'w')):
        w.fill(x, f + 7, zc - 5, x, f + 7, zc + 5, TRIM)
        for z in (zc - 5, zc + 5):
            w.fill(x, f, z, x, f + 6, z, PILLAR), w.set(x, f + 7, z, CARVED), w.set(x, f, z, CARVED), w.set(x, f + 5, z, TRIM)
    for z in (zc - 4, zc - 2, zc, zc + 2, zc + 4):
        w.set(-100, f + 8, z, N + 'bronze_grate')
    for z in (zc - 7, zc + 7):                       # two tall lamps in the shoulders: home is where these burn
        w.set(-100, f + 1, z, CARVED), w.fill(-100, f + 2, z, -100, f + 5, z, N + 'lamp_lens'), w.set(-100, f + 6, z, CARVED)
        w.set(-100, f + 4, z, TRIM)


def yard_south(w, rng):
    """The cooling yard: a tank with a round window, the wheel it used to drive, the bottle kiln, a clock that shows the tide."""
    w.ramp(YS, 12, YARD, base=56, clear=34)

    def T(X, Z):
        return np.where((X > -108) & (Z < 42), 66, np.where((X > -111) & (Z >= 42), 63, np.where(Z < 37, 69, 66)))
    w.fill(-124, 57, 55, -100, 62, 60, BRICK), w.fill(-124, 63, 44, -100, 143, 60, 'air')
    terrace(w, YS, BOX_S, T, lambda X, Z: (X <= -122) & (Z <= 43))
    w.fill(-124, 65, 57, -112, 66, 57, STONE.block), w.fill(-124, 67, 57, -112, 67, 57, STONE.slab)
    tank_front(w)
    kiln(w)
    crooked_house(w)
    gate_south(w)
    for x, y0, z, t in ((-118, 63, 32, 69), (-117, 61, 39, 66), (-113, 60, 44, 66), (-108, 59, 47, 63)):
        lamp_post(w, x, y0, z, t)
    fence_off(w, YS, BOX_S)


def tank_front(w):
    v = Wall(w, 'w', -121)
    a0, a1 = 31, 43
    v.fill(a0, 66, 0, a1, 72, 0, DARK), v.fill(a0, 73, 0, a1, 80, 0, BRICK)
    w.cylinder(34, 74, -121, -120, 3.6, BRONZE.block, axis='x')
    w.cylinder(34, 74, -121, -120, 2.6, 'air', axis='x')
    w.cylinder(34, 74, -121, -121, 2.6, N + 'wave_glass', axis='x')
    w.cylinder(34, 74, -120, -120, 3.6, TRIM, 1.05, axis='x')
    for a in (30, 38, 43):
        v.fill(a, 69 if a < 37 else 66, 1, a, 79, 1, PILLAR), v.set(a, 80, 1, CARVED)
    v.fill(a0, 81, 0, a1, 81, 0, STONE.block)
    v.cornice(a0, a1, 81, top=False)
    frame_wall(v, a0, a1, 82, 84, plaster=TEAL, step=3)
    w.hip(-138, 30, -121, 43, 85, TILE, over=1)
    # the wheel
    zc, yc = 42.5, 71.5
    w.cylinder(zc, yc, -119, -118, 5.6, WOOD.block, 1.05, axis='x')
    w.cylinder(zc, yc, -119, -118, 3.4, TAR.block, 1.0, axis='x')
    for k in range(6):
        a = math.radians(15 + 60 * k)
        w.line((-118.5, yc, zc), (-118.5, yc + 5.2 * math.sin(a), zc + 5.2 * math.cos(a)), beam('y'), .5, where='air')
        for q in (0, 30):
            a = math.radians(15 + 60 * k + q)
            y, z = math.floor(yc + 6.4 * math.sin(a)), math.floor(zc + 6.4 * math.cos(a))
            if y >= 66:
                w.fill(-119, y, z, -118, y, z, WOOD.block)
    w.fill(-121, 71, 42, -117, 71, 42, beam('x')), w.cylinder(zc, yc, -118, -118, 1.2, BTILES, axis='x')
    # flume from the tank
    w.fill(-120, 79, 39, -118, 79, 42, WOOD.block), w.fill(-121, 80, 39, -118, 80, 39, WOOD.slab), w.fill(-118, 80, 39, -118, 80, 42, WOOD.slab)
    w.fill(-120, 80, 40, -119, 80, 42, N + 'wave_mid'), w.fill(-119, 77, 43, -119, 80, 43, N + 'wave_lace')


def kiln(w):
    cx, cz = -116.5, 51.5
    w.cylinder(cx, cz, 66, 66, 6.8, STONE.block), w.cylinder(cx, cz, 67, 67, 6.8, STONE.slab, 1.0)
    bottle(w, cx, cz, 67, 98, 5.7, 2.2)
    w.cylinder(cx, cz, 66, 68, 5.6, DARK, 1.3)
    for a, face, b in ((-10, 'east', (-112, 67, 51, -110, 69, 52)), (-90, 'north', (-117, 67, 45, -116, 69, 47)), (-50, None, (-114, 67, 47, -112, 69, 48))):
        x0, y0, z0, x1, y1, z1 = b
        w.fill(x0, y0, z0, x1, y1, z1, 'air')
    w.cylinder(cx, cz, 67, 70, 3.6, 'shroomlight', 1.0)
    w.cylinder(cx, cz, 67, 67, 4.4, 'magma_block', 1.0)
    for x, z in ((-112, 51), (-112, 52), (-117, 47), (-116, 47), (-113, 47), (-113, 48)):
        w.fill(x, 67, z, x, 68, z, 'iron_bars')


def crooked_house(w):
    """The mould makers' house leans on the kiln: every storey went its own way."""
    v = Wall(w, 's', 50)
    x0, x1 = -111, -106
    w.fill(x0, 62, 50, x1, 68, 57, BRICK)
    v.fill(x0, 63, 0, x1, 64, 0, DARK)
    v.arch(-110, -108, 63, 65, 1.5, -3, 0, 'air', band=STONE.block)
    v.fill(-110, 63, -4, -108, 68, -4, 'shroomlight'), v.fill(-110, 63, -3, -108, 67, -3, N + 'stained_glass_bell')
    w.fill(x0 - 1, 69, 49, x1, 73, 57, IVORY)
    v1 = Wall(w, 's', 49)
    frame_wall(v1, x0 - 1, x1, 69, 73, step=3)
    v1.st(x0 - 1, 68, 0, x1, WOOD, 'in', 'top')
    pane(v1, -111, -110, 70, 72), pane(v1, -108, -107, 70, 72)
    w.fill(x0, 74, 48, x1 + 1, 78, 57, TEAL)
    v2 = Wall(w, 's', 48)
    frame_wall(v2, x0, x1 + 1, 74, 78, plaster=TEAL, step=3)
    v2.st(x0, 73, 0, x1 + 1, WOOD, 'in', 'top')
    pane(v2, -110, -109, 75, 77), pane(v2, -107, -106, 75, 77)
    w.gable(x0, 48, x1 + 1, 57, 79, PLUM, axis='z', over=1, gable_wall=IVORY)


def gate_south(w):
    f, zc = KANAL, 43
    w.put((-106, 57, 36, -102, 65, 50), None, RET, BRICK)
    tower(w, YS, 30, 35, KANAL, 66, 80, PATINA, (68, 74), 3)
    tower(w, YS, 51, 56, KANAL, 66, 86, PATINA, (62, 68, 75, 80), 4)
    D = off(w, YS)
    for a, b in ((36, 38), (48, 50)):
        w.put((-106, 57, a, -100, 65, b), lambda X, Y_, Z: (D(X, Z) > 0) | (X > -103), RET)
    w.fill(-101, f - 1, 39, -100, f - 1, 47, BRONZE.block)
    w.clear(-101, f, 39, -100, f + 6, 47)
    # gatehouse across the passage
    w.fill(-106, 66, 36, -100, 78, 50, BRICK)
    w.fill(-106, 66, 36, -100, 66, 50, STONE.block)
    w.fill(-105, 65, 39, -101, 65, 47, 'air')
    for x in (-105, -103):
        w.fill(x, 65, 36, x, 65, 50, beam('z'))
    for z in (40, 43, 46):
        w.set(-104, 66, z, N + 'lamp_lens')
    gate_frame(w, f, zc)
    w.fill(-102, 65, 38, -100, 66, 48, BRONZE.block)
    v, b = Wall(w, 'w', -100), Wall(w, 'e', -106)
    for q in (v, b):
        q.fill(36, 67, 0, 50, 67, 0, CARVED)
        q.fill(36, 78, 0, 50, 78, 0, STONE.block)
        for a in (36, 50):
            q.fill(a, 68, 0, a, 77, 0, PILLAR)
        q.clear(37, 69, 0, 49, 77, 0), q.fill(37, 69, -1, 49, 77, -1, BRICK)
    w.cylinder(43.5, 73, -101, -100, 4.6, STONE.block, axis='x')
    w.cylinder(43.5, 73, -100, -100, 3.6, N + 'plaster_ivory', axis='x')
    w.cylinder(43.5, 73, -100, -100, 3.6, N + 'plaster_teal', axis='x', where=lambda X, Y_, Z: Y_ < 72)
    w.fill(-100, 70, 43, -100, 73, 43, TAR.block), w.set(-100, 73, 43, PLATE), w.set(-100, 73, 44, TAR.block)
    for y, z in ((76, 43), (69, 43), (73, 40), (73, 47)):
        w.set(-100, y, z, PLATE)
    for a in (38, 48):
        v.fill(a, 71, -1, a, 74, -1, N + 'stained_glass_bell'), v.fill(a, 71, -2, a, 74, -2, 'shroomlight')
    # the works of the clock, seen from the yard
    b.fill(38, 69, -2, 48, 77, -2, 'shroomlight'), b.fill(38, 69, -1, 48, 77, -1, TAR.block)
    w.cylinder(43.5, 73, -105, -105, 4.2, N + 'stained_glass_moon', axis='x')
    w.cylinder(42, 73.5, -106, -106, 3.3, PLATE_OLD, 1.1, axis='x')
    w.cylinder(47, 71.5, -106, -106, 2.0, PLATE, 1.0, axis='x')
    w.fill(-106, 73, 39, -106, 73, 44, PLATE_OLD), w.fill(-106, 71, 41, -106, 76, 41, PLATE_OLD)
    w.gable(-106, 36, -100, 50, 79, PATINA, axis='z', over=0, gable_wall=IVORY)


def jambs(w):
    """Quoins of the two portals and the floor that turns from hall slabs to paving bit by bit."""
    for s in (-1, 1):
        for x in (-119, -105):
            for k in range(27, 31):
                w.fill(x, Y, s * k, x, 79, s * k, BRICK if k in (28, 29) else PILLAR, 'solid')
                w.fill(x, 72, s * k, x, 72, s * k, N + 'lamp_lens' if k == 29 else CARVED, 'solid'), w.fill(x, Y, s * k, x, Y, s * k, DARK_ID, 'solid')
        z0, z1 = (-37, -26) if s < 0 else (26, 37)
        w.recolor((-120, 57, z0, -103, 75, z1), {N + 'paving': N + 'cathedral_bricks', N + 'cobbles': N + 'cathedral_bricks', N + 'paving_slab': N + 'cathedral_slab'},
                  where=lambda X, Y_, Z: noise.fbm(X, 0, Z, 2.5, 2, 550) * .6 + noise.white(X, 0, Z, 551) * .4 > (np.abs(Z) - 25) / 3.2)


def street_braces(w):
    """Beams that keep the leaning walls of the yards apart. Lanterns on them lead the way."""
    for x0, x1, y, z in ((-120, -106, 82, -36), (-120, -107, 76, 35)):
        w.fill(x0, y, z, x1, y, z, beam('x'))
        w.set(x0, y - 1, z, f'{WOOD.stairs}[facing=west,half=top]'), w.set(x1, y - 1, z, f'{WOOD.stairs}[facing=east,half=top]')
        for x in (x0 + 4, x0 + 10):
            w.set(x, y - 1, z, CHAIN), w.prop(x, y - 2, z, 'lantern', hanging='true')
        w.fill(x0 + 7, y + 1, z, x0 + 7, y + 1, z, TAR.slab)


# props on the ledges: x, y, z, west, east, facing. Both columns block the same cells, only the owners differ.
LEDGE_PROPS = [
    (-119, 73, -35, 'crate', 'bathtub', 'east'), (-119, 73, -33, 'barrel', 'table_overturned', 'east'), (-120, 73, -34, 'crate_bells', 'suitcases', 'east'),
    (-119, 76, -38, 'cask_salt', 'cask_salt', 'east'), (-119, 76, -41, 'pot_plant', 'chair_mussels', 'east'), (-119, 76, -43, 'pot_plant', 'crate_cat', 'east'),
    (-114, 76, -46, 'capstan', 'gull_post', 'south'), (-113, 76, -48, 'pot_plant', 'gramophone', 'south'), (-123, 76, -52, 'crate', 'barrel_lying', 'south'),
    (-112, 79, -51, 'town_bench', 'lobster_pot', 'south'), (-108, 79, -51, 'crate_bells', 'cafe_table', 'south'), (-107, 79, -51, 'crate_fish', 'gramophone', 'south'),
    (-119, 69, 32, 'crate', 'sewing_machine', 'east'), (-120, 69, 35, 'barrel', 'barrel_lying', 'east'), (-119, 69, 35, 'pot_plant', 'crate_cat', 'east'),
    (-114, 66, 46, 'crate_bells', 'suitcases', 'north'), (-121, 66, 46, 'barrel', 'pew_broken', 'north'), (-120, 66, 45, 'crate', 'table_overturned', 'north'),
    (-110, 63, 48, 'crate_bells', 'market_stall', 'north'), (-107, 63, 48, 'pot_plant', 'chair_mussels', 'north')]


def ledge_props(w):
    for x, y, z, a, b, f in LEDGE_PROPS:
        w.prop(x, y, z, N + a, facing=f)


def copings(w):
    """Tiled caps on the thick outer walls, so that nothing ends in a flat brick top."""
    for s in (-1, 1):
        a, b = ('south', 'north') if s < 0 else ('north', 'south')
        for x0, x1 in ((-140, -124),):
            w.fill(x0, 88, s * 30, x1, 88, s * 30, f'{TILE.stairs}[facing={a}]'), w.fill(x0, 88, s * 27, x1, 88, s * 27, f'{TILE.stairs}[facing={b}]')
            w.fill(x0, 88, s * 29, x1, 88, s * 28, TILE.block), w.fill(x0, 89, s * 29, x1, 89, s * 28, TILE.slab)
            for x in range(x0 + 2, x1, 5):
                w.fill(x, 89, s * 29, x, 90, s * 28, STONE.block), w.fill(x, 91, s * 29, x, 91, s * 28, STONE.slab)
        w.fill(-140, 88, s * 26, -137, 88, s * 14, TILE.block, 'air'), w.fill(-139, 89, s * 26, -138, 89, s * 14, TILE.slab, 'air')


def soft_light(w):
    """Invisible light where people gather; the lamps you see are not strong enough for rooms of this size."""
    for x, y, z, l in ((-132, 74, -6, 15), (-132, 74, 0, 15), (-132, 74, 6, 15), (-113, 71, -31, 12), (-112, 74, -38, 12), (-106, 78, -45, 12), (-113, 67, 31, 12), (-112, 65, 38, 12), (-106, 62, 44, 12),
                       (-131, 70, -17, 12), (-131, 70, 17, 12), (-115, 72, -14, 11), (-115, 72, 15, 11), (-104, 70, -13, 10), (-104, 70, 13, 10)):
        w.fill(x, y, z, x, y, z, f'light[level={l}]', 'air')


def slung_bell(w):
    """North yard: the jib of the casting house holds a new bell over the road. Customs never came for it."""
    z = -40
    w.fill(-120, 88, z, -110, 88, z, beam('x')), w.fill(-120, 89, z, -111, 89, z, TAR.slab)
    w.line((-119.5, 84.5, z + .5), (-115.5, 87.5, z + .5), WOOD.block, .5, 'air')
    w.fill(-120, 83, z, -120, 87, z, beam('y'))
    bell(w, -111.5, 79, z + .5, 1.5, 5, clapper=False)
    w.cylinder(-111.5, z + .5, 80, 80, 1.5, TRIM)
    w.fill(-112, 85, z, -112, 87, z, CHAIN)
    w.fill(-111, 85, z, -111, 87, z, CHAIN), w.set(-111, 84, z, BRONZE.slab)


def slung_boat(w):
    """South yard: somebody's boat in slings, keel out of the water for 80 years."""
    zc = 40
    for x in range(-116, -107):
        t = (x + 112) / 4.6
        half = 1 if abs(t) < .75 else 0
        up = 1 if abs(t) > .8 else 0
        w.fill(x, 70 + up, zc, x, 70 + up, zc, HULL.block)
        for s, f in ((-1, 'south'), (1, 'north')):
            if half:
                w.set(x, 70 + up, zc + s, f'{HULL.stairs}[facing={f},half=top]')
                w.set(x, 71 + up, zc + 2 * s, N + 'hull_trim'), w.set(x, 72 + up, zc + 2 * s, f'{N}timber_slab')
                w.fill(x, 71 + up, zc - 1, x, 71 + up, zc + 1, WOOD.block)
            else:
                w.set(x, 71 + up, zc + s, f'{HULL.stairs}[facing={f},half=top]')
                w.set(x, 71 + up, zc, HULL.block)
    w.set(-117, 72, zc, HULL.block), w.set(-117, 73, zc, N + 'hull_slab'), w.set(-107, 72, zc, HULL.block), w.set(-107, 73, zc, N + 'hull_slab')
    for x in (-115, -109):
        for z in (zc - 2, zc + 2):
            w.fill(x, 73, z, x, 78, z, CHAIN)
        w.fill(x, 79, zc - 3, x, 79, zc + 3, beam('z'))
    w.fill(-120, 80, zc - 3, -107, 80, zc - 3, beam('x')), w.fill(-120, 80, zc + 3, -107, 80, zc + 3, beam('x'))
    w.prop(-114, 72, zc, N + 'crate', facing='east')


def hall_backs(w):
    """The long walls of the hall as the yards see them: buttresses, cornice, a stepped gable with a bell over the arch."""
    for v, t, s in ((Wall(w, 's', -30), 73, 'n'), (Wall(w, 'n', 30), 69, 's')):
        for a in (-124, -120, -103):
            v.fill(a, t, 1, a + 1, 82, 1, STONE.block), v.fill(a, t + 2, 1, a + 1, 80, 1, PILLAR)
            v.st(a, 83, 1, a + 1, STONE, 'in')
        v.fill(-124, 84, 0, -100, 84, 0, CARVED)
        v.st(-124, 85, 1, -100, STONE, 'in', 'top')
        v.fill(-117, 84, -1, -107, 88, 0, BRICK), v.fill(-116, 89, -1, -108, 90, 0, BRICK), v.fill(-114, 91, -1, -110, 92, 0, BRICK)
        for a0, a1, y in ((-117, -107, 88), (-116, -108, 90), (-114, -110, 92)):
            v.fill(a0, y + 1, -1, a1, y + 1, 0, STONE.slab, 'air')
        for y, a0, a1 in ((85, -114, -110), (86, -114, -110), (87, -113, -111), (88, -113, -111), (89, -113, -111), (90, -112, -112)):
            v.fill(a0, y, 1, a1, y, 1, PLATE)
        v.fill(-114, 86, 1, -110, 86, 1, TRIM)
        v.lamp(-116, 81, 1), v.lamp(-108, 81, 1)


def build(w, rng):
    masses(w)
    casting_pit(w)
    forgotten_sea(w)
    hall_walls(w, rng)
    yard_north(w, rng)
    yard_south(w, rng)
    portals(w)
    hall_backs(w)
    jambs(w)
    ledge_props(w)
    street_braces(w)
    slung_bell(w)
    slung_boat(w)
    copings(w)
    hall_floor(w)
    pillars(w)
    carillon(w)
    nave_roof(w, rng)
    crown(w)
    hoist(w)
    west_gable(w)
    east_gable(w)
    canteen(w, rng)
    furnaces(w)
    soft_light(w)


# -- the two characters ----------------------------------------------------------------------------------------------------------------
class Side:
    """Writes in west coordinates onto either half. Only blocks without collision, or swaps that block the same."""

    def __init__(self, w, east):
        self.w, self.e = w, east

    def _x(self, x):
        return -1 - x if self.e else x

    def _s(self, b):
        if not self.e or not isinstance(b, str) or '[' not in b:
            return b
        n, p, given = db.parse(b)
        m = db.mirror_props(n, {k: p[k] for k in given})
        return n + '[' + ','.join(f'{k}={v}' for k, v in m.items()) + ']'

    def put(self, box, mask, b, where=None):
        x0, y0, z0, x1, y1, z1 = box
        fn = mask if (mask is None or not self.e) else (lambda X, Y_, Z: mask(-1 - X, Y_, Z))
        self.w.put((self._x(x0), y0, z0, self._x(x1), y1, z1), fn, self._s(b), where)

    def fill(self, x0, y0, z0, x1, y1, z1, b, where=None):
        self.put((x0, y0, z0, x1, y1, z1), None, b, where)

    def set(self, x, y, z, b, where=None):
        self.put((x, y, z, x, y, z), None, b, where)

    def prop(self, x, y, z, name, facing=None, force=False, **kw):
        if self.e and facing in ('east', 'west'):
            facing = OPP[facing]
        if force or self.w.get(self._x(x), y, z) == 'minecraft:air':
            self.w.prop(self._x(x), y, z, name, facing=facing, **kw)

    def props(self, *q):
        for x, y, z, n, f in q:
            self.prop(x, y, z, N + n, facing=f)

    def recolor(self, box, table, **kw):
        x0, y0, z0, x1, y1, z1 = box
        wh = kw.pop('where', None)
        if wh is not None and self.e:
            kw['where'] = lambda X, Y_, Z: wh(-1 - X, Y_, Z)
        elif wh is not None:
            kw['where'] = wh
        self.w.recolor((self._x(x0), y0, z0, self._x(x1), y1, z1), table, **kw)


def decorate(w, rng):
    tidy(Side(w, False))
    mess(Side(w, True))


def edges(q, path, table, seed, density):
    """Small things in the gutters of the yards, on whole blocks right at the wall. Nothing here has a collision box."""
    D = off(q.w, path)
    full = q.w.pal.occludes()
    n = 0
    for z in range(min(p[1] for p in path).__floor__() - 7, max(p[1] for p in path).__ceil__() + 7):
        for x in range(-120, -102):
            d = float(D(np.array([[x]]), np.array([[z]]))[0, 0])
            if not -1.6 < d <= 0 or abs(z) < 28 or x > -104 or float(noise.white(x, 0, z, seed)) > density:
                continue
            X = q._x(x)
            for y in range(56, 78):
                if q.w.get(X, y, z) == 'minecraft:air' and q.w.get(X, y + 1, z) == 'minecraft:air':
                    if full[q.w.a[y - 1 - Y0, z - Z0, X - X0]]:
                        q.prop(x, y, z, N + table[n % len(table)], facing=('east', 'south', 'west', 'north')[n % 4])
                        n += 1
                    break


def wall_things(q, path, table, seed, step, up):
    """Things on the retaining walls at head height and above: `step` blocks apart along the road."""
    full, last, n = q.w.pal.occludes(), {}, 0
    D = off(q.w, path)
    solid = lambda x, y, z: bool(full[q.w.a[y - Y0, z - Z0, q._x(x) - X0]])
    zs = range(28, 49) if path is YS else range(-28, -50, -1)
    for z in zs:
        for x in range(-119, -104):
            d = float(D(np.array([[x]]), np.array([[z]]))[0, 0])
            if not -1.5 < d <= 0:
                continue
            side = x < -111
            for dx, dz, f in ((-1, 0, 'east'), (1, 0, 'west'), (0, 1 if z > 0 else -1, 'north' if z > 0 else 'south')):
                y = next((k for k in range(80, 55, -1) if solid(x, k - 1, z)), None)
                if y is None or not solid(x + dx, y + up, z + dz) or not solid(x + dx, y + up + 1, z + dz):
                    continue
                if (side, f) in last and abs(x - last[side, f][0]) + abs(z - last[side, f][1]) < step:
                    continue
                if q.w.get(q._x(x), y + up, z) != 'minecraft:air' or q.w.get(q._x(x + dx), y + up, z + dz) == N + 'lamp_lens':
                    continue
                q.prop(x, y + up, z, N + table[n % len(table)], facing=f)
                last[side, f] = (x, z)
                n += 1
                break
    return n


def tidy(q):
    """West: everything has its hook. Ropes coiled, boots in a row, lamps polished, flowers watered."""
    q.props((-136, 71, -5, 'rope_coil', 'east'), (-136, 71, 5, 'rope_coil', 'east'))
    # canteen: a roster, a clean cloth, two candles
    q.props((-127, 72, -3, 'rope_coil', 'east'))
    # yards: coiled ropes along the ledges, a votive ship on every beam
    q.props((-113, 81, -36, 'votive_ship', 'south'), (-113, 75, 35, 'votive_ship', 'north'), (-120, 76, -37, 'rope_coil', 'east'), (-120, 76, -45, 'rope_coil', 'east'), (-111, 79, -51, 'rope_coil', 'south'),
            (-109, 79, -51, 'candle_cluster', 'south'), (-120, 69, 31, 'rope_coil', 'east'), (-119, 69, 34, 'rope_coil', 'east'), (-113, 66, 45, 'rope_coil', 'north'), (-109, 63, 48, 'rope_coil', 'north'))
    for z in (-20, -14, 14, 20):                     # one life ring to a post, all hung at the same height
        q.prop(-135, 69, z, N + 'life_ring', facing='east')
    for z in (-24, -16, 16, 24):
        q.prop(-136, 70 if abs(z) == 24 else 78, z, N + 'candle_cluster', facing='east')
    edges(q, YN, ['rope_coil', 'sea_grass', 'rope_coil'], 31, .16), edges(q, YS, ['rope_coil', 'sea_grass'], 32, .16)
    wall_things(q, YN, ['life_ring', 'porthole'], 0, 9, 2), wall_things(q, YS, ['porthole', 'life_ring', 'deck_barometer'], 0, 9, 2)
    # the boat: mast down, sail rolled, flowers on the thwart
    q.props((-111, 72, 40, 'rope_coil', 'east'), (-112, 72, 41, 'sea_grass', 'east'), (-112, 72, 39, 'sea_grass', 'east'), (-109, 72, 40, 'candle_cluster', 'east'))
    # casting house: bottles in line on the sill
    for x in (-133, -130, -127):
        q.prop(x, 67, -29, N + 'candle_cluster', facing='south')


def mess(q):
    """East: the same foundry, run by people who sing. Laundry, cards, a tub with a view, a roof patched with whatever drifted by."""
    for x, y, z, a, b, f in LEDGE_PROPS:
        q.prop(x, y, z, N + b, facing=f, force=True)
    # laundry under the beams and between the posts of the canteen
    for x in (-118, -117, -115, -114, -112, -111, -109):
        q.prop(x, 81, -36, N + 'sail_torn', facing='south'), q.prop(x, 75, 35, N + 'sail_torn', facing='north')
    q.props((-113, 75, 35, 'umbrella', 'north'), (-113, 81, -36, 'umbrella', 'south'))
    # roofs: plum patches in teal, teal in plum; walls: rose and teal over ivory
    n = lambda X, Y_, Z: noise.fbm(X, Y_, Z, 5, 2, 560)
    q.recolor((-146, 84, -62, -100, 125, 62), {N + 'roof_teal': N + 'roof_plum'}, where=lambda X, Y_, Z: n(X, Y_, Z) > .60)
    q.recolor((-146, 57, -62, -100, 100, 62), {N + 'plaster_ivory': N + 'plaster_rose', N + 'plaster_ivory_peeled': N + 'plaster_rose_peeled'}, where=lambda X, Y_, Z: (np.abs(Z) > 28) | ((np.abs(Z) < 12) & (X < -126)) | (noise.fbm(X, 0, Z, 8, 1, 565) > .55))
    q.recolor((-146, 79, -28, -100, 100, 28), {N + 'plaster_ivory': N + 'plaster_teal', N + 'plaster_ivory_peeled': N + 'plaster_teal_peeled'}, where=lambda X, Y_, Z: noise.fbm(X, 0, Z, 8, 1, 565) < .42)
    q.recolor((-146, 76, -62, -100, 110, 62), {N + 'verdigris_plate': N + 'bronze_plate', N + 'verdigris_tiles': N + 'bronze_tiles'}, where=lambda X, Y_, Z: (n(X, Y_, Z) > .62) & (np.abs(Z) > 29))
    # someone painted the yards, a different someone every spring
    q.w.put((q._x(-126), 57, -62, q._x(-100), 90, 62), lambda X, Y_, Z: (np.abs(Z) > 26) & (noise.fbm(X, Y_ * .6, Z, 7, 2, 562) > .50), Mix({N + 'plaster_rose': 4, N + 'plaster_rose_peeled': 2, BRICK: 1}, 2.5, 563), BRICK)
    q.w.put((q._x(-126), 57, -62, q._x(-100), 90, 62), lambda X, Y_, Z: (np.abs(Z) > 26) & (noise.fbm(X, Y_ * .6, Z, 7, 2, 562) < .40), Mix({N + 'plaster_teal': 4, N + 'plaster_teal_peeled': 2, BRICK: 1}, 2.5, 564), BRICK)
    # washing day, every day
    for x in range(-116, -106):
        q.prop(x, 78, -33, N + 'sail_torn', facing='south')
        if x > -114:
            q.prop(x, 83, -43, N + 'sail_torn', facing='north')
        q.prop(x, 71, 31, N + 'sail_torn', facing='north')
    for z in (-12, 13):                              # and right through the hall
        for x in range(-122, -107):
            q.prop(x, 72, z, N + 'sail_torn', facing='south' if z < 0 else 'north')
    for z, n in ((-20, 'umbrella'), (-14, 'starfish_wall'), (14, 'life_ring'), (20, 'porthole')):
        q.prop(-135, 69, z, N + n, facing='east')
    for z in range(-8, 9):                           # one more under the carillon
        q.prop(-106, 74, z, N + 'sail_torn', facing='east') if abs(z) > 1 else None
    # hopscotch on the way to work, a plank floor where the old one fell in
    for i, (x, z) in enumerate(((-117, 14), (-116, 14), (-115, 13), (-115, 15), (-114, 14), (-113, 13), (-113, 15), (-112, 14))):
        q.set(x, Y - 1, z, N + 'mosaic_plain')
    q.put((-134, Y - 1, -26, -124, Y - 1, -20), lambda X, Y_, Z: noise.fbm(X, 0, Z, 4, 2, 566) > .5, N + 'timber_planks', N + 'cathedral_*')
    # awnings over every window that would hold one
    for x in range(-112, -106):
        q.prop(x, 82, -52, N + 'awning', facing='south')
    for x in (-111, -110, -108, -107):
        q.prop(x, 73, 48, N + 'awning', facing='north'), q.prop(x + 1, 78, 47, N + 'awning', facing='north')
    # the boat is a bathtub now: foam, candles, a towel over the side
    for x in range(-114, -109):
        for z in (39, 40, 41):
            q.set(x, 72, z, 'white_carpet' if (x + z) % 3 else 'light_gray_carpet', 'air')
    q.props((-109, 72, 40, 'candle_cluster', 'east'), (-112, 73, 42, 'sail_torn', 'north'), (-111, 71, 43, 'sail_torn', 'north'), (-113, 69, 40, 'kelp_tall', 'east'))
    # moss and mussels where nobody scrubs
    q.w.put((q._x(-146), 57, -62, q._x(-100), 80, 62), lambda X, Y_, Z: noise.fbm(X, Y_, Z, 3, 3, 561) > .74, N + 'sea_moss', [N + 'cathedral_bricks', N + 'crypt_stone'])
    edges(q, YN, ['kelp_tuft', 'shells_scatter', 'message_bottles', 'umbrella', 'mussel_clump', 'driftwood'], 33, .30)
    wall_things(q, YN, ['starfish_wall', 'life_ring', 'porthole', 'hymn_board', 'starfish_wall'], 0, 6, 2), wall_things(q, YS, ['starfish_wall', 'porthole', 'starfish_wall', 'life_ring'], 0, 6, 2)
    edges(q, YS, ['kelp_tall', 'tide_puddle', 'mussel_clump', 'sea_stars', 'rope_coil', 'kelp_tuft'], 34, .34)
    # floor: puddles, shells, a lost umbrella, never on the minion tracks
    q.props((-135, 71, -8, 'umbrella', 'east'), (-136, 71, 5, 'message_bottles', 'east'), (-136, 71, -4, 'kelp_tuft', 'east'), (-136, 71, 3, 'sea_stars', 'east'), (-129, 71, 7, 'glass_shards', 'west'),
            (-120, 76, -37, 'kelp_tall', 'east'), (-120, 76, -45, 'kelp_tuft', 'east'), (-111, 79, -51, 'message_bottles', 'south'), (-109, 79, -51, 'candle_cluster', 'south'), (-120, 73, -32, 'rope_coil', 'east'),
            (-120, 69, 31, 'umbrella', 'east'), (-119, 69, 34, 'message_bottles', 'east'), (-113, 66, 45, 'gull_nest', 'north'), (-109, 63, 48, 'sea_stars', 'north'), (-113, 76, -46, 'gull_nest', 'south'))
    for x in (-133, -130, -127):
        q.prop(x, 67, -29, N + ('candle_cluster' if x == -130 else 'message_bottles'), facing='south')
