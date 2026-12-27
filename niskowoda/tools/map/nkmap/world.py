"""The voxel world and every brush. Coordinates are Minecraft block coordinates, boxes are inclusive on both ends.
y is always a block y; only `feet` parameters mean "feet stand at this height" (= y of the solid block + 1)."""
import copy, fnmatch, math
import numpy as np
from . import noise
from .paint import Paint, Mix, Grad, By, as_paint, fam, Fam
from .states import db, occupancy_bits, BlockError

X0, Y0, Z0 = -168, 32, -120
SX, SY, SZ = 336, 112, 240
X1, Y1, Z1 = X0 + SX - 1, Y0 + SY - 1, Z0 + SZ - 1
DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west', 'up': 'down', 'down': 'up'}
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
CCW = {v: k for k, v in CW.items()}


class Palette:
    def __init__(self):
        self.key, self.names, self.props, self.locked, self.index = [], [], [], [], {}
        self._lut = {}
        self.add('minecraft:air', {}, False)
        self.by_text = {'air': 0, 'minecraft:air': 0}

    def add(self, name, props, locked):
        k = (name, tuple(sorted(props.items())), locked)
        i = self.index.get(k)
        if i is None:
            i = self.index[k] = len(self.names)
            if i > 65535:
                raise RuntimeError('palette overflow')
            self.names.append(name)
            self.props.append(dict(props))
            self.locked.append(locked)
            self.key.append(k)
        return i

    def id(self, text):
        i = self.by_text.get(text)
        if i is None:
            name, props, given = db.parse(text)
            # an explicit stair shape or fence/wall/pane side is respected by the connection pass
            locked = bool(given & {'shape', 'north', 'south', 'east', 'west', 'up'}) and db.kind(name) in ('stairs', 'wall', 'fence', 'pane')
            i = self.by_text[text] = self.add(name, props, locked)
        return i

    def text(self, i, full=False):
        name, props = self.names[i], self.props[i]
        d = db.default(name) if db.props(name) is not None else {}
        kv = [f'{k}={v}' for k, v in sorted(props.items()) if full or name.startswith('niskowoda:') or d.get(k) != v]
        return name + (f"[{','.join(kv)}]" if kv else '')

    def lut(self, key, fn, dtype):
        """Per palette id table, extended as the palette grows."""
        t = self._lut.get(key)
        n = len(self.names)
        if t is None or len(t) < n:
            old = 0 if t is None else len(t)
            t2 = np.zeros(n, dtype)
            if old:
                t2[:old] = t
            for i in range(old, n):
                t2[i] = fn(i)
            self._lut[key] = t = t2
        return t

    def info(self, i):
        return db.state_info(self.names[i], self.props[i])

    def bits(self):
        def f(i):
            b, tall = occupancy_bits(self.info(i)[0])
            return b | (256 if tall else 0)
        return self.lut('bits', f, np.uint16)

    def occludes(self):
        def f(i):
            boxes, _, occ, _ = self.info(i)
            return occ and len(boxes) == 1 and tuple(boxes[0]) == (0, 0, 0, 16, 16, 16)
        return self.lut('occ', f, bool)

    def light(self):
        return self.lut('light', lambda i: self.info(i)[1], np.uint8)


