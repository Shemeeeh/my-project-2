"""The painter. A `Tex` is one cube face being painted; every texel knows where it is and what surrounds it.

Painting is done in *levels* (0 dark .. 1 light) plus a ramp per texel. Colours only appear at the very end, when the
level is cut into the discrete steps of the ramp. So stripes, stains and prints keep the light underneath them.
"""
import numpy as np
from .color import Ramp, ramp as make_ramp, rgb, to_oklab
from .geom import FACE, texels

LEFT, RIGHT, UP, DOWN = 0, 1, 2, 3


def hash01(*k):
    """Deterministic 0..1 value from integer arrays."""
    x = np.uint64(0x9E3779B97F4A7C15)
    for v in k:
        v = (np.asarray(v).astype(np.int64) & 0xFFFFFFFF).astype(np.uint64)
        with np.errstate(over='ignore'):
            x = (x ^ (v + np.uint64(0x632BE5AB))) * np.uint64(0xFF51AFD7ED558CCD)
            x = x ^ (x >> np.uint64(29))
            x = x * np.uint64(0xC4CEB9FE1A85EC53)
            x = x ^ (x >> np.uint64(32))
    return (x & np.uint64(0xFFFFFF)).astype(np.float64) / 0xFFFFFF


def noise3(p, seed=0):
    """Smooth value noise, -1..1, p is (...,3)."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                out = out + w * hash01(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c, seed)
    return np.clip((out - 0.5) * 2.6, -1, 1)


class Tex:
    def __init__(self, model, cube, face, geo):
        self.m, self.cube, self.face, self.bone = model, cube, face, cube.bone
        for k, v in geo.items():
            setattr(self, k, v)
        h, w = self.h, self.w
        self.v, self.u = np.mgrid[0:h, 0:w]
        self.seed = cube.seed
        self.lvl = np.full((h, w), 0.5)
        self.rid = np.zeros((h, w), int)
        self.alpha = np.ones((h, w))
        self.fix = np.zeros((h, w, 3), np.uint8)
        self.fixed = np.zeros((h, w), bool)
        self.glow = np.zeros((h, w))
        self.lock = np.zeros((h, w), bool)       # survives the despeckle pass
        self.side = face not in ('up', 'down')
        n, du, dv, ua, va = FACE[face]
        self.ua, self.va = ua, va
        s = np.array(cube.hi) - np.array(cube.lo)
        W, H, D = s
        # ring: continuous column index around the vertical axis; row: from the top of the cube
        start = {'east': 0, 'north': D, 'west': D + W, 'south': 2 * D + W}.get(face)
        self.ring = self.u + int(round(start)) if start is not None else self.u
        self.row = self.v if self.side else self.v
        self.seen = self.cover < 1
        self.shift = 0.0                         # set by comb(): decals follow the tufts too

    # ---------------------------------------------------------------- coordinates
    def grain(self, axis='auto'):
        """(a, b, end): a = texel index along `axis` ('x','y','z'; '-y' counts from the top down), b = continuous
        index around that axis, end = this face is an end cap."""
        s = np.array(self.cube.hi) - np.array(self.cube.lo)
        if axis == 'auto':
            axis = 'xyz'[int(np.argmax(s + np.array([0, 0.01, 0])))]
        neg = axis.startswith('-')
        k = 'xyz'.index(axis[-1])
        q = np.round((self.lpos - np.array(self.cube.lo)) - 0.5).astype(int)     # integer texel in the box
        q = np.maximum(q, 0)
        N = np.array([texels(x)[0] for x in s])
        i, j = [(2, 1), (0, 2), (0, 1)][k]        # the two axes around k
        if self.ua == k or self.va == k:
            a = q[..., k]
            if neg:
                a = N[k] - 1 - a
            o = j if (self.ua == j or self.va == j) else i      # in-plane axis that is not the grain
            f = 1 if self.nl[({i, j} - {o}).pop()] > 0 else 0
            # walk around: (i,lo..hi | j hi) (j hi..lo | i hi) ...
            if o == i:
                b = q[..., i] if f == 0 else 2 * N[i] + N[j] - 1 - q[..., i]
            else:
                b = N[i] + q[..., j] if f == 1 else 2 * N[i] + 2 * N[j] - 1 - q[..., j]
            return a, b, False
        return q[..., self.va], q[..., self.ua], True

    def rnd(self, *k, salt=0):
        return hash01(*k, self.seed * 131 + salt)

    def noise(self, sx=3.0, sy=None, sz=None, salt=0):
        """Coherent -1..1 blobs in bone space; they flow over edges and from cube to cube."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        return noise3((self.bpos + 100.37) / np.array([sx, sy, sz]), self.bone.seed * 17 + salt)

    def blobs(self, size=4.0, share=0.25, salt=0):
        """Boolean clusters covering about `share` of the surface."""
        n = self.noise(size, size, size, salt)
        return n > np.interp(share, [0, .1, .25, .5, .75, .9, 1], [1.1, .72, .42, 0, -.42, -.72, -1.1])

    @property
    def border(self):
        """Distance in texels to the nearest edge of this face (0 at the edge)."""
        return np.minimum(np.minimum(self.u, self.w - 1 - self.u), np.minimum(self.v, self.h - 1 - self.v))

    def comb(self, flow='-y', depth=2, width=1, salt=0):
        """Drag tone and colour along the flow by a different amount per strand, so every border turns into tufts."""
        a, b, end = self.grain(flow)
        n = int(a.max()) + 1
        if end or n < 3:
            return
        depth = min(depth, n // 3)
        c = b // width
        tooth = np.floor(self.rnd(c, salt=salt + 71) * (depth + 0.999)).astype(int)
        tooth = np.where((c % 2 == 0) & (tooth == 0), min(1, depth), tooth)
        back = np.minimum(tooth, a)
        vert = self.va == 'xyz'.index(flow[-1])
        g = np.gradient(a.astype(float), axis=0 if vert else 1)
        s = 1 if g.flat[0] > 0 else -1
        v, u = (self.v - s * back, self.u) if vert else (self.v, self.u - s * back)
        self.lvl, self.rid = self.lvl[v, u], self.rid[v, u]
        d = self.dirs[3] if vert else self.dirs[1]
        self.shift = -s * back[..., None] * d

    # ---------------------------------------------------------------- canvas
    def ramp(self, r):
        return self.m._ramp_id(r)

    def fill(self, r):
        self.rid[:] = self.ramp(r)

    def add(self, mask, amount):
        self.lvl = self.lvl + np.asarray(mask, float) * amount

    def set(self, mask, ramp=None, level=None, add=0.0, lock=False):
        """Change ramp and/or level where mask is true."""
        mask = np.asarray(mask, bool)
        if ramp is not None:
            self.rid[mask] = self.ramp(ramp)
            self.fixed[mask] = False
        if level is not None:
            self.lvl = np.where(mask, level, self.lvl)
        self.lvl = self.lvl + mask * add
        if lock:
            self.lock |= mask

    def color(self, mask, c, glow=0.0, lock=True):
        mask = np.asarray(mask, bool)
        self.fix[mask] = rgb(c)
        self.fixed |= mask
        self.glow = np.where(mask, glow, self.glow)
        self.alpha = np.where(mask, 1.0, self.alpha)
        if lock:
            self.lock |= mask

    def cut(self, mask):
        self.alpha = np.where(mask, 0.0, self.alpha)

    # ---------------------------------------------------------------- shared light
    def light(self, level=0.53, grad=1.0, face=1.0, edge=1.0, contact=1.0, ao=1.0):
        nx, ny, nz = self.n
        L = np.full((self.h, self.w), level + self.cube.tone + self.bone.tone)
        L += face * (0.12 * max(ny, 0) - 0.15 * max(-ny, 0) - 0.02 * max(nz, 0))
        self.key = -0.55 * nx - 0.83 * nz                      # soft key light from the front left, makes round things round
        L += face * 0.045 * self.key * (abs(ny) < 0.9)
        L += grad * 0.24 * (self.yrel - 0.5) * self.m.gradient
        if self.h >= 4 and abs(ny) < 0.7:                      # every form turns a little on its own
            L += grad * 0.09 * (0.5 - self.v / (self.h - 1))
        L -= ao * 0.52 * np.clip(1 - self.ao - 0.04, 0, 1) ** 0.95
        for c, r, a in self.m.lights:
            d = np.linalg.norm(self.pos - c, axis=-1) / r
            L += a * np.clip(1 - d, 0, 1)
        breakup = self.noise(2.6, salt=91)
        hi = np.zeros_like(L)
        for k in range(4):
            dy = self.dirs[k][1]
            ahead = -self.dirs[k][2]
            if edge:
                op = self.open[k]
                if abs(ny) > 0.7:                              # rims of top and bottom faces
                    e = (0.10 + 0.05 * ahead) if ny > 0 else 0.03
                else:
                    e = 0.17 * dy + 0.035 if dy > -0.5 else -0.13
                if min(self.w, self.h) <= 2 and abs(dy) < 0.5 and abs(ny) <= 0.7:
                    e *= 0.3                                   # do not turn thin sticks into stripes
                e = np.where(breakup > -0.45, e, e * 0.35)
                hi = np.where(op & (np.abs(e) > np.abs(hi)), e, hi)
            if contact:
                k1 = 0.21 if dy > 0.5 else (0.12 if dy > -0.5 else 0.11)
                L -= contact * k1 * self.wall1[k]
                if dy > 0.5:
                    L -= contact * 0.11 * np.maximum(self.wall2[k] - self.wall1[k], 0)
        L += edge * hi
        self.lit = edge * hi
        self.lvl = L

    # ---------------------------------------------------------------- finish
    def index(self):
        """Ramp step per texel after removing lonely texels."""
        lens = np.array([len(r) for r in self.m._ramps] or [1])
        n = lens[self.rid]
        idx = np.clip(np.floor(self.lvl * n + 1e-9), 0, n - 1).astype(int)
        code = self.rid * 64 + idx
        code = np.where(self.fixed, 1 << 20, code)
        if self.w > 1 and self.h > 1:
            for _ in range(2):
                p = np.pad(code, 1, constant_values=-1)
                nb = np.stack([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])
                nb = np.where(nb >= 1 << 20, -1, nb)
                same = (nb == code).sum(0)
                votes = np.stack([(nb == nb[k]).sum(0) * (nb[k] >= 0) for k in range(4)])
                best = np.take_along_axis(nb, votes.argmax(0)[None], 0)[0]
                lone = (same == 0) & (votes.max(0) >= 2) & ~self.lock & ~self.fixed
                if not lone.any():
                    break
                code = np.where(lone, best, code)
        rid = np.where(self.fixed, self.rid, code // 64)
        idx = np.where(self.fixed, idx, code % 64)
        return rid, idx

    def render(self):
        """-> (rgba uint8, glow rgba uint8, lock)"""
        rid, idx = self.index()
        out = np.zeros((self.h, self.w, 4), np.uint8)
        for r in np.unique(rid):
            k = rid == r
            out[k, :3] = self.m._ramps[r].colors[idx[k]]
        out[self.fixed, :3] = self.fix[self.fixed]
        out[..., 3] = (np.clip(self.alpha, 0, 1) * 255).round()
        g = out.copy()
        g[..., 3] = (np.clip(self.glow, 0, 1) * 255).round() * (out[..., 3] > 0)
        g[g[..., 3] == 0] = 0
        return out, g, self.lock | self.fixed


# -------------------------------------------------------------------- pixel art on faces
def rows(art):
    """Dedent string art to a list of rows."""
    r = [x.rstrip() for x in art.split('\n')]
    while r and not r[0].strip():
        r.pop(0)
    while r and not r[-1].strip():
        r.pop()
    ind = min((len(x) - len(x.lstrip()) for x in r if x.strip()), default=0)
    r = [x[ind:] for x in r]
    w = max(map(len, r), default=0)
    return [x.ljust(w) for x in r]


def _entry(t, mask, e, base):
    """One palette entry: '#hex', (hex,'glow'), int = step of the ramp below, '+1'/'-2' = relative steps,
    (ramp, step), 'cut'."""
    if e is None:
        return
    if e == 'cut':
        t.cut(mask)
        return
    if isinstance(e, (int, np.integer)):
        n = np.array([len(r) for r in t.m._ramps])[t.rid]
        t.lvl = np.where(mask, (e % n + 0.5) / n, t.lvl)
        t.lock |= mask
        return
    if isinstance(e, str) and e[0] in '+-':
        n = np.array([len(r) for r in t.m._ramps])[t.rid]
        t.lvl = np.where(mask, t.lvl + float(e) / n, t.lvl)
        t.lock |= mask
        return
    if isinstance(e, Ramp):
        t.set(mask, ramp=e, lock=True)
        return
    if isinstance(e, tuple) and len(e) == 2:
        if e[1] == 'glow' or isinstance(e[1], float):
            t.color(mask, e[0], glow=1.0 if e[1] == 'glow' else e[1])
            return
        r = make_ramp(e[0])
        if isinstance(e[1], str):                              # (ramp, '+1'): new ramp, light kept and shifted
            t.set(mask, ramp=r, add=float(e[1]) / len(r), lock=True)
        else:
            t.set(mask, ramp=r, level=(e[1] % len(r) + 0.5) / len(r), lock=True)
        return
    t.color(mask, e)


def stamp(t, art, palette, at=(0, 0), flip=False, base=None):
    """Draw string art. '.', ' ' and unknown letters are skipped. `at` = (column, row) or 'center' or
    ('center', row); negative numbers count from the right / bottom edge."""
    r = rows(art) if isinstance(art, str) else list(art)
    if flip:
        r = [x[::-1] for x in r]
    H, W = len(r), max(map(len, r))
    if at == 'center':
        at = ('center', 'center')
    x = (t.w - W) // 2 if at[0] == 'center' else (at[0] if at[0] >= 0 else t.w - W + at[0] + 1)
    y = (t.h - H) // 2 if at[1] == 'center' else (at[1] if at[1] >= 0 else t.h - H + at[1] + 1)
    grid = np.full((t.h, t.w), ' ')
    for j, line in enumerate(r):
        for i, ch in enumerate(line):
            if 0 <= y + j < t.h and 0 <= x + i < t.w:
                grid[y + j, x + i] = ch
    for ch, e in palette.items():
        k = grid == ch
        if k.any():
            _entry(t, k, e, base)


# -------------------------------------------------------------------- shapes in model space (signed distance, <0 inside)
class Shape:
    def __init__(self, f):
        self.f = f

    def __call__(self, t):
        return self.f(t)

    def __and__(self, o):
        return Shape(lambda t: np.maximum(self(t), o(t)))

    def __or__(self, o):
        return Shape(lambda t: np.minimum(self(t), o(t)))

    def __neg__(self):
        return Shape(lambda t: -self(t))


def band(axis, lo, hi, tilt=(0, 0)):
    """Slab between two coordinates. `tilt` leans it: change of the coordinate per unit of the other two axes."""
    k = 'xyz'.index(axis)
    o = [i for i in range(3) if i != k]
    return Shape(lambda t: np.abs(t.pos[..., k] - t.pos[..., o[0]] * tilt[0] - t.pos[..., o[1]] * tilt[1] - (lo + hi) / 2) - (hi - lo) / 2)


def ball(c, r):
    """Sphere, or ellipsoid when r is a triple."""
    r = np.broadcast_to(np.asarray(r, float), 3)
    return Shape(lambda t: (np.linalg.norm((t.pos - np.asarray(c, float)) / r, axis=-1) - 1) * r.min())


def line(points, r=0.6):
    """Tube around a polyline: cracks, scars, straps, drips."""
    P = [np.asarray(p, float) for p in points]

    def f(t):
        d = np.full(t.pos.shape[:-1], 1e9)
        for a, b in zip(P, P[1:]):
            ab = b - a
            s = np.clip(((t.pos - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
            d = np.minimum(d, np.linalg.norm(t.pos - a - s[..., None] * ab, axis=-1))
        return d - r
    return Shape(f)


def below(y, rough=0.0, scale=3.0):
    """Everything under a height, with a ragged border: mud, wet legs, dipped paws, soot (use -below for above)."""
    def f(t):
        d = t.pos[..., 1] - y
        if rough:
            d = d + rough * noise3(t.pos / np.array([scale, scale * 3, scale]), 5)
        return d
    return Shape(f)


def spots(size=3.0, share=0.2, seed=0):
    """Blotches that ignore cube borders."""
    th = np.interp(share, [0, .1, .25, .5, .75, .9, 1], [1.1, .72, .42, 0, -.42, -.72, -1.1])
    return Shape(lambda t: (th - noise3(t.pos / size, 900 + seed)) * size * 0.5)


def facing(d, cos=0.5):
    """Only faces that look towards `d`, e.g. facing((0,0,-1)) for the front."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    return Shape(lambda t: np.full((t.h, t.w), cos - float(np.dot(t.n, d))))


class Decal:
    def __init__(self, shape, ramp=None, level=0.0, color=None, glow=0.0, rim=0.0, halo=0.0, bones=None, mats=None,
                 cut=False, lock=True, space='model'):
        self.space = space
        self.__dict__.update(shape=shape, ramp=ramp, level=level, clr=color, glow=glow, rim=rim, halo=halo,
                             bones=set([bones] if isinstance(bones, str) else bones) if bones else None, mats=mats, cut=cut, lock=lock)

    def paint(self, t):
        if self.bones and t.bone.name not in self.bones:
            return
        if self.mats and t.mat not in (self.mats if isinstance(self.mats, (list, tuple)) else [self.mats]):
            return
        keep = t.pos
        soft = 0 if self.clr is not None or self.cut else t.shift       # exact lines stay whole on fur
        t.pos = (t.bpos if self.space == 'bone' else keep) + soft
        d = self.shape(t)
        t.pos = keep
        k = d <= 0
        if self.halo:
            t.add((d > 0) & (d <= 1), self.halo)
        if not k.any():
            return
        if self.cut:
            t.cut(k)
            return
        if self.clr is not None:
            t.color(k, self.clr, glow=self.glow)
            return
        t.set(k, ramp=self.ramp, add=self.level, lock=self.lock)
        if self.glow:
            t.glow = np.where(k, self.glow, t.glow)
        if self.rim:
            t.add(k & (d > -1), self.rim)
