# ================================================================ select: he practises when nobody looks. somebody looks
c = m.clip('select', 7.4, loop=True)
c.mark('flap', 1.30).mark('flap', 1.62).mark('flap', 1.96).mark('thud', 2.22).mark('lift', 3.62).mark('thud', 5.52).mark('giggle', 5.9)
LIFT = arms((-15.5, 12.6, .4), (12.6, 18.0, -.4), (0, -1, .3), (.4, -1, .3))
UPPER = arms((-14.2, 16.2, .4), (12.6, 18.6, -.4), (0, -1, .3), (.4, -1, .3))
WHISTLE = {**eyes(.95, .9, 1, .95, 4, 1.4), **mouth(.6, .55), **lids(.12, .2)}
TITTER = {**eyes(0, 0, 1, 1, 2, 1.6), **lids(1, 1, 1), **mouth(1.7, .8)}
PADDLE = lambda k: legs((-46 + 22 * k, -18 - 10 * k), (-46 - 22 * k, -18 + 10 * k), (-26, -26), 6)
keys(c, (0, 'smooth', GKEEP), (.18, 'smooth', GKEEP),
     (.30, 'out_cubic', gface(brow=(-2, 0, 5), lift=.3, x=-1), gb((0, 10, 2))), (.55, 'smooth', gface(brow=(-2, 0, 5), lift=.3, x=-1), gb((0, 10, 2))),
     (.70, 'out_cubic', gface(brow=(-2, 0, -5), lift=.3, x=1), gb((0, -12, -2)), hold()), (.88, 'smooth', gface(brow=(-2, 0, -5), lift=.3, x=1, y=.3), gb((0, -12, -2)), hold(), low(0), ball_()),
     (1.14, 'in_out_cubic', FLAPUP, gface(brow=(3, 0, 0), lift=.2, y=.6), gb((4, 0, 0), .93), low(-1.1), ball_()),
     (1.30, 'in_quad', FLAPDN, gb((-5, 0, 0), 1.06), low(.3), ball_((0, 0, 0), (0, .2, 0))), (1.38, 'out_quad', ball_((0, 0, 0), (0, 1.0, 0)), {'g_hip': dict(pos=(0, 0, 0))}, legs((10, -14), (-8, -10))),
     (1.48, 'in_out_quad', FLAPUP, gb((4, 0, 0), .92), low(-1.3), ball_()),
     (1.62, 'in_quad', FLAPDN, gb((-5, 0, 0), 1.08), low(.3), ball_((0, 0, 0), (0, .3, 0)), gface(brow=(7, 0, 0), lift=-.2, y=.6)), (1.71, 'out_quad', ball_((0, 0, 3), (0, 2.0, 0)), {'g_hip': dict(pos=(0, 0, 0))}, legs((-10, -12), (22, -24))),
     (1.83, 'in_out_quad', FLAPUP, gb((6, 0, 0), .84), low(-1.9), ball_(), gface(brow=(10, 0, 0), lift=-.5, y=.8, shut=.3)), (1.88, 'smooth', FLAPUP, gb((7, 0, 0), .82), low(-2.0), ball_()),
     (1.97, 'in_quad', FLAPDN, gb((-4, 0, 0), 1.14), low(.4), ball_((0, 0, 0), (0, .8, 0)), gface(brow=(-6, 0, 0), lift=.8, y=.9)),
     (2.08, 'out_quad', ball_((-8, 0, -4), (0, 4.2, 0)), FLAPUP, gb((0, 0, 0), 1.0), {'g_hip': dict(pos=(0, 0, 0))}, legs((34, -40), (-22, -16), (8, -10)), gface(brow=(-7, 0, 0), lift=1.0, y=.9, grin=.6)),
     (2.22, 'in_quad', ball_(), gb((0, 0, 0), 1.06), low(0)), (2.27, 'out_quad', gb((-8, 0, 0), .74), low(-1.9), FLAPDN, gface(brow=(12, 0, 0), lift=-.8, shut=1)), (2.40, 'out_back', gb((-4, 0, 0), 1.03), low(0), DROOP),
     (2.62, 'smooth', gb((-13, 0, 0), .95), low(-.5), DROOP, gface(brow=(-3, 0, 0), lift=-.2, y=-1, shut=.35)), (3.02, 'smooth', gb((-15, 0, 3), .94), low(-.6), DROOP, gface(brow=(-4, 0, 3), lift=-.2, y=-1, shut=.5)),
     (3.22, 'in_out_cubic', gb((8, 0, 0), 1.10), low(.3), FLAPUP, gface(brow=(11, 0, 0), lift=-.7, shut=1)), (3.36, 'in_out_quad', gb((0, 0, 0), .95), low(-.8), FLAPDN), (3.48, 'in_out_quad', gb((2, 0, 0), 1.0), low(-.3), FLAPUP, ball_()),
     (3.60, 'in_out_quad', gb((0, 0, 0), 1.05), low(.4), FLAPDN, ball_()), (3.74, 'smooth', ball_((-4, 0, 3), (0, 2.4, 0)), UPPER, gb((0, 0, 0), 1.05), PADDLE(1), {'g_hip': dict(pos=(0, 0, 0))}), (3.88, 'smooth', FLAPDN, ball_((-8, 0, -2), (0, 5.0, 0)), PADDLE(-1), gface(brow=(11, 0, 0), lift=-.7, shut=1)),
     (4.02, 'smooth', UPPER, ball_((-12, 0, 2), (0, 7.2, 0)), PADDLE(1), gface(brow=(-9, 0, 0), lift=1.3, y=-1, pupil=.75)), (4.22, 'smooth', LIFT, ball_((-15, 0, 4), (0, 8.6, 0)), PADDLE(-1), gface(brow=(-9, 0, 0), lift=1.4, y=-.9, pupil=.75, jaw=14), gb()),
     (4.40, 'out_back', LIFT, ball_((-22, 0, 9), (0, 9.4, 0)), PADDLE(1), gface(brow=(-8, 0, 0), lift=1.3, grin=1, happy=1)), (4.70, 'smooth', UPPER, ball_((-22, 0, -9), (0, 9.2, 0)), PADDLE(-1), gface(brow=(-8, 0, 0), lift=1.4, grin=1, happy=1)),
     (4.96, 'smooth', LIFT, ball_((-20, 0, 6), (0, 9.8, 0)), PADDLE(.6), gface(brow=(-7, 0, 0), lift=1.2, grin=1, happy=1)), (5.10, 'out_cubic', gface(brow=(-3, 0, 6), lift=.6, y=1, x=.3, grin=.3), ball_((-6, 0, 2), (0, 9.4, 0)), PADDLE(0)),
     (5.24, 'smooth', gface(brow=(7, 0, 6), lift=-.2, y=1, x=.3, jaw=5), ball_((-2, 0, 0), (0, 9.2, 0)), LIFT, PADDLE(0)), (5.33, 'out_quad', gface(brow=(-9, 0, 0), lift=1.4, y=-1, pupil=.6, jaw=16), ball_((-2, 0, 0), (0, 8.4, 0)), UPPER, legs((30, -40), (-20, -20))),
     (5.52, 'in_quad', ball_(), gb((0, 0, 0), 1.12), low(0), arms((-10, 19.4, .3), (10, 19.4, .3))), (5.57, 'out_quad', gb((-6, 0, 0), .70), low(-2.1), gface(brow=(13, 0, 0), lift=-.9, shut=1, jaw=8), hold((0, -4.4, -.5))), (5.72, 'out_back', gb((3, 0, 0), 1.06), low(.2), hold((0, .4, 0)), gface(brow=(6, 0, 0), lift=-.3, x=.6)),
     (5.95, 'out_cubic', gb((3, 16, 3), 1.0), low(0), gface(brow=(6, 0, -4), lift=-.3, x=1, jaw=0)), (6.06, 'smooth', gface(brow=(6, 0, -4), lift=-.3, x=1, jaw=8)), (6.18, 'smooth', gface(brow=(6, 0, -4), lift=-.3, x=1, jaw=0)), (6.30, 'smooth', gface(brow=(6, 0, -4), lift=-.3, x=1, jaw=9), gb((3, 16, 3), 1.0)),
     (6.46, 'smooth', gface(brow=(5, 0, -4), lift=-.2, x=.8, y=.4, jaw=0)), (6.66, 'out_cubic', gface(brow=(5, 0, 5), lift=-.2, x=-.3, y=1), gb((4, 4, -2))), (6.95, 'smooth', gface(brow=(5, 0, 5), lift=-.2, x=-.3, y=.9), gb((3, 3, -2)), hold()), (7.4, 'in_out_sine', GKEEP))
