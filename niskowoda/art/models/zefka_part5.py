# ================================================================ staging: where the middle of the sail is, not where the bridle is
def place(at, pitch=-20, yaw=0, roll=0):
    """Kite with the middle of the sail at `at`. pitch 0 upright, -90 lies face down with the crown forward, +90 face up."""
    p = np.array(at, float) - (0, 24, 0) - rot3((pitch, yaw, roll)) @ np.array([0, 18, 4.])
    return body_((pitch + 20, yaw, roll), tuple(p))


def stance(dy=0, dz=0, out=0):
    """Legs for a body that is dy higher (lower) and dz further back while the feet stay where they are."""
    v1, v2 = np.array([-2.5, -1.2]), np.array([-2.3, 1.1])                # thigh and shin in (y, z)

    def r2(v, a):
        a = np.radians(a)
        return np.array([v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a)])
    a = np.array([8., -12.])
    want = v1 + v2 - (dy, dz)
    if np.linalg.norm(want) > 5.2:
        want *= 5.2 / np.linalg.norm(want)
    f = lambda a: r2(v1, a[0]) + r2(v2, a[0] + a[1]) - want
    for _ in range(60):
        J = np.stack([(f(a + d) - f(a - d)) / 1e-3 for d in np.eye(2) * 5e-4], 1)
        a = a - np.clip(np.linalg.solve(J + np.eye(2) * 1e-5, f(a)), -12, 12)
    return legs(tuple(a), tuple(a), (-a.sum(), -a.sum()), out)


def low(dy, **kw):
    return {'g_hip': dict(pos=(0, dy, 0)), **stance(dy, **kw)}


def gb(rot=(0, 0, 0), s=1.0, w=None):
    """Body of the stone: s > 1 stretched, < 1 squashed (volume kept)."""
    w = s ** -.5 if w is None else w
    return {'g_body': dict(rot=rot, scale=(w, s, w))}


def curl(k, side=('l', 'r')):
    """Tails rolled up like a pastry: k degrees per link."""
    return {b: (k, 0, 0) for s in side for b in TAIL[s][1:]}


def arms(l, r, lp=None, rp=None, ref=None):
    return {**reach('l', l, lp, None, ref), **reach('r', r, rp, None, ref)}


CROSS = arms((1.4, 4.7, -7.9), (-1.2, 3.5, -7.7), (-1, .1, .5), (1, .1, .5))
SPREAD = arms((-15.5, 11.8, .4), (15.5, 11.8, .4), (0, -1, .3), (0, -1, .3))
FLAPUP = arms((-12.5, 17.5, .2), (12.5, 17.5, .2), (-.3, -1, .3), (.3, -1, .3))
FLAPDN = arms((-13.0, 4.6, -.8), (13.0, 4.6, -.8), (-.6, 1, .3), (.6, 1, .3))
DROOP = arms((-8.4, 2.6, -2.6), (8.4, 2.6, -2.6), (-1, 0, .5), (1, 0, .5))
AKIMBO = arms((-7.6, 5.2, -3.4), (7.6, 5.2, -3.4), (-1, .3, .6), (1, .3, .6))
GKEEP = {**gface(), **hold(), **gb(), **ball_(), **legs(), 'g_hip': dict(pos=(0, 0, 0))}
KKEEP = {**K0, **bend(), **lids(0), 'k_sail': dict(rot=(0, 0, 0), pos=(0, 0, 0), scale=(1, 1, 1))}
WIDE = {**eyes(0, 0, 1.22, .5, 16, 2.0), **mouth(1.1, 2.3)}

STRAIGHT = (6, 3, 2, 2)
DRAPE = {TAIL[s][i]: (a, 0, 0) for s in 'lr' for i, a in enumerate((34, 26, 16, 10, 2, -8, -14, -10, -6, -4))}     # hangs down behind a flat kite and lies on the ground
TAIL0 = {b: (0, 0, 0) for s in 'lr' for b in TAIL[s]}
SEALED = wings(153, 36, 146, 30)                                        # both wings flat over the eyes, right one on top

