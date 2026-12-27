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
SALT = ramp(['#5d5663', '#81777d', '#a59a95', '#c3b8a9', '#dbd1be', '#eee7d6'])
SALT_LOW = ramp(['#47474f', '#626566', '#7f837c', '#9a9c8e', '#b4b3a1', '#cbc8b5'])          # below the old water line
CRUST = ramp(['#8d8789', '#b3aca5', '#d2cbbd', '#e8e1d1', '#f6f1e4'])
TIMBER = ramp(['#29222a', '#3b3135', '#50423f', '#67564c', '#81705f', '#9d8f7b'])
TIMBER_PALE = ramp(['#3d3539', '#57494a', '#73625a', '#8f7e6e', '#aa9b87', '#c4b8a3'])
VERDI = ramp(['#21404a', '#315a5e', '#467670', '#639382', '#86b09a', '#afccb4', '#d6e6cf'])
BRONZE = ramp(['#2e2127', '#4a3431', '#6b4b38', '#8c6640', '#ac854f', '#cba768', '#e6cc93'])
BRASS = ramp(['#3a2a2a', '#5f4532', '#87663a', '#ae8a47', '#cfae63', '#e8d08f', '#f7eac0'])
IRON = ramp(['#1f2129', '#30333c', '#444852', '#5b606a', '#777d84', '#9ba19f'])
ROPE = '#a8946f'
CLOTH = ramp(['#8f8c8b', '#a7a4a1', '#bebbb6', '#d2cfc9', '#e3e0d9', '#f0ede6'])
MOSS = ramp('#74844f', n=5, dark=.22, light=.14)
KELP = ramp('#56693f', n=5, dark=.2, light=.16)
DARK = ramp(['#1f1b24', '#2c2630', '#3b333c', '#4d434a', '#62565a'])
LIGHT = ramp(['#2f5a5e', '#4f8582', '#7db5a8', '#aedcca', '#d8f3e2', '#f4fff4'])


# ------------------------------------------------------------------------------------------------ materials
class Salt(Material):
    """Big salt bricks. Joints line up across cubes (they follow model height), fade out under a smooth salt crust,
    so there are calm fields next to readable masonry. course = brick height, length = mean brick length."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else ramp(r))
    light = dict(level=0.60, edge=0.9, ao=0.95)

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
    light = dict(level=0.62, edge=1.1)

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
        n = t.noise(5, 6, 5, salt=14) + .3 * t.noise(2.2, salt=15) + .75 * ((t.border == 0) & (t.lit > .02)) - .6 * (1 - t.ao)
        th = np.interp(self.raw, [0, .1, .25, .5, .75, 1], [2.4, 1.05, .72, .15, -.4, -2])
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
        if not t.side or min(t.w, t.h) < 5 or (self.faces and t.face not in self.faces):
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
                np.minimum(D, d / max(ww, .3), out=D)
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
        core = D < .62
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
        t.set(core & ~hole & (D < .3), level=.08, lock=True)
        rim = ~on & (np.roll(on, 1, 0) | np.roll(on, 1, 1)) & (t.v > 0) & (t.u > 0) & (t.rnd(t.u // 2, t.v // 2, salt=3) < .55)
        t.alpha[rim] = 1
        t.set(rim, ramp=self.rim, level=.8, lock=True)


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
            m = E // 2
            r = np.hypot(x - m, (v - m - 1) * 1.0)
            on = (v < 1) | (v >= h - 1) | (x == 0) | (np.abs(r - m) < .55) & (v < m + 2) | (x == m) & (v >= h - 3)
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
        q = (t.u + t.v)
        gl = (np.abs(q - (t.w * .55)) < 1) & (r > core + 1) & (r < radius - 1)
        t.set(gl, level=.9 - dim)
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
wood = mat.wood(TIMBER, plank=5, knots=.18, detail=.85, level=.5)
wood_big = mat.wood(TIMBER, plank=0, knots=0, detail=.8, level=.5)
wood_nailed = mat.wood(TIMBER, plank=5, knots=.12, detail=.8, nails=IRON, level=.5)
wood_pale = mat.wood(TIMBER_PALE, plank=4, knots=.2, detail=.8, level=.5)
verd = Verd(VERDI)
verd_raw = Verd(VERDI, raw=.5)
verd_calm = Verd(VERDI, raw=.12, hammered=.2, streaks=.7)
verd_riv = Verd(VERDI, raw=.18, rivets=True, rivet_every=4)
bronze = mat.brass(BRONZE, patina=VERDI, patina_share=.22, hammered=.3, shine=.6)
brass = mat.brass(BRASS, shine=.8, hammered=.15, level=.52)
iron = mat.iron(IRON, hammered=.45, shine=.35)
iron_rust = mat.iron(IRON, hammered=.45, shine=.3, patina='#7d5240', patina_share=.16)
rope = mat.rope(ROPE)
rope_dark = mat.rope('#7e6c56')
cloth = mat.linen(CLOTH, folds=.5, weave=.25, level=.62)
kelp = mat.kelp(KELP, wavy=True)
moss = mat.moss(MOSS)
shellm = mat.shell(ramp('#d8c9b0', n=5, dark=.28, light=.12), gloss=.2)
void = mat.plain(DARK, level=.3, detail=.4)
glass_dark = mat.custom(ramp(['#1d2a36', '#2a3f4b', '#3d5a63', '#5f858a', '#a3c9c4']), fn=lambda t: (
    t.set((t.u + t.v == max(2, t.w // 2)) & (t.v < t.h - 1), level=.95, lock=True), t.add(t.v >= t.h - 2, -.12)), level=.42, edge=.3)
crack_salt = lambda **kw: Crack(DARK, **kw)
rubble_m = salt(ao=0, contact=0, crust=0, show=.8, grad=0, level=.52)
rubble_low = salt(ramp=SALT_LOW, ao=0, contact=0, crust=0, show=.8, grad=0, level=.5)
rubble_wood = mat.wood(TIMBER, plank=5, knots=.1, ao=0, contact=0, grad=0, level=.5)
rubble_verd = Verd(VERDI, ao=0, contact=0, grad=0, raw=.3)


# ------------------------------------------------------------------------------------------------ parts
def drum(b, x, z, y0, h, w, mat_, cut=None, yaw=0, top=True, **kw):
    """Fake-round block of masonry: crossed boxes with stepped corners. w = width, cut = corner step (default w/5)."""
    c = round(w / 5) if cut is None else cut
    p = (x, y0 + h / 2, z)
    kw.setdefault('rot', (0, yaw, 0))
    q = dict(pivot=p, **kw)
    out = [b.cube((x - w / 2, y0, z - w / 2 + c), (w, h, w - 2 * c), mat_, **q),
           b.cube((x - w / 2 + c, y0, z - w / 2), (w - 2 * c, h, w), mat_, **q)]
    if w >= 26:                                                        # a third box rounds the step
        s = round(w - c * .85)
        s -= (s - w) % 2 and 1
        out.append(b.cube((x - s / 2, y0, z - s / 2), (s, h - .02, s), mat_, **q) if s < w - 1 else out[0])
        if out[-1] is out[0]:
            out.pop()
    return out


def porthole(b, c, d, r=4, glass=None, rim=None):
    """Round-ish window: bronze ring with a glass plug. c = centre on the wall, d = 'north' 'south' 'east' 'west'."""
    glass, rim = glass or glass_dark, rim or verd_raw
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
        c = b.cube(f, s, mt, solid=False, drop=('up down' if 0 < i < segs - 1 else ''))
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


cloth_tail = mat.custom(CLOTH, fn=_tail, level=.60)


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
