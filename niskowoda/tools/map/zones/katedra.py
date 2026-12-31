"""KATEDRA. A cathedral that lost its tower to a hermit crab: open to the sky, arena of the boss, landmark of both lanes.

Stories: the crab walked out through the rose window with the tower on its back, and the hole still has the outline of the
tower (north gable). Two saints on the breakwater side hold their catch. The votive ship under the south arch finally got its
water. The flood swept all pews into the north corners. The organ fell apart into two halves that kelp plays on. The clock on
the south gable stopped at six. The square where the tower stood is the only dry, clean piece of floor.

Everything curved is made with `sculpt`: shapes are evaluated on half blocks and written as blocks, slabs and stairs."""
import numpy as np
from nkmap import noise, Mix, Grad, By, Fam, World
from nkmap.layout import *
from nkmap.palette import P
from nkmap.states import db, occupancy_bits

NAME = 'katedra'
BOUNDS = (-26, 57, -37, -1, 111, 37)
ORDER = 60
BIOME = 'rynek'

N = 'niskowoda:'
# -- materials ---------------------------------------------------------------------------------------------------------
_c = lambda block, sub=None: Fam(block, N + 'cathedral_slab', N + 'cathedral_stairs', N + 'cathedral_wall', sub=sub)
SLATE = _c(Mix({N + 'cathedral_bricks': 5, N + 'cathedral_stone': 2}, 6, 401))
STONE = _c(N + 'cathedral_stone')
SHAFT = _c(N + 'cathedral_pillar')
CARVED = _c(N + 'cathedral_carved')
ROSETTE = _c(N + 'cathedral_rosette')
SALT = Fam(Mix({N + 'salt_brick': 6, N + 'salt_brick_cracked': 1.2, N + 'salt_brick_shells': .5}, 5, 402), N + 'salt_brick_slab', N + 'salt_brick_stairs', N + 'salt_brick_wall')
GREY = Fam(Mix({'stone_bricks': 5, 'cracked_stone_bricks': 1}, 5, 403), 'stone_brick_slab', 'stone_brick_stairs', 'stone_brick_wall')
WET = _c(Mix({N + 'cathedral_stone': 5, N + 'cathedral_bricks': 3, N + 'sea_moss': 1.3, N + 'mussel_bed': 1.2}, 4, 404))
TILE = Fam(N + 'roof_teal', N + 'roof_teal_slab', N + 'roof_teal_stairs')
PLUM = Fam(N + 'roof_plum', N + 'roof_plum_slab', N + 'roof_plum_stairs')
BRONZE = Fam('waxed_exposed_cut_copper', 'waxed_exposed_cut_copper_slab', 'waxed_exposed_cut_copper_stairs')
VERDI = Fam('waxed_weathered_cut_copper', 'waxed_weathered_cut_copper_slab', 'waxed_weathered_cut_copper_stairs')
TIMBER = Fam(N + 'timber_planks', N + 'timber_slab', N + 'timber_stairs', None, N + 'timber_fence')
HULL = Fam(N + 'hull_planks', N + 'hull_slab', N + 'hull_stairs')
IVORY = Mix({N + 'plaster_ivory': 3, N + 'plaster_ivory_peeled': 2}, 3, 405)


# -- sculpting on half blocks ------------------------------------------------------------------------------------------
def _candidates():
    out = [('block', '', 255), ('slab', '[type=bottom]', 15), ('slab', '[type=top]', 240)]
    n = 'minecraft:stone_brick_stairs'
    for shape in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
        for half in ('bottom', 'top'):
            for f in ('north', 'south', 'west', 'east'):
                p = dict(db.default(n), facing=f, half=half, shape=shape)
                out.append(('stairs', f'[facing={f},half={half},shape={shape}]', occupancy_bits(db.state_info(n, p)[0])[0]))
    return out


CAND = _candidates()


def _lut():
    t = np.zeros(256, np.int64)                      # 0 = nothing, i+1 = CAND[i]
    pop = [bin(i).count('1') for i in range(256)]
    for p in range(1, 256):
        best, bc = 0, pop[p] * 1.0
        for i, (_, _, b) in enumerate(CAND):
            c = pop[b & ~p] * 1.05 + pop[p & ~b] * 1.0
            if c < bc - 1e-9:
                best, bc = i + 1, c
        t[p] = best
    for p in (0b01010101, 0b10101010, 0b00110011, 0b11001100):    # upright half blocks do not exist: take the whole one
        t[p] = 1
    return t


LUT = _lut()


def sculpt(w, box, fn, fam, where=None, pick=None):
    """fn(X, Y, Z) -> bool on the centres of half-block cells (continuous coordinates) inside the inclusive block box.
    fam: one Fam, or a list of them with pick = a paint whose choice is the index into the list."""
    c = w._clip(w._norm(box))
    if c is None:
        return
    x0, y0, z0, x1, y1, z1 = c
    nx, ny, nz = x1 - x0 + 1, y1 - y0 + 1, z1 - z0 + 1
    X = (x0 + .25 + .5 * np.arange(2 * nx)).reshape(1, 1, -1)
    Y = (y0 + .25 + .5 * np.arange(2 * ny)).reshape(-1, 1, 1)
    Z = (z0 + .25 + .5 * np.arange(2 * nz)).reshape(1, -1, 1)
    m = np.broadcast_to(np.asarray(fn(X, Y, Z), bool), (2 * ny, 2 * nz, 2 * nx))
    bits = np.zeros((ny, nz, nx), np.int64)
    for k in range(8):
        bits |= m[(k >> 2) & 1::2, (k >> 1) & 1::2, k & 1::2].astype(np.int64) << k
    sel = LUT[bits]
    fams = fam if isinstance(fam, (list, tuple)) else [fam]
    which = None
    if len(fams) > 1:
        yy, zz, xx = np.meshgrid(np.arange(y0, y1 + 1), np.arange(z0, z1 + 1), np.arange(x0, x1 + 1), indexing='ij')
        which = np.asarray(pick.pick(xx, yy, zz))
    for fi, f in enumerate(fams):
        for i in np.unique(sel):
            if i == 0:
                continue
            q = sel == i
            if which is not None:
                q = q & (which == fi)
            if not q.any():
                continue
            kind, suffix, _ = CAND[i - 1]
            b = f.block if kind == 'block' else getattr(f, kind) + suffix
            w.put(c, lambda X, Y, Z: q[Y - y0, Z - z0, X - x0], b, where)


