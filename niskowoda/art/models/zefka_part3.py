# ================================================================ rig
m.floating.add('k_sail')
m.look('k_body', yaw=0.75, pitch=0.6)
m.look('g_body', yaw=0.35, pitch=0.12)
m.aim('k_body')
m.socket('muzzle', 'k_sail', (0, 38, -1))
m.socket('head', 'k_face', (0, 42.5, 3))
m.socket('chest', 'k_sail', (0, 36, 3))
m.socket('overhead', 'kite', (0, 66, -6))
m.socket('feet', 'gruda', (0, 0, 0))
m.socket('line_top', 'knot', (0, 24, 0))
m.socket('line_hand', 'g_bar', MID)
m.socket('g_head', 'g_body', (0, 13 + UP, -1))
m.socket('g_chest', 'g_body', (0, 7.5 + UP, -1))
m.socket('g_overhead', 'gruda', (0, 24, 0))
m.socket('g_back', 'g_body', (0, 8 + UP, 5))
m.socket('wingtip_l', 'wing_l', (-18, 42.6, 4))
m.socket('wingtip_r', 'wing_r', (18, 42.6, 4))
m.socket('tailtip_l', 'tail_l10', m['tail_l10'].pivot)
m.socket('tailtip_r', 'tail_r10', m['tail_r10'].pivot)

# ================================================================ animation helpers
LEG = {s: ['g_thigh_' + s, 'g_shin_' + s, 'g_foot_' + s] for s in 'lr'}
TAIL = {s: ['tail_%s%d' % (s, i) for i in range(1, 11)] for s in 'lr'}


def _frame(u, v):
    a = u / np.linalg.norm(u)
    n = np.cross(u, v)
    n = n / np.linalg.norm(n)
    return np.stack([a, np.cross(n, a), n], 1)


def _near(e, ref=(0, 0, 0)):
    e, ref = np.asarray(e, float), np.asarray(ref, float)
    best = None
    for c in (e, np.array([e[0] + 180, 180 - e[1], e[2] + 180])):
        c = c - 360 * np.round((c - ref) / 360)
        if best is None or np.abs(c - ref).sum() < np.abs(best - ref).sum():
            best = c
    return tuple(best)


def reach(side, to, pole=None, hand=None, ref=None):
    """Pose of one arm so that the fist sits at `to` (body space, before the bind tilt). pole = where the elbow points,
    hand = rotation of the fist in body space (degrees)."""
    s = -1 if side == 'l' else 1
    S, E0, H0 = (np.array(p, float) for p in ARM[side])
    a, b = np.linalg.norm(E0 - S), np.linalg.norm(H0 - E0)
    d = np.array(to, float) - S
    L = np.clip(np.linalg.norm(d), abs(a - b) + .1, a + b - .1)
    u = d / np.linalg.norm(d)
    T = S + u * L
    p = np.array(pole if pole is not None else (s, .25, .15), float)
    p = p - u * (p @ u)
    p /= np.linalg.norm(p)
    x = (a * a - b * b + L * L) / (2 * L)
    E = S + u * x + p * np.sqrt(max(a * a - x * x, 0))
    n0, n1 = np.cross(E0 - S, H0 - E0), np.cross(E - S, T - E)
    R1 = _frame(E - S, T - E) @ _frame(E0 - S, H0 - E0).T
    Rf = _frame(T - E, np.cross(n1, T - E)) @ _frame(H0 - E0, np.cross(n0, H0 - E0)).T
    Rh = rot3(hand if hand is not None else (0, 0, 0))
    ref = ref or {}
    out = {'g_arm_' + side: _near(euler(R1), ref.get('g_arm_' + side, (0, 0, 0))),
           'g_fore_' + side: _near(euler(R1.T @ Rf), ref.get('g_fore_' + side, (0, 0, 0))),
           'g_hand_' + side: _near(euler(Rf.T @ Rh), ref.get('g_hand_' + side, (0, 0, 0)))}
    return out


GRIP = np.array(ARM['l'][2]) - np.array(ARM['r'][2])


def hold(mid=(0, 0, 0), tilt=(0, 0, 0), ref=None, poles=(None, None)):
    """Both fists on the winder: mid = how far its middle moves from the bind pose, tilt = how it turns."""
    R = rot3(tilt)
    c = MID + np.array(mid, float)
    r, l = c - R @ GRIP / 2, c + R @ GRIP / 2
    return {**reach('r', r, poles[1], tilt, ref), **reach('l', l, poles[0], tilt, ref)}


def wings(f, t=None, fr=None, tr=None):
    """Side panels: f = fold forward in degrees (153 covers the eyes, 13 flat, -13 swept further back), t = the tips."""
    t = f * .5 if t is None else t
    fr, tr = f if fr is None else fr, t if tr is None else tr
    return {'panel2': (0, -f, 0), 'panel3': (0, fr, 0), 'wing_l': (0, -t, 0), 'wing_r': (0, tr, 0)}


