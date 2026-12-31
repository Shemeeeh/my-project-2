"""The 24 shop items, 32x32 on transparent ground. Bottom left to top right wherever the thing allows it."""
import math

import numpy as np

from _pix import *                                              # noqa: F401,F403
from _abilities import _block, _eye, _puff, blob                # noqa: F401

ALL = {}
OUT = '#221827'


def item(f):
    ALL[f.__name__] = f
    return f


def _drop(ic, x, y, r=1.6, ramp=WATER):
    m = blob((x, y - r * 1.9), (x + r, y), (x, y + r), (x - r, y))
    ic.part(m, ramp, ball(x, y, r * 1.1, r * 1.4) + .16)
    ic.ink(pix((x - r * .5 - .3, y - .5)), ramp[4])


# ------------------------------------------------------------------ tier 1
@item
def mokre_naboje():
    ic = Icon(OUT)
    for x, y in ((21.6, 20.6), (10.4, 11.4), (15.4, 16.4)):
        with at(x, y, 45, 1.0):
            ic.part(blob((-3, -4), (-2.6, -8.4), (0, -11.6), (2.6, -8.4), (3, -4)), STEEL, tube([(0, 0), (0, -11)], 6.4) - .06)
            ic.part(rect(-3.2, -4.6, 3.2, 9), BRASS, tube([(0, -5), (0, 9)], 6.6) + .05)
            ic.part(rect(-3.8, 7.2, 3.8, 10), BRASS, tube([(0, -5), (0, 9)], 7.8) - .06, line=BRASS[0])
            ic.ink(rect(-3.2, -4.4, 3.2, -3.4), BRASS[1])
    _drop(ic, 26.4, 8, 2.2)
    _drop(ic, 5, 25.4, 2.4)
    ic.ink(pix((13, 19), (14, 20)), WATER[3])
    return ic


@item
def zardzewialy_spust():
    ic = Icon(OUT)
    with at(16, 16, -14):
        g = [(-10, -5), (-10.6, 3), (-5, 9.6), (3.6, 9.4), (9.6, 4), (10.6, -5)]
        ic.part(stroke(g, 3.8, True), RUST, tube(g, 3.8, True))
        t = [(1.4, -6), (3.4, -1), (1.4, 3), (-3.4, 5.4)]
        ic.part(stroke(t, (5.4, 4.6, 3.6, 2), True), STEEL, tube(t, 4.6, True) - .04)
        ic.ink(hair((2, 1), (3, 2)), RUST[2])
        ic.part(blob((-13, -10), (13, -10), (13.4, -4.4), (-13.4, -4.4)), RUST, lin((-12, -9), (12, -4), .84, .38))
        for x in (-9.4, 9.4):
            ic.part(ell(x, -7.2, 1.7), IRON, .7)
        ic.part(blob((-3.6, -10), (1.6, -10.4), (3, -7.6), (-1, -6.4)), RUST, .3, line=False)
        ic.ink(pix((-10, 5), (6, 7), (7, 6), (-6, 9)), RUST[3])
    return ic


def _biscuit(ic, x, y, rot, bite=False):
    with at(x, y, rot):
        s = blob((-9, -6.6), (0, -7.4), (9, -6.6), (9.8, 0), (9, 6.6), (0, 7.4), (-9, 6.6), (-9.8, 0))
        lo = blob((-9, -4.6), (0, -5.4), (9, -4.6), (9.8, 2), (9, 8.8), (0, 9.8), (-9, 8.8), (-9.8, 2))
        if bite:
            b = ell(8.6, -6.4, 4.2) | ell(4.6, -8.6, 2.4)
            s, lo = s & ~b, lo & ~move(b, 0, 1)
        ic.part(lo | s, CRUST, .3)
        ic.part(s, CRUST, lin((-9, -6), (9, 7), .84, .52), line=False)
        ic.ink(shrink(s) & ~shrink(shrink(s)), CRUST[3])
        for i in (-5.4, 0, 5.4):
            for j in (-3.6, 0, 3.6):
                if not (bite and i > 2 and j < -2):
                    ic.ink(pix((i - .5, j - .5)), CRUST[1])


@item
def sucharki():
    ic = Icon(OUT)
    _biscuit(ic, 16.8, 22.8, 6)
    _biscuit(ic, 14.6, 16.6, -7)
    _biscuit(ic, 16.4, 9.2, -16, True)
    ic.part(rect(27, 12, 29, 14), CRUST, .6)
    ic.part(rect(29, 17, 30, 18), CRUST, .7)
    return ic


