# ================================================================ air, land, dodge
def body_(rot=(0, 0, 0), pos=(0, 0, 0)):
    return {'k_body': dict(rot=rot, pos=pos)}


def sail(rot=(0, 0, 0), pos=(0, 0, 0), scale=None):
    d = dict(rot=rot, pos=pos)
    if scale is not None:
        d['scale'] = scale
    return {'k_sail': d}


def ball_(rot=(0, 0, 0), pos=(0, 0, 0)):
    return {'g_ball': dict(rot=rot, pos=pos)}


def bend(crown=0, tail=0, low=0):
    """Crown and tail panel fold back (+) or forward (-), lower panels billow back (+)."""
    return {'panel1': (crown, 0, 0), 'panel6': (-tail, 0, 0), 'panel4': (0, low, 0), 'panel5': (0, -low, 0)}


def legs(l=(0, 0), r=(0, 0), foot=(0, 0), out=0):
    """(hip, knee) in degrees, + swings the leg forward."""
    return {'g_thigh_l': (l[0], 0, -out), 'g_shin_l': (l[1], 0, 0), 'g_foot_l': (foot[0], 0, 0),
            'g_thigh_r': (r[0], 0, out), 'g_shin_r': (r[1], 0, 0), 'g_foot_r': (foot[1], 0, 0)}


SCARED_EYES = {**eyes(0, -.5, 1.15, .55, 15, 1.6), **mouth(.8, 1.9)}
JOY = {**eyes(0, .2, 1.08, 1.2, -4, 1.4), **mouth(1.7, .75)}

c = m.clip('air', .8, loop=True)                                        # for one second he is flying, whatever he says
carry(c, .8, (8, 0, 0), hold((0, 1.4, .8)), (0, 2, 2), (6, 0, 0), (-26, -30), {**SCARED_EYES, **lids(0)}, gface(brow=(-8, 0, 3), lift=1.0, y=-.4, grin=1))
c.key(0, bend(12, 16, 10))
flutter(c, 1.3, .27, 1.1, .8)
c.sway('g_ball', 'z', 7, .8).sway('g_ball', 'x', 4, .8, phase=.25)
c.sway('g_thigh_l', 'x', 38, .4, bias=10).sway('g_thigh_r', 'x', 38, .4, phase=.5, bias=10)
c.sway('g_shin_l', 'x', 24, .4, phase=.2, bias=-26).sway('g_shin_r', 'x', 24, .4, phase=.7, bias=-26)
c.sway('g_foot_l', 'x', 16, .4, phase=.3).sway('g_foot_r', 'x', 16, .4, phase=.8)
c.sway('k_body', 'z', 4, .8, phase=.2).sway('k_body', 'y', .8, .4, channel='pos')
for s in 'lr':
    c.rot(TAIL[s][0], {0: (22, 0, 0)}).rot(TAIL[s][1], {0: (10, 0, 0)})

c = m.clip('land', .42)
keys(c, (0, 'smooth', gface(brow=(-8, 0, 3), lift=1.0, y=-.4, grin=1), hold((0, 1.4, .8)), {'g_body': dict(rot=(0, 0, 0), scale=(1, 1, 1))}, {'g_hip': dict(pos=(0, .4, 0))}, body_((6, 0, 0), (0, 2, 2)), wings(-26, -30), SCARED_EYES),
     (.07, 'out_quad', gface(brow=(10, 0, 0), lift=-.5, shut=.6, grin=0), hold((0, -2.6, -1)), {'g_body': dict(rot=(-7, 0, 0), scale=(1.14, .76, 1.14))}, {'g_hip': dict(pos=(0, -1.7, 0))}, body_((-6, 0, 0), (0, -3.5, 0)), wings(-44, -50)),
     (.20, 'out_back', gface(brow=(5, 0, 0), lift=-.2), hold((0, .8, 0)), {'g_body': dict(rot=(2, 0, 0), scale=(.95, 1.07, .95))}, {'g_hip': dict(pos=(0, .3, 0))}, body_((-14, 0, 0), (0, -6, -2)), wings(30, 26), SCARED_EYES),
     (.42, 'in_out_sine', G0, {'g_body': dict(rot=(0, 0, 0), scale=1), 'g_hip': dict(pos=(0, 0, 0))}, K0))
