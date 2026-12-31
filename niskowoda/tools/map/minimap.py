#!/usr/bin/env python3
"""Writes textures/gui/minimap.png: 336x240, one pixel per block (x -168..167, z -120..119), and a big copy to art/preview.
Made from the frozen walkable layout (layout_baseline.npz) and the numbers in nkmap/layout.py, so small props never make noise in
it. The HUD shows only x -140..140, z -75..75. Colours: ivory = Falochron, pale sea green = Kanal, dull sand = market,
bronze = bases, slate = cathedral, brown = wreck deck, plum = houses and walls. The crypt is left out."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nkmap import X0, Y0, Z0, SX, SY, SZ
from nkmap import noise
from nkmap.layout import *
from nkmap.states import RES, ROOT

GRID = (2 * SY, 2 * SZ, 2 * SX)
cells = np.unpackbits(np.load(os.path.join(HERE, 'layout_baseline.npz'))['cur'], count=int(np.prod(GRID))).reshape(GRID).astype(bool)
cells[:int((56 - Y0) * 2)] = False                                                       # no crypt
per_block = cells.reshape(GRID[0], SZ, 2, SX, 2).sum((2, 4)) >= 2
walk = per_block.any(0)
feet = np.where(walk, Y0 + (GRID[0] - 1 - per_block[::-1].argmax(0)) / 2, 0)             # highest floor of every column
zz, xx = np.mgrid[0:SZ, 0:SX]
z, x = zz + Z0 + .5, np.abs(xx + X0 + .5)

small, n = nd.label(~walk)                                                               # posts and single crates: not on a map
size = np.bincount(small.ravel())
walk |= (size[small] < 5) & ~walk
feet = np.where(feet > 0, feet, 0)
near = nd.distance_transform_edt(feet == 0, return_distances=False, return_indices=True)
feet = feet[tuple(near)]


def paint(mask, c):
    col[mask] = c


town = nd.binary_fill_holes(nd.binary_closing(np.pad(walk, 8), np.ones((9, 9))))[8:-8, 8:-8] | walk
sea = ~town
d = nd.distance_transform_edt(sea)
col = np.zeros((SZ, SX, 3)) + (19, 36, 46)
wob = noise.fbm(xx, 0, zz, 34, 3, 5) * 13
band = (d + wob) % 9.5
paint(sea & (band < 1.15) & (d > 5), (34, 62, 71))                                       # wave lines around the town
paint(sea & (d + wob * 1.7 > 27), (28, 66, 74))                                          # the halted wave
paint(sea & (np.abs(d + wob * 1.7 - 27) < 1.3), (96, 138, 138))                          # its foam
paint(sea & (d <= 2.2), (10, 15, 21))
paint(town & ~walk, (45, 34, 43))                                                        # houses, walls, towers

market, slope = (124, 111, 91), lambda a, b, lo, hi: np.clip((feet - lo) / (hi - lo), 0, 1)[..., None] * (np.array(b) - a) + a
paint(walk, market)
falo, kanal = walk & (feet > 72) & (z < -28), walk & (feet < 61) & (z > 20)
nave = walk & (x < 24) & (z > -26) & (z < 19)
paint(nave, (112, 119, 132))
stair = walk & (z < -12) & (z > -38) & (feet > 64.6) & (feet <= 74)
climb = np.where((x < 24)[..., None], slope((112, 119, 132), (206, 196, 166), 64, 75), slope(market, (206, 196, 166), 64, 75))
col[stair] = climb[stair]
shelf = walk & (z < -51) & (feet < 73)
paint(shelf, (139, 133, 116))
paint(falo, (226, 216, 186))
low = slope((122, 180, 166), (132, 128, 106), 59, 64)
quay = walk & (z > 24) & (feet < 64)
col[quay] = low[quay]
paint(kanal & (z >= KZ0 - 6), (128, 188, 172))
paint(walk & (z > 56.9) & (feet >= 61), (101, 90, 84))                                   # galleries of the canal houses
paint(walk & (x > 99) & (np.abs(z) < 34), (153, 125, 86))                                # foundry
yard_n, yard_s = walk & (x > 99) & (z < -26) & (feet > 66), walk & (x > 99) & (z > 26)
t = np.clip((-26 - z) / 14, 0, 1)[..., None]; col[yard_n] = ((1 - t) * (153, 125, 86) + t * np.array((226, 216, 186)))[yard_n]
t = np.clip((z - 26) / 14, 0, 1)[..., None]; col[yard_s] = ((1 - t) * (153, 125, 86) + t * np.array((128, 188, 172)))[yard_s]
r = np.hypot(x, z + 3)
paint(nave & (np.abs(r - 10) < .75), (152, 158, 166)); paint(nave & (r < 3), (152, 158, 166))        # the rose on the floor
paint(walk & (np.hypot(x - 46, z + 3) < 8), (82, 128, 128))                              # ponds
paint(walk & (x < 12) & (z > 34) & (feet > 74), (168, 128, 86))                          # wreck
paint(walk & (x < 26) & (z > 26) & (feet > 66) & (feet <= 74), (142, 112, 80))           # its gangways

steps = walk & (np.abs(feet - nd.shift(feet, (1, 0), order=0, mode='nearest')) > 1.6) | walk & (np.abs(feet - nd.shift(feet, (0, 1), order=0, mode='nearest')) > 1.6)
col[steps] *= .72                                                                        # ledges
block = town & ~walk
lit = block & ~nd.shift(block, (1, 0), order=0)                                          # north edge of a wall catches light, south side throws shade
col[lit] = (74, 58, 66)
shade = walk & nd.shift(block, (1, 0), order=0)
col[shade] *= .74
rim = walk & nd.binary_dilation(sea)
col[rim] *= .6

im = Image.fromarray((col * .95).clip(0, 255).astype(np.uint8))
assert im.size == (336, 240), im.size
im.save(os.path.join(RES, 'assets', 'niskowoda', 'textures', 'gui', 'minimap.png'))
im.crop((28, 45, 308, 195)).resize((1120, 600), Image.NEAREST).save(os.path.join(ROOT, 'art', 'preview', 'minimap.png'))
