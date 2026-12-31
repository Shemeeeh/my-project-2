"""Textures only Hopsa uses: her footprint, the skin of the moon, one panel of the umbrella, the trampoline ring.

Run: python3 art/fx/hopsa.py   (writes textures/fx/hopsa_*.png and a preview)
"""
import os
import numpy as np
import px

ALL = {}

# ---- footprint: five toes and a sole whose pads spell a question mark. White-grey, tinted by code, toes up
ALL['hopsa_slad'] = px.art("""
................................
................................
........###.....................
.......#####..##................
.......#####.####.###...........
.......#####.####.###.##........
.......#####.####.###.###.##....
........###...##..###.###.##....
.....................#.##.##....
................................
.........###############........
.......####################.....
......#######........#######....
......#####............#####....
......####....######....####....
......####...#######....####....
.......############....#####....
........##########....#####.....
.........########....#####......
..........######....#####.......
..........######...######.......
..........######...######.......
..........###############.......
..........######...######.......
...........#####...#####........
...........#############........
............###########.........
..............#######...........
................................
................................
................................
................................
""", {'#': (1.0, 1.0)})

# ---- trampoline ring: a rim with eight springs pointing inwards
W = 48
x, y = px.grid(W, W)
r, a = np.hypot(x, y), np.degrees(np.arctan2(y, x))
ring = px.blank(W, W)
px.put(ring, (r < 20) & (r > 10), (1.0, .10))
near = np.abs((a + 22.5) % 45 - 22.5) * np.pi / 180 * r
zig = np.where((np.floor(r) % 4) < 2, .9, -.9)
px.put(ring, (np.abs((((a + 22.5) % 45 - 22.5) * np.pi / 180 * r) - zig) < 1.0) & (r > 12) & (r < 20), (1.0, .75))
px.put(ring, (r < 22.4) & (r >= 19.6), (1.0, 1.0))
px.put(ring, (r < 23.4) & (r >= 22.4), (.8, .55))
ALL['hopsa_batut'] = ring

# ---- the moon: 8 x 8 stones of 8 px, like the 8 x 8 pixels of the moon in the sky. Grey, tinted by code
rng = np.random.default_rng(8)
N = 64
moon = px.blank(N, N)
v = np.full((N, N), .86)
u, w = np.meshgrid(np.arange(N), np.arange(N))
for cy in range(8):
    for cx in range(8):
        k = rng.choice([-.03, 0, 0, .03])
        v[cy * 8:cy * 8 + 8, cx * 8:cx * 8 + 8] += k
for cx, cy, R in ((17, 18, 8.4), (43, 13, 5.4), (48, 41, 9.6), (22, 46, 6.4), (31, 30, 3.6), (8, 36, 3.4), (34, 56, 4.4), (57, 24, 3.4), (56, 59, 3)):
    d = np.hypot(u - cx, w - cy) + .6 * np.sin(np.arctan2(w - cy, u - cx) * 5 + cx)
    v[d < R] -= .17
    v[(d < R) & (d > R - 1.6) & (u - cx + w - cy < 0)] -= .13           # shaded lip
    v[(d >= R) & (d < R + 1.3) & (u - cx + w - cy > -R * .3)] += .10     # lit lip
    v[(d < R - 3) & (u - cx + w - cy > 1)] += .04
v = np.clip(np.round(v * 14) / 14, .4, 1)
warm = np.array([1.0, .985, .94])
cool = np.array([.80, .81, .95])
t = np.clip((v - .5) / .45, 0, 1)[..., None]
moon[..., :3] = v[..., None] * (warm * t + cool * (1 - t))
moon[..., 3] = 1
ALL['hopsa_ksiezyc'] = moon

# the same skin after her head: cracks run from one corner
cracked = moon.copy()
for ang, length in ((22, 58), (45, 74), (66, 52)):
    x0, y0, way = 2.0, 2.0, ang
    for step in range(length):
        way += rng.normal(0, 13) + (ang - way) * .12
        x0, y0 = x0 + np.cos(np.radians(way)), y0 + np.sin(np.radians(way))
        i, j = int(x0), int(y0)
        if not (0 <= i < N - 1 and 0 <= j < N - 1):
            break
        w2 = 2 if step < length * .45 else 1
        cracked[j:j + w2, i:i + w2, :3] = (.20, .18, .33)
        cracked[min(j + w2, N - 1), i, :3] = (1, .99, .95)
ALL['hopsa_ksiezyc_pekniety'] = cracked

# ---- one umbrella panel: narrow at the pole (top), a scalloped rim with a thread hem (bottom)
P = px.blank(32, 32)
gx, gy = np.meshgrid(np.arange(32), np.arange(32))
hem = 27 + np.round(3.2 * np.sin(np.pi * (gx + .5) / 32))
body = gy < hem
val = .80 + .16 * np.sin(np.pi * (gx + .5) / 32)
val = np.round(val * 12) / 12
P[body] = np.stack([val, val, val, np.full_like(val, .92)], -1)[body]
px.put(P, body & (gy >= hem - 2), (1.0, 1.0))
px.put(P, body & (gx < 1) | body & (gx > 30), (.55, 1.0))
px.put(P, body & (gy < 3), (.62, 1.0))
ALL['hopsa_parasol'] = P

for name, img in ALL.items():
    px.save(img, os.path.join(px.TEX, 'fx', name + '.png'))
px.sheet([(k, px.to_image(v)) for k, v in ALL.items()], os.path.join(px.PREVIEW, 'fx_hopsa.png'), scale=5, width=1300)
print(len(ALL), 'textures')
