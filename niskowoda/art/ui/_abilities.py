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
    with at(14.8, 15.4, -10):
        p = [(-2, 0), (-3, 8), (-1, 19)]
        ic.part(stroke(p, 5.4, True), MINT, tube(p, 5.4, True))
        for y in (8, 12):
            ic.ink(stroke([(-6, y), (1, y + 1)], 1), MINT[1])
        # canopy: the foot from the side, sole up
        m = blob((-13, 0), (-11.4, -5.4), (-5, -7.4), (3, -7.4), (9, -5.6), (12, -2), (10, 1.6), (4, 1.6), (0, 3.6), (-6, 4), (-11, 3))
        ic.part(m, CHOCO, lin((0, -7), (2, 4), .62, .3))
        s = blob((-13.2, -1), (-11.4, -6.4), (-5, -9), (1, -9.2), (5, -7), (8, -4), (1, -5), (-6, -4.2), (-11, -.6))
        ic.part(s, CREAM, lin((-9, -9), (7, -3), .86, .5), line=CHOCO[1])
        for x, y, r in ((4.4, -10, 2.4), (9.6, -8.4, 2.8), (14, -3.6, 3.4)):
            ic.part(ell(x, y, r), CHOCO, ball(x, y, r) + .06, line=CHOCO[0])
            ic.ink(ell(x + .3, y - 1.1, r * .55, r * .42), CREAM[2])
    for a, b in (((3, 3), (1, 1)), ((9, 2), (8, 0)), ((30, 15), (31, 16)), ((1, 11), (0, 10)), ((28, 0), (29, -1))):
        ic.top(hair(a, b), '#fff6dc')
    return ic


@icon
def hopsa_a2():
    ic = new('hopsa')
    with at(12.6, 21, -7):                                      # the pocket
        m = poly((-10, -7), (10, -7), (10, 5), (0, 11), (-10, 5))
        ic.part(m, CHOCO, lin((-8, -6), (8, 9), .64, .28))
        q = [(-8.4, -2), (-8.4, 4), (0, 9), (8.4, 4), (8.4, -2)]
        for a, b in zip(q, q[1:]):
            n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.2)
            for i in range(n):
                ic.ink(pix((a[0] + (b[0] - a[0]) * i / n - .5, a[1] + (b[1] - a[1]) * i / n - .5)), CREAM[2])
        ic.part(poly((-10.8, -9), (10.8, -9), (10.8, -4.4), (-10.8, -4.4)), CHOCO, lin((-9, -8), (9, -6), .84, .5))
        ic.ink(rect(-9.6, -9, 9.6, -7.8), CHOCO[0])
    ic.part(stroke([(24.6, 16.4), (30, 25)], 4), BRASS, tube([(24.6, 16.4), (30, 25)], 4))      # the lens
    c = (20.6, 10.4)
    ic.part(ell(*c, 9), BRASS, ball(*c, 9) + .1)
    ic.part(ell(*c, 6.8), GLASS, .74, line=False)
    ic.part(ell(c[0] + 1.6, c[1] + 1.6, 6) & ell(*c, 6.8), GLASS, .5, line=False)
    ic.stamp(17, 7, '''
.aa.bb..
aAAbBBb.
aAAABBb.
.aABBb..
..aBb...
...b....
''', {'a': '#c23a55', 'A': '#ee7f8b', 'B': '#c23a55', 'b': '#7d1f3c'})
    ic.ink(hair((14, 9), (15, 7), (17, 5), curve=True), '#ffffff')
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


# ================================================================== KRYNIA
def _pail(ic, liquid=WATER, h=13, handle=True):
    """Square copper pail. Rim centre at 0,0, opens upwards."""
    if handle:
        ic.part(ring(0, -1, 7.4, 1.5, 180, 360, ry=8.5), IRON, .55)
    m = poly((-7.6, -1), (7.6, -1), (5.8, h), (-5.8, h))
    ic.part(m, COPPER, lin((-7, 0), (7, 2), .78, .26))
    ic.part(poly((-7.2, 3.6), (7.2, 3.6), (6.9, 6), (-6.9, 6)), PATINA, lin((-7, 0), (7, 0), .74, .3), line=False)
    ic.part(poly((-8.4, -2.8), (8.4, -2.8), (8, .4), (-8, .4)), COPPER, lin((-8, -2), (8, 0), .92, .45), line=COPPER[0])
    if liquid is not None:
        ic.part(poly((-6.6, -2.6), (6.6, -2.6), (6.2, -.8), (-6.2, -.8)), liquid, lin((-6, 0), (6, 0), .82, .5), line=False)


def _keg(ic, h=13, handle=True):
    """Tarred keg with copper hoops, full of embers."""
    W = R('#1f1720', '#3f2d30', '#63473f', '#8d6a55', '#c09a78')
    if handle:
        ic.part(ring(0, -1, 6.6, 1.5, 180, 360, ry=8.5), IRON, .55)
    m = blob((-6.4, -1), (6.4, -1), (7.8, h * .5), (6, h), (-6, h), (-7.8, h * .5))
    ic.part(m, W, ball(0, h * .4, 9.4, 13) + .02)
    for x in (-3.4, .2, 3.6):
        ic.ink(stroke([(x, 0), (x * 1.18, h * .5), (x, h)], .9, True) & m, W[1])
    ic.part(poly((-7.2, 1.8), (7.2, 1.8), (7.6, 4.2), (-7.6, 4.2)) & m, COPPER, lin((-7, 0), (7, 0), .8, .3), line=False)
    ic.part(poly((-7.6, h - 4.6), (7.6, h - 4.6), (7.2, h - 2.2), (-7.2, h - 2.2)) & m, COPPER, lin((-7, 0), (7, 0), .8, .3), line=False)
    ic.part(ell(0, -1.2, 7.2, 2.2), W, lin((-7, 0), (7, 0), .9, .4), line=W[0])
    ic.part(ell(0, -1.4, 5.6, 1.5), EMBER, lin((-5, 0), (5, 0), .9, .6), line=False)


def _steam(ic, pts, w=2.2, c='#f3e9da', t=.85):
    ic.under(stroke(pts, (w * .4, w, w * .3), True), c, t)


@icon
def krynia_primary():
    ic = new('krynia')
    with at(10.5, 21.5, 52):
        w = blob((-6, 1), (-8, -6), (-11.5, -11), (-8.4, -11.4), (-5.4, -14), (-4.4, -19), (-1.6, -13.4), (2, -14), (4.6, -20.5), (6.6, -13),
                 (11.6, -13.6), (8.8, -7), (6, 1))
        ic.part(w, WATER, lin((-9, -14), (8, 0), .8, .32))
        for a, b, c in (((-4, -1), (-6, -7), (-8, -10)), ((0, -1), (-1, -7), (-3.4, -13)), ((3.4, -1), (4.4, -8), (4.6, -15))):
            ic.part(stroke([a, b, c], (.8, 1.7, .6), True), WATER, .72, line=False, within=w)
        ic.part(stroke([(-8.6, -8), (-10.4, -10.6)], 1.2), WATER, .95, line=False, within=w)
        _pail(ic, WATER, handle=False)
    for x, y, r in ((29, 13.6, 1.6), (18.6, 3.4, 1.5), (28.4, 20.6, 1.1)):
        ic.part(ell(x, y, r), WATER, .7)
    return ic


@icon
def krynia_secondary():
    ic = new('krynia')
    with at(22, 19.6, 0, .98):
        _keg(ic, 11, handle=False)
    s = [(16.4, 9.4), (20.4, 9.6), (22.2, 13), (22.2, 18)]
    ic.part(stroke(s, (4.4, 4.4, 3.8, 3.4), True), WATER, tube(s, 5, True) + .08)
    ic.ink(hair((17, 9), (20, 9), (21.6, 13), (21.6, 17), curve=True), WATER[4])
    with at(14.4, 9.4, 100, .86):
        _pail(ic, None, 12.4, handle=False)
        ic.part(poly((-6.6, -2.6), (6.6, -2.6), (6.2, -1), (-6.2, -1)), WATER, .55, line=False)
    _steam(ic, [(28.4, 14), (30, 11), (27.6, 8), (29.4, 4)], 2.6)
    _steam(ic, [(16.6, 17.4), (14.6, 21), (12, 21.4), (10, 25)], 2.4)
    return ic


@icon
def krynia_passive():
    ic = new('krynia')
    for x in (7.6, 24.4):
        ic.part(stroke([(x, 8), (x - 3.8, 16.6)], 1.2), IRON, .6)
        ic.part(stroke([(x, 8), (x + 3.8, 16.6)], 1.2), IRON, .5)
    with at(7.6, 18.4, 0, .82):
        _pail(ic, h=13, handle=False)
    with at(24.4, 18.4, 0, .80):
        _keg(ic, h=13, handle=False)
    y = [(1.6, 9.8), (8, 6.4), (16, 5.2), (24, 6.4), (30.4, 9.8)]
    ic.part(stroke(y, (2.8, 4.2, 4.8, 4.2, 2.8), True), WOOD, tube(y, (2.8, 4.2, 4.8, 4.2, 2.8), True) + .04)
    ic.ink(hair((12, 5), (15, 5)), WOOD[1])
    ic.ink(hair((18, 6), (21, 6)), WOOD[1])
    ic.dot(rect(15, 17, 17, 18), LINEN[4])
    return ic


def _stream(ic, ramp, crust=False):
    """A band of liquid running down to the left, wide in front."""
    p = [(30, 2), (22, 7), (19, 13), (11, 18), (8, 26)]
    w = (5, 8, 9.5, 12, 15)
    m = stroke(p, w, True)
    ic.part(m, ramp, lin((22, 4), (12, 30), .58, .42))
    return p, m


@icon
def krynia_a1():
    ic = new('krynia')
    p, m = _stream(ic, WATER)
    for d, lv in ((-3.6, .7), (0, .9), (3.4, .3)):
        q = [(a + d * (.5 + i * .16), b + d * (.45 + i * .1)) for i, (a, b) in enumerate(p)]
        ic.part(stroke(q, (.6, 1.2, 1.8, 1.4, .5), True), WATER, lv, line=False, within=m)
    f = blob((0, 22), (3, 20.6), (5.4, 23.4), (9, 22), (12, 25), (15.6, 23), (17.6, 26), (15.4, 31), (8, 32), (1.6, 30))
    ic.part(f, WATER, lin((4, 21), (12, 32), 1.0, .5), line=False)
    ic.on |= f
    ic.part(ell(5, 28, 2.2, 1.8), WATER, .5, line=False)
    ic.part(ell(11, 28.4, 2.6, 1.8), WATER, .5, line=False)
    for x, y, r in ((3.4, 16.6, 1.6), (20.6, 21.4, 1.8), (24.6, 17.6, 1.1)):
        ic.part(ell(x, y, r), WATER, .85)
    return ic


