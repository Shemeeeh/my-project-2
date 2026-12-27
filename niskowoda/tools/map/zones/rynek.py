"""Sunken market between the lanes: ruined houses, snail pond, camps, geysers."""
from nkmap import noise
from nkmap.layout import *
from nkmap.palette import P
from nkmap.parts import ruin, crates

NAME = 'rynek'
BOUNDS = (-99, 61, -36, -1, 111, 30)
ORDER = 40
BIOME = 'rynek'


def build(w, rng):
    house, floor, mosaic = P['rynek.house'], P['rynek.floor'], P['rynek.mosaic']
    y = RYNEK

    # -- R1 / R2: two-storey ruins at the pond, stairs to a small lookout (feet 70) ---------------------------------
    for box, up_z, doors, seed in (((-43, -31, -27, -16), (-26, -22), 'n', 91), ((-43, -31, 6, 16), (11, 15), 's', 92)):
        x0, x1, z0, z1 = box
        ruin(w, box, y, 13, house.block, seed, floor.block, wall_low=6)
        a, b = up_z
        w.fill(x0 + 8, y, a, x1 - 1, 67, b, house.block)             # a cellar with the lookout on top
        w.fill(x0 + 8, 68, a, x1 - 1, 68, b, 'spruce_planks')
        w.stairs(x0 + 3, y, a, 'east', b - a + 1, 5, house, base=y, clear=6)
        m = (z0 + z1) // 2
        inner = z1 if doors == 'n' else z0                       # wall towards the pond
        w.tunnel(-39, inner, -35, inner, y, 3, 'z', 'round', 1.5)
        for xx in (x0, x1):                                      # street doors
            dz = z1 - 4 if doors == 'n' else z0 + 2
            w.tunnel(xx, dz, xx, dz + 2, y, 3, 'x', 'round', 1)
        for zz in (a + 1,):                                      # lookout windows towards the cathedral, sill 1.5
            w.fill(x1, y, zz, x1, 69, zz + 2, house.block)
            w.fill(x1, 70, zz, x1, 70, zz + 2, house.slab)
            w.clear(x1, 71, zz, x1, 73, zz + 2)
    # -- R3 / R4: bigger, single-storey halls at the city wall --------------------------------------------------------
    for box, seed in (((-81, -67, -26, -17), 93), ((-81, -67, 6, 15), 94)):
        x0, x1, z0, z1 = box
        ruin(w, box, y, 9, house.block, seed, floor.block, wall_low=4)
        zc = (z0 + z1) // 2
        w.tunnel(x1, zc - 1, x1, zc + 2, y, 3, 'x', 'round', 2)
        w.tunnel(-76, z0, -72, z0, y, 3, 'z', 'round', 2.5)
        w.tunnel(-76, z1, -72, z1, y, 3, 'z', 'round', 2.5)
        w.fill(-78, y, zc, -77, y + 4, zc + 1, house.block)      # inner pillars
        w.fill(-71, y, zc, -70, y + 4, zc + 1, house.block)

    # -- snail pond: one step down, water to the ankles ---------------------------------------------------------------
    cx, cz, r = POOL
    w.disc(cx, cz, y - 1, r + 1.5, mosaic)
    w.disc(cx, cz, y - 1, r, 'water')
    w.disc(cx, cz, y - 2, r, 'dark_prismarine')
    w.disc(cx, cz, y - 2, 3.5, 'prismarine_bricks')
    for dx, dz in ((-8, -7), (7, -7), (-8, 6), (7, 6)):          # broken columns around it: cover for snail fights
        h = 3 + int(noise.white(dx, 3, dz, 5) * 4)
        w.fill(int(cx + dx), y, int(cz + dz), int(cx + dx) + 1, y + h, int(cz + dz) + 1, house.block)

    # -- jellyfish plaza (medium camp) ----------------------------------------------------------------------------------
    mx, mz = CAMPS[2][1][0], CAMPS[2][1][2]
    w.disc(mx, mz, y - 1, 9.5, mosaic)
    w.disc(mx, mz, y - 1, 6.5, floor.block)
    import math
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        px, pz = math.floor(mx + 9 * math.cos(a)), math.floor(mz + 9 * math.sin(a))
        h = [6, 3, 7, 4, 6, 3, 5, 8][k]
        w.fill(px, y, pz, px + (px < mx - 0), y + h, pz, house.block)
        w.fill(px, y, pz, px, y + h, pz, house.block)

    # -- small camps: yards with a cart and a wall stub ------------------------------------------------------------------
    crates(w, -61, -22, -60, -20, y, 3)
    w.fill(-60, y, -17, -56, y, -17, house.block), w.fill(-60, y + 1, -17, -56, y + 1, -17, house.slab)
    crates(w, -52, -16, -51, -15, y, 1.5)
    crates(w, -60, 18, -58, 19, y, 3)
    crates(w, -52, 9, -51, 10, y, 1.5)
    w.fill(-62, y, 9, -62, y, 14, house.block), w.fill(-62, y + 1, 9, -62, y + 1, 14, house.slab)

    # -- sight blockers in the two long streets --------------------------------------------------------------------------
    for x0, x1, z0, z1, h in ((-51, -50, -36, -32, 5), (-60, -59, -34, -29, 6), (-27, -26, -29, -26, 6), (-53, -52, 16, 20, 5),
                              (-68, -67, 21, 25, 6), (-83, -82, -9, -5, 6), (-33, -32, 18, 21, 4), (-28, -27, 8, 11, 7), (-28, -27, -14, -11, 5)):
        w.fill(x0, y, z0, x1, y + h - 1, z1, house.block)
    crates(w, -30, 3, -29, 4, y, 1.5)
    crates(w, -57, -8, -56, -6, y, 1.5)

    # -- two passages through the city wall: big building <-> market -------------------------------------------------------
    a, b = PASSAGE_N
    c = (a + b + 1) / 2
    w.tunnel(a, -36, b, -36, FALO, 5, 'z', 'round', 2, where='solid')
    w.ramp([(c, -36, FALO), (c, -14.5, 65), (-91, -13.5, 64.5), (-84, -13.5, 64)], 5, floor, base=y - 1, clear=6)
    w.clear(a, FALO, -36, b, FALO + 5, -36)
    w.tunnel(MASS_X1, -16, MASS_X1, -12, y, 5, 'x', 'round', 2, band=P['falo.metal'].block, where='solid')
    a, b = PASSAGE_S
    w.ramp([(c, 31, KANAL), (c, 20, 63.5), (-91, 20.5, 64), (-84, 20.5, 64)], 5, floor, base=KANAL - 1, clear=6)
    w.tunnel(MASS_X1, 18, MASS_X1, 22, y, 5, 'x', 'round', 2, band=P['falo.metal'].block, where='solid')
    for lx, ly, lz in ((-94, 78, -28), (-94, 72, -18), (-89, 69, 20), (-89, 69, -14)):
        w.prop(lx, ly, lz, 'lantern', hanging='true')
    for lx, ly, lz in ((-97, 74, -30), (-91, 70, -23), (-97, 68, -17), (-91, 64, 27), (-97, 67, 21)):        # flush lamps, 3 up the wall
        w.fill(lx, ly, lz, lx, ly, lz, 'sea_lantern', where='solid')
    # city wall face
    for z in (-35, -26, -9, 3, 12, 27):
        w.fill(-84, y, z, -84, 80, z + 1, P['masa'])

    # -- geysers: vents flush with the floor -------------------------------------------------------------------------------
    for (gx, gy, gz), _, _ in GEYSERS:
        w.disc(gx, gz, y - 1, 3.2, 'dark_prismarine')
        w.disc(gx, gz, y - 1, 1.6, 'magma_block')