def _boot(ic, lv=0.0):
    sh = blob((-5, -12), (5, -12.6), (5.2, -2), (5.6, 2), (11, 3.6), (13, 7.4), (12, 10.4), (-5.4, 10.4), (-5.8, 4))
    ic.part(sh, RUBBER, lin((-6, -10), (10, 9), .72 + lv, .32 + lv))
    ic.part(poly((-6, 9.4), (13.4, 9.4), (13, 12.4), (5, 12.4), (4, 11.4), (0, 11.4), (-1, 12.8), (-6, 12.8)), CREAM, lin((-5, 10), (12, 12), .74 + lv, .3 + lv))
    ic.part(poly((-5.8, -13.4), (5.8, -14), (5.8, -10.4), (-5.8, -9.8)), CREAM, lin((-5, 0), (5, 0), .8 + lv, .4 + lv))
    ic.ink(stroke([(-3, -7), (-3, 2)], 1.4), RUBBER[4 if lv >= 0 else 3])
    ic.ink(hair((7, 5), (10, 6)), RUBBER[4 if lv >= 0 else 3])


@item
def kalosze():
    ic = Icon(OUT)
    with at(17.6, 13.4, -2, .92):
        _boot(ic, -.18)
    with at(9.6, 18.4, -10, .98):
        _boot(ic)
    return ic


@item
def sol_trzezwiaca():
    ic = Icon(OUT)
    with at(14.6, 18.4, 18):
        m = blob((-3.4, -7), (3.4, -7), (4, -4), (8, -.6), (8.4, 6), (6.4, 10.4), (-6.4, 10.4), (-8.4, 6), (-8, -.6), (-4, -4))
        ic.part(m, GLASS, .72)
        ic.part(m & rect(-9, 1, 9, 11), LINEN, lin((-7, 1), (7, 10), .96, .5), line=False)
        for x, y in ((-5, 4), (-1.4, 2.4), (2.6, 4), (5, 7), (-2, 7), (1.4, 8.4), (-5.6, 8)):
            ic.part(poly((x, y - 1.8), (x + 1.8, y), (x, y + 1.8), (x - 1.8, y)), LINEN, .72 if x < 0 else .4, line=False, within=m)
            ic.ink(pix((x - 1, y - 1)), LINEN[4])
        ic.ink(stroke([(-6.4, 0), (-6.6, 5)], 1.4), GLASS[4])
        ic.part(rect(-4.4, -9, 4.4, -6), GLASS, lin((-4, 0), (4, 0), .9, .5))
        ic.part(rect(-3, -13, 3, -8.8), CORK, lin((-3, 0), (3, 0), .8, .36))
    for p, w in (([(20.6, 4), (24, 6.4), (27.6, 4.4), (30, 6.4)], 1.8), ([(23, 10), (26, 11.6), (29, 10)], 1.5), ([(14, 1.4), (17, 2.6)], 1.2)):
        ic.top(stroke(p, w, True), '#d8efe0')
    return ic


@item
def muszla_szumiaca():
    ic = Icon(OUT)
    P = R('#5a2c3e', '#a8667a', '#dba4a0', '#f6d7bf', '#fff5e4')
    with at(15.4, 16.4, 40):
        m = blob((0, -14), (3.4, -9.4), (8.6, -6), (10.4, 0), (7.4, 6.6), (2.4, 12), (-1.4, 15), (-3.4, 11), (-7, 5), (-9, -1), (-6.6, -6.4), (-2.8, -9.6))
        ic.part(m, P, ball(-1, -2, 11.4, 15) + .06)
        for y, w, c in ((-9.4, 3.6, .8), (-5.4, 7.4, 1.4)):
            ic.ink(stroke([(-w, y + 1.6), (0, y + c), (w, y - 1.8)], 1.1, True) & m, P[1])
            ic.ink(stroke([(-w, y + 2.7), (0, y + c + 1.1), (w - .6, y - .8)], .9, True) & m, P[4])
        for x in (-6, -3, 1):
            ic.ink(hair((x, -1), (x + 1.4, 3), (x + 3, 7)), P[3])
        a = blob((3.6, -2.4), (7.6, -.4), (6.4, 5), (2, 11), (-.4, 12.6), (1, 6), (1.4, 1))
        ic.part(a, R('#4b1734', '#7a2c4a', '#b8506a', '#dd8a90', '#f8c4b4'), lin((6, 0), (0, 10), .2, .74), line=P[0])
    for r in (4.4, 7.6):
        ic.top(ring(24.6, 25, r, 1.3, -38, 62), '#d8efe0')
    return ic


