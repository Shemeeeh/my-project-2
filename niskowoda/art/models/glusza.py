"""Glusza: a drowned bell that grew legs out of hunger."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glusza_lib import *
from nk.anim import rot3b, eulerb

m = Model('glusza', stride=3.2)
root = m.bone('root')

# ---------------------------------------------------------------- hips and spine: a thin S behind the bell
hips = root.bone('hips', (0, 23, 5))
hips.cube((-2, 21.6, 3.4), (4, 3, 3.4), wet)
for s in (-1, 1):                                              # iliac wings, one chipped
    hips.cube((s * 2.6 - 1, 21.8, 2.9), (2, 4 if s < 0 else 3, 3), bone, rot=(-16, 0, -28 * s))
hips.cube((-1, 20.2, 5.4), (2, 2, 1.4), bone, rot=(28, 0, 0))   # tail bone
spine = hips.bone('spine', (0, 24, 5.5))
spine.limb((0, 31, 8.6), (0, 23.4, 5.2), (1.6, 1.6), wet)
for y, z in ((25.6, 6.2), (28.2, 7.4)):
    spine.box((0, y, z), (3, 1.6, 2.6), bone, rot=(24, 0, 0))
    spine.box((0, y - .2, z + 1.9), (1, 1, 2.4), bone, rot=(38, 0, 0))
chest = spine.bone('chest', (0, 30.4, 8.4))
chest.limb((0, 35.6, 8.8), (0, 29.8, 8.2), (2, 2), wet)
chest.cube((-4, 33, 7.4), (8, 2.2, 2.6), wet)
for y, z in ((31, 8.6), (33.8, 9.2)):
    chest.box((0, y, z + 1.6), (1, 1, 2.6), bone, rot=(26, 0, 0))
for s in (-1, 1):
    chest.cube((s * 2.9 - 1.5, 31.4 + (s < 0) * .8, 9.9), (3, 4.6, 1), bone, rot=(-10, -14 * s, 16 * s))       # shoulder blades
    for i, (y, r) in enumerate(((32.2, 4.0), (30.2, 3.3))):                                                  # an empty little rib cage, one rib missing
        if (s, i) == (1, 1):
            continue
        chest.limb((s * .6, y + .4, 8.4), (s * r, y - .3, 6.6), 1, bone, grow=.3)
        chest.limb((s * r, y - .3, 6.8), (s * (r - 1.2), y - 1.6, 4.2), 1, bone, grow=.2)
neck = chest.bone('neck', (0, 35, 8.8))
neck.limb((0, 38.4, 7.0), (0, 34.6, 8.8), (1.8, 1.8), wet)
neck.box((0, 36.6, 9.2), (2.6, 1.4, 2.4), bone, rot=(-14, 0, 0))

# ---------------------------------------------------------------- the bell
K = 0.95
O = (0, 26, 0)
TILT = 46
bell = neck.bone('bell', (0, 37.6, 6.4), (TILT, 0, 9))
parts = bell_body(bell, O, K)
bell_marks(m, bell, O, parts, K)
bell.cube((-6.4, 43.8, -1.4), (14, 3, 3), timber, rot=(0, 10, 6))                    # what is left of the beam it hung from
bell.cube((7.0, 44.4, -2.8), (3.4, 1.4, 1.4), timber, rot=(0, 10, 18))
bell.cube((6.6, 43.6, -.6), (2, 1, 1), timber, rot=(0, 14, -4))
bell.cube((-1.2, 43.4, -1.8), (1.6, 3.8, 3.8), iron, rot=(0, 10, 6))
inner = bell.bone('teeth_in', (0, 30, 0))
bell_teeth(bell, inner, O, K)
E = (0, 31.8, 3.0)
sock = bell.bone('eye_base', E, (-48, 0, -7))
eye = sock.bone('eye', E)
eyeball(eye, (0, E[1], E[2] - 2))
pupil = eye.bone('pupil', (0, E[1], E[2] - 2))
pupil.cube((-1, E[1] - 1, E[2] - 2.3), (2, 2, .6), mat.flat(EYE_P))
lid = sock.bone('lid_up', (0, E[1] + 3.4, E[2]))
lid.cube((-4, E[1] + 2.0, E[2] - 2.8), (8, 3, 3), wet, rot=(-6, 0, -9))
lid = sock.bone('lid_lo', (0, E[1] - 3.6, E[2]))
lid.cube((-4, E[1] - 5.2, E[2] - 2.6), (8, 2, 3), wet, rot=(6, 0, 5))

# the tongue lies on the lower lip and hangs down from there; six bones, the last one is the heart
TC = [(-2, 0, -4), (-12, 0, 0), (-34, 0, -4), (-2, 0, 0), (0, 0, 0)]
TS = (0, 30.4, 5.6)
t = bell.chain('tongue', 5, TS, lambda i: (3.4 - .3 * i, 1.7 - .1 * i, 3.4), flesh, axis='-y', curve=lambda i: TC[i], overlap=.5,
               spring=dict(stiffness=80, damping=7, gravity=.5, drag=.8, max=16))
y = TS[1] - 17
t6 = t[-1].bone('tongue6', (0, y, TS[2]))
t6.cube((-.5, y - 2, TS[2] - .8), (1, 2.4, 1.6), iron)
t6.cube((-1.3, y - 3.2, TS[2] - .6), (2.6, 1.6, 1.2), iron)
heart(t6, (0, y - 3.4, TS[2]))
m.spring('tongue6', stiffness=60, damping=6, gravity=.5, drag=.6, max=22)

# ropes of the bell tower hang down her back like hair
def ropes(i, x, y, z, n, L, tilt):
    return bell.chain('rope%d_' % i, n, (x, y, z), (1, 1, L), rope, axis='-y',
                      curve=lambda j: (-TILT - tilt, 0, -9) if j == 0 else (tilt * .7, 0, 0) if j == 1 else (0, 0, 2 * (-1) ** i), overlap=.2,
                      spring=dict(stiffness=26, damping=4, gravity=.7, drag=1.2, max=55))


r1 = ropes(1, -6.2, 44.2, .4, 5, 4.6, 14)
r2 = ropes(2, -3.4, 44.2, 1.4, 3, 4.0, 26)
r3 = ropes(3, 5.8, 45.4, 0, 4, 5.0, 10)
p = r1[-1].pivot                                               # the ringer's grip is still on the long one
r1[-1].cube((p[0] - 1, p[1] - 5.2, p[2] - 1), (2, 5, 2), sally)
p = r2[-1].pivot
r2[-1].cube((p[0] - 1, p[1] - 4.6, p[2] - 1), (2, 1.6, 2), rope)
p = r3[-1].pivot
r3[-1].cube((p[0] - 1, p[1] - 3.4, p[2] - 1), (2, 1.6, 2), rope)

# weed on the rim
def weeds(i, phi, y, n, w, L, turn=0):
    q = math.radians(phi)
    p = (O[0] + math.sin(q) * 9.8 * K, O[1] + y, O[2] + math.cos(q) * 9.8 * K)
    return bell.chain('weed%d_' % i, n, p, (w, 0, L), lambda j: weed if j < n - 1 else weed_end, axis='-y',
                      curve=lambda j: (-TILT, turn, -9) if j == 0 else (6 * (-1) ** j, 0, 3), overlap=.6,
                      spring=dict(stiffness=22, damping=3.4, gravity=.6, drag=1.6, max=60))


weeds(1, 302, .6, 4, 3, 4.6, 30)
weeds(2, 224, .8, 2, 2, 4, 10)
weeds(3, 44, .6, 3, 3, 4.6, -20)
weeds(4, 96, 1, 2, 2, 4, 70)

# without the bell: a neck that ends in a torn shackle and three links of chain (hidden until she throws it)
st = neck.bone('stump', (0, 38, 7.2), (14, 0, -8))
st.limb((0, 41.6, 5.6), (0, 37.8, 7.2), (1.6, 1.6), wet)
st.box((0, 39.6, 7.2), (2.4, 1.4, 2.4), bone, rot=(-20, 0, 6))
st.ring((0, 42, 5.4), 2.2, 1.6, .9, lip, sides=8, skip=(3, 4))
st.box((0, 42.6, 5.6), (1.4, 1.6, 1.4), bone, rot=(10, 20, 14))
links = st.chain('link', 4, (-1.6, 42.0, 4.0), lambda i: (2, 1, 2.4) if i % 2 == 0 else (1, 2, 2.4), iron, axis='-y', curve=lambda i: (-4, 0, 8) if i == 0 else (0, 0, 0), overlap=.5,
                 spring=dict(stiffness=20, damping=3, gravity=.8, drag=1, max=70))
m.hide('stump')

# ---------------------------------------------------------------- limbs
def leg(s):
    n = 'lr'[s > 0]
    hip, knee, hock, sole = (2.4 * s, 22.4, 5), (6.6 * s, 15.6, -4.6), (5.0 * s, 7.4, 6), (6.4 * s, 1, 1)
    a = hips.bone('thigh_' + n, hip)
    a.limb(knee, hip, (2, 2), wet, grow=.6)
    b = a.bone('shin_' + n, knee)
    b.limb(knee, hock, (1.6, 1.6), wet, grow=.6)
    b.box(np.array(knee) + (0, .3, -.3), (2, 3, 2), bone, rot=(38, 0, 14 * s))
    c = b.bone('meta_' + n, hock)
    c.limb(hock, sole, (1.4, 1.4), bone, grow=.3)
    c.box(np.array(hock) + (0, .3, .7), (1.8, 2, 2.4), bone, rot=(-30, 0, 0))
    f = c.bone('foot_' + n, sole)
    for i, L in ((-1, 5), (0, 6.4), (1, 4.6)):
        f.cube((sole[0] + i * 1.3 - .5, 0, 1.6 - L), (1, 1, L), bone, rot=(0, -17 * i, 0), pivot=(sole[0], .5, 1))
    m.foot(f, (sole[0], 0, 0))


def arm(s):
    n = 'lr'[s > 0]
    sh, el, br, wr, kn = (4.4 * s, 34, 8.6), (13.6 * s, 40.4, 12), (18.5 * s, 28, 6.5), (15 * s, 14.6, 2), (15.4 * s, 10.4, .6)
    a = chest.bone('arm_' + n, sh)
    a.limb(el, sh, (1.8, 1.8), wet, grow=.5)
    b = a.bone('fore_' + n, el)
    b.limb(el, br, (1.6, 1.6), wet, grow=.4)
    b.box(np.array(el) + (.2 * s, .5, .3), (2, 2.8, 2.2), bone, rot=(20, 30 * s, 20 * s))
    c = b.bone('wrist_' + n, br)
    if s < 0:                                                  # healed crooked: a splint of driftwood, bound with bell rope
        c.limb(br, wr, (1.6, 1.6), wet, grow=.4)
        c.limb((br[0] - 1.1, br[1] - .6, br[2] - .6), (wr[0] - 1.4, wr[1] + 4.4, wr[2] + .6), (1, 1), timber)
        for q in (.28, .62):
            p = np.array(br) * (1 - q) + np.array(wr) * q
            c.box(p + (-.5, 0, 0), (3, 1.2, 2.4), rope, rot=(18, 0, 14))
    else:                                                      # the other one shows two bare bones with a gap between them
        c.limb((br[0] + .8, br[1], br[2]), (wr[0] + .9, wr[1], wr[2] - .3), 1, bone, grow=.4)
        c.limb((br[0] - .8, br[1], br[2] + .4), (wr[0] - .9, wr[1], wr[2] + .4), 1, bone, grow=.2)
    c.box(br, (2, 2.2, 2), wet if s > 0 else bone, rot=(30, 10, 30 * s))
    h = c.bone('hand_' + n, wr)
    h.limb(wr, kn, (3, 1.4), wet, grow=.3)
    for i, (dx, L) in enumerate(((-1.2, .0), (0, .5), (1.2, .2))):
        r = (kn[0] + dx * s, 10.4, .6)
        mid, tip = (kn[0] + dx * 2.6 * s, 5.4 + L, -2.4), (kn[0] + dx * 3.0 * s, .3, -.8)
        q = h.bone('finger_%s%d' % (n, i + 1), r)
        q.limb(r, mid, 1, wet, grow=.2)
        e = q.bone('tip_%s%d' % (n, i + 1), mid)
        e.limb(mid, tip, 1, bone, grow=.2)
    r = (kn[0] - 1.6 * s, 12, .8)
    q = h.bone('thumb_' + n, r)
    q.limb(r, (r[0] - 2.4 * s, 8, -1.6), 1, bone, grow=.2)


for s in (-1, 1):
    leg(s), arm(s)
m.socket('muzzle', 'bell', (0, O[1] - .5, 0))
m.socket('eye', 'eye_base', (0, E[1], E[2] - 3))
m.socket('heart', 'tongue6', (0, y - 6, TS[2]))
m.socket('head', 'bell', (0, O[1] + 7, 0))
m.socket('chest', 'chest', (0, 31, 7))
m.socket('overhead', 'root', (0, 54, 0))
m.socket('feet', 'root', (0, 0, 0))
m.socket('hand_l', 'hand_l', (-15.4, 9, 0))
m.socket('hand_r', 'hand_r', (15.4, 9, 0))

# ================================================================ animation tools
ARM = {s: ['arm_' + s, 'fore_' + s, 'wrist_' + s, 'hand_' + s] for s in 'lr'}
LEG = {s: ['thigh_' + s, 'shin_' + s, 'meta_' + s, 'foot_' + s] for s in 'lr'}
FINGERS = {s: ['finger_%s%d' % (s, i) for i in (1, 2, 3)] for s in 'lr'}
TIPS = {s: ['tip_%s%d' % (s, i) for i in (1, 2, 3)] for s in 'lr'}
SG = {'l': -1, 'r': 1}
TONGUE = ['tongue%d' % i for i in range(1, 7)]


def grid(c, fps, salt=0):
    """Hold times with missing frames: the steps are uneven and the seam of a loop falls inside a hold."""
    n = max(int(round(c.length * fps)), 1)
    h = c.length / n
    w = np.array([1.0 + .45 * (((i * 7 + salt * 3) % 5) / 2 - 1) for i in range(n)])
    t = np.concatenate([[0], np.cumsum(w / w.sum() * c.length)[:-1]])
    return (t + min(.021, c.length - t[-1] - .021)) if c.loop else t       # the seam of a loop falls inside a held pose


def jerk(c, bones, fps=10, salt=0, start=None, end=None):
    """Turn the finished motion of these bones into held poses, about `fps` a second, inside start..end."""
    c._solved or c._solve()
    ts = grid(c, fps, salt)
    for b in [bones] if isinstance(bones, str) else bones:
        for ch in ('rot', 'pos', 'scale'):
            if (b, ch) not in c.channels():
                continue
            v = c.value(b, ch, np.minimum(ts + .02, c.length))
            a, z = 0 if start is None else start, c.length if end is None else end
            keys = {}
            if a > 0 or z < c.length:                          # smooth outside the window
                g = np.arange(0, c.length + 1e-6, 1 / 60)
                g = g[(g < a) | (g > z)]
                for t_, q in zip(g, c.value(b, ch, g)):
                    keys[round(float(t_), 5)] = (q, 'linear')
            for t_, q in zip(ts, v):
                if a <= t_ <= z:
                    keys[round(float(t_), 5)] = (q, 'hold')
            if not c.loop:
                keys[round(c.length, 5)] = (c.value(b, ch, [c.length])[0], 'hold' if z >= c.length else 'linear')
            c.keys[(b, ch)] = keys
            c.adds = [x for x in c.adds if not (x[0] == b and x[1] == ch)]
            c.fixed.pop((b, ch), None)


def track(c, path, ts):
    """[(t, xyz[, ease])] -> values at ts, with the kit's easings and loop rules."""
    k = {round(float(p[0]), 5): (np.array(p[1], float), p[2] if len(p) > 2 else 'smooth') for p in path}
    if not c.loop and 0 not in k:
        f = min(k)
        k[0.0] = (k[f][0], 'linear')
    return c._interp(k, np.asarray(ts, float))


