"""All clips of pustelnik. Kept apart from the geometry, so timing can be tuned on its own.

Signs: +x lifts whatever points forward (and rears the body), +y turns to its left, +z lifts its right side.
"""
import numpy as np
from nk.anim import rot3b, eulerb, _unwrap

ALL = ('l1', 'r1', 'l2', 'r2', 'l3', 'r3')
FPS = 60


def _track(c, keys):
    k = {round(float(e[0]), 5): (np.asarray(e[1], float), e[2] if len(e) > 2 else 'smooth') for e in keys}
    return lambda ts: c._interp(k, ts)


def feet(c, path=None, tilt=None, body='body'):
    """Keep every claw tip where it stands while the body moves; path moves a tip: {'l1': [(t, (dx, dy, dz), ease), ...]}.
    tilt turns the last joint the same way. Call after the body is keyed."""
    m, path, tilt = c.m, path or {}, tilt or {}
    n = max(int(round(c.length * FPS)), 12)
    ts = np.linspace(0, c.length, n + 1)
    base = c._world(body, ts)
    for s in ALL:
        L, S, T = (m[k + s] for k in ('leg_', 'shin_', 'tip_'))
        foot = np.array(next(f['pos'] for f in m.feet if f['bone'] == T.name))
        q0 = (T.matrix() @ np.append(foot, 1))[:3]
        tgt = q0 + (_track(c, path[s])(ts) if s in path else np.zeros((n + 1, 3)))
        Rf = rot3b(_track(c, tilt[s])(ts)) if s in tilt else np.tile(np.eye(3), (n + 1, 1, 1))
        Rb = T.matrix()[:3, :3]
        joint = tgt + np.einsum('nij,j->ni', Rf, Rb @ (np.array(T.pivot) - foot))

        def fk(th):
            r = np.tile(np.array(L.rot), (n + 1, 1))
            r[:, 1:] += th[:, :2]
            M = base @ c._about(L.pivot, r)
            r = np.tile(np.array(S.rot), (n + 1, 1))
            r[:, 2] += th[:, 2]
            M = M @ c._about(S.pivot, r)
            return (M @ np.append(np.array(T.pivot), 1))[:, :3], M
        th = np.zeros((n + 1, 3))
        start, _ = fk(th)
        for it in range(26):
            goal = start + (joint - start) * min(1, (it + 1) / 8)                             # walk there, so the knee never flips
            p, _ = fk(th)
            e = goal - p
            if it > 8 and np.abs(e).max() < .004:
                break
            J = np.zeros((n + 1, 3, 3))
            for k in range(3):
                t2 = th.copy()
                t2[:, k] += .5
                J[:, :, k] = (fk(t2)[0] - p) / .5
            A = np.einsum('nji,njk->nik', J, J) + np.eye(3) * (3e-3 if it < 12 else 2e-4)
            th += np.clip(np.linalg.solve(A, np.einsum('nji,nj->ni', J, e)[..., None])[..., 0], -20, 20)
        p, M = fk(th)
        z = np.zeros(n + 1)
        c.fixed[(L.name, 'rot')] = (ts, np.stack([z, th[:, 0], th[:, 1]], -1))
        c.fixed[(S.name, 'rot')] = (ts, np.stack([z, z, th[:, 2]], -1))
        Li = np.linalg.inv(M)[:, :3, :3]
        c.fixed[(T.name, 'rot')] = (ts, _unwrap(eulerb(Li @ Rf @ Rb) - np.array(T.rot)))
        miss = joint - p
        c.fixed[(T.name, 'pos')] = (ts, np.clip(np.einsum('nij,nj->ni', Li, miss), -4, 4))
        if np.abs(miss).max() > 4:
            i = int(np.abs(miss).max(1).argmax())
            print('  %s: leg %s is %.1f units short at %.2f s' % (c.name, s, np.linalg.norm(miss[i]), ts[i]))


def _lowest(c, bones, ts, skip=()):
    """Lowest corner of a bone tree over time, and how far it is from a pivot sideways."""
    lo = np.full(len(ts), 1e9)
    at = np.zeros((len(ts), 3))
    for b in c.m[bones].tree():
        if b.name in skip or any(x in b.name for x in ('beard', 'antenna', 'chain')):
            continue
        q = [np.array([(x, y, z) for x in (k.lo[0], k.hi[0]) for y in (k.lo[1], k.hi[1]) for z in (k.lo[2], k.hi[2])]) for k in b.cubes if not k.flat]
        if not q:
            continue
        P = np.concatenate([(_about1(k.pivot, k.rot) @ np.c_[e, np.ones(8)].T).T for k, e in zip([k for k in b.cubes if not k.flat], q)])
        w = np.einsum('nij,kj->nki', c._world(b.name, ts), P)[..., :3]
        i = w[..., 1].argmin(1)
        y = w[np.arange(len(ts)), i]
        k = y[:, 1] < lo
        lo[k], at[k] = y[k, 1], y[k]
    return lo, at


def _about1(p, r):
    from nk.geom import about
    return about(p, r)


def _soft(c, v, r=3):
    """Widen and round the corrections, so that they arrive a little early and never twitch."""
    n = len(v)
    m = 'wrap' if c.loop else 'edge'
    p = np.pad(v[:-1] if c.loop else v, r + 6, mode=m)
    p = np.array([p[max(0, i - 2):i + 3].max() for i in range(len(p))])
    k = np.exp(-.5 * (np.arange(-r, r + 1) / (r / 2)) ** 2)
    p = np.convolve(p, k / k.sum(), mode='same')[r + 6:-(r + 6)]
    return np.append(p, p[0]) if c.loop else p[:n]


def steady(c, amount=1.0):
    """The staff keeps its own balance: whatever the arm does, the keys of `lamp` are read as the tilt of the post in the world."""
    n = max(int(round(c.length * FPS)), 12)
    ts = np.linspace(0, c.length, n + 1)
    b = c.m['lamp']
    want = rot3b(c.value('lamp', 'rot', ts)) @ b.matrix()[:3, :3]
    P = c._world(b.parent.name, ts)[:, :3, :3]
    P = P / np.linalg.norm(P, axis=1, keepdims=True)
    r = _unwrap(eulerb(np.transpose(P, (0, 2, 1)) @ want) - np.array(b.rot))
    c.fixed[('lamp', 'rot')] = (ts, r * amount)


def ground(c, floor=.3, claw=None, start=0.0, lamp=True):
    """Nothing sinks into the floor: the crusher arm is lifted as far as needed, the lamp post slides up through the claw that holds it.
    floor may be keys [(t, (y, 0, 0))] for moments that should dig in."""
    n = max(int(round(c.length * FPS)), 12)
    ts = np.linspace(0, c.length, n + 1)
    steady(c)
    fl = _track(c, claw)(ts)[:, 0] if claw else np.full(n + 1, floor)
    on = ts >= start
    corr = np.zeros(n + 1)
    c.add('arm_r', lambda t: np.stack([np.interp(t, ts, corr), 0 * t, 0 * t], -1))
    pv = np.array(c.m['arm_r'].pivot)
    for _ in range(7):
        y, at = _lowest(c, 'claw_r', ts, ('rubble',))
        R = np.maximum(np.hypot(at[:, 0] - pv[0], at[:, 2] - pv[2]), 40)
        need = np.where(on, np.maximum(fl - y, 0), 0)
        if need.max() < .15:
            break
        corr[:] = corr + np.degrees(need / R)
    corr[:] = _soft(c, corr) if start == 0 else corr
    if lamp:
        up = np.zeros(n + 1)
        c.add('lamp', lambda t: np.stack([0 * t, np.interp(t, ts, up), 0 * t], -1), 'pos')
        for _ in range(3):
            y, _ = _lowest(c, 'lamp', ts, ('lantern', 'light'))
            up[:] = up + np.where(on, np.maximum(floor - y, 0), 0)
        up[:] = _soft(c, up) if start == 0 else up


def step(t0, t1, frm=(0, 0, 0), to=(0, 0, 0), lift=14, ease='in_quad'):
    """Keys of one step through the air."""
    f, t = np.array(frm, float), np.array(to, float)
    mid = (f + t) / 2
    mid[1] = max(f[1], t[1]) + lift
    return [(t0, f), (t0 + (t1 - t0) * .55, mid, 'out_quad'), (t1, t, ease)]


