"""Shared parts of Glusza: palette, the drowned bell, the heart. Imported by glusza.py, glusza_dzwon.py, glusza_serce.py; writes nothing."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np
from nk import *
from nk.geom import rot3, euler

# ---------------------------------------------------------------- palette: black-green verdigris, bone, wet black. One accent: the heart
BRONZE = ramp(['#0f1a1c', '#17282a', '#213836', '#2f4b45', '#446458', '#64836e', '#93a98a'])
VERDI = ramp(['#1c3a3a', '#2c5450', '#437367', '#61947f', '#8bb698', '#bcd6b4'])
BONE = ramp(['#4a4234', '#74684c', '#9c8f69', '#bfb58c', '#dbd4b0', '#f0ebd2'])
BLACK = ramp(['#0b0f13', '#131a1f', '#1d272c', '#2b383d', '#435357', '#6f8283'])
HEART = ramp(['#22121c', '#3a1d2c', '#57303f', '#784755', '#9c6a70', '#c79a94'])
KELP = ramp(['#111d18', '#1c2f24', '#2c4631', '#43603d', '#6a8353'])
ROPE = ramp(['#3a3428', '#5d543d', '#857a58', '#aea27a', '#cfc7a0'])
HOLLOW = ramp(['#05090b', '#080e10', '#0d1719', '#142325'])
EYE_W, EYE_I, EYE_P = '#eef6da', '#a9d3bb', '#0c1615'



def _drips(share, first=.25, reach=.75):
    """Calm bronze; verdigris runs down from the upper edge in uneven columns and collects in a thin line there."""
    def fn(t):
        st = 1 / len(BRONZE)
        t.add(1, t.noise(8, 12, 8, salt=1) * .35 * st)
        if not t.side:
            t.add(1, .4 * st)
            return
        t.add(1, .8 * st * t.key)
        n = max(t.h, 1)
        if t.w >= 5:
            t.add(t.u == max(1, t.w // 4), .9 * st)
            t.add(t.u == t.w - 2, -.6 * st)
        col = t.u
        ln = first * n + reach * n * t.rnd(col, salt=5) ** 1.6
        on = (t.rnd(col, salt=6) < share) & (t.v < ln) & (t.v > 0)
        t.set(on, ramp=VERDI, add=.03)
        t.add(on & (t.v + 1 >= ln), .9 * st)                                   # a drop hangs at the end
        t.add((t.v == 0) & (t.nl[2] > .5), .7 * st)
    return fn


bronze = mat.custom(BRONZE, fn=_drips(.24, .3, .6), level=0.47, edge=1.2, grad=.8)
waist = mat.custom(BRONZE.tweak(dl=-.015), fn=_drips(.45, .08, .10), level=0.42, edge=1.1, grad=.6)
bow = mat.custom(BRONZE, fn=_drips(.30, .2, .5), level=0.50, edge=1.2, grad=.8)
bronze_calm = mat.brass(BRONZE, shine=0.5, hammered=0.2, level=0.50, patina=VERDI, patina_share=0.14)
lip = mat.brass(BRONZE, shine=0.4, hammered=0.3, level=0.56, patina=VERDI, patina_share=0.16)
verdi = mat.brass(VERDI, shine=0.3, hammered=0.5, level=0.50)
tooth = mat.bone(ramp(['#1f3f3b', '#3a6a5c', '#6a9c84', '#a3c9a9', '#d3e6c4', '#eaf3d8']), level=0.66, cracks=0.0, grad=1.6)
tooth_in = mat.bone(VERDI.tweak(dl=-.08), level=0.50, cracks=0)
hollow = mat.plain(HOLLOW, level=0.36, edge=0.1, face=.3)
bone = mat.bone(BONE, level=0.64, cracks=0.45)
wet = mat.rubber(BLACK, level=0.40, gloss=0.8, edge=1.3)
flesh = mat.rubber(HEART, level=0.52, gloss=0.8)
iron = mat.iron(BLACK.mix('#4a4038', .25), level=0.5, hammered=.5)
rope = mat.rope(ROPE, level=0.46)
sally = mat.wool(BONE.mix('#4c5a48', .35), stripes=VERDI.tweak(dl=-.05), stripe_every=2, level=.52, folds=0)
weed = mat.kelp(KELP, wavy=True, level=0.52)
weed_end = mat.kelp(KELP, ragged=3, level=0.55)
timber = mat.driftwood(BONE.mix('#3d4a40', .42), level=0.44)


def stave(b, o, phi, R, y0, y1, w, thick, tilt, mt, slide=0.0, **kw):
    """One bell stave. R = outer radius at the lower edge y0; tilt leans the top inwards (degrees). phi 0 = back (+z), 90 = +x."""
    h = (y1 - y0) / math.cos(math.radians(tilt))
    c = np.array([slide, (y0 + y1) / 2, R - math.sin(math.radians(tilt)) * h / 2 - thick / 2])
    q = math.radians(phi)
    p = np.array([math.cos(q) * c[0] + math.sin(q) * c[2], c[1], -math.sin(q) * c[0] + math.cos(q) * c[2]]) + np.array(o)
    return b.box(p, (w, h, thick), mt, rot=(-tilt, phi, 0), **kw)


def bell_body(b, o, k=1.0, sides=8):
    """The bell standing upright on its mouth, mouth centre at `o`. k = 1 gives 20 wide, about 21 high. Returns {tier: [staves]}.
    Stave 4 is the front, 0 the back, 2 her right (+x)."""
    T = 2 * math.tan(math.pi / sides)
    out = {'lip': [], 'bow': [], 'waist': []}
    H = {'north': hollow}
    for i in range(sides):
        phi = 360 / sides * i
        j = .06 * (i % 2)
        if i == 3:                                            # the bite: a piece of the lip broke off on the floor of the crypt
            out['lip'].append(stave(b, o, phi, 10 * k, 0, 2.3 * k, 10 * T * .36 * k, 2.2 * k, 12, lip, slide=10 * T * .33 * k, faces=H))
        else:
            out['lip'].append(stave(b, o, phi, 10 * k, 0, (2.4 - j) * k, 9.9 * T * k, 2.2 * k, 12, lip, faces=H))
        out['bow'].append(stave(b, o, phi, 9.1 * k, (2.0 + j) * k, 6.6 * k, 8.5 * T * k, 1.7 * k, 19, bow, faces=H))
        out['waist'].append(stave(b, o, phi, 7.4 * k, (6.0 + j) * k, 14.0 * k, 6.9 * T * k, 1.6 * k, 7, waist, faces=H))
    b.cylinder((o[0], o[1] + 14.3 * k, o[2]), 6.1 * k, 1.8 * k, bronze_calm, faces={'down': hollow})
    b.cylinder((o[0], o[1] + 15.9 * k, o[2]), 4.4 * k, 1.8 * k, bronze)
    for s in (-1, 1):                                          # canons, the loops it once hung from
        b.cube((o[0] + s * 2.4 * k - .75 * k, o[1] + 16.4 * k, o[2] - 1 * k), (1.5 * k, 2.8 * k, 2 * k), bronze_calm, rot=(0, 0, -7 * s))
    return out


def fang(b, o, phi, R, y, L, w, lean, mt, k=1.0, tip=True, twist=0):
    """A tooth rooted at radius R, height y, pointing down and `lean` degrees towards the axis."""
    q, a = math.radians(phi), math.radians(lean)
    rad = np.array([math.sin(q), 0, math.cos(q)])
    base = np.array(o) + rad * R * k + np.array([0, y * k, 0])
    d = -rad * math.sin(a) + np.array([0, -math.cos(a), 0])
    L, w = L * k, w * k
    rot = tuple(euler(rot3((0, phi, 0)) @ rot3((lean, 0, 0)) @ rot3((0, twist, 0))))
    if not tip:
        return [b.box(base + d * L * .5, (w, L, w * .7), mt, rot=rot)]
    return [b.box(base + d * L * .22, (w, L * .54, w * .8), mt, rot=rot), b.box(base + d * L * .68, (w * .5, L * .72, w * .46), mt, rot=rot)]


OUTER = ((150, 4.6, 2.2, 44), (212, 3.6, 2.0, 50), (108, 4.6, 2.0, 54), (250, 5.0, 2.2, 50), (292, 3.6, 1.8, 58), (66, 3.8, 1.8, 58),
         (32, 4.8, 2.0, 60), (328, 3.8, 1.8, 62))
INNER = 8


def bell_teeth(b, inner, o, k=1.0):
    """Two rows: the outer one crooked and rooted in the lip, the inner one a ring that can turn on its own bone."""
    for phi, L, w, lean in OUTER:
        fang(b, o, phi, 8.0, 1.7, L, w, lean, tooth, k, twist=(phi * 7) % 23 - 11)
    for i in range(INNER):
        fang(inner, o, 360 / INNER * i + 22, 7.0, 4.8, 2.4 + .6 * (i % 2), 1.4, 74, tooth_in, k, tip=False)


LETTERS = {'N': '#..#/##.#/#.##/#..#/#..#', 'I': '.##./.##./.##./.##./.##.', 'E': '####/#.../###./#.../####', 'P': '###./#..#/###./#.../#...',
           'A': '.##./#..#/####/#..#/#..#', 'T': '####/.##./.##./.##./.##.', 'R': '###./#..#/###./#.#./#..#', 'Z': '####/...#/.##./#.../####'}


def bell_marks(m, b, o, parts, k=1.0):
    """Turned grooves, the crack above the bite, limpets, and the founder's words: eight staves, eight letters, NIE PATRZ (do not look)."""
    for q, ch in zip(parts['waist'], 'NIEPATRZ'):
        r = LETTERS[ch].split('/')
        if k > 1.2:                                            # the big bell has room for thicker letters
            r = [''.join(c * 2 if j in (0, 3) else c for j, c in enumerate(x)) for x in r]
            r = [r[0], r[0], r[1], r[2], r[3], r[3], r[4], r[4]] if ch not in 'EZ' else [r[0], r[0], r[1], r[2], r[2], r[3], r[4], r[4]]
        q.art('south', '\n'.join(r), {'#': (VERDI, 4)}, at=('center', 2 if k < 1.2 else 3))
    n, y = b.name, o[1]
    for lo, hi, dl in ((6.4, 7.2, -.16), (7.2, 8.1, .08)):
        m.decal(band('y', y + lo * k, y + hi * k), level=dl, bones=n, space='bone', mats=[waist, bow])
    q = lambda phi, R, h: (o[0] + math.sin(math.radians(phi)) * R * k, y + h * k, o[2] + math.cos(math.radians(phi)) * R * k)
    m.decal(line([q(126, 9.6, 1.5), q(128, 8.6, 4), q(134, 7.8, 5.6), q(131, 7.2, 7.6), q(137, 7.0, 9)], .55 * max(1, k * .8)), ramp=HOLLOW, level=-.05, bones=n, space='bone', mats=[waist, bow, lip])
    for phi, h, s, r in ((232, 4.4, 2.0, 20), (246, 3.2, 1.4, -10), (222, 2.9, 1.2, 40)):          # limpets
        R = 9.1 - (h - 2) * .33 - .3
        b.box(q(phi, R, h), (s * k, s * k, s * k), bone, rot=(0, phi + r, 18), tone=-.10)