# ================================================================ hit, stun
c = m.clip('hit', .34)
keys(c, (0, 'smooth', KKEEP, gface(), hold(), gb()),
     (.06, 'out_quart', sail((18, 10, -9), (1, -1, 5), (.94, .97, 1)), wings(74, 40, 52, 34), eyes(0, 0, 1, 1, -14, -.8), mouth(1.5, 1.4), lids(1), bend(-30, -30, -20), gface(brow=(12, 0, 7), lift=-.7, shut=1, jaw=10), hold((0, -2.4, 1.5), (0, 0, 8)), gb((8, 8, -5), .86)),
     (.20, 'in_out_quad', sail((-6, -4, 4), (0, .6, -1), (1.03, 1.02, 1)), wings(-18, -20, -14, -16), eyes(-.4, 0, 1.1, .7, 14, 1), mouth(.9, 1.7), lids(0), bend(12, 14, 8), gface(brow=(7, 0, -5), lift=-.3, shut=.4, x=.6, jaw=5), hold((0, .4, -.4)), gb((-3, -3, 2), 1.05)),
     (.34, 'in_out_sine', KKEEP, gface(), hold(), gb()))
c.shake('k_sail', (0, 0, 6), freq=16, start=.04, end=.32, decay=3)

c = m.clip('stun', 1.6, loop=True)                                      # stars for him, a whirlpool for her
c.key(0, {**body_((10, 0, 0), (0, -5, 3)), **wings(38, 60, 24, 72), **bend(-26, -24, -12), **eyes(0, 0, 1, .8, 10, -.4), **mouth(1.4, .8), **lids(.25, .55), **sail((-6, 0, 0)),
          **gface(brow=(-3, 0, 9), lift=.5, jaw=4), **hold((0, -2.6, 0), (0, 0, 9)), **low(-.7)})
for b, p in (('k_body', 0), ('g_body', .12)):
    k = 13 if b == 'k_body' else 9
    c.sway(b, 'z', k, 1.6, phase=p).sway(b, 'x', k * .7, 1.6, phase=p + .25)
c.sway('k_body', 'x', 3, 1.6, phase=.0, channel='pos').sway('k_sail', 'y', 14, 1.6, phase=.3).sway('k_comb', 'x', 12, .8, phase=.3)
for b, d in (('k_pupil_l', 1), ('k_pupil_r', -1), ('g_pupil_l', 1), ('g_pupil_r', -1)):
    k = 1.15 if b[0] == 'k' else .75
    c.sway(b, 'x', k * d, .8, channel='pos').sway(b, 'y', k * 1.2, .8, phase=.25, channel='pos')
c.sway('g_jaw', 'x', 4, .8).sway('g_brow', 'z', 5, 1.6, phase=.4).sway('k_mouth', 'x', .16, .4, channel='scale').sway('k_mouth', 'y', .2, .4, phase=.5, channel='scale')
c.sway('wing_l', 'y', 9, .8).sway('wing_r', 'y', 9, .8, phase=.4)
for s, p in (('l', 0), ('r', .3)):
    c.chain(TAIL[s], 'z', 5, 1.6, phase=p, lag=.07)
plant(c)