def both(c, name, keys, ease='smooth', ch='rot', flip=True):
    """The same track on _l and _r; keys are written for the left side."""
    for s, k in (('l', 1), ('r', -1)):
        q = []
        for e in keys:
            v = np.array(e[1], float)
            if flip and ch == 'rot':
                v = v * (1, k, k)
            elif flip and ch == 'pos':
                v = v * (k, 1, 1)
            q.append((e[0], v) + tuple(e[2:]))
        c._track(name % s, ch, q, ease)


D = {'l': 2.6, 'r': 3.8}


def blink(c, t, dur=.22, hold=.0, sides='lr', keep=1.0, to=1.0):
    """Lids come down over the eye (12 units high). keep = lid scale before, to = lid scale after."""
    for s in sides:
        full = 11.4 / D[s]
        c.scale('lid_' + s, [(t, (1, keep, 1)), (t + dur * .4, (1, full, 1), 'in_quad'), (t + dur * .4 + hold, (1, full, 1), 'linear'),
                             (t + dur + hold, (1, to, 1), 'out_quad')])


def hide_rubble(c, t=0.0):
    c.scale('rubble', [(t, .001, 'hold')])


def animate(m):
    idle(m), run(m), attack(m), attack_2(m), throw(m), attack_3(m), roar(m), hit(m), stun(m), spawn(m), death(m)


# ------------------------------------------------------------------------------------------------ idle
def idle(m):
    c = m.clip('idle', 6.0, loop=True)
    c.sway('body', 'y', 1.1, 3.0, channel='pos')
    c.sway('body', 'x', .9, 3.0, phase=.15)
    c.sway('body', 'z', .8, 6.0, phase=.3)
    c.sway('tower', 'x', 1.0, 3.0, phase=.32)
    c.sway('tower', 'z', 1.3, 6.0, phase=.42)
    c.sway('bell', 'z', 3.0, 3.0, phase=.5)
    # head: looks to its left, then slowly to the right, nods
    c.rot('head', [(0, (0, 0, 0)), (1.0, (-2, 9, 2)), (2.5, (-3, 10, 2)), (3.4, (2, -8, -2)), (4.9, (3, -9, -1)), (6, (0, 0, 0))])
    c.follow('mitre', 'head', lag=.16, amount=-.45)
    # the eyes never agree
    c.rot('stalk_l', [(0, (0, 0, 0)), (.7, (0, 14, 4)), (2.3, (0, 12, 3)), (2.7, (4, -10, -3)), (4.6, (4, -12, -4)), (5.1, (-4, 4, 2)), (6, (0, 0, 0))])
    c.rot('stalk_r', [(0, (0, 0, 0)), (1.1, (0, 10, 2)), (2.9, (-3, 8, 2)), (3.2, (3, -14, -5)), (5.2, (2, -10, -4)), (6, (0, 0, 0))])
    blink(c, 1.55), blink(c, 3.05, sides='l'), blink(c, 3.13, dur=.3, sides='r'), blink(c, 5.3)
    # it chews on something all the time
    for s, k in (('l', 1), ('r', -1)):
        c.sway('jaw_%s1' % s, 'z', 4.5 * k, 1.0, phase=.0 if s == 'l' else .12)
        c.sway('jaw_%s1' % s, 'x', 3, 1.0, phase=.3)
        c.sway('jaw_%s2' % s, 'z', -7 * k, 1.0, phase=.18 if s == 'l' else .3)
        c.chain(['antenna_%s%d' % (s, i) for i in (1, 2, 3, 4)], 'x', 2.5, 3.0 if s == 'l' else 2.0, lag=.1, grow=1.25)
        c.chain(['antenna_%s%d' % (s, i) for i in (1, 2, 3, 4)], 'y', 2.0, 6.0 if s == 'l' else 3.0, lag=.1, grow=1.2)
    for i in range(5):
        c.sway('beard%d' % (i + 1), 'x', 2.2, 3.0, phase=.2 + .06 * i)
        c.sway('beard%d' % (i + 1), 'z', 1.5, 2.0, phase=.1 * i)
    # claws: the crusher sinks and gets heaved up again, fingers test the air
    c.sway('arm_r', 'x', 2.0, 3.0, phase=.1)
    c.sway('arm_r', 'z', 1.4, 6.0, phase=.2)
    c.sway('claw_r', 'x', 2.6, 3.0, phase=.28)
    c.rot('pinch_r', [(0, (0, 0, 0)), (1.8, (3, 0, 0)), (2.0, (-22, 0, 0), 'in_cubic'), (2.12, (-17, 0, 0)), (2.9, (4, 0, 0)), (6, (0, 0, 0))])
    c.sway('arm_l', 'x', 1.4, 3.0, phase=.2)
    c.sway('claw_l', 'z', 1.4, 6.0, phase=.1)
    c.sway('lamp', 'z', -1.6, 6.0, phase=.14)
    c.sway('lantern', 'x', 5, 2.0, phase=.2)
    # the clock tries to move on, and falls back
    c.rot('hand_min', [(0, (0, 0, 0)), (.9, (0, 0, 0)), (1.0, (0, 0, -7), 'out_quad'), (1.25, (0, 0, -6)), (1.4, (0, 0, 2), 'in_quad'), (1.5, (0, 0, 0)),
                       (3.9, (0, 0, 0)), (4.0, (0, 0, -7), 'out_quad'), (4.25, (0, 0, -6)), (4.4, (0, 0, 2), 'in_quad'), (4.5, (0, 0, 0)), (6, (0, 0, 0))])
    # the stork: looks around, clatters
    c.rot('stork_neck', [(0, (0, 0, 0)), (1.2, (6, 30, 0)), (2.6, (4, 28, 0)), (3.0, (-26, -8, 0)), (4.0, (-26, -8, 0)), (4.5, (8, -34, 0)), (5.5, (4, -30, 0)), (6, (0, 0, 0))])
    c.rot('stork_head', [(0, (0, 0, 0)), (3.0, (34, 0, 0)), (4.0, (34, 0, 0)), (4.5, (0, 0, 0)), (6, (0, 0, 0))])
    for s, k in (('l', 1), ('r', -1)):
        c.sway('wing_%s' % s, 'z', -2 * k, 3.0, phase=.1)
    c.sway('banner1', 'x', 3, 3.0), c.sway('banner2', 'x', 4, 3.0, phase=.12), c.sway('banner3', 'x', 5, 3.0, phase=.24)
    c.scale('light', {0: 1.0, .4: (1.03, 1, 1.03), .9: .97, 1.5: 1.03, 2.2: 1.0, 3.1: 1.03, 3.6: .97, 4.4: 1.03, 5.2: .98})
    hide_rubble(c)
    ground(c)
    feet(c)


# ------------------------------------------------------------------------------------------------ run
def run(m):
    c = m.clip('run', 1.16, loop=True)
    L = c.length
    c.sway('body', 'y', 1.9, L / 2, phase=.30, bias=-3.0, channel='pos')
    c.sway('body', 'x', 1.6, L / 2, phase=.12, bias=-2.5)
    c.sway('body', 'z', 3.0, L, phase=.02)
    c.sway('body', 'y', 3.0, L, phase=.25)
    c.sway('body', 'x', 1.6, L, phase=.0, channel='pos')
    # tons of masonry arrive late
    c.sway('tower', 'z', 3.4, L, phase=.22)
    c.sway('tower', 'x', 2.2, L / 2, phase=.34, bias=1.0)
    c.sway('tower', 'y', -2.6, L, phase=.40)
    c.sway('bell', 'z', 13, L, phase=.42)
    c.sway('bell', 'x', 6, L / 2, phase=.5)
    c.sway('head', 'x', 2.4, L / 2, phase=.30, bias=2.5)
    c.sway('head', 'z', -2.2, L, phase=.06)
    c.sway('head', 'y', -2.4, L, phase=.29)
    c.sway('mitre', 'x', 1.8, L / 2, phase=.44)
    c.sway('mitre', 'z', 2.4, L, phase=.2)
    for s, k in (('l', 1), ('r', -1)):
        c.sway('stalk_' + s, 'x', 4, L / 2, phase=.36 if s == 'l' else .42, bias=-3)
        c.sway('stalk_' + s, 'z', 3, L, phase=.2)
        c.sway('jaw_%s1' % s, 'z', 6 * k, L / 2, phase=.0 if s == 'l' else .2)
        c.sway('jaw_%s2' % s, 'z', -8 * k, L / 2, phase=.2 if s == 'l' else .4)
        c.sway('wing_%s' % s, 'z', -9 * k, L / 2, phase=.1, bias=-11 * k)
    c.sway('arm_r', 'x', 4, L / 2, phase=.36, bias=3)
    c.sway('arm_r', 'y', 4, L, phase=.3)
    c.sway('fore_r', 'x', 3.5, L / 2, phase=.44)
    c.sway('claw_r', 'x', 5, L / 2, phase=.5, bias=3)
    c.sway('pinch_r', 'x', 5, L / 2, phase=.6, bias=-6)
    c.sway('arm_l', 'x', 3, L / 2, phase=.38, bias=3)
    c.sway('arm_l', 'y', 5, L, phase=.25)
    c.sway('claw_l', 'x', 3, L / 2, phase=.5)
    c.sway('lamp', 'x', 5, L, phase=.32, bias=4)                                  # it walks with the lamp like with a staff
    c.sway('lamp', 'z', 2, L, phase=.1)
    c.pos('claw_l', {0: (0, 0, 0), L * .3: (0, 5, 0), L * .6: (0, 0, 0)})
    c.sway('stork', 'x', 5, L / 2, phase=.5)
    c.sway('stork_neck', 'x', 7, L / 2, phase=.62, bias=-3)
    c.sway('stork_head', 'x', -8, L / 2, phase=.66)
    for i in (1, 2, 3):
        c.sway('banner%d' % i, 'x', 6, L / 2, phase=.12 * i, bias=5)
    ground(c)
    # alternating tripods; inside a tripod the hind leg lands first, a wave runs forward
    for s, ph in (('l3', .0), ('r2', .05), ('l1', .10), ('r3', .5), ('l2', .55), ('r1', .60)):
        c.step(['leg_' + s, 'shin_' + s, 'tip_' + s], phase=ph, duty=.58, lift=17, axes=['yz', 'z'], bend=[(0, 0, 0), (0, 0, 0)], toe=10)
        c.mark('step', L * ph)


