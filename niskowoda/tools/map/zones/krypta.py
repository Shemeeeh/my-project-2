"""KRYPTA: the crypt under the market. The sea has left the town for one match, but down here it only withdrew into the
vaults and hangs there, glowing. Hall of the sleeping bells, tombs of the bell makers' guild, the long moray in the wall,
the library of drowned books, the votive ships of the north stair."""
import math
import numpy as np
from nkmap import noise, native, Mix, Grad, By, Fam, World, X0, Y0, Z0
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
    """Old sea-green plaster that peels off the bricks; bare wet stone, mussels and plankton veins at the foot."""
    x, y, z = np.broadcast_arrays(x, y, z)
    wet = (y - 47) / 5 + 1.1 * (noise.fbm(x, y, z, 7, 2, 410) - .5)
    n = noise.fbm(x, y * 1.1, z, 9, 2, 416)
    out = np.where(n < .36, 0, np.where(n < .42, 4, np.where(n < .60, 5, 6)))
    out = np.where(wet < .78, np.where(wet < .5, 1, 0), out)
    out = np.where((wet < .32) & (noise.fbm(x, y, z, 4, 2, 411) > .58), 2, out)
    v = noise.ridge(x, y * .8, z, 15, 412)
    return np.where((v > .968) & (noise.white(x, y, z, 413) < .85), 3, out)


WALLS = [N + 'cathedral_bricks', N + 'crypt_stone', N + 'mussel_bed', N + 'crypt_plankton', N + 'plaster_teal_foot', N + 'plaster_teal_peeled', N + 'plaster_teal']
WALL = By(_wall, WALLS)
PLAIN = Mix({N + 'crypt_stone': 5, N + 'cathedral_bricks': 1.2}, 6, 414)
STAR = N + 'crypt_plankton'
BONE, TRIM, STONE, BRICK = N + 'dead_coral_bone', N + 'verdigris_trim', N + 'cathedral_stone', N + 'cathedral_bricks'
CARVED, ROSE, PILLAR = N + 'cathedral_carved', N + 'cathedral_rosette', N + 'cathedral_pillar'
LAMP, MEDUSA, LENS = N + 'lamp_seafoam', N + 'lamp_medusa', N + 'lamp_lens'
SEA = 'cyan_stained_glass'                       # wave glass has no top and bottom face, so panes and films are this one
ROD, CHAIN = 'end_rod[facing=down]', 'waxed_oxidized_copper_chain[axis=y]'


def _sky(x, y, z):
    """The painted vault: fish scales in night teal; a milky way of plankton crosses the hall from south-west to north-east."""
    x, y, z = (np.asarray(q, float) for q in (x, y, z))
    s = z + .55 * (np.abs(x + .5) - 11) + 6 * (noise.fbm(x, 0, z, 13, 2, 420) - .5)
    band = np.exp(-(s / 4.2) ** 2)
    return np.where(noise.white(x, y, z, 422) < .06 + .55 * band * (noise.fbm(x, 0, z, 4, 2, 421) > .40), 1, 0)


SKY = By(_sky, [N + 'roof_teal', STAR])
RIB, RIBS, RIBT = STONE, N + 'cathedral_slab[type=top]', N + 'cathedral_stairs'
FIELD = Mix({STONE: 4, BRICK: 1.1, N + 'crypt_tiles': 1}, 8, 415)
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


OLD = {'ivory': Mix({N + 'plaster_ivory_peeled': 3, N + 'plaster_ivory_foot': 1, BRICK: .8}, 3, 435),
       'rose': Mix({N + 'plaster_rose_peeled': 3, N + 'plaster_rose_foot': 1, BRICK: .8}, 3, 436),
       'teal': Mix({N + 'plaster_teal_peeled': 3, N + 'plaster_teal_foot': 1, BRICK: .8}, 3, 437),
       'gold': Mix({N + 'mosaic_plain': 4, N + 'mosaic_currents': 1, BRICK: .6}, 3, 438)}


def tomb(W, c, y, hw, things=(), depth=3, spring=1.8, rise=2.2, band=STONE, light=LAMP, front=CARVED, back=PLAIN):
    """Arched tomb in a wall: a chest in the wall plane (2 high, nobody climbs it), the lid as a stage for what the dead
    one loved. things: (du, dy, v, name[, facing])."""
    u0, u1 = c - hw, c + hw
    s = y + 2
    W.niche(u0, u1, s, spring, rise, depth, band, OLD.get(back, back) if isinstance(back, str) else back)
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
    W.fill(u0, y, 1, u1, y + int(spring + rise) + 1, 1, SEA, where='air')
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


def stone_fish(A):
    """The north wall is a fish as big as a house, cast by the guild; its mouth is the door of the moray."""
    d = lambda u, Y_, a, b: ((u + .5) / a) ** 2 + ((Y_ + .5 - 53.6) / b) ** 2
    A.put((-8, Y, 0, 7, 61, 0), lambda u, Y_, v: d(u, Y_, 6.4, 5.9) <= 1, N + 'roof_teal')
    A.put((-8, Y, 0, 7, 61, 0), lambda u, Y_, v: d(u, Y_, 4.9, 4.4) <= 1, N + 'verdigris_plate')
    A.put((-8, 57, 0, 7, 61, 0), lambda u, Y_, v: (np.abs(u + .5) < 1.1) & (d(u, Y_, 6.4, 5.9) <= 1), N + 'verdigris_tiles')
    A.put((-6, 53, -1, 5, 60, -1), lambda u, Y_, v: (np.abs(np.abs(u + .5) - 4) <= 1) & (np.abs(Y_ + .5 - 56) <= 1), LENS)
    for u, a in ((-5, '{right}'), (-6, '{right}'), (3, '{left}'), (4, '{left}')):
        A.set(u + (1 if u < 0 else 0), 57, -1, N + 'verdigris_slab[type=bottom]')
    for u in (-3, -2, -1, 0, 1, 2):                             # upper lip and nostrils
        A.set(u, 55, -1, N + 'verdigris_stairs[facing={in},half=top]')
    A.set(-2, 56, 0, 'black_concrete'), A.set(1, 56, 0, 'black_concrete')


