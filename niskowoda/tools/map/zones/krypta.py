"""The crypt: hidden link shelf <-> market sinkhole <-> canal. The moray lives here."""
from nkmap import noise
from nkmap.layout import *
from nkmap.palette import P

NAME = 'krypta'
BOUNDS = [(-84, 40, -36, -1, 63, 30), (-54, 44, -53, -21, 75, -36), (-73, 47, 28, -67, 63, 31)]
ORDER = 20
BIOME = 'krypta'
HALL = (-22, -22, -1, 14)       # x0 z0 x1 z1


def build(w, rng):
    wall, floor = P['krypta.wall'], P['krypta.floor']
    y = KRYPTA
    x0, z0, x1, z1 = HALL
    # shell of rock with crypt masonry, then the hall
    w.fill(x0 - 2, y - 3, z0 - 2, x1, 60, z1 + 2, wall.block)
    w.clear(x0, y, z0, x1, y + 6, z1)
    w.fill(x0, y - 1, z0, x1, y - 1, z1, floor.block)
    # ribbed vaults on a 9-block grid of columns: barrel vaults crossing each other, top at 58
    for z in range(z0 + 1, z1 - 6, 9):
        w.tunnel(x0, z, x1, z + 7, y, 6, 'x', 'round', 4, where='solid')
    for x in (-21, -12):
        w.tunnel(x, z0, x + 7, z1, y, 6, 'z', 'round', 4, where='solid')
    w.tunnel(-3, z0, 2, z1, y, 6, 'z', 'round', 4, where='solid')
    for x in (-13, -4):
        for z in range(z0 + 9, z1 - 1, 9):
            w.fill(x, y, z, x, y + 9, z, wall.block)
            w.fill(x - 1, y, z - 1, x + 1, y + 1, z + 1, wall.block)
            w.edges_of(x - 1, y + 5, z - 1, x + 1, y + 5, z + 1, wall.block)
    # the ossuary pond: shallow, one step down
    w.put((-9, y - 1, -13, -1, y - 1, 5), lambda X, Y, Z: (X + 0) ** 2 / 70 + (Z + 4) ** 2 / 70 <= 1, 'water')
    w.put((-9, y - 2, -13, -1, y - 2, 5), lambda X, Y, Z: (X + 0) ** 2 / 70 + (Z + 4) ** 2 / 70 <= 1, 'dark_prismarine')
    # moray holes, 4 wide, 3 up the wall: west wall, south wall, and one on the axis in the north wall
    w.tunnel(x0 - 4, -8, x0 - 1, -5, y + 3, 2, 'x', 'round', 2)
    w.tunnel(-13, z1 + 1, -10, z1 + 4, y + 3, 2, 'z', 'round', 2)
    w.tunnel(-2, z0 - 4, 1, z0 - 1, y + 3, 2, 'z', 'round', 2)
    for lx, lz in ((-17, -17), (-17, 1), (-17, 10), (-8, -17), (-8, 10)):
        w.prop(lx, y + 8, lz, 'soul_lantern', hanging='true')
        w.fill(lx, y + 9, lz, lx, y + 10, lz, wall.block, where='air')

    for lx in (-14, -12, -5, -3):                                              # lamps on the columns, just above head height
        for lz in (-13, -4, 5):
            w.fill(lx, y + 3, lz, lx, y + 3, lz, 'pearlescent_froglight', where='air')
    for lx, lz in ((-6, -8), (-6, 0), (-2, -12), (-2, 4), (-8, -4)):
        w.set(lx, y - 2, lz, 'sea_lantern')                                    # the pond glows
    w.fill(x0 - 4, y + 3, -7, x0 - 4, y + 4, -6, 'sea_lantern'), w.fill(-12, y + 3, z1 + 4, -11, y + 4, z1 + 4, 'sea_lantern'), w.fill(-1, y + 3, z0 - 4, -1, y + 4, z0 - 4, 'sea_lantern')

    lamp = 'sea_lantern'                                                       # level 15, set flush into the walls 3 up
    def wall_lamps(pts):
        for x, yy, z in pts:
            w.fill(x, yy, z, x, yy, z, lamp, where='solid')

    # -- west corridor and chamber ---------------------------------------------------------------------------------------
    w.vault(-62, -1, x0 - 1, 4, y, 4, 'x', wall.block, 'round', 2.5, thick=2, floor=floor.block)
    w.fill(-79, y - 2, -9, -61, 60, 12, wall.block)
    w.vault(-77, -7, -63, 10, y, 4, 'x', wall.block, 'round', 5, thick=1, floor=floor.block)
    w.vault(-62, -1, -61, 4, y, 4, 'x', wall.block, 'round', 2.5, thick=1, floor=floor.block)
    for z in (-4, 6):
        w.fill(-71, y, z, -69, y + 8, z + 2, wall.block)
    for lx in range(-60, -24, 6):
        w.prop(lx, y + 5, 1, 'soul_lantern', hanging='true')
    w.prop(-66, y + 7, 1, 'soul_lantern', hanging='true')
    w.prop(-74, y + 7, 1, 'soul_lantern', hanging='true')
    for lz in (-5, 8):
        w.prop(-74, y + 5, lz, 'lantern', hanging='true'), w.prop(-66, y + 5, lz, 'lantern', hanging='true')

    wall_lamps([(x, y + 2, z) for x in (-58, -46, -34) for z in (-2,)] + [(x, y + 2, 5) for x in (-52, -40, -28)])
    wall_lamps([(-78, y + 3, z) for z in (-4, 2, 8)] + [(-62, y + 3, z) for z in (-5, 7)] + [(x, y + 3, z) for x in (-74, -66) for z in (-8, 11)])
    for z in (-3, 7):
        w.set(-68, y + 3, z, lamp), w.set(-72, y + 3, z, lamp)                 # and on the two pillars

    # -- south entrance: from the canal wall (y 58) down 10 over 20 blocks -------------------------------------------------
    a, b = CRYPT_S
    c = (a + b + 1) / 2
    for z in range(30, 9, -1):
        f = y + max(0, (z - 9.5)) / 2
        w.fill(a - 1, int(f) - 2, z, b + 1, min(62, int(f + .5) + 6), z, wall.block)
    w.ramp([(c, 31, 58), (c, 11, y), (c, 9, y)], 5, floor, base=y - 2, clear=6)
    wall_lamps([(x, int(y + max(0, (z - 9.5)) / 2) + 3, z) for x in (a - 1, b + 1) for z in (26, 20, 14)])
    w.fill(a, 63, 29, b, 63, 30, P['rynek.floor'].block)
    w.fill(a, KANAL, 30, b, KANAL + 4, 30, 'air')

    # -- north entrance: door in the shelf, down inside the breakwater, then under the market --------------------------------
    p, q = CRYPT_N
    lvl = [(-49.5, -52.9, 68), (-49.5, -48, 68), (-46, -48, 68), (-24.5, -48, 57.2), (-23.5, -44, 56.2), (-23.5, -28, 48), (-23.5, -24, 48)]
    w.fill(-53, 44, -51, -20, 74, -45, wall.block, where='solid')
    w.fill(-27, 45, -52, -20, 63, -23, wall.block, where='solid')
    w.ramp(lvl, 5, floor, base=None, thick=2, clear=6)
    w.clear(p, SHELF, -53, q, SHELF + 4, -46)
    w.fill(p, SHELF - 1, -53, q, SHELF - 1, -46, floor.block)
    w.clear(-26, y, -25, -22, y + 4, -21)
    w.fill(-26, y - 1, -25, -22, y - 1, -23, floor.block)
    wall_lamps([(-26, 58 - i, z) for i, z in ((0, -44), (2, -40), (4, -36), (6, -32), (7, -28), (7, -25))] + [(-21, 58 - i, z) for i, z in ((1, -42), (3, -38), (5, -34), (7, -30))] + [(x, yy, -45) for x, yy in ((-44, 70), (-36, 66), (-29, 62))] + [(x, yy, -52) for x, yy in ((-41, 69), (-33, 65), (-26, 60))])
    for lx, ly in ((-44, 71), (-36, 67), (-28, 63)):
        w.prop(lx, ly, -48, 'soul_lantern', hanging='true')
    wall_lamps([(x0 - 1, y + 3, z) for z in (-20, -18, -14, -10, -2, 5, 9, 13)] + [(x, y + 3, z0 - 1) for x in (-20, -15, -10, -5)] + [(x, y + 3, z1 + 1) for x in (-19, -4)])