gblink(c, .62, 2.86, 6.85)
keys(c, (0, 'smooth', KKEEP), (.22, 'smooth', KKEEP), (.52, 'smooth', WHISTLE, body_((3, -13, -5), (0, 0, 0)), wings(-6, -4)), (1.25, 'smooth', WHISTLE, body_((3, -15, -6), (0, .6, 0)), wings(4, 4)),
     (1.40, 'out_cubic', eyes(.3, -1.0, 1.06, .85, 6, 1.7), mouth(.6, .8), lids(0)), (1.66, 'smooth', eyes(.2, -1.1, 1.06, .85, 6, 1.7), body_((3, -12, -5), (0, .6, 0))),
     (1.95, 'out_back', eyes(0, -1.1, 1.1, .9, 8, 1.9), mouth(.8, 1.3), body_((-15, 2, 0), (0, 1.0, 1)), wings(24, 20), bend(-6, -6, 0)), (2.24, 'smooth', eyes(0, -1.1, 1.1, .8, 14, 1.9), mouth(.8, 1.6), body_((-15, 2, 0), (0, 1.0, 1)), wings(30, 30)),
     (2.45, 'smooth', eyes(0, -1.1, 1.02, 1.05, 16, .8), mouth(.9, .5), body_((-14, 0, 7), (0, -1, 1)), wings(34, 34)), (2.80, 'smooth', eyes(0, -1.1, 1.02, 1.05, 16, .8), body_((-14, 0, 8), (0, -1.4, 1))),
     (2.92, 'out_cubic', eyes(-.9, .1, 1, 1, 2, 1.6), mouth(1.0, .5), body_((-8, 0, 3), (0, -1, 0)), wings(10, 10)), (3.10, 'smooth', eyes(.9, .1, 1, 1, 0, 1.6), mouth(1.3, .5)),
     (3.36, 'in_out_sine', eyes(0, -1, 1, 1, -8, -.4), mouth(1.2, .6), body_((4, 0, 0), (0, -2.8, 1)), wings(-30, -26), bend(14, 18, 8)),
     (3.60, 'in_out_quad', eyes(0, -1, 1, 1, -12, -.6), lids(1), mouth(1.2, .5), body_((-4, 0, 0), (0, 1.2, 0)), wings(44, 24), bend(-16, -20, -10)), (3.82, 'smooth', wings(-26, -30), bend(10, 14, 8), body_((8, 0, 3), (0, 4.6, 1)), lids(1)), (4.04, 'smooth', wings(34, 20), bend(-10, -14, -8), body_((-2, 0, -2), (0, 8.0, 0)), lids(1)),
     (4.20, 'out_cubic', lids(0), eyes(0, -1.1, 1.04, 1.15, 8, 1.6), mouth(1.6, .7)), (4.30, 'smooth', wings(-18, -22), bend(6, 8, 4), body_((3, 0, 4), (0, 9.4, 0))), (4.62, 'smooth', wings(16, 12), body_((-2, 0, -4), (0, 9.2, 0)), eyes(0, -1.1, 1.04, 1.2, 4, 1.8), mouth(1.8, .8)),
     (4.98, 'smooth', wings(-14, -16), body_((2, 0, 3), (0, 9.8, 0)), eyes(0, -1.1, 1.04, 1.2, 4, 1.8), mouth(1.8, .8), lids(0)), (5.08, 'out_back', WHISTLE, body_((4, -16, -6), (0, 9.6, 0)), wings(-4, -4), bend()), (5.26, 'smooth', WHISTLE, body_((4, -17, -7), (0, 9.4, 0)), wings(0, 0)),
     (5.36, 'smooth', body_((2, -10, -3), (0, 8.8, 0)), eyes(.2, -1.1, 1.1, .8, 10, 1.8), mouth(.7, 1.4), lids(0)), (5.54, 'in_quad', body_((-14, 0, 5), (0, -4.6, -1)), wings(-34, -38), bend(-10, -12, 0), eyes(0, -1, 1.12, .8, 12, 1.8), mouth(1, 1.6)),
     (5.74, 'out_back', body_((2, -8, 0), (0, 1, 0)), wings(4, 6), bend(), mouth(1.5, .5), eyes(0, -1, 1, 1.1, 2, 1.4)), (5.92, 'in_out_cubic', wings(0, 0, 143, 30), TITTER, body_((-6, -12, 7), (0, 0, 0))), (6.52, 'smooth', wings(-6, -8, 138, 34), TITTER, body_((-8, -10, 9), (0, -.8, 0))),
     (6.72, 'out_cubic', wings(0, 0, 104, 44), lids(0, 0), eyes(-.2, -1, 1, 1.15, 0, 1.4), mouth(1.5, .6), body_((-4, -4, 3), (0, 0, 0))), (7.0, 'smooth', wings(0, 0, 30, 24), eyes(0, -.8, 1, 1.05, 0, .9), mouth(1.3, .7)), (7.4, 'in_out_sine', KKEEP))
