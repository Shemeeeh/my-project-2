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
    """0 cathedral bricks, 1 crypt stone at the wet foot and in blotches, 2 mussels, 3 plankton veins."""
    y = np.asarray(y)
    wet = (y - 47) / 5 + 1.5 * (noise.fbm(x, y, z, 7, 2, 410) - .5)
    out = np.where(wet < .55, 1, 0)
    out = np.where((wet < .32) & (noise.fbm(x, y, z, 4, 2, 411) > .58), 2, out)
    v = noise.ridge(x, y * .8, z, 15, 412)
    return np.where((v > .968) & (noise.white(x, y, z, 413) < .85), 3, out)


WALL = By(_wall, [N + 'cathedral_bricks', N + 'crypt_stone', N + 'mussel_bed', N + 'crypt_plankton'])
PLAIN = Mix({N + 'crypt_stone': 5, N + 'cathedral_bricks': 1.2}, 6, 414)
STAR = N + 'crypt_plankton'
BONE, TRIM, STONE, BRICK = N + 'dead_coral_bone', N + 'verdigris_trim', N + 'cathedral_stone', N + 'cathedral_bricks'
CARVED, ROSE, PILLAR = N + 'cathedral_carved', N + 'cathedral_rosette', N + 'cathedral_pillar'
LAMP, MEDUSA, LENS = N + 'lamp_seafoam', N + 'lamp_medusa', N + 'lamp_lens'
ROD, CHAIN = 'end_rod[facing=down]', 'waxed_oxidized_copper_chain[axis=y]'


def _sky(x, y, z):
    """The painted vault: fish scales in night teal; a milky way of plankton crosses the hall from south-west to north-east."""
    x, y, z = (np.asarray(q, float) for q in (x, y, z))
    s = z + .55 * (np.abs(x + .5) - 11) + 6 * (noise.fbm(x, 0, z, 13, 2, 420) - .5)
    band = np.exp(-(s / 4.2) ** 2)
    return np.where(noise.white(x, y, z, 422) < .03 + .38 * band * (noise.fbm(x, 0, z, 4, 2, 421) > .42), 1, 0)


SKY = By(_sky, [N + 'roof_teal', STAR])
RIB, RIBS, RIBT = STONE, N + 'cathedral_slab[type=top]', N + 'cathedral_stairs'
FLOOR = Fam(N + 'crypt_tiles', N + 'crypt_slab', N + 'crypt_stairs', N + 'cathedral_wall', sub=N + 'crypt_stone')


# == tools ===========================================================================================================
def prof(d, hw, rise):
    """Pointed arch, 0 outside."""
    return np.maximum(0, World.arch_profile(np.minimum(np.abs(d), hw - 1e-6), hw, 'pointed', rise))


def rnd(*a):
    """One number 0..1 for a place: rnd(x, y, z, seed)."""
    return float(noise.white(np.array([a[0]]), np.array([a[1]]), np.array([a[2]]), a[3])[0])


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
        elif isinstance(s, dict):
            s = {self.b(k): v for k, v in s.items()}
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


# == things in walls =================================================================================================
def thing(W, u, y, v, what, face='{out}'):
    """One object: a prop of ours, or 'c3' = three lit candles, 'lamp' = hanging lantern."""
    if what[0] == 'c' and what[1:].isdigit():
        W.set(u, y, v, candles(int(what[1:])))
    elif what == 'lamp':
        W.set(u, y, v, 'lantern[hanging=true]')
    elif what[0] == '!':
        W.set(u, y, v, what[1:])
    else:
        W.prop(u, y, v, N + what, face)