def sleeper(w, S):
    """The biggest bell the guild ever cast was never hung: it was so tired of being hammered that they put it to bed."""
    room = Mix({N + 'plaster_rose': 4, N + 'plaster_rose_peeled': 2}, 4, 491)
    w.fill(-8, Y + 1, 17, -1, 61, 25, room)
    w.fill(-8, Y + 1, 17, -1, Y + 1, 25, N + 'timber_planks')
    X, Z = np.meshgrid(np.arange(-7, 0), np.arange(17, 25))
    H = 56 + prof(np.abs(X + .5), 7, 4)
    w.clear(-7, Y + 2, 17, -1, 56, 24)
    ceiling(w, -7, 17, np.where((Z - 17) % 3 == 0, np.floor(H - .5), H), ((Z - 17) % 3 == 0).astype(int), 61, [(N + 'timber_planks', N + 'timber_slab[type=top]'), (N + 'timber_beam[axis=x]', N + 'timber_beam[axis=x]')], y0=56)
    S.niche(-2, 3, Y + 2, 3.2, 4, 2, BONE, None)
    S.fill(-3, Y, 0, 4, Y, 0, BRICK), S.fill(-2, Y + 1, 0, 3, Y + 1, 0, CARVED), S.fill(-2, Y + 1, 1, 3, Y + 1, 1, N + 'timber_planks')
    y = Y + 2
    quilt = By(lambda x, yy, z: (np.floor_divide(x + (x < 0), 1) * 3 + np.floor_divide(z, 1) * 5 + yy) % 4, [N + 'plaster_teal', N + 'plaster_ivory', N + 'roof_plum', N + 'mosaic_currents'])
    w.fill(-4, y, 18, -4, y + 2, 18, N + 'timber_beam'), w.fill(-3, y, 18, -1, y, 18, N + 'timber_planks')
    w.fill(-4, y, 24, -4, y + 5, 24, N + 'timber_beam'), w.fill(-3, y, 24, -1, y + 4, 24, N + 'timber_planks'), w.fill(-4, y + 6, 24, -1, y + 6, 24, N + 'timber_slab[type=bottom]')
    w.fill(-4, y, 19, -1, y, 23, N + 'timber_planks')
    w.fill(-3, y + 1, 23, -1, y + 2, 23, N + 'plaster_ivory')
    bell(w, 0, y + 1, 21.6, 3.4, 6, N + 'bronze_plate', N + 'bronze_trim')
    w.fill(-3, y + 3, 20, -1, y + 5, 22, N + 'bronze_plate'), w.fill(-2, y + 3, 19, -1, y + 5, 19, N + 'bronze_plate'), w.fill(-3, y + 6, 19, -1, y + 6, 22, N + 'bronze_trim')
    w.put((-4, y + 1, 19, -1, y + 2, 23), lambda a, b, c: (b == y + 1) | (np.hypot(a + .5, c + .5 - 21.6) <= 3.1) & (c < 22), quilt, where='!niskowoda:plaster_ivory')
    w.set(-2, y + 4, 19, N + 'tarred_planks'), w.set(-3, y + 4, 20, N + 'tarred_planks'), w.set(-2, y + 5, 18, N + 'bronze_slab[type=bottom]')      # eyes shut under heavy brows
    w.set(-3, y + 3, 20, N + 'plaster_rose')                    # cheeks warm
    w.cone(0, 21.6, y + 7, 2, 2.6, N + 'roof_plum'), w.fill(-2, y + 7, 18, -1, y + 7, 19, N + 'roof_plum_slab[type=bottom]'), w.set(-1, y + 6, 18, N + 'plaster_ivory')
    glow(w, [(-4, y + 4, 17), (-1, y + 4, 17)], 15)
    w.prop(-6, y, 22, N + 'cafe_table', 'north'), w.set(-6, y, 20, candles(4)), w.prop(-6, y, 18, N + 'clock_no_hands', 'north'), w.prop(-5, y, 18, N + 'shells_scatter', 'north')
    w.prop(-6, y, 24, N + 'mannequin', 'north'), w.prop(-7, y + 2, 21, N + 'deck_barometer', 'east')
    w.set(-5, 57, 21, 'lantern[hanging=true]'), w.fill(-5, 58, 21, -5, 60, 21, 'iron_chain[axis=y]', where='air')
    glow(w, [(-5, 53, 19), (-1, 56, 18), (-5, 53, 23)], 15)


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
    diag = web & (np.abs(np.abs(DX) / NX - np.abs(DZ) / NZ) * n < .55)      # the groins glow: plankton settled in the creases
    H, M = np.where(diag, np.ceil(H), H), np.where(diag, 4, M)
    rib = LX | LZ
    H, M = np.where(rib, np.maximum(np.floor(H - .5), SP), H), np.where(rib, 1, M)
    ox, oz, orr = OCULUS
    q = np.hypot(X + .5 - ox, Z + .5 - oz)
    ring = (q > orr) & (q <= orr + 1.35)
    H, M = np.where(ring, 57, H), np.where(ring, 2, M)
    H, M = np.where(q <= orr, 60, H), np.where(q <= orr, 3, M)
    ceiling(w, x0, z0, H, M, 62, [(SKY, N + 'roof_teal_slab[type=top]'), (BONE, BONE), (TRIM, N + 'verdigris_slab[type=top]'), ('air', 'air'), (STAR, STAR)], y0=SP)
    disc = lambda X, Y_, Z: np.hypot(X + .5 - ox, Z + .5 - oz) <= orr
    w.put((-8, 60, -12, -1, 60, 4), disc, By(lambda x, y, z: (noise.fbm(x, 0, z, 5, 2, 433) + .06 * np.hypot(x + .5, z + 3.5) > .72).astype(int), [SEA, N + 'wave_lace']))
    w.put((-8, 62, -12, -1, 62, 4), disc, By(lambda x, y, z: np.where(noise.white(x, 0, z, 432) < .3, 1, np.where(noise.fbm(x, 0, z, 4, 2, 434) > .5, 2, 0)), [N + 'verdigris_tiles', LAMP, STAR]))
    for a, b in XB[:2]:                                     # bosses where the ribs meet
        for c, d in ZB:
            bx0, bx1, bz0, bz1 = (a + b) // 2, -((-a - b) // 2), (c + d) // 2, -((-c - d) // 2)
            w.fill(bx0, 57, bz0, bx1, 58, bz1, ROSE)
    # stars: single lights that hang from the painted night
    reg = w.region(x0, SP, z0, x1, 62, z1)
    solid = w.block_lut('full')[reg]
    for iz in range(solid.shape[1]):
        for ix in range(solid.shape[2]):
            r = rnd(ix + x0, 7, iz + z0, 424)
            if M[iz, ix] in (0, 4) and r < .62:
                k = int(np.argmax(solid[:, iz, ix]))
                if k >= 2 and reg[k - 1, iz, ix] == 0:
                    w.set(ix + x0, SP + k - 1, iz + z0, ROD if r < .36 else 'glow_lichen[up=true]')


def chandelier(w, x0, z0, x1, z1, y, top):
    """A cart wheel full of candles, lanterns under the hub (1 or 2 wide each way)."""
    w.fill(x0, y + 2, z0, x1, top, z1, CHAIN, where='air')
    ring = lambda X, Z: np.maximum(np.maximum(x0 - X, X - x1), np.maximum(z0 - Z, Z - z1))
    spoke = lambda X, Z: ((X >= x0) & (X <= x1)) | ((Z >= z0) & (Z <= z1))
    w.put((x0 - 2, y + 1, z0 - 2, x1 + 2, y + 1, z1 + 2), lambda X, Y_, Z: (ring(X, Z) == 2) | ((ring(X, Z) == 1) & spoke(X, Z)), N + 'timber_fence', where='air')
    w.fill(x0, y + 1, z0, x1, y + 1, z1, N + 'bronze_trim')
    for x in range(x0 - 2, x1 + 3):
        for z in range(z0 - 2, z1 + 3):
            if ring(x, z) == 2 and (x + z) % 2 == 0:
                w.set(x, y + 2, z, candles(2 + int(rnd(x, y, z, 455) * 3)))
    w.fill(x0, y, z0, x1, y, z1, 'lantern[hanging=true]')


def drops(w, x, z, top, seed=0, n=5):
    """Copper lanterns on chains of different length, like jellyfish at rest."""
    for i in range(n):
        a = i * 2.4 + seed
        px, pz = int(round(x + (0 if i == 0 else 1.9) * math.cos(a))), int(round(z + (0 if i == 0 else 1.9) * math.sin(a)))
        y = 53 + (i * 2 + seed) % 4
        w.fill(px, y + 1, pz, px, top, pz, CHAIN, where='air')
        w.set(px, y, pz, 'waxed_oxidized_copper_lantern[hanging=true]')


def glow(w, pts, level=15):
    """Unseen light where the lamps we see are not enough to fight by."""
    for x, y, z in pts:
        w.fill(x, y, z, x, y, z, f'light[level={level}]', where='air')


def _floor(x, y, z):
    """Worn stone in the middle of the bays, tiles along the pier lines, a ragged seam between them."""
    x, y, z = np.broadcast_arrays(x, y, z)
    ax = np.where(x < 0, x, -1 - x)
    d = np.minimum(np.min([np.abs(ax - q) for q in XC], axis=0), np.min([np.abs(z - q) for q in ZC], axis=0))
    n = noise.fbm(x, 0, z, 5, 2, 419)
    return np.where(d + 2.6 * (n - .5) < 1.4, 2, np.where(noise.fbm(x, 0, z, 6, 2, 420) > .66, 1, 0))