# ------------------------------------------------------------------------------------------------ attack: one-claw slam, hit .90
def attack(m):
    c = m.clip('attack', 1.5)
    c.mark('hit', .90)
    c.rot('body', [(.14, (-3, 4, 2)), (.55, (11, -13, -5), 'out_cubic'), (.76, (12.5, -15, -6), 'linear'), (.90, (-11, 11, 4), 'in_quart'), (.99, (-8, 9, 3), 'out_quad'), (1.14, (-8.5, 8, 3)), (1.5, (0, 0, 0), 'in_out_sine')])
    c.pos('body', [(.14, (0, -3, 0)), (.55, (-2, 3, 9), 'out_cubic'), (.76, (-2.5, 3.6, 10), 'linear'), (.90, (2, -9, -13), 'in_quart'), (.99, (2, -7, -12), 'out_quad'), (1.14, (2, -7.6, -12)), (1.5, (0, 0, 0), 'in_out_sine')])
    # the crusher goes up behind the head and comes down flat
    c.rot('arm_r', [(.16, (-10, -4, -6)), (.55, (40, -12, 30), 'out_cubic'), (.76, (44, -14, 34), 'linear'), (.90, (4, 11, -4), 'in_quart'), (1.14, (3, 10, -4)), (1.5, (0, 0, 0), 'in_out_sine')])
    c.rot('fore_r', [(.2, (-8, 0, 0)), (.58, (36, -10, 6), 'out_cubic'), (.76, (41, -12, 6), 'linear'), (.90, (-10, 8, 0), 'in_quart'), (1.14, (-9, 8, 0)), (1.5, (0, 0, 0), 'in_out_sine')])
    c.rot('claw_r', [(.22, (-10, 0, 0)), (.60, (16, -20, 0), 'out_cubic'), (.76, (24, -22, 0), 'linear'), (.90, (34, -2, 0), 'in_quart'), (.98, (30, -2, 3), 'out_quad'), (1.14, (31, -2, 0)), (1.5, (0, 0, 0), 'in_out_sine')])
    c.rot('pinch_r', [(.45, (18, 0, 0)), (.76, (22, 0, 0), 'linear'), (.90, (-20, 0, 0), 'in_quart'), (.97, (-6, 0, 0), 'out_quad'), (1.1, (-14, 0, 0)), (1.5, (0, 0, 0))])
    # tower: late, heavy
    c.rot('tower', [(.24, (-2, 0, 0)), (.66, (-9, -6, 6)), (.80, (-8, -7, 7), 'linear'), (.98, (10, 8, -7), 'in_quad'), (1.18, (-4, -3, 3)), (1.36, (1.5, 1, -1)), (1.5, (0, 0, 0))])
    c.rot('bell', [(.6, (-14, 0, 6)), (.82, (-10, 0, 4)), (1.0, (30, 0, -10), 'in_quad'), (1.2, (-24, 0, 8)), (1.38, (12, 0, -4)), (1.5, (0, 0, 0))])
    c.rot('head', [(.14, (4, 0, 0)), (.55, (6, 10, 4), 'out_cubic'), (.76, (5, 12, 5), 'linear'), (.90, (14, -10, -4), 'in_cubic'), (1.02, (4, -8, -3)), (1.5, (0, 0, 0))])
    c.follow('mitre', 'head', lag=.08, amount=-.5)
    both(c, 'stalk_%s', [(.55, (10, 0, -6), 'out_cubic'), (.76, (12, 0, -8), 'linear'), (.92, (-24, 0, 10), 'in_quad'), (1.08, (6, 0, -4)), (1.5, (0, 0, 0))])
    both(c, 'brow_%s', [(.4, (4, 0, -10)), (.95, (6, 0, -14)), (1.5, (0, 0, 0))])
    both(c, 'jaw_%s1', [(.5, (10, 0, -16), 'out_cubic'), (.76, (12, 0, -20), 'linear'), (.92, (0, 0, 8), 'in_quad'), (1.5, (0, 0, 0))])
    both(c, 'jaw_%s2', [(.5, (6, 0, -14), 'out_cubic'), (.76, (8, 0, -18), 'linear'), (.92, (0, 0, 12), 'in_quad'), (1.5, (0, 0, 0))])
    # the lamp arm braces
    c.rot('arm_l', [(.5, (-6, 14, 10)), (.76, (-7, 15, 11), 'linear'), (.92, (12, -8, -8), 'in_quad'), (1.16, (9, -6, -6)), (1.5, (0, 0, 0))])
    c.rot('lamp', [(.5, (4, 0, 12)), (.92, (10, 0, -10), 'in_quad'), (1.1, (-4, 0, 3)), (1.5, (0, 0, 0))])
    c.rot('stork', [(.6, (8, 0, 0)), (.9, (-10, 0, 0)), (1.04, (14, 0, 0)), (1.5, (0, 0, 0))])
    both(c, 'wing_%s', [(.7, (0, 0, -14)), (.96, (-10, 0, -100), 'out_quad'), (1.08, (0, 0, -40)), (1.18, (-10, 0, -90)), (1.3, (0, 0, -20)), (1.5, (0, 0, 0))])
    c.shake('tower', (1.6, 0, 1.8), freq=13, start=.90, end=1.45)
    c.shake('head', (2, 0, 2), freq=12, start=.90, end=1.4)
    ground(c)
    feet(c, {'r1': step(.18, .60, to=(6, 15, 6), lift=2, ease='out_quad') + [(.78, (6, 17, 7), 'linear'), (.90, (0, 0, -10), 'in_quart'), (1.18, (0, 0, -10))] + [(1.32, (0, 7, -5)), (1.48, (0, 0, 0), 'in_quad')],
             'l1': [(.62, (0, 0, 0)), (.76, (0, 7, -3)), (.92, (0, 0, -9), 'in_quad'), (1.1, (0, 0, -9)), (1.25, (0, 6, -4)), (1.4, (0, 0, 0), 'in_quad')]})


