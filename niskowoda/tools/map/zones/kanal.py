"""South lane: the canal. Low, narrow, warm. An S between hulls and piers, galleries at +5 and +9, a wreck overhead."""
import math
import numpy as np
from nkmap import noise, Fam
from nkmap.layout import *
from nkmap.palette import P
from zones.falochron import crates

NAME = 'kanal'
BOUNDS = [(-99, 57, 17, -1, 111, 73), (-10, 72, 60, -1, 111, 85)]
ORDER = 50
BIOME = 'kanal'


def rail(w, pts, y, mat, gaps=()):
    """1.5 high balustrade along x at fixed z, or along z at fixed x: pts = (x0, z0, x1, z1)."""
    x0, z0, x1, z1 = pts
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            a = x if z0 == z1 else z
            if any(g0 <= a <= g1 for g0, g1 in gaps):
                continue
            w.set(x, y, z, mat.block)
            w.set(x, y + 1, z, mat.slab)


def houses(w):
    m, wood, roof, fl = P['kanal.house'], P['kanal.wood'], P['kanal.roof'], P['kanal.floor']
    g = KANAL
    w.fill(-99, g, 57, -1, 73, 72, m.block)
    for name, x0, x1, gal in HOUSES:
        tall = gal == GALLERY_HIGH
        w.clear(x0, gal, 58, x1, 80, 67)                                  # gallery room, open upwards
        w.clear(x0, 74, 57, x1, 80, 72)
        if tall:
            w.clear(x0, g, 58, x1, gal - 2, 67)                           # ground arcade, 8 high
            w.fill(x0, g - 1, 58, x1, g - 1, 67, fl.block)
        w.fill(x0, gal - 1, 55, x1, gal - 1, 67, wood.block)              # floor and balcony
        w.fill(x0, gal - 2, 56, x1, gal - 2, 56, 'dark_oak_log[axis=x]')
        w.fill(x0, g, 57, x0, 73, 67, m.block)                            # party wall at the west end
        for x in range(x0 + 1, x1 + 1):                                   # front wall
            k = (x - x0 - 1) % 6
            if tall and k != 5 and x < x1:
                w.fill(x, g, 57, x, g + 4 + (0 < k < 4), 57, 'air')
            if k in (1, 2, 3):                                            # windows and balcony doors alternate
                door = ((x - x0 - 1) // 6) % 2 == 0
                w.clear(x, gal, 57, x, gal + 3 + (k == 2), 57)
                if not door:
                    w.set(x, gal, 57, m.block), w.set(x, gal + 1, 57, m.slab)
    # H0 under the bow: a closed boathouse
    w.fill(-7, 58, 57, -1, 73, 72, m.block)
    w.fill(-4, 58, 57, -1, 63, 57, wood.block)
    w.fill(-8, 58, 57, -8, 73, 67, m.block)

    # stairs: ground of a tall house -> low gallery next door, back strip: ramps low <-> high
    back = (63, 67)
    def up(xa, fa, xb, fb, z0, z1, base):
        w.ramp([(xa, (z0 + z1 + 1) / 2, fa), (xb, (z0 + z1 + 1) / 2, fb)], z1 - z0 + 1, wood, base=base, clear=6)
    for hx0, hx1, nx in ((-57, -42, -41), (-99, -75, -74)):               # H3 -> H2, H5 -> H4
        w.clear(hx1 - 8, 66, 58, hx1, 66, 62)
        up(hx1 - 9, KANAL, hx1 + 1, GALLERY_LOW, 58, 62, KANAL)
        w.fill(nx, GALLERY_LOW - 1, 58, nx, GALLERY_LOW - 1, 62, wood.block)
        w.clear(nx, GALLERY_LOW, 58, nx, GALLERY_LOW + 5, 62)
        rail(w, (hx1 - 8, 63, hx1, 63), GALLERY_HIGH, wood)
        for z in range(58, 63):
            w.set(hx1 - 9, GALLERY_HIGH, z, wood.block), w.set(hx1 - 9, GALLERY_HIGH + 1, z, wood.slab)
        w.clear(hx1 - 8, 65, 55, hx1, 68, 56)                             # no balcony in front of the stair well
        w.clear(hx1 - 7, GALLERY_HIGH - 2, 57, hx1 - 1, GALLERY_HIGH + 3, 57)
    for (x0, x1) in ((-41, -24), (-74, -58)):                             # inside H2 and H4
        mid = (x0 + x1 + 1) // 2
        up(mid, GALLERY_LOW, x0 + 1, GALLERY_HIGH, *back, GALLERY_LOW)
        up(mid, GALLERY_LOW, x1 + 1, GALLERY_HIGH, *back, GALLERY_LOW)
        for xw in (x0, x1 + 1):
            w.fill(xw, GALLERY_LOW, back[0], xw, GALLERY_HIGH - 1, back[1], wood.block)
            w.clear(xw, GALLERY_HIGH, back[0], xw, GALLERY_HIGH + 5, back[1])
    # H1: stair up to the wreck
    w.stairs(-17, GALLERY_HIGH, 63, 'east', 5, 9, wood, base=GALLERY_HIGH, clear=7)
    w.fill(-8, 74, 63, -8, 75, 67, wood.block)
    w.clear(-8, 76, 63, -8, 83, 67)
    w.fill(-23, 58, 57, -23, 73, 57, m.block)

    # balcony rails with gaps to jump down (never above the middle of the lane)
    for name, x0, x1, gal in HOUSES:
        gaps = [(x0 + 3, x0 + 5)]
        if name == 'H2':
            gaps.append((-39, -36))          # the barge continues the balcony
        if name == 'H4':
            gaps = [(-71, -70), (-62, -60)]
        if name in ('H3', 'H5'):
            gaps.append((x1 - 8, x1))
        rail(w, (x0, 55, x1, 55), gal, wood, gaps)
    # roofs: gables to the lane, two of them collapsed
    for x0, x1, frm in ((-57, -42, 57), (-74, -58, 57), (-99, -87, 57)):
        w.gable(x0 + 1, 57, x1, 68, 74, roof, 'x', over=0, gable_wall=m.block)
    # back stop for climbers, and nobody walks along the wall tops from the wreck
    w.fill(-23, 74, 57, -9, 77, 57, 'barrier'), w.fill(-23, 74, 58, -23, 77, 67, 'barrier'), w.fill(-99, 74, 57, -99, 111, 67, 'barrier')
    w.fill(-99, 74, 68, -8, 111, 68, 'barrier')


def wreck(w):
    """Galleon hanging across the canal, keel at y 74 (16 above the floor); its bow is stuck in the halted wave."""
    hull, deck = P['kanal.wood'], Fam('spruce_planks')
    def hw(Z):
        Z = Z + 0.5
        return np.where(Z < 42, 5.6 + 1.6 * np.clip((Z - 33) / 9, 0, 1), np.where(Z < 63, 7.2, 7.2 * (1 - np.clip((Z - 63) / 20, 0, 1) ** 2)))
    prof = {74: .62, 75: .82, 76: .93, 77: .98}
    k = lambda Y: np.select([Y == a for a in prof], list(prof.values()), 1.0)
    ax = lambda X: -(X + 0.5)
    keel = lambda Z: 74 + np.ceil(np.clip(42 - Z, 0, 8) / 2)               # the stern rises, so the crab fits under it
    w.put((-9, 74, 33, -1, 84, 84), lambda X, Y, Z: (ax(X) <= hw(Z) * k(Y - keel(Z) + 74)) & (Y >= keel(Z)), hull.block)
    w.put((-9, 76, 39, -1, 84, 82), lambda X, Y, Z: ax(X) <= hw(Z) * k(Y) - 1.0, 'air')
    w.put((-9, 75, 40, -1, 75, 82), lambda X, Y, Z: ax(X) <= hw(Z) * k(Y) - 0.6, deck.block)
    # upper deck fore and aft, open waist between them
    for z0, z1 in ((34, 41), (58, 72)):
        w.put((-9, 82, z0, -1, 82, z1), lambda X, Y, Z: ax(X) <= hw(Z) - 1, deck.block)
    for z in (46, 54):
        w.put((-9, 82, z, -1, 82, z), lambda X, Y, Z: ax(X) <= hw(Z) - 1, 'stripped_spruce_log[axis=x]')
    # stern castle
    w.fill(-6, 83, 33, -1, 89, 33, hull.block), w.fill(-6, 83, 33, -6, 88, 40, hull.block)
    w.fill(-5, 89, 33, -1, 89, 40, hull.block), w.fill(-5, 84, 40, -3, 88, 40, hull.block)
    for x in (-4, -2):
        w.fill(x, 78, 33, x, 79, 33, 'glass_pane'), w.fill(x, 85, 33, x, 87, 33, 'glass_pane')
    # masts
    w.cylinder(0, 50, 82, 103, 1.2, 'stripped_dark_oak_log')
    w.fill(-9, 96, 50, -1, 96, 50, 'stripped_dark_oak_log[axis=x]')
    w.curve([(0, 82, 66), (0, 94, 69), (0, 108, 74)], 'stripped_dark_oak_log', 1.0, .6)
    w.curve([(0, 82, 76), (0, 87, 82), (0, 91, 90)], 'stripped_dark_oak_log', 1.0, .5)
    # breaches: where the gangway and the house stair come in, and the hole above the lane
    w.clear(-9, 76, 40, -5, 81, 44)
    w.fill(-8, 75, 40, -6, 75, 44, deck.block)
    w.clear(-9, 76, 63, -5, 81, 67)
    w.fill(-8, 75, 63, -6, 75, 67, deck.block)
    w.clear(-3, 74, 48, -1, 75, 52)
    w.fill(-9, 76, 69, -1, 81, 69, hull.block, where='air')               # bulkhead: the bow is full of water
    # ribs give the inside a rhythm; they stop above head height
    for z in range(47, 62, 7):
        w.put((-9, 80, z, -1, 81, z), lambda X, Y, Z: (ax(X) <= hw(Z) - 1) & (ax(X) >= hw(Z) - 2.2 - (Y - 80)), hull.block)


def build(w, rng):
    fl, quay, wood = P['kanal.floor'], P['kanal.quay'], P['kanal.wood']
    g = KANAL
    w.fill(-99, g - 1, KZ0, -1, g - 1, KZ1, fl.block)
    houses(w)

    # -- quay edge: balustrade with gaps ------------------------------------------------------------------------------
    bal = P['rynek.house']
    rail(w, (-83, 30, -8, 30), RYNEK, bal, gaps=[(-79, -73), (-66, -63), (-61, -43), (-41, -35), (-32, -30), (-21, -18)])
    # -- quay stair, recessed into the market -----------------------------------------------------------------------------
    a, b = QUAY_STAIR
    w.clear(a, g, 26, -43, RYNEK - 1, 30)
    w.fill(a, g - 1, 26, -43, g - 1, 30, fl.block)
    w.ramp([(a, 28.5, RYNEK), (b, 28.5, KANAL)], 5, P['rynek.floor'], base=g - 1, clear=0)
    rail(w, (a + 2, 25, -43, 25), RYNEK, bal, gaps=[(-52, -50)])
    w.set(-42, RYNEK, 25, bal.block)
    for z in range(25, 31):
        w.set(-42, RYNEK, z, bal.block), w.set(-42, RYNEK + 1, z, bal.slab)
    # -- kelp slides ---------------------------------------------------------------------------------------------------------
    kelp = Fam('dark_prismarine')
    for a, b in SLIDES:
        w.clear(a, g, 19, b, RYNEK - 1, 30)
        w.surface(a, 19, b, 30, lambda X, Z: RYNEK - (Z - 19) / 2, kelp, base=g - 1)

    # -- walls that bend the lane ----------------------------------------------------------------------------------------------
    x0, x1, z0, z1 = B1                                                    # stone pier, walkable at market level
    w.fill(x0, g, z0, x1, RYNEK - 1, z1, quay)
    rail(w, (x0, z0, x0, z1), RYNEK, bal), rail(w, (x1, z0, x1, z1), RYNEK, bal)
    rail(w, (x0, z1, x1, z1), RYNEK, bal, gaps=[(-20, -19)])
    x0, x1, z0, z1 = B2                                                    # barge, deck at gallery level
    w.fill(x0, g, z0, x1, GALLERY_LOW - 1, z1, wood.block)
    w.fill(x0, GALLERY_LOW - 1, z0, x1, GALLERY_LOW - 1, z1, 'spruce_planks')
    rail(w, (x0, z0, x0, 54), GALLERY_LOW, wood), rail(w, (x1, z0, x1, 54), GALLERY_LOW, wood)
    rail(w, (x0, z0, x1, z0), GALLERY_LOW, wood, gaps=[(-38, -37)])
    x0, x1, z0, z1 = B3                                                    # overturned hull
    w.fill(x0, g, z0, x1, g + 2, z1, wood.block)
    w.fill(x0 + 1, g + 3, z0, x1 - 1, g + 3, z1 - 1, wood.block)
    w.fill(x0, g + 3, z0, x0, g + 3, z1 - 1, 'dark_oak_stairs[facing=east]'), w.fill(x1, g + 3, z0, x1, g + 3, z1 - 1, 'dark_oak_stairs[facing=west]')
    x0, x1, z0, z1 = B4
    w.fill(x0, g, z0, x1, GALLERY_LOW - 1, z1, wood.block)
    w.fill(x0, GALLERY_LOW - 1, z0, x1, GALLERY_LOW - 1, z1, 'spruce_planks')
    rail(w, (x0, z0, x0, 54), GALLERY_LOW, wood), rail(w, (x1, z0, x1, 54), GALLERY_LOW, wood)
    rail(w, (x0, z0, x1, z0), GALLERY_LOW, wood)
    w.clear(-71, GALLERY_LOW, z0, -70, GALLERY_LOW + 1, z0)
    x0, x1, z0, z1 = B5                                                    # tower of the city wall, carries the high arch
    w.fill(x0, g, z0 - 1, x1, 88, z1, P['masa'])
    w.tunnel(x0 + 1, z1 + 1, x1 - 1, 56, 70, 4, 'z', 'flat', b='keep')
    w.put((x0 + 1, 74, z1 + 1, x1 - 1, 90, 57), lambda X, Y, Z: (Y >= 74 + np.sqrt(np.maximum(0, 1 - ((Z - 47) / 10.5) ** 2)) * 8) & (Y <= 86), P['masa'])
    x0, x1, z0, z1 = CARGO                                                 # what fell out of the wreck
    w.fill(x0, g, z0, x1, g + 2, z1, 'spruce_planks')
    w.fill(x0 + 1, g + 3, z0 + 1, x1, g + 4, z1 - 3, 'dark_oak_planks')
    w.fill(x0 + 2, g + 5, z0 + 3, x1, g + 5, z1 - 5, 'spruce_planks')

    # -- small cover ---------------------------------------------------------------------------------------------------------------
    crates(w, -13, 53, -12, 54, g, 1.5)
    crates(w, -11, 33, -10, 34, g, 1.5)
    crates(w, -30, 33, -29, 33, g, 1.5)
    crates(w, -29, 52, -27, 53, g, 3)
    crates(w, -45, 53, -44, 54, g, 1.5)
    crates(w, -61, 33, -60, 34, g, 3)
    crates(w, -62, 52, -61, 53, g, 1.5)
    crates(w, -78, 52, -77, 54, g, 3)
    crates(w, -80, 33, -79, 34, g, 1.5)
    crates(w, -93, 51, -92, 52, g, 1.5)
    crates(w, -94, 37, -93, 38, g, 3)

    # -- gangway: market -> wreck ----------------------------------------------------------------------------------------------------
    deck = Fam('spruce_planks')
    w.ramp([(-34, 28.5, RYNEK), (-10, 28.5, WRECK)], 5, deck, thick=1, clear=5)
    w.fill(-12, WRECK - 1, 26, -8, WRECK - 1, 44, 'spruce_planks')
    w.fill(-12, WRECK - 2, 26, -8, WRECK - 2, 44, 'spruce_planks')
    w.clear(-12, WRECK, 26, -8, WRECK + 5, 44)
    for z in range(26, 45):
        if z > 30:
            w.set(-12, WRECK, z, wood.block), w.set(-12, WRECK + 1, z, wood.slab)
        if z < 40:
            w.set(-8, WRECK, z, wood.block), w.set(-8, WRECK + 1, z, wood.slab)
    rail(w, (-12, 44, -8, 44), WRECK, wood)
    for x, z in ((-26, 26), (-26, 30), (-17, 26), (-17, 30), (-12, 26), (-12, 30), (-8, 26), (-8, 30)):
        w.fill(x, RYNEK, z, x, int(64 + (min(x, -10) + 34) / 2) - 2, z, 'stripped_spruce_log', where='air')
    w.fill(-12, 58, 40, -12, 73, 40, 'stripped_spruce_log')

    wreck(w)
    # Kantor at the big crane: ground arcade of H5
    w.fill(-93, g, 66, -87, g + 4, 67, wood.block)
    w.clear(-92, g, 66, -88, g + 2, 66)
    for x, z in ((-20, 60), (-50, 65), (-80, 65), (-94, 60)):
        w.prop(x, 65, z, 'lantern', hanging='true')