def hall_floor(w):
    x0, z0, x1, z1 = HALL
    w.fill(x0, Y - 1, z0, x1, Y - 1, z1, By(_floor, [STONE, BRICK, N + 'crypt_tiles']))


POND = lambda X, Y_, Z: (X + 0.) ** 2 / 70 + (Z + 4) ** 2 / 70 <= 1


def pond(w):
    core = lambda X, Z: np.hypot(X + .5, Z + 3.5)
    w.put((-9, Y - 1, -13, -1, Y - 1, 5), POND, 'water')
    bed = lambda x, y, z: np.where(noise.white(x, 0, z, 441) < np.clip(.34 - core(x, z) / 38, .10, 1), 2, np.where(noise.fbm(x, 0, z, 3.5, 2, 442) > .40, 1, np.where(noise.white(x, 0, z, 443) < .4, 3, 0)))
    w.put((-9, Y - 2, -13, -1, Y - 2, 5), POND, By(bed, [N + 'black_silt', STAR, MEDUSA, N + 'glass_gravel']))
    r = lambda X, Z: (X + 0.) ** 2 + (Z + 4) ** 2
    w.put((-11, Y - 1, -15, -1, Y - 1, 7), lambda X, Y_, Z: ~POND(X, 0, Z) & (r(X, Z) <= 94), N + 'mosaic_currents')
    w.put((-12, Y - 1, -16, -1, Y - 1, 8), lambda X, Y_, Z: (r(X, Z) > 94) & (r(X, Z) <= 116), TRIM)


def rivulet(w, pts, r=.5):
    """What is left of the sea finds its way to the pond: glass flush with the floor, light under it."""
    w.curve([(x, Y - .5, z) for x, z in pts], SEA, r, where=lambda X, Y_, Z: ~(POND(X, 0, Z)))
    x0, z0, x1, z1 = HALL
    box = (-80, Y - 2, -30, -1, Y - 2, 15)
    top = w.block_lut(SEA)[w.region(-80, Y - 1, -30, -1, Y - 1, 15)][0]
    w.put(box, lambda X, Y_, Z: top[Z + 30, X + 80][...], By(lambda x, y, z: (noise.white(x, 0, z, 445) < .5).astype(int), [STAR, MEDUSA]))


def hall(w, rng):
    x0, z0, x1, z1 = HALL
    w.fill(x0 - 6, Y - 3, z0 - 6, x1, 62, z1 + 11, WALL)
    w.clear(x0, Y, z0, x1, SP, z1)
    hall_floor(w)
    hall_vault(w)

    pond(w)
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
                        w.set(px, SP, pz, N + f'cathedral_stairs[facing={fc},half=top]')
                w.fill(x - 1, SP, z - 1, x + 1, SP, z + 1, STONE)

    # -- west wall: aquarium, votive niche, moray, pilasters, founder's tomb
    W = Wall(w, x0 - 1, 0, 'west')                          # looking west: right is north, so u = -z
    aquarium(W, 15, 19, Y + 2, 2.6, 2.6, seed=1)
    moray_hole(W, 5, 8, Y + 3)
    W.fill(3, Y + 1, 0, 9, Y + 1, 0, CARVED, where=WALLS)      # the frieze of bells runs on under the hole
    tomb(W, 12, Y, 1, [(0, 0, 1, 'votive_stand'), (-1, 0, 0, 'c4'), (1, 0, 0, 'c2')], depth=2, back='gold')
    tomb(W, -10, Y, 2, [(0, 0, 1, 'saint_fish'), (-2, 0, 0, 'c3'), (2, 0, 0, 'c4'), (-1, 0, 1, 'giant_clam'), (1, 0, 1, 'crate_bells'), (2, 0, 2, 'candle_cluster')], spring=2.4, rise=2.6, back='gold')
    # -- north wall
    A = Wall(w, 0, z0 - 1, 'north')                         # u = x
    tomb(A, -17, Y, 2, [(0, 0, 1, 'bell_fallen'), (-2, 0, 0, 'c4'), (2, 0, 1, 'mannequin'), (1, 0, 0, 'c3'), (-1, 0, 1, 'cutlery_chest'), (-2, 0, 2, 'candle_cluster')], spring=2.4, rise=2.6, back='rose')
    aquarium(A, -12, -7, Y + 2, 2.6, 3, seed=2)
    stone_fish(A)
    moray_hole(A, -2, 1, Y + 3)
    # -- south wall
    S = Wall(w, 0, z1 + 1, 'south')                         # looking south: right is west, u = -x
    tomb(S, 18, Y, 2, [(0, 0, 1, 'bathtub'), (-2, 0, 0, 'c3'), (2, 0, 0, 'c2'), (2, 0, 1, 'anemone'), (-1, 0, 1, 'pot_plant'), (-2, 0, 2, 'candle_cluster')], spring=2.4, rise=2.6, back='ivory')
    moray_hole(S, 10, 13, Y + 3)
    S.fill(8, Y + 1, 0, 15, Y + 1, 0, CARVED, where=WALLS)
    tomb(S, 6, Y, 1, [(0, 0, 1, 'votive_stand'), (-1, 0, 0, 'c2'), (1, 0, 0, 'c4')], depth=2, back='gold')
    sleeper(w, S)
    # -- wall shafts on the pier lines, with the same capitals
    for W_, us in ((W, (13, 2, -5)), (A, (-13,)), (S, (4,))):
        for u in us:
            W_.fill(u, Y, 0, u, SP - 1, 0, PILLAR), W_.set(u, SP, 0, TRIM), W_.set(u, Y + 1, 0, ROSE)

    # -- lights: candles on the feet of the piers, lanterns under the capitals towards the pond
    for x in XC:
        for z in ZC:
            for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
                n = 1 + int(rnd(x + a, 0, z + b, 451) * 4)
                w.set(x + a, Y + 2, z + b, candles(max(n, 2)))
    mid = lambda a, b: ((a + b) // 2, -((-a - b) // 2))
    for i, j in ((0, 0), (0, 2), (1, 3)):                       # warm wheels over the way through
        (ax, bx), (az, bz) = mid(*XB[i]), mid(*ZB[j])
        chandelier(w, ax, az, bx, bz, SP, 58)
    for i, j in ((1, 0), (0, 1)):                               # cold clusters in the side bays
        drops(w, mid(*XB[i])[0], mid(*ZB[j])[0], 58, seed=i + 2 * j)
    glow(w, [(x, 50, z) for x in (-20, -16, -9, -1) for z in (-20, -16, -9, 1, 8, 12) if not POND(x, 0, z)], 15)
    glow(w, [(x, 50, z) for x, z in ((-11, 3), (-11, -10), (-10, -4), (-16, -5), (-20, -12), (-5, -19), (-5, 11), (-13, 9), (-13, -17), (-1, -3), (-6, 0), (-6, -8))], 15)
    glow(w, [(x, 55, z) for x in (-20, -16, -9) for z in (-20, -16, -9, 0, 10)] + [(x, 55, z) for x in (-1,) for z in (-19, -15, 8, 12)], 15)

    glow(w, [(a + d, 56, b + e) for a in (-18, -9) for b in (-18, -9, 0, 10) for d, e in ((-2, 1), (2, -1))] + [(-2, 56, z) for z in (-19, -16, 8, 11)] + [(-13, 52, z) for z in (-9, 0, 9, -18)] + [(x, 52, 5) for x in (-18, -8)] + [(-18, 52, -13), (-18, 52, -4), (-8, 52, -15)], 15)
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
    w.fill(x0, Y - 3, z0 - 5, -28, 61, z1 + 5, WALL)
    w.clear(x0, Y, z0, x1, 54, z1)
    w.fill(x0, Y - 1, z0, x1, Y - 1, z1, N + 'crypt_tiles'), w.fill(x0, Y - 1, z0 + 1, x1, Y - 1, z1 - 1, FIELD)
    X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))
    d = np.abs(Z + .5 - 2)
    H = 54 + prof(d, 3, 3.6)
    M = np.zeros(H.shape, int)
    rib = ((X - x0) % 6 == 0) | (X >= -25)
    H, M = np.where(rib, np.floor(H - .4), H), np.where(rib, 1, M)
    sky = (((X + .5 + 46.5) / 2.5) ** 2 + (d / 2.2) ** 2 <= 1)
    H, M = np.where(sky, 59, H), np.where(sky, 2, M)
    ceiling(w, x0, z0, H, M, 61, [(WAY, TEALS), (BONE, BONE), (SEA, SEA)], y0=54)
    w.fill(-50, 60, 0, -44, 60, 3, {LAMP: 1, STAR: 1})
    glow(w, [(x, 50, z) for x in range(-59, -24, 6) for z in (0, 3)] + [(x, 54, 1) for x in range(-59, -24, 6)] + [(x, 51, 1) for x in range(-62, -24, 6)], 15)
    A, S = Wall(w, 0, z0 - 1, 'north'), Wall(w, 0, z1 + 1, 'south')      # u = x ; u = -x
    for x in range(x0, x1 + 1, 6):
        w.fill(x, Y - 1, z0, x, Y - 1, z1, N + 'crypt_tiles')
        for W, u in ((A, x), (S, -x)) if x < -26 else ():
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
                h = 1 if i == 0 or (i == 5 and k == 0) else 2                              # the first bay keeps clear of the bookcases, the last of the moray hole
                aquarium(W, u - h, u + h, Y + 2, 1.8, 2.2, 3 if i == 5 else 4, seed=10 + i + 7 * k)
            elif t:
                tomb(W, u, Y, 1 if i == 0 else 2, [q for q in t if i or abs(q[0]) < 2], back=('rose', 'ivory', 'teal')[(i + k) % 3])
    for x in range(x0, -25, 6):
        for W, u in ((A, x), (S, -x)):
            W.fill(u, Y, 0, u, 52, 0, PILLAR), W.set(u, Y + 1, 0, ROSE), W.set(u, 53, 0, TRIM), W.fill(u, 54, 0, u, 55, 0, BONE)
    moray(w, A)
    for x in (-56, -38, -32):
        k = int(np.argmax(w.block_lut('full')[w.region(x, 54, 1, x, 61, 1)][:, 0, 0]))
        w.fill(x, 54, 1, x, 53 + k, 1, CHAIN), w.set(x, 53, 1, 'waxed_oxidized_copper_lantern[hanging=true]')