# ------------------------------------------------------------------------------------------------ attack_2: spins the tower, hit 1.20
def attack_2(m):
    c = m.clip('attack_2', 2.3)
    c.mark('hit', 1.20)
    c.pos('body', [(.5, (0, -9, 2), 'out_cubic'), (.74, (0, -10, 2), 'linear'), (1.02, (0, 7, 0), 'in_out_sine'), (1.20, (0, -13, 0), 'in_quart'), (1.34, (0, -9, 0), 'out_quad'), (1.75, (0, -7, 0)), (2.3, (0, 0, 0), 'in_out_sine')])
    c.rot('body', [(.5, (-3, -14, -2), 'out_cubic'), (.74, (-3, -16, -2), 'linear'), (1.20, (0, 12, 2), 'in_out_sine'), (1.7, (0, 5, 0)), (2.3, (0, 0, 0))])

    # one turn against the spring, then three turns, the last one runs out slowly
    def spin(t):
        a = np.interp(t, [0, .5, .74], [0, -58, -66])
        a = np.where(t < .5, -58 * (1 - (1 - np.clip(t / .5, 0, 1)) ** 3), np.where(t < .74, -58 - 8 * (t - .5) / .24, 0))
        x = np.clip((t - .74) / (2.02 - .74), 0, 1)
        y = np.where(x < .36, 1.15 * (x / .36) ** 2 * .36, 0)                                 # speeds up until just before the hit
        k = np.clip((x - .36) / .64, 0, 1)
        y = np.where(x >= .36, 1.15 * .36 + (1 - 1.15 * .36) * (1 - (1 - k) ** 2.6), y)
        b = -66 + (1080 + 66) * y
        o = np.where(t < .74, a, b)
        o = o + np.where(t > 2.02, 7 * np.sin(np.clip((t - 2.02) / .28, 0, 1) * np.pi) * (1 - np.clip((t - 2.02) / .28, 0, 1)), 0)
        z = np.zeros((len(t), 3))
        z[:, 1] = o - 1080 * (t >= 2.02 - 1e-6)                                               # same picture, so that leaving the clip never unwinds it
        return z
    c.add('tower', spin)
    c.rot('tower', [(.5, (-3, 0, -3)), (.9, (-7, 0, -5)), (1.20, (-4, 0, -3)), (1.6, (-5, 0, -4)), (2.019, (2, 0, 2)), (2.02, (2, 0, 2), 'hold'), (2.3, (0, 0, 0))])     # the hold makes the jump one instant long
    c.pos('tower', [(.5, (0, -1.5, 0)), (.95, (0, 3, 0)), (1.20, (0, -1, 0), 'in_quad'), (1.5, (0, 1.5, 0)), (2.1, (0, 0, 0))])
    c.rot('bell', [(.6, (10, 0, 8)), (.95, (34, 0, 10)), (1.20, (52, 0, 6), 'in_quad'), (1.45, (-40, 0, 4)), (1.7, (34, 0, -4)), (1.95, (-22, 0, 2)), (2.15, (10, 0, 0)), (2.3, (0, 0, 0))])
    c.rot('clapper', [(.9, (-20, 0, 0)), (1.18, (30, 0, 0)), (1.42, (-30, 0, 0)), (1.68, (26, 0, 0)), (1.95, (-14, 0, 0)), (2.3, (0, 0, 0))])
    # everything else ducks
    c.rot('head', [(.5, (-10, 14, 3), 'out_cubic'), (.74, (-11, 16, 3), 'linear'), (1.20, (-16, -12, -3), 'in_out_sine'), (1.36, (6, -8, 0), 'out_quad'), (1.8, (-3, 0, 0)), (2.3, (0, 0, 0))])
    c.follow('mitre', 'head', lag=.08, amount=-.4)
    both(c, 'stalk_%s', [(.5, (-26, 0, -10), 'out_cubic'), (1.20, (-34, 0, -14)), (1.42, (10, 0, 6)), (1.8, (-4, 0, 0)), (2.3, (0, 0, 0))])
    both(c, 'jaw_%s1', [(.5, (0, 0, 8)), (1.20, (12, 0, -18), 'in_quad'), (1.7, (4, 0, -6)), (2.3, (0, 0, 0))])
    c.rot('arm_r', [(.5, (-6, 24, -6), 'out_cubic'), (.8, (-8, 28, -6)), (1.20, (4, -16, 4), 'in_quad'), (1.7, (0, -8, 2)), (2.3, (0, 0, 0))])
    c.rot('claw_r', [(.5, (10, 14, 0)), (1.20, (6, -10, 0)), (2.3, (0, 0, 0))])
    c.rot('arm_l', [(.5, (-4, -10, 4), 'out_cubic'), (.8, (-5, -12, 4)), (1.20, (4, 24, -8), 'in_quad'), (1.7, (0, 10, -3)), (2.3, (0, 0, 0))])
    c.rot('lamp', [(.5, (0, 0, 10)), (1.20, (6, 0, 24), 'in_quad'), (1.6, (0, 0, 14)), (2.0, (0, 0, -4)), (2.3, (0, 0, 0))])
    c.rot('stork', [(.8, (10, 0, 0)), (1.2, (-14, 0, 12)), (1.8, (-10, 0, 8)), (2.3, (0, 0, 0))])
    c.pos('stork', [(.9, (0, 0, 0)), (1.2, (0, 9, 0), 'out_quad'), (1.75, (0, 11, 0)), (2.05, (0, 0, 0), 'in_quad'), (2.3, (0, 0, 0))])
    for s, k in (('l', 1), ('r', -1)):                                                      # hangs above its nest while the nest spins
        c.rot('wing_%s' % s, [(.8, (0, 0, -20 * k)), (1.0, (0, 0, -95 * k)), (1.9, (0, 0, -80 * k)), (2.15, (0, 0, -30 * k)), (2.3, (0, 0, 0))])
        c.sway('wing_%s' % s, 'z', 34 * k, .2, start=.9, end=2.05)
    c.shake('head', (2.5, 0, 2), freq=12, start=1.2, end=1.8)
    out = {}
    for s, x in (('l', -1), ('r', 1)):
        for i, t in ((1, .0), (2, .04), (3, .08)):
            o = (8 * x, 0, {1: -4, 2: 0, 3: 4}[i])
            q = step(.10 + t, .34 + t, to=o, lift=9)
            q += [(.86 + t, o)] + step(.88 + t, 1.2, o, o, lift=10, ease='in_quart')[1:] + [(1.78 + t, o)] + step(1.80 + t, 2.08 + t, o, (0, 0, 0), lift=8)[1:]
            out[s + str(i)] = q
    ground(c)
    feet(c, out)