plant(c)

c = m.clip('dodge', .5)                                                 # a stone's own way of getting about: he rolls, she drags
TUCK = {**reach('l', (-3.4, 11, -7.4), (-1, -.4, .2)), **reach('r', (3.4, 11, -7.4), (1, -.4, .2))}
keys(c, (0, 'smooth', G0, K0, ball_(), legs()),
     (.07, 'out_quad', ball_((14, 0, 0), (0, -.6, 1)), hold((0, -.6, 2)), gface(brow=(9, 0, 0), lift=-.5, shut=.5), {'g_body': (0, 0, 0)}, body_((-24, 0, 0), (0, -5, -7)), sail((-10, 0, 0)), wings(-34, -30), eyes(0, .3, 1.1, .7, 14, 1), mouth(1, 1.6), legs((-20, -20), (-20, -20))),
     (.20, 'linear', ball_((-150, 0, 6), (0, 1.8, 0)), TUCK, legs((100, -60), (90, -70))),
     (.36, 'linear', ball_((-335, 0, -4), (0, 1.2, 0)), TUCK, gface(brow=(9, 0, 0), lift=-.5, shut=1), body_((-30, 0, 8), (0, -7, -10)), wings(-40, -34), legs((80, -60), (80, -60))),
     (.42, 'out_quad', ball_((-374, 0, 0), (0, -.9, 0)), hold((0, -1.4, 0)), gface(brow=(4, 0, -4), lift=0, x=.8, shut=0), body_((8, 0, -4), (0, 1, 1)), sail((6, 0, 0)), wings(16, 14), legs((-8, 6), (-8, 6))),
     (.4999, 'in_out_sine', ball_((-360, 0, 0)), G0, K0, legs()))
c.key(.5, ball_(), 'hold')


# ================================================================ attacks
c = m.clip('primary', .18)                                              # she never looks when she shoots
c.mark('fire', .045)
keys(c, (0, 'linear', sail(), wings(0, 0), eyes(), mouth(), lids(0)),
     (.045, 'out_quart', sail((-15, 9, 0), (-1.5, .4, -5)), wings(18, 10, 84, 62), eyes(0, 0, 1, 1, 8, -.6), mouth(.8, .5), lids(1)),
     (.09, 'smooth', sail((-10, 5, 0), (-.8, .3, -2.6)), wings(8, 10, 46, 66), lids(1)),
     (.18, 'in_out_sine', sail(), wings(0, 0), eyes(), mouth(), lids(0)))
c.key(.05, bend(-14, -16, -8), 'out_cubic').key(.18, bend(), 'in_out_sine')

c = m.clip('primary_2', .5)                                             # from the clouds: the whole kite is a bow
c.mark('fire', .22)
AIMF = {**eyes(.2, .1, 1.02, .8, -12, -.8, brow_r=-22), **mouth(.7, .6)}
keys(c, (0, 'smooth', sail(), wings(0, 0), eyes(), mouth(), lids(0), bend()),
     (.13, 'out_cubic', sail((22, 0, 0), (0, 1, 7)), wings(-46, -40), AIMF, lids(.35, 1), bend(38, 46, 26)),
     (.195, 'linear', sail((25, 0, 0), (0, 1.2, 8)), wings(-52, -46), AIMF, lids(.35, 1), bend(42, 50, 28)),
     (.235, 'in_quad', sail((-34, 0, 0), (0, -.5, -12)), wings(58, 44), SCARED_EYES, lids(0), bend(-40, -46, -26)),
     (.31, 'out_cubic', sail((10, 0, -4), (0, 1.6, 5)), wings(-24, -26), SCARED_EYES, bend(16, 20, 10)),
     (.39, 'smooth', sail((-5, 0, 2), (0, 0, -1)), wings(9, 12), eyes(0, -.4, 1.1, .7, 12, 1), mouth(.8, 1.3), bend(-7, -8, -4)),
     (.5, 'in_out_sine', sail(), wings(0, 0), eyes(), mouth(), lids(0), bend()))
