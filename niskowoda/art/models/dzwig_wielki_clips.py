"""Clips of dzwig_wielki. Executed by dzwig_wielki.py after the rig is complete (uses its names)."""
LIFTS = (('lift1', KP), ('lift2', (0, 155.5, 2)), ('lift3', (0, 155.5, 6)))
OPEN = (1, .22, 1)                                                                    # eyelid scale: open


def tight(c, **kw):
    for n, pt in LIFTS:
        taut(c, n, 'king', pt, **kw)


def plumb(c, *bones):
    """Chains hang straight down whatever the head does: in every frame the bone's world rotation keeps only its heading.
    The swing comes from the keys of the chain and from its springs."""
    from nk.anim import _unwrap, eulerb, rot3b
    n = max(int(round(c.length * 30)), 6)
    ts = np.linspace(0, c.length, n + 1)
    for b in bones:
        B_ = m[b]
        P = c._world(B_.parent.name, ts)[:, :3, :3]
        P = P / np.linalg.norm(P, axis=1, keepdims=True)
        R0 = B_.matrix()[:3, :3]                                                      # upright in the bind pose
        f = P @ (np.linalg.inv(B_.parent.matrix()[:3, :3]) @ R0) @ np.array([0, 0, -1.])
        yaw = np.degrees(np.arctan2(-f[:, 0], -f[:, 2]))
        W = rot3b(np.stack([0 * yaw, yaw, 0 * yaw], -1)) @ R0
        e = _unwrap(eulerb(np.linalg.inv(P) @ W)) - np.array(B_.rot)
        e -= 360 * np.round(e[0] / 360)
        c.fixed[(b, 'rot')] = (ts, e)


def spin(c, bone, fn, sym=90.0):
    """Turn around x by fn(t) degrees. In loops the angle is folded into one sector of the symmetric wheel, so the loop closes
    and a cross-fade to another clip never whirls it round."""
    ts = np.linspace(0, c.length, int(c.length * 60) + 1)
    a = np.array([fn(t) for t in ts], float)
    k = np.floor((a + sym / 2) / sym)
    for i, t in enumerate(ts):
        if i and k[i] != k[i - 1]:
            up = k[i] > k[i - 1]
            edge = (max(k[i], k[i - 1]) - .5) * sym
            f = (edge - a[i - 1]) / (a[i] - a[i - 1])
            tj = ts[i - 1] + f * (ts[i] - ts[i - 1])
            s = sym / 2 * (1 if up else -1)
            c.rot(bone, [(tj - .0004, (s, 0, 0), 'linear'), (tj + .0004, (-s, 0, 0), 'hold')])
        c.rot(bone, [(t, (a[i] - k[i] * sym, 0, 0), 'linear')])


def crab_walk(c, phase, amp):
    """phase(t) turns, amp(t) 0..1. Legs reach and pull in one after another, the body bobs twice per cycle."""
    for s, n in ((-1, 'l'), (1, 'r')):
        for i in range(3):
            c.add('crab_leg%d_%s' % (i + 1, n), lambda t, i=i, s=s: np.stack([24 * np.sin(2 * np.pi * (phase(t) + i / 3 + (.5 if s > 0 else 0))) * amp(t), 0 * t, 0 * t], -1))
    c.add('crab', lambda t: np.stack([0 * t, 1.3 * np.abs(np.sin(2 * np.pi * phase(t))) * amp(t), 1.0 * np.sin(4 * np.pi * phase(t)) * amp(t)], -1), 'pos')


def ramp_(keys):
    """piecewise smooth scalar from {t: v}"""
    T, X = np.array(list(keys)), np.array(list(keys.values()), float)

    def f(t):
        i = np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)
        x = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1)
        return X[i] + (X[i + 1] - X[i]) * x * x * (3 - 2 * x)
    return f


# ================================================================ idle 9 s
c = m.clip('idle', 9.0, loop=True)
gone(c, 'rubble', 'anchor_fallen')
speed = ramp_({0: 1, 4.6: 1, 5.4: 0, 7.4: 0, 8.2: 1, 9.0: 1})
tt = np.linspace(0, 9, 1081)
turn = np.concatenate([[0], np.cumsum((speed(tt)[1:] + speed(tt)[:-1]) / 2 * np.diff(tt))])
turn = turn / turn[-1]                                                                # 0..1 over the loop
rock = lambda t: -5 * np.sin((t - 5.3) * 5.2) * np.exp(-(t - 5.3) * 2.0) * (t > 5.3) * (t < 7.9)
spin(c, 'wheel', lambda t: -270 * np.interp(t, tt, turn) + rock(t))
crab_walk(c, lambda t: 10 * np.interp(t, tt, turn), speed)
c.rot('crab', [(0, (-7, 0, 0)), (4.6, (-7, 0, 0)), (5.3, (4, 0, 0)), (5.8, (0, 0, 0)), (7.3, (0, 0, 0)), (8.0, (-9, 0, 0)), (9, (-7, 0, 0))])
c.squash('crab', [(0, 1), (5.3, 1), (5.6, .9), (6.1, 1.03), (6.6, .97), (7.1, 1.03), (7.5, .94), (7.9, 1), (9, 1)])
c.rot('crab_claw_r', [(0, (0, 0, 0)), (5.5, (0, 0, 0)), (5.9, (-26, 0, 66), 'out_back'), (6.2, (6, 0, 62)), (6.5, (-26, 0, 66)), (6.8, (6, 0, 62)), (7.2, (0, 0, 0)), (9, (0, 0, 0))])
c.sway('crab_claw_l', 'z', 6, 1.5)
c.rot('crab_eyes', [(0, (0, 0, 0)), (2.2, (0, 0, 0)), (2.4, (0, 34, 0), 'out_quad'), (3.4, (0, 34, 0)), (3.6, (0, 0, 0)), (6.9, (0, 0, 0)), (7.1, (0, 0, 24), 'out_quad'), (7.6, (0, 0, 22)), (7.9, (0, 0, 0))])
for n in 'lr':
    c.squash('crab_eye_' + n, [(0, 1), (1.4, 1), (1.46, .4, 'linear'), (1.55, 1, 'linear'), (5.6, 1), (5.7, .4, 'linear'), (6.6, .5, 'linear'), (6.8, 1), (9, 1)])