# ------------------------------------------------------------------------------------------------ throw: tears a piece out of its own tower and hurls it, fire 1.20
def throw(m):
    c = m.clip('throw', 1.9)
    c.mark('grab', .46)
    c.mark('fire', 1.20)
    c.rot('body', [(.40, (-7, 9, 3), 'out_cubic'), (.52, (-8, 10, 3)), (.92, (9, -20, -5), 'in_out_cubic'), (1.06, (10, -22, -6), 'linear'), (1.20, (-7, 12, 4), 'in_cubic'), (1.34, (-9, 15, 5), 'out_quad'), (1.9, (0, 0, 0), 'in_out_sine')])
    c.pos('body', [(.40, (0, -9, -4), 'out_cubic'), (.52, (0, -10, -4)), (.92, (0, 2, 8), 'in_out_cubic'), (1.06, (0, 2.4, 9), 'linear'), (1.20, (0, -3, -9), 'in_cubic'), (1.34, (0, -4, -11), 'out_quad'), (1.9, (0, 0, 0), 'in_out_sine')])
    # dig, haul back over the shoulder, hurl
    c.rot('arm_r', [(.18, (14, -6, 8)), (.42, (-14, 10, -14), 'in_quad'), (.54, (-13, 10, -13)), (.92, (40, -44, 26), 'in_out_cubic'), (1.06, (43, -48, 28), 'linear'), (1.20, (30, 4, 12), 'in_cubic'), (1.36, (2, 16, -2), 'out_quad'), (1.9, (0, 0, 0), 'in_out_sine')])
    c.rot('fore_r', [(.18, (14, 0, 0)), (.42, (-14, 0, 0), 'in_quad'), (.54, (-10, 0, 0)), (.92, (44, -12, 0), 'in_out_cubic'), (1.06, (48, -14, 0), 'linear'), (1.20, (6, 6, 0), 'in_cubic'), (1.36, (-10, 10, 0), 'out_quad'), (1.9, (0, 0, 0), 'in_out_sine')])
    c.rot('claw_r', [(.18, (16, 0, 0)), (.42, (-6, 0, 0), 'in_quad'), (.54, (4, 0, 0)), (.92, (40, -8, 0), 'in_out_cubic'), (1.06, (46, -8, 0), 'linear'), (1.20, (10, 0, 0), 'in_cubic'), (1.36, (-14, 4, 0), 'out_quad'), (1.9, (0, 0, 0), 'in_out_sine')])
    c.rot('pinch_r', [(.18, (24, 0, 0)), (.42, (26, 0, 0)), (.50, (4, 0, 0), 'in_quad'), (1.14, (2, 0, 0)), (1.20, (30, 0, 0), 'out_quad'), (1.5, (18, 0, 0)), (1.9, (0, 0, 0))])
    c.scale('rubble', [(0, .001, 'hold'), (.43, .001, 'hold'), (.47, .8, 'out_quad'), (.54, 1.0), (1.18, 1.0, 'linear'), (1.20, .001, 'hold'), (1.9, .001, 'hold')])
    c.rot('tower', [(.46, (3, 3, -2)), (1.0, (-7, -7, 5)), (1.08, (-7, -7, 5), 'linear'), (1.30, (7, 9, -5), 'in_out_quad'), (1.52, (-3, -3, 2)), (1.72, (1, 1, 0)), (1.9, (0, 0, 0))])
    c.rot('bell', [(.5, (8, 0, -4)), (1.0, (-16, 0, 8)), (1.32, (28, 0, -10), 'in_quad'), (1.55, (-16, 0, 6)), (1.75, (7, 0, -2)), (1.9, (0, 0, 0))])
    c.rot('head', [(.40, (-10, -14, -4), 'out_cubic'), (.55, (-10, -14, -4)), (.95, (6, 14, 4), 'in_out_cubic'), (1.08, (6, 15, 4), 'linear'), (1.24, (4, -14, -3), 'in_out_quad'), (1.9, (0, 0, 0))])
    c.follow('mitre', 'head', lag=.09, amount=-.5)
    both(c, 'stalk_%s', [(.40, (-12, 0, 6)), (.95, (12, 0, -8)), (1.22, (-14, 0, 8), 'in_quad'), (1.45, (6, 0, -2)), (1.9, (0, 0, 0))])
    both(c, 'brow_%s', [(.9, (4, 0, -12)), (1.3, (4, 0, -12)), (1.9, (0, 0, 0))])
    both(c, 'jaw_%s1', [(.9, (8, 0, -14)), (1.22, (0, 0, 8), 'in_quad'), (1.9, (0, 0, 0))])
    c.rot('arm_l', [(.4, (6, -6, -4)), (.95, (-4, 16, 8)), (1.24, (8, -12, -8), 'in_out_quad'), (1.9, (0, 0, 0))])
    c.rot('lamp', [(.95, (0, 0, 12)), (1.26, (8, 0, -12), 'in_out_quad'), (1.55, (-3, 0, 3)), (1.9, (0, 0, 0))])
    both(c, 'wing_%s', [(.9, (0, 0, -10)), (1.26, (-10, 0, -80), 'out_quad'), (1.45, (0, 0, -20)), (1.6, (0, 0, -36)), (1.9, (0, 0, 0))])
    ground(c, claw=[(0, (.3, 0, 0)), (.34, (.3, 0, 0)), (.44, (-11, 0, 0)), (.56, (-9, 0, 0)), (.68, (.3, 0, 0)), (1.9, (.3, 0, 0))])
    feet(c, {'r1': [(.62, (0, 0, 0)), (.92, (5, 10, 5)), (1.06, (5, 11, 5), 'linear'), (1.20, (-2, 0, -12), 'in_quad'), (1.5, (-2, 0, -12)), (1.68, (0, 8, -5)), (1.86, (0, 0, 0), 'in_quad')]})


# ------------------------------------------------------------------------------------------------ attack_3: bucks, the stones fly straight off the tower
def attack_3(m):
    c = m.clip('attack_3', 1.3)
    c.mark('fire', .12)
    c.pos('body', [(.09, (0, -9, 4), 'out_quad'), (.22, (0, 8, -5), 'in_out_quad'), (.40, (0, -8, -2), 'in_quad'), (.55, (0, -3, 0)), (.75, (0, -5, 0)), (1.3, (0, 0, 0), 'in_out_sine')])
    c.rot('body', [(.09, (6, 0, 0), 'out_quad'), (.22, (-13, 0, 0), 'in_out_quad'), (.40, (-3, 0, 1), 'in_quad'), (.58, (2, 0, 0)), (1.3, (0, 0, 0), 'in_out_sine')])
    c.rot('tower', [(.09, (9, 0, 0), 'out_quad'), (.24, (-20, 0, -5), 'in_out_quad'), (.46, (10, 0, 5)), (.68, (-6, 0, -3)), (.90, (3, 0, 1)), (1.1, (-1, 0, 0)), (1.3, (0, 0, 0))])
    c.rot('bell', [(.12, (-10, 0, 0)), (.30, (40, 0, 8), 'in_out_quad'), (.55, (-36, 0, -6)), (.80, (24, 0, 3)), (1.05, (-12, 0, 0)), (1.3, (0, 0, 0))])
    c.rot('head', [(.09, (-8, 0, 0)), (.24, (14, 0, 0)), (.42, (-12, 0, 0), 'in_quad'), (.62, (4, 0, 0)), (1.3, (0, 0, 0))])
    c.follow('mitre', 'head', lag=.06, amount=-.5)
    both(c, 'stalk_%s', [(.24, (-22, 0, 8)), (.44, (16, 0, -8)), (.66, (-6, 0, 2)), (1.3, (0, 0, 0))])
    both(c, 'jaw_%s1', [(.24, (12, 0, -20)), (.5, (0, 0, 6)), (1.3, (0, 0, 0))])
    c.rot('arm_r', [(.09, (-6, 0, -4)), (.24, (20, -6, 8), 'in_out_quad'), (.42, (-8, 4, -4), 'in_quad'), (1.3, (0, 0, 0))])
    c.rot('claw_r', [(.24, (16, 0, 0)), (.42, (-4, 0, 0), 'in_quad'), (1.3, (0, 0, 0))])
    c.rot('arm_l', [(.24, (12, 4, -6), 'in_out_quad'), (.42, (-5, -3, 4), 'in_quad'), (1.3, (0, 0, 0))])
    c.pos('stork', [(.12, (0, 0, 0)), (.40, (0, 13, 0), 'out_quad'), (.80, (0, 0, 0), 'in_quad'), (1.3, (0, 0, 0))])
    both(c, 'wing_%s', [(.14, (0, 0, -10)), (.26, (0, 0, -110)), (.38, (0, 0, -30)), (.5, (0, 0, -100)), (.64, (0, 0, -36)), (.8, (0, 0, -70)), (1.05, (0, 0, 0)), (1.3, (0, 0, 0))])
    c.shake('tower', (0, 0, 2.2), freq=12, start=.4, end=1.1)
    hop = lambda d: [(.10 + d, (0, 0, 0)), (.24 + d, (0, 9, 0), 'out_quad'), (.40 + d / 2, (0, 0, 0), 'in_quad'), (1.3, (0, 0, 0))]
    ground(c)
    feet(c, {'l3': hop(0), 'r3': hop(.02), 'l2': hop(.03), 'r2': hop(.01)})


