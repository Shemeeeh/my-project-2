"""Reads the written files back and plays them the way the game does. The Java engine mirrors this file."""
import json
import os
import numpy as np
from PIL import Image
from .anim import rot3b
from .fast import Boxes
from .geom import FACES, about, face_rect
from .model import paths

G = 157.0          # gravity, units / s^2 (9.81 blocks)
LINEAR = 0.22      # share of the pivot's linear velocity change that swings the bone
DRAG = 1.4         # air drag, 1 / s


def rotvec(R):
    """3x3 -> rotation vector in radians."""
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) * 0.5
    s = np.sqrt(v @ v)
    c = (R[0, 0] + R[1, 1] + R[2, 2] - 1) * 0.5
    if s < 1e-7:
        return v
    return v / s * np.arctan2(s, c)


def rodrigues(v):
    """Rotation vector -> 3x3."""
    a = np.sqrt(v @ v)
    if a < 1e-7:
        return np.eye(3)
    x, y, z = v / a
    s, c = np.sin(a), np.cos(a)
    k = 1 - c
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s],
                     [y * x * k + z * s, c + y * y * k, y * z * k - x * s],
                     [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])


def _cross(a, b):
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


class Spring:
    """One spring bone. The README section 'Spring maths' describes exactly these lines."""

    def __init__(self, e):
        self.k, self.c = float(e['stiffness']), float(e['damping'])
        self.gravity, self.drag = float(e.get('gravity', 0.2)), float(e.get('drag', 1.0))
        self.max, self.inertia = np.radians(float(e.get('max', 45))), float(e.get('inertia', 1.0))
        self.dir, self.len = np.array(e.get('dir', (0, -1, 0)), float), float(e.get('len', 4.0))
        self.reset()

    def reset(self):
        self.th, self.w = np.zeros(3), np.zeros(3)
        self.F = None

    def step(self, F, P, dt):
        """F = world rotation of the bone this frame without its own spring, P = world position of its pivot (units)."""
        if self.F is None or np.abs(P - self.P).max() > 48:        # first frame or teleport
            self.F, self.P, self.V, self.O = F, P, np.zeros(3), np.zeros(3)
            return
        V = (P - self.P) / dt                                      # pivot velocity
        O = rotvec(F @ self.F.T) / dt                              # angular velocity of the parent, world
        dV = np.clip(F.T @ (V - self.V), -400, 400)                # velocity jumps in bone space
        dO = np.clip(F.T @ (O - self.O), -40, 40)
        n = max(1, int(np.ceil(dt * 60 - 1e-6)))
        h = dt / n
        pull = F.T @ np.array([0, -G * self.gravity, 0]) - F.T @ V * (DRAG * self.drag)
        for _ in range(n):
            d = rodrigues(self.th) @ self.dir                      # where the bone points now
            self.w = self.w - dO / n - _cross(d, dV) * (LINEAR * self.inertia / self.len / n)
            self.w = self.w + h * (-self.k * self.th - self.c * self.w + _cross(d, pull) / self.len)
            self.w = np.clip(self.w, -30, 30)
            self.th = self.th + h * self.w
            a = np.sqrt(self.th @ self.th)
            if a > self.max:                                       # hard stop: stay on the limit, drop outward speed
                u = self.th / a
                self.th = u * self.max
                self.w = self.w - u * max(0.0, self.w @ u)
        self.F, self.P, self.V, self.O = F, P, V, O