# the guard: looks along the lane, left, right, once straight down at whoever stands there
c.sway('sway', 'x', .35, 4.5).sway('sway', 'z', .25, 9.0, phase=.2)
c.sway('boom', 'x', 1.1, 4.5, phase=.05).sway('boom2', 'x', 1.4, 4.5, phase=.14)
c.rot('boom3', [(0, (0, 0, 0)), (1.0, (0, 4, 0)), (2.6, (0, 5, 0)), (3.5, (0, -5, 0)), (5.4, (0, -5, 0)), (6.2, (-5, 3, 0)), (7.6, (-4, 3, 0)), (8.6, (0, 0, 0))])
c.rot('head', [(0, (0, 0, 0)), (.9, (1, 17, -3), 'in_out_cubic'), (2.5, (0, 19, -3)), (3.4, (2, -18, 4), 'in_out_cubic'), (5.2, (1, -20, 4)), (6.1, (-11, 5, 9), 'in_out_cubic'), (7.4, (-10, 6, 10)), (8.4, (0, 0, 0), 'in_out_cubic')])
c.rot('beak', [(0, (0, 0, 0)), (6.2, (0, 0, 0)), (6.35, (-7, 0, 0), 'out_quad'), (6.5, (0, 0, 0), 'in_quad'), (6.65, (-7, 0, 0), 'out_quad'), (6.8, (0, 0, 0), 'in_quad')])
c.rot('crest', [(0, (0, 0, 0)), (5.9, (0, 0, 0)), (6.2, (-20, 0, 0), 'out_back'), (7.4, (-16, 0, 0)), (8.4, (0, 0, 0))])
LB = [(0, OPEN), (.40, OPEN), (.48, (1, 1, 1), 'linear'), (.58, OPEN, 'linear'), (3.0, OPEN), (3.08, (1, 1, 1), 'linear'), (3.18, OPEN, 'linear'), (6.0, OPEN), (6.2, (1, .5, 1)), (7.6, (1, .5, 1)), (8.0, OPEN)]
c.scale('lid_l', LB).scale('lid_r', LB)
# the other head: slides deeper and deeper into sleep, jerks up, looks who saw it, and sleeps again
c.rot('boomb2', [(0, (0, 0, 0)), (3.6, (6, 0, 0), 'in_out_sine'), (3.8, (-5, 0, 0), 'out_quart'), (4.8, (-3, 0, 0)), (6.5, (0, 0, 0)), (9, (0, 0, 0))])
c.rot('headb', [(0, (0, 0, 0)), (1.6, (-6, 0, 1)), (2.0, (-4, 0, 1)), (3.6, (-17, 0, 4), 'in_quad'), (3.76, (22, 0, 0), 'out_quart'), (4.1, (18, 14, 0), 'out_quad'), (4.5, (18, -16, 0), 'in_out_cubic'), (4.9, (16, -16, 0)), (6.4, (0, 0, 0)), (9, (0, 0, 0))])
c.rot('beakb', [(0, (0, 0, 0)), (1.6, (-3, 0, 0)), (3.5, (-10, 0, 0)), (3.7, (0, 0, 0), 'out_quart'), (6.4, (0, 0, 0)), (7.6, (-4, 0, 0))])
LC = [(0, 1), (3.62, 1), (3.76, (1, .2, 1), 'out_quart'), (4.9, (1, .3, 1)), (5.3, (1, .7, 1)), (5.5, (1, .5, 1)), (6.3, 1), (9, 1)]
c.scale('lidb_l', LC).scale('lidb_r', LC)
c.rot('cap1', [(0, (0, 0, 0)), (3.6, (4, 0, 0)), (3.8, (-22, 0, -10), 'out_quart'), (4.3, (8, 0, 4)), (4.8, (0, 0, 0))])
c.sway('boat', 'y', 5, 9.0).sway('boat', 'x', 1.5, 4.5)
c.sway('sling', 'z', 1.6, 3.0)
c.sway('chain1', 'z', 2.0, 4.5).sway('chain1', 'x', 1.4, 3.0).sway('anchor', 'y', 12, 9.0)
c.sway('pipe', 'z', .8, 3.0)
for n in ('sa', 'sb'):
    for i in range(1, 5):
        c.sway('team_cloth_%s%d' % (n, i), 'x', 5 + 3 * i, 2.25 if n == 'sa' else 1.8, phase=.16 * i)
tight(c)
plumb(c, 'level', 'levelb')
m.clip_from('run', 'idle')

