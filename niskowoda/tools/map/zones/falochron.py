"""FALOCHRON, the northern lane: a salt-stone breakwater in the wind. The town used to come here on Sundays.

West to east (the east half is the mirror, `decorate` gives each side its own small things):
  Kapitanat     the harbour master's office at the big lamp; he collected clocks, none of them ever agreed
  the Stump     the old lighthouse broke off above its gallery; somebody still pays for the light
  the Tower     the diving tower of the bathing company, three boards, thirty blocks above dry sand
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
from nkmap.parts import way_marks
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
BOARDS = {TEAL: N('boards_teal'), ROSE: N('boards_rose')}
GLOW, FENCE, DARK = N('lamp_lens'), N('timber_fence'), N('cathedral_stone')


def st(name, facing, half='bottom'):
    return f'{name}[facing={facing},half={half}]'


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
    """A line of small glass-bright flags, high over the heads: the line itself blocks, so never lower than 7 over a floor."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    n = int(max(abs(p1 - p0)))
    ew = abs(p1[0] - p0[0]) >= abs(p1[2] - p0[2])
    for i in range(n + 1):
        t = i / n
        q = p0 + (p1 - p0) * t
        x, y, z = int(math.floor(q[0])), int(math.floor(q[1] - 4 * sag * t * (1 - t))), int(math.floor(q[2]))
        if w.get(x, y, z) == 'minecraft:air':
            w.set(x, y, z, f'iron_chain[axis={"x" if ew else "z"}]')
            if i % step == 1 and w.get(x, y - 1, z) == 'minecraft:air':
                c = cols[(i // step) % len(cols)]
                w.set(x, y - 1, z, f'{c}_stained_glass_pane[' + ('east=true,west=true]' if ew else 'north=true,south=true]') if c != 'sail' else N('sail_torn') + f'[facing={"north" if ew else "east"}]')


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
        w.set(x, FALO + 1, z, N('timber_slab') if corbel and noise.fbm(a, 0, line, 7, 2, 341) > .60 else SLAB)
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


def pane(F, u, y, w=2, h=2, frame=BEAM):
    """Lit window flush in a thin wall, in a frame of beams."""
    F.fill(u - 1, y, u - 1, y + h - 1, f'{frame}[axis=y]'), F.fill(u + w, y, u + w, y + h - 1, f'{frame}[axis=y]')
    F.fill(u - 1, y + h, u + w, y + h, f'{frame}[axis=@a]')
    F.fill(u, y, u + w - 1, y + h - 1, GLOW)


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


def roof(w, x0, z0, x1, z1, y, fam, axis, over=1, keep=None, hx=None, eave=True):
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
            for yy, b in ((y + i, f'{fam.slab}[type=bottom]' if ridge else f'{fam.stairs}[facing={f}]'), (y + i - 1, f'{fam.stairs}[facing={dn if f == up else up},half=top]' if i == 0 else fam.block)):
                bx = (a0, yy, l, a1, yy, l) if axis == 'x' else (l, yy, a0, l, yy, a1)
                if yy == y + i or i or eave:
                    w.put(bx, keep, b, None if yy > y + i - 1 else 'air')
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
    diving_tower(w)
    boathouse(w)
    bastion_n(w)
    chess(w)
    wodowskaz(w)
    cabins(w)
    covers(w)
    regatta_fleet(w)
    grandstand(w)
    lights(w)
    mural(w)
    for v in ('sandstone', 'cut_sandstone', 'smooth_sandstone'):            # what is left of the raw masses of the greybox
        for b in BOUNDS:
            w.replace(b, v, SALT_OLD)


def lane_floor(w):
    y = LANE_Y
    w.fill(-99, y, FZ0, -1, y, FZ1, FLOOR)
    # sand that the sea left against the walls, in long tongues
    for z0, z1, s in ((FZ0, FZ0 + 7, 1), (FZ1 - 7, FZ1, -1)):
        e = z0 if s == 1 else z1
        f = lambda X, Z: noise.fbm(X, 0, Z, 9, 2, 321 + s) - .575 - .055 * np.abs(Z - e) + .22 * (noise.fbm(X, 0, Z, 3, 2, 325) - .5) + .05 * (noise.white(X, 0, Z, 323) - .5)
        w.put((-99, y, z0, -1, y, z1), lambda X, Y, Z: f(X, Z) > -.045, N('paving'))
        w.put((-99, y, z0, -1, y, z1), lambda X, Y, Z: f(X, Z) > -.012, N('wet_sand'))
        w.put((-99, y, z0, -1, y, z1), lambda X, Y, Z: f(X, Z) > .055 + .02 * noise.white(X, 0, Z, 326), N('damp_sand'))
        w.put((-99, y, z0, -1, y, z1), lambda X, Y, Z: f(X, Z) > .165 + .03 * noise.white(X, 0, Z, 324), Mix({N('sea_sand'): 5, N('shell_sand'): 1.4}, 4, 322))
    # salt kerbs with a run of small setts beside them, broken by drains
    for z in (FZ0, FZ1):
        w.fill(-99, y, z, -1, y, z, SALT)
    for x in range(-94, -8, 11):
        for z in (FZ0, FZ1):
            w.fill(x, y, z, x + 1, y, z, VGRATE)
            w.fill(x, y - 1, z, x + 1, y - 1, z, 'water')
            w.fill(x, y - 2, z, x + 1, y - 2, z, SALT)
    # the finish line of 1926, chequered, right in front of the boat house that did not get out of the way
    w.put((-78, y, FZ0 + 1, -77, y, FZ1 - 1), lambda X, Y, Z: (X + Z) % 2 == 0, N('mosaic_plain'))
    w.put((-78, y, FZ0 + 1, -77, y, FZ1 - 1), lambda X, Y, Z: (X + Z) % 2 == 1, N('cathedral_stone'))
    w.fill(-79, y, FZ0 + 1, -79, y, FZ1 - 1, N('bronze_trim')), w.fill(-76, y, FZ0 + 1, -76, y, FZ1 - 1, N('bronze_trim'))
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
        # its side towards the shelf: brick panels between salt piers, a string course that climbs with the ramp, lit portholes
        for x in range(head - 5, foot):
            top = FALO - 1 if x < head else int(SHELF + (FALO - SHELF) * (foot - x - .5) / (foot - head)) - 1
            for y in range(SHELF, top + 1):
                pier = (x - head) % 5 == 0 or x in (head - 5, foot - 1)
                b = N('paving') if y == SHELF or y == top - 1 else SALT if pier or y == top else WET if y == SHELF + 1 else Mix({BRICK: 5, N('salt_brick_mossy'): 1}, 3, 345)
                w.set(x, y, -57, b) if w.solid(x, y, -57, x, y, -57).all() and 'slab' not in w.get(x, y, -57) else None
            if (x - head) % 5 == 2 and top >= SHELF + 5:
                w.set(x, SHELF + 3, -57, N('lamp_medusa') if (x - head) % 10 == 2 else VGRATE)
                w.set(x, SHELF + 4, -57, VTRIM)
    t0, t1 = SHELF_TUNNEL
    w.tunnel(t0, -53, t1, -36, RYNEK, 5, 'z', 'round', 2.5, band=SALT_OLD, thick=1, where='solid')
    w.fill(t0, RYNEK, -53, t1, SHELF + 5, -52, 'air')
    c = (t0 + t1 + 1) / 2
    w.ramp([(c, -53, SHELF), (c, -40, RYNEK), (c, -35, RYNEK)], 5, SHELF_F, base=RYNEK - 1, clear=5)
    # the way to the baths: painted boards up to the hand rail, plaster above, ribs of salt stone, shop windows of the company
    feet = lambda z: np.clip(SHELF - (z + 53) * 4 / 13, RYNEK, SHELF)

    def skin(x, y, z):
        x, y, z = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, y, z)))
        h, v = y - np.floor(feet(z) + .01), noise.fbm(x, y, z, 4, 2, 346)
        return np.where(z % 5 == 2, 0, np.where(h < 1, 1, np.where(h < 3, 2, np.where(h < 4, 3, np.where(v > .6, 5, 4))))).astype(int)
    for x in (t0 - 1, t1 + 1):
        w.put((x, RYNEK, -52, x, 74, -37), None, By(skin, [N('salt_brick'), N('cobbles'), N('boards_teal'), TRIM, IVORY, N('plaster_ivory_peeled')]), 'solid')
        back = x - 1 if x == t0 - 1 else x + 1
        for z, goods in ((-51, ('umbrella', 'suitcases')), (-46, ('life_ring', 'bottle_ship')), (-41, ('shells_scatter', 'gramophone'))):      # 2 wide, between two ribs
            y0 = int(feet(z)) + 2
            w.fill(back, y0, z, back, y0 + 1, z + 1, N('boards_rose')), w.fill(x, y0 + 2, z, x, y0 + 2, z + 1, GLOW), w.fill(x, y0, z, x, y0 + 1, z + 1, 'air')
            for i, g in enumerate(goods):
                w.prop(x, y0, z + i, N(g), facing='east' if x == t0 - 1 else 'west')