def eyes(x=0, y=0, big=1.0, pupil=1.0, brow=0, lift=0, brow_r=None):
    """x > 0 looks to her right, y up. brow > 0 = more worried, < 0 = angry."""
    br_ = brow if brow_r is None else brow_r
    return {'k_pupil_l': dict(pos=(x * 1.2, y * 1.5, 0), scale=(pupil, pupil, 1)), 'k_pupil_r': dict(pos=(x * 1.2, y * 1.5, 0), scale=(pupil, pupil, 1)),
            'k_eye_l': dict(scale=(big, big * 1.0, 1)), 'k_eye_r': dict(scale=(big, big, 1)),
            'k_brow_l': dict(rot=(0, 0, brow), pos=(0, lift, 0)), 'k_brow_r': dict(rot=(0, 0, -br_), pos=(0, lift, 0))}


def lids(k, r=None, joy=0):
    """0 open .. 1 shut; when shut a drawn line appears, joy=1 turns it into a happy arch."""
    r = k if r is None else r
    q = [dict(pos=(0, 0, -1.15 if v > .9 else 0), rot=(0, 0, 180 * joy)) for v in (k, r)]
    return {'k_shut_l': q[0], 'k_shut_r': q[1], 'k_lid_l': dict(scale=(1, 1 + 4.1 * k, 1)), 'k_lid_r': dict(scale=(1, 1 + 8.8 * r, 1))}


def mouth(w=1.0, h=1.0, y=0):
    return {'k_mouth': dict(scale=(w, h, 1), pos=(0, y, 0))}


def gface(brow=(0, 0, 0), lift=0, x=0, y=0, shut=0, grin=0, happy=0, jaw=0, mouth_=1.0, pupil=1.0):
    """Gruda's face. lift moves the brow up, x/y the pupils, shut 0..1 the lids, grin and happy push the hidden cards out."""
    d = {'g_brow': dict(rot=brow, pos=(0, lift, 0)), 'g_smile': dict(pos=(0, 0, -.9 * grin)), 'g_mouth': dict(scale=(mouth_, 1, 1), pos=(0, 0, .6 * grin)),
         'g_jaw': dict(rot=(jaw, 0, 0), pos=(0, -.12 * abs(jaw) - .9 * grin, 0))}
    for s in 'lr':
        d['g_pupil_' + s] = dict(pos=(x * .5, y * .5, .5 * happy), scale=(pupil, pupil, 1))
        d['g_lid_' + s] = dict(scale=(1, 1 + 5.2 * shut, 1))
        d['g_happy_' + s] = dict(pos=(0, 0, -1.0 * happy))
    return d


def blink(c, *ts):
    for t in ts:
        for b, k in (('k_lid_l', 5.1), ('k_lid_r', 9.8)):
            c.scale(b, [(t, 1, 'linear'), (t + .05, (1, k, 1), 'out_quad'), (t + .09, (1, k, 1), 'linear'), (t + .19, 1, 'in_out_sine')])
        c.pos(['k_shut_l', 'k_shut_r'], [(t, 0, 'linear'), (t + .035, 0, 'linear'), (t + .05, (0, 0, -1.15), 'linear'), (t + .10, (0, 0, -1.15), 'linear'), (t + .115, 0, 'linear')])


def gblink(c, *ts):
    for t in ts:
        c.scale(['g_lid_l', 'g_lid_r'], [(t, 1, 'linear'), (t + .06, (1, 6.2, 1), 'out_quad'), (t + .11, (1, 6.2, 1), 'linear'), (t + .22, 1, 'in_out_sine')])


def flutter(c, k=1.0, T=0.6, tails=1.0, tT=1.6):
    """Wind in the paper: every panel on its own beat, tails as a travelling wave."""
    c.sway('panel1', 'x', 4 * k, T, phase=.1).sway('panel6', 'x', 6 * k, T * 1.33, phase=.35)
    c.sway('panel4', 'y', 5 * k, T * 1.33, phase=.2).sway('panel5', 'y', 5 * k, T * 1.33, phase=.62)
    c.sway('panel2', 'y', 3.5 * k, T * 2, phase=.0).sway('panel3', 'y', 3.5 * k, T * 2, phase=.45)
    c.sway('wing_l', 'y', 6 * k, T, phase=.3).sway('wing_r', 'y', 6 * k, T, phase=.72)
    for s, p in (('l', 0), ('r', .37)):
        c.chain(TAIL[s], 'x', 2.6 * tails, tT, phase=p, lag=.11, grow=1.05)
        c.chain(TAIL[s], 'z', 2.2 * tails, tT * 1.5, phase=p + .2, lag=.09, grow=1.05)


