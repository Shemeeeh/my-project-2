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
GLOW = Mix({LENS: 5, 'ochre_froglight[axis=y]': 1}, 1, 3)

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
        w.set(x + dx * k, y, z + dz * k, f'{BEAM}[axis={"x" if dx else "z"}]')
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


def grille(w, plane, a0, a1, y0, y1, face, out, depth=4, bars=nk('verdigris_grate'), ring=SALT, lamp=LENS, wall=BRICK, arch=True, key=None):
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


def glow_window(w, x0, x1, y0, y1, z, out=-1, frame=SALT, deep=1, sill=True, pane='glass_pane', bars=True, glow=GLOW, head=None):
    """Lit window: reveal `deep` blocks into the wall, pane, lamp glass behind it. out = direction of the street in z."""
    zi = z - out * deep
    w.fill(x0 - 1, y0 - 1, z, x1 + 1, y1 + 1, z, frame) if frame else None
    w.fill(x0, y0, min(z, zi), x1, y1, max(z, zi), 'air')
    w.fill(x0, y0, zi, x1, y1, zi, pane)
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
    for y in (y0, y1):
        for z in (z0, z1):
            w.fill(x0, y, z, x1, y, z, edge + '[axis=x]')
        for x in (x0, x1):
            w.fill(x, y, z0 + 1, x, y, z1 - 1, edge + '[axis=z]') if z1 - z0 > 1 else None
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
            w.set(hx1 - 9, GALLERY_HIGH, z, FENCE if z % 4 else BEAM)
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
    w.fill(-86, 71, 57, -75, 72, 57, nk('mosaic_currents'))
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
    w.fill(cx - 1, 97, cz - 1, cx, 98, cz, 'waxed_oxidized_lightning_rod')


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
        w.set(x, 81, 56, SALTF.slab)
        w.fill(x, 80, 57, x, 82, 57, BRICK), w.fill(x, 83, 57, x, 84, 57, 'green_stained_glass' if x % 2 else 'light_blue_stained_glass'), w.set(x, 85, 57, 'glass_pane')
    w.fill(-57, 80, 57, -42, 80, 72, SALT), cornice(w, -57, -42, 80, 56)
    for x in (-55, -50, -45):                                                # tall arched windows full of furnace light
        w.fill(x - 1, 73, 57, x + 2, 79, 57, SALT)
        w.fill(x, 74, 57, x + 1, 78, 57, 'air')
        w.fill(x, 74, 58, x + 1, 78, 58, nk('stained_glass_wave'))
        w.fill(x, 74, 59, x + 1, 78, 59, GLOW)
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


def water_gate(w):
    """Tower of the city wall and the high arch that carries the raised portcullis."""
    x0, x1, z0, z1 = B5
    wall = wetbrick(33)
    w.fill(x0, KANAL, z0 - 1, x1, 88, z1, wall)
    w.put((x0 + 1, 74, z1 + 1, x1 - 1, 90, 57), lambda X, Y, Z: (Y >= 74 + np.sqrt(np.maximum(0, 1 - ((Z - 47) / 10.5) ** 2)) * 8) & (Y <= 86), BRICK)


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


