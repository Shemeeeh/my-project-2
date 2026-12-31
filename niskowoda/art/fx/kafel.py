"""Textures only Kafel uses: the big billows of his smoke, the iron jaw of the oven door, the bite it leaves on the ground.

Smoke and bite are white-grey and tinted by code, the jaw has its own colours. Run: python3 art/fx/kafel.py   (writes textures/fx/kafel_*.png and a preview)
"""
import os
import numpy as np
import px

ALL = {}


# ---- billows: 3 whole ones, then a torn one and crumbs. Light from above, flat dark belly; meant to be drawn upright
N = 48


def billow(balls, alpha, rim_a):
    x, y = px.grid(N, N, 0, 0)
    img = px.blank(N, N)
    inside = np.zeros((N, N), bool)
    for cx, cy, r in balls:
        d = np.hypot(x - cx, y - cy)
        m = d < r
        inside |= m
        nx, ny = (x - cx) / r, (y - cy) / r
        light = -.42 * nx - .9 * ny                              # turned to the sky, a little to the left
        base = .80 - .16 * np.clip((cy - 24) / 14, -1, 1)          # the whole heap is darker near the ground
        for lim, v in ((-9, -.13), (-.42, -.05), (.05, .03), (.52, .12), (.84, .19)):
            sel = m & (light > lim)
            img[sel, :3] = np.clip(base + v, 0, 1)
            img[sel, 3] = alpha
    e = inside.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        e &= np.roll(inside, (dy, dx), (0, 1))
    img[inside & ~e, 3] = rim_a
    img[~inside] = 0
    return img


VAR = (
    [(9, 25, 7), (39, 26, 7), (15, 15, 8), (32, 14, 8.6), (24, 9, 6.6), (24, 25, 12), (13, 33, 7.6), (35, 34, 7.8), (24, 38, 7)],
    [(38, 21, 8), (10, 21, 7.4), (27, 12, 9), (15, 13, 6.4), (20, 24, 11.6), (34, 31, 8.6), (9, 32, 6.6), (22, 37, 8.2), (31, 39, 5.4)],
    [(24, 10, 8.2), (11, 17, 7), (37, 16, 7.2), (31, 23, 10), (16, 26, 10.2), (40, 29, 5.6), (27, 35, 8.8), (12, 36, 6.6), (37, 37, 5.8)],
)
frames = [billow(v, .94, .65) for v in VAR]
torn = [(10, 24, 6), (38, 25, 5.4), (16, 13, 6), (33, 12, 5.8), (25, 21, 6.4), (13, 35, 5), (35, 36, 5.6), (24, 34, 4.6), (20, 29, 4), (30, 30, 4), (17, 20, 4), (32, 18, 4)]
frames.append(billow(torn, .65, .45))
frames.append(billow([(8, 22, 3.4), (40, 21, 3), (17, 10, 3.6), (33, 9, 2.6), (24, 21, 3.8), (12, 36, 2.6), (36, 35, 3.2), (25, 38, 2.4)], .45, .28))
ALL['kafel_dym'] = np.concatenate(frames, 0)

# ---- the jaw: one bent row of iron teeth, 5 pieces of 16 pixels; the points look down
W, H = 80, 32
x, y = px.grid(W, H, 0, 0)
j = px.blank(W, H)
IRON, DARK, EDGE, BONE, SHINE, SHADE = '#4a4552', '#2f2b37', '#7d7686', '#e9d9b8', '#fff6de', '#b09878'
for i in range(10):                                              # teeth first, the gum covers their roots
    cx, L, w = i * 8 + 4, (20, 17, 21, 16, 22, 19, 17, 21, 16, 20)[i], 4
    along = (y - 9) / L
    half = np.where((along >= -.1) & (along <= 1), w * np.clip(1 - np.clip(along, 0, 1), 0, 1) ** .55, 0)
    dx = x - cx
    m = np.abs(dx) < half
    px.put(j, m, BONE); px.put(j, m & (dx < -half + 1.7), SHINE); px.put(j, m & (dx > half - 1.6), SHADE); px.put(j, m & (y < 12), SHADE)
px.put(j, (y < 10) & (y > 1), IRON); px.put(j, (y < 3) & (y > 1), EDGE); px.put(j, (y < 10) & (y > 8), DARK)
for i in range(5):                                               # hinges and rivets
    px.put(j, (np.abs(x - i * 16 - 8) < 2.1) & (np.abs(y - 5.5) < 1.6), DARK); px.put(j, (np.abs(x - i * 16 - 8) < 1.1) & (np.abs(y - 5) < 1.1), '#a49cac')
    px.put(j, (np.abs(x - i * 16) < .6) & (y > 1) & (y < 10), DARK)
for i in range(40):                                              # fire seen through the slits of the door
    if i % 4 in (1, 2):
        px.put(j, (np.abs(x - i * 2 - 1) < 1) & (y > 6) & (y < 8) & (np.abs((x % 16) - 8) > 3), '#93ecc9')
ALL['kafel_szczeka'] = j

# ---- the bite on the ground: 100 degrees in front, the mouth at the bottom edge; two rows of dents and the cracks between them
N = 96
x, y = px.grid(N, N, N / 2, N)
r, a = np.hypot(x, y), np.degrees(np.arctan2(x, -y))
b = px.blank(N, N)
fan = np.abs(a) < 48
px.put(b, fan & (r > 18) & (r < 66), (.5, .14)); px.put(b, fan & (r > 28) & (r < 58), (.45, .26))
for R, n, L, sgn in ((61, 8, 14, 1), (24, 5, 9, -1)):
    for i in range(n):
        deg = (i + .5) / n * 92 - 46
        off = np.abs(a - deg) * np.pi / 180 * r
        along = (R - r) * sgn / L
        w = np.where((along >= 0) & (along <= 1), 4.2 * (1 - np.clip(along, 0, 1)) ** .7, 0)
        m = off < w
        px.put(b, m, (.30, .85)); px.put(b, m & (off > w - 1.1), (1, .85))
    px.put(b, fan & (np.abs(r - R) < 1.1), (1, .85))
rnd = np.random.default_rng(4)
for i in range(7):
    p, deg = 30 + rnd.random() * 4, -36 + i * 12
    for s in range(6):
        q = p + s * 3.4; deg += rnd.normal() * 2.6
        px.put(b, (np.abs(r - q) < 2) & (np.abs(a - deg) * np.pi / 180 * r < .9) & (q < 50), (.25, .65))
ALL['kafel_ugryz'] = b

if __name__ == '__main__':
    items = [(k, px.save(v, os.path.join(px.TEX, 'fx', k + '.png'))) for k, v in ALL.items()]
    px.sheet(items, os.path.join(px.PREVIEW, 'fx_kafel.png'), scale=4, width=1300)
