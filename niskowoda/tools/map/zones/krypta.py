"""KRYPTA: the crypt under the market. The sea has left the town for one match, but down here it only withdrew into the
vaults and hangs there, glowing. Hall of the sleeping bells, tombs of the bell makers' guild, the long moray in the wall,
the library of drowned books, the votive ships of the north stair."""
import math
import numpy as np
from nkmap import noise, Mix, Grad, By, Fam, World
from nkmap.layout import *
from nkmap.palette import P
from nkmap.states import db

NAME = 'krypta'
BOUNDS = [(-84, 40, -36, -1, 63, 30), (-54, 44, -53, -21, 75, -36), (-73, 47, 28, -67, 63, 31)]
ORDER = 20
BIOME = 'krypta'
HALL = (-22, -22, -1, 14)       # x0 z0 x1 z1
Y = KRYPTA                      # 48, feet
SP = 53                         # spring line of the hall vaults
N = 'niskowoda:'
RIGHT = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
VEC = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}


# == materials =======================================================================================================
def _wall(x, y, z):
    """0 crypt stone, 1 paler bricks higher up, 2 mussels at the wet foot, 3 plankton veins."""
    y = np.asarray(y)
    n = noise.fbm(x, y * 1.1, z, 7, 2, 410)
    out = np.where((n > .60) & (y > 51), 1, 0)
    out = np.where((y <= 49) & (noise.fbm(x, y, z, 4, 2, 411) > .70), 2, out)
    v = noise.ridge(x, y * .8, z, 15, 412)
    return np.where((v > .972) & (noise.white(x, y, z, 413) < .8), 3, out)


WALL = By(_wall, [N + 'crypt_stone', N + 'cathedral_bricks', N + 'mussel_bed', N + 'crypt_plankton'])
PLAIN = Mix({N + 'crypt_stone': 5, N + 'cathedral_bricks': 1.2}, 6, 414)
STAR = N + 'crypt_plankton'


def _sky(x, y, z):
    """The vault webs: a milky way of plankton runs from the south-west corner over the pond to the north-east."""
    x, y, z = (np.asarray(q, float) for q in (x, y, z))
    s = z + .55 * (np.abs(x + .5) - 11) + 6 * (noise.fbm(x, 0, z, 13, 2, 420) - .5)
    band = np.exp(-(s / 4.2) ** 2)
    p = .035 + .42 * band * (noise.fbm(x, 0, z, 4, 2, 421) > .42)
    return np.where(noise.white(x, y, z, 422) < p, 1, np.where(noise.fbm(x, y, z, 6, 2, 423) > .66, 2, 0))


SKY = By(_sky, [N + 'crypt_stone', STAR, N + 'black_silt'])
RIB, RIBS, RIBT = N + 'cathedral_stone', N + 'cathedral_slab[type=top]', N + 'cathedral_stairs'
FLOOR = Fam(N + 'crypt_tiles', N + 'crypt_slab', N + 'crypt_stairs', N + 'cathedral_wall', sub=N + 'crypt_stone')


# == tools ===========================================================================================================
def prof(d, hw, rise):
    """Pointed arch, 0 outside."""
    return np.maximum(0, World.arch_profile(np.minimum(np.abs(d), hw - 1e-6), hw, 'pointed', rise))


def half(h):
    return np.floor(np.asarray(h) * 2 + .5) / 2


def ceiling(w, x0, z0, H, M, ytop, mats, y0=Y, mask=None, clear=True):
    """H[z, x] height of the opening (half blocks), M[z, x] index into mats [(block, top slab), ...]."""
    nz, nx = H.shape
    H = half(H)
    K = np.ones(H.shape, bool) if mask is None else mask
    g = lambda A, X, Z: A[(Z - z0)[0, :, 0][:, None], (X - x0)[0, 0, :][None]][None]
    box = (x0, y0, z0, x0 + nx - 1, ytop, z0 + nz - 1)
    if clear:
        w.put(box, lambda X, Y_, Z: g(K, X, Z) & (Y_ + .75 <= g(H, X, Z)), 'air')
    for i, (b, s) in enumerate(mats):
        w.put(box, lambda X, Y_, Z: g(K & (M == i), X, Z) & (Y_ + .25 > g(H, X, Z)), b)
        w.put(box, lambda X, Y_, Z: g(K & (M == i), X, Z) & (np.abs(Y_ + .5 - g(H, X, Z)) < .1), s)