@icon
def krynia_a2():
    ic = new('krynia')
    p = [(2, 2), (9, 6), (12, 12), (18, 17), (21, 24)]
    w = (5, 8, 10, 12, 15)
    m = stroke(p, w, True) | blob((11, 24), (15, 20), (24, 19), (29.6, 23), (28.6, 28.4), (23.4, 30.4), (18, 29), (13, 30), (10.4, 27.4))
    ic.part(m, EMBER, .5)
    for d in (-3.2, 2.6):
        q = [(a - d * (.5 + i * .14), b + d * (.45 + i * .1)) for i, (a, b) in enumerate(p)]
        ic.part(stroke(q, (.6, 1.6, 2.2, 2.4, 1), True), EMBER, .7, line=False, within=m)
    ic.part(stroke(p + [(21, 27)], (.5, 1.2, 1.4, 1.8, 1.4, .4), True), EMBER, .92, line=False, within=m)
    low = m & ~move(m, 0, -2) & rect(9, 22, 32, 32)
    ic.ink(low, EMBER[1])
    for pts in (((5, 4), (8.4, 3.4), (9, 6), (6, 6.4)), ((11.6, 8), (14.6, 10), (13.4, 12), (11, 10.6)), ((8, 12), (10.4, 12), (12, 15), (9, 15.4)),
                ((16, 14), (19.6, 13), (21.6, 16), (18, 17)), ((13, 20), (17, 19), (17.6, 22.6), (13.4, 24)), ((21.4, 20), (26, 20), (26.6, 24), (22, 24)),
                ((17, 25.4), (20, 24.6), (21, 27.6), (17.4, 27.6))):
        ic.part(poly(*pts), BASALT, .34, line=EMBER[1], within=m)
        ic.ink(hair((pts[0][0], pts[0][1]), (pts[1][0] - 1, pts[1][1])), BASALT[2])
    _steam(ic, [(25, 14), (27.6, 10), (25.6, 6), (28, 1)], 2.6)
    _steam(ic, [(5, 16), (7, 20), (4, 24), (6, 29)], 2.4)
    return ic


@icon
def krynia_a3():
    ic = new('krynia')
    def sweep(a0, ramp, hot):
        a = [(16 + 13.6 * math.cos(math.radians(a0 + 14 * i)), 16 + 13.6 * math.sin(math.radians(a0 + 14 * i))) for i in range(9)]
        ic.part(stroke(a, (.4, 1.4, 2.6, 3.8, 4.8)), ramp, .62)
        ic.part(stroke(a, (.1, .5, .9, 1.4, 1.8)), ramp, .9, line=False)
    sweep(182, WATER, 0)
    sweep(2, EMBER, 1)
    y = [(8, 22.6), (16, 16), (24, 9.4)]
    ic.part(stroke(y, (3.4, 4.8, 3.4), True), WOOD, tube(y, 4.8, True))
    with at(23.4, 9, 128, .78):
        _pail(ic, WATER, 11, handle=False)
    with at(8.6, 23, -52, .78):
        _keg(ic, 11, handle=False)
    return ic


@icon
def krynia_ult():
    ic = new('krynia')
    ic.part(blob((0, 27), (6, 25), (16, 26), (26, 25), (32, 27), (32, 34), (0, 34)), EMBER, lin((0, 25), (0, 32), .78, .5))
    for i, (x, top) in enumerate(((27.4, 3.4), (21.4, 8.6), (15.6, 13.6), (9.8, 18.4), (4.4, 23))):
        pass
    for x, top, w in ((25.8, 2.6, 4.6), (18.8, 8.4, 4.4), (12.2, 14.4, 4.2), (5.8, 20.6, 4.0)):
        b = 29.6
        ic.part(poly((x - w, top + 1.6), (x + w, top + 1.6), (x + w, b), (x - w, b)), BASALT, .5)
        ic.part(rect(x + w * .3, top + 1.6, x + w, b), BASALT, .3, line=False)
        ic.part(rect(x - w, top + 1.6, x - w * .55, b), BASALT, .7, line=False)
        ic.part(poly((x - w, top + 1.8), (x - w * .4, top - .8), (x + w * .5, top - .8), (x + w, top + 1.8), (x + w * .4, top + 4), (x - w * .5, top + 4)),
                BASALT, lin((x - w, top), (x + w, top + 3), .98, .7), line=False)
        ic.ink(hair((x - 1, top + 9), (x + 1, top + 9), (x + 1, top + 11)), BASALT[1])
        ic.part(rect(x - w, b - 3, x + w, b), EMBER, .5, line=False)
        ic.part(rect(x - w, b - 1.4, x + w, b), EMBER, .78, line=False)
    _steam(ic, [(5, 17), (3, 13), (6, 9), (4, 4)], 2.8)
    _steam(ic, [(13, 10), (11.4, 7), (14, 3)], 2.2)
    return ic


# ================================================================== KAFEL
def _puff(ic, circles, ramp=SMOKE, k=1.0, line=True, up=.04):
    """Cloud of balls, first ones lie behind."""
    m = np.zeros((32, 32), bool)
    for x, y, r in circles:
        m |= ell(x, y, r)
    ic.part(m, ramp, .3, line=line)
    for x, y, r in circles:
        ic.part(ell(x, y, r), ramp, ball(x, y, r * 1.12) * k + up, line=False)
    return m


def _corn(ic, x, y, s=1.0, rot=0):
    with at(x, y, rot, s):
        c = [(3.2, 3, 3.2), (-3.6, 2.4, 3.4), (4, -2.2, 3.6), (-2.6, -3.4, 3.8), (.6, .6, 3.8)]
        _puff(ic, c, CREAM, up=.12)
        ic.part(blob((-1.4, 2.4), (.4, 1.2), (2.4, 2.8), (1.2, 5), (-1, 4.8)), CRUST, .55, line=False)
        ic.ink(pix((-4, -5), (2, -4)), '#ffffff')


def _flame(ic, x, y, w, h, rot=0, line=True):
    """Sea-wood fire, base at x,y."""
    with at(x, y, rot):
        def f(k, dy=0.0):
            return blob((0, dy), (-w * .92 * k, -h * .16 * k + dy), (-w * k, -h * .42 * k + dy), (-w * .45 * k, -h * .66 * k + dy), (-w * .28 * k, -h * k + dy),
                        (w * .3 * k, -h * .78 * k + dy), (w * .62 * k, -h * .56 * k + dy), (w * .74 * k, -h * .70 * k + dy), (w * k, -h * .36 * k + dy), (w * .8 * k, -h * .12 * k + dy))
        ic.part(f(1), FLAME, .36, line=line)
        ic.part(f(.80, -.3), FLAME, .5, line=False)
        ic.part(f(.56, -.4), FLAME, .72, line=False)
        ic.part(f(.32, -.6), FLAME, .95, line=False)


def _flake(ic, x, y, c='#8fb9c4', big=True):
    P = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)] + ([(2, 0), (-2, 0), (0, 2), (0, -2), (2, 2), (-2, -2), (2, -2), (-2, 2)] if big else [])
    ic.top(pix(*[(x + a, y + b) for a, b in P]), c)


@icon
def kafel_primary():
    ic = new('kafel')
    for a, b in (((8, 23), (3, 14)), ((13, 21), (13, 12)), ((18, 23), (25, 13))):
        streak(ic, a, b, 2.4, '#fbf2d8')
    with at(12, 26, 8):                                        # the popped stove lid
        ic.part(ell(0, 2, 12, 4.2), IRON, .3)
        ic.part(ell(0, 0, 12, 4.4), IRON, lin((-10, -3), (10, 4), .8, .4), line=False)
        ic.part(ring(0, 0, 7.4, 1, 0, 360, ry=2.5), IRON, .2, line=False)
        ic.part(ell(0, -1.6, 2.6, 1.6), IRON, .75)
    _corn(ic, 20.4, 11, 1.18, 12)
    _corn(ic, 6.6, 9.6, .72, -30)
    _corn(ic, 27.4, 24.6, .62, 60)
    return ic


@icon
def kafel_secondary():
    ic = new('kafel')
    for p in ([(9, 11), (6.4, 8), (9.4, 5), (7, 1)], [(16, 7), (14, 4), (16.6, 0)]):
        ic.under(stroke(p, (.8, 2.4, .8), True), '#fffaea', .95)
    with at(16.6, 18.4, -32):
        m = blob((-14, .6), (-11.4, -5.4), (-4, -8), (5, -8), (12, -5), (14.4, .8), (11.4, 5.6), (3, 7.2), (-6, 7), (-12, 5))
        ic.part(m, CRUST, ball(-1, .4, 14.8, 8.6) + .03)
        for x in (-7.6, -.6, 6.4):
            s = blob((x - 2.4, 1.8), (x - 1.4, -3), (x + 2.6, -6), (x + 3.4, -5), (x + 1.4, -1), (x - .8, 2.8))
            ic.part(s, CREAM, lin((x - 2, -5), (x + 2, 3), .86, .5), line=CRUST[1], within=m)
    ic.ink(pix((7, 20), (12, 14)), '#fff6d8')
    return ic


@icon
def kafel_passive():
    ic = new('kafel')
    _flame(ic, 16.4, 25, 10, 23.6)
    t = poly((18, 22), (24.4, 21), (27.4, 31), (20.6, 32.4))
    ic.part(t, PLUM, lin((18, 22), (27, 32), .66, .36))
    ic.part(poly((19.6, 26), (25.6, 24.8), (26.2, 27), (20.2, 28.2)), CREAM, .55, line=False, within=t)
    s = blob((3.4, 20.4), (10, 22.6), (18, 22.6), (28, 19.6), (29.6, 23), (28, 26.4), (18, 29), (8, 28.4), (2.6, 25))
    ic.part(s, PLUM, ball(15, 22, 15, 8) + .06)
    for x in (6.5, 14, 21.5):
        ic.part(stroke([(x, 18), (x - 1.6, 30)], 2.8), CREAM, lin((x, 19), (x, 29), .66, .36), line=False, within=s)
    ic.stamp(11, 13, '''
e.......e
.e.....e.
e.......e
.........
.m.m.m.m.
m.m.m.m..
''', {'e': '#0c343c', 'm': '#0c343c'})
    _flake(ic, 4, 7, '#6f9fae')
    _flake(ic, 28, 11, '#6f9fae')
    _flake(ic, 9, 2, '#6f9fae', False)
    return ic