@item
def klepsydra():
    ic = Icon(OUT)
    S_ = R('#6a4a3c', '#b08a66', '#e0c08c', '#f4dfb2', '#fff6dc')
    with at(16, 16, 22):
        g = blob((-6.4, -10), (6.4, -10), (6, -4.6), (1.4, 0), (6, 4.6), (6.4, 10), (-6.4, 10), (-6, 4.6), (-1.4, 0), (-6, -4.6))
        ic.part(g, GLASS, lin((-6, 0), (6, 0), .82, .5))
        ic.part(g & poly((-6, -5.4), (6, -4.4), (.8, 0), (-.8, 0)), S_, lin((-4, 0), (5, 0), .72, .4), line=False)
        ic.part(g & (blob((-7, 11), (-4, 6.6), (0, 4.6), (4, 6.6), (7, 11))), S_, lin((-5, 5), (6, 10), .84, .4), line=False)
        ic.ink(rect(-.6, 0, .6, 6), S_[3])
        ic.ink(stroke([(-4.6, -8.4), (-4.4, -5.6)], 1.2), GLASS[4])
        ic.ink(stroke([(-4.8, 8), (-4, 5)], 1.2), GLASS[4])
        for x in (-8, 8):
            ic.part(rect(x - 1.1, -10, x + 1.1, 10), WOOD, .74 if x < 0 else .36)
        for y in (-12, 12):
            ic.part(rect(-10.4, y - 2, 10.4, y + 2), WOOD, lin((-10, y), (10, y + 1), .86, .36), rim=(.1, .1))
        ic.ink(rect(-8, -12.4, 6, -11.6), WOOD[4])
    return ic


@item
def kamizelka_korkowa():
    ic = Icon(OUT)
    B = R('#451c26', '#7c3238', '#ad5650', '#d58c7c', '#f0c4ae')
    with at(16, 16.4, -6):
        for s in (-1, 1):
            ic.part(stroke([(s * 7.6, -7), (s * 6.4, -12.6), (s * 2.4, -14)], 4, True), B, .72 if s < 0 else .4)
        m = blob((-12.6, -8.6), (-6.4, -10.4), (-3, -5), (0, -3.4), (3, -5), (6.4, -10.4), (12.6, -8.6), (11.6, 0), (12.6, 12), (0, 13), (-12.6, 12), (-11.6, 0))
        ic.part(m, CORK, .1)
        for i, x in enumerate((-9.2, -3.1, 3.1, 9.2)):
            t = (-8.4, -3.6, -3.6, -8.4)[i]
            p = blob((x - 2.5, t), (x + 2.5, t), (x + 2.8, 2), (x + 2.5, 12), (x - 2.5, 12), (x - 2.8, 2))
            ic.part(p, CORK, lin((x - 2.4, 0), (x + 3, 1), .96 - i * .05, .46 - i * .04), line=False)
            ic.on |= p
            ic.ink(pix((x - .6, t + 3), (x + .6, 10)), CORK[1])
        y = 5
        ic.part(poly((-13, y - 1.6), (13, y - 1.6), (13, y + 1.6), (-13, y + 1.6)) & m, B, lin((-12, 0), (12, 0), .78, .32), line=CORK[0])
        ic.part(rect(-3, y - 2.7, 3, y + 2.7), BRASS, .74, rim=(.15, .15))
        ic.ink(rect(-1.4, y - 1.2, 1.4, y + 1.2), B[0])
    return ic


# ------------------------------------------------------------------ tier 2
@item
def harpun():
    ic = Icon(OUT)
    with at(15, 17, 45):
        ic.part(rect(-1.6, 0, 1.6, 21), WOOD, tube([(0, 0), (0, 20)], 4))
        ic.part(poly((0, -20), (4.4, -11), (9.4, -.6), (7.4, .4), (2.2, -5.6), (2.2, 2), (-2.2, 2), (-2.2, -5.6), (-7.4, .4), (-9.4, -.6), (-4.4, -11)), STEEL, .44)
        ic.part(poly((0, -20), (0, 2), (-2.2, 2), (-2.2, -5.6), (-7.4, .4), (-9.4, -.6), (-4.4, -11)), STEEL, .78, line=False)
        ic.ink(hair((0, -17), (0, 1)), STEEL[4])
        ic.ink(hair((-5, -10), (-9, -1)), STEEL[4])
        ic.part(rect(-2.8, 2, 2.8, 7.4), ROPE, .6)
        for y in (3, 5, 7):
            ic.ink(hair((-2, y + 1), (2, y - .6)), ROPE[1])
    r = [(11.6, 22.6), (16.6, 26.4), (22, 24), (27, 26), (29.4, 23)]
    ic.part(stroke(r, 2.2, True), ROPE, tube(r, 2.4, True) + .1)
    return ic