def moray(w, A):
    """The long moray that lives in the wall: one breach shows its body sliding by, the next one its face."""
    for c in (-53, -41):
        A.fill(c - 2, Y, 0, c + 2, Y + 1, 0, {BRICK: 3, N + 'crypt_stone': 2, N + 'mussel_bed': 2})
        A.put((c - 3, Y + 2, 0, c + 3, 55, 4), lambda u, Y_, v: ((u + .5 - c - .5) / (2.9 - .2 * v)) ** 2 + ((Y_ + .5 - 52) / 2.6) ** 2 + .3 * (noise.white(u, Y_, 0, 481) - .5) <= 1, 'air')
        A.fill(c - 4, Y + 1, 5, c + 4, 56, 5, {N + 'crypt_stone': 2, STAR: 1})
        A.set(c - 2, 54, 4, MEDUSA), A.set(c + 2, Y + 1, 2, MEDUSA)
    skin = By(lambda x, y, z: (np.floor_divide(x + (y > 52), 2) % 3 == 0).astype(int), [N + 'dead_coral_mauve', N + 'roof_plum'])
    z = -5
    w.curve([(-58, 51, z - 4), (-55, 51.5, z + .5), (-52.5, 52.4, z + 1), (-50, 53, z), (-47, 53, z - 4)], skin, 1.7)
    w.curve([(-55, 53.5, z + .5), (-52.5, 54.5, z + 1), (-50, 55, z)], N + 'verdigris_tiles', .5, where='air')
    # the face: small eyes, an underbite, no interest in fighting
    w.curve([(-36, 53, z - 4), (-39, 52.5, z - 1), (-41, 52, z)], skin, 1.8)
    w.fill(-43, 52, -5, -40, 53, -3, N + 'dead_coral_mauve'), w.fill(-42, 54, -5, -41, 54, -4, N + 'roof_plum')
    w.fill(-43, 50, -5, -40, 50, -3, N + 'dead_coral_mauve'), w.fill(-43, 51, -5, -40, 51, -4, 'black_concrete'), w.fill(-43, 51, -3, -40, 51, -3, 'air')
    w.set(-43, 53, -3, LENS), w.set(-40, 53, -3, LENS), w.set(-42, 52, -3, N + 'roof_plum'), w.set(-41, 52, -3, N + 'roof_plum')
    for x in (-43, -41):
        w.set(x, 51, -3, 'pointed_dripstone[thickness=tip,vertical_direction=down]')
    for x in (-42, -40):
        w.set(x, 51, -3, 'pointed_dripstone[thickness=tip,vertical_direction=up]')


# == the library of drowned books ====================================================================================
LIB = (-77, -7, -63, 10)
BOOKS = {'bookshelf': 4, 'chiseled_bookshelf[facing={out},slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_4_occupied=true]': 2,
         'chiseled_bookshelf[facing={out},slot_2_occupied=true,slot_5_occupied=true,slot_3_occupied=true]': 1, N + 'mussel_bed': .3, N + 'sea_moss': .3}
SMALL = ['bottle_ship', 'message_bottles', 'c3', 'sea_urchins', 'merchant_scales', 'c4', 'shells_scatter', 'candle_cluster', 'c2', 'anemone', 'crate_bells', 'gull_nest', 'coral_antler']


def bookcase(W, u0, u1, y, seed):
    """Cupboards below, two shelves above with books behind and the finds of the librarian in front."""
    W.fill(u0, y, 0, u1, y, 0, N + 'tarred_planks'), W.fill(u0, y + 1, 0, u1, y + 1, 0, N + 'timber_planks')
    W.fill(u0, y + 2, 0, u1, y + 5, 0, 'air'), W.fill(u0, y + 2, 1, u1, y + 5, 1, BOOKS)
    W.fill(u0, y + 3, 0, u1, y + 3, 0, N + 'timber_slab[type=top]')
    W.fill(u0, y + 6, 0, u1, y + 6, 0, N + 'timber_beam[axis={along}]')
    for u in range(u0, u1 + 1):
        W.set(u, y + 5, 0, N + 'timber_stairs[facing={in},half=top]') if u in (u0, u1) else None
        for k in (2, 4):
            r = rnd(u, k, seed, 495)
            if r < .55:
                thing(W, u, y + k, 0, SMALL[int(r / .55 * len(SMALL))])


