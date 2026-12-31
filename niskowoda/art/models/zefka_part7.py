# ================================================================ the short scenes the kit asks for
FLYARMS = {**reach('r', (16, 11.5, .5), (0, -1, .3)), **reach('l', (-16, 11.5, .5), (0, -1, .3))}
c = m.clip('a2_end', .75)                                               # touchdown. he would do it again at once, she would not
keys(c, (0, 'smooth', ball_((-24, 0, 0), (0, 2, 0)), FLYARMS, gb(), {'g_hip': dict(pos=(0, 0, 0))}, legs((-74, -14), (-80, -10), (-34, -34), 7), gface(brow=(-8, 0, 0), lift=1.2, grin=1, happy=1)),
     (.05, 'in_quad', ball_((8, 0, 0), (0, -.4, 0)), gb((14, 0, 0), .62), FLAPDN, low(-1.9), gface(brow=(13, 0, 0), lift=-.9, shut=1, jaw=9)),
     (.11, 'smooth', ball_((6, 0, 0), (0, -.4, 0)), gb((12, 0, 0), .60), FLAPDN, low(-2.0)),
     (.21, 'out_quad', ball_((-5, 0, -4), (0, 3.6, 0)), gb((-6, 0, 0), 1.18), FLAPUP, {'g_hip': dict(pos=(0, 0, 0))}, legs((-18, -20), (24, -26), (10, -4), 5), gface(brow=(-8, 0, 0), lift=1.3, y=.6, grin=.6)),
     (.31, 'in_quad', ball_(), gb((0, 0, 0), .86), low(-1.1), TADA), (.40, 'out_back', ball_(), gb((7, 0, 3), 1.09), low(.2), TADA, gface(brow=(-8, 0, 0), lift=1.4, grin=1, happy=1)),
     (.54, 'smooth', gb((8, 0, 3), 1.05), low(.1), TADA, gface(brow=(-8, 0, 0), lift=1.4, grin=1, happy=1)), (.75, 'in_out_sine', GKEEP))
keys(c, (0, 'smooth', body_((26, 0, 0), (0, -6, 12)), sail(), wings(140, 38, 128, 36), bend(10, 10, 0), SCARED_EYES, lids(0)),
     (.08, 'out_quart', body_((-34, 0, 7), (0, -9, -11)), sail((-10, 0, 0), (0, 0, 0), (1.06, .92, 1)), wings(-46, -40), WIDE, bend(-30, -36, -16)),
     (.22, 'out_back', body_((16, 0, -6), (0, 2, 5)), sail((6, 0, 0), (0, 0, 0), (1, 1, 1)), wings(24, 28), bend(16, 20, 10), WIDE),
     (.38, 'smooth', body_((-6, 0, 3), (0, 0, -1)), wings(-8, -10), bend(-6, -8, -4), eyes(0, -1.1, 1.08, .9, 14, 1.6), mouth(.8, 1.2)),
     (.56, 'smooth', body_(), wings(4, 4), eyes(0, -1.1, 1, 1, 10, .6), mouth(1, .6), lids(.3)), (.75, 'in_out_sine', KKEEP))
c.shake('k_sail', (0, 0, 7), freq=15, start=.05, end=.45, decay=3)

c = m.clip('panic', .5)                                                 # she has just seen how far down it is
keys(c, (0, 'smooth', sail(), wings(60, 40), WIDE, lids(0), bend()),
     (.07, 'out_quart', sail((14, 0, 0), (0, 3, 4), (.9, 1.14, 1)), wings(-60, -56), eyes(0, -1.2, 1.3, .35, 20, 2.6), mouth(1.2, 2.6), bend(30, 36, 20)),
     (.20, 'linear', sail((15, 0, 0), (0, 3.4, 4), (.91, 1.13, 1)), wings(-64, -60), eyes(0, -1.2, 1.3, .3, 20, 2.6), mouth(1.2, 2.6), bend(32, 38, 22)),
     (.32, 'in_quad', sail((-15, 0, 0), (0, -2.6, -1), (1, 1, 1)), SEALED, lids(1), eyes(0, 0, 1, 1, 17, .4), mouth(1.5, .55), bend(-30, -36, -16)),
     (.5, 'smooth', sail((-15, 0, 0), (0, -2.6, -1), (1, 1, 1)), SEALED, lids(1), eyes(0, 0, 1, 1, 17, .4), mouth(1.5, .55), bend(-30, -36, -16)))
