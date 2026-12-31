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
WET = _c(Mix({N + 'cathedral_stone': 5, N + 'cathedral_bricks': 5}, 5, 404))
TILE = Fam(N + 'roof_teal', N + 'roof_teal_slab', N + 'roof_teal_stairs')
PLUM = Fam(N + 'roof_plum', N + 'roof_plum_slab', N + 'roof_plum_stairs')
BRONZE = Fam(N + 'bronze_plate', N + 'bronze_slab', N + 'bronze_stairs')
TRIM = Fam(N + 'bronze_trim', N + 'bronze_slab', N + 'bronze_stairs')
VERDI = Fam(N + 'verdigris_plate', N + 'verdigris_slab', N + 'verdigris_stairs')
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
    """A church bell, hollow: flared lip, waist, round shoulder."""
    t = (Y - y0) / h
    prof = np.where(t < .10, 1.0, np.where(t < .22, .90, np.where(t < .40, .78, np.where(t < .72, .70, .70 * np.sqrt(np.clip(1 - ((t - .72) / .30) ** 2, 0, 1))))))
    d = np.hypot(X - cx, Z - cz)
    return (t > 0) & (t < 1) & (d <= r * prof) & ~((d < r * prof - .95) & (t < .74))


def bell(w, cx, y0, cz, r, h, rope=1):
    """Bronze with a band of ornament over the lip and one at the shoulder; a lamp burns where the clapper hung."""
    q = int(np.ceil(r))
    lo, hi = y0 + max(1, round(h * .2)), y0 + round(h * .62)
    sculpt(w, (cx - q, y0, cz - q, cx + q, y0 + h, cz + q), lambda X, Y, Z: bell_shape(X, Y, Z, cx, y0, cz, r, h), [BRONZE, TRIM, VERDI],
           pick=By(lambda X, Y, Z: np.where((Y == lo) | (Y == hi), 1, np.where(noise.fbm(X, Y * .4, Z, 3, 2, 499) > .70, 2, 0)), [0, 1, 2]))
    core = lambda X, Y, Z: np.maximum(np.abs(X + .5 - cx), np.abs(Z + .5 - cz)) < .6
    top = y0 + h
    w.put((cx - 1, top, cz - 1, cx + 1, top + rope - 1, cz + 1), core, N + 'rope_block', 'air')
    if r > 2:
        w.put((cx - 1, y0 + 1, cz - 1, cx + 1, y0 + 1, cz + 1), core, N + 'lamp_lens')
        w.put((cx - 1, y0 + 2, cz - 1, cx + 1, top - 1, cz + 1), core, N + 'timber_beam', 'air')


HOLE_TIP = 98.


def rose(U, V, R=10.4, W=2.35, tip=7.4):
    """Eight petals and eight moons around (0, 0) -> lead (bool), glass: 0 none, 1..3 petal from heart to rim, 4 ring of a moon, 5 moon, 6 ground."""
    r = np.hypot(U, V)
    th = np.degrees(np.arctan2(U, V)) + 22.5
    d, e = (th + 22.5) % 45 - 22.5, th % 45 - 22.5
    lat, ax = r * np.sin(np.radians(d)), r * np.cos(np.radians(d))
    head = np.hypot(lat, ax - (tip - W * .6))
    half = np.minimum(np.abs(ax) * np.tan(np.radians(22.5)), W)
    petal = (ax > 2.6) & np.where(ax <= tip - W * .6, np.abs(lat) < half - .45, head < W - .45)
    c = np.hypot(r * np.sin(np.radians(e)), r * np.cos(np.radians(e)) - 8.35)
    ground = (r > 8.2) & (c > 2.3) & (head > W + .45) & (r < R)
    g = np.where(petal, 1 + np.clip((ax - 2.6) / 5 * 3, 0, 2).astype(int), np.where(c < .85, 5, np.where(c < 1.55, 4, np.where(ground, 6, 0))))
    g = np.where(r < R, g, 0)
    return (g == 0) & (r < R) & (r > 1.9), g