def whale(w, W):
    """A round window into the sea behind the west wall. Somebody out there reads along."""
    cy, cz = 53.5, 2.0
    r = lambda Y_, Z: np.hypot(Y_ + .5 - cy, Z + .5 - cz)
    w.fill(-84, 47, -6, -79, 60, 9, WALL)
    w.put((-78, 48, -4, -78, 59, 7), lambda X, Y_, Z: r(Y_, Z) <= 4.7, TRIM)
    w.put((-83, 48, -4, -79, 59, 7), lambda X, Y_, Z: r(Y_, Z) <= 5.6, 'air')
    w.put((-78, 48, -4, -78, 59, 7), lambda X, Y_, Z: r(Y_, Z) <= 3.7, SEA)
    skin = By(lambda x, y, z: np.where(y < 52, 1 + (y % 2), np.where(noise.fbm(x, y, z, 2.5, 1, 501) > .72, 3, 0)), [N + 'paving_large', N + 'plaster_ivory', N + 'paving_large', N + 'dead_coral_bone'])
    w.put((-84, 47, -5, -80, 60, 8), lambda X, Y_, Z: ((X + 90) / 9.2) ** 2 + ((Y_ + .5 - 54) / 8) ** 2 + ((Z + .5 - 3) / 13) ** 2 <= 1, skin)
    w.fill(-82, 52, -1, -80, 57, 4, N + 'paving_large', where='solid'), w.fill(-80, 52, -1, -80, 57, 4, 'air')
    w.fill(-81, 54, 0, -81, 55, 3, N + 'plaster_ivory'), w.fill(-81, 54, 1, -81, 55, 2, 'black_concrete'), w.set(-81, 55, 1, LENS)     # the eye, with a glint
    w.fill(-81, 56, -1, -81, 57, 4, N + 'paving_large'), w.fill(-80, 56, 0, -80, 56, 3, N + 'paving_slab[type=top]'), w.fill(-81, 53, 0, -81, 53, 3, STONE)
    glow(w, [(-79, 54, -1), (-79, 54, 4), (-79, 51, 2), (-79, 56, 2)], 15)
    for y, z in ((57, -1), (57, 4), (49, 1), (49, 3), (53, -3), (53, 6), (57, 2)):
        w.fill(-79, y, z, -79, y, z, MEDUSA)
    for z in (-1, 5):
        w.fill(-79, 50, z, -79, 51, z, N + 'kelp_tall', where='air')


def library(w, rng):
    x0, z0, x1, z1 = LIB
    y = Y
    w.fill(x0 - 3, y - 3, z0 - 4, x1 + 1, 61, z1 + 1, WALL, where=lambda X, Y_, Z: (X < -62) | (Z < -6) | (Z > 9))
    w.clear(x0, y, z0, x1, 54, z1)
    w.fill(x0, y - 1, z0, x1, y - 1, z1, N + 'crypt_tiles')
    X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))
    w.fill(x0 + 1, y - 1, z0 + 1, x1 - 1, y - 1, z1 - 1, FIELD)
    H = 54 + np.maximum(0, World.arch_profile(Z + .5 - 2, 9.3, 'round', 6))
    rib = np.isin(X, (-77, -74, -70, -66, -63))
    ridge = (Z == 1) | (Z == 2)
    M = np.where(rib, 1, np.where(ridge & (noise.white(X, 0, Z, 503) < .8), 2, 0))
    H = np.where(rib, np.floor(H - .5), np.where(M == 2, np.floor(H), H))
    ceiling(w, x0, z0, H, M, 61, [(N + 'roof_plum', N + 'roof_plum_slab[type=top]'), (BONE, BONE), (STAR, STAR)], y0=54)
    # -- the two pillars are towers of books
    for z in (-4, 6):
        w.fill(-71, y, z, -69, y, z + 2, BRICK), w.fill(-71, y + 1, z, -69, y + 1, z + 2, CARVED)
        for W, u in ((Wall(w, -70, z, 'south'), 0), (Wall(w, -70, z + 2, 'north'), 0), (Wall(w, -71, z + 1, 'east'), 0), (Wall(w, -69, z + 1, 'west'), 0)):
            W.fill(u, y + 2, 0, u, y + 4, 0, BOOKS)
        for x in (-71, -69):
            for zz in (z, z + 2):
                w.fill(x, y + 2, zz, x, y + 4, zz, N + 'timber_beam')
        w.fill(-71, y + 5, z, -69, y + 5, z + 2, TRIM)
        for (px, pz), fc in [((-71 + i, z - 1), 'south') for i in range(3)] + [((-71 + i, z + 3), 'north') for i in range(3)] + [((-72, z + i), 'east') for i in range(3)] + [((-68, z + i), 'west') for i in range(3)]:
            w.fill(px, y + 6, pz, px, y + 6, pz, N + f'cathedral_stairs[facing={fc},half=top]', where='air')
        w.fill(-71, y + 6, z, -69, y + 6, z + 2, STONE), w.fill(-70, y + 7, z, -70, 61, z + 2, PILLAR), w.fill(-71, y + 7, z + 1, -69, 61, z + 1, PILLAR)
    # -- walls: cases between shafts, ivory plaster above
    w.put((x0 - 1, 50, z0 - 1, x1 + 1, 60, z1 + 1), lambda X, Y_, Z: (X < x0) | (X > x1) | (Z < z0) | (Z > z1), OLD['ivory'], where=WALLS)
    A, S, E, W = Wall(w, 0, z0 - 1, 'north'), Wall(w, 0, z1 + 1, 'south'), Wall(w, x1 + 1, 0, 'east'), Wall(w, x0 - 1, 0, 'west')
    for F, runs, posts in ((A, [(-77, -75), (-73, -71), (-69, -67), (-65, -63)], (-74, -70, -66)), (S, [(74, 77), (63, 66)], (73, 67)), (E, [(-7, -5), (8, 10)], (-2, 5)), (W, [(4, 7), (-10, -7)], ())):
        for i, (a, b) in enumerate(runs):
            bookcase(F, a, b, y, int(a) * 7 + i)
        for u in posts:
            F.fill(u, y, 0, u, 53, 0, PILLAR), F.set(u, y + 1, 0, ROSE), F.set(u, 54, 0, TRIM)
    for x in (-73, -67):                                         # jambs of the south stair
        w.fill(x, y, z1, x, 53, z1, PILLAR), w.set(x, y + 1, z1, ROSE), w.set(x, 54, z1, TRIM)
    whale(w, W)
    for z, t in ((-3, 'hymn_board'), (6, 'deck_barometer')):
        w.prop(x1, y + 3, z, N + t, 'west')
    # -- floor: a round carpet of currents
    r = lambda X, Z: np.hypot(X + .5 + 69.5, Z + .5 - 2)
    w.put((-73, y - 1, -2, -66, y - 1, 5), lambda X, Y_, Z: r(X, Z) <= 2.9, N + 'mosaic_currents'), w.put((-74, y - 1, -3, -65, y - 1, 6), lambda X, Y_, Z: (r(X, Z) > 2.9) & (r(X, Z) <= 3.9), N + 'roof_plum')
    chandelier(w, -70, 1, -70, 2, SP, 59)
    for x, z in ((-75, -5), (-65, -5), (-75, 8), (-65, 8)):
        w.set(x, 54, z, 'lantern[hanging=true]'), w.fill(x, 55, z, x, 59, z, 'iron_chain[axis=y]', where='air')
    glow(w, [(x, yy, z) for x in (-75, -66) for z in (-5, 1, 8) for yy in (50, 55)] + [(-70, yy, z) for z in (-6, 1, 9) for yy in (50, 55)], 15)
    for x, z, t, f in ((-77, -7, 'candle_cluster', 'south'), (-63, -7, 'message_bottles', 'south'), (-77, 10, 'umbrella', 'north'), (-63, 10, 'candle_cluster', 'north'), (-76, -7, 'glass_shards', 'south'), (-77, 9, 'shells_scatter', 'east')):
        w.prop(x, y, z, N + t, f)


# == the two stairs ==================================================================================================
def _well(x, y, z):
    x, y, z = np.broadcast_arrays(x, y, z)
    return np.where(noise.white(x, y, z, 427) < .10, 1, 0)


WELL = By(_well, [N + 'roof_teal', STAR])