def unit(M):
    """Rotation part of matrices that may carry a uniform scale."""
    return M[:, :3, :3] / np.linalg.norm(M[:, :3, :3], axis=1, keepdims=True)


def put(c, bone, ch, ts, vals, ease, when):
    """Write baked keys; with when=(a, b) only that stretch of the clip is replaced."""
    old = {} if when is None else {t_: v for t_, v in c.keys.get((bone, ch), {}).items() if not when[0] - 1e-6 <= t_ <= when[1] + 1e-6}
    new = {round(float(t_), 5): (v, ease) for t_, v in zip(ts, vals) if when is None or when[0] - 1e-6 <= t_ <= when[1] + 1e-6}
    c.keys[(bone, ch)] = {**old, **new}


def place(c, bone, path, turn, origin, fps=None, salt=0, when=None):
    """Hold a bone at a place in the world whatever its parents do: `origin` (cube coordinates) lands on path, the cubes are turned by `turn`
    (0 = exactly as typed, so the bell stands upright on its mouth). A shrunken parent does not shrink it."""
    ts = np.arange(0, int(round(c.length * 60)) + 1) / 60 if fps is None else grid(c, fps, salt)
    see = np.minimum(ts + (0 if fps is None else .03), c.length)
    b = m[bone]
    N = c._world(b.parent.name, see)
    k = np.linalg.norm(N[:, :3, :3], axis=1).mean(1)
    R = rot3b(track(c, turn, see))
    P = track(c, path, see) + np.einsum('nij,j->ni', R, np.array(b.pivot) - np.array(origin, float))
    loc = np.einsum('nij,nj->ni', np.linalg.inv(N), np.concatenate([P, np.ones((len(ts), 1))], 1))[:, :3]
    r = np.degrees(np.unwrap(np.radians(eulerb(unit(N).transpose(0, 2, 1) @ R)), axis=0)) - np.array(b.rot)
    r -= 360 * np.round(r[0] / 360)
    e = 'linear' if fps is None else 'hold'
    put(c, bone, 'rot', ts, r, e, when)
    put(c, bone, 'pos', ts, loc - np.array(b.pivot), e, when)
    if np.abs(k - 1).max() > 1e-3:
        put(c, bone, 'scale', ts, [np.full(3, 1 / v) for v in k], e, when)
    return c


def reach(c, chain, path, turn=((0, (0, 0, 0)),), guess=((0, 0, 0), (0, 0, 0), (0, 0, 0)), frame=None, fps=10, salt=0, stiff=.5, tip=None, when=None):
    """Put the end of a limb where it should be. path = [(t, point, ease)] for the last joint (or `tip`, a point in cube coordinates of the
    last bone); turn = its world rotation against the bind pose. frame = bone: point and turn are given in that bone's cube coordinates.
    guess = joint angles the solution stays close to. fps = holds per second (None = smooth). Key the body first."""
    ts = np.arange(0, int(round(c.length * 60)) + 1) / 60 if fps is None else grid(c, fps, salt)
    n = len(ts)
    see = np.minimum(ts + (0 if fps is None else .03), c.length)
    P, E = track(c, path, see), track(c, turn, see)
    R = rot3b(E)
    last = m[chain[-1]]
    Rb = last.matrix()[:3, :3]
    if frame:
        F = c._world(frame, see)
        P = np.einsum('nij,nj->ni', F, np.concatenate([P, np.ones((n, 1))], 1))[:, :3]
        R = unit(F) @ R
    W = R @ Rb                                                # wanted world rotation of the last bone
    if tip is not None:
        P = P + np.einsum('nij,j->ni', W, np.array(last.pivot) - np.array(tip))
    legs = [m[b] for b in chain[:-1]]
    base = c._world(legs[0].parent.name, see)
    size = [c.value(b.name, 'scale', see) for b in legs]
    g = np.tile(np.array(guess, float).reshape(1, -1), (n, 1))
    pv = np.append(np.array(last.pivot), 1)

    def fk(th):
        M = base
        for i, b in enumerate(legs):
            M = M @ c._about(b.pivot, np.array(b.rot) + th[:, 3 * i:3 * i + 3], 0, size[i])
        return (M @ pv)[:, :3], M
    th = g.copy()
    k = th.shape[1]
    for it in range(40):
        p, _ = fk(th)
        e = P - p
        J = np.zeros((n, 3, k))
        for j in range(k):
            t2 = th.copy()
            t2[:, j] += .5
            J[:, :, j] = (fk(t2)[0] - p) / .5
        lam = 3e-3 if it < 28 else 1e-5
        A = np.einsum('nji,njk->nik', J, J) + np.eye(k) * lam
        q = np.einsum('nji,nj->ni', J, e) + lam * stiff * (g - th) * (it < 28)
        th += np.clip(np.linalg.solve(A, q[..., None])[..., 0], -20, 20)
    p, M = fk(th)
    far = np.abs(P - p).max(1) * (np.ones(n) if when is None else (ts >= when[0]) & (ts <= when[1]))
    if far.max() > .6:
        print('  %s: %s misses by %.1f at t=%.2f' % (c.name, chain[-1], far.max(), see[far.argmax()]))
    R3 = np.degrees(np.unwrap(np.radians(eulerb(unit(M).transpose(0, 2, 1) @ W)), axis=0)) - np.array(last.rot)
    vals = [th[:, 3 * i:3 * i + 3] for i in range(len(legs))] + [R3]
    for b, v in zip(chain, vals):
        put(c, b, 'rot', ts, v, 'linear' if fps is None else 'hold', when)
    return c


def march(c, chain, center, phase, duty, lift, turn=(0, 0, 0), guess=None, q=3, direction=(0, -1), cycles=1, roll=0, salt=0):
    """A step whose track may lie anywhere: on the ground the end stays nailed to the moving floor, in the air it jumps through q held places."""
    ts = np.arange(0, int(round(c.length * 60)) + 1) / 60
    S = m.stride * 16 / cycles
    path, rot_ = [], []
    for t_ in ts:
        ph = (t_ / c.length * cycles - phase) % 1.0
        if ph < duty:
            a, y, r = S * duty * (.5 - ph / duty), 0, 0
        else:
            x = (np.floor((ph - duty) / (1 - duty) * q) + .5) / q
            a, y, r = S * duty * (x - .5) * 1.1, lift * np.sin(np.pi * x), roll * np.sin(np.pi * x)
        path.append((t_, (center[0] + a * direction[0], center[1] + y, center[2] + a * direction[1]), 'linear'))
        rot_.append((t_, (turn[0] + r, turn[1], turn[2]), 'linear'))
    return reach(c, chain, path, turn=rot_, guess=guess or ((0, 0, 0),) * 3, fps=None)


def feet(c, *sides):
    for s in sides or 'lr':
        c.plant(LEG[s], bend=(-4, 6, -4))
    return c


def stutter(c, q=3):
    """Gait with missing frames: a foot on the ground keeps its place exactly, a foot in the air jumps through q held poses."""
    c._solve()
    for e in c.iks:
        du = e['duty']
        for b in e['chain']:
            for ch in ('rot', 'pos'):
                if (b, ch) not in c.fixed:
                    continue
                ts, v = c.fixed[(b, ch)]
                ph = (ts / c.length * e['cycles'] - e['phase']) % 1.0
                x = (ph - du) / (1 - du)
                xq = (np.floor(np.clip(x, 0, .9999) * q) + .5) / q
                tq = np.where(ph >= du, ts + (xq - x) * (1 - du) * c.length / e['cycles'], ts) % c.length
                c.fixed[(b, ch)] = (ts, np.stack([np.interp(tq, ts, v[:, i]) for i in range(3)], -1))


def claw(c, s, keys, spread=1.0):
    """Finger curl of one hand: keys = [(t, curl)] in degrees, positive = closing; every finger is a little different and late."""
    if c.loop:
        keys = [(t_ + .025, v) for t_, v in keys]
    for i, (f, e) in enumerate(zip(FINGERS[s], TIPS[s])):
        k = [(t_, ((v if np.ndim(v) == 0 else v[i]) * -.6, 0, SG[s] * (i - 1) * 6 * (spread - 1)), 'hold') for t_, v in keys]
        c.rot(f, k)
        c.rot(e, [(t_, ((v if np.ndim(v) == 0 else v[i]) * -1.0, 0, 0), 'hold') for t_, v in keys])
    c.rot('thumb_' + s, [(t_, ((v if np.ndim(v) == 0 else np.mean(v)) * -.4, 0, 0), 'hold') for t_, v in keys])


def blink(c, *ts, hold=.05):
    for t_ in ts:
        c.pos('lid_up', [(t_, (0, 0, 0), 'linear'), (t_ + .05, (0, -4.6, 0), 'out_quad'), (t_ + .05 + hold, (0, -4.6, 0), 'linear'), (t_ + .2 + hold, (0, 0, 0), 'in_out_sine')])
        c.pos('lid_lo', [(t_, (0, 0, 0), 'linear'), (t_ + .05, (0, 2.0, 0), 'out_quad'), (t_ + .05 + hold, (0, 2.0, 0), 'linear'), (t_ + .2 + hold, (0, 0, 0), 'in_out_sine')])


HAND = {s: np.array(m['hand_' + s].pivot) for s in 'lr'}
DROOP = ((10, 0, 20), (0, 0, 0), (0, 0, 0))

# ================================================================ clips
SH = {s: ((10, 0, SG[s] * 20), (0, 0, 0), (0, 0, 0)) for s in 'lr'}      # elbows up and out, the way she likes them
STILL = [(0, 0)]


def arms(c, l=None, r=None, lt=((0, (0, 0, 0)),), rt=((0, (0, 0, 0)),), fps=10, frame=None, gl=None, gr=None, salt=0):
    for s, pth, tr, g in (('l', l, lt, gl), ('r', r, rt, gr)):
        if pth is not None:
            reach(c, ARM[s], pth, turn=tr, guess=g or SH[s], fps=fps, frame=frame, salt=salt + (s == 'l'))


# idle: nothing moves for a long time. Then the bell turns too far, in one frame, and grinds back as if you had imagined it.
c = m.clip('idle', 5.0, loop=True)
c.sway('hips', 'y', .18, 5, channel='pos').sway('chest', 'x', .5, 5, phase=.1)
c.rot('spine', [(0, (0, 0, 2)), (2.9, (0, 0, 2)), (2.94, (0, 4, 4), 'linear'), (3.5, (0, 4, 4)), (4.6, (0, 0, 2), 'in_out_sine')])
c.rot('bell', [(0, (-3, 0, 0)), (2.9, (-3, 0, 0)), (2.93, (2, 8, -30), 'linear'), (3.6, (2, 8, -30)), (4.7, (-3, 0, 0), 'in_out_sine')])
c.rot('teeth_in', [(0, (0, 0, 0)), (2.96, (0, 0, 0)), (3.0, (0, 45, 0), 'linear'), (3.6, (0, 45, 0)), (4.7, (0, 0, 0), 'in_out_sine')])
c.pos('eye', [(0, (0, 0, 0)), (1.2, (0, 0, 0)), (1.24, (1.0, .2, 0), 'linear'), (1.9, (1.0, .2, 0)), (1.94, (-.9, -.3, 0), 'linear'), (2.6, (-.9, -.3, 0)),
              (2.64, (0, 0, 0), 'linear'), (5, (0, 0, 0))])