class Wall:
    """Local frame of a wall: u runs to the right when you look at it, v goes into it (0 = first layer), y is y.
    In block names {out} {in} {right} {left} become directions, {along} and {through} axes."""

    def __init__(self, w, x, z, into):
        self.w, self.x, self.z, self.into = w, x, z, into
        self.R, self.I = VEC[RIGHT[into]], VEC[into]
        r = RIGHT[into]
        self.names = {'{in}': into, '{out}': OPP[into], '{right}': r, '{left}': OPP[r],
                      '{along}': 'x' if self.R[0] else 'z', '{through}': 'x' if self.I[0] else 'z'}

    def at(self, u, v):
        return self.x + u * self.R[0] + v * self.I[0], self.z + u * self.R[1] + v * self.I[1]

    def local(self, X, Z):
        dx, dz = X - self.x, Z - self.z
        return dx * self.R[0] + dz * self.R[1], dx * self.I[0] + dz * self.I[1]

    def b(self, s):
        if isinstance(s, str):
            for k, v in self.names.items():
                s = s.replace(k, v)
        return s

    def fill(self, u0, y0, v0, u1, y1, v1, b, where=None):
        (xa, za), (xb, zb) = self.at(u0, v0), self.at(u1, v1)
        self.w.fill(xa, y0, za, xb, y1, zb, self.b(b), where)

    def set(self, u, y, v, b):
        self.fill(u, y, v, u, y, v, b)

    def put(self, box, fn, b, where=None):
        u0, y0, v0, u1, y1, v1 = box
        (xa, za), (xb, zb) = self.at(u0, v0), self.at(u1, v1)

        def m(X, Y_, Z):
            u, v = self.local(X, Z)
            return fn(u, Y_, v)
        self.w.put((xa, y0, za, xb, y1, zb), m, self.b(b), where)

    def prop(self, u, y, v, name, face='{out}', **kw):
        x, z = self.at(u, v)
        self.w.prop(x, y, z, name, facing=self.b(face), **kw)

    def niche(self, u0, u1, y, spring, rise, depth, band=RIB, back=PLAIN, style='pointed', sill=None):
        """Arched recess; the voussoirs lie in the wall face and stand out as a paler ring."""
        c, hw = (u0 + u1 + 1) / 2, (u1 - u0 + 1) / 2
        top = int(y + spring + rise + 2)
        op = lambda u, Y_, g=0: (np.abs(u + .5 - c) <= hw + g) & (Y_ + .5 <= y + spring + g +
                                np.maximum(0, World.arch_profile((u + .5 - c) * hw / (hw + g), hw, style, rise)))
        if back:
            self.put((u0 - 1, y - 1, 0, u1 + 1, top, depth), lambda u, Y_, v: op(u, Y_, 1), back)
        if band:
            self.put((u0 - 1, y, 0, u1 + 1, top, 0), lambda u, Y_, v: op(u, Y_, 1), band)
        self.put((u0, y, 0, u1, top, depth - 1), lambda u, Y_, v: op(u, Y_), 'air')
        if sill:
            self.fill(u0, y - 1, 0, u1, y - 1, depth - 1, sill)


def candles(n, colour='', lit=True):
    return f"{colour + '_' if colour else ''}candle[candles={n},lit={'true' if lit else 'false'}]"