def stairway(w, box, path, width, spring, rise, cap, every=5, mask=None):
    """Vault that climbs with the steps: ribs of bone at right angles to the way, scales between them."""
    x0, z0, x1, z1 = box
    X, Z = np.meshgrid(np.arange(x0, x1 + 1), np.arange(z0, z1 + 1))
    d, feet, arc = w.path_field(path, X + .5, Z + .5)
    inside = (d <= width / 2 + 1e-6) & (True if mask is None else mask(X, Z))
    top = cap(X, Z)
    H = np.minimum(feet + spring + prof(np.minimum(d, width / 2 - .01), width / 2, rise), top)
    rib = (np.floor(arc).astype(int) % every == 0)
    H = np.maximum(H, feet + 6)
    H = np.minimum(np.where(rib, np.floor(half(H) - .5), H), top)
    lo, hi = int(feet[inside].min()) - 1, int(H[inside].max()) + 2
    g = lambda A, X, Z: A[(Z - z0)[0, :, 0][:, None], (X - x0)[0, 0, :][None]][None]
    b3 = (x0, lo, z0, x1, hi, z1)
    # shafts in the wall under every rib
    near = np.zeros_like(inside)
    near[1:] |= inside[:-1]; near[:-1] |= inside[1:]; near[:, 1:] |= inside[:, :-1]; near[:, :-1] |= inside[:, 1:]
    near &= ~inside
    f3 = np.floor(feet)
    lift = lambda a, b, c: b - g(f3, a, c)                      # a wet foot that climbs with the steps
    w.put(b3, lambda a, b, c: g(near, a, c) & (lift(a, b, c) <= 1 + 2 * noise.fbm(a, b, c, 5, 2, 417)), BRICK, where='solid')
    w.put(b3, lambda a, b, c: g(near, a, c) & (lift(a, b, c) <= .4 + 1.2 * noise.fbm(a, b, c, 5, 2, 418)), WALLS[1], where='solid')
    w.put(b3, lambda a, b, c: g(near, a, c) & (lift(a, b, c) <= 1) & (noise.fbm(a, b, c, 4, 2, 411) > .62), WALLS[2], where='solid')
    near &= rib
    w.put(b3, lambda a, b, c: g(near, a, c) & (b >= g(f3, a, c) - 1) & (b <= g(f3, a, c) + 4), PILLAR)
    w.put(b3, lambda a, b, c: g(near, a, c) & (b == g(f3, a, c) + 5), TRIM)
    H2 = half(H)
    w.put(b3, lambda a, b, c: g(inside, a, c) & (b + .75 <= g(H2, a, c)) & (b >= np.floor(g(feet, a, c))), 'air')
    shell = lambda a, b, c: g(inside, a, c) & (b + .25 > g(H2, a, c)) & (b <= g(H2, a, c) + 1.6) & (b < g(top, a, c) + .5)
    w.put(b3, lambda a, b, c: shell(a, b, c) & g(~rib, a, c), WELL)
    w.put(b3, lambda a, b, c: shell(a, b, c) & g(rib, a, c), BONE)
    w.put(b3, lambda a, b, c: g(inside & ~rib, a, c) & (np.abs(b + .5 - g(H2, a, c)) < .1), TEALS)


def runner(w, path, width):
    """The middle of the steps is worn pale by eighty years of feet and fins."""
    xs, zs = [q[0] for q in path], [q[1] for q in path]
    box = (min(xs) - 3, 46, min(zs) - 3, max(xs) + 3, 69, max(zs) + 3)
    near = lambda X, Y_, Z: w.path_field(path, X[0] + .5, Z[0] + .5)[0][None] <= width / 2 + .7 * (noise.fbm(X, 0, Z, 4, 2, 431) - .5)
    w.put(box, near, STONE, N + 'crypt_tiles'), w.put(box, near, N + 'cathedral_slab[type=bottom]', N + 'crypt_slab[type=bottom]')


def shrine(W, c, y, things, hw=1, back='gold', depth=2):
    """Small arched niche over the steps."""
    W.niche(c - hw, c + hw, y, 1.6, 1.6, depth, STONE, OLD.get(back, back) if isinstance(back, str) else back)
    W.fill(c - hw - 1, y - 1, 0, c + hw + 1, y - 1, 0, TRIM), W.fill(c - hw, y - 1, 1, c + hw, y - 1, depth - 1, STONE)
    W.set(c, y + 3, 0, ROSE)
    for t in things:
        thing(W, c + t[0], y + t[1], t[2], *t[3:])


def south_stair(w):
    a, b = CRYPT_S
    c, y = (a + b + 1) / 2, Y
    feet = lambda z: y + max(0, z + .5 - 11) / 2
    for z in range(30, 10, -1):
        k = 1 if z > 28 else 4
        w.fill(a - k, int(feet(z)) - 2, z, b + k, 62 if k == 1 else 61, z, WALL)
    path = [(c, 31, 58), (c, 11, y), (c, 9, y)]
    stairway(w, (a - 1, 11, b + 1, 30), path, 5, 5.5, 2.8, lambda X, Z: np.full(X.shape, 63.0))
    w.ramp(path, 5, FLOOR, base=y - 2, clear=3)
    runner(w, path, 3)
    w.fill(a, 63, 29, b, 63, 30, P['rynek.floor'].block)
    w.fill(a, KANAL, 30, b, KANAL + 4, 30, 'air')
    L, R = Wall(w, a - 1, 0, 'west'), Wall(w, b + 1, 0, 'east')            # u = -z ; u = z
    for z, l, r in ((26, [(0, 0, 1, 'figurehead'), (-1, 0, 0, 'c3'), (1, 0, 0, 'candle_cluster')], [(0, 0, 1, 'buoy_bell'), (-1, 0, 0, 'candle_cluster'), (1, 0, 0, 'c2')]),
                    (20, [(0, 0, 1, 'votive_stand'), (1, 0, 0, 'c4')], [(0, 0, 1, 'ship_wheel'), (-1, 0, 0, 'c3'), (1, 0, 0, 'message_bottles')]),
                    (14, [(0, 0, 1, 'lobster_pot'), (-1, 0, 0, 'c4'), (1, 0, 0, 'c2')], [(0, 0, 1, 'saint_fish'), (-1, 0, 0, 'c2'), (1, 0, 0, 'c4')])):
        yy = int(math.ceil(feet(z + 1))) + 2
        shrine(L, -z, yy, l, back='teal'), shrine(R, z, yy, r, back='ivory')
    for z in range(12, 31, 3):
        f = int(math.floor(feet(z)))
        for x in (a, b):
            w.fill(x, f - 1, z, x, f - 1, z, STAR, where=N + 'crypt_tiles')
    glow(w, [(-70, int(feet(z)) + 2 + 3 * (z % 2), z) for z in range(12, 30, 3)], 15)