def tomb(W, c, y, hw, things=(), depth=3, spring=1.8, rise=2.2, band=STONE, light=LAMP, front=CARVED, back=PLAIN):
    """Arched tomb in a wall: a chest in the wall plane (2 high, nobody climbs it), the lid as a stage for what the dead
    one loved. things: (du, dy, v, name[, facing])."""
    u0, u1 = c - hw, c + hw
    s = y + 2
    W.niche(u0, u1, s, spring, rise, depth, band, back)
    W.fill(u0 - 1, y, 0, u1 + 1, y, 0, BRICK)
    W.fill(u0, y + 1, 0, u1, y + 1, 0, front)
    W.fill(u0, y + 1, 1, u1, y + 1, depth - 1, STONE)
    for u in (u0 - 1, u1 + 1):
        W.set(u, y + 1, 0, ROSE)
    top = int(math.floor(s + spring + rise + .5))
    W.set(c, top, 0, ROSE)
    if light:
        W.set(c, top, 1, light)
    for t in things:
        thing(W, c + t[0], s + t[1], t[2], *t[3:])


def aquarium(W, u0, u1, y, spring, rise, depth=5, band=TRIM, seed=0, things=()):
    """A window into the sea that did not leave: glass in front, a lit garden behind it."""
    W.niche(u0, u1, y, spring, rise, depth, band, Mix({N + 'sea_moss': 1, N + 'verdigris_plate': 1.2, STAR: 1}, 3, 460 + seed))
    W.fill(u0, y, 1, u1, y + int(spring + rise) + 1, 1, N + 'wave_glass', where='air')
    W.fill(u0, y - 1, 2, u1, y - 1, depth - 1, N + 'sea_sand')
    top = y + spring + rise
    for u in range(u0, u1 + 1):
        r = rnd(u, 1, seed, 461)
        W.set(u, y - 1, 2 + int(r * (depth - 2)), LAMP)
        W.set(u, int(top - 1), depth, LAMP if (u - u0) % 3 == 1 else 'keep')
        for v in range(2, depth):
            q = rnd(u, v, seed, 462)
            if q < .30:
                W.fill(u, y, v, u, y + int(rnd(u, v, seed, 463) * (spring + 1)), v, N + 'kelp_tall', where='air')
            elif q < .62:
                W.prop(u, y, v, N + ('coral_antler', 'anemone', 'coral_fan', 'sea_grass', 'tube_sponge')[int(q * 1000) % 5], '{out}')
    for t in things:
        thing(W, *t)