c.shake('k_sail', (2, 0, 3), freq=18, start=.09, end=.23, decay=.4)
keys(c, (0, 'smooth', hold(), gface()), (.18, 'out_cubic', hold((0, .9, 1.2), (6, 0, 0)), gface(brow=(-4, 0, 3), lift=.5, y=.8)), (.25, 'in_quart', hold((0, -.4, -2.6), (-14, 0, 0)), gface(brow=(6, 0, 0), lift=-.3, shut=1)),
     (.5, 'in_out_sine', hold(), gface()))

c = m.clip('secondary', .4)                                             # hug me, now
c.mark('hug', .15)
HUG = {**body_((0, 0, 0), (0, -23, 0.5)), **sail((-49, 0, 0)), **wings(76, 34), **bend(-26, -16, -10), **eyes(0, 0, 1, 1, 12, .6), **mouth(1.3, .6), **lids(1)}
keys(c, (0, 'smooth', K0, lids(0), bend(), {'g_body': dict(rot=(0, 0, 0), scale=1)}, gface(), hold()),
     (.05, 'out_quad', body_((6, 0, 0), (0, 3, 1)), sail((10, 0, 0)), wings(-34, -30), SCARED_EYES, lids(0), gface(brow=(-6, 0, 3), lift=.7, y=.9), hold((0, .8, 0))),
     (.15, 'in_quad', HUG, {'g_body': dict(rot=(-3, 0, 0), scale=(1.1, .84, 1.1))}, gface(brow=(12, 0, 0), lift=-.8, shut=.4, jaw=9), hold((0, -4, .5))),
     (.20, 'out_quad', HUG, wings(92, 46), {'g_body': dict(rot=(0, 0, 0), scale=(.96, 1.05, .96))}, gface(brow=(8, 0, 6), lift=-.4, shut=0, y=.9), hold((0, -2.8, .5))),
     (.27, 'smooth', HUG, wings(88, 40), {'g_body': dict(rot=(0, 0, 3), scale=1)}, gface(brow=(6, 0, 7), lift=-.4, y=.9, x=.4), hold((0, -3, .5))),
     (.4, 'in_out_cubic', K0, lids(0), bend(), {'g_body': dict(rot=(0, 0, 0), scale=1)}, gface(), hold()))

c = m.clip('reload', 1.2)                                               # he reels in, she gets a grip on herself
for i, t in enumerate((.12, .42, .72)):
    keys(c, (t, 'smooth', hold((0, 1.2, .8), (0, 0, 7 - 14 * (i % 2))), {'g_body': (4, 0, 0)}, gface(brow=(-2, 0, 0), y=.7), body_((2, 0, 0), (0, .5 - i * .5, 0))),
         (t + .15, 'in_out_cubic', hold((0, -2.6, -1.4), (0, 0, -7 + 14 * (i % 2))), {'g_body': (-8, 0, 3 - 6 * (i % 2))}, gface(brow=(7, 0, 0), lift=-.4, y=.5, jaw=7), body_((-6, 0, 4 - 8 * (i % 2)), (0, -3.2, -.5))))