def hole(X, Y):
    """The outline of the bell tower that left through the rose."""
    a = np.abs(X)
    return ((a < 7.6) & (Y < 85.2)) | ((a < 4.6) & (Y < 92)) | ((Y >= 92) & (a < 4.6 * (1 - (Y - 92) / (HOLE_TIP - 92))))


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
    """Everything here is close in brightness (120..140 of 255) and differs only in hue: fighters stay readable.
    The rose lay on this floor as light for four hundred years. When the window broke, the light forgot to leave."""
    y = RYNEK - 1
    w.fill(-24, y, -25, -1, y, 18, Mix({N + 'paving_large': 5, N + 'paving': 2.2}, 9, 411))

    def pol(X, Z):
        dx, dz = X + .5, Z
        return np.hypot(dx, dz), np.arctan2(dz, dx)

    def current(X, Z, turn=0.):
        """Arms of a whirl around the rose, disturbed a little by noise."""
        r, th = pol(X, Z)
        n = noise.fbm(X, 0, Z, 9, 2, 413)
        return np.sin(4 * th + r * .36 + 2.4 * (n - .5) + turn), r
    out = lambda X, Z: current(X, Z)[1] > 12.2
    w.put((-24, y, -24, -1, y, 16), lambda X, Y, Z: (np.abs(current(X, Z)[0]) < .30) & out(X, Z), N + 'glass_gravel')
    w.put((-24, y, -24, -1, y, 16), lambda X, Y, Z: (np.abs(current(X, Z)[0]) < .11) & out(X, Z) & (noise.fbm(X, 0, Z, 5, 2, 414) > .42), N + 'verdigris_tiles')

    # the rose, whole where the tower protected it, washed out around
    def lay(X, Z):
        lead, g = rose(X + .5, -Z + .0)
        n = noise.fbm(X, 0, Z, 4, 2, 417)
        dry = (np.abs(X + .5) < 8) & (np.abs(Z) < 8.5)
        ok = dry | (n > .46)
        return lead & ok, np.where(ok, g, 0), dry
    box = (-11, y, -10, -1, y, 11)
    w.put(box, lambda X, Y, Z: np.hypot(X + .5, Z) < 10.6, N + 'paving_large')
    w.put(box, lambda X, Y, Z: lay(X, Z)[0], N + 'cobbles')
    for k, b in ((2, 'dead_coral_mauve'), (3, 'dead_coral_mauve'), (1, 'dead_coral_mauve'), (4, 'verdigris_tiles'), (5, 'glass_gravel')):
        w.put(box, lambda X, Y, Z: lay(X, Z)[1] == k, N + b)
    ringed = lambda X, Z: np.abs(np.hypot(X + .5, Z) - 11.2) < .55
    w.put((-13, y, -11, -1, y, 12), lambda X, Y, Z: ringed(X, Z) & (noise.fbm(X, 0, Z, 4, 2, 418) > .36), N + 'bronze_tiles')

    # prints of the four corner piers of the tower
    for zz in (-9, 7):
        w.fill(-9, y, zz, -8, y, zz + 1, N + 'cathedral_stone')

    # the bell in its heart, read from the south door
    def bellmask(X, Z, grow=0.):
        u, v = np.abs(X + .5), 5.0 - Z
        h = np.where(v < 1, 4.6, np.where(v < 2, 4.0, np.where(v < 6, 3.1, np.where(v < 7, 2.6, np.where(v < 8, 1.7, .9)))))
        return (v > 0 - grow) & (v < 9 + grow) & (u < h + grow)
    w.put(box, lambda X, Y, Z: bellmask(X, Z, 1.), N + 'cobbles')
    w.put(box, lambda X, Y, Z: bellmask(X, Z), N + 'bronze_tiles')
    w.put(box, lambda X, Y, Z: bellmask(X, Z) & (np.abs(Z - 3) < .5), N + 'bronze_trim')
    w.fill(-1, y, 5, -1, y, 6, N + 'bronze_plate')
    # sand that the sea forgot along the walls, wet at the rim
    sand = lambda X, Z: noise.fbm(X, 0, Z, 7, 2, 415) - .035 * np.minimum(np.minimum(X + 22, Z + 24), 18 - Z).clip(0)
    w.put((-22, y, -24, -9, y, 16), lambda X, Y, Z: sand(X, Z) > .42, N + 'wet_sand')
    w.put((-22, y, -24, -9, y, 16), lambda X, Y, Z: sand(X, Z) > .56, Mix({N + 'ribbed_sand': 2, N + 'shell_sand': 1}, 4, 416))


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
    sculpt(w, (-24, 64, -9, -21, 80, 2), lambda X, Y, Z: (X > -24) & (X < -21) & (Y > 64) & band(Z + 3, Y, 3, 69, 3.6, 0, 1), [CARVED, SHAFT, SALT],
           pick=By(lambda X, Y, Z: np.where(Y == 68, 2, np.where(Y < 68, 1, 0)), [0, 1, 2]))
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
    w.fill(-24, RYNEK - 1, 19, -1, RYNEK - 1, 24, Mix({N + 'paving_large': 3, N + 'paving': 2}, 7, 461))
    w.clear(-6, KANAL, 25, -1, 73, 37)
    w.surface(-6, 25, -1, 36, lambda X, Z: 64 - (Z - 25) / 2, rf, base=KANAL - 1)
    w.fill(-7, KANAL, 25, -7, RYNEK - 1, 30, Grad([N + 'cathedral_stone', N + 'cathedral_bricks', N + 'salt_brick'], 56, 65, 'y', .25, 5, 462))
    for z in range(25, 31):
        w.set(-7, RYNEK, z, N + 'salt_brick'), w.set(-7, RYNEK + 1, z, N + 'salt_brick_slab')
    altar(w, 21.5, 64)
    # the frame of the south altar bell: two piers, a beam with braces, bronze straps
    c = 21.5
    def pier(X, Y, Z):
        d = np.maximum(np.abs(X + 9.5), np.abs(Z - c))
        r = np.where(Y < 65.5, 1.5, np.where(Y < 72, 1.0, np.where(Y < 73, 1.5, np.where(Y < 83, 1.0, np.where(Y < 84, 1.5, np.where(Y < 86, 1.0, np.where(Y < 86.5, 1.5, 0)))))))
        return (Y > 64) & (d < r)
    sculpt(w, (-12, 64, 19, -8, 88, 23), pier, [SLATE, SALT], where='air', pick=By(lambda X, Y, Z: np.isin(Y, (64, 65, 72, 83, 86)).astype(int), [0, 1]))
    for yy in (77, 78):
        w.fill(-10, yy, 21, -10, yy, 21, CARVED.block)
    sculpt(w, (-9, 78, 21, -1, 86, 22), lambda X, Y, Z: ((Y > 85) & (Y < 86)) | ((X < -4) & (np.abs((Y - 85) - (-X - 9) * .0 + (-X - 4.2) * .95) < .75) & (Y < 85.2)), TIMBER, where='air')
    w.fill(-3, 85, 21, -3, 85, 21, N + 'bronze_trim'), w.fill(-6, 85, 21, -6, 85, 21, N + 'bronze_trim')
    bell(w, 0, 78, 22.0, 3.0, 6, rope=1)
    w.fill(-10, 87, 21, -9, 87, 22, N + 'lamp_lens')
    sculpt(w, (-11, 88, 20, -9, 92, 23), lambda X, Y, Z: np.maximum(np.abs(X + 9), np.abs(Z - 22)) < 1.5 * (1 - (Y - 88) / 4), VERDI, where='air')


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
        w.set(-8, int(f), zz, N + 'salt_brick')
        w.set(-8, int(f) + 1, zz, N + ('salt_brick' if f % 1 else 'salt_brick_slab'))
    # vaulted underpass: north-west market <-> north-east market
    w.tunnel(-8, -34, -1, -29, RYNEK, 4, 'x', 'round', 2, band=SLATE.block, where='solid')
    w.fill(-8, RYNEK - 1, -34, -1, RYNEK - 1, -29, N + 'paving')
    w.prop(-1, RYNEK + 5, -32, 'lantern', hanging='true')
    altar(w, -23.5, 70)


