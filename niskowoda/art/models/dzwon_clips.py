"""Clips of the Great Bell, executed by dzwon.py (all names come from there)."""
from nk.anim import eulerb
CLOTHS = ('team_cloth', 'team_cloth_fr', 'team_cloth_bl', 'team_cloth_br')


def beat(c, times, k=1.0, end=1.0):
    """The heart of the bell: lub-dub."""
    q = [(0, 1)]
    for t in times:
        q += [(t, 1), (t + .10, 1 + .12 * k, 'out_quad'), (t + .28, 1.0), (t + .40, 1 + .07 * k, 'out_quad'), (t + .75, 1)]
    if end != 1:
        q += [(c.length, end, 'in_out_sine')]
    c.scale('heart', q)


def ripple_(c, *times):
    """Rings that run over the water in the basin."""
    q = [(0, 0.0)]
    for t in times:
        q += [(t, .02, 'linear'), (t + .01, (.15, 1, .15), 'linear'), (t + .55, (1.05, 1, 1.05), 'out_quad'), (t + .56, 0.0, 'linear')]
    c.scale('ripple', q)


def gust(c, t, a=16):
    """The stroke of the bell goes through the banners."""
    for i, n in enumerate(CLOTHS):
        d = t + .06 + .03 * i
        c.rot(n, [(0, (0, 0, 0)), (d, (0, 0, 0)), (d + .14, (a, 0, 0), 'out_quart'), (d + .5, (-a * .35, 0, 0)), (d + .95, (0, 0, 0))])


# idle 8 s: breathing swing, a double heart beat every 2 s, the crab goes for a walk, the gull looks round
c = m.clip('idle', 8.0, loop=True)
gone(c, 'rubble')
c.sway('bell', 'x', 1.3, 4.0)
beat(c, (.02, 2.0, 4.0, 6.0))
ripple_(c, .12, 4.1)
c.sway('water', 'y', .35, 4.0, channel='pos')
walk = [(0, (0, 0, 0)), (1.0, (0, 0, 0))] + [(1.0 + .16 * i, (-1.0 * i, .7 * (i % 2), .12 * i), 'linear') for i in range(1, 13)] + [(4.6, (-12, 0, 1.44))] + [(4.6 + .16 * i, (-12 + 1.0 * i, .7 * (i % 2), 1.44 - .12 * i), 'linear') for i in range(1, 13)] + [(8.0, (0, 0, 0))]
c.pos('crab', walk)
c.rot('crab', [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.0, (0, 30, 0)), (2.9, (0, 30, 0)), (3.1, (0, 0, 0)), (4.4, (0, 0, 0)), (4.6, (0, -30, 0)), (6.5, (0, -30, 0)), (6.7, (0, 0, 0)), (8.0, (0, 0, 0))])
c.sway('crab_bell', 'z', 5, .64)
c.rot('gull_head', [(0, (0, 0, 0)), (1.6, (0, 0, 0)), (1.75, (0, 50, 0), 'out_quart'), (2.9, (0, 50, 0)), (3.05, (12, -20, 0), 'out_quart'), (4.4, (12, -20, 0)), (4.6, (0, 0, 0)), (6.2, (0, 0, 18)), (7.2, (0, 0, 0)), (8.0, (0, 0, 0))])
m.clip_from('run', 'idle')

# attack 3.0 s: it is pulled back, swings through and the heart strikes the lip at .87, 1.36 and 2.05 s (measured with the spring)
c = m.clip('attack', 3.0)
c.rot('bell', [(0, (0, 0, 0)), (.50, (-17, 0, 0), 'in_out_sine'), (1.15, (18, 0, 0), 'in_out_sine'), (1.85, (-10, 0, 0), 'in_out_sine'), (2.45, (4, 0, 0), 'in_out_sine'), (3.0, (0, 0, 0), 'in_out_sine')])
ripple_(c, .87, 1.46, 2.05)
gust(c, .85)
c.pos('water', [(0, (0, 0, 0)), (.87, (0, 0, 0)), (.92, (0, 1.0, 0), 'out_quart'), (1.4, (0, -.4, 0)), (1.8, (0, 0, 0)), (3.0, (0, 0, 0))])
c.scale('heart', [(0, 1), (.86, 1), (.90, (1.18, 1.06, .80), 'out_quart'), (1.10, .97), (1.35, 1), (1.39, (1.12, 1.04, .86), 'out_quart'), (1.6, 1), (2.04, 1), (2.08, (1.07, 1.02, .92), 'out_quart'), (2.3, 1), (3.0, 1)])
c.pos('crab', [(0, (0, 0, 0)), (.87, (0, 0, 0)), (1.02, (0, 3, 0), 'out_quad'), (1.12, (0, -2.6, 2.4), 'in_quad'), (2.3, (0, -2.6, 2.4)), (2.8, (0, 0, 0)), (3.0, (0, 0, 0))])
c.pos('gull', [(0, (0, 0, 0)), (.87, (0, 0, 0)), (1.1, (0, 5, 0), 'out_quad'), (1.5, (0, 3, 0)), (1.8, (0, 0, 0)), (3.0, (0, 0, 0))])
for n, sg in (('gull_wing_l', -1), ('gull_wing_r', 1)):
    c.rot(n, [(0, (0, 0, 0)), (.87, (0, 0, 0))] + [(1.02 + .09 * i, (0, 0, sg * (110 if i % 2 == 0 else 50)), 'smooth') for i in range(8)] + [(1.95, (0, 0, 0)), (3.0, (0, 0, 0))])
