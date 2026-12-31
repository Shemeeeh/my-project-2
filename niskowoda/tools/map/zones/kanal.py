"""South lane: the drained town canal. Narrow, warm, wet; everything interesting happens above your head.

South bank, from the base to the middle: harbour office (13 stubborn people still queue) - bath house under a teal dome -
mussel farm that used to be a house - leaning house, propped with oars - glassworks with its kiln - house cut open like a
cake, bed and wallpaper on show - house with a fishing boat stuck in it - inn 'Under the Wreck' - rowing club.
North bank: city wall with the tide clock, water gate, barred boat vaults, bell shrine, hoists. In the lane: a cafe that is
not floating any more, a mussel barge, a hull somebody lives under. Above the middle: the galleon.

`shell()` is the frozen greybox (collision), everything after it is skin, relief above 5 blocks, or solid mass."""
import math
import numpy as np
from nkmap import noise, Fam, Mix, Grad, By
from scipy.ndimage import distance_transform_edt
from nkmap.layout import *
from nkmap.parts import way_marks
from nkmap.states import db, occupancy_bits

NAME = 'kanal'
BOUNDS = [(-99, 57, 17, -1, 111, 73), (-10, 72, 60, -1, 111, 85)]
ORDER = 50
BIOME = 'kanal'


# ====================================================================================================== materials ===
def nk(name, alt=None):
    """Custom block, or a vanilla stand-in while the block artists are still at it."""
    n = 'niskowoda:' + name
    return n if alt is None or n.partition('[')[0] in db.custom else alt


BRICK, SALT, BEAM, PLANK, TAR = nk('old_brick'), nk('salt_brick'), nk('timber_beam'), nk('timber_planks'), nk('tarred_planks')
BX, BZ = BEAM + '[axis=x]', BEAM + '[axis=z]'
HULL, RIB, TRIM = nk('hull_planks'), nk('hull_rib'), nk('hull_trim')
MUSSEL, MOSS, KELP = nk('mussel_bed'), nk('sea_moss'), nk('kelp_turf')
LENS, FOAMLAMP, JELLY = nk('lamp_lens'), nk('lamp_seafoam'), nk('lamp_medusa')
NET, BALE, CASK, ROPE = nk('fishing_net'), nk('net_bale'), nk('cask'), nk('rope_coil')
BRONZE, VERD = nk('bronze_plate'), nk('verdigris_plate')
FENCE, CARPET = nk('timber_fence'), nk('sea_moss_carpet')
RAW = 'mud_bricks'                                                         # greybox walls, painted over house by house
GLOW = LENS

WOOD = Fam(PLANK, nk('timber_slab'), nk('timber_stairs'), None, FENCE)
HULLF = Fam(HULL, nk('hull_slab'), nk('hull_stairs'), None, FENCE)
TARF = Fam(TAR, nk('tarred_slab'), nk('tarred_stairs'), None, FENCE)
SALTF = Fam(SALT, nk('salt_brick_slab'), nk('salt_brick_stairs'), nk('salt_brick_wall'))
PAVE = Fam(Mix({nk('paving_large'): 5, nk('paving'): 2, nk('cobbles'): 1.5}, 8, 21), nk('paving_slab'), nk('paving_stairs'), SALTF.wall, sub='tuff')
PLUM = Fam(nk('roof_plum'), nk('roof_plum_slab'), nk('roof_plum_stairs'), None)
TEAL = Fam(nk('roof_teal'), nk('roof_teal_slab'), nk('roof_teal_stairs'), None)
GREEN = Fam(nk('verdigris_tiles'), nk('verdigris_slab'), nk('verdigris_stairs'), None)
WALLF = Fam(RAW, SALTF.slab, SALTF.stairs, SALTF.wall)


def skin(color, seed=0, wet=60.8, bare=.20):
    """Plaster over brick. The water line is one level through the whole canal: mussels, algae, wet brick, then plaster."""
    pl = nk('plaster_' + color)

    def f(x, y, z):
        a, b = noise.fbm(x, y, z, 7, 2, seed + 40), noise.fbm(x, y, z, 4, 2, seed + 47)
        v = y + .5 - wet - (a - .5) * 5
        i = np.where(b > .74, 4, 3)
        i = np.where((v < 1.3) & (b > .42), 4, i)
        i = np.where(a > 1 - bare, 2, i)
        i = np.where(v < 0, 2, i)
        i = np.where((v < -.4) & (b > .60), 1, i)
        return np.where((v < -1.7) & (b < .52), 0, i)
    return By(f, [MUSSEL, MOSS, BRICK, pl, pl + '_peeled'])


def wetbrick(seed=0, wet=60.4, top=BRICK):
    def f(x, y, z):
        a, b = noise.fbm(x, y, z, 7, 2, seed + 40), noise.fbm(x, y, z, 4, 2, seed + 47)
        v = y + .5 - wet - (a - .5) * 3
        i = np.where(v < 0, 0, 3)
        i = np.where((v < 0) & (b > .60), 1, i)
        return np.where((v < -1.2) & (b < .55), 2, i)
    return By(f, [BRICK, MOSS, MUSSEL, top])


