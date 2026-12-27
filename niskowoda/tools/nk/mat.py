"""Materials. Each has its own drawing logic; all take a ramp ('#hex', list of colours or Ramp) and share the light.

Common keywords: level (0..1 base tone), grad, edge, contact, ao, face (strength of each part of the light, 1 = normal),
detail (strength of the material's own pattern, 0 = flat), ragged (depth in texels of a torn/tufted free end),
flow ('-y' down, 'z' backwards ...: where fur, folds and torn ends point), glow (0..1).
"""
import numpy as np
from .color import Ramp, ramp as mkramp, skin_ramp, metal_ramp
from .paint import stamp


class Material:
    make = staticmethod(mkramp)
    opaque = True
    light = {}
    flow = '-y'

    def __init__(self, ramp, detail=1.0, ragged=0, rag_width=2, flow=None, glow=0.0, name=None, **kw):
        self.r = self.make(ramp)
        self.detail_k, self.ragged, self.rag_width, self.glow = detail, ragged, rag_width, glow
        self.flow = flow or self.flow
        self.name = name or type(self).__name__.lower()
        self.L = dict(self.light)
        for k in ('level', 'grad', 'edge', 'contact', 'ao', 'face'):
            if k in kw:
                self.L[k] = kw.pop(k)
        self.opt(**kw)

    def opt(self, **kw):
        if kw:
            raise TypeError('%s: unknown option %s' % (self.name, ', '.join(kw)))

    @property
    def st(self):
        return 1.0 / len(self.r)

    def paint(self, t):
        t.fill(self.r)
        t.light(**self.L)
        if self.detail_k:
            self.detail(t, self.detail_k)
        if self.glow:
            t.glow[:] = self.glow
        if self.ragged:
            self.rag(t)

    def detail(self, t, k):
        pass

    def rag(self, t):
        """Tufted or torn free end along the flow."""
        a, b, end = t.grain(self.flow)
        if end:
            return
        n = a.max() + 1
        W = self.rag_width
        col = b // W
        x = b % W
        depth = (t.rnd(col, salt=61) * 0.75 + 0.25) * self.ragged
        depth = depth.round() + (np.abs(x - (W - 1) / 2) > (W - 1) / 2 - 0.01) * (W > 1) * (t.rnd(col, x, salt=62) > 0.35)
        depth = np.minimum(depth, n - 1)
        left = n - 1 - a
        t.cut(left < depth)
        tip = (left >= depth) & (left < depth + 1)
        t.add(tip, -0.6 * self.st)