@icon
def kafel_a1():
    ic = new('kafel')
    with at(8, 26, -14):
        ic.part(poly((-4.6, -4), (4.6, -4), (5.4, 9), (-5.4, 9)), IRON, lin((-5, 0), (5, 0), .82, .26))
        ic.part(poly((-6.6, -7), (6.6, -7), (6.2, -2.6), (-6.2, -2.6)), IRON, lin((-6, 0), (6, 0), .95, .3))
        ic.ink(pix((-3, 3), (-3, 4)), IRON[4])
    c = [(26.4, 19, 4.6), (11, 10.4, 4.4), (27, 11, 4.8), (12.6, 15.6, 3.8), (21.6, 18.4, 5), (16, 7.4, 5.4), (23, 7.6, 5.8), (18, 13.4, 5.8)]
    _puff(ic, c, up=.08)
    ic.part(ell(9.4, 17.4, 2.9), SMOKE, ball(9.4, 17.4, 3.2) + .1)
    ic.ink(hair((17, 14), (19, 15), (21, 13), curve=True), SMOKE[1])
    ic.ink(hair((22, 9), (24, 10), (26, 8), curve=True), SMOKE[1])
    return ic


@icon
def kafel_a2():
    ic = new('kafel')
    for x in (6, 14, 22):
        ic.part(stroke([(x + 2, 11.4), (x, 8.6), (x + 3.4, 5.6), (x + 1.4, 1.6)], (1.4, 2.4, 1.8, .6), True), FLAME, .56)
    ic.part(rect(1, 26, 31, 33), CREAM, .56)
    for x in (8.5, 16, 23.5):
        ic.ink(rect(x - .5, 26, x + .5, 32), CREAM[1])
    ic.part(rect(0, 23.4, 32, 27), IRON, lin((0, 0), (32, 0), .8, .34))
    ic.ink(pix((3, 25), (10, 25), (17, 25), (24, 25), (29, 25)), IRON[4])
    q = blob((8, 18), (16, 15.6), (26, 16), (30, 19), (30, 23.6), (8, 23.6))
    ic.part(q, PLUM, lin((12, 15), (28, 25), .74, .3))
    for x in (15, 21, 27):
        ic.ink(stroke([(x, 15), (x - 1, 24)], 1) & q, PLUM[3])
    ic.ink(stroke([(9, 20), (30, 20)], 1) & q, PLUM[3])
    with at(8.4, 17.6, -16):
        p = blob((-6.4, -3.4), (0, -4.4), (6.6, -3.8), (6.2, 0), (6.8, 3.8), (0, 4.4), (-6.6, 3.6), (-6.2, 0))
        ic.part(p, LINEN, ball(0, 0, 8, 5.4) + .1)
        ic.ink(stroke([(-3.4, -5), (-3.4, 5)], 1) & p, PLUM[2])
        ic.ink(stroke([(3.4, -5), (3.4, 5)], 1) & p, PLUM[2])
    return ic


@icon
def kafel_a3():
    ic = new('kafel')
    with at(16, 16, -8):
        fr = blob((-13, -10), (-9, -14), (9, -14), (13, -10), (13.4, 10), (10, 14), (-10, 14), (-13.4, 10))
        ic.part(fr, IRON, lin((-12, -12), (12, 13), .78, .28), rim=(.12, .12))
        hole = blob((-9.6, -7), (-6.4, -10.4), (6.4, -10.4), (9.6, -7), (9.6, 7), (6.4, 10), (-6.4, 10), (-9.6, 7))
        ic.part(hole, IRON, .05, line=IRON[0])
        ic.part(ell(0, 0, 9, 4.6), FLAME, .36, line=False, within=hole)
        ic.part(ell(0, 0, 7.4, 2.8), FLAME, .56, line=False, within=hole)
        ic.part(ell(0, 0, 5, 1.4), FLAME, .92, line=False, within=hole)
        for i, x in enumerate((-7.2, -2.4, 2.4, 7.2)):
            d = (1.0, 0, .4, 1.0)[i]
            ic.part(poly((x - 2.5, -10.6), (x + 2.5, -10.6), (x + .3, -.8 - d), (x - .3, -.8 - d)), STEEL, lin((x - 2, 0), (x + 2, 0), .9, .4), within=hole)
        for i, x in enumerate((-4.8, 0, 4.8)):
            ic.part(poly((x - 2.5, 10.2), (x + 2.5, 10.2), (x + .3, 1.6), (x - .3, 1.6)), STEEL, lin((x - 2, 0), (x + 2, 0), .8, .35), within=hole)
        for x, y in ((-11, -10), (10, -10), (-11, 9.6), (10, 9.6)):
            ic.ink(pix((x, y)), IRON[4])
    return ic


@icon
def kafel_ult():
    ic = new('kafel')
    # table behind
    ic.part(rect(26, 19, 29, 33), WOOD, .4)
    ic.part(poly((13, 15), (33, 15), (33, 24), (30, 22.6), (27, 24.6), (23, 22.6), (19, 24.6), (15, 23)), LINEN, lin((14, 15), (32, 24), .86, .5))
    ic.part(poly((14, 12.6), (33, 12.6), (33, 16), (13, 16)), LINEN, .92, line=False)
    ic.on |= rect(14, 13, 32, 16)
    ic.part(ell(25, 10.6, 5.4, 3.8), CRUST, ball(25, 10.6, 5.6, 4.2) + .06)
    ic.ink(hair((23, 9), (24, 8)), CREAM[3])
    ic.ink(hair((26, 10), (27, 9)), CREAM[3])
    # the empty chair
    for x in (3.4, 15.6):
        ic.part(rect(x, 20, x + 2.8, 32), WOOD, .42)
    ic.part(poly((3.4, 3.4), (6.4, 3), (7, 21), (3.4, 21)), WOOD, .7)
    ic.part(poly((14, 3), (17, 3.4), (17.4, 21), (13.8, 21)), WOOD, .44)
    b = blob((3.6, 2.6), (10.2, .6), (17, 2.6), (16.4, 8.6), (10.2, 10), (4.2, 8.6))
    ic.part(b, WOOD, lin((4, 2), (17, 10), .84, .42))
    ic.stamp(8, 3, '''
hh.hh
hhhhh
.hhh.
..h..
''', {'h': GROUND['kafel'][4]})
    ic.part(rect(5.6, 13, 15, 15.4), WOOD, .6)
    s = poly((2, 18.4), (17.4, 18.4), (20, 23.4), (1, 23.4))
    ic.part(s, PLUM, lin((3, 18), (19, 24), .84, .42))
    ic.part(poly((1, 23), (20, 23), (20, 25.6), (1, 25.6)), WOOD, .5, line=False)
    ic.on |= poly((1, 23), (20, 23), (20, 25.6), (1, 25.6))
    return ic


# ================================================================== POMALU
def _block(ic, x, y, s, top=SAND, side=SOIL, h=1.0, fringe=True, tufts=True):
    """Block of sea floor seen from above at an angle: x,y = middle of the top face, s = half width."""
    a = s * .52
    H = s * 1.02 * h
    L = poly((x - s, y), (x, y + a), (x, y + a + H), (x - s, y + H))
    Rr = poly((x + s, y), (x, y + a), (x, y + a + H), (x + s, y + H))
    ic.part(L | Rr, side, .5)
    ic.part(L, side, lin((x - s, y), (x, y + H), .7, .46), line=False)
    ic.part(Rr, side, lin((x, y), (x + s, y + H), .38, .22), line=False)
    if fringe:
        n = 5
        for i in range(n):
            q = (i + .5) / n
            d = (2.6, 1.4, 3.0, 1.8, 2.6)[i] * s / 9
            w = s / n / 2 + .2
            for k, lv in ((-1, .54), (1, .34)):
                px = x + k * (s - q * s)
                ic.part(poly((px - w, y + q * a - 1), (px + w, y + q * a - 1), (px + w, y + q * a + d), (px - w, y + q * a + d)), top, lv, line=False, within=L | Rr)
    T = poly((x, y - a), (x + s, y), (x, y + a), (x - s, y))
    ic.part(T, top, lin((x - s, y - a), (x + s * .7, y + a), .84, .62), line=False)
    if tufts:
        k = s / 11
        for tx, ty, hh in ((-3.6, .6, 4.6), (2.6, -2.2, 5.0), (4.6, 1.4, 3.6)):
            tx, ty, hh = x + tx * k, y + ty * k, hh * max(k, .8)
            ic.part(stroke([(tx, ty), (tx - .9, ty - hh)], (1.8, .7)), GRASS, .62)
            ic.part(stroke([(tx + 1, ty), (tx + 2.2, ty - hh * .7)], (1.6, .7)), GRASS, .42, line=False)
            ic.on |= stroke([(tx + 1, ty), (tx + 2.2, ty - hh * .7)], (1.6, .7))
    return L, Rr, T


def _claw(ic, pts, w=3.4):
    ic.part(stroke(pts, (w, w * .9, .8), True), BONE, tube(pts, w, True) + .08)


@icon
def pomalu_primary():
    ic = new('pomalu')
    for a, b, w in (((0, 25), (9, 18), 3), ((5, 32), (13, 26), 3.4), ((1, 16), (7, 12), 2)):
        streak(ic, a, b, w, '#e2e2ae')
    with at(18.6, 14, -18):
        r = poly((-8, 9), (-6, 12), (-4, 11), (-2, 15.6), (1, 13), (3, 15), (5, 11), (7.6, 11.4), (8, 8))
        ic.part(r, SOIL, .24)
        L, Rr, T = _block(ic, 0, -5, 11)
        ic.part(rect(-7.4, 3.4, -4.6, 6), STONE, .6, line=False)
        ic.part(rect(4, 5.6, 6.6, 8), STONE, .4, line=False)
        ic.ink(pix((-3, 7), (-2, 7), (6, 1)), SOIL[1])
    ic.part(ell(5.4, 27.6, 2.2), SOIL, ball(5.4, 27.6, 2.2) + .05)
    ic.part(ell(11.6, 30, 1.4), SOIL, .5)
    return ic