def rise_pick(y0, y1, n=3, seed=5, wobble=.12):
    """index 0..n-1 from the wet base to the salt-bleached top"""
    return Grad(list(range(n)), y0, y1, 'y', wobble, 7, seed)


# -- shapes (continuous coordinates) -----------------------------------------------------------------------------------
def bx(X, Y, Z, x0, x1, y0, y1, z0, z1):
    return (X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (Z > z0) & (Z < z1)


def ogive(U, V, hw, spring, rise):
    """Opening of a pointed arch around U = 0."""
    return (np.abs(U) <= hw) & (V <= spring + World.arch_profile(U, hw, 'pointed', rise))


def band(U, V, hw, spring, rise, a, b):
    """Stone between offsets a and b outside that opening."""
    return ogive(U, V, hw + b, spring, rise + b) & ~ogive(U, V, hw + a, spring, rise + a)


def ell(X, Y, Z, cx, cy, cz, rx, ry, rz):
    return ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 + ((Z - cz) / rz) ** 2 <= 1


def capsule(X, Y, Z, a, b, r0, r1=None):
    r1 = r0 if r1 is None else r1
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1)
    r = r0 + (r1 - r0) * t
    return (X - a[0] - t * d[0]) ** 2 + (Y - a[1] - t * d[1]) ** 2 + (Z - a[2] - t * d[2]) ** 2 <= r * r


def bell_shape(X, Y, Z, cx, y0, cz, r, h):
    """A church bell: flared lip, waist, round shoulder."""
    t = (Y - y0) / h
    prof = np.where(t < .12, 1.0, np.where(t < .3, .86, np.where(t < .7, .72, .72 * np.sqrt(np.clip(1 - ((t - .7) / .3) ** 2, 0, 1)))))
    return (t > 0) & (t < 1) & (np.hypot(X - cx, Z - cz) <= r * prof)


def bell(w, cx, y0, cz, r, h, fam=None):
    q = int(np.ceil(r))
    sculpt(w, (cx - q, y0, cz - q, cx + q, y0 + h, cz + q), lambda X, Y, Z: bell_shape(X, Y, Z, cx, y0, cz, r, h), fam or BRONZE)
    w.fill(cx - .1, y0 - 1, cz - .1, cx - .1, y0 - 1, cz - .1, 'waxed_weathered_copper_chain')


def rose(U, Y, cy=93.):
    """-> lead, glass of the broken rose window. The hole in it is the outline of the bell tower that left through it."""
    V = Y - cy
    r = np.hypot(U, V)
    d = (np.degrees(np.arctan2(U, V)) + 375) % 30 - 15
    lat = r * np.sin(np.radians(15 - np.abs(d)))
    q = np.hypot(r * np.sin(np.radians(d)), r * np.cos(np.radians(d)) - 8.1)
    lead = ((r > 1.8) & (r <= 2.8)) | ((lat < .48) & (r > 2.6) & (r < 7)) | ((q > 1.5) & (q <= 2.2) & (r > 5.4) & (r < 10.4))
    a = np.abs(U)
    hole = ((a < 7.6) & (Y < 85.2)) | ((a < 5) & (Y < 88)) | ((Y >= 88) & (a < 6.4 * (1 - (Y - 88) / 6)))
    return lead & ~hole, (r < 10.4) & ~hole, hole, r


# ----------------------------------------------------------------------------------------------------------------------
def build(w, rng):
    x0, z0, z1 = -24, -25, 18
    w.clear(x0, RYNEK, z0, -1, 110, z1)
    floors(w)
    west_wall(w)
    piers(w)
    arches(w)
    south_front(w)
    forecourt(w)
    great_stair(w)
    north_front(w)
    turrets(w)
    organ(w)
    pews(w)
    sinkhole(w)
    ship(w)


def floors(w):
    y = RYNEK - 1
    wet = Mix({N + 'paving': 4, N + 'cobbles': 1.2}, 7, 411)
    dry = Mix({N + 'paving_large': 1}, 6, 412)
    w.fill(-24, y, -25, -1, y, 18, wet)

    def current(X, Z):
        """Arms of a whirl around the bell, disturbed a little by noise."""
        dx, dz = X + .5, Z - .5 + .5
        r = np.hypot(dx, dz)
        th = np.arctan2(dz, dx)
        n = noise.fbm(X, 0, Z, 9, 2, 413)
        return np.sin(4 * th + r * .42 + 3 * (n - .5)), r
    w.put((-24, y, -23, -1, y, 16), lambda X, Y, Z: (current(X, Z)[0] > .15) & (current(X, Z)[1] < 23), dry)
    # the square of the tower: dry and clean, with the prints of its four corner piers
    w.fill(-8, y, -8, -1, y, 8, N + 'paving_large')
    w.put((-8, y, -8, -1, y, 8), lambda X, Y, Z: (X < -6) | (Z < -6) | (Z > 6), N + 'salt_brick')
    w.put((-8, y, -8, -1, y, 8), lambda X, Y, Z: (X < -6) & ((Z < -6) | (Z > 6)), N + 'cathedral_stone')

    # a bell of 9 x 11 tiles, read from the south door
    def bellmask(X, Z, grow=0):
        u, v = np.abs(X + .5), 5.5 - (Z + .5)
        h = np.where(v < 1, 5.0, np.where(v < 2, 4.2, np.where(v < 6, 3.4, np.where(v < 8, 3.4 - (v - 6) * .9, 1.0))))
        return (v > 0) & (v < 10) & (u < h + grow)
    w.put((-6, y, -6, -1, y, 6), lambda X, Y, Z: bellmask(X, Z), N + 'cobbles')
    w.put((-6, y, -6, -1, y, 6), lambda X, Y, Z: bellmask(X, Z, -1) & (Z < 4), N + 'salt_brick')
    # sand that the sea forgot along the walls
    w.put((-21, y, -23, -9, y, 15), lambda X, Y, Z: noise.fbm(X, 0, Z, 6, 2, 415) > .60 + .035 * (X + 21), Mix({N + 'sea_sand': 3, N + 'shell_sand': 1}, 4, 416))