c.key(1.2, 'rest', 'in_out_sine')
c.rot('g_bar', [(0, (0, 0, 0)), (.12, (0, 0, 0)), (.42, (-120, 0, 0), 'in_out_sine'), (.72, (-240, 0, 0), 'in_out_sine'), (1.02, (-360, 0, 0), 'in_out_sine'), (1.1999, (-360, 0, 0)), (1.2, (0, 0, 0), 'hold')])
keys(c, (0, 'smooth', wings(0, 0), eyes(), mouth(), lids(0), sail()), (.2, 'out_cubic', wings(108, 40), eyes(0, -.6, 1, .8, 12, .6), mouth(.8, 1)), (.36, 'smooth', wings(70, 20), lids(1)), (.52, 'smooth', wings(112, 44), lids(1)), (.68, 'smooth', wings(66, 18), lids(1), mouth(.6, .5)),
     (.92, 'in_out_cubic', wings(-30, -22), eyes(0, 0, 1, 1, 2, .8), mouth(.6, 1.7), lids(1), sail((8, 0, 0), (0, 1.6, 0), (1.05, 1.05, 1))), (1.05, 'out_cubic', wings(8, 6), mouth(1.3, .5), sail((-3, 0, 0), (0, -.6, 0), (.98, .98, 1)), lids(0)), (1.2, 'in_out_sine', wings(0, 0), eyes(), mouth(), lids(0), sail((0, 0, 0), (0, 0, 0), (1, 1, 1))))

c = m.clip('a1', .7)                                                    # the winder flies to a friend, the kite has no say in it
c.mark('fire', .27)
W1 = {**reach('r', (10.5, 15, 7.0), (.6, .2, -.6), (60, 0, -20)), **reach('l', (-8.4, 13.5, -8.5), (-1, .2, 0))}
W2 = {**reach('r', (2.4, 15.5, -11.5), (1, .1, .2), (-60, 0, 10)), **reach('l', (-9.6, 7.0, 2.0), (-.6, -.2, .8))}
keys(c, (0, 'smooth', hold(), gface(), {'g_body': (0, 0, 0)}, body_(), sail(), wings(0, 0), eyes(), mouth()),
     (.17, 'out_cubic', W1, {'g_body': (12, -44, 6)}, gface(brow=(-2, 0, -6), lift=.2, x=-.8, jaw=4), body_((8, 0, -8), (4, -2, 6)), wings(-12, -10, 40, 30), eyes(.6, -1, 1.1, .7, 12, 1), mouth(.8, 1.4)),
     (.215, 'linear', W1, {'g_body': (13, -48, 7)}, gface(brow=(4, 0, -6), lift=-.2, x=-.8, jaw=6)),
     (.28, 'in_quad', W2, {'g_body': (-18, 36, -6)}, gface(brow=(9, 0, 0), lift=-.5, jaw=14), body_((-22, 0, 8), (-2, 2, -10)), wings(-36, -30), SCARED_EYES),
     (.40, 'out_cubic', W2, {'g_body': (-12, 26, -4)}, gface(brow=(-4, 0, 3), lift=.5, jaw=0), body_((-10, 0, 4), (0, 3, -6)), wings(-20, -18), SCARED_EYES),
     (.7, 'in_out_sine', G0, body_(), sail(), wings(0, 0), eyes(), mouth()))
c.scale('g_bar', [(0, 1), (.275, 1), (.28, .02, 'hold'), (.6999, .02), (.7, .02)])

