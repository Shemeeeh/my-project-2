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
from nkmap.world import DIRS, OPP, CW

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
IVORY, TEAL, ROSE, BRICK = N('plaster_ivory'), N('plaster_teal'), N('plaster_rose'), N('old_brick')
SALTF = Fam(SALT, SLAB, STAIR, WALL)
TIMBER = Fam(PLANK, N('timber_slab'), N('timber_stairs'), None, N('timber_fence'))
TEALR, PLUMR = Fam(N('roof_teal')), Fam(N('roof_plum'))
VERDF = Fam(VERD, VSLAB, VSTAIR)
BRONZEF = Fam(N('bronze_plate'), N('bronze_slab'), N('bronze_stairs'))
GLOW, FENCE, DARK = N('lamp_lens'), N('timber_fence'), N('cathedral_stone')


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


# -- walls seen from outside --------------------------------------------------------------------------------------------
class Face:
    """u to the right, y up, d outwards (0 = the wall, 1 = one out, -1 = one in). In block texts ~ is our namespace and
    @o @i @l @r are the directions out, in, left, right."""

    def __init__(self, w, x, z, out, width):
        self.w, self.x, self.z, self.out, self.W = w, x, z, out, width
        self.right = CW[OPP[out]]
        self.r, self.n = DIRS[self.right], DIRS[out]
        self.sub = (('@o', out), ('@i', OPP[out]), ('@l', OPP[self.right]), ('@r', self.right), ('@a', 'x' if self.r[0] else 'z'), ('~', 'niskowoda:'))

    def t(self, b):
        if isinstance(b, str):
            for k, v in self.sub:
                b = b.replace(k, v)
        return b

    def p(self, u, d=0):
        return self.x + self.r[0] * u + self.n[0] * d, self.z + self.r[1] * u + self.n[1] * d

    def fill(self, u0, y0, u1, y1, b, d=0, where=None):
        (xa, za), (xb, zb) = self.p(u0, d), self.p(u1, d)
        self.w.fill(min(xa, xb), y0, min(za, zb), max(xa, xb), y1, max(za, zb), self.t(b), where=where)

    def set(self, u, y, b, d=0, where=None):
        self.fill(u, y, u, y, b, d, where)

    def prop(self, u, y, name, d=1, facing='@o'):
        x, z = self.p(u, d)
        self.w.prop(x, y, z, N(name) if ':' not in name else name, facing=self.t(facing))

    def cornice(self, y, u0=0, u1=None, fam=SALTF, d=1, cap=False):
        u1 = self.W - 1 if u1 is None else u1
        self.fill(u0, y, u1, y, f'{fam.stairs}[facing=@i,half=top]', d, 'air')
        if cap:
            self.fill(u0, y + 1, u1, y + 1, fam.slab, d, 'air')

    def quoins(self, y0, y1, b=SALT, us=None):
        for y in range(y0, y1 + 1):
            k = (y // 2) % 2
            for u, s in ((0, 1), (self.W - 1, -1)):
                if us is None or u in us:
                    self.set(u, y, b, where='solid'), k and self.set(u + s, y, b, where='solid')

    def window(self, u, y, w=2, h=2, glow=GLOW, sill=SALTF, head=SALTF, pane='glass_pane'):
        """Pane in the wall plane, light one behind it (only for walls with a room or 2 thick)."""
        self.fill(u, y, u + w - 1, y + h - 1, glow or DARK, -1)
        self.fill(u, y, u + w - 1, y + h - 1, pane)
        if sill:
            self.fill(u, y - 1, u + w - 1, y - 1, f'{sill.slab}[type=top]', 1, 'air')
        if head:
            self.fill(u, y + h, u + w - 1, y + h, f'{head.stairs}[facing=@i,half=top]', 1, 'air')


def plaster(c, y0, seed=0, wear=1.0, top=99):
    """Coloured plaster: stone foot, frayed first course, peeling in blotches that thin out upwards."""
    names = [N(f'plaster_{c}'), N(f'plaster_{c}_peeled'), BRICK, N(f'plaster_{c}_foot'), N('salt_brick'), N('salt_brick_mossy'), N('salt_brick_shells')]

    def pick(x, y, z):
        v = noise.fbm(x, np.asarray(y) * 1.2, z, 5, 2, seed + 7) + .2 * (noise.white(x, y, z, seed + 8) - .5)
        low = np.clip((y - y0) / 9., 0, 1)
        i = np.where(v > .60 + .14 * low + .3 * (1 - wear), 1, 0)
        i = np.where(v > .76 + .10 * low + .3 * (1 - wear), 2, i)
        i = np.where(y == y0 + 1, np.where(i == 2, 2, 3), i)
        k = noise.fbm(x, 0, z, 3, 2, seed + 11)
        return np.where(y <= y0, np.where(k > .62, 5, np.where(k < .36, 6, 4)), i)
    return By(pick, names)


def roof(w, x0, z0, x1, z1, y, fam, axis, over=1, keep=None, inner=PLANK, hx=None):
    """Gable roof of stairs with a lining, `keep(X, Y, Z)` says where tiles are left. Returns the ridge height."""
    lo, hi = (z0 - over, z1 + over) if axis == 'x' else (x0 - over, x1 + over)
    a0, a1 = (x0, x1) if axis == 'x' else (z0, z1)
    if hx:
        a0, a1 = hx
    up, dn = ('south', 'north') if axis == 'x' else ('east', 'west')
    n = (hi - lo + 2) // 2
    for i in range(n):
        for l, f in ((lo + i, up), (hi - i, dn)):
            ridge = lo + i == hi - i
            for yy, b in ((y + i, fam.slab if ridge else f'{fam.stairs}[facing={f}]'), (y + i - 1, f'{fam.stairs}[facing={dn if f == up else up},half=top]' if i == 0 else fam.block)):
                bx = (a0, yy, l, a1, yy, l) if axis == 'x' else (l, yy, a0, l, yy, a1)
                w.put(bx, keep, b, None if yy > y + i - 1 else ['air', PLANK])
            if ridge:
                bx = (a0, y + i - 1, l, a1, y + i - 1, l) if axis == 'x' else (l, y + i - 1, a0, l, y + i - 1, a1)
                w.put(bx, keep, fam.block)
    return y + n - 1


def lantern(w, x, y, z, drop=0, b='lantern[hanging=true]'):
    """Hanging from the block above y."""
    for i in range(drop):
        w.set(x, y - i, z, 'iron_chain[axis=y]')
    w.set(x, y - drop, z, b)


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
    fallen_lantern(w)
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
Y = FALO


def cover(w, x0, x1, z0, z1, rows, face='south'):
    """Cover out of real things. rows[layer][z][x] of keys, layer 0 at the bottom; every cell keeps a full or half collision."""
    keys = {'c': N('crate'), 'b': N('barrel'), 'l': N('barrel_lying'), 'S': N('cask_salt'), 'H': N('cask_herring'), 'n': N('net_bale'), 'r': N('rope_block'),
            'f': N('crate_fish'), 'o': N('crate_oranges'), 'p': N('lobster_pot'), 'k': N('crate_cat'), 'x': N('cask') + '[axis=x]', 'z': N('cask') + '[axis=z]',
            'B': N('barrel_broken'), 'u': N('suitcases'), 'C': N('giant_clam'), 'v': N('whale_vertebra'), 'g': N('gull_nest'), 'R': N('rope_coil'), 'G': N('gull_post'),
            'm': N('message_bottles'), 'a': N('cannonballs'), 'q': N('capstan'), 't': N('table_overturned'), 'w': N('mussel_bed')}
    for i, layer in enumerate(rows):
        for j, row in enumerate(layer):
            for k, c in enumerate(row):
                if c != ' ':
                    w.prop(x0 + k, Y + i, z0 + j, keys[c], facing=face if (j + k) % 2 else CW[face])


def dinghy(w, x0, x1, z0, z1, side=HULL, stair=N('hull_stairs'), slab=N('hull_slab')):
    """A rowing boat keel up: 1.5 high, 2 wide, any length."""
    w.fill(x0, Y, z0, x1, Y, z1, side)
    w.fill(x0, Y + 1, z0, x1, Y + 1, z1, slab)
    w.fill(x0 + 1, Y, z0, x1 - 1, Y, z1, TRIM)


def cabin(w, x0, x1, z0, z1, h, face, col, fam, lit=True, over=1):
    """Beach cabin: striped boards, a door with a heart-sized window, a gable roof whose ridge points at you."""
    w.fill(x0, Y, z0, x1, Y + h - 1, z1, By(lambda x, y, z: (np.asarray(z) if face in ('east', 'west') else np.asarray(x)) % 2, [IVORY, col]))
    axis = 'x' if face in ('east', 'west') else 'z'
    for x in (x0, x1):
        for z in (z0, z1):
            if (x1 - x0 > 1 and z1 - z0 > 1) or (axis == 'x' and x in (x0, x1) and z1 - z0 > 1):
                w.fill(x, Y, z, x, Y + h - 1, z, f'{BEAM}[axis=y]')
    F = Face(w, *{'east': (x1, z1), 'west': (x0, z0), 'south': (x0, z1), 'north': (x1, z0)}[face], face, (z1 - z0 if axis == 'x' else x1 - x0) + 1)
    mid = F.W // 2
    F.fill(mid, Y, mid, Y + 1, TAR)
    F.set(mid, Y + 2, GLOW if lit else VGRATE)
    a = (x0 - over, x1 + over) if axis == 'x' else (z0 - over, z1 + over)
    top = roof(w, x0, z0, x1, z1, Y + h, fam, axis, over=1 if F.W > 2 else 0, hx=a)
    # the triangle under the roof
    n = (F.W + (2 if F.W > 2 else 0) + 1) // 2
    for i in range(n - 1):
        for D in (F, Face(w, *{'west': (x1, z1), 'east': (x0, z0), 'north': (x0, z1), 'south': (x1, z0)}[face], OPP[face], F.W)):
            D.fill(i, Y + h + i, F.W - 1 - i, Y + h + i, IVORY if i % 2 else col, where=['air', PLANK, 'niskowoda:roof_*'] if False else 'air')
    return F, top


def kapitanat(w):
    """The harbour master's office at the passage: an oriel that hangs from the city wall. The alcove below is the window
    with his clocks; none of them ever agreed, so he sold time by the hour."""
    x0, x1 = -91, -86
    w.fill(x0 - 1, Y, -37, x1 + 1, Y + 5, -37, SALT)
    w.fill(x0, Y, -38, x0, Y + 4, -38, f'{BEAM}[axis=y]'), w.fill(x1, Y, -38, x1, Y + 4, -38, f'{BEAM}[axis=y]')
    w.fill(x0 + 1, Y, -37, x1 - 1, Y, -37, PLANK)
    w.fill(x0 + 1, Y + 1, -37, x1 - 1, Y + 4, -37, N('plaster_ivory'))
    w.fill(x0 + 1, Y + 4, -37, x1 - 1, Y + 4, -37, GLOW)
    F = Face(w, x0, -37, 'north', x1 - x0 + 1)
    for i, x in enumerate(range(x0 + 1, x1)):
        w.prop(x, Y + 2, -38, N('deck_barometer'), facing='north')
        w.prop(x, Y + 3, -38, N('deck_barometer') if i % 2 else N('porthole'), facing='north')
    # corbels, floor and the oriel itself
    for x in (x0 - 1, x0 + 1, x1 - 1, x1 + 1):
        w.set(x, Y + 5, -38, st(N('timber_stairs'), 'south', 'top')), w.set(x, Y + 5, -39, st(N('timber_stairs'), 'south', 'top'))
    w.fill(x0 - 1, Y + 6, -40, x1 + 1, Y + 6, -37, PLANK)
    w.fill(x0 - 1, Y + 6, -40, x1 + 1, Y + 6, -40, f'{BEAM}[axis=x]')
    w.fill(x0 - 1, Y + 7, -40, x1 + 1, Y + 11, -37, 'air')
    w.walls(x0 - 1, Y + 7, -40, x1 + 1, Y + 11, -36, TEAL)
    w.fill(x0 - 1, Y + 7, -40, x1 + 1, Y + 7, -40, N('hull_trim'))
    for a in (x0 - 1, x0 + 1, x1 - 1, x1 + 1):
        w.fill(a, Y + 7, -40, a, Y + 11, -40, f'{BEAM}[axis=y]')
    for a, b in ((x0, x0), (x0 + 2, x1 - 2), (x1, x1)):
        w.fill(a, Y + 8, -40, b, Y + 10, -40, 'glass_pane')
    for x in (x0 - 1, x1 + 1):
        w.fill(x, Y + 8, -39, x, Y + 10, -38, 'glass_pane')
        w.fill(x, Y + 7, -39, x, Y + 7, -38, N('hull_trim'))
    w.fill(x0, Y + 7, -37, x1, Y + 11, -37, N('plaster_ivory'))
    w.fill(x0 + 1, Y + 11, -39, x1 - 1, Y + 11, -38, GLOW)
    w.prop(x0 + 1, Y + 7, -38, N('clock_no_hands'), facing='north'), w.prop(x1 - 1, Y + 7, -38, N('clock_no_hands'), facing='north')
    w.prop(x0 + 2, Y + 7, -38, N('map_table'), facing='north'), w.prop(x0 + 3, Y + 7, -38, N('gramophone'), facing='north')
    # roof: verdigris, with the time ball on its mast (it fell at noon, every day, until the day of the wave)
    for i, (f, b) in enumerate(((VSTAIR, VERD), (VSTAIR, VERD), (VSTAIR, VERD))):
        a, b_ = x0 - 2 + i, x1 + 2 - i
        w.fill(a, Y + 12 + i, -41 + i, b_, Y + 12 + i, -41 + i, f'{f}[facing=south]')
        w.fill(a, Y + 12 + i, -40 + i, a, Y + 12 + i, -37, f'{f}[facing=east]'), w.fill(b_, Y + 12 + i, -40 + i, b_, Y + 12 + i, -37, f'{f}[facing=west]')
        w.fill(a + 1, Y + 12 + i, -40 + i, b_ - 1, Y + 12 + i, -37, b)
    w.fill(x0 + 1, Y + 15, -38, x1 - 1, Y + 15, -37, VSLAB)
    w.fill(-89, Y + 15, -38, -88, Y + 16, -37, VTRIM)
    w.fill(-89, Y + 17, -38, -89, Y + 25, -38, f'{BEAM}[axis=y]')
    w.fill(-92, Y + 22, -38, -86, Y + 22, -38, f'{BEAM}[axis=x]')
    w.sphere(-88.5, Y + 19.6, -37.5, 1.25, N('bronze_tiles'))
    for x, c in ((-92, 'white'), (-91, 'orange'), (-90, 'white'), (-87, 'black'), (-86, 'white')):
        w.set(x, Y + 21, -38, f'{c}_wall_banner[facing=north]' if False else f'{c}_wool')
    for a in (x0, x1):
        lantern(w, a, Y + 5, -40)
    for x in (x0 + 1, x0 + 2, x1 - 2, x1 - 1):
        w.prop(x, Y + 4, -38, N('awning'), facing='north')


def stump(w):
    """The old lighthouse broke off at the third band. The lamp on the corner took over; nobody told the gulls."""
    x0, x1, z0, z1 = F_WINCH
    cx, cz = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2
    w.fill(x0, Y, z0, x1, Y, z1, SALT_OLD)
    w.walls(x0, Y, z0, x1, Y, z1, N('salt_brick_mossy'), where=lambda X, Y_, Z: noise.fbm(X, 0, Z, 3, 2, 402) > .5)
    for z, f in ((z0, 'south'), (z1, 'north')):
        w.fill(x0, Y + 1, z, x1, Y + 1, z, st(STAIR, f))
    for x, f in ((x0, 'east'), (x1, 'west')):
        w.fill(x, Y + 1, z0 + 1, x, Y + 1, z1 - 1, st(STAIR, f))
    r = 2.95
    top = lambda X, Z: 83.4 + .62 * (Z + .5 - cz) + 1.6 * (noise.value(X, 0, Z, 2, 403) - .5)
    band = By(lambda x, y, z: np.where((np.asarray(y) - Y - 2) // 3 % 2 == 0, np.where(noise.fbm(x, y, z, 4, 2, 404) > .64, 1, 0), np.where(noise.fbm(x, y, z, 4, 2, 405) > .60, 3, 2)),
              [IVORY, N('plaster_ivory_peeled'), ROSE, N('plaster_rose_peeled')])
    inr = lambda X, Z, q: (X + .5 - cx) ** 2 + (Z + .5 - cz) ** 2 <= q * q
    w.put((x0, Y + 1, z0, x1, 87, z1), lambda X, Y_, Z: inr(X, Z, r) & (Y_ <= top(X, Z)), band)
    w.put((x0, Y + 3, z0, x1, 87, z1), lambda X, Y_, Z: inr(X, Z, r) & (Y_ <= top(X, Z)) & (Y_ > top(X, Z) - 1), BRICK)
    w.put((x0, 80, z0, x1, 88, z1), lambda X, Y_, Z: inr(X, Z, 1.9), 'air')
    # inside, open to the sky: three steps of the winding stair, and the light somebody still pays for
    w.fill(-83, 79, -50, -82, 79, -49, GLOW)
    for i, (x, z, f) in enumerate(((-84, -49, 'north'), (-84, -50, 'north'), (-83, -51, 'east'), (-82, -51, 'east'), (-81, -50, 'south'))):
        w.set(x, 80 + i // 2, z, st(N('timber_stairs'), f))
    # door and little windows on the sides that people see
    S = Face(w, x0, z1, 'south', 6)
    S.fill(2, Y + 1, 3, Y + 3, TAR), S.fill(2, Y + 4, 3, Y + 4, N('verdigris_trim'))
    S.prop(1, Y + 3, 'life_ring', 1)
    W_ = Face(w, x0, z0, 'west', 6)
    W_.fill(2, Y + 5, 3, Y + 6, GLOW), W_.prop(3, Y + 2, 'deck_barometer', 1)
    E_ = Face(w, x1, z1, 'east', 6)
    E_.fill(2, Y + 5, 3, Y + 5, GLOW), E_.prop(3, Y + 2, 'starfish_wall', 1)
    N_ = Face(w, x1, z0, 'north', 6)
    N_.fill(2, Y + 4, 3, Y + 4, GLOW)
    # what kept the tower together
    for x, z in ((-85, -48), (-80, -50), (-82, -47)):
        h = int(top(np.array(x), np.array(z)))
        w.set(x, h + 1, z, 'iron_bars'), w.set(x, h + 2, z, 'lightning_rod[facing=up]')


def fallen_lantern(w):
    """The lantern room of the lighthouse, 80 years on a crag in the sea, and still burning."""
    crag(w, -90, -70, 73, 3.0, 411)
    fr = Frame((-90, 73, -70), yaw=35, pitch=17, roll=16)
    def part(v0, v1, r0, r1, b, more=None, where=None):
        def m(X, Y_, Z):
            u, v, s = fr.loc(X, Y_, Z)
            q = np.hypot(u, s)
            k = (v >= v0) & (v < v1) & (q <= (r1(v) if callable(r1) else r1)) & (q > r0)
            return k if more is None else k & more(u, v, s)
        w.put(fr.box((-5, 5), (v0 - 1, v1 + 1), (-5, 5)), m, b, where)
    part(0, 1.2, 0, 4.1, VERD)
    part(1.2, 1.9, 3.3, 4.2, N('verdigris_grate'))
    part(1.2, 6, 2.1, 3.1, 'glass')
    part(1.2, 6, 2.1, 3.1, VTRIM, lambda u, v, s: np.abs(np.sin(2 * np.arctan2(s, u) + .4)) < .42)
    part(1.2, 5.6, 0, 1.5, GLOW)
    part(6, 9.4, 0, lambda v: 3.7 * np.sqrt(np.clip(1 - ((v - 6) / 3.5) ** 2, 0, 1)), N('verdigris_tiles'))
    p, q = fr.pt(0, 9), fr.pt(0, 12)
    w.line(p, q, VTRIM)


def crag(w, cx, cz, top, r, seed, slope=.24):
    """A rock needle in the drained sea: barnacles below, dry and pale on top, a cap of weed."""
    paint = Grad([N('mussel_bed'), N('mussel_bed'), N('kelp_turf'), N('black_silt'), N('dead_coral_mauve'), N('paving'), N('dead_coral_bone'), N('salt_brick_shells')], 40, top + 2, 'y', .12, 5, seed)
    def m(X, Y_, Z):
        d = np.hypot(X + .5 - cx, (Z + .5 - cz) * 1.25)
        return d <= (r + (top - Y_) * slope) * (.72 + .6 * noise.fbm(X, Y_ * .6, Z, 6, 2, seed)) + .3
    w.put((cx - 16, 36, -77, cx + 16, top - 1, -64), m, paint)


def boathouse(w):
    """Regatta 1926. The winner did not stop at the finish line; the boat house has had a yacht in its roof ever since."""
    x0, x1, z0, z1 = F_SHED
    wall = By(lambda x, y, z: np.where(np.asarray(y) <= Y, 0, np.where(noise.fbm(x, y, z, 4, 2, 421) > .66, 2, 1)), [WET.blocks[0], PLANK, TAR])
    w.walls(x0, Y, z0, x1, Y + 4, z1, wall)
    w.walls(x0, Y, z0, x1, Y, z1, SALT_OLD)
    for x in (x0, x0 + 4, x1):
        for z in (z0, z1):
            w.fill(x, Y, z, x, Y + 4, z, f'{BEAM}[axis=y]')
    for z in (z0 + 5, z0 + 9 - 4):
        w.fill(x0, Y, z, x0, Y + 4, z, f'{BEAM}[axis=y]')
    w.walls(x0, Y + 4, z0, x1, Y + 4, z1, N('hull_trim'))
    # doors: west z -45..-43, east z -41..-39, crooked frames
    for x, a, b in ((x0, -45, -43), (x1, -41, -39)):
        w.fill(x, Y, a, x, Y + 3, b, 'air')
        w.fill(x, Y, a - 1, x, Y + 4, a - 1, f'{BEAM}[axis=y]'), w.fill(x, Y, b + 1, x, Y + 4, b + 1, f'{BEAM}[axis=y]')
        w.set(x, Y + 3, a, st(N('timber_stairs'), 'north', 'top')), w.set(x, Y + 3, b, st(N('timber_stairs'), 'south', 'top'))
        w.fill(x, Y + 4, a, x, Y + 4, b, f'{BEAM}[axis=z]')
    # roof with a hole the size of a yacht
    fr = Frame((-64.2, 81.2, -42.2), yaw=9, pitch=8, roll=-9)
    def far(X, Y_, Z):
        u, v, s = fr.loc(X, Y_, Z)
        return ((np.abs(s) > 3.4 + 1.2 * noise.white(X, 0, Z, 422)) | (np.abs(u) > 8.5) | (v < -1.2)) & (noise.fbm(X, 0, Z, 4, 2, 423) < .66)
    ridge = roof(w, x0, z0, x1, z1, Y + 5, TEALR, 'x', keep=far, hx=(x0 - 1, x1 + 1))
    for x, D in ((x0, Face(w, x0, z0, 'west', 11)), (x1, Face(w, x1, z1, 'east', 11))):
        for i in range(5):
            D.fill(i, Y + 5 + i, 10 - i, Y + 5 + i, PLANK, where=lambda X, Y_, Z: far(X, Y_, Z) & w._where(np.zeros(1, np.uint16), 'air')[0] if False else far(X, Y_, Z))
    for x in (x0 + 2, x1 - 2):                                          # rafters that lost their tiles
        for i in range(6):
            for z in (z0 - 1 + i, z1 + 1 - i):
                w.set(x, Y + 4 + i, z, f'{BEAM}[axis=z]') if w.get(x, Y + 4 + i, z) == 'minecraft:air' and i < 4 else None
    up = lambda X, Y_, Z: (Y_ >= Y + 5)
    w.put((-72, Y + 5, -47, -56, Y + 9, -37), lambda X, Y_, Z: (np.abs(fr.loc(X, Y_, Z)[2]) < 2.6) & (np.abs(fr.loc(X, Y_, Z)[0]) < 7.4) & (fr.loc(X, Y_, Z)[1] > .4), 'air')
    boat(w, fr, 16, 5.4, 3.3, side=N('hull_planks'), strake=TRIM, bottom=N('plaster_ivory'), where=up)
    mast(w, fr, 1.6, .5, 17)
    tatter = Mix({'white_wool': 5, IVORY: 3, 'keep': 2.4}, 3, 424)
    sail(w, fr, 1.2, 4.2, 16, 7, tatter, 1.4, -1)
    sail(w, fr, 2.2, 3.4, 14, 5, Mix({TEAL: 5, N('plaster_teal_peeled'): 1, 'keep': 2.0}, 3, 425), 1.0, 1)
    p = fr.pt(-6.5, 4.6)
    mast(w, fr, 1.6, 4, 4.2)
    w.line(fr.pt(1.2, 4.0), fr.pt(-6.4, 4.6), f'{BEAM}[axis=x]')
    # inside: pots and nets on the walls, a lamp, and the crate pile of the greybox as his trophies
    lantern(w, -66, Y + 4, -40, 0), lantern(w, -62, Y + 4, -45, 0)
    cover(w, -65, -63, -42, -41, (('cbS', 'nco'), ('kpf', ' u '[0:0] + 'pfB')))
    for x, z, f, q in ((-67, -39, 'east', 'oars'), (-61, -44, 'west', 'oars')):
        w.prop(x, Y, z, N(q), facing=f)
    W_ = Face(w, x0, z0, 'west', 11)
    W_.prop(0, Y + 2, 'life_ring'), W_.prop(8, Y + 2, 'life_ring'), W_.prop(9, Y + 3, 'starfish_wall')
    W_.fill(7, Y + 1, 8, Y + 2, GLOW), W_.fill(7, Y + 1, 8, Y + 2, GLOW)
    S = Face(w, x0, z1, 'south', 9)
    S.fill(2, Y + 2, 2, Y + 2, GLOW), S.fill(6, Y + 2, 6, Y + 2, GLOW)
    N_ = Face(w, x1, z0, 'north', 9)
    N_.fill(2, Y + 2, 2, Y + 2, GLOW), N_.fill(6, Y + 2, 6, Y + 2, GLOW), N_.prop(4, Y + 2, 'life_ring')
    E_ = Face(w, x1, z1, 'east', 11)
    E_.fill(6, Y + 1, 7, Y + 2, GLOW), E_.prop(1, Y + 2, 'starfish_wall'), E_.prop(8, Y + 2, 'life_ring')


def bastion_n(w):
    pass


def chess(w):
    pass


def wodowskaz(w):
    """The tide gauge house, cut open by the wave. The keeper kept measuring; when the official scale ended he nailed on
    his own. Upstairs: wallpaper, a bed with its feet over the edge, and the kettle."""
    x0, x1, z0, z1 = F_HOUSE
    pl = plaster('teal', Y, 431)
    w.walls(x0, Y, z0, x1, Y + 4, z1, pl)
    # floor of the upper storey: joists, boards, ragged towards the south
    edge = lambda X: -46.0 + 1.9 * noise.value(X, 0, 0, 2, 432)
    w.put((x0, Y + 5, z0, x1, Y + 5, z1), lambda X, Y_, Z: (Z <= edge(X)) | (X == x0) | (X == x1), PLANK)
    for x in range(x0 + 1, x1, 2):
        w.fill(x, Y + 5, z0 + 1, x, Y + 5, -45 + (x // 2) % 2, f'{BEAM}[axis=z]')
    # upper walls: north whole, west and east stepping down to the south
    pl2 = By(lambda x, y, z: np.where(noise.fbm(x, y, z, 4, 2, 433) > .68, 1, 0), [TEAL, N('plaster_teal_peeled')])
    fall = lambda X, Z: np.where(Z <= -47, 99, 90 - 1.5 * (Z + 47) - 1.8 * (noise.white(X, 0, Z, 434) - .3))
    w.put((x0, Y + 5, z0, x1, Y + 10, z1), lambda X, Y_, Z: ((X == x0) | (X == x1) | (Z == z0)) & (Y_ <= fall(X, Z)), pl2)
    w.put((x0, Y + 5, z1, x1, Y + 7, z1), lambda X, Y_, Z: Y_ < Y + 5 + 2.2 * noise.value(X, 0, 0, 3, 435) - .4, pl)
    # wallpaper: rose with ivory stripes
    paper = By(lambda x, y, z: np.where((np.asarray(x) + np.asarray(z)) % 3 == 0, 1, np.where(noise.white(x, y, z, 436) > .86, 2, 0)), [ROSE, IVORY, N('plaster_rose_peeled')])
    w.fill(x0 + 1, Y + 6, z0 + 1, x1 - 1, Y + 11, z0 + 1, paper)
    w.fill(x0 + 1, Y + 6, z0 + 1, x1 - 1, Y + 6, z0 + 1, PLANK)
    # roof: the north slope stayed, the south slope is rafters
    keep = lambda X, Y_, Z: (Z <= -46 + 1.5 * noise.value(X, 0, 0, 2, 437)) & (noise.fbm(X, 0, Z, 3, 2, 438) < .72)
    for x, D in ((x0, Face(w, x0, z0, 'west', 11)), (x1, Face(w, x1, z1, 'east', 11))):
        for i in range(6):
            D.fill(i, Y + 11 + i, 10 - i, Y + 11 + i, pl2, where=lambda X, Y_, Z: Z <= -46 - (Y_ - Y - 11) * .3)
    ridge = roof(w, x0, z0, x1, z1, Y + 11, TEALR, 'x', keep=keep, hx=(x0 - 1, x1 + 1))
    for x in range(x0 + 1, x1, 3):
        n = 3 + (x % 2) * 1
        for i in range(n):
            w.set(x, Y + 15 - i, -46 + i, f'{BEAM}[axis=z]')
    w.fill(x0, Y + 16, -47, x1, Y + 16, -47, f'{BEAM}[axis=x]', where='air')
    # the room
    w.set(-31, Y + 6, -46, 'white_bed[part=foot,facing=north]'), w.set(-31, Y + 6, -47, 'white_bed[part=head,facing=north]')
    w.prop(-33, Y + 6, -50, N('clock_no_hands'), facing='south'), w.prop(-28, Y + 6, -50, N('map_table'), facing='south')
    w.prop(-29, Y + 6, -48, N('chair_mussels'), facing='north'), w.prop(-30, Y + 6, -50, N('gramophone'), facing='south')
    w.prop(-32, Y + 9, -50, N('hymn_board'), facing='south'), w.prop(-30, Y + 9, -50, N('porthole'), facing='south'), w.prop(-28, Y + 9, -50, N('deck_barometer'), facing='south')
    w.fill(-33, Y + 12, -48, -27, Y + 12, -48, f'{BEAM}[axis=x]')
    lantern(w, -30, Y + 11, -48, 1), lantern(w, -32, Y + 11, -48, 0)
    w.fill(-32, Y + 11, -51, -28, Y + 11, -51, GLOW)
    # west front, the one you walk towards
    W_ = Face(w, x0, z0, 'west', 11)
    door(W_, 6, 3)
    W_.quoins(Y + 1, Y + 10, us=(0,)), W_.quoins(Y + 1, Y + 4, us=(10,))
    W_.cornice(Y + 5, 0, 10)
    W_.window(3, Y + 7, 2, 3)
    W_.fill(5, Y + 7, 5, Y + 9, 'glass_pane')
    W_.fill(3, Y + 2, 4, Y + 3, GLOW)
    W_.prop(3, Y + 12, 'porthole'), W_.prop(4, Y + 12, 'porthole')
    # east front
    E_ = Face(w, x1, z1, 'east', 11)
    door(E_, 6, 3)
    E_.quoins(Y + 1, Y + 4, us=(0,)), E_.quoins(Y + 1, Y + 10, us=(10,))
    E_.cornice(Y + 5, 0, 10)
    E_.window(6, Y + 7, 2, 3), E_.fill(2, Y + 2, 3, Y + 3, GLOW)
    # south and north
    S = Face(w, x0, z1, 'south', 9)
    S.quoins(Y + 1, Y + 4), S.fill(4, Y + 2, 4, Y + 3, GLOW)
    S.prop(2, Y + 2, 'life_ring'), S.prop(6, Y + 3, 'starfish_wall')
    # the scale: 2 wide, dark and light, from the first cornice to far above the roof
    for y in range(Y + 1, Y + 24):
        d = 0 if y < Y + 4 else 1
        own = y > Y + 15                                                    # his own part: other boards, not quite straight
        o = 1 if own and y > Y + 19 else 0
        W_.set(0 + o, y, (IVORY if y % 2 else TAR) if not own else (N('plaster_rose') if y % 2 else IVORY), d)
        W_.set(1 + o, y, (TAR if y % 5 == 0 else IVORY) if not own else (PLANK if y % 3 else TAR), d)
    W_.set(1, Y + 24, f'{BEAM}[axis=y]', 1), W_.set(1, Y + 25, N('gull_post'), 1)
    W_.set(2, Y + 11, VTRIM, 1), W_.set(2, Y + 12, N('bronze_plate'), 1)     # the float that shows the level: above the roof line
    lantern(w, x0 - 1, Y + 4, -47, 0), lantern(w, x1 + 1, Y + 4, -47, 0), lantern(w, -30, Y + 4, -48, 0)


def door(F, u, n, y=None, h=4):
    """Opening n wide in a face, with a flat salt arch and jambs. Keeps the greybox opening."""
    y = Y if y is None else y
    F.fill(u - 1, y, u - 1, y + h, SALT), F.fill(u + n, y, u + n, y + h, SALT)
    F.fill(u, y, u + n - 1, y + h - 1, 'air')
    F.fill(u, y + h, u + n - 1, y + h, SALT)
    F.set(u, y + h - 1, STAIR + '[facing=@l,half=top]'), F.set(u + n - 1, y + h - 1, STAIR + '[facing=@r,half=top]')


def cabins(w):
    """Beach cabins of the bathing company. In summer there were forty; three still stand in their row."""
    x0, x1, z0, z1 = F_NETS
    a, _ = cabin(w, x0, x1, -43, -42, 3, 'east', TEAL, TEALR)
    b, _ = cabin(w, x0, x1, -41, -39, 4, 'east', ROSE, PLUMR)
    c, _ = cabin(w, x0, x1, -38, -37, 3, 'east', TEAL, TEALR, lit=False)
    cabin(w, -56, -55, -42, -41, 3, 'west', ROSE, PLUMR)                    # these two wandered off along the lane
    cabin(w, -42, -41, -51, -50, 3, 'west', TEAL, TEALR)
    B = Face(w, x0, z0, 'west', 7)
    B.prop(3, Y + 2, 'life_ring'), B.prop(1, Y + 2, 'starfish_wall'), B.fill(5, Y + 1, 6, Y + 1, N('fishing_net'), 0) if False else None
    b.prop(0, Y + 2, 'life_ring')


def covers(w):
    # fish market of the morning: stacked at the gate, 3 high
    cover(w, -91, -89, -51, -50, (('Hcn', 'bcS'), ('cub', 'cbc'), ('bcb', 'lcb'), ('p g', ' f ')))
    cover(w, -73, -72, -40, -39, (('Sb', 'nc'), ('kf', 'pB')))
    dinghy(w, -47, -45, -39, -38, TEAL, N('verdigris_stairs'), VSLAB)
    cover(w, -18, -17, -50, -49, (('wn', 'cS'), ('vC', 'pf')))
    dinghy(w, -5, -3, -51, -50)


def regatta_fleet(w):
    pass


def grandstand(w):
    pass


def lights(w):
    pass