# -- west side: aisle wall, buttresses, transept gable ---------------------------------------------------------------------
Z_BUT = (-19, -10, 6, 14)
WINDOWS = (-13.5, 2.5, 10.5)


def west_wall(w):
    fams = [WET, SLATE, SLATE, GREY, SALT]

    def top(Z):
        n = noise.fbm(0, 0, Z, 5, 2, 420)
        t = np.full(np.shape(Z), 81.0)
        t = np.where((Z > 8) & (Z < 14), 77.5 + 5 * n, t)
        t = np.where((Z > -24) & (Z < -19), 79 + 4 * n, t)
        return t

    def wall(X, Y, Z):
        body = (X > -24) & (X < -21) & (Y > 64) & (Y < top(Z))
        # recessed panels outside and inside, buttress to buttress
        for a, b in ((-17, -10), (8, 14)):
            body &= ~((X < -23.0) & (Z > a + .5) & (Z < b - .5) & (Y > 69) & (Y < 78.5))
        for a, b in ((-16, -11), (-8, 4), (7, 12)):
            body &= ~((X > -22.0) & (Z > a) & (Z < b) & (Y > 70) & (Y < 78))
        for c in WINDOWS:
            body &= ~(ogive(Z - c, Y, 1.5, 75, 3) & (Y > 68))
            body &= ~((X < -23) & ogive(Z - c, Y, 2.5, 75, 4) & (Y > 67.5))
            body |= (X < -23) & (X > -24) & (np.abs(Z - c) < 2.5) & (Y > 66) & (Y < 67.5 + (X + 24) * .8)
        return body & ~(ogive(Z + 3, Y, 3, 69, 3.6) & (Y > 64))
    sculpt(w, (-24, 64, -25, -22, 90, 18), wall, fams, pick=rise_pick(63, 84, 5, 421))
    # cornice: upside-down steps outside and inside, coping of salt
    def cornice(X, Y, Z):
        out = ((X > -25) & (X < -24) & (Y > 79 + (-24 - X) * 0) & (Y > 79 + (-24 - X)) & (Y < 81))
        inn = ((X > -21) & (X < -20) & (Y > 79 + (X + 21)) & (Y < 81))
        return (out | inn) & (top(Z) > 80.5) & (Z > -21) & (Z < 14)
    sculpt(w, (-25, 79, -21, -20, 81, 14), cornice, SALT, where='air')

    # transept gable over the door: shoulders at 84, steps up to 99, one great window
    c = -1.0

    def gable(X, Y, Z):
        d = np.abs(Z - c)
        t = 99 - 2.5 * np.floor(d / 1.5)
        body = (X > -24) & (X < -22) & (Y > 79) & (Y < t) & (d < 8.6)
        body &= ~(ogive(Z - c, Y, 4, 85, 6) & (Y > 80.5))
        body &= ~((X < -23) & ogive(Z - c, Y, 5, 85, 7) & (Y > 79.5))
        for k in (1, 2, 3):                      # blind niches stepping up with the gable
            body &= ~((X < -23) & (np.abs(d - 2.1 * k) < .55) & (Y > 93.5 - 1.5 * k + 0) & (Y < 96.8 - 2.6 * k) & (Y > 0))
        return body
    sculpt(w, (-24, 79, -10, -23, 100, 8), gable, [SLATE, GREY, SALT], pick=rise_pick(80, 101, 3, 422))
    w.put((-24, 95, -10, -24, 111, 8), lambda X, Y, Z: False & (Y > 0) | (np.abs(Z + .5 - c) < 0), SALT.block)
    # copings of the steps
    for k in range(6):
        t = 99 - 2.5 * k
        lo, hi = 1.5 * k, 1.5 * (k + 1)
        sculpt(w, (-25, 80, -11, -22, 101, 9), lambda X, Y, Z: (X > -24.5) & (X < -21.5) & (np.abs(Z - c) < hi) & (np.abs(Z - c) > lo - .01) & (Y > t) & (Y < t + .5), SALT)
    # tracery of the great window, the middle light is torn out
    def trac(X, Y, Z):
        u = Z - c
        q = ogive(u, Y, 4, 85, 6) & (Y > 80.5)
        bars = (np.abs(np.abs(u) - 1.6) < .5) & (Y < 87.2)
        arcs = band(np.abs(u) - 2.8, Y, 1.0, 85.5, 1.4, 0, .6) | ((np.hypot(u, Y - 88.0) > 1.3) & (np.hypot(u, Y - 88.0) < 2.1))
        return q & (bars | arcs) & (X > -23) & (X < -22) & ~((np.abs(u) < 1.2) & (Y < 86))
    sculpt(w, (-23, 80, -6, -23, 92, 3), trac, SHAFT)
    w.put((-23, 81, -5, -23, 91, 3), lambda X, Y, Z: ogive(Z + .5 - c, Y + .5, 4, 85, 6) & (np.abs(Z + .5 - c) > 2.0 - (Y - 86.5) * .6), By(lambda x, y, z: (y > 86).astype(int), [N + 'stained_glass_wave', N + 'stained_glass_bell']), 'air')
    # panes that stayed in the lancets
    for c2 in WINDOWS:
        w.put((-23, 74, int(c2 - 1.5), -23, 79, int(c2 + 1.4)), lambda X, Y, Z: ogive(Z + .5 - c2, Y + .5, 1.5, 75, 3), N + 'stained_glass_wave', 'air')

    # west door: two orders of a pointed arch in patina, carved frieze
    sculpt(w, (-25, 64, -9, -21, 80, 2), lambda X, Y, Z: (X > -25) & (X < -24) & (Y > 64) & band(Z + 3, Y, 3, 69, 3.6, 1, 2), SALT)
    sculpt(w, (-24, 64, -9, -21, 80, 2), lambda X, Y, Z: (X > -24) & (X < -21) & (Y > 64) & band(Z + 3, Y, 3, 69, 3.6, 0, 1), VERDI)
    w.fill(-25, 74, -7, -25, 74, 0, CARVED.block, where='air')
    sculpt(w, (-25, 74, -9, -25, 80, 2), lambda X, Y, Z: (Y > 74.9) & (Y < 80 - np.abs(Z + 3) * 1.1) & (X > -25), GREY)
    w.set(-25, 76, -4, N + 'cathedral_rosette'), w.set(-25, 76, -3, N + 'cathedral_rosette')

    # buttresses: set-offs, gabled heads, pinnacles
    for k, z in enumerate(Z_BUT):
        cz = z + 1.0
        hi = (88, 90, 90, 82)[k]
        def but(X, Y, Z):
            q = (np.abs(Z - cz) < 1) & (X < -24) & (Y > 64)
            s = (Y < 73) | ((Y < hi - 6) & (X > -26 + np.clip(Y - 73, 0, .5))) | ((Y < hi) & (X > -25 - np.clip(hi - 5 - Y, 0, 1)))
            return q & s
        sculpt(w, (-26, 64, z, -25, hi, z + 1), but, [WET, SLATE, SLATE, GREY, SALT], pick=rise_pick(63, 90, 5, 423 + k))
        sculpt(w, (-26, 72, z - 1, -24, 74, z + 2), lambda X, Y, Z: (Y > 72.5) & (Y < 73.5) & (np.abs(Z - cz) < 1.5) & (X > -26), SALT, where='air')
        pinnacle(w, -24.0, cz, hi - 3, 8 if k < 3 else 5)


