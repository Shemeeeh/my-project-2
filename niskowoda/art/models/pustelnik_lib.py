"""Shared by pustelnik.py and pustelnik_kamien.py: the cathedral's masonry, windows, ivy, and two geometry helpers."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.geom import FACES, euler
import numpy as np

STONE = ramp('#a1978a', dark=0.27, light=0.15)
MORTAR = ramp('#857a72', dark=0.22, light=0.12)
TRIM = ramp('#bdb19d', dark=0.27, light=0.13)
INNER = ramp('#4d434b', n=5, dark=0.16, light=0.12)
IVY = ramp('#5f7a3f', dark=0.24, light=0.17)
IVY2 = ramp('#8a8c46', dark=0.22, light=0.15)
MOSS = ramp('#76854a', dark=0.22, light=0.15)
LEAD = '#3a3440'

ashlar = mat.brick(STONE, size=(9, 5), mortar=MORTAR, chipped=.25, detail=.5, level=.56, contact=.5)
small = mat.brick(STONE, size=(6, 4), mortar=MORTAR, chipped=.2, detail=.5, level=.54, contact=.5)
trim = mat.stone(TRIM, size=7, cracks=.1, detail=.35, level=.60, contact=.5)
rough = mat.stone(STONE.tweak(dl=-.04), size=6, cracks=.35, detail=.7, level=.52)
inner = mat.plain(INNER, level=.42, edge=.4)


def basis(ex, ey):
    ex = ex / np.linalg.norm(ex)
    ey = ey - ex * (ex @ ey)
    ey = ey / np.linalg.norm(ey)
    return np.stack([ex, ey, np.cross(ex, ey)], 1)


def bar(bone, a, b, up, tw, th, mat_, grow=.4, **kw):
    """Beam from a to b; `up` is the direction its thickness th points to, tw its width."""
    a, b, up = (np.array(v, float) for v in (a, b, up))
    B = basis(b - a, up)
    return bone.box((a + b) / 2, (np.linalg.norm(b - a) + 2 * grow, th, tw), mat_, rot=[round(float(v), 3) for v in euler(B)], **kw)


def pane(bone, a, b, c, d, mat_, after=None):
    """Flat quad a b c d (seen from outside: a top left, b top right, c bottom right, d bottom left) as one card, cut to shape."""
    P = np.array([a, b, c, d], float)
    ctr = P.mean(0)
    B = basis((P[0] + P[3]) - (P[1] + P[2]), (P[0] + P[1]) - (P[2] + P[3]))
    q = (P - ctr) @ B
    w, h = np.ptp(q[:, 0]), np.ptp(q[:, 1])
    off = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2, 0])
    q = q[:, :2] - off[:2]
    ctr = ctr + B @ off
    W, H = np.ceil(w - .3), np.ceil(h - .3)
    p = bone.plane((ctr[0] - W / 2, ctr[1] - H / 2, ctr[2]), (W, H, 0), mat_, rot=[round(float(v), 3) for v in euler(B)])

    def cut(t):
        x, y = t.w / 2 - t.u - .5, t.h / 2 - t.v - .5
        k = np.zeros((t.h, t.w), bool)
        for i in range(4):
            e = q[(i + 1) % 4] - q[i]
            n = np.linalg.norm(e)
            if n > 1e-3:
                k |= (e[0] * (y - q[i][1]) - e[1] * (x - q[i][0])) / n < -.55
        if after:
            after(t, x, y)
        t.cut(k)
    p.paint('north', cut)
    return p


def lancet(cube, face, cx, y0, w, h, glass=None, frame=1.5, axis=None):
    """Gothic window painted on a wall. cx along the wall, y0 its sill, w x h the opening. glass: list of ramps or None for a black hole."""
    ax = axis if axis is not None else (0 if face in ('north', 'south') else 2)

    def fn(t):
        x, y = t.bpos[..., ax] - cx, t.bpos[..., 1] - y0
        s = h - w * .95                                                             # where the arch springs

        def inside(g):
            r = w / 2 + g
            R = w * 1.1 + g
            c = w * 1.1 - w / 2
            arch = (np.hypot(np.abs(x) + c, y - s) < R)
            return (np.abs(x) < r) & (y > -g) & ((y < s) | arch)
        fr = inside(frame)
        t.set(fr, ramp=TRIM, level=.66, lock=True)
        t.add(fr & (x < 0), .10)
        t.add(fr & (y < 0), .16)
        o = inside(0)
        t.set(o, ramp=INNER, level=.18, lock=True)
        if glass:
            m_ = (np.abs(x) < .5) | (np.abs((y - 1) % 5 - 2.5) > 2.05) & (y < s)    # lead
            iy, ix = np.floor((y - 1) / 5).astype(int), (x > 0).astype(int)
            pick = (iy * 2 + ix * 3 + (iy // 2)) % len(glass)
            for i, g in enumerate(glass):
                k = o & ~m_ & (pick == i)
                if g is not None:
                    t.set(k, ramp=g, level=.52 + .1 * (((t.u + t.v) % 5) < 2), lock=True)
            t.color(o & m_, LEAD)
        t.add(o & ~inside(-1) & (x < 0), -.10)
    cube.paint(face, fn)


def ivy_fn(density=.8, thin=1.0, climb=False):
    """Leaves in clusters: 3 texel leaves on a jittered grid, thinner towards the free end (the lower one, or the upper one of a climber)."""
    def fn(t):
        S = 3
        shape = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
        on = np.zeros((t.h, t.w), bool)
        tone = np.zeros((t.h, t.w))
        kind = np.zeros((t.h, t.w), bool)
        rng = np.random.default_rng(1000 + int(t.seed) % 9973)
        for gy in range(-1, t.h // S + 2):
            for gx in range(-1, t.w // S + 2):
                f = gy * S / max(t.h, 1)
                f = max(1 - f, 0) if climb else max(f, 0)
                edge = min(gx * S, t.w - gx * S) / max(t.w / 2, 1)
                if rng.random() > density * (1.12 - thin * f ** 1.6) * (.72 + .5 * edge):
                    continue
                x0, y0 = gx * S + rng.integers(0, 2) + (gy % 2), gy * S + rng.integers(0, 2)
                tn = rng.normal(0, .10)
                kd = rng.random() < .16
                for yy in range(3):
                    for xx in range(3):
                        u, v = x0 + xx, y0 + yy
                        if shape[yy, xx] and 0 <= u < t.w and 0 <= v < t.h:
                            on[v, u], tone[v, u], kind[v, u] = True, tn + (.12 if yy == 0 else -.06 if yy == 2 else .02), kd
        t.lvl = .50 + tone + .12 * (1 - t.v / max(t.h, 1)) + .05 * (t.n[1] > .5)
        t.set(kind & on, ramp=IVY2)
        t.lock[:] = True
        t.cut(~on)
    return fn


def ivy(density=.8, thin=1.0, climb=False):
    return mat.custom(IVY, fn=ivy_fn(density, thin, climb), level=.5, ao=0, contact=0, edge=0)


# ------------------------------------------------------------------------------------------------ small paint helpers
def rings(*bands, wob=1.0):
    """For cubes made with bar(): stripes across the limb. (where 0..1 along a->b, width, ramp or None, level change)."""
    def fn(t):
        x = t.lpos[..., 0] - t.cube.lo[0]
        L = t.cube.hi[0] - t.cube.lo[0]
        z = t.lpos[..., 1] + t.lpos[..., 2]
        x = x + wob * (np.floor(z / 2) % 2)
        for at, w, r, dl in bands:
            k = np.abs(x - at * L) < w / 2
            t.set(k, ramp=r, add=dl, lock=True)
    return fn


def hollow(ramp_, r=.28):
    """Barnacle: a dark mouth in the middle of the top face."""
    def fn(t):
        d = np.maximum(np.abs(t.u + .5 - t.w / 2) / t.w, np.abs(t.v + .5 - t.h / 2) / t.h)
        t.set(d < r, ramp=ramp_, level=.22, lock=True)
    return fn


def gaps(*holes, axis=0):
    """Bricks that fell out of a wall: (centre along the wall, lower edge y, width, height)."""
    def fn(t):
        x, y = t.bpos[..., axis], t.bpos[..., 1]
        for cx, y0, w, h in holes:
            k = (np.abs(x - cx) < w / 2) & (y > y0) & (y < y0 + h)
            t.set(k, ramp=INNER, level=.24, lock=True)
            t.add(k & (y > y0 + h - 1), -.12)
            t.set((np.abs(x - cx) < w / 2) & (y > y0 - 1) & (y <= y0), ramp=TRIM, level=.74, lock=True)
    return fn


def scar(points, wide=.55, deep=.2):
    """Crack on a wall, drawn in the plane of the face; the lit lower lip makes it look open. points = (along, y)."""
    P = [np.asarray(p, float) for p in points]

    def fn(t, axis=None):
        ax = 0 if t.face in ('north', 'south') else 2
        q = np.stack([t.bpos[..., ax], t.bpos[..., 1]], -1)
        d = np.full(q.shape[:-1], 1e9)
        for i, (a, b) in enumerate(zip(P, P[1:])):
            ab = b - a
            s = np.clip(((q - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
            d = np.minimum(d, np.linalg.norm(q - a - s[..., None] * ab, axis=-1) + .12 * i)
        k = d < wide
        t.set(k, ramp=INNER, level=deep, lock=True)
        up = np.zeros_like(k)
        up[1:] = k[:-1]
        t.add(up & ~k, .10)
    return fn