class Fur(Material):
    """Directional clumps: each clump is a short lit stroke with a dark notch under it. Rest areas stay calm.
    clump = (width, length) in texels, density 0..1."""
    light = dict(edge=0.8)

    def opt(self, clump=(3, 4), density=0.55, second=None, second_share=0.2):
        self.clump, self.density = clump, density
        self.second = mkramp(second) if second is not None else None
        self.second_share = second_share

    def detail(self, t, k):
        cw, cl = self.clump
        a, b, end = t.grain(self.flow)
        st = self.st
        soft = t.noise(6, 5, 6, salt=3)
        t.add(1, soft * 0.45 * st * k)
        if self.second is not None:
            t.set(t.blobs(4.5, self.second_share, salt=8), ramp=self.second)
        if t.w < 2 or t.h < 2:
            return
        t.comb(self.flow, depth=max(cl - 1, 1), width=max(cw - 2, 1))
        if end:
            a, b = t.v, t.u
        c = b // cw
        off = (t.rnd(c, salt=1) * cl).astype(int) + (c % 2) * (cl // 2)
        r = (a + off) // cl
        y, x = (a + off) % cl, b % cw
        h = t.rnd(c, r, salt=2)
        act = (h < self.density * np.clip(0.75 + soft * 0.9, 0.1, 1.4))
        lean = (t.rnd(c, r, salt=4) > 0.5).astype(int)
        mid = np.where(y < cl // 2, (cw - 1) // 2 + lean * (cw % 2 == 0), (cw - 1) // 2 + lean)
        mid = np.clip(mid, 0, cw - 1)
        stroke = act & (x == mid) & (y < cl - 1)
        side = act & (x == np.clip(mid - 1, 0, cw - 1)) & (y < cl // 2) & (cw > 2)
        notch = act & (y == cl - 1) & (x != mid)
        under = act & (y == cl - 2) & (x == np.clip(mid + 1, 0, cw - 1)) & (x != mid)
        amp = 0.9 + 0.5 * t.rnd(c, r, salt=5)
        t.add(stroke, amp * 0.85 * st * k)
        t.add(side, amp * 0.55 * st * k)
        t.add(notch, -amp * 0.8 * st * k)
        t.add(under, -amp * 0.5 * st * k)


class Hair(Material):
    """Long human or horse hair: strands along the flow, one broken band of sheen."""
    make = staticmethod(lambda r: mkramp(r, dark=0.24, light=0.2) if not isinstance(r, Ramp) else r)

    def opt(self, sheen=0.35, strand=2):
        self.sheen, self.strand = sheen, strand

    def detail(self, t, k):
        a, b, end = t.grain(self.flow)
        st = self.st
        if end:
            a, b = t.v, t.u
        n = max(a.max(), 1)
        c = b // self.strand
        v = t.rnd(c, salt=1) - 0.5
        t.add(1, v * 1.5 * st * k)
        part = (t.rnd(b, salt=2) < 0.34) & (a > n * 0.15)
        t.add(part, -0.8 * st * k)
        s = n * self.sheen + (t.rnd(c, salt=3) - 0.5) * 2.4
        if n >= 4:
            t.add(np.abs(a - s) < 0.9, 1.15 * st * k)
            t.add(np.abs(a - s - 2) < 0.9, 0.4 * st * k)


class Skin(Material):
    """Smooth and warm. No pattern: only light, with soft large tone changes. Paint cheeks, nose and lips with art."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else skin_ramp(r))
    light = dict(level=0.67, edge=0.55, contact=0.8, ao=0.85, grad=0.7)

    def opt(self, blush=None):
        self.blush = blush

    def detail(self, t, k):
        t.add(1, t.noise(7, salt=4) * 0.25 * self.st * k)


class Cloth(Material):
    """Linen, wool, canvas. folds 0..1, weave 0..1, hem=ramp or True (a sewn border at the free end), patch=ramp."""
    def opt(self, folds=0.6, weave=0.35, hem=None, stripes=None, stripe_every=5, stripe_width=1, patch=None):
        self.folds, self.weave = folds, weave
        self.hem = self.r if hem is True else (mkramp(hem) if hem is not None else None)
        self.stripes = mkramp(stripes) if stripes is not None else None
        self.every, self.sw = stripe_every, stripe_width
        self.patch = mkramp(patch) if patch is not None else None

    def detail(self, t, k):
        a, b, end = t.grain(self.flow)
        st = self.st
        soft = t.noise(5, 9, 5, salt=1)
        t.add(1, soft * 0.4 * st * k)
        if self.stripes is not None:
            t.set((a if not end else t.v) % self.every < self.sw, ramp=self.stripes)
        n = a.max() + 1
        if self.folds and not end and t.w >= 4 and n >= 4:
            W = 5
            c = (b + (t.rnd(0, salt=7) * W).astype(int)) // W
            x0 = (t.rnd(c, salt=2) * (W - 1)).astype(int)
            x = (b + (t.rnd(0, salt=7) * W).astype(int)) % W
            bend = (a > n * (0.35 + 0.4 * t.rnd(c, salt=3))).astype(int)       # one sideways step makes a fold drape
            top = n * (0.1 + 0.45 * t.rnd(c, salt=4)) * (t.rnd(c, salt=5) > 0.4)
            on = (t.rnd(c, salt=6) < 0.4 + 0.6 * self.folds) & (a >= top)
            t.add(on & (x == np.clip(x0 + bend, 0, W - 1)), -0.95 * st * self.folds ** 0.5 * k)
            t.add(on & (x == np.clip(x0 + bend + 1, 0, W - 1)) & (x0 + bend + 1 < W), 0.75 * st * self.folds ** 0.5 * k)
        if self.weave and t.w > 3 and t.h > 3:
            w = ((t.u + t.v) % 2 == 0) & t.blobs(3.2, 0.32, salt=9) & (np.abs(t.noise(6, salt=10)) < 0.6)
            t.add(w, -0.5 * st * self.weave * k)
        if self.hem is not None and not end and n >= 4:
            left = n - 1 - a
            t.set(left < 1, ramp=self.hem, add=-0.3 * st)
            t.add(left == 1, 0.35 * st)
            t.add((left == 1) & (b % 3 == 0), -1.3 * st)
        if self.patch is not None and t.w >= 6 and t.h >= 6:
            x, y = 1 + int(t.rnd(1, salt=11) * (t.w - 5)), 1 + int(t.rnd(2, salt=12) * (t.h - 5))
            p = (t.u >= x) & (t.u < x + 4) & (t.v >= y) & (t.v < y + 3)
            t.set(p, ramp=self.patch, lock=True)
            ring = (t.u >= x - 1) & (t.u < x + 5) & (t.v >= y - 1) & (t.v < y + 4) & ~p
            t.add(ring & ((t.u + t.v) % 2 == 0), -0.9 * st)


class Leather(Material):
    """Large soft wear, bright worn edges, running stitches along the borders."""
    light = dict(edge=1.15)

    def opt(self, stitch=None, wear=0.6):
        self.stitch = mkramp(stitch) if stitch is not None else None
        self.wear = wear

    def detail(self, t, k):
        st = self.st
        t.add(1, t.noise(4.5, salt=1) * 0.6 * st * k)
        t.add((t.border == 0) & t.blobs(2.4, 0.4, salt=2) & (t.lit > 0), self.wear * 1.1 * st * k)
        sc = t.blobs(2.2, 0.1, salt=3) & (t.border > 0)
        t.add(sc, -0.9 * st * k)
        if self.stitch is not None and min(t.w, t.h) >= 6:
            r = t.border == 1
            dash = np.where((t.v == 1) | (t.v == t.h - 2), t.u, t.v) % 3 < 2
            t.set(r & dash, ramp=self.stitch, add=-0.10, lock=True)
            t.add(r & ~dash, -0.8 * st)


class Wood(Material):
    """Planks along the longest side of the cube. plank = width in texels (0 = one solid piece), knots, nails=ramp."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else mkramp(r, dark=0.27, light=0.14))

    def opt(self, plank=4, knots=0.35, nails=None, axis='auto', ends=None):
        self.plank, self.knots, self.axis = plank, knots, axis
        self.nails = mkramp(nails) if nails is not None else None
        self.ends = mkramp(ends) if ends is not None else None

    def detail(self, t, k):
        a, b, end = t.grain(self.axis)
        st = self.st
        if end:
            if min(t.w, t.h) >= 3:                                # growth rings
                d = np.maximum(np.abs(t.u - (t.w - 1) / 2), np.abs(t.v - (t.h - 1) / 2)).astype(int)
                t.add(d % 2 == 1, -0.75 * st * k)
            t.add(1, 0.5 * st)
            if self.ends is not None:
                t.set(np.ones_like(a, bool), ramp=self.ends)
            return
        P = self.plank or 10 ** 6
        p, x = b // P, b % P
        n = a.max() + 1
        t.add(1, (t.rnd(p, salt=1) - 0.5) * 1.1 * st * k * (self.plank > 0))
        # grain: long dashes, each row shifted, thinning out in calm zones
        L = 7
        off = (t.rnd(b, salt=2) * L * 2).astype(int)
        s = (a + off) // L
        q = (a + off) % L
        ln = 2 + (t.rnd(b, s, salt=3) * 5).astype(int)
        h = t.rnd(b, s, salt=4)
        t.add((q < ln) & (h < 0.27), -0.85 * st * k)
        t.add((q < ln) & (h > 0.84), 0.7 * st * k)
        if self.plank and t.w > 2 and t.h > 2:
            seam = x == P - 1
            t.add(seam & (b > 0), -1.35 * st)
            t.add(x == 0, 0.55 * st)
        if self.knots and n >= 6:
            c = a // 9
            on = t.rnd(p, c, salt=5) < self.knots
            ca = c * 9 + 2 + (t.rnd(p, c, salt=6) * 5).astype(int)
            cx = np.minimum(P, 5) // 2 - (P >= 4)
            da, dx = np.abs(a - ca), np.abs(x - cx)
            t.add(on & (da <= 1) & (dx == 0), -1.6 * st * k)
            t.add(on & (da == 2) & (dx == 0), 0.7 * st * k)
            t.add(on & (da <= 1) & (dx == 1), 0.6 * st * k)
        if self.nails is not None and n >= 5 and (P <= 10 or t.w > 3):
            na = (a == 1) | (a == n - 2)
            nx = x == min(P, t.w) // 2 - (P % 2 == 0)
            t.set(na & nx, ramp=self.nails, level=0.62, lock=True)


class Bark(Material):
    """Bark and driftwood. dry 0 = dark deep furrows, 1 = pale sea-washed wood with fine cracks."""
    def opt(self, dry=0.0, axis='auto', moss=None):
        self.dry, self.axis = dry, axis
        self.moss = mkramp(moss) if moss is not None else None

    def detail(self, t, k):
        a, b, end = t.grain(self.axis)
        st = self.st
        if end:
            d = np.maximum(np.abs(t.u - (t.w - 1) / 2), np.abs(t.v - (t.h - 1) / 2)).astype(int)
            t.add(d % 2 == 1, -0.9 * st * k)
            t.add(1, 0.9 * st)
            return
        wob = (t.rnd(a // 3, salt=1) * 2).astype(int)
        c = (b + wob)
        W = 3 if self.dry < 0.5 else 4
        L = 6 if self.dry < 0.5 else 9
        cc = c // W
        off = (t.rnd(cc, salt=2) * L).astype(int)
        y, x = (a + off) % L, c % W
        h = t.rnd(cc, (a + off) // L, salt=3)
        t.add(1, (h - 0.5) * (1.2 - 0.6 * self.dry) * st * k)
        fur = (x == W - 1) & (h < 0.85 - 0.45 * self.dry)
        t.add(fur, -(1.7 - 0.7 * self.dry) * st * k)
        t.add((x == 0) & (h < 0.85 - 0.45 * self.dry), 0.8 * st * k)
        t.add((y == L - 1) & (x < W - 1) & (self.dry < 0.5), -1.0 * st * k)
        if self.moss is not None:
            t.set(t.blobs(3.5, 0.28, salt=6) & (t.yrel + t.noise(4, salt=7) * 0.2 > 0.3), ramp=self.moss)


class Metal(Material):
    """Wrought or cast iron by default. shine 0..1 (vertical reflection bands), hammered 0..1, rivets=True,
    patina=ramp (rust, verdigris) with patina_share, scratches."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else metal_ramp(r))
    light = dict(level=0.44, edge=1.25, grad=0.8)

    def opt(self, shine=0.25, hammered=0.6, rivets=False, patina=None, patina_share=0.25, axis='y', rivet_every=4):
        self.shine, self.hammered, self.rivets, self.axis = shine, hammered, rivets, axis
        self.patina = mkramp(patina) if patina is not None else None
        self.share, self.every = patina_share, rivet_every

    def detail(self, t, k):
        st = self.st
        a, b, end = t.grain(self.axis)
        ax = 'xyz'.index(self.axis[-1])
        if self.shine and not end:
            # reflections: whole narrow faces catch the light by direction, wide faces get a bright and a dark band
            across, n = (t.u, t.w) if t.va == ax else (t.v, t.h)
            t.add(1, 1.1 * st * self.shine * t.key * k)
            if n >= 7:
                s = (across + 0.5) / n
                wob = t.noise(9, 5, 9, salt=1) * 0.05
                t.add(np.abs(s - 0.28 + wob) < max(0.08, 0.55 / n), 1.7 * st * self.shine ** 0.7 * k)
                t.add(np.abs(s - 0.80 + wob) < 0.11, -1.1 * st * self.shine ** 0.7 * k)
        if self.hammered:
            c = t.noise(2.6, salt=2)
            t.add(c > 0.4, 0.7 * st * self.hammered * k)
            t.add(c < -0.5, -0.7 * st * self.hammered * k)
        if self.patina is not None:
            low = 1 - t.ao
            wet = t.wall1[2] + t.wall1[0] * 0.5 + t.wall1[1] * 0.5
            p = t.noise(6, 4.5, 6, salt=4) + 0.35 * t.noise(2.2, 4.5, 2.2, salt=5) + low * 1.2 + wet * 0.5 - 0.5 * (t.lit > 0.06)
            th = np.interp(self.share, [0, .1, .25, .5, .75, 1], [1.5, .95, .6, .1, -.4, -1.4])
            on = p > th
            t.set(on, ramp=self.patina, add=0.05)
            t.add(~on & (p > th - 0.18), -0.7 * st)
        if self.rivets and min(t.w, t.h) >= 5:
            r = t.border == 1
            pos = np.where((t.v == 1) | (t.v == t.h - 2), t.u, t.v)
            n = np.where((t.v == 1) | (t.v == t.h - 2), t.w, t.h)
            q = r & (((pos - 1) % self.every == 0) & (pos < n - 2) | (pos == n - 2))
            t.set(q, level=0.80, lock=True)
            sh = np.zeros_like(q)
            sh[1:] = q[:-1]
            t.set(sh & ~q, level=0.2, lock=True)


class Tile(Material):
    """Glazed stove tile. size = (w, h) in texels or None for one tile per face. motif = string art painted under the
    glaze with `ink` (letters: '#' full, '+' half tone, 'o' second ink). Grout and a pillowy bevel come free."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else mkramp(r, dark=0.30, light=0.10, sat_light=0.8))
    light = dict(level=0.66, edge=0.6, face=0.9)

    def opt(self, size=(8, 8), grout='#6b5a58', ink='#3f4f8a', ink2=None, motif=None, crackle=0.3, bevel=True, glint=True, every=1):
        self.size, self.grout, self.ink = size, mkramp(grout), mkramp(ink)
        self.ink2 = mkramp(ink2) if ink2 is not None else self.ink
        self.motif = motif if motif is None or isinstance(motif, (list, tuple)) else [motif]
        self.crackle, self.bevel, self.glint, self.every = crackle, bevel, glint, every

    def detail(self, t, k):
        st = self.st
        W, H = self.size or (t.w, t.h)
        ox, oy = ((t.w % W) // 2 if t.w > W else 0), ((t.h % H) // 2 if t.h > H else 0)
        cx, cy = (t.u - ox) // W, (t.v - oy) // H
        x, y = (t.u - ox) % W, (t.v - oy) % H
        t.add(1, (t.rnd(cx, cy, salt=1) - 0.5) * 0.9 * st * k)
        g = (x == W - 1) & (t.u < t.w - 1) | (y == H - 1) & (t.v < t.h - 1)
        in_x, in_y = W - 1 - (t.w > W), H - 1 - (t.h > H)
        if self.motif:
            from .paint import rows
            for i, art in enumerate(self.motif):
                r = rows(art)
                mh, mw = len(r), max(map(len, r))
                sel = ((cx + cy * 3 + int(t.rnd(3, salt=9) * 7)) % len(self.motif) == i) & ((cx + cy) % self.every == 0)
                mx, my = x - (in_x + 1 - mw) // 2, y - (in_y + 1 - mh) // 2
                ok = sel & (mx >= 0) & (mx < mw) & (my >= 0) & (my < mh) & ~g
                A = np.array([list(q.ljust(mw)) for q in r])
                ch = np.where(ok, A[np.clip(my, 0, mh - 1), np.clip(mx, 0, mw - 1)], ' ')
                t.set(ch == '#', ramp=self.ink, add=-0.12, lock=True)
                t.set(ch == '+', ramp=self.ink, add=0.16, lock=True)
                t.set(ch == 'o', ramp=self.ink2, add=0.0, lock=True)
        if self.bevel and min(W, H) >= 5:
            t.add(((y == 0) | (x == 0)) & ~g, 0.7 * st)
            t.add(((y == in_y) | (x == in_x)) & ~((y == 0) | (x == 0)) & ~g, -0.8 * st)
        if self.crackle:
            c = np.abs(t.noise(3.1, salt=4)) < 0.07
            t.add(c & ~g & t.blobs(5, self.crackle, salt=5), -0.8 * st * k)
        if self.glint and min(W, H) >= 6:
            q = ((x == 1) & (y == 2) | (x == 2) & (y == 1) | (x == 1) & (y == 1))
            t.set(q & ~g & (t.rnd(cx, cy, salt=6) < 0.75), ramp=self.r, level=0.97, lock=True)
        t.set(g, ramp=self.grout, level=None, add=-0.22, lock=True)


class Brick(Material):
    """Courses of bricks with mortar. size = (length, height) without mortar."""
    def opt(self, size=(6, 3), mortar='#a89c8c', chipped=0.3):
        self.size, self.mortar, self.chipped = size, mkramp(mortar), chipped

    def detail(self, t, k):
        st = self.st
        W, H = self.size[0] + 1, self.size[1] + 1
        r = t.v // H
        b = t.ring + (r % 2) * (W // 2) + 1
        c, x, y = b // W, b % W, t.v % H
        g = (x == W - 1) | (y == H - 1)
        t.add(1, (t.rnd(c, r, salt=1) - 0.5) * 1.9 * st * k)
        t.add((y == 0) & ~g, 0.55 * st)
        t.add((y == H - 2) & ~g, -0.6 * st)
        t.add(t.noise(2.6, salt=3) < -0.5, -0.7 * st * k)
        t.set(g, ramp=self.mortar, add=-0.10)
        chip = (x == 0) & (y == 0) & (t.rnd(c, r, salt=5) < self.chipped)
        t.set(chip, ramp=self.mortar, add=-0.10, lock=True)


class Stone(Material):
    """Chiselled plates: flat facets with a lit upper-left rim. size = facet size, cracks 0..1, moss=ramp."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else mkramp(r, dark=0.27, light=0.15))

    def opt(self, size=4.0, cracks=0.3, moss=None, moss_share=0.25):
        self.size, self.cracks, self.share = size, cracks, moss_share
        self.moss = mkramp(moss) if moss is not None else None

    def cells(self, t, S):
        """Voronoi on the texel grid -> (distance to first, second, id)."""
        p = np.stack([t.ring + t.seed % 13, t.v * 1.25 + 0.0], -1) / S
        i = np.floor(p).astype(int)
        D, I = [], []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                cx, cy = i[..., 0] + dx, i[..., 1] + dy
                q = np.stack([cx + 0.15 + 0.7 * t.rnd(cx, cy, salt=21), cy + 0.15 + 0.7 * t.rnd(cx, cy, salt=22)], -1)
                D.append(np.abs(p - q).max(-1) * 0.6 + np.abs(p - q).sum(-1) * 0.4)
                I.append(cx * 1009 + cy)
        D, I = np.array(D), np.array(I)
        o = np.argsort(D, 0)
        d = np.take_along_axis(D, o, 0)
        return d[0], d[1], np.take_along_axis(I, o, 0)[0]

    def detail(self, t, k):
        st = self.st
        d0, d1, i = self.cells(t, self.size)
        t.add(1, (t.rnd(i, salt=1) - 0.5) * 1.8 * st * k)
        p = np.pad(i, 1, mode='edge')
        t.add(((p[:-2, 1:-1] != i) | (p[1:-1, :-2] != i)), 0.6 * st * k)
        t.add(((p[2:, 1:-1] != i) & (t.rnd(i, salt=3) < 0.75)), -0.75 * st * k)
        if self.cracks and t.w > 3 and t.h > 3:
            c = (d1 - d0 < 0.12) & (t.rnd(i, salt=2) < self.cracks)
            t.add(c, -1.5 * st * k)
        if self.moss is not None:
            up = 0.5 * max(t.n[1], 0) + 0.3 * (t.v < 2) * t.side
            t.set(t.noise(3.4, salt=6) + up > np.interp(self.share, [0, .25, .5, 1], [1.2, .55, .2, -.8]), ramp=self.moss)


class Bone(Material):
    """Bone, ivory, horn, teeth: smooth, stained at the root, a few long cracks."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else mkramp(r, dark=0.33, light=0.10, cool=30, shift=20, sat_dark=1.4, tint=0.1))
    light = dict(level=0.66, ao=1.1)

    def opt(self, cracks=0.35, axis='auto'):
        self.cracks, self.axis = cracks, axis

    def detail(self, t, k):
        st = self.st
        a, b, end = t.grain(self.axis)
        t.add(1, t.noise(5, salt=1) * 0.45 * st * k)
        if end or min(t.w, t.h) < 3:
            return
        s = a // 8
        on = t.rnd(b, s, salt=2) < self.cracks * 0.35
        ln = 2 + t.rnd(b, s, salt=3) * 5
        t.add(on & (a % 8 < ln), -1.1 * st * k)


class Paper(Material):
    """Flat sheet: crisp creases every `fold` texels, darker worn rim."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else mkramp(r, dark=0.24, light=0.10))
    light = dict(level=0.62, edge=0.5, grad=0.8)

    def opt(self, fold=0, rim=0.5, grain=0.4):
        self.fold, self.rim, self.grain = fold, rim, grain

    def detail(self, t, k):
        st = self.st
        t.add(1, t.noise(6, salt=1) * 0.5 * st * self.grain * k)
        if self.rim and min(t.w, t.h) > 4:
            t.add((t.border == 0) & t.blobs(3, 0.6, salt=2), -0.9 * st * self.rim)
        if self.fold:
            f = (t.u % self.fold == self.fold - 1) & (t.u < t.w - 1) | (t.v % self.fold == self.fold - 1) & (t.v < t.h - 1)
            g = (t.u % self.fold == 0) & (t.u > 0) | (t.v % self.fold == 0) & (t.v > 0)
            t.add(f, -0.8 * st)
            t.add(g & ~f, 0.6 * st)


class Kelp(Material):
    """Seaweed blade: pale midrib along the flow, ruffled darker rims, wet glints, optional cut-out waves."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else mkramp(r, dark=0.26, light=0.2, shift=32))

    def opt(self, wavy=False, rib=True, wet=0.5):
        self.wavy, self.rib, self.wet = wavy, rib, wet

    def detail(self, t, k):
        a, b, end = t.grain(self.flow)
        st = self.st
        ax = 'xyz'.index(self.flow[-1])
        x, n = (t.u, t.w) if t.va == ax else (t.v, t.h)
        t.add(1, t.noise(3, 5, 3, salt=1) * 0.7 * st * k)
        if end:
            return
        if self.rib and n >= 3:
            m = n // 2
            t.add(x == m, 1.0 * st * k)
            t.add((np.abs(x - m) == 1) & (a % 3 == 1), -0.8 * st * k)
        rim = (x == 0) | (x == n - 1)
        if n >= 4:
            t.add(rim & (a % 4 < 2), -0.9 * st * k)
        if self.wavy and n >= 3:
            ph = int(t.rnd(0, salt=4) * 4)
            t.cut((x == 0) & ((a + ph) % 4 < 2) | (x == n - 1) & ((a + ph + 2) % 4 < 2))
        if self.wet:
            g = (t.rnd(b, a // 5, salt=5) < self.wet * 0.18) & (a % 5 < 2)
            t.set(g & ~rim, add=1.7 * st)


class Mud(Material):
    """Wet mud: heavy soft lumps, sagging lower rim, sparse wet glints."""
    light = dict(level=0.42)

    def opt(self, wet=0.6):
        self.wet = wet

    def detail(self, t, k):
        st = self.st
        n = t.noise(4, 3, 4, salt=1)
        up = np.roll(n, 1, 0)
        t.add(n > 0.15, 0.7 * st * k)
        t.add((n > 0.15) & (up <= 0.15) & (t.v > 0), 0.8 * st * k)
        t.add(n < -0.5, -0.8 * st * k)
        t.add((n > 0.45) & (up <= 0.5) & (t.rnd(t.u, t.v, salt=3) < self.wet), 1.4 * st * k)


class Glass(Material):
    """Put it on a translucent bone. Clear middle, solid rim, two diagonal glints."""
    opaque = False
    light = dict(level=0.6, contact=0.3, ao=0.3)

    def opt(self, alpha=0.38, rim=0.85, glint=True):
        self.alpha, self.rim, self.glint = alpha, rim, glint

    def detail(self, t, k):
        t.alpha[:] = self.alpha
        r = t.border == 0
        if min(t.w, t.h) >= 3:
            t.alpha = np.where(r, self.rim, t.alpha)
            t.add(r, 0.8 * self.st)
        if self.glint and min(t.w, t.h) >= 5 and t.side:
            d = t.u + t.v
            g = (d == min(t.w, t.h) - 2) | (d == min(t.w, t.h) - 1) & (t.v > 1)
            g &= t.border > 0
            t.set(g, level=0.97, lock=True)
            t.alpha = np.where(g, 0.8, t.alpha)


class Ember(Material):
    """Coal: black crust, glowing cracks. heat 0..1, hot = the crack colours from edge to core."""
    make = staticmethod(lambda r: r if isinstance(r, Ramp) else mkramp(r, dark=0.12, light=0.14))
    light = dict(level=0.45)

    def opt(self, heat=0.4, hot=('#8e2a1c', '#d8571f', '#ffb347'), size=3.4):
        self.heat, self.hot, self.size = heat, hot, size

    def detail(self, t, k):
        d0, d1, i = Stone.cells(self, t, self.size)
        st = self.st
        t.add(1, (t.rnd(i, salt=1) - 0.5) * 1.6 * st * k)
        e = d1 - d0
        w = 0.07 + 0.20 * self.heat
        w = w * (0.55 + 0.9 * t.rnd(i, salt=7))
        z = t.noise(5, salt=5)
        warm = z > 0.45 - self.heat * 1.5
        t.color((e < w * 1.5) & warm, self.hot[0], glow=0.55)
        t.color((e < w) & warm, self.hot[1], glow=0.9)
        t.color((e < w * 0.45) & (z > 0.75 - self.heat * 1.5), self.hot[2], glow=1.0)


class Shell(Material):
    """Chitin and lacquer: smooth, saturated, one soft highlight near the top, freckles in clusters."""
    light = dict(edge=0.9, level=0.54)

    def opt(self, freckles=None, share=0.12, gloss=0.6, bumps=0.0):
        self.freckles = mkramp(freckles) if freckles is not None else None
        self.share, self.gloss, self.bumps = share, gloss, bumps

    def detail(self, t, k):
        st = self.st
        t.add(1, t.noise(5, salt=1) * 0.5 * st * k)
        big = min(t.w, t.h) >= 4
        if self.freckles is not None and big:
            c = 3
            cu, cv = (t.ring + (t.v // c % 2)) // c, t.v // c
            h = t.rnd(cu, cv, salt=3)
            x, y = (t.ring + (t.v // c % 2)) % c, t.v % c
            zone = t.noise(6, salt=4) > -0.15
            big1 = (h < self.share) & zone
            on = (x == 0) & (y == 0) & (h < self.share * 2.4) & zone | big1 & (x <= 1) & (y <= 1)
            t.set(on, ramp=self.freckles, lock=True)
        if self.gloss and big and t.n[1] > -0.3:
            y0 = 1
            ln = max(2, t.w // 3)
            x0 = 1 + int(t.rnd(0, salt=6) * max(t.w - ln - 2, 1))
            g = (t.v == y0) & (t.u >= x0) & (t.u < x0 + ln) | (t.v == y0 + 1) & (t.u == x0)
            t.add(g, 1.7 * st * self.gloss)
        if self.bumps and big:
            h = t.rnd(t.ring // 2, t.v // 2, salt=7) < self.bumps
            t.add(h & (t.ring % 2 == 0) & (t.v % 2 == 0), 1.2 * st)
            t.add(h & (t.ring % 2 == 1) & (t.v % 2 == 1), -0.9 * st)


class Plain(Material):
    """Rubber, painted wood, smooth plastic-like things: light only. gloss adds one highlight."""
    def opt(self, gloss=0.0):
        self.gloss = gloss

    def detail(self, t, k):
        t.add(1, t.noise(6, salt=1) * 0.35 * self.st * k)
        if self.gloss and min(t.w, t.h) >= 3 and t.side:
            t.add((t.u == 1) & (t.v >= 1) & (t.v < max(2, t.h * 0.45)), 1.7 * self.st * self.gloss)


class Rope(Material):
    """Twisted strands across the longest side."""
    def opt(self, pitch=3, axis='auto'):
        self.pitch, self.axis = pitch, axis

    def detail(self, t, k):
        a, b, end = t.grain(self.axis)
        if end:
            return
        d = (a + b) % self.pitch
        t.add(d == 0, -1.15 * self.st * k)
        t.add(d == 1, 0.6 * self.st * k)
        t.lock[:] = True


class Scales(Material):
    """Overlapping shingles: scales, feathers, roof slates. size = (w, h), round tips."""
    def opt(self, size=(4, 3), second=None):
        self.size = size
        self.second = mkramp(second) if second is not None else None

    def detail(self, t, k):
        W, H = self.size
        a, b, end = t.grain(self.flow)
        if end:
            a, b = t.v, t.u
        st = self.st
        r = a // H
        bb = b + (r % 2) * (W // 2)
        c, x, y = bb // W, bb % W, a % H
        t.add(1, (t.rnd(c, r, salt=1) - 0.5) * 0.9 * st * k)
        corner = (y == H - 1) & ((x == 0) | (x == W - 1) & (W > 3))
        t.add(y == 0, -0.8 * st * k)
        t.add(corner, -1.3 * st * k)
        t.lock |= corner
        t.add((y == H - 1) & ~corner, 0.8 * st * k)
        if self.second is not None:
            t.set(t.rnd(c, r, salt=2) < 0.18, ramp=self.second)


class Moss(Material):
    """Moss, sponge, wool: round lumps lit from above."""
    def opt(self, size=2.6):
        self.size = size

    def detail(self, t, k):
        n = t.noise(self.size, salt=1)
        up = np.roll(n, 1, 0)
        st = self.st
        t.comb('-y', 1, 1)
        t.add(n > 0.1, 0.8 * st * k)
        t.add((n <= 0.1) & (up > 0.1) & (t.v > 0), -1.0 * st * k)
        t.add((n > 0.1) & (up <= 0.1), 0.5 * st * k)


class Flat(Material):
    """One exact colour, no light. For glowing eyes, liquids seen from above, tiny accents."""
    def paint(self, t):
        t.fill(self.r)
        t.color(np.ones((t.h, t.w), bool), self.c, glow=self.glow)

    make = staticmethod(lambda c: Ramp([c]))

    def opt(self):
        self.c = self.r[0]


class Custom(Material):
    """fn(t) runs after the light."""
    def opt(self, fn=None):
        self.fn = fn

    def detail(self, t, k):
        self.fn(t)


def _f(cls, **preset):
    def make(ramp, **kw):
        return cls(ramp, **{**preset, **kw})
    make.__doc__ = cls.__doc__
    return make


fur, hair, skin = _f(Fur), _f(Hair), _f(Skin)
cloth = _f(Cloth)
linen = _f(Cloth, name='linen', weave=0.6, folds=0.7)
wool = _f(Cloth, name='wool', weave=0.0, folds=0.3)
leather, wood, bark = _f(Leather), _f(Wood), _f(Bark)
driftwood = _f(Bark, name='driftwood', dry=1.0)
iron = _f(Metal, name='iron')
brass = _f(Metal, name='brass', shine=0.8, hammered=0.35, level=0.5)
copper = _f(Metal, name='copper', shine=0.6, hammered=0.5, level=0.5)
tile, brick, stone, bone = _f(Tile), _f(Brick), _f(Stone), _f(Bone)
paper, kelp, mud, glass, ember = _f(Paper), _f(Kelp), _f(Mud), _f(Glass), _f(Ember)
shell, plain, rubber = _f(Shell), _f(Plain), _f(Plain, name='rubber', gloss=0.7)
rope, scales, moss, flat, custom = _f(Rope), _f(Scales), _f(Moss), _f(Flat), _f(Custom)