@item
def sieci():
    ic = Icon(OUT)

    def f(u, v):                                                # a net spread in the air, corners weighted
        x, y = (u - .5) * 2, (v - .5) * 2
        px, py = x * 10.6 * (1 - .18 * (1 - y * y)), y * 10.6 * (1 - .18 * (1 - x * x))
        a = math.radians(14)
        return 16 + px * math.cos(a) - py * math.sin(a), 15.8 + px * math.sin(a) + py * math.cos(a)
    n = 4
    t = np.linspace(0, 1, 13)
    for i in range(n + 1):
        for P in ([f(i / n, v) for v in t], [f(v, i / n) for v in t]):
            edge = i in (0, n)
            ic.part(stroke(P, 2.2 if edge else 1.0), ROPE, lin((4, 4), (28, 28), .9, .5) - (0 if edge else .12), line=False)
    for i in range(1, n):
        for j in range(1, n):
            x, y = f(i / n, j / n)
            ic.part(rect(round(x) - 1, round(y) - 1, round(x) + 1, round(y) + 1), ROPE, .86, line=False)
    for u, v in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x, y = f(u, v)
        ic.part(ell(x, y, 3.4), IRON, ball(x, y, 3.4) + .16)
    return ic


@item
def krew_meduzy():
    ic = Icon(OUT)
    with at(16, 18, -14):
        b = ell(0, 2, 10.4)
        n = rect(-3, -12, 3, -6)
        ic.part(b | n, GLASS, .74)
        ic.part(b & ~ell(0, 1.4, 9.6), GLASS, .5, line=False)
        liq = ell(0, 2, 8.8) & rect(-12, -2, 12, 14)
        ic.part(liq, JELLY, ball(0, 0, 12, 13) - .06, line=False)
        ic.part(liq & rect(-12, -2, 12, -1), JELLY, .8, line=False)
        j = blob((-4.4, 3.4), (-3.4, -.6), (0, -2), (3.4, -.6), (4.4, 3.4), (0, 2.6))
        for x, k in ((-2.8, -1), (-.4, 1), (2.4, -1)):
            ic.part(stroke([(x, 3), (x + k * .8, 5.4), (x - k * .4, 8.6)], 1.2, True), JELLY, .95, line=False, within=liq)
        ic.part(j, JELLY, lin((-4, -2), (4, 4), 1.0, .72), line=JELLY[1])
        ic.ink(ring(0, 2, 8, 1.7, 184, 226), GLASS[4])
        ic.part(rect(-4.2, -13, 4.2, -10.4), GLASS, lin((-4, 0), (4, 0), .9, .5))
        ic.part(rect(-2.8, -16.4, 2.8, -12.8), CORK, lin((-3, 0), (3, 0), .8, .4))
        ic.part(stroke([(-3.4, -8), (3.4, -8)], 2), ROPE, .6)
    return ic


@item
def dzwonek_alarmowy():
    ic = Icon(OUT)
    with at(14.8, 16.8, 34):
        ic.part(ell(0, 9.4, 2.8), IRON, ball(0, 9.4, 3) + .16)
        ic.part(stroke([(0, -8), (0, -13)], (4.4, 5.4)), WOOD, tube([(0, -8), (0, -14)], 5.4) + .04)
        m = blob((-4, -8), (4, -8), (6.4, -4), (7.2, 2), (10.4, 7), (0, 8.4), (-10.4, 7), (-7.2, 2), (-6.4, -4))
        ic.part(m, BRASS, tube([(0, -9), (0, 9)], 18) + .06)
        ic.part(poly((-12, 4.4), (12, 4.4), (12, 9), (-12, 9)) & m, BRASS, tube([(0, -9), (0, 9)], 21) + .18, line=BRASS[1])
        ic.ink(stroke([(-7, -2.6), (7, -2.6)], 1) & m, BRASS[1])
        ic.part(ell(0, -7.8, 3, 1.8), BRASS, .7)
    for p in ([(3, 7), (1.6, 11)], [(7, 3.6), (4.4, 6)], [(27.6, 21), (26.4, 25)], [(30, 24), (28.6, 27.4)]):
        ic.top(stroke(p, 1.5), '#e8f4e4')
    return ic


