"""Clips of the Great Bell, executed by dzwon.py (all names come from there)."""
c = m.clip('idle', 8.0, loop=True)
gone(c, 'rubble')
c.sway('bell', 'x', 1.3, 4.0)


def beat(c, times, k=1.0):
    q = [(0, 1)]
    for t in times:
        q += [(t, 1), (t + .10, 1 + .12 * k, 'out_quad'), (t + .28, 1.0), (t + .40, 1 + .07 * k, 'out_quad'), (t + .75, 1)]
    c.scale('heart', q)


beat(c, (.02, 2.0, 4.0, 6.0))
m.clip_from('run', 'idle')
c = m.clip('attack', 3.0)
c.rot('bell', [(0, (0, 0, 0)), (.55, (-15, 0, 0), 'in_out_sine'), (1.25, (16, 0, 0), 'in_out_sine'), (1.95, (-9, 0, 0), 'in_out_sine'), (2.5, (4, 0, 0), 'in_out_sine'), (3.0, (0, 0, 0), 'in_out_sine')])
c.mark('ring', .95)
m.clip_from('attack_2', 'attack')
c = m.clip('hit', .5)
c.rot('bell', [(0, (0, 0, 0)), (.05, (1.6, 0, 1.2), 'out_quart'), (.5, (0, 0, 0), 'out_elastic')])


def lurch(c, L):
    c.rot('bell', [(0, (0, 0, 0)), (.08, (7, 0, 4), 'out_quart'), (.55, (-6, 0, -2), 'in_out_sine'), (1.15, (4, 0, 1), 'in_out_sine'), (1.75, (-2, 0, 0), 'in_out_sine'), (L, (0, 0, 0), 'in_out_sine')])


c = m.clip('crack', 2.4)
lurch(c, 2.4)
for k in (1, 2, 3):
    c = m.clip('crack_%d' % k, 2.6)
    lurch(c, 2.6)
    for (to, ro), mid, nm, t0, t1 in zip(REST[k], MID[k], ('lo', 'hi'), (.12, .26), (.72, .95)):
        tumble(c, 'q%d_%s' % (k, nm), t0, t1, to, ro, mid=mid, hop=3, rock=7)
        c.scale('q%d_%s' % (k, nm), [(0, 1), (1.6 if nm == 'lo' else t1, 1), (1.61 if nm == 'lo' else t1 + .01, 0, 'linear')])
        c.scale('shard%d%s' % (k, 'a' if nm == 'lo' else 'b'), [(0, 0), (1.6 if nm == 'lo' else t1, 0), (1.61 if nm == 'lo' else t1 + .01, 1, 'linear')])
    c.mark('impact', .72).mark('impact', .95)
c = m.clip('death', 3.2)
c.pos('bell', [(0, (0, 0, 0)), (.3, (0, 0, 0)), (.7, (0, -20, 0), 'in_quad')])
c.scale('rubble', [(0, 0), (1.3, 0, 'linear'), (1.8, 1, 'out_quad')])
for n, a in NAMES.items():
    c.rot('rib_' + n, [(0, (0, 0, 0)), (.8, (0, 0, 0)), (1.6, (-80, 0, 0), 'in_quad')])
c = m.clip('spawn', 2.0)
c.pos('bell', [(0, (0, 60, 0)), (1.4, (0, 0, 0), 'out_bounce')])
