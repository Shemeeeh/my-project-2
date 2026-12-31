"""All of Bolko's clips. Imported by bolko.py, writes nothing when run alone."""
from bolko_lib import *

LL = ['thigh_l', 'shin_l', 'foot_l']
LR = ['thigh_r', 'shin_r', 'foot_r']
LIP_OUT = (0, -2.6, -3.6)
DEF = .35                                   # size of the resting bubble; code multiplies it: wanted / 0.35


def animate(m, hands):
    P = m.pose
    # ------------------------------------------------------------------------------------------------ faces
    PUFF = P('puff', {'cheek_l': dict(scale=(2.0, 1.75, 1.6), pos=(-.7, -.1, .2)), 'cheek_r': dict(scale=(2.0, 1.75, 1.6), pos=(.7, -.1, .2)),
                      'lips': dict(pos=LIP_OUT), 'jaw': (13, 0, -2), 'brow_l': dict(rot=(0, 0, -20), pos=(0, .5, 0)), 'brow_r': dict(rot=(0, 0, 16), pos=(0, .5, 0))})
    SPIT = P('spit', {'cheek_l': dict(scale=(.8, .9, .9), pos=(.3, 0, .2)), 'cheek_r': dict(scale=(.8, .9, .9), pos=(-.3, 0, .2)),
                      'lips': dict(pos=(0, -2.6, -4.4), scale=(.85, .85, 1.25)), 'jaw': (12, 0, -2), 'brow_l': dict(rot=(0, 0, 10), pos=(0, -.9, 0)),
                      'brow_r': dict(rot=(0, 0, -10), pos=(0, -.9, 0))})
    FACE = P('face', {'cheek_l': dict(scale=1, pos=0), 'cheek_r': dict(scale=1, pos=0), 'lips': dict(pos=0, scale=1), 'jaw': 0 * np.zeros(3),
                      'brow_l': dict(rot=0, pos=0), 'brow_r': dict(rot=0, pos=0)})
    AIM = P('aim', {'torso': (-12, 0, 4), 'neck': (18, 0, 0), 'head': (-9, -6, -7)})
    HOME = P('home', {'torso': (0, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0)})
    GRIP = dict(fing_l=(0, 0, 78), index_l=(0, 0, 66), thumb_l=(0, 0, 50))
    OPEN = dict(fing_l=(0, 0, -8), index_l=(-8, 0, -4), thumb_l=(-26, 0, 0))
    POINT = dict(fing_l=(0, 0, 100), index_l=(0, 0, -4), thumb_l=(0, 0, 40))
    FLAT = dict(fing_l=(0, 0, 0), index_l=(0, 0, 0), thumb_l=(0, 0, 0))

    def clip(name, L, loop=False, bubble=DEF):
        c = m.clip(name, L, loop)
        if bubble:
            c.scale('bubble', {0: bubble})
        return c

    def on(c):
        """All body keys are in: one-shots start from the bind pose where nothing else is said, and 'rest' must not blow up the bubble."""
        for (b, ch), k in c.keys.items():
            if b == 'bubble' and ch == 'scale' and all(np.ptp(v[0]) == 0 and v[0][0] in (DEF, 1.0) for v in k.values()):
                k.clear()
                k[0.] = (np.full(3, DEF), 'linear')
            elif not c.loop and k and min(k) > 0:
                k[0.] = (np.ones(3) if ch == 'scale' else np.zeros(3), 'linear')
        return hands.on(c)

    def blink(c, *ts):
        for t in ts:
            for s, k in (('l', 7.2), ('r', 6.6)):
                y = [(t, 1, 'linear'), (t + .05, (1, k, 1), 'out_quad'), (t + .10, (1, k, 1), 'linear'), (t + .19, 1, 'in_out_sine')]
                c.scale('lid_' + s, [q for q in y if q[0] <= c.length])

    def lids(c, keys):
        """(t, share shut, ease): 0 open, 1 shut."""
        for s, k in (('l', 7.2), ('r', 6.6)):
            c.scale('lid_' + s, [(t, (1, 1 + (k - 1) * a, 1), e) for t, a, e in keys])

    def eyes(c, keys):
        """(t, right, up, crossed, ease): where the pupils go, in units."""
        for s, d in (('l', 1), ('r', -1)):
            c.pos('pupil_' + s, [(t, (x + d * q, y, 0), e) for t, x, y, q, e in keys])

    def chatter(c, spans, seed=3, amp=1.0):
        """Syllables: an irregular flapping of the jaw inside the spans, with the tongue and a sideways grin."""
        rng = np.random.RandomState(seed)
        T, A, S = [0.], [0.], [0.]
        for a, b in spans:
            T.append(a), A.append(0), S.append(0)
            t = a
            while t < b - .12:
                o = rng.uniform(.5, 1.0) if rng.rand() > .18 else 1.25
                d = rng.uniform(.055, .10)
                T.append(t + d), A.append(o), S.append(rng.uniform(-1, 1))
                T.append(t + 2 * d), A.append(rng.uniform(-.5, .15)), S.append(rng.uniform(-1, 1))
                t += 2 * d + (rng.uniform(.05, .16) if rng.rand() > .75 else 0)
            T.append(b), A.append(0), S.append(0)
        T.append(c.length), A.append(0), S.append(0)
        f = lambda t: np.interp(t, T, A) * amp
        g = lambda t: np.interp(t, T, S) * amp
        c.add('jaw', lambda t: np.stack([-17 * f(t), 4 * g(t), 3 * g(t)], -1))
        c.add('tongue', lambda t: np.stack([14 * np.clip(f(t) - .5, 0, 1), 0 * t, 0 * t], -1))
        c.add('cheek_l', lambda t: np.stack([0 * t, -.25 * f(t), 0 * t], -1), 'pos')
        c.add('cheek_r', lambda t: np.stack([0 * t, -.25 * f(t), 0 * t], -1), 'pos')

    def flaps(c, k=1.0, bias=0.0):
        """The apron rides on the thighs instead of cutting through them. Call after the legs."""
        def lead(b):
            return lambda t: c.value(b, 'rot', t)[:, 0]
        l, r = lead('thigh_l'), lead('thigh_r')
        up = lambda f, t: np.maximum(f(t), -6) * k + bias
        c.add('apron_l1', lambda t: np.stack([np.maximum(up(l, t) * .95, up(r, t) * .45), 0 * t, 0 * t], -1))
        c.add('apron_l2', lambda t: np.stack([-.72 * np.maximum(up(l, t) * .95, up(r, t) * .45), 0 * t, 0 * t], -1))
        c.add('apron_r1', lambda t: np.stack([up(r, t), 0 * t, 0 * t], -1))

    def breathe(c, amp=.035, period=None, phase=0.):
        c.sway('chest_breath', 'z', amp, period, phase, channel='scale').sway('chest_breath', 'x', amp * .6, period, phase, channel='scale')

    def feet(c):
        c.plant(LL)
        c.plant(LR)

    # ================================================================================================ idle
    # beat 1: explains something with the free hand. beat 2: runs out of words, breathes in, is distracted by his own bubble
    c = clip('idle', 5.2, True)
    c.pos('hips', [(0, (0, 0, 0)), (1.3, (.9, -.35, .2)), (2.5, (.5, -.1, 0)), (3.6, (-.7, -.5, 0)), (4.4, (-.3, 0, 0))])
    c.rot('hips', [(0, (0, 0, 0)), (1.3, (0, -4, 3)), (3.6, (0, 5, -3))])
    c.rot('torso', [(0, (0, 0, 0)), (.55, (-9, 6, -2)), (1.5, (-6, -4, -4)), (2.3, (-3, 2, 0)), (2.95, (7, 2, 3)), (3.3, (5, 3, 3)), (3.8, (-3, 6, 2)), (4.6, (-1, 2, 0))])
    c.rot('neck', [(0, (0, 0, 0)), (.55, (6, 0, 0)), (2.95, (-4, 0, 0)), (3.8, (-4, 6, 0)), (4.7, (0, 0, 0))])
    c.rot('head', [(0, (0, 0, 0)), (.4, (6, -8, -4)), (.75, (-6, -10, -10)), (1.05, (4, -6, -6)), (1.4, (-4, 6, 2)), (1.75, (5, 2, -8)), (2.3, (0, -4, 0)),
                   (2.95, (12, -4, 2)), (3.35, (4, 10, 0)), (3.75, (-12, 20, 6), 'out_back'), (4.4, (-11, 19, 9)), (4.85, (0, 0, 0))])
    chatter(c, [(.15, 1.15), (1.35, 2.35), (4.55, 5.1)], seed=5)
    c.key(2.45, {'jaw': (0, 0, 0)}).key(2.9, {'jaw': (-14, 0, 0)}, 'out_quad').key(3.25, {'jaw': (8, 0, 0)}).key(4.4, {'jaw': (8, 0, 0)}).key(4.6, {'jaw': (0, 0, 0)})
    c.scale('chest_breath', [(0, 1), (.8, (1.02, 1, 1.03)), (2.3, (.98, 1, .95)), (2.95, (1.10, 1.04, 1.24)), (3.4, (1.08, 1.03, 1.18)), (4.2, (1, 1, 1))])
    c.pos('brow_l', [(0, 0), (.6, (0, .7, 0)), (1.2, 0), (1.5, (0, .8, 0)), (2.2, 0), (3.7, (0, .6, 0)), (4.5, 0)])
    c.pos('brow_r', [(0, 0), (.7, (0, .5, 0)), (1.2, 0), (3.7, (0, -.5, 0)), (4.5, 0)])
    eyes(c, [(0, 0, 0, 0, 'smooth'), (1.35, 0, 0, 0, 'linear'), (1.45, .4, .2, 0, 'out_quad'), (2.3, .4, .2, 0, 'linear'), (2.4, 0, .4, 0, 'out_quad'), (3.4, 0, .3, 0, 'linear'),
             (3.55, -.45, -.5, 0, 'out_quad'), (4.5, -.45, -.5, 0, 'linear'), (4.6, 0, 0, 0, 'out_quad')])
    blink(c, .95, 2.36, 3.42, 4.52)
    c.key(0, FLAT).key(.3, OPEN).key(1.5, OPEN).key(1.7, POINT).key(2.2, POINT).key(2.6, FLAT)
    h = on(c)
    h.left(0).left(.14, None, ease='linear')
    h.left(.5, (-9.6, 23.4, -7.6), (-.35, .45, -.8), (.55, .7, -.2), 'out_cubic')
    h.left(.85, (-11.2, 24.6, -7), (-.65, .55, -.5), (.4, .75, -.3)).left(1.15, (-8.6, 22.8, -8.6), (-.1, .4, -.9), (.6, .75, .1)).left(1.45, (-11, 25, -7), (-.6, .6, -.5), (.3, .7, -.5))
    h.left(1.75, (-8.2, 27, -8.4), (-.1, .95, -.3), (.8, -.1, -.5)).left(1.95, (-8, 25.6, -9), (-.1, .8, -.6), (.8, 0, -.5)).left(2.1, (-8.2, 27.2, -8.4), (-.1, .95, -.3), (.8, -.1, -.5))
    h.left(2.3, (-8.2, 26.6, -8.4), (-.1, .9, -.4), (.8, 0, -.5)).left(2.85, None)
    M0, y0, p0 = hands.rest_pipe
    h.pipe(0).pipe(1.2, (5.6, 28.4, -5.6), 33, -35).pipe(2.9, (5.8, 29.4, -5), 38, -30).pipe(3.7, (5.6, 28.6, -5.8), 40, -24).pipe(3.9, (5.6, 28.6, -5.8), 38, -29).pipe(4.1, (5.6, 28.6, -5.8), 40, -24)
    h.pipe(4.7)
    h.done()
    feet(c)
    flaps(c)

    # ================================================================================================ run: a pole vaulter who forgot the bar
    L = .56
    c = clip('run', L, True)
    c.sway('hips', 'y', 1.1, L / 2, phase=-.02, bias=-2.1, channel='pos').sway('hips', 'x', .5, L, phase=.3, channel='pos')
    c.sway('hips', 'z', 5, L, phase=.05).sway('hips', 'y', 9, L, phase=.27).sway('hips', 'x', 2, L / 2, bias=-8)
    c.sway('torso', 'y', 15, L, phase=.77, bias=0).sway('torso', 'z', 6, L, phase=.58, bias=2).sway('torso', 'x', 4, L / 2, phase=.2, bias=-15)
    c.sway('neck', 'x', 7, L / 2, phase=.42, bias=6).sway('head', 'y', 7, L, phase=.3).sway('head', 'x', 6, L / 2, phase=.56, bias=6).sway('head', 'z', 7, L, phase=.1)
    c.key(0, {'jaw': (-5, 0, 0), 'brow_l': dict(pos=(0, .6, 0)), 'brow_r': dict(pos=(0, .4, 0))})
    c.sway('jaw', 'x', 8, L / 2, phase=.5)
    c.sway('chest_breath', 'z', .05, L, channel='scale')
    c.key(0, dict(fing_l=(0, 0, 20), index_l=(0, 0, 6), thumb_l=(0, 0, 0)))
    h = on(c)
    h.pipe(0, (6.2, 20.6, 3.4), 13, 2)
    h.add('aim', lambda t: np.stack([5 * np.sin(2 * np.pi * (t / L - .55)), 4.5 * np.sin(2 * np.pi * (2 * t / L - .35)), 0 * t], -1))
    h.add('M', lambda t: np.stack([0 * t, .8 * np.sin(2 * np.pi * (2 * t / L - .25)), 1.6 * np.sin(2 * np.pi * (t / L - .3))], -1))
    h.pole_r(0, (1, .1, .8))
    h.left(0, (-9.6, 21.5, 8.5), (-.5, -.35, .75), (.7, -.5, 0), pole=(-1, .1, .9)).left(L * .27, (-8.6, 20.4, -4), (-.4, -.75, -.3), (.8, -.2, -.3), 'in_out_sine', pole=(-1, -.2, .6))
    h.left(L * .52, (-5.4, 28.2, -12), (-.3, .75, -.55), (.7, .3, -.4), 'in_out_sine', pole=(-1, -.6, .1)).left(L * .76, (-9.4, 23.6, -3), (-.75, .1, -.4), (.5, -.6, -.4), 'in_out_sine', pole=(-1, .1, .5))
    h.done()
    c.step(LL, phase=0, duty=.34, lift=8, toe=30, bend=(35, -55))
    c.step(LR, phase=.5, duty=.34, lift=8, toe=30, bend=(35, -55))
    flaps(c, .9, 2)
    c.mark('step', L * .02).mark('step', L * .52)

    # ================================================================================================ run back: bum first, pipe up like a tightrope walker's pole
    L = .60
    c = clip('run_back', L, True)
    c.sway('hips', 'y', .9, L / 2, phase=.05, bias=-2.6, channel='pos').sway('hips', 'z', 6, L, phase=.05).sway('hips', 'y', 7, L, phase=.75)
    c.key(0, {'hips': dict(rot=(-14, 0, 0), pos=(0, 0, 1.6))})
    c.sway('torso', 'y', 8, L, phase=.25).sway('torso', 'z', 7, L, phase=.6, bias=3).sway('torso', 'x', 3, L / 2, phase=.3, bias=2)
    c.sway('neck', 'x', 5, L / 2, phase=.5, bias=4).sway('head', 'x', 4, L / 2, phase=.6, bias=5).sway('head', 'z', 6, L, phase=.2)
    c.key(0, {'jaw': (-3, 0, 0), 'brow_l': dict(rot=(0, 0, -16), pos=(0, .7, 0)), 'brow_r': dict(rot=(0, 0, 14), pos=(0, .7, 0))}).sway('jaw', 'x', 6, L / 2, phase=.4)
    c.key(0, dict(fing_l=(0, 0, 6), index_l=(0, 0, -6), thumb_l=(-20, 0, 0)))
    h = on(c)
    h.pipe(0, (6.6, 23.6, -3.6), 24, -8)
    h.add('aim', lambda t: np.stack([6 * np.sin(2 * np.pi * (t / L - .4)), 6 * np.sin(2 * np.pi * (2 * t / L - .2)), 0 * t], -1))
    h.left(0, (-13.4, 27.2, -3), (-.8, .55, -.2), (.1, -.5, -.85), pole=(-1, -.8, .4)).left(L / 2, (-13.8, 23.6, -4.6), (-.9, .1, -.4), (.1, -.6, -.8), 'in_out_sine', pole=(-1, -.8, .4))
    h.done()
    c.step(LL, phase=0, duty=.36, lift=6, direction='back', toe=16, bend=(30, -50))
    c.step(LR, phase=.5, duty=.36, lift=6, direction='back', toe=16, bend=(30, -50))
    flaps(c, .9, 2)

    # ================================================================================================ strafe: a sideways gallop, the long stick keeps the balance
    for name, s in (('strafe_l', -1), ('strafe_r', 1)):
        L = .60
        c = clip(name, L, True)
        lead_, trail = (LL, LR) if s < 0 else (LR, LL)
        c.sway('hips', 'y', 1.2, L / 2, phase=.12, bias=-2.4, channel='pos').sway('hips', 'z', 5, L / 2, phase=.3, bias=-6 * s)
        c.sway('hips', 'y', 3, L / 2, phase=0, bias=-14 * s)
        c.sway('torso', 'z', 5, L / 2, phase=.55, bias=-3 * s + 2).sway('torso', 'x', 3, L / 2, phase=.3, bias=-10).sway('torso', 'y', 4, L / 2, phase=.3, bias=10 * s)
        c.sway('neck', 'x', 4, L / 2, phase=.5, bias=6).sway('head', 'z', 7, L / 2, phase=.75, bias=6 * s).sway('head', 'x', 3, L / 2, phase=.6, bias=3)
        c.key(0, {'jaw': (-3, 0, 0)}).sway('jaw', 'x', 5, L / 2, phase=.4)
        eyes(c, [(0, .4 * s, 0, 0, 'linear')])
        c.key(0, dict(fing_l=(0, 0, 10), index_l=(0, 0, 0), thumb_l=(-16, 0, 0)))
        h = on(c)
        h.pipe(0, (6.4, 24.6, -3.4), 26, -12)
        h.add('aim', lambda t, s=s: np.stack([5 * np.sin(2 * np.pi * (2 * t / L - .4)), 7 * s * np.sin(2 * np.pi * (2 * t / L - .3)), 0 * t], -1))
        if s < 0:
            h.left(0, (-14.6, 24.6, -4), (-.9, .4, -.2), (.2, -.8, -.5), pole=(-1, -.8, .3)).left(L / 4, (-14.8, 27.6, -3), (-.8, .6, 0), (.2, -.6, -.7), 'in_out_sine', pole=(-1, -.8, .3))
            h.left(L / 2, (-14.6, 24.6, -4), (-.9, .4, -.2), (.2, -.8, -.5), 'in_out_sine', pole=(-1, -.8, .3)).left(3 * L / 4, (-14.8, 27.6, -3), (-.8, .6, 0), (.2, -.6, -.7), 'in_out_sine', pole=(-1, -.8, .3))
        else:
            h.left(0, (-10.6, 21, 2), (-.7, -.6, .1), (.6, -.4, -.6), pole=(-1, .2, .7)).left(L / 4, (-11.8, 23, 1), (-.9, -.2, .1), (.3, -.7, -.6), 'in_out_sine', pole=(-1, .2, .7))
            h.left(L / 2, (-10.6, 21, 2), (-.7, -.6, .1), (.6, -.4, -.6), 'in_out_sine', pole=(-1, .2, .7)).left(3 * L / 4, (-11.8, 23, 1), (-.9, -.2, .1), (.3, -.7, -.6), 'in_out_sine', pole=(-1, .2, .7))
        h.done()
        d = 'left' if s < 0 else 'right'
        c.step(lead_, phase=0, duty=.40, lift=4.5, direction=d, cycles=2, toe=10, bend=[(20, 0, 10 * s), -40])
        c.step(trail, phase=.42, duty=.40, lift=5.5, direction=d, cycles=2, toe=10, bend=[(24, 0, 0), -46])
        flaps(c, .9, 1)

    # ================================================================================================ air: his legs have not noticed yet
    L = .72
    c = clip('air', L, True)
    c.key(0, {'hips': dict(rot=(-6, 0, 0), pos=(0, .6, 0)), 'torso': (-6, 0, 2), 'neck': (6, 0, 0), 'head': (-8, 0, -4), 'jaw': (-12, 0, 0),
              'brow_l': dict(rot=(0, 0, -20), pos=(0, .9, 0)), 'brow_r': dict(rot=(0, 0, 18), pos=(0, .9, 0))})
    for s, ph in (('l', 0), ('r', .5)):
        c.sway('thigh_' + s, 'x', 34, L, phase=ph, bias=24).sway('shin_' + s, 'x', 30, L, phase=ph + .22, bias=-42).sway('foot_' + s, 'x', 16, L, phase=ph + .35, bias=-14)
    c.sway('torso', 'y', 9, L, phase=.25).sway('hips', 'z', 4, L).sway('head', 'z', 5, L, phase=.2).sway('jaw', 'x', 4, L / 2)
    eyes(c, [(0, 0, -.6, 0, 'linear')])
    c.key(0, dict(fing_l=(0, 0, -10), index_l=(0, 0, -12), thumb_l=(-26, 0, 0)))
    h = on(c)
    h.pipe(0, (7.6, 25, -3), 14, 16)
    h.add('aim', lambda t: np.stack([8 * np.sin(2 * np.pi * (t / L - .2)), 7 * np.sin(2 * np.pi * (t / L - .45)), 0 * t], -1))
    cir = lambda a: (-11 + 1.5 * np.cos(a), 28.5 + 7.5 * np.sin(a), -7 + 5 * np.cos(a))                 # never round the shoulder: the angles must close with the loop
    for i in range(6):                                                                              # one arm windmills
        a = -2 * np.pi * i / 6 + 1
        p = np.array(cir(a))
        d = unit(p - np.array([-3.3, 25.9, .6]))
        h.left(L * i / 6, p, d + np.array([0, .2, 0]), (.5, -.5, -.6), 'linear', pole=(-1, -.3, .5))
    h.done()
    flaps(c, .9, 4)

    # ================================================================================================ land: knees past the ears
    c = clip('land', .36)
    c.key(0, {'hips': dict(pos=(0, -1.5, 0), rot=(0, 0, 0)), 'torso': (0, 0, 0), 'neck': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0)}, 'linear')
    c.key(.09, {'hips': dict(pos=(0, -8.2, 1.4), rot=(-10, 0, 3)), 'torso': (-26, 6, 0), 'neck': (14, 0, 0), 'head': (-16, 0, 6), 'jaw': (13, 0, 0)}, 'out_cubic')
    c.key(.22, {'hips': dict(pos=(0, 1, 0), rot=(2, 0, -2)), 'torso': (6, -2, 0), 'neck': (-4, 0, 0), 'head': (8, 0, -3), 'jaw': (-8, 0, 0)}, 'in_out_sine')
    c.key(.36, 'rest', 'in_out_sine')
    lids(c, [(0, 0, 'linear'), (.08, .9, 'out_quad'), (.16, .7, 'linear'), (.24, 0, 'out_quad')])
    c.scale('chest_breath', {0: 1, .09: (1.12, .86, 1.12), .22: (.96, 1.05, .96), .36: 1})
    c.key(.09, dict(fing_l=(0, 0, -10), index_l=(0, 0, -14), thumb_l=(-30, 0, 0))).key(.36, FLAT)
    h = on(c)
    h.pipe(0).pipe(.09, (6.4, 27.6, -5), 40, -2, 'out_cubic').pipe(.22, (5.4, 29.2, -5.4), 34, -38).pipe(.36)
    h.left(0).left(.09, (-13.2, 23.6, -4), (-.9, .3, -.3), (0, -.9, -.3), 'out_cubic', pole=(-1, .4, .4)).left(.2, (-12.4, 24.4, -3), (-.9, .2, -.3), (0, -.9, -.3)).left(.36)
    h.done()
    c.plant(LL, bend=[(40, 0, -14), -80])
    c.plant(LR, bend=[(40, 0, 14), -80])
    flaps(c, .75)
    c.mark('step', .01)

    # ================================================================================================ dodge: blows himself out of the way, a tangle of limbs in the air
    c = clip('dodge', .46)
    c.key(0, 'rest')
    c.key(.05, {'body': dict(pos=(0, -3, 0), rot=(-10, 0, 0)), 'hips': dict(pos=(0, -1, 0), rot=(0, 0, 0)), 'torso': (-18, 0, 0), 'neck': (10, 0, 0), 'head': (-6, 0, 0),
                'thigh_l': (46, 0, -8), 'shin_l': (-70, 0, 0), 'foot_l': (20, 0, 0), 'thigh_r': (40, 0, 8), 'shin_r': (-70, 0, 0), 'foot_r': (24, 0, 0)}, 'out_quad')
    c.key(.17, {'body': dict(pos=(0, 4.5, -3), rot=(-62, 0, 10)), 'hips': dict(pos=(0, 0, 0), rot=(-10, 0, 0)), 'torso': (18, 0, 6), 'neck': (22, 0, 0), 'head': (26, 0, 8),
                'thigh_l': (-30, 0, -20), 'shin_l': (-34, 0, 0), 'foot_l': (-50, 0, 0), 'thigh_r': (26, 0, 16), 'shin_r': (-96, 0, 0), 'foot_r': (-40, 0, 0)}, 'out_cubic')
    c.key(.29, {'body': dict(pos=(0, -1.5, -4), rot=(-34, 0, 4)), 'hips': dict(pos=(0, 0, 0), rot=(-8, 0, 0)), 'torso': (-6, 0, 0), 'neck': (10, 0, 0), 'head': (14, 0, 0),
                'thigh_l': (66, 0, -10), 'shin_l': (-60, 0, 0), 'foot_l': (24, 0, 0), 'thigh_r': (8, 0, 10), 'shin_r': (-60, 0, 0), 'foot_r': (-20, 0, 0)}, 'in_out_sine')
    c.key(.46, 'rest', 'in_out_sine')
    c.key(0, 'face').key(.05, 'puff', 'out_quad').key(.16, 'spit', 'out_quad').key(.36, 'face')
    lids(c, [(0, 0, 'linear'), (.05, 1, 'out_quad'), (.24, 1, 'linear'), (.33, 0, 'out_quad')])
    c.key(.17, dict(fing_l=(0, 0, -6), index_l=(0, 0, -10), thumb_l=(-24, 0, 0))).key(.46, FLAT)
    h = on(c)
    h.pipe(0).pipe(.05, (4, 26, -6), 10, -30, 'out_quad').pipe(.17, (4.5, 31, -10), 4, 42, 'out_cubic').pipe(.29, (6, 27, -6), 20, 10).pipe(.46)
    h.left(0).left(.05, (-7, 20, 2), (-.3, -.9, .2), (.8, 0, -.3), 'out_quad').left(.17, (-12.6, 37, -4), (-.5, .85, -.1), (.6, 0, -.7), 'out_cubic', pole=(-1, .2, .5))
    h.left(.29, (-15, 25.6, -4), (-.95, .1, -.3), (0, -.9, -.4), pole=(-1, .3, .5)).left(.46)
    h.done()
    flaps(c, .8)
    c.mark('puff', .06)

    # ================================================================================================ primary: chin on the pipe, cheeks, ptoo
    MO = (0, 0, 0)

    def aim_hands(h, t, dz=0., pitch=0., yaw=0., ease='smooth', lift=0.):
        """Mouth on the mouthpiece, bare hand at the lips, glove further down."""
        h.pipe(t, (0, lift, dz), yaw, pitch, ease, 'mouth').grip(t, 8.6, ease).left(t, 3.9, ease=ease, pole=(-1, -.35, .25)).pole_r(t, (1, -.15, .3), ease)
        return h

    def home_hands(h, t, ease='smooth'):
        h.pipe(t, ease=ease).grip(t, hands.g0, ease).left(t, ease=ease).pole_r(t, hands.pr, ease)
        return h

    c = clip('primary', .22)
    c.key(0, 'aim', 'linear', amount=.6).key(.05, 'aim', 'out_quad').key(.065, 'aim', 'linear')
    c.key(.095, {'torso': (-3, 0, 4), 'neck': (24, 0, 0), 'head': (-6, -6, -7)}, 'out_cubic').key(.22, 'aim', 'in_out_sine', amount=.65)
    c.key(0, 'puff', 'linear', amount=.8).key(.05, 'puff', 'out_quad').key(.075, 'spit', 'in_quad').key(.12, 'spit', 'linear').key(.22, 'face', 'in_out_sine')
    c.scale('chest_breath', [(0, (1.05, 1, 1.10)), (.05, (1.08, 1.02, 1.16)), (.09, (.95, .98, .88), 'out_quad'), (.22, 1)])
    c.key(0, GRIP).key(.22, GRIP, amount=.8)
    lids(c, [(0, 0, 'linear'), (.07, .55, 'out_quad'), (.13, .4, 'linear'), (.2, 0, 'out_quad')])
    eyes(c, [(0, 0, 0, .3, 'linear'), (.22, 0, 0, 0, 'linear')])
    h = on(c)
    aim_hands(h, 0, -2, -13, 12, 'linear', -1.5)
    aim_hands(h, .05, 0, 0, 0, 'out_quad')
    aim_hands(h, .065, 0, 0, 0, 'linear')
    aim_hands(h, .095, .9, 8, 0, 'out_cubic')
    aim_hands(h, .22, -2, -11, 10, 'in_out_sine', -1.5)
    h.done()
    c.mark('fire', .065)

    # ================================================================================================ charge: everything he has goes into one bubble
    L = .9
    c = clip('charge', L, True)
    c.key(0, {'torso': (1, 0, 4), 'neck': (10, 0, 0), 'head': (-6, -6, -7)}).key(0, 'puff', amount=1.15)
    c.sway('torso', 'x', 2.5, L, phase=.2).sway('neck', 'x', 3, L, phase=.3).sway('torso', 'z', 1.2, L / 7).sway('head', 'z', 1.6, L / 6, phase=.3).sway('head', 'x', 1.0, L / 8)
    for s in 'lr':
        c.sway('cheek_' + s, 'x', .14, L / 2, phase=.1, channel='scale').sway('cheek_' + s, 'y', .12, L / 2, phase=.1, channel='scale').sway('cheek_' + s, 'x', .04, L / 9, channel='scale')
    c.sway('lips', 'z', .12, L / 2, phase=.35, channel='pos')
    c.scale('chest_breath', {0: (1.10, 1.03, 1.18)})
    c.sway('chest_breath', 'z', .06, L / 2, phase=.6, channel='scale').sway('chest_breath', 'x', .03, L / 2, phase=.6, channel='scale')
    c.sway('arm_r', 'z', 0, L)
    c.adds.pop()
    lids(c, [(0, .12, 'linear')])
    eyes(c, [(0, 0, -.15, .5, 'smooth'), (L * .5, 0, -.35, .56, 'smooth')])
    c.sway('brow_l', 'y', .25, L / 2, channel='pos').sway('brow_r', 'y', .25, L / 2, phase=.2, channel='pos')
    c.key(0, GRIP)
    h = on(c)
    aim_hands(h, 0, 0, -3)
    h.add('aim', lambda t: np.stack([.7 * np.sin(2 * np.pi * 7 * t / L), 1.6 * np.sin(2 * np.pi * (t / L - .3)) + .5 * np.sin(2 * np.pi * 8 * t / L), 0 * t], -1))
    h.done()

    # ================================================================================================ primary_2: lets the big one go, very gently
    c = clip('primary_2', .40)
    c.key(0, {'torso': (1, 0, 4), 'neck': (10, 0, 0), 'head': (-6, -6, -7)}, 'linear').key(.08, {'torso': (6, 0, 4), 'neck': (12, 0, 0), 'head': (-4, -6, -7)}, 'out_quad')
    c.key(.16, {'torso': (-16, 0, 4), 'neck': (18, 0, 0), 'head': (-12, -6, -7)}, 'in_out_cubic').key(.27, {'torso': (-12, 0, 4), 'neck': (14, 0, 0), 'head': (4, -8, -12)}).key(.40, 'aim', amount=.6)
    c.key(0, 'puff', 'linear', amount=1.15).key(.10, 'puff', 'linear').key(.17, 'spit', 'out_quad', amount=.8).key(.28, FACE, 'out_back').key(.40, 'face')
    c.scale('chest_breath', [(0, (1.10, 1.03, 1.18)), (.1, (1.08, 1.02, 1.14)), (.2, (.95, .98, .88)), (.4, 1)])
    c.pos('brow_l', [(.24, (0, .3, 0)), (.32, (0, 1, 0)), (.40, (0, .3, 0))]).pos('brow_r', [(.24, (0, .3, 0)), (.32, (0, 1, 0)), (.40, (0, .3, 0))])
    eyes(c, [(0, 0, -.3, .5, 'linear'), (.14, 0, -.1, .4, 'linear'), (.22, 0, .3, 0, 'out_quad'), (.4, 0, 0, 0, 'smooth')])
    c.scale('bubble', [(0, 1.3), (.16, 1.4), (.175, .1, 'linear'), (.40, DEF)])
    c.key(0, GRIP).key(.4, GRIP, amount=.8)
    h = on(c)
    aim_hands(h, 0, 0, -3, 0, 'linear')
    aim_hands(h, .08, .4, 6, 0, 'out_quad')
    aim_hands(h, .16, -1.4, -7, 0, 'in_out_cubic', -.4)
    aim_hands(h, .24, -2.6, 7, 3, 'out_cubic', -1.6)
    aim_hands(h, .40, -2.4, -11, 10, 'in_out_sine', -1.8)
    h.add('aim', lambda t: np.stack([5 * np.sin(2 * np.pi * 9 * np.clip(t - .13, 0, 1)) * np.exp(-9 * np.clip(t - .13, 0, 1)) * (t > .13), 0 * t, 0 * t], -1))
    h.done()
    c.mark('fire', .165)

    # ================================================================================================ secondary: one fingernail, one ringing float
    c = clip('secondary', .35)
    c.key(0, 'rest')
    c.key(.10, {'torso': (-10, 14, 12), 'neck': (0, 10, 0), 'head': (-14, 18, 8)}, 'out_cubic').key(.15, {'torso': (-12, 16, 14), 'neck': (0, 10, 0), 'head': (-16, 20, 10)}, 'linear')
    c.key(.20, {'torso': (0, -14, -8), 'neck': (6, -4, 0), 'head': (10, 4, -10)}, 'out_cubic').key(.35, 'home', 'in_out_sine')
    c.key(0, FLAT).key(.09, dict(fing_l=(0, 0, 60), index_l=(0, 0, 105), thumb_l=(0, 0, 70)), 'out_quad').key(.15, dict(fing_l=(0, 0, 60), index_l=(0, 0, 112), thumb_l=(0, 0, 76)), 'linear')
    c.key(.175, dict(fing_l=(0, 0, 40), index_l=(0, 0, -16), thumb_l=(0, 0, 10)), 'in_quad').key(.26, POINT).key(.35, FLAT)
    c.rot('float1', [(.155, 0, 'linear'), (.2, (18, 0, 62), 'out_quad'), (.35, 0, 'in_out_sine')])
    c.rot('float2', [(.17, 0, 'linear'), (.23, (-30, 0, 24), 'out_quad'), (.35, 0, 'in_out_sine')])
    c.key(0, 'face').key(.1, {'jaw': (10, 0, -6)}, 'out_quad').key(.2, {'jaw': (-18, 0, 4), 'brow_l': dict(pos=(0, 1.1, 0)), 'brow_r': dict(pos=(0, 1, 0))}, 'out_quad').key(.35, 'face')
    lids(c, [(0, 0, 'linear'), (.12, .45, 'out_quad'), (.155, .9, 'linear'), (.2, 0, 'out_quad')])
    eyes(c, [(0, 0, 0, 0, 'linear'), (.06, -.5, -.6, 0, 'out_quad'), (.16, -.5, -.6, 0, 'linear'), (.22, .3, .2, 0, 'out_quad'), (.35, 0, 0, 0, 'smooth')])
    h = on(c)
    h.left(0).left(.10, (-11.6, 20.6, -4.2), (.45, -.85, .25), (.75, .5, .4), 'out_cubic', pole=(-.9, .7, .1)).left(.15, (-12, 21, -4.4), (.45, -.85, .25), (.75, .5, .4), 'linear', pole=(-.9, .7, .1))
    h.left(.175, (-9.4, 17.6, -2.6), (.6, -.78, .2), (.75, .55, .3), 'in_quad', pole=(-.9, .7, .1)).left(.25, (-13.4, 28.6, -7), (-.3, .95, -.15), (.8, .3, -.5), 'out_cubic', pole=(-1, -.4, .2))
    h.left(.35, ease='in_out_sine')
    h.pipe(0).pipe(.12, (6.6, 28.2, -3.6), 44, -24, 'out_cubic').pipe(.2, (4.8, 29.4, -6.4), 26, -38, 'out_cubic').pipe(.35)
    h.done()
    c.mark('hit', .165)

    # ================================================================================================ reload: a proper gulp of air, then a pat on the chest
    c = clip('reload', .95)
    c.key(0, 'rest').key(.14, {'torso': (-20, 0, 0), 'neck': (-6, 0, 0), 'head': (-12, 0, 4)}, 'out_quad')
    c.key(.46, {'torso': (17, 0, 3), 'neck': (12, 0, 0), 'head': (22, 0, -6)}, 'in_out_cubic').key(.56, {'torso': (15, 0, 3), 'neck': (8, 0, 0), 'head': (12, 0, -6)}, 'linear')
    c.key(.66, {'torso': (-2, 2, 2), 'neck': (4, 0, 0), 'head': (-10, -4, -2)}).key(.76, {'torso': (2, 0, 0), 'neck': (0, 0, 0), 'head': (4, 0, -4)}).key(.95, 'home')
    c.key(0, 'face').key(.12, {'jaw': (8, 0, 0), 'cheek_l': dict(scale=.8, pos=(.3, 0, .2)), 'cheek_r': dict(scale=.8, pos=(-.3, 0, .2))}).key(.2, {'jaw': (-26, 0, 0)}, 'out_quad')
    c.key(.45, {'jaw': (-30, 0, 0), 'brow_l': dict(rot=(0, 0, -22), pos=(0, 1, 0)), 'brow_r': dict(rot=(0, 0, 20), pos=(0, 1, 0)), 'cheek_l': dict(scale=.8, pos=(.3, 0, .2)), 'cheek_r': dict(scale=.8, pos=(-.3, 0, .2))}, 'linear')
    c.key(.54, 'puff', 'out_back').key(.7, 'puff', 'linear', amount=.9).key(.84, 'face', 'in_out_sine')
    c.key(.62, {'lips': dict(pos=LIP_OUT)}, 'linear')
    c.scale('chest_breath', [(0, 1), (.14, (.93, .97, .82)), (.48, (1.22, 1.08, 1.42), 'in_out_sine'), (.68, (1.20, 1.06, 1.36)), (.72, (1.12, 1.03, 1.24), 'out_quad'), (.76, (1.16, 1.04, 1.30)), (.80, (1.08, 1.02, 1.14), 'out_quad'), (.95, 1)])
    lids(c, [(0, 0, 'linear'), (.12, .5, 'smooth'), (.25, 0, 'smooth'), (.56, .0, 'linear'), (.66, .8, 'out_quad'), (.84, .8, 'linear'), (.9, 0, 'out_quad')])
    eyes(c, [(0, 0, 0, 0, 'linear'), (.25, 0, .6, 0, 'smooth'), (.5, 0, .6, 0, 'linear'), (.62, 0, 0, 0, 'smooth')])
    c.key(0, FLAT).key(.3, OPEN).key(.62, FLAT).key(.95, FLAT)
    h = on(c)
    h.pipe(0).pipe(.14, (5.6, 27.4, -6.4), 30, -40, 'out_quad').pipe(.46, (7, 29, -3), 46, -16, 'in_out_cubic').pipe(.66, (6.4, 28.4, -5), 40, -30).pipe(.95)
    h.left(0).left(.14, (-7.4, 19.4, -5), (.1, -.9, -.3), (.9, 0, .2), 'out_quad').left(.46, (-14.6, 26.6, -3), (-.75, .6, -.3), (.2, .4, -.85), 'in_out_cubic', pole=(-1, -.6, .5))
    PAT = lambda z: ((-6.2, 25.2, -6.4 - z), (.95, -.2, -.2 + z * .1), (0, -.1, 1))
    h.left(.64, *PAT(2.4), pole=(-1, -.1, 0)).left(.71, *PAT(0), 'in_quad', pole=(-1, -.1, 0)).left(.755, *PAT(1.8), pole=(-1, -.1, 0)).left(.80, *PAT(-.4), 'in_quad', pole=(-1, -.1, 0)).left(.95)
    h.done()

    # ================================================================================================ a1: a glass bell for a friend, ta-daa
    c = clip('a1', .50)
    c.key(0, 'rest')
    c.key(.13, {'torso': (6, 8, 4), 'neck': (6, 0, 0), 'head': (6, 0, -4)}, 'out_cubic').key(.17, {'torso': (8, 9, 4), 'neck': (6, 0, 0), 'head': (8, 0, -4)}, 'linear')
    c.key(.25, {'torso': (-22, -4, 2), 'neck': (22, 0, 0), 'head': (8, -4, -8)}, 'in_quad').key(.34, {'torso': (-15, -4, 2), 'neck': (18, 0, 0), 'head': (10, -4, -10)}, 'out_quad').key(.5, 'home')
    c.key(0, 'face').key(.13, 'puff', 'out_quad', amount=1.1).key(.21, 'puff', 'linear').key(.27, 'spit', 'out_quad').key(.36, 'spit', 'linear').key(.42, {'jaw': (-12, 0, 0)}).key(.5, 'face')
    c.scale('chest_breath', [(0, 1), (.15, (1.15, 1.05, 1.30)), (.19, (1.15, 1.05, 1.30), 'linear'), (.29, (.92, .97, .84), 'out_quad'), (.5, 1)])
    c.key(0, FLAT).key(.13, GRIP).key(.24, OPEN, 'out_quad').key(.38, OPEN).key(.5, FLAT)
    lids(c, [(0, 0, 'linear'), (.14, .35, 'out_quad'), (.25, 0, 'out_quad')])
    h = on(c)
    h.pipe(0).pipe(.13, (1.6, 27, -8), 18, -24, 'out_cubic').pipe(.17, (1.6, 27, -8), 18, -26, 'linear').pipe(.26, (10, 28.6, -6), -48, 22, 'in_out_quad').pipe(.34, (10.4, 29.4, -5), -54, 30, 'out_quad').pipe(.5)
    h.left(0).left(.13, (-3.4, 24, -11), (.5, .6, -.6), (.7, -.1, .7), 'out_cubic', pole=(-1, -.3, .3)).left(.17, (-3.2, 23.6, -10.8), (.5, .6, -.6), (.7, -.1, .7), 'linear', pole=(-1, -.3, .3))
    h.left(.26, (-15.4, 30, -8.6), (-.75, .6, -.3), (.25, .1, -.95), 'in_out_quad', pole=(-1, -.8, .2)).left(.36, (-16, 32, -7.4), (-.7, .7, -.2), (.25, .2, -.95), 'out_quad', pole=(-1, -.8, .2)).left(.5)
    h.done()
    c.mark('fire', .25)

    # ================================================================================================ a2: the great exhale
    c = clip('a2', .60)
    c.key(0, 'rest')
    c.key(.20, {'torso': (24, -8, 4), 'neck': (18, 0, 0), 'head': (12, 4, -6)}, 'out_cubic').key(.25, {'torso': (27, -9, 4), 'neck': (20, 0, 0), 'head': (14, 4, -6)}, 'linear')
    c.key(.32, {'torso': (-66, 0, 4), 'neck': (30, 0, 0), 'head': (24, -6, -7)}, 'in_quad').key(.46, {'torso': (-60, 0, 4), 'neck': (28, 0, 0), 'head': (24, -6, -7)}, 'linear').key(.60, 'home', 'in_out_sine')
    c.shake('head', (2.5, 0, 3.5), freq=17, start=.31, end=.5, decay=1.2)
    c.key(0, 'face').key(.18, 'puff', 'out_back', amount=1.35).key(.27, 'puff', 'linear', amount=1.35)
    c.key(.33, {'cheek_l': dict(scale=(1.25, 1.2, 1.3), pos=(-.3, 0, 0)), 'cheek_r': dict(scale=(1.25, 1.2, 1.3), pos=(.3, 0, 0)), 'lips': dict(pos=(0, -2.6, -4.2), scale=(1.25, 1.35, 1.3)),
                'jaw': (6, 0, 0), 'brow_l': dict(rot=(0, 0, 14), pos=(0, -1.0, 0)), 'brow_r': dict(rot=(0, 0, -14), pos=(0, -1.0, 0))}, 'out_quad')
    c.key(.46, {'cheek_l': dict(scale=(1.1, 1.1, 1.1), pos=(0, 0, 0)), 'cheek_r': dict(scale=(1.1, 1.1, 1.1), pos=(0, 0, 0)), 'lips': dict(pos=(0, -2.6, -4.2), scale=(1.15, 1.2, 1.3)), 'jaw': (6, 0, 0)}, 'linear')
    c.key(.60, 'face', 'in_out_sine')
    c.scale('chest_breath', [(0, 1), (.22, (1.22, 1.08, 1.45), 'out_quad'), (.27, (1.23, 1.08, 1.47), 'linear'), (.36, (.90, .96, .80), 'out_quad'), (.6, 1)])
    lids(c, [(0, 0, 'linear'), (.2, 0, 'linear'), (.31, .7, 'out_quad'), (.48, .7, 'linear'), (.56, 0, 'out_quad')])
    c.key(0, FLAT).key(.2, OPEN).key(.32, dict(fing_l=(0, 0, 10), index_l=(0, 0, 0), thumb_l=(-20, 0, 0))).key(.6, FLAT)
    h = on(c)
    h.pipe(0).pipe(.14, (8.6, 27, -4), -24, -2, 'in_out_sine').pipe(.24, (10, 25, -1), -62, 6, 'out_quad').pipe(.33, (9.4, 23.6, 3), -118, 6, 'in_out_quad').pipe(.46, (9.4, 24, 3), -122, 10, 'linear')
    h.pipe(.53, (8.8, 26, -2), -40, -6, 'in_sine').pipe(.60, ease='out_sine')
    h.left(0).left(.22, (-13.6, 27.4, -5.4), (-.7, .5, -.5), (.3, .4, -.8), 'out_cubic', pole=(-1, -.7, .4)).left(.33, (-12.4, 27.4, 11), (-.55, .1, .8), (.4, -.9, .1), 'in_out_quad', pole=(-1, .3, .4))
    h.left(.46, (-13, 28.4, 10.6), (-.55, .2, .8), (.4, -.9, .1), 'linear', pole=(-1, .3, .4)).left(.60, ease='in_out_sine')
    h.done()
    c.mark('fire', .31)

    # ================================================================================================ a3 and float: hangs from his own bubble and goes on talking
    N = np.array(m['balloon'].pivot)
    HANG = {'body': dict(pos=(2.2, .8, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(-4, 8, -4)), 'torso': (-6, 6, -16), 'neck': (8, 0, 4), 'head': (-10, -10, 6)}
    HANGL = {'thigh_l': (14, 0, -4), 'shin_l': (-34, 0, 0), 'foot_l': (-30, 0, 0), 'thigh_r': (-6, 0, 4), 'shin_r': (-18, 0, 0), 'foot_r': (-34, 0, 0)}
    HOLD = dict(fing_l=(0, 0, 92), index_l=(0, 0, 88), thumb_l=(0, 0, 60))

    def hang(h, t, ease='smooth'):
        return h.left(t, N + (0, -3.3, .2), (0, 1, 0), (0, 0, -1), ease, 'root', pole=(-1, 0, .35))

    c = clip('a3', .55)
    c.key(0, 'rest')
    c.key(.12, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, -4.6, .8), rot=(-8, 0, 0)), 'torso': (-10, 0, 0), 'neck': (14, 0, 0), 'head': (12, 8, 4)}, 'out_cubic')
    c.key(.24, {'body': dict(pos=(1.4, 1.6, 0), rot=(0, 0, -6)), 'hips': dict(pos=(0, 1, 0), rot=(0, 4, 0)), 'torso': (-4, 4, -18), 'neck': (14, 0, 0), 'head': (22, 10, -4)}, 'in_out_cubic')
    c.key(.38, {'body': dict(pos=(2.8, 2.6, 0), rot=(-10, 0, 8)), 'hips': dict(pos=(0, 0, 0), rot=(-6, 8, -4)), 'torso': (-10, 6, -14), 'neck': (8, 0, 4), 'head': (-4, -4, 6)}, 'out_quad')
    c.key(.55, HANG)
    SQ = {'thigh_l': (38, 0, -8), 'shin_l': (-62, 0, 0), 'foot_l': (30, 0, 0), 'thigh_r': (36, 0, 8), 'shin_r': (-64, 0, 0), 'foot_r': (34, 0, 0)}
    c.key(0, {b: (0, 0, 0) for b in SQ}).key(.12, SQ, 'out_cubic')
    c.key(.24, {'thigh_l': (-8, 0, -4), 'shin_l': (-6, 0, 0), 'foot_l': (-34, 0, 0), 'thigh_r': (-4, 0, 4), 'shin_r': (-8, 0, 0), 'foot_r': (-36, 0, 0)}, 'in_out_cubic')
    c.key(.38, {'thigh_l': (44, 0, -12), 'shin_l': (-70, 0, 0), 'foot_l': (-20, 0, 0), 'thigh_r': (22, 0, 8), 'shin_r': (-60, 0, 0), 'foot_r': (-24, 0, 0)}, 'out_quad').key(.55, HANGL)
    c.key(0, 'face').key(.10, 'puff', 'out_quad', amount=1.2).key(.18, 'spit', 'out_quad').key(.27, {'jaw': (-22, 0, 0), 'brow_l': dict(rot=(0, 0, -20), pos=(0, 1, 0)), 'brow_r': dict(rot=(0, 0, 18), pos=(0, 1, 0))}).key(.55, 'face')
    c.scale('chest_breath', [(0, 1), (.1, (1.14, 1.04, 1.26)), (.2, (.95, .98, .9)), (.55, 1)])
    c.scale('bubble', [(0, DEF), (.08, DEF), (.18, 1.5, 'out_back'), (.20, .1, 'linear'), (.55, DEF)])
    c.scale('balloon', [(0, .5), (.18, .55, 'linear'), (.27, (1.12, .9, 1.12), 'out_quad'), (.36, (.94, 1.07, .94)), (.46, 1.02), (.55, 1)])
    c.key(0, FLAT).key(.14, OPEN).key(.22, HOLD, 'in_quad').key(.55, HOLD)
    h = on(c)
    h.pipe(0).pipe(.10, (1, 27, -8), 10, 20, 'out_cubic').pipe(.18, (1.6, 27.6, -7.4), 6, 64, 'in_out_sine').pipe(.32, (7.4, 27.6, -3), 2, 24, 'out_quad').pipe(.55, (7.4, 24, -3), -14, -22)
    h.left(0).left(.11, (-8, 25, -8), (-.2, .9, -.4), (.6, 0, -.8), 'out_quad')
    hang(h, .22, 'in_out_quad')
    hang(h, .55, 'linear')
    h.done()
    flaps(c, .8)
    c.mark('grab', .20)

    def drift(c, L, k=1.):
        c.key(0, HANG).key(0, HANGL)
        c.sway('body', 'z', 5 * k, L, phase=0).sway('body', 'x', 1.2 * k, L, phase=.02, channel='pos').sway('body', 'x', 5 * k, L / 2, phase=.2).sway('body', 'y', .5, L / 2, phase=.4, channel='pos').sway('body', 'y', 9 * k, L, phase=.3)
        for s, ph in (('l', .1), ('r', .6)):
            c.sway('thigh_' + s, 'x', 15, L / 2, phase=ph).sway('shin_' + s, 'x', 14, L / 2, phase=ph + .2).sway('foot_' + s, 'x', 12, L / 2, phase=ph + .34)
        c.sway('torso', 'z', 3, L, phase=.4)
        c.sway('balloon', 'z', 2.5, L, phase=.55).sway('balloon', 'y', .02, L / 4, channel='scale').sway('balloon', 'x', .02, L / 4, phase=.5, channel='scale').sway('balloon', 'z', .02, L / 4, phase=.5, channel='scale')

    L = 2.8
    c = clip('float', L, True)
    drift(c, L)
    c.rot('head', [(0, (-10, -10, 6)), (.5, (-16, -22, 2)), (.9, (-6, -18, 10)), (1.4, (-18, 14, 0)), (1.9, (-10, 18, 8)), (2.4, (14, 4, 4))])
    chatter(c, [(.1, 1.25), (1.45, 2.6)], seed=11)
    c.pos('brow_l', [(0, 0), (.6, (0, .8, 0)), (1.2, 0), (1.8, (0, .8, 0)), (2.3, 0)])
    eyes(c, [(0, .2, -.4, 0, 'smooth'), (1.3, .2, -.4, 0, 'linear'), (1.45, -.4, -.4, 0, 'out_quad'), (2.1, -.4, -.4, 0, 'linear'), (2.25, 0, .5, 0, 'out_quad'), (2.7, .2, -.4, 0, 'smooth')])
    blink(c, 1.28, 2.12)
    c.key(0, HOLD)
    h = on(c)
    h.pipe(0, (7.4, 24, -3), -14, -22).pipe(.45, (7.8, 25.4, -4), -34, -8).pipe(.8, (7.8, 24.6, -4), -26, -20).pipe(1.15, (7.8, 25.6, -4), -40, -6).pipe(1.7, (7.4, 24, -3), 4, -30).pipe(2.2, (7.4, 24.4, -3), 0, -18)
    hang(h, 0)
    h.done()
    flaps(c, .8, 1)

    # one-handed shot for the time in the air: only head and pipe arm
    c = clip('float_primary', .22, bubble=DEF)
    c.key(0, {'neck': (10, 0, 4), 'head': (-4, -10, 4)}, 'linear').key(.06, {'neck': (14, 0, 4), 'head': (-2, -10, 6)}, 'out_quad').key(.095, {'neck': (20, 0, 4), 'head': (4, -10, 8)}, 'out_cubic').key(.22, {'neck': (10, 0, 4), 'head': (-6, -10, 6)})
    c.key(0, 'puff', 'linear', amount=.8).key(.05, 'puff', 'out_quad').key(.075, 'spit', 'in_quad').key(.12, 'spit', 'linear').key(.22, 'face', 'in_out_sine')
    c.key(0, {'torso': (-6, 6, -16)})
    h = on(c)
    for t, dz, pi, ya, e, li in ((0, -2, -16, -6, 'linear', -1.5), (.05, 0, 0, -2, 'out_quad', 0), (.065, 0, 0, -2, 'linear', 0), (.095, .9, 8, -2, 'out_cubic', 0), (.22, -2, -14, -8, 'in_out_sine', -1.5)):
        h.pipe(t, (0, li, dz), ya, pi, e, 'mouth').grip(t, 7.5, e).pole_r(t, (1, -.1, .3), e)
    h.done(left=False)
    c.mark('fire', .065)

    # ================================================================================================ ult: a dome with the last of his breath
    c = clip('ult', 1.0)
    c.key(0, 'rest')
    c.key(.20, {'hips': dict(pos=(0, -3.4, 1.2), rot=(-6, 0, 0)), 'torso': (26, 0, 4), 'neck': (24, 0, 0), 'head': (20, -6, -6)}, 'out_cubic')
    c.key(.26, {'hips': dict(pos=(0, -3.8, 1.2), rot=(-6, 0, 0)), 'torso': (28, 0, 4), 'neck': (24, 0, 0), 'head': (22, -6, -6)}, 'linear')
    c.key(.42, {'hips': dict(pos=(0, -.6, -.6), rot=(4, 0, 0)), 'torso': (12, 0, 4), 'neck': (22, 0, 0), 'head': (10, -6, -7)}, 'in_out_cubic')
    c.key(.78, {'hips': dict(pos=(0, -.1, -1.4), rot=(7, 0, 0)), 'torso': (20, 0, 4), 'neck': (24, 0, 0), 'head': (12, -6, -7)}, 'linear')
    c.key(.86, {'hips': dict(pos=(0, -2.6, .6), rot=(-10, 0, 4)), 'torso': (-24, 8, 10), 'neck': (6, 0, 0), 'head': (-10, 0, 10)}, 'in_out_quad')
    c.key(1.0, {'hips': dict(pos=(1, -1.6, .2), rot=(0, 0, -5)), 'torso': (-6, -4, -6), 'neck': (2, 0, 0), 'head': (4, 0, -12)}, 'in_out_sine')
    wob = lambda a, b: (lambda t: np.stack([0 * t, 0 * t, a * np.sin(2 * np.pi * 13 * t) * np.clip((t - .4) / .3, 0, 1) * (t < .82)], -1))
    c.add('torso', wob(2.4, 0)).add('head', wob(-3.2, 0))
    c.key(0, 'face').key(.08, {'jaw': (-26, 0, 0)}, 'out_quad').key(.22, {'jaw': (-28, 0, 0)}, 'linear').key(.28, 'puff', 'out_back', amount=1.1).key(.78, 'puff', 'in_quad', amount=2.1)
    c.key(.85, 'spit', 'out_quad', amount=1.2).key(.92, 'face', 'out_quad').key(1.0, {'jaw': (-20, 0, 6)})
    for s in 'lr':
        c.sway('cheek_' + s, 'x', .06, .08, channel='scale', start=.4, end=.8)
    c.scale('chest_breath', [(0, 1), (.24, (1.26, 1.10, 1.55), 'out_cubic'), (.42, (1.2, 1.07, 1.42)), (.80, (.96, .99, .92), 'linear'), (.87, (.86, .94, .74), 'out_quad'), (1.0, (.95, .98, .92))])
    c.scale('flush_low', [(0, 1), (.40, 1, 'linear'), (.42, 1.055, 'linear'), (1.0, 1.055, 'linear')]).scale('flush_high', [(0, 1), (.58, 1, 'linear'), (.60, 1.055, 'linear'), (1.0, 1.055, 'linear')])
    lids(c, [(0, 0, 'linear'), (.6, 0, 'linear'), (.76, .75, 'smooth'), (.84, 1, 'linear'), (.92, .3, 'out_quad'), (1.0, .55, 'smooth')])
    eyes(c, [(0, 0, 0, 0, 'linear'), (.2, 0, .6, 0, 'out_quad'), (.4, 0, .3, .2, 'smooth'), (.7, 0, .2, .6, 'smooth'), (.86, .4, -.4, .2, 'out_quad'), (1.0, -.4, .4, .5, 'smooth')])
    c.scale('bubble', [(0, DEF), (.26, DEF * .8), (.40, .7), (.50, .9), (.60, 1.25), (.78, 1.75, 'in_quad'), (.80, 1.9, 'linear'), (.815, .05, 'linear'), (1.0, .2)])
    c.key(0, FLAT).key(.2, OPEN).key(.36, GRIP).key(.84, GRIP).key(1.0, OPEN)
    h = on(c)
    h.pipe(0).pipe(.20, (8, 27, -4), -10, -14, 'out_cubic').pipe(.26, (8, 27, -4), -10, -14, 'linear')
    aim_hands(h, .40, 0, 34, 0, 'in_out_cubic')
    aim_hands(h, .80, 0, 38, 0, 'linear')
    h.grip(.26, hands.g0, 'linear').pole_r(.26, hands.pr)
    h.pipe(.90, (7, 24, -6), 6, -34, 'in_out_quad').pipe(1.0, (6.4, 26, -6), 16, -36).grip(1.0, 11)
    h.left(0).left(.20, (-14, 26, -3), (-.8, .4, -.4), (.2, .5, -.8), 'out_cubic', pole=(-1, -.6, .5)).left(.26, (-14.4, 26.4, -3), (-.8, .4, -.4), (.2, .5, -.8), 'linear', pole=(-1, -.6, .5))
    h.left(.90, (-9.6, 15.6, -5), (-.2, -.95, -.2), (.9, -.2, 0), 'in_out_quad').left(1.0, (-13, 21, -3), (-.7, -.6, -.3), (.6, -.7, -.2))
    h.k['left'].sort(key=lambda q: q[0]), h.k['pole_l'].sort(key=lambda q: q[0]), h.k['grip'].sort(key=lambda q: q[0]), h.k['pole_r'].sort(key=lambda q: q[0]), h.k['pipe'].sort(key=lambda q: q[0])
    h.done()
    feet(c)
    flaps(c)
    c.mark('blow', .40).mark('fire', .80)

    # the bill arrives: seeing stars, fanning himself, the red goes down
    c = clip('ult_end', 1.3)
    c.key(0, {'hips': dict(pos=(1, -1.6, .2), rot=(0, 0, -5)), 'torso': (-6, -4, -6), 'neck': (2, 0, 0), 'head': (4, 0, -12), 'jaw': (-20, 0, 6)}, 'linear')
    c.key(.35, {'hips': dict(pos=(-1.4, -1.9, 0), rot=(0, 0, 6)), 'torso': (2, 4, 10), 'neck': (0, 0, 0), 'head': (-8, 4, 16), 'jaw': (-14, 0, -4)}).key(.7, {'hips': dict(pos=(.8, -1.2, 0), rot=(0, 0, -4)), 'torso': (-6, 0, -6), 'neck': (0, 0, 0), 'head': (6, -4, -10), 'jaw': (-20, 0, 2)})
    c.key(1.0, {'hips': dict(pos=(0, -.5, 0), rot=(0, 0, 2)), 'torso': (3, 0, 2), 'neck': (0, 0, 0), 'head': (4, 0, 4), 'jaw': (-6, 0, 0)}).key(1.3, 'rest')
    c.sway('chest_breath', 'z', .14, .33, channel='scale', start=.05, end=1.2)
    c.scale('flush_high', [(0, 1.055, 'linear'), (.50, 1.055, 'linear'), (.52, 1, 'linear')]).scale('flush_low', [(0, 1.055, 'linear'), (.85, 1.055, 'linear'), (.87, 1, 'linear')])
    lids(c, [(0, .55, 'linear'), (.4, .3, 'smooth'), (.8, .55, 'smooth'), (.95, 1, 'smooth'), (1.05, 0, 'out_quad')])
    eyes(c, [(0, -.4, .4, .5, 'linear'), (.2, .4, .4, .2, 'smooth'), (.4, .4, -.4, .5, 'smooth'), (.6, -.4, -.4, .2, 'smooth'), (.8, -.3, .4, .5, 'smooth'), (1.0, 0, 0, 0, 'smooth')])
    c.scale('bubble', [(0, .2), (.6, .2), (1.3, DEF)])
    c.key(0, OPEN).key(1.0, OPEN).key(1.3, FLAT)
    h = on(c)
    h.pipe(0, (6.4, 26, -6), 16, -36, 'linear').grip(0, 11, 'linear').pipe(.35, (6.4, 25, -6), 24, -40).pipe(.7, (6, 27, -6), 30, -38).pipe(1.3).grip(1.3, hands.g0)
    h.left(0, (-13, 21, -3), (-.7, -.6, -.3), (.6, -.7, -.2), 'linear')
    for i in range(5):                                                                              # fans his face with a flat hand
        h.left(.28 + i * .13, (-8.4 + (i % 2) * 1.6, 28.5, -9.5), (.35 if i % 2 else -.5, .85, -.1), (.9 if i % 2 else .8, -.2, .5), 'in_out_sine', pole=(-1, -.7, .2))
    h.left(1.3)
    h.done()
    feet(c)
    flaps(c)

    # ================================================================================================ hit: loses some of the air he was saving
    c = clip('hit', .30)
    c.key(0, 'rest').key(.05, {'torso': (-24, 16, 8), 'neck': (-14, 0, 6), 'head': (24, -14, 18)}, 'out_quart').key(.13, {'torso': (-14, 8, 4), 'neck': (-4, 0, 2), 'head': (6, -6, 6)}).key(.30, 'home', 'in_out_sine')
    c.key(0, 'puff', 'linear', amount=.6).key(.05, 'puff', 'out_quart', amount=1.5).key(.12, 'spit', 'out_quad').key(.30, 'face')
    c.scale('chest_breath', [(0, 1), (.05, (1.1, .9, .72), 'out_quart'), (.3, 1, 'out_back')])
    lids(c, [(0, 0, 'linear'), (.04, 1, 'out_quad'), (.16, 1, 'linear'), (.24, 0, 'out_quad')])
    c.key(.05, dict(fing_l=(0, 0, -12), index_l=(0, 0, -16), thumb_l=(-30, 0, 0)), 'out_quart').key(.3, FLAT)
    h = on(c)
    h.pipe(0).pipe(.05, (7, 27, -5), 52, -8, 'out_quart').pipe(.3)
    h.left(0).left(.05, (-12.8, 27, -5), (-.6, .7, -.4), (.3, .1, -.9), 'out_quart', pole=(-1, -.3, .5)).left(.3)
    h.done()

    # ================================================================================================ stun: a very tall noodle
    L = 1.6
    c = clip('stun', L, True)
    c.key(0, {'hips': dict(pos=(0, -3, 0), rot=(-4, 0, 0)), 'torso': (-10, 0, 0), 'neck': (-6, 0, 0), 'head': (4, 0, 0), 'jaw': (-14, 0, 5), 'tongue': dict(rot=(10, 0, 0), pos=(.4, .2, -1.8))})
    c.sway('hips', 'x', 2.2, L, channel='pos').sway('hips', 'z', 1.4, L, phase=.25, channel='pos').sway('hips', 'z', 6, L, phase=.5)
    c.sway('torso', 'z', 15, L, phase=.12).sway('torso', 'x', 11, L, phase=.37).sway('torso', 'y', 8, L, phase=.2)
    c.sway('neck', 'z', 14, L, phase=.27).sway('neck', 'x', 12, L, phase=.52).sway('head', 'z', 16, L, phase=.4).sway('head', 'x', 12, L, phase=.65).sway('jaw', 'x', 5, L / 2, phase=.3).sway('jaw', 'z', 6, L, phase=.6)
    c.key(0, {'brow_l': dict(rot=(0, 0, -26), pos=(0, .8, 0)), 'brow_r': dict(rot=(0, 0, 24), pos=(0, .8, 0))})
    eyes(c, [(L * i / 8, .45 * np.cos(np.pi * i / 4), .55 * np.sin(np.pi * i / 4), .3, 'linear') for i in range(8)])
    lids(c, [(0, .3, 'smooth'), (L * .3, .15, 'smooth'), (L * .6, .5, 'smooth')])
    c.scale('bubble', [(0, .2), (.3, .22), (.55, .8, 'smooth'), (.95, .75), (1.1, .2, 'in_quad')])                    # hiccup
    c.scale('chest_breath', [(0, 1), (.35, 1), (.5, (1.1, 1.05, 1.2), 'out_quad'), (.9, 1)])
    c.key(0, dict(fing_l=(0, 0, 18), index_l=(0, 0, 8), thumb_l=(0, 0, 0)))
    h = on(c)
    h.pipe(0, (6.4, 25, -6), 20, -44).add('aim', lambda t: np.stack([12 * np.sin(2 * np.pi * (t / L - .4)), 6 * np.sin(2 * np.pi * (t / L - .7)), 0 * t], -1))
    h.left(0, (-9.4, 11.6, -2), (-.25, -.95, -.1), (.9, -.2, -.2), pole=(-1, -.2, .5)).add('wrist', lambda t: np.stack([3 * np.sin(2 * np.pi * (t / L - .35)), 1.2 * np.sin(2 * np.pi * (2 * t / L - .3)), 4 * np.sin(2 * np.pi * (t / L - .6))], -1))
    h.done()
    c.plant(LL, bend=[(24, 0, -4), -46])
    c.plant(LR, bend=[(24, 0, 4), -46])
    flaps(c)

    # ================================================================================================ death: overinflated for a moment, then all of it comes out
    c = clip('death', 1.7)
    c.key(0, 'rest')
    c.key(.14, {'body': dict(pos=(0, 1.5, 0), rot=(6, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(6, 0, 0)), 'torso': (18, 0, 0), 'neck': (8, 0, 0), 'head': (4, 0, 0)}, 'out_cubic')
    c.key(.30, {'body': dict(pos=(0, 1.2, 0), rot=(6, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(6, 0, 0)), 'torso': (20, 0, 0), 'neck': (8, 0, 0), 'head': (4, 0, 4)}, 'linear')
    c.key(.62, {'body': dict(pos=(0, -6, 1), rot=(4, 24, 6)), 'hips': dict(pos=(0, 0, 0), rot=(-14, 0, 0)), 'torso': (-36, 0, 14), 'neck': (-10, 0, 0), 'head': (-10, 0, 16)}, 'in_out_sine')
    c.key(.90, {'body': dict(pos=(0, -9.6, 3), rot=(38, 30, 2)), 'hips': dict(pos=(0, 0, 0), rot=(6, 0, 0)), 'torso': (-10, 0, -6), 'neck': (16, 0, 0), 'head': (16, 0, -12)}, 'in_quad')
    c.key(1.08, {'body': dict(pos=(0, -13.4, 6), rot=(88, 34, 0)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (-10, 0, 0), 'neck': (30, 0, 0), 'head': (0, 10, 0)}, 'in_quad')
    c.key(1.18, {'body': dict(pos=(0, -12.2, 6), rot=(84, 34, 0)), 'hips': dict(pos=(0, 0, 0), rot=(-6, 0, 0)), 'torso': (-14, 0, 0), 'neck': (22, 0, 0), 'head': (-8, 20, 6)}, 'out_quad')
    c.key(1.30, {'body': dict(pos=(0, -13.4, 6), rot=(88, 34, 0)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (-8, 0, 0), 'neck': (30, 0, 0), 'head': (-6, 30, 8)}, 'in_quad')
    c.key(0, {b: (0, 0, 0) for b in LL + LR})
    c.key(.14, {'thigh_l': (-4, 0, 0), 'shin_l': (8, 0, 0), 'foot_l': (-20, 0, 0), 'thigh_r': (-4, 0, 0), 'shin_r': (6, 0, 0), 'foot_r': (-20, 0, 0)}, 'out_cubic')
    c.key(.30, {'thigh_l': (-4, 0, 0), 'shin_l': (8, 0, 0), 'foot_l': (-20, 0, 0), 'thigh_r': (-4, 0, 0), 'shin_r': (6, 0, 0), 'foot_r': (-20, 0, 0)}, 'linear')
    c.key(.62, {'thigh_l': (56, 0, -16), 'shin_l': (-92, 0, 0), 'foot_l': (32, 0, 0), 'thigh_r': (52, 0, 16), 'shin_r': (-96, 0, 0), 'foot_r': (36, 0, 0)}, 'in_out_sine')
    c.key(.90, {'thigh_l': (60, 0, -20), 'shin_l': (-60, 0, 0), 'foot_l': (10, 0, 0), 'thigh_r': (74, 0, 14), 'shin_r': (-80, 0, 0), 'foot_r': (0, 0, 0)}, 'linear')
    c.key(1.10, {'thigh_l': (34, 0, -22), 'shin_l': (-30, 0, 0), 'foot_l': (-26, 0, 0), 'thigh_r': (72, 0, 10), 'shin_r': (-90, 0, 0), 'foot_r': (0, 0, 0)}, 'in_out_sine')
    c.key(1.30, {'thigh_l': (-2, 0, -20), 'shin_l': (-4, 0, 0), 'foot_l': (-34, 0, 14), 'thigh_r': (48, 0, 8), 'shin_r': (-104, 0, 0), 'foot_r': (-16, 0, 0)}, 'in_quad')
    c.key(0, 'face').key(.14, 'puff', 'out_back', amount=2.2).key(.30, 'puff', 'linear', amount=2.3).key(.38, 'spit', 'out_quad').key(.95, 'spit', 'linear').key(1.08, 'face').key(1.2, {'jaw': (-24, 0, 0)}, 'out_quad').key(1.7, {'jaw': (-18, 0, 6)})
    rat = lambda a: (lambda t: a[None] * (np.sin(2 * np.pi * 21 * t) * np.clip((t - .30) / .05, 0, 1) * np.clip((1.0 - t) / .5, 0, 1))[:, None])
    c.add('lips', rat(np.array([.3, .25, 0.])), 'pos').add('torso', rat(np.array([0, 4., 5.]))).add('head', rat(np.array([3., 0, -6.])))      # pffffffrrrt
    c.scale('chest_breath', [(0, 1), (.14, (1.35, 1.14, 1.75), 'out_back'), (.30, (1.38, 1.15, 1.8), 'linear'), (.95, (.8, .92, .62), 'in_out_sine'), (1.38, (.8, .92, .62), 'linear'), (1.48, (.9, .97, .85)), (1.7, (.78, .9, .6))])
    lids(c, [(0, 0, 'linear'), (.3, 0, 'linear'), (.42, .8, 'smooth'), (1.05, .8, 'linear'), (1.2, .45, 'smooth'), (1.55, .45, 'linear'), (1.7, 1, 'smooth')])
    eyes(c, [(0, 0, 0, 0, 'linear'), (.14, 0, 0, .55, 'out_quad'), (.4, 0, 0, .55, 'linear'), (1.2, 0, .5, .2, 'smooth')])
    c.scale('bubble', [(0, DEF), (.14, .9, 'out_quad'), (.28, 1.0, 'linear'), (.32, .05, 'out_quad'), (1.7, .05, 'linear')])
    c.rot('goggles', [(0, 0), (1.05, 0, 'linear'), (1.14, (-12, 0, 6), 'out_quad'), (1.28, (-24, 0, 10), 'in_quad')])
    c.key(.14, dict(fing_l=(0, 0, -14), index_l=(0, 0, -18), thumb_l=(-34, 0, 0)), 'out_cubic').key(.62, dict(fing_l=(0, 0, 20), index_l=(0, 0, 10), thumb_l=(0, 0, 0))).key(1.7, dict(fing_l=(0, 0, 30), index_l=(0, 0, 12), thumb_l=(0, 0, 0)))
    h = on(c)
    h.pipe(0).pipe(.14, (8.4, 27, -3), -24, 8, 'out_cubic').pipe(.30, (8.4, 27, -3), -26, 6, 'linear').pipe(.62, (6.4, 22, -6), 4, -30).pipe(.92, (8, 25, -5), -30, 10)
    h.pipe(1.12, (10, 24.6, 1.6), -62, 7, 'in_quad').pipe(1.24, (10, 24.8, 1.6), -62, 13, 'out_quad').pipe(1.36, (10, 24.6, 1.6), -62, 7, 'in_quad')
    h.left(0).left(.14, (-15.6, 27.6, -3), (-.9, .4, -.2), (.1, .2, -.95), 'out_cubic', pole=(-1, -.6, .4)).left(.30, (-15.8, 27.8, -3), (-.9, .4, -.2), (.1, .2, -.95), 'linear', pole=(-1, -.6, .4))
    h.left(.62, (-9, 14, -5), (-.2, -.9, -.4), (.9, -.2, 0)).left(.90, (-11, 30, -8), (-.4, .7, -.6), (.7, 0, -.6), pole=(-1, 0, .4)).left(1.12, (-13.6, 36.4, 1.6), (-.6, .8, .1), (.2, 0, -1), 'in_quad', pole=(-1, -.2, .2))
    h.left(1.24, (-13.2, 36, -.4), (-.6, .8, .1), (.2, 0, -1), 'out_quad', pole=(-1, -.2, .2)).left(1.34, (-13.6, 36.4, 1.6), (-.6, .8, .1), (.2, 0, -1), 'in_quad', pole=(-1, -.2, .2))
    h.done()
    flaps(c, .8)
    c.mark('pop', .31).mark('thud', 1.08)

    # ================================================================================================ spawn: the bubble he slept in is gone, gravity is not
    c = clip('spawn', 1.25)
    CURL = {'body': dict(pos=(0, 5, 0), rot=(26, 0, -14)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (-52, 0, 0), 'neck': (-14, 0, 0), 'head': (-10, 0, 20),
            'thigh_l': (92, 0, -4), 'shin_l': (-118, 0, 0), 'foot_l': (-20, 0, 0), 'thigh_r': (84, 0, 4), 'shin_r': (-112, 0, 0), 'foot_r': (-26, 0, 0)}
    c.key(0, CURL, 'linear')
    c.key(.30, {**CURL, 'body': dict(pos=(0, 6.4, 0), rot=(22, 0, -8))}, 'in_out_sine')
    c.key(.42, {'body': dict(pos=(0, 7.4, 0), rot=(8, 0, 6)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (4, 0, 0), 'neck': (14, 0, 0), 'head': (10, 0, -6),
                'thigh_l': (30, 0, -30), 'shin_l': (-30, 0, 0), 'foot_l': (-20, 0, 0), 'thigh_r': (16, 0, 34), 'shin_r': (-40, 0, 0), 'foot_r': (-26, 0, 0)}, 'out_cubic')
    LAND = {'thigh_l': (0, 0, 0), 'shin_l': (0, 0, 0), 'foot_l': (0, 0, 0), 'thigh_r': (0, 0, 0), 'shin_r': (0, 0, 0), 'foot_r': (0, 0, 0)}
    c.key(.60, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (0, 0, 0), 'neck': (6, 0, 0), 'head': (6, 0, 0), **LAND}, 'in_quad')
    c.key(.70, {'body': dict(pos=(0, -7, .6), rot=(-4, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(-8, 0, 0)), 'torso': (-26, 0, 0), 'neck': (16, 0, 0), 'head': (-10, 0, 8),
                'thigh_l': (58, 0, -10), 'shin_l': (-84, 0, 0), 'foot_l': (36, 0, 0), 'thigh_r': (54, 0, 10), 'shin_r': (-86, 0, 0), 'foot_r': (42, 0, 0)}, 'out_cubic')
    c.key(.90, {'body': dict(pos=(0, .4, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (10, 8, 0), 'neck': (0, 0, 0), 'head': (2, 24, -4), **LAND}, 'in_out_sine')
    c.key(1.08, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (0, -6, 0), 'neck': (0, 0, 0), 'head': (2, -22, 2), **LAND}).key(1.25, 'rest')
    lids(c, [(0, 1, 'linear'), (.34, 1, 'linear'), (.40, 0, 'out_quad'), (.66, 0, 'linear'), (.70, .8, 'out_quad'), (.80, 0, 'out_quad')])
    eyes(c, [(0, 0, 0, 0, 'linear'), (.4, 0, 0, 0, 'linear'), (.46, 0, -.6, .2, 'out_quad'), (.84, 0, 0, 0, 'smooth'), (.90, -.4, 0, 0, 'smooth'), (1.05, .4, 0, 0, 'smooth'), (1.25, 0, 0, 0, 'smooth')])
    c.key(0, {'jaw': (8, 0, 0)}, 'linear').key(.34, {'jaw': (4, 0, 0)}).key(.42, {'jaw': (-26, 0, 0)}, 'out_quad').key(.6, {'jaw': (-20, 0, 0)}).key(.7, {'jaw': (12, 0, 0)}, 'out_quad').key(.95, {'jaw': (-10, 0, 0)}).key(1.25, {'jaw': (0, 0, 0)})
    c.sway('chest_breath', 'z', .1, .5, phase=.25, channel='scale', start=0, end=.34)
    c.key(0, dict(fing_l=(0, 0, 40), index_l=(0, 0, 30), thumb_l=(0, 0, 0)), 'linear').key(.3, dict(fing_l=(0, 0, 40), index_l=(0, 0, 30), thumb_l=(0, 0, 0))).key(.42, OPEN, 'out_quad').key(1.0, OPEN).key(1.25, FLAT)
    h = on(c)
    h.pipe(0, (4, 28.6, -7), 20, -48, 'linear').pipe(.32, (4, 28.6, -7), 20, -46).pipe(.42, (8, 28, -4), -20, 12, 'out_cubic').pipe(.60, (7, 30, -4), 10, 24).pipe(.72, (6, 26.6, -6), 34, -20, 'out_cubic').pipe(.95, (5.6, 29, -5.4), 36, -28).pipe(1.25)
    h.left(0, (-3.4, 27.4, -8), (.8, .6, -.1), (.2, 0, 1), 'linear', pole=(-.6, -1, 0)).left(.32, (-3.4, 27.4, -8), (.8, .6, -.1), (.2, 0, 1), pole=(-.6, -1, 0))
    h.left(.42, (-14, 32, -3), (-.7, .7, 0), (.3, 0, -.9), 'out_cubic', pole=(-1, -.3, .4)).left(.60, (-11, 38, -2), (-.4, .9, 0), (.4, 0, -.9), pole=(-1, 0, .4)).left(.72, (-14, 22, -3), (-.9, 0, -.3), (0, -1, 0), 'out_cubic', pole=(-1, .4, .4))
    h.left(.95, (-9, 26, -8), (-.1, .8, -.5), (.8, 0, -.5)).left(1.25)
    h.done()
    flaps(c, .8)
    c.mark('pop', .34).mark('step', .60)

    # ================================================================================================ select: the biggest one yet
    L = 7.4
    c = clip('select', L, True)
    c.pos('hips', [(0, (0, 0, 0)), (.7, (.8, -.3, 0)), (1.45, (0, -.4, 0)), (1.95, (0, .1, -.6)), (2.3, (0, -.9, .8)), (3.7, (0, -1.4, 1.2)), (4.15, (.6, 0, 0)), (4.6, (.8, 0, 0)),
                   (4.72, (0, -3.2, 1.6), 'out_quart'), (5.0, (0, -2.2, 1.0)), (5.6, (0, -2.0, .8)), (6.3, (.4, -.4, 0)), (6.8, (0, 0, 0))])
    c.rot('hips', [(0, 0), (.7, (0, -4, 3)), (1.45, 0), (3.7, (-3, 0, 0)), (4.2, (0, 6, -3)), (4.6, (0, 6, -3)), (4.72, (-10, 0, 0), 'out_quart'), (5.6, (-6, 0, 0)), (6.3, (0, -3, 2)), (6.8, 0)])
    A = m.poses['aim'].d
    c.rot('torso', [(0, 0), (.45, (-9, 8, -2)), (1.0, (-4, -8, -6)), (1.45, (-14, 0, 0)), (1.98, (16, 0, 3)), (2.35, (-8, 0, 4)), (2.8, (-2, 0, 4)), (3.25, (4, 0, 4)), (3.7, (11, 0, 4)), (4.15, (2, -10, 4)), (4.6, (4, -12, 6)),
                     (4.72, (30, 0, 0), 'out_quart'), (4.95, (22, 0, 0)), (5.6, (20, 0, 0)), (6.0, (2, 0, 4)), (6.35, (-8, 6, -4)), (6.8, (-2, 0, 0)), (7.1, 0)])
    c.rot('neck', [(0, 0), (.45, (6, 0, 0)), (1.45, (-4, 0, 0)), (1.98, (10, 0, 0)), (2.35, (18, 0, 0)), (3.7, (12, 0, 0)), (4.15, (4, 0, 0)), (4.72, (16, 0, 0), 'out_quart'), (5.6, (12, 0, 0)), (6.2, (0, 0, 0))])
    c.rot('head', [(0, 0), (.3, (5, -8, -4)), (.6, (-6, -6, -8)), (.95, (4, 10, 4)), (1.25, (-4, 8, -4)), (1.5, (-6, 0, 0)), (1.98, (14, -4, -4)), (2.35, (-9, -6, -7)), (3.7, (-7, -6, -7)), (4.1, (2, -14, -8), 'out_back'), (4.35, (-4, -10, -14)), (4.6, (4, -12, -12)),
                    (4.72, (-10, 0, 0), 'out_quart'), (5.6, (-9, 0, 0)), (5.95, (6, -10, -10)), (6.2, (-4, 6, 6)), (6.45, (5, 4, -8)), (6.7, (-5, -6, -4)), (7.0, 0)])
    chatter(c, [(.05, 1.35), (5.98, 7.25)], seed=8)
    c.key(1.4, FACE).key(1.55, {'jaw': (-24, 0, 0)}, 'out_quad').key(1.95, {'jaw': (-28, 0, 0), 'brow_l': dict(rot=(0, 0, -16), pos=(0, 1, 0)), 'brow_r': dict(rot=(0, 0, 14), pos=(0, 1, 0))}, 'linear')
    c.key(2.3, 'puff', 'out_back', amount=1.2)
    for i, t in enumerate((2.72, 3.12, 3.5)):                                                         # three great puffs
        c.key(t - .1, 'puff', amount=1.5 + .25 * i).key(t + .06, 'puff', 'out_quad', amount=.95 + .2 * i)
    c.key(3.66, 'puff', amount=1.9).key(3.85, FACE, 'out_back').key(4.1, {'jaw': (-6, 0, 0), 'brow_l': dict(rot=0, pos=(0, 1.1, 0)), 'brow_r': dict(rot=0, pos=(0, 1, 0))}).key(4.6, {'jaw': (-9, 0, 0), 'brow_l': dict(rot=0, pos=(0, 1.1, 0)), 'brow_r': dict(rot=0, pos=(0, 1, 0))})
    c.key(4.7, {'jaw': (13, 0, 0), 'brow_l': dict(rot=0, pos=(0, .6, 0)), 'brow_r': dict(rot=0, pos=(0, .6, 0))}, 'out_quart').key(5.72, {'jaw': (13, 0, 0), 'brow_l': dict(rot=0, pos=0), 'brow_r': dict(rot=0, pos=0)}, 'linear').key(5.95, FACE, 'out_back')
    c.scale('chest_breath', [(0, 1), (1.4, (.96, .99, .9)), (1.98, (1.25, 1.09, 1.5), 'in_out_sine'), (2.35, (1.2, 1.07, 1.42)), (2.72, (1.12, 1.03, 1.26)), (2.9, (1.13, 1.03, 1.28)), (3.12, (1.05, 1, 1.1)), (3.3, (1.06, 1, 1.12)), (3.6, (.92, .97, .84)), (4.1, 1),
                              (4.72, (1.1, .92, .8), 'out_quart'), (5.0, 1), (5.8, 1), (6.05, (1.05, 1.02, 1.1)), (7.0, 1)])
    B = [(0, DEF), (2.32, DEF * .8), (2.62, .42), (2.78, .82, 'out_back'), (3.02, .8), (3.18, 1.2, 'out_back'), (3.40, 1.18), (3.56, 1.6, 'out_back'), (4.6, 1.6, 'linear'), (4.64, 1.95, 'out_quad'), (4.655, .04, 'linear'), (5.9, .04, 'linear'), (6.6, DEF * 1.15, 'out_back'), (6.8, DEF)]
    c.scale('bubble', B)
    c.sway('bubble', 'x', .035, .37, channel='scale', start=3.5, end=4.62).sway('bubble', 'y', .035, .37, phase=.5, channel='scale', start=3.5, end=4.62)
    # the goggles have an opinion
    c.rot('goggles', [(0, 0), (4.62, 0, 'linear'), (4.70, (14, 0, 0), 'out_quad'), (4.86, (-30, 0, 5), 'in_quad'), (4.93, (-25, 0, 5), 'out_quad'), (5.0, (-29, 0, 5), 'in_quad'), (5.58, (-29, 0, 5), 'linear'), (5.84, (6, 0, 0), 'out_back'), (6.0, 0)])
    for b, a in (('hair_front', -34), ('hair_crown', -30), ('hair_back', -16), ('hair_side', -20)):
        c.rot(b, [(0, 0), (4.62, 0, 'linear'), (4.70, (-a, 0, 0), 'out_quart'), (5.3, (-a * .55, 0, 0)), (6.3, 0)])
    lids(c, [(0, 0, 'linear'), (1.55, 0, 'linear'), (1.95, .15, 'smooth'), (3.3, .1, 'linear'), (3.62, .6, 'smooth'), (3.82, 0, 'out_quad'), (4.62, 0, 'linear'), (4.68, 1, 'out_quad'), (5.5, 1, 'linear'), (5.8, .0, 'out_quad'), (6.1, 0, 'linear'), (6.15, 1, 'out_quad'), (6.2, 1, 'linear'), (6.29, 0, 'out_quad'), (7.4, 0, 'linear')])
    eyes(c, [(0, 0, 0, 0, 'smooth'), (1.5, 0, .3, 0, 'smooth'), (2.3, 0, 0, .2, 'smooth'), (2.7, 0, -.2, .5, 'smooth'), (3.6, 0, -.3, .6, 'linear'), (3.85, 0, 0, 0, 'out_quad'), (4.25, .4, 0, 0, 'smooth'), (5.7, 0, 0, 0, 'linear'), (6.4, 0, 0, 0, 'linear'), (6.5, -.4, -.4, 0, 'out_quad'), (6.8, -.4, -.4, 0, 'linear'), (6.9, 0, 0, 0, 'out_quad')])
    c.key(0, FLAT).key(.3, OPEN).key(1.4, OPEN).key(2.2, GRIP).key(3.7, GRIP).key(3.95, OPEN).key(4.45, dict(fing_l=(0, 0, 60), index_l=(0, 0, 100), thumb_l=(0, 0, 70))).key(4.56, dict(fing_l=(0, 0, 60), index_l=(0, 0, 104), thumb_l=(0, 0, 74)), 'linear')
    c.key(4.6, dict(fing_l=(0, 0, 40), index_l=(0, 0, -14), thumb_l=(0, 0, 10)), 'in_quad').key(4.72, OPEN, 'out_quart').key(5.3, POINT).key(5.9, POINT).key(6.2, OPEN).key(6.7, OPEN).key(7.1, FLAT)
    h = on(c)
    h.pipe(0).pipe(1.4, (5.4, 28.4, -5.8), 34, -36).pipe(1.98, (6.6, 28.6, -4), 40, -20)
    aim_hands(h, 2.32, 0, -14, 14)
    aim_hands(h, 3.66, 0, 2, 14, 'in_out_sine')
    h.pipe(4.1, (6.4, 24.6, -6), 26, 24, 'in_out_sine').pipe(4.58, (6.2, 24.4, -6), 24, 26, 'smooth').pipe(4.72, (7.4, 27, -3), 20, 50, 'out_quart').pipe(5.0, (7, 27, -4), 22, 38).pipe(5.6, (7, 26.6, -4), 24, 30).pipe(6.5, (5.6, 28.4, -5.6), 36, -36).pipe(6.9)
    h.grip(1.98, hands.g0).grip(4.1, 11).grip(6.0, hands.g0).pole_r(1.98, hands.pr).pole_r(4.1, hands.pr)
    h.left(0).left(.15).left(.45, (-9.6, 23.4, -7.6), (-.35, .45, -.8), (.55, .7, -.2), 'out_cubic').left(.8, (-13.6, 26.4, -4.6), (-.75, .55, -.4), (.4, .5, -.75)).left(1.05, (-9.4, 22.6, -8), (-.2, .3, -.9), (.6, .7, 0)).left(1.35, (-14.4, 27.4, -3), (-.8, .55, -.2), (.35, .3, -.85))
    h.left(1.98, (-12.6, 23.4, -3), (-.7, -.2, -.6), (.5, -.6, -.4))
    h.left(4.1, (-6.6, 30, -10), (.1, .9, -.3), (.7, 0, .6), pole=(-1, -.4, 0)).left(4.45, (-1.6, 28.2, -13.6), (.4, .3, -.85), (.2, .9, .4), pole=(-1, -.3, 0)).left(4.56, (-1.8, 28.4, -13), (.4, .3, -.85), (.2, .9, .4), 'linear', pole=(-1, -.3, 0))
    h.left(4.6, (-1.0, 28, -14), (.4, .2, -.9), (.2, .9, .4), 'in_quad', pole=(-1, -.3, 0)).left(4.72, (-13.4, 30.6, -5), (-.7, .7, -.2), (.3, .2, -.9), 'out_quart', pole=(-1, -.4, .4)).left(5.2, (-12, 27, -6), (-.6, .6, -.4), (.4, .1, -.9))
    h.left(5.52, (-4.6, 30.6, -8.6), (.35, .8, .3), (.6, -.4, .7), pole=(-1, -.6, .2)).left(5.84, (-6, 36.2, -8.8), (.4, .85, .2), (.6, -.3, .7), pole=(-1, -.4, .2)).left(6.1, (-11.4, 27.6, -7), (-.5, .7, -.5), (.4, .5, -.7))
    h.left(6.45, (-13.6, 25.4, -5.4), (-.8, .35, -.4), (.3, .9, -.2)).left(6.7, (-13, 26.4, -5.4), (-.8, .4, -.4), (.3, .9, -.2)).left(7.1)
    for k in h.k.values():
        k.sort(key=lambda q: q[0])
    h.done()
    feet(c)
    flaps(c)
    c.mark('blow', 2.68).mark('blow', 3.08).mark('blow', 3.46).mark('pop', 4.65)

    # ================================================================================================ victory: a fanfare that gets out of hand
    L = 4.0
    c = clip('victory', L, True)
    UP = 22.
    toot = [.55, .95, 1.55]
    c.key(0, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, -.6, 0), rot=(0, 0, 0)), 'torso': (2, 0, 4), 'neck': (12, 0, 0), 'head': (-4, -6, -7)})
    c.key(.40, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, -1.6, 0), rot=(0, 0, 0)), 'torso': (10, 0, 4), 'neck': (14, 0, 0), 'head': (2, -6, -7)})
    for t in (.55, .95):
        c.key(t, {'hips': dict(pos=(0, -2.4, 0), rot=(-3, 0, 0)), 'torso': (-8, 0, 4), 'neck': (18, 0, 0), 'head': (-6, -6, -7)}, 'out_quad')
        c.key(t + .22, {'hips': dict(pos=(0, -.6, 0), rot=(0, 0, 0)), 'torso': (6, 0, 4), 'neck': (14, 0, 0), 'head': (0, -6, -7)})
    c.key(1.40, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, -3.4, .6), rot=(-6, 0, 0)), 'torso': (18, 0, 4), 'neck': (16, 0, 0), 'head': (8, -6, -7)}, 'in_out_sine')
    c.key(1.75, {'body': dict(pos=(0, .4, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(4, 0, 0)), 'torso': (0, 0, 4), 'neck': (18, 0, 0), 'head': (2, -6, -7)})
    c.key(2.20, {'body': dict(pos=(0, 6, 0), rot=(6, 0, -6)), 'hips': dict(pos=(0, 0, 0), rot=(6, 0, 0)), 'torso': (6, 0, 4), 'neck': (18, 0, 0), 'head': (6, -6, -7)}, 'in_out_sine')
    c.key(2.60, {'body': dict(pos=(0, 9.4, 0), rot=(-4, 0, 7)), 'hips': dict(pos=(0, 0, 0), rot=(2, 0, 4)), 'torso': (2, 0, 4), 'neck': (16, 0, 0), 'head': (-14, -6, -7)}, 'in_out_sine')
    c.key(2.95, {'body': dict(pos=(0, 8.6, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (0, 0, 4), 'neck': (14, 0, 0), 'head': (-16, -6, -7)}, 'in_out_sine')
    c.key(3.18, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'torso': (0, 0, 4), 'neck': (14, 0, 0), 'head': (0, -6, -7)}, 'in_quad')
    c.key(3.30, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, -7.6, 1), rot=(-10, 0, 0)), 'torso': (-26, 0, 0), 'neck': (14, 0, 0), 'head': (-10, 0, 0)}, 'out_cubic')
    c.key(3.62, {'body': dict(pos=(0, 0, 0), rot=(0, 0, 0)), 'hips': dict(pos=(0, .2, 0), rot=(0, 0, 0)), 'torso': (4, 6, -4), 'neck': (4, 0, 0), 'head': (8, -8, -12)}, 'in_out_sine')
    c.key(0, 'puff', amount=.8)
    for t in toot[:2]:
        c.key(t - .12, 'puff', amount=1.3).key(t + .04, 'spit', 'out_quad').key(t + .2, 'puff', amount=.9)
    c.key(1.36, {'jaw': (-24, 0, 0), 'lips': dict(pos=0, scale=1), 'cheek_l': dict(scale=1, pos=0), 'cheek_r': dict(scale=1, pos=0)}).key(1.52, 'puff', 'out_back', amount=1.5).key(2.5, 'puff', 'linear', amount=1.9)
    c.key(2.8, 'spit').key(3.1, 'spit', 'linear').key(3.3, {'jaw': (13, 0, 0)}).key(3.55, FACE, 'out_back').key(3.8, 'puff', amount=.8)
    c.scale('chest_breath', [(0, 1), (.4, (1.1, 1.03, 1.2)), (1.1, 1), (1.4, (1.24, 1.09, 1.5)), (2.7, (.9, .96, .8), 'linear'), (3.3, (1.05, .9, 1)), (3.65, 1)])
    c.scale('bubble', [(0, .2), (.5, .2), (.6, .75, 'out_back'), (.86, .25), (.92, .25, 'linear'), (1.02, .85, 'out_back'), (1.3, .2), (1.5, .2), (1.8, .9), (2.25, 1.6, 'in_out_sine'), (2.6, 1.7), (2.95, 1.1), (3.18, .3, 'in_quad'), (4.0, .2)])
    lids(c, [(0, 0, 'linear'), (1.9, 0, 'linear'), (2.2, .1, 'smooth'), (3.2, 0, 'linear'), (3.28, 1, 'out_quad'), (3.42, 1, 'linear'), (3.52, 0, 'out_quad')])
    eyes(c, [(0, 0, 0, .2, 'smooth'), (1.5, 0, .2, .4, 'smooth'), (2.1, 0, .3, .5, 'smooth'), (2.35, 0, .3, .5, 'linear'), (2.5, 0, -.7, 0, 'out_quad'), (3.1, 0, -.7, 0, 'linear'), (3.3, 0, 0, .2, 'smooth')])
    c.key(0, GRIP)
    h = on(c)
    aim_hands(h, 0, 0, UP - 6)
    aim_hands(h, .40, 0, UP)
    for t in toot[:2]:
        aim_hands(h, t, 0, UP + 14, 0, 'out_quad')
        aim_hands(h, t + .22, 0, UP)
    aim_hands(h, 1.40, 0, UP - 16)
    aim_hands(h, 1.80, 0, UP + 14)
    aim_hands(h, 2.25, 0, UP + 40, 0)
    aim_hands(h, 2.60, 0, UP + 44, 6)
    aim_hands(h, 2.95, 0, UP + 34, 0)
    aim_hands(h, 3.18, 0, UP + 20, 0, 'in_quad')
    aim_hands(h, 3.30, 0, -10, 0, 'out_cubic')
    aim_hands(h, 3.62, 0, UP - 8)
    h.done()

    def march(s, first):
        """Stamping on the beat, then nothing left to stamp on."""
        b = {'l': LL, 'r': LR}[s]
        k = -1 if s == 'l' else 1
        st = [(0, 0, 0, 0)]
        up = lambda t, a=1.: st.append((t, 52 * a, -78 * a, 26 * a))
        dn = lambda t: st.append((t, 0, 0, 0))
        if first:
            dn(.34), up(.75, .9), dn(.95), dn(1.75)
        else:
            up(.36, .9), dn(.55), dn(.96), up(1.16), dn(1.38), dn(1.75)
        st.extend([(2.05, 4, -10, -34), (2.3, 40 if first else -20, -40, -20), (2.52, -20 if first else 42, -36, -20), (2.74, 40 if first else -18, -44, -20), (2.96, 10, -14, -20), (3.18, 0, 0, 0)])
        return b, k, st

    for s, first in (('l', True), ('r', False)):
        b, k, st = march(s, first)
        T = np.array([q[0] for q in st] + [L])
        for j, bone in enumerate(b):
            V = np.array([q[1 + j] for q in st] + [0.])

            def fn(t, T=T, V=V):
                i = np.clip(np.searchsorted(T, t, side='right') - 1, 0, len(T) - 2)
                x = np.clip((t - T[i]) / (T[i + 1] - T[i]), 0, 1)
                x = .5 - .5 * np.cos(np.pi * x)
                return V[i] + (V[i + 1] - V[i]) * x
            # standing: solved so the sole stays down while the hips bounce; lifted or in the air: these angles
            c.add(bone, lambda t, f=fn: np.stack([f(t), 0 * t, 0 * t], -1))
    stand(c, LL, (24, 0, -6))
    stand(c, LR, (24, 0, 6))
    flaps(c)
    for t in toot:
        c.mark('toot', t)
    c.mark('step', 3.2)

    # ================================================================================================ emote: leaning on things, an introduction
    L = 3.3
    c = clip('emote', L)
    LEAN = {'hips': dict(pos=(1.8, -.8, 0), rot=(0, 0, -8)), 'torso': (0, -6, -9), 'neck': (0, 0, 4), 'head': (6, -14, 10)}
    c.key(0, 'rest').key(.42, LEAN, 'in_out_cubic').key(1.25, {**LEAN, 'head': (2, -20, 14)}, 'linear')
    c.key(1.36, {'hips': dict(pos=(2.6, -2.4, 0), rot=(0, 0, -14)), 'torso': (8, -4, -26), 'neck': (0, 0, -8), 'head': (10, -10, -14)}, 'in_quad')
    c.key(1.55, {'hips': dict(pos=(3.4, -9.4, 0), rot=(-6, 0, -20)), 'torso': (-20, -4, -30), 'neck': (10, 0, 6), 'head': (14, 0, 22)}, 'out_cubic')
    c.key(1.72, {'hips': dict(pos=(3.2, -8.4, 0), rot=(-6, 0, -18)), 'torso': (-16, -4, -26), 'neck': (10, 0, 6), 'head': (10, 0, 18)})
    c.key(2.10, {'hips': dict(pos=(3.2, -8.8, 0), rot=(-6, 0, -18)), 'torso': (-15, -4, -27), 'neck': (10, 0, 8), 'head': (4, -8, 24)}, 'linear')
    c.key(2.42, {'hips': dict(pos=(-.4, .2, 0), rot=(0, 6, 4)), 'torso': (-2, 14, 6), 'neck': (0, 0, 0), 'head': (4, -16, -12)}, 'in_out_cubic').key(2.95, {'hips': dict(pos=(-.4, 0, 0), rot=(0, 6, 4)), 'torso': (-2, 14, 6), 'neck': (0, 0, 0), 'head': (6, -16, -14)}, 'linear').key(3.3, 'rest')
    chatter(c, [(.2, 1.25)], seed=21)
    c.key(1.28, FACE).key(1.36, {'jaw': (-26, 0, 0), 'brow_l': dict(rot=(0, 0, -22), pos=(0, 1.1, 0)), 'brow_r': dict(rot=(0, 0, 20), pos=(0, 1.1, 0))}, 'out_quad').key(1.55, {'jaw': (13, 0, 0), 'brow_l': dict(rot=(0, 0, -22), pos=(0, 1.1, 0)), 'brow_r': dict(rot=(0, 0, 20), pos=(0, 1.1, 0))}, 'out_quad')
    c.key(2.12, {'jaw': (13, 0, 0), 'brow_l': dict(rot=(0, 0, -22), pos=(0, 1.1, 0)), 'brow_r': dict(rot=(0, 0, 20), pos=(0, 1.1, 0))}, 'linear').key(2.42, {'jaw': (-8, 0, 4), 'brow_l': dict(rot=(0, 0, 0), pos=(0, 1.0, 0)), 'brow_r': dict(rot=(0, 0, 0), pos=(0, -.4, 0))}, 'out_back')
    c.key(2.9, {'jaw': (-8, 0, 4), 'brow_l': dict(rot=(0, 0, 0), pos=(0, 1.0, 0)), 'brow_r': dict(rot=(0, 0, 0), pos=(0, -.4, 0))}, 'linear').key(3.3, FACE)
    lids(c, [(0, 0, 'linear'), (.4, .3, 'smooth'), (1.25, .3, 'linear'), (1.33, 0, 'out_quad'), (1.80, 0, 'linear'), (1.86, 1, 'out_quad'), (1.92, 0, 'out_quad'), (1.98, 1, 'out_quad'), (2.05, 0, 'out_quad'), (2.45, .15, 'smooth'), (3.3, 0, 'smooth')])
    c.scale('lid_r', [(2.5, (1, 1.8, 1), 'linear'), (2.58, (1, 6.6, 1), 'out_quad'), (2.78, (1, 6.6, 1), 'linear'), (2.88, (1, 1.5, 1), 'out_quad')])                                      # a wink
    eyes(c, [(0, 0, 0, 0, 'linear'), (1.25, .2, 0, 0, 'smooth'), (1.4, .4, -.5, 0, 'out_quad'), (1.7, 0, 0, 0, 'smooth'), (3.3, 0, 0, 0, 'linear')])
    GUN = dict(fing_l=(0, 0, 100), index_l=(0, 0, -2), thumb_l=(-60, 0, 0))
    c.key(0, FLAT).key(.4, OPEN).key(1.25, OPEN).key(1.4, dict(fing_l=(0, 0, -12), index_l=(0, 0, -16), thumb_l=(-30, 0, 0))).key(2.1, dict(fing_l=(0, 0, -8), index_l=(0, 0, -12), thumb_l=(-30, 0, 0))).key(2.42, GUN).key(3.0, GUN).key(3.3, FLAT)
    h = on(c)
    h.pipe(0).grip(0, hands.g0).pipe(.42, (13.4, .8, -3), 40, 80, 'in_out_sine', 'root').grip(.42, 24.5).pipe(1.25, (13.4, .8, -3), 40, 80, 'linear', 'root').grip(1.25, 24.5, 'linear')
    h.pipe(1.36, (18, .8, -5), 60, 66, 'in_quad', 'root').grip(1.36, 24, 'linear').pipe(1.55, (25, .9, -8), 74, 40, 'out_quad', 'root').grip(1.55, 21).pipe(2.1, (25, .9, -8), 74, 40, 'linear', 'root').grip(2.1, 21, 'linear').pipe(2.42, (6, 28, -4), 34, -30, 'in_out_sine').grip(2.42, hands.g0).pipe(3.3)
    h.pole_r(0, hands.pr).pole_r(.42, (.4, -1, .5)).pole_r(2.1, (.4, -1, .5), 'linear').pole_r(2.42, hands.pr)
    h.left(0).left(.4, (-9.6, 25.4, -7), (-.3, .6, -.7), (.5, .7, -.4), 'out_cubic').left(.7, (-11.4, 23.6, -6.6), (-.6, .3, -.7), (.4, .85, -.3)).left(1.0, (-9.4, 25.6, -7.4), (-.3, .7, -.6), (.5, .6, -.5)).left(1.25, (-10.4, 24, -7), (-.5, .4, -.7), (.4, .8, -.3))
    h.left(1.38, (-13, 33, -4), (-.6, .8, 0), (.3, 0, -.95), 'out_quad', pole=(-1, -.1, .4)).left(1.55, (-15.6, 28.6, -3), (-.95, .2, -.1), (0, -.5, -.85), 'out_cubic', pole=(-1, -.2, .4)).left(1.72, (-15.4, 30.4, -3), (-.9, .4, -.1), (0, -.4, -.9)).left(2.1, (-15.4, 29.8, -3), (-.9, .4, -.1), (0, -.4, -.9), 'linear')
    h.left(2.42, (-8.2, 25.4, -12.4), (.05, .15, -1), (.95, -.1, .1), 'in_out_cubic', pole=(-1, -.5, .3)).left(2.55, (-8.2, 27.4, -11), (0, .5, -.85), (.95, 0, 0), 'out_quad', pole=(-1, -.5, .3)).left(2.72, (-8.2, 25.6, -12.4), (.05, .15, -1), (.95, -.1, .1), pole=(-1, -.5, .3)).left(2.95, (-8.2, 25.4, -12.4), (.05, .15, -1), (.95, -.1, .1), 'linear', pole=(-1, -.5, .3)).left(3.3)
    h.done()
    feet(c)
    flaps(c)
    c.mark('slip', 1.3)

    # ================================================================================================ talk: mouth and free hand, on top of anything
    L = 3.4
    c = m.clip('talk', L, True)
    chatter(c, [(.05, .95), (1.1, 2.0), (2.2, 3.25)], seed=17, amp=1.05)
    c.key(0, OPEN).key(.9, OPEN).key(1.15, POINT).key(1.9, POINT).key(2.2, OPEN)
    h = on(c)
    h.left(0, (-9.6, 23.4, -7.6), (-.35, .45, -.8), (.55, .7, -.2)).left(.3, (-11.6, 25, -6.6), (-.65, .55, -.5), (.4, .75, -.3)).left(.6, (-9, 22.8, -8.4), (-.1, .35, -.9), (.6, .75, .1)).left(.9, (-11.4, 25.4, -6.6), (-.6, .6, -.5), (.3, .7, -.5))
    h.left(1.2, (-8.2, 27.6, -8.4), (-.1, .95, -.3), (.8, -.1, -.5)).left(1.42, (-8, 25.8, -9.2), (-.1, .8, -.6), (.8, 0, -.5)).left(1.62, (-8.2, 27.8, -8.4), (-.1, .95, -.3), (.8, -.1, -.5)).left(1.85, (-8, 26, -9.2), (-.1, .8, -.6), (.8, 0, -.5))
    h.left(2.25, (-14.4, 26.6, -4), (-.8, .5, -.3), (.3, .6, -.75)).left(2.55, (-12.8, 24.2, -6), (-.7, .3, -.6), (.3, .9, -.2)).left(2.8, (-14.2, 26.4, -4), (-.8, .5, -.3), (.3, .6, -.75)).left(3.1, (-10.6, 23.2, -7.4), (-.5, .4, -.8), (.5, .75, -.2))
    h.done(right=False)


def stand(c, chain, bend):
    """Legs that hold the sole on the ground wherever the added angles are zero and the body is not lifted."""
    adds = {b: [a for a in c.adds if a[0] == b and a[1] == 'rot'] for b in chain}
    c.adds = [a for a in c.adds if not (a[0] in chain and a[1] == 'rot')]
    c.plant(chain, bend=[bend, -40])
    c._solve()
    c.iks, c._solved = [], False
    n = max(int(round(c.length * 60)), 12)
    ts = np.linspace(0, c.length, n + 1)
    lift = c.value('body', 'pos', ts)[:, 1]
    free = np.clip(np.maximum(np.abs(sum(a[2](ts) for a in adds[chain[1]])).max(1) / 16, lift / 1.2), 0, 1)
    free = (free * free * (3 - 2 * free))[:, None]
    for b in chain:
        T, V = c.fixed.pop((b, 'rot'))
        c.fixed.pop((b, 'pos'), None)
        want = sum(a[2](ts) for a in adds[b])
        c.fixed[(b, 'rot')] = (ts, V * (1 - free) + want * free)