class World:
    def __init__(self):
        self.a = np.zeros((SY, SZ, SX), np.uint16)
        self.pal = Palette()
        self.bio = np.zeros((SZ, SX), np.uint8)
        self.biomes = []
        self.bounds = [(X0, Y0, Z0, X1, Y1, Z1)]
        self.name = 'world'
        self.clipped = [0]

    # -- views ------------------------------------------------------------------------------------------------
    def view(self, bounds, name='view'):
        """Same blocks, but writes outside `bounds` (one box or a list of boxes, inclusive) are dropped."""
        v = copy.copy(self)
        v.bounds = [tuple(bounds)] if np.isscalar(bounds[0]) else [tuple(b) for b in bounds]
        v.name = name
        v.clipped = [0]
        return v

    def _slices(self, b):
        x0, y0, z0, x1, y1, z1 = b
        return (slice(y0 - Y0, y1 - Y0 + 1), slice(z0 - Z0, z1 - Z0 + 1), slice(x0 - X0, x1 - X0 + 1))

    @staticmethod
    def _norm(b):
        x0, y0, z0, x1, y1, z1 = (int(math.floor(v)) for v in b)
        return min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)

    def _clip(self, b):
        x0, y0, z0, x1, y1, z1 = b
        bx = self.bounds
        ux0, uy0, uz0 = (min(q[i] for q in bx) for i in range(3))
        ux1, uy1, uz1 = (max(q[i] for q in bx) for i in range(3, 6))
        c = (max(x0, ux0, X0), max(y0, uy0, Y0), max(z0, uz0, Z0), min(x1, ux1, X1), min(y1, uy1, Y1), min(z1, uz1, Z1))
        return c if c[0] <= c[3] and c[1] <= c[4] and c[2] <= c[5] else None

    @staticmethod
    def grid(b):
        """Open grids Y,Z,X of a box, float block centres are +0.5."""
        x0, y0, z0, x1, y1, z1 = b
        Y = np.arange(y0, y1 + 1).reshape(-1, 1, 1)
        Z = np.arange(z0, z1 + 1).reshape(1, -1, 1)
        X = np.arange(x0, x1 + 1).reshape(1, 1, -1)
        return X, Y, Z

    def _bounds_mask(self, b):
        if len(self.bounds) == 1:
            return None
        X, Y, Z = self.grid(b)
        m = False
        for q in self.bounds:
            m = m | ((X >= q[0]) & (X <= q[3]) & (Y >= q[1]) & (Y <= q[4]) & (Z >= q[2]) & (Z <= q[5]))
        return m

    def put(self, box, mask, paint, where=None):
        """Every brush ends here. box: inclusive box; mask: None, or fn(X,Y,Z)->bool array on the (clipped) box."""
        box = self._norm(box)
        c = self._clip(box)
        if c is None:
            self.clipped[0] += 1
            return 0
        if c != box:
            self.clipped[0] += 1
        X, Y, Z = self.grid(c)
        shape = (c[4] - c[1] + 1, c[5] - c[2] + 1, c[3] - c[0] + 1)
        m = None if mask is None else np.broadcast_to(np.asarray(mask(X, Y, Z), bool), shape)
        bm = self._bounds_mask(c)
        if bm is not None:
            m = np.broadcast_to(bm, shape) if m is None else m & bm
        sub = self.a[self._slices(c)]
        if where is not None:
            wm = self._where(sub, where, X, Y, Z)
            m = wm if m is None else m & wm
        paint = as_paint(paint)
        if paint is None:
            paint = 'air'
        if isinstance(paint, str):
            if paint == 'keep':
                return 0
            i = self.pal.id(paint)
            if m is None:
                sub[...] = i
                return sub.size
            sub[m] = i
            return int(m.sum())
        if m is None:
            m = np.ones(shape, bool)
        yy, zz, xx = np.nonzero(m)
        if not len(yy):
            return 0
        ids = np.array([self.pal.id(b if b else 'air') if b != 'keep' else 65535 for b in paint.blocks], np.int64)
        k = ids[np.asarray(paint.pick(xx + c[0], yy + c[1], zz + c[2])).astype(int)]
        keep = k != 65535
        sub[yy[keep], zz[keep], xx[keep]] = k[keep]
        return int(keep.sum())

    # -- selecting --------------------------------------------------------------------------------------------
    def _where(self, sub, where, X=None, Y=None, Z=None):
        if callable(where):
            return np.broadcast_to(where(X, Y, Z), sub.shape)
        if isinstance(where, (list, tuple, set)):
            m = np.zeros(sub.shape, bool)
            for q in where:
                m |= self._where(sub, q, X, Y, Z)
            return m
        neg = where.startswith('!')
        q = where[1:] if neg else where
        m = self.block_lut(q)[sub]
        return ~m if neg else m

    def block_lut(self, q):
        """'air', 'solid' (has collision), 'full' (hides its neighbours), 'open' (no collision), or a name pattern."""
        if q == 'air':
            t = np.zeros(len(self.pal.names), bool)
            t[0] = True
            return t
        if q == 'solid':
            return (self.pal.bits() & 255) > 0
        if q == 'open':
            return (self.pal.bits() & 255) == 0
        if q == 'full':
            return self.pal.occludes()
        base, _, prop = q.partition('[')
        pat = base if ':' in base else 'minecraft:' + base
        want = dict(kv.split('=') for kv in prop.rstrip(']').split(',')) if prop else {}
        return np.array([fnmatch.fnmatchcase(n, pat) and all(p.get(k) == v for k, v in want.items())
                         for n, p in zip(self.pal.names, self.pal.props)], bool)

    def get(self, x, y, z):
        if not (X0 <= x <= X1 and Y0 <= y <= Y1 and Z0 <= z <= Z1):
            return 'minecraft:air'
        return self.pal.text(int(self.a[y - Y0, z - Z0, x - X0]))

    def region(self, x0, y0, z0, x1, y1, z1):
        """Copy of palette ids, order [y, z, x]."""
        return self.a[self._slices(self._norm((x0, y0, z0, x1, y1, z1)))].copy()

    def solid(self, x0, y0, z0, x1, y1, z1):
        return self.block_lut('solid')[self.region(x0, y0, z0, x1, y1, z1)]

    def top(self, x0, z0, x1, z1, y_from=Y1, y_to=Y0, what='solid'):
        """Height map [z, x]: y of the highest matching block at or below y_from, or y_to-1 when there is none."""
        m = self.block_lut(what)[self.region(x0, y_to, z0, x1, y_from, z1)]
        h = m.shape[0] - 1 - np.argmax(m[::-1], axis=0) + y_to
        return np.where(m.any(axis=0), h, y_to - 1)

    # -- boxes ------------------------------------------------------------------------------------------------
    def set(self, x, y, z, b):
        self.put((x, y, z, x, y, z), None, b)

    def fill(self, x0, y0, z0, x1, y1, z1, b, where=None):
        return self.put((x0, y0, z0, x1, y1, z1), None, b, where)

    box = fill

    def clear(self, x0, y0, z0, x1, y1, z1):
        return self.put((x0, y0, z0, x1, y1, z1), None, 'air')

    def walls(self, x0, y0, z0, x1, y1, z1, b, t=1, where=None):
        """Four sides, t thick (inwards)."""
        x0, y0, z0, x1, y1, z1 = self._norm((x0, y0, z0, x1, y1, z1))
        self.put((x0, y0, z0, x1, y1, z1),
                 lambda X, Y, Z: (X < x0 + t) | (X > x1 - t) | (Z < z0 + t) | (Z > z1 - t), b, where)

    def hollow(self, x0, y0, z0, x1, y1, z1, wall, floor=None, ceil=None, inside='air', t=1):
        x0, y0, z0, x1, y1, z1 = self._norm((x0, y0, z0, x1, y1, z1))
        if inside is not None:
            self.fill(x0 + t, y0 + 1, z0 + t, x1 - t, y1 - 1, z1 - t, inside)
        self.walls(x0, y0, z0, x1, y1, z1, wall, t)
        self.fill(x0 + t, y0, z0 + t, x1 - t, y0, z1 - t, floor or wall)
        self.fill(x0 + t, y1, z0 + t, x1 - t, y1, z1 - t, ceil or wall)

    def edges_of(self, x0, y0, z0, x1, y1, z1, b):
        """The 12 edges of a box: beams of a timber frame."""
        x0, y0, z0, x1, y1, z1 = self._norm((x0, y0, z0, x1, y1, z1))
        self.put((x0, y0, z0, x1, y1, z1), lambda X, Y, Z: (((X == x0) | (X == x1)).astype(int) + ((Y == y0) | (Y == y1))
                 + ((Z == z0) | (Z == z1))) >= 2, b)

    # -- round things (centres are continuous: a centre of -0.5+0.5=0 lies between blocks -1 and 0) -------------
    def cylinder(self, cx, cz, y0, y1, r, b, t=None, where=None, squash=(1, 1), axis='y'):
        """Solid cylinder, or a tube of thickness t. cx,cz are continuous. axis='x': cx,cz are then (z, y) of the
        axis and y0..y1 is the x range; axis='z': cx,cz are (x, y) and y0..y1 the z range."""
        def f(u, v):
            d = np.hypot((u + 0.5 - cx) / squash[0], (v + 0.5 - cz) / squash[1])
            return (d <= r) if t is None else (d <= r) & (d > r - t)
        rx, rz = r * squash[0], r * squash[1]
        lo0, hi0, lo1, hi1 = math.floor(cx - rx), math.ceil(cx + rx), math.floor(cz - rz), math.ceil(cz + rz)
        if axis == 'y':
            return self.put((lo0, y0, lo1, hi0, y1, hi1), lambda X, Y, Z: f(X, Z), b, where)
        if axis == 'x':
            return self.put((y0, lo1, lo0, y1, hi1, hi0), lambda X, Y, Z: f(Z, Y), b, where)
        return self.put((lo0, lo1, y0, hi0, hi1, y1), lambda X, Y, Z: f(X, Y), b, where)

    def disc(self, cx, cz, y, r, b, t=None, where=None):
        return self.cylinder(cx, cz, y, y, r, b, t, where)

    def ellipsoid(self, cx, cy, cz, rx, ry, rz, b, t=None, where=None, cut=None):
        """cut='up' keeps the upper half (a dome), 'down' the lower half (a bowl)."""
        def m(X, Y, Z):
            dx, dy, dz = X + 0.5 - cx, Y + 0.5 - cy, Z + 0.5 - cz
            q = (dx / rx) ** 2 + (dy / ry) ** 2 + (dz / rz) ** 2 <= 1
            if t is not None:
                q = q & ~((dx / max(rx - t, .1)) ** 2 + (dy / max(ry - t, .1)) ** 2 + (dz / max(rz - t, .1)) ** 2 <= 1)
            if cut == 'up':
                q = q & (dy > 0)
            if cut == 'down':
                q = q & (dy < 0)
            return q
        return self.put((cx - rx - 1, cy - ry - 1, cz - rz - 1, cx + rx + 1, cy + ry + 1, cz + rz + 1), m, b, where)

    def sphere(self, cx, cy, cz, r, b, t=None, where=None):
        return self.ellipsoid(cx, cy, cz, r, r, r, b, t, where)

    def dome(self, cx, y, cz, r, b, t=1, height=None, where=None):
        return self.ellipsoid(cx, y, cz, r, height or r, r, b, t, where, cut='up')

    def cone(self, cx, cz, y0, h, r, b, t=None, where=None):
        def m(X, Y, Z):
            d = np.hypot(X + 0.5 - cx, Z + 0.5 - cz)
            rr = r * (1 - (Y - y0) / float(h))
            q = d <= rr
            return q if t is None else q & (d > rr - t)
        return self.put((cx - r - 1, y0, cz - r - 1, cx + r + 1, y0 + h - 1, cz + r + 1), m, b, where)

    # -- lines and curves --------------------------------------------------------------------------------------
    @staticmethod
    def catmull(points, step=0.35, tension=0.5):
        p = np.asarray(points, float)
        if len(p) == 2:
            n = max(2, int(np.linalg.norm(p[1] - p[0]) / step))
            return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
        q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
        out = []
        for i in range(1, len(q) - 2):
            a, b, c, d = q[i - 1:i + 3]
            n = max(2, int(np.linalg.norm(c - b) / step))
            t = np.linspace(0, 1, n, endpoint=(i == len(q) - 3))[:, None]
            m1, m2 = (c - a) * tension, (d - b) * tension
            out.append((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m1 + (-2 * t ** 3 + 3 * t ** 2) * c + (t ** 3 - t ** 2) * m2)
        return np.vstack(out)

    def curve(self, points, b, r=0.5, r_end=None, where=None, squash_y=1.0):
        """Thick catmull-rom curve through points (continuous xyz). r -> r_end tapers. Use for hulls ribs, roots, ropes."""
        pts = self.catmull(points)
        rs = np.linspace(r, r if r_end is None else r_end, len(pts))
        rm = max(rs.max(), 0.5) + 1
        lo, hi = np.floor(pts.min(0) - rm), np.ceil(pts.max(0) + rm)
        box = self._norm((lo[0], lo[1], lo[2], hi[0], hi[1], hi[2]))
        x0, y0, z0, x1, y1, z1 = box
        vol = np.zeros((y1 - y0 + 1, z1 - z0 + 1, x1 - x0 + 1), bool)
        for (px, py, pz), rr in zip(pts, rs):
            if rr <= 0.75:
                i = (int(math.floor(py)) - y0, int(math.floor(pz)) - z0, int(math.floor(px)) - x0)
                if all(0 <= q < s for q, s in zip(i, vol.shape)):
                    vol[i] = True
                continue
            k = int(math.ceil(rr))
            cy, cz, cx = int(math.floor(py)), int(math.floor(pz)), int(math.floor(px))
            Y, Z, X = np.ogrid[cy - k:cy + k + 1, cz - k:cz + k + 1, cx - k:cx + k + 1]
            m = (X + .5 - px) ** 2 + ((Y + .5 - py) / squash_y) ** 2 + (Z + .5 - pz) ** 2 <= rr * rr
            sl = (slice(cy - k - y0, cy + k + 1 - y0), slice(cz - k - z0, cz + k + 1 - z0), slice(cx - k - x0, cx + k + 1 - x0))
            if min(s.start for s in sl) >= 0:
                t = vol[sl]
                t |= m[:t.shape[0], :t.shape[1], :t.shape[2]]
        full = (x0, y0, z0)

        def mask(X, Y, Z):
            return vol[Y - full[1], Z - full[2], X - full[0]]
        return self.put(box, mask, b, where)

    def line(self, p0, p1, b, r=0.5, where=None):
        return self.curve([p0, p1], b, r, where=where)

    def rope(self, p0, p1, b, sag=2.0, where='air'):
        """Hanging chain or rope: a parabola with the given sag. Pass e.g. 'iron_chain[axis=y]' or a fence."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        t = np.linspace(0, 1, 9)[:, None]
        pts = p0 + (p1 - p0) * t
        pts[:, 1] -= 4 * sag * (t * (1 - t))[:, 0]
        return self.curve(pts, b, 0.5, where=where)

    # -- arches -----------------------------------------------------------------------------------------------
    @staticmethod
    def arch_profile(d, hw, style='round', rise=None):
        """Height of the opening above its spring line at lateral distance d (continuous) from the middle."""
        d = np.abs(np.asarray(d, float))
        if style == 'flat':
            h = np.zeros_like(d)
        elif style == 'pointed':
            k = 1.25 * hw
            h = np.sqrt(np.maximum(0, (hw + k) ** 2 - (d + k) ** 2))
            if rise:
                h = h * rise / math.sqrt((hw + k) ** 2 - k ** 2)
        else:
            h = np.sqrt(np.maximum(0, hw ** 2 - d ** 2)) * ((rise if rise is not None else (hw if style == 'round' else hw * 0.45)) / hw)
        return np.where(d <= hw, h, -1e3)

    def tunnel(self, x0, z0, x1, z1, y0, spring, axis, style='round', rise=None, b='air', band=None, thick=1, where=None):
        """Opening with a curved top over the footprint x0..x1, z0..z1, floor block level y0 (first open block), straight
        sides up to y0+spring, running along axis 'x' or 'z'. With `band`, a ring of that block `thick` wide is laid
        around it first (voussoirs or a vault shell)."""
        x0, x1 = min(x0, x1), max(x0, x1)
        z0, z1 = min(z0, z1), max(z0, z1)
        lo, hi = (z0, z1) if axis == 'x' else (x0, x1)
        c, hw = (lo + hi + 1) / 2, (hi - lo + 1) / 2
        rm = float(np.max(self.arch_profile(np.array([0.0]), hw, style, rise)))
        ys = y0 + spring

        def shape(grow):
            def m(X, Y, Z):
                L = (Z if axis == 'x' else X) + 0.5 - c
                h = self.arch_profile(L * hw / (hw + grow), hw, style, rise) * ((rm + grow) / rm if rm > 0 else 1)
                if rm == 0 and grow:
                    h = h + grow
                return (np.abs(L) <= hw + grow) & (Y + 0.5 <= ys + h) & (Y >= y0)
            return m
        top = int(math.ceil(ys + rm)) + 1
        if band:
            g = thick
            box = (x0, y0, z0 - g, x1, top + g, z1 + g) if axis == 'x' else (x0 - g, y0, z0, x1 + g, top + g, z1)
            inner = shape(0)
            outer = shape(g)
            self.put(box, lambda X, Y, Z: outer(X, Y, Z) & ~inner(X, Y, Z), band, where)
        return self.put((x0, y0, z0, x1, top, z1), shape(0), b, where)

    def vault(self, x0, z0, x1, z1, y0, spring, axis, shell, style='round', rise=None, thick=2, ribs=0, rib=None, floor=None, carve=True):
        """A vaulted passage: shell, optional ribs every `ribs` blocks (they stick inwards by 1), floor under it."""
        self.tunnel(x0, z0, x1, z1, y0, spring, axis, style, rise, 'air' if carve else 'keep', shell, thick)
        if floor:
            self.fill(x0, y0 - 1, z0, x1, y0 - 1, z1, floor)
        if ribs:
            a0, a1 = (x0, x1) if axis == 'x' else (z0, z1)
            for a in range(a0 + ribs // 2, a1 + 1, ribs):
                lo, hi = (z0, z1) if axis == 'x' else (x0, x1)
                f = (a, lo + 1, a, hi - 1) if axis == 'x' else (lo + 1, a, hi - 1, a)
                self.arch_rib(f[0], f[1], f[2], f[3], y0 + spring, axis, rib or shell, style, rise)

    def arch_rib(self, x0, z0, x1, z1, ys, axis, b, style='round', rise=None, thick=1, where=None):
        """Only the curved band of an arch whose inner opening is the given footprint, from the spring line ys up."""
        lo, hi = (z0, z1) if axis == 'x' else (x0, x1)
        c, hw = (lo + hi + 1) / 2, (hi - lo + 1) / 2
        rm = float(self.arch_profile(np.array([0.0]), hw, style, rise)[0])

        def m(X, Y, Z):
            L = (Z if axis == 'x' else X) + 0.5 - c
            hi_ = self.arch_profile(L * hw / (hw + thick), hw, style, rise) * (rm + thick) / max(rm, .1)
            lo_ = self.arch_profile(L, hw, style, rise)
            return (Y + 0.5 <= ys + hi_) & (Y + 0.5 > ys + lo_) & (np.abs(L) <= hw + thick)
        box = (x0, ys, z0 - thick, x1, ys + rm + thick + 1, z1 + thick) if axis == 'x' else (x0 - thick, ys, z0, x1 + thick, ys + rm + thick + 1, z1)
        return self.put(box, m, b, where)

    # -- walking surfaces --------------------------------------------------------------------------------------
    @staticmethod
    def _walk_blocks(feet):
        """feet heights (array) -> (y of the full block below, bool: a bottom slab lies on top of it)"""
        q = np.floor(np.asarray(feet) * 2 + 0.5) / 2
        full = np.floor(q).astype(int) - 1
        return full, (q - np.floor(q)) > 0.25

    def surface(self, x0, z0, x1, z1, feet_fn, mat, thick=2, base=None, clear=0, mask=None):
        """Walkable height field with half-block steps: feet_fn(X, Z) -> feet height. The surface is mat.block (whole
        heights) or mat.slab (half heights); mat.sub is laid `thick` blocks deep under it, or down to `base`.
        `clear` blocks above are opened. mask(X, Z) limits the footprint. X, Z are block centres (…+0.5)."""
        mat = fam(mat)
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        X, Z = np.arange(x0, x1 + 1) + 0.5, (np.arange(z0, z1 + 1) + 0.5)[:, None]
        F = np.broadcast_to(np.asarray(feet_fn(X, Z), float), (z1 - z0 + 1, x1 - x0 + 1))
        M = np.ones(F.shape, bool) if mask is None else np.broadcast_to(mask(X, Z), F.shape)
        full, slab = self._walk_blocks(np.where(M, F, 64))
        fy, hs = full[None], slab[None]
        ylo = int(full[M].min()) if M.any() else 0
        yhi = int(full[M].max()) if M.any() else 0
        if not M.any():
            return F
        lo = min(ylo - thick, base if base is not None else 999)
        ix = lambda A, X, Z: A[0][Z[0, :, 0][:, None] - z0, X[0, 0, :][None, :] - x0][None]
        MM = M[None]
        sub_lo = (lambda f: np.full_like(f, base)) if base is not None else (lambda f: f - thick + 1)
        self.put((x0, lo, z0, x1, yhi, z1), lambda X, Y, Z: ix(MM, X, Z) & (Y < ix(fy, X, Z)) & (Y >= sub_lo(ix(fy, X, Z))), mat.sub)
        self.put((x0, ylo, z0, x1, yhi, z1), lambda X, Y, Z: ix(MM, X, Z) & (Y == ix(fy, X, Z)), mat.block)
        if clear:
            self.put((x0, ylo + 1, z0, x1, yhi + 1 + clear, z1),
                     lambda X, Y, Z: ix(MM, X, Z) & (Y > ix(fy, X, Z)) & (Y <= ix(fy, X, Z) + clear), 'air')
        if hs[MM].any():
            self.put((x0, ylo, z0, x1, yhi + 1, z1), lambda X, Y, Z: ix(MM, X, Z) & ix(hs, X, Z) & (Y == ix(fy, X, Z) + 1), mat.slab)
        return F

    def path_field(self, path, X, Z):
        """Nearest point of a polyline [(x, z, feet), ...] -> (distance, interpolated feet, arc length)."""
        best = np.full(np.broadcast(X, Z).shape, 1e9)
        feet, arc = np.zeros_like(best), np.zeros_like(best)
        s0 = 0.0
        for (ax, az, ay), (bx, bz, by) in zip(path[:-1], path[1:]):
            dx, dz = bx - ax, bz - az
            L = math.hypot(dx, dz)
            t = np.clip(((X - ax) * dx + (Z - az) * dz) / (L * L), 0, 1)
            d = np.hypot(X - ax - t * dx, Z - az - t * dz)
            n = d < best - 1e-6
            best = np.where(n, d, best)
            feet = np.where(n, ay + (by - ay) * t, feet)
            arc = np.where(n, s0 + t * L, arc)
            s0 += L
        return best, feet, arc

    def ramp(self, path, width, mat, thick=2, base=None, clear=5, square=True, mask=None):
        """Walkable ribbon along [(x, z, feet), ...] (continuous coordinates), any direction, half-block steps.
        Keep the slope at 1:2 or flatter on main routes. Returns the bounding box."""
        hw = width / 2
        xs, zs = [p[0] for p in path], [p[1] for p in path]
        x0, x1 = math.floor(min(xs) - hw), math.ceil(max(xs) + hw) - 1
        z0, z1 = math.floor(min(zs) - hw), math.ceil(max(zs) + hw) - 1

        def inside(X, Z):
            d, _, arc = self.path_field(path, X, Z)
            m = d <= hw + 1e-6
            if square:      # flat ends: nothing sticks out before the first or past the last point
                (ax, az, _), (bx, bz, _) = path[0], path[1]
                m = m & ((X - ax) * (bx - ax) + (Z - az) * (bz - az) >= -1e-6)
                (ax, az, _), (bx, bz, _) = path[-1], path[-2]
                m = m & ((X - ax) * (bx - ax) + (Z - az) * (bz - az) >= -1e-6)
            return m if mask is None else m & mask(X, Z)
        self.surface(x0, z0, x1, z1, lambda X, Z: self.path_field(path, X, Z)[1], mat, thick, base, clear, inside)
        return x0, z0, x1, z1

    def stairs(self, x, feet, z, direction, width, steps, mat, base=None, thick=2, clear=5):
        """Flight of real stair blocks going up towards `direction`. (x, z) is the first step on its left-hand side when
        you walk up; the flight is `width` wide to the right. After it you stand at feet+steps."""
        mat = fam(mat)
        dx, dz = DIRS[direction]
        rx, rz = DIRS[CW[direction]]
        for i in range(steps):
            ax, az = x + dx * i, z + dz * i
            bx, bz = ax + rx * (width - 1), az + rz * (width - 1)
            y = feet + i
            lo = base if base is not None else y - thick
            if lo <= y - 1:
                self.fill(ax, lo, az, bx, y - 1, bz, mat.sub)
            s = mat.stairs
            self.fill(ax, y, az, bx, y, bz, f'{s}[facing={direction}]' if isinstance(s, str) else s)
            if clear:
                self.clear(ax, y + 1, az, bx, y + clear, bz)

    def spiral(self, cx, cz, feet0, feet1, r_in, r_out, mat, start=0.0, turns=None, clear=5, ccw=False, core=None, thick=2):
        """Spiral ramp with half-block steps around a continuous centre. start = angle in degrees (0 = east, 90 = south).
        turns: default gives a slope of about 1:2 on the middle radius."""
        mat = fam(mat)
        rm = (r_in + r_out) / 2
        h = feet1 - feet0
        if turns is None:
            turns = abs(h) * 2 / (2 * math.pi * rm)
        x0, x1 = math.floor(cx - r_out), math.ceil(cx + r_out) - 1
        z0, z1 = math.floor(cz - r_out), math.ceil(cz + r_out) - 1
        X, Z = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(z0, z1 + 1) + 0.5)
        d = np.hypot(X - cx, Z - cz)
        ang = (np.degrees(np.arctan2(Z - cz, X - cx)) - start) * (-1 if ccw else 1)
        n = int(math.ceil(turns)) + 1
        for k in range(n):
            t = ((ang % 360) / 360 + k) / turns
            m = (d <= r_out) & (d > r_in) & (t <= 1.0)
            if m.any():
                F = feet0 + h * np.clip(t, 0, 1)
                iz = lambda A, X_, Z_: A[(np.asarray(Z_) - 0.5 - z0).astype(int), (np.asarray(X_) - 0.5 - x0).astype(int)]
                self.surface(x0, z0, x1, z1, lambda a, b: iz(F, a, b), mat, thick, None, clear, lambda a, b: iz(m, a, b))
        if core:
            self.cylinder(cx, cz, min(feet0, feet1) - 1, max(feet0, feet1) + 1, r_in, core)

    # -- roofs ------------------------------------------------------------------------------------------------
    def gable(self, x0, z0, x1, z1, y, mat, axis='x', over=1, steep=1, gable_wall=None):
        """Ridge along `axis`, eaves at block level y, stair blocks (steep=1) or two blocks per step (steep=2)."""
        mat = fam(mat)
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        if axis == 'x':
            a0, a1, l0, l1 = x0 - over, x1 + over, z0 - over, z1 + over
        else:
            a0, a1, l0, l1 = z0 - over, z1 + over, x0 - over, x1 + over
        n = (l1 - l0 + 2) // 2
        up_lo, up_hi = ('south', 'north') if axis == 'x' else ('east', 'west')

        def strip(l, yy, b):
            if axis == 'x':
                self.fill(a0, yy, l, a1, yy, l, b)
            else:
                self.fill(l, yy, a0, l, yy, a1, b)
        for i in range(n):
            lo, hi = l0 + i, l1 - i
            for s in range(steep):
                yy = y + i * steep + s
                if gable_wall is not None and hi - lo > 1:
                    if axis == 'x':
                        for xx in (x0, x1):
                            self.fill(xx, yy, lo + 1, xx, yy, hi - 1, gable_wall)
                    else:
                        for zz in (z0, z1):
                            self.fill(lo + 1, yy, zz, hi - 1, yy, zz, gable_wall)
                top = s == steep - 1
                if lo == hi:
                    strip(lo, yy, mat.slab if top else mat.block)
                else:
                    strip(lo, yy, f'{mat.stairs}[facing={up_lo}]' if top else mat.block)
                    strip(hi, yy, f'{mat.stairs}[facing={up_hi}]' if top else mat.block)
        return y + n * steep

    def hip(self, x0, z0, x1, z1, y, mat, over=1, steep=1, fill=None):
        """Four-sided roof."""
        mat = fam(mat)
        x0, x1, z0, z1 = min(x0, x1) - over, max(x0, x1) + over, min(z0, z1) - over, max(z0, z1) + over
        i = 0
        while x0 <= x1 and z0 <= z1:
            for s in range(steep):
                yy = y + i * steep + s
                if fill:
                    self.fill(x0, yy, z0, x1, yy, z1, fill)
                if s == steep - 1:
                    self.fill(x0, yy, z0, x1, yy, z0, f'{mat.stairs}[facing=south]')
                    self.fill(x0, yy, z1, x1, yy, z1, f'{mat.stairs}[facing=north]')
                    self.fill(x0, yy, z0, x0, yy, z1, f'{mat.stairs}[facing=east]')
                    self.fill(x1, yy, z0, x1, yy, z1, f'{mat.stairs}[facing=west]')
                else:
                    self.walls(x0, yy, z0, x1, yy, z1, mat.block)
            x0, x1, z0, z1, i = x0 + 1, x1 - 1, z0 + 1, z1 - 1, i + 1
        return y + i * steep

    pointed_roof = hip

    # -- terrain ----------------------------------------------------------------------------------------------
    def terrain(self, x0, z0, x1, z1, height, layers, base=Y0, clear_to=None, mask=None, where=None):
        """Height field. height(X, Z) -> top block y (float ok). layers: [(depth, paint), ..., (None, paint)] from the top."""
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        X, Z = np.arange(x0, x1 + 1), np.arange(z0, z1 + 1)[:, None]
        H = np.broadcast_to(np.floor(np.asarray(height(X, Z), float)), (len(Z), len(X))).astype(int)
        M = np.ones(H.shape, bool) if mask is None else np.broadcast_to(mask(X, Z), H.shape)
        if not M.any():
            return H
        g = lambda A, X, Z: A[Z[0, :, 0][:, None] - z0, X[0, 0, :][None] - x0][None]
        hmin, hmax = int(H[M].min()), int(H[M].max())
        if clear_to is not None and clear_to >= hmin:
            self.put((x0, hmin + 1, z0, x1, clear_to, z1), lambda X, Y, Z: g(M, X, Z) & (Y > g(H, X, Z)), 'air')
        d0 = 0
        for depth, paint in layers:
            if depth is None:
                self.put((x0, base, z0, x1, hmax - d0, z1), lambda X, Y, Z: g(M, X, Z) & (Y <= g(H, X, Z) - d0), paint, where)
                break
            d1 = d0 + depth
            self.put((x0, max(base, hmin - d1), z0, x1, hmax - d0, z1),
                     lambda X, Y, Z: g(M, X, Z) & (Y <= g(H, X, Z) - d0) & (Y > g(H, X, Z) - d1), paint, where)
            d0 = d1
        return H

    def rubble(self, cx, cz, y, r, h, b, seed=0, slab=None, where='air', squash=(1, 1)):
        """Irregular heap standing on y (first free block level)."""
        def hh(X, Z):
            d = np.hypot((X + .5 - cx) / squash[0], (Z + .5 - cz) / squash[1]) / r
            n = noise.fbm(X, 0, Z, 4, 2, seed)
            return h * np.clip(1 - d ** 1.6, 0, 1) * (0.55 + 0.9 * n)

        def m(X, Y, Z):
            return Y + 0.5 <= y + hh(X, Z)
        rx, rz = r * squash[0] + 1, r * squash[1] + 1
        self.put((cx - rx, y, cz - rz, cx + rx, y + 1.5 * h + 1, cz + rz), m, b, where)
        if slab:
            self.put((cx - rx, y, cz - rz, cx + rx, y + 1.5 * h + 1, cz + rz),
                     lambda X, Y, Z: (Y + 0.5 > y + hh(X, Z)) & (Y <= y + hh(X, Z)) & (hh(X, Z) > 0.3), slab, where)

    # -- repainting and weathering (none of these changes collision unless the paint does) ----------------------
    def replace(self, box, frm, to, where=None):
        """Replace blocks matching `frm` inside box by a paint. where(X,Y,Z)->bool narrows it further."""
        return self.put(box, where, to, frm)

    def recolor(self, box, table, chance=1.0, where=None, scale=None, seed=0):
        """Swap materials but keep shapes: table {'stone_brick': 'niskowoda:salt_brick'} turns stone_bricks, ..._stairs,
        ..._slab, ..._wall into the matching members, keeping all properties. chance + scale give blotches."""
        c = self._clip(self._norm(box))
        if c is None:
            return 0
        sub = self.a[self._slices(c)]
        X, Y, Z = self.grid(c)
        lut = np.arange(len(self.pal.names) + 0, dtype=np.int64)
        for i in np.unique(sub):
            n = self.pal.names[i]
            for a, b in table.items():
                a = a if ':' in a else 'minecraft:' + a
                b = b if ':' in b else 'minecraft:' + b
                if n == a or n.startswith(a):
                    suf = n[len(a):]
                    for t in (b + suf, b + ('s' if suf == '' else suf), b + ('' if suf == 's' else suf), b.rstrip('s') + suf):
                        if db.props(t) is not None:
                            p = {k: v for k, v in self.pal.props[i].items() if k in db.props(t)}
                            d = dict(db.default(t))
                            d.update(p)
                            j = self.pal.add(t, d, self.pal.locked[i])
                            if len(lut) <= j:
                                lut = np.append(lut, np.arange(len(lut), j + 1))
                            lut[i] = j
                            break
                    break
        m = np.ones(sub.shape, bool)
        if chance < 1:
            u = noise.white(X, Y, Z, seed) if not scale else Mix({'a': chance, 'b': 1 - chance}, scale, seed).pick(X, Y, Z)
            m &= np.broadcast_to((u < chance) if not scale else (u == 0), sub.shape)
        if where is not None:
            m &= np.broadcast_to(where(X, Y, Z), sub.shape)
        bm = self._bounds_mask(c)
        if bm is not None:
            m &= bm
        new = lut[sub]
        ch = m & (new != sub)
        sub[ch] = new[ch]
        return int(ch.sum())

    def exposed(self, box, faces='any'):
        """Mask [y,z,x] of occluding blocks touching something that does not occlude. faces: any, top, side, bottom, edge
        (= exposed on two perpendicular sides, the corners you would chip)."""
        c = self._norm(box)
        x0, y0, z0, x1, y1, z1 = c
        occ = self.pal.occludes()
        pad = np.zeros((y1 - y0 + 3, z1 - z0 + 3, x1 - x0 + 3), bool)
        cc = (max(x0 - 1, X0), max(y0 - 1, Y0), max(z0 - 1, Z0), min(x1 + 1, X1), min(y1 + 1, Y1), min(z1 + 1, Z1))
        pad[cc[1] - y0 + 1:cc[4] - y0 + 2, cc[2] - z0 + 1:cc[5] - z0 + 2, cc[0] - x0 + 1:cc[3] - x0 + 2] = occ[self.a[self._slices(cc)]]
        s = pad[1:-1, 1:-1, 1:-1]
        up, dn = ~pad[2:, 1:-1, 1:-1], ~pad[:-2, 1:-1, 1:-1]
        n, so = ~pad[1:-1, :-2, 1:-1], ~pad[1:-1, 2:, 1:-1]
        we, ea = ~pad[1:-1, 1:-1, :-2], ~pad[1:-1, 1:-1, 2:]
        side = n | so | we | ea
        r = {'any': up | dn | side, 'top': up, 'bottom': dn, 'side': side,
             'edge': ((up | dn) & side) | ((n | so) & (we | ea))}[faces]
        return s & r

    def cracks(self, box, table, scale=9, width=0.06, seed=0):
        """Replace along thin branching lines, e.g. {'stone_bricks': 'cracked_stone_bricks'}."""
        for a, b in table.items():
            self.put(box, lambda X, Y, Z: noise.ridge(X, Y * 1.3, Z, scale, seed) > 1 - width, b, a)

    def moss(self, box, table, ground=None, reach=5, amount=1.0, scale=4, seed=0):
        """Overgrowth that is thick near the ground and fades out `reach` blocks up. ground: y, default box bottom.
        table {'stone_bricks': 'mossy_stone_bricks'} ; stairs/slabs/walls: use recolor() the same way."""
        g = box[1] if ground is None else ground
        for a, b in table.items():
            self.put(box, lambda X, Y, Z: noise.fbm(X, Y, Z, scale, 3, seed) * amount > 0.25 + 0.75 * np.clip((Y - g) / reach, 0, 1), b, a)

    def chip(self, box, blocks=None, chance=0.12, to='air', scale=5, seed=0):
        """Missing corners: exposed edges of full blocks are removed (or replaced by `to`). CHANGES COLLISION."""
        c = self._norm(box)
        e = self.exposed(c, 'edge')

        def m(X, Y, Z):
            n = Mix({'a': chance, 'b': 1 - chance}, scale, seed).pick(X, Y, Z) == 0
            return e[Y - c[1], Z - c[2], X - c[0]] & n
        return self.put(box, m, to, blocks)

    def scatter(self, box, b, density=0.1, scale=6, seed=0, on='solid', cluster=0.7, where=None):
        """Put blocks on top of floors (air cell with a matching full block below). cluster 0 = even, 1 = tight patches."""
        c = self._clip(self._norm(box))
        if c is None:
            return 0
        x0, y0, z0, x1, y1, z1 = c
        y0 = max(y0, Y0 + 1)
        if y0 > y1:
            return 0
        c = (x0, y0, z0, x1, y1, z1)
        under = self.a[self._slices((x0, y0 - 1, z0, x1, y1 - 1, z1))]
        lut = self.block_lut(on) if isinstance(on, str) else np.any([self.block_lut(q) for q in on], axis=0)
        ok = lut[under] & self.pal.occludes()[under]

        def m(X, Y, Z):
            v = noise.fbm(X, Y, Z, scale, 2, seed)
            p = density * ((1 - cluster) + cluster * np.clip((v - 0.5) * 6, 0, 1) * 2.5)
            q = ok & (noise.white(X, Y, Z, seed + 9) < p)
            return q if where is None else q & where(X, Y, Z)
        return self.put(c, m, b, 'air')

    def hang(self, box, b, density=0.08, length=(1, 5), scale=5, seed=0, tip=None, under='full'):
        """Hanging strands from ceilings: vines, roots, chains. b goes all the way, `tip` replaces the last block."""
        x0, y0, z0, x1, y1, z1 = c = self._clip(self._norm(box))
        reg = self.region(x0, y0, z0, x1, min(y1 + 1, Y1), z1)
        solid = self.block_lut(under)[reg]
        air = reg == 0
        X, Z = np.arange(x0, x1 + 1), np.arange(z0, z1 + 1)[:, None]
        for y in range(reg.shape[0] - 2, -1, -1):
            n = noise.fbm(X, y0 + y, Z, scale, 2, seed)
            p = noise.white(X, y0 + y, Z, seed + 3)
            hit = air[y] & solid[y + 1] & (p < density * np.clip((n - 0.4) * 5, 0, 2.5))
            for iz, ix in zip(*np.nonzero(hit)):
                L = length[0] + int(noise.white(x0 + ix, y, z0 + iz, seed + 4) * (length[1] - length[0] + 1))
                for k in range(L):
                    if y - k < 0 or not air[y - k, iz, ix]:
                        break
                    last = k == L - 1 or y - k - 1 < 0 or not air[y - k - 1, iz, ix]
                    self.set(x0 + ix, y0 + y - k, z0 + iz, tip if (last and tip) else b)

    # -- props ------------------------------------------------------------------------------------------------
    def prop(self, x, y, z, name, facing=None, **props):
        """One block with properties; facing is dropped if the block has none."""
        n = name if ':' in name else 'minecraft:' + name
        p = db.props(n)
        if facing and (p is None or 'facing' in p):
            props['facing'] = facing
        if p is not None:
            props = {k: v for k, v in props.items() if k in p}
        self.set(x, y, z, name + (f"[{','.join(f'{k}={str(v).lower()}' for k, v in props.items())}]" if props else ''))

    def fence_line(self, points, y, b):
        """Fence / wall / pane run through [(x, z), ...] in straight or diagonal legs."""
        for (ax, az), (bx, bz) in zip(points[:-1], points[1:]):
            n = max(abs(bx - ax), abs(bz - az), 1)
            for i in range(n + 1):
                self.set(round(ax + (bx - ax) * i / n), y, round(az + (bz - az) * i / n), b)

    def biome(self, x0, z0, x1, z1, name):
        if name not in self.biomes:
            self.biomes.append(name)
        x0, x1 = max(min(x0, x1), X0), min(max(x0, x1), X1)
        z0, z1 = max(min(z0, z1), Z0), min(max(z0, z1), Z1)
        self.bio[z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1] = self.biomes.index(name)

    # -- whole world -------------------------------------------------------------------------------------------
    def mirror(self):
        """West half -> east half (x -> -1-x), with facing, hinges, shapes and rotations flipped."""
        lut = np.zeros(len(self.pal.names), np.uint16)
        for i in range(len(lut)):
            lut[i] = self.pal.add(self.pal.names[i], db.mirror_props(self.pal.names[i], self.pal.props[i])
                                  if self.pal.props[i] else {}, self.pal.locked[i])
        h = SX // 2
        self.a[:, :, h:] = lut[self.a[:, :, :h]][:, :, ::-1]
        self.bio[:, h:] = self.bio[:, :h][:, ::-1]

    def compact(self):
        """Merge locked/unlocked duplicates and drop unused palette entries."""
        used = np.unique(self.a)
        if used[0] != 0:
            used = np.insert(used, 0, 0)
        p = Palette()
        lut = np.zeros(len(self.pal.names), np.uint16)
        for i in used:
            lut[i] = p.add(self.pal.names[i], self.pal.props[i], False)
        self.a[...] = lut[self.a]
        self.pal = p