# ================================================================ attack 3.6 s. The code draws the falling anchor from 0.66 s and it lands at 1.20 s
c = m.clip('attack', 3.6)
c.rot('sway', [(0, (0, 0, 0)), (.44, (1.6, 0, 0), 'in_out_cubic'), (.54, (1.8, 0, 0)), (.68, (-3.2, 0, 0), 'in_quart'), (.92, (2.6, 0, 0), 'out_quad'), (1.25, (-1.2, 0, 0)), (1.6, (.5, 0, 0)), (1.9, (0, 0, 0)), (3.6, (0, 0, 0))])
c.rot('boom', [(0, (0, 0, 0)), (.44, (12, 0, 0), 'in_out_cubic'), (.54, (13, 0, 0)), (.67, (-15, 0, 0), 'in_quart'), (.92, (8, 0, 0), 'out_quad'), (1.2, (-4, 0, 0)), (1.5, (2, 0, 0)), (1.8, (0, 0, 0)), (2.8, (0, 0, 0)), (3.0, (-3, 0, 0)), (3.6, (0, 0, 0), 'out_back')])
c.rot('boom2', [(0, (0, 0, 0)), (.46, (9, 0, 0), 'in_out_cubic'), (.55, (10, 0, 0)), (.69, (-14, 0, 0), 'in_quart'), (.96, (9, 0, 0), 'out_quad'), (1.25, (-4, 0, 0)), (1.6, (1, 0, 0)), (1.9, (0, 0, 0)), (3.6, (0, 0, 0))])
c.rot('boom3', [(0, (0, 0, 0)), (.48, (6, 0, 0), 'in_out_cubic'), (.56, (7, 0, 0)), (.70, (-12, 0, 0), 'in_quart'), (1.0, (6, 0, 0), 'out_quad'), (1.4, (0, 0, 0)), (3.6, (0, 0, 0))])
c.rot('head', [(0, (0, 0, 0)), (.18, (-9, 0, 0), 'out_quad'), (.48, (20, 0, 0), 'in_out_cubic'), (.57, (22, 0, 0)), (.71, (-20, 0, 0), 'in_quart'), (1.0, (12, 0, 0), 'out_quad'), (1.35, (-13, 0, 4)), (1.8, (-14, 0, 5)), (2.3, (0, 0, 0)), (3.05, (0, 0, 0)), (3.2, (-5, 0, 0)), (3.6, (0, 0, 0))])
c.rot('beak', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.66, (-26, 0, 0), 'in_quad'), (1.0, (-22, 0, 0)), (1.3, (0, 0, 0), 'in_quad'), (3.6, (0, 0, 0))])
c.rot('crest', [(0, (0, 0, 0)), (.45, (24, 0, 0)), (.72, (-34, 0, 0), 'out_quart'), (1.6, (-20, 0, 0)), (2.4, (0, 0, 0)), (3.6, (0, 0, 0))])
LB = [(0, OPEN), (.2, (1, .6, 1)), (.5, (1, .6, 1)), (.62, (1, .08, 1), 'out_quart'), (1.4, (1, .08, 1)), (1.8, OPEN), (2.5, OPEN), (2.58, (1, 1, 1), 'linear'), (2.7, OPEN, 'linear'), (3.6, OPEN)]
c.scale('lid_l', LB).scale('lid_r', LB)
c.scale('eye_l', [(0, 1), (.5, 1), (.64, (1, 1.18, 1.18), 'out_back'), (1.3, 1), (3.6, 1)]).scale('eye_r', [(0, 1), (.5, 1), (.64, (1, 1.18, 1.18), 'out_back'), (1.3, 1), (3.6, 1)])
c.rot('chain1', [(0, (0, 0, 0)), (.46, (16, 0, 0), 'in_out_sine'), (.56, (18, 0, 0)), (.70, (-36, 0, 0), 'in_quad'), (1.05, (24, 0, 0)), (1.45, (-11, 0, 0)), (1.9, (3, 0, 0)), (2.3, (0, 0, 0)), (3.6, (0, 0, 0))])
c.scale('anchor', [(0, 1), (.66, 1), (.74, .75, 'linear'), (.78, 0, 'linear'), (1.95, 0, 'linear'), (2.25, .55, 'out_quad'), (2.5, .5), (2.9, 1, 'out_back'), (3.6, 1)])
c.pos('anchor', [(0, (0, 0, 0)), (.66, (0, 0, 0)), (.78, (0, 12, -48), 'linear'), (.80, (0, 0, 0), 'hold'), (3.6, (0, 0, 0))])
c.rot('anchor', [(0, (0, 0, 0)), (.66, (-10, 0, 0)), (.78, (-60, 0, 0), 'linear'), (.80, (0, 200, 0), 'hold'), (1.95, (0, 200, 0), 'hold'), (3.2, (0, 0, 0), 'out_cubic'), (3.6, (0, 0, 0))])
# the wheel hauls, lets go and runs wild; the crab goes round with it once
c.rot('wheel', [(0, (0, 0, 0)), (.44, (-130, 0, 0), 'in_out_quad'), (.58, (-126, 0, 0)), (1.55, (810, 0, 0), 'out_cubic'), (1.72, (802, 0, 0)), (1.8, (804, 0, 0)), (3.1, (450, 0, 0), 'in_out_sine'), (3.3, (454, 0, 0)), (3.6, (450, 0, 0))])
ph = ramp_({0: 0, .46: 4, 1.75: 4, 3.1: 13, 3.6: 13})
crab_walk(c, ph, ramp_({0: .8, .05: 1.2, .42: 1.2, .5: 0, 1.75: 0, 1.9: 1, 2.95: 1, 3.1: 0, 3.6: 0}))
c.rot('orbit', [(0, (0, 0, 0)), (.40, (-9, 0, 0)), (.60, (-4, 0, 0)), (1.32, (372, 0, 0), 'in_out_sine'), (1.52, (352, 0, 0)), (1.68, (363, 0, 0)), (1.8, (360, 0, 0)), (3.6, (360, 0, 0))])
c.rot('crab', [(0, (-7, 0, 0)), (.1, (-16, 0, 0)), (.42, (-16, 0, 0)), (.56, (6, 0, 0)), (.75, (-10, 0, 0)), (1.3, (-14, 0, 0)), (1.45, (13, 0, 0)), (1.6, (-11, 0, 0)), (1.75, (7, 0, 0)), (1.95, (-13, 0, 0)), (2.9, (-12, 0, 0)), (3.15, (0, 0, 0)), (3.6, (-4, 0, 0))])
c.squash('crab', [(0, 1), (.45, 1), (.56, .74, 'out_quad'), (.66, .9), (.9, 1.12), (1.3, 1.05), (1.4, .7, 'out_quad'), (1.55, 1.1), (1.7, .96), (1.85, 1), (3.0, 1), (3.2, .9), (3.45, 1.03), (3.6, 1)])
for n, k in (('l', -1), ('r', 1)):
    c.rot('crab_claw_' + n, [(0, (0, 0, 0)), (.55, (0, 0, 0)), (.75, (0, 0, 80), 'out_back'), (1.3, (-10 * k, 0, 95)), (1.45, (0, 0, 10), 'out_quad'), (1.8, (0, 0, 0)), (3.0, (0, 0, 0)), (3.2, ((-26, 0, 66) if n == 'r' else (0, 0, 0)), 'out_back'), (3.4, ((8, 0, 60) if n == 'r' else (0, 0, 0))), (3.6, (0, 0, 0))])
    for i in range(3):
        c.rot('crab_leg%d_%s' % (i + 1, n), [(0, (0, 0, 0)), (.56, (0, 0, 0)), (.75, (-42 * k, 0, 0), 'out_back'), (1.3, (-46 * k, 0, 0)), (1.42, (14 * k, 0, 0), 'out_quad'), (1.7, (0, 0, 0)), (3.6, (0, 0, 0))])
    c.scale('crab_eye_' + n, [(0, 1), (.52, 1), (.62, 1.3, 'out_back'), (1.4, 1.25), (1.9, 1), (3.6, 1)])
    c.add('crab_eye_' + n, lambda t, k=k: np.stack([26 * np.sin((t - 1.4) * 17 + k), 0 * t, 26 * np.cos((t - 1.4) * 17 + k)], -1) * np.clip((t - 1.4) / .1, 0, 1)[:, None] * np.clip((2.1 - t) / .4, 0, 1)[:, None])
