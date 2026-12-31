"""Zefka's big cut-out: a paper rooster 30 units wide that she drops and that prints itself on the pavement.
Lies flat (picture up, head towards -Z and -X), pivot in the middle. Black paper below, coloured papers glued on both sides, tail and wing bent up."""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('zefka_wycinanka_duza', gradient=.1)
NIGHT = ramp(['#1b1624', '#251e30', '#30273d', '#3d334d', '#51456a'])
FUCH = ramp('#d12f85', dark=.22, light=.18)
LIME = ramp('#a6c938', dark=.24, light=.13, shift=30)
CREAM = ramp('#eddfbf', dark=.22, light=.08)
APRI = ramp('#ec9a3c', n=5, dark=.22, light=.13)
KINDS = {'F': (FUCH, 3), 'f': (FUCH, 1), 'P': (FUCH, 5), 'L': (LIME, 3), 'l': (LIME, 1), 'C': (CREAM, 4), 'c': (CREAM, 2), 'O': (APRI, 3), 'o': (APRI, 1), 'K': (NIGHT, 0)}
N = 32                                                                   # the drawing: N x N texels, x to the right, y up, middle at 0
X, Y = np.meshgrid(np.arange(N) - N / 2 + .5, N / 2 - .5 - np.arange(N))


def oval(x, y, rx, ry, turn=0):
    a = np.radians(turn); dx, dy = X - x, Y - y
    return ((dx * np.cos(a) + dy * np.sin(a)) / rx) ** 2 + ((-dx * np.sin(a) + dy * np.cos(a)) / ry) ** 2 <= 1


def stroke(pts, w0, w1, w2=None):
    """Bent stripe through three control points; thickness at the start, in the middle and at the end."""
    p = [np.array(q, float) for q in pts]; out = np.zeros((N, N), bool); w2 = w0 if w2 is None else w2
    for t in np.linspace(0, 1, 90):
        q = p[0] * (1 - t) ** 2 + p[1] * 2 * t * (1 - t) + p[2] * t * t; w = w0 * (1 - t) ** 2 + w1 * 2 * t * (1 - t) + w2 * t * t
        out |= (X - q[0]) ** 2 + (Y - q[1]) ** 2 <= (w / 2) ** 2
    return out


class Sheet:
    """Coloured snippets of one layer; later ones lie on top."""
    def __init__(self):
        self.a = np.full((N, N), '.')

    def put(self, mask, c):
        self.a[mask] = c
        return self

    def text(self, col, row, art):
        for i, r in enumerate(art.split('\n')[1:-1]):
            for j, ch in enumerate(r):
                if ch != '.':
                    self.a[row + i, col + j] = ch
        return self

    def solid(self):
        return self.a != '.'


def grow(q, corners=False):
    p = np.pad(q, 1); out = p.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (1, -1), (-1, 1), (-1, -1)) if corners else ()):
        out |= np.roll(p, (dy, dx), (0, 1))
    return out[1:-1, 1:-1]


tail, body, wing = Sheet(), Sheet(), Sheet()
# five sickles, longest on top, each with its own heart of another colour
for pts, w, c, inner in ((((3, -2), (6, 17), (14, 6)), (2.6, 3.4, 1.6), 'F', 'P'), (((3, -2), (7, 11.5), (13.6, .6)), (2.2, 3.0, 1.6), 'L', 'C'), (((3, -2), (8, 6.5), (12.4, -4.2)), (2, 2.8, 1.6), 'O', None), (((3, -3), (8, 1.5), (10.2, -7.6)), (2, 2.4, 1.4), 'C', None)):
    s = stroke(pts, *w); tail.put(grow(s) & (tail.a != '.'), '.'); tail.put(s, c)
    if inner:
        tail.put(stroke(((pts[0][0] + 3, pts[0][1] + 7.2 * (pts[1][1] / 17)), (pts[1][0] + 1, pts[1][1] * .92), (pts[2][0] - 1.4, pts[2][1] + 2)), .9, 1.1, .9) & s, inner)
# legs on a garland
body.put(stroke(((-1, -6), (-1.4, -9), (-2.6, -11.6)), 1.3, 1.3), 'O').put(stroke(((2.2, -6), (2.4, -9), (2, -11.6)), 1.3, 1.3), 'O')
body.put(stroke(((-12, -10), (0, -15.6), (12, -10)), 1.2, 1.4, 1.2), 'L')
for x, y, t in ((-9.6, -13.6, 40), (-6.2, -11, -50), (9.6, -13.6, -40), (6.6, -11, 50)):
    body.put(oval(x, y, 2.1, 1.05, t), 'L').put(oval(x, y, 1, .5, t), 'l')