c.shake('k_sail', (0, 0, 5), freq=20, start=.06, end=.3, decay=.3)
keys(c, (0, 'smooth', hold(), gface()), (.09, 'out_cubic', hold((0, 1.4, .8)), gface(brow=(-8, 0, 3), lift=1.1, y=1, jaw=8)), (.5, 'in_out_sine', hold(), gface()))

c = m.clip('ult_drop', .38)                                             # belly up, bombs away (over glide)
keys(c, (0, 'smooth', sail(), wings(-6, -6), bend(3, 2, 2)), (.06, 'out_quad', sail((20, 0, 0), (0, 1, 3), (.95, 1.06, 1)), wings(-44, -38), bend(28, 34, 18), mouth(.8, .6), lids(0, 0)),
     (.13, 'in_quad', sail((-26, 0, 0), (0, 0, -7), (1.08, .95, 1)), wings(44, 34), bend(-34, -40, -22), mouth(2.1, 1.9), lids(0, 1)),
     (.23, 'out_cubic', sail((7, 0, 0), (0, 0, 2), (1, 1, 1)), wings(-20, -18), bend(12, 14, 8), mouth(1.9, 1.4), lids(0, 1)), (.38, 'in_out_sine', sail(), wings(-6, -6), bend(3, 2, 2), JOY, lids(0)))

c = m.clip('ult_end', .9)                                               # the string has her again. oh. right. the height
keys(c, (0, 'smooth', sail(), wings(-6, -6), bend(3, 2, 2), JOY, lids(0)),
     (.08, 'out_quart', sail((-24, 0, 0), (0, -2, -6), (1.05, .94, 1)), wings(40, 34), bend(-26, -30, -16), WIDE, lids(0)),
     (.22, 'out_cubic', sail((8, 0, 5), (0, 0, 1), (1, 1, 1)), wings(-30, -26), bend(14, 18, 10), eyes(0, -1.2, 1.18, .5, 17, 2), mouth(.9, 1.9)),
     (.55, 'smooth', sail((4, 0, -4)), wings(-18, -22), bend(8, 10, 6), eyes(0, -1.1, 1.15, .55, 16, 1.7), mouth(.8, 1.7)), (.9, 'smooth', sail(), wings(-8, -8), bend(4, 4, 2), eyes(0, -1, 1.1, .7, 14, 1.4), mouth(.9, 1.3)))
c.shake('k_sail', (0, 0, 6), freq=14, start=.05, end=.7, decay=2)

c = m.clip('cling', 1.0, loop=True)                                     # on somebody's back, eyes shut, never letting go
CLUTCH = {**reach('l', (-4.6, 11.5, -10.6), (-1, .1, .2), (-70, 0, 0)), **reach('r', (4.6, 12.4, -10.6), (1, .1, .2), (-70, 0, 0)), 'g_bar': dict(scale=.02)}
c.key(0, {**CLUTCH, **ball_((12, 0, 0), (0, 0, -1.5)), **gb(), **gface(brow=(10, 0, 0), lift=-.6, shut=1, jaw=3), **legs((58, -36), (50, -44), (20, 20), 14), 'g_hip': dict(pos=(0, 0, 0))})
c.sway('g_ball', 'z', 7, 1.0).sway('g_ball', 'y', .7, .5, phase=.1, channel='pos').sway('g_body', 'x', 4, .5, phase=.3)
c.sway('g_shin_l', 'x', 20, .5, phase=.2).sway('g_shin_r', 'x', 20, .5, phase=.65).sway('g_thigh_l', 'x', 9, .5).sway('g_thigh_r', 'x', 9, .5, phase=.5)
c.sway('g_brow', 'z', 3, 1.0, phase=.2)