# ================================================================ ult: the line snaps. horror. wait. joy
c = m.clip('ult', 1.6)
c.mark('snap', .30).mark('joy', .98)
STRAIN = {**body_((14, 0, 0), (0, 7, 3)), **wings(-34, -30), **bend(16, 24, 10), **eyes(0, -.9, 1.05, .7, 14, 1.2), **mouth(1.2, 1.1)}
PULL = {**hold((0, 1.7, 1.6)), **gb((9, 0, 0), 1.12), **gface(brow=(10, 0, 0), lift=-.7, shut=.5, jaw=10), 'g_hip': dict(pos=(0, .7, 0))}
OOPS = {**arms((-10.5, 19.0, .5), (10.5, 19.0, .5), (-1, -.2, .3), (1, -.2, .3)), **gface(brow=(-10, 0, 0), lift=1.4, y=.9, pupil=.7, jaw=20), **ball_((20, 0, 0), (0, -2.9, 2.5)), **gb((0, 0, 0), .9), **legs((74, -10), (66, -4), (12, 20), 12)}
keys(c, (0, 'smooth', KKEEP, GKEEP), (.18, 'out_cubic', STRAIN, PULL, stance(.7)), (.29, 'linear', STRAIN, body_((17, 0, 0), (0, 8, 4)), PULL, stance(.7)),
     (.36, 'out_quart', body_((-4, 0, 0), (0, 17, 0)), sail((0, 0, 0), (0, 0, 0), (.92, 1.13, 1)), wings(-12, 40, -8, 46), bend(-16, -30, -10), WIDE, lids(0), arms((-10.5, 19.0, .5), (10.5, 19.0, .5), (-1, -.2, .3), (1, -.2, .3)), gface(brow=(-10, 0, 0), lift=1.4, y=.9, pupil=.7, jaw=20), gb((-6, 0, 0), 1.16), legs((-24, -10), (30, -20), (-10, 10), 10), ball_((14, 0, 0), (0, 1.5, 1.5))),
     (.46, 'in_quad', OOPS, sail((0, 0, 0), (0, 0, 0), (1, 1, 1)), body_((-2, 0, 3), (0, 16, 0))), (.53, 'out_back', ball_((14, 0, 0), (0, -2.4, 2.5)), gb((0, 0, 0), 1.0), body_((0, 0, -2), (0, 15, 0)), wings(4, 20, 6, 24)),
     (.62, 'smooth', eyes(0, -1.2, 1.18, .5, 16, 1.8), wings(4, 16)), (.72, 'out_cubic', eyes(-1.2, -.2, 1.1, .75, 8, 1.6), wings(-6, 0, -4, 0), mouth(.9, 1.5), body_((-4, -14, -4), (0, 14, 0))), (.80, 'smooth', eyes(-1.2, -.2, 1.1, .8, 6, 1.6), wings(-14, -12, -4, 0)),
     (.88, 'out_cubic', eyes(1.2, -.2, 1.1, .9, 2, 1.6), wings(-10, -8, -16, -14), mouth(.8, 1.2), body_((-4, 14, 4), (0, 14, 0)), lids(0)),
     (.98, 'out_back', JOY, lids(1, 1, 1), eyes(0, 0, 1, 1, -4, 2.0), mouth(1.9, 1.4), wings(26, 24), body_((4, 0, 0), (0, 11, 1)), bend(-14, -12, -6)),
     (1.20, 'in_out_quad', lids(1, 1, 1), wings(-20, -18), bend(12, 12, 6)), (1.42, 'smooth', lids(1, 1, 1), wings(-12, -8), eyes(0, .2, 1.05, 1.1, -4, 1.6), mouth(1.9, 1.3), body_((-40, 0, 0), (0, 14, 0))),
     (1.6, 'in_out_sine', body_((-52, 0, 0), (0, 9, 9)), sail((0, 0, 0), (0, 0, 0), (1, 1, 1)), wings(-6, -6), bend(3, 2, 2), JOY, lids(0), {b: (STRAIGHT[min(i, 3)], 0, 0) for s in 'lr' for i, b in enumerate(TAIL[s])}),
     (.86, 'smooth', ball_((14, 0, 0), (0, -2.4, 2.5)), gface(brow=(-9, 0, 0), lift=1.3, y=.9, pupil=.8, jaw=16), OOPS and arms((-10.5, 19.0, .5), (10.5, 19.0, .5), (-1, -.2, .3), (1, -.2, .3)), legs((74, -10), (66, -4), (12, 20), 12)))
keys(c, (1.05, 'smooth', gface(brow=(4, 0, -4), lift=0, y=.9, jaw=3), DROOP), (1.25, 'in_out_cubic', ball_((-10, 0, 0), (0, .8, 0)), legs(), gb((0, 0, 0), 1.08), DROOP), (1.38, 'in_out_quad', ball_(), gb((0, 0, 0), .9)), (1.6, 'smooth', GKEEP, gface(y=.6)))
c.rot('k_sail', [(0, 0), (1.02, 0), (1.22, (0, 0, 180), 'in_quad'), (1.2201, (0, 0, -180), 'hold'), (1.45, (0, 0, 8), 'out_cubic'), (1.6, 0)])
c.shake('k_sail', (0, 0, 2.5), freq=20, start=.12, end=.32, decay=.2).shake('g_body', (0, 0, 3), freq=18, start=.12, end=.32, decay=.2)
c.shake('k_face', (0, .35, 0), freq=17, start=.38, end=.7, decay=.4, channel='pos')
c.key(1.2, {b: (0, 0, 14) for s in 'lr' for b in TAIL[s][1:7]}, 'smooth').key(.95, {b: (0, 0, 0) for s in 'lr' for b in TAIL[s][1:7]})