def plant(c):
    for s in 'lr':
        c.plant(LEG[s])


def gait(c, direction, duty=.3, lift=3.2, cycles=2, **kw):
    for s, p in (('l', 0), ('r', .5)):
        c.step(LEG[s], phase=p, duty=duty, lift=lift, direction=direction, cycles=cycles, **kw)


def keys(c, *rows):
    """rows of (time, ease, pose, pose, ...): dict poses are merged."""
    for t, e, *ps in rows:
        d = {}
        for p in ps:
            d.update(p)
        c.key(t, d, e)
    return c


K0 = {**wings(0, 0), **eyes(), **mouth(), 'k_sail': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'k_body': dict(rot=(0, 0, 0), pos=(0, 0, 0))}
G0 = {**gface(), **hold(), 'g_body': (0, 0, 0)}

# ================================================================ idle: a quarrel about the length of the line
c = m.clip('idle', 4.8, loop=True)
flutter(c)
c.sway('k_body', 'y', 1.0, 2.4, channel='pos').sway('k_body', 'x', 1.5, 4.8, channel='pos', phase=.1).sway('k_body', 'z', 3.5, 4.8, phase=.15).sway('k_body', 'x', 2.2, 2.4, phase=.3)
FEAR = {**wings(62, 50, 54, 58), **eyes(0, -1, 1.12, .62, 14, 1.3), **mouth(.7, 1.5)}
keys(c, (0, 'smooth', K0), (.8, 'smooth', K0), (1.05, 'out_cubic', eyes(.9, .2), wings(0, 0)), (1.45, 'smooth', eyes(.9, .1)), (1.65, 'out_cubic', eyes(0, -1.1, 1, 1, -4), mouth()),
     (1.95, 'smooth', eyes(0, -1.1, 1, .95), wings(4, 4), mouth(), {'k_sail': dict(rot=(0, 0, 0), pos=(0, 0, 0))}),
     (2.12, 'out_back', FEAR, {'k_sail': dict(rot=(9, 0, 0), pos=(0, 2.2, 1))}),
     (2.62, 'smooth', FEAR, {'k_sail': dict(rot=(7, 0, 0), pos=(0, 2.4, 1))}),
     (2.80, 'in_quad', wings(-22, -26), eyes(0, .4, 1.15, .7, 10, 1.6), mouth(1.1, 1.7), {'k_sail': dict(rot=(-10, 0, -5), pos=(0, -4.2, -1))}),
     (3.02, 'out_back', wings(10, 8), eyes(-.2, -1, 1, 1, -16, -.4), mouth(.8, .7), {'k_sail': dict(rot=(4, 0, 2), pos=(0, .8, 0))}),
     (3.75, 'smooth', wings(4, 4), eyes(-.2, -1, 1, 1, -14, -.3), mouth(.8, .6), {'k_sail': dict(rot=(1, 0, 0), pos=(0, 0, 0))}),
     (4.2, 'smooth', K0))
c.shake('k_sail', (0, 2.2, 3), freq=11, start=2.12, end=2.8, decay=1.0)
blink(c, .35, 1.0, 3.3, 4.35)
keys(c, (0, 'smooth', G0), (1.3, 'smooth', G0, gface(x=0, y=0)), (2.25, 'smooth', gface(brow=(-6, 0, 3), lift=.5, y=.9), hold((0, .5, 0))),
     (2.62, 'out_cubic', gface(brow=(-6, 0, 3), lift=.6, y=.9, mouth_=.8), hold((0, 1.3, .6)), {'g_body': (5, 0, 0)}),
     (2.78, 'in_quart', gface(brow=(8, 0, 0), lift=-.5, y=.2, jaw=8), hold((0, -2.3, -1.2)), {'g_body': (-9, 0, 0)}),
     (3.0, 'out_back', gface(brow=(4, 0, -2), lift=-.2, y=.7, jaw=0), hold((0, -.4, 0)), {'g_body': (0, 0, 0)}),
     (3.15, 'smooth', gface(brow=(4, 0, -4), y=.7, jaw=7)), (3.28, 'smooth', gface(brow=(3, 0, 2), y=.7, jaw=0)), (3.4, 'smooth', gface(brow=(4, 0, -4), y=.7, jaw=9)),
     (3.55, 'smooth', gface(y=.7, jaw=1)), (3.66, 'smooth', gface(y=.6, jaw=6)), (3.8, 'smooth', gface(y=.3)), (4.2, 'smooth', G0))
c.pos('g_hip', [(0, (0, 0, 0)), (2.3, (0, .2, 0)), (2.62, (0, .7, 0), 'out_cubic'), (2.78, (0, -1.1, 0), 'in_quart'), (3.0, (0, .1, 0), 'out_back'), (4.0, (0, 0, 0))])
c.sway('g_hip', 'y', .22, 2.4, phase=.1, channel='pos', bias=-.1).sway('g_body', 'z', 1.2, 4.8).sway('g_body', 'x', 1.2, 2.4)
gblink(c, .6, 1.75, 3.95)
plant(c)