# ------------------------------------------------------------------------------------------------ roar
def roar(m):
    c = m.clip('roar', 2.4)
    c.mark('roar', .62)
    c.rot('body', [(.34, (-9, 0, 0), 'out_cubic'), (.44, (-9.5, 0, 0)), (.72, (19, 0, 0), 'out_back'), (1.55, (17, 0, 0)), (1.86, (-5, 0, 0), 'in_quad'), (2.05, (1.5, 0, 0)), (2.4, (0, 0, 0))])
    c.pos('body', [(.34, (0, -11, -3), 'out_cubic'), (.44, (0, -11.4, -3)), (.72, (0, 6, 5), 'out_back'), (1.55, (0, 4, 5)), (1.86, (0, -7, -2), 'in_quad'), (2.05, (0, -2, 0)), (2.4, (0, 0, 0))])
    c.rot('head', [(.34, (-14, 0, 0), 'out_cubic'), (.74, (17, 0, 0), 'out_back'), (1.55, (14, 0, 0)), (1.88, (-8, 0, 0), 'in_quad'), (2.4, (0, 0, 0))])
    c.follow('mitre', 'head', lag=.1, amount=-.6)
    c.shake('head', (0, 5, 4), freq=9, start=.62, end=1.6, decay=2.0)
    both(c, 'stalk_%s', [(.34, (-20, 0, -10)), (.72, (14, 0, 22), 'out_back'), (1.55, (10, 0, 18)), (1.88, (-16, 0, -4), 'in_quad'), (2.4, (0, 0, 0))])
    for s in 'lr':
        c.scale('lid_' + s, [(.34, (1, 9 / D[s], 1), 'out_quad'), (.66, (1, .25, 1), 'out_quad'), (1.6, (1, .25, 1)), (2.0, (1, 1, 1)), (2.4, (1, 1, 1))])
    both(c, 'brow_%s', [(.34, (0, 0, -8)), (.68, (-14, 0, -20), 'out_quad'), (1.6, (-12, 0, -18)), (2.4, (0, 0, 0))])
    both(c, 'jaw_%s1', [(.34, (-6, 0, 12)), (.68, (26, 0, -46), 'out_back'), (1.55, (22, 0, -40)), (1.9, (0, 0, 6), 'in_quad'), (2.4, (0, 0, 0))])
    both(c, 'jaw_%s2', [(.34, (0, 0, 14)), (.70, (10, 0, -34), 'out_back'), (1.55, (8, 0, -30)), (1.9, (0, 0, 10), 'in_quad'), (2.4, (0, 0, 0))])
    for s in 'lr':
        c.sway('jaw_%s2' % s, 'z', 9, .16, start=.62, end=1.6)
    for i in range(5):
        c.rot('beard%d' % (i + 1), [(.34, (-10, 0, 0)), (.74, (34, 0, 0), 'out_back'), (1.5, (26, 0, 0)), (1.95, (-8, 0, 0)), (2.4, (0, 0, 0))])
        c.sway('beard%d' % (i + 1), 'x', 7, .22, phase=.17 * i, start=.62, end=1.6)
    # both arms wide open, the lamp high
    c.rot('arm_r', [(.34, (-10, 14, -8), 'out_cubic'), (.74, (18, -58, 30), 'out_back'), (1.55, (15, -52, 27)), (1.9, (-4, 2, -3), 'in_quad'), (2.4, (0, 0, 0))])
    c.rot('fore_r', [(.34, (-8, 0, 0)), (.76, (24, -10, 0), 'out_back'), (1.55, (21, -9, 0)), (1.9, (-4, 0, 0), 'in_quad'), (2.4, (0, 0, 0))])
    c.rot('claw_r', [(.34, (-6, 0, 0)), (.78, (22, 20, 0), 'out_back'), (1.55, (19, 18, 0)), (1.92, (-4, 0, 0), 'in_quad'), (2.4, (0, 0, 0))])
    c.rot('pinch_r', [(.34, (-20, 0, 0)), (.72, (32, 0, 0), 'out_back'), (1.0, (-16, 0, 0), 'in_quad'), (1.14, (26, 0, 0), 'out_quad'), (1.4, (-18, 0, 0), 'in_quad'), (1.6, (14, 0, 0)), (2.4, (0, 0, 0))])
    c.rot('arm_l', [(.34, (-8, -8, 6), 'out_cubic'), (.74, (24, 40, -26), 'out_back'), (1.55, (21, 36, -23)), (1.9, (-4, 0, 3), 'in_quad'), (2.4, (0, 0, 0))])
    c.rot('claw_l', [(.76, (-22, 0, 12)), (1.55, (-20, 0, 10)), (1.9, (4, 0, 0), 'in_quad'), (2.4, (0, 0, 0))])
    c.rot('lamp', [(.34, (6, 0, -4)), (.78, (-8, 0, 16), 'out_back'), (1.55, (-6, 0, 12)), (1.9, (4, 0, -3), 'in_quad'), (2.15, (0, 0, 1)), (2.4, (0, 0, 0))])
    c.shake('lamp', (0, 0, 5), freq=6, start=.7, end=1.6, decay=2)
    c.rot('tower', [(.40, (4, 0, 0)), (.84, (-13, 0, 3)), (1.1, (-9, 0, -2)), (1.55, (-10, 0, 1)), (1.96, (7, 0, 0), 'in_out_quad'), (2.18, (-2, 0, 0)), (2.4, (0, 0, 0))])
    c.shake('tower', (1.4, 0, 1.6), freq=10, start=.62, end=1.7, decay=1.6)
    c.rot('bell', [(.44, (12, 0, 0)), (.80, (-46, 0, 0), 'in_out_quad'), (1.12, (44, 0, 0)), (1.44, (-38, 0, 0)), (1.76, (28, 0, 0)), (2.06, (-14, 0, 0)), (2.4, (0, 0, 0))])
    c.rot('clapper', [(.7, (24, 0, 0)), (1.02, (-30, 0, 0)), (1.34, (28, 0, 0)), (1.66, (-20, 0, 0)), (2.4, (0, 0, 0))])
    both(c, 'wing_%s', [(.5, (0, 0, -10)), (.72, (-10, 0, -110), 'out_quad'), (.86, (0, 0, -40)), (1.0, (0, 0, -105)), (1.16, (0, 0, -40)), (1.3, (0, 0, -95)), (1.7, (0, 0, -10)), (2.4, (0, 0, 0))])
    c.rot('stork_neck', [(.7, (24, 0, 0)), (1.5, (18, 0, 0)), (2.4, (0, 0, 0))])
    up = lambda x, d: [(.40 + d, (0, 0, 0)), (.76 + d, (6 * x, 30, -12), 'out_back'), (1.5 + d, (6 * x, 26, -10)), (1.86, (0, 0, -3), 'in_quart'), (2.1, (0, 0, -3)), (2.22, (0, 4, -1)), (2.34, (0, 0, 0), 'in_quad')]
    wave = lambda x, d: [(e[0], e[1], e[2] if len(e) > 2 else 'smooth') for e in up(x, d)]
    ground(c)
    feet(c, {'l1': wave(-1, 0), 'r1': wave(1, .06)}, {'l1': [(.5, (0, 0, 0)), (.8, (18, 0, -26)), (1.5, (14, 0, -20)), (1.86, (0, 0, 0))], 'r1': [(.5, (0, 0, 0)), (.86, (18, 0, 26)), (1.5, (14, 0, 20)), (1.86, (0, 0, 0))]})


# ------------------------------------------------------------------------------------------------ hit: only what sits on the body, so it may run on
def hit(m):
    c = m.clip('hit', .5)
    c.rot('head', [(.06, (-9, 6, 5), 'out_quad'), (.18, (6, -3, -3)), (.32, (-2, 1, 1)), (.5, (0, 0, 0))])
    c.pos('head', [(.06, (0, -1, 5), 'out_quad'), (.2, (0, 0, -1)), (.5, (0, 0, 0))])
    c.follow('mitre', 'head', lag=.05, amount=-.8)
    both(c, 'stalk_%s', [(.07, (-20, 0, -12), 'out_quad'), (.22, (6, 0, 3)), (.5, (0, 0, 0))])
    blink(c, .0, dur=.34, hold=.06)
    both(c, 'jaw_%s1', [(.08, (8, 0, -14), 'out_quad'), (.25, (0, 0, 4)), (.5, (0, 0, 0))])
    c.rot('tower', [(.08, (6, 0, 3), 'out_quad'), (.22, (-3.4, 0, -1.6)), (.36, (1.4, 0, .6)), (.5, (0, 0, 0))])
    c.rot('bell', [(.12, (-18, 0, -8)), (.30, (12, 0, 4)), (.5, (0, 0, 0))])
    c.rot('arm_r', [(.08, (8, -4, 4), 'out_quad'), (.5, (0, 0, 0))])
    c.rot('arm_l', [(.08, (6, 4, -4), 'out_quad'), (.5, (0, 0, 0))])
    both(c, 'wing_%s', [(.1, (0, 0, -50), 'out_quad'), (.24, (0, 0, -14)), (.34, (0, 0, -30)), (.5, (0, 0, 0))])


# ------------------------------------------------------------------------------------------------ stun: dizzy, the tower circles like a top that runs out
def stun(m):
    c = m.clip('stun', 2.0, loop=True)
    c.sway('body', 'y', 1.2, 1.0, bias=-9, channel='pos')
    c.sway('body', 'z', 3.5, 2.0), c.sway('body', 'x', 3.5, 2.0, phase=.25, bias=-3)
    c.sway('tower', 'z', 6, 2.0, phase=.12), c.sway('tower', 'x', 6, 2.0, phase=.37)
    c.sway('bell', 'z', 24, 1.0, phase=.2), c.sway('bell', 'x', 14, 1.0, phase=.45)
    c.sway('head', 'z', 7, 2.0, phase=.1), c.sway('head', 'x', 5, 2.0, phase=.35, bias=-12)
    c.sway('mitre', 'z', 7, 2.0, phase=.3)
    for s, k in (('l', 1), ('r', -1)):
        c.sway('stalk_' + s, 'x', 16, 1.0, phase=.0 if s == 'l' else .5), c.sway('stalk_' + s, 'z', 14, 1.0, phase=.25 if s == 'l' else .75, bias=8 * k)
        c.scale('lid_' + s, {0: (1, 6.5 / D[s], 1), 1.0: (1, 7.8 / D[s], 1)})
        c.sway('jaw_%s1' % s, 'z', 5 * k, 1.0, bias=-10 * k)
    c.sway('arm_r', 'x', 3, 1.0, bias=-12), c.sway('claw_r', 'x', 4, 1.0, phase=.2, bias=6), c.rot('pinch_r', {0: (-14, 0, 0)})
    c.sway('arm_l', 'x', 3, 2.0, bias=-4), c.sway('lamp', 'z', 7, 2.0, phase=.2, bias=6)
    ground(c)
    feet(c)