def bell(w, cx, y, cz, r, h, body, rim, squash=(1, 1), hollow=False):
    """Bell shape: flaring rim, waist, shoulder, crown. cx, cz continuous."""
    t = [0, .14, .3, .6, .82, 1.0]
    q = [1, .90, .76, .66, .52, .26]

    def m(X, Y_, Z):
        rr = np.interp((Y_ + .5 - y) / h, t, q) * r
        d = np.hypot((X + .5 - cx) / squash[0], (Z + .5 - cz) / squash[1])
        k = d <= rr
        return k & ~((d <= rr - 1.05) & (Y_ < y + h - 1.2)) if hollow else k
    R = r + 1
    w.put((cx - R, y, cz - R, cx + R, y + h - 1, cz + R), m, body)
    w.put((cx - R, y, cz - R, cx + R, y, cz + R), m, rim)


# == the hall ========================================================================================================
XB, ZB = [(-22, -14), (-12, -5), (-3, 2)], [(-22, -14), (-12, -5), (-3, 4), (6, 14)]      # bays
XC, ZC = (-13, -4), (-13, -4, 5)                 # the 1-block cores of the piers
CROWN = 58.5
OCULUS = (0, -3.5, 6.6)                          # the hole in the vault where the sea hangs


def _bays(lo, hi, bays, rise, spread=.5):
    """Per cell along one axis: distance to the middle of its bay, height of the round arch over it, on a pier line?, bay size."""
    c = np.arange(lo, hi + 1)
    D, A, L, S = np.zeros(len(c)), np.zeros(len(c)), np.ones(len(c), bool), np.ones(len(c))
    for a, b in bays:
        k = (c >= a) & (c <= b)
        n = b - a + 1
        D[k], L[k], S[k] = c[k] + .5 - (a + b + 1) / 2, False, n
        A[k] = np.maximum(0, World.arch_profile(D[k], n / 2 + spread, 'round', rise))
    return D, A, L, S


def hall_vault(w):
    """Round groined vaults with cross ribs, stars in the webs, and one torn hole over the pond where the sea hangs."""
    x0, z0, x1, z1 = HALL
    dx, ax, lx, nx = _bays(x0, x1, XB, CROWN - SP - .4)
    dz, az, lz, nz = _bays(z0, z1, ZB, CROWN - SP - .4)
    X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))
    f = lambda v, along: (v[None, :] if along == 'x' else v[:, None]) * np.ones(X.shape, v.dtype)
    DX, AX, LX, NX, DZ, AZ, LZ, NZ = f(dx, 'x'), f(ax, 'x'), f(lx, 'x'), f(nx, 'x'), f(dz, 'z'), f(az, 'z'), f(lz, 'z'), f(nz, 'z')
    H = SP + .5 + np.maximum(AX, AZ)
    M = np.zeros(H.shape, int)
    web = ~LX & ~LZ
    diag = web & (np.abs(np.abs(DX) / NX - np.abs(DZ) / NZ) < .5 / np.maximum(NX, NZ))
    H, M = np.where(diag, H - .5, H), np.where(diag, 1, M)
    H, M = np.where(LX | LZ, np.maximum(H - 1, SP), H), np.where(LX | LZ, 1, M)
    ox, oz, orr = OCULUS
    q = np.hypot(X + .5 - ox, Z + .5 - oz)
    ring = (q > orr) & (q <= orr + 1.35)
    H, M = np.where(ring, 57, H), np.where(ring, 2, M)
    H, M = np.where(q <= orr, 60, H), np.where(q <= orr, 3, M)
    ceiling(w, x0, z0, H, M, 62, [(SKY, N + 'crypt_slab[type=top]'), (RIB, RIBS), (N + 'verdigris_trim', N + 'verdigris_slab[type=top]'),
                                  (N + 'wave_glass', N + 'wave_glass')], y0=SP)
    disc = lambda X, Y_, Z: np.hypot(X + .5 - ox, Z + .5 - oz) <= orr
    w.put((-8, 61, -12, -1, 61, 4), disc, N + 'wave_deep')
    w.put((-8, 62, -12, -1, 62, 4), disc, By(lambda x, y, z: np.where(noise.white(x, 0, z, 432) < .16, 2, np.where(noise.white(x, 0, z, 431) < .6, 1, 0)),
                                             [N + 'wave_abyss', STAR, N + 'lamp_seafoam']))
    for a, b in XB[:2]:                                     # bosses where the ribs meet
        for c, d in ZB:
            bx0, bx1, bz0, bz1 = (a + b) // 2, -((-a - b) // 2), (c + d) // 2, -((-c - d) // 2)
            w.fill(bx0, 57, bz0, bx1, 58, bz1, N + 'cathedral_rosette')