# ================================================================ glide and dive (kite alone, Gruda plays his own clips)
def flight(c, pitch, at, w, crease, tails):
    c.key(0, {**body_((pitch, 0, 0), at), **sail(), **wings(*w), **bend(*crease)})
    for s in 'lr':
        for i, b in enumerate(TAIL[s]):
            c.rot(b, {0: (tails[min(i, len(tails) - 1)], 0, 0)})


c = m.clip('glide', 1.6, loop=True)
flight(c, -52, (0, 9, 9), (-6, -6), (3, 2, 2), STRAIGHT)
c.key(0, {**JOY, **lids(0)})
c.sway('k_body', 'z', 9, 1.6).sway('k_body', 'y', 4, 1.6, phase=.25).sway('k_body', 'x', 3, .8, phase=.1).sway('k_body', 'y', 1.4, .8, channel='pos').sway('k_body', 'x', 2.5, 1.6, phase=.25, channel='pos')
c.sway('wing_l', 'y', 5, .2).sway('wing_r', 'y', 5, .2, phase=.4).sway('panel2', 'y', 6, .8).sway('panel3', 'y', -6, .8).sway('panel6', 'x', 4, .4).sway('panel1', 'x', 2, .2)
c.sway('panel4', 'y', 2, .2).sway('panel5', 'y', 2, .2, phase=.5)
for s, p in (('l', 0), ('r', .3)):
    c.chain(TAIL[s], 'x', 3.4, .8, phase=p, lag=.1, grow=1.08).chain(TAIL[s], 'z', 2.4, 1.6, phase=p, lag=.09, grow=1.05)
blink(c, .5)

c = m.clip('dive', .4, loop=True)
flight(c, -108, (0, 16, 11), (-58, -38), (12, 6, 26), (6, 3, 2, 2))
c.key(0, {**eyes(0, .9, 1, .8, -20, -.9), **mouth(1.5, 1.7), **lids(.2, .35)})
c.sway('wing_l', 'y', 7, .1).sway('wing_r', 'y', 7, .1, phase=.5).sway('panel6', 'x', 5, .1).sway('panel1', 'x', 2.5, .1, phase=.3).sway('k_body', 'z', 2.2, .2).sway('k_sail', 'x', 1.2, .1).sway('k_mouth', 'x', .14, .1, channel='scale')
for s, p in (('l', 0), ('r', .3)):
    c.chain(TAIL[s], 'x', 2.2, .2, phase=p, lag=.12, grow=1.05).chain(TAIL[s], 'z', 1.6, .4, phase=p, lag=.1, grow=1.05)

# ================================================================ fear (kite only: goes over any walk)
c = m.clip('scared', 1.6, loop=True)
keys(c, (0, 'smooth', wings(72, 46, 66, 52), eyes(.7, -.9, 1.16, .5, 17, 1.4), mouth(.7, 1.5), sail((-4, 0, 3), (0, -.6, 0)), bend(-10, -14, -8), lids(0)),
     (.34, 'smooth', wings(80, 48, 74, 54), eyes(-.8, -.9, 1.16, .5, 17, 1.4), mouth(.6, 1.2), sail((-6, 0, -2), (0, -1.2, 0))),
     (.5, 'out_back', wings(144, 40, 130, 36), lids(1), mouth(1.2, .5), sail((-13, 0, 0), (0, -2.4, -1)), bend(-26, -30, -14)),
     (.95, 'smooth', wings(146, 42, 132, 38), lids(1), mouth(1.2, .5), sail((-12, 0, 0), (0, -2.2, -1)), bend(-24, -28, -14)),
     (1.12, 'out_cubic', wings(136, 38, 78, 26), lids(1, 0), eyes(.2, -1, 1.12, .55, 17, 1.6), mouth(.6, .9), sail((-6, 4, 4), (0, -1, 0)), bend(-14, -18, -10)),
     (1.3, 'smooth', wings(130, 38, 70, 28), lids(.9, 0), eyes(.2, -1.1, 1.18, .45, 17, 1.8), mouth(.7, 1.6)))
c.sway('k_sail', 'z', 1.8, .1).sway('k_sail', 'x', .25, .08, channel='pos').sway('wing_l', 'y', 4, .1, phase=.2).sway('wing_r', 'y', 4, .1, phase=.6).sway('k_mouth', 'x', .1, .1, channel='scale').sway('k_comb', 'x', 5, .1)
c.sway('panel6', 'x', 6, .2)