def heart(b, o, k=1.0):
    """The clapper: a heart that is also a tongue. o = the notch between the lobes. 7.6k wide, reaches 5.8k below o."""
    x, y, z = o
    c = []
    for s, d, h in ((-1, 3.4, 6.6), (1, 3.0, 6.2)):
        a = math.radians(43)
        tipx, tipy = 0.0, -5.0 * k
        L = h * k
        cx, cy = x + s * math.sin(a) * L * .42, y + tipy + math.cos(a) * L * .42 + .2 * k
        c.append(b.box((cx, cy, z), (3.9 * k, L, d * k), flesh, rot=(0, 0, -43 * s)))
        c.append(b.box((x + s * math.sin(a) * L * .93, y + tipy + math.cos(a) * L * .93 + .2 * k, z), (2.6 * k, .9 * k, (d - .9) * k), flesh, rot=(0, 0, -43 * s)))
    c.append(b.box((x, y - 5.3 * k, z), (1.6 * k, 2.2 * k, 1.8 * k), flesh, rot=(0, 0, 9)))
    return c


EYE = """
.sWWs.
sWiiWs
WiIIiW
WiIIiW
sWiiWs
.sWWs.
"""
EYE_BIG = """
..sWWWs..
.sWWWWWs.
sWWiiiWWs
WWiIIIiWW
WWiIIIiWW
WWiIIIiWW
sWWiiiWWs
.sWWWWWs.
..sWWWs..
"""


def eyeball(b, c, k=1.0):
    """The pale eye, its front looks to -z. 6 x 6 (9 x 9 on the big bell). It is the only thing on her that glows."""
    s = 9 if k > 1.2 else 6
    e = b.cube((c[0] - s / 2, c[1] - s / 2, c[2]), (s, s, 2 * k), mat.flat('#1c2b2b'))
    e.art('north', EYE_BIG if s == 9 else EYE, {'W': (EYE_W, 'glow'), 's': ('#b9d2b6', .85), 'i': ('#8fc0aa', .85), 'I': ('#4c8577', .8), '.': 'cut'}, at=(0, 0))
    e.hide('south east west up down')
    return e