def barge(w, x0, x1, z0, z1, y0, y1, side, strake=True):
    """Flat-bottomed canal barge inside its old box: raked bow at z0, chine, planking, ribs, rubbing strake 4 above the floor."""
    cx, hb = (x0 + x1 + 1) / 2, (x1 - x0 + 1) / 2
    w.clear(x0, y0, z0, x1, y1, z0 + 2)
    w.fill(x0, y0, z0 + 3, x1, y1, z1, side.block)

    def bow(X, Y, Z):
        t = np.clip((z0 + 2.6 - Z) / 2.6, 0, 1)
        return (np.abs(X - cx) <= hb * np.sqrt(np.maximum(0, 1 - .42 * t ** 2)) - .5 * (Y < y0 + .5)) & (Z >= z0 + np.maximum(0, y1 - .6 - Y) * .62)
    sculpt(w, (x0, y0, z0, x1, y1, z0 + 2), bow, side)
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
    put = grille(w, 'x', 33, 35, g + 1, g + 3, x0, -1, 2, bars=nk('bronze_grate'))
    put(34, g + 1, 2, 'cask_herring' and 'barrel'), put(33, g + 1, 2, 'lobster_pot'), put(35, g + 1, 1, 'rope_coil')
    put = grille(w, 'x', 33, 35, g + 1, g + 3, x1, 1, 2, bars=nk('bronze_grate'))
    put(34, g + 1, 2, 'suitcases'), put(33, g + 1, 2, 'clock_no_hands'), put(35, g + 1, 1, 'crate_cat')
    for x, f in ((x0, 'west'), (x1, 'east')):
        for z in (32, 41):
            wall_lamp(w, x, RYNEK - 1, z + 1, f, 1, 1)
        on_wall(w, x, g + 3, 43, f, 'life_ring'), on_wall(w, x, g + 1, 40, f, 'starfish_wall')
    # -- cafe "Pod Woda" on its barge, deck at gallery level. It opens every day at high tide
    x0, x1, z0, z1 = B2
    barge(w, x0, x1, z0, z1, g, GALLERY_LOW - 1, HULLF)
    w.fill(x0, GALLERY_LOW - 1, z0, x1, GALLERY_LOW - 1, z1, PLANK)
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
        t = np.clip((Z - (z1 - 4.5)) / 5.6, 0, 1)
        b = 2.02 * np.sqrt(1 - t ** 2.2)
        v = np.clip((Y - g) / 4.6, 0, 1)
        return (np.abs(X - cx) <= b * np.maximum(0, 1 - v ** 3.2) ** .5) & (Y < g + 4.5 - .9 * t)
    sculpt(w, (x0, g, z0, x1, g + 4, z1), turned, [HULLF, TRIMF, TARF], lambda X, Y, Z: np.where(Y == g, 1, np.where((Z % 5 == 0), 2, 0)))
    w.fill(cx - 1, g + 4, z0 + 1, cx, g + 4, z1 - 2, f'{TARF.slab}')
    for z in (35, 36, 40):                                                   # lit windows cut into the planks
        w.set(x0, g + 1, z, LENS), w.set(x1, g + 1, z, LENS)
    w.fill(cx, g + 4, 33, cx, g + 7, 33, 'waxed_weathered_copper_bars' if 'minecraft:waxed_weathered_copper_bars' in db.vanilla else 'iron_bars')
    w.set(cx, g + 4, 33, VERD), w.set(cx, g + 5, 33, SALTF.wall), w.set(cx, g + 6, 33, SALTF.wall), w.set(cx, g + 7, 33, 'flower_pot')
    w.set(cx - 1, g + 4, 38, pr('gull_nest', 'west'))
    # -- mussel barge
    x0, x1, z0, z1 = B4
    barge(w, x0, x1, z0, z1, g, GALLERY_LOW - 1, TARF)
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
    w.fill(-1, g + 1, 44, -1, g + 1, 44, nk('cask_herring')), w.set(-1, g, 44, nk('cask_salt'))
    w.fill(-4, g, 47, -4, g + 2, 48, CASK + '[axis=x]'), w.fill(-4, g + 2, 48, -4, g + 2, 48, BALE)
    crate(w, -4, g, 49, -2, g + 2, 51, face=HULL, edge=RIB)
    w.set(-4, g + 1, 50, nk('bronze_grate')), w.set(-3, g + 1, 50, LENS)
    w.fill(-4, g, 52, -4, g + 2, 53, BALE), w.fill(-4, g, 53, -4, g, 53, nk('rope_block'))
    goods(w, -4, g, 54, -2, g + 2, 56, 'west', 'figurehead', edge=RIB, panel=TAR)
    w.fill(-1, g, 54, -1, g + 2, 56, TAR)
    # second and third tier
    w.clear(-3, g + 3, 45, -1, g + 6, 53)
    crate(w, -3, g + 3, 45, -1, g + 4, 47, face=PLANK, edge=RIB)
    w.fill(-3, g + 3, 48, -1, g + 3, 49, CASK + '[axis=x]'), w.fill(-2, g + 4, 48, -1, g + 4, 49, CASK + '[axis=x]')
    w.fill(-3, g + 4, 48, -3, g + 4, 49, BALE)
    crate(w, -3, g + 3, 50, -1, g + 4, 53, face=HULL, edge=BEAM)
    w.fill(-2, g + 5, 47, -1, g + 6, 49, BALE), w.fill(-1, g + 5, 50, -1, g + 6, 51, CASK + '[axis=z]'), w.fill(-2, g + 5, 50, -2, g + 6, 51, PLANK)
    w.set(-2, g + 6, 50, BEAM), w.set(-2, g + 5, 50, BEAM)
    # on top
    for x, y, z, n, f in ((-1, g + 7, 49, 'ship_lantern', 'north'), (-2, g + 7, 47, 'crate_oranges', 'west'), (-3, g + 5, 46, 'gull_post', 'west'), (-3, g + 5, 52, 'mooring_lamp', 'west'),
                          (-4, g + 3, 55, 'barrel', 'west'), (-4, g + 3, 45, 'crate_bells', 'west'), (-4, g + 3, 50, 'rope_coil', 'west'), (-2, g + 5, 46, 'cannonballs', 'north')):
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
    sculpt(w, (x0, g, z0, x1, g + 7, z1), hull, [HULLF, TRIMF, RIBF], lambda X, Y, Z: np.where(Z == z1, 1, np.where(X == math.floor(cx), 2, 0)))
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


