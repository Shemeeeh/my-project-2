"""North lane: the breakwater. High, open, long sight lines; the shelf below is the flank."""
from nkmap import Fam, noise
from nkmap.layout import *
from nkmap.palette import P

NAME = 'falochron'
BOUNDS = [(-99, 58, -77, -1, 111, -30), (-99, 33, -77, -1, 57, -62)]
ORDER = 30
BIOME = 'falochron'


def parapet(w, x0, x1, z, y, gaps=(), axis='x', cornice=True):
    """1.5 high: hides a crouch, not jumpable. Stands outside the walkway on its own cornice."""
    m = P['falo.trim']
    for a in range(x0, x1 + 1):
        x, zz = (a, z) if axis == 'x' else (z, a)
        if cornice:
            w.fill(x, y - 3, zz, x, y - 1, zz, P['falo.body'], where='air')
        if any(g0 <= a <= g1 for g0, g1 in gaps):
            continue
        w.set(x, y, zz, m.block)
        w.set(x, y + 1, zz, m.slab)


def crates(w, x0, z0, x1, z1, y, h):
    """Cover: whole blocks, h may end in .5. Only 1.5 or 3 and more."""
    f = int(h)
    w.fill(x0, y, z0, x1, y + f - 1, z1, 'spruce_planks')
    if h > f:
        w.fill(x0, y + f, z0, x1, y + f, z1, 'spruce_slab')


def ruin(w, box, y, h, mat, seed, floor=None, wall_low=3, t=1):
    """Roofless walls with a broken top edge that never drops into the 0.5..1.0 dead zone."""
    x0, x1, z0, z1 = box
    w.clear(x0, y, z0, x1, y + h + 2, z1)
    w.put((x0, y, z0, x1, y + h, z1), lambda X, Y, Z: ((X < x0 + t) | (X > x1 - t) | (Z < z0 + t) | (Z > z1 - t)) &
          (Y - y < wall_low + (h - wall_low) * noise.fbm(X, 0, Z, 5, 2, seed) * 1.25), mat)
    if floor:
        w.fill(x0, y - 1, z0, x1, y - 1, z1, floor)