def north_stair(w):
    y = Y
    p, q = CRYPT_N
    lvl = [(-49.5, -52.9, 68), (-49.5, -48, 68), (-46, -48, 68), (-24.5, -48, 57.2), (-23.5, -44, 56.2), (-23.5, -28, 48), (-23.5, -24, 48)]
    w.fill(-53, 44, -52, -20, 74, -42, WALL, where='solid')
    w.fill(-30, 45, -52, -20, 63, -29, WALL, where='solid')
    w.fill(-30, 45, -29, -27, 62, -23, WALL, where='solid')
    w.put((-53, 63, -52, -21, 75, -42), lambda X, Y_, Z: Y_ + .5 + 5 * (noise.fbm(X, Y_, Z, 6, 2, 551) - .5) > 67.6,
          Mix({N + 'salt_brick': 9, N + 'salt_brick_cracked': 2, N + 'salt_brick_mossy': 2, N + 'salt_brick_shells': 1}, 4, 552), where=WALLS)
    cap = lambda X, Z: np.where(Z > -37, 61.0, 74.0)
    stairway(w, (-47, -52, -21, -28), lvl[2:], 6, 5.5, 3.2, cap, mask=lambda X, Z: ((Z >= -51) & (Z <= -46) & (X >= -46) & (X <= -22 - (Z < -46))) | ((X >= -26) & (X <= -22) & (Z > -46)))
    w.fill(-21, 45, -43, -21, 63, -27, WALL)
    w.ramp(lvl, 5, FLOOR, base=None, thick=2, clear=3)
    runner(w, lvl, 3)
    w.clear(p, SHELF, -53, q, SHELF + 4, -46)
    w.fill(p, SHELF - 1, -53, q, SHELF - 1, -46, FLOOR.block)
    X, Z = np.meshgrid(np.arange(p, -46), np.arange(-51, -45))
    rib = (X - p) % 5 == 0
    ceiling(w, p, -51, np.where(rib, 73, 73 + prof(np.abs(Z + .5 + 48) , 3, 1.6)), rib.astype(int), 75, [(WELL, TEALS), (BONE, BONE)], y0=72)
    w.clear(p, SHELF + 3, -51, -47, SHELF + 4, -46)
    for x in (p, -47):
        for z in (-52, -45):
            w.fill(x, SHELF, z, x, SHELF + 3, z, PILLAR, where='solid'), w.set(x, SHELF + 4, z, TRIM)
    w.set(-49, 73, -48, 'lantern[hanging=true]')
    # landing in front of the hall, under a flat arch of bone
    w.clear(-26, y, -27, -22, y + 5, -21)
    X, Z = np.meshgrid(np.arange(-26, -21), np.arange(-27, -20))
    rib = np.isin(Z, (-27, -23, -21))
    H = 54 + prof(np.abs(X + .5 + 23.5), 2.5, 3)
    ceiling(w, -26, -27, np.where(rib, np.floor(H - .5), H), rib.astype(int), 60, [(WELL, TEALS), (BONE, BONE)], y0=53)
    w.fill(-26, y - 1, -27, -22, y - 1, -21, N + 'crypt_tiles')
    f1 = lambda x: 68 + (57.2 - 68) * np.clip((x + .5 + 46) / 21.5, 0, 1)
    f2 = lambda z: 48 + (56.2 - 48) * np.clip((-28 - (z + .5)) / 16, 0, 1)
    S, A = Wall(w, 0, -45, 'south'), Wall(w, 0, -52, 'north')
    W, E = Wall(w, -27, 0, 'west'), Wall(w, -21, 0, 'east')
    for x, t in ((-41, [(0, 0, 1, 'bottle_ship'), (-1, 0, 0, 'c3'), (1, 0, 0, 'c2')]), (-35, [(0, 0, 1, 'votive_stand'), (1, 0, 0, 'c4')]), (-29, [(0, 0, 1, 'ship_lantern'), (-1, 0, 0, 'message_bottles'), (1, 0, 0, 'c3')])):
        shrine(S, -x, int(math.ceil(f1(x - 1))) + 2, t, back='ivory')
    # what you see first from the shelf: the bell guild's saint between candles
    S.niche(48, 52, SHELF + 2, 1.2, 1.7, 3, STONE, OLD['gold'])
    S.fill(47, SHELF + 1, 0, 53, SHELF + 1, 0, TRIM), S.fill(48, SHELF + 1, 1, 52, SHELF + 1, 2, STONE), S.fill(48, SHELF, 0, 52, SHELF, 0, CARVED)
    for t in ((50, 0, 1, 'saint_fish'), (48, 0, 0, 'candle_cluster'), (52, 0, 0, 'c4'), (49, 0, 1, 'c3'), (51, 0, 0, 'c2'), (48, 0, 2, 'procession_banner'), (52, 0, 2, 'crate_bells')):
        thing(S, t[0], SHELF + 2 + t[1], t[2], t[3])
    S.set(50, SHELF + 5, 1, LAMP)
    w.prop(p, SHELF + 2, -49, N + 'hymn_board', 'east'), w.prop(p, SHELF + 2, -47, N + 'life_ring', 'east')
    for x, t in ((-32, [(0, 0, 1, 'saint_fish'), (-1, 0, 0, 'c4'), (1, 0, 0, 'c2')]),):
        shrine(A, x, int(math.ceil(f1(x - 1))) + 2, t, back='teal')
    for z, t in ((-39, [(0, 0, 1, 'votive_stand'), (-1, 0, 0, 'c3')]), (-32, [(0, 0, 1, 'anchor_leaning'), (-1, 0, 0, 'c4'), (1, 0, 0, 'candle_cluster')]), (-25, [(0, 0, 1, 'font_fish'), (-1, 0, 0, 'c2'), (1, 0, 0, 'c4')])):
        shrine(W, -z, int(math.ceil(f2(z - 1))) + 2, t, back='rose', depth=3)
    for z, t in ((-36, [(0, 0, 1, 'ship_wheel'), (-1, 0, 0, 'c2'), (1, 0, 0, 'c4')]), (-30, [(0, 0, 1, 'crate_bells'), (-1, 0, 0, 'candle_cluster'), (1, 0, 0, 'c3')])):
        shrine(E, z, int(math.ceil(f2(z - 1))) + 2, t, back='gold')
    # the votive ships: one for every boat that came home
    for x, y_, z, f in ((-43, 73, -48, 'east'), (-39, 71, -49, 'east'), (-37, 70, -47, 'east'), (-33, 68, -48, 'east'), (-29, 66, -49, 'south'), (-25, 63, -48, 'south'), (-24, 62, -43, 'south'), (-23, 60, -39, 'south'), (-25, 58, -36, 'south'), (-24, 56, -32, 'south')):
        h = w.region(x, y_ - 3, z, x, min(74, y_ + 8), z)[:, 0, 0]
        full = w.block_lut('full')[h]
        if full.any() and not full[0]:
            k = int(np.argmax(full)) + y_ - 3                         # first solid block over it
            hang = 1 + int(rnd(x, 1, z, 505) * 2)
            w.fill(x, k - hang, z, x, k - 1, z, 'iron_chain[axis=y]', where='air'), w.prop(x, k - hang - 1, z, N + 'votive_ship', f)
    for x in range(-45, -27, 3):
        f = int(math.floor(f1(x)))
        for z in (-51, -46):
            w.fill(x, f - 1, z, x, f - 1, z, STAR, where=N + 'crypt_tiles')
    for z in range(-42, -27, 3):
        f = int(math.floor(f2(z)))
        for x in (-26, -22):
            w.fill(x, f - 1, z, x, f - 1, z, STAR, where=N + 'crypt_tiles')
    glow(w, [(x, int(f1(x)) + 2 + 3 * (x % 2), -48) for x in range(-50, -23, 3)] + [(-24, int(f2(z)) + 2 + 3 * (z % 2), z) for z in range(-44, -20, 3)], 15)


def build(w, rng):
    hall(w, rng)
    corridor(w, rng)
    library(w, rng)
    south_stair(w)
    north_stair(w)
    w.clear(-21, Y, 9, -17, 62, 13)                    # the sinkhole of the cathedral comes down here
    rivulet(w, [(-62, 1), (-55, 2.6), (-47, .6), (-39, 2.8), (-30, 1), (-24, 2), (-18, .5), (-14.5, -1.4), (-9, -1.5)])
    rivulet(w, [(-24, -27), (-23, -22), (-18, -17.5), (-15.5, -16), (-9.5, -12), (-7, -10)])
    rivulet(w, [(-18.5, 9), (-16, 8), (-10.5, 7.4), (-9, 4), (-6, 3)])