blink(c, 1.02, 2.66)
c.shake('k_sail', (0, .9, 0), freq=8.5, start=5.9, end=6.6, channel='pos', decay=.5).shake('k_sail', (2.4, 0, 1.6), freq=8.5, start=5.9, end=6.6, decay=.5).shake('k_body', (0, 0, 4), freq=9, start=3.4, end=4.2, decay=.6)
flutter(c, .8, 7.4 / 12, .8, 7.4 / 4)

# ================================================================ victory: a village dance. one hand on the hip, a stamp, a twirl, and he forgets to look cross
c = m.clip('victory', 3.6, loop=True)
c.mark('stamp', .40).mark('stamp', .80).mark('stamp', 1.20).mark('stamp', 1.60).mark('tada', 2.50)
HIPR = arms((-8.6, 5.6, -3.0), (9.6, 19.4, -1.6), (-1, .35, -.1), (1, .3, .2))
HIPL = arms((-9.6, 19.0, -1.6), (8.6, 5.6, -3.0), (-1, .3, .2), (1, .35, -.1))
TADA = arms((-14.2, 16.4, -1.5), (14.2, 16.4, -1.5), (0, -1, .3), (0, -1, .3))
STERN = gface(brow=(5, 0, 0), lift=-.2)
KICKL, KICKR = legs((64, -8), (-6, -8), (24, 0), 4), legs((-6, -8), (64, -8), (0, 24), 4)
keys(c, (0, 'smooth', HIPR, STERN, ball_((0, 14, 0)), low(-.5), gb((0, 0, 5), .96)))
for i in range(4):
    t, s = i * .4, 1 if i % 2 == 0 else -1
    keys(c, (t + .20, 'out_quad', ball_((4, 14 * s, 6 * s), (0, 2.8, 0)), KICKL if s > 0 else KICKR, {'g_hip': dict(pos=(0, 0, 0))}, gb((6, 0, -4 * s), 1.05), HIPR if i < 2 else HIPL, gface(brow=(5, 0, -5 * s), lift=.1, x=.5 * s, grin=.0 if i < 3 else 1)),
         (t + .37, 'in_quad', ball_((0, -14 * s, 0)), low(-.2), gb((0, 0, 0), 1.03)), (t + .42, 'out_quad', ball_((0, -14 * s, 0)), low(-1.3), gb((-6, 0, -5 * s), .87), STERN if i < 3 else gface(brow=(-5, 0, 0), lift=.6, grin=1)))