def stripes(a, b, dado=None, y0=0, axis='x', n=2):
    """Wallpaper."""
    return By(lambda x, y, z: np.where((y < y0) & (dado is not None), 2, ((x if axis == 'x' else z) // 1 % n == 0).astype(int)), [a, b, dado or a])


def foot_pass(w, box):
    """Plaster that sits on bare brick gets the torn edge texture."""
    x0, y0, z0, x1, y1, z1 = box
    reg = w.region(x0, y0 - 1, z0, x1, y1, z1)
    brick = w.block_lut(BRICK)[reg][:-1]
    for c in ('ivory', 'teal', 'rose'):
        for q in ('', '_peeled'):
            m = w.block_lut(nk(f'plaster_{c}{q}'))[reg][1:] & brick
            w.put(box, lambda X, Y, Z: m[Y - y0, Z - z0, X - x0], nk(f'plaster_{c}_foot'))


# ======================================================================================================== parts ===
def pr(name, facing='north'):
    return f'niskowoda:{name}[facing={facing}]'


DIR = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
BACK = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}


def on_wall(w, x, y, z, face, name, where='open'):
    """Prop on the `face` side of wall block x, y, z. None of these stop anybody."""
    dx, dz = DIR[face]
    w.fill(x + dx, y, z + dz, x + dx, y, z + dz, pr(name, face), where=where)


def wall_lamp(w, x, y, z, face, reach=1, drop=1, b='lantern'):
    """Bracket at wall block x, y, z with a lantern under its tip. The lantern hangs at y - drop; keep that 4 above a floor."""
    dx, dz = DIR[face]
    for k in range(1, reach + 1):
        w.set(x + dx * k, y, z + dz * k, FENCE)
    x, z = x + dx * reach, z + dz * reach
    for k in range(1, drop):
        w.set(x, y - k, z, 'iron_chain')
    w.set(x, y - drop, z, b + '[hanging=true]')


# ------------------------------------------------------------------------------------- sculpting on half blocks ---
def _candidates():
    out = [('block', '', 255), ('slab', '[type=bottom]', 15), ('slab', '[type=top]', 240)]
    n = 'minecraft:stone_brick_stairs'
    for shape in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
        for half in ('bottom', 'top'):
            for f in ('north', 'south', 'west', 'east'):
                p = dict(db.default(n), facing=f, half=half, shape=shape)
                out.append(('stairs', f'[facing={f},half={half},shape={shape}]', occupancy_bits(db.state_info(n, p)[0])[0]))
    return out


def _fit():
    """8 half-block cells -> the block, slab or stair that comes closest."""
    cand = _candidates()
    t, pop = np.zeros(256, np.int64), [bin(i).count('1') for i in range(256)]
    for p in range(1, 256):
        best, bc = 0, pop[p] * 1.0
        for i, (_, _, b) in enumerate(cand):
            c = pop[b & ~p] * 1.05 + pop[p & ~b]
            if c < bc - 1e-9:
                best, bc = i + 1, c
        t[p] = best
    t[[0b01010101, 0b10101010, 0b00110011, 0b11001100]] = 1                  # upright halves do not exist
    return cand, t


CAND, FIT = _fit()


def sculpt(w, box, fn, fams, pick=None, where=None):
    """fn(X, Y, Z) -> bool at the centres of half-block cells. fams: one Fam or a list, pick(X, Y, Z) -> index per block."""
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
    sel = FIT[bits]
    fams = fams if isinstance(fams, (list, tuple)) else [fams]
    which = 0
    if pick:
        which = np.broadcast_to(pick(*w.grid(c)), sel.shape)
    for fi, f in enumerate(fams):
        for i in np.unique(sel):
            q = (sel == i) & (which == fi)
            if i and q.any():
                kind, suffix, _ = CAND[i - 1]
                w.put(c, lambda X, Y, Z: q[Y - y0, Z - z0, X - x0], f.block if kind == 'block' else getattr(f, kind) + suffix, where)


TRIMF = Fam(TRIM, HULLF.slab, HULLF.stairs, None, FENCE)


def rowboat(w, at, L=7.0, B=1.6, D=1.9, yaw=0, roll=0, pitch=0, fams=None, seats=(-.18, .16), where=None, transom=True):
    """Clinker boat, hollow. at = middle of the keel; yaw 0 = bow to the east, 90 = bow to the south; roll 180 = keel up."""
    a, p, r = (math.radians(q) for q in (yaw, pitch, roll))
    f = np.array([math.cos(a) * math.cos(p), math.sin(p), math.sin(a) * math.cos(p)])
    s0 = np.array([-math.sin(a), 0, math.cos(a)])
    u0 = np.cross(s0, f)
    u0 = u0 if u0[1] >= 0 else -u0
    s, u = s0 * math.cos(r) + u0 * math.sin(r), u0 * math.cos(r) - s0 * math.sin(r)
    R = L / 2 + D + 1

    def loc(X, Y, Z):
        d = (X - at[0], Y - at[1], Z - at[2])
        return tuple(d[0] * v[0] + d[1] * v[1] + d[2] * v[2] for v in (f, u, s))

    def beam(t):
        e = np.clip(np.where(t > 0, t, t * (.86 if transom else 1)) * 2 / L, -1, 1)
        return B * np.maximum(0, 1 - np.abs(e) ** 2.6) ** .75 * (np.abs(t) <= L / 2)

    def shape(X, Y, Z):
        t, v, q = loc(X, Y, Z)
        rise = .5 * np.clip((np.abs(t) * 2 / L - .55) / .45, 0, 1) ** 2
        b = beam(t) * np.clip(.42 + .62 * np.clip((v - rise) / D, 0, 1) ** .6, 0, 1)
        out = (v >= rise) & (v <= D + rise) & (np.abs(q) <= b)
        inn = (v >= rise + .6) & (np.abs(q) <= b - .72) & (np.abs(t) < L / 2 - .7)
        for k in seats:
            inn &= ~((np.abs(t - k * L) < .5) & (v > D - .9) & (v < D - .25))
        return out & ~inn

    def pick(X, Y, Z):
        t, v, q = loc(X + .5, Y + .5, Z + .5)
        return (v > D - .55).astype(int)
    box = (at[0] - R, at[1] - R, at[2] - R, at[0] + R, at[1] + R, at[2] + R)
    sculpt(w, box, shape, fams or [HULLF, TRIMF], pick if fams is None or len(fams) > 1 else None, where)


def grille(w, plane, a0, a1, y0, y1, face, out, depth=4, bars='waxed_oxidized_copper_bars', ring=SALT, lamp=LENS, wall=BRICK, arch=True, key=None):
    """Barred, lit vault behind a wall face (collision stays flush). plane 'z': a = x, face = z. Returns set/prop helpers
    in (a, y, d) coordinates, d = 1 .. depth behind the bars."""
    def box(a, y, d, a2, y2, d2):
        q, q2 = face - out * d, face - out * d2
        return (a, y, q, a2, y2, q2) if plane == 'z' else (q, y, a, q2, y2, a2)
    w.fill(*box(a0 - 1, y0 - 1, 1, a1 + 1, y1 + 1, depth + 1), wall, where='solid')
    w.fill(*box(a0, y0, 1, a1, y1, depth), 'air')
    if ring:
        w.fill(*box(a0 - 1, y0, 0, a1 + 1, y1 + 1, 0), ring, where='solid')
    w.fill(*box(a0, y0, 0, a1, y1, 0), bars)
    lo, hi = ('west', 'east') if plane == 'z' else ('north', 'south')
    if arch and a1 - a0 >= 2:
        for a, f in ((a0, lo), (a1, hi)):
            for d in (0, 1):
                w.fill(*box(a, y1, d, a, y1, d), f'{SALTF.stairs}[half=top,facing={f}]')
    if key:
        m = (a0 + a1) // 2
        w.fill(*box(m, y1 + 1, 0, m if (a1 - a0) % 2 == 0 else m + 1, y1 + 1, 0), key)
    if lamp:
        w.fill(*box(a0, y1, depth + 1, a1, y1, depth + 1), lamp)
    looks = {('z', 1): 'south', ('z', -1): 'north', ('x', 1): 'east', ('x', -1): 'west'}[plane, out]

    def put(a, y, d, name, facing=None):
        b = name if ':' in name or name in ('lantern[hanging=true]', 'iron_chain') else pr(name, facing or looks)
        w.fill(*box(a, y, d, a, y, d), b)
    return put


def glow_window(w, x0, x1, y0, y1, z, out=-1, frame=SALT, deep=1, sill=True, pane=None, bars=True, glow=GLOW, head=None):
    """Lit window: reveal `deep` blocks into the wall, pane, lamp glass behind it. out = direction of the street in z."""
    zi = z - out * deep
    w.fill(x0 - 1, y0 - 1, z, x1 + 1, y1 + 1, z, frame) if frame else None
    w.fill(x0, y0, min(z, zi), x1, y1, max(z, zi), 'air')
    w.fill(x0, y0, zi, x1, y1, zi, pane or glow)
    w.fill(x0, y0, zi - out, x1, y1, zi - out, glow)
    if head:
        w.fill(x0 - 1, y1 + 1, z, x1 + 1, y1 + 1, z, head)
    if sill:
        f = 'south' if out < 0 else 'north'
        w.fill(x0 - 1, y0 - 1, z + out, x1 + 1, y0 - 1, z + out, f'{SALTF.stairs}[half=top,facing={f}]', where='air')


def shutters(w, x0, x1, y0, y1, z, out=-1, b=nk('timber_trapdoor')):
    """Open shutters flat on the wall left and right of an opening. Only where nobody walks."""
    f = 'north' if out < 0 else 'south'
    for x in (x0 - 1, x1 + 1):
        w.fill(x, y0, z + out, x, y1, z + out, f'{b}[open=true,facing={f}]', where='air')


def corbels(w, xs, y, z=56, mat=WOOD, two=True):
    for x in xs:
        w.set(x, y, z, f'{mat.stairs}[half=top,facing=south]')
        if two:
            w.set(x, y, z - 1, f'{mat.slab}[type=top]')


def cornice(w, x0, x1, y, z, mat=SALTF, facing='south'):
    w.fill(x0, y, z, x1, y, z, f'{mat.stairs}[half=top,facing={facing}]', where='open')


def hanging_lamp(w, x, y, z, drop=1, b='lantern'):
    """y = ceiling block; lamp hangs `drop` below it on a chain."""
    for k in range(1, drop):
        w.set(x, y - k, z, 'iron_chain')
    w.set(x, y - drop, z, b + '[hanging=true]')


def chimney(w, x, z, y0, y1, r=1, cap=True):
    w.fill(x, y0, z, x + r, y1, z + r, Mix({BRICK: 5, nk('salt_brick_cracked'): 1}, 3, x))
    if cap:
        w.fill(x - 1, y1, z - 1, x + r + 1, y1, z + r + 1, SALTF.slab + '[type=top]', where='air')
        w.fill(x, y1 + 1, z, x + r, y1 + 1, z + r, SALTF.slab)
        w.set(x, y1 + 1, z, 'flower_pot')


def roof_patch(w, box, chance=.14, seed=0):
    """Holes in the tiles, mended with planks and tar."""
    w.recolor(box, {nk('roof_plum'): nk('timber'), nk('roof_teal'): nk('timber')}, chance, scale=3.5, seed=seed)


def slab_tops(w, box, block, slab, where_y=None):
    """Half steps on stepped domes and cones: a slab on every tread that touches the next riser."""
    x0, y0, z0, x1, y1, z1 = box
    m = w.block_lut(block)[w.region(x0 - 1, y0 - 1, z0 - 1, x1 + 1, y1, z1 + 1)]
    a = w.region(x0 - 1, y0 - 1, z0 - 1, x1 + 1, y1, z1 + 1) == 0
    lay = m[1:]
    side = np.zeros_like(lay)
    side[:, 1:] |= lay[:, :-1]
    side[:, :-1] |= lay[:, 1:]
    side[:, :, 1:] |= lay[:, :, :-1]
    side[:, :, :-1] |= lay[:, :, 1:]
    ok = a[1:] & m[:-1] & side
    w.put(box, lambda X, Y, Z: ok[Y - y0, Z - z0 + 1, X - x0 + 1], slab)


def crate(w, x0, y0, z0, x1, y1, z1, face=PLANK, edge=BEAM):
    """One big crate; edge beams follow their axis."""
    w.fill(x0, y0, z0, x1, y1, z1, face)
    ex, ez = (edge + '[axis=x]', edge + '[axis=z]') if edge in (BEAM, RIB) else (edge, edge)
    for y in (y0, y1):
        for z in (z0, z1):
            w.fill(x0, y, z, x1, y, z, ex)
        for x in (x0, x1):
            w.fill(x, y, z0 + 1, x, y, z1 - 1, ez) if z1 - z0 > 1 else None
    for x in (x0, x1):
        for z in (z0, z1):
            w.fill(x, y0, z, x, y1, z, edge)


def balustrade(w, pts, y, gaps=(), post=BEAM, fence=FENCE, top=None, every=4, crown=None):
    """1.5 high for the player. Posts every few blocks, see-through between them."""
    x0, z0, x1, z1 = pts
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            a, lo, hi = (x, x0, x1) if z0 == z1 else (z, z0, z1)
            if any(g0 <= a <= g1 for g0, g1 in gaps):
                continue
            edge = a in (lo, hi) or any(a in (g0 - 1, g1 + 1) for g0, g1 in gaps)
            if edge or (a - lo) % every == 0:
                w.set(x, y, z, post)
                w.set(x, y + 1, z, crown or f'{WOOD.slab}')
            else:
                w.set(x, y, z, fence)
                w.set(x, y + 1, z, top or 'air')


# =================================================================================================== the greybox ===
def shell_houses(w):
    g = KANAL
    w.fill(-99, g, 57, -1, 73, 72, RAW)
    for name, x0, x1, gal in HOUSES:
        tall = gal == GALLERY_HIGH
        w.clear(x0, gal, 58, x1, 80, 67)                                  # gallery room, open upwards
        w.clear(x0, 74, 57, x1, 80, 72)
        if tall:
            w.clear(x0, g, 58, x1, gal - 2, 67)                           # ground arcade, 8 high
            w.fill(x0, g - 1, 58, x1, g - 1, 67, PAVE.block)
        w.fill(x0, gal - 1, 55, x1, gal - 1, 67, PLANK)                   # floor and balcony
        w.fill(x0, gal - 2, 56, x1, gal - 2, 56, BX)
        w.fill(x0, g, 57, x0, 73, 67, RAW)                                # party wall at the west end
        for x in range(x0 + 1, x1 + 1):                                   # front wall
            k = (x - x0 - 1) % 6
            if tall and k != 5 and x < x1:
                w.fill(x, g, 57, x, g + 4 + (0 < k < 4), 57, 'air')
            if k in (1, 2, 3):                                            # windows and balcony doors alternate
                door = ((x - x0 - 1) // 6) % 2 == 0
                w.clear(x, gal, 57, x, gal + 3 + (k == 2), 57)
                if not door:
                    w.set(x, gal, 57, RAW), w.set(x, gal + 1, 57, SALTF.slab)
    # H0 under the bow: a closed boathouse
    w.fill(-8, 58, 57, -1, 73, 72, RAW)

    # stairs: ground of a tall house -> low gallery next door, back strip: ramps low <-> high
    back = (63, 67)
    def up(xa, fa, xb, fb, z0, z1, base):
        w.ramp([(xa, (z0 + z1 + 1) / 2, fa), (xb, (z0 + z1 + 1) / 2, fb)], z1 - z0 + 1, WOOD, base=base, clear=6)
    for hx0, hx1, nx in ((-57, -42, -41), (-99, -75, -74)):               # H3 -> H2, H5 -> H4
        w.clear(hx1 - 8, 66, 58, hx1, 66, 62)
        up(hx1 - 9, KANAL, hx1 + 1, GALLERY_LOW, 58, 62, KANAL)
        w.fill(nx, GALLERY_LOW - 1, 58, nx, GALLERY_LOW - 1, 62, PLANK)
        w.clear(nx, GALLERY_LOW, 58, nx, GALLERY_LOW + 5, 62)
        balustrade(w, (hx1 - 8, 63, hx1, 63), GALLERY_HIGH)
        for z in range(58, 63):
            w.set(hx1 - 9, GALLERY_HIGH, z, FENCE)
        w.clear(hx1 - 8, 65, 55, hx1, 68, 56)                             # no balcony in front of the stair well
        w.clear(hx1 - 7, GALLERY_HIGH - 2, 57, hx1 - 1, GALLERY_HIGH + 3, 57)
    for (x0, x1) in ((-41, -24), (-74, -58)):                             # inside H2 and H4
        mid = (x0 + x1 + 1) // 2
        up(mid, GALLERY_LOW, x0 + 1, GALLERY_HIGH, *back, GALLERY_LOW)
        up(mid, GALLERY_LOW, x1 + 1, GALLERY_HIGH, *back, GALLERY_LOW)
        for xw in (x0, x1 + 1):
            w.fill(xw, GALLERY_LOW, back[0], xw, GALLERY_HIGH - 1, back[1], PLANK)
            w.clear(xw, GALLERY_HIGH, back[0], xw, GALLERY_HIGH + 5, back[1])
    # H1: stair up to the wreck
    w.stairs(-17, GALLERY_HIGH, 63, 'east', 5, 9, WOOD, base=GALLERY_HIGH, clear=7)
    w.fill(-8, 74, 63, -8, 75, 67, PLANK)
    w.clear(-8, 76, 63, -8, 83, 67)
    w.fill(-23, 58, 57, -23, 73, 57, RAW)

    # balcony rails with gaps to jump down (never above the middle of the lane)
    for name, x0, x1, gal in HOUSES:
        gaps = [(x0 + 3, x0 + 5)]
        if name == 'H2':
            gaps.append((-39, -36))          # the barge continues the balcony
        if name == 'H4':
            gaps = [(-71, -70), (-62, -60)]
        if name in ('H3', 'H5'):
            gaps.append((x1 - 8, x1))
        if name in ('H2', 'H1'):
            balustrade(w, (x0, 55, x1, 55), gal, gaps)
        elif name == 'H3':
            balustrade(w, (x0, 55, x1, 55), gal, gaps, post=BRICK, fence='waxed_oxidized_copper_bars', crown=SALTF.slab, top=SALTF.slab)
        elif name == 'H5':
            balustrade(w, (x0, 55, x1, 55), gal, gaps, post=SALT, fence=SALTF.wall, crown=SALTF.slab, top=SALTF.slab)
        else:
            balustrade(w, (x0, 55, x1, 55), gal, gaps, post=RIB, fence=HULL, crown=HULLF.slab, top=HULLF.slab)
    # back stop for climbers, and nobody walks along the wall tops from the wreck
    w.fill(-23, 74, 57, -9, 77, 57, 'barrier'), w.fill(-23, 74, 58, -23, 77, 67, 'barrier'), w.fill(-99, 74, 57, -99, 111, 67, 'barrier')
    w.fill(-99, 74, 68, -8, 111, 68, 'barrier')


# ================================================================================================= south bank ===
def paint_houses(w):
    """Skins from pavement to eaves; the mass behind is hidden and free."""
    for (x0, x1), p in (((-99, -87), skin('ivory', 1)), ((-86, -75), skin('teal', 2)), ((-74, -68), None), ((-67, -58), skin('rose', 4)),
                        ((-57, -42), wetbrick(5)), ((-41, -34), skin('ivory', 6)), ((-33, -24), skin('teal', 7)), ((-23, -9), skin('rose', 8)), ((-8, -1), None)):
        w.put((x0, 58, 57, x1, 73, 72), None, p or Mix({TAR: 6, nk('hull_planks'): 1}, 5, 3), RAW)
    # inside: wallpaper upstairs, damp brick under the arcades
    paper = {'H5': stripes(nk('plaster_teal'), nk('plaster_ivory'), PLANK, 69), 'H4': PLANK, 'H3': BRICK,
             'H2': stripes(nk('plaster_rose'), nk('plaster_ivory'), PLANK, 65), 'H1': stripes(nk('plaster_ivory'), nk('plaster_ivory'), PLANK, 69)}
    for name, x0, x1, gal in HOUSES:
        w.fill(x0, gal, 68, x1, 73, 68, paper[name])
        for x in range(x0, x1 + 1, 6):
            w.fill(x, gal, 68, x, 73, 68, BEAM)
        w.fill(x0, 73, 68, x1, 73, 68, BX)
    # ceilings over the galleries; open to the sky over the inn stair and over one half of the cut-open house
    for x0, x1, z0, z1 in ((-99, -75, 58, 67), (-74, -58, 58, 67), (-57, -42, 58, 67), (-41, -24, 58, 67), (-23, -8, 58, 62)):
        w.fill(x0, 73, z0, x1, 73, z1, PLANK, where='air')
        for x in range(x0 + 2, x1, 5):
            w.fill(x, 72, z0, x, 72, z1, BZ, where='air')
    # arcade: arches of brick with salt keystones, ribs under the gallery floor
    for x0, x1 in ((-99, -75), (-57, -42), (-23, -8)):
        for x in range(x0, x1 + 1):
            k = (x - x0 - 1) % 6
            if k == 5 or x == x0:
                w.fill(x, 58, 57, x, 62, 57, wetbrick(9))
                w.set(x, 63, 57, nk('cathedral_carved')), w.set(x, 64, 57, SALT)
                w.set(x, 65, 56, f'{SALTF.stairs}[half=top,facing=south]')
            elif w.get(x, 63, 57) != 'minecraft:air':
                w.set(x, 63, 57, f'{SALTF.stairs}[half=top,facing={"west" if k == 0 else "east"}]')
            w.set(x, 64, 57, SALT) if k == 2 else None
        for x in range(x0 + 3, x1, 6):
            w.fill(x, 65, 58, x, 65, 67, BZ, where='air')


def kantor(w):
    """x -99..-87: harbour office. Stepped gable, hoist with a crate that nobody signed for."""
    p = skin('ivory', 1)
    w.fill(-99, 74, 57, -87, 77, 72, p)
    top = {i: 78 + 2 * i for i in range(7)}
    for i in range(7):                                                      # crow-stepped gable, roof behind it
        w.fill(-99 + i, 78 + 2 * i, 57, -87 - i, 79 + 2 * i, 57, p)
        for x in (-99 + i, -87 - i):
            w.set(x, 80 + 2 * i, 57, SALTF.slab)
            w.set(x, 79 + 2 * i, 57, SALT)
    w.set(-93, 92, 57, SALT), w.set(-93, 93, 57, nk('gull_post') + '[facing=north]')
    w.gable(-99, 58, -87, 72, 78, PLUM, 'z', over=0, steep=2, gable_wall=p)
    cornice(w, -99, -87, 73, 56), cornice(w, -99, -87, 78, 56)
    for x in (-97, -93, -89):
        glow_window(w, x, x, 75, 76, 57, head=nk('cathedral_carved'))
    glow_window(w, -95, -91, 80, 82, 57, frame=SALT, pane=nk('stained_glass_bell'))
    w.fill(-93, 79, 57, -93, 83, 57, SALT)
    # hoist beam with a crate over the lane edge
    w.fill(-93, 85, 53, -93, 85, 58, BZ), w.set(-93, 84, 56, f'{WOOD.stairs}[half=top,facing=south]')
    w.fill(-93, 81, 54, -93, 84, 54, 'iron_chain')
    crate(w, -94, 78, 53, -92, 80, 55, face=PLANK)
    w.set(-93, 81, 54, nk('crate_cat') + '[facing=north]') if False else None
    # emblem over the middle arch and the counter at the back of the arcade
    w.fill(-95, 69, 57, -91, 69, 57, SALT, where=nk('plaster_*'))


def bath_house(w):
    """x -86..-75: 'Laznia'. The only place in town that has not noticed any difference."""
    p = skin('teal', 2)
    w.fill(-86, 74, 57, -75, 75, 72, p)
    w.fill(-86, 71, 57, -75, 72, 57, nk('verdigris_tiles'))
    w.fill(-86, 73, 57, -75, 73, 57, nk('verdigris_trim')), cornice(w, -86, -75, 74, 56)
    w.fill(-86, 76, 57, -75, 76, 57, SALT), w.fill(-86, 76, 58, -75, 76, 72, PLUM.block)
    for x in (-86, -82, -79, -75):
        w.set(x, 77, 57, SALT), w.set(x, 78, 57, nk('cathedral_carved'))
    # drum, windows, dome, lantern
    cx, cz = -80, 65
    w.cylinder(cx, cz, 76, 81, 6.3, p)
    w.cylinder(cx, cz, 82, 82, 6.9, nk('verdigris_trim'))
    for a in range(12):
        t = math.radians(a * 30 + 15)
        x, z = cx + 6 * math.cos(t), cz + 6 * math.sin(t)
        xi, zi = math.floor(x), math.floor(z)
        w.fill(xi, 78, zi, xi, 80, zi, LENS if a % 3 else JELLY)
    w.dome(cx, 83, cz, 6.4, TEAL.block, t=None, height=6.6)
    slab_tops(w, (-88, 83, 57, -73, 90, 73), TEAL.block, TEAL.slab)
    w.cylinder(cx, cz, 89, 90, 1.9, SALT), w.cylinder(cx, cz, 91, 92, 1.5, FOAMLAMP), w.cylinder(cx, cz, 93, 93, 1.9, nk('verdigris_trim'))
    w.cone(cx, cz, 94, 3, 1.9, GREEN.block)
    w.fill(cx - 1, 95, cz - 1, cx, 96, cz, GREEN.block), w.fill(cx - 1, 97, cz - 1, cx - 1, 98, cz - 1, 'waxed_oxidized_lightning_rod')


def mussel_house(w):
    """x -74..-68: they moved out, the mussels moved in, business is good."""
    p = Mix({TAR: 6, HULL: 1}, 5, 3)
    w.fill(-74, 74, 57, -68, 79, 72, p)
    w.gable(-74, 57, -68, 72, 80, TARF, 'z', over=0, gable_wall=p)
    w.fill(-74, 79, 56, -68, 79, 56, BX)
    for x in (-74, -71, -68):
        w.fill(x, 63, 57, x, 79, 57, RIB)
    for y, x in ((75, -73), (75, -70)):
        glow_window(w, x, x + 1, y, y + 1, 57, frame=None, sill=False)
    # mussels climb the front in big tongues
    w.put((-74, 58, 57, -68, 84, 57), lambda X, Y, Z: noise.fbm(X, Y, Z, 5, 2, 71) > .42 + .035 * (Y - 58) - .25 * (Y < 63), MUSSEL, 'full')
    # booms with mussel ropes over the barge
    for x, n in ((-73, 5), (-70, 6), (-68, 4)):
        w.fill(x, 77, 49, x, 77, 57, BZ)
        w.set(x, 76, 56, f'{WOOD.stairs}[half=top,facing=south]')
        for k, z in enumerate(range(49, 56, 2)):
            L = n - (k + x) % 3
            w.fill(x, 77 - 1, z, x, 77 - 1, z, 'iron_chain')
            w.fill(x, 76 - L, z, x, 75, z, Mix({MUSSEL: 6, KELP: 1}, 2, x))


def leaning_house(w):
    """x -67..-58: leans over the canal like a man looking for his keys."""
    p = skin('rose', 4)
    w.fill(-67, 74, 57, -58, 84, 72, p)
    for y0, y1, z in ((69, 73, 56), (74, 78, 55), (79, 83, 54)):
        w.fill(-67, y0, z, -58, y1, 57, p)
        w.fill(-67, y0 - 1, z, -58, y0 - 1, z, f'{WOOD.stairs}[half=top,facing=south]')
        for x in (-67, -63, -58):
            w.fill(x, y0, z, x, y1, z, BEAM)
        w.fill(-67, y1, z, -58, y1, z, BX)
    w.fill(-67, 69, 56, -58, 69, 56, BX)
    glow_window(w, -66, -65, 75, 76, 55, frame=None), glow_window(w, -61, -60, 75, 76, 55, frame=None)
    glow_window(w, -66, -65, 80, 81, 54, frame=None), glow_window(w, -61, -60, 80, 81, 54, frame=None, glow=PLANK)
    glow_window(w, -61, -60, 70, 71, 56, frame=None, sill=False)
    for x0, y, z in ((-66, 75, 55), (-61, 80, 54)):
        shutters(w, x0, x0 + 1, y, y + 1, z)
    # roof slides forward as well; ridge along the canal
    w.gable(-67, 54, -58, 72, 84, TEAL, 'x', over=1, gable_wall=p)
    chimney(w, -65, 66, 90, 96)
    w.set(-60, 94, 63, nk('gull_nest') + '[facing=north]')
    # props: ship's spars from the balcony posts to the second floor
    for x in (-67, -63, -58):
        w.curve([(x + .5, 65, 55.4), (x + .5, 70, 54.4), (x + .5, 74, 53.6)], BEAM, .5, where='air')


def glassworks(w):
    """x -57..-42: the kiln still burns. Nobody knows who feeds it."""
    b = wetbrick(5)
    w.fill(-57, 74, 57, -42, 79, 72, b)
    for x in range(-57, -41, 5):                                             # pilasters and a glass-bottle parapet
        w.fill(x, 68, 56, x, 80, 56, SALT, where='air') if x not in () else None
        w.set(x, 81, 56, SALTF.slab), w.set(x, 71, 56, f'{SALTF.stairs}[half=top,facing=south]'), w.fill(x, 68, 56, x, 70, 56, 'air')
        w.fill(x, 80, 57, x, 82, 57, BRICK), w.fill(x, 83, 57, x, 84, 57, 'green_stained_glass' if x % 2 else 'light_blue_stained_glass'), w.set(x, 85, 57, 'glass_pane')
    w.fill(-57, 80, 57, -42, 80, 72, SALT), cornice(w, -57, -42, 80, 56)
    for x in (-55, -50, -45):                                                # tall arched windows full of furnace light
        w.fill(x - 1, 73, 57, x + 2, 79, 57, SALT)
        w.fill(x, 74, 57, x + 1, 78, 57, 'air')
        w.fill(x, 74, 58, x + 1, 78, 58, GLOW)
        w.fill(x, 76, 58, x + 1, 76, 58, nk('bronze_trim'))
        w.set(x - 1, 79, 57, BRICK), w.set(x + 2, 79, 57, BRICK)
    # bottle kiln
    cx, cz = -49.5, 65.5
    for y in range(80, 101):
        t = (y - 80) / 20
        r = 5.6 - .2 * t if y < 85 else 2.2 + 3.3 * (1 - (y - 85) / 16) ** 1.7
        w.cylinder(cx, cz, y, y, r, Mix({BRICK: 6, nk('salt_brick_cracked'): .7}, 4, 11), t=1.7 if y > 96 else None)
        if y in (84, 92, 100):
            w.cylinder(cx, cz, y, y, r + .7, nk('bronze_trim'), t=1.8)
    for a in range(8):
        t = math.radians(a * 45 + 22.5)
        x, z = math.floor(cx + 5.2 * math.cos(t)), math.floor(cz + 5.2 * math.sin(t))
        w.fill(x, 81, z, x, 82, z, LENS)
    w.cylinder(cx, cz, 97, 97, 1.4, 'magma_block')


def cut_house(w):
    """x -41..-34: the front fell off. Upstairs somebody still makes the bed."""
    p = skin('ivory', 6)
    # what is left of the shell: back wall, side walls with a torn edge towards the street
    w.fill(-41, 74, 57, -34, 87, 72, p)
    edge = lambda Y, s: 57 + 7 * noise.fbm(0, Y, 0, 4, 2, s)
    for y0, y1, wall, dado in ((74, 78, stripes(nk('plaster_rose'), nk('plaster_ivory')), PLANK), (80, 84, stripes(nk('plaster_teal'), nk('plaster_teal_peeled'), n=3), PLANK)):
        w.clear(-40, y0, 57, -35, y1, 66)
        w.fill(-40, y0, 67, -35, y1, 67, wall), w.fill(-40, y0, 67, -35, y0, 67, dado)
        w.fill(-41, y0, 58, -41, y1, 66, nk('plaster_rose') if y0 == 74 else nk('plaster_teal')), w.fill(-34, y0, 58, -34, y1, 66, nk('plaster_rose') if y0 == 74 else nk('plaster_teal'))
    w.put((-41, 74, 57, -34, 87, 64), lambda X, Y, Z: (Z < edge(Y, 5 + (X < -38))) & ((X == -41) | (X == -34)), 'air')
    w.put((-40, 79, 57, -35, 79, 66), lambda X, Y, Z: Z < 60 + 3 * noise.white(X, 0, 0, 5), 'air')
    w.fill(-40, 79, 59, -35, 79, 66, PLANK, where='solid')
    for x in (-40, -37, -35):                                               # joists reach further than the floor
        w.fill(x, 79, 57, x, 79, 66, BZ)
    w.put((-40, 73, 57, -35, 73, 60), lambda X, Y, Z: Z < 58 + 2.4 * noise.white(X, 0, 0, 6), 'air')
    # roof: back half only, the front half is rafters
    w.gable(-41, 57, -34, 72, 86, PLUM, 'z', over=0, steep=2, gable_wall=p)
    w.put((-41, 86, 57, -34, 96, 64), lambda X, Y, Z: (Z < 60 + 5 * noise.fbm(X, Y, 0, 4, 2, 9)) & (Z % 3 != 1), 'air')
    w.recolor((-41, 86, 57, -34, 96, 63), {nk('roof_plum'): nk('timber')}, where=lambda X, Y, Z: Z % 3 == 1)
    # bedroom: bed over the edge, lamp on, wardrobe, picture; bathroom above with the tub half out
    w.set(-39, 74, 59, 'pink_bed[part=foot,facing=south]'), w.set(-39, 74, 60, 'pink_bed[part=head,facing=south]')
    w.set(-40, 74, 62, nk('suitcases') + '[facing=north]'), w.set(-35, 74, 64, nk('clock_no_hands') + '[facing=north]')
    w.set(-37, 75, 66, nk('hymn_board') + '[facing=north]'), w.set(-36, 74, 61, nk('gramophone') + '[facing=west]')
    w.set(-38, 80, 62, nk('bathtub') + '[facing=north]'), w.set(-35, 80, 64, nk('pot_plant') + '[facing=west]')
    hanging_lamp(w, -37, 79, 63, 1), hanging_lamp(w, -38, 86, 63, 2)
    chimney(w, -36, 70, 90, 99)


def boat_house(w):
    """x -33..-24: the 'Zofia' came home early, through the second floor."""
    p = skin('teal', 7)
    w.fill(-33, 74, 57, -24, 81, 72, p)
    w.gable(-33, 57, -24, 72, 82, TEAL, 'x', over=1, gable_wall=p)
    w.fill(-33, 81, 57, -24, 81, 57, BX)
    glow_window(w, -32, -32, 76, 78, 57, frame=SALT)
    chimney(w, -32, 67, 86, 95)
    # crater
    w.put((-31, 68, 56, -23, 88, 66), lambda X, Y, Z: ((X + 26.5) / 4.6) ** 2 + ((Y - 77) / 5.6) ** 2 + ((Z - 56) / 7.5) ** 2 < 1 + .5 * noise.fbm(X, Y, Z, 3, 2, 12) - .2, 'air',
          where=lambda X, Y, Z: Y >= 74)
    boat(w, (-27.2, 76.4, 66), (-25.4, 74.6, 46.5), 2.7, 4)


def boat(w, stern, bow, hw, h):
    """Fishing boat along stern -> bow (continuous points at keel height); hollow, with a cabin, a mast and a lamp."""
    s, b = np.array(stern, float), np.array(bow, float)
    L = np.linalg.norm((b - s)[[0, 2]])
    d = (b - s)[[0, 2]] / L
    lo, hi = np.minimum(s, b), np.maximum(s, b)
    box = (lo[0] - hw - 1, lo[1] - 2, lo[2] - 2, hi[0] + hw + 1, hi[1] + h + 9, hi[2] + 2)

    def uvw(X, Y, Z):
        rx, rz = X + .5 - s[0], Z + .5 - s[2]
        u = rx * d[0] + rz * d[1]
        v = -rx * d[1] + rz * d[0]
        t = u / L
        keel = s[1] + (b[1] - s[1]) * t
        sheer = h + 1.6 * np.clip((t - .55) / .45, 0, 1) ** 2
        yy = Y + .5 - keel - 1.4 * np.clip((t - .75) / .25, 0, 1) ** 2
        half = hw * np.where(t > .5, np.sqrt(np.maximum(0, 1 - ((t - .5) / .5) ** 2.4)), 1 - .12 * (.5 - t)) * np.clip(.45 + yy / h * .75, 0, 1)
        return t, v, yy, half, sheer
    inside = lambda t, v, yy, half, sheer, g=0.0: (t >= 0) & (t <= 1) & (yy >= 0) & (yy <= sheer) & (np.abs(v) <= half + g)
    f = lambda fn: (lambda X, Y, Z: fn(*uvw(X, Y, Z)))
    w.put(box, f(lambda t, v, yy, half, sheer: inside(t, v, yy, half, sheer)), HULL)
    w.put(box, f(lambda t, v, yy, half, sheer: inside(t, v, yy, half, sheer) & (yy > sheer - 1.05)), TRIM)
    w.put(box, f(lambda t, v, yy, half, sheer: inside(t, v, yy, half, sheer) & (yy < 1.0)), TAR)
    w.put(box, f(lambda t, v, yy, half, sheer: (t >= .06) & (t <= .93) & (yy > 1.9) & (yy <= sheer + 1) & (np.abs(v) <= half - 1.0)), 'air')


def inn(w):
    """x -23..-9: 'Under the Wreck'. The roof has a hole the shape of a galleon, so they put the prices up."""
    p = skin('rose', 8)
    w.fill(-23, 74, 57, -9, 79, 61, p)
    w.fill(-23, 74, 62, -23, 79, 72, p), w.fill(-23, 74, 68, -9, 79, 72, p)
    # timber frame on the upper floors, jettied one block over the balcony
    w.fill(-23, 73, 56, -9, 79, 56, p), w.fill(-23, 72, 56, -9, 72, 56, f'{WOOD.stairs}[half=top,facing=south]')
    for y in (73, 76, 79):
        w.fill(-23, y, 56, -9, y, 56, BX)
    for x in (-23, -20, -17, -15, -12, -9):
        w.fill(x, 73, 56, x, 79, 56, BEAM)
    for x in (-22, -19, -14, -11):
        glow_window(w, x, x + 1, 77, 78, 56, frame=None, sill=False)
    # gable with king post, roof only over the front rooms
    for i in range(7):
        w.fill(-23 + i, 80 + i, 56, -9 - i, 80 + i, 60, p)
        w.fill(-23 + i, 80 + i, 56, -9 - i, 80 + i, 56, Mix({BX: 1}, 1, 1) if i % 3 == 0 else p)
    w.fill(-16, 80, 56, -16, 87, 56, BEAM)
    w.gable(-23, 57, -9, 60, 80, PLUM, 'z', over=1)
    for z in (62, 65, 68, 71):                                              # rafters where the wreck went through
        for i in range(6):
            w.set(-23 + i, 80 + i, z, f'{WOOD.stairs}[facing=east]')
            w.set(-22 + i, 80 + i, z, f'{WOOD.stairs}[half=top,facing=west]', ) if i < 5 else None
    glow_window(w, -17, -15, 82, 83, 56, frame=None, sill=False, pane=nk('stained_glass_moon'))
    chimney(w, -22, 69, 80, 92)


def rowing_club(w):
    """x -8..-1, twin gates in the middle: the club house of the oarsmen, now with a ship as a roof."""
    w.fill(-8, 58, 57, -1, 73, 57, TAR), w.fill(-8, 58, 57, -8, 73, 57, RIB)
    w.fill(-8, 72, 56, -1, 73, 56, TRIM)
    # the gates: painted boards in a frame of trim, a brace across every leaf, two lit panes, mussels up to the last tide
    w.fill(-7, 58, 57, -1, 58, 57, Mix({nk('mussel_bed'): 3, nk('salt_brick_mossy'): 2}, 2, 61))
    w.fill(-7, 59, 57, -2, 66, 57, nk('boards_teal')), w.fill(-1, 59, 57, -1, 66, 57, RIB)
    for y in (59, 63, 66):
        w.fill(-7, y, 57, -2, y, 57, TRIM)
    for k in range(3):
        w.set(-6 + k, 60 + k, 57, nk('hull_planks')), w.set(-3 - k, 60 + k, 57, nk('hull_planks'))
    w.fill(-5, 64, 57, -4, 65, 57, nk('lamp_lens')), w.set(-7, 60, 57, nk('bronze_plate')), w.set(-7, 65, 57, nk('bronze_plate'))
    # club colours above, and the round sign with two crossed oars
    w.fill(-8, 67, 57, -1, 67, 57, TRIM)
    w.put((-7, 68, 57, -1, 71, 57), None, By(lambda x, y, z: np.asarray(x) % 2, [nk('boards_cream'), nk('boards_rose')]))
    w.put((-4, 68, 57, -1, 71, 57), lambda X, Y, Z: (X + .5) ** 2 + (Y + .5 - 70) ** 2 < 7.2, nk('bronze_trim'))
    w.put((-4, 68, 57, -1, 71, 57), lambda X, Y, Z: ((X + .5) ** 2 + (Y + .5 - 70) ** 2 < 3.4), nk('boards_cream'))
    # the end wall of the harbour office upstairs: the same dado and stripes as the long wall, a chart with a lamp behind it
    w.fill(-99, 67, 58, -99, 68, 67, PLANK, where='solid'), w.fill(-99, 69, 58, -99, 69, 67, TRIM, where='solid')
    w.put((-99, 70, 58, -99, 73, 67), None, By(lambda x, y, z: np.asarray(z) // 2 % 2, [nk('plaster_teal'), nk('plaster_ivory')]), 'solid')
    w.fill(-99, 70, 61, -99, 71, 64, nk('boards_cream'), where='solid'), w.fill(-99, 70, 62, -99, 71, 63, nk('lamp_lens'), where='solid')


def cellars(w):
    """The two houses without arcades: shop cellars at canal level, open for business and locked for good."""
    g = KANAL
    k = dict(face=57, out=-1, bars='waxed_exposed_copper_bars')
    put = grille(w, 'z', -33, -30, g, g + 2, depth=3, key=None, **k)           # sailmaker
    for a, d, n in ((-33, 3, 'sewing_machine'), (-32, 3, 'net_rack'), (-30, 2, 'mannequin'), (-31, 3, 'net_rack'), (-33, 1, 'rope_coil')):
        put(a, g, d, n)
    put = grille(w, 'z', -28, -25, g, g + 2, depth=3, key=None, **k)           # music shop
    for a, d, n in ((-28, 3, 'piano_wreck'), (-26, 3, 'organ_pipes'), (-25, 2, 'gramophone'), (-27, 1, 'candle_cluster')):
        put(a, g, d, n)
    put = grille(w, 'z', -67, -65, g, g + 2, depth=3, key=None, **k)           # smokehouse
    for a, d, n in ((-67, 2, 'fish_rack'), (-66, 2, 'fish_rack'), (-65, 2, 'fish_rack')):
        put(a, g, d, n)
    put = grille(w, 'z', -63, -60, g, g + 2, depth=3, key=None, **k)           # umbrella repairs (closed: weather too good)
    for a, d, n in ((-63, 2, 'umbrella'), (-62, 3, 'merchant_scales'), (-61, 2, 'umbrella'), (-60, 3, 'mannequin'), (-63, 3, 'suitcases')):
        put(a, g, d, n)
    for x in (-34, -29, -24, -68, -64, -59, -58):
        w.fill(x, g, 57, x, g + 4, 57, Mix({SALT: 5, nk('salt_brick_mossy'): 1.4, nk('salt_brick_shells'): 1}, 3, 7), where='solid')
    for x0, x1 in ((-33, -30), (-28, -25), (-67, -65), (-63, -60)):
        for x in range(x0, x1 + 1):
            w.set(x, g + 3, 56, pr('awning', 'north'))


# =================================================================================================== people live here ===
def lamps(w):
    """Light where people walk: one lantern behind every gallery opening, one under every second balcony beam, arcades."""
    for name, x0, x1, gal in HOUSES:
        for x in range(x0 + 3, x1, 6):
            y = 71 if gal == GALLERY_HIGH else 68
            for z in (59, 64):
                if w.get(x, y, z) == 'minecraft:air' and w.get(x, y - 3, z) == 'minecraft:air':
                    t = next((k for k in range(y + 1, 75) if w.get(x, k, z) != 'minecraft:air'), None)
                    if t:
                        w.fill(x, y + 1, z, x, t - 1, z, 'iron_chain', where='air'), w.set(x, y, z, 'lantern[hanging=true]')
            if gal == GALLERY_HIGH and w.get(x, 65, 55) == 'minecraft:air' and w.get(x, 66, 55) != 'minecraft:air':
                w.set(x, 65, 55, 'lantern[hanging=true]')
        for x in range(x0 + 3, x1, 6):
            for y, z in (((63, 60), (63, 65)) if gal == GALLERY_HIGH else ()):
                if w.get(x + 1, y, z) == 'minecraft:air' and w.get(x + 1, y - 4, z) == 'minecraft:air':
                    t = next((k for k in range(y + 1, 68) if w.get(x + 1, k, z) != 'minecraft:air'), None)
                    if t:
                        w.fill(x + 1, y + 1, z, x + 1, t - 1, z, 'iron_chain', where='air'), w.set(x + 1, y, z, 'lantern[hanging=true]')


def back_windows(w):
    """Small lit windows in the back walls: they light the ramps and stairs behind the galleries."""
    for x, y in ((-37, 67), (-28, 67), (-38, 70), (-70, 67), (-62, 67), (-70, 70), (-61, 70), (-44, 61), (-47, 70), (-43, 70), (-53, 70), (-97, 61), (-95, 70), (-89, 70), (-79, 70), (-22, 70), (-12, 61)):
        if w.solid(x, y, 68, x, y, 68).all() and w.get(x, y, 67) == 'minecraft:air':
            w.fill(x - 1, y, 68, x + 1, y + 1, 68, BEAM), w.fill(x, y, 68, x, y + 1, 68, LENS)


def line(w, x, z0, z1, y, things):
    """Washing line across the canal; things hang one below it, in order, None = gap."""
    w.fill(x, y, z0, x, y, z1, 'iron_chain[axis=z]', where='air')
    for k, t in enumerate(things):
        z = z0 + 1 + k
        if t and z < z1:
            if t in ('sheet', 'net'):
                b = 'pale_oak_trapdoor[open=true,facing=east]' if t == 'sheet' else NET
                w.fill(x, y - 2, z, x, y - 1, z, b, where='air')
            elif t == 'lamp':
                w.fill(x, y - 1, z, x, y - 1, z, 'lantern[hanging=true]', where='air')
            else:
                w.fill(x, y - 1, z, x, y - 1, z, pr(t, 'west'), where='air')


def pole(w, x, y0, y1, z, cap=None):
    w.fill(x, y0, z, x, y1, z, FENCE), w.set(x, y0, z, BEAM), w.set(x, y1 + 1, z, cap or 'flower_pot')


def washing(w):
    S, N, T, B, L, _ = 'sheet', 'net', 'sail_torn', 'procession_banner', 'lamp', None
    # cafe barge: mast in the middle, lines to the inn side and to the quay
    pole(w, -35, 65, 74, 45, pr('gull_post', 'west')), pole(w, -35, 65, 73, 30, pr('gull_nest', 'west'))
    line(w, -35, 31, 44, 73, [_, T, T, _, S, S, _, L, _, T, S, _]), line(w, -35, 46, 56, 73, [_, S, S, T, _, L, _, T, T])
    # leaning house to the top of the quay stair
    pole(w, -60, 65, 76, 30, pr('gull_post', 'south'))
    line(w, -60, 31, 53, 76, [_, N, N, N, _, T, T, _, S, _, L, _, S, S, T, _, _, T, T, _, S])
    # signals from the rowing club to the pier
    pole(w, -22, 65, 71, 45)
    line(w, -22, 46, 55, 71, [T, _, T, _, L, _, T, _, T])


def balconies(w):
    """Flower pots on the rail posts, awnings over the doors, vines with sea berries under the edge."""
    for name, x0, x1, gal in HOUSES:
        for i, x in enumerate(range(x0, x1 + 1)):
            if w.get(x, gal + 1, 55) in (WOOD.slab, SALTF.slab, HULLF.slab) and 'fence' not in w.get(x, gal, 55) and (x * 7) % 5 < 2:
                w.set(x, gal + 1, 55, pr(('pot_plant', 'pot_plant', 'crate_oranges', 'pot_plant', 'crate_fish')[x % 5]))
            k = (i - 1) % 6
            if k in (1, 2, 3) and ((i - 1) // 6) % 2 == 0 and w.get(x, gal + 4, 56) == 'minecraft:air' and w.get(x, gal + 4, 57) != 'minecraft:air':
                w.set(x, gal + 4, 56, pr('awning'))
        if gal == GALLERY_HIGH:
            for x in range(x0 + 1, x1, 2):
                n = int(3.2 * noise.fbm(x, 0, 0, 4, 2, 91) + noise.white(x, 0, 0, 92) - .9)
                if n > 0 and w.get(x, 66, 54) == 'minecraft:air' and w.get(x, 66, 55) != 'minecraft:air' and w.get(x, 65, 55) == 'minecraft:air':
                    w.fill(x, 66 - n, 55, x, 65, 55, 'cave_vines_plant[berries=true]' if x % 3 else 'cave_vines_plant', where='air')


def arcades(w):
    """What is going on under the arches; everything stands along the back wall."""
    g = KANAL
    P_ = lambda x, z, n, f='north', y=g: w.fill(x, y, z, x, y, z, pr(n, f), where='air')
    # H5 harbour office: the queue. Window closed 1946, 'back in 5 minutes'
    w.fill(-93, g, 66, -87, 62, 67, PLANK), w.fill(-92, g + 1, 66, -88, g + 2, 66, 'air'), w.fill(-92, g + 1, 67, -88, g + 2, 67, LENS), w.fill(-93, g + 3, 66, -87, g + 3, 66, TRIM), w.fill(-92, g, 66, -88, g, 66, nk('verdigris_tiles'))
    for x, n in ((-92, 'merchant_scales'), (-90, 'clock_no_hands'), (-89, 'candle_cluster')):
        w.set(x, g + 1, 66, pr(n))
    for x, z, n in ((-90, 65, 'mannequin'), (-89, 65, 'suitcases'), (-94, 67, 'barrel'), (-95, 67, 'mannequin'), (-96, 67, 'bicycle_coral'), (-97, 67, 'post_box'), (-86, 67, 'bathtub'), (-91, 65, 'umbrella')):
        P_(x, z, n)
    # H3 glassworks: the furnace mouth, bottles, sand
    for x0, x1 in ((-52, -49),):
        w.fill(x0 - 1, g, 67, x1 + 1, g + 5, 68, Mix({BRICK: 5, nk('salt_brick_cracked'): 1}, 3, 12)), w.fill(x0, g + 1, 67, x1, g + 3, 67, 'air'), w.fill(x0, g + 1, 68, x1, g + 2, 68, Mix({'magma_block': 3, 'shroomlight': 2, nk('bronze_tiles'): 1}, 1, 4)), w.fill(x0, g + 3, 68, x1, g + 3, 68, nk('bronze_plate'))
        w.fill(x0, g + 3, 67, x0, g + 3, 67, f'{SALTF.stairs}[half=top,facing=west]'), w.fill(x1, g + 3, 67, x1, g + 3, 67, f'{SALTF.stairs}[half=top,facing=east]')
        w.fill(x0, g, 67, x1, g, 67, nk('bronze_plate')), w.fill(x0 - 1, g + 4, 67, x1 + 1, g + 4, 67, nk('bronze_trim'))
        P_(x0, 67, 'message_bottles', y=g + 1), P_(x1, 67, 'bottle_ship', y=g + 1)
    for x, n in ((-56, 'crate'), (-55, 'message_bottles'), (-54, 'barrel'), (-47, 'barrel_broken')):
        P_(x, 67, n)
    for x, y, n in ((-96, 2, 'hymn_board'), (-85, 2, 'life_ring'), (-83, 3, 'deck_barometer'), (-56, 3, 'porthole'), (-54, 3, 'porthole'), (-46, 2, 'hymn_board'), (-17, 2, 'porthole'), (-15, 3, 'life_ring'), (-13, 2, 'deck_barometer'), (-10, 3, 'starfish_wall')):
        on_wall(w, x, g + y, 68, 'north', n)
    # H1 the inn: casks, a bar, a piano
    w.fill(-22, g, 67, -19, g + 2, 67, CASK + '[axis=z]'), w.set(-21, g + 1, 67, nk('cask_herring')), w.fill(-22, g + 3, 67, -19, g + 3, 67, f'{WOOD.slab}')
    for x, n in ((-18, 'piano_wreck'), (-16, 'church_pew'), (-15, 'cafe_table'), (-14, 'chair_mussels'), (-12, 'cafe_table'), (-11, 'chair_mussels'), (-9, 'barrel_lying')):
        P_(x, 67, n)


def galleries(w):
    """Rooms behind the balconies. Furniture along the back wall, rugs in the floor, pictures on the front wall."""
    H, L = GALLERY_HIGH, GALLERY_LOW
    P_ = lambda y, items, z=67: [w.fill(x, y, z, x, y, z, pr(n, 'north'), where='air') for x, n in items]
    # harbour office: thirteen clocks, one desk, no staff. Then the changing room of the baths
    P_(H, ((-98, 'clock_no_hands'), (-97, 'post_box'), (-95, 'map_table'), (-94, 'church_pew'), (-92, 'clock_no_hands'), (-90, 'suitcases'), (-88, 'lectern_book'),
           (-85, 'bathtub'), (-84, 'pot_plant'), (-82, 'font_fish'), (-80, 'bathtub'), (-78, 'umbrella'), (-76, 'town_bench')))
    # glassworks: a store for bottled messages, unopened, sorted by handwriting
    P_(H, ((-56, 'crate'), (-55, 'message_bottles'), (-54, 'message_bottles'), (-52, 'capstan'), (-50, 'crate'), (-49, 'bottle_ship'), (-48, 'message_bottles'), (-46, 'barrel_lying'), (-44, 'crate')))
    for x in (-51, -45):
        w.fill(x, H, 67, x, H + 4, 67, BEAM), w.fill(x + 1, H + 3, 67, x + 4, H + 3, 67, f'{WOOD.slab}[type=top]', where='air')
    for x, b in ((-50, 'green'), (-49, 'light_blue'), (-47, 'lime'), (-44, 'cyan'), (-43, 'green'), (-41, 'light_blue')):
        w.fill(x, H + 4, 67, x, H + 4, 67, f'{b}_stained_glass_pane', where='air') if x > -51 and x < -42 else None
    # inn: a corner for people who wait for the ship upstairs to leave
    P_(H, ((-22, 'gramophone'), (-21, 'chair_mussels'), (-19, 'pot_plant')), 62)
    w.set(-9, H, 58, pr('figurehead', 'west')), w.set(-9, H, 59, pr('message_bottles', 'west'))
    for y, spots in ((H + 2, ((-91, 'deck_barometer'), (-85, 'hymn_board'), (-56, 'porthole'), (-52, 'life_ring'), (-46, 'hymn_board'), (-17, 'deck_barometer'), (-11, 'life_ring'))),
                     (L + 2, ((-73, 'starfish_wall'), (-68, 'life_ring'), (-62, 'hymn_board'), (-58, 'deck_barometer'), (-40, 'hymn_board'), (-34, 'life_ring'), (-28, 'porthole')))):
        for x, n in spots:
            if w.solid(x, y, 57, x, y, 57).all():
                on_wall(w, x, y, 57, 'south', n)
    for x, y, f, n in ((-8, H + 2, 'west', 'life_ring'), (-24, L + 3, 'west', 'deck_barometer'), (-58, L + 3, 'west', 'porthole')):
        for z in (59, 61):
            if w.solid(x, y, z, x, y, z).all():
                on_wall(w, x, y, z, f, n)
    for x, y, z, n in ((-66, L, 58, 'umbrella'), (-60, L, 58, 'rope_coil'), (-39, L, 58, 'shells_scatter'), (-26, L, 58, 'umbrella'), (-32, L, 62, 'candle_cluster'), (-72, L, 58, 'mussel_clump'), (-64, L, 62, 'candle_cluster')):
        w.fill(x, y, z, x, y, z, pr(n, 'south'), where='air')
    # rugs: painted boards, flush
    for x0, x1, z0, z1, y, a, b in ((-96, -91, 60, 64, H, 'rose', 'ivory'), (-84, -80, 64, 65, H, 'teal', 'ivory'), (-55, -52, 59, 63, H, 'teal', 'ivory'), (-39, -35, 59, 61, L, 'rose', 'ivory'), (-31, -27, 59, 61, L, 'teal', 'ivory'), (-66, -61, 59, 61, L, 'rose', 'ivory'), (-20, -15, 59, 61, H, 'teal', 'ivory')):
        w.fill(x0, y - 1, z0, x1, y - 1, z1, nk('plaster_' + b), where=PLANK), w.fill(x0 + 1, y - 1, z0 + 1, x1 - 1, y - 1, z1 - 1, nk(f'plaster_{a}'), where=nk('plaster_' + b))


def cafe(w):
    """Deck of the cafe barge: parasols that were ordered against rain."""
    y = GALLERY_LOW
    for cx, cz in ((-39, 43), (-37, 49)):
        w.fill(cx, y, cz, cx, y + 5, cz, FENCE) if cx != -39 else None
    for x, z, n, f in ((-39, 42, 'cafe_table', 'east'), (-39, 43, 'chair_mussels', 'east'), (-36, 42, 'chair_mussels', 'west'), (-36, 46, 'cafe_table', 'west'), (-36, 47, 'chair_mussels', 'west'), (-39, 50, 'cafe_table', 'east'),
                       (-39, 49, 'chair_mussels', 'east'), (-39, 53, 'market_stall', 'east'), (-36, 52, 'gramophone', 'west'), (-36, 53, 'pot_plant', 'west')):
        w.set(x, y, z, pr(n, f))
    w.fill(-37, y, 49, -37, y + 5, 49, 'air')
    # canopy on four slim posts that stand on the rail
    for x in (-40, -35):
        for z in (47, 53):
            w.fill(x, y + 1, z, x, y + 5, z, FENCE)
    for z in range(46, 55):
        c = nk('plaster_rose') if (z // 2) % 2 else nk('plaster_ivory')
        w.fill(-39, y + 7, z, -36, y + 7, z, c)
        w.set(-40, y + 6, z, pr('awning', 'west')), w.set(-35, y + 6, z, pr('awning', 'east'))
    w.fill(-39, y + 6, 46, -39, y + 6, 54, BZ), w.fill(-36, y + 6, 46, -36, y + 6, 54, BZ), w.fill(-40, y + 6, 47, -40, y + 6, 47, BX), w.fill(-35, y + 6, 47, -35, y + 6, 47, BX), w.fill(-40, y + 6, 53, -40, y + 6, 53, BX), w.fill(-35, y + 6, 53, -35, y + 6, 53, BX)
    for z in (48, 52):
        w.set(-38, y + 6, z, 'lantern[hanging=true]')
    for z, x in ((42, -40), (42, -35)):
        w.set(x, y + 1, z, pr('mooring_lamp', 'north'))
    # mussel farm
    x0, x1, z0, z1 = B4
    for x, z, n, f in ((-71, 44, 'lobster_pot', 'east'), (-70, 47, 'crate_fish', 'west'), (-71, 51, 'lobster_pot', 'east')):
        w.set(x, y, z, pr(n, f)) if False else None
    for x, z in ((x0, 46), (x1, 51)):
        w.fill(x, y + 1, z, x, y + 1, z, pr('mooring_lamp', 'north'))
    for x, z, n in ((x0, 41, 'gull_post'), (x1, 41, 'mooring_lamp')):
        w.set(x, y + 1, z, pr(n, 'north'))


# ================================================================================================= north bank ===
def north_bank(w):
    q = Fam(wetbrick(31), SALTF.slab, SALTF.stairs, SALTF.wall)
    w.put((-99, 58, 30, -8, 62, 30), None, wetbrick(31), 'solid')
    w.fill(-83, 63, 30, -8, 63, 30, SALT, where='solid')
    rails = [(-79, -73), (-66, -63), (-61, -43), (-41, -35), (-32, -30), (-21, -18)]
    balustrade(w, (-83, 30, -8, 30), RYNEK, rails, post=SALT, fence=SALTF.wall, crown=SALTF.slab, top=SALTF.slab, every=5)
    # -- quay stair, recessed into the market
    a, b = QUAY_STAIR
    w.clear(a, KANAL, 26, -43, RYNEK - 1, 30)
    w.fill(a, KANAL - 1, 26, -43, KANAL - 1, 30, PAVE.block)
    w.ramp([(a, 28.5, RYNEK), (b, 28.5, KANAL)], 5, PAVE, base=KANAL - 1, clear=0)
    balustrade(w, (a + 2, 25, -43, 25), RYNEK, [(-52, -50)], post=SALT, fence=SALTF.wall, crown=SALTF.slab, top=SALTF.slab, every=5)
    for z in range(25, 31):
        w.set(-42, RYNEK, z, SALT), w.set(-42, RYNEK + 1, z, SALTF.slab)
    w.put((a, 58, 25, -42, 63, 25), None, wetbrick(32), 'solid'), w.put((-42, 58, 26, -42, 63, 30), None, wetbrick(32), 'solid')
    # -- kelp slides
    kelp = Fam(KELP, nk('roof_teal_slab'), nk('roof_teal_stairs'))
    for a, b in SLIDES:
        w.clear(a, KANAL, 19, b, RYNEK - 1, 30)
        w.surface(a, 19, b, 30, lambda X, Z: RYNEK - (Z - 19) / 2, kelp, base=KANAL - 1)
        for x in (a - 1, b + 1):
            w.fill(x, 58, 19, x, 63, 30, wetbrick(35), 'solid'), w.fill(x, 63, 19, x, 63, 30, nk('verdigris_trim'), where='solid')
            w.fill(x, 58, 30, x, 62, 30, SALT)
    vaults(w)


def vaults(w):
    """Barred cellars in the quay. The town kept here what it did not want to think about."""
    g, V = KANAL, 'waxed_oxidized_copper_bars'
    k = dict(face=30, out=1, bars=V)
    # drain of the bath house: warm, somebody is in there
    put = grille(w, 'z', -82, -80, g, g + 2, depth=3, lamp=JELLY, key=nk('cathedral_carved'), **k)
    put(-82, g, 2, 'bathtub'), put(-80, g, 2, 'kelp_tall'), put(-81, g, 1, 'tide_puddle')
    # boat vault: the ferry, still tied up properly
    put = grille(w, 'z', -66, -62, g, g + 3, depth=4, lamp=LENS, key=nk('cathedral_rosette'), **k)
    rowboat(w, (-63.5, g, 27.6), 4.6, 1.35, 1.5, yaw=180, seats=(0,))
    put(-62, g, 1, 'oars'), put(-66, g, 4, 'net_rack')
    # lost property: 80 years, nobody has asked for anything
    put = grille(w, 'z', -34, -31, g, g + 3, depth=3, lamp=LENS, key=nk('cathedral_carved'), **k)
    for a, d, n in ((-34, 3, 'clock_no_hands'), (-33, 3, 'mannequin'), (-32, 3, 'suitcases'), (-31, 3, 'clock_no_hands'), (-34, 1, 'umbrella'), (-32, 1, 'gramophone'), (-31, 2, 'bicycle_coral')):
        put(a, g, d, n)
    # wine cellar with its cat
    put = grille(w, 'z', -28, -25, g, g + 3, depth=3, lamp=LENS, key=nk('cathedral_carved'), **k)
    for a in range(-28, -24):
        put(a, g, 3, CASK + '[axis=z]'), put(a, g + 1, 3, nk('cask_herring') if a == -26 else CASK + '[axis=z]')
    put(-27, g, 1, 'crate_cat'), put(-25, g, 1, 'barrel_lying'), put(-28, g + 2, 3, 'candle_cluster'), put(-26, g + 2, 3, 'candle_cluster')
    # under the gangway: the bell they did not sell
    put = grille(w, 'z', -15, -12, g, g + 3, depth=3, lamp=LENS, key=nk('cathedral_carved'), **k)
    put(-14, g, 2, 'bell_fallen'), put(-12, g, 2, 'crate_bells'), put(-15, g, 3, 'procession_banner'), put(-13, g, 1, 'sea_urchins')
    # piers of pale stone between the openings, lamps, life rings, corbels under the parapet
    for x in (-79, -67, -61, -35, -30, -29, -24, -23, -16, -11):
        w.fill(x, g, 30, x, 62, 30, Mix({SALT: 5, nk('salt_brick_mossy'): 1.4, nk('salt_brick_shells'): 1}, 3, 6), where=[BRICK, MOSS, MUSSEL])
    for x in (-79, -67, -61, -41, -35, -24, -11):
        wall_lamp(w, x, 63, 30, 'south', 1, 1)
    for x in (-29, -27, -25, -15, -13, -9):
        w.fill(x, 63, 31, x, 63, 31, f'{SALTF.stairs}[half=top,facing=north]', where='air')
    on_wall(w, -30, g + 1, 30, 'south', 'life_ring'), on_wall(w, -61, g + 2, 30, 'south', 'starfish_wall'), on_wall(w, -16, g + 2, 30, 'south', 'starfish_wall')
    # wall behind the quay stair: a frieze of currents with a lamp on both ends
    w.fill(-58, 62, 25, -44, 62, 25, nk('verdigris_trim'), where='full'), w.fill(-59, 63, 25, -43, 63, 25, SALT, where='full')
    for x in (-57, -51, -45):
        w.fill(x, 58, 25, x, 62, 25, SALT, where='solid')
    for x in (-54, -46):
        wall_lamp(w, x, 63, 25, 'south', 1, 1)


def water_gate(w):
    """Tower of the city wall, the covered bridge that carries the raised portcullis, and the wall with the tide clock."""
    x0, x1, z0, z1 = B5
    wall = wetbrick(33)
    quoin = Mix({SALT: 6, nk('salt_brick_cracked'): 1, nk('salt_brick_mossy'): .8}, 3, 8)
    # -- tower: flush up to y 62, everything that sticks out is higher
    w.fill(x0, KANAL, z0 - 1, x1, 88, z1, wall)
    for x in (x0, x1):
        w.fill(x, KANAL, z1, x, 88, z1, quoin)
        for y in range(63, 88, 4):
            w.fill(x, y, z1 - 1, x, y + 1, z1 - 1, quoin)
    for y in (63, 74):                                                       # string courses
        w.fill(x0 - 1, y, z0, x0 - 1, y, z1, f'{SALTF.stairs}[half=top,facing=east]', where='air'), w.fill(x1 + 1, y, 31, x1 + 1, y, z1, f'{SALTF.stairs}[half=top,facing=west]', where='air')
        w.fill(x0 - 1, y, z1 + 1, x1 + 1, y, z1 + 1, f'{SALTF.stairs}[half=top,facing=north]', where='air')
        w.fill(x0, y, z0, x1, y, z1, SALT)
    for z in (33, 37):                                                       # tall slits with light on both long sides
        for y in (66, 78):
            for x, f in ((x0, 1), (x1, -1)):
                w.fill(x, y - 1, z - 1, x, y + 4, z + 1, SALT), w.clear(x, y, z, x, y + 3, z), w.fill(x + f, y, z, x + f, y + 3, z, LENS)
                w.set(x, y + 3, z, f'{SALTF.stairs}[half=top,facing={"east" if f > 0 else "west"}]')
                w.set(x - f, y - 1, z, f'{SALTF.stairs}[half=top,facing={"east" if f > 0 else "west"}]')
    put = grille(w, 'x', 33, 37, 58, 60, x0, -1, 3, bars='waxed_exposed_copper_bars', key=None)
    for a, d, n in ((33, 3, 'clock_no_hands'), (34, 3, 'church_pew'), (36, 3, 'signpost'), (37, 2, 'barrel'), (35, 1, 'tide_puddle'), (34, 1, 'umbrella')):
        put(a, 58, d, n)
    put = grille(w, 'x', 33, 37, 58, 60, x1, 1, 1, bars='waxed_exposed_copper_bars', key=None, lamp=None)
    for a in (34, 36):
        w.fill(x1 - 2, 59, a, x1 - 2, 60, a, LENS)
    put(33, 58, 1, 'kelp_tall'), put(35, 58, 1, 'bollard'), put(37, 58, 1, 'net_rack')
    for x, f in ((x0, 'west'), (x1, 'east')):
        on_wall(w, x, 60, 39, f, 'life_ring'), on_wall(w, x, 59, 31, f, 'starfish_wall')
    cx = (x0 + x1) // 2                                                      # lane side: a niche with the saint of tides
    w.fill(cx - 1, 65, z1, cx + 1, 70, z1, SALT), w.clear(cx, 66, z1, cx, 68, z1), w.set(cx, 66, z1 - 1, SALT), w.fill(cx, 67, z1 - 1, cx, 68, z1 - 1, LENS)
    w.set(cx, 69, z1, nk('cathedral_carved')), w.set(cx, 66, z1, pr('saint_fish', 'south')), w.set(cx, 65, z1 + 1, f'{SALTF.stairs}[half=top,facing=north]')
    on_wall(w, cx, 60, z1, 'south', 'hymn_board'), on_wall(w, cx - 1, 59, z1, 'south', 'starfish_wall')
    wall_lamp(w, x0, 63, z1, 'south', 1, 1), wall_lamp(w, x1, 63, z1, 'south', 1, 1)
    for x in (cx - 1, cx + 1):
        w.set(x, 65, z1 + 1, f'{SALTF.slab}[type=top]'), w.set(x, 66, z1 + 1, pr('candle_cluster', 'south'))
    # crown: corbels, walk, tiled roof with a lantern
    for y, o in ((86, 1),):
        for z in range(z0, z1 + 2, 2):
            w.set(x0 - 1, y - 1, z, f'{SALTF.stairs}[half=top,facing=east]'), w.set(x1 + 1, y - 1, z, f'{SALTF.stairs}[half=top,facing=west]')
        for x in range(x0 - 1, x1 + 2, 2):
            w.set(x, y - 1, z1 + 1, f'{SALTF.stairs}[half=top,facing=north]')
        w.fill(x0 - 1, y, z0, x1 + 1, y, z1 + 1, SALT)
        w.fill(x0 - 1, y + 1, z0, x1 + 1, y + 2, z1 + 1, BRICK)
        for z in range(z0 + 1, z1 + 1, 3):
            for x in (x0 - 1, x1 + 1):
                w.fill(x, y + 1, z, x, y + 2, z, LENS)
        for x in (x0, cx, x1):
            w.fill(x, y + 1, z1 + 1, x, y + 2, z1 + 1, LENS)
        w.hip(x0 - 1, z0, x1 + 1, z1 + 1, y + 3, TEAL, over=1, steep=2, fill=TEAL.block)
    w.fill(cx, 94, z0 + 4, cx, 97, z1 - 3, BRICK), w.fill(cx - 1, 98, z0 + 3, cx + 1, 98, z1 - 2, SALTF.slab + '[type=top]')
    w.fill(cx, 99, z0 + 5, cx, 100, z1 - 4, FOAMLAMP), w.hip(cx, z0 + 5, cx, z1 - 4, 101, GREEN, over=1), w.set(cx, 103, z0 + 6, 'waxed_oxidized_lightning_rod')
    # -- covered bridge to the harbour office with the raised portcullis under it
    arch = lambda Z: 74 + np.sqrt(np.maximum(0, 1 - ((Z - 49) / 8.6) ** 2)) * 7
    bx = (x0, 74, z1 + 1, x1, 88, 57)
    w.put(bx, lambda X, Y, Z: (Y >= arch(Z + .5)) & (Y <= 82) & (X > x0) & (X < x1), BRICK)
    w.put(bx, lambda X, Y, Z: (Y >= arch(Z + .5)) & (Y < arch(Z + .5) + 1.3) & (X > x0) & (X < x1), quoin)
    w.fill(x0, 82, z1 + 2, x1, 82, 56, SALT), w.fill(x0, 81, z1 + 2, x0, 81, 56, f'{SALTF.stairs}[half=top,facing=east]', where='air'), w.fill(x1, 81, z1 + 2, x1, 81, 56, f'{SALTF.stairs}[half=top,facing=west]', where='air')
    w.fill(x0 + 1, 83, z1 + 2, x1 - 1, 86, 56, nk('plaster_rose'))
    for z in range(z1 + 2, 57):
        k = (z - z1 - 2) % 4
        for x, f in ((x0 + 1, 'east'), (x1 - 1, 'west')):
            if k == 0:
                w.fill(x, 83, z, x, 86, z, BEAM)
            elif k == 2:
                w.fill(x, 84, z, x, 85, z, LENS)
    w.fill(x0 + 1, 86, z1 + 2, x1 - 1, 86, 56, BZ)
    w.gable(x0 + 1, z1 + 3, x1 - 1, 56, 87, TEAL, 'z', over=1)
    for z in range(z1 + 3, 56):                                              # teeth of the portcullis
        if arch(z + .5) > 75:
            w.fill(cx, 72 + (z % 2), z, cx, int(arch(z + .5)), z, V if (V := nk('verdigris_grate')) and z % 3 else VERD, where='air')
    for z in (z1 + 5, 53):
        w.fill(cx - 1, int(arch(z + .5)) - 1, z, cx - 1, int(arch(z + .5)), z, 'iron_chain', where='air')
    # -- city wall with the tide clock over the drop from the market
    zf = 30
    a, b = PASSAGE_S
    w.fill(-99, 58, zf, x0 - 1, 85, zf, wetbrick(36), where='solid')
    w.put((a - 1, 60, zf, b + 1, 66, zf), None, SALT, 'solid'), w.fill(a, 60, zf, b, 60, zf, nk('verdigris_trim'), where='solid')
    for x in (a, b):
        w.fill(x, 58, zf, x, 59, zf, nk('verdigris_plate'), where='solid')
    w.set((a + b) // 2, 65, zf, nk('cathedral_carved')) if 'air' not in w.get((a + b) // 2, 65, zf) else None
    for x in (-99, -98, -90, -89):
        w.fill(x, 63, zf + 1, x, 83, zf + 1, quoin), w.set(x, 62, zf + 1, f'{SALTF.stairs}[half=top,facing=north]')
    for y in (68, 83):
        w.fill(-99, y, zf + 1, x0 - 1, y, zf + 1, f'{SALTF.stairs}[half=top,facing=north]', where='air')
    w.fill(-99, 84, zf, x0 - 1, 84, zf + 1, SALT), w.fill(-99, 85, zf, x0 - 1, 85, zf + 1, BRICK)
    for x in range(-99, x0, 2):
        w.fill(x, 86, zf, x, 87, zf + 1, SALT)
    for x in (a - 2, b + 2):
        wall_lamp(w, x, 66, zf + (0 if x > -98 and x < -90 else 1), 'south', 1, 1)
    poster(w, a - 1, 70, zf, HERRING)


# Advertisement from 1938: 'Zygmunt. Biggest herring in town.' The east bank kept the later edition of the same poster.
HERRING = """ooooooo
o..T..o
o.TTT.o
o.TET.o
oTTTTTo
oTTWTTo
oTTWTTo
oTTWTTo
oTTWTTo
o.TWT.o
o.TTT.o
o..T..o
o.TTT.o
oTT.TTo
oT...To
ooooooo"""
BONES = """ooooooo
otttttt
ottWtto
otWWWto
otWtWto
otWWWto
ottWtto
oWWWWWo
ottWtto
oWWWWWo
ottWtto
otWWWto
ottWtto
oWtWtWo
oWWtWWo
ooooooo"""


def poster(w, x, y, z, art, flip=False):
    """Pixel picture painted on the wall, bottom left corner at x, y. Solid stays solid."""
    paint = {'o': TRIM, '.': nk('plaster_ivory'), 't': nk('plaster_teal_peeled'), 'T': VERD, 'E': LENS, 'W': nk('plaster_ivory'), 'R': nk('plaster_rose')}
    rows = art.split('\n')
    for r, row in enumerate(rows):
        for c, ch in enumerate(row[::-1] if flip else row):
            w.fill(x + c, y + len(rows) - 1 - r, z, x + c, y + len(rows) - 1 - r, z, paint[ch], where='solid')


def boat_hoist(w):
    """Davits on the quay: the ferryman's boat, pulled up for painting, one coat short."""
    for x in (-67, -62):
        w.fill(x, RYNEK, 30, x, 74, 30, BEAM), w.fill(x, 75, 28, x, 75, 35, BZ), w.set(x, 74, 31, f'{WOOD.stairs}[half=top,facing=north]'), w.set(x, 74, 29, f'{WOOD.stairs}[half=top,facing=south]')
        w.set(x, 76, 30, HULLF.slab)
    w.fill(-68, 76, 34, -61, 76, 34, BX)
    rowboat(w, (-64, 69, 34.5), 8.2, 2.05, 2.2, yaw=0)
    w.recolor((-69, 68, 31, -64, 73, 38), {HULL: PLANK, HULLF.slab: WOOD.slab, HULLF.stairs: WOOD.stairs}), w.recolor((-63, 68, 31, -59, 69, 38), {HULL: TAR, HULLF.slab: TARF.slab, HULLF.stairs: TARF.stairs})
    w.set(-66, 72, 33, 'air')
    for x in (-66, -63):
        w.fill(x, 71, 34, x, 75, 34, 'iron_chain', where='air')
    w.set(-67, 74, 35, 'lantern[hanging=true]'), w.set(-62, 74, 35, 'lantern[hanging=true]')
    w.set(-65, 77, 34, pr('gull_nest', 'south'))


# ==================================================================================================== the lane ===
def lane_floor(w):
    """Runs last: the floor knows what stands on it. Large slabs in the open, cobbles and algae in the corners, pools of
    left-over water along the track (real water inside barrier blocks: flush, nobody gets wet feet)."""
    X, Z = np.arange(-99, 0) + .5, (np.arange(KZ0, KZ1 + 1) + .5)[:, None]
    d, _, _ = w.path_field([(x, z, 0) for x, z in TRACK_K if x > -101], X, Z)
    solid = w.solid(-100, 58, KZ0 - 1, 0, 58, KZ1 + 11).any(axis=0)
    solid[:, -1] = solid[:, -2]
    wall = distance_transform_edt(~solid)[1:-11, 1:-1]
    n1, n2, n3 = (noise.fbm(X, 0, Z, c, 2, q) for c, q in ((9, 55), (4, 56), (16, 57)))
    D = lambda A: (lambda x, y, z: A[z[0, :, 0][:, None] - KZ0, x[0, 0, :][None] + 99][None])
    box = (-99, 57, KZ0, -1, 57, KZ1)
    w.fill(-99, 57, KZ0, -1, 57, KZ1, Mix({nk('paving_large'): 5, nk('paving'): 1.6}, 11, 21, rough=.1))
    w.put(box, D(wall < 2.2 + 1.6 * (n1 - .5)), Mix({nk('cobbles'): 6, nk('paving'): 1}, 6, 23))
    w.put(box, D((wall < 1.5) & (n2 > .55)), Mix({MOSS: 3, nk('wet_sand'): 2, KELP: 1}, 3, 24))
    edge = np.clip(1.15 + 2.6 * (n1 - .5) + 1.2 * (n3 - .5), 0, 2.3) * (n3 > .33)
    free = wall > 1.05
    w.put(box, D((d < edge + 1.6 + 1.5 * (n2 - .5)) & free), Mix({nk('cobbles'): 1.5, nk('wet_sand'): 3}, 5, 25))
    w.put(box, D((d < edge + .75) & free), nk('wet_sand'))
    pool = (d < edge) & free
    pool[:, -1] = pool[:, -2]
    # single wet cells look like mistakes
    q = np.pad(pool, 1)
    pool &= (q[2:, 1:-1].astype(int) + q[:-2, 1:-1] + q[1:-1, 2:] + q[1:-1, :-2]) > 1
    w.put((-99, 56, KZ0, -1, 56, KZ1), D(pool), Mix({nk('shell_sand'): 2, nk('wet_sand'): 3, nk('glass_gravel'): 1.3, nk('ribbed_sand'): 2, KELP: .7}, 3, 58))
    w.put(box, D(pool), 'barrier[waterlogged=true]')


def barge(w, x0, x1, z0, z1, y0, y1, side, strake=True, bands=()):
    """Flat-bottomed canal barge inside its old box: raked bow at z0, chine, planking, ribs, rubbing strake 4 above the floor."""
    cx, hb = (x0 + x1 + 1) / 2, (x1 - x0 + 1) / 2
    w.clear(x0, y0, z0, x1, y1, z0 + 2)
    w.fill(x0, y0, z0 + 3, x1, y1, z1, side.block)

    def bow(X, Y, Z):
        t = np.clip((z0 + 2.6 - Z) / 2.6, 0, 1)
        return (np.abs(X - cx) <= hb * np.sqrt(np.maximum(0, 1 - .42 * t ** 2)) - .5 * (Y < y0 + .5)) & (Z >= z0 + np.maximum(0, y1 - .6 - Y) * .62)
    fams = [side] + [f for _, f in bands]
    sculpt(w, (x0, y0, z0, x1, y1, z0 + 2), bow, fams, lambda X, Y, Z: np.select([Y == y0 + a for a, _ in bands], list(range(1, len(fams))), 0) if bands else np.zeros_like(Y))
    w.fill(x0, y0, z0, x1, y0, z0, BX), w.fill(x0, y0 + 1, z0, x1, y0 + 1, z0, BZ)       # chocked up on timber when the tide did not come back
    for x in range(x0 + 1, x1, 2):
        w.set(x, y0 + 1, z0, CASK if (x - x0) % 4 == 1 else BALE)
    for x, f in ((x0, 'east'), (x1, 'west')):
        w.fill(x, y0, z0 + 3, x, y0, z1, f'{side.stairs}[half=top,facing={f}]')
        for z in range(z0 + 5, z1, 4):
            w.fill(x, y0 + 1, z, x, y1, z, RIB)
        w.fill(x, y1 - 1, z0 + 3, x, y1 - 1, z1, TRIM, where=side.block)
        if strake:
            w.fill(2 * x - (x0 + x1) // 2 > x and x + 1 or x - 1, y1, z0 + 2, 2 * x - (x0 + x1) // 2 > x and x + 1 or x - 1, y1, 54, f'{side.stairs}[half=top,facing={f}]', where='air')


def lane_walls(w):
    g = KANAL
    # -- stone pier, walkable at market level: the ferry pier of 1871, with a shrine for people who missed the ferry
    x0, x1, z0, z1 = B1
    w.fill(x0, g, z0, x1, RYNEK - 1, z1, wetbrick(34))
    w.fill(x0, g + 2, z0, x1, g + 2, z1, SALT)
    for x, z in ((x0, z1), (x1, z1), (x0, 38), (x1, 38)):
        w.fill(x, g, z, x, RYNEK - 2, z, Mix({SALT: 4, nk('salt_brick_mossy'): 1, nk('salt_brick_shells'): 1}, 3, 5))
    w.fill(x0, RYNEK - 1, z0, x1, RYNEK - 1, z1, PAVE.block)
    k = dict(post=SALT, fence=SALTF.wall, crown=SALTF.slab, top=SALTF.slab)
    balustrade(w, (x0, z0, x0, z1), RYNEK, **k), balustrade(w, (x1, z0, x1, z1), RYNEK, **k)
    balustrade(w, (x0, z1, x1, z1), RYNEK, [(-20, -19)], **k)
    for z in range(z0, z1, 3):                                               # corbel table under the parapet
        w.set(x0 - 1, RYNEK - 1, z, f'{SALTF.stairs}[half=top,facing=east]'), w.set(x1 + 1, RYNEK - 1, z, f'{SALTF.stairs}[half=top,facing=west]')
    for x in (x0, x1):
        w.set(x, RYNEK - 1, z1 + 1, f'{SALTF.stairs}[half=top,facing=north]')
    put = grille(w, 'z', -21, -18, g, g + 3, z1, 1, 3, key=nk('cathedral_carved'))
    for a in (-21, -18):
        put(a, g, 2, 'candle_cluster'), put(a, g, 1, 'candle_cluster')
    put(-20, g, 3, 'saint_fish'), put(-19, g, 3, 'offering_box'), put(-20, g, 1, 'sea_stars'), put(-19, g, 2, 'message_bottles'), put(-19, g, 1, 'umbrella')
    put = grille(w, 'x', 33, 35, g + 1, g + 3, x0, -1, 2, bars='waxed_exposed_copper_bars')
    put(34, g + 1, 2, 'barrel'), put(33, g + 1, 2, 'lobster_pot'), put(35, g + 1, 1, 'rope_coil')
    put = grille(w, 'x', 33, 35, g + 1, g + 3, x1, 1, 2, bars='waxed_exposed_copper_bars')
    put(34, g + 1, 2, 'suitcases'), put(33, g + 1, 2, 'clock_no_hands'), put(35, g + 1, 1, 'crate_cat')
    for x, f in ((x0, 'west'), (x1, 'east')):
        for z in (32, 41):
            wall_lamp(w, x, RYNEK - 1, z + 1, f, 1, 1)
        on_wall(w, x, g + 3, 43, f, 'life_ring'), on_wall(w, x, g + 1, 40, f, 'starfish_wall')
    # -- cafe "Pod Woda" on its barge, deck at gallery level. It opens every day at high tide
    x0, x1, z0, z1 = B2
    barge(w, x0, x1, z0, z1, g, GALLERY_LOW - 1, HULLF, strake=False, bands=((1, TRIMF), (2, GREEN), (3, TRIMF)))
    w.fill(x0, GALLERY_LOW - 1, z0, x1, GALLERY_LOW - 1, z1, PLANK)
    for x in (x0, x1):
        w.fill(x, g + 2, z0 + 3, x, g + 2, z1, nk('plaster_teal'), where=HULL), w.fill(x, g + 3, z0 + 3, x, g + 3, z1, nk('plaster_ivory'), where=TRIM), w.fill(x, g + 1, z0 + 3, x, g + 1, z1, TRIM, where=HULL)
    k = dict(post=BEAM, fence=FENCE, every=5)
    balustrade(w, (x0, z0, x0, 54), GALLERY_LOW, **k), balustrade(w, (x1, z0, x1, 54), GALLERY_LOW, **k)
    balustrade(w, (x0, z0, x1, z0), GALLERY_LOW, [(-38, -37)], **k)
    for z in (46, 52):
        for x, f in ((x0, 'west'), (x1, 'east')):
            on_wall(w, x, g + 2, z, f, 'porthole')
    for z, f in ((44, 'west'), (49, 'east')):
        x = x0 if f == 'west' else x1
        on_wall(w, x, g + 3, z, f, 'life_ring')
    # -- overturned hull; somebody moved in and never told the town
    x0, x1, z0, z1 = B3
    w.clear(x0, g, z0, x1, g + 5, z1)
    w.fill(x0, g, z0, x1, g + 2, z0 + 1, HULL)
    cx = (x0 + x1 + 1) / 2

    def turned(X, Y, Z):
        v = np.clip((Y - g) / 4.6, 0, 1)
        return (np.abs(X - cx) <= 2.02 * np.maximum(0, 1 - v ** 3.2) ** .5) & (Y < g + 4.5)
    sculpt(w, (x0, g, z0, x1, g + 4, z1), turned, [HULLF, TRIMF, RIBF], lambda X, Y, Z: np.where(Y == g, 1, np.where((Z == z1) & (Y < g + 3) & ((X == x0) | (X == x1)), 2, 0)))
    w.fill(cx - 1, g + 1, z1, cx, g + 1, z1, nk('plaster_teal')), w.fill(cx - 1, g + 2, z1, cx, g + 2, z1, TRIM), on_wall(w, cx - 1, g + 1, z1, 'south', 'life_ring')
    w.fill(cx - 1, g + 4, z0 + 1, cx, g + 4, z1 - 2, f'{TARF.slab}')
    for z in (35, 36, 40):                                                   # lit windows cut into the planks
        w.set(x0, g + 1, z, LENS), w.set(x1, g + 1, z, LENS)
    w.fill(cx, g + 4, 33, cx, g + 7, 33, 'waxed_weathered_copper_bars' if 'minecraft:waxed_weathered_copper_bars' in db.vanilla else 'iron_bars')
    w.set(cx, g + 4, 33, VERD), w.set(cx, g + 5, 33, SALTF.wall), w.set(cx, g + 6, 33, SALTF.wall), w.set(cx, g + 7, 33, 'flower_pot')
    w.set(cx - 1, g + 4, 38, pr('gull_nest', 'west'))
    # -- mussel barge
    x0, x1, z0, z1 = B4
    barge(w, x0, x1, z0, z1, g, GALLERY_LOW - 1, TARF, bands=((2, HULLF), (3, TRIMF)))
    w.fill(x0, GALLERY_LOW - 1, z0, x1, GALLERY_LOW - 1, z1, PLANK)
    w.put((x0, g, z0, x1, g + 2, z1), lambda X, Y, Z: noise.fbm(X, Y, Z, 5, 2, 72) > .60 + .07 * (Y - g), MUSSEL, 'full')
    k = dict(post=RIB, fence=HULL, crown=HULLF.slab, top=HULLF.slab, every=5)
    balustrade(w, (x0, z0, x0, 54), GALLERY_LOW, **k), balustrade(w, (x1, z0, x1, 54), GALLERY_LOW, **k)
    balustrade(w, (x0, z0, x1, z0), GALLERY_LOW, **k)
    w.clear(-71, GALLERY_LOW, z0, -70, GALLERY_LOW + 1, z0)
    for x, f in ((x0, 'west'), (x1, 'east')):
        on_wall(w, x, g + 2, 48, f, 'porthole'), on_wall(w, x, g + 2, 44, f, 'starfish_wall')
    cargo(w)


def goods(w, x0, y0, z0, x1, y1, z1, face, show, edge=BEAM, panel=PLANK):
    """Big slatted crate with one side open for a look at what is packed inside. The opening is too low to walk into."""
    crate(w, x0, y0, z0, x1, y1, z1, face=panel, edge=edge)
    dx, dz = DIR[face]
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    x, z = (x0 if dx < 0 else x1 if dx else mx), (z0 if dz < 0 else z1 if dz else mz)
    w.fill(x, y0, z, x, min(y0 + 1, y1), z, 'air')
    w.set(x, y0, z, pr(show, face))


def cargo(w):
    """What fell out of the wreck: a rampart 3 high, crates on top. West and east halves meet at x = 0."""
    x0, x1, z0, z1 = CARGO
    g = KANAL
    w.fill(x0, g, z0, x1, g + 2, z1, PLANK)
    goods(w, -4, g, 44, -2, g + 2, 46, 'west', 'saint_fish', edge=BEAM), w.fill(-1, g, 44, -1, g + 2, 46, CASK + '[axis=z]')
    w.fill(-1, g + 1, 44, -1, g + 1, 44, LENS), w.set(-1, g, 44, nk('cask_salt'))
    w.fill(-4, g, 47, -4, g + 2, 48, CASK + '[axis=x]'), w.fill(-4, g + 2, 48, -4, g + 2, 48, BALE)
    goods(w, -4, g, 49, -2, g + 2, 51, 'west', 'bell_fallen', edge=nk('verdigris_trim'), panel=VERD)
    w.fill(-4, g, 52, -4, g + 2, 53, BALE), w.fill(-4, g, 53, -4, g, 53, nk('rope_block'))
    goods(w, -4, g, 54, -2, g + 2, 56, 'west', 'figurehead', edge=RIB, panel=TAR)
    w.fill(-1, g, 54, -1, g + 2, 56, TAR), w.fill(-1, g + 2, 54, -1, g + 2, 56, CASK + '[axis=z]')
    w.fill(-3, g, 44, -3, g + 1, 44, 'air'), w.set(-3, g, 44, pr('clock_no_hands', 'north'))
    # second and third tier
    w.clear(-3, g + 3, 45, -1, g + 6, 53)
    crate(w, -3, g + 3, 45, -1, g + 4, 47, face=PLANK, edge=RIB), w.fill(-3, g + 3, 46, -3, g + 4, 46, nk('plaster_teal')), w.fill(-2, g + 3, 45, -2, g + 4, 45, nk('plaster_teal'))
    w.fill(-3, g + 3, 48, -1, g + 3, 49, CASK + '[axis=x]'), w.fill(-2, g + 4, 48, -1, g + 4, 49, CASK + '[axis=x]')
    w.fill(-3, g + 4, 48, -3, g + 4, 49, BALE)
    crate(w, -3, g + 3, 50, -1, g + 4, 53, face=HULL, edge=BEAM), w.fill(-3, g + 3, 51, -3, g + 4, 52, TRIM)
    w.fill(-2, g + 5, 47, -1, g + 6, 49, BALE), w.fill(-1, g + 5, 50, -1, g + 6, 51, CASK + '[axis=z]'), w.fill(-2, g + 5, 50, -2, g + 6, 51, PLANK)
    w.set(-2, g + 6, 50, BEAM), w.set(-2, g + 5, 50, BEAM)
    # on top
    for x, y, z, n, f in ((-1, g + 7, 49, 'ship_lantern', 'north'), (-2, g + 7, 47, 'crate_oranges', 'west'), (-3, g + 5, 46, 'gull_post', 'west'), (-3, g + 5, 52, 'mooring_lamp', 'west'),
                          (-4, g + 3, 55, 'barrel', 'west'), (-4, g + 3, 45, 'crate_bells', 'west'), (-4, g + 3, 50, 'rope_coil', 'west'), (-3, g + 3, 44, 'mooring_lamp', 'north'), (-4, g + 3, 56, 'mooring_lamp', 'south'), (-2, g + 5, 46, 'cannonballs', 'north')):
        w.set(x, y, z, pr(n, f))


def small(w, x0, z0, x1, z1, base, top):
    """Cover 1.5 high out of single things: full blocks below, half-high props or slabs above. Lists run x first, then z."""
    cells = [(x, z) for z in range(z0, z1 + 1) for x in range(x0, x1 + 1)]
    for (x, z), b, t in zip(cells, base, top):
        w.set(x, 58, z, b)
        w.set(x, 59, z, t)


def kiosk(w, x0, z0, x1, z1):
    """Newspaper kiosk 'Prasa i ryby': last issue 12 June 1946, WEATHER: WET."""
    g = 58
    w.fill(x0, g, z0, x1, g, z1, TAR)
    w.fill(x0, g + 1, z0, x1, g + 2, z1, BEAM)
    for x in range(x0 + 1, x1):
        for z in (z0, z1):
            w.set(x, g + 1, z, LENS), w.set(x, g + 2, z, nk('plaster_teal'))
    w.hip(x0, z0, x1, z1, g + 3, TEAL, over=1, fill=PLANK)
    y = g + 5
    w.set((x0 + x1) // 2, y, z0, nk('bronze_trim')), w.set((x0 + x1) // 2, y, z1, nk('bronze_trim'))
    w.set((x0 + x1) // 2, y + 1, z1, pr('crate_fish', 'south'))
    for x in range(x0, x1 + 1):
        on_wall(w, x, g + 2, z0, 'north', 'awning'), on_wall(w, x, g + 2, z1, 'south', 'awning')
    on_wall(w, x0, g + 1, z1, 'west', 'hymn_board'), on_wall(w, x1, g + 1, z0, 'east', 'hymn_board'), on_wall(w, x0, g + 1, z0, 'west', 'starfish_wall')


def bow_shrine(w, x0, z0, x1, z1):
    """A rowing boat stood on its stern: the bench of the canal warden, out of the rain that never came."""
    g, cx = 58, (x0 + x1 + 1) / 2
    w.clear(x0, g, z0, x1, g + 7, z1)
    hull = lambda X, Y, Z, k=0.0: (np.abs(X - cx) <= 1.52 * np.sqrt(np.maximum(0, 1 - ((Y - g) / 7.4) ** 2.6)) - k) & (Z >= z0 + .02 + np.clip((Y - g - 3) / 9, 0, .5))
    sculpt(w, (x0, g, z0, x1, g + 7, z1), hull, [HULLF, RIBF, TARF], lambda X, Y, Z: np.where(Z == z1, 1, np.where((Y - g) % 3 == 2, 2, 0)))
    w.set(math.floor(cx), g + 3, z1, VERD), w.set(math.floor(cx), g + 4, z1, nk('verdigris_trim'))
    w.clear(math.floor(cx), g, z1, math.floor(cx), g + 2, z1)
    w.set(math.floor(cx), g, z1, pr('town_bench', 'south'))
    w.set(math.floor(cx), g + 2, z1, 'lantern[hanging=true]')


def light_buoy(w, x0, z0, x1, z1):
    """The channel marker for the crypt door: green light means deep water ahead."""
    g = 58
    w.fill(x0, g, z0, x1, g, z1, Mix({nk('bronze_plate'): 3, MUSSEL: 1}, 1, 3)), w.fill(x0, g + 1, z0, x1, g + 1, z1, VERD), w.fill(x0, g + 2, z0, x1, g + 2, z1, nk('verdigris_trim'))
    w.fill(x0, g + 3, z0, x1, g + 3, z1, FOAMLAMP), w.hip(x0, z0, x1, z1, g + 4, GREEN, over=0)
    w.set(x0, g + 5, z0, pr('gull_post', 'south'))


RIBF = Fam(RIB, HULLF.slab, HULLF.stairs, None, FENCE)


def lane_cover(w):
    g = KANAL
    (a0, a1, a2, a3), (b0, b1, b2, b3), (c0, c1, c2, c3) = ISLANDS
    kiosk(w, a0, a2, a1, a3), bow_shrine(w, b0, b2, b1, b3)
    # crate on the hook: it was on its way up when the whistle blew for lunch
    goods(w, c0, g, c2, c1, g + 2, c3, 'west', 'clock_no_hands', edge=BEAM, panel=HULL)
    w.fill(c0, g + 3, c2 + 1, c1, g + 3, c2 + 1, nk('rope_block') + '[axis=x]')
    w.set(c0, g + 3, c2, pr('crate_cat', 'west')), w.set(c0, g + 3, c3, pr('barrel', 'west'))
    w.fill(c1, g + 4, c2 + 1, c1, 79, c2 + 1, 'iron_chain')
    # low ones, each its own still life
    H, S = nk('cask_herring'), nk('cask_salt')
    CX, CZ, RP = CASK + '[axis=x]', CASK + '[axis=z]', nk('rope_block')
    small(w, -11, 53, -10, 54, [CX, BALE, CX, PLANK], [pr('cannonballs'), pr('crate_fish', 'west'), pr('lobster_pot', 'west'), WOOD.slab])
    small(w, -11, 33, -10, 34, [HULL, HULL, S, HULL], [pr('cutlery_chest', 'south'), HULLF.slab, pr('giant_clam', 'south'), pr('crate_cat', 'south')])
    small(w, -30, 33, -29, 33, [H, CASK], [pr('crate_fish', 'south'), pr('chair_mussels', 'south')])
    small(w, -29, 53, -28, 54, [PLANK, S, BALE, CX], [pr('gramophone', 'north'), pr('pot_plant', 'north'), pr('lobster_pot', 'west'), WOOD.slab])
    small(w, -45, 53, -44, 54, [CZ, H, CASK, RP], [pr('barrel_broken', 'north'), pr('crate_fish', 'north'), pr('coral_brain', 'west'), pr('crate_cat', 'east')])
    light_buoy(w, -61, 33, -60, 34)
    small(w, -62, 52, -61, 53, [BALE, CX, S, PLANK], [pr('lobster_pot', 'north'), pr('giant_clam', 'north'), pr('town_bench', 'west'), pr('pot_plant', 'east')])
    goods(w, -78, g, 52, -77, g + 2, 54, 'west', 'mannequin', edge=RIB, panel=PLANK)
    w.set(-78, g + 3, 52, pr('suitcases', 'west')), w.set(-77, g + 3, 54, pr('barrel', 'north')), w.set(-77, g + 3, 53, pr('rope_coil', 'north'))
    small(w, -80, 33, -79, 34, [CASK, RP, PLANK, H], [pr('whale_vertebra', 'south'), pr('lobster_pot', 'south'), pr('crate_cat', 'south'), pr('crate_fish', 'south')])
    small(w, -93, 51, -92, 52, [PLANK, BALE, CX, S], [pr('cutlery_chest', 'north'), pr('lobster_pot', 'west'), pr('gramophone', 'west'), pr('coral_brain', 'north')])
    crate(w, -94, g, 37, -93, g + 2, 38, face=PLANK)
    w.fill(-94, g + 2, 37, -93, g + 2, 38, CX), w.set(-94, g + 1, 38, H), w.set(-93, g, 37, S)
    w.set(-94, g + 3, 38, pr('signpost', 'south')), w.set(-93, g + 3, 37, pr('crate_bells', 'east'))


def gangway(w):
    """market -> wreck"""
    w.ramp([(-34, 28.5, RYNEK), (-10, 28.5, WRECK)], 5, WOOD, thick=1, clear=5)
    w.fill(-12, WRECK - 1, 26, -8, WRECK - 1, 44, PLANK)
    w.fill(-12, WRECK - 2, 26, -8, WRECK - 2, 44, PLANK)
    w.clear(-12, WRECK, 26, -8, WRECK + 5, 44)
    balustrade(w, (-12, 31, -12, 44), WRECK), balustrade(w, (-8, 26, -8, 39), WRECK)
    balustrade(w, (-12, 44, -8, 44), WRECK)
    for x, z in ((-26, 26), (-26, 30), (-17, 26), (-17, 30), (-12, 26), (-12, 30), (-8, 26), (-8, 30)):
        w.fill(x, RYNEK, z, x, int(64 + (min(x, -10) + 34) / 2) - 2, z, BEAM, where='air')
    w.fill(-12, 58, 40, -12, 73, 40, BEAM)
    for z in range(27, 45, 3):
        w.fill(-13, WRECK - 3, z, -7 if z < 33 else -12, WRECK - 3, z, BX, where='air')      # the crab walks past here, 14 high
    w.fill(-12, WRECK - 3, 26, -12, WRECK - 3, 44, BZ, where='air'), w.fill(-8, WRECK - 3, 26, -8, WRECK - 3, 32, BZ, where='air')
    for z, s in ((38, 1), (42, -1)):
        w.set(-12, 72, z + s, BEAM), w.set(-12, 71, 40 - (40 - z) // 2, BEAM)
    for z in range(32, 44):
        if z % 4 != 3 and w.get(-13, 75, z) == 'minecraft:air':
            w.set(-13, 75, z, pr('awning', 'west'))
    for x, y, z in ((-13, 73, 33), (-13, 73, 42), (-7, 73, 30)):
        w.set(x, y - 1, z, 'iron_chain'), w.set(x, y - 2, z, 'lantern[hanging=true]')
    w.fill(-16, 80, 43, -13, 80, 43, BX), w.fill(-12, 77, 43, -12, 81, 43, BEAM), w.set(-14, 81, 43, BX)


# =================================================================================================== the wreck ===
def wreck(w):
    """The galleon 'Swieta Flądra'. The sea put her down across the canal, bow in the halted wave, stern to the cathedral;
    her crew went ashore for one evening. Keel 14 above the lane, stern rising so that the crab fits under it."""
    half = lambda Z: np.where(Z < 42, 5.6 + 1.6 * np.clip((Z - 33) / 9, 0, 1), np.where(Z < 63, 7.2, 7.2 * (1 - np.clip((Z - 63) / 20, 0, 1) ** 2)))
    keel = lambda Z: 72.9 + .60 * np.clip(45 - Z, 0, 12) + .05 * np.clip(Z - 70, 0, 14) ** 2
    ax = lambda X: -(X + 0.5)
    prof = {76: .93, 77: .98}
    k = lambda Y: np.select([Y == a for a in prof], list(prof.values()), 1.0)
    hw = lambda Z: half(Z + .5)

    def hull(X, Y, Z):
        h = np.clip((Y - keel(Z)) / 4.4, 0, 1)
        tum = 1 - .05 * np.clip(Y - 81, 0, 4)
        return (Y >= keel(Z)) & (Z > 33) & (-X <= half(Z) * h ** .42 * tum)
    # below the waterline she was coppered; the sea took some plates back and paid in mussels
    old = Mix({nk('verdigris_tiles'): 6, VERD: 2.4, HULL: 1.5, BRONZE: .8, MUSSEL: 1.3, nk('dead_coral_bone'): .7}, 3, 81, rough=.5)
    low = Fam(old, GREEN.slab, GREEN.stairs)
    sculpt(w, (-9, 72, 33, -1, 84, 84), hull, [low, HULLF, TARF, TRIMF], lambda X, Y, Z: np.where(Y < 76, 0, np.where(Y == 77, 2, np.where((Y == 80) | (Y == 81) | (Y >= 83), 3, 1))))
    w.fill(-1, 72, 46, -1, 72, 71, RIB + '[axis=z]'), w.fill(-1, 73, 44, -1, 73, 45, RIB + '[axis=z]')
    for z in range(46, 63, 4):                                               # frames: they show inside and outside
        w.put((-9, 75, z, -1, 83, z), lambda X, Y, Z: ax(X) >= hw(Z) - 1, RIB, 'full')
    # wales, one block proud, half a block thick
    for y in (77, 81):
        w.put((-10, y, 46, -8, y, 72), lambda X, Y, Z: (ax(X) > hw(Z) - .3) & (ax(X) <= hw(Z) + .8), (HULLF if y == 81 else TARF).slab + '[type=top]', 'air')
    # -- inside: exactly the old room
    w.put((-9, 76, 39, -1, 84, 82), lambda X, Y, Z: ax(X) <= hw(Z) * k(Y) - 1.0, 'air')
    w.put((-9, 75, 40, -1, 75, 82), lambda X, Y, Z: ax(X) <= hw(Z) * k(Y) - 0.6, PLANK)
    for z0, z1 in ((34, 41), (58, 72)):                                      # upper deck fore and aft
        w.put((-9, 82, z0, -1, 82, z1), lambda X, Y, Z: ax(X) <= hw(Z) - 1, PLANK)
    w.put((-9, 82, 42, -1, 82, 57), lambda X, Y, Z: (ax(X) <= hw(Z) - 1) & (ax(X) > 4), PLANK)     # gangboards round the open waist
    w.fill(-4, 82, 42, -4, 82, 57, BZ)
    for z in (42, 46, 50, 54, 58):
        w.put((-9, 82, z, -1, 82, z), lambda X, Y, Z: ax(X) <= hw(Z) - 1, BX)
    # breaches: where the gangway and the house stair come in, and the hole above the lane
    w.clear(-9, 76, 40, -5, 81, 44)
    w.fill(-8, 75, 40, -6, 75, 44, PLANK)
    w.clear(-9, 76, 63, -5, 81, 67)
    w.fill(-8, 75, 63, -6, 75, 67, PLANK)
    w.clear(-3, 71, 48, -1, 75, 52)
    for x, z in ((-3, 48), (-1, 52), (-2, 52), (-3, 51)):                    # splinters round the hole, a hand below the floor
        w.set(x, 74, z, f'{HULLF.slab}[type=top]')
    for z0, z1 in ((40, 44), (63, 67)):                                      # torn plank ends frame the two entrances
        for z in (z0 - 1, z1 + 1):
            w.fill(-8, 76, z, -7, 81, z, RIB, where='solid')
        w.fill(-8, 82, z0 - 1, -7, 82, z1 + 1, BZ)
        w.fill(-7, 81, z0, -7, 81, z0, f'{HULLF.stairs}[half=top,facing=north]'), w.fill(-7, 81, z1, -7, 81, z1, f'{HULLF.stairs}[half=top,facing=south]')
    for z in range(46, 63, 4):                                               # knees, above everybody's head
        w.put((-9, 79, z, -1, 81, z), lambda X, Y, Z: (ax(X) <= hw(Z) - 1) & (ax(X) >= hw(Z) - 1 - (Y - 78) * .9), RIB)
    wreck_rooms(w)
    wreck_stern(w)
    wreck_rig(w)


def wreck_rooms(w):
    # great cabin: stern windows, the table with the map (Niskowoda is not on it)
    w.fill(-6, 76, 38, -1, 81, 38, PLANK), w.fill(-6, 76, 38, -1, 76, 38, nk('hull_trim')), w.fill(-6, 81, 38, -1, 81, 38, BX)
    for x in (-2, -4):
        w.fill(x, 78, 38, x, 80, 38, LENS), w.set(x, 80, 38, nk('stained_glass_moon')), w.set(x, 80, 37, LENS)
    for x in (-1, -3, -5):
        w.fill(x, 77, 38, x, 80, 38, BEAM)
    w.set(-1, 76, 39, pr('map_table', 'south')), w.set(-3, 76, 39, pr('cutlery_chest', 'south')), w.set(-5, 76, 39, pr('clock_no_hands', 'south'))
    on_wall(w, -5, 79, 38, 'south', 'deck_barometer'), on_wall(w, -1, 79, 38, 'south', 'life_ring'), w.set(-4, 76, 39, pr('message_bottles', 'south'))
    w.set(-1, 81, 41, 'lantern[hanging=true]'), w.set(-4, 81, 40, 'lantern[hanging=true]')
    # gun deck
    for z in (48, 52, 56):
        w.set(-7, 77, z, pr('ship_cannon', 'west')), w.set(-7, 78, z, f'{HULLF.slab}[type=top]')
        w.set(-8, 78, z, nk('timber_trapdoor') + '[half=top,facing=west]')
    for x, y, z, n, f in ((-6, 76, 46, 'barrel', 'east'), (-6, 76, 50, 'cannonballs', 'east'), (-6, 76, 54, 'barrel_lying', 'east'), (-6, 76, 60, 'crate', 'east'), (-6, 76, 61, 'cutlery_chest', 'east'),
                          (-5, 76, 47, 'rope_coil', 'east'), (-5, 76, 54, 'shells_scatter', 'east'), (-4, 76, 61, 'umbrella', 'north'), (-5, 77, 58, 'hammock', 'north'), (-5, 79, 60, 'hammock', 'north'), (-2, 78, 60, 'hammock', 'north')):
        w.set(x, y, z, pr(n, f))
    for x, z in ((-5, 48), (-5, 55), (-2, 59), (-2, 66), (-5, 62)):
        w.set(x, 81, z, 'lantern[hanging=true]')
    for z in (49, 53, 57):
        on_wall(w, -7, 79, z, 'east', 'porthole')
    # bulkhead: behind it the sea is still in, and lit
    w.fill(-9, 76, 69, -1, 81, 69, HULL, where='air'), w.fill(-7, 76, 69, -1, 76, 69, TRIM, where=HULL)
    w.clear(-4, 77, 70, -1, 80, 71), w.fill(-5, 76, 72, -1, 81, 72, FOAMLAMP), w.fill(-5, 76, 70, -1, 76, 71, nk('shell_sand'))
    w.fill(-4, 77, 69, -1, 80, 69, nk('wave_pale')), w.set(-4, 80, 69, RIB), w.set(-4, 77, 69, RIB)
    w.set(-3, 77, 70, pr('kelp_tall', 'north')), w.set(-1, 77, 71, pr('coral_antler', 'north')), w.set(-2, 77, 70, pr('anemone', 'north')), w.set(-4, 78, 70, pr('kelp_tall', 'north'))
    for x in (-5,):
        w.fill(x, 76, 69, x, 81, 69, RIB)
    w.set(-6, 76, 68, pr('ship_lantern', 'north')), w.set(-5, 76, 68, pr('rope_coil', 'north'))
    # under the keel: lamps for the lane, cargo net in the hole
    for x, z, y in ((-5, 46, 71), (-5, 55, 70), (-3, 62, 71)):
        w.fill(x, y + 1, z, x, 75, z, 'iron_chain', where='air'), w.set(x, y, z, 'lantern[hanging=true]')
    w.fill(-1, 71, 57, -1, 71, 57, 'iron_chain', where='air'), w.fill(-2, 68, 56, -1, 70, 58, BALE), w.set(-2, 69, 57, nk('cask_herring')), w.set(-1, 68, 57, nk('rope_block'))
    for y in (68, 70):
        for z in (56, 58):
            w.set(-2, y, z, 'air')


def wreck_stern(w):
    """Transom towards the cathedral and the market: two rows of cabin windows, a gallery, three lanterns."""
    W = lambda y0, y1, b, z=33: w.fill(-6, y0, z, -1, y1, z, b)
    GOLD, IVO = nk('bronze_trim'), nk('plaster_ivory')
    w.fill(-6, 83, 33, -1, 89, 40, HULL)
    w.clear(-5, 83, 34, -1, 88, 40), w.fill(-5, 84, 40, -1, 88, 40, HULL), w.fill(-5, 89, 34, -1, 89, 40, PLANK)
    W(78, 89, HULL), W(80, 80, GOLD), W(81, 81, VERD), W(82, 82, TRIM), W(87, 87, GOLD), W(88, 89, VERD)
    for y0, y1 in ((78, 79), (83, 86)):
        w.fill(-5, y0, 33, -1, y1, 33, IVO)
        for x in (-2, -4):
            w.clear(x, y0, 33, x, y1, 33), w.fill(x, y0, 34, x, y1, 34, LENS)
            w.set(x, y1, 33, f'{SALTF.stairs}[half=top,facing={"west" if x == -4 else "east"}]') if y1 - y0 > 1 else None
    w.fill(-6, 78, 33, -6, 89, 33, nk('bronze_plate')), w.set(-6, 87, 33, nk('cathedral_rosette')), w.set(-6, 81, 33, nk('cathedral_rosette'))
    w.fill(-7, 80, 32, -1, 80, 32, f'{HULLF.stairs}[half=top,facing=south]')
    w.fill(-6, 82, 31, -1, 82, 32, f'{HULLF.slab}[type=top]'), w.fill(-6, 81, 32, -1, 81, 32, f'{HULLF.stairs}[half=top,facing=south]')
    w.fill(-6, 83, 31, -1, 83, 31, FENCE), w.set(-6, 83, 32, FENCE), w.set(-6, 83, 31, RIB), w.set(-6, 84, 31, pr('mooring_lamp'))
    w.set(-3, 83, 32, pr('pot_plant')), w.set(-5, 83, 32, pr('pot_plant'))
    for i, x in enumerate(range(-1, -7, -1)):                                # curved taffrail with a rosette
        t = 91 - (i * i) // 9
        w.fill(x, 90, 33, x, t, 33, GOLD if i < 2 else VERD), w.set(x, t + 1, 33, HULLF.slab)
    w.set(-1, 91, 33, nk('cathedral_rosette')), w.set(-1, 93, 33, pr('ship_lantern')), w.set(-5, 91, 33, pr('ship_lantern'))
    # sides of the castle, quarter gallery, poop with a double wheel nobody can agree about
    w.fill(-6, 83, 34, -6, 88, 40, HULL), w.fill(-6, 87, 34, -6, 87, 40, TRIM), w.fill(-6, 83, 34, -6, 83, 40, TRIM)
    for z in (34, 37, 40):
        w.fill(-6, 84, z, -6, 86, z, RIB)
    for z in (35, 36, 38, 39):
        w.fill(-6, 85, z, -6, 86, z, LENS)
    w.fill(-7, 84, 34, -7, 84, 37, f'{HULLF.stairs}[half=top,facing=east]'), w.fill(-7, 87, 34, -7, 87, 37, f'{HULLF.stairs}[facing=east]')
    w.fill(-7, 85, 34, -7, 86, 34, RIB), w.fill(-7, 85, 37, -7, 86, 37, RIB), w.fill(-7, 85, 35, -7, 86, 36, LENS)
    w.fill(-6, 90, 34, -6, 90, 41, FENCE), w.fill(-5, 90, 41, -1, 90, 41, FENCE), w.fill(-6, 89, 41, -1, 89, 41, f'{HULLF.stairs}[half=top,facing=north]', where='air')
    w.set(-6, 90, 41, RIB), w.set(-6, 91, 41, pr('mooring_lamp')), w.set(-1, 90, 38, pr('ship_wheel', 'south')), w.set(-4, 90, 36, pr('barrel')), w.set(-5, 90, 38, pr('gull_nest')), w.set(-3, 90, 35, pr('capstan'))
    for x in (-2, -4):                                                       # door side towards the waist
        w.fill(x, 85, 40, x, 87, 40, LENS)
    w.fill(-3, 84, 40, -3, 88, 40, RIB), w.fill(-5, 88, 41, -1, 88, 41, f'{HULLF.stairs}[half=top,facing=north]', where='air')


def cloth(a, b, seed, hole=.70):
    return lambda X, Y, Z: noise.fbm(X * a[0] + Z * a[1], Y, 0, 4.5, 2, seed) < hole


def wreck_rig(w):
    CREAM = Mix({nk('plaster_ivory'): 9, nk('plaster_teal'): .55, 'mushroom_stem': 1.6}, 3, 83)
    canvas = Fam(CREAM, 'smooth_sandstone_slab', 'smooth_sandstone_stairs')
    # bulwark cap, posts and a rail along the waist
    for z in range(44, 74, 3):
        a = int(math.floor(7.2 * (1 - max(0, min(1, (z + .5 - 63) / 20)) ** 2) * .85 + .5))
        w.set(-a, 85, z, RIB, ) if w.get(-a, 84, z) != 'minecraft:air' else None
    # main mast: lower and upper yard, one sail furled, one in rags, crow's nest with somebody's washing
    w.cylinder(0, 50.5, 82, 104, 1.2, BEAM)
    w.fill(-1, 86, 50, -1, 86, 50, nk('bronze_trim')), w.fill(-1, 95, 50, -1, 95, 50, nk('bronze_trim'))
    w.fill(-10, 98, 50, -2, 98, 50, BX), w.fill(-10, 98, 50, -10, 98, 50, HULLF.slab)
    w.fill(-9, 97, 50, -2, 97, 50, CREAM), w.fill(-8, 97, 51, -2, 97, 51, CREAM)
    for x, L in ((-9, 3), (-8, 2), (-7, 6), (-6, 4), (-5, 5), (-4, 2), (-3, 3)):
        w.fill(x, 97 - L, 51, x, 96, 51, CREAM)
        w.set(x, 96 - L, 51, pr('sail_torn'))
    w.cylinder(0, 50.5, 100, 100, 2.7, PLANK, where='air'), w.cylinder(0, 50.5, 101, 101, 2.7, FENCE, t=1, where='air')
    w.set(-2, 102, 51, pr('ship_lantern'))
    for z in range(51, 56):                                                  # pennant
        w.set(-1, 104 - (z > 53), z, nk('plaster_rose')), w.set(-1, 103 - (z > 52), z, nk('plaster_rose') if z < 55 else 'air')
    # foremast leans into the wave; between the masts the big stay sail, seen from the whole lane
    w.curve([(0, 82, 66), (0, 94, 69), (0, 108, 74)], BEAM, 1.0, .6)
    w.curve([(0, 82, 76), (0, 87, 82), (0, 91, 90)], BEAM, 1.0, .5)
    w.fill(-7, 99, 71, -1, 99, 71, BX), w.fill(-6, 98, 71, -1, 98, 71, CREAM), w.fill(-5, 95, 71, -4, 97, 71, CREAM), w.fill(-2, 94, 71, -2, 97, 71, CREAM)

    def stay(X, Y, Z):
        zz, y = Z + .5, Y + .5
        top = 99 - (zz - 52) * .55
        lowe = 85.5 + 2.2 * noise.fbm(0, 0, Z, 4, 2, 84) + (zz - 52) * .12
        return (y < top) & (y > lowe) & (zz > 52) & (zz < 66.5) & (noise.fbm(0, Y, Z, 5, 2, 85) < .72)
    w.put((-1, 84, 52, -1, 100, 67), stay, CREAM, 'air')
    w.put((-1, 83, 52, -1, 99, 67), lambda X, Y, Z: stay(X, Y + 1, Z) & ~stay(X, Y, Z) & (noise.white(X, Y, Z, 3) > .4), pr('sail_torn', 'west'), 'air')
    for y in range(83, 100):                                                 # shrouds: nets with rungs, port and starboard
        a = 7 - (y - 83) * 5.4 / 16
        for z in (48, 49, 50, 51, 52):
            if abs(z - 50) <= 2 - (y - 83) / 9:
                w.set(-int(math.ceil(a)), y, z, NET) if w.get(-int(math.ceil(a)), y, z) == 'minecraft:air' else None


# ======================================================================================================== build ===
def build(w, rng):
    shell_houses(w)
    paint_houses(w)
    north_bank(w)
    lane_walls(w)
    boat_hoist(w)
    for x, y, z, n, f in ((-71, GALLERY_LOW, 46, 'mussel_clump', 'west'), (-70, GALLERY_LOW, 49, 'rope_coil', 'east'), (-71, GALLERY_LOW, 51, 'shells_scatter', 'south'), (-70, GALLERY_LOW, 53, 'gull_nest', 'west'), (-70, GALLERY_LOW, 45, 'sea_stars', 'north'),
                          (-20, RYNEK, 33, 'rope_coil', 'west'), (-21, RYNEK, 36, 'umbrella', 'south'), (-18, RYNEK, 39, 'message_bottles', 'west'), (-21, RYNEK, 41, 'candle_cluster', 'south'), (-18, RYNEK, 42, 'candle_cluster', 'south'), (-18, RYNEK, 34, 'gull_nest', 'west')):
        if w.get(x, y, z) == 'minecraft:air' and w.solid(x, y - 1, z, x, y - 1, z).all():
            w.set(x, y, z, pr(n, f))
    water_gate(w)
    lane_cover(w)
    gangway(w)
    kantor(w), bath_house(w), mussel_house(w), leaning_house(w), glassworks(w), cut_house(w), boat_house(w), inn(w), rowing_club(w)
    cellars(w)
    for box, q in (((-99, 78, 57, -87, 94, 73), 1), ((-86, 83, 57, -73, 91, 73), 2), ((-68, 84, 53, -57, 95, 73), 3), ((-34, 82, 56, -23, 92, 73), 4), ((-24, 80, 56, -8, 90, 61), 5)):
        roof_patch(w, box, .10, q)
    for x, y0 in ((-65, 88), (-60, 88)):                                     # dormers on the big slope over the lane
        w.fill(x, y0 - 2, 55, x + 1, y0, 58, nk('plaster_rose')), w.fill(x, y0 - 1, 55, x + 1, y0, 55, LENS)
        w.gable(x, 55, x + 1, 58, y0 + 1, TEAL, 'z', over=1)
    wreck(w)
    for x, z in ((-20, 60), (-12, 65), (-20, 65), (-12, 60), (-54, 60), (-54, 65), (-47, 65), (-80, 65), (-94, 60), (-94, 65), (-88, 61), (-86, 65)):
        w.fill(x, 64, z, x, 65, z, 'iron_chain', where='air')
        w.prop(x, 63, z, 'lantern', hanging='true')
    arcades(w), galleries(w), cafe(w), washing(w), lamps(w), back_windows(w), balconies(w)
    foot_pass(w, (-99, 58, 30, -1, 96, 73))
    lane_floor(w)


# ===================================================================================================== decorate ===
def lay(w, spots, y=58):
    """Loose things without collision on the floor, only where there is air over something solid."""
    for x, z, n, f in spots:
        if w.get(x, y, z) == 'minecraft:air' and w.solid(x, y - 1, z, x, y - 1, z).all() and 'barrier' not in w.get(x, y - 1, z):
            w.set(x, y, z, pr(n, f))


def decorate(w, rng):
    """West bank keeps house: flowers, nets in order, everybody at their window. East bank let the sea move in: weeds,
    shells, urchins, starfish at the bar."""
    poster(w, 90, 70, 30, BONES)
    way_marks(w, ((-95, KANAL - 1, 33), (-71, KANAL - 1, 33)))
    F = ['north', 'south', 'west', 'east']
    solid = w.solid(-99, 58, 31, 98, 58, 66)[0]
    under = w.solid(-99, 57, 31, 98, 57, 66)[0]
    wall = distance_transform_edt(~solid)
    X, Z = np.arange(-99, 99) + .5, (np.arange(31, 67) + .5)[:, None]
    d, _, _ = w.path_field([(x, z, 0) for x, z in TRACK_K if x > -101], -np.abs(X), Z)
    west = (['shells_scatter', 'tide_puddle', 'rope_coil', 'sea_grass', 'kelp_tuft', 'barnacle_patch', 'mussel_clump', 'umbrella'], [3, 5, 1.4, 1, 1, 2, 2, .5])
    east = (['sea_stars', 'tide_puddle', 'kelp_tuft', 'sea_grass', 'sea_urchins', 'anemone', 'mussel_clump', 'shells_scatter', 'coral_antler', 'coral_fan'], [2.4, 4, 3, 4, 1.4, 1.2, 2, 2, .8, .7])
    clump = noise.fbm(X, 0, Z, 5, 2, 95)
    for iz, ix in zip(*np.nonzero(~solid & under & (d > 2.6))):
        x, z = ix - 99, iz + 31
        near = wall[iz, ix] < 1.6
        if rng.random() < (.30 if near else .022) * (clump[iz, ix] > (.50 if near else .45)):
            names, p = west if x < 0 else east
            n = rng.choice(names, p=np.array(p) / sum(p))
            if not near and n not in ('tide_puddle', 'shells_scatter', 'sea_stars', 'barnacle_patch'):
                n = 'tide_puddle'                                          # nothing tall in the open: it would read as cover
            lay(w, [(x, z, n, F[rng.integers(4)])])
    # small stories, each on one side only
    lay(w, [(-21, 47, 'candle_cluster', 'south'), (-18, 47, 'candle_cluster', 'south'), (-58, 43, 'message_bottles', 'south'), (-64, 43, 'glass_shards', 'west'), (-83, 59, 'umbrella', 'north'), (-9, 55, 'glass_shards', 'west'),
            (20, 47, 'umbrella', 'south'), (18, 47, 'message_bottles', 'south'), (59, 41, 'driftwood', 'north'), (61, 44, 'candle_cluster', 'south'), (82, 59, 'gull_nest', 'north'), (8, 55, 'driftwood', 'east'), (33, 40, 'gull_nest', 'north')])
    for x, y, z, f, n in ((-17, 70, 57, 'north', 'life_ring'), (-26, 66, 57, 'north', 'deck_barometer'), (-64, 71, 56, 'north', 'hymn_board'), (-73, 60, 46, 'west', 'life_ring'), (-68, 60, 52, 'east', 'porthole'),
                          (16, 70, 57, 'north', 'starfish_wall'), (25, 66, 57, 'north', 'starfish_wall'), (62, 71, 56, 'north', 'starfish_wall'), (53, 60, 40, 'east', 'starfish_wall'), (12, 60, 30, 'south', 'starfish_wall'), (30, 60, 30, 'south', 'starfish_wall')):
        on_wall(w, x, y, z, f, n) if w.solid(x, y, z, x, y, z).all() else None
    # the east walls are greener: brick gives way to moss and shells, never the other way round
    for y0, y1, c in ((58, 60, .30), (61, 64, .14)):
        w.recolor((1, y0, 24, 98, y1, 57), {BRICK: MOSS, SALT: nk('salt_brick_mossy')}, c, scale=4, seed=96)
    w.recolor((1, 58, 24, 98, 62, 57), {SALT: nk('salt_brick_shells')}, .16, scale=3, seed=97)
    # west: paint is fresher; east: plaster lets go
    for c in ('ivory', 'teal', 'rose'):
        w.recolor((1, 66, 53, 98, 90, 72), {nk('plaster_' + c): nk(f'plaster_{c}_peeled')}, .28, scale=4, seed=98)
    # beards of weed under beams, gangway and hull
    w.hang((1, 62, 24, 98, 84, 57), 'pale_hanging_moss[tip=false]', .035, (1, 3), 4, 99, tip='pale_hanging_moss[tip=true]')
    w.hang((-13, 66, 24, -1, 75, 72), 'pale_hanging_moss[tip=false]', .03, (1, 3), 4, 100, tip='pale_hanging_moss[tip=true]')