def hall(w, rng):
    x0, z0, x1, z1 = HALL
    w.fill(x0 - 4, Y - 3, z0 - 4, x1, 62, z1 + 4, WALL)
    w.clear(x0, Y, z0, x1, SP, z1)

    # -- floor: calm slabs, a pond in the middle
    w.fill(x0, Y - 1, z0, x1, Y - 1, z1, N + 'crypt_tiles')
    hall_vault(w)

    # -- piers
    for x in XC:
        for z in ZC:
            w.fill(x - 1, Y - 3, z - 1, x + 1, Y, z + 1, N + 'cathedral_bricks')
            w.fill(x - 1, Y + 1, z - 1, x + 1, Y + 1, z + 1, N + 'cathedral_carved')
            top = 59 if (x, z) == (-4, -4) else SP - 1
            w.fill(x, Y + 2, z - 1, x, top, z + 1, N + 'cathedral_pillar')
            w.fill(x - 1, Y + 2, z, x + 1, top, z, N + 'cathedral_pillar')
            w.fill(x - 1, SP - 1, z - 1, x + 1, SP - 1, z + 1, N + 'verdigris_trim')

    # -- the pond
    pond = lambda X, Y_, Z: (X + 0.) ** 2 / 70 + (Z + 4) ** 2 / 70 <= 1
    core = lambda X, Y_, Z: (X + .5) ** 2 + (Z + 3.5) ** 2
    w.put((-9, Y - 1, -13, -1, Y - 1, 5), lambda X, Y_, Z: pond(X, Y_, Z), 'water', where='!niskowoda:cathedral_bricks')
    w.put((-9, Y - 2, -13, -1, Y - 2, 5), lambda X, Y_, Z: pond(X, Y_, Z),
          By(lambda x, y, z: np.where(noise.white(x, 0, z, 441) < np.clip(.85 - core(x, 0, z) / 90, .12, 1), 1, 0), [N + 'crypt_stone', STAR]), where='!niskowoda:cathedral_bricks')
    w.put((-11, Y - 1, -15, -1, Y - 1, 7), lambda X, Y_, Z: ~pond(X, 0, Z) & ((X + 0.) ** 2 / 98 + (Z + 4) ** 2 / 98 <= 1), N + 'cathedral_stone', where=N + 'crypt_tiles')

    # -- moray holes, 4 wide, 3 up the wall
    w.tunnel(x0 - 4, -8, x0 - 1, -5, Y + 3, 2, 'x', 'round', 2)
    w.tunnel(-13, z1 + 1, -10, z1 + 4, Y + 3, 2, 'z', 'round', 2)
    w.tunnel(-2, z0 - 4, 1, z0 - 1, Y + 3, 2, 'z', 'round', 2)

    # -- lights: candles on the feet of the piers, cold lanterns under the capitals
    for x in XC:
        for z in ZC:
            for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
                n = 1 + int(noise.white(x + a, 0, z + b, 451) * 4)
                w.set(x + a, Y + 2, z + b, candles(max(n, 2)))
                if i in (0, 3):
                    w.prop(x + a, SP - 2, z + b, 'soul_lantern', hanging='true')

    # -- the jellyfish that moved into a bell
    bell(w, 0, 54, -3.5, 3.0, 5, N + 'verdigris_plate', N + 'verdigris_trim', hollow=True)
    w.cylinder(0, -3.5, 55, 55, 2.1, N + 'lamp_medusa', where='air')
    w.fill(-1, 59, -4, -1, 60, -4, 'waxed_oxidized_copper_chain[axis=y]')