# ------------------------------------------------------------------------------------------------ spawn: a ruined tower and a street lamp stand in the rubble. Then they get up.
def spawn(m):
    c = m.clip('spawn', 2.1)
    c.mark('rumble', .0)
    c.mark('step', .62), c.mark('step', .80), c.mark('step', .98), c.mark('roar', 1.42)
    c.pos('body', [(0, (0, -52, 0)), (.42, (0, -51, 0)), (.60, (0, -54, 0)), (1.30, (0, 7, 0), 'in_out_cubic'), (1.52, (0, -5, 0)), (1.74, (0, 1.5, 0)), (2.1, (0, 0, 0))])
    c.rot('body', [(0, (-7, 0, -5)), (.60, (-7, 0, -5)), (.95, (3, 5, 6), 'in_out_sine'), (1.30, (8, -3, -2)), (1.55, (-4, 0, 1)), (1.8, (1, 0, 0)), (2.1, (0, 0, 0))])
    c.shake('body', (1.4, 0, 1.6), freq=11, start=.0, end=.6, decay=.2)
    c.rot('tower', [(0, (0, 0, 0)), (.65, (0, 0, 0)), (1.0, (3, 0, -9)), (1.34, (-8, 0, 7)), (1.60, (6, 0, -4)), (1.84, (-2, 0, 2)), (2.1, (0, 0, 0))])
    c.rot('bell', [(0, (0, 0, 0)), (.5, (0, 0, 8)), (.9, (10, 0, -28)), (1.25, (-30, 0, 26)), (1.55, (30, 0, -18)), (1.85, (-12, 0, 8)), (2.1, (0, 0, 0))])
    c.pos('head', [(0, (0, -30, 14)), (1.02, (0, -30, 14)), (1.38, (0, 3, -2), 'out_back'), (1.6, (0, 0, 0)), (2.1, (0, 0, 0))])
    c.rot('head', [(0, (-20, 0, 0)), (1.02, (-20, 0, 0)), (1.42, (14, 0, 0), 'out_back'), (1.75, (-3, 0, 0)), (2.1, (0, 0, 0))])
    c.follow('mitre', 'head', lag=.09, amount=-.5)
    for s, t in (('l', 1.26), ('r', 1.38)):                                                      # eyes pop up one after the other
        k = 1 if s == 'l' else -1
        c.scale('stalk_' + s, [(0, .25), (t, .25), (t + .16, 1.12, 'out_quad'), (t + .3, 1.0), (2.1, 1.0)])
        c.rot('stalk_' + s, [(0, (-30, 0, -20 * k)), (t, (-30, 0, -20 * k)), (t + .2, (8, 0, 8 * k), 'out_back'), (2.1, (0, 0, 0))])
        blink(c, t + .28, dur=.2)
        both(c, 'jaw_%s1', [(0, (0, 0, 20)), (1.2, (0, 0, 20)), (1.46, (20, 0, -34), 'out_back'), (1.75, (0, 0, 6)), (2.1, (0, 0, 0))])
        c.scale('antenna_%s1' % s, [(0, .05), (1.2, .05), (1.5, 1, 'out_back'), (2.1, 1)])
    # the crusher breaks out sideways, the lamp keeps standing upright all the time
    c.rot('arm_r', [(0, (-20, 0, -30)), (.56, (-20, 0, -30)), (.98, (44, -26, 30), 'out_cubic'), (1.34, (30, -10, 16)), (1.55, (-6, 4, -5), 'in_quad'), (1.8, (2, 0, 1)), (2.1, (0, 0, 0))])
    c.rot('fore_r', [(0, (-20, 0, 0)), (.56, (-20, 0, 0)), (1.0, (46, 0, 0), 'out_cubic'), (1.34, (30, 0, 0)), (1.56, (-6, 0, 0), 'in_quad'), (2.1, (0, 0, 0))])
    c.rot('claw_r', [(.56, (0, 0, 0)), (1.02, (36, 0, 0), 'out_cubic'), (1.56, (-5, 0, 0), 'in_quad'), (2.1, (0, 0, 0))])
    c.rot('pinch_r', [(.7, (0, 0, 0)), (1.02, (24, 0, 0)), (1.34, (30, 0, 0)), (1.46, (-20, 0, 0), 'in_quad'), (1.7, (4, 0, 0)), (2.1, (0, 0, 0))])
    c.rot('lamp', [(0, (4, 0, 0)), (.6, (4, 0, 0)), (.95, (-3, 0, -6)), (1.3, (-8, 0, 6)), (1.58, (4, 0, -3)), (1.8, (0, 0, 0)), (2.1, (0, 0, 0))])
    c.pos('claw_l', [(.9, (0, 0, 0)), (1.3, (0, 9, 0)), (1.56, (0, -2, 0), 'in_quad'), (1.75, (0, 0, 0)), (2.1, (0, 0, 0))])
    c.scale('light', [(0, .01), (1.02, .01), (1.06, 1.0, 'hold'), (1.12, .3, 'hold'), (1.17, 1.0, 'hold'), (1.24, .5, 'hold'), (1.3, 1.0, 'hold'), (2.1, 1.0)])
    both(c, 'wing_%s', [(.0, (0, 0, 0)), (.6, (0, 0, -16)), (.8, (0, 0, -100)), (.95, (0, 0, -30)), (1.1, (0, 0, -100)), (1.25, (0, 0, -30)), (1.4, (0, 0, -80)), (1.7, (0, 0, 0)), (2.1, (0, 0, 0))])
    path, tilt = {}, {}
    for s, t in (('l2', .46), ('r2', .56), ('l3', .64), ('r1', .72), ('r3', .82), ('l1', .90)):
        x = -1 if s[0] == 'l' else 1
        z = {'1': 26, '2': 0, '3': -22}[s[1]]
        path[s] = [(0, (15 * x, -74, z * .1)), (t - .1, (15 * x, -74, z * .1)), (t + .10, (2 * x, 30, z * .3), 'in_out_quad'), (t + .26, (0, 0, 0), 'in_quart'), (2.1, (0, 0, 0))]
        tilt[s] = [(0, (0, 0, 0)), (t + .08, (0, 0, 24 * x)), (t + .26, (0, 0, 0), 'in_quad'), (2.1, (0, 0, 0))]
    ground(c, start=1.4)
    feet(c, path, tilt)