def build(w, rng):
    floor, body, trim, metal, wood = P['falo.floor'], P['falo.body'], P['falo.trim'], P['falo.metal'], P['falo.wood']
    # -- lane surface ------------------------------------------------------------------------------------------
    w.fill(-99, FALO - 1, FZ0, -1, FALO - 1, FZ1, floor.block)
    w.fill(-99, FALO - 1, -52, -1, FALO - 1, -52, trim.block)
    w.fill(-99, FALO - 1, -37, -1, FALO - 1, -37, trim.block)
    w.fill(-99, SHELF - 1, SZ0, -1, SHELF - 1, SZ1, P['shelf.floor'].block)

    # -- bastions: the lane bulges around its two sight blockers -------------------------------------------------
    x0, x1, z0, z1 = F_BASTION_S
    w.fill(x0, 74, z0, x1, 74, z1, body)
    w.fill(x0, 75, z0, x1, 75, z1, floor.block)
    for x in (x0 + 1, x0 + 12, x1):                 # piers down to the market, 7+ wide openings between them
        w.fill(x - 1, RYNEK, -31, x, 73, -30, body)
        w.fill(x - 1, RYNEK, -36, x, 73, -36, body)
        w.fill(x - 1, 72, -36, x, 73, -30, body)
    parapet(w, x0, x1, z1, FALO, gaps=[(-31, -28)], cornice=False)
    for x in (x0, x1):
        parapet(w, -36, z1, x, FALO, axis='z', cornice=False)
    x0, x1, z0, z1 = F_BASTION_N
    w.fill(x0, 74, z0, x1, 74, z1, body)
    w.fill(x0, 75, z0, x1, 75, z1, floor.block)
    for x in (x0 + 1, x0 + 7, x1 - 6, x1):             # piers on the seaward side of the shelf
        w.fill(x - 1, SHELF, -62, x, 73, -61, body)
        w.fill(x - 1, 73, -62, x, 73, -53, body)
    parapet(w, x0, x1, z0, FALO, gaps=[(-65, -63)], cornice=False)
    for x in (x0, x1):
        parapet(w, z0, -53, x, FALO, axis='z', cornice=False)

    # -- parapets with gaps to drop through ----------------------------------------------------------------------
    b0, b1 = F_BASTION_S[0], F_BASTION_S[1]
    parapet(w, -99, b0 - 1, -36, FALO, gaps=[(-54, -51), (-47, -44), (-76, -73), (PASSAGE_N[0] - 0, PASSAGE_N[1])])
    parapet(w, b1 + 1, -8, -36, FALO, gaps=[(-11, -9)])
    n0, n1 = F_BASTION_N[0], F_BASTION_N[1]
    head1, head2 = SHELF_RAMP_1[1], SHELF_RAMP_2[1]
    parapet(w, -99, n0 - 1, -53, FALO, gaps=[(head2 - 5, head2 - 1), (-79, -77)])
    parapet(w, n1 + 1, -1, -53, FALO, gaps=[(-46, -44), (head1 - 5, head1 - 1), (-9, -7)])

    # -- ramps between shelf and lane ------------------------------------------------------------------------------
    for foot, head in (SHELF_RAMP_1, SHELF_RAMP_2):
        w.ramp([(foot, -55, SHELF), (head, -55, FALO)], 4, floor, base=SHELF, clear=7)
        w.fill(head - 5, SHELF, -57, head - 1, FALO - 2, -53, body)
        w.fill(head - 5, FALO - 1, -57, head - 1, FALO - 1, -53, floor.block)
        w.clear(head - 5, FALO, -57, head - 1, FALO + 6, -53)
        parapet(w, head - 5, head - 1, -57, FALO, cornice=False)

    # -- cover on the lane ------------------------------------------------------------------------------------------
    ruin(w, F_HOUSE, FALO, 8, body, 71)                                         # tide-gauge house, open inside
    w.clear(F_HOUSE[1], FALO, -50, F_HOUSE[1], FALO + 4, -48)
    w.clear(F_HOUSE[0], FALO, -46, F_HOUSE[0], FALO + 4, -44)
    for x in (-31, -28):                                                        # south windows, sill 1.5
        w.set(x, FALO + 1, F_HOUSE[3], 'smooth_sandstone_slab')
        w.set(x + 1, FALO + 1, F_HOUSE[3], 'smooth_sandstone_slab')
        w.clear(x, FALO + 2, F_HOUSE[3], x + 1, FALO + 3, F_HOUSE[3])
    ruin(w, F_SHED, FALO, 7, wood.block, 72)                                    # boat shed
    w.clear(-60, FALO, -41, -60, FALO + 4, -39)
    w.clear(-68, FALO, -45, -68, FALO + 4, -43)
    w.fill(-65, FALO, -42, -63, FALO + 2, -41, 'spruce_planks')                 # a hull on trestles breaks the view through
    x0, x1, z0, z1 = F_WINCH
    w.fill(x0, FALO, z0, x1, FALO + 4, z1, body)
    w.fill(x0 + 1, FALO + 5, z0 + 1, x1 - 1, FALO + 6, z1 - 1, metal.block)
    x0, x1, z0, z1 = F_NETS
    w.fill(x0, FALO, z0, x1, FALO + 2, z1, wood.block)
    crates(w, -18, -50, -17, -49, FALO, 1.5)                                    # peek cover, sparse on purpose
    crates(w, -5, -51, -3, -50, FALO, 1.5)
    crates(w, -47, -39, -45, -38, FALO, 1.5)
    crates(w, -56, -42, -55, -41, FALO, 1.5)
    crates(w, -42, -51, -41, -50, FALO, 3)
    crates(w, -73, -40, -72, -39, FALO, 1.5)
    crates(w, -91, -51, -89, -50, FALO, 3)
    # Kantor at the big lamp
    w.fill(-91, FALO, -38, -86, FALO + 3, -37, wood.block)
    w.clear(-90, FALO, -38, -87, FALO + 2, -38)
    w.fill(-92, FALO + 4, -40, -85, FALO + 4, -37, metal.slab)

    # -- shelf: long, but cut by buttresses and rocks ---------------------------------------------------------------
    rock = P['rock.wet']
    w.fill(-99, 46, -63, -1, SHELF - 1, -63, rock)
    w.put((-99, SHELF, -63, -1, SHELF + 5, -63), lambda X, Y, Z: Y - SHELF < 2 + 3.4 * (noise.fbm(X, 0, 0, 4, 2, 73) > .55), rock)
    w.put((-99, 34, -72, -1, SHELF + 1, -64), lambda X, Y, Z: Y < SHELF + 3 - (-63.5 - Z) * (3.2 + 2.4 * noise.fbm(X, 0, Z, 7, 2, 74)) + 2, rock, 'air')
    for x0, x1, z0, z1, h in ((-9, -6, -62, -58, 4), (-26, -23, -62, -60, 3), (-45, -43, -57, -53, 6), (-41, -38, -62, -59, 4), (-83, -80, -62, -60, 4)):
        w.fill(x0, SHELF, z0, x1, SHELF + h - 1, z1, rock)
        w.rubble((x0 + x1 + 1) / 2, (z0 + z1 + 1) / 2, SHELF + h, 2.2, 2, rock, seed=x0)
    crates(w, -14, -59, -13, -58, SHELF, 1.5)
    crates(w, -90, -62, -89, -61, SHELF, 1.5)

    # -- under the lane: shelf -> market tunnel ---------------------------------------------------------------------
    t0, t1 = SHELF_TUNNEL
    w.tunnel(t0, -53, t1, -36, RYNEK, 5, 'z', 'round', 2.5, band=trim.block, thick=1, where='solid')
    w.fill(t0, RYNEK, -53, t1, SHELF + 5, -52, 'air')
    c = (t0 + t1 + 1) / 2
    w.ramp([(c, -53, SHELF), (c, -40, RYNEK), (c, -35, RYNEK)], 5, P['shelf.floor'], base=RYNEK - 1, clear=5)
    w.prop(t0, SHELF + 3, -47, 'lantern', hanging='true')
    # south face of the breakwater: pilasters every 12 blocks, seen from the market
    for x in range(-94, -7, 12):
        if not (t0 - 3 <= x <= t1 + 3) and not (F_BASTION_S[0] - 1 <= x <= F_BASTION_S[1] + 1):
            w.fill(x, RYNEK, -35, x + 1, 72, -35, body)
