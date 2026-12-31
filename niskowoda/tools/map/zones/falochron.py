"""FALOCHRON, the northern lane: a salt-stone breakwater in the wind. The town used to come here on Sundays.

West to east (the east half is the mirror, `decorate` gives each side its own small things):
  Kapitanat     the harbour master's office at the big lamp; he collected clocks, none of them ever agreed
  the Stump     the old lighthouse broke off. Its lantern room lies on a crag in the drained sea and still burns
  Regatta 1926  the winner did not stop at the finish: the yacht sits in the roof of the boat house
  the Bastion   benches that face the wave, and the giant chess game the pensioners left (they moved to a small table)
  Wodowskaz     the tide gauge house, cut open: wallpaper, a bed, a lamp. The scale went on after the official one ended
  the Cabins    a row of beach cabins in the middle, two of them wandered off along the lane
  the Stand     the regatta grandstand on stilts, turned towards the lane. Only the gulls still have tickets
"""
import math
import numpy as np
from nkmap import Fam, Mix, Grad, By, noise
from nkmap.layout import *

NAME = 'falochron'
BOUNDS = [(-99, 58, -77, -1, 111, -30), (-99, 33, -77, -1, 57, -62)]
ORDER = 30
BIOME = 'falochron'


def N(s):
    return 'niskowoda:' + s


# -- materials ----------------------------------------------------------------------------------------------------
SALT = Mix({N('salt_brick'): 14, N('salt_brick_cracked'): 1}, 5, 301)
SALT_OLD = Mix({N('salt_brick'): 6, N('salt_brick_cracked'): 2, N('salt_brick_mossy'): 1.6, N('salt_brick_shells'): .9}, 4, 302)
WET = Mix({N('paving'): 6, N('salt_brick_mossy'): 1.6, N('salt_brick_shells'): 1.3, N('sea_moss'): .8}, 4, 303)
FACE = Grad([WET, 'x'], 0, 1) if False else None
SLAB, STAIR, WALL = N('salt_brick_slab'), N('salt_brick_stairs'), N('salt_brick_wall')
FLOOR = Mix({N('paving_large'): 9, N('paving'): .8}, 8, 311)
FLOOR_F = Fam(FLOOR, N('paving_slab'), N('paving_stairs'), sub=SALT)
SHELF_F = Fam(Mix({N('paving'): 5, N('wet_sand'): 2.2, N('cobbles'): 1.3, N('sea_moss'): .5}, 6, 313), N('paving_slab'), N('paving_stairs'), sub=SALT)
PLANK, BEAM, TAR, HULL, RIB, TRIM = N('timber_planks'), N('timber_beam'), N('tarred_planks'), N('hull_planks'), N('hull_rib'), N('hull_trim')
VERD, VTRIM, VGRATE, VSLAB, VSTAIR = N('verdigris_plate'), N('verdigris_trim'), N('verdigris_grate'), N('verdigris_slab'), N('verdigris_stairs')
SHELF_Y, LANE_Y = SHELF - 1, FALO - 1


def st(name, facing, half='bottom'):
    return f'{name}[facing={facing},half={half}]'


def sl(name, t='bottom'):
    return f'{name}[type={t}]'


# -- tilted things: boats, masts, the fallen lantern ----------------------------------------------------------------
class Frame:
    """Local axes of something that no longer stands straight: u forward, v up, s to its right. Degrees."""

    def __init__(self, o, yaw=0, pitch=0, roll=0):
        a, p, r = (math.radians(q) for q in (yaw, pitch, roll))
        f = np.array([math.cos(a) * math.cos(p), math.sin(p), math.sin(a) * math.cos(p)])
        s = np.array([-math.sin(a), 0, math.cos(a)])
        v = np.cross(s, f)
        v = v / np.linalg.norm(v)
        if v[1] < 0:
            v = -v
        self.o = np.array(o, float)
        self.f, self.v, self.s = f, v * math.cos(r) + s * math.sin(r), s * math.cos(r) - v * math.sin(r)

    def loc(self, X, Y, Z):
        d = (X + .5 - self.o[0], Y + .5 - self.o[1], Z + .5 - self.o[2])
        return tuple(d[0] * k[0] + d[1] * k[1] + d[2] * k[2] for k in (self.f, self.v, self.s))

    def pt(self, u, v, s=0):
        return self.o + u * self.f + v * self.v + s * self.s

    def box(self, u, v, s):
        c = np.array([self.pt(a, b, d) for a in u for b in v for d in s])
        return (*np.floor(c.min(0) - 1), *np.ceil(c.max(0) + 1))