# ================================================================ run: legs like a sewing machine, the kite hangs on behind
def carry(c, T, lean, arms, kpos, krot, w, face_k, face_g):
    c.key(0, {**wings(*w), **face_k, 'k_body': dict(rot=krot, pos=kpos), 'k_sail': dict(rot=(0, 0, 0), pos=(0, 0, 0))})
    c.key(0, {**face_g, **arms, 'g_body': lean})


c = m.clip('run', 0.5, loop=True)
carry(c, .5, (-15, 0, 0), hold((0, .4, 4.2), (-14, 0, 0)), (0, -1, 7), (-13, 0, 0), (-16, -14), {**eyes(0, .2, 1, .9, 6, .4), **mouth(1.1, 1.2), **lids(.12)},
      gface(brow=(4, 0, 2), lift=-.2, y=-.1))
flutter(c, 1.6, .25, 1.5, .25)
c.sway('k_body', 'y', .9, .25, phase=.35, channel='pos').sway('k_body', 'z', 5, .5, phase=.1).sway('k_body', 'x', 3, .25, phase=.5).sway('k_body', 'x', 1.6, .5, channel='pos')
for s in 'lr':
    c.rot(TAIL[s][0], {0: (-16, 0, 0)}).rot(TAIL[s][1], {0: (-6, 0, 0)}).rot(TAIL[s][2], {0: (-10, 0, 0)}).rot(TAIL[s][3], {0: (-8, 0, 0)})
c.sway('g_hip', 'y', .7, .125, phase=.2, bias=-.25, channel='pos')
c.sway('g_body', 'z', 5, .25).sway('g_body', 'y', 7, .25, phase=.2).sway('g_body', 'x', 2.5, .125, phase=.4)
c.sway('g_brow', 'x', 3, .125, phase=.6).sway('g_jaw', 'x', 4, .125, phase=.3, bias=3)
c.sway('k_mouth', 'y', .12, .25, channel='scale')
gait(c, 'forward', duty=.25, lift=2.4, toe=34)

c = m.clip('run_back', 0.5, loop=True)
carry(c, .5, (15, 0, 0), hold((0, .6, -2.6), (10, 0, 0)), (0, .5, -5), (13, 0, 0), (26, 18), {**eyes(.6, -.2, 1.05, .8, 10, .8), **mouth(.8, 1.4), **lids(0)},
      gface(brow=(-4, 0, -3), lift=.4, x=-.6))
flutter(c, 1.3, .25, 1.3, .25)
c.sway('k_body', 'y', .9, .25, phase=.35, channel='pos').sway('k_body', 'z', 5, .5, phase=.1).sway('k_body', 'x', 3, .25, phase=.5)
for s in 'lr':
    c.rot(TAIL[s][0], {0: (24, 0, 0)}).rot(TAIL[s][1], {0: (14, 0, 0)}).rot(TAIL[s][2], {0: (12, 0, 0)})
c.sway('g_hip', 'y', .7, .125, phase=.2, bias=-.3, channel='pos')
c.sway('g_body', 'z', 6, .25).sway('g_body', 'y', 6, .25, phase=.2).sway('g_jaw', 'x', 3, .125, bias=2)
gait(c, 'back', duty=.25, lift=2.2)

c = m.clip('strafe_l', 0.5, loop=True)
carry(c, .5, (-3, 0, 11), hold((2.2, .4, 0), (0, 0, -9)), (6, -.5, 1), (0, -10, 15), (-14, -10, 14, 12), {**eyes(-1, 0, 1, .9, 6, .4), **mouth(.9, 1.2), **lids(.05)},
      gface(brow=(2, 0, 5), x=-.8))
flutter(c, 1.4, .25, 1.4, .25)
c.sway('k_body', 'y', .9, .25, phase=.35, channel='pos').sway('k_body', 'z', 4, .5, phase=.1).sway('k_body', 'x', 2, .25, phase=.5)
for s in 'lr':
    c.rot(TAIL[s][0], {0: (0, 0, 22)}).rot(TAIL[s][1], {0: (0, 0, 10)}).rot(TAIL[s][2], {0: (0, 0, 8)})
c.sway('g_hip', 'y', .7, .125, phase=.2, bias=-.3, channel='pos')
c.sway('g_body', 'z', 4, .25).sway('g_body', 'x', 3, .125, phase=.2).sway('g_jaw', 'x', 3, .125, bias=2)
gait(c, 'left', duty=.24, lift=2.2, axes=['xz', 'x'])
m.clip_from('strafe_r', 'strafe_l', mirror=True)