def pinnacle(w, cx, cz, y, h, r=1.0):
    """Square shaft, four little gables, slim spire."""
    q = int(np.ceil(r + 1))
    def m(X, Y, Z):
        a, b = np.abs(X - cx), np.abs(Z - cz)
        d = np.maximum(a, b)
        base = (Y < y + 2.5) & (d < r)
        head = (Y >= y + 2.5) & (Y < y + 3.5) & (d < r + .5)
        t = (Y - y - 3.5) / h
        spire = (t >= 0) & (t < 1) & (np.maximum(d, (a + b) * .75) < (r + .1) * (1 - t) + .12)
        return (Y > y) & (base | head | spire)
    sculpt(w, (cx - q, y, cz - q, cx + q - 1, y + 4 + h, cz + q - 1), m, [SLATE, SALT], pick=By(lambda X, Y, Z: (Y >= y + 2).astype(int), [0, 1]))


# -- nave piers with their clusters of shafts ----------------------------------------------------------------------------
PIERS = {-18: 96, -10: 95, 5: 95, 13: 69}


def piers(w):
    for zc, h in PIERS.items():
        z = zc - 1
        w.fill(-17, 64, z - 1, -13, 64, z + 3, WET.block)
        w.fill(-17, 65, z - 1, -13, 65, z + 3, N + 'cathedral_slab')
        w.fill(-16, 64, z, -14, 65, z + 2, STONE.block)
        # a cross of pillars with a thin shaft in every corner
        w.fill(-15, 66, z, -15, h - 1, z + 2, SHAFT.block), w.fill(-16, 66, z + 1, -14, h - 1, z + 1, SHAFT.block)
        for x in (-16, -14):
            for zz in (z, z + 2):
                w.fill(x, 66, zz, x, min(h, 83) - 1, zz, N + 'cathedral_wall[up=true,north=none,south=none,east=none,west=none]')
        w.fill(-15, 66, z, -15, 67, z + 2, SLATE.block), w.fill(-16, 66, z + 1, -14, 67, z + 1, SLATE.block)
        if h < 80:
            continue
        ring(w, -14.5, zc + .5, 74, 1.5)
        capital(w, -14.5, zc + .5, 81)


def ring(w, cx, cz, y, r):
    sculpt(w, (cx - 3, y, cz - 3, cx + 2, y, cz + 2), lambda X, Y, Z: (np.maximum(np.abs(X - cx), np.abs(Z - cz)) < r + .5) & (Y < y + .5), SALT, where='air')


def capital(w, cx, cz, y):
    def m(X, Y, Z):
        d = np.maximum(np.abs(X - cx), np.abs(Z - cz))
        r = 1.5 + np.clip((Y - y - 1) * .5, 0, 1)
        return (d < r) & (Y < y + 3) & (Y > y) & (np.abs(X - cx) + np.abs(Z - cz) < 2 * r - .4)
    sculpt(w, (cx - 3, y, cz - 3, cx + 2, y + 2, cz + 2), m, [CARVED, SALT], pick=By(lambda X, Y, Z: (Y >= y + 1).astype(int), [0, 1]))
    sculpt(w, (cx - 3, y + 3, cz - 3, cx + 2, y + 3, cz + 2), lambda X, Y, Z: (np.maximum(np.abs(X - cx), np.abs(Z - cz)) < 2.5) & (Y < y + 3.5), SALT)


