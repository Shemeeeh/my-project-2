"""Bell foundry: spawn room with one-way drops, the Bell in the middle, two gate yards."""
import math
from nkmap import noise
from nkmap.layout import *
from nkmap.palette import P

NAME = 'baza'
BOUNDS = (-146, 57, -62, -100, 143, 62)
ORDER = 70
BIOME = 'baza'


def build(w, rng):
    wall, floor, bronze = P['baza.wall'], P['baza.floor'], P['baza.bronze']
    y = BAZA
    # -- masses: outer walls and the two gate yards cut out of them ---------------------------------------------------
    w.fill(-140, y - 8, -30, -100, 90, 30, wall.block)
    w.fill(-124, 57, -54, -100, 86, -29, wall.block)
    w.fill(-124, 57, 29, -100, 86, 58, wall.block)
    w.fill(-101, 57, -62, -100, 92, -30, wall.block)
    w.fill(-101, 57, 28, -100, 92, 62, wall.block)
    # -- the hall, open to the sky ----------------------------------------------------------------------------------------
    w.clear(-136, y, -26, -102, 143, 26)
    w.fill(-136, y - 1, -26, -102, y - 1, 26, floor.block)
    # -- gate yards -----------------------------------------------------------------------------------------------------------
    n = [(-101, F_AXIS, FALO), (-109, -40.5, 72.5), (-112, -24, BAZA)]
    s = [(-101, K_AXIS, KANAL), (-109, 39.5, 61), (-112, 25, BAZA)]
    w.ramp(n, 12, floor, base=57, clear=34)
    w.ramp(s, 12, floor, base=56, clear=34)
    # gate openings: 9 wide, 7 high, the gate model fills them
    for zc, f in ((-45, FALO), (43, KANAL)):
        w.fill(-101, f - 1, zc - 4, -100, f - 1, zc + 4, bronze.block)
        w.clear(-101, f, zc - 4, -100, f + 6, zc + 4)
        for zz in (zc - 6, zc + 5):
            w.fill(-102, f, zz, -99, f + 11, zz + 1, bronze.block)
        w.fill(-102, f + 7, zc - 5, -99, f + 9, zc + 5, bronze.block)
    # -- Bell dais: flush rings, no step ----------------------------------------------------------------------------------------
    bx, bz = BELL[0], BELL[2]
    for r0, r1, m in ((11, 10, bronze.block), (8, 7, bronze.block), (4.5, 0, 'polished_blackstone')):
        w.cylinder(bx, bz, y - 1, y - 1, r0, m, None if r1 == 0 else r0 - r1)
    for px in (-126, -106):                                   # gantry that once lifted the Bell
        for pz in (-11, 9):
            w.fill(px, y, pz, px + 2, 88, pz + 2, wall.block)
            w.fill(px - 1, y, pz - 1, px + 3, y, pz + 3, wall.block, where='air')
            w.fill(px - 1, y + 1, pz - 1, px + 3, y + 1, pz + 3, wall.slab, where='air')
        w.fill(px, 86, -11, px + 2, 88, 11, bronze.block)
    w.fill(-126, 86, -1, -104, 88, 1, bronze.block)
    w.fill(bx - .5, 79, 0, bx - .5, 85, 0, 'iron_chain')
    # -- spawn room, floor 5 up: walk out, never back ---------------------------------------------------------------------------
    w.fill(-137, y, -11, -128, 79, 11, wall.block)
    w.clear(-136, SPAWN, -9, -128, SPAWN + 6, 9)
    w.fill(-136, SPAWN - 1, -9, -128, SPAWN - 1, 9, floor.block)
    w.fill(-128, SPAWN, -9, -128, SPAWN, 9, bronze.block), w.fill(-128, SPAWN + 1, -9, -128, SPAWN + 1, 9, bronze.slab)
    for a, b in ((-7, -4), (-1, 1), (4, 7)):
        w.clear(-128, SPAWN, a, -128, SPAWN + 1, b)
    for a, b in ((-11, -10), (10, 11)):
        w.clear(-134, SPAWN, a, -131, SPAWN + 4, b)
    # -- casting pits, moulds and furnaces: cover 1.5 or 3+ ------------------------------------------------------------------------
    for z in (-20, 19):
        w.fill(-123, y, z, -118, y + 4, z + 1, wall.block)     # furnace stacks
        w.fill(-122, y + 5, z, -119, y + 10, z + 1, bronze.block)
    for z0, z1 in ((-18, -15), (15, 18)):
        w.fill(-105, y, z0, -103, y + 3, z1, bronze.block)
    for x0, x1, z0, z1 in ((-105, -102, -8, -8), (-105, -102, 8, 8), (-125, -123, -4, -3), (-125, -123, 3, 4)):
        w.fill(x0, y, z0, x1, y, z1, floor.block), w.fill(x0, y + 1, z0, x1, y + 1, z1, floor.slab)
    for z in (-17, 17):                                        # manta docks: ring on the floor, posts behind
        w.cylinder(-131.5, z + .5, y - 1, y - 1, 3.5, bronze.block, 1)
        w.fill(-136, y, z - 3, -136, y + 5, z - 3, bronze.block), w.fill(-136, y, z + 3, -136, y + 5, z + 3, bronze.block)
    for x, z in ((-134, -3), (-134, 3)):
        w.prop(x, SPAWN + 6, z, 'lantern', hanging='true')
