"""Textures only Glusza uses: where somebody looks, the ring of bell teeth, the ground of her silence, her wet footprint.

White-grey, tinted by code, alpha in hard steps. Run: python3 art/fx/glusza.py   (writes textures/fx/glusza_*.png and a preview)
"""
import os
import numpy as np
import px

ALL = {}


def polar(n):
    x, y = px.grid(n, n)
    return np.hypot(x, y), np.degrees(np.arctan2(x, -y)) % 360


# ---- a gaze: 60 degrees, the eye at the bottom edge, thin rays that get lost on the way
N = 96
x, y = px.grid(N, N, N / 2, N)
r, a = np.hypot(x, y), np.degrees(np.arctan2(x, -y))
g = px.blank(N, N)
inside = (np.abs(a) < 30) & (r < 94)
for lo, al in ((0, .26), (30, .18), (56, .11), (76, .05)):
    px.put(g, inside & (r >= lo), (1.0, al))
for i, (deg, end) in enumerate(((-24, 58), (-15, 82), (-7, 66), (2, 92), (10, 62), (17, 84), (25, 52))):
    off = np.abs((a - deg) * np.pi / 180 * r)
    dash = (np.floor(r / 7) + i) % 3 != 0
    px.put(g, inside & (off < .75) & (r > 14) & (r < end) & dash, (1.0, .45))
side = np.abs(np.abs(a) - 30) * np.pi / 180 * r
px.put(g, inside & (side < 1.6) & (r > 5) & (r < 74), (1.0, .85))
px.put(g, inside & (side < 1.6) & (r >= 74) & (np.floor(r / 4) % 2 == 0), (1.0, .45))
px.put(g, inside & (r < 5), (1.0, .85))
ALL['glusza_wzrok'] = g

# ---- teeth: a bell's mouth seen from below, uneven fangs pointing inwards
N = 96
r, a = polar(N)
t = px.blank(N, N)
px.put(t, (r < 46) & (r > 30), (1.0, .10))
LEN = (17, 11, 14, 9, 19, 12, 15, 8, 16, 13, 10, 18, 11, 15, 9, 14)
for i, L in enumerate(LEN):
    deg = i * 22.5 + (i * 7 % 5 - 2) * 1.6
    d = (a - deg + 180) % 360 - 180
    along = (43 - r) / L                                        # 0 at the gum, 1 at the tip
    off = np.abs(d) * np.pi / 180 * r
    w = np.where((along >= 0) & (along <= 1), 5.6 * np.clip(1 - along, 0, 1) ** .8, 0)
    m = off < w
    px.put(t, m, (.82, .85)); px.put(t, m & (d < 0) & (off < w - .8), (1.0, 1.0)); px.put(t, m & (along < .16), (.62, .85))
px.put(t, (r < 46.4) & (r >= 43), (1.0, 1.0))
px.put(t, (r < 47.4) & (r >= 46.4), (.7, .45))
ALL['glusza_zeby'] = t

# ---- silence: strokes that run inwards and end, like sound that was swallowed
N = 128
r, a = polar(N)
s = px.blank(N, N)
px.put(s, r < 61, (1.0, .10)); px.put(s, (r < 61) & (r > 50), (1.0, .18))
rnd = np.random.default_rng(5)
for i in range(60):
    deg, L = i * 6, (22, 8, 13, 8, 17, 6)[i % 6] + rnd.integers(0, 5)
    d = (a - deg + 180) % 360 - 180
    off = np.abs(d) * np.pi / 180 * r
    m = (off < (1.1 if i % 6 in (0, 4) else .7)) & (r < 57) & (r > 57 - L)
    px.put(s, m, (1.0, .65 if i % 2 == 0 else .45)); px.put(s, m & (r < 57 - L * .6), (1.0, .28))
px.put(s, (r < 62) & (r >= 59.6), (1.0, 1.0)); px.put(s, (r < 59.6) & (r >= 57.6), (1.0, .28))
for R, step in ((33, 15), (22, 24), (12, 45)):                   # waves that break on the way to the middle
    px.put(s, (np.abs(r - R) < .9) & ((a + R * 5) % step < step * .55), (1.0, .28 + .1 * (33 - R) / 21))
ALL['glusza_cisza'] = s

# ---- footprint: three long bones of a foot and a heel that hardly touches
ALL['glusza_slad'] = px.art("""
........................
...........##...........
...........##...........
....##.....##......##...
....##.....##.....###...
....###....##.....##....
.....##....##....###....
.....###...##....##.....
......##...##...###.....
......###..##...##......
.......##..##..###......
.......###.##..##.......
........##.##.###.......
........########........
.........######.........
..........####..........
..........####..........
...........##...........
...........##...........
........................
...........##...........
..........####..........
...........##...........
........................
""", {'#': (1.0, .85)})

if __name__ == '__main__':
    items = [(k, px.save(v, os.path.join(px.TEX, 'fx', k + '.png'))) for k, v in ALL.items()]
    px.sheet(items, os.path.join(px.PREVIEW, 'fx_glusza.png'), scale=3, width=1300)