c.scale('pupil', [(0, 1), (2.93, 1), (2.97, (.55, .55, 1), 'linear'), (3.7, (.55, .55, 1)), (4.7, 1)])
blink(c, .5, 4.4)
c.chain(TONGUE[1:], 'z', 1.0, 2.5, lag=.07)
feet(c)
c.plant(ARM['l'], foot=(-15.4, 0, -.8), axes=['xz', 'xz', 'x'], bend=[(0, 0, 0)] * 3)
IDLE_R, IDLE_RT = (15.5, 33.5, -7), (16, 14, -4)
arms(c, r=[(0, IDLE_R), (2.95, IDLE_R), (2.97, (16, 35, -8), 'linear'), (4.0, IDLE_R)], rt=[(0, IDLE_RT)], gr=((18, 0, 26), (10, 0, 0), (20, 0, 0)), fps=9)
claw(c, 'r', [(0, (-8, 10, 24)), (.9, (-8, 26, 24)), (1.0, (-8, 10, 24)), (2.97, (30, 40, 46)), (4.0, (-8, 10, 24))])
claw(c, 'l', [(0, 0), (2.97, 6), (3.6, 0)])

# run: the body glides, the legs miss frames, the hands climb through the air towards you
RUN = {'hips': dict(rot=(-12, 0, 0), pos=(0, -1.6, 0)), 'spine': (-14, 0, 0), 'chest': (-8, 0, 0), 'neck': (14, 0, 0), 'bell': (14, 0, 0)}


def crawl_air(c, s, ph, salt, y=0, z=0):
    L, k = c.length, SG[s]
    ring = [(0, (k * 9, 33 + y, -18 + z)), (.2, (k * 10, 20 + y, -18 + z)), (.42, (k * 15, 14 + y, -3 + z)), (.62, (k * 19, 22 + y, 12 + z)), (.82, (k * 15, 38 + y, -2 + z))]
    spin = [(0, (78, 0, 0)), (.2, (40, 0, 0)), (.42, (-20, 0, k * 8)), (.62, (-30, 0, k * 16)), (.82, (70, 0, 0))]
    mv = lambda q: sorted([((t_ + ph) % 1 * L, v) for t_, v in q])
    reach(c, ARM[s], mv(ring), turn=mv(spin), guess=((-10, 0, k * 10), (0, 0, 0), (10, 0, 0)), fps=11, salt=salt)
    claw(c, s, mv([(0, -14), (.2, 30), (.42, 50), (.82, 0)]))


def gait(c, duty=.36, lift=7, direction='forward', cycles=1, q=3, toe=30, **kw):
    for s, ph in (('l', 0), ('r', .5)):
        c.step(LEG[s], ph, duty, lift, direction, bend=(10, -14, 8), toe=toe, cycles=cycles, **kw)
    stutter(c, q)


c = m.clip('run', 0.6, loop=True)
c.key(0, RUN)
c.sway('hips', 'y', .9, .3, phase=.06, channel='pos').sway('hips', 'y', 7, .6, phase=0).sway('hips', 'z', 3, .6, phase=.25)
c.sway('chest', 'y', -11, .6, phase=.02).sway('neck', 'y', 5, .6, phase=.05).sway('bell', 'z', 4, .6, phase=.35).sway('bell', 'x', 2, .3, phase=.2)
c.chain(TONGUE[1:], 'x', 4, .3, lag=.08, grow=1.1).chain(TONGUE[1:], 'z', 5, .6, lag=.08)
gait(c)
crawl_air(c, 'r', 0, 1), crawl_air(c, 'l', .5, 3)

# run_back: she backs off without ever taking the eye off you, palms held out
c = m.clip('run_back', 0.6, loop=True)
c.key(0, {'hips': dict(rot=(8, 0, 0), pos=(0, -2.4, 0)), 'spine': (8, 0, 0), 'chest': (2, 0, 0), 'neck': (-10, 0, 0), 'bell': (0, 0, 10)})
c.sway('hips', 'y', .8, .3, phase=.06, channel='pos').sway('hips', 'y', 6, .6).sway('chest', 'y', -8, .6).sway('bell', 'z', 5, .6, phase=.3).sway('neck', 'y', 3, .6)
gait(c, .40, 6, 'back', toe=8)
arms(c, l=[(0, (-13, 27, -13)), (.3, (-15, 23, -9))], r=[(0, (14, 29, -9)), (.3, (12, 33, -13))], lt=[(0, (112, 0, 6)), (.3, (96, 0, 0))], rt=[(0, (96, 0, 0)), (.3, (112, 0, -6))],
     gl=((0, 0, -10), (0, 0, 0), (20, 0, 0)), gr=((0, 0, 10), (0, 0, 0), (20, 0, 0)), fps=9)
claw(c, 'l', [(0, (-10, 6, 0)), (.3, (12, 20, 26))]), claw(c, 'r', [(0, (12, 24, 20)), (.3, (-8, 0, 8))])

# strafe: crossed steps, the bell hangs the other way like a pendulum
c = m.clip('strafe_l', 0.6, loop=True)
c.key(0, {'hips': dict(rot=(-6, 0, 9), pos=(0, -2.2, 0)), 'spine': (-6, 0, 5), 'chest': (-2, 0, -4), 'neck': (6, 0, -6), 'bell': (4, 0, -14)})
c.sway('hips', 'y', .7, .3, phase=.1, channel='pos').sway('bell', 'z', 7, .3, phase=.2).sway('chest', 'y', 5, .6)
c.step(LEG['l'], 0, .42, 6, 'left', bend=(10, -14, 8), cycles=2, toe=6).step(LEG['r'], .5, .42, 6, 'left', bend=(10, -14, 8), cycles=2, toe=6)
stutter(c, 2)
arms(c, l=[(0, (-24, 26, -4)), (.3, (-27, 19, -7))], r=[(0, (15, 20, 4)), (.3, (18, 27, 0))], lt=[(0, (20, 0, -58)), (.3, (10, 0, -44))], rt=[(0, (0, 0, 14)), (.3, (24, 0, 26))], fps=9)
claw(c, 'l', [(0, (-10, 6, 0)), (.3, (12, 20, 26))]), claw(c, 'r', [(0, (12, 24, 20)), (.3, (-8, 0, 8))])
m.clip_from('strafe_r', 'strafe_l', mirror=True)

# stalk: nobody is looking. Belly to the floor, rump high, the tongue half reeled in so that the heart cannot ring, four stilts working like a spider's
STALK = {'hips': dict(rot=(-78, 0, 0), pos=(0, -10, 9)), 'spine': (-20, 0, 0), 'chest': (2, 0, 0), 'neck': (52, 0, 0), 'bell': (74, 0, -8)}


def pull(c, keys):
    """Reel the tongue in without squeezing it: the links slide into each other. keys = [(t, share 0..1, ease)], 1 = the heart sits between the teeth."""
    for i, b in enumerate(TONGUE[1:]):
        c.pos(b, [(q[0], (0, 3.4 * q[1] * (1 if i < 4 else .55), 0), q[2] if len(q) > 2 else 'smooth') for q in keys])
    for i, b in enumerate(TONGUE):
        for q in keys:
            if q[1] > .5 and i < 5:
                c.rot(b, [(q[0], (-TC[i][0], 0, 0), q[2] if len(q) > 2 else 'smooth')])
    c.scale('tongue6', [(q[0], 1 - .22 * q[1], q[2] if len(q) > 2 else 'smooth') for q in keys])


c = m.clip('stalk', 0.46, loop=True)
c.key(0, STALK)
c.sway('hips', 'y', .5, .23, channel='pos').sway('hips', 'y', 9, .46).sway('spine', 'z', 7, .46, phase=.05).sway('chest', 'y', 7, .46, phase=.2).sway('neck', 'z', 5, .46, phase=.1)
c.sway('bell', 'z', 4, .23, phase=.1).sway('bell', 'x', 2, .23, phase=.3)
pull(c, [(0, .6)])        # it dangles in front of the lip: further in it would swing through the bronze
c.rot('teeth_in', [(0, (0, 0, 0)), (.115, (0, 12, 0), 'linear'), (.23, (0, 0, 0), 'linear'), (.345, (0, -12, 0), 'linear')])
for s, ph in (('l', .06), ('r', .56)):
    k = SG[s]
    march(c, LEG[s], (k * 14, 1, 17), ph, .46, 6, turn=(0, -k * 20, 0), guess=((60, 0, k * 50), (-40, 0, 0), (10, 0, 0)), roll=-30)
for s, ph in (('r', .02), ('l', .52)):
    k = SG[s]
    march(c, ARM[s], (k * 21, 11, -9), ph, .44, 9, turn=(26, 0, k * 14), guess=((70, 0, k * 70), (0, 0, k * -20), (0, 0, k * -20)), roll=30)
claw(c, 'l', [(0, 0), (.12, 26), (.24, -10)]), claw(c, 'r', [(0, -10), (.12, 0), (.35, 26)])

# air: a dropped spider; land: takes it on all fours
c = m.clip('air', 0.8, loop=True)
c.key(0, {'hips': dict(rot=(-14, 0, 0), pos=(0, 2, 0)), 'spine': (-6, 0, 0), 'chest': (10, 0, 0), 'neck': (0, 0, 0), 'bell': (-16, 0, 4)})
c.sway('hips', 'z', 4, .8).sway('bell', 'z', 5, .8, phase=.2)
for s in 'lr':
    k = SG[s]
    c.rot('thigh_' + s, [(0, (24 + 14 * k, 0, k * 16)), (.4, (30 - 14 * k, 0, k * 20))]).rot('shin_' + s, [(0, (-20, 0, 0)), (.4, (-34, 0, 0))])
    c.rot('meta_' + s, [(0, (-10, 0, 0)), (.4, (12, 0, 0))]).rot('foot_' + s, [(0, (-46, 0, 0)), (.4, (-34, 0, 0))])
arms(c, l=[(0, (-21, 40, -5)), (.4, (-23, 34, -9))], r=[(0, (23, 36, -8)), (.4, (20, 43, -3))], lt=[(0, (60, 0, -60)), (.4, (50, 0, -40))], rt=[(0, (50, 0, 40)), (.4, (60, 0, 64))],
     gl=((30, 0, 0), (0, 0, 0), (0, 0, 0)), gr=((30, 0, 0), (0, 0, 0), (0, 0, 0)), fps=9)
claw(c, 'l', [(0, -14), (.3, 10), (.6, -4)]), claw(c, 'r', [(0, 8), (.4, -14)])
for s in 'lr':
    jerk(c, LEG[s], 9, salt=2 + (s == 'l'))

c = m.clip('land', 0.42)
LOW = {'hips': dict(rot=(-30, 0, 0), pos=(0, -11, 3)), 'spine': (-14, 0, 0), 'chest': (-8, 0, 0), 'neck': (18, 0, 0), 'bell': (20, 0, 14)}
c.key(0, {'hips': dict(rot=(-8, 0, 0), pos=(0, 1, 0)), 'spine': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'bell': (-14, 0, 0)})
c.key(.07, LOW, 'out_quart').key(.17, LOW, 'linear', amount=.94).key(.42, 'rest', 'in_out_cubic')
c.shake('bell', (3, 0, 9), 9, .07, .42)
feet(c)
arms(c, l=[(0, (-22, 34, -8)), (.06, (-19, 14.6, -7), 'linear'), (.24, (-19, 14.6, -7)), (.42, HAND['l'], 'in_out_sine')],
     r=[(0, (22, 38, -8)), (.08, (18, 14.6, -10), 'linear'), (.24, (18, 14.6, -10)), (.42, HAND['r'], 'in_out_sine')], fps=14)
claw(c, 'l', [(0, -10), (.07, 8), (.3, 0)]), claw(c, 'r', [(0, -10), (.09, 8), (.3, 0)])

# dodge: a few frames are cut out of the film. She is standing, she is flat on the floor, she is standing
c = m.clip('dodge', 0.42)
FLAT = {'hips': dict(rot=(-64, 0, 10), pos=(0, -15.5, 3)), 'spine': (-14, 0, 8), 'chest': (-4, 0, 6), 'neck': (30, 0, 10), 'bell': (60, 0, 22)}
c.key(0, 'rest').key(.045, {'hips': dict(rot=(6, 0, -8), pos=(0, 2, 0)), 'spine': (8, 0, 0), 'chest': (6, 0, 0), 'neck': (0, 0, 0), 'bell': (-10, 0, -14)}, 'linear')
c.key(.075, FLAT, 'linear').key(.25, FLAT, 'linear', amount=.96).key(.29, FLAT, 'linear', amount=.45).key(.42, 'rest', 'out_cubic')
c.scale('pupil', [(0, 1), (.08, (1.5, 1.5, 1)), (.42, 1)])
for s in 'lr':
    k = SG[s]
    reach(c, LEG[s], [(0, (k * 6.4, 1, 1)), (.075, (k * 14, 1, 8), 'linear'), (.25, (k * 13, 1, 6), 'linear'), (.29, (k * 9, 1, 3), 'linear'), (.42, (k * 6.4, 1, 1))],
          guess=((40, 0, k * 40), (-20, 0, 0), (0, 0, 0)), fps=None)
arms(c, l=[(0, HAND['l']), (.05, (-20, 36, -4), 'linear'), (.08, (-20, 6, -17), 'linear'), (.25, (-16, 6, -20), 'linear'), (.42, HAND['l'])],
     r=[(0, HAND['r']), (.05, (20, 30, 8), 'linear'), (.08, (24, 6, -8), 'linear'), (.25, (22, 6, -14), 'linear'), (.42, HAND['r'])],
     lt=[(0, (0, 0, 0)), (.08, (62, 0, -10), 'linear'), (.27, (62, 0, -10)), (.42, (0, 0, 0))], rt=[(0, (0, 0, 0)), (.08, (62, 0, 30), 'linear'), (.27, (62, 0, 30)), (.42, (0, 0, 0))],
     gl=((40, 0, 10), (20, 0, 0), (20, 0, 0)), gr=((40, 0, -10), (20, 0, 0), (20, 0, 0)), fps=16)