@icon
def pomalu_secondary():
    ic = new('pomalu')
    # the hole it came from
    h = poly((10, 20.6), (19.6, 25.6), (10, 30.8), (0.6, 25.6))
    ic.part(h, SOIL, .7, rim=(.14, .1))
    hh = poly((10, 22.4), (16.6, 25.8), (10, 29.4), (3.6, 25.8))
    ic.part(hh, SOIL, .3, line=False)
    ic.part(move(hh, 0, 2) & hh, SOIL, .08, line=False)
    # way back
    p = [(27.6, 21), (29, 11), (20.4, 3.6), (11.2, 6.6), (10, 14)]
    ic.part(stroke(p, (1.4, 4, 5, 5, 4.6), True), BONE, tube(p, 5, True) + .06)
    ic.part(poly((3.4, 13.4), (16.6, 13.4), (10, 21.4)), BONE, lin((5, 13), (14, 20), .84, .42))
    ic.part(rect(8, 11.6, 12, 14.4), BONE, .62, line=False)
    _block(ic, 24.4, 17.6, 6.6)
    return ic


@icon
def pomalu_passive():
    ic = new('pomalu')
    a, b = (4, 28), (28.4, 4.4)
    ic.part(stroke([(9.6, 16), (6.4, 10.6), (7.6, 6)], (2.4, 2.8, 1), True), KELP, tube([(9.6, 16), (6.4, 10.6), (7.6, 6)], 2.8, True) + .1)
    ic.part(stroke([a, b], (8.4, 9.4, 8)), WOOD, tube([a, b], 9.2))
    ic.part(ell(5.2, 27, 3.8, 3.8), WOOD, .82, line=False)
    ic.ink(ring(5.2, 27, 2.2, .9), WOOD[2])
    with at(17.6, 15.2, -44):
        for i, x in enumerate((-8.6, -4.6, -.6, 3.4, 8.4)):
            v = poly((x - 2, -7), (x + 2, -7), (x + .4, .6), (x - .4, .6))
            fresh = i == 4
            ic.part(v, LINEN if fresh else WOOD, .96 if fresh else .1, line=False, within=ic.on.copy())
            ic.ink(poly((x + .4, -5), (x + 2, -7), (x + .8, .4)), LINEN[4] if fresh else LINEN[3])
            ic.erase(poly((x - 1.5, -7), (x + 1.5, -7), (x + .4, -3.6), (x - .4, -3.6)))
        ic.ink(hair((-10, 2.4), (-3, 2.6)), WOOD[1])
        ic.ink(hair((1, 2.8), (9, 2.4)), WOOD[1])
    ic.top(pix((29, 13), (30, 11), (26, 16), (14, 2), (17, 1)), '#f4f0d6')
    return ic


@icon
def pomalu_a1():
    ic = new('pomalu')
    arm = [(-1, 34), (6, 28), (13, 25)]
    ic.part(stroke(arm, (13, 12, 11), True), OLIVE, tube(arm, 13, True))
    for x, y in ((2, 27), (6, 30), (9, 26)):
        ic.ink(hair((x, y), (x - 2, y + 3)), OLIVE[1])
        ic.ink(hair((x + 1, y), (x - 1, y + 3)), OLIVE[3])
    with at(18.4, 10, -8):
        L, Rr, T = _block(ic, 0, -3.2, 12.4, h=.95)
        ic.part(rect(-9.6, 4, -7, 6.4), STONE, .64, line=False)
        ic.part(rect(8, 5, 10.4, 7.4), STONE, .4, line=False)
    ic.part(blob((7, 24), (14, 22), (22, 23), (24, 27), (19, 31), (10, 31)), OLIVE, ball(15, 25.6, 9.4, 6.4) + .05)
    _claw(ic, [(10.6, 26), (7.6, 21), (8.6, 14.6)], 4)
    _claw(ic, [(16, 26.4), (15.4, 21), (17, 14.6)], 4.2)
    _claw(ic, [(21.4, 26.4), (23.6, 21.4), (25.6, 15)], 4)
    for x, y in ((29, 25), (27, 29), (30, 30)):
        ic.part(ell(x, y, 1.2), SOIL, .5)
    return ic


@icon
def pomalu_a2():
    ic = new('pomalu')
    ic.part(ell(16, 16.4, 13.4, 13), WOOD, lin((6, 6), (26, 27), .5, .28))
    d = ell(15.8, 16, 11.2, 10.8)
    ic.part(d, WOOD, lin((6, 6), (26, 27), .9, .58), line=False)
    for r in (8.8, 6, 3.2):
        ic.ink(ring(15.8, 16, r, .95), WOOD[2])
    for x in (-6.6, 0, 6.6):
        a, b = (16 + x + 4.8, 3.6 + abs(x) * .3 + (1.4 if x > 0 else 0)), (16 + x - 4.6, 29 - abs(x) * .3)
        m = ((a[0] + b[0]) / 2 + .6, (a[1] + b[1]) / 2)
        ic.part(stroke([a, m, b], (.8, 4.4, .8), True), WOOD, .1, line=False)
        ic.part(stroke([(a[0] + .4, a[1] + 1.4), (m[0] + .9, m[1]), (b[0] + 1, b[1] - 2)], (.6, 1.9, .5), True), LINEN, .96, line=False)
    return ic


@icon
def pomalu_a3():
    ic = new('pomalu')
    # a strip of the sea floor in waves, dragged towards us like a rug
    A, D, W = np.array((19.4, 5.4)), np.array((-15.4, 15.4)), np.array((11.6, 5.6))

    def p(t, u, dz=0.0):
        q = A + D * t + W * u
        return (q[0], q[1] - 3.0 * math.sin(math.tau * (1.55 * t + .06)) * (.35 + .65 * t) + dz)
    n = 26
    full = np.zeros((32, 32), bool)
    for i in range(n):
        a, b = i / n, (i + 1.4) / n
        full |= poly(p(a, 0), p(b, 0), p(b, 0, 5), p(a, 0, 5)) | poly(p(a, 0), p(a, 1), p(b, 1), p(b, 0)) | poly(p(a, 1), p(b, 1), p(b, 1, 5), p(a, 1, 5))
    full |= poly(p(1, 0), p(1, 1), p(1, 1, 5), p(1, 0, 5))
    ic.part(full, SOIL, .3)
    lv = np.full((32, 32), .5)
    top = np.zeros((32, 32), bool)
    for i in range(n):
        a, b = i / n, (i + 1.4) / n
        m = poly(p(a, 0), p(a, 1), p(b, 1), p(b, 0))
        s = math.cos(math.tau * (1.55 * a + .06))
        lv[m] = .62 - s * .26
        top |= m
    ic.part(top, SAND, lv, line=False)
    ic.part(poly(p(1, 0), p(1, 1), p(1, 1, 5), p(1, 0, 5)), SOIL, .56, line=False)
    ic.part(poly(p(1, 0), p(1, 1), p(1, 1, 1.4), p(1, 0, 1.4)), SAND, .4, line=False)
    for t, u in ((.12, .4), (.42, .72), (.62, .3)):
        x, y = p(t, u)
        ic.part(stroke([(x, y), (x - 1, y - 4.4)], (1.9, .7)), GRASS, .62)
        ic.part(stroke([(x + 1, y), (x + 2.6, y - 3.4)], (1.7, .7)), GRASS, .42)
    for u in (.12, .48, .84):
        x, y = p(1, u)
        _claw(ic, [(x - 5, y + 8.6), (x - 4.6, y + 1.6), (x + 1.6, y - 1.4)], 3.6)
    for a, b, w in (((24, 29), (31, 22), 2.4), ((20, 32), (26, 27), 2)):
        streak(ic, b, a, w, '#e2e2ae')
    return ic


@icon
def pomalu_ult():
    ic = new('pomalu')
    pit = poly((16, 22), (29.4, 26.6), (16, 31.4), (2.6, 26.6))
    ic.part(pit, SOIL, .74, rim=(.1, .1))
    q = poly((16, 23.4), (26.4, 26.8), (16, 30.4), (5.6, 26.8))
    ic.part(q, SOIL, .3, line=False)
    ic.part(move(q, 0, 2) & q, SOIL, .06, line=False)
    x, y, s = 16, 7.4, 14.6
    a = 5
    und = poly((x - s, y), (x + s, y), (x + s, y + 4), (x + 11, y + 5), (x + 9, y + 8.6), (x + 6, y + 7.6), (x + 3, y + 11.8), (x, y + 10.4), (x - 3, y + 12.4), (x - 5, y + 8.6),
               (x - 9, y + 9), (x - 11, y + 5.6), (x - s, y + 4))
    ic.part(und, SOIL, lin((2, 8), (30, 18), .72, .24))
    ic.part(und & poly((x, 0), (x + 20, 0), (x + 20, 30), (x, 30)), SOIL, .32, line=False)
    for bx, by, lv in ((6, 13, .7), (11, 15, .6), (21, 14, .36), (25, 12.6, .4)):
        ic.part(rect(bx, by, bx + 3, by + 2), STONE, lv, line=False, within=und)
    for i in range(8):
        px = x - s + 1.8 + i * 3.6
        yy = y + a * (1 - abs(px - x) / s)
        ic.part(rect(px - 1.8, yy - 1, px + 1.8, yy + (2.2, 1.2, 2.8, 1.4, 2.4, 1.2, 2.6, 1.4)[i]), SAND, .5 if px < x else .34, line=False, within=und)
    t = poly((x, y - a), (x + s, y), (x, y + a), (x - s, y))
    ic.part(t, SAND, lin((x - s, y - a), (x + s * .7, y + a), .86, .62), line=False)
    ic.on |= t
    for tx, ty in ((9.4, 7.6), (16.6, 5.4), (20.4, 9)):
        ic.part(stroke([(tx, ty), (tx - 1, ty - 4.6)], (1.9, .7)), GRASS, .62)
        ic.part(stroke([(tx + 1, ty), (tx + 2.6, ty - 3.4)], (1.7, .7)), GRASS, .42)
    for bx, by in ((6, 20.6), (25, 19.6), (21, 21.4)):
        ic.part(ell(bx, by, 1.2), SOIL, .6)
    return ic


# ================================================================== SIR KIEL
def _leg(ic, a, b, lead, w=4.2):
    """One leg of the compass from hinge a to tip b."""
    a, b = np.array(a, float), np.array(b, float)
    q = a + (b - a) * .72
    ic.part(stroke([q, b], (2.6, 1.0)), GRAPH if lead else STEEL, .74 if lead else .8)
    ic.part(stroke([a, q], (w, w * .8)), BRASS, tube([a, q], w))
    e = a + (b - a) * .66
    ic.part(stroke([e, q], w + .8), BRASS, tube([e, q], w + 1) + .1)


