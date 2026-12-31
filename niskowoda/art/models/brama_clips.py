"""Clips of the gate, executed by brama.py (all names come from there)."""
SEAS = [(i, n) for i in (1, 2, 3) for n in 'lr']
SIDES = (('l', -1), ('r', 1))


def sea(c, amp, period):
    for i, n in SEAS:
        c.sway('sea%d_%s' % (i, n), 'x', 1.7 * amp, period, phase=.33 * i, channel='pos').sway('sea%d_%s' % (i, n), 'y', .9 * amp, period, phase=.33 * i + .25, channel='pos')


def lids(c, keys):
    """Eyelids: 1 = shut, .1 = wide open. keys = [(time, value of its left lid, value of its right lid, ease)]"""
    for j, n in enumerate('lr'):
        c.scale('lid_' + n, [(t, (1, v[j], 1), e) for t, *v, e in keys])


# idle 8 s: the sheet-metal sea runs on its rails, a ship rolls, a fish leaps, and the moon looks out of one eye who is there
c = m.clip('idle', 8.0, loop=True)
gone(c, 'rubble')
sea(c, 1, 4.0)
c.sway('ship', 'z', 7, 4.0, phase=.2).sway('ship', 'y', 1.4, 4.0, channel='pos')
c.pos('fish', [(0, (0, 0, 0)), (4.9, (0, 0, 0)), (5.35, (3, 17, 0), 'out_quad'), (5.85, (8, 0, 0), 'in_quad'), (6.4, (0, -3, 0)), (8.0, (0, 0, 0))])
c.rot('fish', [(0, (0, 0, 0)), (4.9, (0, 0, -40)), (5.35, (0, 0, -2), 'linear'), (5.85, (0, 0, 42), 'linear'), (6.6, (0, 0, 0)), (8.0, (0, 0, 0))])
lids(c, [(0, 1, 1, 'smooth'), (1.9, 1, 1, 'smooth'), (2.15, 1, .35, 'out_quad'), (2.5, 1, .30, 'smooth'), (2.62, 1, .75, 'in_quad'), (2.74, 1, .22, 'out_quad'), (3.5, 1, .25, 'smooth'), (4.2, 1, 1, 'in_out_sine'), (8.0, 1, 1, 'smooth')])
for n, s in SIDES:
    c.pos('moon_' + n, [(0, (0, 0, 0)), (4.0, (0, .5, 0)), (8.0, (0, 0, 0))])
    c.rot('gear_' + n, [(0, (0, 0, 0))] + [(t + d, (0, 0, a * s), e) for t, a0, a1 in ((1, 0, 15), (3, 15, 30), (5, 30, 15), (7, 15, 0)) for d, a, e in ((0, a0, 'smooth'), (.16, a1, 'out_back'))])
    c.rot('gear2_' + n, [(0, (0, 0, 0))] + [(t + d, (0, 0, -2 * a * s), e) for t, a0, a1 in ((1, 0, 15), (3, 15, 30), (5, 30, 15), (7, 15, 0)) for d, a, e in ((0, a0, 'smooth'), (.16, a1, 'out_back'))])
    c.sway('leaf_' + n, 'y', .25, 4.0, phase=.5 * (s > 0))
    c.sway('chime_' + n, 'z', 2.5, 8 / 3, phase=.2 * s)
m.clip_from('run', 'idle')

# open: a loop that holds the finished pose. Weight 0..1 = how far the gate stands open (aux[0])
c = m.clip('open', 4.0, loop=True)
for n, s in SIDES:
    c.rot('leaf_' + n, {0: (0, 100 * s, 0)}).sway('leaf_' + n, 'y', .4, 4.0)
    c.pos('bolt_' + n, {0: (0, 7, 0)})
    c.rot('gear_' + n, {0: (0, 0, 180 * s)}).rot('gear2_' + n, {0: (0, 0, -360 * s)})
c.pos('bar', {0: (26, 0, 0)})
lids(c, [(0, .22, .22, 'smooth'), (2.9, .22, .22, 'smooth'), (3.0, 1, 1, 'out_quad'), (3.12, .22, .22, 'smooth'), (4.0, .22, .22, 'smooth')])

