# ================================================================ animation tools
ARM = {'r': (S_, E_, H_, 1), 'l': (SL, EL, HL, -1)}
FEET = ['foot_l1', 'foot_l2', 'foot_r1', 'foot_r2']
LIDS = ['lid1', 'lid2', 'lid3', 'lid4']
OPEN = {'l': 7.4 / 1.4, 'r': 7.4 / 2}                       # eyelid stretch that closes the eye
PROPS = ['prop_loaf']


def Rm(e):
    return rot3b(np.array([e], float))[0]


def Eu(M):
    return eulerb(M[None])[0]


def swing(a, b):
    """Smallest rotation that turns direction a into b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / max(1 + c, 1e-6)


def hand(sd, p, o=None, pole=None, elbow=None):
    """Put a hand's wrist at point p (torso coordinates) and turn the hand to o (Euler, torso frame; None follows the forearm).
    The stove pipes telescope when p is out of reach."""
    S, E, H, s = ARM[sd]
    p = np.array(p, float)
    a, b = E - S, H - E
    La, Lb = np.linalg.norm(a), np.linalg.norm(b)
    d = p - S
    D = max(np.linalg.norm(d), 1e-6)
    u = d / D
    far = max(0.0, D - (La + Lb - .15))
    near = max(D, abs(La - Lb) + .3)
    q = min(near, La + Lb - .15)
    x = (La * La - Lb * Lb + q * q) / (2 * q)
    h = np.sqrt(max(La * La - x * x, 0))
    pl = np.array(pole if pole is not None else (s * .9, -.45, .35), float)
    c = pl - (pl @ u) * u
    c = c / max(np.linalg.norm(c), 1e-6)
    e = u * x + c * h
    k = min(far * .4, 3.0)
    tip = u * q
    if elbow is not None:                                          # around an edge: the elbow is given, the forearm telescopes
        e = np.array(elbow, float) - S
        e = e / np.linalg.norm(e) * La
        k, tip = 0.0, d
    R1 = swing(a, e)
    Fw = swing(R1 @ b, tip - e) @ R1
    out = {'arm_' + sd: tuple(Eu(R1))}
    out['fore_' + sd] = dict(rot=tuple(Eu(R1.T @ Fw)), pos=tuple(R1.T @ (e / np.linalg.norm(e) * k)))
    miss = p - (S + e + e / np.linalg.norm(e) * k + Fw @ b)
    ho = np.zeros(3) if o is None else Eu(Fw.T @ Rm(o))
    out['hand_' + sd] = dict(rot=tuple(ho), pos=tuple(Fw.T @ miss))
    reach = Fw.T @ miss                                            # the inner pipe always runs from inside the forearm to the wrist
    v = b / Lb
    out['tele_' + sd] = dict(rot=tuple(Eu(swing(v, v * 4 + reach))), pos=tuple(reach))
    if np.linalg.norm(reach) > 7:
        print('  long reach', sd, np.round(np.linalg.norm(v * 4 + reach), 1), np.round(p, 1))
    return out


def face(lid=None, under=None, brow=None, look=None, door=None, mous=None, sad=None, tilt=None):
    """lid = how much of the eye is covered 0..1 (one number or (l, r)); under = cheek 0..1; brow = lift in units;
    sad = degrees, + pleading, - angry; look = pupils (yaw to his left, pitch up); door = jaw degrees; mous = curl of the moustache."""
    o = {}
    two = lambda v: v if isinstance(v, tuple) else (v, v)
    for i, sd in enumerate('lr'):
        s = 1 if sd == 'l' else -1
        if lid is not None:
            o['eyelid_' + sd] = dict(scale=(1, max(two(lid)[i] * OPEN[sd], .05), 1))
        if under is not None:
            o['underlid_' + sd] = dict(scale=(1, 1 + two(under)[i] * 5, 1))
        if brow is not None or sad is not None:
            o['brow_' + sd] = dict(rot=(0, 0, s * (two(sad)[i] if sad is not None else 0)), pos=(0, two(brow)[i] if brow is not None else 0, 0))
        if look is not None:
            o['pupil_' + sd] = (look[1], look[0], 0)
        if mous is not None:
            o['mous_' + sd] = (0, 0, -s * two(mous)[i])
    if door is not None:
        o['door'] = (-door, 0, 0)
    return o


def J(*ds, **kw):
    o = {}
    for d in ds + (kw,):
        for k, v in d.items():
            if isinstance(v, tuple):
                v = dict(rot=v)
            o[k] = {**o.get(k, {}), **v}
    return o


CORNERS = np.array([(sx * 15.2, 0, z) for sx in (-1, 1) for z in (-13.5, 11)])


def rock(x=0, y=0, z=0, up=0, dx=0, dz=0, pivot=None):
    """Tip the whole stove like a piece of furniture: the lowest corner stays on the floor.
    pivot = 'fl' 'fr' 'bl' 'br' keeps that foot exactly where it stands."""
    R, P = Rm((x, y, z)), np.array([0, 5.0, 0])
    q = (CORNERS - P) @ R.T + P
    o = np.array([dx, -q[:, 1].min() + up, dz], float)
    if pivot:
        i = {'bl': 1, 'fl': 0, 'br': 3, 'fr': 2}[pivot]
        o[[0, 2]] += (CORNERS[i] - q[i])[[0, 2]]
    return dict(body=dict(rot=(x, y, z), pos=tuple(o)))


def blink(c, *ts, hold=.05):
    for t in ts:
        for sd in 'lr':
            c.scale('eyelid_' + sd, [(t, 1, 'linear'), (t + .05, (1, OPEN[sd] * .98, 1), 'out_quad'), (t + .05 + hold, (1, OPEN[sd] * .98, 1), 'linear'),
                                     (t + .17 + hold, 1, 'in_out_sine')])


def hop(c, lid, t, h=3.0, turn=(8, 0, 6), dur=.22):
    """A stove lid jumps like a cap and lands with one small bounce."""
    k = np.array(turn, float)
    dur = min(dur, (c.length - t) / 1.46)
    c.pos(lid, [(t, (0, 0, 0), 'linear'), (t + dur * .42, (0, h, 0), 'out_quad'), (t + dur, (0, 0, 0), 'in_quad'), (t + dur * 1.22, (0, h * .18, 0), 'out_quad'),
                (t + dur * 1.45, (0, 0, 0), 'in_quad')])
    c.rot(lid, [(t, (0, 0, 0), 'linear'), (t + dur * .45, tuple(k), 'out_quad'), (t + dur, tuple(-k * .3), 'linear'), (t + dur * 1.45, (0, 0, 0), 'out_quad')])


def rattle(c, amp=1.0, freq=13, start=None, end=None, bones=LIDS):
    """Lids that boil: each with its own beat, never below the cooktop."""
    for i, l in enumerate(bones):
        f = freq * (1, 1.17, .87, 1.31)[i % 4]
        f = round(f * c.length) / c.length if c.loop else f

        def env(t, f=f):
            e = np.full_like(t, 1.0)
            if start is not None:
                e = e * np.clip((t - start) / .08, 0, 1)
            if end is not None:
                e = e * np.clip((end - t) / .08, 0, 1)
            return e
        a = amp if callable(amp) else (lambda t, a=amp: np.full_like(t, a))
        c.add(l, lambda t, f=f, i=i, env=env, a=a: np.stack([0 * t, a(t) * env(t) * np.abs(np.sin(np.pi * f * t + i)) ** 1.5 * .9 -
                                                            (0 if c.loop else 0), 0 * t], -1), 'pos')
        c.add(l, lambda t, f=f, i=i, env=env, a=a: np.stack([a(t) * env(t) * 5 * np.sin(2 * np.pi * f * t + i) - a(t) * env(t) * 0, 0 * t,
                                                            a(t) * env(t) * 5 * np.cos(np.pi * f * t * 2 + 2 * i)], -1))


def flames(c, per=.4, amp=.18):
    for i in (1, 2, 3):
        b = 'flame%d' % i
        n = max(1, round(c.length / (per * (1, .8, .9)[i - 1])))
        T = c.length / n
        c.add(b, lambda t, T=T, i=i: np.stack([-amp * .4 * np.sin(2 * np.pi * t / T + i), amp * np.sin(2 * np.pi * t / T + i) + amp * .5 * np.sin(4 * np.pi * t / T + 2 * i),
                                               -amp * .4 * np.sin(2 * np.pi * t / T + i)], -1), 'scale')
        c.add(b, lambda t, T=T, i=i: np.stack([0 * t, 0 * t, 6 * np.sin(2 * np.pi * t / T + 1.7 * i)], -1))


def noprop(c, *keep):
    for p in PROPS:
        if p not in keep:
            c.scale(p, {0: .01})
    return c


def stand(c):
    for f in FEET:
        c.plant([f], mode='slide', stretch=0)
    return c


def still_feet(c):
    for f in FEET:
        c.rot(f, {0: (0, 0, 0)}).pos(f, {0: (0, 0, 0)})
    return c


m.hold_l = HL_REST = (-19.4, 12.4, -12.6)
R0 = (25.6, 13.6, -8)
REST = J(hand('l', HL_REST, (0, -52, 0)), hand('r', R0, (0, 0, 0)))
m.pose('stand', REST)

def near_euler(e, prev):
    """The same rotation written so that it is closest to the previous one."""
    best = None
    for q in (e, np.array([e[0] + 180, 180 - e[1], e[2] + 180])):
        q = q - 360 * np.round((q - prev) / 360)
        if best is None or np.abs(q - prev).sum() < np.abs(best - prev).sum():
            best = q
    return best


def slerp_arms(c):
    """Arms turn along the shortest arc between their keys instead of channel by channel, so hands never swing through the body."""
    for b in ['%s_%s' % (n, s) for n in ('arm', 'fore', 'hand') for s in 'lr']:
        k = c.keys.get((b, 'rot'))
        if not k or len(k) < 2:
            continue
        T = sorted(k)
        K = [(t, Rm(k[t][0]), k[t][1]) for t in T]
        if c.loop and K[-1][0] < c.length - 1e-6:
            K.append((c.length, K[0][1], 'smooth'))
        D, prev = [], np.zeros(3)
        grid = np.unique(np.concatenate([np.linspace(0, c.length, int(c.length * 240) + 1), T]))
        for t in grid:
            i = max(0, min(len(K) - 2, int(np.searchsorted([q[0] for q in K], t + 1e-9)) - 1))
            (t0, A, _), (t1, B, e) = K[i], K[i + 1]
            x = float(np.clip((t - t0) / (t1 - t0), 0, 1))
            x = float(EASE['in_out_sine' if e in ('smooth', 'catmullrom') else e](np.array([x]))[0])
            Q = A.T @ B
            a = np.arccos(np.clip((np.trace(Q) - 1) / 2, -1, 1))
            if a > 1e-4:
                v = np.array([Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]]) / (2 * np.sin(a) + 1e-9)
                N = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
                M = A @ (np.eye(3) + np.sin(a * x) * N + (1 - np.cos(a * x)) * N @ N)
            else:
                M = B
            prev = near_euler(Eu(M), prev)
            D.append(prev)
        D = np.array(D)
        if np.abs(D[-1] - D[0]).max() > 170 or np.abs(D[-1]).max() > 200:
            print('  note: %s.%s ends wound up' % (c.name, b), D[0].round(), D[-1].round())
        del c.keys[(b, 'rot')]
        c.add(b, lambda t, g=grid, D=D: np.stack([np.interp(t, g, D[:, i]) for i in range(3)], -1))


# ================================================================ idle: cold, polite, a bit worried
c = m.clip('idle', 4.8, loop=True)
c.key(0, 'stand')
HUG = J(hand('l', (-17.6, 13.6, -13.6), (4, -62, 6)), hand('r', (23, 15, -9.5), (-3, 6, 5)))
c.key(2.15, 'stand').key(2.45, HUG, 'out_cubic').key(3.35, HUG).key(3.8, 'stand', 'in_out_sine')
c.sway('torso', 'y', .3, 2.4, channel='pos').sway('crown', 'y', .45, 2.4, phase=.12, channel='pos').sway('crown', 'x', .7, 2.4, phase=.1)
c.rot('body', [(0, (0, 0, 0)), (.9, (0, 0, .9)), (2.2, (0, 0, .7)), (2.6, (-1.2, 0, 0), 'out_quad'), (3.4, (-1.2, 0, 0)), (4.0, (0, 0, -.7)), (4.8, (0, 0, 0))])
c.rot('torso', [(0, (0, 0, 0)), (.55, (0, 0, 0)), (.95, (0, 5, 1), 'out_cubic'), (1.9, (0, 4.4, 1)), (2.3, (0, 0, 0)), (4.8, (0, 0, 0))])
c.shake('torso', (.5, 1.4, .9), freq=11, start=2.45, end=3.4, decay=1.2)
c.shake('crown', (.8, 0, 1.6), freq=12.5, start=2.5, end=3.45, decay=1.2).shake('body', (0, 0, .5), freq=11, start=2.45, end=3.3, decay=1.5)
c.key(0, face(look=(0, 0), brow=0, sad=0, under=0, door=0)).key(.5, face(look=(0, 0), brow=0, sad=0))
c.key(.62, face(look=(17, 3), brow=(.6, .2), sad=(0, 0)), 'out_quart').key(1.7, face(look=(16, 3), brow=(.6, .2), sad=0))
c.key(1.82, face(look=(-6, -4)), 'out_quart').key(2.4, face(look=(0, 0), brow=0, sad=0, under=0))
c.key(2.55, face(look=(0, -5), brow=.5, sad=14, under=.32), 'out_cubic').key(3.35, face(look=(0, -5), brow=.4, sad=13, under=.3)).key(3.75, face(look=(0, 0), brow=0, sad=0, under=0))
blink(c, .5, 1.78, 3.62)
c.rot('door', [(0, (0, 0, 0)), (2.4, (0, 0, 0)), (2.5, (-4, 0, 0)), (3.3, (-3, 0, 0)), (3.5, (0, 0, 0)), (4.8, (0, 0, 0))]).shake('door', (7, 0, 0), freq=12, start=2.5, end=3.4, decay=1)
c.sway('mous_l', 'z', 1.6, 2.4, phase=.2).sway('mous_r', 'z', -1.6, 2.4, phase=.2)
hop(c, 'lid2', 1.2, 1.6), hop(c, 'lid4', 3.95, 2.4), hop(c, 'lid1', 2.62, 1.0, (3, 0, 2), .16), hop(c, 'lid3', 2.75, 1.3, (4, 0, -3), .16)
flames(c), noprop(c), stand(c)

# ================================================================ run: a wardrobe walked from corner to corner, at full speed
T = .48


def gait(c, roll=8.5, yaw=16, up=1.7, lean=-3.5, ph=0.0):
    t2 = lambda t: 2 * np.pi * (t / c.length + ph)
    sh = lambda v, k=.35: np.sign(v) * np.abs(v) ** (1 - k)
    c.add('body', lambda t: np.stack([lean + 2.2 * np.sin(2 * t2(t) - .4), yaw * np.cos(t2(t) + .25), -roll * sh(np.sin(t2(t) + .62))], -1))
    c.add('body', lambda t: np.stack([.9 * np.sin(t2(t) + .62), 1.0 - up * np.sin(2 * t2(t) + .25), 0 * t], -1), 'pos')


c = m.clip('run', T, loop=True)
RUNP = J(hand('l', (-20.5, 14.5, -10), (0, -30, 0)), hand('r', (26, 16.5, -7), (-24, 0, 3)))
c.key(0, RUNP)
gait(c)
w = 2 * np.pi / T
c.add('torso', lambda t: np.stack([1.6 * np.sin(2 * w * t - 1.1), -5 * np.cos(w * t - .25), 3.0 * np.sin(w * t + .1)], -1))
c.add('torso', lambda t: np.stack([0 * t, -.7 * np.sin(2 * w * t - .3), 0 * t], -1), 'pos')
c.add('crown', lambda t: np.stack([1.5 * np.sin(2 * w * t - 1.8), -3 * np.cos(w * t - .7), 2.6 * np.sin(w * t - .5)], -1))
c.sway('arm_l', 'x', 13, T, phase=.05).sway('arm_l', 'z', 6, T / 2, phase=.2, bias=-4).sway('fore_l', 'x', 9, T, phase=.18)
c.sway('arm_r', 'x', 7, T, phase=.55).sway('hand_r', 'x', 5, T / 2, phase=.3).sway('hand_r', 'z', 4, T, phase=.2)
for i, (l, p) in enumerate(zip(LIDS, (.10, .16, .60, .66))):
    c.add(l, lambda t, p=p, i=i: np.stack([0 * t, (1.9, 2.4, 2.4, 3.0)[i] * np.clip(np.sin(2 * w * (t - p * T)), 0, 1) ** .8, 0 * t], -1), 'pos')
    c.add(l, lambda t, p=p, i=i: np.stack([7 * np.sin(2 * w * (t - p * T)), 0 * t, (6, -8, 8, -9)[i] * np.sin(w * (t - p * T))], -1))
c.key(0, face(look=(0, 2), brow=.4, sad=5, under=.15))
c.sway('door', 'x', 5, T / 2, phase=.35, bias=-6)
c.sway('brow_l', 'y', .5, T / 2, phase=.2, channel='pos').sway('brow_r', 'y', .5, T / 2, phase=.27, channel='pos')
flames(c, .24, .22), noprop(c)
for f, p in zip(('foot_r1', 'foot_r2', 'foot_l1', 'foot_l2'), (0, .06, .5, .56)):
    c.step([f], phase=p, duty=.40, lift=3.2, mode='slide', toe=20)

c = m.clip_from('run_back', 'run', reverse=True)
c.sway('body', 'x', 0, T, bias=3).sway('torso', 'x', 0, T, bias=5).sway('crown', 'x', 0, T, bias=2)
c.sway('pupil_l', 'y', 0, T, bias=14).sway('pupil_r', 'y', 0, T, bias=14).sway('brow_l', 'z', 0, T, bias=8)

# strafe: front corners, back corners, front corners ...
c = m.clip('strafe_l', T, loop=True)
c.key(0, J(hand('l', (-24, 19, -8), (10, 20, 40), (-.3, -1, .3)), hand('r', (25, 15.5, -8), (-8, 0, 8))))
c.add('body', lambda t: np.stack([-1 + 5.5 * np.sin(w * t + .5), 6 * np.cos(w * t), 5 + 2.5 * np.sin(2 * w * t)], -1))
c.add('body', lambda t: np.stack([.8 * np.sin(2 * w * t), 1.1 - 1.2 * np.sin(2 * w * t + .2), 0 * t], -1), 'pos')
c.add('torso', lambda t: np.stack([-2.6 * np.sin(w * t), 0 * t, -2.5 * np.sin(2 * w * t - .9)], -1))
c.add('crown', lambda t: np.stack([-1.6 * np.sin(w * t - .5), 0 * t, -2.4 * np.sin(2 * w * t - 1.5) - 1.5], -1))
c.sway('arm_l', 'z', 9, T / 2, phase=.1).sway('fore_l', 'x', 8, T / 2, phase=.25).sway('arm_r', 'z', 5, T / 2, phase=.5).sway('hand_r', 'z', 5, T / 2, phase=.35)
for i, (l, p) in enumerate(zip(LIDS, (.12, .55, .18, .62))):
    c.add(l, lambda t, p=p, i=i: np.stack([0 * t, (1.6, 2, 2, 2.6)[i] * np.clip(np.sin(w * (t - p * T)), 0, 1), 0 * t], -1), 'pos')
    c.add(l, lambda t, p=p, i=i: np.stack([(6, -6, 7, -7)[i] * np.sin(w * (t - p * T)), 0 * t, 6 * np.sin(w * (t - p * T))], -1))
c.key(0, face(look=(18, 0), brow=.3, sad=(4, 8), under=.1))
c.sway('door', 'x', 4, T / 2, phase=.3, bias=-5)
flames(c, .24, .22), noprop(c)
for f, p in zip(('foot_l1', 'foot_r1', 'foot_l2', 'foot_r2'), (0, .06, .5, .56)):
    c.step([f], phase=p, duty=.42, lift=2.6, direction='left', cycles=2, mode='slide', toe=8)
c = m.clip('strafe_r', T, loop=True)
c.key(0, J(hand('l', (-21, 15, -11), (0, -34, 0)), hand('r', (27.5, 16.5, -7), (-6, 0, -14))))
c.add('body', lambda t: np.stack([-1 + 5.5 * np.sin(w * t + .5), -6 * np.cos(w * t), -5 - 2.5 * np.sin(2 * w * t)], -1))
c.add('body', lambda t: np.stack([-.8 * np.sin(2 * w * t), 1.1 - 1.2 * np.sin(2 * w * t + .2), 0 * t], -1), 'pos')
c.add('torso', lambda t: np.stack([-2.6 * np.sin(w * t), 0 * t, 2.5 * np.sin(2 * w * t - .9)], -1))
c.add('crown', lambda t: np.stack([-1.6 * np.sin(w * t - .5), 0 * t, 2.4 * np.sin(2 * w * t - 1.5) + 1.5], -1))
c.sway('arm_l', 'z', 7, T / 2, phase=.1).sway('fore_l', 'x', 8, T / 2, phase=.25).sway('arm_r', 'z', 6, T / 2, phase=.5).sway('hand_r', 'z', 5, T / 2, phase=.35)
for i, (l, p) in enumerate(zip(LIDS, (.12, .55, .18, .62))):
    c.add(l, lambda t, p=p, i=i: np.stack([0 * t, (1.6, 2, 2, 2.6)[i] * np.clip(np.sin(w * (t - p * T)), 0, 1), 0 * t], -1), 'pos')
    c.add(l, lambda t, p=p, i=i: np.stack([(6, -6, 7, -7)[i] * np.sin(w * (t - p * T)), 0 * t, -6 * np.sin(w * (t - p * T))], -1))
c.key(0, face(look=(-18, 0), brow=.3, sad=(8, 4), under=.1))
c.sway('door', 'x', 4, T / 2, phase=.3, bias=-5)
flames(c, .24, .22), noprop(c)
for f, p in zip(('foot_r1', 'foot_l1', 'foot_r2', 'foot_l2'), (0, .06, .5, .56)):
    c.step([f], phase=p, duty=.42, lift=2.6, direction='right', cycles=2, mode='slide', toe=8)


# ---------------------------------------------------------------- things that leave the stove for a moment
def world(c, bone, ts):
    b = m[bone]
    return c._world(b.parent.name, ts), np.array(b.pivot), np.array(b.rot)


def toss(c, lid, t0, t1, h, rx=170, rz=40, side=(0, 0)):
    """The lid flies in a true arc through the world and lands where its hole is by then."""
    def path(t):
        P, pv, _ = world(c, lid, t)
        E = c._world(m[lid].parent.name, np.array([t0, t1]))
        a, b = (E[0] @ np.append(pv, 1))[:3], (E[1] @ np.append(pv, 1))[:3]
        x = np.clip((t - t0) / (t1 - t0), 0, 1)
        w = a + (b - a) * x[:, None]
        w[:, 1] += 4 * h * x * (1 - x)
        w[:, 0] += side[0] * np.sin(np.pi * x)
        w[:, 2] += side[1] * np.sin(np.pi * x)
        loc = np.einsum('nij,nj->ni', np.linalg.inv(P), np.concatenate([w, np.ones((len(t), 1))], 1))[:, :3] - pv
        return np.where(((t > t0) & (t < t1))[:, None], loc, 0), x
    c.add(lid, lambda t: path(t)[0], 'pos')
    c.add(lid, lambda t: np.stack([rx * np.sin(np.pi * path(t)[1]), 0 * t, rz * np.sin(2 * np.pi * path(t)[1])], -1))


def track(c, bone, keys, tail=True):
    """From the first key on the bone lives in the world: keys = [(t, (x,y,z), (rx,ry,rz)), ...]; (x,y,z) None = where it is."""
    T0 = keys[0][0]

    def solve(t):
        P, pv, br = world(c, bone, t)
        p0 = (c._world(m[bone].parent.name, np.array([T0]))[0] @ np.append(pv, 1))[:3]
        KT = np.array([k[0] for k in keys])
        KP = np.array([p0 if k[1] is None else k[1] for k in keys], float)
        KR = np.array([k[2] for k in keys], float)
        w = np.stack([np.interp(t, KT, KP[:, i]) for i in range(3)], -1)
        r = np.stack([np.interp(t, KT, KR[:, i]) for i in range(3)], -1)
        loc = np.einsum('nij,nj->ni', np.linalg.inv(P), np.concatenate([w, np.ones((len(t), 1))], 1))[:, :3] - pv
        R = np.einsum('nji,njk->nik', P[:, :3, :3], rot3b(r))
        on = (t >= T0)[:, None]
        return np.where(on, loc, 0), np.where(on, eulerb(R) - br, 0)
    c.add(bone, lambda t: solve(t)[0], 'pos').add(bone, lambda t: solve(t)[1])


def rocker(c, fn):
    """fn(t) -> x, y, z, up, dx, dz (scalars): the stove rocks on its corners, always touching the floor unless up > 0."""
    def run(t):
        q = [rock(*fn(float(u))[:3], up=fn(float(u))[3], dx=fn(float(u))[4], dz=fn(float(u))[5])['body'] for u in np.atleast_1d(t)]
        return np.array([e['rot'] for e in q]), np.array([e['pos'] for e in q])
    c.add('body', lambda t: run(t)[0]).add('body', lambda t: run(t)[1], 'pos')


def pulses(ts, tau=.045):
    return lambda t: sum(np.where(t >= a, np.exp(-np.clip(t - a, 0, None) / tau), 0.0) for a in ts)


def flight(c, bone, t0, t1, a, b, h, r0=(0, 0, 0), r1=(0, 0, 0)):
    """A thing thrown from a to b, both ('bone', bind point) or None for its own place; it turns from r0 to r1 on the way."""
    pv = np.array(m[bone].pivot)

    def path(t):
        P, _, _ = world(c, bone, t)
        ends = []
        for q, T_ in ((a, t0), (b, t1)):
            who, pt = q if q else (m[bone].parent.name, pv)
            ends.append((c._world(who, np.array([T_]))[0] @ np.append(np.array(pt, float), 1))[:3])
        x = np.clip((t - t0) / (t1 - t0), 0, 1)
        w = ends[0] + (ends[1] - ends[0]) * x[:, None]
        w[:, 1] += 4 * h * x * (1 - x)
        loc = np.einsum('nij,nj->ni', np.linalg.inv(P), np.concatenate([w, np.ones((len(t), 1))], 1))[:, :3] - pv
        return np.where(((t >= t0) & (t <= t1))[:, None], loc, 0), x
    c.add(bone, lambda t: path(t)[0], 'pos')
    c.add(bone, lambda t: np.where((t < t0)[:, None], 0, np.array(r0) + (np.array(r1, float) - r0) * path(t)[1][:, None]))


# ================================================================ air, land, dodge
c = m.clip('air', .8, loop=True)
c.key(0, J(hand('l', (-27, 27, -9), (50, 10, 38), (-.8, .5, .2)), hand('r', (27, 22, -5), (12, 0, -22)), face(lid=.02, brow=1.0, sad=12, look=(0, -15), door=14, mous=10),
           body=dict(rot=(-5, 0, 2), pos=(0, 1, 0)), crown=dict(rot=(0, 0, 0), pos=(0, .9, 0))))
c.sway('body', 'x', 2.5, .8).sway('body', 'z', 2.5, .8, phase=.25)
c.sway('arm_l', 'z', 16, .4).sway('fore_l', 'z', 14, .4, phase=.15).sway('hand_l', 'x', 14, .4, phase=.3).sway('arm_r', 'z', 9, .4, phase=.5).sway('hand_r', 'x', 6, .4, phase=.2)
for i, l in enumerate(LIDS):                                                       # weightless
    c.sway(l, 'y', .7, .8, phase=.2 * i, bias=(2.2, 3.0, 2.6, 3.6)[i], channel='pos').sway(l, 'x', 9, .8, phase=.23 * i).sway(l, 'z', 9, .8, phase=.23 * i + .25)
for i, f in enumerate(FEET):
    c.sway(f, 'x', 22, .4, phase=.5 * (i in (0, 3)), bias=-14).sway(f, 'y', .5, .4, phase=.5 * (i in (0, 3)), bias=-1.2, channel='pos')
c.sway('door', 'x', 5, .4)
flames(c, .4, .2), noprop(c)

c = m.clip('land', .45)
CRUSH = J(hand('l', (-27, 9, -9), (0, 20, 0), (-1, .4, .2)), hand('r', (27.5, 14, -8), (-12, 0, -10)), face(lid=.8, under=.6, brow=-1.2, sad=-6, door=16, mous=-10),
          torso=dict(rot=(-3, 0, 1.5), pos=(0, -2.4, 0)), crown=dict(rot=(-2, 0, -2), pos=(0, -1.6, 0)))
c.key(0, CRUSH, amount=.25).key(.05, CRUSH, 'out_quad').key(.10, CRUSH, 'linear', amount=.9)
c.key(.22, J(hand('l', (-23, 15, -11), (0, -30, 0)), hand('r', (25.4, 15.6, -8), (-3, 0, 3)), face(lid=.1, under=0, brow=.7, sad=8, door=0, mous=6),
             torso=dict(rot=(1.5, 0, -1), pos=(0, .9, 0)), crown=dict(rot=(1, 0, 1.4), pos=(0, 1.0, 0))), 'in_out_sine')
c.key(.45, J(REST, face(under=0, brow=0, sad=0, door=0, mous=0), torso=dict(rot=(0, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(0, 0, 0), pos=(0, 0, 0)),
             eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
for l, t, h in zip(LIDS, (.03, .05, .04, .02), (4, 5.5, 5, 7)):
    hop(c, l, t, h, (14, 0, 10 if l != 'lid3' else -12), .26)
c.mark('hit', .05)

c = m.clip('dodge', .6)
c.key(0, J(REST, rock(), torso=dict(rot=(0, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(0, 0, 0), pos=(0, 0, 0))))
c.key(.09, J(rock(4, -8, 7), hand('l', (-21, 10, -12), (0, -40, 0)), hand('r', (25, 15, -5), (18, 0, -6)), face(lid=.45, under=.5, brow=-.6, sad=-14, door=0),
             torso=dict(rot=(0, -6, 3), pos=(0, -2, 0)), crown=dict(rot=(0, 0, 3), pos=(0, -1, 0))), 'out_cubic')
c.key(.24, J(rock(-13, 24, -19, up=7), hand('l', (-28, 27, -8), (40, 10, 40), (-1, .4, .2)), hand('r', (27, 17, -10), (-48, 0, -6)), face(lid=.05, under=0, brow=1.2, sad=14, door=22),
             torso=dict(rot=(-3, 8, -4), pos=(0, 1, 0)), crown=dict(rot=(0, 0, -5), pos=(0, 1.4, 0))), 'out_quad')
c.key(.38, J(rock(-5, 12, -12), hand('l', (-24, 17, -12), (10, -20, 10)), hand('r', (26, 13, -9), (-20, 0, -2)), face(lid=.9, under=.7, brow=-1, sad=0, door=6),
             torso=dict(rot=(-4, 3, -3), pos=(0, -2.2, 0)), crown=dict(rot=(-2, 0, -3), pos=(0, -1.5, 0))), 'in_quad')
c.key(.48, J(rock(1, 3, 6), hand('l', (-20, 14, -12.6), (0, -48, 0)), hand('r', R0, (4, 0, 2)), torso=dict(rot=(1, 0, 2), pos=(0, .4, 0)), crown=dict(rot=(0, 0, 3), pos=(0, .5, 0))), 'out_sine')
c.key(.6, J(REST, rock(), face(under=0, brow=0, sad=0, door=0), torso=dict(rot=(0, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(0, 0, 0), pos=(0, 0, 0)),
            eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
for l, t, h in zip(LIDS, (.14, .12, .15, .11), (5, 7, 6, 9)):
    toss(c, l, t, t + .32, h, 60, 30)
for f in FEET:
    c.rot(f, [(0, (0, 0, 0)), (.24, (-30, 0, 0)), (.36, (0, 0, 0))]).pos(f, [(0, (0, 0, 0)), (.24, (0, -.8, 0)), (.36, (0, 0, 0))])
noprop(c)

# ================================================================ popcorn: hold the lid down, then lift it like a hat
PRESS = J(hand('l', (-9.2, 39.6, -6.6), (6, -86, 0), elbow=(-22, 32.4, -6.4)), hand('r', (24.5, 13, -8.5), (-3, 0, 1)))
c = m.clip('charge', 2.4, loop=True)
heat = lambda t: np.full_like(np.asarray(t, float), .4)               # a low simmer; KafelClient.pose adds the boiling with the share of popcorn in the pot
c.key(0, PRESS).key(0, face(look=(0, 12), lid=(.3, .36), under=.3, brow=.2, sad=-6)).key(1.2, face(look=(0, 14), lid=(.42, .5), under=.6, brow=-.7, sad=-16)).key(2.2, face(look=(0, 14), lid=(.42, .5), under=.6, brow=-.7, sad=-16))
q = lambda f: round(f * 2.4) / 2.4 * 2 * np.pi
c.add('torso', lambda t: np.stack([.9 * heat(t) * np.sin(q(9.6) * t) - 1.5 * heat(t), 1.2 * heat(t) * np.sin(q(7.1) * t), 2.1 * heat(t) * np.sin(q(12.1) * t)], -1))
c.add('torso', lambda t: np.stack([.5 * heat(t) * np.sin(q(12.1) * t + 1), -.6 * heat(t) + .4 * heat(t) * np.abs(np.sin(q(6) * t)), 0 * t], -1), 'pos')
c.add('torso', lambda t: np.stack([.03 * heat(t), -.01 * heat(t), .03 * heat(t)], -1), 'scale')
c.add('crown', lambda t: np.stack([1.2 * heat(t) * np.sin(q(10.4) * t), 0 * t, 2.8 * heat(t) * np.sin(q(12.1) * t - .9)], -1))
c.add('crown', lambda t: np.stack([0 * t, 1.6 * heat(t) * np.abs(np.sin(q(6) * t)) ** 2, 0 * t], -1), 'pos')
rattle(c, lambda t: 2.6 * heat(t) ** 1.3, 9, bones=['lid2', 'lid3', 'lid4'])
rattle(c, lambda t: 1.1 * heat(t) ** 1.3, 9, bones=['lid1'])
c.add('hand_l', lambda t: np.stack([10 * heat(t) * np.abs(np.sin(q(4.5) * t)), 0 * t, 5 * heat(t) * np.sin(q(9) * t)], -1))
c.add('arm_r', lambda t: np.stack([1.6 * heat(t) * np.sin(q(12.1) * t), 0 * t, 1.6 * heat(t) * np.sin(q(11) * t)], -1))
c.add('door', lambda t: np.stack([-9 * heat(t) * np.abs(np.sin(q(7.5) * t)), 0 * t, 0 * t], -1))
for sd, s in (('l', 1), ('r', -1)):
    c.add('mous_' + sd, lambda t, s=s: np.stack([0 * t, 0 * t, 8 * s * heat(t) * np.sin(q(8.3) * t)], -1))
flames(c, .2, .28)
c.mark('full', 1.2)

c = m.clip('primary', .98)
B = [.09 + .1 * i for i in range(7)]
b = pulses(B)
UP = J(hand('l', (-19, 47.5, -8), (-6, -84, 30), elbow=(-24.5, 29, -6)), hand('r', (26.5, 12.4, -7), (-6, 0, -7)))
c.key(0, PRESS).key(0, J(face(look=(0, 14), lid=.4, under=.6, brow=-.7, sad=-16, door=0, mous=0), torso=dict(rot=(-2, 0, 0), pos=(0, -1.2, 0)), crown=dict(rot=(0, 0, 0), pos=(0, 0, 0))))
c.key(.045, J(face(under=.8, brow=-1.2, sad=-18), torso=dict(rot=(-4, 0, 0), pos=(0, -2.2, 0)), crown=dict(rot=(-1, 0, 0), pos=(0, -1.4, 0))), 'out_quad')
c.key(.09, UP, 'in_quad').key(.13, UP, 'out_quad', amount=1.02).key(.72, UP)
c.key(.10, J(face(look=(0, 6), lid=.0, under=.45, brow=1.3, sad=4, mous=12), torso=dict(rot=(2.5, 0, 0), pos=(0, .4, 0)), crown=dict(rot=(1.5, 0, 0), pos=(0, .8, 0))), 'in_quad')
c.key(.70, J(face(look=(0, 6), lid=.05, under=.5, brow=1.2, sad=4, mous=12), torso=dict(rot=(3, 0, 0), pos=(0, .2, 0)), crown=dict(rot=(1, 0, 0), pos=(0, .5, 0))))
c.key(.82, J(PRESS, face(look=(0, 0), lid=.7, under=.4, brow=-.5, sad=0, mous=-6), torso=dict(rot=(-2, 0, 0), pos=(0, -1.6, 0)), crown=dict(rot=(-1.5, 0, 0), pos=(0, -1, 0))), 'in_quad')
c.key(.98, J(REST, face(under=0, brow=0, sad=0, door=0, mous=0, look=(0, 0)), torso=dict(rot=(0, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(0, 0, 0), pos=(0, 0, 0)),
             eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
c.pos('lid1', [(0, (0, 0, 0)), (.05, (0, 0, 0)), (.09, (-9.6, 7, -1.4), 'in_quad'), (.13, (-10.4, 8.2, -1.6), 'out_quad'), (.72, (-10, 7.6, -1.6)), (.82, (0, 0, 0), 'in_quad'), (.98, (0, 0, 0))])
c.rot('lid1', [(0, (0, 0, 0)), (.05, (0, 0, 0)), (.09, (0, 0, 30), 'in_quad'), (.72, (0, 0, 32)), (.82, (0, 0, 0), 'in_quad'), (.98, (0, 0, 0))])
c.add('torso', lambda t: np.stack([3.0 * b(t), 0 * t, 1.3 * b(t) * np.sin(t * 50)], -1)).add('torso', lambda t: np.stack([0 * t, -1.7 * b(t), .7 * b(t)], -1), 'pos')
c.add('crown', lambda t: np.stack([2.2 * b(t - .012), 0 * t, 1.4 * b(t) * np.cos(t * 43)], -1)).add('crown', lambda t: np.stack([0 * t, -.9 * b(t), 0 * t], -1), 'pos')
c.add('door', lambda t: np.stack([-16 * b(t), 0 * t, 0 * t], -1))
c.add('arm_l', lambda t: np.stack([0 * t, 0 * t, -5 * b(t - .02)], -1)).add('arm_r', lambda t: np.stack([4 * b(t - .02), 0 * t, 2 * b(t - .02)], -1))
for i, l in enumerate(LIDS[1:]):
    c.add(l, lambda t, i=i: np.stack([0 * t, (3.2, 2.6, 4)[i] * pulses(B[i % 2::2], .06)(t) * np.clip((t - .09) / .02, 0, 1), 0 * t], -1), 'pos')
    c.add(l, lambda t, i=i: np.stack([12 * b(t) * np.sin(41 * t + i), 0 * t, 12 * b(t) * np.cos(37 * t + 2 * i)], -1))
for t in B:
    c.mark('fire' if t == B[0] else 'pop', t)
c.mark('clack', .82)

# ================================================================ secondary: a loaf from the peel, like coal in reverse
c = m.clip('secondary', .5)
c.key(0, J(REST, torso=(0, 0, 0), crown=(0, 0, 0)))
c.key(.12, J(hand('r', (26, 24, 1), (62, 6, -10), (1, .3, .8)), hand('l', (-21, 20, -14), (10, -20, 0)), face(look=(-8, 4), lid=(.1, .3), under=.2, brow=(.8, .2), sad=-6, mous=8, door=0),
             torso=(7, -17, 0), crown=(2, -4, 0)), 'out_cubic')
c.key(.15, J(hand('r', (26, 24.4, 2), (68, 6, -10), (1, .3, .8)), torso=(8, -19, 0)), 'linear')
c.key(.172, J(hand('r', (24.5, 24, -7), (22, 6, -4), (1, .4, .6))), 'in_sine').key(.196, J(hand('r', (22.5, 24, -12), (-22, 7, 0), (1, .5, .4))), 'linear')
c.key(.22, J(hand('r', (21, 25, -15), (-62, 8, 4), (1, .5, .3)), hand('l', (-27, 15, -3), (0, 26, 0)), face(look=(0, 4), lid=.05, under=.3, brow=1, sad=2, door=14),
             torso=(-10, 17, 0), crown=(-3, 4, 0)), 'in_quad')
c.key(.28, J(hand('r', (20, 20, -17), (-96, 8, 6), (1, .3, .3)), torso=(-12, 20, 0), crown=(-4, 5, 0)), 'out_quad')
c.key(.36, J(hand('r', (22.4, 17, -14.4), (-66, 6, 4), (.8, 0, .3))), 'in_sine').key(.43, J(hand('r', (24.6, 14.4, -10), (-28, 2, 2), (.8, -.3, .3))), 'linear')
c.key(.5, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=(0, 0, 0), crown=(0, 0, 0),
            eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
c.scale('prop_loaf', [(0, .01), (.01, .3, 'linear'), (.08, 1.12, 'out_quad'), (.12, 1, 'linear'), (.194, 1, 'linear'), (.195, .01, 'hold'), (.5, .01)])
hop(c, 'lid2', .2, 2.6), hop(c, 'lid3', .22, 2), hop(c, 'lid4', .19, 3.4)
c.mark('fire', .195)

# reload: a new loaf is done. The lid rings like a kitchen timer, he peeks into his own mouth
c = m.clip('reload', 1.0)
c.key(0, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=dict(rot=(0, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(0, 0, 0), pos=(0, 0, 0))))
hop(c, 'lid2', .02, 6, (30, 0, 14), .26), hop(c, 'lid4', .1, 2.4), hop(c, 'lid1', .14, 1)
c.key(.14, J(face(lid=.0, brow=1.4, sad=6, look=(0, 0)), torso=dict(rot=(2, 0, 0), pos=(0, .6, 0)), crown=dict(rot=(1, 0, 0), pos=(0, .6, 0))), 'out_back')
c.key(.36, J(hand('l', (-14, 12, -17), (-20, -60, 0)), face(look=(0, -17), brow=.8, sad=10, door=46, mous=10), torso=dict(rot=(-5, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(-4, 0, 0), pos=(0, 0, 0))), 'out_cubic')
c.key(.62, J(hand('l', (-14, 12.4, -17), (-20, -60, 0)), face(look=(0, -17), under=.5, brow=.9, sad=8, door=42, mous=16), torso=dict(rot=(-4, 0, 0), pos=(0, .7, 0)), crown=dict(rot=(-4, 0, 0), pos=(0, 0, 0))))
c.key(.72, J(face(look=(0, 0), under=.7, brow=.4, sad=4, door=0, mous=12), torso=dict(rot=(0, 0, 0), pos=(0, -1, 0)), crown=dict(rot=(1, 0, 0), pos=(0, -.7, 0))), 'in_quad')
c.key(1.0, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=dict(rot=(0, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(0, 0, 0), pos=(0, 0, 0)),
             eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
c.shake('door', (9, 0, 0), freq=13, start=.72, end=.95)
c.mark('ding', .04).mark('clack', .72)

# ================================================================ a1 smoke: breathe in with the whole house, blow it out of the hat
Z = dict(rot=(0, 0, 0), pos=(0, 0, 0))
c = m.clip('a1', .95)
c.key(0, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z))
c.key(.30, J(hand('l', (-26, 20, -7), (20, 20, 10)), hand('r', (27.5, 18, -5), (10, 0, -8)), face(look=(0, 14), lid=.0, brow=1.5, sad=8, door=38, mous=16),
             torso=dict(rot=(9, 0, 0), pos=(0, .6, 0)), crown=dict(rot=(4, 0, 0), pos=(0, 1.6, 0))), 'out_cubic')
c.key(.38, J(face(lid=.95, under=.8, brow=-1.2, sad=-12, door=0, mous=-14), torso=dict(rot=(10, 0, 0), pos=(0, .2, 0)), crown=dict(rot=(3, 0, 0), pos=(0, 1.2, 0))), 'in_quad')
c.key(.46, J(hand('l', (-27, 12.5, -8), (-6, 20, 0), (-1, .3, .3)), hand('r', (27, 16.5, -8), (-10, 0, -3)), torso=dict(rot=(-13, 0, 0), pos=(0, -2.6, 0)), crown=dict(rot=(-9, 0, 0), pos=(0, -2, 0))), 'in_quad')
c.key(.58, J(face(lid=.9, under=.8, brow=-.9, sad=-8), torso=dict(rot=(-11, 0, 0), pos=(0, -1.8, 0)), crown=dict(rot=(-7, 0, 0), pos=(0, -1.2, 0))), 'out_quad')
c.key(.95, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z, eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
c.scale('torso', [(0, 1), (.32, (1.05, 1.02, 1.05), 'out_cubic'), (.40, (1.06, 1.0, 1.06)), (.47, (.97, .98, .97), 'in_quad'), (.7, 1, 'out_sine')])
for i, (b_, t) in enumerate((('chim1', .41), ('chim2', .445), ('chim3', .475))):          # the puff climbs the pipe like a lump in a throat
    c.scale(b_, [(0, 1), (.3, (.94, .97, .94)), (t - .035, (.94, 1, .94)), (t, (1.32, 1.02, 1.32), 'out_quad'), (t + .07, (.93, .98, .93), 'in_out_sine'), (t + .22, 1, 'out_sine')])
c.rot('chim2', [(0, (0, 0, 0)), (.3, (5, 0, 5)), (.48, (-9, 0, -12), 'in_quad'), (.95, (0, 0, 0), 'out_back')])
c.pos('cap', [(0, (0, 0, 0)), (.3, (0, -1.2, 0)), (.475, (0, -1.2, 0)), (.55, (0, 7, 0), 'out_quad'), (.72, (0, 0, 0), 'in_quad'), (.78, (0, 1, 0), 'out_quad'), (.84, (0, 0, 0), 'in_quad')])
c.rot('cap', [(0, (0, 0, 0)), (.47, (0, 0, 0)), (.56, (12, 40, -18), 'out_quad'), (.72, (-6, 0, 8), 'in_quad'), (.95, (0, 0, 0), 'out_sine')])
for i in (1, 2, 3):
    c.scale('flame%d' % i, [(0, 1), (.3, (.8, 1.5, .8), 'out_quad'), (.46, (1.2, .3, 1.2), 'in_quad'), (.95, 1, 'out_sine')])
hop(c, 'lid1', .47, 2), hop(c, 'lid2', .48, 3.4), hop(c, 'lid3', .5, 3), hop(c, 'lid4', .47, 4)
c.mark('fire', .48)

# ================================================================ a2: come up here, it is warm. Pat, pat
c = m.clip('a2', 1.15)
PAT = lambda y, z=0: hand('l', (-10.5, 40.6 + y, -1.5), (8 + z, -112, 0), elbow=(-22.5, 32.6 + y * .4, -6.6))
c.key(0, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z))
c.key(.20, J(PAT(5, 16), hand('r', (27, 15, -5), (4, 0, -9)), face(look=(8, 16), lid=.0, brow=1.4, sad=8, mous=14), torso=dict(rot=(5, 10, 2), pos=(0, .4, 0)), crown=dict(rot=(2, 2, 2), pos=(0, .4, 0))), 'out_cubic')
c.key(.29, J(PAT(0, -6), torso=dict(rot=(3, 9, 2), pos=(0, -1.2, 0)), crown=dict(rot=(1, 2, 1), pos=(0, -.8, 0))), 'in_quad')
c.key(.41, J(PAT(4.4, 14), torso=dict(rot=(5, 10, 2), pos=(0, .2, 0)), crown=dict(rot=(2, 2, 2), pos=(0, .2, 0))), 'out_quad')
c.key(.50, J(PAT(0, -6), torso=dict(rot=(3, 9, 2), pos=(0, -1.2, 0)), crown=dict(rot=(1, 2, 1), pos=(0, -.8, 0))), 'in_quad')
c.key(.60, J(PAT(1, 0), face(look=(4, 10), lid=.1, under=.5, brow=1.2, sad=10, mous=16), torso=dict(rot=(3, 6, 1), pos=(0, -.8, 0))), 'out_quad')
c.key(.76, J(hand('l', (-25, 24, -12), (34, 4, 30), (-1, 0, .3)), face(look=(0, 4), under=.65, brow=1.0, sad=10, mous=16), torso=dict(rot=(-5, 0, 0), pos=(0, -1.4, 0)), crown=dict(rot=(-4, 0, 0), pos=(0, -.6, 0))), 'out_cubic')
c.key(.90, J(hand('l', (-25, 23, -13), (26, 4, 34), (-1, 0, .3)), torso=dict(rot=(-5, 0, 0), pos=(0, -1.2, 0)), crown=dict(rot=(-3, 0, 0), pos=(0, -.5, 0))))
c.key(1.15, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z, eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
hop(c, 'lid4', .29, 2.2), hop(c, 'lid2', .3, 1.4), hop(c, 'lid4', .56, 1.8), hop(c, 'lid1', .5, 1)
c.mark('fire', .29).mark('pat', .29).mark('pat', .5)

c = m.clip('carry', 2.4, loop=True)
c.key(0, J(hand('l', (-24.6, 11.6, -7), (-10, -62, 0), (-1, .1, .5)), hand('r', (26.4, 17, -8.5), (-4, -10, 7)), face(look=(0, 5), lid=(.34, .4), under=.35, brow=1.1, sad=(-6, 6), mous=15, door=0),
           torso=dict(rot=(3, 0, -.9), pos=(0, .9, 0)), crown=dict(rot=(-2, 0, 2.2), pos=(0, .7, 0))))
c.sway('torso', 'y', .35, 1.2, channel='pos').sway('crown', 'y', .2, 1.2, phase=.1, channel='pos').sway('torso', 'y', 3, 2.4)
c.sway('hand_r', 'x', 2, 1.2).sway('mous_l', 'z', 3, 1.2, bias=0).sway('mous_r', 'z', -3, 1.2, bias=0)
c.sway('pupil_l', 'y', 7, 2.4, phase=.1, sharp=.7).sway('pupil_r', 'y', 7, 2.4, phase=.1, sharp=.7)
c.sway('door', 'x', 1.5, 1.2, bias=-1.5)
flames(c)

# ================================================================ a3: creeeeak ... CLACK
c = m.clip('a3', .95)
c.key(0, J(REST, rock(), face(look=(0, 0), under=0, brow=0, sad=0, mous=0), torso=Z, crown=Z))
WIND = J(rock(8, 0, 0, dz=1.5), hand('l', (-29, 24, -4), (20, 30, 30), (-1, .2, .4)), hand('r', (29, 20, -2), (24, 0, -20)), face(look=(0, -4), lid=.1, under=.35, brow=(.8, .4), sad=-20, mous=18),
         torso=dict(rot=(7, 0, 0), pos=(0, 1, 0)), crown=dict(rot=(5, 0, 0), pos=(0, 1.6, 0)))
c.key(.24, WIND, 'out_cubic').key(.32, WIND, 'linear', amount=1.07)
BITE = J(rock(-10, 0, 0, dz=-17), hand('l', (-24, 17, -17), (-10, -40, 0)), hand('r', (25, 15, -13), (-34, 0, 4)), face(look=(0, 0), lid=.9, under=.8, brow=-1.4, sad=-22, mous=-12),
         torso=dict(rot=(-5, 0, 0), pos=(0, -1.4, -2)), crown=dict(rot=(-5, 0, 0), pos=(0, -1.6, 0)))
c.key(.40, BITE, 'in_cubic').key(.52, J(rock(-8, 0, 0, dz=-15), hand('l', (-23, 16, -18), (-10, -34, 0)), hand('r', (24.4, 14.6, -14), (-36, 0, 6)), face(look=(0, 4), lid=.3, under=.6, brow=-1, sad=-18),
                                         torso=dict(rot=(-6, 0, 0), pos=(0, -1, -1)), crown=dict(rot=(-5, 0, 0), pos=(0, -1, 0))), 'out_quad')
c.key(.70, J(rock(3, 0, 2, dz=-5), torso=dict(rot=(2, 0, 0), pos=(0, .4, 0)), crown=dict(rot=(1, 0, 0), pos=(0, .4, 0))), 'in_out_sine')
c.key(.95, J(REST, rock(), face(look=(0, 0), under=0, brow=0, sad=0, mous=0), torso=Z, crown=Z, eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
c.rot('door', [(0, (0, 0, 0)), (.05, (-14, 0, 0), 'out_quad'), (.09, (-20, 0, 0)), (.14, (-46, 0, 0), 'out_quad'), (.18, (-54, 0, 0)), (.25, (-88, 0, 0), 'out_quad'), (.34, (-104, 0, 0)),
               (.395, (-60, 0, 0), 'in_quad'), (.41, (0, 0, 0), 'linear'), (.95, (0, 0, 0))])
c.shake('door', (11, 0, 0), freq=15, start=.42, end=.75).shake('torso', (0, 0, 2.6), freq=13, start=.40, end=.7).shake('crown', (0, 0, 3), freq=12, start=.40, end=.75)
for l, t, h in zip(LIDS, (.39, .40, .39, .38), (6, 8, 7, 10)):
    toss(c, l, t, t + .34, h, 120, 40)
for i in (1, 2, 3):
    c.scale('flame%d' % i, [(0, 1), (.3, (1.25, 1.5, 1.25), 'out_quad'), (.40, (1.3, .5, 1.3), 'in_quad'), (.7, 1, 'out_sine')])
still_feet(c), noprop(c)
c.mark('creak', .02).mark('hit', .40)

# ================================================================ ult: a table for eight, thump, and the best chair is dusted
c = m.clip('ult', 2.1)
c.key(0, J(REST, rock(), face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z))
c.key(.14, J(rock(-5, 0, 0), hand('l', (-24, 8, -14), (0, -10, 0)), hand('r', (25, 9, -12), (-14, 0, 2)), face(look=(0, -10), lid=.5, under=.5, brow=-.6, sad=-10),
             torso=dict(rot=(-7, 0, 0), pos=(0, -2.4, 0)), crown=dict(rot=(-4, 0, 0), pos=(0, -1.4, 0))), 'out_cubic')
LIFT = J(rock(9, 0, 0, dz=2), hand('l', (-21, 42, -10), (50, -14, -8), (-1, .1, .4)), hand('r', (22, 37, -9), (8, 0, -6), (1, .1, .4)), face(look=(0, 16), lid=.0, under=0, brow=1.6, sad=6, door=30, mous=14),
         torso=dict(rot=(8, 0, 0), pos=(0, 1.8, 0)), crown=dict(rot=(4, 0, 0), pos=(0, 2, 0)))
c.key(.40, LIFT, 'out_cubic').key(.52, LIFT, 'linear', amount=1.06)
SLAM = J(rock(-12, 0, 0, dz=-5), hand('l', (-17, 24, -24), (8, -14, 0), (-1, .6, .2)), hand('r', (21, 25, -21), (12, 0, 4), (1, .6, .2)), face(look=(0, -8), lid=.85, under=.8, brow=-1.4, sad=-16, door=0, mous=-12),
         torso=dict(rot=(-9, 0, 0), pos=(0, -2.8, -1)), crown=dict(rot=(-5, 0, 0), pos=(0, -2.2, 0)))
c.key(.62, SLAM, 'in_cubic').key(.72, SLAM, 'out_quad', amount=.88)
c.key(.92, J(rock(0, 8, 0), hand('l', (-20, 22, -15), (10, -20, 0)), hand('r', (25.6, 14, -8), (0, 0, 0)), face(look=(4, -8), lid=.1, under=.2, brow=.9, sad=10, mous=6), torso=dict(rot=(-4, 6, 0), pos=(0, 0, 0)), crown=dict(rot=(-3, 3, 0), pos=(0, .4, 0))), 'in_out_sine')
for i, t in enumerate((1.02, 1.14, 1.26, 1.38)):                                    # flick, flick, flick with the towel
    s = 1 if i % 2 == 0 else -1
    c.key(t, J(hand('l', (-11 - 8 * s, 18 + 2 * s, -21), (4, -26 + 44 * s, 26 * s), (-1, .1, .3)), face(look=(2, -14)), torso=dict(rot=(-10, 7 - 5 * s, 2 * s), pos=(0, -1, -1)), crown=dict(rot=(-5, 3, 0), pos=(0, 0, 0))), 'in_out_sine')
c.key(1.02, rock(-5, 6, 0)).key(1.38, rock(-5, 6, 0))
BOW = J(rock(-4, -4, 0), hand('l', (-24, 17, -15), (36, 24, 26), (-1, -.2, .3)), hand('r', (25, 15, -8), (-4, 0, 3)), face(look=(0, 2), lid=.2, under=.7, brow=1.2, sad=12, mous=18), torso=dict(rot=(-8, -5, 0), pos=(0, -1, 0)), crown=dict(rot=(-6, 0, 0), pos=(0, 0, 0)))
c.key(1.62, BOW, 'out_cubic').key(1.80, BOW, amount=.96)
c.key(2.1, J(REST, rock(), face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z, eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
c.shake('torso', (0, 0, 2.4), freq=12, start=.62, end=.95).shake('crown', (0, 0, 3), freq=11, start=.62, end=.98)
for l, t, h in zip(LIDS, (.61, .62, .61, .60), (8, 11, 9, 13)):
    toss(c, l, t, t + .4, h, 150, 40)
still_feet(c), noprop(c)
c.mark('table', .32).mark('fire', .32).mark('hit', .62)

# ================================================================ hit, stun
c = m.clip('hit', .36)
c.key(0, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z))
c.key(.06, J(hand('l', (-25, 17, -10), (14, -20, 10)), hand('r', (27, 15, -6), (12, 0, -10)), face(look=(6, 6), lid=(.95, .8), under=.8, brow=(-1.4, 1), sad=(-14, 12), door=20, mous=14),
             torso=dict(rot=(8, 5, 4), pos=(0, -.9, 1)), crown=dict(rot=(5, 0, 5), pos=(0, .9, 0))), 'out_quart')
c.key(.17, J(face(lid=.3, door=0), torso=dict(rot=(-3, -2, -2), pos=(0, .2, 0)), crown=dict(rot=(-2, 0, -3), pos=(0, -.6, 0))), 'in_out_sine')
c.key(.36, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z, eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
for l, t, h in zip(LIDS, (.03, .01, .05, .0), (2.4, 4.4, 3.2, 6)):
    hop(c, l, t, h, (16, 0, 14 if l != 'lid3' else -14), .2)
c.shake('door', (8, 0, 0), freq=16, start=.17, end=.34)

S2 = 1.6
c = m.clip('stun', S2, loop=True)
c.key(0, J(hand('l', (-25, 14.6, -8), (-30, 6, 0), (-1, .3, .2)), hand('r', (26, 14.8, -9), (-16, 6, -30), (1, .3, .2)), face(under=.25, brow=(.6, -.6), sad=(16, 10), door=52, mous=-14),
           torso=dict(rot=(-3, 0, 0), pos=(0, -1.4, 0)), crown=dict(rot=(-2, 0, 0), pos=(0, -.6, 0))))
w2 = 2 * np.pi / S2
circ = lambda a, ph, y=0: (lambda t: np.stack([a * np.sin(w2 * t - ph), 0 * t + y * np.sin(w2 * t - ph), a * np.cos(w2 * t - ph)], -1))
c.add('body', circ(2.6, 0)).add('torso', circ(5, .7, 3)).add('crown', circ(4.5, 1.5)).add('chim2', circ(7, 2.4)).add('cap', circ(8, 3.4))
c.sway('door', 'x', 10, S2 / 2, phase=.1).sway('hand_r', 'z', 7, S2, phase=.3).sway('arm_l', 'x', 9, S2, phase=.35).sway('fore_l', 'x', 8, S2, phase=.45)
for sd, k in (('l', 1), ('r', -1)):                                                 # the pupils chase each other
    c.add('pupil_' + sd, lambda t, k=k: np.stack([13 * np.sin(2 * w2 * t * k), 0 * t + 13 * np.cos(2 * w2 * t * k), 0 * t], -1))
c.scale('eyelid_l', [(0, (1, 1.8, 1)), (.9, (1, 2.8, 1)), (1.05, (1, 1.6, 1))]).scale('eyelid_r', [(0, (1, 1.6, 1)), (.5, (1, 2.0, 1)), (.65, (1, 1.2, 1))])
for i, l in enumerate(LIDS):                                                        # and the lids run a round of their own
    c.add(l, lambda t, i=i: np.stack([0 * t, 3.4 * np.clip(np.sin(w2 * t - i * np.pi / 2 + .4), 0, 1), 0 * t], -1), 'pos')
    c.add(l, lambda t, i=i: np.stack([12 * np.sin(w2 * t - i * np.pi / 2 - .6), 0 * t, 12 * np.cos(w2 * t - i * np.pi / 2 - .6)], -1))
flames(c, .8, .15), noprop(c), stand(c)

# ================================================================ death: totters like a wardrobe on the stairs, then falls flat on his face
c = m.clip('death', 2.7)
FLOOR = [(0, 22.5, -16.2), (-12, 8, -16.2), (12, 8, -15.6), (-12, 28, -15.4), (12, 28, -15.4), (17, 31, -14), (-17, 31, -14)]


def fall(x, z=0, y=0, up=0, dz=0):
    """Tips over the front edge; the front of the stove counts as ground contact too."""
    Rt, P = Rm((x, y, z)), np.array([0, 5.0, 0])
    q = np.concatenate([(CORNERS - P) @ Rt.T + P, (np.array(FLOOR, float) - P) @ Rt.T + P])
    front = (q[0] + q[2]) / 2
    return dict(body=dict(rot=(x, y, z), pos=(0, -q[:, 1].min() + up, -13.5 - front[2] + dz)))


c.key(0, J(REST, rock(), face(look=(0, 0), lid=.2, under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z))
c.key(.10, J(rock(9, 0, 3), hand('l', (-28, 25, -4), (40, 10, 30)), hand('r', (28, 20, -4), (22, 0, -16)), face(look=(0, 8), lid=.0, brow=1.6, sad=16, door=40, mous=14), torso=dict(rot=(8, 0, 2), pos=(0, 1, 0)), crown=dict(rot=(6, 0, 4), pos=(0, 1.6, 0))), 'out_cubic')
c.key(.42, J(rock(1, 6, 10), hand('l', (-29, 24, -9), (30, 10, 46)), hand('r', (27, 24, -10), (-10, 0, -26)), face(look=(-12, 2), lid=.1, brow=1.2, sad=18, door=12), torso=dict(rot=(0, 0, -5), pos=(0, 0, 0)), crown=dict(rot=(0, 0, -5), pos=(0, 0, 0))), 'in_out_sine')
c.key(.72, J(rock(0, -6, -11), hand('l', (-27, 29, -8), (40, 10, 30)), hand('r', (29, 18, -6), (8, 0, -34)), face(look=(12, 2), lid=.2, brow=.8, sad=20, door=24), torso=dict(rot=(-2, 0, 6), pos=(0, 0, 0)), crown=dict(rot=(-2, 0, 6), pos=(0, 0, 0))), 'in_out_sine')
c.key(1.0, J(rock(-14, 0, 0), hand('l', (-28, 27, -12), (50, 10, 34)), hand('r', (29, 22, -10), (-6, 0, -26)), face(look=(0, 12), lid=.45, brow=.4, sad=22, door=8, mous=-8), torso=dict(rot=(2, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(4, 0, 0), pos=(0, 0, 0))), 'in_out_sine')
c.key(1.16, J(fall(-19), torso=dict(rot=(3, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(4, 0, 0), pos=(0, 0, 0))), 'linear')
FLAT = J(hand('l', (-28, 24, -11.5), (84, 0, 24), (-1, .2, .1)), hand('r', (28.5, 17, -8), (0, 0, -20), (1, .1, .1)), face(look=(0, 0), lid=1.0, under=.4, brow=0, sad=10, door=0, mous=-16))
for t, a, u in ((1.24, -34, 0), (1.32, -58, 0), (1.40, -90, 0), (1.50, -83, 0), (1.60, -90, 0), (1.66, -88.6, 0), (1.72, -90, 0)):
    c.key(t, fall(a, up=u), 'linear' if t < 1.45 else ('out_quad' if a > -89 else 'in_quad'))
c.key(1.40, J(FLAT, torso=dict(rot=(0, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(-3, 0, 0), pos=(0, -1, 0))), 'in_quad')
c.key(1.52, J(torso=dict(rot=(0, 0, 0), pos=(0, .4, 0)), crown=dict(rot=(4, 0, 0), pos=(0, 1.6, 0))), 'out_quad').key(1.66, J(FLAT, torso=Z, crown=Z), 'in_quad').key(2.7, J(FLAT, torso=Z, crown=Z))
c.rot('chim1', [(0, (0, 0, 0)), (1.36, (0, 0, 0)), (1.44, (-14, 0, 0), 'out_quad'), (1.6, (-8, 0, 3))]).rot('chim2', [(0, (0, 0, 0)), (1.36, (0, 0, 0)), (1.46, (-20, 0, 6), 'out_quad'), (1.65, (-10, 0, 8))])
for n in 'abc':                                                                    # the quilt flies up and comes down on him like a blanket
    k = {'a': 1, 'b': .85, 'c': 1.15}[n]
    c.rot('quilt_%s1' % n, [(0, (0, 0, 0)), (1.1, (0, 0, 0)), (1.36, (-46 * k, 0, 0), 'in_out_sine'), (1.62, (-70 * k, 0, 0), 'out_quad'), (1.98, (9, 0, 0), 'in_quad'), (2.08, (0, 0, 0), 'out_quad'), (2.16, (6, 0, 0), 'in_quad')])
    c.rot('quilt_%s2' % n, [(0, (0, 0, 0)), (1.1, (0, 0, 0)), (1.40, (-22 * k, 0, 0)), (1.7, (12, 0, 0)), (2.04, (-10, 0, 0), 'in_out_sine'), (2.2, (0, 0, 0), 'out_quad')])
for i in (1, 2, 3):                                                                # the fire goes out while he is still standing
    c.scale('flame%d' % i, [(0, 1), (.12, (1.3, 1.5, 1.3), 'out_quad'), (.4, (.8, .6, .8)), (.55, (.9, .8, .9)), (1.3, (.4, .25, .4)), (1.42, .01, 'in_quad')])
for l, t, h in zip(LIDS[1:3], (.09, .08), (9, 7)):
    toss(c, l, t, t + .36, h, 100, 30)
y0 = 1.4
track(c, 'lid1', [(1.40, None, (-90, 0, 0)), (1.50, (3, 15, -58), (-150, 0, 20)), (1.62, (5, 19, -64), (-240, 10, 30)), (1.78, (8, 2.6, -72), (-330, 30, 10)), (1.88, (9, 5, -76), (-352, 60, -16)),
                  (2.0, (10, y0, -78), (-346, 120, 12)), (2.10, (10.4, y0 + .5, -78.6), (-370, 190, -12)), (2.22, (10.6, y0 + .2, -78.8), (-352, 270, 8)), (2.34, (10.7, y0, -79), (-365, 340, -5)),
                  (2.46, (10.7, y0, -79), (-357, 400, 3)), (2.58, (10.7, y0, -79), (-361, 450, 0)), (2.7, (10.7, y0, -79), (-360, 470, 0))])
track(c, 'lid4', [(1.40, None, (-90, 0, 0)), (1.52, (-20, 13, -52), (-140, 0, -30)), (1.70, (-24, 3.4, -58), (-190, 0, -20)), (1.80, (-26, 4, -61), (-200, 0, 10)), (1.92, (-27, 1.2, -62), (-180, 0, 0)), (2.7, (-27, 1.2, -62), (-180, 0, 0))])
c.pos('cap', [(0, (0, 0, 0)), (1.38, (0, 0, 0)), (1.46, (0, 6, 0), 'out_quad'), (1.62, (0, 1, 0), 'in_quad')]).rot('cap', [(0, (0, 0, 0)), (1.38, (0, 0, 0)), (1.5, (30, 0, 20)), (1.64, (18, 0, 14))])
still_feet(c), noprop(c)
for f, a in zip(FEET, (0, .06, .03, .09)):                                           # one last kick of the little lion feet
    c.rot(f, [(0, (0, 0, 0)), (1.42 + a, (0, 0, 0)), (1.54 + a, (-34, 0, 0), 'out_quad'), (1.74 + a, (12, 0, 0)), (1.95 + a, (-16, 0, 0)), (2.3, (-10, 0, 0))])
c.mark('creak', .42).mark('creak', .72).mark('hit', 1.40).mark('clink', 1.78)

# ================================================================ spawn: put together by hands nobody sees, lid by lid
c = m.clip('spawn', 1.9)
IN = lambda t0, t1, h, dz=0: [(0, (0, h, dz), 'linear'), (t0, (0, h, dz), 'linear'), (t1, (0, 0, 0), 'in_quad'), (t1 + .05, (0, h * .03 + .3, 0), 'out_quad'), (t1 + .10, (0, 0, 0), 'in_quad')]
SHOW = lambda t: [(0, .01, 'linear'), (t, .01, 'linear'), (t + .02, 1, 'linear')]
c.key(0, J(hand('l', (-25, 12, -8), (0, -10, 0)), hand('r', (26, 12, -8), (0, 0, 0)), face(look=(0, 0), lid=1.0, under=0, brow=-.6, sad=0, mous=-10, door=0)))
c.pos('body', IN(.0, .16, 46)).pos('torso', IN(.10, .34, 50)).pos('crown', IN(.28, .52, 46)).scale('torso', SHOW(.10)).scale('crown', SHOW(.28))
c.rot('body', [(0, (0, 0, 0)), (.16, (0, 0, 0)), (.20, (0, 0, 3), 'out_quad'), (.28, (0, 0, 0), 'in_quad')])
c.rot('torso', [(0, (0, 14, 6)), (.34, (0, -7, 2), 'linear'), (.40, (0, -7, -3), 'out_quad'), (.48, (0, -6, 0)), (.60, (0, 0, 0), 'out_back')])       # not quite straight: nudged into place
c.rot('crown', [(0, (0, -20, -8)), (.52, (0, 12, -2), 'linear'), (.58, (0, 12, 3), 'out_quad'), (.68, (0, 12, 0)), (.78, (0, 0, 0), 'out_back')])
for b_, t in (('chim1', .62), ('chim2', .71), ('chim3', .80), ('cap', .93)):
    c.scale(b_, SHOW(t)).pos(b_, IN(t, t + .13, 20))
for l, t in zip(LIDS, (.86, .96, 1.04, 1.12)):
    c.scale(l, SHOW(t)).pos(l, IN(t, t + .13, 24)).rot(l, [(0, (20, 0, 20)), (t + .13, (0, 0, 0), 'linear'), (t + .17, (0, 0, 9), 'out_quad'), (t + .24, (0, 0, 0))])
b = pulses((.17, .35, .53, .99, 1.09, 1.17, 1.25), .04)
c.add('body', lambda t: np.stack([0 * t, -.5 * b(t), 0 * t], -1), 'pos').add('torso', lambda t: np.stack([0 * t, -.7 * b(t) * (t > .36), 0 * t], -1), 'pos')
c.key(1.26, J(hand('l', (-25, 12, -8), (0, -10, 0)), hand('r', (26, 12, -8), (0, 0, 0)), face(look=(0, 0), lid=1.0, brow=-.6, mous=-10)))
c.key(1.34, face(look=(0, 14), lid=.0, brow=1.5, sad=8, mous=12, door=0), 'out_quad').key(1.40, J(hand('l', (-24, 14, -12), (0, -30, 0)), hand('r', (26, 15, -8), (0, 0, -3))), 'out_back')
c.key(1.55, J(face(look=(0, -4), lid=.5, under=.4, brow=.6, sad=16, mous=0), hand('l', (-17.6, 14, -14), (4, -62, 6)), hand('r', (23.5, 15, -9), (-3, 6, 4))), 'out_cubic')
c.key(1.9, J(REST, face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1))), 'in_out_sine')
c.shake('torso', (.6, 1.6, 1.4), freq=12, start=1.46, end=1.88, decay=1.6).shake('crown', (.8, 0, 2), freq=13, start=1.48, end=1.88, decay=1.6)
for i in (1, 2, 3):
    c.scale('flame%d' % i, [(0, .01), (1.26 + .03 * i, .01), (1.36 + .03 * i, (1.3, 1.7, 1.3), 'out_quad'), (1.55, (.9, .8, .9)), (1.9, 1)])
still_feet(c), noprop(c)
c.mark('step', .16).mark('step', .34).mark('step', .52).mark('ignite', 1.3)

# ================================================================ select: he baked one for you. Really, take it. No? Well, it must not go to waste
SHUT = dict(eyelid_l=dict(scale=(1, 1, 1)), eyelid_r=dict(scale=(1, 1, 1)))
c = m.clip('select', 7.8, loop=True)
START = J(REST, rock(), face(look=(0, 0), under=0, brow=0, sad=0, mous=0, door=0), torso=Z, crown=Z)
c.key(0, START).key(.30, START)
hop(c, 'lid2', .32, 8, (34, 0, 16), .30), hop(c, 'lid4', .42, 3), hop(c, 'lid1', .46, 1.2)
c.key(.46, J(face(look=(4, 16), lid=.0, brow=1.5, sad=6), torso=dict(rot=(2.5, 0, 0), pos=(0, .8, 0)), crown=dict(rot=(1, 0, 0), pos=(0, .7, 0))), 'out_back')
c.key(.70, J(START, face(look=(0, -14), brow=1.0, sad=4, mous=10)), 'in_out_sine')
# a deep breath backwards, the peel comes round
OFFER = lambda dz=0, dy=0, tip=0: hand('r', (20, 15.5 + dy, -13 + dz), (-76 + tip, 36, 0), (1, .1, .6))
c.key(.98, J(rock(5, 0, 0), OFFER(3, -2, 6), hand('l', (-25, 13, -9), (0, 10, 10)), face(look=(0, -10), lid=.5, under=.4, brow=-.8, sad=-10, door=4, mous=-10),
             torso=dict(rot=(4, 0, 0), pos=(0, -2, 1)), crown=dict(rot=(2, 0, 0), pos=(0, -1.2, 0))), 'in_out_sine')
c.key(1.10, J(rock(-3, 0, 0), OFFER(3, -2, 4), face(look=(0, 4), lid=.0, under=.2, brow=1.5, sad=4, door=72, mous=18), torso=dict(rot=(-5, 0, 0), pos=(0, 1.2, -1)), crown=dict(rot=(-4, 0, 0), pos=(0, 1.4, 0))), 'out_quart')
c.key(1.46, J(OFFER(0, 1, 2), face(look=(0, 6), door=58)), 'in_out_sine')
c.key(1.54, J(rock(-2, 0, 0), OFFER(-1, -3.4, -10), face(look=(0, -12), brow=.9), torso=dict(rot=(-5, 0, 0), pos=(0, -.8, 0)), crown=dict(rot=(-3, 0, 0), pos=(0, -.4, 0))), 'out_quad')
c.key(1.70, J(OFFER(0, 1, 3), face(door=10, mous=14)), 'in_out_sine')
# offer
PLEASE = J(rock(-3, 0, 1.5), OFFER(-3, 1.6, 2), hand('l', (-21.5, 18, -15), (8, 8, 58), (-1, 0, .3)), face(look=(0, 5), lid=.0, under=.3, brow=1.2, sad=12, door=8, mous=16),
           torso=dict(rot=(-5, 0, 2), pos=(0, 0, -.6)), crown=dict(rot=(-2, 0, 2), pos=(0, 0, 0)))
c.key(1.98, PLEASE, 'out_back').key(2.52, PLEASE)
for t in (2.62, 2.92):                                                                          # nudge, nudge
    c.key(t, J(OFFER(-8, 3, 4), face(brow=1.9, sad=15, mous=20), torso=dict(rot=(-9, 0, 2), pos=(0, .5, -1.6)), crown=dict(rot=(-3, 0, 3), pos=(0, .8, 0))), 'out_quad')
    c.key(t + .16, J(OFFER(-3, 1.6, 2), face(brow=1.2, sad=14, mous=16), torso=dict(rot=(-5, 0, 2), pos=(0, 0, -.6)), crown=dict(rot=(-2, 0, 2), pos=(0, 0, 0))), 'in_out_sine')
blink(c, 1.86, 2.34, 3.26)
c.key(3.45, J(PLEASE, face(look=(0, 5), brow=1.2, sad=18, mous=10)))
# nobody takes it: he sinks, sighs
c.key(4.0, J(rock(-2, 0, 0), OFFER(3, -4, -3), hand('l', (-24, 11, -9.5), (-24, -8, 0), (-1, .3, .3)), face(look=(4, -15), lid=.48, under=0, brow=-.2, sad=21, door=0, mous=-18),
             torso=dict(rot=(-5, 0, -2), pos=(0, -2.6, 0)), crown=dict(rot=(-4, 0, -2), pos=(0, -1.4, 0))), 'in_out_sine')
c.key(4.32, J(OFFER(3, -4, -3), face(look=(4, -15), lid=.5, brow=-.2, sad=21, mous=-18), torso=dict(rot=(-5, 0, -2), pos=(0, -2.9, 0)), crown=dict(rot=(-4, 0, -2), pos=(0, -1.6, 0))))
# is anybody looking?
c.key(4.44, J(face(look=(24, 2), lid=.25, brow=.3, sad=0, mous=-4), torso=dict(rot=(-3, 6, 0), pos=(0, -2.4, 0))), 'out_quart').key(4.66, face(look=(24, 2), lid=.25, brow=.3, sad=0))
c.key(4.78, J(face(look=(-24, 2), lid=.25, brow=.3, sad=0, mous=4), torso=dict(rot=(-3, -6, 0), pos=(0, -2.4, 0))), 'out_quart').key(4.96, face(look=(-24, 2), lid=.25))
# hop, up it goes
c.key(5.10, J(rock(-2, 0, 0), OFFER(1, -4, -4), hand('l', (-25, 11, -9), (-10, 10, 10)), face(look=(0, -12), lid=.2, under=.4, brow=-.6, sad=-6, mous=12, door=0), torso=dict(rot=(-6, 0, 0), pos=(0, -3, 0)), crown=dict(rot=(-2, 0, 0), pos=(0, -1.4, 0))), 'in_out_sine')
c.key(5.22, J(rock(4, 0, 0), OFFER(1, 7, 22), hand('l', (-27, 22, -8), (30, 20, 30)), face(look=(0, 18), lid=.0, under=.1, brow=1.7, sad=6, mous=22, door=30), torso=dict(rot=(5, 0, 0), pos=(0, 1.4, 0)), crown=dict(rot=(4, 0, 0), pos=(0, 1.6, 0))), 'in_quad')
c.key(5.50, J(rock(9, 0, 0), hand('r', (25.5, 11, -8), (-46, 14, -6)), hand('l', (-27, 20, -7), (30, 20, 24)), face(look=(0, 18), brow=1.8, sad=6, mous=26, door=78), torso=dict(rot=(9, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(5, 0, 0), pos=(0, 1.8, 0))), 'in_out_sine')
c.key(5.74, J(rock(7, 0, 0), hand('r', (26, 12, -8), (-22, 4, -4)), face(look=(0, 10), brow=1.4, door=70, mous=24), torso=dict(rot=(7, 0, 0), pos=(0, .4, -1)), crown=dict(rot=(6, 0, 0), pos=(0, 1.8, 0))))
CHOMP = J(rock(-4, 0, 0), hand('r', (26, 15, -8), (-14, 0, -4)), hand('l', (-24, 10.6, -10), (-6, -20, 0)), face(look=(0, 0), lid=1.0, under=.6, brow=-1.2, sad=-8, door=0, mous=-6), torso=dict(rot=(-7, 0, 0), pos=(0, -2.8, 0)), crown=dict(rot=(-6, 0, 0), pos=(0, -2, 0)))
c.key(5.82, CHOMP, 'in_quad')
# chews with the whole kitchen
c.key(6.0, J(rock(), hand('r', R0, (-2, 0, 0)), hand('l', (-19.4, 12, -13), (0, -52, 0)), face(look=(0, 0), lid=.95, under=.8, brow=.6, sad=8, door=0, mous=10), torso=dict(rot=(1, 0, 0), pos=(0, .2, 0)), crown=dict(rot=(0, 0, 0), pos=(0, .3, 0))), 'out_sine')
c.key(6.66, J(face(look=(0, 0), lid=.95, under=.8, brow=.6, sad=8, door=0, mous=10), torso=Z, crown=Z, hand_r=dict(rot=(0, 0, 0))))
mu = lambda t: np.clip((t - 5.94) / .08, 0, 1) * np.clip((6.66 - t) / .08, 0, 1)
ch = 2 * np.pi / .235
c.add('door', lambda t: np.stack([-9 * mu(t) * np.sin(ch * (t - 5.94) / 2) ** 2, 0 * t, 0 * t], -1))
c.add('torso', lambda t: np.stack([0 * t, 0 * t, 2.2 * mu(t) * np.sin(ch * (t - 5.94) / 2)], -1)).add('torso', lambda t: np.stack([0 * t, -.9 * mu(t) * np.sin(ch * (t - 5.94) / 2) ** 2, 0 * t], -1), 'pos')
c.add('crown', lambda t: np.stack([0 * t, 0 * t, -2.6 * mu(t) * np.sin(ch * (t - 5.99) / 2)], -1))
for sd, k in (('l', 1), ('r', -1)):
    c.add('mous_' + sd, lambda t, k=k: np.stack([0 * t, 0 * t, 12 * k * mu(t) * np.sin(ch * (t - 5.94))], -1))
for i, l in enumerate(('lid1', 'lid2', 'lid3', 'lid4')):
    hop(c, l, 5.80, (2, 3.4, 3, 4)[i], (10, 0, (8, -8, 9, -9)[i]), .12), hop(c, l, 6.02 + .15 * i, 3.6, (12, 0, (8, -8, 9, -9)[i]), .14)
# burp. Pardon
c.key(6.76, J(face(look=(0, 0), lid=.7, under=.4, brow=-.4, sad=0, mous=-8), torso=dict(rot=(2, 0, 0), pos=(0, -1.8, 0)), crown=dict(rot=(0, 0, 0), pos=(0, -.8, 0)), hand_l=hand('l', (-19.4, 12, -13), (0, -52, 0))['hand_l']), 'in_out_sine')
c.key(6.85, J(face(look=(0, 3), lid=.0, under=0, brow=1.8, sad=2, door=26, mous=10), torso=dict(rot=(-2, 0, 0), pos=(0, 1.4, 0)), crown=dict(rot=(-1, 0, 0), pos=(0, 1.4, 0))), 'out_quad')
c.key(6.98, J(hand('l', (-9.5, 14.4, -21), (6, -64, 6), (-1, -.2, .1)), face(look=(0, 0), brow=1.6, sad=8, door=0), torso=dict(rot=(-1, 0, 0), pos=(0, 0, 0)), crown=Z), 'out_cubic')
c.key(7.28, J(hand('l', (-9.5, 14.4, -21), (6, -64, 6), (-1, -.2, .1)), hand('r', R0, (0, 0, 0)), face(look=(15, -4), lid=.12, under=.3, brow=1.2, sad=15, mous=4), torso=dict(rot=(-1, 0, 0), pos=(0, -.4, 0)), crown=Z))
c.key(7.8, J(START, SHUT), 'in_out_sine')
c.pos('cap', [(0, (0, 0, 0)), (6.84, (0, 0, 0)), (6.94, (0, 6, 0), 'out_quad'), (7.08, (0, 0, 0), 'in_quad'), (7.13, (0, 1, 0), 'out_quad'), (7.18, (0, 0, 0), 'in_quad')])
c.rot('cap', [(0, (0, 0, 0)), (6.84, (0, 0, 0)), (6.95, (14, 0, -20), 'out_quad'), (7.08, (-6, 0, 8)), (7.3, (0, 0, 0))])
for i in (1, 2, 3):
    c.scale('flame%d' % i, [(0, 1), (.98, (1, .7, 1)), (1.12, (1.4, 1.7, 1.4), 'out_quad'), (1.7, 1), (3.5, 1), (4.0, (.8, .6, .8)), (5.1, (.9, .8, .9)), (5.82, (1.2, .7, 1.2)), (5.95, (1.4, 1.6, 1.4), 'out_quad'), (6.8, (.9, .7, .9)), (6.86, (1.3, 1.6, 1.3)), (7.3, 1)])
flight(c, 'prop_loaf', 1.10, 1.48, ('torso', (0, 14.5, -9)), None, 15, (200, 180, 0), (0, 180, 0))
flight(c, 'prop_loaf', 5.20, 5.76, None, ('torso', (0, 15.4, -13.5)), 21, (0, 0, 0), (-430, 0, 0))
c.add('prop_loaf', lambda t: np.where((t > 5.83)[:, None], np.array([430, -180, 0.0]), 0))
c.scale('prop_loaf', [(0, .01), (1.08, .01), (1.10, .7, 'linear'), (1.2, 1, 'out_quad'), (1.47, 1), (1.52, (1.06, 1.06, .86), 'out_quad'), (1.62, 1, 'in_out_sine'), (5.70, 1), (5.80, .6, 'linear'), (5.81, .01, 'linear'), (7.8, .01)])
stand(c)
c.mark('ding', .34).mark('pop', 1.10).mark('catch', 1.48).mark('sigh', 3.6).mark('toss', 5.2).mark('clack', 5.82).mark('burp', 6.85)

# ================================================================ victory: polka in the kitchen, corner to corner, one lid per beat
V, BT = 2.0, .5
c = m.clip('victory', V, loop=True)
be = lambda t: np.cos(np.pi * t / BT)                                                    # +1 on the left corner, -1 on the right one
sg = lambda v, k=.55: np.sign(v) * np.abs(v) ** k
rocker(c, lambda t: (-3 + 3 * np.sin(2 * np.pi * t / BT), 11 * np.sin(np.pi * t / BT + .5), 10.5 * float(sg(np.array(be(t)))), 3.2 * abs(np.sin(np.pi * t / BT)) ** 1.5, -2.5 * float(be(t)), 0))
for i in range(5):
    s_ = 1 if i % 2 == 0 else -1
    t = i * BT
    c.key(t, J(hand('l', (-26, 27, -10) if s_ > 0 else (-23, 17, -14), (40, 10, 34) if s_ > 0 else (6, -24, 10), (-1, 0, .3)), hand('r', (27.5, 13.5, -8) if s_ > 0 else (27, 23, -8), (-10, 0, -10) if s_ > 0 else (6, 0, 6), (1, 0, .3)),
               face(look=(6 * s_, 6), lid=.86, under=.8, brow=1.2, sad=8, mous=18), torso=dict(rot=(2, 0, -4 * s_), pos=(0, -1.8, 0)), crown=dict(rot=(2, 0, -5 * s_), pos=(0, -1.2, 0))), 'in_quad')
    if i < 4:
        c.key(t + .2, J(face(look=(-6 * s_, 9), lid=.0 if i % 2 else .5, under=.5, brow=1.7, sad=4, mous=8), torso=dict(rot=(5, 0, 3 * s_), pos=(0, 1.4, 0)), crown=dict(rot=(4, 0, 2 * s_), pos=(0, 1.4, 0))), 'out_quad')
for i, l in enumerate(LIDS):
    for j in range(4):
        t0 = (j * BT + .02) % V
        hop(c, l, t0, 11 if i == j else 1.8, (0, 0, 24 if i % 2 else -24) if i == j else (6, 0, 6), .30 if i == j else .14)
c.add('door', lambda t: np.stack([-3 - 48 * np.sin(np.pi * t / BT) ** 2, 0 * t, 0 * t], -1))
c.sway('tail_a1', 'z', 12, 2 * BT, phase=.1)
flames(c, .25, .3), noprop(c)
for i, f in enumerate(FEET):                                                             # the free feet kick
    side = 1 if '_l' in f else -1
    c.add(f, lambda t, side=side: np.stack([-26 * np.clip(-side * be(t), 0, 1) ** 2, 0 * t, 0 * t], -1))
for i in range(4):
    c.mark('beat', i * BT)

# ================================================================ emote: a sneeze eighty years in the making
c = m.clip('emote', 3.7)
c.key(0, START)
c.key(.22, J(face(look=(0, 0), lid=.2, under=.4, brow=.2, sad=-6), pupil_l=(-6, -20, 0), pupil_r=(-6, 20, 0), torso=dict(rot=(1, 0, 0), pos=(0, 0, 0))), 'out_cubic').key(.46, J(pupil_l=(-6, -20, 0), pupil_r=(-6, 20, 0)))
c.add('mous_l', lambda t: np.stack([0 * t, 0 * t, 11 * np.sin(2 * np.pi * 8 * t) * np.clip((t - .12) / .05, 0, 1) * np.clip((.62 - t) / .1, 0, 1)], -1)).add('mous_r', lambda t: np.stack([0 * t, 0 * t, 11 * np.sin(2 * np.pi * 8 * t) * np.clip((t - .12) / .05, 0, 1) * np.clip((.62 - t) / .1, 0, 1)], -1))
c.add('nose', lambda t: np.stack([0 * t, 0 * t, 7 * np.sin(2 * np.pi * 8 * t + 1) * np.clip((t - .12) / .05, 0, 1) * np.clip((.62 - t) / .1, 0, 1)], -1))
for t, k in ((.62, .38), (.96, .66), (1.32, 1.0)):                                          # a... a... AAA
    c.key(t, J(rock(11 * k, 0, 3 * k), hand('l', (-19.4 - 7 * k, 12.4 + 13 * k, -12.6 + 4 * k), (30 * k, -52 + 60 * k, 26 * k)), hand('r', (25.6 + 1.6 * k, 13.6 + 6 * k, -8 + 2 * k), (14 * k, 0, -14 * k)),
               face(look=(0, 10), lid=.35 + .5 * k, under=.2, brow=1.8 * k, sad=16 * k, door=50 * k, mous=20 * k), torso=dict(rot=(9 * k, 0, 0), pos=(0, 1.6 * k, 0)), crown=dict(rot=(6 * k, 0, 2 * k), pos=(0, 2.4 * k, 0))), 'out_quad')
    if k < 1:
        c.key(t + .16, J(rock(4 * k, 0, 1), face(door=16 * k, brow=.6 * k), torso=dict(rot=(4 * k, 0, 0), pos=(0, .3, 0)), crown=dict(rot=(2 * k, 0, 0), pos=(0, .4, 0))), 'in_out_sine')
c.key(1.50, J(rock(13, 0, 3), face(look=(0, 10), lid=.95, under=.3, brow=2.0, sad=18, door=56, mous=24), torso=dict(rot=(11, 0, 0), pos=(0, 1.8, 0)), crown=dict(rot=(7, 0, 2), pos=(0, 2.8, 0))))
c.shake('torso', (.6, .8, 1.0), freq=15, start=1.28, end=1.54)
CHOO = J(rock(-13, 0, 0, dz=3), hand('l', (-28, 11, 1), (-20, 60, 0), (-1, .3, .3)), hand('r', (28, 12, 0), (26, 0, -12), (1, .3, .3)), face(look=(0, 0), lid=1, under=1, brow=-1.6, sad=-22, door=64, mous=30),
         torso=dict(rot=(-12, 0, 0), pos=(0, -2.6, -1)), crown=dict(rot=(-6, 0, 0), pos=(0, -2.6, 0)))
c.key(1.60, CHOO, 'in_quart').key(1.70, J(rock(-11, 0, 0, dz=7), face(door=40, mous=22), torso=dict(rot=(-11, 0, 0), pos=(0, -2.6, 0)), crown=dict(rot=(-5, 0, 0), pos=(0, -2.2, 0))), 'out_quad')
c.key(1.94, J(rock(0, 0, 0, dz=7), hand('l', (-24, 12, -9), (-6, -10, 0)), hand('r', (26, 13, -7), (4, 0, -4)), face(look=(0, 12), lid=.0, under=0, brow=1.9, sad=0, door=6, mous=0), torso=dict(rot=(4, 0, 0), pos=(0, .4, 0)), crown=dict(rot=(2, 0, 0), pos=(0, 0, 0))), 'in_out_sine')
# the lids come home one by one; the last one is late and to the side
c.key(2.30, J(rock(0, 0, 0, dz=7), hand('l', (-25, 17, -11), (14, 0, 20)), face(look=(0, 18), brow=1.9, sad=8), torso=dict(rot=(5, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(2, 0, 0), pos=(0, 0, 0))))
c.key(2.46, J(rock(2, -4, 6, dz=6), face(look=(-14, 18)), torso=dict(rot=(4, 0, -3), pos=(0, -1.4, 0))), 'in_out_sine')
c.key(2.60, J(rock(0, 3, -4, up=4, dx=6, dz=3), hand('l', (-27, 25, -9), (36, 10, 40)), hand('r', (27.5, 18, -6), (8, 0, -18)), torso=dict(rot=(2, 0, 3), pos=(0, 1, 0))), 'out_quad')
c.key(2.72, J(rock(0, 0, 2, dx=11, dz=1), face(look=(0, 18), lid=.0, brow=1.9, sad=10), torso=dict(rot=(2, 0, -2), pos=(0, -1.4, 0)), crown=dict(rot=(1, 0, 0), pos=(0, 0, 0))), 'in_quad')
c.key(2.80, J(rock(0, 0, 0, dx=11, dz=1), torso=dict(rot=(2, 0, 0), pos=(0, 0, 0)), crown=dict(rot=(1, 0, 0), pos=(0, .6, 0))))
c.key(2.88, J(rock(0, 0, 0, dx=11, dz=1), hand('l', (-24, 11, -11), (0, -30, 0)), hand('r', (26, 14.5, -8), (-4, 0, -2)), face(look=(0, 0), lid=.9, under=.6, brow=-1, sad=6, door=10, mous=-10), torso=dict(rot=(-1, 0, 0), pos=(0, -2.8, 0)), crown=dict(rot=(-1, 0, 0), pos=(0, -1.6, 0))), 'out_quad')
c.key(3.06, J(rock(0, 0, 0, dx=11, dz=1), hand('l', (-16.5, 13.6, -15), (4, -60, 6)), face(look=(0, 2), lid=.1, under=.5, brow=1.2, sad=17, door=0, mous=14), torso=dict(rot=(0, 0, 0), pos=(0, .4, 0)), crown=dict(rot=(0, 0, 3), pos=(0, .4, 0))), 'out_back')
c.key(3.30, J(rock(0, 0, 0, dx=11, dz=1), face(look=(-12, 2), lid=.1, under=.5, brow=1.2, sad=17), torso=dict(rot=(0, 0, 0), pos=(0, 0, 0))))
c.key(3.40, J(rock(0, 2, 5, dx=8, dz=1), torso=dict(rot=(0, 0, 2), pos=(0, 0, 0))), 'in_out_sine').key(3.55, J(rock(0, -2, -4, dx=3), torso=dict(rot=(0, 0, -2), pos=(0, 0, 0))), 'in_out_sine')
c.key(3.7, J(START, SHUT), 'in_out_sine')
toss(c, 'lid2', 1.595, 2.20, 22, 320, 40, (-6, 0)), toss(c, 'lid3', 1.595, 2.34, 28, 360, 40, (6, 4)), toss(c, 'lid4', 1.595, 2.08, 17, 300, 40, (3, 6)), toss(c, 'lid1', 1.60, 2.86, 50, 360, 60, (4, 0))
for l, t in (('lid2', 2.20), ('lid3', 2.34), ('lid4', 2.08), ('lid1', 2.86)):
    c.pos(l, [(0, (0, 0, 0)), (t, (0, 0, 0)), (t + .05, (0, 1.2, 0), 'out_quad'), (t + .1, (0, 0, 0), 'in_quad'), (3.7, (0, 0, 0))])
b = pulses((2.08, 2.20, 2.34), .05)
c.add('crown', lambda t: np.stack([0 * t, -.9 * b(t), 0 * t], -1), 'pos')
toss(c, 'cap', 1.60, 2.42, 26, 200, 30)
for i in (1, 2, 3):
    c.scale('flame%d' % i, [(0, 1), (1.32, (1.2, 1.5, 1.2)), (1.52, (1.3, 1.8, 1.3)), (1.62, (.5, .15, .5), 'in_quad'), (2.2, (.4, .3, .4)), (2.9, 1, 'out_back'), (3.7, 1)])
still_feet(c), noprop(c)
c.mark('ah', .62).mark('ah', .96).mark('ah', 1.32).mark('choo', 1.6).mark('clink', 2.08).mark('clink', 2.20).mark('clink', 2.34).mark('clank', 2.86)