def _hinge(ic, x, y, r=3.6):
    ic.part(ell(x, y, r), BRASS, ball(x, y, r) + .08)
    ic.part(ell(x, y, r * .45), IRON, .3, line=False)


@icon
def sirkiel_primary():
    ic = new('sirkiel')
    ic.under(ring(12.6, 6, 24, 1.6, 34, 100), '#f2e4c4', .9)
    ic.under(ring(12.6, 6, 19.6, 1, 44, 92), '#dcbb68', .5)
    with at(12.6, 7.6, -16):
        _leg(ic, (0, 0), (-5.4, 23), False, 4.4)
        _leg(ic, (0, 0), (8.6, 23), True, 4.4)
        ic.part(stroke([(0, -1), (0, -5.4)], 2.8), BRASS, tube([(0, -1), (0, -5.4)], 2.8))
        _hinge(ic, 0, 0, 4.2)
    ic.part(star(26.8, 26.8, 4.8, 1.9, 4, 0), LINEN, .96)
    return ic


@icon
def sirkiel_secondary():
    ic = new('sirkiel')
    with at(15.4, 21, -16):
        X, Y = fine()
        m = cut((np.hypot(X, Y) <= 14.2) & (Y <= 1.4) | (np.abs(X) <= 14.2) & (Y > 0) & (Y <= 4))
        ic.part(m, BRASS, lin((-12, -10), (12, 4), .84, .4), rim=(.1, .12))
        i = cut((np.hypot(X, Y) <= 7.6) & (Y <= -.6))
        ic.part(i, GRAPH, .1, line=BRASS[0])
        for k in range(1, 12):
            a = math.radians(180 + k * 15)
            r0 = 9.8 if k % 3 == 0 else 11.2
            ic.ink(hair((r0 * math.cos(a), r0 * math.sin(a)), (12.6 * math.cos(a), 12.6 * math.sin(a))), BRASS[0])
        ic.part(stroke([(0, 0), (5.6, -9.6)], (3.4, 2.2, .8)), BONE, tube([(0, 0), (5.6, -9.6)], 3) + .1)
        _hinge(ic, 0, 1, 3)
    ic.part(ring(25, 23, 2.6, 1.5, 180, 360, ry=3.4), STEEL, .75)
    ic.part(rect(21, 23, 29, 30), STEEL, lin((21, 23), (29, 30), .74, .34))
    ic.ink(rect(24, 25, 26, 28), GRAPH[0])
    return ic


@icon
def sirkiel_passive():
    ic = new('sirkiel')
    P = [(16.6, 14.4), (6.4, 12.6), (3.6, 24), (15, 28.6), (24.6, 23.4)]
    ic.under(poly(*P), '#8f9cae', .55)
    m = np.zeros((32, 32), bool)
    for k in range(-20, 40, 5):
        m |= stroke([(k, 30), (k + 22, 8)], .9)
    ic.under(m & poly(*P), '#d8c3a0', .8)
    c = P[1:] + [(18.6, 15.4)]
    ic.part(stroke([P[0]] + c, 1.8), BONE, .92)
    with at(17.4, 14.6, 42):
        ic.part(poly((-2.4, -5.4), (2.4, -5.4), (.4, 0), (-.4, 0)), GRAPH, lin((-2, -4), (2, -4), .8, .4))
        ic.part(rect(-3.2, -9.6, 3.2, -5), BRASS, lin((-3, 0), (3, 0), .9, .3))
        ic.part(rect(-2.8, -22, 2.8, -9.4), WOOD, lin((-3, 0), (3, 0), .84, .3))
        ic.ink(rect(-.4, -22, .6, -9.6), WOOD[2])
    return ic


@icon
def sirkiel_a1():
    ic = new('sirkiel')
    c, r = (14.6, 19.6), 10.6
    P = [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in range(170, 350, 12)]
    ic.part(stroke(P, (.8, 2, 3, 3.8, 4.2)), BONE, tube(P, 4.4) * .5 + .4)
    e = (c[0] + r, c[1])
    ic.part(poly((e[0] - 4.8, e[1] - 1.6), (e[0] + 5, e[1] - 1.6), (e[0] + .1, e[1] + 6)), BONE, lin((e[0] - 4, 0), (e[0] + 4, 0), .92, .5))
    ic.part(rect(e[0] - 1.6, e[1] - 3, e[0] + 1.6, e[1]), BONE, .66, line=False)
    ic.part(poly((c[0] - 1.4, 21), (c[0] + 1.4, 21), (c[0] + .3, 31), (c[0] - .3, 31)), STEEL, lin((c[0] - 1.4, 0), (c[0] + 1.4, 0), .95, .4))
    ic.part(rect(c[0] - 2.2, 12.6, c[0] + 2.2, 18), BRASS, lin((c[0] - 2, 0), (c[0] + 2, 0), .86, .36))
    _hinge(ic, *c, 4.2)
    burst(ic, c[0], 30, 6, 2.4, 8, -90, '#fffaea', .9)
    return ic


@icon
def sirkiel_a2():
    ic = new('sirkiel')
    a, b = (5.8, 20.6), (26.2, 10.4)
    ic.part(stroke([a, b], 2.0), BONE, .95)
    for k in (.36, .5, .64):
        x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        for s in (-1, 1):
            ic.top(stroke([(x + s * 1.4 + (k - .5) * 9, y + s * 3.4), (x + s * (2.4 if k == .5 else 2) + (k - .5) * 17, y + s * (6.6 if k == .5 else 5.4))], 1.1), '#f4dca0')
    for x, y in (a, b):
        ic.part(poly((x - 1.3, y + 1), (x + 1.3, y + 1), (x + .2, y + 10.6), (x - .2, y + 10.6)), STEEL, lin((x - 1, 0), (x + 1, 0), .9, .4))
        ic.part(rect(x - 2, y - 2.4, x + 2, y + 2.4), BRASS, lin((x - 2, y), (x + 2, y), .8, .34))
        ic.part(ell(x, y - 4.6, 3.9, 3.4), BRASS, ball(x, y - 4.6, 4.1, 3.7) + .06)
        ic.ink(stroke([(x - 2, y), (x + 2, y)], 1.4), BONE[3])
    return ic


@icon
def sirkiel_a3():
    ic = new('sirkiel')
    s = [(1, 13), (9, 27), (13, 17), (20, 28.6)]
    ic.under(stroke([(-1, 21), (10, 26), (22, 26)], (3, 7, 9), True), '#2d3344', .8)
    with at(18.4, 13.4, -38):
        m = blob((-11, -5), (-3, -6), (9, -6), (11.6, -4.6), (11.6, 4.6), (9, 6), (-4, 6), (-9.4, 5.6), (-12, 2.4))
        ic.part(m, LINEN, lin((-10, -5), (9, 6), .92, .46))
        sl = poly((0, -6.4), (12, -6.4), (12, 6.4), (0, 6.4))
        ic.part(sl & m, PLUM, lin((0, -6), (8, 6), .76, .34), line=BRASS[0])
        ic.part(poly((3, -7), (5, -7), (5, 7), (3, 7)) & m, BRASS, lin((0, -6), (0, 6), .86, .4), line=False)
        ic.part(blob((-12, 1), (-9, 2), (-5, 5), (-8, 6.4), (-11.6, 5)) & m, LINEN, .3, line=False)
    for x, y, w in ((4, 24, 2), (8, 28, 3), (13.4, 29, 2), (2.6, 28.4, 1.6), (15, 25.4, 1.6)):
        ic.part(rect(x, y, x + w, y + 1.8), LINEN, .74)
    return ic


@icon
def sirkiel_ult():
    ic = new('sirkiel')
    n, k = 10, 3
    for j in range(n):
        for i in range(n):
            r = math.hypot(i - 4.5, j - 4.5)
            if 3.9 < r <= 5.1:
                q = rect(1 + i * k, 1 + j * k, 1 + i * k + k, 1 + j * k + k)
                ic.part(q, BRASS, .72 - (i + j) / 18 * .36, line=False, tidyup=False)
    m = ic.on.copy()
    ic.ink(m & ~(move(m, 0, 1) & move(m, 1, 0)), BRASS[4])
    ic.ink(m & ~(move(m, 0, -1) & move(m, -1, 0)), BRASS[1])
    a = rect(9, 9, 23, 23) & ~rect(11, 11, 21, 21)
    ic.part(a, BONE, lin((9, 9), (23, 23), .96, .5))
    with at(16.4, 16.4, 38):
        ic.part(stroke([(0, -1), (0, -13.4)], (2.8, 3)), BRASS, tube([(0, 0), (0, -12)], 3.2))
        ic.part(poly((-1.2, -2), (1.2, -2), (0, 4)), STEEL, .9)
    return ic


# ================================================================== ZEFKA
def _kite(ic, face='calm', deco=True):
    """Black paper kite with a bright hem and cut-outs, nose up, about 20 x 26 units."""
    T, Q, B, L = (0, -13), (9.8, -4), (0, 13.6), (-9.8, -4)
    ic.part(stroke([(-.6, -12), (-2.6, -15.6)], 1.4), FUCH, .7)
    ic.part(stroke([(.6, -12), (2.2, -15.6)], 1.4), FUCH, .5)
    m = poly(T, Q, B, L)
    ic.part(m, FUCH, lin((-7, -9), (7, 7), .8, .44))
    n = poly((0, -11.2), (7.8, -4), (0, 11), (-7.8, -4))
    ic.part(n, PAPERB, .5, line=False)
    ic.part(poly((0, -11.2), (0, -4), (-7.8, -4)), PAPERB, .7, line=False, within=n)
    ic.part(poly((0, -4), (7.8, -4), (0, 11)), PAPERB, .3, line=False, within=n)
    ic.part(poly((0, -11.6), (2.8, -8.8), (0, -6), (-2.8, -8.8)), LIME, .62, line=False, within=n)
    if deco:
        ic.part(poly((0, 10), (2.6, 5.4), (0, 3.4), (-2.6, 5.4)), CREAM, .62, line=False, within=n)
        ic.part(poly((0, 8.4), (1.4, 5.8), (0, 4.6), (-1.4, 5.8)), FUCH, .5, line=False, within=n)
        for s in (-1, 1):
            ic.part(poly((s * 7, -4), (s * 4.8, -5.6), (s * 4.6, -2.4)), LIME, .5, line=False, within=n)
    return m


def _tail(ic, pts, c=(LIME, CREAM, FUCH), w=2.6):
    ic.part(stroke(pts, (w, w, .8), True), c[0], tube(pts, w, True) + .1)


