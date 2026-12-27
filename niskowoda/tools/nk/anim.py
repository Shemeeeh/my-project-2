"""Clips, poses, easings, walk cycles with planted feet. Everything is baked to linear keys when saved."""
import json
import re
import numpy as np

_SIDE = re.compile(r'_([lr])(?=\d|_|$)')
CH = ('rot', 'pos', 'scale')
FILE_CH = {'rot': 'rotation', 'pos': 'position', 'scale': 'scale'}
TOL = {'rot': 0.12, 'pos': 0.012, 'scale': 0.002}


def swap_side(n):
    return _SIDE.sub(lambda m: '_r' if m[1] == 'l' else '_l', n)


# ------------------------------------------------------------------------------------------------- easings
def _bounce(x):
    x = np.asarray(x, float)
    n, d = 7.5625, 2.75
    return np.select([x < 1 / d, x < 2 / d, x < 2.5 / d],
                     [n * x * x, n * (x - 1.5 / d) ** 2 + .75, n * (x - 2.25 / d) ** 2 + .9375], n * (x - 2.625 / d) ** 2 + .984375)


_IN = {
    'sine': lambda x: 1 - np.cos(x * np.pi / 2),
    'quad': lambda x: x ** 2,
    'cubic': lambda x: x ** 3,
    'quart': lambda x: x ** 4,
    'expo': lambda x: np.where(x <= 0, 0, 2.0 ** (10 * x - 10)),
    'circ': lambda x: 1 - np.sqrt(np.clip(1 - x * x, 0, 1)),
    'back': lambda x: 2.70158 * x ** 3 - 1.70158 * x ** 2,
    'elastic': lambda x: np.where(x <= 0, 0, np.where(x >= 1, 1, -2.0 ** (10 * x - 10) * np.sin((x * 10 - 10.75) * 2 * np.pi / 3))),
    'bounce': lambda x: 1 - _bounce(1 - x),
}
EASE = {'linear': lambda x: x, 'hold': lambda x: (x >= 1).astype(float),
        # gets there fast, then keeps creeping: a held pose that stays alive
        'moving_hold': lambda x: np.where(x < 0.3, 0.88 * (1 - (1 - np.clip(x / 0.3, 0, 1)) ** 3), 0.88 + 0.12 * np.clip((x - 0.3) / 0.7, 0, 1)),
        # pulls back a fifth of the way first
        'anticipate': lambda x: np.where(x < 0.35, -0.2 * np.sin(np.clip(x / 0.35, 0, 1) * np.pi / 2),
                                         -0.2 + 1.2 * (1 - (1 - np.clip((x - 0.35) / 0.65, 0, 1)) ** 3)),
        # small overshoot, for things with weight
        'settle': lambda x: 1 + 1.7 * (x - 1) ** 3 + 0.7 * (x - 1) ** 2}
for _n, _f in _IN.items():
    EASE['in_' + _n] = _f
    EASE['out_' + _n] = lambda x, f=_f: 1 - f(1 - x)
    EASE['in_out_' + _n] = lambda x, f=_f: np.where(x < 0.5, f(np.clip(2 * x, 0, 1)) / 2, 1 - f(np.clip(2 - 2 * x, 0, 1)) / 2)


def rot(x=0, y=0, z=0):
    return {'rot': (x, y, z)}


def _norm(v):
    """bone value -> {channel: array}"""
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if k not in CH:
                raise ValueError('unknown channel %r (use rot, pos, scale)' % k)
            out[k] = np.broadcast_to(np.asarray(x, float), 3).copy()
        return out
    return {'rot': np.asarray(v, float).reshape(3).copy()}


