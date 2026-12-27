"""The 56 ability icons. One function per icon: name = <hero>_<slot>. Coordinates are icon pixels, y down."""
import math

import numpy as np

from _pix import *                                              # noqa: F401,F403
from _pix import _CX, _CY
from _grounds import GROUND

ALL = {}


def icon(f):
    ALL[f.__name__] = f
    return f


def new(hero):
    return Icon(GROUND[hero][4])


def blob(*pts):
    """Closed smooth shape through the points."""
    P = [np.array(p, float) for p in pts]
    n, out = len(P), []
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        for t in np.arange(10) / 10:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return poly(*out)


def streak(ic, a, b, w, c, t=.85):
    """Speed line, fat at b."""
    ic.under(stroke([a, b], (0.6, w)), c, t)


def burst(ic, x, y, r1, r0, n, rot, c='#fff6dc', t=.9):
    ic.under(star(x, y, r1, r0, n, rot), c, t)


# ================================================================== HOPSA
def _seed(ic, x, y, rot, s=1.0):
    with at(x, y, rot, s):
        m = blob((0, -8), (2.6, -4), (4.3, 1), (3.2, 5), (0, 6.4), (-3.2, 5), (-4.3, 1), (-2.6, -4))
        ic.part(m, CREAM, ball(0, 0, 5.2, 8.5))
        ic.part(stroke([(0, -6), (0, 5)], (.5, 2.0, 1.2)), CHOCO, .5, line=False, within=m)
        if s > .8:
            ic.part(stroke([(-1, -5), (-3.3, 1), (-2.2, 5)], (.4, 1.3, .8), True), CHOCO, .58, line=False, within=m)
            ic.part(stroke([(1, -5), (3.3, 1), (2.2, 5)], (.4, 1.3, .8), True), CHOCO, .3, line=False, within=m)


def _foot(ic, shin=True, toes=True):
    """Side view, heel left, toes right, sole on y=0..3."""
    if shin:
        p = [(-5, -6), (-5.5, -12), (-4, -20)]
        ic.part(stroke(p, 4.4), MINT, tube(p, 4.4))
    m = blob((-9, -1), (-9.2, -5), (-6, -8), (-2.4, -8), (2, -5.4), (7, -4), (10.6, -2), (10, 1), (0, 1.4), (-7, 1.4))
    ic.part(m, CHOCO, lin((-3, -8), (0, 1), .74, .34))
    s = blob((-9.2, 0), (-8, 2.6), (0, 2.4), (8, 2.8), (11, .6), (9, -.6), (0, .2), (-7, -.6))
    ic.part(s, CREAM, lin((0, 0), (0, 3), .72, .4), line=False)
    if toes:
        for i, x in enumerate((10.5, 7.6, 4.8)):
            r = (2.6, 2.2, 1.9)[i]
            ic.part(ell(x, -2.4 - i * .5, r), CHOCO, ball(x, -2.4 - i * .5, r) + .06)


@icon
def hopsa_primary():
    ic = new('hopsa')
    for a, b, w in (((1, 24), (10, 15), 2.6), ((8, 31), (17, 22), 3), ((14, 30), (22, 22), 2)):
        streak(ic, a, b, w, '#e9fbe6')
    _seed(ic, 9, 9.5, 45, .72)
    _seed(ic, 25, 23.5, 45, .66)
    _seed(ic, 18.5, 14, 45, 1.32)
    return ic