keys(c, (1.76, 'in_out_quad', ball_((0, 34, 0)), low(-1.4), gb((0, 0, 0), .9), arms((-9.6, 12, -5), (12, 10.0, -6)), gface(brow=(-5, 0, 0), lift=.6, grin=1)),
     (2.42, 'smooth', gface(brow=(-7, 0, 0), lift=1.1, grin=1, happy=1), low(0), gb((0, 0, 0), 1.06), arms((-13, 10, -2), (13, 10, -2))), (2.52, 'out_back', TADA, gb((9, 0, 0), 1.08), low(.2), gface(brow=(-8, 0, 0), lift=1.4, grin=1, happy=1)),
     (2.98, 'smooth', TADA, gb((10, 0, 3), 1.05), low(.1), gface(brow=(-8, 0, 0), lift=1.4, grin=1, happy=1)), (3.08, 'out_cubic', gface(brow=(-6, 0, 5), lift=1.0, x=1, pupil=.8, grin=.7), gb((8, 0, 2), 1.03)), (3.22, 'smooth', gface(brow=(-2, 0, 0), lift=.6, x=-1, pupil=.8, grin=.2), gb((4, 0, 0), 1.0), TADA),
     (3.34, 'in_out_cubic', gface(brow=(9, 0, 0), lift=-.5, jaw=6), gb((-5, 0, 0), .95), low(-.8), hold((0, -1, 0))), (3.6, 'in_out_sine', HIPR, STERN, ball_((0, 14, 0)), low(-.5), gb((0, 0, 5), .96)))
