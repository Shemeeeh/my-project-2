#!/usr/bin/env python3
"""UI art: assets/niskowoda/textures/gui/<name>.png and icon.png. Run it, then look at art/preview/ui_sheet.png.

Materials: wet dark timber, ivory salt enamel, verdigris bronze, rope, painted running waves. Light comes from the upper left.
One texel is one GUI pixel. Every text well is dark, so light text with a shadow works everywhere.
LAYOUT below holds the inner rectangles (x, y, w, h) the code should draw into.
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fx'))
from px import *                                                                 # noqa: E402,F403

TIM = ['#14121a', '#1e1a22', '#28232a', '#342c30', '#443836', '#584840', '#705e50', '#8f7c68']
WET = ['#33404a', '#4d606a', '#7d949b']
IVO = ['#4b4452', '#857a78', '#b1a493', '#d2c6ae', '#e8dfc8', '#f7f1df']
BRZ = ['#1f1a1e', '#3d2f28', '#604a33', '#876c45', '#b0935f', '#d8c390']
VER = ['#15252a', '#234240', '#38645d', '#578c7e', '#87b8a5', '#c0dfcd']
ROPE = ['#2a2122', '#554336', '#826b50', '#ab936f', '#d2bd95']
SEA = ['#101f28', '#19333f', '#26505c', '#3f7a83', '#7db0b0', '#c2dcd8']
AMB = ['#4a1c0e', '#8e3f10', '#cf6f18', '#f3a02c', '#ffcf5c', '#fff1b4']
WINE = ['#30121d', '#5f2133', '#943a4a', '#c06a6a', '#e8b3a0']
KELP = ['#18221a', '#2c3f28', '#4c6a40', '#7f9c5e', '#bccb8e']
MOON = ['#6d7484', '#9fa5ac', '#cfd0ca', '#efebdb', '#fffbea']
INK = '#0f0d14'

OUT, LAYOUT = {}, {}


def ui(name_, **layout):
    def deco(fn):
        OUT[name_] = fn
        if layout:
            LAYOUT[name_] = layout
        return fn
    return deco


# ---------------------------------------------------------------------------- materials

def blobs(w, h, scale, share, seed):
    """Calm patches (value noise, thresholded), never single pixels."""
    rng = np.random.default_rng(seed); gw, gh = int(w / scale) + 3, int(h / scale) + 3; g = rng.random((gh, gw)); y, x = np.mgrid[0:h, 0:w]; fx_, fy_ = x / scale, y / scale; ix, iy = fx_.astype(int), fy_.astype(int); u, v = fx_ - ix, fy_ - iy; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
    n = (g[iy, ix] * (1 - u) + g[iy, ix + 1] * u) * (1 - v) + (g[iy + 1, ix] * (1 - u) + g[iy + 1, ix + 1] * u) * v; return n > np.quantile(n, 1 - share) if 0 < share < 1 else np.full((h, w), share >= 1)


def forge(img, mask, seed=1, mid=3, ramp=None, patina=.62, line=INK, soft=False):
    """Turns a shape into beaten bronze (or any ramp): bright upper left edge, dark lower right edge, patches of verdigris, dark contour."""
    h, w = mask.shape; idx = np.full((h, w), mid); tl = mask & ~(shift(mask, 0, 1) & shift(mask, 1, 0)); br = mask & ~(shift(mask, 0, -1) & shift(mask, -1, 0)); idx[br] = mid - 1; idx[tl] = mid + 1
    if line:
        put(img, grow(mask) & ~mask, line)
    if ramp is not None:
        for k in range(len(ramp)):
            put(img, mask & (np.clip(idx, 0, len(ramp) - 1) == k), ramp[k])
        return img
    pat = blobs(w, h, 5, patina, seed)
    for k in range(6):
        put(img, mask & ~pat & (np.clip(idx, 0, 5) == k), BRZ[k]); put(img, mask & pat & (np.clip(idx, 0, 5) == k), VER[k])
    return img


def rect(w, h, x, y, rw, rh, cut=0):
    m = np.zeros((h, w), bool); m[max(y, 0):y + rh, max(x, 0):x + rw] = True
    if cut:
        yy, xx = np.mgrid[0:h, 0:w]; dx = np.minimum(xx - x, x + rw - 1 - xx); dy = np.minimum(yy - y, y + rh - 1 - yy); m &= dx + dy >= cut
    return m


def timber(w, h, seed=1, plank=(10, 13), base=2, joints=True, sheen=True, nails=True):
    """Wet dark planks. Calm: long grain, few steps, so text stays readable on it."""
    rng = np.random.default_rng(seed); img = blank(w, h); y = 0; row = 0
    while y < h:
        ph = int(rng.integers(plank[0], plank[1] + 1)); ph = h - y if h - y - ph < plank[0] * .6 else ph; b = base + (1 if row % 2 == 0 else 0); y1 = min(h, y + ph)
        img[y:y1] = hx(TIM[b])
        for _ in range(max(1, int(ph * w / 420))):                               # grain: long runs that step once by a pixel
            r = int(rng.integers(2, max(3, ph - 2))); x = int(rng.integers(-10, w)); L = int(rng.integers(14, 46)); st = int(rng.integers(5, L - 4)); d = -1 if rng.random() < .62 else 1; dy = int(rng.choice([-1, 1]))
            for i in range(L):
                yy = y + r + (dy if i > st else 0)
                if 0 <= x + i < w and y < yy < y1 - 1:
                    img[yy, x + i] = hx(TIM[b + d])
        img[y, :] = hx(TIM[b + 1]); img[y1 - 1, :] = hx(TIM[0])
        if y1 - 2 > y:
            img[y1 - 2, :] = hx(TIM[b - 1])
        for _ in range(max(1, w // 90)):                                         # gaps in the lit edge
            x = int(rng.integers(0, w)); L = int(rng.integers(6, 18)); img[y, x:x + L] = hx(TIM[b])
        if joints and w > 60:
            for x in [int(rng.integers(18, w - 18)) for _ in range(max(1, w // 170))]:
                img[y:y1 - 1, x] = hx(TIM[0]); img[y:y1 - 1, min(w - 1, x + 1)] = hx(TIM[b + 1])
                if nails:
                    for nx in (x - 4, x + 5):
                        if 1 < nx < w - 2:
                            c = y + ph // 2 - 1; img[c:c + 2, nx:nx + 2] = hx(TIM[0]); img[c, nx] = hx(WET[1])
        if sheen:                                                                # water still lies on the upper edges
            for _ in range(max(1, w // 110)):
                x = int(rng.integers(2, max(3, w - 14))); L = int(rng.integers(4, 13)); img[y, x:x + L] = hx(WET[0]); img[y, x + 1:x + max(2, L // 2)] = hx(WET[1])
        y += ph; row += 1
    return img


def recess(img, x, y, w, h, fill=None, deep=1, cut=0):
    """A well sunk into the board: dark, shadow along the top and left, thin light on the lower lip."""
    H, W = img.shape[:2]; m = rect(W, H, x, y, w, h, cut); lip = (shift(m, 1, 1) | shift(m, 0, 1) | shift(m, 1, 0)) & ~m; up = (shift(m, -1, -1) | shift(m, 0, -1) | shift(m, -1, 0)) & ~m; put(img, up & (img[..., 3] > 0), TIM[0]); put(img, lip & (img[..., 3] > 0), TIM[4])
    put(img, m, fill or TIM[1]); put(img, m & ~(shift(m, 0, deep) & shift(m, deep, 0)), INK); return m


ROPE_H = [(3, 4, 3, 1), (4, 3, 1, 2), (2, 1, 2, 3), (1, 1, 2, 1)]                 # rows of a 4 pixel rope, period 4, twisting down to the right


def rope_px(i, k, thick=4):
    """Rope tone at position i along and k across."""
    return ROPE_H[k if thick == 4 else (0, 1, 3)[k]][(i - k) % 4]


def rope(img, x0, y0, x1, y1, thick=4, line=True):
    """Straight horizontal or vertical rope with contour."""
    H, W = img.shape[:2]; hor = y0 == y1; n = abs(x1 - x0) if hor else abs(y1 - y0)
    for i in range(n):
        for k in range(-1 if line else 0, thick + (1 if line else 0)):
            x, y = (x0 + i, y0 + k) if hor else (x0 + k, y0 + i)
            if 0 <= x < W and 0 <= y < H:
                img[y, x] = hx(INK) if k in (-1, thick) else hx(ROPE[rope_px(i, k, thick)])
    return img


WAVE = '''
    ...###....
    ..#...#...
    .##.#.#...
    .##..##...
    ###......#
    ####....##
    ##########'''


def waves(img, x, y, n, col=SEA[3], deep=SEA[2], flip=False):
    """Painted running waves, 10x7 each."""
    a = art(WAVE, {'#': col}, flip); H = a.shape[0]
    for i in range(n):
        over(img, a, x + i * 10, y)
    if deep:
        z = np.zeros(img.shape[:2], bool); z[y + H - 1:y + H, x:x + n * 10] = True; put(img, z & (img[..., 3] > 0), deep)
    return img


def enamel(w, h, seed=3, chips=True):
    """Ivory salt enamel on iron: gloss on the upper edge, a few chips on the border, no crackle noise."""
    img = blank(w, h); img[:] = hx(IVO[4]); img[0] = hx(IVO[5]); img[:, 0] = hx(IVO[5]); img[-1] = hx(IVO[2]); img[:, -1] = hx(IVO[2]); img[-2, 1:-1] = hx(IVO[3]); rng = np.random.default_rng(seed)
    if chips:
        for _ in range(max(1, (w + h) // 60)):
            side = rng.integers(0, 2); x = int(rng.integers(3, w - 5)); y = 0 if side else h - 1; L = int(rng.integers(2, 5)); img[y, x:x + L] = hx(BRZ[1]); yy = 1 if side else h - 2; img[yy, x:x + max(1, L - 1)] = hx(IVO[1])
    return img


def bracket(w, h, a, b, t=4, x=0, y=0, fx=False, fy=False):
    """Corner fitting: an L with arms a, b, thickness t, and a drop shaped end on both arms."""
    m = np.zeros((h, w), bool)
    L = np.zeros((max(a, b) + 2, max(a, b) + 2), bool); L[0:t, 0:a] = True; L[0:b, 0:t] = True; L[0:t + 2, 0:t + 2] = True; L[t + 2, 0:t + 1] = True; L[0:t + 1, t + 2] = True
    L[0, 0] = False; L[t - 1, a - 1] = False; L[0, a - 1] = False; L[b - 1, t - 1] = False; L[b - 1, 0] = False
    if fx:
        L = L[:, ::-1]
    if fy:
        L = L[::-1]
    n = L.shape[0]; X = w - n - x if fx else x; Y = h - n - y if fy else y; m[Y:Y + n, X:X + n] |= L; return m


def rivet(img, x, y, ramp=None, seed=0):
    r = ramp or BRZ; img[y:y + 2, x:x + 2] = hx(r[2]); img[y, x] = hx(r[5]); img[y + 1, x + 1] = hx(r[1]); return img


def fittings(img, a=12, b=12, t=4, seed=5, inset=0, rivets=True):
    """Four bronze corner fittings."""
    H, W = img.shape[:2]
    for i, (fx_, fy_) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        m = bracket(W, H, a, b, t, inset, inset, fx_, fy_); forge(img, m, seed + i)
        if rivets:
            rx = W - inset - t if fx_ else inset + t - 2; ry = H - inset - t if fy_ else inset + t - 2; rivet(img, rx, ry)
    return img


def clip_corners(img, c):
    H, W = img.shape[:2]; img[~rect(W, H, 0, 0, W, H, c)] = 0; return img


def edge(img, spec, cut=0):
    """Frame of one pixel rings from the outside in: (light, dark) colours for the lit and the shaded sides."""
    H, W = img.shape[:2]
    for k, (li, da) in enumerate(spec):
        o = rect(W, H, k, k, W - 2 * k, H - 2 * k, max(0, cut - k)); i = rect(W, H, k + 1, k + 1, W - 2 * k - 2, H - 2 * k - 2, max(0, cut - k - 1)); ring = o & ~i; yy, xx = np.mgrid[0:H, 0:W]; lit = (yy - k + xx - k) < min(W, H) - k; lit = (np.minimum(yy, xx) - k) <= (np.minimum(H - 1 - yy, W - 1 - xx) - k)
        put(img, ring & lit, li); put(img, ring & ~lit, da)
    return img


def tint(img, col, k):
    c = hx(col)[:3]; img = img.copy(); img[..., :3] = img[..., :3] * (1 - k) + c * k; return img


def gain(img, k):
    img = img.copy(); img[..., :3] = np.clip(img[..., :3] * k, 0, 1); return img


# ---------------------------------------------------------------------------- small frames (centre is transparent)

def ring_frame(n, border, seed, kind):
    """Square frame, `border` pixels wide, chamfered. kind picks the metal or enamel."""
    img = blank(n, n); full = rect(n, n, 0, 0, n, n, 2); hole = rect(n, n, border, border, n - 2 * border, n - 2 * border); body = rect(n, n, 1, 1, n - 2, n - 2, 2) & ~rect(n, n, border - 1, border - 1, n - 2 * border + 2, n - 2 * border + 2)
    put(img, full & ~hole, INK); lip = rect(n, n, border - 1, border - 1, n - 2 * border + 2, n - 2 * border + 2, 1) & ~hole; yy, xx = np.mgrid[0:n, 0:n]; lit = xx + yy > n - 1      # the inner bevel looks the other way
    if kind == 'bronze':
        forge(img, body, seed, line=None, patina=.7); pat = blobs(n, n, 5, .7, seed); put(img, lip & lit & pat, VER[2]); put(img, lip & lit & ~pat, BRZ[2]); put(img, lip & ~lit, VER[1]); put(img, lip & ~lit & ~pat, BRZ[1])
    elif kind == 'enamel':
        forge(img, body, seed, 4, IVO, line=None); put(img, lip & lit, IVO[2]); put(img, lip & ~lit, IVO[1])
    return img


@ui('frame_ability', icon=(3, 3, 30, 30))
def frame_ability():
    n = 36; img = ring_frame(n, 3, 4, 'bronze')
    for cx, cy in ((0, 0), (n - 4, 0), (0, n - 4), (n - 4, n - 4)):              # worn corner caps
        m = rect(n, n, cx + (1 if cx == 0 else 0), cy + (1 if cy == 0 else 0), 3, 3) & rect(n, n, 1, 1, 34, 34, 2) & ~rect(n, n, 3, 3, 30, 30); forge(img, m, 1, 4, BRZ, line=None)
    for a, b in ((16, 1), (16, 34), (1, 16), (34, 16)):                          # ivory pearl in the middle of every side
        if b in (1, 34):
            img[b, a:a + 4] = hx(IVO[4]); img[b, a] = hx(INK); img[b, a + 3] = hx(INK); img[b, a + 1] = hx(IVO[5])
        else:
            img[b:b + 4, a] = hx(IVO[4]); img[b, a] = hx(INK); img[b + 3, a] = hx(INK); img[b + 1, a] = hx(IVO[5])
    return img


@ui('frame_ability_ult', icon=(3, 3, 30, 30))
def frame_ability_ult():
    n = 36; img = ring_frame(n, 3, 4, 'enamel')
    for x in range(6, 30):                                                       # painted waves on the enamel rim
        p = (x - 7) % 8; c = (None, None, None, SEA[3], SEA[2], SEA[3], None, None)[p]
        for q in ((1, x), (34, 35 - x), (35 - x, 1), (x, 34)):
            if c:
                img[q] = hx(c)
    for cx, cy in ((1, 1), (n - 7, 1), (1, n - 7), (n - 7, n - 7)):              # bronze corners
        m = rect(n, n, cx - (2 if cx > 9 else 0), cy - (2 if cy > 9 else 0), 8, 8) & rect(n, n, 1, 1, 34, 34, 2) & ~rect(n, n, 3, 3, 30, 30); g = grow(m) & rect(n, n, 1, 1, 34, 34) & ~rect(n, n, 3, 3, 30, 30); put(img, g, INK); forge(img, m, 9, 4, BRZ, line=None)
    return img


@ui('frame_item', icon=(3, 3, 20, 20))
def frame_item():
    n = 26; img = blank(n, n); full = rect(n, n, 0, 0, n, n, 2); hole = rect(n, n, 3, 3, 20, 20); put(img, full & ~hole, INK)
    for i in range(3, n - 3):                                                    # a loop of thin rope
        for k in range(2):
            t = ROPE[(4, 3, 2, 1)[(i + k) % 4] if k == 0 else (3, 2, 1, 1)[(i + 1) % 4]]
            img[1 + k - (k == 1) * 0, i] = hx(t) if k == 0 else hx(ROPE[1]); img[n - 2, i] = hx(ROPE[(3, 2, 1, 1)[i % 4]]); img[i, 1] = hx(ROPE[(4, 3, 2, 1)[i % 4]]); img[i, n - 2] = hx(ROPE[(3, 2, 1, 1)[i % 4]])
            img[2, i] = hx(TIM[1]); img[i, 2] = hx(TIM[1]); img[n - 3, i] = hx(TIM[1]); img[i, n - 3] = hx(TIM[1])
    for cx, cy in ((1, 1), (n - 5, 1), (1, n - 5), (n - 5, n - 5)):
        m = rect(n, n, cx, cy, 4, 4) & rect(n, n, 1, 1, 24, 24, 1) & ~hole; forge(img, m, 9 + cx, 3, line=None)
    return img


@ui('frame_portrait', portrait=(5, 5, 34, 34), level=(28, 31, 13, 10))
def frame_portrait():
    n = 44; img = blank(n, n); full = rect(n, n, 0, 0, n, n, 5); hole = rect(n, n, 5, 5, 34, 34, 3); put(img, full & ~hole, INK)
    body = rect(n, n, 1, 1, 42, 42, 5) & ~rect(n, n, 4, 4, 36, 36, 4); forge(img, body, 12, line=None, patina=.72)      # bronze ring of a porthole
    inner = rect(n, n, 3, 3, 38, 38, 4) & ~rect(n, n, 4, 4, 36, 36, 4); yy, xx = np.mgrid[0:n, 0:n]; put(img, inner & (xx + yy < n), BRZ[1]); put(img, inner & (xx + yy >= n), BRZ[4])
    for cx, cy in ((6, 6), (36, 6), (6, 36)):                                    # screws on three cut corners
        m = np.hypot(xx - cx - .5, yy - cy - .5) < 3.0; forge(img, m, 3 + cx, 4, BRZ); img[cy, cx:cx + 2] = hx(INK); img[cy + 1, cx:cx + 2] = hx(BRZ[2])
    plate = rect(n, n, 26, 29, 17, 14, 4); ring = plate & ~rect(n, n, 28, 31, 13, 10, 3); put(img, grow(plate) & ~plate & (xx < 43) & (yy < 43), INK); forge(img, ring, 8, 4, BRZ, line=None); put(img, plate & ~ring, INK); put(img, rect(n, n, 28, 31, 13, 10, 3) & (yy > 32) & (xx > 28), SEA[0])      # the fourth holds the level number
    for x in (20, 21, 22, 23):                                                   # hinge above, latch below
        img[1, x] = hx(BRZ[5]); img[42, x - 5] = hx(BRZ[2])
    for x in (18, 25):
        for y in (1, 2):
            img[y, x] = hx(INK)
    return img


@ui('bar_health', bar=(2, 3, 180, 10))
def bar_health():
    w, h = 184, 16; img = blank(w, h); hole = rect(w, h, 2, 3, 180, 10); full = rect(w, h, 0, 0, w, h, 2); put(img, full & ~hole, INK)
    img[1, 2:w - 2] = hx(IVO[4]); img[2, 1:w - 1] = hx(TIM[0]); img[14, 2:w - 2] = hx(IVO[2]); img[13, 1:w - 1] = hx(IVO[1]); img[2:14, 1] = hx(IVO[3]); img[2:14, w - 2] = hx(IVO[1])
    for i in range(1, 4):                                                        # gauge marks, quarters
        x = 2 + 45 * i; img[1, x - 1:x + 1] = hx(SEA[2]); img[13:15, x - 1:x + 1] = hx(SEA[2])
    for i in range(20):
        if i % 5:
            x = 2 + 9 * i; img[14, x - 1] = hx(SEA[3])
    for cx in (0, w - 10):                                                       # bronze shoes on both ends
        for cy in (0, 13):
            m = rect(w, h, cx, cy, 10, 3) & full & ~hole; put(img, m, INK); m2 = rect(w, h, cx + (1 if cx == 0 else 1), cy + (1 if cy == 0 else 0), 8, 2) & full; forge(img, m2, 5 + cx, 4 if cy == 0 else 3, line=None, patina=.5)
    return img


@ui('bar_fill', note='white-grey liquid, tint it; crop with u1')
def bar_fill():
    w, h = 180, 10; img = blank(w, h); v = (1.0, 1.0, .90, .86, .86, .82, .82, .76, .70, .62)
    for y in range(h):
        img[y] = (v[y],) * 3 + (1,)
    rng = np.random.default_rng(2)
    for i in range(18):                                                          # lights drifting in the liquid
        x, y, L = int(rng.integers(0, 172)), int(rng.integers(2, 8)), int(rng.integers(4, 11)); d = .08 if rng.random() < .6 else -.07; img[y, x:x + L, :3] = np.clip(img[y, x:x + L, :3] + d, 0, 1); img[y + 1, x + 2:x + L + 2, :3] = np.clip(img[y + 1, x + 2:x + L + 2, :3] + d * .5, 0, 1)
    return img


# ---------------------------------------------------------------------------- panels

def board(w, h, seed, base=2, cut=3):
    """Timber board with a dark contour, an ivory hairline and a sunken field edge."""
    img = timber(w, h, seed, base=base); edge(img, [(INK, INK), (TIM[5], TIM[3]), (TIM[4], TIM[2]), (TIM[0], TIM[0])], cut); return clip_corners(img, cut)


def bell_mask(w, h, cx, y0, H, lip, body, crown):
    """Silhouette of a bell: crown, shoulders, straight waist, flaring lip."""
    y, x = np.mgrid[0:h, 0:w]; t = (y - y0) / (H - 1); half = np.interp(t, [0, .04, .08, .10, .14, .20, .28, .36, .66, .82, .92, 1.0], [crown * .55, crown * .9, crown, crown * 1.05, body * .55, body * .78, body * .90, body * .95, body, body * 1.06, lip * .97, lip]); return (t >= 0) & (t <= 1) & (np.abs(x + .5 - cx) < half)


@ui('panel_top', time=(64, 12, 32, 11), kills_left=(38, 7, 18, 13), kills_right=(104, 7, 18, 13), level_left=(12, 7, 18, 13), level_right=(130, 7, 18, 13), xp_left=(6, 24, 52, 2), xp_right=(102, 24, 52, 2))
def panel_top():
    w, h = 160, 34; img = blank(w, h); beam = rect(w, h, 0, 3, w, 26, 3); t = timber(w, 26, 11, (12, 13), base=2, nails=False); tmp = blank(w, h); tmp[3:29] = t; img[beam] = tmp[beam]
    sub = blank(w, 26); sub[:] = t; edge(sub, [(INK, INK), (TIM[5], TIM[3]), (TIM[3], TIM[1])], 3); m = rect(w, 26, 0, 0, w, 26, 3) & ~rect(w, 26, 3, 3, w - 6, 20); reg = np.zeros((h, w), bool); reg[3:29] = m; tmp[3:29] = sub; img[reg] = tmp[reg]
    for x in (38, 104, 12, 130):                                                 # kill wells and level wells
        recess(img, x, 7, 18, 13, TIM[0], 1, 1)
    for x in (6, 102):                                                           # grooves for the experience
        img[23:27, x - 1:x + 53] = hx(INK); img[24:26, x:x + 52] = hx(TIM[1]); img[27, x:x + 52] = hx(TIM[4])
    for x0, fl in ((0, False), (w - 8, True)):                                   # end caps
        m = rect(w, h, x0, 3, 8, 26, 3) & rect(w, h, 1, 4, w - 2, 24, 2); z = np.zeros_like(m); z[:] = m; z[9:23, (x0 + 5 if not fl else x0):(x0 + 8 if not fl else x0 + 3)] = False; forge(img, z, 21 + x0, patina=.6); rivet(img, x0 + (2 if not fl else 4), 6); rivet(img, x0 + (2 if not fl else 4), 24)
    b = bell_mask(w, h, 80, 1, 30, 25, 20.5, 5); forge(img, b, 33, 3, patina=.85); y, x = np.mgrid[0:h, 0:w]
    put(img, b & (np.abs(x + .5 - 80) > 17.6) & (x < 80) & (y > 8), VER[4]); put(img, b & (x - 80 > 17) & (y > 8), VER[2]); inner = b & ~grow(~b, True)
    put(img, inner & (y == 8), VER[1]); put(img, inner & (y == 9), VER[4]); put(img, inner & (y == 26), VER[1]); put(img, inner & (y == 27), VER[4])      # cast rings
    put(img, b & (y >= 28) & (y <= 29) & inner, BRZ[3]); put(img, inner & (y == 28), BRZ[4])
    put(img, inner & (x > 66) & (x < 70) & (y > 3) & (y < 8), VER[4])
    m = rect(w, h, 63, 11, 34, 13, 2); put(img, grow(m) & ~m, VER[1]); put(img, (shift(m, 1, 1) & ~m) & b, VER[4]); put(img, m, INK); put(img, rect(w, h, 64, 12, 32, 11, 1), SEA[0]); img[12, 66:94] = hx(INK)
    put(img, np.hypot(x + .5 - 80, y - 31.5) < 2.7, INK); put(img, np.hypot(x + .5 - 80, y - 31) < 1.9, BRZ[4]); put(img, (np.hypot(x + .5 - 80, y - 31) < 1.9) & (y > 31), BRZ[2]); img[33] = 0
    return img


@ui('panel_event', text=(41, 4, 206, 18))
def panel_event():
    w, h = 288, 28; img = blank(w, h)                                            # an embroidered ribbon, both ends folded back behind it
    for fl in (False, True):
        t = blank(w, h); m = rect(w, h, 1, 8, 36, 18); y, x = np.mgrid[0:h, 0:w]; m &= ~(np.abs(y - 16.5) < 9 - (x - 1) * .95); put(t, m, SEA[1]); put(t, m & (y == 8), SEA[2]); put(t, m & (y == 25), SEA[0]); put(t, m & ((y == 10) | (y == 23)) & (x > 10) & (x % 6 < 4), IVO[2]); put(t, m & (x > 27), SEA[0])
        k = np.zeros((h, w), bool)
        for i in range(10):                                                      # the turned edge under the main strip
            k[22 + 0:22 + max(0, 5 - i // 2), 27 + i] = True
        t = outline(t, INK); img = over(img, t[:, ::-1].copy() if fl else t)
    main_ = rect(w, h, 24, 2, w - 48, 21); y, x = np.mgrid[0:h, 0:w]; put(img, main_, SEA[1]); dx = np.minimum(x - 24, w - 25 - x)
    for c, wd in ((4, 4), (22, 5)):                                               # two soft folds at each end
        band = main_ & (np.abs(dx - c - (y - 12) * .12) < wd / 2); put(img, band, SEA[2])
    put(img, main_ & (np.abs(dx - 18.5 - (y - 12) * .12) < 1.1), SEA[0]); put(img, main_ & (y == 2), SEA[3]); put(img, main_ & (y == 22), SEA[0]); put(img, main_ & ((y == 4) | (y == 20)) & ((x - 24) % 6 < 4) & (dx > 1), IVO[3]); put(img, main_ & ((y == 4) | (y == 20)) & ((x - 24) % 6 == 3) & (dx > 1), IVO[2])
    rim_ = grow(main_) & ~main_; put(img, rim_, INK)
    waves(img, 28, 9, 1, IVO[4], None); waves(img, w - 38, 9, 1, IVO[4], None, True); img[16, 28:38] = hx(IVO[2]); img[16, w - 38:w - 28] = hx(IVO[2]); return img


@ui('panel_card', portrait=(4, 4, 40, 40), name=(4, 47, 40, 10), note='draw the portrait first, then the card over it')
def panel_card(): return card('')


def card(state):
    w, h = 48, 60; img = timber(w, h, 41, (9, 11), base=2, joints=False); edge(img, [(INK, INK), (TIM[5], TIM[3]), (TIM[4], TIM[2]), (INK, INK)], 3); clip_corners(img, 3); hole = rect(w, h, 4, 4, 40, 40, 2)
    put(img, grow(hole) & ~hole, INK); img[hole] = 0
    pl = blank(42, 13)
    if state == 'picked':
        pl = enamel(42, 13, 5)
    else:
        pl[:] = hx(TIM[1]); pl[0] = hx(INK); pl[:, 0] = hx(INK); pl[-1] = hx(TIM[4])
    over(img, pl, 3, 45); m = rect(w, h, 3, 45, 42, 13)
    if state == 'picked':
        img[47:56, 5:43] = hx(SEA[1]); img[47, 5:43] = hx(SEA[0]); put(img, rect(w, h, 3, 45, 42, 13) & ~rect(w, h, 3, 45, 42, 13, 1), INK)
    if state in ('hover', 'picked'):                                             # enamel frame around the portrait
        a = rect(w, h, 1, 1, 46, 44, 2) & ~rect(w, h, 3, 3, 42, 42, 2); forge(img, a, 1, 4, IVO, line=None); put(img, rect(w, h, 3, 3, 42, 42, 2) & ~hole, INK)
        if state == 'picked':
            for i in range(7, 41):
                if (i - 7) % 5 < 3:
                    img[1, i] = hx(SEA[2]); img[i, 1] = hx(SEA[2]); img[i, 46] = hx(SEA[2])
    q = 10 if state != 'picked' else 12
    for i, (fx_, fy_) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        m = bracket(w, h, q, q, 3, 1, 1, fx_, fy_) & ~rect(w, h, 6, 6, 36, 36); m[45:58, 5:43] = False; forge(img, m, 17 + i, patina=.65 if state != 'picked' else .1)
        rivet(img, w - 4 if fx_ else 2, h - 4 if fy_ else 2)
    if state == 'picked':                                                        # a drop of amber set into the top edge
        over(img, art('''
        ..KKKKKK..
        .KDAALLAK.
        KDALLWLADK
        KDAALLAADK
        .KDDAADDK.
        ..KKKKKK..''', {'K': INK, 'D': AMB[2], 'A': AMB[3], 'L': AMB[4], 'W': AMB[5]}), 19, 0)
    if state == 'taken':                                                         # two ropes tied across
        for pts in (((4, 5), (43, 42)), ((43, 5), (4, 42))):
            d = stroke(w, h, pts, 2.1); put(img, (d < 1) & hole, INK); yy, xx = np.mgrid[0:h, 0:w]; r = d < 0; ph = ((xx - yy) if pts[0][0] > pts[1][0] else (xx + yy)) % 5
            for k, c in enumerate((4, 3, 2, 1, 2)):
                put(img, r & hole & (ph == k), ROPE[c])
        kn = np.hypot(*np.meshgrid(np.arange(w) + .5 - 24, np.arange(h) + .5 - 23.5)) < 4.4; put(img, grow(kn) & ~kn, INK); forge(img, kn, 1, 3, ROPE, line=None); put(img, stroke(w, h, [(21, 26), (27, 21)], .6) < 0, ROPE[1]); body = (img[..., 3] > 0) & ~hole; img[body] = tint(gain(img, .72), TIM[1], .25)[body]
    return img


@ui('panel_card_hover')
def card_hover(): return card('hover')


@ui('panel_card_picked')
def card_picked(): return card('picked')


@ui('panel_card_taken')
def card_taken(): return card('taken')


@ui('panel_wide', title=(12, 9, 188, 26), rows=[(8, 44 + 34 * i, 196, 32) for i in range(4)], icons=[(9, 45 + 34 * i, 30, 30) for i in range(4)], texts=[(44, 46 + 34 * i, 158, 28) for i in range(4)])
def panel_wide():
    w, h = 212, 184; img = timber(w, h, 23); img[44:180] = timber(w, 136, 29, (17, 17), joints=True)[:136]; edge(img, [(INK, INK), (TIM[5], TIM[3]), (TIM[4], TIM[2]), (TIM[0], TIM[0])], 4); clip_corners(img, 4)
    recess(img, 7, 6, 198, 30, TIM[1], 1, 2)                                      # title field
    strip = enamel(198, 9, 4); waves(strip, 4, 1, 19, SEA[3], SEA[2]); 
    over(img, strip, 7, 34); put(img, rect(w, h, 6, 33, 200, 11) & ~rect(w, h, 7, 34, 198, 9), INK)
    for i in range(4):
        y = 45 + 34 * i; recess(img, 9, y, 30, 30, TIM[0], 1, 1); m = rect(w, h, 8, y - 1, 32, 32, 2) & ~rect(w, h, 9, y, 30, 30, 1); forge(img, m, 60 + i, patina=.7, line=None)
    fittings(img, 15, 13, 4, 71, 1); return img



# ---------------------------------------------------------------------------- shop

SHOP = dict(title=(12, 8, 240, 18), amber=(300, 9, 62, 16), slots=[[11 + 90 * c, 37 + 66 * (r // 2) + 31 * (r % 2), 88, 30] for r in range(6) for c in range(4)])


@ui('panel_shop', **SHOP)
def panel_shop():
    """A quay-side shop: one shelf per price tier, eight pigeon holes each (slot_item goes into them)."""
    w, h = 380, 240; img = board(w, h, 57, 2, 4); recess(img, 8, 6, 284, 22, TIM[1], 1, 2); recess(img, 298, 6, 74, 22, TIM[0], 1, 2)
    m = rect(w, h, 297, 5, 76, 24, 3) & ~rect(w, h, 298, 6, 74, 22, 2); forge(img, m, 12, 4, patina=.35, line=None)
    for t in range(3):
        y0 = 36 + 66 * t; recess(img, 9, y0, 362, 62, TIM[1], 2, 1)
        for c in range(4):
            for r in range(2):
                x, y = 11 + 90 * c, y0 + 1 + 31 * r; m = rect(w, h, x, y, 88, 30, 1); put(img, m, TIM[0])
        if t < 2:                                                                # shelf board with an enamel price lip
            y = y0 + 62; img[y:y + 4, 5:w - 5] = hx(TIM[4]); img[y, 5:w - 5] = hx(TIM[6]); img[y + 3, 5:w - 5] = hx(TIM[1]); img[y + 1, 40:92] = hx(TIM[5]); img[y + 2, 160:236] = hx(TIM[3]); img[y + 1, 260:330] = hx(TIM[5])
            for x in (6, w - 10):
                forge(img, rect(w, h, x, y - 2, 4, 8, 1), 3 + x + t, patina=.5)
    st = enamel(362, 7, 14, False); waves(st, 1, 0, 36, SEA[3], SEA[2]); over(img, st, 9, 29); put(img, rect(w, h, 8, 28, 364, 9) & ~rect(w, h, 9, 29, 362, 7), INK)
    fittings(img, 17, 15, 5, 31, 1); return img


def slot(state):
    w, h = 88, 30; img = blank(w, h); base = {'': TIM[2], 'hover': TIM[3], 'owned': KELP[0]}[state]; full = rect(w, h, 0, 0, w, h, 1); put(img, full, base); rng = np.random.default_rng(6)
    for i in range(7):                                                           # quiet grain
        y, x, L = int(rng.integers(3, 27)), int(rng.integers(30, 66)), int(rng.integers(8, 20)); img[y, x:x + L] = hx({'': TIM[3], 'hover': TIM[4], 'owned': KELP[1]}[state])
    img[~full] = 0; li, da = {'': (TIM[4], TIM[0]), 'hover': (IVO[5], IVO[2]), 'owned': (KELP[3], KELP[1])}[state]; edge(img, [(li, da)], 1)
    s_ = rect(w, h, 2, 2, 26, 26, 1); put(img, s_, TIM[0]); yy, xx = np.mgrid[0:h, 0:w]; ring = s_ & ~rect(w, h, 3, 3, 24, 24, 1); put(img, ring & (xx + yy < 29), INK); put(img, ring & (xx + yy >= 29), {'': TIM[4], 'hover': SEA[3], 'owned': KELP[3]}[state])
    if state == 'hover':
        img[27, 31:85] = hx(SEA[3]); img[26, 31:58:4] = hx(SEA[3]); img[26, 32:58:4] = hx(SEA[3])
    if state == 'owned':                                                         # folded corner with a tick
        t = (xx - yy > 78) & full; put(img, t, KELP[3]); put(img, (xx - yy == 78) & full, KELP[1])
        for x, y in ((83, 2), (84, 3), (85, 2), (86, 1)):
            img[y, x] = hx(IVO[5])
    return img


@ui('slot_item', icon=(3, 3, 24, 24), name=(32, 4, 52, 14), price=(32, 19, 53, 7))
def slot_item(): return slot('')


@ui('slot_item_hover')
def slot_item_hover(): return slot('hover')


@ui('slot_item_owned')
def slot_item_owned(): return slot('owned')


# ---------------------------------------------------------------------------- buttons

def button(w, state, h=22):
    """A painted sea-blue board in an ivory enamel rim, bronze shoes on both ends."""
    img = blank(w, h); down = state == 'down'; full = rect(w, h, 0, 0, w, h, 3); put(img, full, INK); body = rect(w, h, 1, 1, w - 2, h - 2, 2); c0, c1, c2 = {'': (SEA[1], SEA[2], '#1f4350'), 'hover': ('#25505c', '#3a7580', '#2d606c'), 'down': (SEA[0], SEA[1], '#152c37')}[state]
    fld = blank(w, h); fld[:] = hx(c2); rng = np.random.default_rng(w); fld[:4] = hx(c1 if not down else SEA[0]); fld[4] = hx(c1 if not down else SEA[0]); fld[-6:] = hx(c0)
    for _ in range(w // 12):                                                     # brush strokes
        y, x, L = int(rng.integers(5, h - 6)), int(rng.integers(6, w - 16)), int(rng.integers(6, 20)); fld[y, x:x + L] = hx(c1 if rng.random() < .5 else c0)
    put(img, body, IVO[4]); img[body] = fld[body]; rim_ = body & ~rect(w, h, 3, 3, w - 6, h - 6, 1); yy, xx = np.mgrid[0:h, 0:w]
    li, mi, da = {'': (IVO[4], IVO[3], IVO[2]), 'hover': (IVO[5], IVO[5], IVO[3]), 'down': (IVO[2], IVO[2], IVO[3])}[state]
    put(img, rim_, mi); put(img, rim_ & (yy < 2), li); put(img, rim_ & (yy > h - 3), da); put(img, rim_ & (yy > 1) & (yy < h - 2) & (xx < 2), li); inner = rect(w, h, 3, 3, w - 6, h - 6, 1); put(img, inner & ~shift(inner, 0, 1), c0 if not down else INK)
    for x in range(12, w - 14, 5):                                               # small painted dashes on the enamel
        img[h - 2, x:x + 3] = hx(SEA[3]); img[1, x:x + 3] = hx(SEA[3] if state == 'hover' else IVO[3])
    for x0, fl in ((0, False), (w - 9, True)):
        m = rect(w, h, x0 + (1 if not fl else 0), 1, 8, h - 2) & rect(w, h, 1, 1, w - 2, h - 2, 2); q = x0 + 5 if not fl else x0; m[6:h - 6, q:q + 4] = False; m &= full; forge(img, m, 14 + x0, 3 if not down else 2, patina=.62 if state != 'hover' else .3); rx = x0 + (2 if not fl else 5); rivet(img, rx, 3); rivet(img, rx, h - 5)
    return img if not down else gain(img, .92)


for _w, _n in ((120, 'button'), (70, 'button_small')):
    for _s in ('', 'hover', 'down'):
        ui(_n + ('_' + _s if _s else ''), **(dict(text=(10, 7, _w - 20, 8)) if not _s else {}))(lambda w=_w, s=_s: button(w, s))


# ---------------------------------------------------------------------------- icons, 16 x 16

PAL = {'K': INK, 'W': IVO[5], 'I': IVO[4], 'i': IVO[3], 'e': IVO[2], 'x': IVO[1],
       'B': BRZ[4], 'b': BRZ[3], 'n': BRZ[2], 'm': BRZ[1], 'Y': BRZ[5], 'V': VER[4], 'v': VER[3], 'u': VER[2], 'U': VER[5], 'q': VER[1],
       'S': '#c9d6d6', 's': '#94a8ae', 'd': '#5f737e', 'D': '#3c4a56', 'T': TIM[6], 't': TIM[5], 'z': TIM[4],
       '1': SEA[1], '2': SEA[2], '3': SEA[3], '4': SEA[4], '5': SEA[5], 'R': WINE[3], 'r': WINE[2], 'c': WINE[1], 'P': WINE[4], 'p': WINE[0],
       'a': AMB[2], 'A': AMB[3], 'L': AMB[4], 'l': AMB[5], 'o': AMB[1], 'O': AMB[0], 'G': KELP[3], 'g': KELP[2], 'h': KELP[1], 'H': KELP[4], 'N': ROPE[4], 'M': ROPE[3], 'Q': ROPE[2], 'J': ROPE[1]}


def icon(name_, text, pal=PAL):
    ui(name_)(lambda: art(text, pal))


icon('icon_amber', """
................
......KKKKK.....
....KKlLLLLKK...
...KLllLLAAALK..
..KLllLLAAAAAK..
..KLlLLAAKAAaaK.
.KLLLAAKAKAKaaK.
.KLLAAAAKKKAaaK.
.KLAAAAKKKAAaaK.
.KLAAAKAKAKaaoK.
.KAAAAAAAAAaaoK.
..KAAAAAAaaaoK..
..KaaAAaaaaooK..
...KKaaaaoooK...
.....KKKKKKK....
................""")

icon('icon_kill', """
KKKK........KKKK
KSSsK......KSSsK
KSSSsK....KSSSdK
KsSSSsK..KSSSdDK
KKsSSSsKKSSSdDKK
.KdKSSSsSSSdKDK.
..KKKSSSSSdKKK..
....KKsSSdKK....
....KTtdKTtK....
...KTtKKKKTtK...
..KTtK.KK.KTtK..
.KNMK......KNMK.
KTtKK......KKTtK
KtzK........KtzK
.KK..........KK.
................""")

icon('icon_death', """
................
................
..KKKKK.........
.KWWWWIK.K....KK
KWWWWWWIKWK.KKIK
KWWKKWWIKWKKKIeK
KWKKKWWIIWIKKIK.
KWWKKWWWWWWWIIK.
KIWWWWIIeIeIKeK.
KIKKIIIKKIKKKIeK
.KIIKIeKKIKKKKeK
.KKKIeeK.K....KK
..KIKeK.........
...KKK..........
................
................""")

icon('icon_level', """
.......KK.......
......KWPK......
......KWRK......
.....KWPRRK.....
.KKKKKPWRRKKKKK.
KWPPPPPPRRRRRrrK
.KPPWPPRRRRWrrK.
..KKPPPRWRRrrK..
...KKPRRRRrKK...
....KPWRRRRK....
...KWPPRRrrrK...
...KPPRRKrrWrK..
..KWPRKK.KKrrcK.
..KPRK.....KrcK.
...KK.......KK..
................""")

icon('icon_health', """
................
...KKKK..KKKK...
..KRRrrKKrrrcK..
.KRWRrrrrrrrrcK.
KRWWRrrrrrrrrcpK
KRWRrrrrrrrrrcpK
KRRrrrrrrrrrccpK
KrrrrrrrrrrrccpK
.KrrrrrrrrrccpK.
..KcrrrrrrccpK..
...KcrrrrccpK...
....KcrrccpK....
.....KcccpK.....
......KppK......
.......KK.......
................""")

icon('icon_damage', """
...........KKKKK
.........KKSWWWK
.......KKSSWWWsK
.......KSSSWWsdK
.......KKSSSsddK
......KSKKSsKdK.
.....KSSsKKKdDK.
......KKSsKdDK..
......KNKddDK...
.....KTMNKKK....
....KTtKMK......
...KTtKKK.......
..KTtK..........
.KTtK...........
KTtK............
.KK.............""")

icon('icon_speed', """
................
....KKKKKKK.....
KKK.K55443K.....
4435KKKKKKK.....
KKK.K44322K.....
....K44322K.....
.KK.K44332K.....
34435443K2KK....
.KK.K44333224KK.
....K444333224iK
KKK.K4433322222K
4435K44333222221
KKK.KIIIIIIIIIIK
....KiiKiiKiieeK
....KKKKKKKKKKK.
................""".replace('222221', '22221K').replace('K44333222221K', 'K4433322221K').replace('4435K4433322221K', '4435K4433322222K'))

icon('icon_shield', """
.....KKKKKK.....
...KKWWeIWWKK...
..KWWeWIeIieiK..
.KWIWeWIeIieiiK.
.KWeIWeIeIeiieK.
KWWIeIeIeieiexiK
KWIIeIeIeieiexeK
KWIIIeIeieieiieK
.KIiIeIeieieiiK.
.KIiiieiieieieK.
..KiiieieeieeK..
...KiiieieieK...
....KKiieeeK....
...KIIiiiieeK...
...KKKKKKKKKK...
................""".replace('KWWIeIeIeieiexiK', 'KWWIeIeIeieiexeK'))

icon('icon_cooldown', """
..KKKKKKKKKKKK..
..KYBBBBBBBbnK..
..KKKKKKKKKKKK..
...K5......4K...
...K5WWWWWi4K...
...K45WWWi43K...
....K45Wi43K....
.....K4W43K.....
.....K4W43K.....
....K4.W.43K....
...K4..W..43K...
...K5.WWi..4K...
...K5WWWWii4K...
..KKKKKKKKKKKK..
..KYBBBBBBBbnK..
..KKKKKKKKKKKK..""", {**PAL, '.': None})

icon('icon_armor', """
.....KKKKKK.....
....KBYYBBbK....
...KYBKKKKbbK...
..KYBK4455KbnK..
.KYBK4K22K4KbnK.
.KYBK4222215bnK.
KYBBK5222214bbnK
KBKBK4222214bKnK
KBKBK4K11K3KbKnK
KBBBBK3333KbbbnK
.KBBBBKKKKbbbnK.
..KnBBBBbbbbnK..
.KBKnnnnnnnnKnK.
KYBBKKKKKKKKbbnK
KBKBBBBBbbbbbKnK
.KKKKKKKKKKKKKK.""")

icon('icon_wave_north', """
......KKKK......
.....KrrccK.....
....KKKKKKKK....
KKKKKWLLLAKKKKK.
KllLLWLLLAKaaaK.
KKKKKWLLLAKKKKK.
....KKKKKKKK....
.....KWIieK.....
.....KrrccK.....
.....KrrccK.....
....KWIIieeK....
....KWIIieeK....
.KKKKrrrcccKKKK.
K4455443344554K.
K33344333444332K
.KKKKKKKKKKKKKK.""")

icon('icon_wave_south', """
......KKKK......
......KNMK......
......KMQK......
.....KKNMKK.....
....KVvvvvuK....
....KVvKKvuK....
....KKKSdKKK....
......KSdK......
..KK..KKSdK.....
.KSdK...KSdK....
.KSsdK...KSdK...
.KKSdK...KSdK...
..KKSsKKKSsdK...
K445KSSSSsdK4KK.
K3344KKKKKK4432K
.KKKKKKKKKKKKKK.""".replace('K445KSSSSsdK4KK.', 'K445KSSSSsdK454K'))

MAPPAL = {'K': (.09, .92), 'W': (1, 1), 'g': (.78, 1), 'd': (.55, 1)}


def map_icon(name_, text):
    ui(name_)(lambda: art(text, MAPPAL))


map_icon('map_tower', """
....KKKK....
...KWWWgK...
..KKKKKKKK..
..KWWKKggK..
..KKKKKKKK..
...KWWgdK...
...KWWgdK...
...KKKKKK...
...KWWgdK...
..KWWWggdK..
..KWWWggdK..
..KKKKKKKK..""")
map_icon('map_gate', """
KKKK.KK.KKKK
KWWKKWWKKggK
KWWWWWWggggK
KWWWWgggggdK
KWWWKKKKggdK
KWWKKWKKKgdK
KWWKWKWKKgdK
KWWKKWKKKgdK
KWWKWKWKKgdK
KWWKKWKKKgdK
KWWKWKWKKgdK
KKKKKKKKKKKK""")
map_icon('map_bell', """
.....KK.....
....KWgK....
...KKWgKK...
..KWWWggdK..
..KWWWggdK..
..KWWWggdK..
..KWWWggdK..
.KWWWWgggdK.
KWWWWWggggdK
KKKKKKKKKKKK
....KWgK....
.....KK.....""")
map_icon('map_camp', """
.....KK.....
....KWWK.K..
...KWWWKKgK.
..KWWWWWggK.
..KWWgWWgdK.
..KWgKKWgdK.
..KWgKKKgdK.
.KKKKKKKKKKK
KWWKKWWKKggK
.KKWWWggggK.
KWWKKKKKKggK
KKK......KKK""")
map_icon('map_boss', """
....KKKK....
....KWgK....
...KKKKKK...
...KWWgdK...
..KWWWgggK..
KKKWWWgggKKK
KWKKKKKKKKgK
KWWKWWggKggK
.KWWKWgKggK.
.KKWWWgggKK.
KWKKWggdKKgK
KK.KKKKKK.KK""")
map_icon('map_snail', """
............
..KKKK...KK.
.KWWWWK.KWWK
KWWKKWWKKWKK
KWKWWKWKKWK.
KWKWKKWgKWgK
KWWKWWggKWgK
.KWWWggKWggK
KKKKKKKWWggK
KWWWWWWWggK.
KgggggggddK.
KKKKKKKKKK..""")
map_icon('map_shop', """
.KKKKKKKKKK.
KWWKggKWWKgK
KWWKggKWWKgK
KWWKggKWWKgK
.KKKKKKKKKK.
.KWKKKKKKgK.
.KWKWWggKgK.
.KWKKKKKKgK.
.KWWWWggggK.
.KWWWWgggdK.
.KWWWWgggdK.
.KKKKKKKKKK.""")
map_icon('map_amber', """
.....KK.....
....KWgK....
...KWWggK...
...KWWggK...
..KWWWgggK..
.KWWWWgggdK.
.KWKWWgggdK.
.KWKWggggdK.
.KWWKgggddK.
..KggggddK..
...KKKKKK...
............""")

GREY = {'K': (.09, .9), 'W': (1, 1), 'g': (.82, 1), 'd': (.6, 1), 'k': (.09, .45)}
ui('ping', point=(8, 16))(lambda: art("""
.....KKKKKK.....
...KKWWWWWgKK...
..KWWWWWWWggdK..
..KWWKKKKKKgdK..
.KWWKKWWgdKKgdK.
.KWWKWWWggdKgdK.
.KWWKWWWggdKgdK.
.KWWKKWWgdKKgdK.
..KWWKKKKKKgdK..
..KWWWWWggggdK..
...KWWWggggdK...
....KWWgggdK....
.....KWggdK.....
......KgdK......
.......KK.......
................""", GREY))
ui('cursor_hit')(lambda: art("""
................
.KKK........KKK.
.KWWK......KWWK.
.KWWWK....KWWWK.
..KWWWK..KWWWK..
...KWWK..KWWK...
....KKK..KKK....
................
................
....KKK..KKK....
...KWWK..KWWK...
..KWWWK..KWWWK..
.KWWWK....KWWWK.
.KWWK......KWWK.
.KKK........KKK.
................""", GREY))


# ---------------------------------------------------------------------------- logo

def curve(pts, n=10):
    """Smooth line through points (Catmull-Rom)."""
    p = [np.array(q, float) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t ** 2 + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3)))
    return out + [tuple(p[-2])]


H_ = 40


def letter(ch):
    """Letter as a list of polygons (add) and holes; broad ship lettering with little flared feet. Returns width, solids, holes."""
    R_ = lambda x, y, w, h: [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]     # noqa: E731
    foot = lambda x, w: [[(x, 0), (x - 2, 0), (x - 2, 2), (x, 5), (x + w, 5), (x + w + 2, 2), (x + w + 2, 0)], [(x, H_), (x - 2, H_), (x - 2, H_ - 2), (x, H_ - 5), (x + w, H_ - 5), (x + w + 2, H_ - 2), (x + w + 2, H_)]]     # noqa: E731
    if ch == 'N':
        return 29, [R_(2, 0, 8, H_), R_(19, 0, 8, H_), [(2, 0), (11, 0), (27, H_), (18, H_)], [(0, 0), (10, 0), (10, 3), (0, 3)], [(17, 0), (29, 0), (29, 2), (17, 3)], [(0, H_ - 2), (2, H_ - 5), (10, H_ - 5), (12, H_ - 2), (12, H_), (0, H_)]], []
    if ch == 'I':
        return 13, [R_(2, 0, 9, H_)] + foot(2, 9), []
    if ch == 'S':
        return 25, [[(6, 0), (19, 0), (24, 4), (24, 13), (16, 13), (16, 8), (9, 8), (9, 14), (20, 18), (25, 23), (25, 34), (19, H_), (5, H_), (0, 36), (0, 27), (8, 27), (8, 32), (16, 32), (16, 25), (5, 21), (0, 16), (0, 6)]], []
    if ch == 'K':
        return 29, [R_(2, 0, 9, H_), [(10, 19), (18, 0), (28, 0), (28, 2), (18, 19), (18, 22), (29, H_ - 2), (29, H_), (19, H_), (10, 25)]] + foot(2, 9), []
    if ch == 'W':
        return 40, [[(0, 0), (12, 0), (12, 2), (10, 3), (13.5, 23), (16.5, 4), (23.5, 4), (26.5, 23), (30, 3), (28, 2), (28, 0), (40, 0), (40, 2), (38, 3), (31, H_), (24, H_), (20, 20), (16, H_), (9, H_), (2, 3), (0, 2)]], []
    if ch == 'D':
        return 27, [[(0, 0), (18, 0), (27, 8), (27, 32), (18, H_), (0, H_), (0, H_ - 2), (2, H_ - 4), (2, 4), (0, 2)]], [[(11, 8), (16, 8), (19, 12), (19, 28), (16, 32), (11, 32)]]
    raise KeyError(ch)


def sea_letter(img, m, wl, seed, face=IVO, chips=True):
    """Paints letters: ivory enamel above the water, sea tones below, wet band and salt between."""
    h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; up = yy < wl
    for k in range(4, 0, -1):                                                    # thickness of the letter, falling to the lower right
        put(img, shift(m, min(k, 2), k), INK if k == 4 else TIM[2] if k == 3 else TIM[3])
    d4 = shift(m, 2, 4); put(img, grow(m) & ~m & ~(shift(m, 1, 1) | shift(m, 2, 2) | shift(m, 2, 3)), INK)
    if face is not None:
        forge(img, m, seed, 4, face, line=None); low = m & (yy > wl - 13) & ~(m & ~(shift(m, 0, 1) & shift(m, 1, 0))); put(img, low, face[3]); put(img, m & ~(shift(m, 0, -1) & shift(m, -1, 0)), face[2]); wet = m & (yy > wl - 4 + np.round(1.2 * np.sin(xx * .35))) & up; put(img, wet, face[2])
    if chips:                                                                    # enamel chipped off along the edges: dark iron, rust around it
        rng = np.random.default_rng(seed); ed = np.argwhere(m & ~(shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1)) & (yy < wl - 5))
        for i in rng.choice(len(ed), 4, replace=False):
            cy, cx = ed[i]; a, b = rng.choice([(2.6, 1.2), (1.2, 2.4), (1.8, 1.5)]); c = m & (((xx - cx) / a) ** 2 + ((yy - cy) / b) ** 2 < 1); put(img, grow(c) & m, face[2]); put(img, c, BRZ[1])
    return img


def big_wave(img, col=SEA):
    """The halted wave at the left end, curling over the first letters."""
    h, w = img.shape[:2]; outer = curve([(-2, 96), (0, 70), (3, 48), (10, 28), (22, 13), (38, 6), (53, 9), (63, 19), (65, 29)]); inner = curve([(65, 29), (59, 24), (50, 19), (40, 20), (31, 27), (26, 39), (26, 52), (30, 64), (40, 74), (56, 80)]); body = poly(w, h, outer + inner + [(56, 96)], share=.5); put(img, grow(body) & ~body, INK); put(img, body, col[2])
    out, inn = np.array(curve([(-2, 96), (0, 70), (3, 48), (10, 28), (22, 13), (38, 6), (53, 9), (63, 19), (65, 29)], 14)), np.array(curve([(56, 84), (40, 74), (30, 64), (26, 52), (26, 39), (31, 27), (40, 20), (50, 19), (65, 29)], 14)); n = 90
    rs = lambda a: a[np.linspace(0, len(a) - 1, n).round().astype(int)]          # noqa: E731
    A_, B_ = rs(out), rs(inn)
    for f, c, r0, r1 in ((.86, col[1], 2.2, .8), (.64, col[1], 1.3, .6), (.45, col[3], 1.5, .7), (.26, col[3], 1.4, .8), (.12, col[4], 1.0, .7)):
        put(img, (stroke(w, h, [tuple(v) for v in A_ * (1 - f) + B_ * f], r0, r1) < 0) & body, c)
    rng = np.random.default_rng(3); yy, xx = np.mgrid[0:h, 0:w]                   # foam: lumps on the crest, fingers at the tip
    foam = np.zeros((h, w), bool); crest = [tuple(v) for v in A_[26:]]; foam |= stroke(w, h, crest, 1.2, 2.6) < 0
    for q, r in zip(range(30, 90, 6), (1.8, 2.4, 2.2, 3.0, 2.6, 3.4, 3.0, 3.8, 3.4, 3.2)):
        foam |= np.hypot(xx + .5 - A_[q][0], yy + .5 - A_[q][1]) < r
    for a, b in (((63, 27), (67, 37)), ((60, 26), (61, 34)), ((56, 23), (54, 29)), ((66, 24), (71, 30))):
        foam |= stroke(w, h, [a, b], 2.0, .7) < 0
    put(img, grow(foam) & ~foam & ~body, INK); put(img, foam, IVO[4]); put(img, foam & ~shift(foam, -1, -1), IVO[2]); put(img, foam & ~shift(foam, 1, 1), IVO[5])
    for x, y, r in ((72, 40, 1.2), (75, 35, .8), (58, 38, .9), (44, 2.5, 1.0), (31, 4.5, .8), (74, 27, 1.0)):
        d = (np.abs(xx + .5 - x) < r) & (np.abs(yy + .5 - y) < r); put(img, grow(d) & ~d & (img[..., 3] == 0), INK); put(img, d, IVO[5])
    return img


CRATERS = ((.20, .16, .16), (.80, .24, .10), (.14, .60, .10), (.84, .74, .15), (.36, .88, .10), (.66, .08, .07), (.08, .36, .06), (.62, .92, .06))


def moon(img, x, y, n, hole=.5, halo=True):
    """The square moon; hole: share of the big crater in the middle (it turns the moon into a letter O)."""
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; u, v = (xx + .5 - x) / n, (yy + .5 - y) / n; sq = np.maximum(np.abs(u - .5), np.abs(v - .5)) * n
    if halo:
        for g, a in ((4, .30), (7, .18), (11, .10)):                             # square rings of light
            z = rect(W, H, x - g, y - g, n + 2 * g, n + 2 * g, g + 1) & (img[..., 3] == 0); img[z] = hx(MOON[4], a)
    m = rect(W, H, x, y, n, n, 1); put(img, grow(m) & ~m, INK); put(img, m, MOON[3]); put(img, m & ~(shift(m, 1, 0) & shift(m, 0, 1)), MOON[4]); put(img, m & ~(shift(m, -1, 0) & shift(m, 0, -1)), MOON[2])
    for cu, cv, r in (CRATERS if n > 24 else CRATERS[:1] + CRATERS[2:4]):                                                    # square craters, shadow above left, light below right
        s = max(2, int(round(r * n * 1.1))); cx, cy = int(x + cu * n - s / 2), int(y + cv * n - s / 2); c = rect(W, H, cx, cy, s, s, 1 if s > 3 else 0) & m; put(img, c, MOON[2]); put(img, c & ~(shift(c, 1, 0) & shift(c, 0, 1)), MOON[1]); put(img, shift(c, 1, 1) & ~c & m, MOON[4])
    if hole:
        s = int(round(hole * n)); s += (n - s) % 2; c = rect(W, H, x + (n - s) // 2, y + (n - s) // 2, s, s, 2); put(img, grow(c, True) & ~c & m, MOON[4]); put(img, grow(c) & ~c & m & ((xx - x) + (yy - y) < n), MOON[2]); put(img, c, '#3a4152'); put(img, c & ~(shift(c, 3, 0) & shift(c, 0, 3)), '#242a3a'); put(img, c & ~(shift(c, -1, 0) & shift(c, 0, -1)), '#5b6374')
    return img


def bell(img, cx, y, h, w, seed=3, patina=.35):
    """A hanging bronze bell with clapper."""
    H, W = img.shape[:2]; m = bell_mask(W, H, cx, y, h, w / 2, w * .33, max(1.0, w * .12)); forge(img, m, seed, 3, patina=patina); yy, xx = np.mgrid[0:H, 0:W]; inner = m & ~grow(~m)
    put(img, inner & (np.abs(xx + .5 - cx + w * .16) < max(.6, w * .05)) & (yy > y + h * .25) & (yy < y + h * .8), BRZ[5]); b = m & (yy == y + int(h * .82)); put(img, b, BRZ[1]); c = np.hypot(xx + .5 - cx, yy + .5 - y - h - .6) < max(1.1, w * .10); put(img, grow(c) & ~c & ~m, INK); put(img, c & ~m, BRZ[4]); return img


@ui('logo')
def logo():
    w, h = 320, 96; img = blank(w, h); top, wl = 30, 62; yy, xx = np.mgrid[0:h, 0:w]
    moon_x = 151; parts = []; x = 34
    big_wave(img)
    for g, a in ((4, .34), (8, .20), (13, .11)):                                  # moonlight behind the letters, square like the moon
        z = rect(w, h, 138 - g, 31 - g, 35 + 2 * g, 35 + 2 * g, 3) & (img[..., 3] == 0); img[z] = hx(MOON[4], a)
    for i, ch in enumerate('NISK*WoDa'):                                          # * square moon, o porthole, a belfry
        dy = (1, 0, -1, 1, 0, 0, 1, -1, 0)[i]
        if ch in '*oa':
            parts.append((ch, x, top + dy)); x += {'*': 36, 'o': 31, 'a': 31}[ch] + 2; continue
        cw, solid, holes = letter(ch); m = np.zeros((h, w), bool)
        for q in solid:
            m |= poly(w, h, [(px + x, py + top + dy) for px, py in q])
        for q in holes:
            m &= ~poly(w, h, [(px + x, py + top + dy) for px, py in q])
        sea_letter(img, m, wl, 40 + i); x += cw + 2
    for ch, px, py in parts:
        if ch == '*':
            moon(img, px, py + 1, 35, .46, halo=False)
        if ch == 'o':                                                            # porthole: bronze ring, sea outside
            m = rect(w, h, px, py, 31, 40, 9); hole = rect(w, h, px + 7, py + 8, 17, 24, 5)
            for k in range(4, 0, -1):
                put(img, shift(m, min(k, 2), k), INK if k == 4 else BRZ[1])
            forge(img, m, 91, 3, patina=.55); put(img, hole, SEA[0]); put(img, grow(hole) & ~hole, INK); ring = grow(grow(hole)) & ~grow(hole); put(img, ring & (xx - px + yy - py < 36), BRZ[1]); put(img, ring & (xx - px + yy - py >= 36), BRZ[5]); lv = py + 18 + np.round(1.3 * np.sin((xx - px) * .75)); put(img, hole & (yy >= lv), SEA[2]); put(img, hole & (yy == lv), SEA[4]); put(img, hole & (yy >= lv + 6), SEA[1]); put(img, hole & (np.abs((xx - px) + (yy - py) - 24) < 1.2) & (yy < lv), SEA[3])
            over(img, art("""
            .444.4
            45W444
            .444.4""", {**PAL, 'W': INK}), px + 13, py + 23)
            for a in range(8):
                t = a / 8 * 2 * np.pi + .39; rivet(img, int(px + 14.7 + 12.0 * np.cos(t)), int(py + 19 + 16.2 * np.sin(t)))
        if ch == 'a':                                                            # belfry: the bell hangs above the bar of the A
            f = lambda q: poly(w, h, [(a + px, b + py) for a, b in q]); m = f([(-1, 40), (-1, 38), (5, 12), (10, 1), (10, -1), (21, -1), (21, 1), (26, 12), (32, 38), (32, 40), (21, 40), (19.5, 28), (11.5, 28), (10, 40)]); op = f([(8.5, 23), (10.6, 12), (13, 7), (15.5, 5), (18, 7), (20.4, 12), (22.5, 23)])     # noqa: E731
            m &= ~op; sea_letter(img, m, wl, 73); put(img, op, SEA[0]); put(img, op & ~(shift(op, 1, 0) & shift(op, 0, 1)), INK); put(img, grow(op) & ~op & m, IVO[2]); bell(img, px + 15.5, py + 8, 11, 11, 5, .2)
    # the sea: everything below the water line sinks into it
    wave = wl + np.round(1.5 * np.sin(xx * .115 + .4) + 1.1 * np.sin(xx * .27 + 1)).astype(int); base = 85 - np.round(np.maximum(0, (xx - 262) / 57.0) ** 2.2 * 20 + np.maximum(0, (24 - xx) / 14.0) + 1.6 * np.sin(xx * .09 + 2)).astype(int); water = (yy >= wave) & (yy < base) & (xx > 1) & (xx < w - 2); src = img.copy(); solid = src[..., 3] > .9
    for y in range(wl - 4, h):                                                   # refraction: rows slide by a pixel or two
        sh = int(np.round(1.4 * np.sin(y * .8)))
        if sh:
            src[y] = np.roll(src[y], sh, 0); solid[y] = np.roll(solid[y], sh)
    depth = yy - wave; lum = src[..., :3] @ np.array([.3, .59, .11]); img[water] = hx(SEA[2])
    put(img, water & (depth > 9 + np.round(1.5 * np.sin(xx * .21))), SEA[1]); s1 = water & solid
    put(img, s1 & (lum > .10), SEA[2]); put(img, s1 & (lum > .34), SEA[3]); put(img, s1 & (lum > .62), SEA[4]); put(img, s1 & (lum > .84) & (depth < 9), SEA[5]); put(img, s1 & (lum <= .10), SEA[1]); far = depth > 10; put(img, s1 & far & (lum > .34), SEA[3])
    rng = np.random.default_rng(15)
    for _ in range(46):                                                          # short lights, mostly near the surface
        y0, x0, L = int(wl + 4 + 18 * rng.random() ** 1.5), int(rng.integers(6, w - 22)), int(rng.integers(5, 16)); z = np.zeros((h, w), bool); z[y0, x0:x0 + L] = True; z &= water & (depth > 2); put(img, z & ~solid, SEA[3]); put(img, z & solid, SEA[4])
    mx = parts[0][1] + 18                                                        # the moon's track on the water
    for k, (dy, half) in enumerate(((3, 15), (6, 12), (9, 14), (12, 9), (15, 11), (18, 6), (21, 7))):
        o = (-1, 2, -2, 1, 3, -1, 1)[k]; z = np.zeros((h, w), bool); z[wl + dy, mx - half + o:mx + half + o] = True; put(img, z & water, MOON[3 if k < 4 else 2])
    crest = water & (depth < 2); put(img, crest & (depth == 0), IVO[5]); put(img, crest & (depth == 1), SEA[5]); put(img, water & (depth == 2) & (np.sin(xx * .5) > .1), SEA[4])
    out = water & ~shift(water, 0, -1); put(img, out, SEA[0]); edge_ = grow(water) & ~water & (img[..., 3] < .9); put(img, edge_, INK)
    below = (yy >= base) & ~grow(water); img[below] = 0; img[(yy >= wl - 1) & (img[..., 3] < .9)] = 0; img[(yy >= base) & (img[..., 3] > 0) & (yy > base)] = 0
    return img


# ---------------------------------------------------------------------------- pictures: mod icon, title button, low health

def sky(w, h, hor, warm=1.0):
    """Golden hour in flat steps with ragged cloud edges."""
    img = blank(w, h); steps = ['#2b2a4a', '#463a5c', '#6d4a66', '#9c5f68', '#c97f68', '#e6a873', '#f3cf94']; yy, xx = np.mgrid[0:h, 0:w]
    lv = yy / hor * (len(steps)) + .22 * np.sin(xx * .19 + yy * .5) + .16 * np.sin(xx * .47 + 2); k = np.clip(np.floor(lv), 0, len(steps) - 1).astype(int)
    for i, c in enumerate(steps):
        put(img, k == i, c)
    return img


def cloud_bar(img, x, y, L, c, d):
    H, W = img.shape[:2]
    for i in range(L):
        t = (i + .5) / L; hh = int(round(1.4 * np.sin(t * np.pi) ** .6 + .5 * np.sin(t * 17)))
        for k in range(max(1, hh)):
            if 0 <= x + i < W and 0 <= y - k < H:
                img[y - k, x + i] = hx(c)
        if 0 <= x + i < W and 0 <= y + 1 < H and .12 < t < .88:
            img[y + 1, x + i] = hx(d)


def gable(img, x, y, w, base, roof, col, win=(), step=False):
    """Tall harbour house against the light: dark front, lit edge on the moon side."""
    H, W = img.shape[:2]; m = np.zeros((H, W), bool); m[y + roof:base, x:x + w] = True
    for k in range(roof):
        half = int(round((k + 1) / roof * w / 2)); half = half // 2 * 2 if step else half; m[y + k, x + w // 2 - half:x + (w + 1) // 2 + half] = True
    put(img, m, col[1]); put(img, m & ~shift(m, 0, 1), col[2]); put(img, m & ~shift(m, -1, 0), col[2]); put(img, m & ~shift(m, 1, 0), col[0])
    for wx, wy, c in win:
        img[y + wy:y + wy + 2, x + wx:x + wx + 1 + (w > 9)] = hx(c)
    return m


def mod_icon():
    n = 64; img = sky(n, n, 47); yy, xx = np.mgrid[0:n, 0:n]
    for g, c in ((8, '#8f5768'), (5, '#c07c6c'), (2, '#eab988')):
        put(img, rect(n, n, 23 - g, 6 - g, 34 + 2 * g, 34 + 2 * g, 3), c)
    cloud_bar(img, 0, 16, 13, '#8a5a68', '#5c4462'); moon(img, 23, 6, 34, 0, halo=False); cloud_bar(img, 46, 37, 18, '#eab988', '#c07c6c'); cloud_bar(img, 14, 34, 15, '#eab988', '#c07c6c')
    HOUSE = ('#1b1a2c', '#2a2740', '#5a4660')
    for x, y, w_, r, win in ((24, 41, 7, 4, ((3, 6, AMB[3]),)), (31, 43, 6, 2, ()), (36, 40, 7, 5, ((2, 7, AMB[4]),)), (43, 43, 7, 3, ((3, 5, AMB[3]),)), (50, 37, 7, 4, ((3, 6, AMB[4]),)), (57, 40, 9, 5, ((3, 7, AMB[3]),))):
        gable(img, x, y, w_, 52, r, HOUSE, win)
    beam = rect(n, n, 26, 1, 40, 5); put(img, grow(beam) & ~beam, INK); tb = timber(40, 5, 4, (5, 5), base=3, joints=False, nails=False); img[1:6, 26:64] = tb[:, :38]; img[1, 26:64] = hx(TIM[6]); img[5, 26:64] = hx(TIM[1]); img[1:6, 26] = hx(TIM[6])
    for x in (39, 44):                                                           # rope around the beam, then the bell
        img[0:7, x - 1:x + 3] = hx(INK)
        for y in range(0, 6):
            img[y, x:x + 2] = [hx(ROPE[(4, 3, 2)[(y) % 3]]), hx(ROPE[(3, 2, 1)[(y) % 3]])]
    m = bell_mask(n, n, 42.5, 6, 31, 15.5, 9.6, 4.5); forge(img, m, 12, 3, patina=.62); inner = m & ~grow(~m); put(img, inner & ((yy == 15) | (yy == 28)), VER[1]); put(img, inner & ((yy == 16) | (yy == 29)), VER[4]); put(img, inner & (xx > 35) & (xx < 38) & (yy > 16) & (yy < 28), VER[5]); put(img, inner & (xx > 48) & (yy > 9) & (yy < 28), VER[2]); put(img, inner & (yy > 32) & (yy < 36), BRZ[3]); put(img, inner & (yy == 33), BRZ[5])
    band = inner & (yy > 16) & (yy < 28); put(img, band, VER[3]); put(img, band & (xx < 38), VER[4]); put(img, band & (xx < 36), VER[5]); put(img, band & (xx > 47), VER[2])      # clean waist without rust
    wave = art('''
        .....VVV....
        ...VVVVVV...
        ..VVV..VV...
        .VVV....V...
        .VVV........
        VVVVV......V
        VVVVVVVVVVVV''', {'V': BRZ[4]}); over(img, shift(wave[..., 3] > 0, 1, 1)[..., None] * np.array(hx(VER[1])), 37, 19); over(img, wave, 37, 19)                  # one bronze wave cast into it
    c = np.hypot(xx + .5 - 42.5, yy + .5 - 39.6) < 2.6; put(img, grow(c) & ~c & ~m, INK); put(img, c & ~m, BRZ[4]); put(img, c & ~m & (yy > 40), BRZ[2])
    # sea
    sea = yy >= 48 + np.round(.8 * np.sin(xx * .5)).astype(int); put(img, sea, SEA[2]); put(img, sea & (yy > 52 + np.round(1.1 * np.sin(xx * .3 + 1))), SEA[1]); put(img, sea & (yy > 59 + np.round(.9 * np.sin(xx * .35))), SEA[0]); put(img, sea & ~shift(sea, 0, 1), SEA[4])
    for y, a, b, c in ((49, 30, 46, '#f3cf94'), (51, 33, 49, '#f3cf94'), (53, 28, 41, '#e6a873'), (55, 34, 45, '#e6a873'), (57, 31, 38, '#c97f68'), (59, 37, 43, '#c97f68'), (50, 53, 62, SEA[3]), (54, 50, 58, SEA[3]), (57, 52, 63, SEA[2]), (61, 24, 34, SEA[2]), (61, 45, 57, SEA[2])):
        img[y, a:b] = hx(c)
    # the halted wave
    outer = curve([(-3, 66), (-2, 40), (2, 22), (10, 10), (20, 5), (29, 8), (34, 15)]); inner = curve([(34, 15), (29, 13), (23, 14), (18, 20), (16, 30), (18, 42), (24, 52), (34, 58)]); body = poly(n, n, outer + inner + [(34, 66)]); put(img, grow(body) & ~body & (yy < 58), INK); put(img, body, SEA[2])
    A_, B_ = [np.array(q)[np.linspace(0, len(q) - 1, 60).round().astype(int)] for q in (outer, inner[::-1])]
    for f, c, r0, r1 in ((.84, SEA[1], 1.8, .7), (.60, SEA[1], 1.0, .5), (.40, SEA[3], 1.2, .6), (.20, SEA[3], 1.2, .6), (.09, SEA[4], .8, .6)):
        put(img, (stroke(n, n, [tuple(v) for v in A_ * (1 - f) + B_ * f], r0, r1) < 0) & body, c)
    foam = stroke(n, n, [tuple(v) for v in A_[20:]], .8, 1.8) < 0
    for q, r in zip(range(24, 60, 5), (1.3, 1.7, 1.6, 2.1, 1.9, 2.5, 2.3, 2.7)):
        foam |= np.hypot(xx + .5 - A_[q][0], yy + .5 - A_[q][1]) < r
    for a, b in (((33, 15), (36, 21)), ((31, 14), (31, 20)), ((35, 13), (39, 16))):
        foam |= stroke(n, n, [a, b], 1.5, .6) < 0
    put(img, grow(foam) & ~foam & ~body, INK); put(img, foam, IVO[4]); put(img, foam & ~shift(foam, -1, -1), IVO[2]); put(img, foam & ~shift(foam, 1, 1), IVO[5])
    low = body & (yy > 50); put(img, low & (yy > 52) & ((xx + yy) % 9 < 3) & (xx > 8), SEA[1]); foot = stroke(n, n, [(-2, 60), (10, 58), (22, 57), (34, 59), (42, 61)], 2.2, .8) < 0; put(img, foot, SEA[4]); put(img, foot & shift(foot, 0, 1), SEA[3])
    im = to_image(img).convert('RGB').convert('RGBA'); return im.resize((256, 256), Image.NEAREST)


def title_button(hover):
    w, h = 92, 44; img = blank(w, h); pic = sky(w, 30, 22); yy, xx = np.mgrid[0:30, 0:w]                                                          # a small window onto the harbour
    glow = ('#c97f68', '#eab27c') if not hover else ('#dd9470', '#f8d49a')
    for g, c in ((5, glow[0]), (2, glow[1])):
        put(pic, rect(w, 30, 39 - g, 5 - g, 14 + 2 * g, 14 + 2 * g, g + 1), c)
    moon(pic, 39, 5, 14, 0, halo=False); cloud_bar(pic, 24, 11, 12, '#a86a68', '#6d4a66'); cloud_bar(pic, 70, 9, 13, '#8a5a68', '#5c4462')
    HOUSE = ('#1b1a2c', '#2a2740', '#5a4660'); lit = AMB[4] if hover else AMB[2]
    gable(pic, 62, 13, 7, 24, 4, HOUSE, ((3, 6, lit),)); gable(pic, 69, 10, 9, 24, 5, HOUSE, ((3, 7, lit), (6, 10, lit)), True); gable(pic, 78, 14, 8, 24, 3, HOUSE, ((3, 5, lit),)); gable(pic, 30, 15, 6, 24, 3, HOUSE, ((2, 5, lit),))
    t = rect(w, 30, 55, 6, 7, 18); put(pic, t, HOUSE[1]); put(pic, t & (xx == 55), HOUSE[2]); pic[4, 56:61] = hx(VER[2]); pic[3, 57:60] = hx(VER[3]); pic[5, 55:62] = hx(VER[3]); pic[2, 58] = hx(BRZ[4]); pic[8:13, 57:60] = hx('#e6a873'); pic[9:12, 58] = hx(BRZ[2]); pic[11, 57:60] = hx(BRZ[3])
    sea = yy >= 23; put(pic, sea, SEA[2]); put(pic, sea & (yy > 25), SEA[1]); pic[23, :] = hx(SEA[4]); 
    for y, a, b in ((24, 38, 53), (25, 41, 55), (26, 37, 49)):
        pic[y, a:b] = hx('#f3cf94' if y < 26 else '#c97f68')
    outer = curve([(-3, 32), (-1, 20), (3, 10), (10, 4), (18, 4), (23, 9)]); inner = curve([(23, 9), (18, 8), (13, 10), (11, 16), (13, 22), (22, 27)]); body = poly(w, 30, outer + inner + [(20, 32)]); put(pic, grow(body) & ~body, INK); put(pic, body, SEA[2]); A_, B_ = [np.array(q)[np.linspace(0, len(q) - 1, 40).round().astype(int)] for q in (outer, inner[::-1])]
    for f, c, r in ((.75, SEA[1], .8), (.45, SEA[3], .7), (.2, SEA[3], .6)):
        put(pic, (stroke(w, 30, [tuple(v) for v in A_ * (1 - f) + B_ * f], r) < 0) & body, c)
    foam = stroke(w, 30, [tuple(v) for v in A_[14:]], .7, 1.5) < 0; foam |= (stroke(w, 30, [(22, 9), (24, 14)], 1.2, .5) < 0) | (stroke(w, 30, [(20, 9), (20, 13)], .9, .5) < 0); put(pic, grow(foam) & ~foam & ~body, INK); put(pic, foam, IVO[4]); put(pic, foam & ~shift(foam, 1, 1), IVO[5])
    img[2:32] = pic; img[27:42] = hx(TIM[1]); tb = timber(w, 15, 8, (14, 15), joints=False, base=2 if not hover else 3); img[28:42] = tb[:14]; img[27, :] = hx(INK); img[28, :] = hx(TIM[4] if not hover else TIM[5])
    li, da = (IVO[4], IVO[2]) if not hover else (IVO[5], IVO[4]); edge(img, [(INK, INK), (li, da), (INK, INK)], 3); clip_corners(img, 3); img[27, 1:w - 1] = hx(INK)
    for x in range(14, w - 14, 6):                                               # waves painted along the enamel rim
        for y in (1, h - 2):
            img[y, x:x + 3] = hx(SEA[3])
    fittings(img, 9, 8, 3, 77 if not hover else 78, 1); return img


ui('title_button', text=(8, 31, 76, 8), scene=(3, 3, 86, 24))(lambda: title_button(False))
ui('title_button_hover')(lambda: title_button(True))


@ui('vignette_low', note='stretch over the whole screen, alpha by missing health')
def vignette_low():
    """Rusty water creeping in from the edges, with a tide line and small salt squares."""
    w, h = 256, 144; img = blank(w, h); yy, xx = np.mgrid[0:h, 0:w]; dx, dy = np.minimum(xx + .5, w - xx - .5), np.minimum(yy + .5, h - yy - .5); f = lambda p, k: 2.6 * np.sin(p * .085 + k) + 1.6 * np.sin(p * .19 + 2 * k) + .9 * np.sin(p * .37)     # noqa: E731
    q = 34.0; ex, ey = np.maximum(0, q - dx), np.maximum(0, q * .82 - dy); d = q - np.hypot(ex, ey * 1.12); side = np.clip((dy * 1.0 - dx + 14) / 28, 0, 1)      # 1 on the left and right sides
    d = d + f(xx * 1.0, 1 + (yy > h / 2)) * (1 - side) + f(yy * 1.0 + 40, 2.3 + (xx > w / 2)) * side
    for lim, c, a in ((27, '#7a2c22', .10), (22, '#742820', .20), (17, '#6a231f', .34), (12, '#5c1d1c', .50), (7, '#4a1719', .68), (2.6, '#371116', .84)):
        put(img, d < lim, hx(c, a))
    for lim, a in ((22, .30), (12, .55)):                                        # lighter lines where a step ends, like stains of drying water
        z = (d < lim) & (d > lim - 1.0); put(img, z, hx('#a8523c', a))
    return img




# ---------------------------------------------------------------------------- out

def main():
    pics = {}
    for k, fn in OUT.items():
        v = fn(); pics[k] = to_image(v) if isinstance(v, np.ndarray) else v
    for k, im in pics.items():
        save(im, os.path.join(TEX, 'gui', k + '.png'))
    save(mod_icon(), os.path.join(TEX, '..', 'icon.png'))
    sheet(sorted(pics.items(), key=lambda it: it[1].height), os.path.join(PREVIEW, 'ui_sheet.png'), 4, 3120)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'layout.json'), 'w') as f:
        json.dump(LAYOUT, f, indent=1)
    print(len(pics), 'pictures and icon.png')


if __name__ == '__main__':
    main()