@icon
def hopsa_secondary():
    ic = new('hopsa')
    burst(ic, 16, 17, 18, 11, 9, -80, '#f6fbe2')
    with at(16, 17, 14):
        m = blob((-7, -5), (0, -7), (7, -5), (7.6, 1), (5.4, 6), (5.6, 10), (0, 12.6), (-5.6, 10), (-5.4, 6), (-7.6, 1))
        ic.part(m, CHOCO, lin((-6, -6), (6, 11), .6, .28))
        for i, (x, y, r) in enumerate(((-8.6, -6.2, 2.5), (-5.0, -9.6, 2.8), (0, -11, 3.1), (5.0, -9.6, 2.8), (8.6, -6.2, 2.5))):
            ic.part(ell(x, y, r + .4), CHOCO, .5)
            ic.part(ell(x, y, r - .7), CREAM, ball(x, y, r) + .1, line=False)
        ic.part(blob((-5.4, -3.4), (0, -5.2), (5.4, -3.4), (5.2, 1), (0, 2.8), (-5.2, 1)), CREAM, ball(0, -1, 6.6, 5) + .04, line=False)
        ic.part(ell(0, 8, 3.6, 3.0), CREAM, ball(0, 8, 4.2, 3.6) + .04, line=False)
    return ic


@icon
def hopsa_passive():
    ic = new('hopsa')
    burst(ic, 11, 19, 12, 6, 8, -78, '#f6fbe2')
    ic.part(poly((1, 32), (1, 26), (4, 21.4), (8, 19.4), (13, 19.4), (17, 21.4), (20, 26), (20, 32)), IRON, ball(10.5, 29, 11, 11) + .1)
    ic.part(rect(1, 27, 20, 29), BRASS, lin((1, 0), (20, 0), .8, .3))
    ic.ink(rect(5, 29, 16, 31), '#16121c')
    ic.ink(pix((7, 30), (8, 30), (13, 30), (14, 30)), '#fff6dc')
    with at(20, 14.5, -38, .98):
        _foot(ic)
    return ic


@icon
def hopsa_a1():
    ic = new('hopsa')
    with at(15.5, 14, -12):
        p = [(-1, 0), (-2, 8), (0, 19)]
        ic.part(stroke(p, 5, True), MINT, tube(p, 5, True))
        ic.ink(stroke([(-3, 9), (1, 9)], 1), MINT[1])
        ic.ink(stroke([(-3, 13), (1, 13)], 1), MINT[1])
        # canopy: the foot from the side, sole up
        m = blob((-13, 1), (-12, -4), (-6, -7), (2, -7.6), (9, -6), (13.4, -2), (12.4, 1.6), (6, 1.4), (1, 3.4), (-5, 3.6), (-9, 3))
        ic.part(m, CHOCO, lin((0, -7), (2, 4), .62, .3))
        s = blob((-13.2, 0), (-12, -5), (-6, -8.4), (2, -9), (9.4, -7.4), (14, -3), (12, -3.4), (7, -5), (0, -5.6), (-7, -4.6))
        ic.part(s, CREAM, lin((-8, -8), (12, -1), .82, .5))
        for i, x in enumerate((13, 9.8, 6.8)):
            ic.part(ell(x, -.4 + i * .5, 2.5 - i * .2), CHOCO, ball(x, -.6 + i * .5, 2.5) + .08)
    for x, y in ((6, 1), (15, -1.4), (25, -1)):
        pass
    for a, b in (((3, 0), (5, 3)), ((10, 0), (11, 2)), ((19, 0), (19, 1)), ((29, 4), (31, 1)), ((0, 8), (1, 9))):
        ic.top(hair(a, b), '#fff6dc')
    return ic