def moray_hole(W, u0, u1, y):
    """4 wide, 4 high, always free: the game lets the moray out here. Lips of bone, teeth of mussels, a glow far inside."""
    W.put((u0 - 2, y - 2, 0, u1 + 2, y + 6, 0), lambda u, Y_, v: (((u + .5 - (u0 + u1 + 1) / 2) / 3.4) ** 2 + ((Y_ + .5 - y - 1.9) / 3.3) ** 2 <= 1) & (Y_ >= y - 1), BONE)
    W.fill(u0 - 1, y - 1, 1, u1 + 1, y + 4, 3, By(lambda a, b, c: (noise.white(a, b, c, 471) < .35) + 2 * (noise.white(a, b, c, 472) < .12), [N + 'crypt_stone', N + 'mussel_bed', STAR, STAR]))
    W.niche(u0, u1, y, 2, 2, 4, None, None, 'round')
    for u in (u0 - 1, u1 + 1):
        W.set(u, y + 1, 2, MEDUSA)
    W.fill(u0, y, 4, u1, y + 3, 4, {STAR: 2, N + 'black_silt': 1})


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
    """Round groined vaults, ribs of whale bone, a painted night in the webs, and one torn hole over the pond where the sea hangs."""
    x0, z0, x1, z1 = HALL
    dx, ax, lx, nx = _bays(x0, x1, XB, CROWN - SP - .4)
    dz, az, lz, nz = _bays(z0, z1, ZB, CROWN - SP - .4)
    X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))
    f = lambda v, along: (v[None, :] if along == 'x' else v[:, None]) * np.ones(X.shape, v.dtype)
    DX, AX, LX, NX, DZ, AZ, LZ, NZ = f(dx, 'x'), f(ax, 'x'), f(lx, 'x'), f(nx, 'x'), f(dz, 'z'), f(az, 'z'), f(lz, 'z'), f(nz, 'z')
    H = SP + .5 + np.maximum(AX, AZ)
    M = np.zeros(H.shape, int)
    web = ~LX & ~LZ
    n = np.maximum(NX, NZ)
    q = (np.abs(DX) / NX - np.abs(DZ) / NZ) * n
    diag = web & (q > -.35) & (q < 1.05)                    # two cells wide: the groin reads as one line
    wallrib = (X == x0) | (Z == z0) | (Z == z1)
    rib = diag | LX | LZ | wallrib
    H, M = np.where(rib, np.maximum(np.floor(H - .5), SP), H), np.where(rib, 1, M)
    ox, oz, orr = OCULUS
    q = np.hypot(X + .5 - ox, Z + .5 - oz)
    ring = (q > orr) & (q <= orr + 1.35)
    H, M = np.where(ring, 57, H), np.where(ring, 2, M)
    H, M = np.where(q <= orr, 60, H), np.where(q <= orr, 3, M)
    ceiling(w, x0, z0, H, M, 62, [(SKY, N + 'roof_teal_slab[type=top]'), (BONE, BONE), (TRIM, N + 'verdigris_slab[type=top]'),
                                  (N + 'wave_glass', N + 'wave_glass')], y0=SP)
    disc = lambda X, Y_, Z: np.hypot(X + .5 - ox, Z + .5 - oz) <= orr
    w.put((-8, 61, -12, -1, 61, 4), disc, By(lambda x, y, z: (noise.fbm(x, 0, z, 5, 2, 433) > .55).astype(int), [N + 'wave_pale', N + 'wave_mid']))
    w.put((-8, 62, -12, -1, 62, 4), disc, By(lambda x, y, z: np.where(noise.white(x, 0, z, 432) < .4, 1, 0), [STAR, LAMP]))
    for a, b in XB[:2]:                                     # bosses where the ribs meet
        for c, d in ZB:
            bx0, bx1, bz0, bz1 = (a + b) // 2, -((-a - b) // 2), (c + d) // 2, -((-c - d) // 2)
            w.fill(bx0, 57, bz0, bx1, 58, bz1, ROSE)
    # stars: single lights that hang from the painted night
    reg = w.region(x0, SP, z0, x1, 62, z1)
    solid = w.block_lut('full')[reg]
    for iz in range(solid.shape[1]):
        for ix in range(solid.shape[2]):
            if M[iz, ix] == 0 and rnd(ix + x0, 7, iz + z0, 424) < .085:
                k = int(np.argmax(solid[:, iz, ix]))
                if k >= 2 and reg[k - 1, iz, ix] == 0:
                    w.set(ix + x0, SP + k - 1, iz + z0, ROD)


def chandelier(w, x0, z0, x1, z1, y, top, lamp='lantern[hanging=true]', kind=0):
    """Wheel of bronze with candles, a lantern under the hub. x0..x1, z0..z1 is the hub (1 or 2 wide each way)."""
    w.fill(x0, y + 1, z0, x1, top, z1, CHAIN, where='air')
    w.fill(x0 - 2, y + 1, z0 - 2, x1 + 2, y + 1, z1 + 2, 'keep')
    ring = lambda X, Y_, Z: np.maximum(np.maximum(x0 - X, X - x1), np.maximum(z0 - Z, Z - z1)) <= 1
    w.put((x0 - 1, y + 1, z0 - 1, x1 + 1, y + 1, z1 + 1), ring, N + 'bronze_slab[type=bottom]', where='air')
    w.fill(x0, y + 1, z0, x1, y + 1, z1, N + 'bronze_trim')
    for x in (x0 - 1, x1 + 1):
        for z in (z0 - 1, z1 + 1):
            w.set(x, y + 1, z, N + 'bronze_trim')
            w.set(x, y + 2, z, candles(2 + int(rnd(x, y, z, 455) * 3)))
    w.fill(x0, y, z0, x1, y, z1, lamp)