class Pose:
    """bone -> rotation triple or dict(rot=, pos=, scale=). Values are added to the bind pose."""

    def __init__(self, model, bones, base=None):
        self.m = model
        self.d = {}
        if base is not None:
            self.d = {b: {c: v.copy() for c, v in e.items()} for b, e in (model.poses[base] if isinstance(base, str) else base).d.items()}
        for b, v in bones.items():
            if b not in model:
                raise KeyError('pose uses unknown bone %r' % b)
            self.d.setdefault(b, {}).update(_norm(v))

    def scaled(self, k):
        p = Pose(self.m, {})
        p.d = {b: {c: (1 + (v - 1) * k if c == 'scale' else v * k) for c, v in e.items()} for b, e in self.d.items()}
        return p

    def mirrored(self):
        p = Pose(self.m, {})
        s = {'rot': np.array([1, -1, -1.]), 'pos': np.array([-1, 1, 1.]), 'scale': np.ones(3)}
        p.d = {swap_side(b): {c: v * s[c] for c, v in e.items()} for b, e in self.d.items()}
        return p

    def only(self, *bones):
        p = Pose(self.m, {})
        p.d = {b: e for b, e in self.d.items() if b in bones}
        return p


def rot3b(r):
    x, y, z = np.radians(r).T
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.stack([np.stack([cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx], -1),
                     np.stack([sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx], -1),
                     np.stack([-sy, cy * sx, cy * cx], -1)], -2)


def eulerb(R):
    y = np.arcsin(np.clip(-R[:, 2, 0], -1, 1))
    return np.degrees(np.stack([np.arctan2(R[:, 2, 1], R[:, 2, 2]), y, np.arctan2(R[:, 1, 0], R[:, 0, 0])], -1))


DIRS = {'forward': (0, -1), 'back': (0, 1), 'right': (1, 0), 'left': (-1, 0)}