c.rot('g_ball', [(1.80, (0, 34, 0)), (2.08, (0, -160, 0), 'in_quad'), (2.0801, (0, 200, 0), 'hold'), (2.46, (0, -14, 0), 'out_cubic'), (2.60, (0, 0, 0), 'smooth'), (3.2, (0, 0, 0), 'smooth')])
c.pos('g_ball', [(1.80, 0), (2.12, (0, 3.4, 0), 'out_quad'), (2.44, 0, 'in_quad'), (3.2, 0)])
c.key(2.12, legs((40, -50), (-16, -20), (6, -10), 6), 'smooth')
SING = {**eyes(0, .1, 1, 1.1, -4, 1.4), **mouth(1.6, .8)}
keys(c, (0, 'smooth', KKEEP, SING, body_((0, 0, 0), (0, -1.5, 2)), wings(-10, -10)))
for i in range(4):
    t, s = i * .4, 1 if i % 2 == 0 else -1
    keys(c, (t + .20, 'out_quad', body_((-4, -12 * s, -17 * s), (-11 * s, 3.4, 2)), wings(26, 20, -26, -22) if s < 0 else wings(-26, -22, 26, 20), eyes(.7 * s, -.4, 1, 1.1, -4, 1.4), mouth(1.5, 1.7), lids(0)),
         (t + .40, 'in_out_quad', body_((4, 0, 0), (0, -2.5, 2)), wings(6, 10, 6, 10), lids(1 if i % 2 else 0, 1 if i % 2 else 0, 1), mouth(1.6, .7)))