c = m.clip('carried', 3.6, loop=True)                                   # nobody pulls on him. he hates how nice the view must be
FOLD = {**reach('l', (1.4, 4.7, -7.9), (-1, .1, .5), (0, 30, 0)), **reach('r', (-1.2, 3.5, -7.7), (1, .1, .5), (0, -30, 0))}
SIT = {**FOLD, **ball_((0, 0, 0), (0, -2.9, 0)), 'g_bar': dict(scale=.02)}
c.key(0, {**SIT, 'g_body': dict(rot=(-3, 0, 0)), **gface(brow=(6, 0, 0), lift=-.2)})
c.sway('g_ball', 'y', .18, 1.8, channel='pos').sway('g_body', 'z', 2.5, 3.6).sway('g_body', 'y', 4, 3.6, phase=.3)
c.key(0, legs((84, -6), (84, -6), (0, 0), 9)).key(0, {'g_thigh_' + s: dict(pos=(0, -.8, -4.2)) for s in 'lr'})
c.sway('g_shin_l', 'x', 30, .9, bias=-22).sway('g_shin_r', 'x', 30, .9, phase=.5, bias=-22).sway('g_foot_l', 'x', 12, .9, phase=.15).sway('g_foot_r', 'x', 12, .9, phase=.65)
keys(c, (0, 'smooth', gface(brow=(6, 0, 0), lift=-.2, x=-.8)), (.9, 'smooth', gface(brow=(6, 0, 0), lift=-.2, x=-.8)), (1.1, 'out_cubic', gface(brow=(-6, 0, 4), lift=.8, x=.3, y=1)), (2.1, 'smooth', gface(brow=(-7, 0, 4), lift=.9, x=.3, y=1)),
     (2.35, 'in_cubic', gface(brow=(9, 0, 0), lift=-.5, y=-.5, jaw=8)), (2.6, 'out_cubic', gface(brow=(8, 0, -4), lift=-.4, x=.9, jaw=0)), (3.3, 'smooth', gface(brow=(7, 0, -3), lift=-.3, x=.9)))
c.rot('g_body', [(0, (-3, 0, 0)), (.9, (-3, 0, 0)), (1.15, (9, 0, 0), 'out_cubic'), (2.1, (10, 0, 0)), (2.4, (-7, 0, 0), 'in_out_cubic'), (3.2, (-4, 0, 0))])
gblink(c, .5, 1.6, 3.1)

c = m.clip('a2', .6)                                                    # LECE!  she is the sling, he is delighted
c.mark('fire', .40)
STRETCH = hold((0, -.6, 9.5), (-30, 0, 0))
keys(c, (0, 'smooth', G0, K0, ball_(), legs(), bend(), lids(0)),
     (.16, 'out_cubic', body_((10, 0, 0), (0, -17, 15)), sail((26, 0, 0)), wings(-40, -36), eyes(0, -.3, 1, .9, -14, -.6), mouth(.8, .6), bend(24, 30, 14), ball_((14, 0, 0), (0, -1.6, 2.0)), STRETCH, {'g_body': dict(rot=(4, 0, 0), scale=(1.06, .9, 1.06))}, gface(brow=(-6, 0, 0), lift=.8, y=.2, grin=1), legs((26, -44), (26, -44), (18, 18))),
     (.34, 'linear', body_((14, 0, 0), (0, -19, 19)), sail((32, 0, 0)), wings(-54, -48), eyes(0, -.3, 1, .8, -18, -.9), mouth(.7, .5), bend(32, 40, 18), ball_((20, 0, 0), (0, -2.1, 3.0)), STRETCH, {'g_body': dict(rot=(6, 0, 0), scale=(1.12, .82, 1.12))}, gface(brow=(-8, 0, 0), lift=1.0, y=.3, grin=1), legs((34, -56), (34, -56), (22, 22))),
     (.41, 'in_quart', body_((-46, 0, 0), (0, 4, -16)), sail((-24, 0, 0)), wings(40, 34), SCARED_EYES, bend(-30, -36, -16), ball_((-34, 0, 0), (0, 5, -7)), reach('r', (12.5, 13.5, -4), (.3, .2, 1)), reach('l', (-12.5, 13.5, -4), (-.3, .2, 1)), {'g_body': dict(rot=(0, 0, 0), scale=(.86, 1.26, .86))}, gface(brow=(-10, 0, 0), lift=1.2, grin=1, y=.6), legs((-60, -10), (-70, -14), (-30, -30), 6)),
     (.6, 'out_cubic', body_((26, 0, 0), (0, -6, 12)), sail(), wings(140, 38, 128, 36), SCARED_EYES, bend(10, 10, 0), ball_((-24, 0, 0), (0, 2, 0)), reach('r', (16, 11.5, .5), (0, -1, .3)), reach('l', (-16, 11.5, .5), (0, -1, .3)), {'g_body': dict(rot=(0, 0, 0), scale=(1, 1, 1))}, gface(brow=(-8, 0, 0), lift=1.2, grin=1, happy=1), legs((-74, -14), (-80, -10), (-34, -34), 7)))