for x in (-12.6, 12.6):
    body.put(oval(x, -8.6, 1.9, 1.9), 'F').put(oval(x, -8.6, .9, .9), 'C')
body.put(oval(0, -13.6, 2, 2), 'F').put(oval(0, -13.6, .9, .9), 'O')
# body, collar of long feathers, head
body.put(oval(-1.2, -2.4, 6.6, 4.7, 12), 'F').put(oval(-3.4, -3.8, 3.6, 2.6, 24), 'f')
body.put(stroke(((-4.2, -1.5), (-5.6, 3), (-7.6, 7.6)), 6.6, 4.6, 3.6), 'C')
for a, b in (((-7.6, -2.4), (-7.8, 4.6)), ((-5.2, -3.8), (-6.4, 4.4)), ((-2.6, -3.0), (-5, 4.6))):
    body.put(stroke((a, ((a[0] + b[0]) / 2 + .3, (a[1] + b[1]) / 2), b), .9, .9, .6), 'O')
body.put(oval(-8, 8.4, 2.6, 2.5), 'F')
body.text(4, 2, '''
...PP...
P..PP..P
PP.PP.PP
PPPPPPP.
.PPPPP..
''')
body.put(oval(-10.2, 5, 1.1, 1.7), 'P')
body.text(2, 6, """
..OO
OOOO
..oo
""").text(7, 6, """
CC
CK
""")
# wing: three feathers and a rosette at the shoulder
for x, y, c, i in ((3.0, -5.2, 'L', 'l'), (3.6, -3.0, 'C', 'c'), (3.2, -.7, 'L', 'l')):
    q = oval(x - .5, y, 4.4, 1.35, 8); wing.put(grow(q) & (wing.a != '.'), 'K'); wing.put(q, c).put(oval(x, y, 2.4, .5, 8), i)
wing.put(oval(-1.6, -2.6, 2.7, 2.7), 'K').put(oval(-1.6, -2.6, 2.3, 2.3), 'P').text(12, 16, """
..C..
.CPC.
CPOPC
.CPC.
..C..
""")
black = grow(tail.solid() | body.solid(), True) | grow(wing.solid())
for (x, y) in ((-4, -9.2), (5, -9.0), (.6, -9.4)):
    black &= ~oval(x, y, 1.1, 1.1)                                       # little windows between the legs

soft = dict(ao=.1, contact=0, edge=.2)
night, paper = mat.paper(NIGHT, level=.5, grain=.35, rim=0, **soft), mat.paper(CREAM, level=.75, grain=.3, rim=0, **soft)


def texels(t):
    return (N / 2 - .5 + np.round(t.lpos[..., 0] - .5) + .5).astype(int).clip(0, N - 1), (N / 2 - .5 + np.round(t.lpos[..., 2] - .5) + .5).astype(int).clip(0, N - 1)


def cut(sheet):
    def fn(t):
        c, r = texels(t); ch = sheet.a[r, c]
        for k, (rp, lv) in KINDS.items():
            t.set(ch == k, ramp=rp, level=(lv + .5) / len(rp) + (t.noise(4) - .5) * .12, lock=True)
        t.cut(ch == '.')
    return fn


def silhouette(t):
    c, r = texels(t); t.cut(~black[r, c])


root = m.bone('root')
q = root.bone('kogut', (0, 0, 0))
HINGE = 4                                                                # right of this line the paper is folded up
fold = q.bone('ogon', (HINGE, 0, 0), (0, 0, 13))
wings = q.bone('skrzydlo', (-2, .4, 2), (0, 0, 10)), q.bone('skrzydlo_dol', (-2, -.4, 2), (0, 0, -10))
H = N // 2
for y, mat_, fn in ((0, night, silhouette), (.35, paper, cut(body)), (-.35, paper, cut(body)), (.36, paper, cut(tail)), (-.36, paper, cut(tail))):
    q.plane((-H, y, -H), (H + HINGE, 0, N), mat_).paint('up', fn)
    fold.plane((HINGE, y, -H), (H - HINGE, 0, N), mat_).paint('up', fn)
for w, y in zip(wings, (.8, -.8)):
    w.plane((-5, y, -3), (13, 0, 10), paper).paint('up', cut(wing))
m.socket('trail', 'root', (0, 0, 0))

c = m.clip('idle', .8, loop=True)                                        # flutters down
c.sway('ogon', 'z', 16, .4, bias=6).sway('skrzydlo', 'z', 22, .4, phase=.55, bias=14).sway('skrzydlo_dol', 'z', 22, .4, phase=.05, bias=-14).sway('kogut', 'z', 5, .8, phase=.3)
m.save()
