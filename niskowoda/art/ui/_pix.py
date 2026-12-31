"""Small pixel-art kit for 32x32 icons. Shapes are cut on the pixel grid (no anti-aliasing), light comes from the top left,
every surface is a 5-step hue-shifted ramp: 0 line, 1 shadow, 2 body, 3 light, 4 glint. Deterministic, no noise."""
import contextlib
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk.color import from_oklab, hexs, rgb, to_oklab          # noqa: E402

N, S = 32, 8
LIGHT = np.array([-0.58, -0.62, 0.53])
_g = (np.arange(N * S) + 0.5) / S
_FX, _FY = np.meshgrid(_g, _g)
_c = np.arange(N) + 0.5
_CX, _CY = np.meshgrid(_c, _c)


# ------------------------------------------------------------------ transform: draw in a straight local frame, place it tilted
_M = [np.array([[1.0, 0, 0], [0, 1.0, 0]])]


@contextlib.contextmanager
def at(x, y, rot=0.0, s=1.0, flip=False):
    """Local origin goes to (x, y), turned clockwise by rot degrees (y points down)."""
    a = math.radians(rot)
    c, n = math.cos(a) * s, math.sin(a) * s
    L = np.array([[c * (-1 if flip else 1), -n, x], [n * (-1 if flip else 1), c, y], [0, 0, 1]])
    P = np.vstack([_M[-1], [0, 0, 1]])
    _M.append((P @ L)[:2])
    try:
        yield
    finally:
        _M.pop()


def _loc(X, Y):
    M = np.vstack([_M[-1], [0, 0, 1]])
    I = np.linalg.inv(M)
    return I[0, 0] * X + I[0, 1] * Y + I[0, 2], I[1, 0] * X + I[1, 1] * Y + I[1, 2]


def fine():
    return _loc(_FX, _FY)


def cen():
    """Local coordinates of the 32x32 pixel centres."""
    return _loc(_CX, _CY)


def glob(p):
    return _M[-1] @ np.array([p[0], p[1], 1.0])


def light2():
    """Light direction in the local frame (points towards the lamp), z kept."""
    R = _M[-1][:, :2]
    v = np.linalg.inv(R) @ LIGHT[:2]
    v = v / np.linalg.norm(v) * np.hypot(*LIGHT[:2])
    return np.array([v[0], v[1], LIGHT[2]])


def cut(inside, k=0.5):
    return inside.reshape(N, S, N, S).mean((1, 3)) >= k


# ------------------------------------------------------------------ shapes -> bool masks
def poly(*pts, k=0.5):
    X, Y = fine()
    ins = np.zeros(X.shape, bool)
    n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        if y0 == y1:
            continue
        c = (y0 > Y) != (y1 > Y)
        ins ^= c & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
    return cut(ins, k)


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def ell(cx, cy, rx, ry=None, rot=0.0):
    ry = rx if ry is None else ry
    X, Y = fine()
    a = math.radians(rot)
    u = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a)
    v = -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
    return cut((u / rx) ** 2 + (v / ry) ** 2 <= 1)


def spline(pts, n=14):
    """Catmull-Rom through the points."""
    P = [np.array(p, float) for p in pts]
    if len(P) < 3:
        return P
    Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def _path(pts, X, Y):
    """Distance to a polyline and position 0..1 along it, signed side."""
    P = [np.array(p, float) for p in pts]
    seg = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]
    tot = max(sum(seg), 1e-6)
    D, T, SD = np.full(X.shape, 1e9), np.zeros(X.shape), np.zeros(X.shape)
    acc = 0.0
    for a, b, l in zip(P, P[1:], seg):
        if l < 1e-6:
            continue
        d = (b - a) / l
        u = np.clip((X - a[0]) * d[0] + (Y - a[1]) * d[1], 0, l)
        ex, ey = X - a[0] - d[0] * u, Y - a[1] - d[1] * u
        r = np.hypot(ex, ey)
        m = r < D
        D[m], T[m] = r[m], ((acc + u) / tot)[m]
        SD[m] = (d[0] * ey - d[1] * ex)[m]
        acc += l
    return D, T, SD