claw(c, 'l', [(0, 0), (.08, -16), (.3, 0)]), claw(c, 'r', [(0, 0), (.08, -16), (.3, 0)])

# ---------------------------------------------------------------- weapons
UNBEND = [(-TC[i][0] * k, 0, 0) for i, k in enumerate((.6, 1, 1, 1, 1))] + [(0, 0, 0)]


def tongue(c, t_, x, z=0, wave=None, ease='smooth', stretch=1.0, straight=1.0):
    """straight 1 = along the axis of the bell, 0 = hanging. x adds to every joint."""
    for i, b in enumerate(TONGUE):
        w = wave[i] if wave else 0
        c.rot(b, [(t_, (UNBEND[i][0] * straight + x + w, 0, z), ease)])
        if stretch != 1.0 or (b, 'scale') in c.keys:
            c.scale(b, [(t_, (1, stretch if i == 0 else 1, 1) if i < 5 else (1, 1 / stretch, 1), ease)])


c = m.clip('primary', 0.45)
c.scale('tongue1', [(0, 1)]).scale('tongue6', [(0, 1)])
tongue(c, 0, 0, straight=0)
tongue(c, .075, -9, straight=.5, ease='out_quad', stretch=.72)
tongue(c, .14, 12, wave=(0, 0, 0, 2, 4, 4), straight=1, ease='in_quad', stretch=2.0)
tongue(c, .18, 2, straight=1, ease='linear', stretch=1.9)
tongue(c, .30, -8, straight=.6, stretch=1.0)
tongue(c, .45, 0, straight=0, ease='in_out_sine')
c.key(0, {'chest': (0, 0, 0), 'neck': dict(rot=(0, 0, 0), pos=(0, 0, 0)), 'bell': (0, 0, 0)})
c.key(.075, {'chest': (14, 8, 0), 'neck': dict(rot=(18, 6, 0), pos=(0, 0, 1.5)), 'bell': (-30, 0, 10)}, 'out_cubic')
c.key(.14, {'chest': (-20, -6, 0), 'neck': dict(rot=(-38, -4, 0), pos=(0, 0, -3)), 'bell': (98, 0, -6)}, 'in_quad')
c.key(.20, {'chest': (-18, -5, 0), 'neck': dict(rot=(-34, -4, 0), pos=(0, 0, -3)), 'bell': (92, 0, -8)}, 'linear')
c.key(.45, 'rest', 'in_out_cubic')
c.shake('bell', (0, 0, 5), 12, .15, .4)
c.rot('teeth_in', [(0, (0, 0, 0)), (.14, (0, 0, 0)), (.16, (0, 45, 0), 'linear'), (.45, (0, 90, 0))])
c.scale('pupil', [(0, 1), (.075, (.5, .5, 1)), (.2, (1.5, 1.5, 1)), (.45, 1)])
arms(c, l=[(0, (-17, 20, 0)), (.07, (-15, 26, -10), 'linear'), (.15, (-23, 25, 17), 'linear'), (.24, (-23, 24, 16)), (.45, (-17, 20, 0))],
     r=[(0, (17, 20, 0)), (.07, (15, 30, -10), 'linear'), (.15, (24, 30, 16), 'linear'), (.24, (24, 28, 15)), (.45, (17, 20, 0))],
     lt=[(0, (0, 0, 0)), (.07, (60, 0, 0), 'linear'), (.15, (-70, 0, -16), 'linear'), (.24, (-60, 0, -16)), (.45, (0, 0, 0))],
     rt=[(0, (0, 0, 0)), (.07, (60, 0, 0), 'linear'), (.15, (-70, 0, 16), 'linear'), (.24, (-60, 0, 16)), (.45, (0, 0, 0))], fps=14)
claw(c, 'l', [(0, 10), (.07, 50), (.15, -16), (.3, 10)]), claw(c, 'r', [(0, 10), (.07, 50), (.15, -16), (.3, 10)])
c.mark('hit', .15)

# secondary: one toll. She throws the bell over with her whole back and the heart strikes the lip
c = m.clip('secondary', 0.6)
c.key(0, {'spine': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (0, 0, 0), 'bell': (0, 0, 0)})
c.key(.17, {'spine': (4, 0, 12), 'chest': (6, 10, 16), 'neck': (0, 0, 14), 'bell': (-12, 0, 40)}, 'out_cubic')
c.key(.29, {'spine': (-4, 0, -14), 'chest': (-8, -10, -18), 'neck': (0, 0, -18), 'bell': (14, 0, -62)}, 'in_cubic')
c.key(.37, {'spine': (-4, 0, -11), 'chest': (-6, -8, -14), 'neck': (0, 0, -12), 'bell': (12, 0, -44)}, 'out_quad')
c.key(.60, 'rest', 'in_out_sine')
c.shake('bell', (0, 5, 7), 17, .29, .6, decay=5).shake('eye_base', (0, 0, 9), 19, .29, .55)
c.rot('teeth_in', [(0, (0, 0, 0)), (.29, (0, 0, 0)), (.31, (0, 45, 0), 'linear'), (.6, (0, 90, 0), 'out_quad')])
c.scale('pupil', [(0, 1), (.27, 1), (.30, (.4, .4, 1), 'linear'), (.6, 1)])
for i, b in enumerate(TONGUE):
    c.rot(b, [(0, (0, 0, 0)), (.17, (0, 0, -16)), (.29, (UNBEND[i][0] * .5, 0, 24), 'in_cubic'), (.40, (UNBEND[i][0] * .3, 0, -10)), (.6, (0, 0, 0))])
arms(c, l=[(0, (-17, 20, 0)), (.16, (-24, 14, -2), 'linear'), (.29, (-24, 38, -6), 'linear'), (.4, (-22, 33, -4)), (.6, (-17, 20, 0))],
     r=[(0, (17, 20, 0)), (.16, (24, 40, -4), 'linear'), (.29, (20, 12, 0), 'linear'), (.4, (20, 14, 0)), (.6, (17, 20, 0))],
     lt=[(0, (0, 0, 0)), (.16, (0, 0, -20)), (.29, (20, 0, -80), 'linear'), (.6, (0, 0, 0))], rt=[(0, (0, 0, 0)), (.16, (20, 0, 80)), (.29, (0, 0, 20), 'linear'), (.6, (0, 0, 0))], fps=12)
claw(c, 'l', [(0, 10), (.16, 20), (.29, -16), (.45, 10)]), claw(c, 'r', [(0, 10), (.16, -16), (.29, 24), (.45, 10)])
c.mark('hit', .29).mark('fire', .29)

# reload: she reels her tongue in hand over hand, chews on the heart, swallows wrong, and spits it back out
c = m.clip('reload', 1.6)
c.scale('tongue1', [(0, 1), (1.16, 1), (1.25, (1, 1.7, 1), 'out_quad'), (1.38, (1, .9, 1)), (1.6, 1)])
for b in TONGUE:
    c.rot(b, [(0, (0, 0, 0)), (.26, (0, 0, 0)), (1.25, (0, 0, 0)), (1.38, (-6, 0, 0)), (1.6, (0, 0, 0))])
pull(c, [(0, 0), (.22, 0), (.30, .33, 'out_quad'), (.44, .33), (.52, .66, 'out_quad'), (.60, .66), (.70, 1, 'out_quad'), (1.16, 1, 'linear'), (1.25, 0, 'in_quad'), (1.6, 0)])
c.scale('tongue6', [(1.25, (1, 1 / 1.5, 1), 'in_quad'), (1.38, 1), (1.6, 1)])
c.rot('bell', [(0, (0, 0, 0)), (.22, (12, 0, 6)), (.30, (4, 0, 2), 'out_quad'), (.44, (14, 0, -6)), (.52, (4, 0, -2), 'out_quad'), (.70, (20, 0, 0), 'out_quad'),
               (.80, (4, 0, 8), 'in_quad'), (.88, (16, 0, 6)), (.96, (4, 0, -8), 'in_quad'), (1.04, (14, 0, -4)), (1.14, (-26, 0, 0), 'out_cubic'), (1.25, (30, 0, 0), 'in_quad'), (1.6, (0, 0, 0), 'in_out_sine')])
c.rot('neck', [(0, (0, 0, 0)), (.70, (8, 0, 0)), (1.14, (14, 0, 0)), (1.25, (-24, 0, 0), 'in_quad'), (1.6, (0, 0, 0))])
c.rot('chest', [(0, (0, 0, 0)), (.22, (-6, 8, 0)), (.44, (-6, -8, 0)), (.70, (0, 0, 0)), (1.14, (12, 0, 0), 'out_cubic'), (1.25, (-12, 0, 0), 'in_quad'), (1.6, (0, 0, 0))])
c.rot('teeth_in', [(0, (0, 0, 0)), (.70, (0, 0, 0)), (.80, (0, 60, 0)), (.88, (0, 40, 0)), (.96, (0, 110, 0)), (1.04, (0, 90, 0)), (1.6, (0, 90, 0))])
c.pos('eye', [(0, (0, 0, 0)), (.3, (0, -1, 0)), (.7, (0, -1, 0)), (.8, (.7, .8, 0)), (.96, (-.7, .8, 0)), (1.14, (0, 1, 0)), (1.25, (0, 0, 0), 'linear'), (1.6, (0, 0, 0))])
blink(c, 1.18)
arms(c, l=[(0, (-17, 20, 0)), (.12, (-6, 20, -9), 'linear'), (.30, (-8, 31, -19), 'linear'), (.42, (-6, 22, -11), 'linear'), (.56, (-9, 30, -20)), (.70, (-12, 27, -18)), (1.14, (-13, 29, -14)), (1.26, (-20, 30, 4), 'linear'), (1.6, (-17, 20, 0))],
     r=[(0, (17, 20, 0)), (.18, (9, 30, -18), 'linear'), (.30, (6, 21, -10), 'linear'), (.52, (9, 31, -19), 'linear'), (.70, (12, 28, -18)), (1.14, (13, 29, -14)), (1.26, (21, 34, 2), 'linear'), (1.6, (17, 20, 0))],
     lt=[(0, (0, 0, 0)), (.12, (70, -30, 0)), (.70, (110, -40, 0)), (1.14, (100, -30, 0)), (1.26, (0, 0, -40)), (1.6, (0, 0, 0))],
     rt=[(0, (0, 0, 0)), (.12, (70, 30, 0)), (.70, (110, 40, 0)), (1.14, (100, 30, 0)), (1.26, (0, 0, 40)), (1.6, (0, 0, 0))], fps=11)
claw(c, 'l', [(0, 10), (.12, 10), (.2, 60), (.42, 20), (.5, 64), (.7, 20), (1.26, -14), (1.45, 10)]), claw(c, 'r', [(0, 10), (.18, 0), (.30, 62), (.52, 10), (.62, 60), (.75, 20), (1.26, -14), (1.45, 10)])
c.mark('step', .30).mark('step', .52).mark('hit', .70).mark('fire', 1.25)

# ---------------------------------------------------------------- abilities
# a1: one finger to the bell. The world goes quiet
c = m.clip('a1', 0.5)
c.key(0, {'chest': (0, 0, 0), 'neck': (0, 0, 0), 'bell': (0, 0, 0)})
c.key(.08, {'chest': (4, -8, 0), 'neck': (4, 0, 0), 'bell': (-10, 0, -8)}, 'out_cubic')
c.key(.20, {'chest': (-10, 6, 0), 'neck': (-10, 4, 0), 'bell': (16, 0, 24)}, 'out_quart').key(.40, {'chest': (-9, 6, 0), 'neck': (-9, 4, 0), 'bell': (14, 0, 26)}, 'linear')
c.key(.50, 'rest', 'in_out_sine')
c.scale('pupil', [(0, 1), (.20, (.5, .5, 1), 'linear'), (.42, (.5, .5, 1)), (.5, 1)])
for b in TONGUE:                                               # even the heart holds still, tucked between the teeth
    c.rot(b, [(0, (0, 0, 0)), (.42, (0, 0, 0)), (.5, (0, 0, 0))])
pull(c, [(0, 0), (.14, 1, 'in_quad'), (.38, 1, 'linear'), (.5, 0, 'out_quad')])
SHH = [(0, (17, 20, 0)), (.07, (18, 30, -8), 'linear'), (.19, (4, 22, -21), 'linear'), (.42, (4, 22, -21)), (.5, (12, 21, -8))]
arms(c, l=[(0, (-17, 20, 0)), (.19, (-24, 17, 8)), (.42, (-24, 17, 8)), (.5, (-17, 20, 0))], r=SHH, lt=[(0, (0, 0, 0)), (.19, (-20, 0, -34)), (.42, (-20, 0, -34)), (.5, (0, 0, 0))],
     rt=[(0, (0, 0, 0)), (.07, (60, 0, 0), 'linear'), (.19, (170, 14, 4), 'linear'), (.42, (170, 14, 4)), (.5, (60, 0, 0))], fps=12)
claw(c, 'r', [(0, 10), (.12, (-6, 88, 92)), (.45, 10)]), claw(c, 'l', [(0, 10), (.19, -14), (.45, 10)])
c.mark('fire', .20)

