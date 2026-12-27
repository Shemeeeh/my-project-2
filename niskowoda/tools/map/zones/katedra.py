"""Cathedral without a tower: the arena of the hermit crab, open to the sky. Its nave is the shortest way between lanes."""
from nkmap import noise, Mix, Fam
from nkmap.layout import *
from nkmap.palette import P

NAME = 'katedra'
BOUNDS = (-26, 57, -37, -1, 111, 37)
ORDER = 60
BIOME = 'rynek'


def build(w, rng):
    wall, floor, rf = P['katedra.wall'], P['katedra.floor'], P['rynek.floor']
    x0, z0, z1 = -24, -25, 18
    w.clear(x0, RYNEK, z0, -1, 110, z1)
    w.fill(x0, RYNEK - 1, z0, -1, RYNEK - 1, z1, floor.block)
    # mosaic of the crossing: rings around the crab's place
    for r0, r1 in ((13, 12), (9.5, 9), (4.5, 0)):
        w.put((-14, RYNEK - 1, -17, -1, RYNEK - 1, 15), lambda X, Y, Z: ((X + .5) ** 2 + (Z - .5) ** 2 <= r0 * r0) & ((X + .5) ** 2 + (Z - .5) ** 2 >= r1 * r1), P['rynek.mosaic'])

    # -- walls, 3 thick, with a torn skyline ---------------------------------------------------------------------
    def h(X, Z):
        n = noise.fbm(X, 0, Z, 7, 3, 81)
        return 84 + 8 * (n - .5) + 5 * (Z > 14) - 7 * (Z < -20)
    w.put((x0, RYNEK, z0, -1, 100, z1), lambda X, Y, Z: ((X < x0 + 3) | (Z < z0 + 2) | (Z > z1 - 2)) & (Y < h(X, Z)), wall.block)
    for z in (-19, -10, 6, 14):                       # buttresses outside, columns inside
        w.fill(-26, RYNEK, z, -25, 76, z + 1, wall.block)
        w.stairs(-26, 77, z, 'east', 2, 1, wall, thick=0, clear=0)
    for z in (-19, -11, 4, 12):
        tall = {-19: 13, -11: 18, 4: 16, 12: 5}[z]
        w.fill(-16, RYNEK, z, -14, RYNEK + tall - 1, z + 2, wall.block)
        w.fill(-17, RYNEK, z - 1, -13, RYNEK, z + 3, wall.block, where='air')
        w.fill(-17, RYNEK + 1, z - 1, -13, RYNEK + 1, z + 3, wall.slab, where='air')
    for z in (-15, 1, 9):                             # tall windows of the aisle, sill 4 up
        w.tunnel(x0, z, x0 + 2, z + 2, RYNEK + 4, 7, 'x', 'pointed', where='solid')
    # west door, 6 wide
    w.tunnel(x0, -6, x0 + 2, -1, RYNEK, 5, 'x', 'pointed', band=P['falo.metal'].block, where='solid')

    # -- south portal: 12 wide and 17 high, the crab walks out here ------------------------------------------------
    w.fill(-9, RYNEK, z1 - 2, -1, 96, z1 + 0, wall.block)
    w.tunnel(-6, z1 - 2, 5, z1, RYNEK, 14, 'z', 'pointed', 9, band=wall.block, thick=2)
    w.fill(-6, RYNEK - 1, z1 - 2, -1, RYNEK - 1, 24, floor.block)

    # -- south forecourt and the ramp to the canal --------------------------------------------------------------------
    w.fill(-24, RYNEK - 1, z1 + 1, -1, RYNEK - 1, 24, rf.block)
    w.clear(-6, KANAL, 25, -1, 73, 37)
    w.surface(-6, 25, -1, 36, lambda X, Z: 64 - (Z - 25) / 2, rf, base=KANAL - 1)
    w.fill(-7, KANAL, 25, -7, RYNEK - 1, 30, P['kanal.quay'])
    for z in range(25, 31):
        w.set(-7, RYNEK, z, wall.block), w.set(-7, RYNEK + 1, z, wall.slab)

    # -- the great stair: from the nave through the missing north wall up to the breakwater ----------------------------
    w.clear(-7, RYNEK, -25, -1, 110, -11)
    w.clear(-7, RYNEK, -36, -1, FALO + 24, -26)
    prof = lambda Z: 64 + ((Z < -10) * (-10 - Z).clip(0, 12) + (Z < -26) * (-26 - Z).clip(0, 12) * 0 + (Z < -25) * (-25 - Z).clip(0, 12)) / 2
    w.surface(-7, -36, -1, -11, lambda X, Z: prof(Z), Fam(Mix({'smooth_sandstone': 2, 'polished_diorite': 2}, 5, 82), 'smooth_sandstone_slab', 'smooth_sandstone_stairs', sub=wall.block), base=RYNEK)
    for zz in range(-36, -10):                        # side walls of the stair: 1.5 above the steps
        import numpy as np
        f = float(prof(np.array([zz + .5]))[0])
        w.fill(-8, RYNEK, zz, -8, int(f), zz, wall.block)
        w.set(-8, int(f) + 1, zz, wall.block if f % 1 else wall.slab)
    # vaulted underpass below it: north-west market <-> north-east market
    w.tunnel(-8, -34, -1, -29, RYNEK, 4, 'x', 'round', 2, band=wall.block, where='solid')
    w.fill(-8, RYNEK - 1, -34, -1, RYNEK - 1, -29, P['rynek.mosaic'])
    w.prop(-1, RYNEK + 5, -32, 'soul_lantern', hanging='true')
    # frame of the lost rose window over the stair: the landmark seen from both lanes
    w.fill(-12, RYNEK, z0, -9, 92, z0 + 1, wall.block)
    w.tunnel(-8, z0, 7, z0 + 1, 82, 4, 'z', 'round', 8, band=wall.block, thick=2, b='keep')
    w.clear(-8, 70, z0, -1, 85, z0 + 1)

    # -- sinkhole in the west aisle: a one-way drop into the crypt -------------------------------------------------------
    w.clear(-21, 57, 9, -17, RYNEK + 1, 13)