def _w(w, t):
    if callable(w):
        return w(t)
    if isinstance(w, (tuple, list)):
        xs = np.linspace(0, 1, len(w))
        return np.interp(t, xs, w)
    return w


def stroke(pts, w=2.0, curve=False):
    """Line with round ends. w = width, or a list of widths along the line, or f(t)."""
    pts = spline(pts) if curve else pts
    X, Y = fine()
    D, T, _ = _path(pts, X, Y)
    return cut(D <= _w(w, T) / 2)


def ring(cx, cy, r, w=2.0, a0=0.0, a1=360.0, ry=None):
    """Arc. Angles in degrees, 0 = right, 90 = down."""
    X, Y = fine()
    k = 1.0 if ry is None else ry / r
    dx, dy = X - cx, (Y - cy) / k
    R = np.hypot(dx, dy)
    A = np.degrees(np.arctan2(dy, dx))
    on = (A - a0) % 360 <= (a1 - a0) if a1 - a0 < 360 else np.ones(X.shape, bool)
    t = ((A - a0) % 360) / max(a1 - a0, 1e-6)
    return cut((np.abs(R - r) <= _w(w, np.clip(t, 0, 1)) / 2) & on)


def star(cx, cy, r1, r0, n=5, rot=-90.0):
    p = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n)
        r = r1 if i % 2 == 0 else r0
        p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return poly(*p)


def pix(*pts):
    """Single pixels, local coordinates."""
    m = np.zeros((N, N), bool)
    for p in pts:
        x, y = glob((p[0] + .5, p[1] + .5)) if len(_M) > 1 else (p[0] + .5, p[1] + .5)
        if 0 <= x < N and 0 <= y < N:
            m[int(y), int(x)] = True
    return m


def hair(*pts, curve=False):
    """One-pixel line without corners."""
    P = spline(pts) if curve else pts
    P = [glob(p) for p in P]
    cells = []
    for a, b in zip(P, P[1:]):
        n = int(max(abs(b - a)) * 4) + 1
        for t in np.linspace(0, 1, n + 1):
            c = tuple(np.floor(a + (b - a) * t).astype(int))
            if not cells or cells[-1] != c:
                cells.append(c)
    i = 1
    while i < len(cells) - 1:                                       # drop the elbow of every L step
        (x0, y0), (x1, y1), (x2, y2) = cells[i - 1:i + 2]
        if abs(x2 - x0) == 1 and abs(y2 - y0) == 1 and (x1 == x0 or y1 == y0):
            cells.pop(i)
        else:
            i += 1
    m = np.zeros((N, N), bool)
    for x, y in cells:
        if 0 <= x < N and 0 <= y < N:
            m[y, x] = True
    return m


def move(m, dx, dy):
    out = np.zeros_like(m)
    x0, x1, y0, y1 = max(dx, 0), min(N + dx, N), max(dy, 0), min(N + dy, N)
    out[y0:y1, x0:x1] = m[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
    return out


def grow(m, diag=True):
    o = m | move(m, 1, 0) | move(m, -1, 0) | move(m, 0, 1) | move(m, 0, -1)
    if diag:
        o |= move(m, 1, 1) | move(m, -1, 1) | move(m, 1, -1) | move(m, -1, -1)
    return o


def shrink(m, diag=False):
    return ~grow(~m, diag)


# ------------------------------------------------------------------ light -> level 0..1 arrays (0.5 = body colour)
def _lam(nx, ny, nz):
    l = light2()
    d = nx * l[0] + ny * l[1] + nz * l[2]
    return 0.50 + (d - 0.45) * 0.62


def ball(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    X, Y = cen()
    nx, ny = (X - cx) / rx, (Y - cy) / ry
    r2 = nx ** 2 + ny ** 2
    k = np.where(r2 > 1, 1 / np.sqrt(np.maximum(r2, 1e-9)), 1)
    nx, ny = nx * k, ny * k
    return _lam(nx, ny, np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1)))