PIERS = {}


def parapets(w):
    b0, b1 = F_BASTION_S[0], F_BASTION_S[1]
    P0 = para(w, -99, b0 - 1, -36, 'x', 1, gaps=[(-54, -51), (-47, -44), (-76, -73), PASSAGE_N], off=2)
    P0 += para(w, b1 + 1, -8, -36, 'x', 1, gaps=[(-11, -9)], off=4)
    para(w, b0, b1, F_BASTION_S[3], 'x', 1, gaps=[(-31, -28)], corbel=False)
    for x, o in ((b0, -1), (b1, 1)):
        para(w, -36, F_BASTION_S[3], x, 'z', o, corbel=False, plain=True)
    PIERS['S'] = P0
    n0, n1 = F_BASTION_N[0], F_BASTION_N[1]
    head1, head2 = SHELF_RAMP_1[1], SHELF_RAMP_2[1]
    P1 = para(w, -99, n0 - 1, -53, 'x', -1, gaps=[(head2 - 5, head2 - 1), (-79, -77)], off=5)
    P1 += para(w, n1 + 1, -1, -53, 'x', -1, gaps=[(-46, -44), (head1 - 5, head1 - 1), (-9, -7)], off=3)
    PIERS['N'] = P1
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
        crib(w, x0, x1, z0, z1, h)


def crib(w, x0, x1, z0, z1, h):
    """Breakwater crib: a cage of timber filled with stone, mussels at the foot, whatever the divers forgot on top."""
    y = SHELF
    w.fill(x0, y, z0, x1, y + h - 1, z1, Mix({N('salt_brick_shells'): 3, N('dead_coral_bone'): 1.2, N('cobbles'): 3, N('salt_brick_mossy'): 2}, 2, 353))
    w.fill(x0, y, z0, x1, y, z1, N('mussel_bed'))
    for yy in range(y + 1, y + h, 2):
        w.walls(x0, yy, z0, x1, yy, z1, N('salt_brick_mossy'), where=lambda X, Y_, Z: noise.white(X, Y_, Z, 354) > .5)
    for x in range(x0, x1 + 1, 3 if (x1 - x0) % 3 == 0 else 2):
        for z in (z0, z1):
            w.fill(x, y, z, x, y + h - 1, z, f'{N("hull_rib")}[axis=y]')
    w.fill(x0, y + h - 1, z0, x1, y + h - 1, z0, f'{BEAM}[axis=x]'), w.fill(x0, y + h - 1, z1, x1, y + h - 1, z1, f'{BEAM}[axis=x]')
    w.fill(x0, y + h - 1, z0 + 1, x0, y + h - 1, z1 - 1, f'{BEAM}[axis=z]'), w.fill(x1, y + h - 1, z0 + 1, x1, y + h - 1, z1 - 1, f'{BEAM}[axis=z]')
    if h > 5:                                                               # a landing for those who jump from the lane
        w.fill(x0 + 1, y + h - 1, z0 + 1, x1 - 1, y + h - 1, z1 - 1, PLANK)
        return
    pots = ('lobster_pot', 'coral_brain', 'tube_sponge', 'barrel_broken', 'kelp_tall', 'crate_fish', 'coral_fan', 'whale_vertebra', 'mooring_lamp')
    k = abs(x0)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if noise.white(np.array(x), 0, np.array(z), 355) < .4:
                w.prop(x, y + h, z, N(pots[k % len(pots)]), facing='south')
                k += 1
    w.prop(x0 + 1, y + h, z1, N('mooring_lamp'), facing='south')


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