def rib(w, zc, hw, spring, rise, keep=None, thick=(0, 1.3, 2.8), fams=(SALT, SLATE)):
    """Transverse arch of two orders: a slim pale rib below, the broad slate arch above it. keep(X, Y) limits it."""
    k = keep or (lambda X, Y: True)
    a, b, c = thick
    box = (-hw - 4, spring, zc - 1, -1, spring + rise + 5, zc + 1)
    sculpt(w, box, lambda X, Y, Z: band(X, Y, hw, spring, rise, b - .3, c) & k(X, Y), [SLATE, GREY], where='air', pick=rise_pick(spring, spring + rise + 6, 2, 431 + zc))
    sculpt(w, box, lambda X, Y, Z: band(X, Y, hw, spring, rise, a, b) & (np.abs(Z - zc - .5) < .5) & k(X, Y), fams[0], where='air')


def arches(w):
    jag = lambda X, Y, z: noise.fbm(X, Y, z, 3, 2, 441)
    rib(w, -18, 13, 84, 14)
    rib(w, 5, 13, 84, 14)
    rib(w, -10, 13, 84, 14, keep=lambda X, Y: np.abs(X) > 5.5 + 3 * jag(X, Y, -10) + (Y - 92) * .12)
    # piers go on above the capitals
    for zc in (-18, -10, 5):
        w.fill(-16, 85, zc - 1, -14, PIERS[zc] - 1, zc + 1, SLATE.block, where=['air', 'niskowoda:cathedral_pillar', 'niskowoda:cathedral_wall'])
        pinnacle(w, -14.5, zc + .5, PIERS[zc] - 1, 7, 1.5)
    # choir bay between the first two piers: arcade, clerestory window with its glass, gable
    c = -13.5

    def bay(X, Y, Z):
        u = Z - c
        q = (np.abs(u) < 2.5) & (Y > 74) & (Y < 95.5 - np.abs(u) * 1.0)
        q &= ~ogive(u, Y, 2.5, 75, 4)
        q &= ~(ogive(u, Y, 1.5, 88, 3) & (Y > 83.5))
        return q & (np.abs(X + 14.5) < .5 + .5 * band(u, Y, 2.5, 75, 4, 0, 1) + .5 * ((Y > 81.5) & (Y < 82.5)))
    sculpt(w, (-16, 74, -16, -14, 96, -12), bay, [SLATE, GREY], where='air', pick=rise_pick(76, 97, 2, 442))
    w.put((-15, 84, -15, -15, 91, -13), lambda X, Y, Z: ogive(Z + .5 - c, Y + .5, 1.5, 88, 3), N + 'stained_glass_bell', 'air')
    # crossing arch along the nave: both ends stand, the middle left with the tower
    c = -2.0
    sculpt(w, (-16, 84, -9, -14, 97, 4), lambda X, Y, Z: band(Z - c, Y, 6, 84, 8, 0, 2.2) & ((Z < c - 1.5 - 2 * jag(0, Y, Z)) | (Z > c + 3.2 + 2 * jag(0, Y, Z))), [SLATE, GREY], where='air', pick=rise_pick(84, 96, 2, 443))
    # south bay: only the first stones of its arch are left
    sculpt(w, (-15, 75, 7, -15, 82, 11), lambda X, Y, Z: ogive(Z - 9.5, Y, 4, 75, 6) & ~ogive(Z - 9.5, Y, 2.5, 75, 4) & (Z < 8.6 + jag(1, Y, Z)), SLATE, where='air')
    # flying buttresses over the aisle
    for zc in (-18, -10, 5):
        def fly(X, Y, Z):
            s = np.clip((X + 24.5) / 8.5, 0, 1)
            under = 82 + 10 * np.sqrt(np.clip(1 - (1 - s) ** 2, 0, 1))
            over = 86.5 + 8 * s
            return (X > -24.5) & (X < -15.5) & (Y > under) & (Y < over)
        sculpt(w, (-25, 82, zc, -16, 96, zc), fly, [SLATE, SALT], where='air', pick=By(lambda X, Y, Z: (Y > 85.6 + 8 * np.clip((X + 24.5) / 8.5, 0, 1) - .8).astype(int), [0, 1]))