# a2: she takes her own head off and throws it
c = m.clip('a2', 0.6)
c.key(0, {'spine': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (0, 0, 0)})
c.key(.10, {'spine': (-6, 0, 0), 'chest': (-14, 0, 0), 'neck': (-14, 0, 0)}, 'out_cubic')
c.key(.20, {'spine': (4, 0, 4), 'chest': (10, 0, 6), 'neck': (26, 0, 0)}, 'in_quad').key(.31, {'spine': (14, 0, 0), 'chest': (24, 8, 0), 'neck': (22, 0, 0)}, 'out_cubic')
c.key(.40, {'spine': (-14, 0, 0), 'chest': (-30, -10, 0), 'neck': (-26, 0, 0)}, 'in_cubic').key(.47, {'spine': (-13, 0, 0), 'chest': (-28, -8, 0), 'neck': (-18, 0, 10)}, 'out_quad')
c.key(.60, 'rest', 'in_out_sine')
A2 = m.clips['a2']
B0 = bell.at(O)
place(c, 'bell', [(0, B0), (.10, (B0[0], B0[1] - 1.5, B0[2] - 1)), (.17, (1, 43, -9), 'in_quad'), (.31, (0, 50, 10), 'out_quad'), (.40, (0, 40, -27), 'in_quad'), (.43, (0, 38, -40), 'linear'), (.6, (0, 38, -40))],
      [(0, (TILT, 0, 9)), (.10, (TILT - 8, 0, -6)), (.17, (30, 0, 22), 'in_quad'), (.31, (64, 0, 4), 'out_quad'), (.40, (-30, 0, 0), 'in_quad'), (.43, (-60, 0, 0), 'linear'), (.6, (-60, 0, 0))], O)
c.scale('bell', [(0, 1), (.42, 1), (.435, .001, 'linear'), (.6, .01)])
GRIP = ((40, 0, 0), (0, 0, 0), (20, 0, 0))
AP = .06
arms(c, l=[(0, (-17, 20, 0)), (.40, (-9, 36, -27)), (.42, (-8, 34, -30), 'linear'), (.50, (-12, 27, -24)), (.6, (-17, 20, 0))], r=[(0, (17, 20, 0)), (.40, (9, 36, -27)), (.42, (8, 36, -30), 'linear'), (.50, (13, 24, -20)), (.6, (17, 20, 0))],
     lt=[(0, (0, 0, 0)), (.42, (80, 0, 0)), (.50, (60, 0, 0)), (.6, (0, 0, 0))], rt=[(0, (0, 0, 0)), (.42, (84, 0, 0)), (.50, (40, 0, 0)), (.6, (0, 0, 0))], fps=14)
for s_ in 'lr':
    k = SG[s_]
    reach(c, ARM[s_], [(0, (k * 13, 34, 0))], turn=[(0, (0, 0, k * -26))], guess=GRIP, frame='bell', fps=None, when=(AP, .40))
claw(c, 'l', [(0, 10), (AP, 24), (.41, -14), (.52, 10)]), claw(c, 'r', [(0, 10), (AP, 24), (.41, -14), (.52, 10)])
c.mark('hit', .17).mark('fire', .41)

# headless: the bell is gone. A neck with three links of chain, running about with both hands out
c = m.clip('headless', 0.48, loop=True)
c.key(0, {'hips': dict(rot=(4, 0, 0), pos=(0, -2, 0)), 'spine': (6, 0, 0), 'chest': (4, 0, 0), 'neck': (-12, 0, 0)})
c.sway('hips', 'y', 1.1, .24, phase=.06, channel='pos').sway('hips', 'z', 5, .48, phase=.2).sway('spine', 'z', -7, .48, phase=.25).sway('chest', 'y', 16, .48, phase=.1)
c.sway('neck', 'z', 16, .48, phase=.35, sharp=.6).sway('neck', 'x', 7, .24, phase=.1)
gait(c, .36, 10, toe=36)
arms(c, l=[(0, (-6, 36, -20)), (.12, (-14, 27, -19)), (.24, (-9, 22, -22)), (.36, (-3, 31, -23))], r=[(0, (8, 22, -21)), (.12, (3, 31, -23)), (.24, (7, 37, -19)), (.36, (15, 28, -18))],
     lt=[(0, (112, 10, 0)), (.24, (84, -14, 0))], rt=[(0, (84, 14, 0)), (.24, (112, -10, 0))], gl=((20, 0, -10), (0, 0, 0), (10, 0, 0)), gr=((20, 0, 10), (0, 0, 0), (10, 0, 0)), fps=12)
claw(c, 'l', [(0, (-16, -4, 10)), (.12, (10, 24, -10)), (.24, (-14, 8, 30)), (.36, (20, -10, 0))]), claw(c, 'r', [(0, (14, 8, 30)), (.12, (-10, 24, 10)), (.24, (-16, -4, 10)), (.36, (20, 0, -10))])

# a3 and leap: out of the dark, everything first
LEAP = {'hips': dict(rot=(16, 0, 0), pos=(0, 3, 3)), 'spine': (-14, 0, 0), 'chest': (-22, 0, 0), 'neck': (-22, 0, 0), 'bell': (78, 0, -12)}
LEAP_L, LEAP_R = (-13, 34, -23), (15, 27, -25)
LEAP_LT, LEAP_RT = (92, 0, -14), (80, 0, 22)
FOOT_L, FOOT_R = (-8, 16, -19), (10, 10, -20)
FOOT_LT, FOOT_RT = (58, 10, 0), (46, -12, 0)
KICK = ((60, 0, 0), (-20, 0, 0), (10, 0, 0))
c = m.clip('a3', 0.5)
COIL = {'hips': dict(rot=(-34, 0, 0), pos=(0, -13, 6)), 'spine': (-22, 0, 0), 'chest': (-16, 0, 0), 'neck': (24, 0, 0), 'bell': (44, 0, 26)}
c.key(0, 'rest').key(.10, COIL, 'out_cubic').key(.17, COIL, 'linear', amount=1.06).key(.27, LEAP, 'out_quart').key(.5, LEAP, 'linear')
c.scale('pupil', [(0, 1), (.10, (.5, .5, 1)), (.17, (.5, .5, 1)), (.25, (1.6, 1.6, 1)), (.5, (1.6, 1.6, 1))])
for i, b in enumerate(TONGUE):
    c.rot(b, [(0, (0, 0, 0)), (.1, (-6, 0, 0)), (.17, (-6, 0, 0)), (.27, (UNBEND[i][0] * .5 - 8, 0, 0)), (.5, (UNBEND[i][0] * .5 - 8, 0, 0))])
arms(c, l=[(0, HAND['l']), (.07, (-22, 13, 2), 'linear'), (.17, (-21, 13, 3)), (.20, (-19, 30, -12), 'linear'), (.26, LEAP_L, 'linear')], r=[(0, HAND['r']), (.07, (22, 13, 6), 'linear'), (.17, (21, 13, 7)), (.20, (21, 26, -12), 'linear'), (.26, LEAP_R, 'linear')],
     lt=[(0, (0, 0, 0)), (.17, (0, 0, -14)), (.20, (60, 0, -20), 'linear'), (.26, LEAP_LT, 'linear')], rt=[(0, (0, 0, 0)), (.17, (0, 0, 14)), (.20, (60, 0, 20), 'linear'), (.26, LEAP_RT, 'linear')], fps=16)
for s, f, tr in (('l', FOOT_L, FOOT_LT), ('r', FOOT_R, FOOT_RT)):
    k = SG[s]
    reach(c, LEG[s], [(0, (k * 6.4, 1, 1)), (.17, (k * 6.4, 1, 1)), (.21, (k * 7, 6, 4), 'linear'), (.27, f, 'linear')], turn=[(0, (0, 0, 0)), (.17, (0, 0, 0)), (.21, (-40, 0, 0), 'linear'), (.27, tr, 'linear')], guess=KICK, fps=None)
claw(c, 'l', [(0, 0), (.08, 40), (.21, -20)]), claw(c, 'r', [(0, 0), (.08, 40), (.21, -20)])
c.mark('fire', .18)

c = m.clip('leap', 0.4, loop=True)
c.key(0, LEAP)
c.sway('hips', 'z', 2.5, .4).sway('hips', 'x', 2, .2).sway('bell', 'z', 5, .4, phase=.2).sway('bell', 'x', 3, .2, phase=.3)
c.scale('pupil', [(0, (1.6, 1.6, 1))])
c.rot('teeth_in', [(0, (0, 0, 0)), (.1, (0, 16, 0), 'linear'), (.2, (0, 0, 0), 'linear'), (.3, (0, -16, 0), 'linear')])
for i, b in enumerate(TONGUE):
    c.rot(b, [(0, (UNBEND[i][0] * .5 - 8, 0, 0))])
jit = lambda p, d: tuple(np.array(p, float) + d)
arms(c, l=[(0, LEAP_L), (.13, jit(LEAP_L, (1, -2.5, 1.5)), 'linear'), (.27, jit(LEAP_L, (-2, 1.5, 0)), 'linear')], r=[(0, LEAP_R), (.13, jit(LEAP_R, (-1.5, 2, 1)), 'linear'), (.27, jit(LEAP_R, (1, -1, 2)), 'linear')],
     lt=[(0, LEAP_LT)], rt=[(0, LEAP_RT)], fps=11)
for s, f, tr in (('l', FOOT_L, FOOT_LT), ('r', FOOT_R, FOOT_RT)):
    reach(c, LEG[s], [(0, f), (.2, jit(f, (SG[s] * 1.5, -2, 2)))], turn=[(0, tr)], guess=KICK, fps=9, salt=s == 'l')
claw(c, 'l', [(0, -20), (.14, 4), (.28, (-20, 10, -4))]), claw(c, 'r', [(0, (0, -18, 8)), (.14, -20), (.28, 6)])

# ult: she has never stood up straight before. Then the bell of the whole town
TALL = {'hips': dict(rot=(3, 0, 0), pos=(0, 8.5, -1)), 'spine': (8, 0, 0), 'chest': (8, 0, 0), 'neck': (2, 0, 0), 'bell': (4, 0, 0)}
TL, TR = (-29, 48, -3), (29, 50, -3)
TLT, TRT = (20, 0, -96), (20, 0, 104)
STILT = ((0, 0, 0), (0, 0, 0), (0, 0, 0))


def stand(c, k_=7.5):
    for s in 'lr':
        reach(c, LEG[s], [(0, (SG[s] * 6.4, 1, 1)), (.2, (SG[s] * 6.4, 1, 1)), (.26, (SG[s] * k_, 1, 1), 'linear')] if not c.loop else [(0, (SG[s] * k_, 1, 1))], guess=((14, 0, SG[s] * 2), (-20, 0, 0), (0, 0, 0)), fps=None)


STRIKE = {'chest': (0, 0, 7), 'neck': (0, 0, -12), 'bell': (0, 0, -40)}
c = m.clip('ult', 0.8)
c.key(0, 'rest').key(.18, {'hips': dict(rot=(-26, 0, 0), pos=(0, -9, 2)), 'spine': (-26, 0, 0), 'chest': (-26, 0, 0), 'neck': (-6, 0, 0), 'bell': (62, 0, 0)}, 'out_cubic')
c.key(.24, {'hips': dict(rot=(-24, 0, 0), pos=(0, -9.4, 2)), 'spine': (-27, 0, 0), 'chest': (-27, 0, 0), 'neck': (-6, 0, 0), 'bell': (60, 0, 0)}, 'linear')
c.key(.30, m.pose('t1', TALL).scaled(.30), 'out_quart').key(.36, m.poses['t1'].scaled(.34), 'linear').key(.42, m.poses['t1'].scaled(.75), 'out_quart').key(.48, m.poses['t1'].scaled(.78), 'linear')
c.key(.54, m.poses['t1'].scaled(1.05), 'out_quart').key(.8, TALL, 'linear')
c.rot('chest', [(.60, (8, 0, -7)), (.8, np.add(TALL['chest'], STRIKE['chest']), 'in_quad')]).rot('neck', [(.60, (2, 0, 10)), (.8, np.add(TALL['neck'], STRIKE['neck']), 'in_quad')])
c.rot('bell', [(.60, (4, 0, 34)), (.66, (4, 0, 36)), (.8, np.add(TALL['bell'], STRIKE['bell']), 'in_cubic')])
c.scale('pupil', [(0, 1), (.18, (.4, .4, 1)), (.5, (.4, .4, 1)), (.8, 1)])
for i, b in enumerate(TONGUE):
    c.rot(b, [(0, (0, 0, 0)), (.60, (0, 0, -6)), (.8, (UNBEND[i][0] * .25, 0, 16), 'in_cubic')])
stand(c)
arms(c, l=[(0, HAND['l']), (.16, (-7, 20, -13), 'linear'), (.24, (-7, 20, -13)), (.31, (-14, 38, -14), 'linear'), (.43, (-24, 40, -10), 'linear'), (.55, TL, 'linear')],
     r=[(0, HAND['r']), (.16, (7, 23, -13), 'linear'), (.24, (7, 23, -13)), (.31, (13, 34, -15), 'linear'), (.43, (23, 47, -8), 'linear'), (.55, TR, 'linear')],
     lt=[(0, (0, 0, 0)), (.16, (30, -30, 0)), (.31, (60, 0, -40), 'linear'), (.55, TLT, 'linear')], rt=[(0, (0, 0, 0)), (.16, (30, 30, 0)), (.31, (60, 0, 40), 'linear'), (.55, TRT, 'linear')], fps=14)
claw(c, 'l', [(0, 0), (.16, 50), (.43, 20), (.55, -16)]), claw(c, 'r', [(0, 0), (.16, 50), (.43, 20), (.55, -16)])
c.mark('hit', .8)