# == what is different on the two sides ==============================================================================
SWAP = {'suitcases': 'bicycle_coral', 'crate': 'barrel', 'gramophone': 'cutlery_chest', 'crate_cat': 'cannonballs', 'crate_fish': 'chair_mussels',
        'barrel': 'tube_sponge', 'cafe_table': 'offering_box', 'sewing_machine': 'map_table', 'mannequin': 'ship_wheel', 'town_bench': 'giant_clam',
        'clock_no_hands': 'lectern_book', 'bell_fallen': 'capstan', 'bathtub': 'ship_cannon', 'saint_fish': 'figurehead', 'figurehead': 'saint_fish',
        'crate_bells': 'font_fish', 'lobster_pot': 'crate_cat', 'buoy_bell': 'procession_banner', 'ship_wheel': 'anchor_leaning', 'anchor_leaning': 'post_box',
        'font_fish': 'bell_fallen', 'ship_lantern': 'mooring_lamp', 'bottle_ship': 'gull_nest', 'umbrella': 'driftwood', 'sea_stars': 'glass_shards',
        'shells_scatter': 'rope_coil', 'message_bottles': 'bottle_ship', 'anemone': 'coral_fan', 'cutlery_chest': 'whale_vertebra', 'pot_plant': 'coral_brain',
        'giant_clam': 'lobster_pot', 'merchant_scales': 'coral_antler', 'chair_mussels': 'barrel_broken'}
TINT = {'plaster_rose_peeled': 'plaster_ivory_peeled', 'plaster_rose_foot': 'plaster_ivory_foot', 'plaster_ivory_peeled': 'plaster_rose_peeled', 'plaster_ivory_foot': 'plaster_rose_foot'}


def decorate(w, rng):
    # -- every tomb in the east belongs to somebody else (same bulk, other life)
    for box in ((0, 44, -35, 84, 60, 30), (20, 45, -53, 53, 72, -36)):
        reg = w.region(*box)
        for table in (SWAP, TINT):
            jobs = []
            for a, b in table.items():
                m = w.block_lut(N + a)[reg]
                jobs += [(int(x) + box[0], int(y) + box[1], int(z) + box[2], a, b) for y, z, x in zip(*np.nonzero(m))]
            for x, y, z, a, b in jobs:
                w.set(x, y, z, w.get(x, y, z).replace(N + a, N + b, 1))
    # -- moss hangs from the vaults, sea life sits where wall and floor meet
    w.hang((-22, 55, -22, 21, 60, 14), 'pale_hanging_moss[tip=false]', .10, (1, 3), 6, 521, tip='pale_hanging_moss[tip=true]')
    w.hang((-62, 54, -1, -23, 60, 4), 'pale_hanging_moss[tip=false]', .10, (1, 3), 6, 522, tip='pale_hanging_moss[tip=true]')
    w.hang((22, 54, -1, 61, 60, 4), 'hanging_roots', .16, (1, 1), 6, 523)
    life = ['mussel_clump', 'kelp_tuft', 'barnacle_patch', 'sea_grass', 'shells_scatter', 'coral_antler', 'sea_urchins', 'candle_cluster', 'kelp_tall', 'sea_stars', 'glass_shards', 'coral_fan', 'rope_coil']
    face = ('north', 'south', 'west', 'east')
    for box, dens in (((-22, -22, 21, 14), .20), ((-62, -1, -23, 4), .16), ((22, -1, 61, 4), .16), ((-77, -7, -63, 10), .16), ((62, -7, 76, 10), .16)):
        x0, z0, x1, z1 = box
        reg = w.block_lut('solid')[w.region(x0 - 1, Y, z0 - 1, x1 + 1, Y, z1 + 1)][0]
        low = w.region(x0, Y - 1, z0, x1, Y - 1, z1)[0]
        ok = w.block_lut('full')[low]
        here = w.region(x0, Y, z0, x1, Y, z1)[0]
        for iz in range(z1 - z0 + 1):
            for ix in range(x1 - x0 + 1):
                c = reg[iz + 1, ix + 1]
                n = int(reg[iz, ix + 1]) + int(reg[iz + 2, ix + 1]) + int(reg[iz + 1, ix]) + int(reg[iz + 1, ix + 2])
                if c or here[iz, ix] or not ok[iz, ix] or not n:
                    continue
                x, z = x0 + ix, z0 + iz
                if rnd(x, 3, z, 531) < dens * (2.2 if n > 1 else 1):
                    w.prop(x, Y, z, N + life[int(rnd(x, 4, z, 532) * len(life))], face[int(rnd(x, 5, z, 533) * 4)])
    pinned = ['starfish_wall', 'porthole', 'starfish_wall', 'life_ring', 'deck_barometer', 'starfish_wall', 'hymn_board']
    for (x0, z0, x1, z1) in ((-22, -22, 21, 14), (-26, -45, -22, -24), (21, -45, 25, -24), (-72, 12, -68, 28), (67, 12, 71, 28)):
        reg = w.region(x0 - 1, Y, z0 - 1, x1 + 1, 60, z1 + 1)
        plain = np.any([w.block_lut(q) for q in WALLS], axis=0)
        air = reg == 0
        for iy, iz, ix in zip(*np.nonzero(air)):
            if not (3 <= iy < 11 and 0 < iz < reg.shape[1] - 1 and 0 < ix < reg.shape[2] - 1):
                continue
            x, yy, z = int(ix) + x0 - 1, int(iy) + Y, int(iz) + z0 - 1
            for f, (dx, dz) in VEC.items():
                if plain[reg[iy, iz + dz, ix + dx]] and rnd(x, yy, z, 561) < .035:
                    w.prop(x, yy, z, N + pinned[int(rnd(x, yy, z, 562) * len(pinned))], OPP[f])
                    break
    fill_light(w)


def fill_light(w, goal=13):
    """Nobody fights in the dark: unseen light where the lamps we see leave a floor below `goal`. No collision, no faces."""
    boxes = [((-22, 48, -22, 21, 49, 14), 0), ((-62, 48, -1, 61, 49, 4), 0), ((-77, 48, -7, -63, 49, 10), 1), ((-72, 48, 11, -68, 58, 29), 1), ((-26, 48, -45, -22, 58, -21), 1), ((-52, 57, -51, -22, 69, -46), 1)]
    boxes += [((-1 - b[3], b[1], b[2], -1 - b[0], b[4], b[5]), 0) for b, m in boxes if m]
    for _ in range(3):
        sky, blk = native.light(w.pal.occludes()[w.a].astype(np.uint8), w.pal.light()[w.a])
        lv = np.maximum(sky, blk).astype(int)
        full, air = w.pal.occludes()[w.a], w.a == 0
        floor = np.zeros_like(air)
        floor[1:] = air[1:] & (full[:-1] | (w.pal.bits()[w.a][:-1] & 255 == 15))      # air over a block or a bottom slab
        put = 0
        for (x0, y0, z0, x1, y1, z1), _m in boxes:
            sl = (slice(y0 - Y0, y1 - Y0 + 1), slice(z0 - Z0, z1 - Z0 + 1), slice(x0 - X0, x1 - X0 + 1))
            L, F = lv[sl].copy(), floor[sl]
            up = air[y0 - Y0 + 2:y1 - Y0 + 3, sl[1], sl[2]] & air[y0 - Y0 + 1:y1 - Y0 + 2, sl[1], sl[2]]
            c = F & up & (L < goal)
            yy, zz, xx = np.nonzero(c)
            order = np.argsort(L[yy, zz, xx] + .5 * noise.white(xx, yy, zz, 541))
            taken = []
            for i in order:
                q = (int(yy[i]), int(zz[i]), int(xx[i]))
                if any(abs(q[0] - t[0]) + abs(q[1] - t[1]) + abs(q[2] - t[2]) < 5 for t in taken):
                    continue
                taken.append(q)
                w.set(q[2] + x0, q[0] + y0 + 2, q[1] + z0, 'light[level=15]')
                put += 1
        if not put:
            break