# -- south front: portal, stepped gable, the clock that stopped at six ------------------------------------------------------
def south_front(w):
    def body(X, Y, Z):
        a = np.abs(X)
        t = np.where(a < 10, 107 - 3 * np.floor(a / 1.7), np.where(a < 20, 85 + 3 * noise.fbm(X, 0, 3, 4, 2, 451) - (a - 10) * .3, 82))
        q = (Y > 64) & (Y < t) & (Z > 16) & (Z < 19) & (a < 24)
        q &= ~((a > 10) & (Z < 17))
        q &= ~((Y > 90) & (Z < 17))
        q &= ~ogive(X, Y, 6, 78, 9)
        q &= ~((Z > 18) & ogive(X, Y, 7, 78, 10.2))
        # tall blind niches in the flanks
        for c in (-13.5, -18):
            q &= ~((Z > 18) & ogive(X - c, Y, 1.5, 76, 2.5) & (Y > 69))
        for k in (1, 2, 3):                                        # and in the gable, stepping up
            q &= ~((Z > 18) & ogive(np.abs(a - 2.55 * k - 1.2), Y, .8, 98.5 - 3.2 * k, 1) & (Y > 91.5 - (k == 3) * 1.5))
        return q
    sculpt(w, (-24, 64, 16, -1, 108, 18), body, [WET, SLATE, SLATE, GREY, SALT], pick=rise_pick(62, 106, 5, 452))
    # copings of the steps
    for k in range(6):
        t = 107 - 3 * k
        sculpt(w, (-11, 88, 16, -1, 109, 19), lambda X, Y, Z: (np.abs(X) < 1.7 * (k + 1)) & (np.abs(X) > 1.7 * k - .01) & (Y > t) & (Y < t + .5) & (Z > 16.5) & (Z < 19.5), SALT)
    # plaster in the blind niches
    w.fill(-19, 69, 17, -12, 79, 17, IVORY, where=N + 'cathedral*')
    # portal: pale ribs, slate orders, a patina ring inside
    sculpt(w, (-10, 64, 16, -1, 92, 18), lambda X, Y, Z: band(X, Y, 6, 78, 9, 0, 1) & (Z > 16) & (Z < 18), SALT)
    sculpt(w, (-10, 64, 19, -1, 92, 19), lambda X, Y, Z: band(X, Y, 6, 78, 9, 1, 2.2) & (Z < 20) & (Y > 64), SALT)
    # clock
    cy = 94.0
    face = lambda X, Y: np.hypot(X, Y - cy)
    w.put((-4, 90, 18, -1, 98, 18), lambda X, Y, Z: face(X + .5, Y + .5) < 3.2, N + 'plaster_ivory')
    sculpt(w, (-5, 89, 18, -1, 99, 19), lambda X, Y, Z: (face(X, Y) < 4.3) & (face(X, Y) > 3.2), BRONZE)
    w.fill(-1, 94, 19, -1, 96, 19, N + 'timber_beam', where='air')
    w.fill(-1, 92, 19, -1, 93, 19, N + 'timber_beam', where='air')


# -- south forecourt and the ramp to the canal ----------------------------------------------------------------------------
def forecourt(w):
    rf = Fam(N + 'paving', N + 'paving_slab', N + 'paving_stairs', sub=N + 'cathedral_stone')
    w.fill(-24, RYNEK - 1, 19, -1, RYNEK - 1, 24, Mix({N + 'paving': 3, N + 'paving_large': 2}, 7, 461))
    w.clear(-6, KANAL, 25, -1, 73, 37)
    w.surface(-6, 25, -1, 36, lambda X, Z: 64 - (Z - 25) / 2, rf, base=KANAL - 1)
    w.fill(-7, KANAL, 25, -7, RYNEK - 1, 30, P['kanal.quay'])
    for z in range(25, 31):
        w.set(-7, RYNEK, z, SLATE.block), w.set(-7, RYNEK + 1, z, N + 'salt_brick_slab')
    altar(w, 21.5, 64)
    # bell yoke: a pier on each side with a timber arm
    w.fill(-10, 64, 21, -9, 75, 22, SLATE.block)
    sculpt(w, (-11, 64, 20, -8, 78, 23), lambda X, Y, Z: ((Y < 65.5) | ((Y > 75) & (Y < 76.5))) & (np.maximum(np.abs(X + 9), np.abs(Z - 22)) < 1.5), SALT, where='air')
    w.fill(-10, 74, 21, -5, 74, 22, N + 'timber_beam[axis=x]', where='air')


def altar(w, zc, y):
    """The floor in front of the bells: a round of mosaic."""
    c = zc
    w.put((-4, y - 1, int(c - 4), -1, y - 1, int(c + 4)), lambda X, Y, Z: np.hypot(X + .5, Z + .5 - c) < 3.2, N + 'salt_brick')
    w.put((-4, y - 1, int(c - 4), -1, y - 1, int(c + 4)), lambda X, Y, Z: np.hypot(X + .5, Z + .5 - c) < 2.3, N + 'mosaic_currents')
    w.put((-4, y - 1, int(c - 4), -1, y - 1, int(c + 4)), lambda X, Y, Z: np.hypot(X + .5, Z + .5 - c) < 1.2, N + 'mosaic_bell[facing=south]')


# -- the great stair from the nave up to the breakwater ----------------------------------------------------------------------
def prof(Z):
    return 64 + ((Z < -10) * (-10 - Z).clip(0, 12) + (Z < -25) * (-25 - Z).clip(0, 12)) / 2


def great_stair(w):
    w.clear(-7, RYNEK, -36, -1, FALO + 24, -11)
    edge = Fam(N + 'salt_brick', N + 'salt_brick_slab', N + 'salt_brick_stairs', sub=N + 'cathedral_stone')
    mid = Fam(N + 'paving_large', N + 'paving_slab', N + 'paving_stairs', sub=N + 'cathedral_stone')
    w.surface(-7, -36, -1, -11, lambda X, Z: prof(Z), edge, base=RYNEK)
    w.surface(-4, -36, -1, -11, lambda X, Z: prof(Z), mid, base=RYNEK)
    for zz in range(-36, -10):                        # side walls: 1.5 above the steps
        f = float(prof(np.array([zz + .5]))[0])
        w.fill(-8, RYNEK, zz, -8, int(f), zz, SLATE.block)
        w.set(-8, int(f) + 1, zz, N + ('salt_brick' if f % 1 else 'salt_brick_slab'))
    # vaulted underpass: north-west market <-> north-east market
    w.tunnel(-8, -34, -1, -29, RYNEK, 4, 'x', 'round', 2, band=SLATE.block, where='solid')
    w.fill(-8, RYNEK - 1, -34, -1, RYNEK - 1, -29, N + 'paving')
    w.prop(-1, RYNEK + 5, -32, 'lantern', hanging='true')
    altar(w, -23.5, 70)