def hall_floor(w):
    x0, z0, x1, z1 = HALL
    w.fill(x0, Y - 1, z0, x1, Y - 1, z1, N + 'crypt_tiles')
    for x in XC:
        w.fill(x, Y - 1, z0, x, Y - 1, z1, STONE)
    for z in ZC:
        w.fill(x0, Y - 1, z, x1, Y - 1, z, STONE)


POND = lambda X, Y_, Z: (X + 0.) ** 2 / 70 + (Z + 4) ** 2 / 70 <= 1


def pond(w):
    core = lambda X, Z: np.hypot(X + .5, Z + 3.5)
    w.put((-9, Y - 1, -13, -1, Y - 1, 5), POND, 'water', where='!niskowoda:cathedral_bricks')
    w.put((-9, Y - 2, -13, -1, Y - 2, 5), POND, By(lambda x, y, z: np.where(noise.white(x, 0, z, 441) < np.clip(.42 - core(x, z) / 40, .1, 1), 2,
          (noise.fbm(x, 0, z, 4, 2, 442) > .47).astype(int)), [N + 'verdigris_tiles', STAR, MEDUSA]), where='!niskowoda:cathedral_bricks')
    r = lambda X, Z: (X + 0.) ** 2 + (Z + 4) ** 2
    w.put((-11, Y - 1, -15, -1, Y - 1, 7), lambda X, Y_, Z: ~POND(X, 0, Z) & (r(X, Z) <= 94), N + 'mosaic_currents', where='!niskowoda:cathedral_bricks')
    w.put((-12, Y - 1, -16, -1, Y - 1, 8), lambda X, Y_, Z: (r(X, Z) > 94) & (r(X, Z) <= 116), TRIM, where='!niskowoda:cathedral_bricks')


def rivulet(w, pts, r=.5):
    """What is left of the sea finds its way to the pond: glass flush with the floor, light under it."""
    w.curve([(x, Y - .5, z) for x, z in pts], N + 'wave_glass', r, where=[N + 'crypt_tiles', STONE, N + 'crypt_stone', BRICK])
    x0, z0, x1, z1 = HALL
    box = (-80, Y - 2, -30, -1, Y - 2, 15)
    top = w.block_lut(N + 'wave_glass')[w.region(-80, Y - 1, -30, -1, Y - 1, 15)][0]
    w.put(box, lambda X, Y_, Z: top[Z + 30, X + 80][...], By(lambda x, y, z: (noise.white(x, 0, z, 445) < .22).astype(int), [STAR, MEDUSA]))