class Rig:
    def __init__(self, id):
        self.id = id
        p = paths(id)
        for k in ('geo', 'rig', 'tex'):
            if not os.path.exists(p[k]):
                raise SystemExit('nk: %s is missing, run the model script first' % p[k])
        geo = json.load(open(p['geo']))['minecraft:geometry'][0]
        self.tw, self.th = geo['description']['texture_width'], geo['description']['texture_height']
        self.tex = np.array(Image.open(p['tex']).convert('RGBA'))
        self.glow = np.array(Image.open(p['glow']).convert('RGBA')) if os.path.exists(p['glow']) else None
        self.rig = json.load(open(p['rig']))
        self.meta = json.load(open(p['meta'])) if os.path.exists(p['meta']) else {}
        self.anim = json.load(open(p['anim']))['animations'] if os.path.exists(p['anim']) else {}
        self.names, self.parent, piv, rot = [], [], [], []
        V, UV, N, B, C, F = [], [], [], [], [], []
        self.cubes = []                                            # (bone index, 4x4 in bone space, lo, hi, faces)
        for b in geo['bones']:
            i = len(self.names)
            self.parent.append(self.names.index(b['parent']) if 'parent' in b else -1)
            self.names.append(b['name'])
            q = b.get('pivot', (0, 0, 0))
            piv.append((-q[0], q[1], q[2]))
            q = b.get('rotation', (0, 0, 0))
            rot.append((-q[0], -q[1], q[2]))
            for c in b.get('cubes', []):
                s, o, inf = np.array(c['size'], float), c['origin'], c.get('inflate', 0)
                lo = np.array([-o[0] - s[0], o[1], o[2]]) - inf
                hi = lo + s + 2 * inf
                M = np.eye(4)
                if 'rotation' in c:
                    r, q = c['rotation'], c['pivot']
                    M = about((-q[0], q[1], q[2]), (-r[0], -r[1], r[2]))
                k = len(self.cubes)
                self.cubes.append((i, M, lo, hi, list(c['uv'])))
                for f, e in c['uv'].items():
                    O, U, W, n = face_rect(f, lo, hi)
                    u, v, w, h = *e['uv'], *e['uv_size']
                    if f in ('up', 'down'):
                        u, v, w, h = u + w, v + h, -w, -h
                    P = np.array([O, O + U, O + U + W, O + W])
                    V.append(P @ M[:3, :3].T + M[:3, 3])
                    UV.append([(u, v), (u + w, v), (u + w, v + h), (u, v + h)])
                    N.append(M[:3, :3] @ n)
                    B.append(i), C.append(k), F.append(f)
        self.piv, self.rot = np.array(piv, float), np.array(rot, float)
        self.V, self.UV, self.N = np.array(V), np.array(UV, float), np.array(N)
        self.B, self.C, self.F = np.array(B), np.array(C), F
        mid = self.UV.mean(1, keepdims=True)
        self.UVs = mid + (self.UV - mid) * (1 - 0.01 / np.maximum(np.abs(np.ptp(self.UV, axis=1)).max(-1), 1))[:, None, None]
        # faces with holes need their cube drawn from both sides; so do flat cards
        holes = np.array([self.face_px(q)[..., 3].min() < 250 for q in range(len(self.V))])
        per = np.bincount(self.C, holes, len(self.cubes)) > 0
        flat = np.array([min(hi - lo) < 0.01 for _, _, lo, hi, _ in self.cubes])
        self.cull = ~(per | flat)[self.C]
        self.clips = {}
        for k, a in self.anim.items():
            ch = {}
            for b, e in a.get('bones', {}).items():
                for c, keys in e.items():
                    sg = {'rotation': (-1, -1, 1), 'position': (-1, 1, 1), 'scale': (1, 1, 1)}[c]
                    if not isinstance(keys, dict):
                        keys = {'0': keys}
                    T = np.array([float(t) for t in keys])
                    vals = [v['post'] if isinstance(v, dict) else v for v in keys.values()]
                    X = np.array([np.broadcast_to(v, 3) for v in vals], float) * sg
                    o = np.argsort(T, kind='stable')
                    cm = [isinstance(v, dict) and v.get('lerp_mode') == 'catmullrom' for v in keys.values()]
                    ch[(self.names.index(b), c)] = (T[o], X[o], np.array(cm)[o])
            self.clips[k.split('.')[-1]] = dict(length=a.get('animation_length', 0), loop=a.get('loop', False), ch=ch,
                                                timeline=a.get('timeline', {}))
        self.springs = {self.names.index(s['bone']): Spring(s) for s in self.rig.get('springs', []) if s['bone'] in self.names}
        self.hidden = self._sub(self.rig.get('hidden', []))
        self.trans = self._sub(self.rig.get('translucent_bones', []))

    def _sub(self, names):
        out = {self.names.index(n) for n in names if n in self.names}
        for i, p in enumerate(self.parent):
            if p in out:
                out.add(i)
        return out

    def face_px(self, q):
        a, b = self.UV[q].min(0), self.UV[q].max(0)
        return self.tex[int(a[1] + 1e-6):int(np.ceil(b[1] - 1e-6)), int(a[0] + 1e-6):int(np.ceil(b[0] - 1e-6))]

    # ---------------------------------------------------------------- pose
    def sample(self, clip, ts, base='idle'):
        """(rot, pos, scale) arrays (nt, nbones, 3). Bones the clip does not key keep the base clip."""
        ts = np.atleast_1d(np.asarray(ts, float))
        n, b = len(ts), len(self.names)
        out = {'rotation': np.zeros((n, b, 3)), 'position': np.zeros((n, b, 3)), 'scale': np.ones((n, b, 3))}
        own = {i for i, _ in self.clips[clip]['ch']} if clip in self.clips else set()
        for name in ([base] if base != clip and base in self.clips else []) + ([clip] if clip in self.clips else []):
            c = self.clips[name]
            t = np.mod(ts, c['length']) if c['loop'] is True and c['length'] else np.clip(ts, 0, c['length'])
            for (i, k), (T, X, cm) in c['ch'].items():
                if name == base and name != clip and i in own:
                    continue
                if cm.any():
                    out[k][:, i] = self._catmull(T, X, cm, t)
                else:
                    for a in range(3):
                        out[k][:, i, a] = np.interp(t, T, X[:, a])
        return out['rotation'], out['position'], out['scale']

    @staticmethod
    def _catmull(T, X, cm, ts):
        out = np.zeros((len(ts), 3))
        n = len(T)
        for q, t in enumerate(ts):
            j = int(np.clip(np.searchsorted(T, t, 'right') - 1, 0, max(n - 2, 0)))
            if n == 1 or t >= T[-1]:
                out[q] = X[-1]
                continue
            x = np.clip((t - T[j]) / (T[j + 1] - T[j]), 0, 1)
            if not (cm[j] or cm[j + 1]):
                out[q] = X[j] + (X[j + 1] - X[j]) * x
                continue
            a, b, c, d = X[max(j - 1, 0)], X[j], X[j + 1], X[min(j + 2, n - 1)]
            out[q] = 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x**2 + (3 * b - a - 3 * c + d) * x**3)
        return out

    def locals(self, clip, ts, base='idle', look=(0, 0)):
        """Local 4x4 of every bone: T(pivot + pos) * R(bind + anim) * S * T(-pivot), Euler angles are summed."""
        r, p, s = self.sample(clip, ts, base)
        for e in self.rig.get('look', []):
            i = self.names.index(e['bone'])
            r[:, i, 1] += look[0] * e['yaw']
            r[:, i, 0] += look[1] * e['pitch']
        n, b = r.shape[:2]
        R = rot3b((r + self.rot).reshape(-1, 3)).reshape(n, b, 3, 3) * s[:, :, None, :]
        M = np.zeros((n, b, 4, 4))
        M[..., 3, 3] = 1
        M[..., :3, :3] = R
        M[..., :3, 3] = self.piv + p - np.einsum('nbij,bj->nbi', R, self.piv)
        return M

    def world(self, L, step=None, dt=1 / 60, root=(0, 0, 0)):
        """World matrices from locals of one moment. step=True advances the springs, None ignores them, False holds them."""
        out = np.empty_like(L)
        T = np.eye(4)
        T[:3, 3] = root
        for i, p in enumerate(self.parent):
            M = (out[p] if p >= 0 else T) @ L[i]
            s = self.springs.get(i)
            if s is not None and step is not None:
                if step:
                    F = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0).clip(1e-6)
                    s.step(F, M[:3, :3] @ self.piv[i] + M[:3, 3], dt)
                S = np.eye(4)
                S[:3, :3] = rodrigues(s.th)
                S[:3, 3] = self.piv[i] - S[:3, :3] @ self.piv[i]
                M = M @ S
            out[i] = M
        return out

    def travel(self, clip):
        """Units per second the entity moves during this clip (kit axes)."""
        d = {'run': (0, -1), 'run_back': (0, 1), 'strafe_l': (-1, 0), 'strafe_r': (1, 0)}.get(clip)
        c = self.clips.get(clip)
        if not d or not c or not c['length']:
            return np.zeros(3)
        v = self.rig.get('stride', 1.6) * 16 / self.rig.get('scale', 1.0) / c['length']
        return np.array([d[0] * v, 0, d[1] * v])

    def play(self, clip, times, look=(0, 0), warm=None):
        """World matrices at the asked times (seconds, sorted), springs simulated at 60 Hz. The model stays at the origin
        but the springs feel the travel speed. Loops run twice first, one-shots start from a settled idle."""
        c = self.clips.get(clip)
        L = c['length'] if c else 0
        loop = bool(c and c['loop'] is True)
        for s in self.springs.values():
            s.reset()
        v = self.travel(clip)
        times = np.atleast_1d(np.asarray(times, float))
        out = []
        if not self.springs:
            return [self.world(m) for m in self.locals(clip, times, look=look)]
        h = 1 / 60
        if loop:
            pre = 2 * L if warm is None else min(warm, 2 * L)
            t = np.arange(int(round((pre + times[-1]) * 60)) + 2) * h - pre
            locs = self.locals(clip, np.mod(t, L), look=look)
        else:
            nw = 90
            t = np.arange(nw + int(round(times[-1] * 60)) + 2) * h - nw * h
            a = self.locals('idle' if 'idle' in self.clips else clip, np.mod(t[:nw], self.clips['idle']['length'] or 1) if 'idle' in self.clips else np.zeros(nw), look=look)
            locs = np.concatenate([a, self.locals(clip, np.maximum(t[nw:], 0), look=look)])
        want = [int(np.argmin(np.abs(t - x))) for x in times]
        for i in range(want[-1] + 1):
            root = v * (t[i] - t[0])
            M = self.world(locs[i], step=True, dt=h, root=root)
            for w in want:
                if w == i:
                    m = M.copy()
                    m[:, :3, 3] -= root
                    out.append(m)
        return out

    def quads(self, W, show_hidden=False):
        """(vertices, normals, mask) in model space for world matrices W."""
        R, T = W[self.B, :3, :3], W[self.B, :3, 3]
        V = np.einsum('qij,qkj->qki', R, self.V) + T[:, None]
        N = np.einsum('qij,qj->qi', R, self.N)
        N /= np.linalg.norm(N, axis=1, keepdims=True).clip(1e-9)
        ok = np.ones(len(V), bool) if show_hidden or not self.hidden else ~np.isin(self.B, list(self.hidden))
        return V, N, ok

    def boxes(self, W=None):
        """Occupancy boxes of the cubes, for the checker."""
        if W is None:
            W = self.bind()
        Ms = [W[b] @ M for b, M, _, _, _ in self.cubes]
        solid = [min(hi - lo) > 0.01 and b not in self.trans and b not in self.hidden for b, M, lo, hi, _ in self.cubes]
        return Boxes([np.linalg.inv(M)[:3] for M in Ms], [c[2] for c in self.cubes], [c[3] for c in self.cubes],
                     [c[0] for c in self.cubes], solid), Ms

    def bind(self):
        L = np.array([about(p, r) for p, r in zip(self.piv, self.rot)])
        return self.world(L)