@item
def latarka_gornika():
    ic = Icon(OUT)
    with at(20, 17.6, 10):
        ic.part(ring(1, -8, 5.4, 2.2, 160, 350, ry=6), IRON, .66)
        ic.part(rect(-4.6, 2.4, 6.6, 13), BRASS, tube([(1, 3), (1, 13)], 12) + .02)
        ic.part(rect(-5.6, .4, 7.6, 4.2), BRASS, tube([(1, 3), (1, 13)], 14) + .1)
        ic.part(blob((-3, .4), (-3.4, -5), (1, -8.4), (5.4, -5), (5, .4)), BRASS, tube([(1, 3), (1, 13)], 10) + .06)
        ic.ink(rect(-4, 8, 6, 9), BRASS[1])
        ic.ink(rect(-4, 9, -2, 12), BRASS[4])
        ic.part(rect(6.6, -4.4, 9.4, -1.8), IRON, .7)
    c = (12, 15)
    ic.part(ell(*c, 9.4, 10, -8), STEEL, ball(*c, 10) + .04)
    ic.part(ell(c[0] - .2, c[1], 7.6, 8.2, -8), STEEL, lin((6, 9), (18, 22), .3, .8), line=False)
    ic.part(ell(c[0] + .4, c[1] + .8, 5.2, 5.6, -8), LINEN, .74, line=False)
    ic.part(blob((9.4, 16), (12, 9.4), (15, 16), (13.6, 20), (10.6, 20)), LINEN, .96, line=False)
    ic.part(blob((11, 17), (12.2, 13.4), (13.6, 17), (12.4, 19.6)), GLASS, .74, line=False)
    ic.top(pix((1, 15), (0, 15), (3, 5), (2, 4), (3, 25), (2, 26), (12, 2), (12, 1)), '#fffaea')
    return ic


@item
def lina_abordazowa():
    ic = Icon(OUT)
    # coil
    for i, (rx, ry) in enumerate(((10.4, 7.6), (10.4, 7.6), (10.4, 7.6))):
        y = 24.6 - i * 2.4
        m = ring(11.6, y, rx - 1.5, 3, ry=ry - 1.2)
        ic.part(m, ROPE, ball(11.6, y, 12, 10) + .02, line=ROPE[0])
    for a in range(0, 360, 30):
        x, y = 11.6 + 8.9 * math.cos(math.radians(a)), 19.8 + 6.6 * math.sin(math.radians(a))
        ic.ink(hair((x - 1, y + 1), (x + 1, y - 1)), ROPE[1])
    r = [(17, 25), (20.4, 19), (20.6, 14)]
    ic.part(stroke(r, 2.6, True), ROPE, tube(r, 2.8, True) + .1)
    with at(21, 11.6, 20):
        ic.part(stroke([(0, 4), (0, -5)], 3), IRON, tube([(0, 4), (0, -5)], 3) + .14)
        for s in (-1, 1):
            p = [(0, 3), (s * 5.4, 2.4), (s * 8.4, -2.4), (s * 7.6, -7.4)]
            ic.part(stroke(p, (3, 3, 2.6, .8), True), IRON, tube(p, 3, True) + .14)
        p = [(0, 3), (.4, -.4), (-.6, -7), (0, -10.4)]
        ic.part(stroke(p, (3, 3, 2.6, .8), True), IRON, tube(p, 3, True) + .22)
        ic.part(ring(0, 5.4, 2.2, 1.6), IRON, .7)
    return ic


@item
def buklak():
    ic = Icon(OUT)
    s = [(23, 7), (30, 13), (27, 23), (18, 28.6)]
    ic.part(stroke(s, 2.2, True), LEATHER, .36)
    with at(14.6, 18, 32):
        m = blob((-2.6, -10), (2.6, -10), (4, -6), (8.8, -.4), (10, 6), (6, 11), (-6, 11), (-10, 6), (-8.8, -.4), (-4, -6))
        ic.part(m, LEATHER, ball(-.6, 2, 11.4, 13) + .05)
        ic.ink(stroke([(-6, 9.4), (-8.4, 5), (-7.4, 0), (-3, -6)], .9, True), LEATHER[1])
        for x, y in ((-7, 8), (-8, 5), (-8, 2), (-6, -1.4), (-4.4, -4)):
            ic.ink(pix((x, y)), CREAM[2])
        ic.part(blob((-.6, 1.4), (3, -.4), (6, 2.4), (4.4, 6.4), (.4, 6)), LEATHER, .5, line=LEATHER[1])
        ic.part(stroke([(-3.4, -8), (3.4, -8)], 2.4), ROPE, .7)
        ic.part(rect(-2.2, -13.6, 2.2, -9.6), BONE, lin((-2, 0), (2, 0), .9, .4))
        ic.part(ell(0, -14.6, 2.9, 1.9), CORK, .66)
    _drop(ic, 28.6, 5, 2.0)
    return ic