keys(c, (1.78, 'in_out_quad', body_((6, 0, 0), (0, -4, 1)), wings(60, 40), bend(-14, -18, -10), lids(1, 1, 1)), (2.12, 'out_quad', body_((0, 0, 0), (0, 5, 2)), wings(36, 26), bend(6, 6, 4)),
     (2.52, 'out_back', body_((10, 0, 0), (0, 3, 3)), wings(-26, -20), bend(12, 16, 8), lids(1, 1, 1), eyes(0, 0, 1, 1, -4, 2), mouth(1.9, 1.7)), (2.98, 'smooth', body_((8, 0, -4), (0, 3.6, 3)), wings(-20, -14), bend(8, 10, 6), lids(1, 1, 1)),
     (3.12, 'out_cubic', lids(0), eyes(0, -1.1, 1.04, 1.1, 0, 1.6), mouth(1.6, .9)), (3.34, 'smooth', eyes(0, -1.1, 1.04, 1.1, 4, 1.6), mouth(1.2, .6), body_((-6, 0, 3), (0, 1, 2)), wings(8, 8), bend()), (3.6, 'in_out_sine', KKEEP, SING, body_((0, 0, 0), (0, -1.5, 2)), wings(-10, -10)))
c.rot('k_sail', [(0, 0), (1.80, 0), (2.08, (0, -180, 0), 'in_quad'), (2.0801, (0, 180, 0), 'hold'), (2.44, (0, -10, 0), 'out_cubic'), (2.6, 0), (3.6, 0)])
for s, p in (('l', 0), ('r', .3)):
    c.chain(TAIL[s], 'z', 5, .8, phase=p + .25, lag=.09).chain(TAIL[s], 'x', 2.5, 1.2, phase=p, lag=.1)
c.sway('panel1', 'x', 4, .4).sway('panel6', 'x', 6, .4, phase=.3).sway('g_feather1', 'z', 6, .8)

# ================================================================ emote: rock, paper
c = m.clip('emote', 3.9)
c.mark('one', .50).mark('two', .82).mark('three', 1.14).mark('rock', 1.40).mark('cover', 2.22)
FISTUP, FISTDN = arms((-8.6, 13.4, -8.4), (8.4, 4.8, -4.2), (-1, -.3, .3), (1, .3, .5)), arms((-7.4, 6.4, -10.2), (8.4, 4.8, -4.2), (-1, -.3, .3), (1, .3, .5))
FIERCE = gface(brow=(9, 0, 0), lift=-.4, y=.9)
ROCK = {**arms((-7.0, 4.6, -7.4), (7.0, 4.6, -7.4), (-1, .2, .3), (1, .2, .3)), **low(-2.9), **gb((0, 0, 0), .94)}
COVER = {**place((0, 19.2, 0), -88, 0, 2), **DRAPE}
keys(c, (0, 'smooth', GKEEP), (.22, 'out_cubic', FISTUP, gb((9, 0, -4)), FIERCE, low(0)))
for i, t in enumerate((.50, .82, 1.14)):
    keys(c, (t - .13, 'out_quad', FISTUP, gb((10, 4, -3)), low(.2)), (t, 'in_quad', FISTDN, gb((-4, -6, 3), .95), low(-.7), gface(brow=(9 + i, 0, 0), lift=-.4, y=.8, jaw=9)), (t + .09, 'smooth', gface(brow=(9, 0, 0), lift=-.4, y=.9)))
keys(c, (1.28, 'out_quad', FISTUP, gb((10, 0, 0), 1.10), low(.5), gface(brow=(10, 0, 0), lift=-.5, y=.9, shut=.3)), (1.40, 'in_cubic', ROCK, gb((0, 0, 0), .84), gface(brow=(9, 0, 0), lift=-.5, y=.5)), (1.50, 'out_back', ROCK, gface(brow=(6, 0, 0), lift=-.2, y=.8, grin=1)),
     (1.76, 'smooth', ROCK, gface(brow=(5, 0, 5), lift=-.1, y=.9, grin=1)), (1.90, 'out_cubic', gface(brow=(-7, 0, 3), lift=1.0, y=1, pupil=.75, jaw=12)), (2.12, 'smooth', ROCK, gface(brow=(-8, 0, 3), lift=1.1, y=1, pupil=.7, jaw=14)),
     (2.24, 'out_quad', gb((0, 0, 0), .84), gface(brow=(12, 0, 0), lift=-.7, shut=.5, jaw=0)), (2.36, 'out_back', gb((0, 0, 0), .93)), (2.6, 'smooth', ROCK, gb((0, 0, 0), .93), gface(brow=(8, 0, 0), lift=-.4, x=-.7, jaw=0)), (2.74, 'smooth', gface(brow=(8, 0, 0), lift=-.4, x=-.7, jaw=9)), (2.88, 'smooth', gface(brow=(8, 0, 0), lift=-.4, x=-.7, jaw=0)),
     (3.05, 'smooth', ROCK, gface(brow=(8, 0, 0), lift=-.4, y=.6, jaw=7)), (3.3, 'in_out_cubic', low(-.6), gb((-6, 0, 0), .97), AKIMBO, gface(brow=(7, 0, -5), lift=-.3, x=.9)), (3.55, 'smooth', low(0), gb((-2, 0, 0)), AKIMBO, gface(brow=(6, 0, -4), lift=-.2, x=.9)), (3.9, 'in_out_sine', GKEEP))
