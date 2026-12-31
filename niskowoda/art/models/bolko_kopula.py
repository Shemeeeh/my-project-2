"""The Aquarium: a dome of glass 7 blocks in radius. Rings of panes in lead, some stained, fish and weed drawn on the lowest ring in frosted glass.
Bones ring0 (ground) .. ring4 (top) and `galka` move on their own; code scales the whole thing, tints it and hides nothing."""
from bolko_lib import *

m = Model('bolko_kopula', gradient=.2)
R = 112
NEAR = {'ring0': 24, 'ring1': 24, 'ring2': 12, 'ring3': 12, 'ring4': 6}
UP = [0, 19, 38, 58, 76, 86]                                                                # degrees above the ground
RING = [(R * np.cos(np.radians(a)), R * np.sin(np.radians(a))) for a in UP]
FISH = """
.......www.........
.....wwoooww.......
...wwooooooow....w.
..wooowoooooow.www.
.woowwwoowoooowwow.
.wooowoooowooowoow.
..woooooowoooow.wow
...wwoooooooww...ww
.....wwwwwww.......
.......www.........
"""
SMALL = """
...www.....
.wwooow..w.
wowooooowow
.wwooow..w.
...www.....
"""
WEED = """
...w......w..
...ww....ww..
....w....w...
...ww...ww...
...w....w..w.
...ww...w..w.
....w...ww.w.
....ww...w.ww
.w...w..ww..w
.ww..w..w...w
..w.ww..w..ww
..w.w..ww..w.
.ww.ww..w..w.
.w...w..ww.ww
.ww..w...w..w
"""
SHELL = """
....www....
..wwowoww..
.wowowowow.
wowowowowow
wowowowowow
.wowowowow.
..wwowoww..
...wwwww...
"""
JELLY = """
....wwwww....
..wwooooowww.
.woowooooooow
.wooooooooow.
wooooooooooow
wwowwowwowwow
.w..w..w..w..
.w..w...w.w..
..w..w..w..w.
..w..w.w...w.
.w..w..w..w..
.w......w....
"""
root = m.bone('root')
dome = root.bone('kopula', (0, 0, 0))
stain = {'rose': (ROSE, .26), 'sky': (SKY, .26), 'straw': (STRAW, .22), 'deep': (SEA_DEEP, .30)}
TINT = {(0, 3): 'deep', (0, 11): 'deep', (0, 19): 'deep', (1, 1): 'rose', (1, 6): 'sky', (1, 9): 'straw', (1, 14): 'rose', (1, 17): 'sky', (1, 22): 'straw', (2, 2): 'sky', (2, 5): 'straw', (2, 8): 'rose', (2, 11): 'deep', (3, 1): 'rose', (3, 4): 'deep', (3, 7): 'sky', (3, 10): 'straw'}
DRAW = {(0, 0): FISH, (0, 5): WEED, (0, 8): SMALL, (0, 13): JELLY, (0, 16): SHELL, (0, 21): WEED, (0, 23): SMALL, (0, 10): FISH}
rim_cube, made = {}, {}
LEADY = mat.custom(LEAD, fn=lambda t: (t.lvl.__setitem__(slice(None), .46), t.set(t.v == 0, level=.86), t.set(t.v == t.h - 1, level=.2)), level=.5, ao=0, contact=0, edge=0, grad=0, face=.6)
for k, name in enumerate(NEAR):
    n, a, b = NEAR[name], RING[k], RING[k + 1]
    ring = dome.bone(name, (0, a[1], 0))
    for i in range(n):
        tint, art, glint = TINT.get((k, i)), DRAW.get((k, i)), [0, 0, 9, 0, 0, 16, 0][(i * 3 + k * 2) % 7]
        key = (k, tint, id(art) if art else 0, glint if not art else 0)
        if key in made:
            gore(ring, (0, 0, 0), a, b, n, i, made[key].mat if hasattr(made[key], 'mat') else made[key], like=made[key])
        else:
            rp, al = stain.get(tint, (SEA, .10 + .015 * k))
            made[key] = gore(ring, (0, 0, 0), a, b, n, i, facet(top=b[0] / a[0], alpha=al, rim=.34, seam=.26, ramp=rp, art=art, art_alpha=.62, glint=0 if art else glint))
    # lead: a hoop under every ring and a rib between the panes. Vertices of the polygon lie half a pane away
    ph = np.pi / n
    pt = lambda r, y, i, f=1.0: (np.sin(2 * ph * i + ph) * r / np.cos(ph) * f, y, -np.cos(2 * ph * i + ph) * r / np.cos(ph) * f)
    w = (3.4, 2.4, 2.6, 2.4, 2.2)[k]
    for i in range(n):
        ring.limb(pt(*a, i), pt(*b, i), 2.0 if k < 4 else 1.6, LEADY, grow=.4)
        ring.limb(pt(*a, i - 1), pt(*a, i), w, LEADY, grow=.5)