@icon
def hopsa_a2():
    ic = new('hopsa')
    # the pocket
    with at(13, 19, -8):
        m = blob((-10, -7), (0, -8), (10, -7), (10, 4), (7, 10), (0, 11.6), (-7, 10), (-10, 4))
        ic.part(m, CHOCO, lin((-8, -6), (8, 10), .62, .3))
        ic.part(poly((-10.6, -8.6), (10.6, -8.6), (10.6, -4), (-10.6, -4)), CHOCO, lin((-8, -8), (8, -4), .84, .5))
        for i in range(-8, 9, 3):
            ic.ink(pix((i - .5, -3 + abs(i) * .0)), CREAM[2])
        q = spline([(-8, -1), (-7.6, 4), (-5, 8), (0, 9.4), (5, 8), (7.6, 4), (8, -1)], 5)
        ic.ink(pix(*[(p[0] - .5, p[1] - .5) for p in q[::4]]), CREAM[2])
    # the lens
    ic.part(stroke([(22, 19), (29.5, 27.5)], 4.2), BRASS, tube([(22, 19), (29.5, 27.5)], 4.2))
    c = (17.5, 12.5)
    ic.part(ell(*c, 9.2), BRASS, ball(*c, 9.2) + .1)
    ic.part(ell(*c, 7.0), GLASS, .74, line=False)
    ic.part(ell(c[0] + 1.6, c[1] + 1.6, 6) & ell(*c, 7), GLASS, .5, line=False)
    ic.stamp(13, 9, '''
.aa.bb..
aAAbBBb.
aAAABBb.
.aABBb..
..aBb...
...b....
''', {'a': '#c23a55', 'A': '#ee7f8b', 'B': '#c23a55', 'b': '#7d1f3c'})
    ic.ink(hair((11, 11), (12, 9), (14, 7), curve=True), '#ffffff')
    return ic


@icon
def hopsa_a3():
    ic = new('hopsa')
    for a, b, w in (((0, 27), (11, 18), 2.4), ((5, 32), (15, 24), 3), ((0, 20), (8, 13), 1.6)):
        streak(ic, a, b, w, '#e9fbe6')
    with at(18, 14, -28):
        n = 14
        out, inn = [], []
        for i in range(n * 4):
            a = i / (n * 4) * math.tau
            r = 12.4 + 1.3 * math.cos(a * n)
            out.append((r * math.cos(a), r * math.sin(a) * .84 + 2.4))
            inn.append((r * math.cos(a) * .96, r * math.sin(a) * .80))
        ic.part(poly(*out), STEEL, lin((-10, 0), (10, 8), .5, .2))
        ic.part(poly(*inn), STEEL, lin((-10, -8), (10, 8), .9, .36), line=False)
        d = ell(0, -.6, 8.8, 7.4)
        ic.part(d, CHOCO, lin((-6, -6), (6, 6), .66, .34), line='#59617a')
        ic.part(star(0, -.4, 6.2, 2.8, 5, -90), CREAM, lin((-4, -4), (4, 4), .9, .5), line=False)
    ic.top(pix((9, 5), (9, 4), (9, 6), (8, 5), (10, 5)), '#ffffff')
    ic.top(pix((26, 22), (27, 21)), '#ffffff')
    return ic


@icon
def hopsa_ult():
    ic = new('hopsa')
    with at(14.4, 13.4, -10):
        m = poly((-11, -11), (11, -11), (11, 1), (8, 3), (7.4, 6), (3, 7), (1.6, 11), (-11, 11))
        ic.part(m, MOON, lin((-10, -10), (9, 10), .86, .42), rim=(.12, .16))
        for x, y, w, h in ((-7, -6, 5, 4), (3, -8, 4, 3), (-8, 4, 3, 3), (-1, -1, 4, 3), (6, -3, 3, 2)):
            ic.part(rect(x, y, x + w, y + h), MOON, .3, line=False, within=m)
            ic.part(rect(x, y + h - 1, x + w, y + h), MOON, .72, line=False, within=m)
        ic.ink(hair((8, 3), (5, 1), (6, -2)), MOON[0])
        ic.ink(hair((2, 7), (0, 5), (-3, 6)), MOON[0])
    with at(25, 25, 16):
        c = poly((-4.6, -1), (-1.6, -2), (0, -5), (5, -5), (5, 5), (-4.6, 5))
        ic.part(c, MOON, lin((-3, -4), (4, 5), .8, .3), rim=(.14, .16))
        ic.ink(rect(0, 0, 2.4, 2), MOON[1])
    ic.top(pix((19, 24), (20, 26), (17, 27), (26, 17), (28, 15), (15, 30), (30, 18)), '#fffef4')
    return ic