# attack 0.9 s: a stranger is pushed back. The eyes fly open, the sea jumps, both leaves strike against the stop
c = m.clip('attack', .9)
lids(c, [(0, 1, 1, 'smooth'), (.05, .08, .08, 'out_quart'), (.55, .10, .10, 'smooth'), (.9, 1, 1, 'in_out_sine')])
for n, s in SIDES:
    c.rot('leaf_' + n, [(0, (0, 0, 0)), (.05, (0, -4 * s, 0), 'out_quart'), (.12, (0, 1.6 * s, 0), 'in_quad'), (.2, (0, -1 * s, 0)), (.3, (0, 0, 0)), (.9, (0, 0, 0))])
    c.pos('moon_' + n, [(0, (0, 0, 0)), (.05, (0, 0, -2.4), 'out_quart'), (.3, (0, 0, 0), 'out_back'), (.9, (0, 0, 0))])
    c.rot('chime_' + n, [(0, (0, 0, 0)), (.06, (22, 0, 16 * s), 'out_quart'), (.24, (-16, 0, -10 * s)), (.45, (9, 0, 6 * s)), (.68, (-4, 0, -2 * s)), (.9, (0, 0, 0))])
for i, n in SEAS:
    c.pos('sea%d_%s' % (i, n), [(0, (0, 0, 0)), (.04 + .03 * i, (0, 3 + i, 0), 'out_quart'), (.22 + .04 * i, (0, -1, 0), 'in_quad'), (.5, (0, .6, 0)), (.9, (0, 0, 0))])
c.rot('ship', [(0, (0, 0, 0)), (.1, (0, 0, -22), 'out_quart'), (.35, (0, 0, 14)), (.6, (0, 0, -6)), (.9, (0, 0, 0))])
c.pos('header', [(0, (0, 0, 0)), (.06, (0, 1, 0), 'out_quart'), (.16, (0, 0, 0), 'in_quad'), (.9, (0, 0, 0))])
c.mark('push', .05).mark('slam', .12)
m.clip_from('attack_2', 'attack')