# cap: a round eye of thick glass with the same warm curl on it as on all his work
cap = dome.bone('galka', (0, RING[-1][1], 0))
r, y = RING[-1]
cap.cylinder((0, y + .5, 0), r + 1.5, 2.6, LEADY, sides=8)
cap.cylinder((0, y + 2.6, 0), r - 1, 2.4, mat.glass(SEA, alpha=.6, rim=.9), sides=8)
cap.cylinder((0, y + 5, 0), r - 4, 2.4, mat.glass(SEA, alpha=.7, rim=.9), sides=8)
curl(cap, (0, y + 6, 0), 2.6)
m.glassy('kopula')
m.socket('mid', 'kopula', (0, 0, 0))
m.socket('rim', 'kopula', (R, 0, 0))

RINGS = list(NEAR) + ['galka']
# blown up from the floor: every ring starts flat on the ground, the top one comes last and overshoots most
c = m.clip('spawn', .7)
c.scale('kopula', [(0, (.12, .5, .12), 'linear'), (.16, (1.06, .8, 1.06), 'out_quad'), (.30, (.95, 1.10, .95)), (.44, (1.02, .97, 1.02)), (.58, (.995, 1.01, .995)), (.7, 1)])
for k, b in enumerate(RINGS):
    h = RING[min(k, 5)][1]
    c.pos(b, [(0, (0, -h * .96, 0), 'linear'), (.02 + .035 * k, (0, -h * .9, 0), 'linear'), (.20 + .035 * k, (0, 3 + 1.5 * k, 0), 'out_cubic'), (.36 + .035 * k, (0, -1.5, 0)), (.7, (0, 0, 0))])
    c.rot(b, [(0, (0, 40 - 13 * k, 0), 'linear'), (.34 + .03 * k, (0, 0, 0), 'out_cubic'), (.7, (0, 0, 0))])
c.mark('stand', .26)
c = m.clip('idle', 6, loop=True)
c.scale('kopula', [(0, (1.003, .997, 1.003)), (3, (.997, 1.004, .997))])
c.sway('galka', 'z', 2, 3)
# a blow from outside or the last second: every ring rattles in its own time
c = m.clip('groan', .4, loop=True)
for k, b in enumerate(RINGS):
    c.sway(b, 'y', .5, .2, phase=.17 * k).sway(b, 'x', .22, .1, phase=.31 * k)
# caves in: the top falls first, the walls turn after it into one point
c = m.clip('death', .3)
for k, b in enumerate(RINGS):
    h = RING[min(k, 5)][1]
    late = .012 * (5 - k)
    c.pos(b, [(0, (0, 0, 0), 'linear'), (.05 + late, (0, 2, 0), 'out_quad'), (.24 + late, (0, 16 - h, 0), 'in_cubic'), (.3, (0, 16 - h, 0))])
    c.scale(b, [(0, 1, 'linear'), (.05 + late, (1.03, 1, 1.03), 'out_quad'), (.24 + late, (.06, .4, .06), 'in_cubic'), (.3, .02, 'linear')])
    c.rot(b, [(0, (0, 0, 0), 'linear'), (.24 + late, (0, 50 + 22 * k, 0), 'in_cubic'), (.3, (0, 60 + 22 * k, 0))])
m.save()