class Clip:
    def __init__(self, model, name, length, loop=False, hold=None):
        self.m, self.name, self.length, self.loop = model, name, float(length), loop
        self.hold = name == 'death' if hold is None else hold
        self.keys, self.adds, self.marks, self.iks = {}, [], {}, []
        self.fixed, self.base = {}, None
        self._solved = False

    # ---------------------------------------------------------------- keys
    def _b(self, b):
        b = getattr(b, 'name', b)
        if b not in self.m:
            raise KeyError('clip %s: unknown bone %r' % (self.name, b))
        return b

    def _put(self, b, ch, t, v, ease):
        if ease not in EASE and ease not in ('smooth', 'catmullrom'):
            raise ValueError('unknown ease %r' % ease)
        if t > self.length + 1e-6:
            raise ValueError('clip %s: key at %.3f is past the end' % (self.name, t))
        k = self.keys.setdefault((self._b(b), ch), {})
        k[round(float(t), 5)] = (np.broadcast_to(np.asarray(v, float), 3).copy(), ease)

    def key(self, t, pose, ease='smooth', amount=1.0, mirror=False, only=None):
        """Key a pose (name, Pose or dict) at time t. ease describes how the motion ARRIVES here.
        pose 'rest' returns every bone keyed so far to the bind pose."""
        if isinstance(pose, str) and pose == 'rest':
            for (b, ch) in list(self.keys):
                if only is None or b in only:
                    self._put(b, ch, t, 1.0 if ch == 'scale' else 0.0, ease)
            return self
        p = self.m.poses[pose] if isinstance(pose, str) else pose if isinstance(pose, Pose) else Pose(self.m, pose)
        if mirror:
            p = p.mirrored()
        if amount != 1.0:
            p = p.scaled(amount)
        for b, e in p.d.items():
            if only is None or b in only:
                for ch, v in e.items():
                    self._put(b, ch, t, v, ease)
        return self

    def _track(self, bone, ch, keys, ease):
        for b in [bone] if isinstance(bone, str) or hasattr(bone, 'name') else bone:
            for k in (keys.items() if isinstance(keys, dict) else keys):
                self._put(b, ch, k[0], k[1], k[2] if len(k) > 2 else ease)
        return self

    def rot(self, bone, keys, ease='smooth'):
        """keys = {time: (x,y,z)} or [(time, (x,y,z), ease), ...]"""
        return self._track(bone, 'rot', keys, ease)

    def pos(self, bone, keys, ease='smooth'):
        return self._track(bone, 'pos', keys, ease)

    def scale(self, bone, keys, ease='smooth'):
        return self._track(bone, 'scale', keys, ease)

    def squash(self, bone, keys, ease='smooth', axis='y'):
        """keys = {time: k}: length along `axis` times k, the other two axes keep the volume."""
        i = 'xyz'.index(axis)
        q = []
        for e in (keys.items() if isinstance(keys, dict) else keys):
            s = np.full(3, 1 / np.sqrt(e[1]))
            s[i] = e[1]
            q.append((e[0], s) + tuple(e[2:]))
        return self._track(bone, 'scale', q, ease)

    # ---------------------------------------------------------------- layers added on top of the keys
    def add(self, bone, fn, channel='rot'):
        """fn(times array) -> (n,3) array, added to the keys."""
        self.adds.append((self._b(bone), channel, fn))
        return self

    def sway(self, bone, axis, amp, period=None, phase=0.0, bias=0.0, channel='rot', sharp=0.0, start=None, end=None):
        """Sine wobble. period defaults to the clip; in loops it is snapped so a whole number fits.
        phase in turns (0..1, positive = later). sharp 0..1 pushes the sine towards its extremes (snappier)."""
        T = period or self.length
        if self.loop:
            T = self.length / max(1, round(self.length / T))
        i = 'xyz'.index(axis)

        def fn(t):
            s = np.sin(2 * np.pi * (t / T - phase))
            if sharp:
                s = np.sign(s) * np.abs(s) ** (1 - 0.6 * sharp)
            if start is not None or end is not None:
                a, b = start or 0, self.length if end is None else end
                f = min(0.12, (b - a) / 3)
                s = s * np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)
            o = np.zeros((len(t), 3))
            o[:, i] = bias + amp * s
            return o
        return self.add(bone, fn, channel)

    def chain(self, bones, axis, amp, period=None, phase=0.0, lag=0.08, grow=1.0, bias=0.0):
        """The same sway running down a chain: every bone `lag` turns later and `grow` times larger."""
        for i, b in enumerate(bones):
            self.sway(b, axis, amp * grow ** i, period, phase + lag * i, bias)
        return self

    def shake(self, bone, amp, freq=14, start=0.0, end=None, channel='rot', decay=4.0):
        """Decaying rattle for impacts. amp = (x,y,z)."""
        end = self.length if end is None else end
        a = np.asarray(amp, float)

        def fn(t):
            x = np.clip(t - start, 0, None)
            e = np.exp(-decay * x / max(end - start, 1e-3)) * (t >= start) * np.clip((end - t) / 0.05, 0, 1)
            return np.stack([a[0] * np.sin(2 * np.pi * freq * x), a[1] * np.sin(2 * np.pi * freq * 0.83 * x + 0.4) - a[1] * np.sin(.4) * (x <= 0),
                             a[2] * np.sin(2 * np.pi * freq * 1.13 * x)], -1) * e[:, None]
        return self.add(bone, fn, channel)

    def follow(self, bone, leader, lag=0.06, amount=1.0, channel='rot'):
        """Overlapping action: `bone` repeats the leader's motion `lag` seconds later."""
        leader = self._b(leader)

        def fn(t):
            s = t - lag
            s = np.mod(s, self.length) if self.loop else np.clip(s, 0, None)
            return self.value(leader, channel, s) * amount
        return self.add(bone, fn, channel)

    def mark(self, name, t):
        """Named moment ('fire', 'step') written to the file's timeline, for sounds and hit timing."""
        self.marks.setdefault(round(float(t), 4), []).append(name)
        return self

    # ---------------------------------------------------------------- walking
    def step(self, chain, phase=0.0, duty=0.55, lift=3.0, direction='forward', foot=None, bend=None, axes=None, toe=18.0,
             cycles=1, stride=None, mode='ik', stretch=2.0, sink=0.0):
        """One leg of a gait. While the foot is down it moves back exactly as fast as the body moves on, so it never slides.

        chain = bones hip -> foot. The last one is the foot (kept level); its sole is `foot` or what Model.foot() declared.
        phase in turns: 0 = touches down at t 0. duty = share of the cycle on the ground (walk .6, run .35).
        lift in units. direction 'forward', 'back', 'left', 'right' or (dx, dz). cycles = steps per loop.
        bend = first guess per joint in degrees, decides which way the knee points (human (15,-30)); an entry may be a
        triple (x,y,z).
        axes = rotation axes allowed per joint, default 'xz' for the hip and 'x' below.
        mode 'slide' moves the last bone by position only: stubby feet without joints.
        Call it after the body motion is keyed: hips, bobbing and lean are compensated.
        """
        chain = [self._b(b) for b in chain]
        if foot is None:
            foot = next((f['pos'] for f in self.m.feet if f['bone'] == chain[-1]), None)
            if foot is None:
                raise ValueError('declare the sole first: m.foot(%r, (x, y, z))' % chain[-1])
        d = np.array(DIRS[direction] if isinstance(direction, str) else direction, float)
        d = d / max(np.linalg.norm(d), 1e-9)
        S = (self.m.stride if stride is None else stride) * 16 / self.m.scale / cycles
        self.iks.append(dict(chain=chain, phase=phase, duty=duty, lift=lift, d=d, foot=np.array(foot, float), bend=bend, axes=axes,
                             toe=toe, cycles=cycles, S=S, mode=mode, stretch=stretch, sink=sink))
        self._solved = False
        return self

    def plant(self, chain, bend=None, axes=None, **kw):
        """Keep a foot nailed to its bind position while the body moves above it (idle, wind-ups, impacts)."""
        return self.step(chain, duty=1.0, stride=0, lift=0, toe=0, bend=bend, axes=axes, **kw)

    def _solve(self):
        self._solved = True
        n = max(int(round(self.length * 60)), 12)
        ts = np.linspace(0, self.length, n + 1)
        for q in self.iks:
            ph = (ts / self.length * q['cycles'] - q['phase']) % 1.0
            D, du = q['S'] * q['duty'], q['duty']
            st = ph < du
            x = np.clip((ph - du) / max(1 - du, 1e-6), 0, 1)
            m = -q['S'] * (1 - du) * 0.8                                # leaves and lands moving with the ground
            h00, h10, h01, h11 = 2 * x**3 - 3 * x**2 + 1, x**3 - 2 * x**2 + x, -2 * x**3 + 3 * x**2, x**3 - x**2
            s = np.where(st, D * (0.5 - ph / du), -D / 2 * h00 + m * h10 + D / 2 * h01 + m * h11)
            y = np.where(st, -q['sink'] * np.sin(np.pi * np.clip(ph / du, 0, 1)), q['lift'] * np.sin(np.pi * x ** 0.85))
            roll = np.where(st, 0, q['toe'] * (-np.sin(np.pi * np.clip(x * 1.7, 0, 1)) + 0.7 * np.sin(np.pi * np.clip(x * 1.8 - 0.8, 0, 1))))
            fwd = -q['d'][1]
            Rf = rot3b(np.stack([roll * fwd, 0 * roll, -roll * q['d'][0] * 0.6], -1))
            chain = q['chain']
            last = self.m[chain[-1]]
            q0 = (last.matrix() @ np.append(q['foot'], 1))[:3]            # sole in model space, bind pose
            tgt = q0 + np.stack([s * q['d'][0], y, s * q['d'][1]], -1)
            Rbind = last.matrix()[:3, :3]
            arm = Rbind @ (np.array(last.pivot) - q['foot'])
            joint = tgt + np.einsum('nij,j->ni', Rf, arm)
            if q['mode'] == 'slide':
                P = self._world(last.parent.name if last.parent else None, ts)
                Pi = np.linalg.inv(P)
                loc = np.einsum('nij,nj->ni', Pi, np.concatenate([joint, np.ones((n + 1, 1))], 1))[:, :3]
                self.fixed[(chain[-1], 'pos')] = (ts, loc - np.array(last.pivot))
                R = Pi[:, :3, :3] @ Rf @ Rbind
                self.fixed[(chain[-1], 'rot')] = (ts, eulerb(R) - np.array(last.rot))
                continue
            legs = [self.m[b] for b in chain[:-1]]
            ax = q['axes'] or ['xz'] + ['x'] * (len(legs) - 1)
            if isinstance(ax, str):
                ax = [ax] * len(legs)
            dof = [(i, 'xyz'.index(a)) for i, s_ in enumerate(ax) for a in s_]
            bd = q['bend'] or ([15.0] + [-30.0] + [15.0] * len(legs))[:len(legs)]
            guess = np.zeros((n + 1, len(dof)))
            for k, (i, a) in enumerate(dof):
                if np.ndim(bd[i]):
                    guess[:, k] = bd[i][a]
                elif a == 'xyz'.index(ax[i][0]):
                    guess[:, k] = bd[i]
            base = self._world(legs[0].parent.name if legs[0].parent else None, ts)

            def fk(th):
                M = base
                mats = []
                for i, b in enumerate(legs):
                    r = np.tile(np.array(b.rot), (n + 1, 1))
                    for k, (j, a) in enumerate(dof):
                        if j == i:
                            r[:, a] += th[:, k]
                    M = M @ self._about(b.pivot, r)
                    mats.append(M)
                p = np.append(np.array(last.pivot), 1)
                return (M @ p)[:, :3], M
            th = guess.copy()
            for it in range(14):
                p, _ = fk(th)
                e = joint - p
                if np.abs(e).max() < 0.004:
                    break
                J = np.zeros((n + 1, 3, len(dof)))
                for k in range(len(dof)):
                    t2 = th.copy()
                    t2[:, k] += 0.5
                    J[:, :, k] = (fk(t2)[0] - p) / 0.5
                lam = 2e-4 if it < 9 else 2e-6
                A = np.einsum('nji,njk->nik', J, J) + np.eye(len(dof)) * lam
                g = np.einsum('nji,nj->ni', J, e) + lam * 0.5 * (guess - th) * (it < 9)
                th += np.clip(np.linalg.solve(A, g[..., None])[..., 0], -25, 25)
            p, M = fk(th)
            for i, b in enumerate(legs):
                r = np.zeros((n + 1, 3))
                for k, (j, a) in enumerate(dof):
                    if j == i:
                        r[:, a] = th[:, k]
                self.fixed[(b.name, 'rot')] = (ts, r)
            miss = joint - p
            Li = np.linalg.inv(M)
            R = Li[:, :3, :3] @ Rf @ Rbind
            self.fixed[(chain[-1], 'rot')] = (ts, _unwrap(eulerb(R) - np.array(last.rot)))
            if np.abs(miss).max() > 0.02 and q['stretch']:
                loc = np.einsum('nij,nj->ni', Li[:, :3, :3], miss)
                self.fixed[(chain[-1], 'pos')] = (ts, np.clip(loc, -q['stretch'], q['stretch']))
                if np.abs(miss).max() > q['stretch']:
                    self.m.notes.append('clip %s: leg %s is %.1f units too short for its step (lower the stride, duty or hip)'
                                        % (self.name, chain[-1], np.abs(miss).max()))

    @staticmethod
    def _about(pivot, r, pos=0, scale=1):
        n = len(r)
        M = np.tile(np.eye(4), (n, 1, 1))
        p = np.asarray(pivot, float)
        M[:, :3, :3] = rot3b(r) * (np.asarray(scale)[:, None, :] if np.ndim(scale) else 1)
        M[:, :3, 3] = p + pos - np.einsum('nij,j->ni', M[:, :3, :3], p)
        return M

    def _world(self, bone, ts):
        M = np.tile(np.eye(4), (len(ts), 1, 1))
        if bone is None:
            return M
        path, b = [], self.m[bone]
        while b:
            path.insert(0, b)
            b = b.parent
        for b in path:
            M = M @ self._about(b.pivot, np.array(b.rot) + self.value(b.name, 'rot', ts), self.value(b.name, 'pos', ts),
                                self.value(b.name, 'scale', ts))
        return M

    # ---------------------------------------------------------------- evaluation
    def value(self, bone, ch, ts):
        """(n,3) values of one channel at the given times (kit axes, added to the bind pose)."""
        ts = np.atleast_1d(np.asarray(ts, float))
        if (bone, ch) in self.fixed:
            T, V = self.fixed[(bone, ch)]
            return np.stack([np.interp(ts, T, V[:, i]) for i in range(3)], -1)
        out = np.full((len(ts), 3), 1.0 if ch == 'scale' else 0.0)
        if self.base:
            src, rev, mir, sp = self.base
            s = ts * sp
            if rev:
                s = src.length - s
            b = swap_side(bone) if mir else bone
            if b not in self.m:
                b = bone
            if not src._solved:
                src._solve()
            out = src.value(b, ch, np.clip(s, 0, src.length))
            if mir and ch != 'scale':
                out = out * (np.array([1, -1, -1]) if ch == 'rot' else np.array([-1, 1, 1]))
        k = self.keys.get((bone, ch))
        if k:
            v = self._interp(k, ts)
            out = out * v if ch == 'scale' else out + v
        for b, c, fn in self.adds:
            if b == bone and c == ch:
                v = np.asarray(fn(ts), float)
                out = out * (1 + v) if ch == 'scale' else out + v
        return out

    def _interp(self, k, ts):
        T = sorted(k)
        L = self.length
        K = [(t, k[t][0], k[t][1]) for t in T]
        if self.loop:
            ease = K[0][2]
            if len(K) > 1 and K[-1][0] >= L - 1e-6 and K[0][0] <= 1e-6:
                if np.abs(K[-1][1] - K[0][1]).max() > 0.01:
                    self.m.notes.append('clip %s: last key differs from the first, the loop was closed on the first' % self.name)
                ease = K[-1][2]
                K = K[:-1]
            if len(K) == 1:
                return np.tile(K[0][1], (len(ts), 1))
            after = [(K[0][0] + L, K[0][1], ease)] + [(t + L, v, e) for t, v, e in K[1:3]]
            before = [(t - L, v, e) for t, v, e in K[-2:]]
            K0 = (K[0][0], K[0][1], ease)
            K = before + [K0] + K[1:] + after
        else:
            if K[0][0] > 1e-6:
                K.insert(0, (0.0, np.full(3, 1.0) if self._is_scale(k) else np.zeros(3), 'linear'))
            if len(K) == 1:
                return np.tile(K[0][1], (len(ts), 1))
        T = np.array([x[0] for x in K])
        V = np.array([x[1] for x in K])
        n = len(K)
        i = np.clip(np.searchsorted(T, ts + 1e-9, side='right') - 1, 0, n - 2)
        out = np.empty((len(ts), 3))
        dt = np.diff(T)
        sl = np.diff(V, axis=0) / dt[:, None]
        for j in np.unique(i):
            q = i == j
            x = np.clip((ts[q] - T[j]) / dt[j], 0, 1)[:, None]
            e = K[j + 1][2]
            if e in ('smooth', 'catmullrom'):
                def tan(p):
                    if p == 0 or p == n - 1:
                        return np.zeros(3) if e == 'smooth' else sl[0 if p == 0 else -1]
                    a, b = sl[p - 1], sl[p]
                    if e == 'catmullrom':
                        return (V[p + 1] - V[p - 1]) / (T[p + 1] - T[p - 1])
                    w = dt[p - 1] / (dt[p - 1] + dt[p])
                    g = a * (1 - w) + b * w                              # flat at extremes, no overshoot
                    return np.where(a * b <= 0, 0, np.sign(g) * np.minimum(np.abs(g), 3 * np.minimum(np.abs(a), np.abs(b))))
                m0, m1 = tan(j) * dt[j], tan(j + 1) * dt[j]
                out[q] = V[j] * (2 * x**3 - 3 * x**2 + 1) + m0 * (x**3 - 2 * x**2 + x) + V[j + 1] * (-2 * x**3 + 3 * x**2) + m1 * (x**3 - x**2)
            else:
                out[q] = V[j] + (V[j + 1] - V[j]) * EASE[e](x)
        out[ts >= T[-1]] = V[-1]
        return out

    def _is_scale(self, k):
        return any(v is k and c == 'scale' for (b, c), v in self.keys.items())

    def derive(self, name, reverse, mirror, speed, loop):
        c = Clip(self.m, name, self.length / speed, self.loop if loop is None else loop)
        c.base = (self, reverse, mirror, speed)
        return c

    def channels(self):
        s = set(self.keys) | {(b, c) for b, c, _ in self.adds}
        if self.iks and not self._solved:
            self._solve()
        s |= set(self.fixed)
        if self.base:
            for b, c in self.base[0].channels():
                n = swap_side(b) if self.base[2] else b
                s.add((n if n in self.m else b, c))
        return s

    # ---------------------------------------------------------------- file
    def to_json(self):
        ch = self.channels()
        n = max(int(np.ceil(self.length * 60)), 1)
        grid = np.linspace(0, self.length, n + 1)
        flip = {'rot': np.array([-1, -1, 1.]), 'pos': np.array([-1, 1, 1.]), 'scale': np.ones(3)}
        bones = {}
        order = {b.name: i for i, b in enumerate(self.m._order())}
        for b, c in sorted(ch, key=lambda x: (order[x[0]], CH.index(x[1]))):
            k = self.keys.get((b, c), {})
            extra = [t for t in k] + [t - 0.0005 for t, v in k.items() if v[1] == 'hold' and t > 0.001]
            ts = np.unique(np.round(np.concatenate([grid, extra]), 4))
            ts = ts[(ts >= 0) & (ts <= self.length + 1e-6)]
            v = self.value(b, c, ts)
            if self.loop:
                v[-1] = v[0] if np.abs(v[-1] - v[0]).max() < 0.05 else v[-1]
            keep = simplify(ts, v, TOL[c])
            v = np.round(v * flip[c], 3 if c != 'rot' else 2) + 0.0
            if len(keep) == 2 and np.abs(v[keep[0]] - v[keep[1]]).max() < 1e-6:
                keep = keep[:1]
            bones.setdefault(b, {})[FILE_CH[c]] = {_t(ts[i]): [_n(x) for x in v[i]] for i in keep}
        e = {'animation_length': round(self.length, 4)}
        if self.loop:
            e['loop'] = True
        elif self.hold:
            e['loop'] = 'hold_on_last_frame'
        if self.marks:
            e['timeline'] = {_t(t): v for t, v in sorted(self.marks.items())}
        head = json.dumps(e)[:-1]
        body = ',\n'.join('\t\t\t\t%s: %s' % (json.dumps(b), json.dumps(v, separators=(',', ':'))) for b, v in bones.items())
        return head + ', "bones": {\n%s\n\t\t\t}}' % body


def _t(t):
    s = ('%.4f' % t).rstrip('0')
    return s + '0' if s.endswith('.') else s


def _n(x):
    x = float(x)
    return int(x) if x == int(x) else x


def _unwrap(e):
    return np.degrees(np.unwrap(np.radians(e), axis=0))


def simplify(t, v, tol):
    """Indices of the keys that keep a linear curve within tol (Douglas-Peucker)."""
    n = len(t)
    if n <= 2:
        return list(range(n))
    keep = {0, n - 1}
    stack = [(0, n - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        x = ((t[a + 1:b] - t[a]) / (t[b] - t[a]))[:, None]
        e = np.abs(v[a] + (v[b] - v[a]) * x - v[a + 1:b]).max(1)
        i = int(e.argmax())
        if e[i] > tol:
            i += a + 1
            keep.add(i)
            stack += [(a, i), (i, b)]
    return sorted(keep)