c = m.clip('hit', .5)
for n, s in SIDES:
    c.rot('leaf_' + n, [(0, (0, 0, 0)), (.05, (0, 2.4 * s, 0), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])
    c.pos('moon_' + n, [(0, (0, 0, 0)), (.05, (0, 0, 1.4), 'out_quart'), (.5, (0, 0, 0), 'out_back')])
    c.rot('chime_' + n, [(0, (0, 0, 0)), (.07, (-10, 0, 8 * s), 'out_quart'), (.25, (7, 0, -4 * s)), (.5, (0, 0, 0))])
lids(c, [(0, 1, 1, 'smooth'), (.06, .45, .6, 'out_quart'), (.2, .5, .7, 'smooth'), (.5, 1, 1, 'in_out_sine')])
c.rot('crest', [(0, (0, 0, 0)), (.06, (-1.2, 0, 0), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])

# death 3.2 s: the moon wakes, the bar bursts, the leaves are thrown open and torn from their pintles, the lintel comes down last
c = m.clip('death', 3.2)
lids(c, [(0, 1, 1, 'smooth'), (.05, .08, .08, 'out_quart'), (1.7, .08, .08, 'smooth'), (2.5, .5, .45, 'in_out_sine'), (3.0, 1, 1, 'in_out_sine')])
for n, s in SIDES:
    c.rot('leaf_' + n, [(0, (0, 0, 0)), (.06, (0, 6 * s, 0), 'out_quart'), (.26, (0, 2 * s, 0)), (.36, (0, 11 * s, 0), 'out_quart'), (.44, (0, 10 * s, 0)), (.72, (0, 82 * s, 0), 'in_quad')])
    c.pos('bolt_' + n, [(0, (0, 0, 0)), (.36, (0, 0, 0)), (.44, (0, 9, 0), 'out_quart')])
    c.rot('gear_' + n, [(0, (0, 0, 0)), (.36, (0, 0, 0)), (1.6, (0, 0, 640 * s), 'out_quad')])
    c.rot('post_' + n, [(0, (0, 0, 0)), (1.25, (0, 0, 0)), (1.8, (5, 0, 5 * s), 'in_quad')])
    c.pos('post_' + n, [(0, (0, 0, 0)), (1.25, (0, 0, 0)), (1.35, (0, 1, 0)), (1.9, (0, -34, 0), 'in_quad')])
for i, n in SEAS:
    c.pos('sea%d_%s' % (i, n), [(0, (0, 0, 0)), (.06, (0, 4, 0), 'out_quart'), (.3, (0, -2, 0)), (.5, (0, 0, 0)), (1.6, (0, 0, 0)), (1.9, (0, -1.5 * i, 0), 'in_quad')])
c.scale('rubble', [(0, 0), (1.2, 0, 'linear'), (1.7, (1.05, 1.15, 1.05), 'out_quad'), (2.0, 1, 'in_out_sine')])
tumble(c, 'bar', .36, 1.0, (10, 4, 52), (12, 60, 8), mid=(0, 29, 7), up=12, hop=3, rock=6)
tumble(c, 'leaf_l', .72, 1.30, (-24, 6, 58), (86, 7, 0), mid=(-28, 50, 0), hop=2.5, rock=3)
tumble(c, 'leaf_r', .80, 1.52, (22, 11, 54), (79, -17, -3), mid=(28, 50, 0), hop=3, rock=4)
tumble(c, 'postu_l', 1.30, 1.85, (-54, 8, 24), (82, 14, 5), mid=(-65, 74, 0), hop=1.4, rock=3)
tumble(c, 'postu_r', 1.42, 2.0, (56, 9, 20), (78, -22, -6), mid=(65, 74, 0), hop=1.4, rock=3)
c.rot('header', [(0, (0, 0, 0)), (.36, (0, 0, 0)), (.42, (0, 0, .8), 'out_quart'), (1.0, (0, 0, -.6)), (1.45, (3, 0, -3), 'in_quad')])
tumble(c, 'header', 1.45, 1.95, (3, 9, -4), (7, 6, -4), mid=(0, 106, 0), hop=1.6, rock=2)
tumble(c, 'crest', 1.25, 1.88, (-8, 10, -34), (-74, -11, 0), mid=(0, 118, -12), hop=2.5, rock=5)
c.mark('crack', .06).mark('break', .36).mark('impact', 1.30).mark('impact', 1.52).mark('dust', 1.5).mark('impact', 1.95).mark('sleep', 2.9)

# spawn 2.0 s: posts grow, the lintel drops on them, the leaves swing shut and the moon falls asleep
c = m.clip('spawn', 2.0)
for n, s in SIDES:
    d = .08 * (s > 0)
    c.pos('post_' + n, [(0, (0, -104, 0)), (d + .01, (0, -104, 0)), (d + .6, (0, 2, 0), 'out_cubic'), (d + .7, (0, 0, 0))])
    c.rot('leaf_' + n, [(0, (0, 100 * s, 0)), (.9, (0, 100 * s, 0)), (1.42, (0, -2.5 * s, 0), 'in_out_cubic'), (1.55, (0, 1 * s, 0)), (1.7, (0, 0, 0))])
    c.pos('leaf_' + n, [(0, (0, -106, 0)), (.15, (0, -106, 0)), (.8, (0, 1, 0), 'out_cubic'), (.9, (0, 0, 0))])
c.pos('header', [(0, (0, 26, 0)), (.55, (0, 22, 0)), (.86, (0, 0, 0), 'in_quad'), (.94, (0, 2.4, 0), 'out_quad'), (1.03, (0, 0, 0), 'in_quad')])
c.scale('header', [(0, 0), (.3, 0, 'linear'), (.55, 1, 'out_back')])
c.pos('bar', [(0, (26, 0, 0)), (1.5, (26, 0, 0)), (1.75, (0, 0, 0), 'out_back')])
lids(c, [(0, .1, .1, 'smooth'), (1.42, .1, .1, 'smooth'), (1.6, .3, .3, 'smooth'), (1.95, 1, 1, 'in_out_sine')])
c.mark('slam', .86).mark('slam', 1.42)
