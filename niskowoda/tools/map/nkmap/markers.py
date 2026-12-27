"""markers.json (exact schema of niskowoda.match.ArenaLoader) and layout_extra.json (everything else worth knowing).
Written once for the west, the east is the mirror: continuous points (x, y, z) -> (-x, y, z), yaw -> -yaw."""
import json, math, os
import numpy as np
from .layout import *
from .world import X0, Y0, Z0, SX, SY, SZ


class Ground:
    """Heights of walkable floors, from collision boxes, for snapping markers."""

    def __init__(self, w):
        self.w = w
        self.top = np.array([max([b[4] for b in w.pal.info(i)[0]], default=0) / 16 for i in range(len(w.pal.names))])

    def feet(self, x, z, near, up=1.6, down=6):
        """Highest floor in near-down .. near+up with 2.4 free blocks above."""
        ix, iz = int(math.floor(x)) - X0, int(math.floor(z)) - Z0
        t = self.top[self.w.a[:, iz, ix]]
        for y in range(int(near + up) - Y0, int(near - down) - Y0 - 1, -1):
            if 0 <= y < SY - 3 and t[y] > 0 and t[y + 1] == 0 and t[y + 2] == 0:
                f = y + Y0 + t[y]
                if f <= near + up + 1e-6:
                    return f
        raise SystemExit(f'marker at {x:.1f},{z:.1f}: no floor near y {near}')


def r3(p):
    return [round(float(v), 3) for v in p]


def mx(p):
    return [-p[0] + 0.0, p[1], p[2]]


def ballistic(a, b, apex):
    """Launch velocity (blocks/tick) for a player: vy' = (vy - 0.08) * 0.98, horizontal speed * 0.91 every tick.
    Rises `apex` above a, lands on b."""
    lo, hi = 0.3, 4.0
    for _ in range(60):
        v = (lo + hi) / 2
        y, vy = 0.0, v
        while vy > 0:
            y += vy
            vy = (vy - .08) * .98
        lo, hi = (v, hi) if y < apex else (lo, v)
    y, vy, t = 0.0, v, 0
    while not (vy < 0 and y + vy <= b[1] - a[1]):
        y += vy
        vy = (vy - .08) * .98
        t += 1
    t += 1
    s = sum(.91 ** k for k in range(t))
    return [(b[0] - a[0]) / s, v, (b[2] - a[2]) / s], t


def track(g, pts, feet0, step=5.0):
    """2D way points -> evenly spaced 3D points on the floor."""
    p = np.array(pts, float)
    out, y = [], feet0
    d = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(d)])
    n = int(math.ceil(s[-1] / step))
    fine = np.linspace(0, s[-1], n * 10 + 1)
    for i, q in enumerate(fine):
        x, z = np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])
        y = g.feet(min(x, -0.01), z, y, 1.1, 1.6)
        if i % 10 == 0:
            out.append(r3((x, y, z)))
    return out