def build(w, rng):
    y = Y
    hall(w, rng)
    x0, z0, x1, z1 = HALL
    wall, floor = Fam(WALL, N + 'crypt_slab', N + 'crypt_stairs', N + 'cathedral_wall'), FLOOR
    lamp = N + 'lamp_seafoam'

    def wall_lamps(pts):
        for x, yy, z in pts:
            w.fill(x, yy, z, x, yy, z, lamp, where='solid')

    # -- west corridor and chamber (still greybox)
    w.vault(-62, -1, x0 - 1, 4, y, 4, 'x', wall.block, 'round', 2.5, thick=2, floor=floor.block)
    w.fill(-79, y - 2, -9, -61, 60, 12, wall.block)
    w.vault(-77, -7, -63, 10, y, 4, 'x', wall.block, 'round', 5, thick=1, floor=floor.block)
    w.vault(-62, -1, -61, 4, y, 4, 'x', wall.block, 'round', 2.5, thick=1, floor=floor.block)
    for z in (-4, 6):
        w.fill(-71, y, z, -69, y + 8, z + 2, wall.block)
    wall_lamps([(x, y + 2, z) for x in (-58, -46, -34) for z in (-2,)] + [(x, y + 2, 5) for x in (-52, -40, -28)])
    wall_lamps([(-78, y + 3, z) for z in (-4, 2, 8)] + [(-62, y + 3, z) for z in (-5, 7)] + [(x, y + 3, z) for x in (-74, -66) for z in (-8, 11)])

    # -- south entrance: from the canal wall (y 58) down 10 over 20 blocks
    a, b = CRYPT_S
    c = (a + b + 1) / 2
    for z in range(30, 9, -1):
        f = y + max(0, (z - 9.5)) / 2
        w.fill(a - 1, int(f) - 2, z, b + 1, min(62, int(f + .5) + 6), z, wall.block)
    w.ramp([(c, 31, 58), (c, 11, y), (c, 9, y)], 5, floor, base=y - 2, clear=6)
    wall_lamps([(x, int(y + max(0, (z - 9.5)) / 2) + 3, z) for x in (a - 1, b + 1) for z in (26, 20, 14)])
    w.fill(a, 63, 29, b, 63, 30, P['rynek.floor'].block)
    w.fill(a, KANAL, 30, b, KANAL + 4, 30, 'air')

    # -- north entrance: door in the shelf, down inside the breakwater, then under the market
    p, q = CRYPT_N
    lvl = [(-49.5, -52.9, 68), (-49.5, -48, 68), (-46, -48, 68), (-24.5, -48, 57.2), (-23.5, -44, 56.2), (-23.5, -28, 48), (-23.5, -24, 48)]
    w.fill(-53, 44, -51, -20, 74, -45, wall.block, where='solid')
    w.fill(-27, 45, -52, -20, 63, -23, wall.block, where='solid')
    w.ramp(lvl, 5, floor, base=None, thick=2, clear=6)
    w.clear(p, SHELF, -53, q, SHELF + 4, -46)
    w.fill(p, SHELF - 1, -53, q, SHELF - 1, -46, floor.block)
    w.clear(-26, y, -25, -22, y + 4, -21)
    w.fill(-26, y - 1, -25, -22, y - 1, -23, floor.block)
    wall_lamps([(-26, 58 - i, z) for i, z in ((0, -44), (2, -40), (4, -36), (6, -32), (7, -28), (7, -25))] + [(-21, 58 - i, z) for i, z in ((1, -42), (3, -38), (5, -34), (7, -30))] + [(x, yy, -45) for x, yy in ((-44, 70), (-36, 66), (-29, 62))] + [(x, yy, -52) for x, yy in ((-41, 69), (-33, 65), (-26, 60))])

    w.clear(-21, y, 9, -17, 62, 13)                    # the sinkhole of the cathedral comes down here