c = m.clip('blind', 1.2, loop=True)                                     # if she cannot see the ground the ground cannot see her
c.key(0, {**SEALED, **lids(1), **eyes(0, 0, 1, 1, 17, .4), **mouth(1.5, .55), **sail((-15, 0, 0), (0, -2.6, -1)), **bend(-30, -36, -16)})
c.sway('k_sail', 'z', 2.6, .1).sway('k_sail', 'x', .35, .1, phase=.3, channel='pos').sway('k_sail', 'x', 3, 1.2).sway('panel2', 'y', 3, .6).sway('panel3', 'y', -3, .6)
c.sway('wing_l', 'y', 3, .1, phase=.2).sway('wing_r', 'y', 3, .1, phase=.6).sway('k_mouth', 'x', .22, .15, channel='scale').sway('k_mouth', 'y', .12, .1, channel='scale').sway('k_comb', 'x', 8, .1).sway('panel6', 'x', 9, .2)
for s, p in (('l', 0), ('r', .5)):
    for b in TAIL[s][2:]:
        c.rot(b, {0: (-13, 0, 0)})
    c.chain(TAIL[s], 'z', 2.0, .2, phase=p, lag=.13)

# ================================================================ death: the wind lets her go, she comes down on him like a blanket
c = m.clip('death', 1.9)
c.mark('thud', .92).mark('cover', 1.36)
LIE = {**ball_((90, 0, 0), (0, -3.3, 1.0)), **legs((14, -22), (4, -8), (34, 26), 9)}
LIM = arms((-13.0, 14.4, 2.5), (13.6, 13.6, 2.5), (0, -1, .3), (0, -1, .3))
FAINT = {**eyes(.3, .9, 1.05, .6, 16, 1.2), **mouth(1.2, 1.2)}
keys(c, (0, 'smooth', KKEEP, GKEEP),
     (.09, 'out_quart', sail((22, 0, 7), (0, 1, 5)), wings(-44, -40), WIDE, gface(brow=(-8, 0, 3), lift=1.0, y=.9, jaw=8), hold((0, 1.2, 1)), gb((4, 0, 0), 1.05)),
     (.34, 'in_out_sine', place((11, 40, 3), -44, 0, -34), sail((0, 0, 0), (0, 0, 0)), wings(30, 30, -20, -26), FAINT, lids(.4), bend(-20, -24, -12), hold((2.6, .2, 0), (0, 0, -8)), gb((3, 0, -6)), gface(brow=(-8, 0, -3), lift=1.0, y=.9, x=.8, jaw=10)),
     (.66, 'in_out_sine', place((-10, 31, 4), -62, 0, 32), wings(-22, -28, 34, 32), lids(.8), bend(18, 20, 10), hold((-2.6, -1.0, 0), (0, 0, 10)), gb((3, 0, 6)), gface(brow=(-8, 0, 4), lift=1.0, y=.9, x=-.8, jaw=10)),
     (.98, 'in_out_sine', place((5, 23, 6), -78, 0, -15), wings(16, 20, -14, -20), lids(1), bend(-12, -14, -8)),
     (1.36, 'in_sine', place((0, 13.4, 8), -92, 0, 3), wings(8, 10, 6, 10), lids(1), bend(4, 0, 0)),
     (1.50, 'out_cubic', place((0, 12.6, 8), -91, 0, 1), wings(58, 26, 54, 30), bend(-26, -34, -22)),
     (1.62, 'smooth', place((0, 12.9, 8), -90, 0, 1), wings(48, 16, 46, 18), bend(-18, -24, -14)),
     (1.9, 'smooth', place((0, 12.7, 8), -90, 0, 1), wings(52, 20, 50, 22), bend(-20, -26, -16), lids(1)))
keys(c, (.09, 'smooth', ball_(), legs()), (.70, 'smooth', ball_(), legs()), (.78, 'out_quad', ball_((-7, 0, 0), (0, 0, 0)), DROOP, gface(brow=(-2, 0, 0), lift=.2, shut=.3)),
     (.92, 'in_quad', ball_((94, 0, 0), (0, -3.1, 1.0)), LIM, legs((40, -10), (52, -20), (0, 0), 12), gface(shut=1, jaw=6), gb((0, 0, 0), 1.0)), (.96, 'out_quad', gb((0, 0, 0), 1.0, 1.1)), (1.04, 'out_quad', ball_((86, 0, 0), (0, -2.5, 1.0)), legs((66, -34), (30, -8), (10, 10), 14), gb((0, 0, 0), 1.0, .97)),
     (1.16, 'in_quad', LIE, LIM, gb()), (1.52, 'smooth', LIE), (1.6, 'out_quad', legs((14, -22), (4, -8), (54, 26), 9)), (1.68, 'smooth', legs((14, -22), (4, -8), (30, 44), 9)), (1.78, 'smooth', LIE))