GAME = eyes(-.1, -1, 1, .95, -10, 0)
keys(c, (0, 'smooth', KKEEP, TAIL0), (.22, 'out_cubic', body_((-12, 0, 0), (0, 1, 2)), wings(8, 8, 40, 34), GAME, mouth(.7, .6)))
for t in (.50, .82, 1.14):
    keys(c, (t - .13, 'out_quad', wings(4, 4, 34, 20), body_((-9, -5, 3), (0, 2.4, 2)), mouth(.7, .6)), (t, 'in_quad', wings(12, 8, 96, 60), body_((-16, 5, -4), (0, -1.0, 1)), GAME, mouth(1, 1.4)))
keys(c, (1.28, 'out_quad', wings(100, 60, 100, 60), bend(-20, -26, -14), body_((-4, 0, 0), (0, 3, 2)), lids(.5), GAME, mouth(.8, .5)), (1.41, 'out_back', wings(-13, -4), bend(-7, -9, 0), body_((-2, 0, 0), (0, 5, 2)), lids(0), eyes(0, -1, 1.06, 1, -6, 1.2), mouth(1.5, .5), sail((0, 0, 0), (0, 0, 0), (1.05, 1.05, 1))),
     (1.72, 'smooth', wings(-13, -4), body_((-2, 0, 0), (0, 5.6, 2)), eyes(0, -1, 1.04, 1.1, -6, 1.4), mouth(1.8, .7), sail()), (1.92, 'in_out_sine', place((0, 44, 1), -48), wings(-26, -20), bend(6, 8, 4), TITTER, TAIL0, sail((0, 0, 0), (0, 0, 0), (1, 1, 1))),
     (2.22, 'in_sine', COVER, wings(6, 10), bend(6, 0, 0), TITTER), (2.36, 'out_back', place((0, 18.4, 0), -89, 0, 0), wings(76, 26), bend(-36, -40, -26)), (2.56, 'smooth', place((0, 18.8, 0), -88, 0, -3), wings(70, 24)), (2.70, 'smooth', place((0, 18.4, 0), -89, 0, 3), wings(76, 28, 60, 16)), (2.84, 'smooth', place((0, 18.8, 0), -88, 0, -3), wings(60, 16, 78, 28), TITTER),
     (3.02, 'smooth', COVER, wings(72, 24), bend(-34, -38, -24), TITTER), (3.24, 'in_out_quad', place((0, 32, -1), -60), wings(-30, -26), bend(14, 16, 8), JOY, lids(0)), (3.5, 'smooth', body_((4, 0, 3), (0, 1.6, 0)), wings(10, 10), bend(-4, -4, 0), eyes(0, -1, 1, 1.1, 0, 1.2), mouth(1.6, .6), TAIL0), (3.9, 'in_out_sine', KKEEP, TAIL0))
for s, p in (('l', 0), ('r', .4)):
    c.chain(TAIL[s], 'z', 3, .65, phase=p, lag=.1)
c.sway('panel1', 'x', 2.5, .39).sway('panel6', 'x', 3, .39, phase=.3)
