#!/usr/bin/env python3
"""Writes textures/gui/minimap.png (336x240, one pixel per block) from art/preview/map_reach.png of the last full validate.py.
The HUD shows only x -140..140, z -75..75 of it. Colours say height: ivory = Falochron, sand = market, sea green = canal."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
im = np.asarray(Image.open(R + '/art/preview/map_reach.png').convert('RGB')).astype(float)[1::2, 1::2]      # half cells
r, g, b = im[..., 0], im[..., 1], im[..., 2]
line, low, empty = (r > 240) & (b > 240), (b > 200) & (r < 120), im.max(-1) < 40
walk = ~empty
known = walk & ~line & ~low
idx = nd.distance_transform_edt(~known, return_distances=False, return_indices=True)
h = (g[tuple(idx)] - 90) / 140 * 34 + 46                                                                     # feet height
walk = nd.binary_closing(walk, np.ones((3, 3))) | walk
stops = [(48, (52, 84, 92)), (58, (74, 124, 122)), (64, (146, 134, 112)), (68, (164, 150, 124)), (76, (214, 204, 176)), (80, (226, 216, 190))]
col = np.stack([np.interp(h, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
yy, xx = np.mgrid[0:h.shape[0], 0:h.shape[1]]
sea = np.zeros(col.shape) + (22, 40, 50)
d = nd.distance_transform_edt(~walk)
sea[(np.sin((d + 2.2 * np.sin(xx / 11) + 1.6 * np.sin(yy / 7)) / 4.2) > 0.86) & (d > 5)] = (32, 58, 68)      # wave lines around the town
sea[d < 4.5] = (14, 20, 28)                                                                                 # dark outline
edge = walk & ~nd.binary_erosion(walk, np.ones((3, 3)))
step = walk & (np.abs(h - nd.shift(h, (1, 0), order=0, mode='nearest')) > 2.2)
col[step] *= 0.62
col[edge] = col[edge] * 0.55
out = np.where(walk[..., None], col, sea)
big = Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((336, 240), Image.BOX)
big.save(R + '/src/main/resources/assets/niskowoda/textures/gui/minimap.png')
big.crop((28, 45, 308, 195)).resize((1120, 600), Image.NEAREST).save(R + '/art/preview/minimap.png')
