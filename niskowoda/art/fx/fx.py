#!/usr/bin/env python3
"""Effect textures: assets/niskowoda/textures/fx/<name>.png. Run it, then look at art/preview/fx_sheet.png.

White and grey with alpha, the game multiplies them by a colour. Alpha only in the steps of A, hard pixels, no gradients.
Orientation: ground marks and cones open to the TOP of the picture (that is forward), beams run along U and tile there,
frames are stacked downwards. The outermost pixels are empty except along the tiling edge of beams.
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from px import *                                                                 # noqa: E402,F403

A = [0, .14, .28, .45, .65, .85, 1]                                              # the only alpha steps used
PI = np.pi
OUT, FRAMES = {}, {}


def fx(name, frames=1):
    def deco(fn):
        res = [fn(i) for i in range(frames)] if frames > 1 else [fn()]
        img = np.concatenate(res, 0)
        OUT[name] = img
        FRAMES[name] = frames
        return fn
    return deco


def bands(img, d, steps):
    """steps: (limit, value, alpha) from the outside in; paints where d < limit."""
    for lim, v, a in steps:
        put(img, d < lim, (v, a))
    return img


def polar(n, cx=None, cy=None):
    x, y = grid(n, n, cx, cy)
    return x, y, np.hypot(x, y), np.arctan2(y, x)


def star_shape(n, cx, cy, R, r, points=5, rot=-PI / 2):
    return [(cx + (R if i % 2 == 0 else r) * np.cos(rot + i * PI / points), cy + (R if i % 2 == 0 else r) * np.sin(rot + i * PI / points)) for i in range(points * 2)]


G = {'#': (1, 1), 'o': (.88, 1), '+': (.74, 1), '-': (.58, 1), 'x': (.38, 1), ':': (1, .65), ',': (1, .28), ';': (.86, .85), "'": (1, .45), 'K': (.14, .85)}


# ---------------------------------------------------------------------------- small sparks and dots

@fx('dot')
def dot():
    return art('''
        ................
        ................
        .....,,,,,,.....
        ....,,::::,,....
        ...,,::##::,,...
        ..,,::####::,,..
        ..,::######::,..
        ..,:########:,..
        ..,:########:,..
        ..,::######::,..
        ..,,::####::,,..
        ...,,::##::,,...
        ....,,::::,,....
        .....,,,,,,.....
        ................
        ................''', G)


@fx('spark')
def spark():                                                                     # flies to the right: hot head, thin tail
    return art('''
        ................
        ................
        ................
        ................
        .........,,.....
        .......,,::,....
        ....,,:::##:,...
        .,,:::######:,..
        .,,:::######:,..
        ....,,:::##:,...
        .......,,::,....
        .........,,.....
        ................
        ................
        ................
        ................''', G)


@fx('flash')
def flash():
    n = 32; x, y, r, a = polar(n); ax, ay = np.abs(x), np.abs(y); img = blank(n, n)
    star = lambda L, k: (ax * k + ay < L) | (ay * k + ax < L)                     # noqa: E731  four long thin points
    d = np.maximum(ax, ay)
    put(img, star(15, 4.6) & (d < 15), (1, .45))
    put(img, (ax + ay < 9.1), (1, .45))
    put(img, star(12.4, 4.4), (1, .85))
    put(img, (ax + ay < 7.1), (1, .85))
    put(img, star(9, 3.2) | (ax + ay < 5.1), (1, 1))
    for sx in (-1, 1):                                                           # four loose pixels on the diagonals
        for sy in (-1, 1):
            put(img, (np.abs(x - sx * 8) < 1) & (np.abs(y - sy * 8) < 1), (1, .65))
            put(img, (np.abs(x - sx * 10.5) < .6) & (np.abs(y - sy * 10.5) < .6), (1, .28))
    return img


@fx('glint')
def glint():
    return art('''
        ................
        .......::.......
        .......::.......
        .......##.......
        .......##.......
        ......:##:......
        .....,####,.....
        .::#########::..
        .::#########::..
        .....,####,.....
        ......:##:......
        .......##.......
        .......##.......
        .......::.......
        .......::.......
        ................'''.replace('.::#########::..', '.::##########::.'), G)


@fx('star')
def star():                                                                      # a small starfish-star with cut facets
    n = 16; c = 8; m = poly(n, n, star_shape(n, c, c + .4, 7.6, 3.5)); x, y = grid(n, n, c, c + .4)
    img = blank(n, n); th = (np.arctan2(y, x) + PI / 2) % (2 * PI / 5); r = np.hypot(x, y)
    put(img, m, (.72, 1)); put(img, m & (th > PI / 5), (1, 1)); put(img, m & (r < 1.6), (1, 1))
    return img


@fx('plus')
def plus():
    return art('''
        ................
        ................
        ......####......
        ......#oo+......
        ......#oo+......
        ......#oo+......
        ..#####oo#####..
        ..#oooooooooo+..
        ..#oooooooooo+..
        ..#++++oo+++++..
        ......#oo+......
        ......#oo+......
        ......#oo+......
        ......++++......
        ................
        ................''', G)


@fx('arrow_up')
def arrow_up():
    return art('''
        ................
        .......##.......
        ......####......
        .....##oo##.....
        ....##oooo##....
        ...##oo##oo##...
        ..##oo+..+oo##..
        ..#oo+....+oo#..
        ..+++..##..+++..
        ......####......
        .....##oo##.....
        ....##o++o##....
        ...##o+..+o##...
        ...+++....+++...
        ................
        ................''', G)


@fx('heart')
def heart():
    return art('''
        ................
        ................
        ...####..####...
        ..##ooo##oooo#..
        .##ooooooooooo+.
        .#o##ooooooooo+.
        .#o##ooooooooo+.
        .#oooooooooooo+.
        ..#oooooooooo+..
        ...#oooooooo+...
        ....#oooooo+....
        .....#oooo+.....
        ......#oo+......
        .......++.......
        ................
        ................''', G)


@fx('note')
def note():
    return art('''
        ................
        ......#########.
        ......#ooooooo+.
        ......#+++++##+.
        ......#+....##+.
        ......#+....#o+.
        ......#+....#o+.
        ......#+....#o+.
        ......#+....#o+.
        ...###o+.####o+.
        ..#ooooo+#oooo+.
        .#oooooo#ooooo+.
        .#ooooo+#oooo+..
        ..++++...++++...
        ................
        ................''', G)


@fx('zzz')
def zzz():
    img = blank(32, 32)
    over(img, art('''
        #######
        ++++##+
        ...##+.
        ..##+..
        .##+...
        #######
        +++++++''', G), 2, 23)
    over(img, art('''
        #########
        #########
        +++++###+
        ....###+.
        ...###+..
        ..###+...
        .###+....
        #########
        #########
        +++++++++''', G), 8, 12)
    over(img, art('''
        ###########
        ###########
        +++++++###+
        ......###+.
        .....###+..
        ....###+...
        ...###+....
        ..###+.....
        ###########
        ###########
        +++++++++++''', G), 18, 1)
    return img


# ---------------------------------------------------------------------------- beams (tile along U)

def rows(w, prof):
    """prof: (value, alpha) per row."""
    img = blank(w, len(prof))
    for y, (v, a) in enumerate(prof):
        img[y, :] = (v, v, v, a)
    return img


@fx('streak')
def streak():
    img = rows(32, [(1, a) for a in (0, .14, .14, .28, .45, .65, 1, 1, 1, 1, .65, .45, .28, .14, .14, 0)])
    # the light is not a ruler line: a few longer pixels slide along with the scroll
    for y, x0, l, a in ((5, 3, 7, .85), (10, 17, 8, .85), (4, 12, 6, .65), (11, 28, 7, .65), (3, 20, 9, .45), (12, 6, 9, .45), (2, 1, 6, .28), (13, 22, 6, .28)):
        for i in range(l):
            img[y, (x0 + i) % 32, 3] = a
    return img


@fx('beam_core')
def beam_core():
    img = rows(32, [(1, a) for a in (0, .28, .65, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .65, .28, 0)]); x, y = grid(32, 16)
    s = np.sin((x + 16) / 32 * 2 * PI)                                            # two strands around a hot core
    for sg in (1, -1):
        d = np.abs(y - sg * s * 4.4); put(img, (d < 1.1) & (np.abs(y) < 5.6), (.8, 1)); put(img, (d < 1) & (np.abs(y) >= 4), (.88, 1))
    put(img, np.abs(y) < 1.1, (1, 1))
    return img


@fx('beam_soft')
def beam_soft():
    img = blank(64, 32); x, y = grid(64, 32); w = (x + 32) / 64 * 2 * PI
    for lim, k, a in ((13.4, 1.4, .14), (10, 1.6, .28), (6.4, 1.3, .45), (3, .8, .65)):
        put(img, np.abs(y - k * np.sin(w + lim)) < lim + k * .5 * np.sin(2 * w + lim * 2), (1, a))
    return img


@fx('chalk_line')
def chalk_line():
    rng = np.random.default_rng(7); w, h = 64, 16; img = blank(w, h); x = np.arange(w)
    top = np.round(5.1 + .7 * np.sin(x / w * 4 * PI) + .5 * np.sin(x / w * 10 * PI + 1)).astype(int); bot = np.round(10.2 + .6 * np.sin(x / w * 6 * PI + 2)).astype(int)
    for i in range(w):
        for y in range(top[i], bot[i] + 1):
            img[y, i] = (.86, .86, .86, .85)
        img[top[i], i, 3] = .45; img[bot[i], i, 3] = .45
    for i in range(0, w):                                                        # the grain of a pencil lead: short diagonal misses
        if i % 5 == 0:
            y = int(rng.integers(6, 10)); L = int(rng.integers(2, 5))
            for k in range(L):
                yy, xx = y - k // 2, (i + k) % w
                if top[xx] < yy < bot[xx]:
                    img[yy, xx] = (.86, .86, .86, .28)
    for i in range(3, w, 9):                                                     # harder pressed streaks and crumbs
        y = int(rng.integers(6, 10))
        for k in range(int(rng.integers(3, 7))):
            xx = (i + k) % w
            if img[y, xx, 3] > .6:
                img[y, xx] = (1, 1, 1, 1)
        img[3 if rng.random() < .5 else 12, (i + 4) % w] = (.86, .86, .86, .45)
    return img


@fx('lightning', 3)
def lightning(f):
    w, h = 32, 64; img = blank(w, h)                                             # long throws broken by short steps back
    main = ([(16, -1), (11, 8), (16, 11), (10, 26), (18, 30), (14, 41), (22, 45), (15, 57), (16, 65)],
            [(16, -1), (21, 12), (15, 15), (20, 24), (11, 37), (17, 40), (12, 52), (19, 55), (16, 65)],
            [(16, -1), (18, 7), (9, 19), (15, 22), (13, 33), (22, 43), (17, 46), (20, 56), (16, 65)])[f]
    forks = ([[(10, 26), (6, 33), (8, 36), (4, 43)], [(22, 45), (26, 52), (24, 54), (27, 59)]],
             [[(21, 12), (26, 18), (24, 21), (28, 28)], [(11, 37), (6, 44), (8, 46), (5, 53)]],
             [[(9, 19), (5, 26), (7, 28), (4, 33)], [(22, 43), (27, 49), (25, 51), (28, 58)]])[f]
    d = stroke(w, h, main, 1.25); fk = np.minimum.reduce([stroke(w, h, q, .9, .4) for q in forks]); inside = np.abs(grid(w, h)[0]) < 15
    bands(img, np.where(inside, np.minimum(d, fk + 1.2), 9), [(2.7, 1, .14), (1.3, 1, .45)]); put(img, (fk < 0) & inside, (1, .85)); put(img, d < 0, (1, 1))
    return img


@fx('lightning_arc')
def lightning_arc():
    w, h = 64, 16; img = blank(w, h); base = [(0, 8), (7, 4.5), (13, 9.5), (21, 5), (27, 11), (36, 7), (42, 3.8), (49, 10.5), (56, 6), (64, 8)]
    pts = [(x - 64, y) for x, y in base[:-1]] + base[:-1] + [(x + 64, y) for x, y in base]
    d = stroke(w, h, pts, 1); fk = np.minimum(stroke(w, h, [(27, 11), (32, 13), (35, 12.4)], .8, .4), stroke(w, h, [(42, 3.8), (46, 2.8), (50, 3.6)], .8, .4))
    ok = np.abs(grid(w, h)[1]) < 7
    bands(img, np.where(ok, np.minimum(d, fk + .8), 9), [(2.6, 1, .14), (1.3, 1, .45)]); put(img, ok & (fk < 0), (1, .85)); put(img, d < 0, (1, 1))
    return img


# ---------------------------------------------------------------------------- rings and ground marks

@fx('circle')
def circle():
    n = 64; x, y, r, a = polar(n); img = blank(n, n)
    bands(img, r, [(31, 1, .45), (30, 1, .85), (28, 1, .28), (24.5, 1, .14)])
    arc = np.abs(((a / (2 * PI) * 12) % 1) - .5) / 12 * 2 * PI * r                 # twelve small teeth, so a slow turn is visible
    put(img, (arc < (r - 20.5) * .42) & (r < 28), (1, .45)); put(img, (arc < (r - 23.5) * .42) & (r < 28), (1, .85))
    return img


@fx('ring')
def ring():
    n = 64; x, y, r, a = polar(n); img = blank(n, n)
    return bands(img, r, [(31, 1, .65), (30.2, 1, 1), (27.6, 1, .65), (25.6, 1, .45), (23, 1, .28), (19.6, 1, .14), (15.4, 1, 0)])


@fx('ring_double')
def ring_double():
    n = 64; x, y, r, a = polar(n); img = blank(n, n)
    return bands(img, r, [(31, 1, .65), (30.2, 1, 1), (27.8, 1, .28), (25.6, 1, 0), (21.6, 1, .85), (19.6, 1, .28), (17.4, 1, .14), (14.4, 1, 0)])


@fx('ring_dashed')
def ring_dashed():
    n = 64; x, y, r, a = polar(n); img = blank(n, n); k = (a / (2 * PI) * 10) % 1; on = np.abs(k - .5) < .30      # dash and dot, as on a sea chart
    put(img, on & (r < 31) & (r >= 26.6), (1, .45)); put(img, (np.abs(k - .5) < .27) & (r < 30.2) & (r >= 27.4), (1, 1))
    for i in range(10):
        t = i / 10 * 2 * PI; cx, cy = np.floor(28.8 * np.cos(t)) + 1, np.floor(28.8 * np.sin(t)) + 1; put(img, (np.abs(x - cx) < 1) & (np.abs(y - cy) < 1), (1, 1))
    return img


def scroll_ring(n, R, units, s, width=1.25):
    """Running wave ornament around a circle: every crest rises out of the trough under the one before and curls over. Distance to the line."""
    x, y, r, a = polar(n); L = 2 * PI * R / units; px, py = ((a / (2 * PI) * units) % 1) * L, r - R
    c = np.array([.66 * L, -.02 * s]); q = s * .80; start = c + q * np.array([np.cos(2.5), np.sin(2.5)]); tan = np.array([np.sin(2.5), -np.cos(2.5)])      # going up and over
    p0, p1, p2 = np.array([-.30 * L, -s * .86]), np.array([.10 * L, -s * .95]), start - tan * s * .55; t = np.linspace(0, 1, 18)[:, None]
    pts = [tuple(v) for v in (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * start]
    for k in np.linspace(0, 1, 40)[1:]:
        th = 2.5 - k * PI * 2.15; pts.append(tuple(c + q * (1 - .74 * k) * np.array([np.cos(th), np.sin(th)])))
    best = np.full((n, n), 1e9)
    for off in (-L, 0, L):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay; w = np.clip(((px - ax - off) * dx + (py - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            best = np.minimum(best, np.hypot(px - ax - off - w * dx, py - ay - w * dy))
    return best - width


@fx('rune_wave')
def rune_wave():
    n = 128; x, y, r, a = polar(n); img = blank(n, n); d = scroll_ring(n, 50.4, 12, 9, 1.3)
    bands(img, r, [(63, 1, .45), (62, 1, 1), (60.4, 1, .28), (58, 1, .14), (42, 1, .28), (40.4, 1, .85), (39, 1, .14), (35, 1, 0)])
    zone = (r > 42.2) & (r < 58.6); put(img, zone & (d < 1), (1, .28)); put(img, zone & (d < 0), (1, 1))
    return img


BELL = [(-1.2, -5.4), (1.2, -5.4), (1.4, -4.3), (2.6, -3.4), (3.1, -1.4), (3.4, 1.2), (4.9, 3.2), (4.9, 4.4), (-4.9, 4.4), (-4.9, 3.2), (-3.4, 1.2), (-3.1, -1.4), (-2.6, -3.4), (-1.4, -4.3)]


@fx('bell_wave')
def bell_wave():
    n = 128; x, y, r, a = polar(n); img = blank(n, n); N = 12
    bands(img, r, [(63, 1, .45), (62, 1, .85), (60.6, 1, .14), (44, 1, .28), (42, 1, 0)])
    for i in range(N):                                                           # bells stand on the inner circle, crowns outwards
        th = i / N * 2 * PI; c, s = np.cos(th), np.sin(th); f = lambda px, py, k=1.3: (64 + 51.6 * s + (px * c - py * s) * k, 64 - 51.6 * c + (px * s + py * c) * k)   # noqa: E731
        m = poly(n, n, [f(px, py) for px, py in BELL]); lx, ly = (x - 51.6 * s) * c + (y + 51.6 * c) * s, -(x - 51.6 * s) * s + (y + 51.6 * c) * c
        put(img, grow(m) & ~m, (1, .28)); put(img, m, (.9, 1)); put(img, m & (lx < -.6), (1, 1)); put(img, m & (ly > 2.4) & (ly < 3.9), (.7, 1)); put(img, np.hypot(lx, ly - 7) < 1.5, (1, 1))
        t2 = (i + .5) / N * 2 * PI; q = np.hypot(x - 52 * np.sin(t2), y + 52 * np.cos(t2)); put(img, q < 1.9, (1, .65))
    return img


@fx('aim_range')
def aim_range():
    n = 256; x, y, r, a = polar(n); img = blank(n, n); deg = np.degrees(a)
    bands(img, r, [(127, 1, 1), (125, 1, .45), (123.6, 1, .14), (119, 1, 0)])
    for step, half, inner, al in ((10, .9, 118, .45), (30, 1.4, 114, .85), (90, 2.1, 108, 1)):
        k = np.abs((deg + step / 2) % step - step / 2); arc = np.radians(k) * r; put(img, (arc < half) & (r < 124.5) & (r > inner), (1, al))
    return img


@fx('aim_circle')
def aim_circle():
    n = 128; x, y, r, a = polar(n); img = blank(n, n); deg = np.degrees(a)
    bands(img, r, [(63, 1, .45), (62, 1, 1), (59.4, 1, .28), (55.5, 1, .14), (0, 1, .14)])
    d = scroll_ring(n, 49.4, 14, 6.6, 1.05); z = (r > 42) & (r < 57); put(img, z & (d < 0), (1, .65))
    k = np.abs((deg + 45) % 90 - 45)                                             # four pointers inwards
    w = (r - 24) / 18 * 5.2; arc = np.radians(k) * r; put(img, (arc < w) & (r > 24) & (r < 41), (1, .85)); put(img, (arc < w - 2.2) & (r > 24) & (r < 38.6), (1, .28))
    bands(img, np.abs(np.abs(x) + np.abs(y)), [(5.2, 1, .45), (4, 1, 1)])
    return img


def cone(half):
    n = 128; x, y, r, a = polar(n); img = blank(n, n); th = np.degrees(np.arctan2(x, -y)); off = np.abs(th); side = np.abs(x) * np.cos(np.radians(half)) + y * np.sin(np.radians(half))   # distance outside the side lines
    m = (side < 0) & (y < 0) & (r < 62); put(img, m, (1, .14))
    for R in (22, 38):                                                           # waves rolling out
        k = (th + half) / (half * 2) * max(2, round(half * 2 * R / 420)); w = np.abs(np.sin(k * PI)); q = r - (R + 2.6 * w); put(img, m & (np.abs(q) < 1.1), (1, .45)); put(img, m & (q < -1.1) & (q > -3.6), (1, .28))
    put(img, m & (r > 54), (1, .28)); lobes = max(3, round(half / 9)); w = np.abs(np.sin((th + half) / (half * 2) * lobes * PI)); f = r - (57 + 4 * w)
    put(img, m & (f > 0), (1, 0)); put(img, m & (f <= 0) & (f > -3), (1, 1)); put(img, m & (f <= -3) & (f > -5), (1, .45))
    edge = m & (side > -2.4) & (f <= 0); put(img, edge & (r > 9), (1, .85)); put(img, m & (side <= -2.4) & (side > -4.6) & (f <= 0) & (r > 16), (1, .28))
    put(img, (r < 9) & m, (1, .28)); return img


@fx('aim_cone_40')
def c40(): return cone(20)


@fx('aim_cone_60')
def c60(): return cone(30)


@fx('aim_cone_90')
def c90(): return cone(45)


@fx('aim_line')
def aim_line():
    w, h = 32, 128; img = blank(w, h); x, y = grid(w, h, 16, 0); ax = np.abs(x); tip = 1.5 + np.maximum(0, ax - 0) * .95      # pointed end at the top
    m = (ax < 15) & (y > tip) & (y < 127); put(img, m, (1, .14)); rail = m & ((ax > 13) | (y < tip + 2.6)); put(img, rail, (1, 1)); put(img, m & ~rail & ((ax > 11) | (y < tip + 4.6)), (1, .28))
    for i, c in enumerate(range(24, 118, 16)):                                   # chevrons, fainter near the hero
        q = y - c - ax * .8; al = (.85, .65, .65, .45, .45, .28)[i]; put(img, m & (ax < 9) & (np.abs(q) < 1.6), (1, al))
    fade = y > 116; img[fade & (img[..., 3] > .5), 3] = .45; img[y > 122] = 0
    return img


@fx('target')
def target():
    n = 64; x, y, r, a = polar(n); img = blank(n, n); deg = np.degrees(a); k = np.abs((deg + 45) % 90 - 45)
    put(img, (r < 27) & (r >= 22.6) & (k > 13), (1, .28)); put(img, (r < 26) & (r >= 23.6) & (k > 15), (1, 1))
    ax, ay = np.abs(x), np.abs(y); mx, mn = np.maximum(ax, ay), np.minimum(ax, ay)
    put(img, (mn < (mx - 13) * .34) & (mx < 31), (1, .45)); put(img, (mn < (mx - 14.5) * .30) & (mx < 30), (1, 1)); put(img, (mn < (mx - 21) * .30) & (mx < 30), (1, .45))
    put(img, (ax + ay < 5), (1, .45)); put(img, (ax + ay < 4), (1, 1))
    return img


@fx('shadow')
def shadow():
    n = 32; x, y, r, a = polar(n); img = blank(n, n)
    return bands(img, r, [(15, 1, .14), (13.4, 1, .28), (11.4, 1, .45), (9, 1, .65), (6, 1, .85)])


def cracks(n, main, seed, w0, rings=(), hub=0.0):
    """Broken ground: wedges that thin out to the rim, forks, and cross cracks between neighbours that leave loose plates."""
    rng = np.random.default_rng(seed); c = n / 2; R = n / 2 - 2; lines = []; arms = []
    for i in range(main):
        th = i / main * 2 * PI + rng.uniform(-.16, .16); L = R * (1 if i % 2 else rng.uniform(.62, .84)); r = hub * rng.uniform(.8, 1.2); pts, sg = [(c + r * np.cos(th), c + r * np.sin(th))], rng.choice([-1, 1])
        while r < L - 1:
            r = min(L, r + n * rng.uniform(.045, .115)); off = sg * n * rng.uniform(.012, .034); sg = -sg if rng.random() < .8 else sg
            pts.append((c + r * np.cos(th) - off * np.sin(th), c + r * np.sin(th) + off * np.cos(th)))
        arms.append(pts); lines.append((pts, w0 * rng.uniform(.8, 1.15), .3))
        for q in (.42, .66):                                                     # forks, always forward
            j = int(q * len(pts)); 
            if j < 2 or j >= len(pts) - 1 or rng.random() < .25:
                continue
            p, u = pts[j], th + rng.choice([-1, 1]) * rng.uniform(.5, .8); l = (R - q * L) * rng.uniform(.35, .6); m = (p[0] + l * .5 * np.cos(u), p[1] + l * .5 * np.sin(u)); lines.append(([p, m, (m[0] + l * .5 * np.cos(u - .5), m[1] + l * .5 * np.sin(u - .5))], w0 * (1 - q) * .75 + .3, .3))
    if hub:                                                                      # outline of the middle plate and two cracks through it
        k = [q[0] for q in arms]; lines += [([a, b], w0 * .8, w0 * .55) for a, b in zip(k, k[1:] + k[:1])]; lines.append(([k[0], (c + 1, c - 1), k[main // 2]], w0 * .45, w0 * .3)); lines.append(([(c + 1, c - 1), k[main // 4 * 3]], w0 * .4, w0 * .3))
    for q, keep in rings:
        for i in range(main):
            if rng.random() > keep:
                continue
            A_, B_ = arms[i], arms[(i + 1) % main]; p, e = A_[min(len(A_) - 1, int(q * n / 2 / (n * .08)))], B_[min(len(B_) - 1, int(q * n / 2 / (n * .08)))]; m = ((p[0] + e[0]) / 2 + rng.uniform(-2, 2), (p[1] + e[1]) / 2 + rng.uniform(-2, 2)); lines.append(([p, m, e], w0 * .36 + .2, w0 * .30 + .2))
    d = np.minimum.reduce([stroke(n, n, p, a, b) for p, a, b in lines]); m = d < 0; g = grid(n, n); return m & (np.maximum(np.abs(g[0]), np.abs(g[1])) < n / 2 - 2)


def crack_paint(n, m):
    """The gap is full, the lower right lip is a paler step, so it reads as depth in any tint."""
    img = blank(n, n); lip = shift(m, 1, 1) | shift(m, 1, 0) | shift(m, 0, 1); put(img, shift(lip, 1, 1) | shift(lip, 0, 1), (.8, .14)); put(img, lip, (.8, .45)); put(img, m, (1, 1)); return img


@fx('crack')
def crack():
    return crack_paint(128, cracks(128, 9, 8, 2.3, ((.42, .6),), 10))


@fx('crack_small')
def crack_small():
    return crack_paint(64, cracks(64, 7, 14, 1.5, (), 5))


@fx('scorch')
def scorch():
    n = 64; x, y, r, a = polar(n); img = blank(n, n); rng = np.random.default_rng(4); ph = rng.uniform(0, 6.28, 5)
    for lim, k, al, v in ((22.6, 1, .14, .85), (18.4, .9, .28, .88), (14, .75, .45, .92), (9.6, .55, .65, .96), (5.4, .3, .85, 1)):    # rounder towards the middle
        lobe = 2 * np.cos(3 * a + ph[0]) + 1.7 * np.cos(5 * a + ph[1]) + 1.3 * np.cos(8 * a + ph[2] + lim * .1); tongue = np.clip(np.cos(11 * a + 1.3 * np.sin(2 * a + ph[3])), 0, 1) ** 3 * 5
        put(img, (r < lim + (lobe + tongue) * k) & (r < 31), (v, al))
    for i in range(9):                                                           # thrown soot
        t = i / 9 * 2 * PI + rng.uniform(-.2, .2); q = rng.uniform(26, 29); put(img, (np.abs(x - np.round(q * np.cos(t))) < 1) & (np.abs(y - np.round(q * np.sin(t))) < 1), (.9, .45))
    return img


# ---------------------------------------------------------------------------- cuts and waves (convex side up = forward)

def sickle(img, R, cx, cy, off, steps):
    """Crescent between circles: (thickness, value, alpha) from the thickest layer to the bright edge. off = (dx, dy) direction of the inner circle."""
    n = img.shape[0]; x, y = grid(n, n, cx, cy); o = np.hypot(x, y); L = np.hypot(*off)
    for th, v, al in steps:
        k = th / 2; ix, iy = off[0] / L * k * 1.25, off[1] / L * k * 1.25; put(img, (o < R) & (np.hypot(x - ix, y - iy) > R - k * .75), (v, al))
    return x, y, o


@fx('slash')
def slash():
    n = 64; img = blank(n, n)                                                    # a cut from left to right, the blade is on the right end
    x, y, o = sickle(img, 30, 32, 37, (-.42, 1), [(20, 1, .14), (15.5, 1, .28), (11, 1, .65), (7, 1, 1)])
    th = np.degrees(np.arctan2(x, -y))
    for R, a0, a1 in ((21.5, -14, 40), (18.6, 6, 58), (24.6, -44, -12)):           # speed lines cut out of the trail
        m = (np.abs(o - R) < .7) & (th > a0) & (th < a1); img[m & (img[..., 3] > .2), 3] = .14
    g = grid(n, n); img[(np.abs(g[0]) > 31) | (np.abs(g[1]) > 31)] = 0; return img


@fx('slash_heavy')
def slash_heavy():
    n = 64; img = blank(n, n); x, y, o = sickle(img, 30.6, 32, 34, (-.5, 1), [(29, 1, .14), (24, 1, .28), (18, 1, .65), (11.5, 1, 1)]); th = np.degrees(np.arctan2(x, -y))
    for R, a0, a1, al in ((15.6, -30, 50, .28), (20.6, 14, 84, .28), (25.4, -20, 64, .65)):
        m = (np.abs(o - R) < 1) & (th > a0) & (th < a1); img[m & (img[..., 3] > al), 3] = al
    for t, q, z in ((108, 30, 1.1), (121, 27, 1), (118, 32, .6), (134, 29, .6)):   # chips fly off the front
        cx, cy = np.round(q * np.sin(np.radians(t))), np.round(-q * np.cos(np.radians(t))); put(img, (np.abs(x - cx) < z) & (np.abs(y - cy) < z), (1, 1))
    g = grid(n, n); img[(np.abs(g[0]) > 31) | (np.abs(g[1]) > 31)] = 0; return img


@fx('wave_arc')
def wave_arc():
    n = 64; x, y, r, a = polar(n, 32, 50); img = blank(n, n); th = np.degrees(np.arctan2(x, -y)); on = np.abs(th) < 62; fade = np.clip((62 - np.abs(th)) / 26, 0, 1)
    lob = np.abs(np.sin((th + 60) / 120 * 7 * PI)); e = 45 + 2.6 * lob - 6 * (1 - fade) ** 1.5 - r; W_ = 25 * fade ** .6; m = on & (e > 0) & (e < W_)
    put(img, m, (.9, .14)); put(img, m & (e < W_ * .7), (.9, .28)); put(img, m & (e < W_ * .42), (.94, .45))
    lob2 = np.abs(np.sin((th + 60) / 120 * 7 * PI + PI / 2)); put(img, m & (np.abs(e - W_ * .5 + 2 * lob2) < 1), (1, .65)); put(img, m & (np.abs(e - W_ * .76 + 2 * lob) < .8), (1, .45))
    put(img, m & (e < 5.4 - 2 * lob), (1, .85)); put(img, m & (e < 3), (1, 1))
    for t, q in ((-34, 49.5), (-12, 49.8), (13, 49.6), (36, 49.4), (-49, 45), (50, 45)):
        put(img, (np.abs(x - q * np.sin(np.radians(t))) < .9) & (np.abs(y + q * np.cos(np.radians(t))) < .9), (1, .85))
    g = grid(n, n); img[(np.abs(g[0]) > 31) | (np.abs(g[1]) > 31)] = 0
    return img


# ---------------------------------------------------------------------------- clouds, fire, water

def cloud(n, balls, alpha=1.0, hole=None):
    """Cel shaded balls, the later ones in front: dark foot, flat body, bright cap turned to the light (upper left)."""
    x, y = grid(n, n, 0, 0); img = blank(n, n); union = np.zeros((n, n), bool)
    for cx, cy, r in balls:
        m = np.hypot(x - cx, y - cy) < r; union |= m; put(img, m, (.70, alpha)); put(img, m & (np.hypot(x - cx + r * .16, y - cy + r * .26) < r * .98), (.86, alpha)); put(img, m & (np.hypot(x - cx + r * .30, y - cy + r * .42) < r * .56), (1, alpha))
    if hole is not None:
        union &= ~hole
    g = grid(n, n); union &= (np.abs(g[0]) < n / 2 - 1) & (np.abs(g[1]) < n / 2 - 1); img[~union] = 0; return img, union


def rim(img, m, al):
    edge = m & ~(shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1)); img[edge, 3] = al; return img


@fx('smoke', 4)
def smoke(f):
    n = 32; t = f / 3; base = [(12.5, 11, 5.4), (20.4, 10.4, 4.8), (22.4, 17, 5.2), (9.8, 18, 5.4), (16.4, 15.4, 6), (13.6, 21.8, 4.8), (20, 22, 5)]; k = 1 + .30 * t
    shrink = (1, 1, .86, .60)[f]; order = (0, 1, 2, 3, 4, 5, 6)
    balls = [(16 + (base[i][0] - 16) * k + (-.8, .6, 1.2, -1.2, .4, -.6, .8)[i] * t * 2, 16 + (base[i][1] - 16) * k - 1.2 * t, base[i][2] * shrink * ((1, .9, 1, .85, .8, 1, .9)[i] if f == 3 else 1)) for i in order]
    img, m = cloud(n, balls, (.85, .85, .65, .45)[f]); return rim(img, m, (.65, .45, .28, .14)[f])


@fx('puff', 4)
def puff(f):
    n = 32; R = (3.4, 6, 8.6, 10.8)[f]; br = (5.8, 5.4, 4.2, 2.7)[f]; order = (5, 4, 6, 3, 0, 2, 1); balls = [(16 + R * np.cos(i / 7 * 2 * PI + .2), 16 + R * np.sin(i / 7 * 2 * PI + .2) * .94, br * (1.08 if i % 2 else .86)) for i in order]
    img, m = cloud(n, balls, (.85, .85, .65, .45)[f]); return rim(img, m, (.65, .45, .28, .28)[f])


@fx('dust', 4)
def dust(f):
    n = 32; t = f / 3; balls = []; img = blank(n, n)                              # low cloud creeping along the ground
    spec = [(16, 23, 5.4, 0, -1.8), (10, 24.4, 4.4, -2.6, -1), (22, 24.4, 4.6, 2.8, -.8), (13, 20, 3.4, -1.4, -3.4), (19.6, 19.4, 3.6, 1.6, -3.8)]
    balls = [(cx + dx * t, cy + dy * t, r * (1 - .3 * t)) for cx, cy, r, dx, dy in spec]; img, m = cloud(n, balls, (.85, .65, .65, .45)[f]); rim(img, m, (.65, .45, .28, .14)[f]); x, y = grid(n, n, 0, 0)
    for cx, cy, dx, dy, s in ((9, 17, -3, -6, 1), (22.6, 15, 3, -5, 1), (15.6, 14, 0, -7, 1.1), (5.6, 21, -2.4, -3, .8), (27, 21, 1.8, -3, .8)):
        put(img, (np.abs(x - np.floor(cx + dx * t)) < s) & (np.abs(y - np.floor(cy + dy * t)) < s), (.88, (.85, .85, .65, .45)[f]))
    return img


@fx('fog')
def fog():
    n = 64; x, y = grid(n, n); img = blank(n, n); rng = np.random.default_rng(9); e = np.full((n, n), 99.0)
    for cx, cy, rx, ry in ((0, 4, 25, 9), (-12, -2, 14, 8), (11, -4, 15, 9), (-2, -9, 11, 7), (-19, 6, 10, 6), (20, 7, 9, 6), (4, 11, 16, 6)):
        e = np.minimum(e, (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * ry)
    e = e + .9 * np.sin(x * .55) * np.sin(y * .7 + 1); inside = (np.abs(x) < 31) & (np.abs(y) < 31)
    for lim, a in ((1.5, .14), (-1.2, .28), (-4, .45), (-6.8, .65)):
        put(img, inside & (e < lim), (1, a))
    for cy, x0, x1 in ((14, -20, 6), (17, 4, 22), (-1, -26, -12), (-13, -4, 10)):   # torn horizontal wisps
        put(img, (np.abs(y - cy) < .6) & (x > x0) & (x < x1), (1, .28))
    return img


TONGUES = (                                                                    # per frame: x of the foot, height, belly width, bend of the tip (units of 16)
    ((7.6, 13.8, 4.3, 1.9), (3.7, 6.6, 2.0, -.8), (12.0, 9.0, 2.2, -.9)),
    ((8.0, 12.6, 4.5, .4), (4.0, 9.0, 2.2, .8), (12.2, 6.6, 2.0, 1.6)),
    ((8.4, 13.8, 4.3, -1.9), (4.0, 8.6, 2.2, .9), (12.3, 6.6, 2.0, .8)),
    ((8.0, 12.8, 4.5, -.6), (3.8, 6.4, 2.0, -1.6), (12.0, 9.2, 2.2, -.8)))
EMBERS = (((3, 5), (13, 3)), ((12, 6), (4, 3)), ((12, 4), (2, 6)), ((5, 2), (13, 5)))


def tongue(n, foot, h, w, bend, grow_=1.0):
    """Distance-like field of one flame: thin foot, belly at a quarter of the height, tip that bends away."""
    s = n / 16; x, y = grid(n, n, 0, 0); u = (n - 1.2 * s - y) / (h * s * grow_); ok = (u > 0) & (u < 1); q = np.clip(u, 0, 1)
    half = w * s * grow_ ** .5 * (1.62 * (q + .10) ** .5 * (1 - q) ** .95); mid = foot * s + s * bend * (.9 * np.sin(q * 2.2 * PI - .4) * q ** .7 + .9 * q ** 1.6); return np.where(ok, np.abs(x - mid) - half, 9)


def fire(n, f):
    img = blank(n, n); s = n / 16; T = TONGUES[f]; x, y = grid(n, n, 0, 0)
    put(img, np.minimum.reduce([tongue(n, *t) for t in T]) < 0, (.70, .85))
    put(img, np.minimum.reduce([tongue(n, t[0], t[1] * (.76 if i == 0 else .66), t[2] * (.74 if i == 0 else .6), t[3] * .8) for i, t in enumerate(T)]) < 0, (.87, 1))
    put(img, tongue(n, T[0][0], T[0][1] * .5, T[0][2] * .5, T[0][3] * .5) < 0, (1, 1))
    for i, (ex, ey) in enumerate(EMBERS[f]):
        put(img, (np.floor(x / s) == ex) & (np.floor(y / s) == ey) & (img[..., 3] == 0), (.87, (.85, .45)[i]))
    g = grid(n, n); img[(np.abs(g[0]) > n / 2 - 1) | (np.abs(g[1]) > n / 2 - 1)] = 0; return img


@fx('flame', 4)
def flame(f): return fire(16, f)


@fx('flame_big', 4)
def flame_big(f): return fire(32, f)


@fx('drop')
def drop():
    return art('''
        ................
        .......##.......
        .......##.......
        ......;oo;......
        ......;oo;......
        .....;oooo;.....
        .....;oooo;.....
        ....;#oooo+;....
        ....;#oooo+;....
        ....;##ooo+;....
        ....;##oo++;....
        ....;ooo+++;....
        .....;++++;.....
        ......;;;;......
        ................
        ................''', G)


@fx('splash', 4)
def splash(f):
    n = 32; img = blank(n, n); x, y = grid(n, n, 16, 27); al = (1, 1, .85, .65)[f]; rx = (4.4, 7, 10, 12.4)[f]; jets = ((-66, .60), (-38, .92), (-6, .84), (26, 1), (62, .66)); L = (9, 18, 20, 0)[f]
    tips = []
    for th, k in jets:
        t = np.radians(th); foot = (16 + rx * np.sin(t) * 1.05, 27 - 1.2 * np.cos(t)); e = (foot[0] + L * k * np.sin(t * .62), foot[1] - L * k * np.cos(t * .62)); tips.append((foot, e))
    if f < 3:
        for (a0, b0), (a1, b1) in zip(tips, tips[1:]):                             # thin wall of water between the jets, sagging in the middle
            q = (.72, .62, .34)[f]; P = lambda a, b, w: (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)      # noqa: E731
            c0, c1 = P(a0, b0, q), P(a1, b1, q); m = ((c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2 + L * .10); web = poly(n, n, [(a0[0], 28), c0, m, c1, (a1[0], 28)]); put(img, web, (.80, (.85, .85, .45)[f])); put(img, web & ~shift(web, 0, 1), (.92, (1, 1, .65)[f]))
        for i, (a, b) in enumerate(tips):
            if f < 2:
                put(img, stroke(n, n, [a, b], (1.3, 1.35)[f], .6) < 0, (1, 1)); put(img, np.hypot(x + 16 - b[0], y + 27 - b[1]) < (1.3, 1.75)[f], (1, 1))
            else:                                                                # jets tear off into drops
                m = (a[0] + (b[0] - a[0]) * .42, a[1] + (b[1] - a[1]) * .42); put(img, stroke(n, n, [a, m], 1.5, .5) < 0, (1, .85)); put(img, np.hypot(x + 16 - b[0], y + 27 - b[1]) < (1.6 if i % 2 else 1.2), (1, 1)); c = (a[0] + (b[0] - a[0]) * .68, a[1] + (b[1] - a[1]) * .68); put(img, (np.abs(x + 16 - c[0]) < .8) & (np.abs(y + 27 - c[1]) < .8), (1, .85))
    else:
        for cx, cy, z in ((3.5, 15, 1), (8, 10.5, 1.5), (14, 17, 1), (19.5, 8.5, 1.1), (23, 14, 1.5), (28, 17.5, 1)):
            put(img, (np.abs(x + 16 - cx) < z) & (np.abs(y + 27 - cy) < z), (1, .65)); put(img, (np.abs(x + 16 - cx) < z * .7) & (np.abs(y + 27 - cy - z) < z), (1, .65))
    r = np.hypot(x / (rx + 1.8), y / (1.7 + .35 * f)); put(img, (r < 1) & (y > -.4), (.86, al)); put(img, (r < 1.12) & (r > .74) & (y > 0), (1, al))
    g = grid(n, n); img[(np.abs(g[0]) > 15) | (np.abs(g[1]) > 15)] = 0; return img


@fx('bubble')
def bubble():
    return art('''
        ................
        .....::##::.....
        ...::######::...
        ..:##,,,,,,::...
        ..#,,##,,,,,,:..
        .:#,###,,,,,,::.
        .:#,##,,,,,,,,:.
        .##,,,,,,,,,,,:.
        .##,,,,,,,,,,,:.
        .:#,,,,,,,,,,::.
        .:#,,,,,,,,::#:.
        ..:,,,,,,,:##:..
        ...:,,,,::##:...
        ...:::######:...
        .....::::::.....
        ................''', G)


@fx('bubble_pop', 3)
def bubble_pop(f):
    return art(('''
        ................
        .....:##..#.....
        ...:##:....:#...
        ..##.........#..
        ..#...........:.
        .#..........::#.
        .#...........:#.
        ................
        .:............#.
        .#............#.
        .#.::........##.
        ..#:.........#..
        ..:#........##..
        ....#:...:##:...
        ......#..#:.....
        ................''', '''
        ................
        ......#....#....
        ..##..#....#....
        ...##........##.
        ............##..
        ................
        .##.............
        ..............#.
        ............###.
        .#..............
        ##..............
        ..............#.
        ...##.......##..
        ..##....#.......
        .......##...:...
        ................''', '''
        ................
        .......:....:...
        .#..............
        ............,.:.
        ................
        ................
        ................
        .:............,.
        ................
        ................
        ..............:.
        ................
        ................
        ..:.........#...
        .......:........
        ................''')[f].replace('##..............', '.#..............'), G)


@fx('foam')
def foam():
    n = 32; img = blank(n, n); x, y = grid(n, n, 0, 0)
    balls = [(16, 16, 6.2), (9.4, 14, 4.6), (22.8, 14.6, 4.8), (12, 21.6, 4.4), (20, 22, 4.6), (15, 9, 4), (21.4, 8.4, 2.8), (6.4, 20, 2.6), (26.6, 20.6, 2.4), (9.6, 7.6, 1.9), (25.8, 26, 1.6), (15.4, 27.2, 1.9), (4, 13, 1.2)]
    for cx, cy, r in sorted(balls, key=lambda b: b[2]):
        d = np.hypot(x - cx, y - cy); put(img, d < r, (.8, .85)); put(img, d < r - 1, (.92, .85)); put(img, (np.hypot(x - cx + r * .3, y - cy + r * .3) < r * .42), (1, 1))
    img[(np.abs(x - 16) > 15) | (np.abs(y - 16) > 15)] = 0; return img


@fx('sand_spray')
def sand_spray():
    n = 32; img = blank(n, n); x, y = grid(n, n, 16, 31); r = np.hypot(x, y); th = np.degrees(np.arctan2(x, -y)); rng = np.random.default_rng(12)
    reach = np.interp(th, [-80, -62, -50, -38, -26, -14, -3, 8, 20, 31, 43, 56, 70, 82], [6, 13, 11, 20, 17, 25, 20, 27, 21, 24, 15, 18, 9, 5]); m = (np.abs(th) < 82)
    put(img, m & (r < reach), (1, .45)); put(img, m & (r < reach * .80), (.92, .65)); put(img, m & (r < reach * .60), (.84, .85)); put(img, m & (r < reach * .36), (.74, 1))
    for i in range(20):                                                          # single grains ahead of the plume
        t = rng.uniform(-66, 66); q = float(np.interp(t, [-66, 0, 66], [15, 24, 15])) * rng.uniform(.86, 1.22); cx, cy = np.floor(q * np.sin(np.radians(t))) + .5, -np.floor(q * np.cos(np.radians(t))) - .5; z = 1.1 if i % 5 == 0 else .6; put(img, (x - cx > -.6) & (x - cx < z) & (y - cy > -.6) & (y - cy < z), (1, 1))
    g = grid(n, n); img[(np.abs(g[0]) > 15) | (np.abs(g[1]) > 15)] = 0; return img


# ---------------------------------------------------------------------------- things that fly about

@fx('feather')
def feather():
    return art('''
        ................
        ...........###..
        .........##oo#..
        .......##ooo#o..
        ......#oooo#o+..
        .....#oooo#oo+..
        ....#oooo#ooo+..
        ...#ooo+#ooo+...
        ...#oo.#ooo+....
        ...#oo#oo.+.....
        ...#o#oo++......
        ...##oo++.......
        ...#++..........
        ..#.............
        .#..............
        ................''', G)


@fx('paper', 4)
def paper(f):
    return art(('''
        ................
        ................
        ....#######.....
        ...#oooooo##....
        ...#oooooo###...
        ..#oo----oooo#..
        ..#ooooooooo#...
        ..#oo------o#...
        .#ooooooooo#....
        .#oo----oo#.....
        .+oooooooo#.....
        ..++oooooo#.....
        ....++oooo+.....
        ......++++......
        ................
        ................''', '''
        ................
        ................
        ................
        ....##..........
        ...#oo###.......
        ..#ooooo#####...
        ..+++ooooooo##..
        ....+++++ooooo#.
        .......++++oo+..
        ..........+++...
        ................
        ................
        ................
        ................
        ................
        ................''', '''
        ................
        .......##.......
        ......#oo##.....
        .....#ooooo##...
        .....#oo--ooo#..
        ....#ooooooo#...
        ....#oo---oo#...
        ...#+oooooo#....
        ...#++ooooo#....
        ..#++++ooo#.....
        ..++++++o#......
        ....++++#.......
        ......++........
        ................
        ................
        ................''', '''
        ................
        ................
        ................
        ................
        ..........###...
        ........##oo#...
        ..##..##oooo+...
        ..#o##ooooo+....
        ..+ooooo+++.....
        ...+oo++........
        ....++..........
        ................
        ................
        ................
        ................
        ................''')[f], G)


@fx('bread_crumb')
def bread_crumb():
    return art('''
        ................
        ................
        ................
        .....####.......
        ....#oooo##.....
        ...#oo+oooo#....
        ...#oooooo+o#...
        ..#oo+ooooooo-..
        ..#ooooo+oooo-..
        ..+oooooooo+o-..
        ...+oo+ooooo-...
        ....--oooo--....
        ......----......
        ................
        ................
        ................''', G)


@fx('popcorn')
def popcorn():
    return art('''
        ................
        .....###........
        ....#ooo##.##...
        ...#oooooo#oo#..
        ...#ooo#oooooo+.
        .##oo##ooo+ooo+.
        #ooo#ooooo+oo+..
        #ooooo+-+oooo#..
        +oooo+-x-+oooo#.
        .+oooo+-+oo+oo+.
        ..++o+oooo+oo+..
        ...+ooooo+oo+...
        ...+oooo+.++....
        ....++++........
        ................
        ................'''.replace('#ooo#ooooo+oo+..', '.#oo#ooooo+oo+..').replace('#ooooo+-+oooo#..', '.#oooo+-+oooo#..').replace('+oooo+-x-+oooo#.', '.+ooo+-x-+oooo#.'), G)


@fx('leaf_kelp', 3)
def leaf_kelp(f):
    return art(('''
        ................
        ............##..
        ..........##o#..
        .........#oo#+..
        ......#.#oo#+...
        .....#o#oo#oo+..
        .....+oo#oo+....
        ....#oo#oo+.....
        ..##oo#ooo+.....
        ..+oo#oo++......
        ...+#ooo+.......
        ...#oo++........
        ...#o+..........
        ..#+............
        .##.............
        ................''', '''
        ................
        ................
        ................
        ..........###...
        ........##ooo#..
        .......#oo##oo+.
        ......#oo+.#oo+.
        .##..#oo+...#+..
        .#oo#oo#+.......
        ..+oo#oo+.......
        ...+oooo+.......
        ....+++oo#......
        .......+oo#.....
        ........++......
        ................
        ................''', '''
        ................
        .....##.........
        ....#oo#........
        ....#oo+........
        ....+o+.........
        .....##.........
        ....#oo#........
        ...#o#oo#.......
        ...#oo#oo#......
        ...+oo#ooo+.....
        ....+oo#oo+.....
        .....+oo#oo#....
        ......+oo#o+....
        .......++oo#....
        .........+++....
        ................''')[f], G)


@fx('shell')
def shell():
    return art('''
        ................
        .....##.##......
        ...##oo#oo##....
        ..#oo#oo#oo+#...
        .#oo#oo+ooo+o#..
        .#o#ooo+oo+oo#..
        .#o#ooo+oo+oo+..
        ..#o#oo+oo+o+...
        ..#o#oo+o+oo+...
        ...#o#o+o+o+....
        ....#o#++o+.....
        .....#o+o+......
        ...###o++###....
        ...#oooooo++....
        ....++++++......
        ................'''.replace('....##.##......', '....##.##......'), G)


@fx('salt')
def salt():
    return art('''
        ................
        ................
        .......##.......
        .....######.....
        ...##########...
        ...o########+...
        ...ooo####+++...
        ...oooo#o++++...
        ...ooooo+++++...
        ...ooooo+++++...
        ...ooooo+++++...
        ....oooo++++....
        ......oo++......
        ................
        ................
        ................''', G)


@fx('moon_dust')
def moon_dust():
    return art('''
        ................
        ...........###..
        ...........#o+..
        ..::.......#++..
        ..::............
        .....,,,,,,,....
        .....,#####,....
        .....,#o##+,....
        .....,##oo+,.::.
        .#...,#oo#+,.::.
        .....,+++++,....
        .....,,,,,,,....
        ..##............
        ..#+.....::.....
        .........::..#..
        ................''', G)


# ---------------------------------------------------------------------------- shields and status signs

@fx('shield')
def shield():
    n = 64; x, y, r, a = polar(n); img = blank(n, n); m = r < 31; q = 13.0; line = np.zeros((n, n), bool); cap = line.copy()      # a bubble covered with fish scales, open in the middle so the hero stays visible
    for row in range(8, -9, -1):                                                  # from the bottom row up, the upper ones overlap
        for col in range(-5, 6):
            cx, cy = (col + (.5 if row % 2 else 0)) * q, row * 6.5 - 2; d = np.hypot(x - cx, (y - cy)); disc = d < 7.6; line[disc] = False; cap[disc] = False; line |= disc & (d >= 6.6) & (y > cy - 1); cap |= (d < 5.4) & (d > 4.2) & (y > cy + 1) & (x < cx - 1)
    put(img, m, (1, .14)); put(img, m & (r > 20.6), (1, .28)); put(img, m & line & (r > 16), (1, .28)); put(img, m & line & (r > 20.6), (1, .45)); put(img, m & line & (r > 25), (1, .65)); put(img, m & cap & (r > 22), (1, .45))
    put(img, (r < 31) & (r >= 30), (1, .65)); put(img, (r < 30) & (r >= 28), (1, 1)); put(img, (r < 28) & (r >= 26.6), (1, .45))
    th = np.degrees(np.arctan2(x, -y)); put(img, (np.abs(r - 22.6) < 1.4) & (th > -66) & (th < -26), (1, 1)); put(img, (np.abs(r - 22.6) < 1.4) & (th > -20) & (th < -13), (1, 1)); put(img, (np.abs(r - 24) < .9) & (th > 118) & (th < 150), (1, .65))
    return img


def sign(img):
    return outline(outline(img, (.12, .85)), (.12, .28))


BELL_SIGN = '''
    ..........##..........
    .........#oo+.........
    .........#oo+.........
    ........##oo++........
    ......##oooooo++......
    .....##oooooooo++.....
    .....#o#ooooooo++.....
    ....##o#ooooooo+-+....
    ....#o#oooooooo+-+....
    ....#o#oooooooo++-....
    ....#o#oooooooo++-....
    ....#o#oooooooo++-....
    ...##oooooooooo++-+...
    ...#o#ooooooooo++-+...
    ..##oooooooooooo++-+..
    .##ooooooooooooooo+-+.
    .++++++++++++++++++-+.
    .oooooooooooooooooo++.
    ..------------------..
    ........oooo+.........
    ........+oo++.........
    .........++...........'''


@fx('status_silence')
def status_silence():
    img = blank(32, 32); over(img, art(BELL_SIGN, G), 5, 5); x, y = grid(32, 32)
    d = np.abs(x - y) / 1.414; L = np.abs(x + y) / 1.414; img[(d < 2.6) & (L < 18)] = (.12, .12, .12, .85); put(img, (d < 1.3) & (L < 17), (1, 1)); img = sign(img); g = grid(32, 32); img[(np.abs(g[0]) > 15) | (np.abs(g[1]) > 15)] = 0; return img


@fx('status_stun')
def status_stun():
    n = 32; img = blank(n, n); x, y = grid(n, n, 16, 18); t = np.linspace(0, 1, 60)
    sp = [(16 + (1 + 10.5 * k) * np.cos(k * 4.4 * PI + .6), 19 + (1 + 10.5 * k) * .82 * np.sin(k * 4.4 * PI + .6)) for k in t]; sp = [(a_, b_ - .6) for a_, b_ in sp]; d = stroke(n, n, sp, 1.2, 1.6); put(img, d < 0, (.86, 1)); put(img, (d < 0) & (y < 0) & (x < 4), (1, 1))
    s = art('''
        ...##...
        ...##...
        ########
        .######.
        ..####..
        .######.
        .##..##.''', G)
    over(img, s, 2, 3); over(img, s, 21, 4); img = sign(img); g = grid(n, n); img[(np.abs(g[0]) > 15) | (np.abs(g[1]) > 15)] = 0; return img


SNAIL = '''
    ..................#...#.
    ..................#...#.
    ......######......o...o.
    ....##oooooo##....#o.#o.
    ...#ooo####ooo#...#ooo+.
    ..#ooo#oooo+ooo+.#ooooo+
    ..#oo#oo##o++oo+.#ooKoo+
    .#oo#oo#oo#o+ooo+#ooooo+
    .#oo#o#o++o+o+oo+#oooo+.
    .#oo#o#o+##o+ooo+#oooo+.
    .#ooo#oo+oo+oooo##ooo+..
    ..#oo+#oo++oooo+#oooo+..
    .##ooo+++ooooo+#oooo+...
    #oo##oooooooo+#oooo+....
    +ooooo######++ooooo+....
    .++oooooooooooooo++.....
    ...++++++++++++++.......'''


@fx('status_slow')
def status_slow():
    img = blank(32, 32); s = art(SNAIL, G); over(img, s, 4, 8); x, y = grid(32, 32, 0, 0)
    put(img, (np.abs(y - 27.5) < .6) & (((x > 3) & (x < 12)) | ((x > 15) & (x < 20)) | ((x > 23) & (x < 25))), (1, .65)); return sign(img)


@fx('status_mark')
def status_mark():
    img = blank(32, 32); over(img, art('''
        ......####......
        .....#o..o+.....
        .....#o..o+.....
        ......#oo+......
        .....######.....
        ....#oooooo+....
        ....++++++++....
        .....#ooo+......
        ....#oooo++.....
        ...#o#ooo+++....
        ..#oo#oooo+++...
        .#ooo#oooo++++..
        .#ooo#oooo+++-..
        .#ooo#oooo+++-..
        .+oooo#ooo++--..
        ..+ooo#ooo+--...
        ..+ooo#ooo+--...
        ...+ooo#oo--....
        ...+ooo#oo--....
        ....+oo#o--.....
        ....+oo#o--.....
        .....+o#o-......
        .....+oo--......
        ......+o-.......
        ......+--.......
        .......-........''', G), 8, 3)
    for sx, k in ((3, 0), (23, 1)):                                              # two ticks of a chart mark
        over(img, art('''
        ######
        ######''', G), sx, 15)
    return sign(img)


@fx('eye')
def eye():
    n = 32; x, y = grid(n, n, 16, 17); img = blank(n, n)
    m = (np.hypot(x, y - 9.4) < 17) & (np.hypot(x, y + 9.4) < 17); put(img, m, (1, 1)); put(img, m & (y < -4.4 + np.abs(x) * .22), (.8, 1)); r = np.hypot(x, y); put(img, m & (r < 6.6), (.58, 1)); put(img, m & (r < 5.6), (.74, 1)); put(img, m & (r < 5.6) & (y > 1), (.88, 1)); put(img, (np.abs(x) < 1.6) & (np.abs(y) < 5), (.12, .85)); put(img, (np.abs(x + 3) < 1) & (np.abs(y + 3) < 1), (1, 1))
    for t in (-52, -27, 0, 27, 52):
        u = np.radians(t); d = stroke(n, n, [(16 + 14.4 * np.sin(u) * .95, 17 - 10.6 * np.cos(u) * 1.0), (16 + 18 * np.sin(u), 17 - 15 * np.cos(u))], .85, .6); put(img, (d < 0) & (img[..., 3] == 0), (1, 1))
    img = sign(img); g = grid(n, n); img[(np.abs(g[0]) > 15) | (np.abs(g[1]) > 15)] = 0; return img


@fx('status_root')
def status_root():
    n = 64; x, y, r, a = polar(n); img = blank(n, n); N = 7; lines = []           # kelp that grows out of a ring and curls inwards
    put(img, r < 28, (1, .14))
    for i in range(N):
        b = i / N * 2 * PI; sg = 1
        pts = [(32 + rr * np.cos(b + w), 32 + rr * np.sin(b + w)) for rr, w in ((29, -.18), (26.4, .06), (22.4, .20), (18, .20), (14.4, .04), (13.4, -.18), (15, -.34), (17.2, -.30))]
        d = stroke(n, n, pts, 2.7, .9); put(img, (d < 1.1) & (r < 31), (.3, .45)); lines.append((d, b))
    for d, b in lines:
        put(img, (d < 0) & (r < 31), (.86, 1)); put(img, (d < -1.4), (1, 1))
        for rr, w, s in ((25, .30, 1.5), (20.6, -.02, 1.4)):                       # leaf buds
            q = np.hypot(x - rr * np.cos(b + w), y - rr * np.sin(b + w)); put(img, q < s, (1, .85))
    rope = (r > 27.2) & (r < 30.8); k = (a / (2 * PI) * 34 + (r - 29) * .22) % 1; put(img, rope, (.86, 1)); put(img, rope & (k < .34), (.6, 1)); put(img, rope & (k > .52) & (r > 28.2) & (r < 30), (1, 1)); return img


# ---------------------------------------------------------------------------- out

def main():
    bad = []
    for name, img in OUT.items():
        save(img, os.path.join(TEX, 'fx', name + '.png')); n = FRAMES[name]; h = img.shape[0] // n
        tiles = name in ('streak', 'beam_core', 'beam_soft', 'chalk_line', 'lightning_arc')
        for f in range(n):
            p = img[f * h:(f + 1) * h, :, 3]; e = max(p[0].max(), p[-1].max()) if name != 'lightning' else 0
            if not tiles:
                e = max(e, p[:, 0].max(), p[:, -1].max())
            if e > 0:
                bad.append(f'{name}#{f}')
        steps = set(np.round(img[..., 3], 2).ravel()) - set(A)
        if steps:
            bad.append(f'{name} alpha {steps}')
    items = [(k, to_image(v)) for k, v in OUT.items()]
    items.sort(key=lambda it: it[1].height // FRAMES[it[0]])
    sheet(items, os.path.join(PREVIEW, 'fx_sheet.png'), 4, 2100, frames_of=FRAMES)
    print(len(OUT), 'textures', 'PROBLEMS: ' + ', '.join(bad) if bad else 'ok')


if __name__ == '__main__':
    main()