c.shake('g_ball', (0, 0, 2.5), freq=17, start=.2, end=.4, decay=.3)
c.shake('k_sail', (0, 0, 3), freq=15, start=.2, end=.4, decay=.3)

c = m.clip('gruda_fly', 1.2, loop=True)                                 # the best seven tenths of a second in the match
c.key(0, {**ball_((-24, 0, 0), (0, 2, 0)), **reach('r', (16, 11.5, .5), (0, -1, .3)), **reach('l', (-16, 11.5, .5), (0, -1, .3)), 'g_body': (0, 0, 0), **gface(brow=(-8, 0, 0), lift=1.2, grin=1, happy=1),
          **legs((-74, -14), (-80, -10), (-34, -34), 7), **body_((26, 0, 0), (0, -6, 12)), **sail(), **wings(140, 38, 128, 36), **SCARED_EYES, **lids(0)})
c.sway('g_ball', 'z', 9, 1.2).sway('g_ball', 'y', .8, .6, channel='pos').sway('g_ball', 'x', 4, 1.2, phase=.25)
c.sway('g_arm_l', 'z', 14, .6).sway('g_arm_r', 'z', -14, .6).sway('g_fore_l', 'z', 10, .6, phase=.15).sway('g_fore_r', 'z', -10, .6, phase=.15)
c.sway('g_thigh_l', 'x', 9, .3).sway('g_thigh_r', 'x', 9, .3, phase=.5).sway('g_foot_l', 'x', 12, .3, phase=.2).sway('g_foot_r', 'x', 12, .3, phase=.7)
flutter(c, 1.8, .2, 1.4, .3)
c.sway('k_sail', 'z', 7, .6).sway('k_sail', 'x', 5, .3).sway('k_body', 'x', 1.4, .6, channel='pos')
for s in 'lr':
    c.rot(TAIL[s][0], {0: (-18, 0, 0)})

c = m.clip('a3', .5)                                                    # one enormous flap
c.mark('hit', .22)
keys(c, (0, 'smooth', sail(), wings(0, 0), eyes(), mouth(), lids(0), bend(), {'g_body': (0, 0, 0)}, hold(), gface()),
     (.14, 'out_cubic', sail((20, 0, 0), (0, 3, 8), (.94, 1.08, 1)), wings(-78, -44), eyes(0, 0, 1, .9, -14, .2), mouth(.6, .5), lids(0), bend(34, 40, 30), {'g_body': (6, 0, 0)}, hold((0, 1.2, 1)), gface(brow=(-4, 0, 3), lift=.6, y=.8)),
     (.185, 'linear', sail((22, 0, 0), (0, 3.4, 9), (.93, 1.09, 1)), wings(-84, -48), bend(36, 44, 32)),
     (.235, 'in_quad', sail((-38, 0, 0), (0, -2, -13), (1.1, .95, 1)), wings(96, 26), eyes(0, 0, 1, 1, -8, 0), mouth(1.3, 2.1), lids(1), bend(-44, -56, -36), {'g_body': (15, 0, 0)}, hold((0, .6, -3.6), (-14, 0, 0)), gface(brow=(10, 0, 0), lift=-.6, shut=1, jaw=10)),
     (.33, 'out_cubic', sail((8, 0, 0), (0, 1, 3), (1, 1, 1)), wings(-20, -24), eyes(0, 0, 1.05, .9, 4, .6), mouth(1, 1.3), lids(0), bend(18, 20, 12), {'g_body': (8, 0, 0)}, hold((0, 0, -1)), gface(brow=(-3, 0, 2), lift=.4, y=.7)),
     (.5, 'in_out_sine', sail((0, 0, 0), (0, 0, 0), (1, 1, 1)), wings(0, 0), eyes(), mouth(), lids(0), bend(), {'g_body': (0, 0, 0)}, hold(), gface()))