def hall(w, rng):
    x0, z0, x1, z1 = HALL
    w.fill(x0 - 6, Y - 3, z0 - 6, x1, 62, z1 + 11, WALL)
    w.clear(x0, Y, z0, x1, SP, z1)
    hall_floor(w)
    hall_vault(w)

    # -- piers
    for x in XC:
        for z in ZC:
            w.fill(x - 1, Y - 3, z - 1, x + 1, Y, z + 1, BRICK)
            w.fill(x - 1, Y + 1, z - 1, x + 1, Y + 1, z + 1, CARVED)
            top = 59 if (x, z) == (-4, -4) else SP - 1
            w.fill(x, Y + 2, z - 1, x, top, z + 1, PILLAR)
            w.fill(x - 1, Y + 2, z, x + 1, top, z, PILLAR)
            w.fill(x - 1, SP - 1, z - 1, x + 1, SP - 1, z + 1, TRIM)
            if (x, z) != (-4, -4):                              # the capital opens like a flower
                for i in (-1, 0, 1):
                    for (px, pz), fc in (((x + i, z - 2), 'south'), ((x + i, z + 2), 'north'), ((x - 2, z + i), 'east'), ((x + 2, z + i), 'west')):
                        w.set(px, SP, pz, N + f'verdigris_stairs[facing={fc},half=top]')
                w.fill(x - 1, SP, z - 1, x + 1, SP, z + 1, STONE)
    pond(w)

    # -- west wall: aquarium, votive niche, moray, pilasters, founder's tomb
    W = Wall(w, x0 - 1, 0, 'west')                          # looking west: right is north, so u = -z
    aquarium(W, 15, 19, Y + 2, 2.6, 2.6, seed=1)
    moray_hole(W, 5, 8, Y + 3)
    tomb(W, 12, Y, 1, [(0, 0, 1, 'votive_stand'), (-1, 0, 0, 'c4'), (1, 0, 0, 'c2')], depth=2)
    tomb(W, -10, Y, 2, [(0, 0, 1, 'saint_fish'), (-2, 0, 0, 'c3'), (2, 0, 0, 'c4'), (-1, 0, 1, 'giant_clam'), (1, 0, 1, 'crate_bells'), (2, 0, 2, 'candle_cluster')], spring=2.4, rise=2.6)
    # -- north wall
    A = Wall(w, 0, z0 - 1, 'north')                         # u = x
    tomb(A, -17, Y, 2, [(0, 0, 1, 'bell_fallen'), (-2, 0, 0, 'c4'), (2, 0, 1, 'mannequin'), (1, 0, 0, 'c3'), (-1, 0, 1, 'cutlery_chest'), (-2, 0, 2, 'candle_cluster')], spring=2.4, rise=2.6)
    aquarium(A, -12, -7, Y + 2, 2.6, 3, seed=2)
    moray_hole(A, -2, 1, Y + 3)
    # -- south wall
    S = Wall(w, 0, z1 + 1, 'south')                         # looking south: right is west, u = -x
    tomb(S, 18, Y, 2, [(0, 0, 1, 'bathtub'), (-2, 0, 0, 'c3'), (2, 0, 0, 'c2'), (2, 0, 1, 'anemone'), (-1, 0, 1, 'pot_plant'), (-2, 0, 2, 'candle_cluster')], spring=2.4, rise=2.6)
    moray_hole(S, 10, 13, Y + 3)
    tomb(S, 6, Y, 1, [(0, 0, 1, 'votive_stand'), (-1, 0, 0, 'c2'), (1, 0, 0, 'c4')], depth=2)
    # -- wall shafts on the pier lines, with the same capitals
    for W_, us in ((W, (13, 4, -5)), (A, (-13, -4)), (S, (4,))):
        for u in us:
            W_.fill(u, Y, 0, u, SP - 1, 0, PILLAR), W_.set(u, SP, 0, TRIM), W_.set(u, Y + 1, 0, ROSE)

    # -- lights: candles on the feet of the piers, lanterns under the capitals towards the pond
    for x in XC:
        for z in ZC:
            for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
                n = 1 + int(rnd(x + a, 0, z + b, 451) * 4)
                w.set(x + a, Y + 2, z + b, candles(max(n, 2)))
    for (a, b), (c, d) in ((XB[0], ZB[0]), (XB[1], ZB[0]), (XB[0], ZB[1]), (XB[0], ZB[2]), (XB[1], ZB[3]), (XB[2], ZB[0]), (XB[2], ZB[3])):
        chandelier(w, (a + b) // 2, (c + d) // 2, -((-a - b) // 2), -((-c - d) // 2), SP, 58)

    # -- the jellyfish that moved into a bell
    bell(w, 0, 54, -3.5, 3.0, 5, N + 'verdigris_plate', TRIM, hollow=True)
    w.cylinder(0, -3.5, 55, 55, 2.1, MEDUSA, where='air')
    w.fill(-1, 59, -4, -1, 60, -4, CHAIN)
    for x, z in ((-2, -5), (-1, -3), (-2, -3), (-1, -5)):
        w.set(x, 54, z, ROD)


# == passages ========================================================================================================
def _way(x, y, z):
    """Vault of the passages: scales, and one river of plankton along the crown that shows the way to the pond."""
    x, y, z = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, z)))
    d = np.abs(z + .5 - 2 - 1.6 * (noise.fbm(x, 0, 0, 9, 2, 425) - .5))
    return np.where(noise.white(x, y, z, 426) < .9 * np.exp(-(d / .9) ** 2) + .02, 1, 0)