# =================================================================================================== the wreck ===
def wreck(w):
    """Galleon hanging across the canal, keel at y 74 (16 above the floor); its bow is stuck in the halted wave."""
    def hw(Z):
        Z = Z + 0.5
        return np.where(Z < 42, 5.6 + 1.6 * np.clip((Z - 33) / 9, 0, 1), np.where(Z < 63, 7.2, 7.2 * (1 - np.clip((Z - 63) / 20, 0, 1) ** 2)))
    prof = {74: .62, 75: .82, 76: .93, 77: .98}
    k = lambda Y: np.select([Y == a for a in prof], list(prof.values()), 1.0)
    ax = lambda X: -(X + 0.5)
    keel = lambda Z: 74 + np.ceil(np.clip(42 - Z, 0, 8) / 2)               # the stern rises, so the crab fits under it
    hull = lambda X, Y, Z: (ax(X) <= hw(Z) * k(Y - keel(Z) + 74)) & (Y >= keel(Z))
    w.put((-9, 74, 33, -1, 84, 84), hull, HULL)
    w.put((-9, 76, 39, -1, 84, 82), lambda X, Y, Z: ax(X) <= hw(Z) * k(Y) - 1.0, 'air')
    w.put((-9, 75, 40, -1, 75, 82), lambda X, Y, Z: ax(X) <= hw(Z) * k(Y) - 0.6, PLANK)
    # upper deck fore and aft, open waist between them
    for z0, z1 in ((34, 41), (58, 72)):
        w.put((-9, 82, z0, -1, 82, z1), lambda X, Y, Z: ax(X) <= hw(Z) - 1, PLANK)
    for z in (46, 54):
        w.put((-9, 82, z, -1, 82, z), lambda X, Y, Z: ax(X) <= hw(Z) - 1, BX)
    # stern castle
    w.fill(-6, 83, 33, -1, 89, 33, HULL), w.fill(-6, 83, 33, -6, 88, 40, HULL)
    w.fill(-5, 89, 33, -1, 89, 40, HULL), w.fill(-5, 84, 40, -3, 88, 40, HULL)
    # masts
    w.cylinder(0, 50, 82, 103, 1.2, BEAM)
    w.fill(-9, 96, 50, -1, 96, 50, BX)
    w.curve([(0, 82, 66), (0, 94, 69), (0, 108, 74)], BEAM, 1.0, .6)
    w.curve([(0, 82, 76), (0, 87, 82), (0, 91, 90)], BEAM, 1.0, .5)
    # breaches: where the gangway and the house stair come in, and the hole above the lane
    w.clear(-9, 76, 40, -5, 81, 44)
    w.fill(-8, 75, 40, -6, 75, 44, PLANK)
    w.clear(-9, 76, 63, -5, 81, 67)
    w.fill(-8, 75, 63, -6, 75, 67, PLANK)
    w.clear(-3, 74, 48, -1, 75, 52)
    w.fill(-9, 76, 69, -1, 81, 69, HULL, where='air')                     # bulkhead: the bow is full of water
    # ribs give the inside a rhythm; they stop above head height
    for z in range(47, 62, 7):
        w.put((-9, 80, z, -1, 81, z), lambda X, Y, Z: (ax(X) <= hw(Z) - 1) & (ax(X) >= hw(Z) - 2.2 - (Y - 80)), RIB)


# ======================================================================================================== build ===
def build(w, rng):
    shell_houses(w)
    paint_houses(w)
    north_bank(w)
    lane_walls(w)
    water_gate(w)
    lane_cover(w)
    gangway(w)
    kantor(w), bath_house(w), mussel_house(w), leaning_house(w), glassworks(w), cut_house(w), boat_house(w), inn(w), rowing_club(w)
    wreck(w)
    # Kantor at the big crane: ground arcade of H5
    w.fill(-93, 58, 66, -87, 62, 67, PLANK)
    w.clear(-92, 58, 66, -88, 60, 66)
    for x, z in ((-20, 60), (-12, 65), (-20, 65), (-12, 60), (-54, 60), (-54, 65), (-47, 65), (-80, 65), (-94, 60), (-94, 65), (-88, 61), (-86, 65)):
        w.fill(x, 64, z, x, 65, z, 'iron_chain', where='air')
        w.prop(x, 63, z, 'lantern', hanging='true')
    for x in range(-96, -9, 6):
        if w.get(x, 71, 62) == 'minecraft:air' and w.get(x, 72, 62) != 'minecraft:air':
            hanging_lamp(w, x, 72, 62, 1)
    foot_pass(w, (-99, 58, 30, -1, 96, 73))
    lane_floor(w)