def tube(pts, w, curve=False):
    """Round bar along a line."""
    pts = spline(pts) if curve else pts
    X, Y = cen()
    D, T, SD = _path(pts, X, Y)
    a, b = np.array(pts[0], float), np.array(pts[-1], float)
    t = np.clip(SD / np.maximum(_w(w, T) / 2, .4), -1, 1)
    if len(pts) == 2:
        d = (b - a) / np.linalg.norm(b - a)
        nx, ny = -d[1] * t, d[0] * t
    else:                                                          # local tangent from the nearest segment
        P = [np.array(p, float) for p in pts]
        nx, ny = np.zeros(X.shape), np.zeros(X.shape)
        best = np.full(X.shape, 1e9)
        for p, q in zip(P, P[1:]):
            l = np.linalg.norm(q - p)
            if l < 1e-6:
                continue
            d = (q - p) / l
            u = np.clip((X - p[0]) * d[0] + (Y - p[1]) * d[1], 0, l)
            r = np.hypot(X - p[0] - d[0] * u, Y - p[1] - d[1] * u)
            m = r < best
            best[m] = r[m]
            nx[m], ny[m] = (-d[1] * t)[m], (d[0] * t)[m]
    return _lam(nx, ny, np.sqrt(np.clip(1 - t ** 2, 0, 1)))