@item
def pas_nurka():
    ic = Icon(OUT)
    with at(16, 15.4, -14):
        back = ring(0, -2.4, 12.4, 4, 180, 360, ry=6.6)
        ic.part(back, LEATHER, .26)
        fr = ring(0, -2, 12.6, 6.4, 0, 180, ry=8.6)
        ic.part(fr, LEATHER, lin((-13, 0), (13, 6), .72, .32))
        for a, w in ((158, 5.4), (122, 6.4), (30, 5.4)):
            x, y = 12.6 * math.cos(math.radians(a)), -2 + 8.6 * math.sin(math.radians(a))
            with at(x, y, (a - 90) * .55):
                ic.part(blob((-w / 2, -4.4), (w / 2, -4.4), (w / 2 + .4, 0), (w / 2, 4.8), (-w / 2, 4.8), (-w / 2 - .4, 0)), IRON, lin((-3, -4), (3, 5), .92, .44))
        with at(2.4, 6.8, -4):
            b = rect(-4.6, -4.6, 4.6, 4.6)
            ic.part(b, BRASS, lin((-4, -4), (4, 4), .84, .4), rim=(.12, .12))
            ic.part(rect(-2, -2.2, 2, 2.2), LEATHER, .3, line=BRASS[0])
            ic.part(stroke([(-.4, 0), (4.8, 0)], 1.5), BRASS, .9)
    return ic


# ------------------------------------------------------------------ tier 3
@item
def serce_dzwonu():
    ic = Icon(OUT)
    H = R('#2c1c2a', '#74523a', '#b08847', '#dfbd6a', '#fdf0ba')
    with at(16, 17.6, 12):
        ic.part(rect(-1.9, -14, 1.9, -3), H, tube([(0, -15), (0, -5)], 4) + .04)
        ic.part(ring(0, -14, 2.8, 2.2), H, ball(0, -14, 4) + .1)
        m = blob((0, -4), (4, -8.6), (9.8, -6.6), (10.2, -.4), (5, 6.6), (0, 12), (-5, 6.6), (-10.2, -.4), (-9.8, -6.6), (-4, -8.6))
        ic.part(m, H, ball(1, 0, 13.4, 14) + .1)
        ic.part(blob((-8, 3.4), (-4.4, 4.4), (-1.4, 9), (0, 12.4), (-5, 8)), PATINA, .64, line=False, within=m)
        ic.part(blob((5, 6), (6.6, 1), (10.4, -2), (10.4, 2)), PATINA, .4, line=False, within=m)
        c = [(.6, -4.6), (-1.8, -1), (1.6, 1), (-.4, 4)]
        ic.ink(stroke(c, (3, 2.6, 2.2, .8)) & m, H[0])
        ic.ink(hair(*c[:3]) & m, '#d8f6da')
        ic.ink(pix((-7, -5), (-6, -6), (-7, -4), (-6, -5)), H[4])
    for a in (328, 150):
        ic.top(ring(16, 18, 14.4, 1.5, a, a + 46), '#cdf0d0')
    return ic


@item
def oko_sztormu():
    ic = Icon(OUT)
    C = R('#2a3350', '#4f6485', '#8399ae', '#bccbd0', '#f0f5ec')
    def arm(a0, r0, r1, w, ramp, dl):
        p = [(16 + (r0 + (r1 - r0) * t) * math.cos(math.radians(a0 + 200 * t)), 16 + (r0 + (r1 - r0) * t) * .86 * math.sin(math.radians(a0 + 200 * t))) for t in np.linspace(0, 1, 14)]
        ic.part(stroke(p, (w * .8, w, w * .8, .8)), ramp, ball(16, 16, 15, 13) * .9 + .1 + dl)
    ic.part(ell(16, 16, 10, 9), C, .3)
    for i in range(3):
        arm(i * 120 + 20, 6.4, 14, 6.4, C, .06)
    ic.part(ell(16, 16, 6.8, 6.2), C, .1)
    ic.part(ell(16, 16, 5.4, 4.9), LINEN, ball(16, 16, 6) + .14, line=False)
    ic.part(ell(16.2, 16.1, 2.8), WATER, .5, line=False)
    ic.ink(ell(16.2, 16.1, 1.2), '#16203a')
    ic.ink(pix((14, 13), (14, 14)), '#ffffff')
    b = poly((25, 14.6), (19.6, 22), (22.6, 22.4), (18.4, 31), (28, 20.6), (24.6, 20), (28.6, 14.6))
    ic.part(b, R('#3a3560', '#9fc8c0', '#d8f2d2', '#f6ffe4', '#ffffff'), lin((20, 15), (24, 30), .8, .5))
    return ic