def _stone(ic, r=1.0):
    """Gruda: grey boulder with a tuft of moss."""
    m = blob((-8, 3), (-8.6, -3), (-4.4, -7.4), (2.6, -8), (7.6, -4.6), (8.8, 2), (5.4, 6.8), (-4, 7))
    ic.part(m, STONE, ball(0, 0, 10, 9) + .02)
    g = blob((-5.6, -6.2), (-2, -10), (1.4, -8), (4.6, -9), (4, -5.6), (0, -5.4))
    ic.part(g, KELP, lin((-4, -9), (4, -5), .84, .5))
    return m


@icon
def zefka_primary():
    ic = new('zefka')
    for a, b in (((0, 30), (9, 22)), ((0, 20), (6, 15)), ((10, 32), (15, 27))):
        streak(ic, a, b, 2.6, '#ffd3e0')
    with at(17.6, 14.4, 14):
        def rose(n, r, k, p=0.0):
            return poly(*[((r + k * math.cos(n * a + p)) * math.cos(a), (r + k * math.cos(n * a + p)) * math.sin(a)) for a in np.linspace(0, math.tau, 160, False)])
        ic.part(rose(8, 11.4, 2), PAPERB, .5, rim=(.2, .16))
        for i in range(8):
            a = i * math.pi / 4
            c, s = math.cos(a), math.sin(a)
            ic.part(ell(8.8 * c, 8.8 * s, 3.1, 1.7, math.degrees(a)), LIME if i % 2 else CREAM, lin((-9, -9), (9, 9), .8, .5), line=False)
        ic.part(rose(8, 5.2, .8, math.pi), PAPERB, .1, line=False)
        ic.part(rose(4, 3.9, 1.0), FUCH, lin((-4, -4), (4, 4), .8, .44), line=False)
        ic.part(ell(0, 0, 1.7), CREAM, .9, line=False)
    return ic


@icon
def zefka_secondary():
    ic = new('zefka')
    with at(20, 12.6, 30, .98):
        _kite(ic, deco=False)
        ic.part(poly((0, -12), (3.0, -8.6), (0, -5.6), (-3.0, -8.6)), LIME, .62, line=False)
    with at(12, 21.6, -8, 1.02):
        _stone(ic)
    # folded wings around the stone
    ic.part(blob((24, 14), (27, 19), (24, 26), (16, 28.4), (14, 26), (20, 22), (21, 16)), PAPERB, lin((22, 14), (18, 28), .74, .4))
    for x, y in ((15.6, 25.8), (18.6, 25)):
        ic.ink(hair((x, y), (x - 1, y + 2)), FUCH[3])
    ic.ink(hair((5, 20), (6, 21), (8, 21), (9, 20)), STONE[0])
    ic.ink(hair((12, 19), (13, 20), (15, 20), (16, 19)), STONE[0])
    ic.ink(hair((10, 24), (12, 24)), STONE[0])
    ic.stamp(17, 9, '''
c...c
.ccc.
''', {'c': CREAM[3]})
    ic.stamp(23, 9, '''
c...c
.ccc.
''', {'c': CREAM[3]})
    ic.stamp(3, 3, '''
.hh.hh.
hHhhhhh
hhhhhhd
.hhhhd.
..hhd..
...d...
''', {'h': CREAM[2], 'H': CREAM[4], 'd': CREAM[1]})
    return ic


@icon
def zefka_passive():
    ic = new('zefka')
    with at(16, 15.6, 9, 1.17):
        _kite(ic)
        for x in (-4, 4):
            ic.part(ell(x, -2.2, 3.4, 3.7), CREAM, .92, line=PAPERB[0])
            ic.ink(ell(x + .2, -1.4, 1.1), PAPERB[0])
        ic.ink(hair((-7, -6.6), (-3, -8.2)), CREAM[2])
        ic.ink(hair((3, -8.2), (7, -6.6)), CREAM[2])
        ic.ink(hair((-2, 3.6), (-1, 2.8), (0, 3.6), (1, 2.8), (2, 3.6)), CREAM[3])
    ic.part(blob((27, 4), (29.4, 8), (27, 10.4), (24.6, 8)), WATER, ball(27, 8, 2.6, 3.2) + .2)
    ic.part(blob((4.4, 9), (6, 11.6), (4.4, 13.2), (2.8, 11.6)), WATER, .8)
    return ic


@icon
def zefka_a1():
    ic = new('zefka')
    r = [(32, -1), (28, 4), (24.4, 4), (21.6, 8)]
    ic.part(stroke(r, 2.8, True), CREAM, tube(r, 2.8, True) + .12)
    with at(14.6, 18.4, 32):
        o = blob((-8, -7.6), (0, -12.4), (8, -7.6), (8.4, 4), (4.4, 12), (-4.4, 12), (-8.4, 4))
        i = blob((-4.4, -6), (0, -8.8), (4.4, -6), (4.8, 3.4), (2.2, 8.2), (-2.2, 8.2), (-4.8, 3.4))
        ic.part(o & ~i, STEEL, ball(-1, -2, 12, 16) + .08)
        ic.erase(i)
        ic.part(stroke([(6.4, -5.4), (6.8, 4)], 3.4), LIME, tube([(6.4, -5.4), (6.8, 4)], 3.4) + .04)
    k = (20.4, 8.4)
    ic.part(ell(*k, 4.4, 3.8, 32), CREAM, ball(*k, 4.8) + .08)
    ic.ink(hair((17, 7), (20, 10), (22, 12)), CREAM[1])
    ic.ink(hair((19, 5), (22, 8), (24, 10)), CREAM[1])
    return ic


@icon
def zefka_a2():
    ic = new('zefka')
    for a, b, w in (((0, 31), (11, 21), 5), ((0, 22), (8, 15), 2.4), ((10, 32), (17, 26), 2.8)):
        streak(ic, a, b, w, '#ffd3e0')
    with at(18.6, 14, -22, 1.12):
        ic.part(stroke([(-6, 1), (-10.4, -3.6), (-11, -6)], (3.4, 3, 2.6), True), STONE, .56)
        ic.part(stroke([(7, 1), (11, -1), (12.6, -4)], (3.4, 3, 2.6), True), STONE, .4)
        _stone(ic)
        for x in (-3, 3.2):
            ic.ink(ell(x, -1.6, 1.9, 2.1), CREAM[4])
            ic.ink(ell(x + .5, -1.7, .9), STONE[0])
        mo = blob((-3.4, 1.8), (0, 2.4), (3.6, 1.6), (2.4, 5), (-1, 5.6))
        ic.ink(mo, STONE[0])
        ic.ink(blob((-1.6, 3.8), (1.8, 3.6), (1, 5), (-.8, 5.2)), FUCH[2])
    return ic


def _curl(ic, pts, w, ramp=CREAM, lv=.9):
    ic.part(stroke(pts, w, True), ramp, tube(pts, w if not isinstance(w, tuple) else max(w), True) * .5 + lv * .5)


@icon
def zefka_a3():
    ic = new('zefka')
    with at(10, 16.6, 14, .98):
        _kite(ic, deco=False)
        for s in (-1, 1):
            ic.ink(hair((s * 5.6, -3.4), (s * 3, -2), (s * 5.6, -.6)), CREAM[3])
        ic.part(ell(1, 3.4, 2.3), CREAM, .8, line=False)
        ic.ink(ell(1, 3.4, 1.1), PAPERB[0])
    _curl(ic, [(17.6, 11), (21, 9.4), (26, 9.6), (29.4, 6.6), (27.4, 3), (23.6, 3.8), (24, 6)], (1, 2.4, 2.8, 2.8, 2.4, 2, 1))
    _curl(ic, [(18, 17), (23, 16.4), (28, 17.4), (29.4, 21), (26.4, 22.4), (25, 20.4)], (1, 2.4, 2.8, 2.6, 2.2, 1))
    _curl(ic, [(15.4, 22.4), (20.6, 24.4), (25, 27), (23.4, 30.2), (20, 28.8)], (1, 2.4, 2.8, 2.4, 1))
    return ic


@icon
def zefka_ult():
    ic = new('zefka')
    _tail(ic, [(15, 22), (9, 21), (6, 16), (1, 15)], (LIME,), 3)
    _tail(ic, [(16, 23), (20, 27), (25, 26), (30, 30)], (CREAM,), 3)
    with at(19.6, 12.6, 20, 1.0):
        _kite(ic)
        for x in (-3.8, 3.8):
            ic.part(ell(x, -3, 2.8, 2.8), CREAM, .92, line=PAPERB[0])
            ic.ink(ell(x + .5, -3.8, 1.2), PAPERB[0])
        ic.part(blob((-2.6, 1), (0, 1.8), (2.6, 1), (0, 4)), FUCH, .7, line=False)
    ic.part(stroke([(0, 32.6), (6.4, 28)], 2.8), ROPE, tube([(0, 32), (6.4, 28)], 2.8) + .1)
    for b in ((11.4, 28.4), (10.4, 25), (7, 23.8)):
        ic.part(stroke([(6, 28), b], (1.7, .8)), ROPE, .85)
    return ic


# ================================================================== BOLKO
def _bubble(ic, x, y, r, a=150):
    ic.part(ell(x, y, r), GLASS, .5, alpha=a)
    ic.part(ell(x, y, r) & ~ell(x - r * .16, y - r * .16, r * .98), GLASS, .74, line=False, alpha=230)
    ic.part(ell(x, y, r) & ~ell(x + r * .22, y + r * .22, r * 1.0) & ell(x - r * .1, y - r * .1, r * .95), GLASS, .3, line=False, alpha=190)
    ic.dot(ring(x, y, r * .66, max(1.1, r * .2), 188, 262), GLASS[4])
    if r > 4:
        ic.dot(ring(x, y, r * .68, max(1, r * .1), 20, 62), GLASS[3])


def _pipe(ic, a, b, w=3.0, hot=True, grip=True):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    ic.part(stroke([a, b], w), IRON, tube([a, b], w) + .12)
    if grip:
        p, q = a + d * .12, a + d * .46
        ic.part(stroke([p, q], w + 1.4), LEATHER, tube([p, q], w + 1.4))
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * (w + 1.4) / 2
        for t in (.2, .3, .4):
            c = a + d * t
            ic.ink(stroke([c - n, c + n], .9), LEATHER[1])
    if hot:
        ic.part(stroke([a + d * .84, b], w), EMBER, tube([a, b], w) + .16, line=False)
        ic.part(stroke([a + d * .94, b], w), EMBER, tube([a, b], w) + .34, line=False)