def lin(a, b, la=0.75, lb=0.3):
    """Straight gradient from point a to point b."""
    X, Y = cen()
    d = np.array(b, float) - np.array(a, float)
    t = ((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d)
    return la + (lb - la) * np.clip(t, 0, 1)


def flat(v=0.5):
    return np.full((N, N), float(v))


def bevel(m, base=0.5, hi=0.2, lo=0.2):
    """Lit upper-left rim, dark lower-right rim. base may be a level array."""
    up = m & ~(move(m, 1, 0) & move(m, 0, 1))
    dn = m & ~(move(m, -1, 0) & move(m, 0, -1))
    out = np.array(np.broadcast_to(base, (N, N)), float)
    out[up & ~dn] += hi
    out[dn & ~up] -= lo
    return out


def tidy(idx, m, rounds=2):
    """Isolated pixels of a tone join their neighbours."""
    idx = idx.copy()
    for _ in range(rounds):
        P = np.pad(idx, 1, constant_values=-1)
        Q = np.pad(m, 1)
        nb = [(P[1:-1, :-2], Q[1:-1, :-2]), (P[1:-1, 2:], Q[1:-1, 2:]), (P[:-2, 1:-1], Q[:-2, 1:-1]), (P[2:, 1:-1], Q[2:, 1:-1])]
        same = sum(((p == idx) & q).astype(int) for p, q in nb)
        cnt = sum(q.astype(int) for _, q in nb)
        lone = m & (same == 0) & (cnt >= 2)
        if not lone.any():
            break
        v = np.stack([np.where(q, p, -9) for p, q in nb], -1)
        for y, x in np.argwhere(lone):
            c = [k for k in v[y, x] if k >= 0]
            idx[y, x] = max(sorted(set(c)), key=c.count)
    return idx


# ------------------------------------------------------------------ colour
class R:
    """Five steps, dark to light."""

    def __init__(self, *c):
        self.c = np.array([rgb(x) for x in c], np.uint8)

    def __getitem__(self, i):
        return hexs(self.c[i])

    def mix(self, col, t):
        q = to_oklab(rgb(col))
        return R(*[from_oklab(to_oklab(c) * (1 - t) + q * t) for c in self.c])


def mix(a, b, t):
    return hexs(from_oklab(to_oklab(rgb(a)) * (1 - t) + to_oklab(rgb(b)) * t))


class Icon:
    def __init__(self, out='#241a2b', line=None):
        self.col = np.zeros((N, N, 3), np.uint8)
        self.on = np.zeros((N, N), bool)            # subject
        self.a = np.full((N, N), 255, np.uint8)     # alpha of the subject (glass, smoke) over the background
        self.fx = []                                # soft things under the subject, no outline
        self.over = []
        self.out = out

    # -- painting
    def part(self, m, ramp, lv=0.5, line=True, alpha=255, rim=None, tidyup=True, within=None):
        """One surface. line=True separates it from what lies underneath with a dark contour."""
        if within is not None:
            m = m & within
        if rim:
            lv = bevel(m, lv, *rim)
        idx = np.clip((np.broadcast_to(lv, (N, N)) * 5).astype(int), 0, 4)
        if tidyup:
            idx = tidy(idx, m)
        if line is not False:
            r = grow(m, False) & ~m & self.on
            if within is not None:
                r &= within
            self.col[r] = rgb(ramp[0] if line is True else line)
            self.a[r] = 255
        self.col[m] = ramp.c[idx[m]]
        self.on |= m
        self.a[m] = alpha
        return m

    def dot(self, m, c):
        """Exact colour on top, becomes subject."""
        self.col[m] = rgb(c)
        self.on |= m
        self.a[m] = 255

    def ink(self, m, c):
        """Exact colour, only where the subject already is."""
        m = m & self.on
        self.col[m] = rgb(c)

    def tone(self, m, c, t=0.5):
        m = m & self.on
        q = to_oklab(rgb(c))
        self.col[m] = from_oklab(to_oklab(self.col[m]) * (1 - t) + q * t)

    def erase(self, m):
        self.on &= ~m

    def stamp(self, x, y, art, pal):
        for j, row in enumerate(art.strip('\n').split('\n')):
            for i, ch in enumerate(row):
                if ch in pal and 0 <= x + i < N and 0 <= y + j < N:
                    c = pal[ch]
                    if c is None:
                        self.on[y + j, x + i] = False
                    else:
                        self.col[y + j, x + i] = rgb(c)
                        self.on[y + j, x + i] = True
                        self.a[y + j, x + i] = 255

    def under(self, m, c, t=1.0):
        """Flat shape on the background, behind everything and without outline."""
        self.fx.append((m, rgb(c), t))

    def top(self, m, c, t=1.0):
        """Flat shape over everything, without outline (spray, glints outside the subject)."""
        self.over.append((m, rgb(c), t))

    # -- finish
    def compose(self, bg=None, heavy=True):
        """bg: (32,32,3) or None for a transparent item."""
        img = np.zeros((N, N, 4), float)
        if bg is not None:
            img[..., :3], img[..., 3] = bg, 255
        for m, c, t in self.fx:
            if bg is None:
                img[m, :3], img[m, 3] = c, 255 * t
            else:
                img[m, :3] = from_oklab(to_oklab(img[m, :3]) * (1 - t) + to_oklab(c) * t)
        ol = grow(self.on, True) & ~self.on
        if heavy:                                               # the line is heavier away from the light
            ol |= (move(grow(self.on, False), 1, 1)) & ~self.on
        if bg is not None:
            sh = move(ol | self.on, 1, 1) & ~(ol | self.on)
            img[sh, :3] = from_oklab(to_oklab(img[sh, :3]) * 0.55 + to_oklab(rgb(self.out)) * 0.45)
        img[ol, :3], img[ol, 3] = rgb(self.out), 255
        a = (self.a[..., None] / 255.0)
        base = np.where(img[..., 3:] > 0, img[..., :3], 0) if bg is not None else img[..., :3]
        s = self.on
        if bg is None:
            img[s, :3], img[s, 3] = self.col[s], self.a[s]
        else:
            img[s, :3] = (self.col * a + base * (1 - a))[s]
        for m, c, t in self.over:
            if bg is None:
                img[m, :3], img[m, 3] = c, 255
            else:
                img[m, :3] = from_oklab(to_oklab(img[m, :3]) * (1 - t) + to_oklab(c) * t)
        return Image.fromarray(img.round().clip(0, 255).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ materials
COPPER = R('#4a1d22', '#8a3f2c', '#c56b3c', '#eb9f62', '#ffdcae')
PATINA = R('#143a3d', '#23625c', '#3f9480', '#7cc7a6', '#cdf0d0')
BRASS = R('#3d2620', '#7a5228', '#b38a3e', '#dcbb68', '#fbeeb6')
IRON = R('#1c1a26', '#33323f', '#535563', '#838894', '#c9d0d3')
STEEL = R('#2a2c3d', '#59617a', '#8f9cae', '#c6d1d6', '#f5f7ee')
BONE = R('#4b3540', '#9b7f70', '#d8c3a0', '#f2e4c4', '#fffaea')
WOOD = R('#3a2028', '#6b4030', '#9c6a42', '#c99a64', '#eccd98')
ROPE = R('#47302c', '#8a6442', '#c39b66', '#e6cb95', '#fbedc8')
LINEN = R('#4e4048', '#9c8a7e', '#d3c5ac', '#eee5cf', '#fffcf0')
WATER = R('#16355a', '#2374a0', '#3fabc9', '#8adbe0', '#e8fdf6')
EMBER = R('#3a0c1e', '#7c1726', '#b92d28', '#ee7a34', '#ffd48c')
BASALT = R('#1d1a29', '#39364a', '#5c5a6c', '#8a8a96', '#bdbfbe')
STONE = R('#2d2c3a', '#5a5b69', '#8b8e95', '#b9bdb9', '#e6e7da')
MINT = R('#1f4a4b', '#4b9a86', '#8fd3b6', '#c1edcf', '#f0fde9')
CHOCO = R('#2b151d', '#552e2b', '#84503c', '#b07c58', '#dcb48a')
CREAM = R('#5c4148', '#b8977f', '#e9d3ab', '#fbeecd', '#fffcee')
CRUST = R('#4a2220', '#935029', '#cc8640', '#ecb768', '#fbe2a6')
FLAME = R('#0f4a50', '#1f8f82', '#4fcfae', '#a5f0cc', '#f0ffee')          # Kafel's sea-wood fire
SMOKE = R('#3d3146', '#74657a', '#a99ba6', '#d3c8c8', '#f3ece2')
PLUM = R('#2a1628', '#53304a', '#84516a', '#b17f8c', '#dbb6b2')
CLOTHR = R('#451c26', '#823a38', '#b8645a', '#d9958a', '#f2cbb8')         # Bolko's washed-out red
LEATHER = R('#33191c', '#663a28', '#98603a', '#c38d58', '#e9c48c')
GLASS = R('#175058', '#2f8f92', '#6cc7be', '#b7ecdc', '#fbfff4')
KELP = R('#1f2c1e', '#44562f', '#75823f', '#a8ad5b', '#dcd894')
OLIVE = R('#2a2b22', '#54563c', '#828159', '#aeab7d', '#dad5ab')
SOIL = R('#2f1b20', '#5d3a30', '#8c5d42', '#b5855a', '#dbb385')
GRASS = R('#16332f', '#2a6450', '#4b9668', '#8cc67e', '#d6eda8')          # sea-grass turf
PAPERB = R('#120d1c', '#231a30', '#3a2c4a', '#5b4a6c', '#8b7a98')         # Zefka's black sheet
FUCH = R('#4b0f3c', '#8f1f62', '#cf3f8c', '#ee86b4', '#ffd3e0')
LIME = R('#2e4a14', '#5f8a1c', '#a2cc34', '#d3ec78', '#f8ffd0')
GRAPH = R('#16161f', '#2f303b', '#4d4f5a', '#7f838b', '#c2c7c4')
VERD = R('#0b1f1f', '#17403a', '#2f6a58', '#5e9c7c', '#a6cfa4')           # Glusza's bell
RUBBER = R('#1a2a26', '#2c5342', '#4b8560', '#84b984', '#d2ecb4')
AMBER = R('#5a2412', '#b05a14', '#ee9c22', '#ffcf55', '#fff6c0')
MOON = R('#5c5c78', '#a4a6b4', '#d6d6cc', '#f1efdd', '#fffef4')
SKIN = R('#5a2a2a', '#ab6a50', '#dd9f78', '#f4c9a0', '#ffecd0')
CORK = R('#46291f', '#8a5b3a', '#bd8a58', '#dfb884', '#f6e0b6')
RUST = R('#3a1a1c', '#78382a', '#ad5b34', '#d58d52', '#f2c694')
JELLY = R('#3a1746', '#7a2f78', '#b85a9f', '#e59cc0', '#ffe0ea')
SAND = R('#5a4338', '#b0906a', '#dbbf90', '#f3e1b8', '#fff7de')
WINE = R('#2f0f22', '#642440', '#9a3f5a', '#c9708a', '#f0b8c0')