def boat(w, fr, L, B, D, side=HULL, strake=TRIM, bottom=TAR, deck=PLANK, sheer=.9, where=None, hollow=True):
    """Origin = middle of the keel. A round-bilged hull with a raised bow and a transom."""
    def half(u):
        t = u / L + .5                                  # 0 stern .. 1 bow
        return B / 2 * np.where(t < .55, .78 + .22 * np.clip(t / .55, 0, 1) ** .6, np.sqrt(np.clip(1 - ((t - .55) / .45) ** 2.1, 0, 1)))

    def shape(u, v, s, g=0.0):
        t = u / L + .5
        keel = D * .62 * np.clip((t - .72) / .28, 0, 1) ** 1.7 + D * .25 * np.clip((.12 - t) / .12, 0, 1)
        top = D + sheer * np.clip((t - .35) * 1.5, 0, 1) ** 1.6
        k = np.clip((v - keel - g) / D, 0, 1) ** .42
        return (v >= keel + g) & (v <= top) & (np.abs(s) <= half(u) * k - g) & (np.abs(u) <= L / 2 - g), top
    bx = fr.box((-L / 2, L / 2), (0, D + sheer), (-B / 2, B / 2))
    w.put(bx, lambda X, Y, Z: shape(*fr.loc(X, Y, Z))[0],
          By(lambda x, y, z: np.select([fr.loc(x, y, z)[1] > shape(*fr.loc(x, y, z))[1] - 1.15, fr.loc(x, y, z)[1] < D * .38], [1, 2], 0), [side, strake, bottom]), where)
    if hollow:
        def inside(X, Y, Z):
            u, v, s = fr.loc(X, Y, Z)
            m, top = shape(u, v, s, .95)
            return m & (v > D * .62)
        w.put(bx, inside, 'air')
        def dk(X, Y, Z):
            u, v, s = fr.loc(X, Y, Z)
            m, top = shape(u, v, s, .6)
            return m & (v <= D * .62) & (v > D * .62 - 1.1)
        w.put(bx, dk, deck)


def sail(w, fr, u0, v0, v1, foot, paint, belly=1.2, aft=-1, where='air'):
    """Triangle with a belly: luff on the mast at u0, clew `foot` blocks aft."""
    bx = fr.box((u0, u0 + aft * foot), (v0, v1), (-1, belly + 1))

    def m(X, Y, Z):
        u, v, s = fr.loc(X, Y, Z)
        a = (u - u0) * aft
        t = np.clip((v - v0) / (v1 - v0), 0, 1)
        q = a / np.maximum(foot * (1 - t), .01)
        c = belly * 4 * np.clip(q, 0, 1) * (1 - np.clip(q, 0, 1)) * (1 - t) ** .5
        return (v >= v0) & (v <= v1) & (a > .4) & (a <= foot * (1 - t ** 1.25) + .3) & (np.abs(s - c) <= .56)
    w.put(bx, m, paint, where)


def mast(w, fr, u, v0, v1, b=BEAM):
    p, q = fr.pt(u, v0), fr.pt(u, v1)
    ax = 'y' if abs(q[1] - p[1]) > max(abs(q[0] - p[0]), abs(q[2] - p[2])) else 'x' if abs(q[0] - p[0]) > abs(q[2] - p[2]) else 'z'
    w.line(p, q, f'{b}[axis={ax}]' if b in (BEAM, RIB) else b)


