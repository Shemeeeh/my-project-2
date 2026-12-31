"""Shared by Bolko's scripts: the glass ball shell and the hands that never let go of the pipe. Running it writes nothing."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *
from nk.anim import rot3b, eulerb
from nk.geom import rot3, euler

# sea glass: the one cool colour of the hero, shared by all his models
SEA = Ramp(['#2c5d66', '#3f8080', '#5da496', '#84c3ae', '#aedfc9', '#d6f3e2', '#f3fdf2'])
SEA_DEEP = Ramp(['#1d4450', '#2b5f68', '#3f7f80', '#5a9f97', '#83bfae'])
LEAD = Ramp(['#1f2b33', '#2f3f47', '#455a60', '#64797a'])


def _unwrap(e):
    e = np.degrees(np.unwrap(np.radians(e), axis=0))
    return e - 360 * np.round(e[:1] / 360)


def yaw_pitch(y, p):
    """Rotation that turns -Z to yaw (positive = its left) and pitch (positive = up)."""
    return rot3((p, y, 0))


def ypb(y, p):
    y, p = np.broadcast_arrays(np.asarray(y, float), np.asarray(p, float))
    return rot3b(np.stack([p, y, 0 * y], -1))


# ------------------------------------------------------------------------------------------------ glass ball
WINDOW = """
.ww.www.
www.wwww
www.wwww
........
www.wwww
www.www.
.ww.....
"""


def ball_shell(bone, c, R, glass, tri=None, mark=None, seedy=0):
    """Rhombicuboctahedron of thin panes: 18 squares and 8 stepped triangles. Reads as a sphere, has no inner walls.
    glass(kind, yaw, pitch) -> material. Returns {(yaw, pitch): cube}."""
    c = np.array(c, float)
    a = 2 * R / (1 + np.sqrt(2)) + 0.06
    out = {}
    dirs = [(y, 0) for y in range(0, 360, 45)] + [(y, p) for p in (45, -45) for y in (0, 90, 180, 270)] + [(0, 90), (0, -90)]
    for y, p in dirs:
        out[(y, p)] = bone.cube(c + (-a / 2, -a / 2, -R), (a, a, 0), glass('square', y, p), rot=euler(yaw_pitch(y, p)), pivot=c, solid=False)
    h, rt = a * np.sqrt(3) / 2, R * 1.0557
    for p in (35.264, -35.264):
        for y in (45, 135, 225, 315):
            q = bone.cube(c + (-a / 2, -h / 3 if p > 0 else -2 * h / 3, -rt), (a, h, 0), glass('tri_up' if p > 0 else 'tri_down', y, p),
                          rot=euler(yaw_pitch(y, p)), pivot=c, solid=False)
            out[(y, round(p))] = q
    return out


def pane(kind, alpha=.20, rim=.42, level=.5, glint=0, window=0, streak=True, ramp=SEA, edge_level=.80, deep=.0):
    """One thin wall: nearly clear middle, bright rim, soft pixel streaks."""
    def fn(t):
        w, h = t.w, t.h
        x, y = (t.u + .5) / w, (t.v + .5) / h
        t.lvl[:] = level + .20 * (t.pos[..., 1] - t.pos[..., 1].min()) / max(np.ptp(t.pos[..., 1]), 1) + .10 * t.n[1] - deep
        t.alpha[:] = alpha
        b = t.border == 0
        if kind.startswith('tri'):
            k = (y if kind == 'tri_up' else 1 - y)
            half = np.maximum(.5 * k, .5 / w)
            inside = np.abs(x - .5) <= half + 1e-6
            b = inside & (np.abs(x - .5) > half - 1.0 / w) | inside & ((t.v == h - 1) if kind == 'tri_up' else (t.v == 0))
            t.cut(~inside)
        else:
            inside = np.ones((h, w), bool)
        t.set(b & inside, level=edge_level)
        shine = (t.v == 0) | (t.u == 0) & (t.v < h * .6) if not kind.startswith('tri') else np.zeros((h, w), bool)   # each seam is drawn once, not twice
        t.alpha = np.where(b & inside, np.where(shine, rim, alpha + (rim - alpha) * .30), t.alpha)
        if glint and not kind.startswith('tri'):
            d = t.u + t.v
            g = ((d == glint) | (d == glint + 1)) & ~b & (t.v < h * .8)
            t.set(g, level=.97, lock=True)
            t.alpha = np.where(g, .62, t.alpha)
        if window:
            f = np.zeros((h, w), bool)
            a, b2 = max(1, round(w * .18)), max(1, round(h * .16))
            box = (t.u >= a) & (t.u < w - a) & (t.v >= b2) & (t.v < h - b2)
            bar = (t.u == a + (w - 2 * a) // 2) | (t.v == b2 + (h - 2 * b2) // 2)
            if window == 1:
                f = box & ~bar
            elif window == 2:
                f = box & (t.v > h * .5) & (t.u > w * .3)
            else:
                f = (t.v == h - 2) & (t.u > 1) & (t.u < w - 2) | (t.u == 1) & (t.v > h * .5) & (t.v < h - 1)
            t.set(f, level=.97 if window < 3 else .8, lock=True)
            t.alpha = np.where(f, .74 if window == 1 else .5, t.alpha)
        t.lock[:] = True
    m = mat.custom(ramp, fn=fn, level=.6, ao=0, contact=0, edge=0, grad=0, face=0)
    m.opaque = False
    return m


def big_ball(bone, c, R, spin=None):
    """The house bubble: a window in the upper left, a small echo of it low on the other side."""
    return ball_shell(bone, c, R, lambda k, y, q: pane(k, glint={(-45 % 360, 0): 5, (180, 45): 4}.get((y, q), 0), window={(45, 0): 1, (0, 45): 2, (225, 0): 3}.get((y, q), 0)))


ROSE = Ramp(['#6b4a63', '#94657f', '#bd8a9b', '#dcb3b6', '#f3dcd6'])
SKY = Ramp(['#36586f', '#4d7c94', '#72a5b4', '#a3cdd2', '#d8f0ee'])
STRAW = Ramp(['#7c6a4c', '#a69064', '#cdb988', '#ebdcb2', '#fbf4da'])
WARM = Ramp(['#7a5a5c', '#b07f74', '#dba78d', '#f3cdaa', '#fdeccf'])


def gore(bone, c, low, high, sides, i, mt, **kw):
    """Pane number i of `sides` between two rings (radius, height) of a round wall. Its material cuts the slanted sides, see facet()."""
    (r0, y0), (r1, y1) = low, high
    yaw = 360 / sides * i
    q = np.array(c, float) + rot3((0, yaw, 0)) @ np.array([0, y0, -r0])
    w, L = 2 * r0 * np.tan(np.pi / sides) + .06, float(np.hypot(r0 - r1, y1 - y0))
    return bone.cube(q - (w / 2, 0, 0), (w, L, 0), mt, rot=euler(yaw_pitch(yaw, np.degrees(np.arctan2(r0 - r1, y1 - y0)))), pivot=q, solid=False, **kw)


def facet(top=1., alpha=.14, rim=.5, seam=.24, ramp=SEA, level=.62, art=None, art_alpha=.8, art_at=None, glint=0, swirl=0, extra=None):
    """Pane for gore(): top = its width above against below. Bright upper edge, quiet seams, sometimes a streak or a drawing in frosted glass."""
    def fn(t):
        w, h = t.w, t.h
        half = (top + (1 - top) * (t.v + .5) / h) * w / 2
        x = np.abs(t.u + .5 - w / 2)
        inside = x <= half + .02
        t.lvl[:] = level + .10 * (1 - (t.v + .5) / h)
        t.alpha[:] = alpha
        t.alpha = np.where(t.v >= h - 2, alpha * 1.7, t.alpha)
        side = inside & (x > half - 1)
        t.set(side, level=.86)
        t.alpha = np.where(side, seam, t.alpha)
        t.set(t.v == 0, level=.95)
        t.alpha = np.where(t.v == 0, rim, t.alpha)
        if swirl:
            p = t.pos / swirl
            k = 2.6 * p[..., 1] + .9 * np.sin(2.2 * p[..., 0] + 1.3 * p[..., 1]) + .8 * np.sin(2.6 * p[..., 2] - 1.1 * p[..., 0])
            k = (k * .8) % 3
            for lo, hi, r in ((.1, .28, ROSE), (.28, .4, STRAW), (1.5, 1.7, SKY)):
                z = inside & ~side & (t.v > 0) & (k > lo) & (k < hi)
                t.set(z, ramp=r, level=.8, lock=True)
                t.alpha = np.where(z, alpha + .12, t.alpha)
        if glint:
            d = t.u + t.v
            for a, b, q in ((glint, glint + 2, .5), (glint + 4, glint + 4, .32)):
                z = inside & ~side & (d >= a) & (d <= b) & (t.v > 1) & (t.v < h * .82)
                t.set(z, ramp=SEA, level=.98, lock=True)
                t.alpha = np.where(z, q, t.alpha)
        if art:
            rows = art.strip('\n').split('\n')
            ox, oy = art_at or ((w - len(rows[0])) // 2, (h - len(rows)) // 2)
            for j, row in enumerate(rows):
                for i, ch in enumerate(row):
                    if ch != '.':
                        z = (t.u == i + ox) & (t.v == j + oy) & inside
                        t.set(z, ramp=SEA, level=.99 if ch == 'w' else .8, lock=True)
                        t.alpha = np.where(z, art_alpha if ch == 'w' else art_alpha * .6, t.alpha)
        if extra:
            extra(t)
        t.cut(~inside)
        t.lock[:] = True
    k = mat.custom(ramp, fn=fn, level=.6, ao=0, contact=0, edge=0, grad=0, face=0)
    k.opaque = False
    return k


def curl(bone, at, k=1.):
    """The scar where the glass came off the pipe: a stub that ends in a little curl, still warm."""
    x, y, z = at
    gl = mat.glass(SEA, alpha=.72, rim=.95)
    P = lambda a, b: (x + a * k, y + b * k, z)
    bone.cube((x - 1.5 * k, y - .1, z - 1.5 * k), (3 * k, 1.6 * k, 3 * k), gl)
    bone.limb(P(0, 1.4), P(.9, 3.6), 1.6 * k, gl, grow=.2 * k)
    bone.limb(P(.9, 3.4), P(2.8, 4.2), 1.3 * k, mat.plain(WARM, level=.72, ao=0, contact=0), grow=.2 * k)
    bone.limb(P(2.7, 4.2), P(3.2, 3.0), 1.0 * k, mat.plain(WARM, level=.86, ao=0, contact=0), grow=.2 * k)


# ------------------------------------------------------------------------------------------------ hands
def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def elbow(S, W, pole, L1, L2):
    """Batched two-bone IK: elbow position and hinge normal. S, W, pole (n,3)."""
    d = W - S
    D = np.linalg.norm(d, axis=-1, keepdims=True)
    a = d / np.maximum(D, 1e-9)
    D = np.clip(D, abs(L1 - L2) + .5, (L1 + L2) * .998)
    p = pole - (pole * a).sum(-1, keepdims=True) * a
    p = unit(p)
    x = (L1 ** 2 - L2 ** 2 + D ** 2) / (2 * D)
    h = np.sqrt(np.maximum(L1 ** 2 - x ** 2, 0))
    E = S + a * x + p * h
    return E, S + a * D, np.cross(p, a)


def fr(d, n):
    d = unit(d)
    n = unit(n - (n * d).sum(-1, keepdims=True) * d)
    return np.stack([n, d, np.cross(n, d)], -1)


def T3(M):
    return np.swapaxes(M, -1, -2)


def rz(a):
    a = np.atleast_1d(np.asarray(a, float))
    return rot3b(np.stack([0 * a, 0 * a, a], -1))


def app(M, p):
    """(n,4,4) times one point or (n,3) points."""
    p = np.broadcast_to(np.asarray(p, float), (len(M), 3))
    return np.einsum('nij,nj->ni', M[:, :3, :3], p) + M[:, :3, 3]


EASES = {'smooth': 'in_out_sine'}


class Hands:
    """Bolko's arms are solved from what the hands do: the pipe is placed first, the right glove holds it, the left hand
    holds it too or goes where it likes. All in the space of the bone `torso`, so aiming moves everything together."""
    LEN = 38.4
    GR = np.array([0, -2.0, 1.0])            # wrist relative to the pipe's grip point, glove frame
    GL = np.array([-1.35, 2.7, 0.0])         # wrist relative to the pipe, left hand frame (fingers -Y, palm +X, thumb -Z)
    HR, HL = np.array([3., -5, 3]), np.array([-4., -13, 3])           # where the wrists would like to come from

    def __init__(self, Sr, Sl, L1, L2, rest_pipe, rest_left, g0, lips, poles=((1, -.35, .55), (-1, -.1, .5))):
        self.Sr, self.Sl, self.L1, self.L2 = np.array(Sr, float), np.array(Sl, float), L1, L2
        self.rest_pipe, self.rest_left, self.g0, self.lips = rest_pipe, rest_left, g0, np.array(lips, float)
        self.pr, self.pl = [np.array(p, float) for p in poles]
        # bind geometry, everything in torso cube coordinates
        M, y, p = np.array(rest_pipe[0], float), rest_pipe[1], rest_pipe[2]
        U = ypb([y], [p])
        self.U0 = U[0]
        W, Uh, a = self._right(M[None], U, np.array([g0]), 0)
        self.a0, self.Wr0, self.Uhr0 = a[0], W[0], Uh[0]
        E, _, n = elbow(self.Sr[None], W, self.pr[None], L1, L2)
        self.Er0, self.nr0 = E[0], n[0]
        P, F, N = [np.array(v, float) for v in rest_left[:3]]
        self.Wl0, self.Uhl0 = P, self.hand_frame(F, N)
        E, _, n = elbow(self.Sl[None], P[None], np.array(rest_left[3] if len(rest_left) > 3 else self.pl, float)[None], L1, L2)
        self.El0, self.nl0 = E[0], n[0]
        self.grip0 = self.Wr0 - self.GR      # typed point the pipe turns about

    @staticmethod
    def hand_frame(f, n):
        """fingers along f, palm looking along n -> frame with -Y = fingers, +X = palm."""
        f, n = unit(f), np.asarray(n, float)
        n = unit(n - (n * f).sum(-1, keepdims=True) * f)
        return np.stack([n, -f, np.cross(n, -f)], -1)

    def _right(self, M, U, g, twist):
        d = -U[:, :, 2]
        G = M + d * g[:, None]
        v = np.einsum('nji,nj->ni', U, self.Sr + self.HR - G)
        a = np.degrees(np.unwrap(np.arctan2(v[:, 0], -v[:, 1]))) + twist
        Uh = U @ rz(a)
        return G + Uh @ self.GR, Uh, a

    def _left(self, M, U, g, twist=0.):
        d = -U[:, :, 2]
        G = M + d * g[:, None]
        v = np.einsum('nji,nj->ni', U, self.Sl + self.HL - G)
        b = np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0]) - np.arctan2(self.GL[1], self.GL[0]))) + twist
        Uh = U @ rz(b)
        return G + Uh @ self.GL, Uh

    def on(self, clip):
        return Hold(self, clip)


class Hold:
    """What the hands do during one clip. Key it AFTER torso, neck, head and hips are keyed, then call done()."""

    def __init__(self, h, c):
        self.h, self.c = h, c
        self.k = {'pipe': [], 'left': [], 'grip': [], 'spin': [], 'twist': [], 'pole_l': [], 'pole_r': []}
        self.extra = {}

    # spaces: torso (default), head, mouth (offset from the lips), hips, root
    def pipe(self, t, M=None, yaw=0, pitch=0, ease='smooth', space='torso'):
        if M is None:
            M, yaw, pitch, space = *self.h.rest_pipe[:3], 'torso'
        self.k['pipe'].append((t, (np.array(M, float), yaw, pitch, space), ease))
        return self

    def left(self, t, p=None, fingers=(0, -1, 0), palm=(1, 0, 0), ease='smooth', space='torso', pole=None):
        """p = wrist position, or a number = hold the pipe that far from the mouthpiece, or None = back on the hip."""
        if p is None:
            r = self.h.rest_left
            p, fingers, palm, space = r[0], r[1], r[2], 'rest'
            pole = r[3] if len(r) > 3 else None
        self.k['left'].append((t, (p, np.array(fingers, float), np.array(palm, float), space), ease))
        self.k['pole_l'].append((t, np.array(self.h.pl if pole is None else pole, float), ease))
        return self

    def grip(self, t, g, ease='smooth'):
        self.k['grip'].append((t, np.array([g, 0, 0.]), ease))
        return self

    def spin(self, t, a, ease='smooth'):
        self.k['spin'].append((t, np.array([a, 0, 0.]), ease))
        return self

    def twist(self, t, a, ease='smooth'):
        self.k['twist'].append((t, np.array([a, 0, 0.]), ease))
        return self

    def pole_r(self, t, v, ease='smooth'):
        self.k['pole_r'].append((t, np.array(v, float), ease))
        return self

    def add(self, what, fn):
        """fn(ts) -> (n,3), added to 'M' (mouthpiece, torso space), 'aim' (yaw, pitch, 0) or 'wrist' (left wrist, torso space)."""
        self.extra.setdefault(what, []).append(fn)
        return self

    def _mix(self, name, ts, ev, default):
        K = sorted(self.k[name], key=lambda q: q[0])
        if not K:
            return ev(default)
        L = self.c.length
        if self.c.loop:
            if K[-1][0] < L - 1e-6:
                K.append((L, K[0][1], K[0][2]))
        elif K[0][0] > 1e-6:
            K.insert(0, (0, default, 'linear'))
        out = [np.array(x) for x in ev(K[0][1])]
        for a, b in zip(K, K[1:]):
            q = (ts >= a[0] - 1e-9)
            if not q.any():
                continue
            x = np.clip((ts - a[0]) / max(b[0] - a[0], 1e-6), 0, 1)
            w = EASE[EASES.get(b[2], b[2])](x)[:, None]
            for o, u, v in zip(out, ev(a[1]), ev(b[1])):
                o[q] = (u + (v - u) * w)[q]
        return out

    def _sum(self, what, ts):
        return sum((np.asarray(f(ts), float) for f in self.extra.get(what, [])), np.zeros((len(ts), 3)))

    def done(self, left=True, right=True):
        h, c = self.h, self.c
        n = max(int(round(c.length * 60)), 1)
        ts = np.linspace(0, c.length, n + 1)
        W = {b: c._world(b, ts) for b in ('torso', 'head', 'hips')}
        inv = np.linalg.inv(W['torso'])
        rel = {'torso': np.tile(np.eye(4), (n + 1, 1, 1)), 'head': inv @ W['head'], 'hips': inv @ W['hips'], 'root': inv}
        bt, bh = h.m['torso'].matrix(), h.m['hips'].matrix()
        rel['rest'] = rel['hips'] @ (np.linalg.inv(bh) @ bt)          # typed in torso space, but stays with the hips
        rel['mouth'] = rel['head']

        def ev_pipe(v):
            M, y, p, s = v
            R = rel[s]
            q = app(R, M + h.lips if s == 'mouth' else M)
            U = yaw_pitch(y, p)
            D = rel['torso'] if s == 'mouth' else R                       # at the lips the pipe still points where the chest does
            f = np.einsum('nij,j->ni', D[:, :3, :3], -U[:, 2])
            return q, f
        M, f = self._mix('pipe', ts, ev_pipe, (np.array(h.rest_pipe[0], float), *h.rest_pipe[1:3], 'torso'))
        M = M + self._sum('M', ts)
        f = unit(f)
        ex = self._sum('aim', ts)
        yaw = np.degrees(np.unwrap(np.arctan2(-f[:, 0], -f[:, 2]))) + ex[:, 0]
        pitch = np.degrees(np.arcsin(np.clip(f[:, 1], -1, 1))) + ex[:, 1]
        U = ypb(yaw, pitch)
        one = lambda v: (np.tile(v, (n + 1, 1)),)
        g = self._mix('grip', ts, one, np.array([h.g0, 0, 0.]))[0][:, 0]
        tw = self._mix('twist', ts, one, np.zeros(3))[0][:, 0]
        sp = self._mix('spin', ts, one, np.zeros(3))[0][:, 0]
        fix = lambda b, ch, v: c.fixed.__setitem__((b, ch), (ts, v))
        rest = lambda b: np.array(h.m[b].rot)
        if right:
            pole = self._mix('pole_r', ts, one, h.pr)[0]
            Wr, Uh, a = h._right(M, U, g, tw)
            E, W2, nn = elbow(np.tile(h.Sr, (n + 1, 1)), Wr, pole, h.L1, h.L2)
            miss = np.linalg.norm(W2 - Wr, axis=1).max()
            if miss > .6:
                h.m.notes.append('clip %s: right hand misses its place by %.1f units at %.2f s' % (c.name, miss, ts[np.linalg.norm(W2 - Wr, axis=1).argmax()]))
            U1 = fr(E - h.Sr, nn) @ fr(h.Er0 - h.Sr, h.nr0).T
            U2 = fr(W2 - E, nn) @ fr(h.Wr0 - h.Er0, h.nr0).T
            fix('arm_r', 'rot', _unwrap(eulerb(U1) - rest('arm_r')))
            fix('fore_r', 'rot', _unwrap(eulerb(T3(U1) @ U2) - rest('fore_r')))
            fix('hand_r', 'rot', _unwrap(eulerb(T3(U2) @ Uh) - rest('hand_r')))
            fix('pipe', 'rot', _unwrap(eulerb(T3(Uh) @ U @ rz(sp)) - rest('pipe')))
            fix('pipe', 'pos', np.stack([0 * g, 0 * g, g - h.g0], -1))
        if left:
            pole = self._mix('pole_l', ts, one, np.array(h.rest_left[3] if len(h.rest_left) > 3 else h.pl, float))[0]

            def ev_left(v):
                p, fi, pa, s = v
                if np.ndim(p) == 0:
                    w, Uh = h._left(M, U, np.full(n + 1, float(p)))
                    return w, -Uh[:, :, 1], Uh[:, :, 0]
                R = rel[s]
                return app(R, p), np.einsum('nij,j->ni', R[:, :3, :3], unit(fi)), np.einsum('nij,j->ni', R[:, :3, :3], unit(pa))
            r = h.rest_left
            Wl, fi, pa = self._mix('left', ts, ev_left, (np.array(r[0], float), np.array(r[1], float), np.array(r[2], float), 'rest'))
            Wl = Wl + self._sum('wrist', ts)
            Uh = h.hand_frame(fi, pa)
            E, W2, nn = elbow(np.tile(h.Sl, (n + 1, 1)), Wl, pole, h.L1, h.L2)
            miss = np.linalg.norm(W2 - Wl, axis=1).max()
            if miss > .6:
                h.m.notes.append('clip %s: left hand misses its place by %.1f units at %.2f s' % (c.name, miss, ts[np.linalg.norm(W2 - Wl, axis=1).argmax()]))
            U1 = fr(E - h.Sl, nn) @ fr(h.El0 - h.Sl, h.nl0).T
            U2 = fr(W2 - E, nn) @ fr(h.Wl0 - h.El0, h.nl0).T
            fix('arm_l', 'rot', _unwrap(eulerb(U1) - rest('arm_l')))
            fix('fore_l', 'rot', _unwrap(eulerb(T3(U1) @ U2) - rest('fore_l')))
            fix('hand_l', 'rot', _unwrap(eulerb(T3(U2) @ Uh) - rest('hand_l')))
        return c