def tub(w, x0, x1, z0, z1, side, load):
    """A tender 3 long and 2 wide, up to the gunwale in what it brought home: 1.5 high all over."""
    w.fill(x0, Y, z0, x1, Y, z1, side)
    w.fill(x0 + 1, Y, z0, x1 - 1, Y, z1, TRIM)
    w.fill(x0, Y, z0, x0, Y, z1, f'{RIB}[axis=y]')
    cover(w, x0, x1, z0, z1, ((), load))


def cabin(w, x0, x1, z0, z1, h, face, col, fam, lit=True, over=1):
    """Beach cabin: striped boards, a door with a lit light above it, a steep little roof whose ridge points at you."""
    ew = face in ('east', 'west')
    w.fill(x0, Y, z0, x1, Y + h - 1, z1, By(lambda x, y, z: (np.asarray(z) if ew else np.asarray(x)) % 2, [N('boards_cream'), BOARDS[col]]))
    W_, D_ = (z1 - z0 + 1, x1 - x0 + 1) if ew else (x1 - x0 + 1, z1 - z0 + 1)
    if W_ > 2:
        for x in (x0, x1):
            for z in (z0, z1):
                w.fill(x, Y, z, x, Y + h - 1, z, f'{BEAM}[axis=y]')
    corner = {'east': (x1, z1), 'west': (x0, z0), 'south': (x0, z1), 'north': (x1, z0)}
    F, B = Face(w, *corner[face], face, W_), Face(w, *corner[OPP[face]], OPP[face], W_)
    mid = W_ // 2
    F.fill(mid, Y, mid, Y + 1, TAR)
    F.set(mid, Y + 2, GLOW if lit else VGRATE)
    B.set(mid, Y + 2, N('verdigris_grate') if W_ > 2 else IVORY)
    axis = 'x' if ew else 'z'
    a = (x0 - over, x1 + over) if ew else (z0 - over, z1 + over)
    roof(w, x0, z0, x1, z1, Y + h, fam, axis, over=1, hx=a, eave=False)
    for i in range((W_ + 1) // 2 + 1):                                      # striped triangle under the roof, a knob on the ridge
        for D in (F, B):
            D.fill(i, Y + h + i, W_ - 1 - i, Y + h + i, BOARDS[col] if i % 2 else N('boards_cream'), where='air') if i <= W_ - 1 - i else None
    return F, B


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
        w.set(x, Y + 21, -38, f'{c}_wool')
    for a in (x0, x1):
        lantern(w, a, Y + 5, -40)
    for x in (x0 + 1, x0 + 2, x1 - 2, x1 - 1):
        w.prop(x, Y + 4, -38, N('awning'), facing='north')


def stump(w):
    """The old lighthouse broke off above its gallery. The lamp on the corner took over; nobody told the gulls."""
    x0, x1, z0, z1 = F_WINCH
    cx, cz = (x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2
    w.fill(x0, Y, z0, x1, Y, z1, SALT_OLD)
    w.walls(x0, Y, z0, x1, Y, z1, N('salt_brick_mossy'), where=lambda X, Y_, Z: noise.fbm(X, 0, Z, 3, 2, 402) > .5)
    for z, f in ((z0, 'south'), (z1, 'north')):
        w.fill(x0, Y + 1, z, x1, Y + 1, z, st(STAIR, f))
    for x, f in ((x0, 'east'), (x1, 'west')):
        w.fill(x, Y + 1, z0 + 1, x, Y + 1, z1 - 1, st(STAIR, f))
    top = lambda X, Z: 83.4 + .45 * (cz - Z - .5) - .45 * (X + .5 - cx) + 3.4 * (noise.value(X, 0, Z, 1.6, 403) - .5)
    band = By(lambda x, y, z: np.where((np.asarray(y) - Y - 2) // 3 % 2 == 0, np.where(noise.fbm(x, y, z, 4, 2, 404) > .68, 1, 0), np.where(noise.fbm(x, y, z, 4, 2, 405) > .66, 3, 2)),
              [IVORY, N('plaster_ivory_peeled'), ROSE, N('plaster_rose_peeled')])
    inr = lambda X, Z, q: (X + .5 - cx) ** 2 + (Z + .5 - cz) ** 2 <= q * q
    w.put((x0, Y + 1, z0, x1, 85, z1), lambda X, Y_, Z: inr(X, Z, 2.95) & (Y_ <= top(X, Z)), band)
    w.put((x0, Y + 3, z0, x1, 85, z1), lambda X, Y_, Z: inr(X, Z, 2.95) & (Y_ <= top(X, Z)) & (Y_ > top(X, Z) - 1), BRICK)
    w.put((x0, 79, z0, x1, 88, z1), lambda X, Y_, Z: inr(X, Z, 1.9), 'air')
    w.fill(-83, 78, -50, -82, 78, -49, GLOW)                                # somebody still pays for the light
    for i, (x, z, f) in enumerate(((-84, -49, 'north'), (-84, -50, 'north'), (-83, -51, 'east'), (-82, -51, 'east'), (-81, -50, 'south'))):
        w.set(x, 80 + i // 2, z, st(N('timber_stairs'), f))
    # what is left of the gallery: a corbelled ring with its railing, three sides (the street lamp needs the fourth)
    W_, E_, N_, S = Face(w, x0, z0, 'west', 6), Face(w, x1, z1, 'east', 6), Face(w, x1, z0, 'north', 6), Face(w, x0, z1, 'south', 6)
    for F, a, b in ((W_, 1, 4), (N_, 1, 4), (E_, 2, 4)):
        F.fill(a, Y + 5, b, Y + 5, f'{STAIR}[facing=@i,half=top]', 1, 'air')
        F.fill(a, Y + 6, b, Y + 6, VTRIM, 1, 'air')
        F.fill(a, Y + 7, b, Y + 7, N('timber_fence') if F is not E_ else 'air', 1, 'air')
    # narrow windows that climb with the stair, a door on both faces the lane sees
    for F, u, y in ((W_, 2, Y + 3), (E_, 3, Y + 3), (N_, 2, Y + 3), (W_, 3, Y + 8), (S, 3, Y + 6)):
        F.fill(u, y, u, y + (0 if y > Y + 4 else 1), GLOW)
    S.fill(2, Y + 1, 3, Y + 3, TAR), S.fill(1, Y + 1, 1, Y + 3, SALT), S.fill(4, Y + 1, 4, Y + 3, SALT), S.fill(1, Y + 4, 4, Y + 4, SALT)
    S.prop(4, Y + 3, 'life_ring', 1)
    W_.prop(1, Y + 3, 'life_ring', 1), W_.prop(4, Y + 3, 'starfish_wall', 1), W_.prop(3, Y + 3, 'deck_barometer', 1)
    E_.prop(1, Y + 3, 'starfish_wall', 1), E_.prop(4, Y + 3, 'life_ring', 1)


def diving_tower(w):
    """The diving tower of the bathing company, three boards, thirty blocks above the sand. "Do not run", says the sign."""
    x0, x1, z0, z1 = -93, -89, -73, -69
    for x in (x0, x1):
        for z in (z0, z1):
            w.fill(x, 36, z, x, 90, z, f'{BEAM}[axis=y]')
            w.fill(x - 1, 36, z - 1, x + 1, 44, z + 1, WET, where='air')
    for y in range(44, 88, 8):                                              # crossed braces, two sides each storey
        a, b = (z0, z1) if (y // 8) % 2 else (z1, z0)
        for x in (x0, x1):
            w.line((x + .5, y, a + .5), (x + .5, y + 8, b + .5), f'{BEAM}[axis=z]', where='air')
        for z in (z0, z1):
            w.line(((x0 if a == z0 else x1) + .5, y, z + .5), ((x1 if a == z0 else x0) + .5, y + 8, z + .5), f'{BEAM}[axis=x]', where='air')
    for y, L in ((70, 0), (78, 4), (85, 7)):                                # platforms with railings and their boards
        w.fill(x0 - 1, y, z0 - 1, x1 + 1, y, z1 + 1, PLANK)
        w.walls(x0 - 1, y, z0 - 1, x1 + 1, y, z1 + 1, TRIM)
        w.walls(x0 - 1, y + 1, z0 - 1, x1 + 1, y + 1, z1 + 1, FENCE, where='air')
        if L:
            w.fill(x1 + 1, y + 1, -72, x1 + 1, y + 1, -70, 'air')
            w.fill(x1 - 1, y + 1, -71, x1 + 1 + L, y + 1, -71, f'{N("timber_slab")}[type=bottom]')
            w.fill(x1 + 2, y, -71, x1 + 2, y, -71, st(N('timber_stairs'), 'west', 'top'))
    # striped sunroof with a flag, wind-torn
    for i in range(3):
        a, b, c, d = x0 - 1 + i, x1 + 1 - i, z0 - 1 + i, z1 + 1 - i
        w.put((a, 90 + i, c, b, 90 + i, d), lambda X, Y_, Z: ((X == a) | (X == b) | (Z == c) | (Z == d) | (i == 2)) & (noise.white(X, 0, Z, 471) > .08), By(lambda x, y, z: (np.asarray(x) + np.asarray(z)) % 2, [IVORY, ROSE]))
    w.fill(-91, 93, -71, -91, 97, -71, f'{BEAM}[axis=y]'), w.fill(-90, 96, -71, -88, 97, -71, ROSE), w.set(-88, 97, -71, 'air')
    w.set(-91, 89, -71, GLOW), lantern(w, x1 + 1, 77, -71, 0), lantern(w, x0 - 1, 84, z1 + 1, 0)
    # somebody's towel, the queue of gulls, and shoes that are still waiting
    w.prop(x0 + 1, 79, z1, N('umbrella'), facing='south'), w.prop(x1 + 4, 79, -71, N('gull_nest'), facing='south')
    w.prop(x0 + 2, 86, z1, N('suitcases'), facing='south'), w.prop(x1, 86, z0 + 1, N('gull_post'), facing='south')
    for x, y in ((x0 + 1, 81), (x1 - 1, 73)):
        w.prop(x, y, z1 + 1, N('life_ring'), facing='south') if w.get(x, y, z1) != 'minecraft:air' else None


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
            D.fill(i, Y + 5 + i, 10 - i, Y + 5 + i, PLANK, where=far)
    for x in (x0 + 2, x1 - 2):                                          # rafters that lost their tiles
        for i in range(4):
            for z in (z0 - 1 + i, z1 + 1 - i):
                w.fill(x, Y + 4 + i, z, x, Y + 4 + i, z, f'{BEAM}[axis=z]', where='air')
    up = lambda X, Y_, Z: (Y_ >= Y + 5)
    w.put((-72, Y + 5, -47, -56, Y + 9, -37), lambda X, Y_, Z: (np.abs(fr.loc(X, Y_, Z)[2]) < 2.6) & (np.abs(fr.loc(X, Y_, Z)[0]) < 7.4) & (fr.loc(X, Y_, Z)[1] > .4), 'air')
    boat(w, fr, 16, 5.4, 3.3, side=N('hull_planks'), strake=TRIM, bottom=N('tarred_planks'), where=up)
    mast(w, fr, 1.6, .5, 17)
    tatter = Mix({N('sailcloth'): 8, 'keep': 2.4}, 3, 424)
    sail(w, fr, 1.2, 4.2, 16, 7, tatter, 1.4, -1)
    sail(w, fr, 2.2, 3.4, 14, 5, Mix({TEAL: 5, N('plaster_teal_peeled'): 1, 'keep': 2.0}, 3, 425), 1.0, 1)
    w.line(fr.pt(1.2, 4.0), fr.pt(-6.4, 4.6), f'{BEAM}[axis=x]')
    # inside: pots and nets on the walls, a lamp, and the crate pile of the greybox as his trophies
    lantern(w, -66, Y + 4, -40, 0), lantern(w, -62, Y + 4, -45, 0)
    cover(w, -65, -63, -42, -41, (('cbS', 'nco'), ('kpf', 'pfB')))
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
    """A terrace that leans out towards the wave: the pensioners' chess board is its floor."""
    x0, x1, z0, z1 = F_BASTION_N
    w.put((x0 + 1, LANE_Y, z0 + 1, x0 + 16, LANE_Y, z0 + 6), lambda X, Y_, Z: ((X - x0 - 1) // 2 + (Z - z0 - 1) // 2) % 2 == 0, SALT)
    w.put((x0 + 1, LANE_Y, z0 + 1, x0 + 16, LANE_Y, z0 + 6), lambda X, Y_, Z: ((X - x0 - 1) // 2 + (Z - z0 - 1) // 2) % 2 == 1, N('paving_large'))
    w.fill(x0 + 1, LANE_Y, z0 + 7, x1 - 1, LANE_Y, z0 + 7, N('bronze_trim'))


def wind_rose(w, cx, cz, y):
    """Pale star in the floor of the south bastion; the needle has pointed at the pub since 1911."""
    ring(w, cx, cz, y, 3.4, N('bronze_trim'), 1.0)
    ring(w, cx, cz, y, 2.5, N('paving'))
    w.put((cx - 4, y, cz - 4, cx + 4, y, cz + 4), lambda X, Y_, Z: (np.abs(X + .5 - cx) * 2.6 + np.abs(Z + .5 - cz) < 3.4) | (np.abs(X + .5 - cx) + np.abs(Z + .5 - cz) * 2.6 < 3.4), SALT)
    w.fill(cx - 1, y, cz - 1, cx, y, cz, N('verdigris_tiles'))


def piece(w, x, z, y, kind, m):
    """Chess men three blocks wide, as tall as a house door and a half. m = Fam. (x, z) is the middle."""
    def around(yy, half, r=1, xx=0):
        for dx, dz, f in ((0, -1, 'south'), (0, 1, 'north'), (-1, 0, 'east'), (1, 0, 'west')):
            a, b = (1, 0) if dz else (0, 1)
            w.fill(x + dx * (1 + (xx if dx else 0)) - a * (1 + xx), yy, z + dz - b, x + dx * (1 + (xx if dx else 0)) + a * (1 + xx), yy, z + dz + b, st(m.stairs, f, half))
        w.fill(x - xx, yy, z, x + xx, yy, z, m.block)
    cross = lambda yy, b: (w.fill(x - 1, yy, z, x + 1, yy, z, b), w.fill(x, yy, z - 1, x, yy, z + 1, b))
    if kind == 'rook':
        w.fill(x - 1, y, z - 1, x + 1, y, z + 1, m.block), around(y + 1, 'bottom')
        cross(y + 2, m.block), cross(y + 3, m.block), around(y + 4, 'top')
        w.fill(x - 1, y + 5, z - 1, x + 1, y + 5, z + 1, m.block)
        for dx in (-1, 1):
            for dz in (-1, 1):
                w.set(x + dx, y + 6, z + dz, m.block)
    elif kind == 'pawn':
        w.fill(x - 1, y, z - 1, x + 1, y, z + 1, m.block), around(y + 1, 'bottom')
        w.fill(x, y + 2, z, x, y + 3, z, m.block), cross(y + 4, f'{m.slab}[type=bottom]'), w.set(x, y + 4, z, m.block)
        around(y + 5, 'top'), w.fill(x - 1, y + 6, z - 1, x + 1, y + 6, z + 1, m.block), around(y + 7, 'bottom')
    elif kind == 'knight':                                                  # five wide, seen in profile from the lane, looks at the enemy
        w.fill(x - 2, y, z - 1, x + 2, y, z + 1, m.block), around(y + 1, 'bottom', xx=1)
        key = {'X': m.block, 'e': N('bronze_plate'), 's': st(m.stairs, 'west'), 't': st(m.stairs, 'west', 'top'), 'm': f'{N("rope_block")}[axis=y]', 'a': st(m.stairs, 'west'), 'c': st(m.stairs, 'east', 'top')}
        for dy, row in enumerate(('.XXX.', 'mXXt.', 'mXX..', 'mXXXX', 'mXeXs', 'mXXs.', '.a...')):
            for i, c in enumerate(row):
                if c in key:
                    w.set(x - 2 + i, y + 2 + dy, z, key[c])
                    if dy < 6 and i < 4 and c in 'Xe':
                        w.set(x - 2 + i, y + 2 + dy, z + 1, key[c])


def chess(w):
    """The giant game goes on: the men stand on the outer piers with the wave behind them, one king lies in the sea."""
    white, black = SALTF, Fam(N('cathedral_stone'), N('cathedral_slab'), N('cathedral_stairs'))
    y = FALO - 1
    for x, k, m in ((-72, 'rook', black), (-68, 'pawn', white), (-60, 'knight', white), (-56, 'pawn', black)):
        r = 2 if k == 'knight' else 1
        w.fill(x - r, y, -63, x + r, y, -61, SALT)
        w.fill(x - r, y - 1, -63, x + r, y - 1, -63, st(STAIR, 'south', 'top'))
        w.fill(x - r, y - 1, -62, x + r, y - 1, -61, SALT)
        piece(w, x, -62, FALO, k, m)
    crag(w, -63, -71, 74, 3.4, 461, .22)
    for a, b, r in ((0, 1.4, 2.3), (1.4, 5.6, 1.15), (5.6, 6.6, 2.2), (6.6, 8.6, 1.7), (8.6, 9.4, .8)):       # the king, resigned
        w.cylinder(-70.4, 75.8, -69 + int(a), -69 + int(b), r, N('cathedral_stone') if r != 2.2 else N('bronze_plate'), axis='x')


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
    w.put((x0, Y + 5, z1, x1, Y + 7, z1), lambda X, Y_, Z: (Y_ < Y + 5 + 2.6 * noise.value(X, 0, 0, 2, 435) - 1.0) | ((X < x0 + 1) | (X > x1 - 1)) & (Y_ < Y + 7), pl2)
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
    pane(W_, 3, Y + 2, 1, 2)
    W_.prop(3, Y + 12, 'porthole'), W_.prop(4, Y + 12, 'porthole')
    # east front
    E_ = Face(w, x1, z1, 'east', 11)
    door(E_, 6, 3)
    E_.quoins(Y + 1, Y + 4, us=(0,)), E_.quoins(Y + 1, Y + 10, us=(10,))
    E_.cornice(Y + 5, 0, 10)
    E_.window(6, Y + 7, 2, 3), pane(E_, 3, Y + 2, 1, 2)
    # south and north
    S = Face(w, x0, z1, 'south', 9)
    S.quoins(Y + 1, Y + 4), pane(S, 4, Y + 2, 1, 2)
    S.prop(1, Y + 3, 'starfish_wall'), S.prop(7, Y + 2, 'life_ring')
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
    w.clear(x0 - 1, Y + 3, z0 - 1, x1 + 1, Y + 6, z0 - 1)                   # no eave to the north: the crab needs its 5 blocks
    cabin(w, -56, -55, -42, -41, 3, 'west', ROSE, PLUMR)                    # these two wandered off along the lane
    cabin(w, -42, -41, -51, -50, 3, 'west', TEAL, TEALR)
    B = Face(w, x0, z0, 'west', 7)
    B.prop(3, Y + 2, 'life_ring'), B.prop(1, Y + 2, 'starfish_wall')
    b.prop(0, Y + 2, 'life_ring')


def covers(w):
    # the last catch, stacked at the gate, 3 high
    cover(w, -91, -89, -51, -50, (('Hcn', 'bcS'), ('cub', 'cbc'), ('bcb', 'lcb'), ('p g', ' f ')))
    cover(w, -73, -72, -40, -39, (('Sb', 'nc'), ('kf', 'pB')))
    tub(w, -47, -45, -39, -38, TEAL, ('pCf', 'vkB'))
    cover(w, -18, -17, -50, -49, (('Hb', 'cS'), ('vC', 'pf')))
    tub(w, -5, -3, -51, -50, HULL, ('fvp', 'Bap'))
    # furniture stands against houses and high cover: next to a parapet it would be a step over it
    for x, z, n, f in ((-32, -41, 'town_bench', 'south'), (-30, -41, 'pot_plant', 'south'), (-27, -41, 'signpost', 'south'), (-59, -46, 'bicycle_coral', 'east'), (-59, -37, 'pot_plant', 'east'),
                       (-59, -57, 'cafe_table', 'north'), (-67, -56, 'town_bench', 'north'), (-63, -56, 'town_bench', 'north'), (-60, -57, 'chair_mussels', 'east'), (-69, -38, 'town_bench', 'west'), (-69, -47, 'signpost', 'west'), (-86, -39, 'post_box', 'north'),
                       (-86, -50, 'suitcases', 'west'), (-79, -51, 'town_bench', 'east'), (-15, -38, 'pot_plant', 'west'), (-15, -42, 'town_bench', 'west'), (-25, -51, 'piano_wreck', 'east')):
        w.prop(x, Y, z, N(n), facing=f)


def regatta_fleet(w):
    """The rest of the field, where the sea left it: on the rocks beside the course. Their sails still try."""
    crag(w, -27, -70, 73, 4.6, 441, .24)
    fr = Frame((-27, 72.2, -70), yaw=3, pitch=-6, roll=9)
    boat(w, fr, 17, 5.6, 3.6, side=HULL, strake=TRIM, bottom=TAR)
    mast(w, fr, 1.5, 1, 21)
    sail(w, fr, 1.0, 5, 20, 8, By(lambda x, y, z: np.where(noise.fbm(x, y, z, 3, 2, 442) > .66, 2, np.where((np.asarray(y) // 3) % 3 == 0, 1, 0)), [N('sailcloth'), ROSE, 'keep']), 1.6, -1)
    sail(w, fr, 2.2, 4, 17, 6, Mix({IVORY: 5, 'keep': 1.6}, 3, 443), 1.1, 1)
    crag(w, -9, -71, 74, 3.4, 444, .24)
    fr = Frame((-9, 73.4, -71), yaw=184, pitch=9, roll=-8)
    boat(w, fr, 12, 4.4, 2.8, side=TEAL, strake=IVORY, bottom=N('mussel_bed'))
    mast(w, fr, .8, 1, 15)
    sail(w, fr, .4, 4, 14, 6, Mix({N('sailcloth'): 5, N('teal_cloth'): 2, 'keep': 1.8}, 3, 445), 1.2, -1)
    # a bell buoy on its rock, and one that is a nest now
    for x, z, t, n in ((-37, -66, 75, 'buoy_bell'), (-18, -67, 74, 'gull_nest'), (-53, -67, 74, 'buoy_bell')):
        crag(w, x, z, t, 1.0, 446 + x, .16)
        w.set(x, t, z, N(n)) if w.get(x, t - 1, z) != 'minecraft:air' else None


def grandstand(w):
    """The regatta stand on stilts over the drained sea, turned towards the lane. Only the gulls still have tickets."""
    Y = FALO + 2
    x0, x1, z0, z1 = -51, -39, -76, -67
    for x in range(x0, x1 + 1, 4):                                          # stilts with cross braces
        for z in (z0, -71, z1):
            w.fill(x, 38, z, x, Y + (5 if z == z0 else 3 if z == -71 else 0), z, f'{BEAM}[axis=y]')
        for y in range(48, 72, 8):
            w.line((x + .5, y, z0 + .5), (x + .5, y + 8, z1 + .5), f'{BEAM}[axis=z]', where='air')
    for y in (60, 70):
        w.fill(x0, y, z1, x1, y, z1, f'{BEAM}[axis=x]')
    for i in range(5):                                                      # rows: a board to stand on, a bench behind it
        z = z1 - 2 * i
        w.fill(x0, Y + i, z - 1, x1, Y + i, z, PLANK)
        w.fill(x0, Y + i - 1, z - 1, x1, Y + i - 1, z, f'{BEAM}[axis=x]')
        w.fill(x0, Y + i + 1, z - 1, x1, Y + i + 1, z - 1, By(lambda x, y, z: noise.white(x, y, z, 451) > .12, ['air', st(N('timber_stairs'), 'north')]))
    w.fill(x0, Y - 2, z1 + 1, x1, Y, z1 + 1, By(lambda x, y, z: (np.asarray(x) // 2) % 2, [IVORY, TEAL]))      # striped cloth along the front
    w.fill(x0, Y + 1, z1 + 1, x1, Y + 1, z1 + 1, N('timber_slab'))
    # the canopy, half of it: striped cloth on thin posts, torn towards the east
    for x in (x0, x0 + 4, x0 + 8, x1):
        w.fill(x, Y + 1, z1 + 1, x, Y + 9, z1 + 1, FENCE), w.fill(x, Y + 5, z0, x, Y + 11, z0, f'{BEAM}[axis=y]', where='air')
    tear = lambda X, Z: noise.fbm(X, 0, Z, 4, 2, 452) + .035 * (X - x0) < .80
    for z in range(z0 - 1, z1 + 3):
        y = Y + 12 - (z - z0 + 1) // 4
        w.put((x0 - 1, y, z, x1 + 1, y, z), lambda X, Y_, Z: tear(X, Z), By(lambda x, y, z: (np.asarray(x) // 2) % 2, [IVORY, TEAL]))
    w.put((x0 - 1, Y + 8, z1 + 2, x1 + 1, Y + 8, z1 + 2), lambda X, Y_, Z: tear(X, Z) & (X % 2 == 0), By(lambda x, y, z: (np.asarray(x) // 2) % 2, [IVORY, TEAL]))
    for x in (x0 + 2, x0 + 6):
        w.set(x, Y + 8, z1 + 1, 'lantern[hanging=true]') if w.get(x, Y + 9, z1 + 1) != 'minecraft:air' else None
    # the audience, and the board with a result that nobody contested
    for x, i, n, f in ((-49, 0, 'gull_post', 'south'), (-46, 1, 'gull_nest', 'south'), (-41, 1, 'umbrella', 'south'), (-43, 2, 'gull_post', 'south'), (-50, 3, 'suitcases', 'south'), (-40, 4, 'gull_post', 'west')):
        w.prop(x, Y + i + 1, z1 - 2 * i, N(n), facing=f)
    w.fill(x0 + 1, Y + 6, z0, x0 + 6, Y + 9, z0, TAR, where='air')
    for i, x in enumerate(range(x0 + 1, x0 + 7, 2)):
        w.prop(x, Y + 8, z0 + 1, N('hymn_board'), facing='south')


def lights(w):
    """Every second pier carries a lamp, the ones between carry what a harbour leaves standing."""
    k = 0
    for line, zz, bend in (('S', -36, 'west'), ('N', -53, 'east')):
        for x, z in sorted(PIERS[line]):
            if not w.get(x, FALO + 1, z).startswith('niskowoda:salt'):
                continue
            t = ('lamp', 'gull', 'lamp', 'cap', 'bent', 'plant')[k % 6]
            k += 1
            if t == 'lamp':
                w.set(x, FALO + 2, z, N('street_lamp_pole')), w.set(x, FALO + 3, z, N('street_lamp'))
            elif t == 'bent':
                w.set(x, FALO + 2, z, SALT), w.set(x, FALO + 3, z, N('street_lamp_bent') + f'[facing={bend}]')
            elif t == 'gull':
                w.prop(x, FALO + 2, z, N('gull_post'), facing='south' if line == 'S' else 'north')
            elif t == 'cap':
                w.prop(x, FALO + 2, z, N('ship_lantern'), facing='south')
            elif t == 'plant':
                w.prop(x, FALO + 2, z, N('pot_plant'), facing='south')
    wind_rose(w, -29, -33, LANE_Y)
    # the long wall beside the ramps
    for a in (-20, -24, -78, -82):
        w.set(a, SHELF + 4 + (2 if a in (-24, -82) else 0), -52, N('lamp_medusa')), w.set(a, SHELF + 3 + (2 if a in (-24, -82) else 0), -52, VTRIM)
    # flag masts on the corners of the south bastion, a line of pennants to the ridge of the tide house
    x0, x1, z0, z1 = F_BASTION_S
    for x in (x0, x1):
        w.fill(x, FALO, z1, x, FALO + 1, z1, SALT), w.fill(x, FALO + 2, z1, x, FALO + 14, z1, f'{BEAM}[axis=y]')
        w.set(x, FALO + 15, z1, N('bronze_plate')), w.set(x, FALO + 16, z1, 'lightning_rod[facing=up]')
    cols = ('white', 'pink', 'sail', 'cyan', 'white', 'orange')
    pennants(w, (x0 + 1, FALO + 14, z1), (x1 - 1, FALO + 14, z1), 3.0, cols, 2)
    pennants(w, (x1, FALO + 14, z1 - 1), (-25, FALO + 15, -46), 2.0, cols, 2)
    # the stage: four lamps at its edges, nothing on it
    for x, z in ((-10, -53), (-8, -36)):
        w.set(x, FALO, z, SALT), w.set(x, FALO + 1, z, SALT), w.set(x, FALO + 2, z, N('street_lamp_pole')), w.set(x, FALO + 3, z, N('street_lamp'))


def mural(w):
    """South wall, towards the market: the whale that nobody finished."""
    art = ['IIIIIIIIII', 'IIWWIIIIII', 'IIIWIIIIpp', 'IITTTTIIpp', 'ITTTTTTIpI', 'ITeTTTTTpp', 'IWWWTTTpII', 'IIWWWpIIII', 'rrrrrrpppp']
    pal = {'I': IVORY, 'T': TEAL, 'W': N('mosaic_plain'), 'e': TAR, 'p': N('plaster_ivory_peeled'), 'r': N('plaster_rose_peeled')}
    for j, row in enumerate(art):
        for i, c in enumerate(row):
            w.set(-57 + i, 74 - j, -37, pal[c])
    w.fill(-58, 65, -37, -47, 65, -37, SALT)


def decorate(w, rng):
    """What must not repeat. The west side was tidied for the regatta; the east side belongs to the gulls and the weed."""
    east = lambda b: (-1 - b[3], b[1], b[2], -1 - b[0], b[4], b[5])
    way_marks(w, ((-95, LANE_Y, -39), (-67, SHELF_Y, -55), (-51, SHELF_Y, -55)))
    # the east lighthouse was teal, its cabins swapped their colours, its yacht sailed under a rose spinnaker
    box = (-86, FALO, -53, -79, 88, -46)
    w.replace(east(box), ROSE, TEAL), w.replace(east(box), N('plaster_rose_peeled'), N('plaster_teal_peeled'))
    for b in ((-15, FALO, -44, -11, 84, -36), (-57, FALO, -43, -54, 84, -40), (-43, FALO, -52, -40, 84, -49)):
        e = east(b)
        for a, b in ((TEAL, ROSE), (BOARDS[TEAL], BOARDS[ROSE])):
            w.replace(e, a, 'light_gray_wool'), w.replace(e, b, a), w.replace(e, 'light_gray_wool', b)
    w.replace(east((-75, 86, -50, -50, 100, -34)), TEAL, ROSE), w.replace(east((-75, 86, -50, -50, 100, -34)), N('plaster_teal_peeled'), N('plaster_rose_peeled'))
    w.replace(east((-35, FALO + 1, -53, -25, 95, -41)), TEAL, IVORY), w.replace(east((-35, FALO + 1, -53, -25, 95, -41)), N('plaster_teal_peeled'), N('plaster_ivory_peeled'))
    w.replace(east((-35, FALO + 1, -53, -25, 95, -41)), N('plaster_teal_foot'), N('plaster_ivory_foot'))
    w.replace(east((-53, FALO, -78, -37, 92, -64)), TEAL, ROSE), w.replace(east((-96, 88, -76, -86, 100, -66)), ROSE, TEAL)
    w.replace(east((-37, 77, -76, -17, 100, -64)), ROSE, TEAL), w.replace(east((-16, 77, -76, -2, 95, -64)), TEAL, ROSE)
    for x, y, n in ((-22, 71, 'life_ring'), (-19, 70, 'starfish_wall'), (-80, 71, 'starfish_wall'), (-77, 70, 'porthole'), (18, 70, 'porthole'), (21, 71, 'starfish_wall'), (79, 71, 'life_ring'), (76, 70, 'starfish_wall'),
                    (-58, 70, 'life_ring'), (57, 70, 'life_ring'), (-12, 71, 'porthole'), (13, 71, 'starfish_wall')):
        if w.get(x, y, -53) == 'minecraft:air' and w.solid(x, y, -52, x, y, -52).all():
            w.prop(x, y, -53, N(n), facing='north')
    # small life along the foot of the walls, never on the paths of the lamplighters
    foot = lambda X, Y_, Z: (Z <= FZ0) | (Z >= FZ1)
    for sgn, table in ((-1, (('shells_scatter', .05), ('sea_stars', .025), ('rope_coil', .025), ('barnacle_patch', .03))),
                       (1, (('sea_grass', .07), ('mussel_clump', .05), ('kelp_tuft', .04), ('gull_nest', .02), ('tide_puddle', .02)))):
        for i, (n, d) in enumerate(table):
            for z in (FZ0, FZ1):
                a, b = (-98, -13) if sgn < 0 else (12, 97)
                w.scatter((a, FALO, z, b, FALO, z), N(n), d, seed=470 + i + (z == FZ1) * 7, cluster=.3)
            w.scatter((-98 if sgn < 0 else 1, SHELF, SZ0, -1 if sgn < 0 else 97, SHELF, SZ0), N(n), d * 2, seed=480 + i, cluster=.3)
            w.scatter((-98 if sgn < 0 else 1, SHELF, SZ1, -1 if sgn < 0 else 97, SHELF, SZ1), N(n), d * 1.4, seed=490 + i, cluster=.3)
    # things that hang on the inside of the parapets
    for x, z, f, n in ((-88, -52, 'south', 'life_ring'), (-58, -37, 'north', 'starfish_wall'), (-20, -52, 'south', 'starfish_wall'), (-70, -37, 'north', 'life_ring'), (-13, -52, 'south', 'life_ring'),
                       (18, -52, 'south', 'life_ring'), (55, -37, 'north', 'life_ring'), (38, -52, 'south', 'starfish_wall'), (69, -37, 'north', 'starfish_wall'), (87, -52, 'south', 'starfish_wall')):
        if w.get(x, FALO, z) == 'minecraft:air':
            w.prop(x, FALO, z, N(n), facing=f)
    for x, z, n in ((-29, -44, 'umbrella'), (28, -44, 'message_bottles'), (-66, -45, 'rope_coil'), (62, -39, 'gull_nest'), (-40, -32, 'shells_scatter'), (31, -32, 'umbrella'), (-59, -58, 'message_bottles'), (59, -58, 'umbrella'),
                    (-95, -50, 'rope_coil'), (94, -38, 'gull_nest'), (39, -33, 'sea_grass'), (-18, -32, 'rope_coil')):
        if w.get(x, FALO, z) == 'minecraft:air':
            w.prop(x, FALO, z, N(n), facing='south')


