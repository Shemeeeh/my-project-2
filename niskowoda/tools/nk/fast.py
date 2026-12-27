"""Loads the C kernels (compiled once with the system compiler). Falls back to numpy when there is none."""
import ctypes as C
import hashlib
import os
import subprocess
import tempfile
import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_lib = None


def _load():
    src = os.path.join(_here, '_fast.c')
    tag = hashlib.sha1(open(src, 'rb').read()).hexdigest()[:10]
    d = os.path.join(_here, '__pycache__')
    so = os.path.join(d, '_fast_%s.so' % tag)
    if not os.path.exists(so):
        os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(suffix='.so', dir=d)
        os.close(fd)
        try:
            subprocess.run(['cc', '-O3', '-ffast-math', '-march=native', '-shared', '-fPIC', src, '-o', tmp, '-lm'],
                           check=True, capture_output=True)
            os.replace(tmp, so)                      # atomic: several agents may build at once
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
    return C.CDLL(so)


if not os.environ.get('NK_NO_C'):
    try:
        _lib = _load()
    except Exception as e:                           # no compiler: slower, a few texels may round the other way
        print('nk: C kernels unavailable (%s), using numpy' % e)


def _p(a):
    return a.ctypes.data_as(C.c_void_p)


def _c(a, t):
    return np.ascontiguousarray(a, t)


class Boxes:
    """All solid cubes of a model in bind pose, for occupancy and occlusion queries."""

    def __init__(self, inv, lo, hi, bone, solid):
        n = len(inv)
        self.n = n
        self.inv = _c(np.reshape(inv, (n, 12)), np.float64)
        self.lo, self.hi = _c(lo, np.float64), _c(hi, np.float64)
        self.bone, self.solid = _c(bone, np.int32), _c(solid, np.uint8)

    def inside(self, P, self_id, bone, eps=0.0, other=0.7):
        """(weight, cube index) per point; weight 1 = same bone, `other` = another bone, 0 = free."""
        P = _c(P, np.float64).reshape(-1, 3)
        n = len(P)
        sid = _c(np.broadcast_to(self_id, n), np.int32)
        pb = _c(np.broadcast_to(bone, n), np.int32)
        out, hit = np.zeros(n, np.float32), np.full(n, -1, np.int32)
        if _lib:
            _lib.nk_inside(n, _p(P), _p(sid), _p(pb), self.n, _p(self.inv), _p(self.lo), _p(self.hi), _p(self.bone),
                           _p(self.solid), C.c_double(eps), C.c_double(other), _p(out), _p(hit))
            return out, hit
        for c in range(self.n):
            if not self.solid[c]:
                continue
            m = self.inv[c].reshape(3, 4)
            q = P @ m[:, :3].T + m[:, 3]
            ok = ((q >= self.lo[c] - eps) & (q <= self.hi[c] + eps)).all(1) & (sid != c)
            w = np.where(pb == self.bone[c], 1.0, other)
            ok &= w > out
            out[ok], hit[ok] = w[ok], c
        return out, hit

    def ao(self, P, N, self_id, bone, maxd=7.0, other=0.6):
        """Openness 0..1 per point (1 = nothing nearby)."""
        P, N = _c(P, np.float64).reshape(-1, 3), _c(N, np.float64).reshape(-1, 3)
        n = len(P)
        sid = _c(np.broadcast_to(self_id, n), np.int32)
        pb = _c(np.broadcast_to(bone, n), np.int32)
        i = np.arange(40)
        z = np.sqrt(1 - (i + 0.5) / 40 * 0.97)          # cosine weighted spiral
        r, a = np.sqrt(1 - z * z), i * 2.399963
        D = _c(np.stack([r * np.cos(a), r * np.sin(a), z], 1), np.float64)
        wt = np.ones(40)
        out = np.ones(n, np.float32)
        if _lib:
            _lib.nk_ao(n, _p(P), _p(N), _p(sid), _p(pb), 40, _p(D), _p(wt), C.c_double(maxd), self.n, _p(self.inv),
                       _p(self.lo), _p(self.hi), _p(self.bone), _p(self.solid), C.c_double(other), _p(out))
            return out
        up = np.where(np.abs(N[:, 1:2]) < 0.9, [[0, 1, 0]], [[1, 0, 0]]).astype(float)
        T = np.cross(up, N)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        B = np.cross(N, T)
        o = P + N * 0.06
        occ = np.zeros(n)
        for d in D:
            w = T * d[0] + B * d[1] + N * d[2]
            best = np.zeros(n)
            for c in range(self.n):
                if not self.solid[c]:
                    continue
                m = self.inv[c].reshape(3, 4)
                q, r_ = o @ m[:, :3].T + m[:, 3], w @ m[:, :3].T
                r_ = np.where(np.abs(r_) < 1e-9, 1e-9, r_)
                t0, t1 = (self.lo[c] - q) / r_, (self.hi[c] - q) / r_
                a0 = np.maximum(np.minimum(t0, t1).max(1), 0)
                a1 = np.minimum(np.maximum(t0, t1).min(1), maxd)
                v = np.where((a0 <= a1) & (sid != c), (1 - a0 / maxd) * np.where(pb == self.bone[c], 1, other), 0)
                best = np.maximum(best, v)
            occ += best
        return (1 - occ / len(D)).astype(np.float32)