def compute(w):
    g = Ground(w)
    M, E = {}, {}
    both = lambda pts: {'a': [r3(p) for p in pts], 'b': [r3(mx(p)) for p in pts]}
    M['spawns'] = both([(-133.5, SPAWN, z) for z in (-5.5, -1.5, 2.5, 6.5)])
    M['fountain'] = {'a': [-132.5, SPAWN, 0.5], 'b': [132.5, SPAWN, 0.5], 'radius': 10}

    st = []
    for x, y, z, t, lane in ((SMALL_X, FALO, F_AXIS, 'LAMP_SMALL', 0), (BIG_X, FALO, F_AXIS, 'LAMP_BIG', 0), (GATE_X + .5, FALO, F_AXIS, 'GATE', 0),
                             (SMALL_X, KANAL, K_AXIS, 'CRANE_SMALL', 1), (BIG_X, KANAL, K_AXIS, 'CRANE_BIG', 1), (GATE_X + .5, KANAL, K_AXIS, 'GATE', 1),
                             (*BELL, 'BELL', -1)):
        st.append(dict(type=t, team='a', lane=lane, pos=r3((x, y, z)), yaw=-90))
        st.append(dict(type=t, team='b', lane=lane, pos=r3((-x, y, z)), yaw=90))
    M['structures'] = st

    lanes = []
    for pts in (TRACK_F, TRACK_K):
        a = track(g, pts, BAZA)
        lanes.append(a + [r3(mx(p)) for p in a[-2::-1]])
    M['lanes'] = lanes
    M['camps'] = [dict(type=t, pos=r3((s * p[0], p[1], p[2]))) for t, p in CAMPS for s in (1, -1)]
    M['shops'] = []
    for p in ((-124.5, BAZA, -14.5), (-124.5, BAZA, 15.5), (-88.5, FALO, -39.5), (-89.5, KANAL, 63.5)):
        M['shops'] += [dict(team='a', pos=r3(p)), dict(team='b', pos=r3(mx(p)))]
    M['boss'] = [0, RYNEK, 0.5]
    M['altars'] = [[0, g.feet(-.5, -23.5, 70), -23.5], [0, RYNEK, 21.5]]
    path = track(g, [(0, 15), (-7, 13.5), (-10.5, 5), (-13, -1), (-19, -3.5), (-27, -3.5), (-33, -3), (-40, -3), (-45.5, -3)], RYNEK, 4)
    M['snail'] = {'a': path, 'b': [r3(mx(p)) for p in path]}

    fly = {0: [(-131.5, 68, -16.5), (-131, 80, -16.5), (-128, 91, -18), (-120, 98, -27), (-111, 100, -38), (-103, 99, -44), (-94, 95, -47), (-84, 89, -48.5), (-74, 84, -50), (-64, 80.5, -51.5), (-56, 77.8, -49.5)],
           1: [(-131.5, 68, 17.5), (-131, 80, 17.5), (-128, 91, 19), (-120, 98, 28), (-111, 100, 38), (-103, 98, 43), (-95, 93, 44), (-84, 91, 45), (-77, 81, 43), (-70, 70, 41), (-62, 63.5, 46.5), (-55, 60, 49.5)]}
    from .world import World
    M['mantas'] = {}
    for l, p in fly.items():
        c = [r3(q) for q in World.catmull(p, 4.0)]
        M['mantas'][f'a{l}'] = c
        M['mantas'][f'b{l}'] = [r3(mx(q)) for q in c]

    # shortcuts that plain walking cannot find (bots walk off ledges up to 5 blocks by themselves)
    L = []
    def link(t, a, b):
        L.append(dict(type=t, a=r3(a), b=r3(b)))
        L.append(dict(type=t, a=r3(mx(a)), b=r3(mx(b))))
    gey = []
    for a, b, apex in GEYSERS:
        link('geyser', a, b)
        v, t = ballistic(a, b, apex)
        gey.append((a, b, v, t))
    for x0, x1 in SLIDES:
        c = (x0 + x1 + 1) / 2
        link('slide', (c, RYNEK, 18.5), (c, KANAL, 32.5))
    drop = lambda a, b, near: link('drop', (a[0], g.feet(a[0], a[1], near), a[1]), (b[0], g.feet(b[0], b[1], b[2]), b[1]))
    drop((-52.5, -36.5), (-52.5, -33.5, RYNEK), FALO)         # breakwater -> market
    drop((-76.5, -36.5), (-76.5, -33.5, RYNEK), FALO)
    drop((-29.5, -31.5), (-29.5, -27.5, RYNEK), FALO)
    drop((-9.5, -36.5), (-10.5, -33.0, RYNEK), FALO)
    drop((-44.5, -52.5), (-46.5, -57.5, SHELF), FALO)         # breakwater -> shelf
    drop((-77.5, -52.5), (-77.5, -58.5, SHELF), FALO)
    drop((-7.5, -52.5), (-7.5, -55.0, SHELF), FALO)
    drop((-28.5, 30.4), (-28.5, 32.6, KANAL), 67)          # market -> canal
    drop((-64.5, 30.4), (-64.5, 32.5, KANAL), RYNEK)
    drop((-19.5, 42.5), (-19.5, 46.0, KANAL), RYNEK)
    drop((-52.0, 56.5), (-52.5, 53.5, KANAL), GALLERY_HIGH)   # galleries -> canal
    drop((-18.5, 56.5), (-18.5, 53.5, KANAL), GALLERY_HIGH)
    drop((-94.5, 56.5), (-94.5, 53.5, KANAL), GALLERY_HIGH)
    drop((-4.0, 50.5), (-1.5, 41.5, KANAL), WRECK)            # hole in the wreck
    drop((-18.5, 7.5), (-15.5, 6.5, KRYPTA), RYNEK)           # sinkhole in the cathedral
    M['links'] = L

    box = lambda a, b: [a[0], a[1], a[2], b[0], b[1], b[2]]
    A = []
    def area(i, zone, b, pair=False):
        if pair:
            A.append(dict(id=i + '_a', zone=zone, box=list(b)))
            A.append(dict(id=i + '_b', zone=zone, box=[-b[3], b[1], b[2], -b[0], b[4], b[5]]))
        else:
            A.append(dict(id=i, zone=zone, box=list(b)))
    area('krypta', 'krypta', (-84, 44, -54, 84, 62.5, 29.9))
    area('wrak', 'kanal', (-9, 73.5, 33, 9, 92, 70))
    area('katedra', 'rynek', (-24, 62.5, -28, 24, 100, 19))
    area('sadzawka', 'rynek', (-56, 62, -13, -36, 80, 7), True)
    area('baza', 'baza', (-146, 57, -62, -99, 143, 62), True)
    area('falochron', 'falochron', (-99, 73.5, -61, 99, 111, -29))
    area('polka', 'polka', (-99, 60, -64, 99, 73.5, -36))
    area('kanal', 'kanal', (-99, 56, 30, 99, 111, 73))
    area('rynek', 'rynek', (-99, 62.5, -36, 99, 111, 30))
    M['areas'] = A
    # hero select: on the empty middle of the breakwater, framed by the rose-window arch, wreck masts and the far wave behind
    M['lobby'] = {'camera': [0, FALO + 1.7, -48.3], 'look': [0, FALO, -42.5]}

    # -- extra: not read by the game yet, documented in tools/map/README.md ---------------------------------------------
    pair = lambda f: [f(1), f(-1)]
    E['kill_y'] = KILL_Y
    E['playable'] = [box((-137, 44, -62.5), (137, 143, 69))]
    E['geysers'] = [dict(pos=r3((s * a[0], a[1], a[2])), land=r3((s * b[0], b[1], b[2])), radius=1.8, velocity=r3((s * v[0], v[1], v[2])), ticks=t)
                    for a, b, v, t in gey for s in (1, -1)]
    E['slides'] = [dict(points=[r3((s * (x0 + x1 + 1) / 2, y, z)) for y, z in ((64, 18.5), (61, 25), (58, 31.5), (58, 34))], width=5) for x0, x1 in SLIDES for s in (1, -1)]
    E['gates'] = [dict(team='ab'[s < 0], lane=l, min=r3((min(s * -101, s * -99), f, zc - 4)), max=r3((max(s * -101, s * -99), f + 7, zc + 5)))
                  for l, zc, f in ((0, -45, FALO), (1, 43, KANAL)) for s in (1, -1)]
    E['snail_ponds'] = [r3((s * POOL[0], 63, POOL[1])) for s in (1, -1)]
    E['snail_start'] = {'north': [0, RYNEK, -31.0], 'south': M['altars'][1]}
    E['moray_holes'] = [dict(pos=r3(p), dir=d) for p, d in (((0, 52, -22), [0, 0, 1]), ((-22, 52, -6), [1, 0, 0]), ((22, 52, -6), [-1, 0, 0]), ((-11, 52, 15), [0, 0, -1]), ((11, 52, 15), [0, 0, -1]))]
    E['boss_tracks'] = {}
    for i, (name, pts) in enumerate((('north', [(0, 0.5), (0, -10), (0, -25), (0, -37), (0, -42)]), ('south', [(0, 0.5), (0, 18), (0, 25), (0, 37), (0, 41)]))):
        E['boss_tracks'][name] = dict(to_lane=track(g, [(-0.01, z) for _, z in pts], RYNEK, 5), then=f'lanes[{i}]')
    E['minion_offsets'] = [-1.5, 0, 1.5]
    E['tide_strip'] = dict(lane=1, width=3)
    E['jump_pads'] = []
    E['intro_spline'] = [dict(pos=p, look=l) for p, l in (([-120, 118, 70], [-60, 70, 0]), ([-86, 100, 34], [-40, 66, -10]), ([-40, 84, 24], [0, 74, -10]), ([-14, 82, -2], [0, 78, -26]), ([0, 86, -34], [30, 76, -46]), ([34, 92, -30], [0, 66, 10]))]
    E['ambience'] = [dict(name=n, min=list(b[:3]), max=list(b[3:]), fog=f) for n, b, f in (
        ('krypta', (-84, 44, -54, 84, 62.5, 29.9), [24, 60]), ('falochron', (-99, 66, -64, 99, 143, -29), [96, 260]), ('kanal', (-99, 56, 30, 99, 111, 73), [70, 220]),
        ('baza_a', (-146, 57, -62, -99, 143, 62), [70, 220]), ('baza_b', (99, 57, -62, 146, 143, 62), [70, 220]))]
    E['flood'] = dict(from_y=66, note='everything at or below this height is under water after 18:00: crypt and canal floor stay playable only if the game says so')
    E['scale_figures'] = [[-20, 76, -45], [-12, 76, -47], [-30, 58, 40], [-10, 58, 45], [-40, 64, 2], [-4, 64, 6], [-14, 48, 4], [-108, 66, 8]]
    return M, E


def write(w, folder):
    M, E = compute(w)
    dump = lambda o: json.dumps(o, indent=1, ensure_ascii=False)
    import re
    tidy = lambda s: re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m.group(1)).strip() + ']', s)
    open(os.path.join(folder, 'markers.json'), 'w').write(tidy(dump(M)) + '\n')
    open(os.path.join(folder, 'layout_extra.json'), 'w').write(tidy(dump(E)) + '\n')
    print(f'  wrote markers.json ({len(M["links"])} links, lanes {[len(l) for l in M["lanes"]]} points) and layout_extra.json')
