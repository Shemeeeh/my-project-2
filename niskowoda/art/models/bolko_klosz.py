"""The glass bell Bolko puts over a friend: a cheese cover for heroes. 40 wide, 44 high to the curl, stands on the origin. Clear in the middle, all light sits on the edges."""
from bolko_lib import *

m = Model('bolko_klosz', gradient=.2)
N, C = 12, (0, 0, 0)
WALL = [(20, 0), (20, 13), (19.6, 25), (17, 32.5), (11.6, 38), (4.4, 40.6)]
WIN = """
.wwww
wwwww
wwwww
wwwww
.....
wwwww
wwwww
www..
w....
"""
WIN2 = """
wwww.
wwwww
wwwww
wwwww
.....
wwwww
.wwww
..www
....w
"""
ECHO = """
.....w
....ww
...ww.
..ww..
"""

root = m.bone('root')
bell = root.bone('klosz', (0, 0, 0))
for k, (a, b) in enumerate(zip(WALL, WALL[1:])):
    keep = {}
    for i in range(N):
        kind = {(1, 1): 'win', (1, 2): 'win2', (1, 7): 'echo', (0, 5): 'g1', (1, 10): 'g1', (2, 4): 'g2', (2, 9): 'g1', (0, 9): 'echo', (3, 1): 'g2'}.get((k, i), 'even' if i % 2 else 'odd')
        mt = facet(top=b[0] / a[0], alpha=(.17, .11, .13, .17, .24)[k], rim=(.42, .16, .30, .44, .6)[k], seam=.34 if i % 2 else .16, swirl=22,
                   art={'win': WIN, 'win2': WIN2, 'echo': ECHO}.get(kind), art_alpha=.8 if kind != 'echo' else .5, art_at={'win': (4, 2), 'win2': (1, 2)}.get(kind), glint={'g1': 4, 'g2': 7}.get(kind, 0))
        gore(bell, C, a, b, N, i, mt, seed=i + 13 * k)
# lid, collar and the curl; the thick lip it stands on
bell.cylinder((0, 40.7, 0), 4.6, .8, mat.glass(SEA, alpha=.45, rim=.85), sides=8)
bell.cylinder((0, 41.8, 0), 2.6, 1.6, mat.glass(SEA, alpha=.6, rim=.9), sides=8)
top = bell.bone('galka', (0, 42.4, 0), (0, 25, 0))
curl(top, (0, 42.4, 0), 1.25)
lip = mat.custom(SEA, fn=lambda t: (t.lvl.__setitem__(slice(None), .70 + .18 * (t.v == 0)), t.alpha.__setitem__(slice(None), .62), t.alpha.__setitem__(t.v == 0, .95)), level=.6, ao=0, contact=0, edge=0, grad=0, face=.4)
lip.opaque = False
bell.ring((0, 1, 0), 21, 2, 1.6, lip, sides=N)
m.glassy('klosz')
m.socket('mid', 'klosz', (0, 20, 0))
m.socket('rim', 'klosz', (20, 20, 0))

c = m.clip('idle', 2.4, loop=True)
c.sway('klosz', 'z', 1.2, 2.4).sway('klosz', 'x', 1.2, 2.4, phase=.25)
c.scale('klosz', [(0, (1.012, .988, 1.012)), (1.2, (.99, 1.012, .99))])
c = m.clip('spawn', .45)
c.scale('klosz', [(0, (.25, 1.5, .25), 'linear'), (.10, (.7, 1.25, .7), 'out_quad'), (.18, (1.14, .82, 1.14), 'in_quad'), (.27, (.95, 1.07, .95), 'out_quad'), (.36, (1.02, .98, 1.02)), (.45, 1)])
c.pos('klosz', [(0, (0, 26, 0), 'linear'), (.10, (0, 16, 0), 'out_quad'), (.18, (0, 0, 0), 'in_quad'), (.24, (0, 2.5, 0), 'out_quad'), (.32, (0, 0, 0), 'in_quad'), (.45, (0, 0, 0))])
c.rot('galka', [(0, (0, 0, 0), 'linear'), (.18, (0, 0, -26), 'in_quad'), (.27, (0, 0, 18)), (.36, (0, 0, -8)), (.45, (0, 0, 0))])
c.mark('land', .18)
c = m.clip('death', .3)
c.shake('klosz', (0, 0, 5), freq=22, start=0)
c.scale('klosz', [(0, 1, 'linear'), (.07, (.93, .95, .93), 'out_quad'), (.13, 1.16, 'in_quad'), (.17, .02, 'linear'), (.3, .02)])
m.save()