# -- north front: the rose, the saints, the bells -----------------------------------------------------------------------------
def north_front(w):
    door = lambda X, Y: (np.abs(X) < 8) & (Y < 86)

    def body(X, Y, Z):
        a = np.abs(X)
        t = np.where(a < 13, np.minimum(112 - 1.214 * a, 111), 84 + (19 - a) * 1.6)
        t = np.where(a < 3.2, 107.5 + noise.fbm(X, 0, 0, 2, 2, 471) * 1.5, t)
        q = (Y > 64) & (Y < t) & (Z > -25) & (Z < -23) & (a < 20)
        r = rose(X, Y)[3]
        q &= ~((r < 10.4) & (Y > 80)) & ~door(X, Y) & ~((r < 12) & (a < 7.6) & (Y < 88))
        q &= ~(ogive(a - 16, Y, 2, 78, 4) & (Y > 71))                       # aisle window
        q &= ~((Z < -24) & ogive(a - 16, Y, 2.8, 78, 5) & (Y > 70.4))
        return q
    sculpt(w, (-20, 64, -25, -1, 111, -24), body, [WET, SLATE, SLATE, SLATE, GREY, SALT], pick=rise_pick(62, 113, 6, 472))
    # rings of the rose, one step out on both sides
    def rings(X, Y, Z):
        lead, _, hole, r = rose(X, Y)
        return (r > 10.4) & (r < 12) & ~hole & ((np.abs(X) > 7.6) | (Y > 88))
    sculpt(w, (-13, 80, -26, -1, 106, -26), rings, SALT)
    sculpt(w, (-13, 80, -23, -1, 106, -23), lambda X, Y, Z: rings(X, Y, Z) & (rose(X, Y)[3] < 11.4), SALT)
    sculpt(w, (-12, 80, -24, -1, 106, -24), lambda X, Y, Z: rose(X, Y)[0], SHAFT)
    def glass(x, y, z):
        r = np.hypot(x + .5, y + .5 - 93)
        return np.where(r < 2.4, 2, np.where(r < 6.6, 1, np.where((r > 9.3) | (np.abs(r - 8.1) > 1.3), 0, 2)))
    w.put((-11, 80, -25, -1, 104, -25), lambda X, Y, Z: rose(X + .5, Y + .5)[1] & (rose(X + .5, Y + .5)[3] < 10.6), By(glass, [N + 'stained_glass_wave', N + 'stained_glass_bell', N + 'stained_glass_moon']), 'air')
    # raking cornice of the gable
    def rake(X, Y, Z):
        a = np.abs(X)
        g = 112 - 1.214 * a
        return (a < 13.6) & (a > 3.4) & (Y > g - .6) & (Y < g + .6) & (Z > -26) & (Z < -23)
    sculpt(w, (-14, 94, -26, -1, 111, -24), rake, SALT)
    # jambs: shafts, and the bells of the north altar on their arms
    for z in (-26,):
        w.fill(-9, 72, z, -9, 80, z, SHAFT.block)
    pinnacle(w, -13.5, -24.0, 93, 10, 1.5)
    w.fill(-9, 80, -25, -6, 80, -24, N + 'timber_beam[axis=x]')
    w.fill(-7, 79, -25, -7, 79, -25, 'waxed_weathered_copper_chain')
    bell(w, -7.0 + .5, 76, -24.5 + .0, 1.5, 3)
    saint(w, -11.0, 72, -27.0)


def saint(w, cx, y, cz, fish=1):
    """Twelve blocks of saint on a console, holding the catch of the day."""
    # console
    sculpt(w, (cx - 4, y - 5, cz - 3, cx + 3, y - 1, cz + 2), lambda X, Y, Z: (np.hypot(X - cx, (Z - cz - 1) * 1.1) < 2.6 * np.clip((Y - y + 5.5) / 5, 0, 1) ** .6) & (Z < cz + 2), [SLATE, SALT], pick=By(lambda X, Y, Z: (Y >= y - 1).astype(int), [0, 1]), where='air')

    def robe(X, Y, Z):
        t = (Y - y) / 8.0
        rx = np.where(t < .1, 2.1, 1.75 - .35 * t + .55 * np.clip(t - .75, 0, 1) * 2)
        body = (t > 0) & (t < 1.02) & (((X - cx) / rx) ** 2 + ((Z - cz) / (rx * .72)) ** 2 <= 1)
        sleeve = capsule(X, Y, Z, (cx - 1.7, y + 7.2, cz), (cx - 1.9, y + 5.0, cz - 1.2), .85) | capsule(X, Y, Z, (cx + 1.7, y + 7.2, cz), (cx + 1.9, y + 5.0, cz - 1.2), .85)
        return body | sleeve
    sculpt(w, (cx - 4, y, cz - 3, cx + 3, y + 8, cz + 2), robe, SALT, where='air')
    sculpt(w, (cx - 3, y + 8, cz - 2, cx + 2, y + 11, cz + 1), lambda X, Y, Z: ell(X, Y, Z, cx, y + 9.4, cz, 1.15, 1.5, 1.1), SALT, where='air')
    # halo
    sculpt(w, (cx - 3, y + 7, cz + 1, cx + 2, y + 13, cz + 1), lambda X, Y, Z: (np.hypot(X - cx, Y - y - 9.8) < 2.5) & (np.hypot(X - cx, Y - y - 9.8) > 1.5), BRONZE, where='air')
    # fish
    sculpt(w, (cx - 5, y + 3, cz - 3, cx + 4, y + 7, cz - 1), lambda X, Y, Z: ell(X, Y, Z, cx - .4, y + 4.9, cz - 1.7, 2.9, 1.15, .8) | ((X > cx + 2.0) & (X < cx + 3.6) & (np.abs(Y - y - 4.9) < (X - cx - 1.6) * .8) & (np.abs(Z - cz + 1.7) < .5)), TILE)


