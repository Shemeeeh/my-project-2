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
KELP = ramp(['#121f17', '#1f3421', '#33502c', '#4f6f38', '#78934b'])
ROPE = ramp(['#3a3428', '#5d543d', '#857a58', '#aea27a', '#cfc7a0'])
HOLLOW = ramp(['#05090b', '#080e10', '#0d1719', '#142325'])
EYE_W, EYE_I, EYE_P = '#eef6da', '#a9d3bb', '#0c1615'

bronze = mat.brass(BRONZE, shine=0.7, hammered=0.35, patina=VERDI, patina_share=0.20, level=0.47)
bronze_calm = mat.brass(BRONZE, shine=0.6, hammered=0.2, level=0.52, patina=VERDI, patina_share=0.10)
verdi = mat.brass(VERDI, shine=0.3, hammered=0.5, level=0.50)
tooth = mat.bone(VERDI.tweak(dl=.02), level=0.66, cracks=0.2)
tooth_in = mat.bone(VERDI.tweak(dl=-.10), level=0.52, cracks=0)
hollow = mat.plain(HOLLOW, level=0.36, edge=0.1, face=.3)
bone = mat.bone(BONE, level=0.64, cracks=0.45)
wet = mat.rubber(BLACK, level=0.40, gloss=0.8, edge=1.3)
flesh = mat.rubber(HEART, level=0.52, gloss=0.8)
iron = mat.iron(BLACK.mix('#4a4038', .25), level=0.5, hammered=.5)
rope = mat.rope(ROPE, level=0.46)
weed = mat.kelp(KELP, ragged=3, level=0.52)
timber = mat.driftwood(BONE.mix('#3d4a40', .42), level=0.44)


def stave(b, o, phi, R, y0, y1, w, thick, tilt, mt, **kw):
    """One bell stave. R = outer radius at the lower edge y0; tilt leans the top inwards (degrees). phi 0 = back (+z), 90 = +x."""
    h = (y1 - y0) / math.cos(math.radians(tilt))
    c = np.array([0, (y0 + y1) / 2, R - math.sin(math.radians(tilt)) * h / 2 - thick / 2])
    q = math.radians(phi)
    p = np.array([math.sin(q) * c[2], c[1], math.cos(q) * c[2]]) + np.array(o)
    return b.box(p, (w, h, thick), mt, rot=(-tilt, phi, 0), **kw)


def bell_body(b, o, k=1.0, bite=(200,), sides=8, crown=True):
    """The bell standing upright on its mouth, mouth centre at `o`. k = 1 gives 20 wide, 21.3 high. Returns {tier: [staves]}."""
    T = 2 * math.tan(math.pi / sides)
    out = {'lip': [], 'bow': [], 'waist': []}
    H = {'north': hollow}
    for i in range(sides):
        phi = 360 / sides * i
        j = .06 * (i % 2)
        if i == 5:                                            # the bite: a piece of the lip is gone, she broke it on the crypt floor
            w = 10 * T * k
            q = math.radians(phi)
            a = stave(b, o, phi, 10 * k, 0, 2.3 * k, w * .34, 2 * k, 10, bronze_calm, faces=H)
            dx = np.array([math.cos(q), 0, -math.sin(q)]) * w * .33
            a.frm = tuple(np.array(a.frm) + dx)
            a.pivot = tuple(np.array(a.pivot) + dx)
            out['lip'].append(a)
        else:
            out['lip'].append(stave(b, o, phi, 10 * k, 0, (2.3 - j) * k, 10 * T * k, 2 * k, 10, bronze_calm, faces=H))
        out['bow'].append(stave(b, o, phi, 9.0 * k, (2.0 + j) * k, 6.4 * k, 8.75 * T * k, 1.6 * k, 13, bronze, faces=H))
        out['waist'].append(stave(b, o, phi, 7.9 * k, (6.0 + j) * k, 13.6 * k, 7.5 * T * k, 1.6 * k, 8, bronze, faces=H))
    b.cylinder((o[0], o[1] + 14.3 * k, o[2]), 6.9 * k, 2.0 * k, bronze_calm, faces={'down': hollow})
    b.cylinder((o[0], o[1] + 16.0 * k, o[2]), 5.0 * k, 1.8 * k, bronze)
    if crown:
        for s in (-1, 1):                                      # canons, the loops it once hung from
            b.cube((o[0] + s * 2.6 * k - .75 * k, o[1] + 16.6 * k, o[2] - 1 * k), (1.5 * k, 3.2 * k, 2 * k), bronze_calm, rot=(0, 0, -6 * s))
    return out


def fang(b, o, phi, R, y, L, w, lean, mt, k=1.0, tip=True, twist=0):
    """A tooth rooted at radius R, height y, pointing down and `lean` degrees towards the axis."""
    q, a = math.radians(phi), math.radians(lean)
    rad = np.array([math.sin(q), 0, math.cos(q)])
    root = np.array(o) + rad * R * k + np.array([0, y * k, 0])
    d = -rad * math.sin(a) + np.array([0, -math.cos(a), 0])
    L, w = L * k, w * k
    rot = tuple(euler(rot3((0, phi, 0)) @ rot3((lean, 0, 0)) @ rot3((0, twist, 0))))
    if not tip:
        return [b.box(root + d * L * .5, (w, L, w * .8), mt, rot=rot)]
    return [b.box(root + d * L * .27, (w, L * .62, w * .85), mt, rot=rot), b.box(root + d * L * .74, (w * .5, L * .56, w * .5), mt, rot=rot)]


def heart(b, o, k=1.0):
    """The clapper: a heart that is also a tongue. o = the top of the notch, it hangs 7k down. 7k wide."""
    x, y, z = o
    c = []
    c.append(b.cube((x - 3.4 * k, y - 3.4 * k, z - 1.7 * k), (3.6 * k, 3.6 * k, 3.4 * k), flesh, rot=(0, 0, 16)))
    c.append(b.cube((x - .3 * k, y - 3.7 * k, z - 1.6 * k), (3.6 * k, 3.4 * k, 3.2 * k), flesh, rot=(0, 0, -20)))
    c.append(b.cube((x - 2.2 * k, y - 5.4 * k, z - 1.5 * k), (4.4 * k, 3.4 * k, 3.0 * k), flesh))
    c.append(b.cube((x - 1.1 * k, y - 7.2 * k, z - 1.1 * k), (2.2 * k, 2.4 * k, 2.2 * k), flesh, rot=(0, 0, 8)))
    return c
