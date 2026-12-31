"""Textures only Pomalu uses: the glowing rim of a hole, one claw-cut arrow of the way home, torn outlines of the ground he takes, a tally stroke, a claw rake.

Run: python3 art/fx/pomalu.py   (writes textures/fx/pomalu_*.png and a preview). White-grey, tinted by code.
"""
import os
import numpy as np
import px

ALL = {}


def rough(n, seed, amp):
    """Slow random steps, 0..amp."""
    r = np.random.default_rng(seed)
    v = np.repeat(r.random(n // 3 + 2), 3)[:n]
    return np.round(v * amp)


# ---- rim of a hole: one block of 16 px in the middle of 24, bright inner edge, four claw ticks
W = 24
x, y = px.grid(W, W)
q = np.maximum(np.abs(x), np.abs(y))
s = np.minimum(np.abs(x), np.abs(y))
hole = px.blank(W, W)
px.put(hole, (q > 8) & (q < 11), (1.0, .16))
px.put(hole, (q > 8) & (q < 10) & ((s < 3) | (s > 6)), (1.0, .4))
px.put(hole, (q > 8) & (q < 9), (1.0, 1.0))
px.put(hole, (q > 7) & (q < 8), (1.0, .35))
px.put(hole, (q > 9) & (q < 10.9) & (s < 1), (1.0, .9))
ALL['pomalu_dziura'] = hole

# ---- the way home: two claw cuts that meet, point up
ALL['pomalu_slad'] = px.art("""
................
................
.......##.......
......####......
.....######.....
....###++###....
...###....###...
..###......###..
..##........##..
..+..........+..
................
................
................
................
................
................
""", {'#': (1.0, 1.0), '+': (1.0, .5)})


def torn(w, h, seed, inner=True):
    """Outline of a piece of ground: a cracked double line, corners stronger."""
    img = px.blank(w, h)
    top, bot, lef, rig = rough(w, seed, 2.4), rough(w, seed + 1, 2.4), rough(h, seed + 2, 2.4), rough(h, seed + 3, 2.4)
    d = np.full((h, w), 99.0)
    for i in range(w):
        for j in range(h):
            d[j, i] = min(j - top[i], h - 1 - j - bot[i], i - lef[j], w - 1 - i - rig[j])
    if inner:
        px.put(img, (d >= 2) & (d < 8), (1.0, .10))
        px.put(img, (d >= 2) & (d < 4), (1.0, .22))
    px.put(img, d == 2, (.92, .7))
    px.put(img, d == 1, (1.0, 1.0))
    r = np.random.default_rng(seed + 9)
    for k in range(int((w + h) / 7)):                                 # short cracks running inwards
        side = r.integers(4)
        n = int(r.integers(4, 9))
        p = np.array([r.integers(6, w - 6), 2] if side == 0 else [r.integers(6, w - 6), h - 3] if side == 1 else [2, r.integers(6, h - 6)] if side == 2 else [w - 3, r.integers(6, h - 6)], float)
        v = np.array([(0, 1), (0, -1), (1, 0), (-1, 0)][side], float)
        for i in range(n):
            a, b = int(p[0]), int(p[1])
            if 1 <= a < w - 1 and 1 <= b < h - 1:
                img[b, a] = (1, 1, 1, .9 - .07 * i)
            p += v
            if i % 2:
                p += np.array([v[1], v[0]]) * r.choice([-1, 1])
    return img


ALL['pomalu_plat3'] = torn(48, 48, 3)
ALL['pomalu_plat9'] = torn(144, 144, 21)

# ---- Dywan: the strip 3 x 9 with a fringe at the far end and three claw furrows along it (bottom = at his feet)
strip = torn(48, 144, 40)
for i, cx in enumerate((14, 24, 34)):
    for j in range(16, 128):
        k = j / 16.0
        w = 1 if (j // 4 + i) % 5 else 0
        if w and j > 20 + 5 * ((i * 7) % 3):
            strip[j, cx + int(round(1.2 * np.sin(k * 1.7 + i)))] = (1, 1, 1, .32 + .4 * (j / 144.0))
for i in range(4, 44, 4):
    strip[0:4 + (i // 4) % 2, i] = (1, 1, 1, .8)
ALL['pomalu_dywan'] = strip

# ---- one stroke of the tally, cut with a claw: thick in the middle, thin at the ends
ALL['pomalu_kreska'] = px.art("""
...+....
...#....
..##....
..##+...
..###...
..###...
..###...
..###...
..+##...
..+###..
...###..
...###..
...##+..
...##...
...#+...
....+...
""", {'#': (1.0, 1.0), '+': (.9, .6)})

# ---- three claws across the ground
W = 64
x, y = px.grid(W, W)
rake = px.blank(W, W)
for i, (cx, r0) in enumerate(((-15, 24), (0, 30), (15, 25))):
    bend = cx + y * y * .006 - 3
    t = np.clip(1 - np.abs(y + (i - 1) * 2) / r0, 0, 1)
    w = 4.2 * t ** .6
    px.put(rake, (np.abs(x - bend) < w + 1.2) & (t > 0), (.8, .3))
    px.put(rake, (np.abs(x - bend) < w) & (t > 0), (1.0, 1.0))
    px.put(rake, (np.abs(x - bend - 1) < w - 2.2) & (t > .1), (.75, 1.0))
ALL['pomalu_pazury'] = rake

for name, img in ALL.items():
    px.save(img, os.path.join(px.TEX, 'fx', name + '.png'))
px.sheet([(k, px.to_image(v)) for k, v in ALL.items()], os.path.join(px.PREVIEW, 'fx_pomalu.png'), scale=4, width=1300)
print(len(ALL), 'textures')