@item
def skorupa_pustelnika():
    ic = Icon(OUT)
    H = R('#331f33', '#6f4458', '#a87872', '#d9b495', '#f7e6c4')
    CR = R('#451c26', '#8a4030', '#c4703f', '#e8a468', '#fbd5a0')
    for p, w in (([(17, 24), (22, 27.4), (26.4, 25.6)], 4.4), ([(13, 26), (15.4, 30), (20, 30.4)], 3.4)):
        ic.part(stroke(p, (w, w, w * .6), True), CR, tube(p, w, True) + .04)
    cl = blob((22.4, 21.4), (25, 17), (29, 14.4), (28, 18.4), (31, 17.4), (30.6, 22.4), (26.4, 25.4))
    ic.part(cl, CR, ball(26.6, 20.4, 6) + .08)
    ic.ink(hair((28, 19), (26, 21)), CR[0])
    with at(12.4, 14.8, -34, .95):
        for i, (y, w, h) in enumerate(((8, 12, 6.4), (1.4, 9.6, 5.4), (-4.4, 7, 4.8), (-9.4, 4.6, 4.2), (-13.6, 2.4, 3.2))):
            ic.part(ell(0, y, w, h), H, ball(0, y - .6, w * 1.04, h * 1.2) + .06)
            if i < 4:
                ic.ink(ring(0, y - .8, w * .74, 1, 25, 155, ry=h * .7), H[1])
    for x, y, r in ((7.6, 20, 2.0), (11.2, 24, 1.6), (16.4, 12.8, 1.6)):
        ic.part(ell(x, y, r), STONE, ball(x, y, r) + .24)
        ic.ink(pix((x - .5, y - .5)), STONE[0])
    return ic


@item
def pletwy_manty():
    ic = Icon(OUT)
    M = R('#141f2e', '#2a4a64', '#437c92', '#82b8b8', '#d2ecdc')
    with at(17.4, 13.6, 36, 1.08):
        t = [(0, 7), (.6, 12), (-1, 15.6), (.6, 19.6)]
        ic.part(stroke(t, (3, 2, 1.4, .8), True), M, .5)
        m = blob((-2.6, -8.6), (-3.2, -11.6), (-1.6, -9.4), (0, -9), (1.6, -9.4), (3.2, -11.6), (2.6, -8.6), (7, -5), (14.4, -.6), (13, 2.4), (7, 2.8), (3, 7.4), (0, 9),
                 (-3, 7.4), (-7, 2.8), (-13, 2.4), (-14.4, -.6), (-7, -5))
        ic.part(m, M, lin((-9, -8), (8, 6), .78, .34))
        ic.part(blob((-6.4, -3.6), (-3.4, -5), (-2.4, -1.4), (-5, 0)), LINEN, .9, line=False, within=m)
        ic.part(blob((6.4, -3.6), (3.4, -5), (2.4, -1.4), (5, 0)), LINEN, .7, line=False, within=m)
        for s in (-1, 1):
            ic.ink(hair((s * 12, .6), (s * 8, 1.4)), M[1])
        ic.part(poly((-7.4, 1), (7.4, 1), (6, 4.2), (-6, 4.2)) & m, LEATHER, lin((-6, 0), (6, 0), .8, .4))
        ic.part(rect(-1.8, .4, 1.8, 4.8), BRASS, .74, rim=(.14, .14))
    return ic


@item
def bursztynowe_oko():
    ic = Icon(OUT)
    with at(16, 16.6, 14):
        for a in (-150, -30, 90):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p = [(14 * c, 14 * s), (10.4 * c, 10.4 * s)]
            ic.part(stroke(p, (2, 4.6)), IRON, .7)
        ic.part(ell(0, 0, 12.4, 11), IRON, ball(0, 0, 13, 12) + .12)
        g = ell(0, 0, 10.2, 8.8)
        ic.part(g, AMBER, .5, line=IRON[0])
        ic.part(ell(2, 2.2, 8, 6.6) & g, AMBER, .74, line=False)
        ic.part(ell(3, 3.4, 5.4, 4) & g, AMBER, .92, line=False)
        ic.part(g & ~ell(1, 1.2, 10, 8.6), AMBER, .3, line=False)
        ic.ink(blob((0, -7.4), (2, -2), (2, 2), (0, 7.4), (-2, 2), (-2, -2)), '#3a1412')
        ic.ink(stroke([(-6.6, -2.6), (-3.8, -5.4)], 2.2), AMBER[4])
        ic.ink(pix((-6, 1), (5, -5), (6, -4)), AMBER[4])
    ic.top(pix((28, 4), (28, 3), (28, 5), (27, 4), (29, 4), (3, 26), (4, 27)), AMBER[4])
    return ic


