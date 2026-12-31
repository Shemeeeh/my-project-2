#!/usr/bin/env python3
"""Makes textures/gui/board.png (64x64): the corners of panel_wide around plain dark planks, for panels of any size."""
import os
from PIL import Image
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/main/resources/assets/niskowoda/textures/gui/')
p = Image.open(G + 'panel_wide.png').convert('RGBA'); w, h = p.size; e = 20; o = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
for (sx, sy), (dx, dy) in {(0, 0): (0, 0), (w - e, 0): (44, 0), (w - e, h - e): (44, 44)}.items(): o.paste(p.crop((sx, sy, sx + e, sy + e)), (dx, dy))
o.paste(p.crop((w - e, h - e, w, h)).transpose(Image.FLIP_LEFT_RIGHT), (0, 44))
for i in range(e, 44): o.paste(p.crop((100, 0, 101, 6)), (i, 0)); o.paste(p.crop((100, h - 6, 101, h)), (i, 58)); o.paste(p.crop((0, 110, 6, 111)), (0, i)); o.paste(p.crop((w - 6, 110, w, 111)), (58, i))
px = o.load(); inner = (32, 29, 36, 255)
for y in range(5, 59):
    for x in range(5, 59):
        r, g, b, a = px[x, y]
        if a == 0 or (g < r + 12 and max(r, g, b) < 75): px[x, y] = inner   # keep only bronze and patina
o.save(G + 'board.png')