# the counterweight drops as the front gets light; the sleeper wakes with a start
c.rot('boomb', [(0, (0, 0, 0)), (.46, (-5, 0, 0), 'in_out_cubic'), (.6, (-5, 0, 0)), (.86, (11, 0, 0), 'out_quart'), (1.15, (-4, 0, 0)), (1.5, (2, 0, 0)), (1.9, (0, 0, 0)), (3.6, (0, 0, 0))])
c.rot('boomb2', [(0, (0, 0, 0)), (.5, (-4, 0, 0)), (.62, (-4, 0, 0)), (.9, (13, 0, 0), 'out_quart'), (1.25, (-6, 0, 0)), (1.7, (0, 0, 0)), (3.6, (0, 0, 0))])
c.rot('headb', [(0, (0, 0, 0)), (.62, (-4, 0, 0)), (.80, (30, 0, 0), 'out_quart'), (1.2, (26, 0, 0)), (1.45, (24, 24, 0), 'in_out_cubic'), (1.8, (24, 24, 0)), (2.05, (24, -24, 0), 'in_out_cubic'), (2.4, (22, -22, 0)), (3.3, (-3, 0, 0), 'in_out_sine'), (3.6, (0, 0, 0))])
c.rot('beakb', [(0, (0, 0, 0)), (.64, (0, 0, 0)), (.80, (-24, 0, 0), 'out_quart'), (1.2, (-14, 0, 0)), (1.5, (0, 0, 0)), (2.5, (0, 0, 0)), (2.8, (-16, 0, 0)), (3.2, (0, 0, 0)), (3.6, (0, 0, 0))])
LC = [(0, 1), (.62, 1), (.72, (1, .06, 1), 'out_quart'), (2.0, (1, .12, 1)), (2.6, (1, .6, 1)), (2.75, (1, .45, 1)), (3.2, 1), (3.6, 1)]
c.scale('lidb_l', LC).scale('lidb_r', LC)
c.rot('cap1', [(0, (0, 0, 0)), (.62, (0, 0, 0)), (.80, (-46, 0, -16), 'out_quart'), (1.1, (16, 0, 8)), (1.5, (0, 0, 0)), (3.6, (0, 0, 0))])
c.pos('cap', [(0, (0, 0, 0)), (.64, (0, 0, 0)), (.82, (0, 5, 0), 'out_quad'), (1.02, (0, 0, 0), 'in_quad'), (3.6, (0, 0, 0))])
c.rot('sling', [(0, (0, 0, 0)), (.6, (0, 0, 0)), (.85, (-14, 0, 3), 'out_quad'), (1.3, (10, 0, -2)), (1.8, (-5, 0, 0)), (2.4, (0, 0, 0)), (3.6, (0, 0, 0))])
c.rot('boat', [(0, (0, 0, 0)), (.62, (0, 0, 0)), (.86, (13, 0, 4), 'out_quart'), (1.2, (-9, 0, -3)), (1.7, (4, 0, 1)), (2.3, (0, 0, 0)), (3.6, (0, 0, 0))])
c.rot('gong', [(0, (0, 0, 0)), (.06, (34, 0, 0), 'out_quad'), (.2, (-34, 0, 0)), (.34, (32, 0, 0)), (.48, (-28, 0, 0)), (.64, (20, 0, 0)), (.82, (-12, 0, 0)), (1.05, (6, 0, 0)), (1.3, (0, 0, 0)), (3.6, (0, 0, 0))])
c.rot('gallery', [(0, (0, 0, 0)), (.66, (0, 0, 0)), (.75, (0, 0, 1.6), 'out_quart'), (1.4, (0, 0, 0), 'out_elastic'), (3.6, (0, 0, 0))])
c.rot('pipe', [(0, (0, 0, 0)), (.66, (0, 0, 0)), (.75, (9, 0, 5), 'out_quart'), (1.5, (0, 0, 0), 'out_elastic'), (3.6, (0, 0, 0))])
tight(c)
plumb(c, 'level', 'levelb')
c.mark('bell', .05).mark('winch', .1).mark('drop', .66).mark('land', 1.20).mark('winch', 1.8).mark('ready', 3.05)
m.clip_from('attack_2', 'attack', speed=1.2)