c = m.clip('ult_loop', 2.0, loop=True)
c.key(0, TALL)
swing = lambda b, z, late=0: c.rot(b, [(0, np.add(TALL[b], (0, 0, -z)), 'in_cubic'), (.10, np.add(TALL[b], (0, 0, -z * .8)), 'out_quad'), (.95 + late, np.add(TALL[b], (0, 0, z * .85)), 'in_out_sine'), (1.35 + late, np.add(TALL[b], (0, 0, z * .95)), 'linear')])
swing('bell', 40, .05), swing('neck', 12), swing('chest', -7)
c.shake('bell', (0, 4, 5), 15, 0, 1.0, decay=5).shake('eye_base', (0, 0, 8), 17, 0, .8)
c.sway('hips', 'x', 1.2, 2, phase=.2, channel='pos').sway('spine', 'z', 3, 2, phase=.3)
c.rot('teeth_in', [(0, (0, 0, 0)), (.04, (0, 0, 0)), (.08, (0, 45, 0), 'linear'), (1.3, (0, 45, 0)), (1.8, (0, 0, 0)), (1.96, (0, 0, 0))])
c.scale('pupil', [(0, (.4, .4, 1)), (1.0, 1), (1.7, 1)])
for i, b in enumerate(TONGUE):
    c.rot(b, [(0, (UNBEND[i][0] * .25, 0, 16), 'in_cubic'), (.16, (UNBEND[i][0] * .1, 0, -12), 'out_quad'), (.7, (0, 0, 6)), (1.35, (0, 0, -6)), (1.8, (0, 0, -2))])
stand(c)
arms(c, l=[(0, TL), (.5, jit(TL, (0, -3, 2))), (1.0, jit(TL, (0, 2, -3))), (1.5, jit(TL, (0, 4, 0)))], r=[(0, TR), (.5, jit(TR, (0, 3, 2))), (1.0, jit(TR, (0, -4, -3))), (1.5, jit(TR, (0, -1, 0)))],
     lt=[(0, TLT), (1.0, (30, 0, -78))], rt=[(0, TRT), (1.0, (30, 0, 84))], fps=8)
claw(c, 'l', [(0, -16), (.3, (0, 10, 24)), (.6, (-12, -12, 10)), (1.1, (8, 26, 40)), (1.6, -10)]), claw(c, 'r', [(0, -16), (.4, (24, 10, 0)), (.9, -8), (1.3, (40, 26, 8)), (1.7, -10)])
c.mark('hit', 0)

# ---------------------------------------------------------------- reactions
c = m.clip('hit', 0.35)
c.key(0, {b: (0, 0, 0) for b in ('spine', 'chest', 'neck', 'bell')})
c.key(.05, {'spine': (10, 0, 5), 'chest': (20, -16, 8), 'neck': (14, 0, 0), 'bell': (-22, 0, 34)}, 'out_quart').key(.13, {'spine': (7, 0, 4), 'chest': (14, -12, 6), 'neck': (10, 0, 0), 'bell': (-14, 0, 12)}, 'linear')
c.key(.35, 'rest', 'in_out_sine').shake('bell', (3, 0, 10), 15, .05, .35).shake('eye_base', (0, 0, 14), 18, .05, .3)
c.pos('eye', [(0, (0, 0, 0)), (.05, (0, 1.2, 0), 'linear'), (.2, (0, 0, 0))])
blink(c, .06)
arms(c, l=[(0, (-17, 20, 0)), (.05, (-22, 30, 2), 'linear'), (.17, (-21, 27, 0)), (.35, (-17, 20, 0))], r=[(0, (17, 20, 0)), (.05, (19, 37, -12), 'linear'), (.17, (20, 32, -8)), (.35, (17, 20, 0))],
     lt=[(0, (0, 0, 0)), (.05, (40, 0, -60), 'linear'), (.35, (0, 0, 0))], rt=[(0, (0, 0, 0)), (.05, (70, 0, 40), 'linear'), (.35, (0, 0, 0))], fps=14)
claw(c, 'l', [(0, 10), (.05, -18), (.2, 20), (.3, 10)]), claw(c, 'r', [(0, 10), (.05, -18), (.2, 24), (.3, 10)])

# stun: her own bell will not stop ringing. Both hands clamp it, it shakes her instead
c = m.clip('stun', 1.0, loop=True)
c.key(0, {'hips': dict(rot=(-8, 0, 0), pos=(0, -6, 1)), 'spine': (-12, 0, 0), 'chest': (-16, 0, 0), 'neck': (0, 0, 0), 'bell': (36, 0, 0)})
c.sway('hips', 'x', 2.2, 1, channel='pos').sway('hips', 'z', 1.4, 1, phase=.25, channel='pos').sway('spine', 'z', 7, 1, phase=.05).sway('chest', 'z', 5, 1, phase=.12).sway('neck', 'z', 6, 1, phase=.2)
c.sway('bell', 'z', 5, 1 / 14).sway('bell', 'y', 3, 1 / 11, phase=.3).sway('bell', 'x', 7, .5, phase=.2)
c.sway('eye', 'x', 1.1, .5, channel='pos').sway('eye', 'y', 1.1, .5, phase=.25, channel='pos')
c.scale('pupil', [(0, (.5, .5, 1)), (.25, (1.7, 1.7, 1)), (.5, (.5, .5, 1)), (.75, (1.7, 1.7, 1))])
c.chain(TONGUE, 'z', 7, .5, lag=.12)
feet(c)
for s in 'lr':
    k = SG[s]
    reach(c, ARM[s], [(0, (k * 11.5, 38, -1)), (.5, (k * 11.5, 36.5, 1))], turn=[(0, (-20, 0, k * -14))], guess=((50, 0, k * 34), (0, 0, k * -20), (20, 0, 0)), frame='bell', fps=11, salt=s == 'l')
claw(c, 'l', [(0, 24), (.4, (10, 24, 30)), (.7, 24)]), claw(c, 'r', [(0, 24), (.3, 30), (.6, (26, 10, 24))])

# death: the limbs give out one by one, the bell is too heavy for the neck. The eye goes last
c = m.clip('death', 1.9)
DROP = {'hips': dict(rot=(-20, 0, 6), pos=(0, -12, 4)), 'spine': (-18, 0, 10), 'chest': (-14, 0, 6), 'neck': (-10, 0, 8)}
FLOOR = {'hips': dict(rot=(-62, 14, 10), pos=(2, -18.6, 5)), 'spine': (-24, 0, 8), 'chest': (-4, 0, 6), 'neck': (2, 0, 10)}
c.key(0, 'rest').key(.07, {'hips': dict(rot=(8, 0, -6), pos=(0, 1.5, 1)), 'spine': (12, 0, 0), 'chest': (14, 0, -6), 'neck': (14, 0, 0)}, 'out_quart')
c.key(.26, {'hips': dict(rot=(4, 0, -14), pos=(3, -4, 2)), 'spine': (6, 0, -8), 'chest': (0, 0, -6), 'neck': (0, 0, -6)}, 'in_quad').key(.36, {'hips': dict(rot=(2, 0, -12), pos=(3, -4.4, 2)), 'spine': (4, 0, -6), 'chest': (0, 0, -4), 'neck': (0, 0, -6)}, 'linear')
c.key(.52, DROP, 'in_quad').key(.62, DROP, 'linear').key(.86, FLOOR, 'in_cubic').key(.93, FLOOR, 'out_quad', amount=.95).key(1.02, FLOOR, 'in_quad').key(1.9, FLOOR, 'linear')
B1 = bell.at(O)
c.key(0, {'bell': dict(rot=(0, 0, 0), pos=(0, 0, 0))}).key(.07, {'bell': (18, 0, -30)}, 'out_quart').key(.36, {'bell': (4, 0, -22)}).key(.52, {'bell': dict(rot=(38, 0, 20), pos=(0, 0, 0))}, 'in_quad')
place(c, 'bell', [(0, B1), (.60, (-2, 22, -7)), (.80, (-1, 10, -15), 'in_quad'), (.88, (-1.5, 12.5, -17), 'out_quad'), (.97, (-2, 9.4, -18), 'in_quad'), (1.04, (-2, 10.1, -18), 'out_quad'), (1.10, (-2, 9.4, -18), 'in_quad'), (1.9, (-2, 9.4, -18))],
      [(0, (TILT, 0, 9)), (.60, (30, 0, 24)), (.80, (96, -14, 30), 'in_quad'), (.88, (112, -16, 40)), (.97, (104, -18, 44), 'in_quad'), (1.2, (104, -18, 30)), (1.45, (104, -18, 38), 'in_out_sine'), (1.7, (104, -18, 35), 'in_out_sine'), (1.9, (104, -18, 35))], O, when=(.60, 1.9))
c.scale('pupil', [(0, 1), (.07, (.5, .5, 1)), (.97, (.6, .6, 1)), (1.3, (2.0, 2.0, 1)), (1.9, (2.0, 2.0, 1))])
c.pos('eye', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.1, (-1, .5, 0), 'linear'), (1.22, (0, 0, 0)), (1.9, (0, 0, 0))])
c.pos('lid_up', [(0, (0, 0, 0)), (1.18, (0, 0, 0)), (1.36, (0, -3, 0)), (1.44, (0, -2.0, 0)), (1.66, (0, -4.8, 0), 'in_quad'), (1.9, (0, -4.8, 0))])
c.pos('lid_lo', [(0, (0, 0, 0)), (1.3, (0, 0, 0)), (1.66, (0, 2.0, 0), 'in_quad'), (1.9, (0, 2.0, 0))])
for i, b in enumerate(TONGUE):
    lie = (-14, -20, -30, 4, 0, 0)[i]
    c.rot(b, [(0, (0, 0, 0)), (.07, (-8, 0, 6), 'out_quad'), (.52, (0, 0, 0)), (.80, (-TC[i][0] if i < 5 else 0, 0, 0)), (1.0, (lie - (TC[i][0] if i < 5 else 0), 0, 5), 'in_quad'), (1.9, (lie - (TC[i][0] if i < 5 else 0), 0, 5), 'linear')])
reach(c, LEG['l'], [(0, (-6.4, 1, 1)), (.62, (-6.4, 1, 1)), (.70, (-12, 1, 10), 'linear'), (.86, (-15, 1, 16), 'linear')], turn=[(0, (0, 0, 0)), (.62, (0, 0, 0)), (.86, (0, 50, 0), 'linear')], guess=((30, 0, -50), (-20, 0, 0), (0, 0, 0)), fps=None)
reach(c, LEG['r'], [(0, (6.4, 1, 1)), (.16, (6.4, 1, 1)), (.20, (11, 1, -4), 'linear'), (.62, (11, 1, -4)), (.70, (16, 1, 4), 'linear'), (.86, (18, 1, 14), 'linear')], turn=[(0, (0, 0, 0)), (.16, (0, 0, 0)), (.20, (0, -40, 0), 'linear'), (.86, (0, -90, 0), 'linear')],
      guess=((30, 0, 50), (-20, 0, 0), (0, 0, 0)), fps=None)
arms(c, l=[(0, HAND['l']), (.07, (-24, 34, -8), 'linear'), (.26, (-20, 24, -4)), (.44, (-18, 14.6, -8), 'linear'), (.62, (-18, 14.6, -8)), (.76, (-24, 6, -14), 'linear'), (.88, (-27, 2.6, -10), 'linear'), (1.9, (-27, 2.6, -10))],
     r=[(0, HAND['r']), (.07, (22, 42, -10), 'linear'), (.26, (24, 30, 2)), (.44, (20, 14.6, -4), 'linear'), (.62, (20, 14.6, -4)), (.76, (22, 10, -18), 'linear'), (.90, (17, 2.6, -22), 'linear'), (1.9, (17, 2.6, -22))],
     lt=[(0, (0, 0, 0)), (.07, (60, 0, -50), 'linear'), (.44, (0, 0, 0)), (.62, (0, 0, 0)), (.88, (90, 40, 0), 'linear')], rt=[(0, (0, 0, 0)), (.07, (90, 0, 40), 'linear'), (.44, (0, 0, 0)), (.62, (0, 0, 0)), (.90, (90, -10, 0), 'linear')], fps=11)
claw(c, 'l', [(0, 0), (.07, -18), (.44, 0), (.88, 14)])
claw(c, 'r', [(0, 0), (.07, -18), (.44, 0), (.90, 10), (1.52, (34, 26, 18)), (1.60, (10, 8, 6)), (1.72, (26, 20, 14))])
c.mark('hit', .80)

# ---------------------------------------------------------------- the bell that is only a bell
def hide_body(c, until=None, frm=None):
    """While she is inside, the body is folded to half size and the limbs to almost nothing."""


def under(c, times):
    """times = [(t, inside?)]: jumps between folded inside the bell and full size."""
    c.scale('hips', [(t_, .5 if q else 1, 'hold') for t_, q in times])
    for b in ('arm_l', 'arm_r', 'thigh_l', 'thigh_r'):
        c.scale(b, [(t_, .04 if q else 1, 'hold') for t_, q in times])


INSIDE = {'hips': dict(rot=(0, 0, 0), pos=(0, -19.5, -7)), 'spine': (0, 0, 0), 'chest': (0, 0, 0), 'neck': (0, 0, 0)}
B0 = bell.at(O)