# -- turrets on the four corners ----------------------------------------------------------------------------------------------
def turrets(w):
    cx, cz = -21.5, -22.5
    def oct_(X, Z, r, cx, cz):
        a, b = np.abs(X - cx), np.abs(Z - cz)
        return np.maximum(np.maximum(a, b), (a + b) * .72) < r
    # north: open belfry with the skeleton of a spire
    def t1(X, Y, Z):
        o, i = oct_(X, Z, 2.6, cx, cz), oct_(X, Z, 1.5, cx, cz)
        shell = o & ~i & (Y > 78) & (Y < 93)
        win = ((np.abs(X - cx) < .9) | (np.abs(Z - cz) < .9)) & (Y > 84.5) & (Y < 90.8 - np.minimum(np.abs(X - cx), np.abs(Z - cz)))
        floor = o & (Y > 82) & (Y < 83.5)
        return (shell & ~win) | floor
    sculpt(w, (-25, 78, -26, -19, 93, -20), t1, [SLATE, SLATE, GREY], pick=rise_pick(78, 95, 3, 481))
    for y in (83, 92):
        sculpt(w, (-25, y, -26, -18, y, -19), lambda X, Y, Z: oct_(X, Z, 3.1, cx, cz) & ~oct_(X, Z, 2.2, cx, cz) & (Y > y + .5 * (y < 90)), SALT)
    def spire(X, Y, Z):
        t = (Y - 93) / 15.0
        r = 2.9 * (1 - t)
        a, b = np.abs(X - cx), np.abs(Z - cz)
        return (t > 0) & (t < 1) & (np.maximum(a, b) < r + .3) & (np.maximum(a, b) > r - .75) & ((np.abs(a - b) < .9) | (np.abs((Y - 93) % 4 - .5) < .5))
    sculpt(w, (-25, 93, -26, -19, 108, -20), spire, SALT)
    sculpt(w, (-25, 93, -26, -19, 98, -20), lambda X, Y, Z: (np.maximum(np.abs(X - cx), np.abs(Z - cz)) < 3.1 - (Y - 93) * .2) & (np.maximum(np.abs(X - cx), np.abs(Z - cz)) > 2.2 - (Y - 93) * .2) & (Y < 93.5 + 4.5 * noise.fbm(X, 0, Z, 3, 2, 482)), PLUM, where='air')
    # south: a broken drum
    cz2 = 16.5
    def t2(X, Y, Z):
        o, i = oct_(X, Z, 2.6, cx, cz2), oct_(X, Z, 1.5, cx, cz2)
        return o & ~i & (Y > 78) & (Y < 87 + 7 * noise.fbm(X, 0, Z, 4, 2, 483)) & ~((np.abs(X - cx) < .6) & (Y > 83) & (Y < 87))
    sculpt(w, (-25, 78, 13, -19, 94, 19), t2, [SLATE, GREY, SALT], pick=rise_pick(78, 95, 3, 484))


# -- organ: two halves left and right of the portal -----------------------------------------------------------------------------
def organ(w):
    # loft on brackets, resting on the stump of the last pier
    w.fill(-17, 69, 12, -8, 69, 15, N + 'hull_planks')
    w.fill(-17, 69, 12, -8, 69, 12, N + 'hull_trim')
    for x in (-17, -8):
        w.fill(x, 68, 15, x, 68, 15, N + 'hull_stairs[facing=south,half=top]', where='air')
    w.fill(-17, 70, 15, -8, 74, 15, N + 'hull_planks')
    for x in range(-17, -8, 3):
        w.fill(x, 70, 14, x, 75, 14, N + 'hull_rib')
    hs = {-17: 84, -16: 87, -15: 90, -14: 87, -13: 84, -12: 82, -11: 83, -10: 86, -9: 89, -8: 85}
    for x, h in hs.items():
        z = 15 if x in (-17, -13, -12, -11, -8) else 14
        fam = 'waxed_exposed_copper' if x % 2 else 'waxed_weathered_copper'
        w.fill(x, 75, 15, x, h - 1, 15, fam)
        if z == 14:
            w.fill(x, 75, 14, x, h, 14, fam)
        w.set(x, 76, z, 'waxed_exposed_chiseled_copper')


def pews(w):
    """All pews of the choir, stacked by the flood in the corner. 1.5 high at the rim, up to 5 at the walls."""
    pass


def sinkhole(w):
    w.clear(-21, 57, 9, -17, RYNEK + 1, 13)
    y = RYNEK - 1
    w.put((-22, y, 8, -16, y, 14), None, N + 'roof_teal', 'solid')
    w.clear(-21, 57, 9, -17, RYNEK + 1, 13)
    w.walls(-22, 58, 8, -16, y - 1, 14, Grad([N + 'crypt_plankton', N + 'crypt_stone', N + 'cathedral_stone'], 58, 63, 'y', .5, 3, 491), where='solid')


# -- the votive ship ---------------------------------------------------------------------------------------------------------------
def ship(w):
    zc, y = 5.5, 86
    def hull(X, Y, Z):
        s = (Z - zc) / 7.0
        half = 2.1 * np.sqrt(np.clip(1 - np.abs(s) ** 2.4, 0, 1)) * np.clip((Y - y + 1.2) / 3.0, 0, 1) ** .6
        sheer = y + 3 + 1.6 * s ** 2
        return (np.abs(X) < half) & (Y > y) & (Y < sheer)
    sculpt(w, (-3, y, -2, -1, y + 5, 13), hull, [HULL, SALT], pick=By(lambda X, Y, Z: (Y >= y + 3).astype(int), [0, 1]))
    for z, h in ((3, 9), (8, 7)):
        w.fill(-1, y + 3, z, -1, y + 3 + h, z, N + 'timber_fence', where='air')
        w.fill(-3, y + 6, z, -1, y + 8, z, 'white_wool')


def decorate(w, rng):
    pass