def pennants(w, p0, p1, sag, cols, step=2):
    """Rope with small flags, always above the heads (5 and more over the floor)."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    n = int(max(abs(p1 - p0)))
    ax = 'x' if abs(p1[0] - p0[0]) >= abs(p1[2] - p0[2]) else 'z'
    face = 'south' if ax == 'x' else 'east'
    for i in range(n + 1):
        t = i / n
        q = p0 + (p1 - p0) * t
        x, y, z = int(math.floor(q[0])), int(math.floor(q[1] - 4 * sag * t * (1 - t))), int(math.floor(q[2]))
        if w.get(x, y, z) == 'minecraft:air':
            w.set(x, y, z, f'iron_chain[axis={ax}]')
        if i % step == 1 and w.get(x, y - 1, z) == 'minecraft:air':
            w.set(x, y - 1, z, f'{cols[(i // step) % len(cols)]}_wall_banner[facing={face}]')


# -- parapets -----------------------------------------------------------------------------------------------------------
def para(w, a0, a1, line, axis, out, gaps=(), corbel=True, pier=6, off=0, plain=False):
    """1.5 high wall on a corbelled cornice. Every `pier` blocks a pier 2.5 high with a pilaster outside.
    out: -1 / +1, the direction of the air. Gaps are the ways down: verdigris sill, chewed jambs. -> pier positions"""
    into = {('x', -1): 'south', ('x', 1): 'north', ('z', -1): 'east', ('z', 1): 'west'}[axis, out]
    at = (lambda a, d=0: (a, line + d * out)) if axis == 'x' else (lambda a, d=0: (line + d * out, a))
    piers = []
    ingap = lambda a: any(g0 <= a <= g1 for g0, g1 in gaps)
    for a in range(a0, a1 + 1):
        x, z = at(a)
        near = any(g0 - 2 <= a <= g1 + 2 for g0, g1 in gaps)
        if corbel:
            w.fill(x, FALO - 1, z, x, FALO - 1, z, SALT)
            w.fill(x, FALO - 2, z, x, FALO - 2, z, st(STAIR, into, 'top'))
            w.set(x, FALO - 3, z, st(STAIR, into, 'top') if a % 3 == 0 else 'air')
        if ingap(a):
            w.set(x, FALO - 1, z, VERD)
            continue
        w.set(x, FALO, z, SALT_OLD if near else SALT)
        w.set(x, FALO + 1, z, SLAB)
        jamb = ingap(a - 1) or ingap(a + 1)
        if not plain and ((a - a0 - off) % pier == 0 or jamb):
            w.set(x, FALO + 1, z, SALT_OLD if jamb else SALT)
            if not jamb:
                w.set(x, FALO + 2, z, SLAB)
                piers.append((x, z))
            xo, zo = at(a, 1)
            w.fill(xo, FALO - 2, zo, xo, FALO + (0 if jamb else 1), zo, SALT, where='air')
            w.fill(xo, FALO - 3, zo, xo, FALO - 3, zo, st(STAIR, into, 'top'), where='air')
            if not jamb:
                w.fill(xo, FALO + 2, zo, xo, FALO + 2, zo, st(STAIR, into), where='air')
    return piers


def lamp(w, x, z, y, h=2, bent=None, kind=None):
    """Lantern on a pier: h = 1 lamp only, 2 = one length of pole below."""
    for i in range(h - 1):
        w.set(x, y + i, z, N('street_lamp_pole') + '[facing=north]')
    k = kind or ('street_lamp_bent' if bent else 'street_lamp')
    w.set(x, y + h - 1, z, f'{N(k)}[facing={bent or "north"}]')


# -- build ---------------------------------------------------------------------------------------------------------------
def build(w, rng):
    lane_floor(w)
    decks(w)
    face_north(w)
    face_south(w)
    ways_down(w)
    parapets(w)
    shelf(w)
    gully(w)
    kapitanat(w)
    stump(w)
    boathouse(w)
    bastion_n(w)
    chess(w)
    wodowskaz(w)
    cabins(w)
    covers(w)
    regatta_fleet(w)
    grandstand(w)
    lights(w)


def lane_floor(w):
    y = LANE_Y
    w.fill(-99, y, FZ0, -1, y, FZ1, FLOOR)
    # sand that the sea left against the walls, in long tongues
    for z0, z1, s in ((FZ0, FZ0 + 4, 1), (FZ1 - 4, FZ1, -1)):
        e = z0 if s == 1 else z1
        w.put((-99, y, z0, -1, y, z1), lambda X, Y, Z: noise.fbm(X, 0, Z, 9, 2, 321 + s) > .56 + .07 * np.abs(Z - e), Mix({N('sea_sand'): 6, N('shell_sand'): 1}, 4, 322))
    # salt kerbs with a run of small setts beside them, broken by drains
    for z in (FZ0, FZ1):
        w.fill(-99, y, z, -1, y, z, SALT)
    for x in range(-94, -8, 11):
        for z in (FZ0, FZ1):
            w.fill(x, y, z, x + 1, y, z, VGRATE)
            w.fill(x, y - 1, z, x + 1, y - 1, z, 'water')
            w.fill(x, y - 2, z, x + 1, y - 2, z, SALT)
    # the two places where the geysers put you down
    for cx, cz in ((-44.5, -42.5), (-74, -43)):
        ring(w, cx, cz, y, 2.6, N('verdigris_tiles'), 1.0)
        ring(w, cx, cz, y, 1.6, N('mosaic_currents'))
    # the stage: a town bell, seen the right way up by somebody who stands at the parapet and looks at the cathedral
    w.fill(-7, y, -48, -1, y, -37, N('paving_large'))
    ring(w, 0, -42.5, y, 6.6, N('bronze_tiles'), 1.0)
    ring(w, 0, -42.5, y, 5.6, N('mosaic_plain'))
    ring(w, 0, -42.5, y, 5.6, N('mosaic_currents'), 1.0)
    bell = ['  XX', ' XXXX', ' XXXX', ' XXXX', 'XXXXX', 'XXXXXX', '    ', '  XX']
    half = [1, 2, 2, 2, 3, 4, 0, 1]
    for i, h in enumerate(half):
        if h:
            w.fill(-h, y, -39 - i, -1, y, -39 - i, N('bronze_tiles') if i != 4 else N('verdigris_tiles'))


def ring(w, cx, cz, y, r, b, t=None):
    w.put((cx - r - 1, y, cz - r - 1, cx + r + 1, y, cz + r + 1),
          lambda X, Y, Z: ((X + .5 - cx) ** 2 + (Z + .5 - cz) ** 2 <= r * r) & (True if t is None else ((X + .5 - cx) ** 2 + (Z + .5 - cz) ** 2 > (r - t) ** 2)), b)


def decks(w):
    # south bastion on arches over the market
    x0, x1, z0, z1 = F_BASTION_S
    w.fill(x0, 74, z0, x1, 74, z1, SALT)
    w.fill(x0, 75, z0, x1, 75, z1, FLOOR)
    for x in (x0 + 1, x0 + 12, x1):
        for a, b in ((-31, -30), (-36, -36)):
            w.fill(x - 1, RYNEK, a, x, 73, b, SALT)
            w.fill(x - 1, RYNEK, a, x, RYNEK + 1, b, WET)
        w.fill(x - 1, 72, -36, x, 73, -30, SALT)
        w.fill(x - 1, 71, -35, x, 71, -35, st(STAIR, 'north', 'top')), w.fill(x - 1, 71, -32, x, 71, -32, st(STAIR, 'south', 'top'))
    for a, b in ((x0 + 2, x0 + 10), (x0 + 13, x1 - 2)):           # arch heads between the piers
        for z in (-36, -30):
            w.put((a, 69, z, b, 73, z), lambda X, Y, Z: Y + .5 > 69 + 4.6 * np.sqrt(np.clip(1 - ((X + .5 - (a + b + 1) / 2) / ((b - a + 1) / 2)) ** 2, 0, 1)), SALT)
        for x in range(a, b + 1, 4):                                # ribs under the deck
            w.fill(x, 73, -35, x, 73, -31, f'{BEAM}[axis=z]')
    # north bastion on piers over the shelf
    x0, x1, z0, z1 = F_BASTION_N
    w.fill(x0, 74, z0, x1, 74, z1, SALT)
    w.fill(x0, 75, z0, x1, 75, z1, FLOOR)
    for x in (x0 + 1, x0 + 7, x1 - 6, x1):
        w.fill(x - 1, SHELF, -62, x, 73, -61, SALT)
        w.fill(x - 1, SHELF, -62, x, SHELF + 1, -61, WET)
        w.fill(x - 1, 73, -62, x, 73, -53, SALT)
        w.fill(x - 1, 72, -60, x, 72, -60, st(STAIR, 'north', 'top')), w.fill(x - 1, 72, -53, x, 72, -53, st(STAIR, 'south', 'top'))


def face_north(w):
    """The seaward wall between lane and shelf: wet foot, blind arcade, corbelled cornice."""
    w.fill(-99, SHELF, -52, -1, 74, -52, SALT, where='solid')
    w.fill(-99, SHELF, -52, -1, SHELF, -52, N('paving'), where='solid')
    w.fill(-99, SHELF + 1, -52, -1, SHELF + 1, -52, WET, where='solid')
    w.moss((-99, SHELF, -52, -1, 74, -52), {N('salt_brick'): N('salt_brick_mossy')}, reach=5, amount=.95, scale=5, seed=331)
    kinds = ['mussel', 'cask', 'lamp', 'net', 'boards', 'lamp', 'mussel', 'cask', 'net', 'lamp', 'boards', 'mussel']
    k = 0
    for x in (-97, -74, -60, -44, -39, -15, -10, -5):
        kd = kinds[k]
        k += 1
        if not w.solid(x - 1, 70, -51, x + 3, 74, -51).all():
            continue
        w.fill(x - 1, 69, -52, x + 3, 74, -52, SALT)
        w.tunnel(x, -52, x + 2, -52, 70, 2, 'z', 'segment', 1.2, band=N('paving'))
        w.fill(x - 1, 69, -52, x + 3, 69, -52, SALT)
        back = {'mussel': N('mussel_bed'), 'cask': TAR, 'lamp': N('plaster_teal_peeled'), 'net': N('black_silt'), 'boards': TAR}[kd]
        w.fill(x, 70, -51, x + 2, 73, -51, back)
        if kd == 'lamp':
            w.set(x + 1, 71, -51, N('lamp_medusa'))
        elif kd == 'cask':
            w.fill(x, 70, -52, x + 1, 70, -52, f'{N("cask")}[axis=z]'), w.set(x, 71, -52, N('cask_salt'))
        elif kd == 'net':
            w.fill(x, 70, -52, x + 2, 72, -52, N('fishing_net'))
        elif kd == 'boards':
            w.fill(x, 70, -52, x + 2, 70, -52, PLANK), w.fill(x, 72, -52, x + 1, 72, -52, PLANK)
        else:
            w.set(x + 2, 70, -52, N('mussel_bed')), w.set(x, 73, -52, N('mussel_bed'))


def face_south(w):
    """Seen from the market: 12 high, columns under the cornice, drains, and the mural nobody finished."""
    t0, t1 = SHELF_TUNNEL
    w.fill(-84, RYNEK, -37, -9, 74, -37, SALT, where='solid')
    w.fill(-84, RYNEK, -37, -9, RYNEK + 1, -37, WET, where='solid')
    w.moss((-84, RYNEK, -37, -9, 74, -37), {N('salt_brick'): N('salt_brick_mossy')}, reach=8, amount=.95, scale=6, seed=341)
    for x in range(-94, -7, 12):
        if not (t0 - 3 <= x <= t1 + 3) and not (F_BASTION_S[0] - 1 <= x <= F_BASTION_S[1] + 1):
            w.fill(x, RYNEK, -35, x + 1, 72, -35, SALT)
            w.fill(x, RYNEK, -35, x + 1, RYNEK, -35, WET)
            w.fill(x, 72, -36, x + 1, 72, -36, st(STAIR, 'north', 'top'), where='air')


def ways_down(w):
    """Ramps between shelf and lane, the tunnel to the market."""
    for foot, head in (SHELF_RAMP_1, SHELF_RAMP_2):
        w.ramp([(foot, -55, SHELF), (head, -55, FALO)], 4, FLOOR_F, base=SHELF, clear=7)
        w.fill(head - 5, SHELF, -57, head - 1, FALO - 2, -53, SALT)
        w.fill(head - 5, SHELF, -57, head - 1, SHELF + 1, -53, WET)
        w.fill(head - 5, FALO - 1, -57, head - 1, FALO - 1, -53, FLOOR)
        w.clear(head - 5, FALO, -57, head - 1, FALO + 6, -53)
        # patina kerb along the ramp: this is a way
        for x in range(head, foot):
            pass
    t0, t1 = SHELF_TUNNEL
    w.tunnel(t0, -53, t1, -36, RYNEK, 5, 'z', 'round', 2.5, band=SALT_OLD, thick=1, where='solid')
    w.fill(t0, RYNEK, -53, t1, SHELF + 5, -52, 'air')
    c = (t0 + t1 + 1) / 2
    w.ramp([(c, -53, SHELF), (c, -40, RYNEK), (c, -35, RYNEK)], 5, SHELF_F, base=RYNEK - 1, clear=5)
    for z in (-50, -42):
        w.set(t0 - 1, 70 if z == -50 else 68, z, N('lamp_seafoam')), w.set(t1 + 1, 70 if z == -50 else 68, z, N('lamp_seafoam'))


def parapets(w):
    b0, b1 = F_BASTION_S[0], F_BASTION_S[1]
    P0 = para(w, -99, b0 - 1, -36, 'x', 1, gaps=[(-54, -51), (-47, -44), (-76, -73), PASSAGE_N], off=2)
    P0 += para(w, b1 + 1, -8, -36, 'x', 1, gaps=[(-11, -9)], off=4)
    para(w, b0, b1, F_BASTION_S[3], 'x', 1, gaps=[(-31, -28)], corbel=False)
    for x, o in ((b0, -1), (b1, 1)):
        para(w, -36, F_BASTION_S[3], x, 'z', o, corbel=False, plain=True)
    n0, n1 = F_BASTION_N[0], F_BASTION_N[1]
    head1, head2 = SHELF_RAMP_1[1], SHELF_RAMP_2[1]
    P1 = para(w, -99, n0 - 1, -53, 'x', -1, gaps=[(head2 - 5, head2 - 1), (-79, -77)], off=5)
    P1 += para(w, n1 + 1, -1, -53, 'x', -1, gaps=[(-46, -44), (head1 - 5, head1 - 1), (-9, -7)], off=3)
    para(w, n0, n1, F_BASTION_N[2], 'x', -1, gaps=[(-65, -63)], corbel=False)
    for x, o in ((n0, -1), (n1, 1)):
        para(w, F_BASTION_N[2], -53, x, 'z', o, corbel=False, plain=True)
    for head in (head1, head2):
        para(w, head - 5, head - 1, -57, 'x', -1, corbel=False, plain=True)
        w.fill(head - 5, FALO - 1, -53, head - 1, FALO - 1, -53, FLOOR)


# -- shelf -----------------------------------------------------------------------------------------------------------------
def shelf(w):
    y = SHELF_Y
    w.fill(-99, y, SZ0, -1, y, SZ1, SHELF_F.block, where='solid')
    w.fill(-99, 46, -63, -1, y, -63, SALT_OLD)
    # sea wall on the outer edge: 2 high, and clusters of tarred piles that reach up to the parapets
    hi = lambda X: noise.fbm(X, 0, 0, 4, 2, 73) > .55
    w.fill(-99, SHELF, -63, -1, SHELF, -63, WET)
    w.fill(-99, SHELF + 1, -63, -1, SHELF + 1, -63, SALT_OLD)
    w.put((-99, SHELF, -63, -1, SHELF + 8, -63), lambda X, Y, Z: hi(X) & (Y < SHELF + 5 + 3.9 * noise.white(X, 0, 0, 351)), f'{BEAM}[axis=y]')
    w.put((-99, SHELF, -63, -1, SHELF + 1, -63), lambda X, Y, Z: hi(X), TAR)
    w.put((-99, SHELF + 3, -63, -1, SHELF + 3, -63), lambda X, Y, Z: hi(X), f'{N("rope_block")}[axis=y]')
    # blocks the storms threw up here: broken armour stones with their lifting rings
    for x0, x1, z0, z1, h in ((-9, -6, -62, -58, 4), (-26, -23, -62, -60, 3), (-45, -43, -57, -53, 6), (-41, -38, -62, -59, 4), (-83, -80, -62, -60, 4)):
        w.fill(x0, SHELF, z0, x1, SHELF + h - 1, z1, SALT_OLD)
        w.fill(x0, SHELF, z0, x1, SHELF, z1, N('mussel_bed'))
        w.rubble((x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2, SHELF + h, 2.2, 2, SALT_OLD, seed=x0)


def gully(w):
    """The foot of the breakwater, 40 blocks of it, and the bed of the sea that went away."""
    depth = Grad([N('mussel_bed'), N('mussel_bed'), N('kelp_turf'), N('sea_moss'), N('paving'), N('salt_brick_mossy'), N('salt_brick')], 38, 68, 'y', .10, 7, 361)
    w.put((-99, 34, -72, -1, 66, -64), lambda X, Y, Z: Y <= 66 - 4 * np.floor((-63 - Z) / 1.6 + .8 * (noise.value(X, 0, 0, 9, 363) - .5)) - 2, depth)
    for x in range(-97, -4, 12):                                     # buttresses
        w.put((x, 34, -73, x + 2, 67, -64), lambda X, Y, Z: Y <= 67 - 3.4 * np.maximum(0, -65 - Z), depth)
        w.fill(x, 67, -64, x + 2, 67, -64, st(STAIR, 'south'))


# -- landmarks ----------------------------------------------------------------------------------------------------------------
def kapitanat(w):
    pass


def stump(w):
    x0, x1, z0, z1 = F_WINCH
    w.fill(x0, FALO, z0, x1, FALO + 4, z1, SALT)


def boathouse(w):
    pass


def bastion_n(w):
    pass


def chess(w):
    pass


def wodowskaz(w):
    pass


def cabins(w):
    x0, x1, z0, z1 = F_NETS
    w.fill(x0, FALO, z0, x1, FALO + 2, z1, PLANK)


def covers(w):
    pass


def regatta_fleet(w):
    pass


def grandstand(w):
    pass


def lights(w):
    pass