# spawn: a bell falls out of the sky. It lies there. Then it stands up
c = m.clip('spawn', 1.5)
under(c, [(0, True), (.62, False)])
c.key(0, INSIDE).key(.60, INSIDE, 'linear')
c.key(.63, {'hips': dict(rot=(-24, 0, 0), pos=(0, -12, 3)), 'spine': (-18, 0, 0), 'chest': (-14, 0, 0), 'neck': (4, 0, 0)}, 'linear').key(.76, {'hips': dict(rot=(-22, 0, 0), pos=(0, -11.5, 3)), 'spine': (-16, 0, 0), 'chest': (-12, 0, 0), 'neck': (4, 0, 0)}, 'linear')
c.key(.82, {'hips': dict(rot=(-10, 0, 6), pos=(1, -4, 1)), 'spine': (-8, 0, 0), 'chest': (-6, 0, 0), 'neck': (0, 0, 0)}, 'out_quart').key(.94, {'hips': dict(rot=(-10, 0, 6), pos=(1, -3.7, 1)), 'spine': (-8, 0, 0), 'chest': (-6, 0, 0), 'neck': (0, 0, 0)}, 'linear')
c.key(1.02, {'hips': dict(rot=(4, 0, 0), pos=(0, 2.5, 0)), 'spine': (6, 0, 0), 'chest': (8, 0, 0), 'neck': (6, 0, 0)}, 'out_quart').key(1.16, {'hips': dict(rot=(4, 0, 0), pos=(0, 2.3, 0)), 'spine': (6, 0, 0), 'chest': (8, 0, 0), 'neck': (6, 0, 0)}, 'linear').key(1.5, 'rest', 'in_out_cubic')
c.rot('bell', [(.63, (52, 0, 10)), (.76, (50, 0, 13), 'linear'), (.82, (26, 0, -28), 'out_quart'), (.94, (24, 0, -26), 'linear'), (1.02, (24, 0, 30), 'out_quart'), (1.16, (24, 0, 27), 'linear'), (1.5, (0, 0, 0), 'in_out_cubic')])
c.pos('bell', [(.63, (0, 0, 0)), (1.5, (0, 0, 0))])
place(c, 'bell', [(0, (0, 62, 0)), (.16, (0, 0, 0), 'in_quad'), (.23, (0, 3.6, 0), 'out_quad'), (.30, (0, 0, 0), 'in_quad'), (.34, (0, .8, 0), 'out_quad'), (.38, (0, 0, 0), 'in_quad'), (.52, (0, 0, 0)), (.61, (0, 5, -1), 'in_quad')],
      [(0, (-14, 40, 10)), (.16, (0, 14, 0), 'in_quad'), (.23, (7, 8, -9)), (.30, (0, 4, 0), 'in_quad'), (.36, (-3, 2, 4)), (.42, (0, 0, -2)), (.52, (0, 0, 0)), (.61, (16, 0, 5), 'in_quad')], O, when=(0, .615))
pull(c, [(0, 1), (.80, 1), (1.02, 0, 'out_quad'), (1.5, 0)])
for b in TONGUE:
    c.rot(b, [(1.02, (0, 0, 0), 'out_quad'), (1.5, (0, 0, 0))])
c.scale('pupil', [(0, .5), (1.02, .5), (1.1, (1.5, 1.5, 1)), (1.5, 1)])
c.pos('lid_up', [(0, (0, -4.6, 0)), (.90, (0, -4.6, 0)), (.96, (0, 0, 0), 'out_quad'), (1.5, (0, 0, 0))]).pos('lid_lo', [(0, (0, 2, 0)), (.90, (0, 2, 0)), (.96, (0, 0, 0), 'out_quad'), (1.5, (0, 0, 0))])
for s in 'lr':
    k = SG[s]
    reach(c, LEG[s], [(0, (k * 4, 1, 1)), (.62, (k * 4, 1, 1)), (.625, (k * 13, 1, 3), 'linear'), (.80, (k * 13, 1, 3)), (.815, (k * 9, 1, 2), 'linear'), (1.0, (k * 9, 1, 2)), (1.015, (k * 6.4, 1, 1), 'linear')], guess=((60, 0, k * 40), (-30, 0, 0), (0, 0, 0)), fps=None)
arms(c, l=[(0, (-6, 8, 0)), (.60, (-17, 14.6, -12), 'linear'), (.78, (-19, 14.6, -9), 'linear'), (.96, (-26, 40, -8), 'linear'), (1.14, (-25, 38, -6)), (1.4, HAND['l'])], r=[(0, (6, 8, 0)), (.62, (16, 14.6, -14), 'linear'), (.84, (22, 30, -14), 'linear'), (1.0, (25, 44, -6), 'linear'), (1.14, (25, 42, -5)), (1.4, HAND['r'])],
     lt=[(0, (0, 0, 0)), (.78, (0, 0, 0)), (.96, (40, 0, -70), 'linear'), (1.14, (40, 0, -70)), (1.4, (0, 0, 0))], rt=[(0, (0, 0, 0)), (.64, (0, 0, 0)), (.84, (50, 0, 40), 'linear'), (1.0, (40, 0, 80), 'linear'), (1.14, (40, 0, 80)), (1.4, (0, 0, 0))], fps=12)
claw(c, 'l', [(0, 0), (.78, 20), (.96, -18), (1.3, 0)]), claw(c, 'r', [(0, 0), (.84, 30), (1.0, -18), (1.3, 0)])
c.mark('hit', .16).mark('step', .30)

# select: just an old bell on the floor, nothing to see. It is looking at you. It has noticed that you noticed
c = m.clip('select', 7.6, loop=True)
under(c, [(0, True), (3.34, False), (6.88, True)])
T1 = {'hips': dict(rot=(-34, 0, 0), pos=(0, -14, 5)), 'spine': (-22, 0, 0), 'chest': (-16, 0, 0), 'neck': (6, 0, 0)}
T2 = {'hips': dict(rot=(-20, 0, 8), pos=(1, -8, 2)), 'spine': (-14, 0, 4), 'chest': (-10, 0, 0), 'neck': (0, 0, 0)}
T3 = {'hips': dict(rot=(-6, 0, -4), pos=(0, 0, 0)), 'spine': (-4, 0, 0), 'chest': (0, 0, 0), 'neck': (4, 0, 0)}
T4 = {'hips': dict(rot=(4, 0, 0), pos=(0, 4.5, 0)), 'spine': (4, 0, 0), 'chest': (6, 0, 0), 'neck': (4, 0, 0)}
T5 = {'hips': dict(rot=(-30, 0, 0), pos=(0, -4, -2)), 'spine': (-26, 0, 0), 'chest': (-20, 0, 0), 'neck': (-8, 0, 0)}
T6 = {'hips': dict(rot=(-14, 0, 0), pos=(0, -1, 0)), 'spine': (-10, 0, -4), 'chest': (-8, 8, 0), 'neck': (0, 0, 0)}
c.key(0, INSIDE).key(3.32, INSIDE, 'linear')
for t0, t1, q in ((3.36, 3.72, T1), (3.78, 3.92, T2), (3.98, 4.12, T3), (4.18, 4.92, T4), (4.99, 5.60, T5), (5.70, 6.50, T6), (6.56, 6.66, T2), (6.70, 6.84, T1)):
    c.key(t0, q, 'linear' if t0 == 3.36 else 'out_quart').key(t1, m.pose('tmp', q).scaled(.97), 'linear')
c.key(6.89, INSIDE, 'linear')
c.pos('bell', [(3.35, (0, 0, 0)), (6.84, (0, 0, 0))])
c.rot('bell', [(3.36, (54, 0, 0)), (3.72, (62, 0, 4), 'linear'), (3.78, (48, 0, -30), 'out_quart'), (3.92, (46, 0, -28), 'linear'), (3.98, (4, 0, 14), 'out_quart'), (4.12, (4, 0, 14), 'linear'), (4.18, (10, 0, -36), 'out_quart'),
               (4.92, (8, 0, -31), 'linear'), (4.99, (104, 0, 4), 'out_quart'), (5.60, (98, 0, 8), 'linear'), (5.70, (30, 0, 22), 'out_quart'), (6.50, (30, 0, 25), 'linear'), (6.56, (40, 0, -14), 'out_quart'), (6.66, (36, 0, -14), 'linear'),
               (6.70, (50, 0, 6), 'out_quart'), (6.84, (40, 0, 4), 'linear')])
G, GT = (0, 0, -1), (0, 24, 0)
bellpath = [(0, G), (.95, G), (1.02, (0, 1.0, -1), 'out_quad'), (1.08, G, 'in_quad'), (1.34, G), (1.43, (0, 2.6, -1), 'out_quad'), (1.52, G, 'in_quad'), (1.57, (0, .7, -1), 'out_quad'), (1.61, G, 'in_quad'), (1.95, G),
            (2.15, (0, 2.8, -.6), 'in_out_sine'), (2.80, (0, 3.0, -.6)), (2.86, G, 'in_quad'), (3.06, G), (3.28, (0, 4.4, -.4), 'in_out_sine'), (3.35, (0, 5, 0))]
bellturn = [(0, GT), (.95, GT), (1.02, (0, 24, 3), 'out_quad'), (1.08, GT, 'in_quad'), (1.34, GT), (1.43, (-3, 21, -6), 'out_quad'), (1.52, (0, 19, 0), 'in_quad'), (1.57, (0, 18, 2)), (1.66, (0, 18, 0)), (1.95, (0, 18, 0)),
            (2.15, (17, 10, 0), 'in_out_sine'), (2.80, (18, 8, 0)), (2.86, (0, 6, 0), 'in_quad'), (3.06, (0, 6, 0)), (3.28, (25, 0, 0), 'in_out_sine'), (3.35, (28, 0, 0))]
place(c, 'bell', bellpath, bellturn, O, when=(0, 3.345))
place(c, 'bell', [(6.86, (0, 5, -1)), (6.94, G, 'in_quad'), (7.6, G)], [(6.86, (10, 12, 6)), (6.94, (0, 24, 0), 'in_quad'), (7.0, (4, 24, -5), 'out_quad'), (7.08, (-2, 24, 3)), (7.16, (0, 24, -1)), (7.24, (0, 24, 0)), (7.36, (0, 24, 0)), (7.42, (3, 24, 0), 'out_quad'), (7.48, (0, 24, 0), 'in_quad'), (7.6, (0, 24, 0))], O, when=(6.86, 7.6))
c.pos('eye', [(0, (0, 0, 0)), (2.18, (0, 0, 0)), (2.21, (1.8, 0, 0), 'linear'), (2.40, (1.8, 0, 0)), (2.43, (-1.8, 0, 0), 'linear'), (2.62, (-1.8, 0, 0)), (2.65, (0, -.6, 0), 'linear'), (3.3, (0, -.6, 0)), (3.4, (0, 0, 0)), (6.3, (0, 0, 0)), (6.33, (1.4, 0, 0), 'linear'), (6.5, (1.4, 0, 0)), (6.6, (0, 0, 0))])
c.scale('pupil', [(0, 1), (2.64, 1), (2.67, (.4, .4, 1), 'linear'), (3.2, (.4, .4, 1)), (4.2, 1), (4.95, 1), (5.0, (1.8, 1.8, 1), 'linear'), (5.6, (1.6, 1.6, 1)), (5.75, 1), (7.6, 1)])
c.pos('lid_up', [(0, (0, -4.6, 0)), (2.0, (0, -4.6, 0)), (2.14, (0, 0, 0)), (4.42, (0, 0, 0)), (4.47, (0, -4.6, 0), 'out_quad'), (4.62, (0, -4.6, 0)), (4.76, (0, 0, 0)), (6.86, (0, 0, 0)), (6.95, (0, -4.6, 0)), (7.6, (0, -4.6, 0))])
c.pos('lid_lo', [(0, (0, 2, 0)), (2.0, (0, 2, 0)), (2.14, (0, 0, 0)), (4.42, (0, 0, 0)), (4.47, (0, 2, 0), 'out_quad'), (4.62, (0, 2, 0)), (4.76, (0, 0, 0)), (6.86, (0, 0, 0)), (6.95, (0, 2, 0)), (7.6, (0, 2, 0))])
c.rot('teeth_in', [(0, (0, 0, 0)), (4.99, (0, 0, 0)), (5.12, (0, 45, 0)), (5.18, (0, 45, 0)), (5.30, (0, 90, 0)), (5.36, (0, 90, 0)), (5.48, (0, 45, 0)), (6.6, (0, 0, 0))])
c.shake('bell', (2, 2, 3), 16, 4.99, 5.6, decay=2)
pull(c, [(0, 1), (3.90, 1, 'linear'), (4.02, 0, 'out_quad'), (5.62, 0), (5.72, 1, 'in_quad'), (6.62, 1), (6.70, .0, 'out_quad'), (7.36, 0, 'linear'), (7.45, 1, 'in_quad')])
OUT = [(102, -36, 0), (28, 0, 0), (48, 0, 4), (14, 0, 0), (12, 0, 0), (4, 0, 0)]        # (their springs sag about 15 degrees each) along the floor and out through the bite in the lip
for i, b in enumerate(TONGUE):
    c.rot(b, [(4.02, (0, 0, 0), 'out_quad'), (4.92, (0, 0, 0)), (4.99, (UNBEND[i][0] - 4, 0, 0), 'out_quad'), (5.62, (UNBEND[i][0] - 4, 0, 0)), (6.70, (0, 0, 0), 'out_quad'), (6.80, (0, 0, 0)), (6.91, OUT[i], 'in_quad'), (7.45, OUT[i])])
c.scale('tongue1', [(0, 1), (6.80, 1, 'linear'), (6.91, (1, 1.75, 1), 'linear'), (7.36, (1, 1.75, 1), 'linear'), (7.45, 1, 'in_quad')])
c.scale('tongue6', [(6.80, 1, 'linear'), (6.91, (1, 1 / 1.75, 1), 'linear'), (7.36, (1, 1 / 1.75, 1), 'linear')])
for s, d in (('l', 0), ('r', .1)):
    k = SG[s]
    reach(c, LEG[s], [(0, (k * 4, 1, 1)), (3.34, (k * 4, 1, 1)), (3.345, (k * 12, 1, 4), 'linear'), (3.76, (k * 12, 1, 4)), (3.775, (k * 10, 1, 2), 'linear'), (3.96, (k * 10, 1, 2)), (3.975, (k * 7, 1, 1), 'linear'), (6.55, (k * 7, 1, 1)), (6.565, (k * 11, 1, 3), 'linear'),
                      (6.87, (k * 11, 1, 3)), (6.885, (k * 4, 1, 1), 'linear')], guess=((60, 0, k * 40), (-30, 0, 0), (0, 0, 0)), fps=None)