@icon
def bolko_primary():
    ic = new('bolko')
    _bubble(ic, 21, 11.4, 9.6)
    _pipe(ic, (1, 30.6), (14.6, 17.4), 3.4)
    _bubble(ic, 27, 26, 2.8, 210)
    _bubble(ic, 5.4, 9, 2.2, 210)
    return ic


@icon
def bolko_secondary():
    ic = new('bolko')
    burst(ic, 14, 13.4, 11, 4.4, 9, 10, '#fbfff4', .9)
    c = (19.4, 19.4)
    _bubble(ic, *c, 10.4)
    for p in ([(13, 13), (17, 16), (16, 20), (20, 23)], [(17, 16), (22, 15), (24, 18)], [(16, 20), (12, 22)]):
        ic.dot(hair(*p), GLASS[4])
    ic.part(poly((9, 20), (3, 21.6), (6, 25)), GLASS, .8)
    ic.part(poly((20, 7.6), (24, 2.4), (25, 7.4)), GLASS, .8)
    ic.part(poly((5, 13), (1.6, 15.4), (5, 17)), GLASS, .74)
    _pipe(ic, (-3, -3.6), (13, 12.6), 3.6, grip=False)
    return ic


@icon
def bolko_passive():
    ic = new('bolko')
    def shard(a, b, w, k=.5):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w
        p, q = a + d * k + n, a + d * (k + .16) - n * .8
        m = poly(tuple(a), tuple(p), tuple(b), tuple(q))
        ic.part(m, GLASS, .5)
        ic.part(poly(tuple(a), tuple(p), tuple(b), tuple(a + d * .62)), GLASS, .3, line=False, within=m)
        ic.part(poly(tuple(a), tuple(a + d * .62), tuple(q)), GLASS, .74, line=False, within=m)
        ic.ink(hair(tuple(a + d * .1), tuple(a + d * .62)), GLASS[4])
        ic.ink(hair(tuple(a + d * .62), tuple(b)), GLASS[3])
    shard((3.4, 14), (13, 4), 2.6)
    shard((18, 30), (29.4, 20), 3)
    shard((4.4, 29), (28.4, 3.4), 5.4, .42)
    ic.top(pix((25, 11), (26, 10), (26, 11), (26, 12), (27, 11), (9, 17), (22, 27)), '#fbfff4')
    return ic


def _mannequin(ic, x, y, s=1.0):
    with at(x, y, 0, s):
        ic.part(stroke([(-1.6, 7), (-1.8, 12)], 2.4), LEATHER, .4)
        ic.part(stroke([(1.6, 7), (1.8, 12)], 2.4), LEATHER, .3)
        ic.part(blob((-3.6, 2), (0, .4), (3.6, 2), (3.4, 8), (-3.4, 8)), CLOTHR, lin((-3, 1), (3, 8), .74, .36))
        ic.part(ell(0, -2.6, 3.4), SKIN, ball(0, -2.6, 3.6) + .06)


@icon
def bolko_a1():
    ic = new('bolko')
    dome = blob((5.4, 26), (4.6, 14), (9, 6.6), (16, 4.4), (23, 6.6), (27.4, 14), (26.6, 26))
    ic.part(dome, GLASS, .52, alpha=130)
    ic.dot(dome & ~blob((7.4, 28), (6.4, 14.4), (10.4, 8.6), (16, 6.4), (21.6, 8.6), (25.6, 14.4), (24.6, 28)), GLASS[3])
    for s in (-1, 1):                                           # the friend inside
        ic.part(stroke([(16 + s * 4, 18), (16 + s * 5.6, 21)], 2.4), LINEN, .7 if s < 0 else .4)
    ic.part(blob((11.8, 26.4), (12, 18.4), (16, 16.6), (20, 18.4), (20.2, 26.4)), LINEN, lin((13, 17), (20, 25), .84, .42))
    ic.part(rect(12, 22, 20, 23.6), LEATHER, .5, line=False)
    ic.part(ell(16, 13.2, 4.2, 4), SKIN, ball(16, 13.2, 4.4) + .1)
    ic.part(blob((11.8, 12.4), (12.6, 8.8), (16, 7.6), (19.6, 8.8), (20.2, 12.4), (18, 10.6), (14, 11)), CHOCO, .5, line=False)
    ic.on |= rect(13, 8, 19, 11)
    ic.ink(pix((14, 13), (17, 13)), SKIN[0])
    ic.ink(rect(15, 15, 17, 16), SKIN[1])
    ic.dot(stroke([(9, 20), (8.8, 14.6), (11, 10.4)], (1, 2.2, 1.2), True), GLASS[4])
    ic.dot(stroke([(23.6, 22), (23.8, 17)], 1.1), GLASS[4])
    ic.part(ell(16, 3.4, 2.8), GLASS, ball(16, 3.4, 2.8) + .16)
    ic.part(rect(2.6, 25.4, 29.4, 30), LEATHER, lin((2, 25), (29, 30), .8, .36))
    ic.part(rect(2.6, 25.4, 29.4, 27), LEATHER, .8, line=False)
    return ic


@icon
def bolko_a2():
    ic = new('bolko')
    H = R('#4a2418', '#9a5a2c', '#d08b42', '#efb766', '#fbe0a0')
    for p, w in (([(18, 19), (22, 14), (26, 10)], 3.4), ([(19, 22), (24, 21), (31, 21)], 3), ([(16, 26), (21, 28), (28, 31)], 2.6)):
        ic.under(stroke(p, (.8, w, w * .4), True), '#fbfff4', .85)
    _bubble(ic, 26, 6.4, 5)
    _bubble(ic, 28, 17, 2.9)
    _bubble(ic, 26.4, 26.6, 3.5)
    with at(11, 18.6, 12):                                      # puffed cheeks, seen from the front
        ic.part(poly((-9.6, 0), (-10.6, -7), (-8.6, -9), (-9, -12), (-5, -11.4), (-4, -14.6), (-1, -12), (1.6, -15), (3.4, -12), (7.4, -13.4), (7.8, -10), (10.4, -8), (9.4, 0)), H, lin((-8, -12), (8, -2), .8, .34))
        ic.part(blob((-7, -8), (0, -9), (7, -8), (10, 1), (9, 6.6), (4.6, 10), (0, 10.8), (-4.6, 10), (-9, 6.6), (-10, 1)), SKIN, .66)
        for s in (-1, 1):
            ic.part(ell(s * 5.8, 4, 4.4, 4.2), SKIN, ball(s * 5.8, 4, 4.8) + .1, line=False)
            ic.ink(ell(s * 6.2, 4.6, 2, 1.5), CLOTHR[3])
            ic.ink(hair((s * 4 - 2, -2), (s * 4, -3), (s * 4 + 2, -2)), SKIN[0])
        ic.part(ell(.4, 1, 2.2, 1.9), R('#5a2a2a', '#a85a40', '#d98662', '#f0aa80', '#ffd4b0'), ball(.4, 1, 2.4) + .1, line=SKIN[1])
        ic.ink(ell(.4, 6.6, 1.9, 1.9), SKIN[1])
        ic.ink(ell(.4, 6.6, 1.1, 1.1), SKIN[0])
        ic.part(stroke([(-8.6, -7.6), (8.6, -7.6)], 2.4), LEATHER, .3)
        for s in (-1, 1):
            ic.part(ell(s * 3.7, -7.8, 3.2, 2.9), LEATHER, ball(s * 3.6, -7.8, 3) + .16)
            ic.part(ell(s * 3.7, -7.8, 1.9, 1.7), GLASS, lin((s * 3.7 - 1, -9), (s * 3.7 + 1, -6), .96, .5), line=False)
    return ic


@icon
def bolko_a3():
    ic = new('bolko')
    H = R('#4a2418', '#9a5a2c', '#d08b42', '#efb766', '#fbe0a0')
    D = R('#1c2038', '#35456a', '#56709a', '#86a0be', '#c0d2da')
    with at(15.4, 21.4, 14, 1.1):
        for p, lv in (([(-1.6, 3), (-4.4, 5.6), (-3.4, 9.4)], .5), ([(1.8, 3), (3.6, 6.4), (7, 7.6)], .3)):
            ic.part(stroke(p, 2.8, True), D, lv)
            ic.part(ell(*p[-1], 1.8), CHOCO, lv, line=False)
        for s in (-1, 1):
            ic.part(stroke([(s * 3, -1), (s * 6, -5.4), (s * 4.4, -11)], (2.8, 2.8, 2.4), True), CLOTHR, .7 if s < 0 else .4)
        ic.part(blob((-3.8, -1.4), (3.8, -1.4), (3.4, 4), (-3.4, 4)), CLOTHR, .6)
        ic.part(blob((-2.4, .2), (2.4, .2), (3.6, 5.4), (-3.6, 5.4)), LEATHER, .5, line=LEATHER[1])
        ic.part(ell(0, -4, 3.5), SKIN, .7)
        ic.part(ell(1.2, -3.4, 2.4) & ell(0, -4, 3.5), SKIN, .5, line=False)
        ic.part(blob((-3.8, -4.4), (-2.8, -7.4), (2.8, -7.4), (3.8, -4.4), (1.4, -5.6), (-1.6, -5.4)), H, .6, line=False)
        ic.ink(pix((-2, -4), (1, -4)), SKIN[0])
    _bubble(ic, 18.6, 5.6, 7.6)
    ic.top(pix((28, 24), (28, 27), (27, 21), (5, 27), (4, 24), (6, 21)), '#fbfff4', .8)
    return ic


@icon
def bolko_ult():
    ic = new('bolko')
    X, Y = fine()
    dome = cut((np.hypot(X - 16, (Y - 25.6) * .74) <= 14.4) & (Y <= 26))
    ic.part(dome, GLASS, .5, alpha=110)
    w = dome & cut(Y > 12.4 + np.sin(X * .7) * .8)
    ic.part(w, WATER, lin((4, 12), (26, 27), .62, .34), line=False, alpha=200)
    ic.dot(w & ~move(w, 0, 1), WATER[4])
    k = [(24.6, 26), (22.8, 21.6), (25.4, 17), (23.6, 12.6)]
    ic.part(stroke(k, (2.8, 2.4, .8), True), KELP, .64)
    with at(12.6, 19.4, -14, 1.08):
        ic.part(poly((-5, 0), (-9.4, -3.6), (-9, 3.8)), CLOTHR, .5)
        ic.part(blob((-6.4, 0), (-2, -3.8), (3.4, -3.6), (6.6, 0), (3.4, 3.4), (-2, 3.6)), CLOTHR, ball(0, 0, 7.4, 4.6) + .1)
        ic.part(poly((-2, -3), (1, -6), (3, -3)), CLOTHR, .36, line=False)
        ic.ink(ell(3.6, -.8, 1.2), CREAM[4])
        ic.ink(pix((3.6, -1)), '#231723')
    ic.dot(dome & ~shrink(shrink(dome)) & rect(0, 0, 32, 25), GLASS[3])
    ic.dot(ring(16, 25.6, 11, 1.8, 208, 250, ry=15), GLASS[4])
    ic.top(pix((18, 16), (20, 13), (19, 10)), GLASS[4])
    ic.part(blob((1, 26.6), (8, 25), (16, 26.4), (24, 25), (31, 26.6), (30, 31), (2, 31)), CREAM, lin((2, 25), (28, 31), .7, .34))
    return ic