c.mark('ring', .87).mark('ring', 1.36).mark('ring', 2.05)
m.clip_from('attack_2', 'attack')

c = m.clip('hit', .5)
c.rot('bell', [(0, (0, 0, 0)), (.05, (1.8, 0, 1.2), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
c.scale('heart', [(0, 1), (.06, .88, 'out_quart'), (.3, 1.05), (.5, 1)])


def lurch(c, L):
    """The blow that breaks it: the bell is thrown aside, the hoist jerks, water and banners jump, and the heart races."""
    c.rot('bell', [(0, (0, 0, 0)), (.08, (8, 0, 5), 'out_quart'), (.55, (-7, 0, -3), 'in_out_sine'), (1.15, (4, 0, 1.4), 'in_out_sine'), (1.75, (-2, 0, 0), 'in_out_sine'), (L, (0, 0, 0), 'in_out_sine')])
    c.pos('bell', [(0, (0, 0, 0)), (.06, (0, 1.6, 0), 'out_quart'), (.18, (0, -2.2, 0), 'in_quad'), (.34, (0, .8, 0)), (.5, (0, 0, 0)), (L, (0, 0, 0))])
    c.pos('ring', [(0, (0, 0, 0)), (.18, (0, 0, 0)), (.22, (0, -.9, 0), 'out_quart'), (.6, (0, 0, 0), 'out_back'), (L, (0, 0, 0))])
    c.pos('water', [(0, (0, 0, 0)), (.05, (0, 1.4, 0), 'out_quart'), (.4, (0, -.6, 0)), (.8, (0, 0, 0)), (L, (0, 0, 0))])
    c.pos('crab', [(0, (0, 0, 0)), (.08, (0, 4, 0), 'out_quad'), (.18, (0, -2.6, 2.4), 'in_quad'), (L - .5, (0, -2.6, 2.4)), (L - .1, (0, 0, 0)), (L, (0, 0, 0))])
    ripple_(c, .03, .75, 1.3)
    gust(c, 0, 12)
    beat(c, (.1, .85, 1.6), 1.5)
    c.mark('break', .05)


c = m.clip('crack', 2.4)
lurch(c, 2.4)
# crack_N: quarter N breaks off. Its lower half falls first, the upper half comes after it; then the lying shards of bone crackN take over
for k in (1, 2, 3):
    c = m.clip('crack_%d' % k, 2.6)
    lurch(c, 2.6)
    for (to, ro), mid, nm, t0, t1 in zip(REST[k], MID[k], ('lo', 'hi'), (.12, .26), (.72, .95)):
        bone, sh, sw = 'q%d_%s' % (k, nm), 'shard%d%s' % (k, 'a' if nm == 'lo' else 'b'), 1.6
        tumble(c, bone, t0, t1, to, ro, mid=mid, hop=3, rock=7)
        c.scale(bone, [(0, 1), (sw, 1), (sw + .01, 0, 'linear')])
        c.scale(sh, [(0, 0), (sw, 0), (sw + .01, 1, 'linear')])
    c.mark('impact', .72).mark('impact', .95)

# death 3.2 s: the hoist gives way, the bell drops into the basin and rolls on its back, the four waves break over it at last
c = m.clip('death', 3.2)
c.rot('bell', [(0, (0, 0, 0)), (.08, (9, 0, 5), 'out_quart'), (.34, (3, 0, 2))])
c.pos('ring', [(0, (0, 0, 0)), (.34, (0, 0, 0)), (.40, (0, 1, 0), 'out_quart')])
c.rot('hoist', [(0, (0, 0, 0)), (.06, (0, 14, 0), 'out_quart'), (.3, (0, -6, 0))])
tumble(c, 'bell', .34, .74, (0, 95, 3), (6, 3, 2), power=1, hop=2.5, rock=2)
tumble(c, 'bell', .86, 1.50, (5, 12.6, 14), (106, 0, -5), mid=(0, 62, 27), hop=2.6, rock=4)
c.rot('clapper', [(0, (0, 0, 0)), (.9, (0, 0, 0)), (1.9, (0, 0, 0)), (2.5, (-5, 0, 0)), (3.2, (-5, 0, 0))])
tumble(c, 'hoist', .34, 1.02, (-38, 15, -22), (96, 34, 0), mid=(0, 137, 0), hop=4, rock=9)
tumble(c, 'ring', .50, 1.16, (12, 17, -28), (11, 25, -7), hop=3, rock=6)
for i, (n, a) in enumerate(NAMES.items()):
    d = (0, .10, .26, .16)[i]
    c.rot('rib_' + n, [(0, (0, 0, 0)), (.40 + d, (0, 0, 0)), (.52 + d, (-2.5, 0, 0), 'out_quart'), (.95 + d, (-5, 0, 0)), (1.35 + d, (-9, 0, (4, -5, 3, -4)[i]), 'in_quad')])
    c.pos('rib_' + n, [(0, (0, 0, 0)), (1.30 + d, (0, 0, 0)), (1.75 + d, (0, -(44, 50, 47, 40)[i], 0), 'in_quad')])
    R = rot3((0, a + (6, -9, 4, -5)[i], 0)) @ rot3((0, 0, (84, 96, 97, 83)[i]))
    F = rot3((0, a, 0))
    tumble(c, 'ribu_' + n, .98 + d, 1.62 + d, tuple(F @ np.array([0, (17, 19, 16, 18)[i], -48])), tuple(eulerb(R[None])[0]), mid=(0, 104, -44), hop=2.2, rock=3)
for k in (1, 2, 3):                                                     # only seen when somebody destroys an unbroken bell
    for (to, ro), mid, nm, t0, t1 in zip(REST[k], MID[k], ('lo', 'hi'), (.40 + .1 * k, .50 + .1 * k), (1.0 + .1 * k, 1.15 + .1 * k)):
        tumble(c, 'q%d_%s' % (k, nm), t0, t1, to, ro, mid=mid, hop=3, rock=7)
    c.scale('scars%d' % k, [(0, 1), (.42, 1), (.46, 0, 'linear')])
c.pos('water', [(0, (0, 0, 0)), (.74, (0, 0, 0)), (.80, (0, 2, 0), 'out_quart'), (1.3, (0, -3, 0), 'in_quad')])
ripple_(c, .03, .74)
c.scale('rubble', [(0, 0), (1.45, 0, 'linear'), (1.95, (1.05, 1.1, 1.05), 'out_quad'), (2.2, 1, 'in_out_sine')])
beat(c, (.05, 1.75, 2.45), 1.6, .86)
c.pos('gull', [(0, (0, 0, 0)), (.05, (0, 0, 0)), (.9, (20, 60, -40), 'in_quad'), (1.3, (40, 95, -90), 'linear')])
c.scale('gull', [(0, 1), (1.1, 1), (1.3, 0, 'linear')])
for n, sg in (('gull_wing_l', -1), ('gull_wing_r', 1)):
    c.rot(n, [(0, (0, 0, 0))] + [(.05 + .08 * i, (0, 0, sg * (120 if i % 2 == 0 else 40)), 'smooth') for i in range(16)])
c.pos('crab', [(0, (0, 0, 0)), (.08, (0, 4, 0), 'out_quad'), (.2, (0, 0, 0), 'in_quad'), (1.2, (30, 0, -8), 'linear'), (1.6, (44, -8, -14), 'linear')])
c.scale('crab', [(0, 1), (1.5, 1), (1.6, 0, 'linear')])
c.mark('break', .05).mark('chain', .34).mark('ring', .74).mark('impact', 1.50).mark('impact', 1.62).mark('impact', 1.88).mark('dust', 1.7).mark('last_beat', 2.45)

# spawn 2.6 s: the waves rise out of the ground, and the hoist pulls the bell up out of the basin
c = m.clip('spawn', 2.6)
for i, (n, a) in enumerate(NAMES.items()):
    d = .07 * i
    c.pos('arm_' + n, [(0, (0, -150, 0)), (d + .01, (0, -150, 0)), (d + .85, (0, 3, 0), 'out_cubic'), (d + 1.0, (0, 0, 0))])
c.pos('ring', [(0, (0, -110, 0)), (.5, (0, -110, 0)), (1.35, (0, 2, 0), 'out_cubic'), (1.5, (0, 0, 0))])
c.scale('ring', [(0, 0), (.5, 0, 'linear'), (1.0, 1, 'out_quad')])
c.pos('hoist', [(0, (0, 0, 0)), (.9, (0, -60, 0)), (1.8, (0, 1, 0), 'in_out_cubic'), (1.95, (0, 0, 0))])
c.scale('hoist', [(0, 0), (.3, 0, 'linear'), (.6, 1, 'out_quad')])
c.pos('bell', [(0, (0, -118, 0)), (.9, (0, -118, 0)), (1.8, (0, 2.5, 0), 'in_out_cubic'), (1.98, (0, 0, 0))])
c.scale('bell', [(0, 0), (.85, 0, 'linear'), (1.25, 1, 'out_quad')])
c.rot('bell', [(0, (0, 0, 0)), (1.8, (0, 0, 0)), (2.0, (4, 0, 0)), (2.3, (-3, 0, 0)), (2.6, (0, 0, 0))])
beat(c, (1.85,), 1.6)
ripple_(c, .3, .9, 1.5)
c.scale('crab', [(0, 0), (2.0, 0, 'linear'), (2.3, 1, 'out_back')])
c.scale('gull', [(0, 0), (1.6, 0, 'linear'), (1.7, 1, 'linear')])
c.pos('gull', [(0, (-60, 60, 60)), (1.7, (-60, 60, 60)), (2.3, (0, 0, 0), 'out_quad')])
c.mark('ring', 2.05)
