"""The big bubble that hangs in the air: the ball from the end of his pipe, blown to full size. 28 units across, stands on the origin.
The film of the glass plays in faint colours, a window is mirrored twice, and a little curl is left where it came off the pipe."""
from bolko_lib import *

m = Model('bolko_banka', gradient=.2)
R = 14
C = np.array([0, R, 0.])
ROSE = Ramp(['#6b4a63', '#94657f', '#bd8a9b', '#dcb3b6', '#f3dcd6'])
SKY = Ramp(['#36586f', '#4d7c94', '#72a5b4', '#a3cdd2', '#d8f0ee'])
STRAW = Ramp(['#7c6a4c', '#a69064', '#cdb988', '#ebdcb2', '#fbf4da'])
WIN = """
.wwww.wwww.
wwwww.wwwww
wwwww.wwwww
wwwww.wwwww
...........
wwwww.wwwww
wwww..wwwww
ww....wwww.
"""
ECHO = """
......ww
....wwww
..wwwww.
wwwww...
www.....
"""


def film(kind, glint=0, art=None):
    """Clear in the middle, denser to the seams; slow swirls of colour like on a soap bubble, cut into pixels."""
    base = pane(kind, alpha=.13, rim=.62, glint=glint, edge_level=.92)

    def fn(t):
        base.fn(t)
        p = (t.pos - C) / R
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        w = 2.6 * y + .9 * np.sin(2.2 * x + 1.3 * y) + .8 * np.sin(2.6 * z - 1.1 * x + .7)
        clear = (t.border > 0) & (t.alpha > 0) & (t.alpha < .4)
        for lo, hi, r, a in ((.20, .46, ROSE, .34), (.46, .62, STRAW, .30), (-.95, -.70, SKY, .34), (-.70, -.56, ROSE, .28), (1.55, 1.80, SKY, .32), (1.80, 1.95, ROSE, .28)):
            k = clear & (w > lo) & (w < hi)
            t.set(k, ramp=r, level=.80, lock=True)
            t.alpha = np.where(k, a, t.alpha)
        t.alpha = np.where(clear & (y < -.55) & (t.alpha < .28), .24, t.alpha)            # the glass is thicker at the bottom
        if art:
            rows = art.strip('\n').split('\n')
            ox, oy = (t.w - len(rows[0])) // 2, (t.h - len(rows)) // 2
            for j, row in enumerate(rows):
                for i, ch in enumerate(row):
                    if ch != '.':
                        k = (t.u == i + ox) & (t.v == j + oy)
                        t.set(k, ramp=SEA, level=.99, lock=True)
                        t.alpha = np.where(k, .86 if art is WIN else .58, t.alpha)
        t.lock[:] = True
    q = mat.custom(SEA, fn=fn, level=.6, ao=0, contact=0, edge=0, grad=0, face=0)
    q.opaque = False
    return q


root = m.bone('root')
ball = root.bone('szklo', tuple(C), (0, 0, 0))
ball_shell(ball, C, R, lambda k, y, q: film(k, glint={(90, 0): 6, (180, 45): 5, (270, -45): 7}.get((y, q), 0), art={(45, 0): WIN, (225, 0): ECHO, (0, 45): ECHO}.get((y, q))))
# the scar from the pipe, curled over, still a little warm
WARM = Ramp(['#7a5a5c', '#b07f74', '#dba78d', '#f3cdaa', '#fdeccf'])
tail = ball.bone('ogonek', (0, 2 * R, 0), (0, 0, 8))
gl = mat.glass(SEA, alpha=.72, rim=.95)
tail.cube((-2.6, 2 * R - .4, -2.6), (5.2, .9, 5.2), mat.glass(SEA, alpha=.5, rim=.8))
tail.cube((-1.5, 2 * R + .3, -1.5), (3, 1.6, 3), gl)
tail.limb((0, 2 * R + 1.4, 0), (.9, 2 * R + 3.6, 0), 1.6, gl, grow=.2)
tail.limb((.9, 2 * R + 3.4, 0), (2.8, 2 * R + 4.2, 0), 1.3, mat.plain(WARM, level=.72, ao=0, contact=0), grow=.2)
tail.limb((2.7, 2 * R + 4.2, 0), (3.2, 2 * R + 3.0, 0), 1.0, mat.plain(WARM, level=.86, ao=0, contact=0), grow=.2)
m.glassy('szklo')
m.socket('mid', 'szklo', tuple(C))
m.socket('rim', 'szklo', (R, R, 0))

c = m.clip('idle', 4, loop=True)
c.scale('szklo', [(0, (1.025, .975, 1.025)), (1, (.985, 1.03, .985)), (2, (1.02, .98, 1.0)), (3, (.98, 1.025, 1.01))])
c.sway('szklo', 'z', 4, 4).sway('szklo', 'x', 3, 4, phase=.3)
c.sway('ogonek', 'z', 9, 2)
c = m.clip('death', .3, loop=False)
c.scale('szklo', [(0, 1, 'linear'), (.05, (.92, .92, .92), 'out_quad'), (.12, 1.18, 'in_quad'), (.16, .02, 'linear'), (.3, .02)])
m.save()