# ================================================================ hit
c = m.clip('hit', .5)
c.rot('sway', [(0, (0, 0, 0)), (.05, (.8, 0, .9), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('boom', [(0, (0, 0, 0)), (.07, (2, 0, 1), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.rot('head', [(0, (0, 0, 0)), (.09, (-8, 0, 5), 'out_quart'), (.5, (0, 0, 0), 'out_back')])
c.rot('crest', [(0, (0, 0, 0)), (.08, (-26, 0, 0), 'out_quart'), (.5, (0, 0, 0))])
LB = [(0, OPEN), (.06, (1, 1, 1), 'linear'), (.2, (1, 1, 1)), (.36, OPEN), (.5, OPEN)]
c.scale('lid_l', LB).scale('lid_r', LB)
c.pos('crab', [(0, (0, 0, 0)), (.1, (0, 4, 0), 'out_quad'), (.22, (0, 0, 0), 'in_quad'), (.5, (0, 0, 0))])
c.rot('gong', [(0, (0, 0, 0)), (.08, (22, 0, 0), 'out_quad'), (.24, (-16, 0, 0)), (.38, (8, 0, 0)), (.5, (0, 0, 0))])
tight(c)
plumb(c, 'level', 'levelb')

# ================================================================ death 3.6 s. Everything below jib is written for jib yaw 0 and turns with it
def fly(c, bone, t0, fn, mid):
    """World-space path from t0 on: fn(t, R0, p0) -> (3x3 rotation, position of `mid`). Same bookkeeping as tumble()."""
    from nk.anim import _unwrap, eulerb
    b = m[bone]
    n = max(int(round(c.length * 60)), 12)
    ts = np.linspace(0, c.length, n + 1)
    P, W = c._world(b.parent.name, ts), c._world(b.name, ts)
    mid = np.array(mid, float)
    i0 = int(np.searchsorted(ts, t0))
    R0, p0 = W[i0, :3, :3].copy(), (W[i0] @ np.append(mid, 1))[:3]
    for i in range(i0, n + 1):
        R_, q = fn(ts[i], R0, p0)
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = R_, q - R_ @ mid
        W[i] = M
    L = np.linalg.inv(P) @ W
    e = _unwrap(eulerb(L[:, :3, :3])) - np.array(b.rot)
    e -= 360 * np.round(e[0] / 360)
    pv = np.append(np.array(b.pivot), 1)
    c.fixed[(b.name, 'rot')] = (ts, e)
    c.fixed[(b.name, 'pos')] = (ts, (L @ pv)[:, :3] - np.array(b.pivot))


from nk.geom import rot3
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
hop = lambda t, t0, T, h: h * 4 * (t - t0) / T * (1 - (t - t0) / T) if t0 < t < t0 + T else 0.0


def wheel_way(t):
    """Centre and rotation of the runaway wheel: drops off the axle, bounces, rolls, keels over onto the ruin and rattles like a coin."""
    T0, T1, T2, T3 = .56, 1.04, 1.95, 2.42
    x, y, z = 64.0, 31.0, -20.0
    if t < T1:
        k = (t - T0) / (T1 - T0)
        p = np.array([29 + (x - 29) * k, 106 + (y - 106) * k * k + 6 * 4 * k * (1 - k), (z + 6) * k])
        return p, rot3((-30 * k, 14 * k, 0))
    s = 1 - (1 - np.clip((t - T1) / (T2 - T1), 0, 1)) ** 1.6
    zz = z + 6 + 40 * s
    roll = np.degrees(40 * s / 31)
    y += hop(t, T1, .30, 13) + hop(t, T1 + .30, .20, 5) + hop(t, T1 + .5, .12, 1.5)
    ph = 0.0 if t < T2 - .25 else 76 * np.clip((t - T2 + .25) / (T3 - T2 + .25), 0, 1) ** 2.2
    if t > T3:
        q = t - T3
        ph = 76 + 9 * np.exp(-4.5 * q) * abs(np.sin(q * (11 + 9 * q))) * -1
    a = np.radians(ph)
    px = x - 9 + (9 * np.cos(a) - y * np.sin(a))
    py = 9 * np.sin(a) + y * np.cos(a) + 2.5 * sm((t - T2) / .4)
    w = 6 * np.sin((t - T1) * 9) * np.clip((t - T1) / .4, 0, 1) * np.clip((T2 - t) / .3, 0, 1)
    return np.array([px, py, zz]), rot3((0, 0, ph + w)) @ rot3((0, 14 * (1 - s), 0)) @ rot3((-30 + roll, 0, 0))


def crab_way(t, R0, p0):
    p, R_ = wheel_way(t)
    T = 1.98
    if t < T:
        lag = 9 * np.exp(-((t - .85) / .16) ** 2)
        return rot3((8 * np.sin(t * 13), 0, 0)), p + [0, -21.4 + lag + 1.5 * abs(np.sin(t * 21)), 0]
    q, Rq = wheel_way(T)
    a = q + [0, -21.4, 0]
    e, Re = wheel_way(3.6)
    seat = e + Re @ np.array([9.4, 0, 0]) + [0, 5.6, 0]
    k = np.clip((t - T) / .52, 0, 1)
    pos = a + (seat - a) * k + [0, 26 * 4 * k * (1 - k) + hop(t, T + .52, .2, 4), 0]
    return rot3((0, 48 * sm(k), 0)) @ rot3((-360 * k if k < 1 else 0, 0, 0)), pos


c = m.clip('death', 3.6)
c.rot('sway', [(0, (0, 0, 0)), (.07, (1.6, 0, -2.2), 'out_quart'), (.32, (-1, 0, 1)), (.95, (-5, 0, 5), 'in_quad'), (3.6, (-5, 0, 5))])
c.rot('boom', [(0, (0, 0, 0)), (.07, (4, 0, 0), 'out_quart'), (.28, (-4, 0, 0)), (.5, (17, 0, 0), 'out_quad'), (.80, (6, 0, 6), 'in_quad'), (3.6, (6, 0, 6))])
c.rot('boom2', [(0, (0, 0, 0)), (.28, (-3, 0, 0)), (.54, (14, 0, 0), 'out_quad'), (.86, (-6, 0, 8), 'in_quad'), (3.6, (-6, 0, 8))])
c.rot('head', [(0, (0, 0, 0)), (.1, (-12, 0, 6), 'out_quart'), (.3, (-6, 0, 0)), (.56, (32, 0, -8), 'out_quad'), (.9, (10, 0, 10)), (3.6, (10, 0, 10))])
c.rot('beak', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.42, (-34, 0, 0), 'out_quart'), (1.1, (-30, 0, 0)), (1.6, (-8, 0, 0), 'in_quad'), (1.75, (-22, 0, 0), 'out_quad'), (2.3, (-16, 0, 0)), (3.0, (-4, 0, 0)), (3.6, (-4, 0, 0))])
c.rot('crest', [(0, (0, 0, 0)), (.42, (-36, 0, 0), 'out_quart'), (1.5, (-20, 0, 0)), (1.62, (40, 0, 0), 'out_quart'), (2.2, (10, 0, 0), 'out_elastic'), (3.6, (30, 0, 0))])
LB = [(0, OPEN), (.1, (1, .06, 1), 'out_quart'), (1.55, (1, .06, 1)), (1.7, (1, .8, 1), 'out_quad'), (2.0, (1, .35, 1)), (2.5, (1, .4, 1)), (3.3, (1, 1, 1), 'in_out_sine'), (3.6, (1, 1, 1))]
c.scale('lid_l', LB).scale('lid_r', LB)
c.scale('anchor', [(0, 1), (.30, 1, 'hold'), (.31, 0, 'linear'), (3.6, 0)])
c.scale('anchor_fallen', [(0, 0), (.30, 0, 'hold'), (.31, 1, 'linear'), (3.6, 1)])
c.scale('chain1', [(0, 1), (1.0, 1), (1.4, 0, 'in_quad'), (3.6, 0)])
c.rot('chain1', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.5, (-34, 0, 10), 'out_quad'), (.9, (28, 0, -10)), (3.6, (0, 0, 0))])
c.rot('boomb', [(0, (0, 0, 0)), (.07, (-3, 0, 0), 'out_quart'), (.35, (2, 0, 0)), (.7, (8, 0, -3), 'in_quad'), (3.6, (8, 0, -3))])
c.rot('headb', [(0, (0, 0, 0)), (.10, (34, 0, 0), 'out_quart'), (.30, (30, 26, 0)), (.55, (28, -20, 0)), (3.6, (10, 0, 0))])
c.scale('lidb_l', [(0, 1), (.10, (1, .06, 1), 'out_quart'), (1.7, (1, .1, 1)), (2.4, (1, .5, 1)), (2.9, 1), (3.6, 1)]).scale('lidb_r', [(0, 1), (.10, (1, .06, 1), 'out_quart'), (1.7, (1, .1, 1)), (2.6, (1, .5, 1)), (3.1, 1), (3.6, 1)])
c.scale('slingrope', [(0, 1), (.7, 1), (1.15, (1, .06, 1), 'in_quad'), (3.6, (1, .06, 1))])
c.pos('jib', [(0, (0, 0, 0)), (.92, (0, 0, 0)), (1.42, (0, -55, 0), 'in_quad'), (3.6, (0, -56, 0))])
c.pos('base', [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (1.8, (0, -3, 0), 'out_quad'), (3.6, (0, -3, 0))])
c.scale('rubble', [(0, 0), (1.15, 0, 'linear'), (1.6, (1.05, 1.15, 1.05), 'out_quad'), (1.9, 1, 'in_out_sine'), (3.6, 1)])
for b in ('crack1', 'crack2', 'crack3', 'crack2_tower', 'crack3_tower'):               # damage layers go with the first cloud of dust
    c.scale(b, [(0, 1), (.9, 1, 'hold'), (.92, 0, 'linear'), (3.6, 0)])
c.rot('gong', [(0, (0, 0, 0)), (.08, (50, 0, 0), 'out_quad'), (.24, (-44, 0, 0)), (.42, (40, 0, 0)), (.62, (-36, 0, 0)), (.9, (30, 0, 0)), (3.6, (0, 0, 0))])
for b, r in (('team_cloth', (-84, 0, 6)), ('team_cloth_g', (0, 0, -70))):
    c.rot(b, [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.6, r), (3.6, r)])
tumble(c, 'anchor_fallen', .31, .82, (6, 5, -94), (-76, 0, 26), mid=(0, AY + 17, FZ), hop=3, rock=6, settle=1.5)
# the tower
tumble(c, 'tower1', 1.02, 1.42, (2, 3, 3), (6, 4, -8), mid=(0, 23, 0), hop=.6, rock=2)
tumble(c, 'tower2', .95, 1.46, (-15, 7, 11), (17.4, 22.2, 22.6), mid=(0, 49, 0), hop=1.2, rock=3, settle=1)
for n, t, to, ro in (('fr', .92, (30, 5, -40), (-84, -30, -12)), ('fl', 1.02, (-42, 5, -26), (-30, 30, 82)), ('br', 1.06, (42, 4, 30), (30, 40, -82)), ('bl', 1.10, (-28, 4, 42), (82, 30, 16))):
    tumble(c, 'prop_' + n, t, t + .62, to, ro, mid=(23 * (1 if n[1] == 'r' else -1), 34, 23 * (1 if n[0] == 'b' else -1)), hop=2.5, rock=5)
# the mill
tumble(c, 'sway', .95, 1.48, (3, 15, 0), (-7, 10, 8), mid=(0, 68, 0), hop=1, rock=2)
tumble(c, 'house', .95, 1.56, (4, 13, 4), (12, 22, -26), mid=(0, 88, 3), hop=1.2, rock=3, settle=3)
tumble(c, 'roof_l', .90, 1.62, (-40, 17.5, 4), (8, 14, -40), mid=(-12, 110, 3), up=4, hop=3, rock=5, settle=1)
tumble(c, 'roof_r', .98, 1.74, (26, 9, 44), (3, -24, 56), mid=(12, 110, 3), up=6, hop=3, rock=5, settle=1)
tumble(c, 'gallery', .84, 1.46, (-30, 9, -36), (-12, 38, 62), mid=(-22, 88, 4), up=3, hop=2.5, rock=5, settle=1)
tumble(c, 'king', 1.0, 1.72, (-10, 21, 40), (74, -30, 20), mid=(0, 136, 4), hop=2.5, rock=6)
tumble(c, 'wheel_frame', .80, 1.44, (52, 5, -30), (10, 34, -82), mid=(41, 88, 0), hop=3, rock=6)
tumble(c, 'gong', 1.0, 1.60, (22, 6, -50), (60, 0, 40), mid=(17, 91, -22), up=8, hop=9, rock=20)
# the neck breaks in three, the head lands last and closes its eye
tumble(c, 'boom', .82, 1.34, (-6, 12, -40), (-64, 22, 4), mid=tuple((A + B) / 2), hop=2.5, rock=4)
tumble(c, 'boom2', .84, 1.44, (-34, 8, -58), (-70, 74, -6), mid=tuple((B + C) / 2), up=4, hop=3, rock=5)
tumble(c, 'boom3', .86, 1.50, (-14, 7, -72), (-84, -60, 14), mid=tuple((C + H) / 2), up=8, hop=3, rock=6)
tumble(c, 'head', .88, 1.56, (20, 11, -56), (-7, -52, 64), mid=XH(0, 5, -16), up=14, hop=6, rock=8, settle=1.5)
tumble(c, 'boomb', .72, 1.28, (16, 11, 42), (58, -26, 6), mid=tuple((A2 + B2) / 2), hop=2.5, rock=4)
tumble(c, 'boomb2', .74, 1.36, (38, 7, 54), (72, 62, 4), mid=tuple((B2 + H2) / 2), up=4, hop=3, rock=5)
tumble(c, 'headb', .76, 1.42, (6, 10, 62), (-14, 150, 58), mid=XB(0, 4, -12), up=8, hop=4, rock=7, settle=1)
tumble(c, 'sling', .70, 1.16, (-24, 9, 60), (0, 28, 5), mid=V(0, -36, 0), hop=4, rock=9)
# the wheel gets away with the driver still in it
crab_walk(c, lambda t: 9 * np.clip(t - .3, 0, 1.7), ramp_({0: .8, .3: 1.2, 1.9: 1.2, 2.0: 0, 3.6: 0}))
c.scale('crab_eye_l', [(0, 1), (.1, 1.3, 'out_back'), (2.6, 1.3), (3.0, 1), (3.6, 1)]).scale('crab_eye_r', [(0, 1), (.1, 1.3, 'out_back'), (2.6, 1.3), (3.0, 1), (3.6, 1)])
c.squash('crab', [(0, 1), (1.95, 1), (2.06, 1.2), (2.42, 1.1), (2.54, .62, 'out_quad'), (2.74, 1.08), (2.9, 1), (3.3, .84), (3.6, .86)])
c.rot('crab_eyes', [(0, (0, 0, 0)), (2.75, (0, 0, 0)), (2.9, (0, 40, 0), 'out_quad'), (3.1, (0, -40, 0)), (3.35, (0, 0, -12)), (3.6, (0, 0, -14))])
for n in 'lr':
    k = 1 if n == 'r' else -1
    c.rot('crab_claw_' + n, [(0, (0, 0, 0)), (.1, (0, 0, 80), 'out_back'), (.9, (0, 0, 90)), (1.2, (0, 0, 10)), (1.98, (0, 0, 0)), (2.1, (0, 0, 90), 'out_back'), (2.45, (0, 0, 80)), (2.6, (0, 0, -20), 'out_quad'), (3.0, (0, 0, 0)), (3.6, (14 * k, 0, -24))])
    for i in range(3):
        c.rot('crab_leg%d_%s' % (i + 1, n), [(0, (0, 0, 0)), (1.98, (0, 0, 0)), (2.1, (-36 * k, 0, 0)), (2.45, (-20 * k, 0, 0)), (2.56, (20 * k, 0, 0), 'out_quad'), (2.8, (0, 0, 0)), (3.3, (12 * k, 0, 0)), (3.6, (12 * k, 0, 0))])
fly(c, 'wheel', .56, lambda t, R0, p0: wheel_way(t)[::-1], (29, 106, 0))
fly(c, 'orbit', .56, crab_way, (29, CY + 6, 0))
taut(c, 'lift1', 'king', KP, until=.66, loose=(72, 5, 0), dur=.35)
taut(c, 'lift2', 'king', (0, 155.5, 2), until=.60, loose=(92, 4, 0), dur=.35)
taut(c, 'lift3', 'king', (0, 155.5, 6), until=.64, loose=(98, -4, 0), dur=.35)
for n, k in (('lift1', .8), ('lift2', .34), ('lift3', .7)):
    ts_, v_ = c.fixed[(n, 'scale')]
    v_[:, 2] *= np.interp(ts_, [.66, 1.1], [1, k])
c.mark('snap', .30).mark('impact', .82).mark('fall', .85).mark('impact', 1.04).mark('impact', 1.16).mark('dust', 1.42).mark('impact', 1.5).mark('impact', 1.74).mark('impact', 2.42).mark('sigh', 3.1)

# ================================================================ spawn 2.4 s: the tower grows, the bird unfolds its neck and calls once
c = m.clip('spawn', 2.4)
c.pos('base', [(0, (0, -16, 0)), (.4, (0, 0, 0), 'out_back'), (2.4, (0, 0, 0))])
c.pos('tower1', [(0, (0, -66, 0)), (.1, (0, -66, 0)), (.75, (0, 1.5, 0), 'out_cubic'), (.9, (0, 0, 0)), (2.4, (0, 0, 0))])
for n, d in (('fl', .3), ('fr', .38), ('bl', .46), ('br', .54)):
    c.pos('prop_' + n, [(0, (0, -72, 0)), (d, (0, -72, 0)), (d + .45, (0, 2, 0), 'out_cubic'), (d + .58, (0, 0, 0)), (2.4, (0, 0, 0))])
c.pos('jib', [(0, (0, -69, 0)), (.1, (0, -69, 0)), (.75, (0, 1.5, 0), 'out_cubic'), (.9, (0, 0, 0)), (2.4, (0, 0, 0))])         # rides up on the tower
c.scale('sway', [(0, (.7, .05, .5)), (.16, (.7, .05, .5)), (.5, (.92, .5, .8), 'in_out_quad'), (1.0, (1, 1.05, 1), 'out_cubic'), (1.15, 1), (2.4, 1)])
c.rot('boom', [(0, (-52, 0, 0)), (.75, (-52, 0, 0)), (1.45, (5, 0, 0), 'in_out_cubic'), (1.7, (-1, 0, 0)), (1.9, (0, 0, 0)), (2.4, (0, 0, 0))])
c.rot('boom2', [(0, (128, 0, 0)), (.85, (128, 0, 0)), (1.55, (-7, 0, 0), 'in_out_cubic'), (1.8, (3, 0, 0)), (2.0, (0, 0, 0)), (2.4, (0, 0, 0))])
c.rot('boom3', [(0, (-30, 0, 0)), (.9, (-30, 0, 0)), (1.6, (6, 0, 0), 'in_out_cubic'), (2.0, (0, 0, 0)), (2.4, (0, 0, 0))])
c.rot('head', [(0, (-60, 0, 0)), (.95, (-60, 0, 0)), (1.6, (26, 0, 0), 'in_out_cubic'), (1.95, (28, 0, 0)), (2.2, (-4, 0, 0), 'in_out_sine'), (2.4, (0, 0, 0))])
c.rot('beak', [(0, (0, 0, 0)), (1.55, (0, 0, 0)), (1.66, (-32, 0, 0), 'out_quart'), (1.95, (-28, 0, 0)), (2.1, (0, 0, 0), 'in_quad'), (2.4, (0, 0, 0))])
c.rot('crest', [(0, (40, 0, 0)), (1.5, (40, 0, 0)), (1.68, (-34, 0, 0), 'out_back'), (2.0, (-30, 0, 0)), (2.4, (0, 0, 0))])
LB = [(0, (1, 1, 1)), (1.45, (1, 1, 1)), (1.58, (1, .08, 1), 'out_quart'), (2.0, (1, .08, 1)), (2.4, OPEN)]
c.scale('lid_l', LB).scale('lid_r', LB)
c.rot('boomb', [(0, (64, 0, 0)), (.85, (64, 0, 0)), (1.5, (-4, 0, 0), 'in_out_cubic'), (1.8, (0, 0, 0)), (2.4, (0, 0, 0))])
c.scale('sling', [(0, 0), (1.35, 0, 'linear'), (1.7, 1, 'out_back'), (2.4, 1)])
c.scale('chain1', [(0, 0), (1.5, 0, 'linear'), (1.9, 1, 'out_back'), (2.4, 1)])
c.scale('wheel', [(0, 0), (.8, 0, 'linear'), (1.2, 1, 'out_back'), (2.4, 1)])
c.rot('wheel', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (2.0, (-180, 0, 0), 'out_cubic'), (2.4, (-180, 0, 0))])
c.scale('orbit', [(0, 0), (1.2, 0, 'linear'), (1.45, 1, 'out_back'), (2.4, 1)])
c.pos('crab', [(0, (0, 0, 0)), (1.2, (0, 8, 0)), (1.55, (0, 0, 0), 'in_quad'), (1.72, (0, 5, 0), 'out_quad'), (1.9, (0, 0, 0), 'in_quad'), (2.4, (0, 0, 0))])
c.pos('king', [(0, (0, -24, 0)), (.9, (0, -24, 0)), (1.3, (0, 0, 0), 'out_back'), (2.4, (0, 0, 0))])
tight(c)
plumb(c, 'level', 'levelb')
c.mark('rise', .1).mark('call', 1.66).mark('ready', 2.3)