WAY = By(_way, [N + 'roof_teal', STAR])
TEALS = N + 'roof_teal_slab[type=top]'


def corridor(w, rng):
    x0, x1, z0, z1 = -62, -23, -1, 4
    w.fill(x0, Y - 3, z0 - 5, x1, 61, z1 + 5, WALL)
    w.clear(x0, Y, z0, x1, 54, z1)
    w.fill(x0, Y - 1, z0, x1, Y - 1, z1, N + 'crypt_tiles')
    X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))
    d = np.abs(Z + .5 - 2)
    H = 54 + prof(d, 3, 3.6)
    M = np.zeros(H.shape, int)
    rib = ((X - x0) % 6 == 0) | (X >= -25)
    H, M = np.where(rib, np.floor(H - .4), H), np.where(rib, 1, M)
    sky = (((X + .5 + 46.5) / 2.5) ** 2 + (d / 2.2) ** 2 <= 1)
    H, M = np.where(sky, 59, H), np.where(sky, 2, M)
    ceiling(w, x0, z0, H, M, 61, [(WAY, TEALS), (BONE, BONE), (N + 'wave_glass', N + 'wave_glass')], y0=54)
    w.fill(-50, 60, 0, -44, 60, 3, {LAMP: 1, N + 'wave_pale': 1})
    A, S = Wall(w, 0, z0 - 1, 'north'), Wall(w, 0, z1 + 1, 'south')      # u = x ; u = -x
    for x in range(x0, x1 + 1, 6):
        w.fill(x, Y - 1, z0, x, Y - 1, z1, STONE)
        for W, u in ((A, x), (S, -x)):
            W.fill(u, Y, 0, u, 52, 0, PILLAR), W.set(u, Y + 1, 0, ROSE), W.set(u, 53, 0, TRIM)
    north = [[(0, 0, 1, 'suitcases'), (-1, 0, 0, 'umbrella'), (1, 0, 1, 'c3'), (-2, 0, 1, 'crate'), (2, 0, 0, 'candle_cluster')],
             None,
             [(0, 0, 1, 'gramophone'), (-2, 0, 1, 'c4'), (1, 0, 0, 'sea_stars'), (2, 0, 1, 'candle_cluster'), (-1, 0, 0, 'shells_scatter')],
             None,
             [(0, 0, 1, 'crate_cat'), (-2, 0, 0, 'c2'), (1, 0, 1, 'crate_fish'), (2, 0, 0, 'candle_cluster'), (-1, 0, 1, 'barrel')],
             'sea']
    south = ['sea',
             [(-1, 0, 1, 'chair_mussels', '{left}'), (0, 0, 1, 'cafe_table'), (1, 0, 1, 'chair_mussels', '{right}'), (-2, 0, 0, 'c4'), (2, 0, 0, 'candle_cluster')],
             'sea',
             [(0, 0, 1, 'sewing_machine'), (-1, 0, 1, 'mannequin'), (2, 0, 0, 'c3'), (-2, 0, 0, 'candle_cluster')],
             'sea',
             [(0, 0, 1, 'town_bench'), (-2, 0, 0, 'c3'), (2, 0, 1, 'clock_no_hands'), (1, 0, 0, 'candle_cluster')]]
    for i in range(6):
        c = x0 + 6 * i + 3
        for W, u, t, k in ((A, c, north[i], 0), (S, -c, south[i], 1)):
            if t == 'sea':
                W.fill(u - 2, Y, 0, u + 2, Y, 0, BRICK), W.fill(u - 2, Y + 1, 0, u + 2, Y + 1, 0, STONE)
                aquarium(W, u - 2, u + 2, Y + 2, 1.8, 2.2, 4, seed=10 + i + 7 * k)
            elif t:
                tomb(W, u, Y, 2, t)
    moray(w, A)