# -- north front: the rose, the saints, the bells -----------------------------------------------------------------------------
def north_front(w):
    door = lambda X, Y: (np.abs(X) < 8) & (Y < 86)
    CY = 93.

    def body(X, Y, Z):
        a = np.abs(X)
        t = np.where(a < 13, np.minimum(112 - 1.214 * a, 111), 84 + (19 - a) * 1.6)
        t = np.where(a < 3.2, 107.5 + noise.fbm(X, 0, 0, 2, 2, 471) * 1.5, t)
        q = (Y > 64) & (Y < t) & (Z > -25) & (Z < -23) & (a < 20)
        r = np.hypot(X, Y - CY)
        q &= ~((r < 10.4) & (Y > 80)) & ~door(X, Y) & ~((r < 12) & (a < 7.6) & (Y < 88))
        q &= ~(ogive(a - 16, Y, 2, 78, 4) & (Y > 71))                       # aisle window
        q &= ~((Z < -24) & ogive(a - 16, Y, 2.8, 78, 5) & (Y > 70.4))
        return q
    sculpt(w, (-20, 64, -25, -1, 111, -24), body, [WET, SLATE, SLATE, SLATE, GREY, SALT], pick=rise_pick(62, 113, 6, 472))
    # rings of the rose, one step out on both sides
    def rings(X, Y, Z):
        r = np.hypot(X, Y - CY)
        return (r > 10.4) & (r < 12) & ~hole(X, Y) & ((np.abs(X) > 7.6) | (Y > 88))
    sculpt(w, (-13, 80, -26, -1, 106, -26), rings, SALT)
    sculpt(w, (-13, 80, -23, -1, 106, -23), lambda X, Y, Z: rings(X, Y, Z) & (np.hypot(X, Y - CY) < 11.4), SALT)
    # the glass, a sunset with eight moons: lead outside and inside, colour between
    lead = lambda X, Y, Z: rose(X, Y - CY)[0] & ~hole(X, Y)
    sculpt(w, (-12, 80, -25, -1, 106, -25), lead, STONE, where='air')
    pane = lambda X, Y: np.where((np.hypot(X + .5, Y + .5 - CY) < 10.9) & ~hole(X + .5, Y + .5), rose(X + .5, Y + .5 - CY, R=11.2)[1], -1)
    w.put((-12, 80, -24, -1, 105, -24), lambda X, Y, Z: pane(X, Y) >= 0, By(lambda X, Y, Z: pane(X, Y).clip(0),
          ['cyan_stained_glass', 'yellow_stained_glass', 'orange_stained_glass', 'pink_stained_glass', N + 'wave_pale', N + 'lamp_lens', 'purple_stained_glass']), 'air')
    for x, y in ((-9, 93), (-7, 99), (-2, 102), (-8, 88)):                    # invisible lights: the window glows at dusk
        w.set(x, y, -23, 'light[level=13]')
    # raking cornice of the gable
    def rake(X, Y, Z):
        a = np.abs(X)
        g = 112 - 1.214 * a
        return (a < 13.6) & (a > 3.4) & (Y > g - .6) & (Y < g + .6) & (Z > -26) & (Z < -23)
    sculpt(w, (-14, 94, -26, -1, 111, -24), rake, SALT)
    # jambs: shafts
    w.fill(-9, 72, -26, -9, 80, -26, SHAFT.block)
    pinnacle(w, -13.5, -24.0, 93, 10, 1.5)
    # the north altar bell: the only one the tower left behind, on a beam jammed into its own hole
    sculpt(w, (-9, 94, -26, -1, 96, -23), lambda X, Y, Z: (np.abs(Y - 95.2 - X * .0) < .6) & (np.abs(Z + 24) < .9) & (np.abs(X) < 7.5), TIMBER)
    bell(w, 0, 88, -24.0, 3.0, 6)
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
    """Loft on brackets. A great case of three towers, a small choir organ at the rail, and nobody has paid the tuner."""
    x0, x1 = -17, -8
    w.fill(x0, 69, 12, x1, 69, 15, N + 'hull_planks')
    w.fill(x0, 69, 12, x1, 69, 12, N + 'hull_trim')
    for x in (x0, -13, -12, x1):
        w.fill(x, 68, 15, x, 68, 15, N + 'hull_stairs[facing=south,half=top]', where='air')
        w.set(x, 68, 14, N + 'hull_slab[type=top]')
    # case: base, posts between the fields, cornice
    w.fill(x0, 70, 15, x1, 74, 15, N + 'hull_planks')
    w.fill(x0, 74, 14, x1, 74, 14, N + 'hull_stairs[facing=south,half=top]')
    for x in (x0, -14, -11, x1):
        w.fill(x, 70, 14, x, 74, 14, N + 'hull_rib')
    tin, old = 'bone_block', N + 'bronze_plate'
    top = {-17: 86, -16: 89, -15: 92, -14: 88, -13: 85, -12: 85, -11: 88, -10: 92, -9: 89, -8: 86}
    for x, h in top.items():
        front = x in (-16, -15, -10, -9)
        z = 14 if front else 15
        w.fill(x, 75, 15, x, h - 2, 15, N + 'hull_planks')
        w.set(x, 75, z, N + 'cathedral_wall[up=true,north=none,south=none,east=none,west=none]')
        w.fill(x, 76, z, x, h, z, tin if x % 2 else old)
        w.set(x, 78, z, N + 'bronze_trim')
        if not front:
            w.set(x, h + 1, z, N + 'bronze_slab')
    # crowns over the two round towers
    for x in (-16, -10):
        h = top[x + (x == -16)] + 1
        w.fill(x, h, 14, x + 1, h, 15, N + 'hull_trim')
        w.fill(x, h + 1, 14, x + 1, h + 1, 15, N + 'timber_slab')
    # the choir organ and its lamps along the rail
    for x in range(x0 + 1, x1):
        w.prop(x, 70, 13, N + ('organ_pipes' if x % 5 else 'lectern_book'), facing='north')
    for x in (x0, x1):
        w.set(x, 70, 12, N + 'hull_rib'), w.prop(x, 71, 12, N + 'ship_lantern', facing='north')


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