@item
def perla_przyplywu():
    ic = Icon(OUT)
    c = (17.4, 12.4)
    P = R('#4a4a6e', '#9a94ae', '#d5cdd2', '#f3ece4', '#ffffff')
    w = [(29.4, 19), (30, 26), (20, 29.6), (9, 28), (3.4, 20), (5.4, 11), (11.4, 8.4), (13, 12.6)]
    ic.part(stroke(w, (1, 4.6, 8, 9, 8, 6, 3.6, 1.6), True), WATER, tube(w, 8, True) + .02)
    ic.part(ell(*c, 8.8), P, ball(*c, 9.6) + .06)
    ic.part(ell(c[0] + 2.4, c[1] + 3.2, 4.4, 3.4) & ell(*c, 8.8), R('#4a4a6e', '#9a94ae', '#c6e2d6', '#dff4e2', '#ffffff'), .5, line=False)
    ic.ink(ell(c[0] - 3.4, c[1] - 3.6, 2.1, 1.6), '#ffffff')
    f = [(28.4, 21), (27, 26), (19.6, 27.6), (10.4, 26), (6, 20), (7, 13.6)]
    ic.ink(stroke(f, 1.4, True), WATER[4])
    for x, y in ((6, 6.4), (10.4, 4), (29.4, 14.4)):
        _drop(ic, x, y, 1.3)
    return ic


@item
def kotwica_kapitana():
    ic = Icon(OUT)
    r = [(24.6, 6), (30, 10), (26, 15), (30, 20), (27, 27)]
    ic.part(stroke(r, 2.4, True), ROPE, tube(r, 2.4, True) + .1)
    with at(15, 16.6, 30):
        ic.part(ring(0, -13, 3.2, 2.4), BRASS, ball(0, -13, 4.4) + .1)
        ic.part(rect(-1.9, -11, 1.9, 11), STEEL, tube([(0, -10), (0, 10)], 4.4) - .08)
        ic.part(rect(-7.4, -8.4, 7.4, -5), BRASS, lin((-7, -8), (7, -5), .88, .4))
        for s in (-1, 1):
            ic.part(ell(s * 7.6, -6.7, 2.2), BRASS, .74 if s < 0 else .44)
        a = [(-11.4, 1.4), (-8.4, 8), (0, 11.4), (8.4, 8), (11.4, 1.4)]
        ic.part(stroke(a, (2, 4.4, 5.6, 4.4, 2), True), STEEL, lin((-10, 2), (10, 12), .82, .32))
        ic.part(poly((-13, -3), (-6.6, 3), (-13.6, 5)), STEEL, .8)
        ic.part(poly((13, -3), (6.6, 3), (13.6, 5)), STEEL, .36)
        ic.part(ell(0, 10.4, 2.6), BRASS, ball(0, 10.4, 2.8) + .1)
    return ic


@item
def czarna_bandera():
    ic = Icon(OUT)
    F = R('#15121f', '#353147', '#575270', '#837d9c', '#bdb6cc')
    a, b = (4.4, 31), (9.4, 1.6)
    ic.part(stroke([a, b], 2.8), WOOD, tube([a, b], 2.8) + .06)
    ic.part(ell(9.6, 2.4, 2.2), BRASS, ball(9.6, 2.4, 2.4) + .1)
    m = blob((9.4, 4), (16, 6), (23, 3), (31, 4.6), (29.4, 9.6), (31, 13), (28, 16), (30, 22), (22, 21), (15, 24.4), (6.6, 21), (8, 12))
    ic.part(m, F, .4)
    X, Y = cen()
    wv = np.sin((X - Y * .22) * .62 + .4)
    ic.part(m, F, np.where(wv > .45, .64, np.where(wv < -.55, .24, .44)), line=False)
    ic.dot(stroke([(12.6, 16), (18, 14.8), (22, 12)], 1.7, True), CREAM[3])                      # a fish bone
    for x, y in ((14.4, 15.8), (17.2, 15), (20, 13.6)):
        ic.dot(stroke([(x + .4, y - 3.6), (x, y), (x - .8, y + 3.6)], 1.05), CREAM[3])
    ic.dot(blob((21, 9.4), (25, 7.4), (28.4, 10), (25.6, 13.4), (22, 14)), CREAM[3])
    ic.dot(poly((12.4, 16), (9.4, 12), (9.8, 20)), CREAM[3])
    ic.ink(rect(24, 9, 26, 11), F[0])
    ic.ink(hair((25, 13), (27, 12)), F[1])
    return ic