# ================================================================== GLUSZA
BELL = R('#0a1c1e', '#1f4a44', '#3f7d68', '#78ae8a', '#c4dfb4')


def _bell(ic, clapper=True, ramp=BELL):
    """Bell, crown up, middle of the body at 0,0; about 22 x 24."""
    if clapper:
        ic.part(ell(0, 11.6, 3.2, 3.4), BONE, ball(0, 11.6, 3.4) + .02)
    ic.part(ring(0, -10.6, 2.6, 2.2), ramp, .5)
    m = blob((-4.6, -9.6), (4.6, -9.6), (6.8, -5), (7.4, 1), (9, 6), (11.4, 9.4), (0, 10.4), (-11.4, 9.4), (-9, 6), (-7.4, 1), (-6.8, -5))
    ic.part(m, ramp, tube([(0, -10), (0, 10)], 21) + .0)
    b = poly((-12, 6.4), (12, 6.4), (13, 10.6), (-13, 10.6))
    ic.part(b & m, ramp, tube([(0, -10), (0, 10)], 23) + .12, line=ramp[1])
    ic.ink(stroke([(-7.4, -3), (7.4, -3)], 1) & m, ramp[1])
    ic.ink(stroke([(-7.4, -2), (7.4, -2)], 1) & m & ~stroke([(1, -2), (9, -2)], 1.2), ramp[3])
    return m


def _eye(ic, x, y, r, ry=None):
    ry = ry or r
    ic.part(ell(x, y, r, ry), LINEN, ball(x, y, r * 1.1, ry * 1.1) + .14)
    ic.part(ell(x + .2, y + .2, r * .46, ry * .5), BELL, .5, line=False)
    ic.ink(ell(x + .2, y + .2, r * .2, ry * .34), '#070f12')
    ic.dot(pix((x - r * .4, y - ry * .45)), '#ffffff')


@icon
def glusza_primary():
    ic = new('glusza')
    a = [(3 + 24.6 * math.cos(math.radians(t)), 2 + 24.6 * math.sin(math.radians(t))) for t in range(100, 40, -6)]
    ic.part(stroke(a, (.4, 2.4, 4.4, 6.4)), BELL, .62)
    ic.part(stroke(a, (.1, .8, 1.4, 1.8)), BELL, .9, line=False)
    t = [(1, -3), (7.6, 1), (10.6, 7.6), (17.6, 14.6)]                                   # the tongue is the heart of the bell
    ic.part(stroke(t, (6.4, 5.6, 4.6, 4), True), WINE, tube(t, 5.4, True) + .02)
    for x0, y0, x1, y1 in ((3, 1, 6, -3), (6.6, 4.6, 10.6, 1.4), (9, 8.6, 13, 6), (13, 12, 15.6, 9)):
        ic.ink(hair((x0, y0), (x1, y1)), WINE[1])
    with at(19.8, 19.4, -20, 1.14):
        m = blob((0, -4), (3.4, -7.8), (8.6, -6), (8.4, 0), (4, 6), (0, 10.2), (-4, 6), (-8.4, 0), (-8.6, -6), (-3.4, -7.8))
        ic.part(m, WINE, ball(-.4, -1, 10.6, 12) + .08)
        ic.ink(hair((-4, 1), (-1, 2), (-2, 6)), WINE[1])
        ic.ink(hair((3, -4), (5, -1), (4, 2)), WINE[1])
        ic.ink(stroke([(-6.4, -4), (-5, -5.4)], 1.6), WINE[4])
        ic.ink(hair((0, -4), (0, -1)), WINE[0])
    return ic


@icon
def glusza_secondary():
    ic = new('glusza')
    for r, w in ((13.4, 1.8), (17.4, 1.5)):
        ic.under(ring(15.6, 19, r, w, -38, 24), '#d8c3a0', .9)
        ic.under(ring(15.6, 19, r, w, 118, 176), '#d8c3a0', .9)
    with at(16.6, 14.6, 20, 1.0):
        _bell(ic)
    return ic


@icon
def glusza_passive():
    ic = new('glusza')
    e = blob((2, 16), (9, 9), (16, 6.8), (23, 9), (30, 16), (23, 23), (16, 25.2), (9, 23))
    ic.part(e, LINEN, ball(16, 15, 14.4, 10) + .1)
    ic.part(ell(16, 15.8, 6.6), BELL, ball(16, 15.8, 7.4) + .1)
    ic.ink(ell(16, 15.8, 2, 5), '#070f12')
    ic.ink(rect(11, 12, 13, 14), '#ffffff')
    a, b = (27, 2.6), (5, 29.4)
    ic.erase(stroke([a, b], 7.6))
    ic.part(stroke([a, b], (2.4, 4.6, 2.4)), BONE, tube([a, b], 4.6) + .06)
    return ic


@icon
def glusza_a1():
    ic = new('glusza')
    T = R('#16292a', '#5d8478', '#9cc0a6', '#d0e6c6', '#f4fce6')       # teeth of pale verdigris
    ic.part(blob((1, 11), (8, 4.6), (16, 3), (24, 4.6), (31, 11), (31, 17), (24, 23), (16, 24.4), (8, 23), (1, 17)), BELL, .1, rim=(.34, .1))
    for x, d in ((4.4, 1.5), (9.8, .4), (22.2, .4), (27.6, 1.5)):
        t, b = 6.6 + d * 1.6, 21 - d * 1.4
        ic.part(poly((x - 2.7, t), (x + 2.7, t), (x + 2.2, 12), (x, 14.8), (x - 2.2, 12)), T, lin((x - 2, t), (x + 2, 14), .92, .36), line=BELL[0])
        ic.part(poly((x - 2.7, b), (x + 2.7, b), (x + 2.2, 17), (x, 14.6), (x - 2.2, 17)), T, lin((x - 2, 14), (x + 2, b), .74, .3), line=BELL[0])
    for x, y, r in ((24, 29.4, 3.8), (19.4, 28.4, 4)):         # the finger on the lips
        ic.part(ell(x, y, r), BONE, ball(x, y, r) + .02)
    f = [(13.6, 33), (14.6, 23), (15.4, 13)]
    ic.part(stroke(f[:2], 6.4), BONE, tube(f[:2], 6.4) + .04)
    ic.part(stroke(f[1:], (6, 5)), BONE, tube(f[1:], 5.6) + .04)
    ic.part(poly((13.2, 12.4), (18, 12), (17, 4), (16.2, 1.4), (14.6, 4)), BONE, lin((14, 4), (18, 10), .96, .5))
    ic.part(ell(14.6, 22.6, 3.7, 2.9), BONE, ball(14.6, 22.6, 3.9) + .08)
    return ic


@icon
def glusza_a2():
    ic = new('glusza')
    ic.under(ell(16, 28, 14.6, 3.8), '#070f12', .9)
    for a, b in (((5, 1), (6, 6)), ((27, 1), (26, 6)), ((2, 8), (3, 12)), ((30, 8), (29, 12))):
        streak(ic, a, b, 1.8, '#a6cfa4', .8)
    for pts in ([(10, 24), (8.6, 28), (6, 29.4)], [(12.6, 24), (12, 29), (10.6, 31)], [(15, 24), (15.4, 29), (15, 31.4)]):
        ic.part(stroke(pts, (3, 2.8, 2.2), True), SKIN, .62)
    with at(16.4, 13.4, -9, 1.12):
        _bell(ic, clapper=False)
    return ic


@icon
def glusza_a3():
    ic = new('glusza')
    X, Y = fine()
    dark = cut(X * .9 - Y > 4 + np.sin(X * .9 + Y * .5) * 1.4)
    ic.part(dark, BELL, .05)
    _eye(ic, 25, 6.4, 4.4, 3.6)
    p = [(33, 17), (23.6, 17.4), (16, 13.6)]
    ic.part(stroke(p[:2], 4.6), BELL, tube(p[:2], 4.6) - .1)
    ic.part(stroke(p[1:], (4.2, 5)), BONE, tube(p[1:], 4.6) + .04)
    ic.part(ell(*p[1], 3.2), BONE, ball(*p[1], 3.4) + .08)
    for D in ([(16.4, 11.4), (11, 5.4), (4.6, 4.4), (1.4, 7.4)], [(14.4, 13), (8, 11.4), (3.4, 14), (2, 19.4)],
              [(15, 15), (10, 18), (7.4, 22.6), (8.6, 28.6)], [(18, 16), (16.6, 21.4), (17.4, 26), (20.6, 30)]):
        ic.part(stroke(D, (3.8, 3.4, 2.8, .7), True), BONE, tube(D, 3.6, True) + .08)
    ic.part(ell(16.4, 13.4, 4, 3.6), BONE, ball(16.4, 13.4, 4.2) + .08)
    return ic


@icon
def glusza_ult():
    ic = new('glusza')
    ic.part(ell(16, 16, 15), BELL, ball(16, 16, 18) + .06)
    ic.part(ell(16.2, 16.2, 12.4), BELL, .3, line=False)
    ic.part(ell(16.4, 16.4, 11.4), BELL, .05, line=BELL[0])
    for i in range(10):
        a = math.radians(i * 36 + 12)
        c, s = math.cos(a), math.sin(a)
        r0, r1, w = 12, 6.2 + (i % 2) * .8, .23
        P = [(16.4 + r0 * math.cos(a - w), 16.4 + r0 * math.sin(a - w)), (16.4 + r0 * math.cos(a + w), 16.4 + r0 * math.sin(a + w)), (16.4 + r1 * c, 16.4 + r1 * s)]
        ic.part(poly(*P), BONE, .8 - (c + s) * .14, line=False)
    _eye(ic, 16.6, 16.4, 4.9)
    return ic
