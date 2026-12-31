"""Shared materials and parts of the lane buildings (latarnia, dzwig, brama, dzwon, kotwica). Not a model: running it does nothing.

Material language: warm ivory salt brick, dark wet timber, verdigris bronze. One pale sea-mint light, never golden.
"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *                                                       # noqa
from nk.mat import Material, Metal, Wood
from nk.model import texels

# ------------------------------------------------------------------------------------------------ ramps
SALT = ramp(['#665c67', '#8b7f80', '#b1a497', '#cfc1aa', '#e4d9c0', '#f3ebd8'])
SALT_LOW = ramp(['#47474f', '#626566', '#7f837c', '#9a9c8e', '#b4b3a1', '#cbc8b5'])          # below the old water line
CRUST = ramp(['#978d8a', '#bdb3a6', '#dbd2c0', '#efe7d5', '#f8f3e7'])
TIMBER = ramp(['#29222a', '#3b3135', '#50423f', '#67564c', '#81705f', '#9d8f7b'])
TIMBER_PALE = ramp(['#3d3539', '#57494a', '#73625a', '#8f7e6e', '#aa9b87', '#c4b8a3'])
VERDI = ramp(['#21404a', '#315a5e', '#467670', '#639382', '#86b09a', '#afccb4', '#d6e6cf'])
BRONZE = ramp(['#2f242a', '#493737', '#685042', '#87694c', '#a5875e', '#c3a879', '#dfcba0'])
BRASS = ramp(['#3a2a2a', '#5f4532', '#87663a', '#ae8a47', '#cfae63', '#e8d08f', '#f7eac0'])
IRON = ramp(['#1f2129', '#30333c', '#444852', '#5b606a', '#777d84', '#9ba19f'])
ROPE = '#a8946f'
CLOTH = ramp(['#9d9a98', '#b3b0ac', '#c8c5c0', '#d9d6d0', '#e7e4dd', '#f2efe8'])
MOSS = ramp('#74844f', n=5, dark=.22, light=.14)
KELP = ramp('#56693f', n=5, dark=.2, light=.16)
DARK = ramp(['#1f1b24', '#2c2630', '#3b333c', '#4d434a', '#62565a'])
LIGHT = ramp(['#2f5a5e', '#4f8582', '#7db5a8', '#aedcca', '#d8f3e2', '#f4fff4'])


# ------------------------------------------------------------------------------------------------ materials
class Salt(Material):
    """Big salt bricks. Joints line up across cubes (they follow model height), fade out under a smooth salt crust,
    so there are calm fields next to readable masonry. course = brick height, length = mean brick length."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else ramp(r))
    light = dict(level=0.68, edge=0.9, ao=0.95)

    def opt(self, course=6, length=11, show=0.62, tone=0.8, crust=0.5, base=0.0):
        self.H, self.W, self.show, self.tone, self.crust, self.base = course, length, show, tone, crust, base

    def detail(self, t, k):
        st = self.st
        if not t.side:
            t.add(1, t.noise(7, salt=2) * .35 * st * k)
            if t.n[1] > 0 and min(t.w, t.h) >= 10:
                W = 9
                row = t.v // W
                x = t.u + (row % 2) * (W // 2)
                g = (t.v % W == W - 1) & (t.v < t.h - 1) | (x % W == W - 1)
                t.add((t.rnd(x // W, row, salt=5) - .5) * 1.1, st * k)
                t.add(g & (t.noise(6, salt=3) > -.35), -1.0 * st * k)
            return
        y = np.floor(t.lpos[..., 1] - self.base + 1e-3).astype(int)
        row, yy = y // self.H, y % self.H
        W = self.W
        off = (t.rnd(row, salt=1) * W).astype(int)
        x = t.ring + off
        c = x // W
        cut = W - 1 - (t.rnd(c, row, salt=2) * 4).astype(int)          # joints wander, no two bricks alike
        xx = x % W
        c = c + (xx > cut)
        vis = t.noise(9, 7, 9, salt=4) + .25 * t.noise(3.5, salt=5)
        th = np.interp(self.show, [0, .25, .5, .75, 1], [1.2, .55, 0, -.55, -1.4])
        seen = vis > th
        h = t.rnd(c, row, salt=6)
        t.add(seen * (h - .5), 1.5 * st * self.tone * k)
        t.add(seen & (h < .10), -.7 * st * self.tone * k)              # a few weathered ones
        joint_h, joint_v = yy == 0, xx == cut
        near = vis > th - .22                                          # horizontal joints reach a little further
        t.add(joint_h & near | joint_v & seen, -1.05 * st * k)
        t.add(seen & (yy == self.H - 1) & ~joint_v, .45 * st * k)
        t.add(seen & (xx == (cut + 1) % W) & ~joint_h & (h > .45), .35 * st * k)
        if self.crust:                                                 # salt that ran down from the upper edge
            d = (t.rnd(t.ring // 2, salt=8) * 7 * self.crust + 1.2 * t.noise(5, salt=9)).astype(int)
            top = t.v < d
            t.set(top & (t.wall1[2] < .1) & t.open[2].any(), ramp=CRUST, add=.02)


class Block(Material):
    """One dressed stone per cube: bevelled, chipped corners, no joints. Lintels, voussoirs, kerbs, caps."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else ramp(r))
    light = dict(level=0.68, edge=1.0)

    def opt(self, chips=.35):
        self.chips = chips

    def detail(self, t, k):
        st = self.st
        t.add(1, (t.rnd(0, salt=1) - .5) * .8 * st * k + t.noise(4.5, salt=2) * .45 * st * k)
        if min(t.w, t.h) >= 4:
            t.add((t.border == 1) & (t.v == t.h - 2), -.5 * st * k)
            t.add(t.blobs(2.2, .10 * self.chips / .35, salt=3) & (t.border <= 1), -1.0 * st * k)


class Verd(Metal):
    """Bronze gone green: verdigris fields, raw bronze where hands, ropes and rain polish the edges. raw = share of bare bronze."""
    light = dict(level=0.47, edge=1.15, grad=.8)

    def opt(self, raw=.22, streaks=.5, **kw):
        super().opt(**{**dict(shine=.5, hammered=.35), **kw})
        self.raw, self.streaks = raw, streaks

    def detail(self, t, k):
        super().detail(t, k)
        st = self.st
        rimmed = (t.border == 0) & (t.lit > .02) & (min(t.w, t.h) > 2)
        n = .75 * t.noise(7, 7, 7, salt=14) + .25 * t.noise(2.6, salt=15) + .8 * rimmed - .7 * (1 - t.ao) - .25 * (t.border > 1)
        th = np.interp(self.raw, [0, .1, .25, .5, .75, 1], [2.4, .95, .72, .15, -.4, -2])
        on = n > th
        t.set(on, ramp=BRONZE, add=.04)
        t.add(~on & (n > th - .2), -.6 * st)
        if self.streaks and t.side and t.h >= 6:
            h = t.rnd(t.ring, salt=16)
            ln = (t.rnd(t.ring, salt=17) * t.h * .8).astype(int)
            t.add((h < .10 * self.streaks) & (t.v < ln) & ~on, 1.0 * st)


class Crack(Material):
    """Damage layer: transparent, only cracks and missing bricks are drawn. Put it on a cube a hair larger than the wall.
    cracks = polylines per side face, holes = how many missing bricks per face, reach = how far the cracks run (0..1)."""
    opaque = False
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else ramp(r))
    light = dict(level=.4, edge=0, contact=0, ao=0, grad=0, face=.4)

    def opt(self, cracks=1, holes=1, reach=.8, wide=1.0, course=6, rim=None, seedling=0, core=None, faces=None):
        self.cracks, self.holes, self.reach, self.wide, self.H = cracks, holes, reach, wide, course
        self.rim = rim or CRUST
        self.core = core
        self.seedling = seedling
        self.faces = faces

    def detail(self, t, k):
        t.alpha[:] = 0
        if not t.side or min(t.w, t.h) < 9 or (self.faces and t.face not in self.faces):
            return
        rng = np.random.default_rng(t.seed * 7 + {'north': 1, 'south': 2, 'east': 3, 'west': 4}[t.face] + 100 * self.seedling)
        w, h = t.w, t.h
        D = np.full((h, w), 9.0)

        def draw(p, a, n, width, depth=0):
            x, y = p
            for i in range(n):
                a += rng.uniform(-.75, .75)
                a = np.clip(a, -1.15, 1.15) if depth == 0 else a
                L = rng.uniform(2.5, 5.5)
                q = (x + np.sin(a) * L, y + np.cos(a) * L)
                ab = np.array([q[0] - x, q[1] - y])
                s = np.clip(((t.u + .5 - x) * ab[0] + (t.v + .5 - y) * ab[1]) / (ab @ ab), 0, 1)
                d = np.hypot(t.u + .5 - x - s * ab[0], t.v + .5 - y - s * ab[1])
                ww = width * (1 - .55 * i / n)
                np.minimum(D, d / max(ww, .72), out=D)
                if depth == 0 and i > 0 and rng.random() < .55:
                    draw(q, a + rng.choice([-1, 1]) * rng.uniform(.7, 1.3), max(1, n // 3), ww * .7, 1)
                x, y = q
        for _ in range(self.cracks):
            up = rng.random() < .6
            x0 = rng.uniform(w * .2, w * .8)
            n = max(2, int(h * self.reach / 3.6))
            if up:
                draw((x0, -.5), rng.uniform(-.4, .4), n, .95 * self.wide)
            else:
                draw((x0, h * rng.uniform(.15, .45)), rng.uniform(-.5, .5), n, .95 * self.wide)
        core = D < .80
        # missing bricks on the courses of the wall
        y = np.floor(t.lpos[..., 1] + 1e-3).astype(int)
        hole = np.zeros((h, w), bool)
        for _ in range(self.holes):
            H = self.H
            r0 = int(rng.integers(y.min() // H + 1, max(y.max() // H, y.min() // H + 2)))
            x0 = int(rng.integers(2, max(3, w - 11)))
            for j in range(int(rng.integers(1, 4))):
                L = int(rng.integers(5, 10))
                xs = x0 + int(rng.integers(-2, 4))
                hole |= (y // H == r0 - j) & (y % H > 0) & (t.u >= xs) & (t.u < xs + L)
        hole &= (t.u > 0) & (t.u < w - 1)
        on = core | hole
        t.alpha[on] = 1
        t.set(on, ramp=self.core or DARK, level=.30, lock=True)
        up1 = np.roll(on, 1, 0)
        up1[0] = True
        dn = np.roll(on, -1, 0)
        dn[-1] = True
        lf = np.roll(on, -1, 1)
        t.set(hole & ~up1, level=.10, lock=True)                       # deep shade under the bricks above
        t.set(hole & up1 & np.roll(up1, 1, 0) & dn, level=.5, lock=True)
        t.set(hole & ~dn, level=.88, lock=True)                        # the ledge below catches light
        t.set(core & ~hole & (D < .35), level=.08, lock=True)
        rim = ~on & (np.roll(hole, 1, 0) | np.roll(on, 1, 0) & (t.rnd(t.u // 6, t.v // 6, salt=3) < .3)) & (t.v > 0) & (t.u > 0)
        t.alpha[rim] = 1
        t.set(rim, ramp=self.rim, level=.8, lock=True)


class Split(Material):
    """Damage layer for beams: one long dark split along the grain with pale fresh wood at its rim. side = share of the length."""
    opaque = False
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else ramp(r))
    light = dict(level=.3, edge=0, contact=0, ao=0, grad=0, face=.3)

    def opt(self, lo=.2, hi=.8, wide=1.4):
        self.lo, self.hi, self.wide = lo, hi, wide

    def detail(self, t, k):
        a, b, end = t.grain('auto')
        t.alpha[:] = 0
        across = a[0, 0] == a[0, -1] and t.w > 1                       # grain runs along v
        x, w = (t.u, t.w) if across else (t.v, t.h)
        if end or w < 3:
            return
        n = a.max() + 1
        q = np.clip((a / max(n - 1, 1) - self.lo) / (self.hi - self.lo), 0, 1)
        side = int(t.rnd(np.zeros(1, int), np.zeros(1, int), salt=5)[0] * 97)
        g = np.random.default_rng(side + w * 7 + n)
        path = np.zeros(n + 1)                                         # the split wanders by one texel every 5 to 9 texels
        y, k = g.uniform(.3, .7) * (w - 1), 0
        while k <= n:
            L = int(g.integers(5, 10))
            path[k:k + L] = np.clip(round(y), 1, w - 2)
            y += g.choice([-1, 1])
            y = min(max(y, 1), w - 2)
            k += L
        d = x - path[np.clip(a, 0, n)]
        on = (q > 0) & (q < 1)
        fat = on & (np.sin(np.pi * q) * self.wide > 1.5)
        core = on & (d == 0) | fat & (d == 1)
        rim = on & ~core & (d == -1) & (t.rnd(a // 4, salt=2) < .45)
        t.alpha[core | rim] = 1
        t.set(core, level=.16, lock=True)
        t.set(rim, ramp=TIMBER_PALE, level=.80, lock=True)


class Lace(Material):
    """Openwork railing: a card with bars. kind 'bars' iron posts, 'arch' little arches, 'net' rope net."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else ramp(r))
    light = dict(level=.5, edge=.4, contact=.3)

    def opt(self, kind='bars', every=5, bent=.15, rail=1):
        self.kind, self.every, self.bent, self.rail = kind, every, bent, rail

    def detail(self, t, k):
        u, v, w, h, E = t.u, t.v, t.w, t.h, self.every
        off = (w % E) // 2
        x = (u - off) % E
        if self.kind == 'bars':
            gone = t.rnd((u - off) // E, salt=2) < self.bent
            on = (v < self.rail) | (v >= h - 1) | (x == 0) & ~gone | (v == h // 2) & (E > 5)
        elif self.kind == 'arch':
            q = np.minimum(x, E - x)                                  # distance to the post
            on = (v < 2) | (v >= h - 1) | (q == 0) | (q == 1) & (v < 5) | (q == 2) & (v < 3) | (q == 1) & (v == h - 2) | (q == E // 2) & (v == h - 3)
        else:
            on = ((u + v) % E == 0) | ((u - v) % E == 0) | (v < 1)
        t.add(v < 1, 1.0 * self.st)
        t.cut(~on)


def salt(**kw):
    return Salt(kw.pop('ramp', SALT), **kw)


def lens(core=3.0, rings=2.6, radius=9.0, center=None, dim=0.0, tint=None):
    """Fresnel glass: concentric prisms around a glowing bull's eye. Painted in cube coordinates so neighbouring cubes join up."""
    def fn(t):
        L = LIGHT
        if center is None:
            r = np.hypot(t.u - (t.w - 1) / 2, t.v - (t.h - 1) / 2)
        else:
            q = t.lpos - np.array(center, float)
            r = np.hypot(q[..., 0], q[..., 1])
        st = 1 / len(L)
        ph = (r - core) / rings
        band_ = np.floor(ph).astype(int)
        fr = ph - band_
        lv = .62 - .34 * np.clip((r - core) / max(radius - core, 1), 0, 1) - dim
        lv = lv + np.where(fr < .4, .16, -.10)
        t.set(np.ones_like(r, bool), ramp=L, level=0)
        t.lvl = lv
        t.set(r < core, level=.97 - dim)
        t.set((r >= core) & (r < core + .9), level=.30 - dim)
        t.lock[:] = True
        g = np.where(r < core, 1.0, np.where((fr < .4) & (r > core + 1), .55, .25))
        t.glow = np.where(t.side | True, g * (1 - dim * 1.4), 0)
    return mat.custom(LIGHT, fn=fn, level=.5, edge=0, contact=0, ao=0)


# shared instances
WALL = salt()
WALL_CALM = salt(show=.42, tone=.6)
WALL_LOW = salt(ramp=SALT_LOW, show=.75)
STONE = Block(SALT)
STONE_LOW = Block(SALT_LOW)
CAP = Block(CRUST, level=.55)
wood = mat.wood(TIMBER, plank=6, knots=.14, detail=.55, level=.55)
wood_big = mat.wood(TIMBER, plank=0, knots=0, detail=.7, level=.55)
wood_nailed = mat.wood(TIMBER, plank=6, knots=.12, detail=.55, nails=IRON, level=.55)
wood_pale = mat.wood(TIMBER_PALE, plank=4, knots=.2, detail=.8, level=.5)
verd = Verd(VERDI, raw=.16)
verd_raw = Verd(VERDI, raw=.3)
verd_calm = Verd(VERDI, raw=.08, hammered=.2, streaks=.7)
verd_riv = Verd(VERDI, raw=.18, rivets=True, rivet_every=4)
bronze = mat.brass(BRONZE, patina=VERDI, patina_share=.22, hammered=.3, shine=.6)
brass = mat.brass(BRASS, shine=.8, hammered=.15, level=.52)
iron = mat.iron(IRON, hammered=.45, shine=.35)
iron_rust = mat.iron(IRON, hammered=.45, shine=.3, patina=ramp(['#3b2a28', '#553a30', '#74503f', '#946a52']), patina_share=.14)
rope = mat.rope(ROPE)
rope_dark = mat.rope('#7e6c56')
cloth = mat.linen(CLOTH, folds=.5, weave=.0, level=.80, grad=.4)
kelp = mat.kelp(KELP, wavy=True)
moss = mat.moss(MOSS)
shellm = mat.shell(ramp('#d8c9b0', n=5, dark=.28, light=.12), gloss=.2)
void = mat.plain(DARK, level=.3, detail=.4)
glass_dark = mat.custom(ramp(['#1d2a36', '#2a3f4b', '#3d5a63', '#5f858a', '#a3c9c4']), fn=lambda t: (
    t.set((t.u + t.v == max(2, t.w // 2)) & (t.v < t.h - 1), level=.95, lock=True), t.add(t.v >= t.h - 2, -.12)), level=.42, edge=.3)
crack_salt = lambda **kw: Crack(DARK, **kw)
HOLLOW = mat.flat('#3f3740')
split = lambda **kw: Split(DARK, **kw)
rubble_m = salt(ao=0, contact=0, crust=0, show=.8, grad=0, level=.52)
rubble_low = salt(ramp=SALT_LOW, ao=0, contact=0, crust=0, show=.8, grad=0, level=.5)
rubble_wood = mat.wood(TIMBER, plank=5, knots=.1, ao=0, contact=0, grad=0, level=.5)
rubble_verd = Verd(VERDI, ao=0, contact=0, grad=0, raw=.3)


# ------------------------------------------------------------------------------------------------ parts
def drum(b, x, z, y0, h, w, mat_, cut=None, yaw=0, share=False, third=True, **kw):
    """Fake-round block of masonry: crossed boxes with stepped corners. w = width, cut = corner step (default w/5).
    share=True repeats the picture on neighbouring sides (saves half of the texture). kw: drop, tone, inflate ..."""
    c = round(w / 5) if cut is None else cut
    p = (x, y0 + h / 2, z)
    rot_ = kw.pop('rot', (0, yaw, 0))
    q = dict(pivot=p, **kw)
    a = b.cube((x - w / 2, y0, z - w / 2 + c), (w, h, w - 2 * c), mat_, rot=rot_, **q)
    if share:
        out = [a, b.cube((x - w / 2, y0, z - w / 2 + c), (w, h, w - 2 * c), mat_, rot=(rot_[0], rot_[1] + 90, rot_[2]), like=a, **q)]
    else:
        out = [a, b.cube((x - w / 2 + c, y0, z - w / 2), (w - 2 * c, h, w), mat_, rot=rot_, **q)]
    if w >= 26 and third:                                              # a third box rounds the step
        s = round(w - c * .85)
        s -= (s - w) % 2 and 1
        if s < w - 1:
            out.append(b.cube((x - s / 2, y0 + .01, z - s / 2), (s, h - .02, s), mat_, rot=rot_, **q))
    return out


def disc(b, center, radius, height, mt, axis='y', twist=0, **kw):
    """Octagonal plate from four crossed boxes that share one picture."""
    k = 'xyz'.index(axis)
    w = 2 * radius * np.tan(np.pi / 8)
    out = []
    for i in range(4):
        s = [2 * radius] * 3
        s[k], s[(k + 1) % 3] = height - .04 * i, w
        r = [0, 0, 0]
        r[k] = 45 * i + twist
        out.append(b.box(center, s, mt, rot=r, like=out[0] if out else None, **kw))
    return out


def roundel(b, x, y, r, z0, depth, mt, **kw):
    """Stepped round plate facing along z, painted in one piece: three cubes, the middle one 0.02 proud."""
    k, q = round(r * .6), round(r * .82)
    return [b.cube((x - r, y - k, z0), (2 * r, 2 * k, depth), mt, **kw), b.cube((x - k, y - r, z0), (2 * k, 2 * r, depth), mt, **kw),
            b.cube((x - q, y - q, z0 - .02), (2 * q, 2 * q, depth + .04), mt, **kw)]


def hoop(b, center, radius, height, thick, mt, axis='y', skip=(), **kw):
    """Octagonal ring; opposite staves share their picture."""
    r = b.ring(center, radius, height, thick, mt, sides=8, axis=axis, skip=skip, **kw)
    if not skip:
        for i in range(2, 8):
            r[i].like = r[i % 2]
    return r


def porthole(b, c, d, r=4, glass=None, rim=None):
    """Round-ish window: bronze ring with a glass plug. c = centre on the wall, d = 'north' 'south' 'east' 'west'."""
    glass, rim = glass or glass_dark, rim or verd_calm
    n = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}[d]
    c = np.array(c, float)
    ax = 2 if n[2] else 0
    o = 0 if ax == 2 else 2

    def box(du, dv, w, h, dep, m, out=0.0):
        s = np.zeros(3)
        s[o], s[1], s[ax] = w, h, dep
        p = c.copy()
        p[o] += du
        p[1] += dv
        p += np.array(n) * (out + dep / 2 - 1)
        return b.box(p, s, m)
    t = 2
    return [box(0, 0, 2 * r - 1, 2 * r - 1, 1.6, glass),
            box(0, r, 2 * r - 2, t, 3, rim), box(0, -r, 2 * r - 2, t, 3, rim),
            box(-r, 0, t, 2 * r - 2, 3, rim), box(r, 0, t, 2 * r - 2, 3, rim)]


EMBLEM_BELL = """
...##...
...##...
..####..
..####..
.######.
.######.
.######.
########
........
...##...
"""
EMBLEM_WAVE = """
..##........
.#..#..##...
#....##..#..
..........##
"""


def banner(m, parent, name, x, y, z, w, L, segs=3, back=False, emblem=EMBLEM_BELL, gravity=.55, lean=0, swallow=True, side=False):
    """Hanging pennant in tintable grey. Bones name, name2 .. nameN, each a spring. Top edge at (x, y, z)."""
    p, out = m[parent] if isinstance(parent, str) else parent, []
    seg = L / segs
    for i in range(segs):
        nm = name if i == 0 else '%s%d' % (name, i + 1)
        b = p.bone(nm, (x, y - seg * i, z), (lean if i == 0 else 0, 0, 0))
        ww = w - (1 if i == segs - 1 else 0)
        size = (.0, seg, ww) if side else (ww, seg, .0)
        frm = (x, y - seg * (i + 1), z - ww / 2) if side else (x - ww / 2, y - seg * (i + 1), z)
        mt = cloth if i < segs - 1 or not swallow else cloth_tail
        if size[2] == 0 or size[0] == 0:                              # half a unit thick, so it has two lit faces
            s = list(size)
            f = list(frm)
            k = 0 if side else 2
            s[k] = 1.0
            f[k] -= .5
        c = b.cube(f, s, mt, solid=False, drop=('up down' if 0 < i < segs - 1 else 'down' if i == segs - 1 else ''))
        if emblem and i == (segs - 1) // 2:
            c.art('ew' if side else 'ns', emblem, {'#': '-2'}, at='center')
        if i == 0:
            c.art('ew' if side else 'ns', '#' * int(ww), {'#': '-2'}, at=(0, 1))
        m.spring(nm, stiffness=26 - 5 * i, damping=4.2, gravity=gravity, drag=1.2, max=34, inertia=.8)
        out.append(b)
        p = b
    return out


def _tail(t):
    if t.side and t.w >= 4:
        d = np.abs(t.u - (t.w - 1) / 2)
        t.cut(t.v > t.h - 1 - (t.w / 2 - d) * .95)
        t.add((t.v == 0), 0)


cloth_tail = mat.custom(CLOTH, fn=_tail, level=.80, grad=.4)


def chainlinks(b, c, n, mt=None, step=5.0, size=3.0, th=1.2, k0=0):
    """n iron links downwards from c, every second one turned. Links are open frames of four bars... drawn as cut-out cubes."""
    mt = mt or link
    out = []
    for i in range(n):
        y = c[1] - step * i
        if (i + k0) % 2:
            out.append(b.cube((c[0] - th / 2, y - step - 1, c[2] - size / 2), (th, step + 1.6, size), mt, solid=False))
        else:
            out.append(b.cube((c[0] - size / 2, y - step - 1, c[2] - th / 2), (size, step + 1.6, th), mt, solid=False))
    return out


def _link(t):
    if t.side and min(t.w, t.h) >= 3:
        t.cut((t.u > 0) & (t.u < t.w - 1) & (t.v > 1) & (t.v < t.h - 2))


link = mat.custom(IRON, fn=_link, level=.55)
link_verd = mat.custom(BRONZE, fn=_link, level=.5)


def anchor(b, x, y, z, mt=None, stockm=None, barnacle=True, turned=False):
    """The kotwica: 34 units tall, flukes in the x plane (z plane when turned). (x, y, z) = its lowest point."""
    mt, stockm = mt or iron_rust, stockm or wood_big
    s = 0

    def P(dx, dy, dz=0):
        return (x + dz, y + dy, z + dx) if turned else (x + dx, y + dy, z + dz)

    def S(a, h, d):
        return (d, h, a) if turned else (a, h, d)

    def cube(c, sz, m_, rz=0, **kw):
        return b.box(P(*c), S(*sz), m_, rot=((-rz, 0, 0) if turned else (0, 0, rz)), **kw)
    cube((0, 16.5), (4, 25, 4), mt)                                    # shank
    cube((0, 3.2), (8, 5.2, 5), mt)                                    # crown
    for k in (-1, 1):
        cube((6.0 * k, 4.4), (8.5, 4.2, 4.2), mt, rz=24 * k)
        cube((11.3 * k, 8.8), (4, 8, 4), mt, rz=-22 * k)
        cube((12.0 * k, 11.2), (2, 8, 9), mt, rz=24 * k)               # palm
        cube((13.2 * k, 15.6), (1.6, 4, 4.6), mt, rz=-18 * k)          # bill
    cube((0, 25), (5.4, 5, 5.4), iron)
    if turned:
        b.box((x, y + 25, z), (22, 4, 4), stockm)
        for k in (-1, 1):
            b.box((x + 7.6 * k, y + 25, z), (2, 4.8, 4.8), iron)
    else:
        b.box((x, y + 25, z), (4, 4, 22), stockm)
        for k in (-1, 1):
            b.box((x, y + 25, z + 7.6 * k), (4.8, 4.8, 2), iron)
    cube((0, 31.6), (8, 7, 2), ringm)
    if barnacle:
        cube((2.0, 9.5, 1.6), (2, 2, 2), shellm, rz=20)
        cube((-7.2, 7.4, 1.8), (2, 1.6, 2), shellm, rz=-30)
    return b


def _ringm(t):
    big = t.w >= 7 or t.h >= 7
    if big and min(t.w, t.h) >= 6:
        r = np.maximum(np.abs(t.u - (t.w - 1) / 2) - (t.w / 2 - t.h / 2), 0)
        c = (t.border == 0) & (np.abs(t.u - (t.w - 1) / 2) + np.abs(t.v - (t.h - 1) / 2) > (t.w + t.h) / 2 - 1.6)
        t.cut((t.border >= 2) | c)


ringm = mat.custom(IRON, fn=_ringm, level=.55)


EMBLEM_ANCHOR = """
....##....
...#..#...
....##....
..######..
....##....
....##....
#...##...#
##..##..##
.########.
...####...
"""


def gull(m, parent, x, y, z, yaw=0, k=''):
    """A herring gull, seven cubes, bones gull, gull_head, gull_wing_l/r. Faces -Z before yaw."""
    WH = mat.plain(ramp(['#8e8f98', '#b4b4b8', '#d2d1cf', '#e9e6df', '#f6f3ea']), level=.62)
    GR = mat.plain(ramp(['#4e525c', '#6d727b', '#8b9197', '#a9aeb0']), level=.55)
    BEAK = mat.plain('#c08a4a')
    g = parent.bone('gull' + k, (x, y, z), (0, yaw, 0))
    g.cube((x - 2, y + 2, z - 3), (4, 4, 7), WH)
    g.cube((x - 1.5, y + 3.4, z + 3.6), (3, 1.6, 3.4), GR, rot=(-8, 0, 0))
    g.cube((x - 1.4, y, z - .4), (1, 2.4, 1), BEAK)
    g.cube((x + .4, y, z - .4), (1, 2.4, 1), BEAK)
    h = g.bone('gull_head' + k, (x, y + 5.4, z - 2))
    hd = h.cube((x - 1.5, y + 5, z - 4.4), (3, 3.6, 3.4), WH)
    hd.art('ew', '#', {'#': '#2a2530'}, at=(1, 1)).art('north', '#.#', {'#': '#2a2530'}, at=(0, 1))
    h.cube((x - .5, y + 5.8, z - 6.6), (1, 1.4, 2.4), BEAK)
    for s, n in ((-1, 'l'), (1, 'r')):
        w = g.bone('gull_wing%s_%s' % (k, n), (x + 2 * s, y + 5.6, z - 2))
        w.cube((x + (2 if s > 0 else -3), y + 2.6, z - 2.4), (1, 3.2, 8), GR)
    return g


def rubble(b, pieces, solid=False):
    """Loose chunks: list of (x, y, z, sx, sy, sz, rx, ry, rz, material)."""
    return [b.box((x, y, z), (sx, sy, sz), mt, rot=(rx, ry, rz), solid=solid) for x, y, z, sx, sy, sz, rx, ry, rz, mt in pieces]


def pile(b, seed, radius, n, height, mats, size=(6, 14), flat=.6):
    """A low heap of chunks inside `radius`, biggest in the middle. Deterministic."""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        q = (i + .5) / n
        a = i * 2.399 + r.uniform(-.3, .3)
        d = radius * q ** .6 * r.uniform(.85, 1.0)
        s = np.interp(q, [0, 1], [size[1], size[0]]) * r.uniform(.85, 1.15)
        sx, sy, sz = np.round([s * r.uniform(.9, 1.3), s * flat * r.uniform(.7, 1.1), s * r.uniform(.8, 1.1)]) + 0.0
        sy = max(sy, 3)
        y = height * (1 - q) ** 1.2 * .8 + sy * .32
        out.append((d * np.cos(a), y, d * np.sin(a), sx, sy, sz, *(float(v) for v in np.round([r.uniform(-16, 16), r.uniform(0, 90), r.uniform(-16, 16)])), mats[i % len(mats)]))
    return rubble(b, out)


def gone(c, *bones):
    """Bones that exist only inside a clip are kept at scale 0 by idle."""
    for b in bones:
        c.scale(b, {0: 0.0})


def barnacles(b, spots_, mt=None):
    for x, y, z, k, rx, rz in spots_:
        b.box((x, y, z), (k + 1, k, k + 1), mt or shellm, rot=(rx, 15 * k, rz))


def tide(m, y=18, rough=5, bones=None, amount=.55):
    """Old water line: greenish stain with a ragged border and a thin salt rim above it."""
    m.decal(below(y, rough, 5.0), ramp=SALT_LOW, bones=bones, mats=[WALL, WALL_CALM, STONE, CAP], level=-.02, lock=False, halo=.07)


def cutout(b, center, art, mt, axis='x', pal=None, thick=0, **kw):
    """Flat cut-out from string art ('.' = hole). axis = horizontal direction of the drawing."""
    from nk.paint import rows
    r = rows(art)
    h, w = len(r), len(r[0])
    A = np.array([list(x) for x in r])
    x, y, z = center
    size = (w, h, 0) if axis == 'x' else (0, h, w)
    face = 'north' if axis == 'x' else 'west'
    c = b.plane((x - size[0] / 2, y - h / 2, z - size[2] / 2), size, mt, **kw)
    fl = axis == 'x'

    def fn(t):
        B = A[:, ::-1] if fl else A
        t.cut(B == '.')
        for ch, e in (pal or {}).items():
            k = B == ch
            if isinstance(e, tuple):
                t.set(k, ramp=e[0], add=e[1])
            elif isinstance(e, str):
                t.color(k, e)
            else:
                t.add(k, e)
        up = np.roll(B == '.', 1, 0)
        up[0] = True
        t.add((B != '.') & up, .14)
    c.paint(face, fn)
    return c


# ------------------------------------------------------------------------------------------------ falling masonry
def _slerp(A, B, s):
    from nk.runtime import rodrigues, rotvec
    v = rotvec(B @ A.T)
    return rodrigues(v * s) @ A


def tumble(c, bone, t0, t1, to, rot=(0, 0, 0), mid=None, up=0.0, hop=1.5, rock=5.0, settle=0.0, power=1.5):
    """World-space fall of one chunk inside clip c. Until t0 the bone follows its parents and keys, then it flies free, lands at t1
    with `mid` (a point in cube coordinates, default the pivot) at `to` and world rotation `rot`, hops once and rocks to rest.
    up = extra height of the arc, settle = how far it still sinks. Call it for parents before children."""
    from nk.anim import _unwrap, eulerb
    from nk.geom import rot3
    from nk.runtime import rodrigues
    m = c.m
    b = m[bone]
    n = max(int(round(c.length * 60)), 12)
    ts = np.linspace(0, c.length, n + 1)
    P = c._world(b.parent.name if b.parent else None, ts)
    W = c._world(b.name, ts)
    mid = np.array(b.pivot if mid is None else mid, float)
    i0 = int(np.searchsorted(ts, t0))
    R0, p0 = W[i0, :3, :3].copy(), (W[i0] @ np.append(mid, 1))[:3]
    R1, p1 = rot3(rot), np.array(to, float)
    ax = np.cross([0, 1, 0], p1 - p0)
    ax = ax / max(np.linalg.norm(ax), 1e-6)
    for i in range(i0, n + 1):
        t = ts[i]
        if t < t1:
            s = (t - t0) / (t1 - t0)
            p = p0 + (p1 - p0) * s
            p[1] = p0[1] + (p1[1] - p0[1]) * s * s + up * 4 * s * (1 - s)
            R = _slerp(R0, R1, s ** power)
        else:
            q = t - t1
            T = .20
            y = hop * 4 * (q / T) * (1 - q / T) if q < T else hop * .3 * 4 * ((q - T) / .13) * (1 - (q - T) / .13) if q < T + .13 else 0
            p = p1 + [0, y - settle * min(1, q / .6), 0]
            a = np.radians(rock) * np.exp(-6 * q) * np.sin(q * 17)
            R = rodrigues(ax * a) @ R1
        M = np.eye(4)
        M[:3, :3] = R
        M[:3, 3] = p - R @ mid
        W[i] = M
    L = np.linalg.inv(P) @ W
    e = _unwrap(eulerb(L[:, :3, :3]))
    bind = np.array(b.rot)
    e = e - bind
    e -= 360 * np.round(e[0] / 360)
    pv = np.append(np.array(b.pivot), 1)
    c.fixed[(b.name, 'rot')] = (ts, e)
    c.fixed[(b.name, 'pos')] = (ts, (L @ pv)[:, :3] - np.array(b.pivot))
    return c


def taut(c, bone, to_bone, point, until=None, loose=None, dur=.4):
    """Keeps a rope bone tight: the bone is built along its own +z from its pivot, and is turned and stretched in every frame so that
    its far end stays on `point` (cube coordinates of to_bone). until = time it snaps, loose = (rx, ry, rz) it falls to afterwards."""
    from nk.anim import _unwrap, eulerb
    m = c.m
    b = m[bone]
    pv = np.array(b.pivot, float)
    L0 = np.linalg.norm(np.array(point, float) - pv)
    n = max(int(round(c.length * 30)), 6)
    ts = np.linspace(0, c.length, n + 1)
    P = c._world(b.parent.name, ts)
    Q = c._world(to_bone, ts)
    d = (np.linalg.inv(P) @ Q @ np.append(np.array(point, float), 1))[:, :3] - pv
    L = np.linalg.norm(d, axis=1)
    z = d / L[:, None]
    x = np.cross([0, 1, 0], z)
    x /= np.linalg.norm(x, axis=1)[:, None]
    M = np.stack([x, np.cross(z, x), z], -1)
    e = _unwrap(eulerb(M)) - np.array(b.rot)
    k = L / L0
    if until is not None:
        f = np.clip((ts - until) / dur, 0, 1)[:, None] ** 2
        i = int(np.searchsorted(ts, until))
        e = np.where(ts[:, None] < until, e, e[i] * (1 - f) + (np.array(loose) - np.array(b.rot)) * f)
        k = np.where(ts < until, k, k[i] * (1 - f[:, 0]) + f[:, 0])
    c.fixed[(bone, 'rot')] = (ts, e)
    c.fixed[(bone, 'scale')] = (ts, np.stack([k * 0 + 1, k * 0 + 1, k], -1))
    return c


def rope_bone(parent, name, a, b, thick=1.4, mt=None, side=0.0):
    """Rope from a to b as a bone that taut() can keep tight. side = the rope is doubled at +-side in x."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    L = np.linalg.norm(d)
    rx = -np.degrees(np.arctan2(d[1], np.hypot(d[0], d[2])))
    r = parent.bone(name, tuple(a), (float(rx), float(np.degrees(np.arctan2(d[0], d[2]))), 0))
    for s_ in ((-side, side) if side else (0,)):
        r.cube((a[0] + s_ - thick / 2, a[1] - thick / 2, a[2]), (thick, thick, L), mt or rope)
    return r