class Target:
    """Colour (float RGBA 0..255), depth and quad ids."""

    def __init__(self, w, h, bg=(0, 0, 0, 0)):
        self.w, self.h = w, h
        self.col = np.empty((h, w, 4), np.float32)
        self.col[:] = bg
        self.dep = np.full((h, w), 1e9, np.float32)
        self.ids = np.full((h, w), -1, np.int32)

    def draw(self, V, UV, shade, tex, glow=None, cull=None, mode=0, ids=None, flat=None):
        n = len(V)
        if not n:
            return
        V, UV = _c(V, np.float32).reshape(n, 12), _c(UV, np.float32).reshape(n, 8)
        shade = _c(np.broadcast_to(shade, n), np.float32)
        cull = _c(np.zeros(n) if cull is None else cull, np.uint8)
        ids = _c(np.arange(n) if ids is None else ids, np.int32)
        flat = _c(np.zeros((n, 4)) if flat is None else flat, np.float32)
        th, tw = tex.shape[:2]
        tex = _c(tex, np.uint8)
        glow = None if glow is None else _c(glow, np.uint8)
        if _lib:
            _lib.nk_raster(n, _p(V), _p(UV), _p(shade), _p(cull), mode, _p(tex), None if glow is None else _p(glow),
                           tw, th, self.w, self.h, _p(self.col), _p(self.dep), _p(self.ids), _p(ids), _p(flat))
            return
        for q in range(n):
            v, uv = V[q].reshape(4, 3), UV[q].reshape(4, 2)
            if (v[:, 2] <= 0.05).any():
                continue
            for T in ((0, 1, 2), (0, 2, 3)):
                a, b, c = v[T[0]], v[T[1]], v[T[2]]
                ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                if abs(ar) < 1e-7 or (cull[q] and ar < 0):
                    continue
                x0, x1 = max(0, int(min(a[0], b[0], c[0]) - .5)), min(self.w - 1, int(max(a[0], b[0], c[0])) + 1)
                y0, y1 = max(0, int(min(a[1], b[1], c[1]) - .5)), min(self.h - 1, int(max(a[1], b[1], c[1])) + 1)
                if x1 < x0 or y1 < y0:
                    continue
                py, px = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
                w0 = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) / ar
                w1 = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) / ar
                w2 = 1 - w0 - w1
                z = 1 / np.maximum(w0 / a[2] + w1 / b[2] + w2 / c[2], 1e-9)
                sl = np.s_[y0:y1 + 1, x0:x1 + 1]
                ok = (w0 >= -1e-5) & (w1 >= -1e-5) & (w2 >= -1e-5) & (z < self.dep[sl] - 1e-5)
                if not ok.any():
                    continue
                if mode == 2:
                    self.dep[sl][ok], self.col[sl][ok], self.ids[sl][ok] = z[ok], flat[q], ids[q]
                    continue
                uvp = (w0[..., None] * uv[T[0]] / a[2] + w1[..., None] * uv[T[1]] / b[2] + w2[..., None] * uv[T[2]] / c[2]) * z[..., None]
                tx, ty = np.clip(uvp[..., 0].astype(int), 0, tw - 1), np.clip(uvp[..., 1].astype(int), 0, th - 1)
                t = tex[ty, tx].astype(np.float32)
                A = t[..., 3] / 255
                rgb = t[..., :3] * shade[q]
                if glow is not None:
                    e = glow[ty, tx].astype(np.float32)
                    E = e[..., 3:] / 255
                    rgb += (e[..., :3] - rgb) * E
                    A = np.maximum(A, E[..., 0])
                if mode == 0:
                    ok &= A >= 0.1
                    self.col[sl][ok] = np.concatenate([rgb, np.full(A.shape + (1,), 255.)], -1)[ok]
                    self.dep[sl][ok], self.ids[sl][ok] = z[ok], ids[q]
                else:
                    ok &= A >= 0.02
                    o = self.col[sl]
                    new = o + (np.concatenate([rgb, np.full(A.shape + (1,), 255.)], -1) - o) * A[..., None]
                    o[ok] = new[ok]
                    k = ok & (A > 0.98)
                    self.dep[sl][k] = z[k]

    def image(self, ss=1):
        c = self.col
        if ss > 1:
            h, w = self.h // ss, self.w // ss
            c = c[:h * ss, :w * ss].reshape(h, ss, w, ss, 4).mean((1, 3))
        return c.clip(0, 255).astype(np.uint8)