arms(c, l=[(0, (-6, 6, 0)), (3.2, (-6, 6, 0)), (3.40, (-15, 13, -15), 'linear'), (3.74, (-15, 14.6, -14)), (3.9, (-20, 14.6, -9), 'linear'), (4.1, (-21, 20, -4), 'linear'), (4.3, (-19, 23, -3)), (4.90, (-19, 22, -3)), (5.02, (-21, 27, -26), 'linear'), (5.6, (-21, 25, -26)), (5.74, (-20, 18, 4), 'linear'),
           (6.50, (-20, 18, 4)), (6.62, (-18, 14.6, -8), 'linear'), (6.82, (-15, 13, -13)), (6.92, (-6, 6, 0), 'linear')],
     r=[(0, (6, 6, 0)), (3.2, (6, 6, 0)), (3.34, (12, 12, -17), 'linear'), (3.74, (13, 14.6, -16)), (3.88, (17, 20, -14), 'linear'), (4.06, (17, 32, -10), 'linear'), (4.3, (16, 36, -8)), (4.90, (16, 37, -8)), (5.02, (20, 32, -27), 'linear'), (5.6, (19, 30, -27)), (5.72, (9, 32, -22), 'linear'), (5.84, (4, 21, -23), 'linear'),
        (6.50, (4, 21, -23)), (6.60, (16, 18, -14), 'linear'), (6.82, (13, 13, -15)), (6.92, (6, 6, 0), 'linear')],
     lt=[(0, (0, 0, 0)), (4.90, (0, 0, 0)), (5.02, (96, -30, 0), 'linear'), (5.6, (96, -30, 0)), (5.74, (-10, 0, -20), 'linear'), (6.50, (-10, 0, -20)), (6.62, (0, 0, 0), 'linear')],
     rt=[(0, (0, 0, 0)), (3.88, (30, 0, 0)), (4.06, (20, 14, -4), 'linear'), (4.90, (20, 14, -4)), (5.02, (96, 30, 0), 'linear'), (5.6, (96, 30, 0)), (5.72, (120, 14, 4), 'linear'), (5.84, (170, 14, 4), 'linear'), (6.50, (170, 14, 4)), (6.60, (20, 0, 0), 'linear'), (6.9, (0, 0, 0))], fps=9)
claw(c, 'l', [(0, 0), (3.40, 30), (3.56, (30, 0, 30)), (3.64, (0, 0, 0)), (4.3, 10), (5.02, -14), (5.3, (0, -14, 12)), (5.45, -14), (5.74, 10)])
claw(c, 'r', [(0, 0), (3.34, 34), (3.46, (34, 34, 0)), (3.52, (34, 0, 0)), (3.58, 0), (4.06, (-8, 10, 24)), (4.3, (-8, 26, 24)), (4.4, (-8, 10, 24)), (5.02, -14), (5.2, (12, -14, 0)), (5.4, -14), (5.74, (-6, 88, 92)), (6.55, 10)])

# victory: a gentleman of the old school. She takes her head off to you
c = m.clip('victory', 4.8, loop=True)
V0 = {'hips': dict(rot=(0, 0, 0), pos=(0, 2, 0)), 'spine': (2, 0, 0), 'chest': (4, 0, 0), 'neck': (0, 0, 0)}
VUP = {'hips': dict(rot=(4, 0, 0), pos=(0, 6, 0)), 'spine': (4, 0, 0), 'chest': (8, -8, 0), 'neck': (0, 0, 0)}
VBOW = {'hips': dict(rot=(-34, 0, 0), pos=(0, 1, 3)), 'spine': (-30, 0, 0), 'chest': (-34, 0, 0), 'neck': (-10, 0, 0)}
c.key(0, V0).key(.7, V0).key(1.0, VUP, 'out_cubic').key(1.35, VUP).key(1.75, VBOW, 'in_out_cubic').key(2.55, VBOW, 'linear', amount=1.03).key(2.95, VUP, 'in_out_cubic').key(3.25, V0, 'in_out_cubic')
c.key(3.40, {'hips': dict(rot=(0, 0, 0), pos=(0, .4, 0)), 'spine': (-4, 0, 0), 'chest': (-6, 0, 0), 'neck': (-8, 0, 0)}, 'in_quad').key(3.6, V0, 'out_quad')
BV = [(0, (1, 36, -6.5)), (.7, (1, 36, -6.5)), (.82, (1, 35, -6.5)), (1.02, (6, 52, -6), 'out_cubic'), (1.35, (20, 46, -8), 'in_out_sine'), (1.75, (27, 28, -14), 'in_out_cubic'), (2.55, (28, 27, -14)), (2.95, (10, 53, -6), 'in_out_cubic'), (3.22, (1, 46, -6)), (3.38, (1, 34.6, -6.5), 'in_quad'), (3.6, (1, 36, -6.5)), (4.8, (1, 36, -6.5))]
BVT = [(0, (TILT, 0, 9)), (.7, (TILT, 0, 9)), (.82, (TILT, 0, 4)), (1.02, (TILT - 10, 0, 12)), (1.35, (30, 0, -20)), (1.75, (88, 30, -24)), (2.05, (92, 34, -16)), (2.3, (88, 34, -28)), (2.55, (88, 32, -24)), (2.95, (TILT, 0, -10)), (3.38, (TILT, 0, 40), 'in_quad'), (3.75, (TILT, 0, 34)), (3.80, (TILT, 0, 20), 'out_quad'),
       (4.0, (TILT, 0, 20)), (4.05, (TILT, 0, 9), 'out_quad'), (4.8, (TILT, 0, 9))]
place(c, 'bell', BV, BVT, O)
c.pos('eye', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.35, (-1.2, .8, 0)), (1.75, (0, 0, 0)), (1.95, (0, 0, 0)), (2.0, (1.2, .8, 0), 'linear'), (2.4, (1.2, .8, 0)), (2.45, (0, 0, 0), 'linear'), (3.4, (0, 0, 0)), (3.5, (0, -1, 0)), (3.7, (0, 0, 0))])
blink(c, .3, 2.6, 4.1)
c.chain(TONGUE, 'z', 3, 1.6, lag=.08)
for s in 'lr':
    k = SG[s]
    reach(c, LEG[s], [(0, (k * 6.4, 1, 1)), (1.45, (k * 6.4, 1, 1)), (1.55, (k * 6.4, 1, 1) if s == 'r' else (-7, 1, 10), 'linear'), (2.75, (k * 6.4, 1, 1) if s == 'r' else (-7, 1, 10)), (2.85, (k * 6.4, 1, 1), 'linear')], guess=((14, 0, k * 6), (-20, 0, 0), (0, 0, 0)), fps=None)
reach(c, ARM['l'], [(0, HAND['l']), (1.0, (-18, 20, -2)), (1.4, (-24, 36, -14)), (1.8, (-20, 26, 14)), (2.55, (-20, 27, 15)), (2.95, (-20, 24, 0)), (3.5, (-17, 34, -10)), (3.72, (-14, 42, -10), 'linear'), (3.80, (-11, 41, -9), 'linear'), (3.92, (-15, 42, -10), 'linear'), (4.02, (-11, 40, -9), 'linear'), (4.25, HAND['l'])],
      turn=[(0, (0, 0, 0)), (1.0, (0, 0, -10)), (1.4, (80, 0, -30)), (1.8, (-60, 0, -10)), (2.55, (-60, 0, -10)), (2.95, (0, 0, -20)), (3.5, (60, 0, 60)), (4.02, (60, 0, 70)), (4.25, (0, 0, 0))], guess=SH['l'], fps=12)
claw(c, 'l', [(0, 0), (1.0, 10), (1.4, -10), (1.8, -16), (2.95, 0), (3.5, 60), (4.2, 0)])
reach(c, ARM['r'], [(0, HAND['r']), (.30, (19, 30, -3)), (4.1, (19, 30, -3)), (4.4, HAND['r'])], turn=[(0, (0, 0, 0)), (.3, (30, 0, 60)), (4.1, (30, 0, 60)), (4.4, (0, 0, 0))], guess=SH['r'], fps=12, salt=2)
reach(c, ARM['r'], [(0, (6, 53, -1))], turn=[(0, (0, 0, -8))], guess=((60, 0, 60), (0, 0, 0), (0, 0, 0)), frame='bell', fps=None, when=(.52, 3.62))
claw(c, 'r', [(0, 0), (.3, -10), (.52, 34), (3.62, 0)])

# emote: knock knock. She was not expecting an answer
c = m.clip('emote', 3.2)
E1 = {'spine': (-4, 0, -4), 'chest': (-6, 10, -6), 'neck': (0, 0, -6)}
c.key(0, 'rest').key(.25, E1, 'out_cubic').key(1.05, E1, 'linear')
c.key(1.35, {'spine': (0, 0, 6), 'chest': (0, 0, 8), 'neck': (0, 0, 14)}, 'in_out_cubic').key(1.62, {'spine': (0, 0, 6), 'chest': (0, 0, 8), 'neck': (0, 0, 15)}, 'linear')
c.key(1.70, {'spine': (10, 0, 0), 'chest': (16, 0, 0), 'neck': (10, 0, 0)}, 'out_quart').key(2.0, {'spine': (9, 0, 0), 'chest': (14, 0, 0), 'neck': (8, 0, 0)}, 'linear')
c.key(2.12, {'spine': (-12, 0, 0), 'chest': (-22, 0, 0), 'neck': (-10, 0, 0)}, 'out_quart').key(2.75, {'spine': (-12, 0, 0), 'chest': (-21, 0, 0), 'neck': (-10, 0, 0)}, 'linear').key(3.2, 'rest', 'in_out_cubic')
c.rot('bell', [(0, (0, 0, 0)), (.25, (0, 0, -8)), (.40, (0, 0, -8)), (.44, (0, 0, -16), 'out_quad'), (.56, (0, 0, -8)), (.66, (0, 0, -8)), (.70, (0, 0, -18), 'out_quad'), (.85, (0, 0, -8)), (1.05, (0, 0, -8)), (1.35, (0, 0, 14), 'in_out_cubic'), (1.60, (0, 0, 15), 'linear'),
               (1.66, (14, 0, 28), 'out_quart'), (1.76, (6, 0, 4)), (1.86, (20, 0, -22), 'out_quart'), (2.0, (10, 0, -6)), (2.12, (12, 0, 0), 'out_quart'), (2.75, (14, 0, 0), 'linear'), (3.2, (0, 0, 0), 'in_out_cubic')])
c.shake('bell', (0, 2, 4), 18, .44, .66).shake('bell', (0, 2, 5), 18, .70, 1.0).shake('bell', (3, 3, 5), 13, 2.14, 2.7, decay=3)
c.pos('eye', [(0, (0, 0, 0)), (.3, (1.2, .4, 0)), (1.05, (1.2, .4, 0)), (1.1, (-1.2, .6, 0), 'linear'), (1.60, (-1.2, .6, 0)), (1.64, (0, 0, 0), 'linear'), (2.2, (0, 0, 0)), (2.3, (-1.2, -.6, 0), 'linear'), (2.45, (1.2, -.6, 0), 'linear'), (2.6, (0, 0, 0)), (3.2, (0, 0, 0))])
c.scale('pupil', [(0, 1), (1.60, 1), (1.64, (.35, .35, 1), 'linear'), (2.7, (.35, .35, 1)), (3.2, 1)])
blink(c, 1.2)
KN = (15.5, 40, -9)
reach(c, ARM['r'], [(0, HAND['r']), (.16, (18, 34, -8), 'linear'), (.27, (17.5, 39, -11), 'linear'), (.34, (20, 40, -12), 'linear'), (.41, (15.2, 38, -10), 'linear'), (.55, (20, 40, -12), 'linear'), (.67, (15.2, 38, -10), 'linear'), (.80, (19, 38, -11)), (1.10, (17, 30, -6)), (1.55, (17, 30, -6)),
                    (1.72, (26, 40, 2), 'linear'), (2.0, (25, 39, 0)), (2.7, (13, 34, -8)), (3.2, HAND['r'])],
      turn=[(0, (0, 0, 0)), (.27, (60, 0, -60), 'linear'), (.80, (60, 0, -60)), (1.10, (10, 0, 0)), (1.55, (10, 0, 0)), (1.72, (40, 0, 80), 'linear'), (2.0, (40, 0, 80)), (3.2, (0, 0, 0))], guess=SH['r'], fps=14)
reach(c, ARM['l'], [(0, HAND['l']), (1.0, HAND['l']), (1.35, (-15, 36, -8)), (1.55, (-15, 36, -8)), (1.72, (-27, 34, 0), 'linear'), (2.0, (-26, 34, 0)), (2.7, (-13, 34, -8)), (3.2, HAND['l'])],
      turn=[(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.35, (30, 0, 90)), (1.55, (30, 0, 90)), (1.72, (40, 0, -80), 'linear'), (2.0, (40, 0, -80)), (3.2, (0, 0, 0))], guess=SH['l'], fps=12)
for s in 'lr':                                                  # and now both hands hold the mouth shut
    k = SG[s]
    reach(c, ARM[s], [(0, (k * 7.5, 28, -9))], turn=[(0, (0, 0, k * -40))], guess=((60, 0, k * 10), (0, 0, k * -20), (20, 0, 0)), frame='bell', fps=14, when=(2.10, 2.74))
claw(c, 'r', [(0, 0), (.16, 70), (.9, 10), (1.72, -18), (2.1, 34), (2.8, 0)]), claw(c, 'l', [(0, 0), (1.2, -10), (1.72, -18), (2.1, 34), (2.8, 0)])
pull(c, [(0, 0), (1.62, 0), (1.70, 1, 'out_quad'), (2.75, 1), (3.0, 0), (3.2, 0)])
for b in TONGUE:
    c.rot(b, [(0, (0, 0, 0)), (1.62, (0, 0, 0)), (3.0, (0, 0, 0)), (3.2, (0, 0, 0))])
c.mark('hit', .44).mark('hit', .70).mark('step', 1.66).mark('step', 1.86)

m.look('neck', .3, .2)
m.look('bell', .4, .5)
m.aim('neck')
m.save()