def moray(w, A):
    """The long moray that lives in the wall: two breaches in the north wall show pieces of it sliding by."""
    for c in (-53, -41):
        A.put((c - 3, Y + 2, 0, c + 3, 55, 4), lambda u, Y_, v: ((u + .5 - c - .5) / (2.9 - .25 * v)) ** 2 + ((Y_ + .5 - 52) / 2.5) ** 2 + .35 * (noise.white(u, Y_, 0, 481) - .5) <= 1, 'air')
        A.fill(c - 3, Y + 1, 5, c + 3, 56, 5, {N + 'crypt_stone': 2, STAR: 1})
        A.set(c - 2, 54, 3, MEDUSA), A.set(c + 2, Y + 1, 3, MEDUSA)
    skin = By(lambda x, y, z: np.where(noise.fbm(x, y, z, 2.2, 1, 482) > .62, 1, 0), [N + 'sea_moss', N + 'kelp_turf'])
    zz = -5
    w.curve([(-60, 51, zz - 2), (-55, 51.5, zz + .5), (-52, 52.6, zz + 1), (-48, 53, zz - 1), (-44, 51.6, zz), (-41, 51.4, zz + 1), (-38, 53, zz + .5), (-34, 54, zz - 2)], skin, 1.6)


def build(w, rng):
    y = Y
    hall(w, rng)
    corridor(w, rng)
    x0, z0, x1, z1 = HALL
    wall, floor = Fam(WALL, N + 'crypt_slab', N + 'crypt_stairs', N + 'cathedral_wall'), FLOOR
    lamp = LAMP

    def wall_lamps(pts):
        for x, yy, z in pts:
            w.fill(x, yy, z, x, yy, z, lamp, where='solid')

    # -- west chamber (still greybox)
    w.fill(-79, y - 2, -9, -61, 60, 12, wall.block, where=lambda X, Y_, Z: X < -62)
    w.vault(-77, -7, -63, 10, y, 4, 'x', wall.block, 'round', 5, thick=1, floor=floor.block)
    for z in (-4, 6):
        w.fill(-71, y, z, -69, y + 8, z + 2, wall.block)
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
    w.fill(-27, 45, -52, -20, 63, -29, wall.block, where='solid')
    w.ramp(lvl, 5, floor, base=None, thick=2, clear=6)
    w.clear(p, SHELF, -53, q, SHELF + 4, -46)
    w.fill(p, SHELF - 1, -53, q, SHELF - 1, -46, floor.block)
    w.clear(-26, y, -25, -22, y + 4, -21)
    w.fill(-26, y - 1, -25, -22, y - 1, -23, floor.block)
    wall_lamps([(-26, 58 - i, z) for i, z in ((0, -44), (2, -40), (4, -36), (6, -32), (7, -28), (7, -25))] + [(-21, 58 - i, z) for i, z in ((1, -42), (3, -38), (5, -34), (7, -30))] + [(x, yy, -45) for x, yy in ((-44, 70), (-36, 66), (-29, 62))] + [(x, yy, -52) for x, yy in ((-41, 69), (-33, 65), (-26, 60))])

    w.clear(-21, y, 9, -17, 62, 13)                    # the sinkhole of the cathedral comes down here
    rivulet(w, [(-62, 1), (-55, 2.6), (-47, .6), (-39, 2.8), (-30, 1), (-24, 2), (-18, .5), (-14.5, -1.4), (-9, -1.5)])
    rivulet(w, [(-24, -27), (-23, -22), (-18, -17.5), (-15.5, -16), (-9.5, -12), (-7, -10)])
    rivulet(w, [(-18.5, 9), (-16, 8), (-10.5, 7.4), (-9, 4), (-6, 3)])