# ------------------------------------------------------------------------------------------------ death: kneels, rings one last time, the lamp goes out, the stork leaves
def death(m):
    c = m.clip('death', 4.0)
    c.mark('knee', .62), c.mark('knee', .98), c.mark('drop', 1.12), c.mark('toll', 1.90), c.mark('toll', 2.60), c.mark('light_out', 2.62), c.mark('end', 3.4)
    c.pos('body', [(.14, (0, 5, 5), 'out_quad'), (.30, (0, 3, 4)), (.62, (0, -12, -4), 'in_quad'), (.72, (0, -10, -4)), (1.0, (0, -17, -5), 'in_quad'), (1.12, (0, -14, -5)), (1.3, (0, -15.5, -5)), (2.9, (0, -15.5, -5)), (3.3, (0, -18, -5), 'in_out_sine'), (4.0, (0, -18, -5))])
    c.rot('body', [(.14, (10, 0, -3), 'out_quad'), (.34, (6, 0, -5)), (.62, (-9, 0, 4), 'in_quad'), (.72, (-7, 0, 3)), (1.0, (-9.5, 0, -3), 'in_quad'), (1.14, (-7.5, 0, -2)), (1.6, (-8, 0, -2.4)), (2.9, (-8, 0, -2.6)), (3.3, (-9.5, 0, -3.4), 'in_out_sine'), (4.0, (-9.5, 0, -3.4))])
    c.rot('tower', [(.2, (-6, 0, 0)), (.42, (3, 0, 5)), (.74, (9, 0, -9)), (1.12, (7, 0, 9)), (1.45, (3, 0, 2)), (2.0, (5, 0, 5)), (2.8, (4.5, 0, 7)), (3.3, (9, 0, 14), 'in_quad'), (3.42, (8, 0, 12.6)), (3.56, (8.6, 0, 13.6)), (4.0, (8.6, 0, 13.6))])
    # the bell: thrown about by the fall, then two slow tolls, then still
    c.rot('bell', [(.3, (-14, 0, 6)), (.74, (24, 0, -14)), (1.1, (-20, 0, 12)), (1.5, (30, 0, 0)), (1.9, (-50, 0, 0)), (2.26, (46, 0, 0)), (2.6, (-38, 0, 0)), (2.95, (24, 0, 0)), (3.25, (-12, 0, 0)), (3.55, (5, 0, 0)), (3.8, (0, 0, 0)), (4.0, (0, 0, 0))])
    c.rot('clapper', [(1.4, (-10, 0, 0)), (1.84, (34, 0, 0), 'in_quad'), (2.2, (-34, 0, 0)), (2.56, (28, 0, 0)), (2.95, (-14, 0, 0)), (3.4, (4, 0, 0)), (4.0, (0, 0, 0))])
    c.rot('head', [(.14, (14, 6, 0), 'out_quad'), (.62, (-6, 0, 6)), (1.0, (-10, 0, -4), 'in_quad'), (1.16, (-4, 0, -2)), (1.6, (-4, 0, 0)), (2.05, (13, -8, 5), 'in_out_sine'), (2.55, (13, -8, 5)), (3.2, (-4, 0, -3), 'in_out_sine'), (3.36, (-2, 0, -3)), (4.0, (-2, 0, -3))])
    c.pos('head', [(1.0, (0, 0, 0)), (2.6, (0, 0, 0)), (3.2, (0, -2, 0)), (4.0, (0, -2, 0))])
    c.follow('mitre', 'head', lag=.1, amount=-.5)
    c.rot('mitre', [(2.9, (0, 0, 0)), (3.36, (-7, 0, 9), 'in_quad'), (3.5, (-6, 0, 7)), (4.0, (-6, 0, 7))])                 # the mitre slips over one eye
    both(c, 'stalk_%s', [(.14, (14, 0, 12)), (.62, (-16, 0, -4)), (1.05, (-20, 0, 2)), (1.6, (-10, 0, 0)), (2.05, (14, 0, 4)), (2.55, (12, 0, 4)), (3.25, (-26, 0, 6), 'in_out_sine'), (4.0, (-26, 0, 6))])
    for s in 'lr':                                                                              # looks up to the bell once more, then the lids fall
        f = 11.4 / D[s]
        c.scale('lid_' + s, [(.12, (1, .4, 1), 'out_quad'), (.6, (1, f, 1), 'in_quad'), (.8, (1, f * .7, 1)), (1.6, (1, f * .72, 1)), (2.0, (1, .8, 1)), (2.6, (1, 1.0, 1)), (3.2, (1, f, 1), 'in_out_sine'), (4.0, (1, f, 1))])
    both(c, 'brow_%s', [(1.6, (0, 0, 10)), (2.1, (-8, 0, 18)), (3.2, (6, 0, 14)), (4.0, (6, 0, 14))])
    both(c, 'jaw_%s1', [(.14, (16, 0, -26)), (.6, (0, 0, 4)), (1.05, (4, 0, -12)), (2.1, (6, 0, -10)), (3.2, (-6, 0, 2)), (4.0, (-6, 0, 2))])
    both(c, 'jaw_%s2', [(.14, (8, 0, -20)), (.6, (0, 0, 8)), (2.1, (0, 0, -6)), (3.2, (0, 0, 14)), (4.0, (0, 0, 14))])
    for s in 'lr':
        for i in (1, 2, 3, 4):
            c.rot('antenna_%s%d' % (s, i), [(.2, (8, 0, 0)), (1.1, (-4, 0, 0)), (2.1, (3, 0, 0)), (3.4, (-5 if i > 1 else -14, 0, 0), 'in_out_sine'), (4.0, (-5 if i > 1 else -14, 0, 0))])
    # the crusher drops and stays open
    c.rot('arm_r', [(.16, (24, -14, 16), 'out_quad'), (.5, (26, -16, 16)), (1.12, (-2, -34, -9), 'in_quart'), (1.22, (0, -34, -6), 'out_quad'), (1.34, (-1, -35, -9), 'in_quad'), (4.0, (-1, -36, -9))])
    c.rot('fore_r', [(.2, (28, 0, 0), 'out_quad'), (.5, (30, 0, 0)), (1.12, (6, 0, 0), 'in_quart'), (4.0, (6, 0, 0))])
    c.rot('claw_r', [(.2, (24, 0, 0)), (.5, (24, 0, 0)), (1.12, (22, 0, 6), 'in_quart'), (4.0, (22, 0, 6))])
    c.rot('pinch_r', [(.2, (20, 0, 0)), (1.12, (-18, 0, 0), 'in_quart'), (1.24, (4, 0, 0), 'out_quad'), (1.36, (-6, 0, 0)), (3.0, (-4, 0, 0)), (3.5, (-13, 0, 0)), (4.0, (-13, 0, 0))])
    # leans on the lamp as long as it can
    c.rot('arm_l', [(.16, (14, 8, -12), 'out_quad'), (.62, (10, 0, -8)), (1.0, (18, -6, -14)), (1.6, (18, -6, -14)), (2.6, (17, -6, -13)), (3.3, (13, -4, -9), 'in_out_sine'), (4.0, (13, -4, -9))])
    c.rot('claw_l', [(1.0, (-8, 0, 12)), (2.6, (-8, 0, 12)), (3.3, (-4, 0, 8)), (4.0, (-4, 0, 8))])
    c.rot('lamp', [(.3, (4, 0, 8)), (.7, (0, 0, -6)), (1.1, (2, 0, 6)), (2.6, (2, 0, 8)), (3.4, (4, 0, 26), 'in_out_cubic'), (3.52, (4, 0, 23)), (3.64, (4, 0, 26)), (4.0, (4, 0, 26))])
    c.scale('light', [(1.0, 1), (1.7, 1), (1.74, .4, 'hold'), (1.8, 1, 'hold'), (2.3, .9), (2.36, .3, 'hold'), (2.42, .85, 'hold'), (2.5, .5, 'linear'), (2.62, .01, 'in_quad'), (4.0, .01)])
    # the stork: up at the first fall, one circle, gone
    c.rot('stork', [(.6, (0, 0, 0)), (1.0, (-14, 0, 0)), (2.1, (-10, -70, 14)), (3.2, (-6, -150, 18)), (4.0, (0, -170, 0))])
    c.pos('stork', [(.62, (0, 0, 0)), (1.0, (0, 14, -4), 'out_quad'), (2.1, (34, 34, -30)), (3.2, (76, 74, 20), 'in_quad'), (4.0, (90, 100, 60))])
    c.scale('stork', [(.6, 1), (2.6, 1, 'linear'), (3.3, .01, 'in_quad'), (4.0, .01)])
    for s, k in (('l', 1), ('r', -1)):
        c.rot('wing_%s' % s, [(.55, (0, 0, 0)), (.75, (0, 0, -90 * k)), (3.3, (0, 0, -90 * k)), (4.0, (0, 0, -90 * k))])
        c.sway('wing_%s' % s, 'z', 42 * k, .3, start=.7, end=3.4)
    c.shake('tower', (2, 0, 2), freq=11, start=1.0, end=1.6)
    # front knees first, then everything slides apart
    F = lambda x, z, a, b: [(a - .22, (0, 0, 0)), (a, (x, 0, z), 'in_quad'), (b, (x * 1.15, 0, z * 1.1)), (4.0, (x * 1.15, 0, z * 1.1))]
    ground(c)
    feet(c, {'l1': [(.05, (0, 0, 0)), (.18, (0, 9, 0)), (.34, (4, 0, 8), 'in_quad')] + F(-6, 10, .66, 1.1)[1:], 'r1': F(9, 6, .98, 1.2),
             'l2': F(-9, 0, .98, 1.3), 'r2': F(8, 0, .92, 1.3), 'l3': F(-7, 5, 1.02, 1.4), 'r3': F(8, 7, .95, 1.4)})