for s, k in (('l', 9), ('r', -9)):
    c.key(0, {b: (0, 0, 0) for b in TAIL[s]}).key(.5, {b: (-6, 0, k * .7) for b in TAIL[s][:6]}, 'smooth').key(.98, {b: (6, 0, -k * .6) for b in TAIL[s][:6]}, 'smooth')
    c.key(1.4, {b: (10, 0, k * .5) for b in TAIL[s][:6]}, 'smooth').key(1.66, {b: (DRAPE[b][0], 0, k * (.9 if i < 5 else -.5)) for i, b in enumerate(TAIL[s])}, 'out_cubic')

# ================================================================ spawn: he falls like a stone, she arrives as a folded letter
c = m.clip('spawn', 1.35)
c.mark('thud', .26).mark('open', .52)
LETTER = {**SEALED, **bend(-120, -118, -70), **lids(1), **eyes(0, 0, 1, 1, 6, 0), **mouth(.8, .5)}
keys(c, (0, 'linear', ball_((0, 0, 0), (0, 60, 0)), gb((0, 0, 0), 1.14), arms((-9, 20, 0), (9, 20, 0)), legs((-10, 0), (16, -10), (-24, -24), 5), gface(brow=(6, 0, 0), jaw=0), place((3, 96, 0), 40, 60, 60), LETTER, curl(26), sail((0, 0, 0), (0, 0, 0), (.8, .8, 1))),
     (.26, 'in_quad', ball_(), gb((0, 0, 0), 1.1), legs(), arms((-11.5, 18.5, 0), (11.5, 18.5, 0)), gface(brow=(6, 0, 0), jaw=4)),
     (.30, 'out_quad', gb((-4, 0, 0), .68), low(-1.9), DROOP, gface(brow=(13, 0, 0), lift=-.9, shut=1, jaw=9)),
     (.42, 'out_back', gb((2, 0, 0), 1.08), low(.3), AKIMBO, gface(brow=(5, 0, 0), lift=-.2)),
     (.40, 'in_quad', place((2, 52, 3), -30, 0, 12), LETTER, curl(26), sail((0, 0, 0), (0, 0, 0), (.85, .85, 1))),
     (.56, 'out_back', wings(-36, -34), bend(26, 30, 22), lids(0), eyes(0, .2, 1.1, .8, 6, 1.5), mouth(1.1, 1.5), sail((6, 0, 0), (0, 0, 0), (1.06, 1.06, 1)), curl(-6), body_((8, 0, 0), (0, 5, 2)), gface(brow=(-5, 0, 3), lift=.6, y=.9), AKIMBO),
     (.72, 'smooth', wings(10, 10), bend(-8, -10, -6), eyes(0, .1, 1, 1, 0, .6), mouth(1.3, .6), sail((0, 0, 0), (0, 0, 0), (1, 1, 1)), curl(2), body_((-4, 0, 0), (0, 3, 0)), hold((0, 1.2, .5))),
     (.84, 'smooth', eyes(0, -1.1, 1, .9, 6, .8), wings(0, 0), mouth(1, .7), gb(), hold((0, 1.4, .5))),
     (.94, 'out_back', FEAR, body_((4, 0, 0), (0, 4, 1)), hold((0, 1.8, .6)), gface(brow=(-6, 0, 3), lift=.7, y=.9)), (1.08, 'smooth', FEAR, body_((4, 0, 0), (0, 4, 1)), low(.5)),
     (1.16, 'in_cubic', hold((0, -2.2, -1)), gb((-8, 0, 0), .95), low(-1.0), gface(brow=(9, 0, 0), lift=-.5, jaw=9), body_((-10, 0, 0), (0, -3, -1)), wings(-20, -22), bend(-8, -10, 0)),
     (1.35, 'in_out_sine', KKEEP, curl(0), GKEEP))
c.shake('k_sail', (0, 0, 3), freq=14, start=.9, end=1.15, decay=.6)
