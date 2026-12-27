#!/usr/bin/env python3
"""Gameplay checks of the finished arena. Run after build.py:  python3 tools/map/validate.py [--save-baseline] [--quick]
Walks the map like a player (0.8 wide, taken as 1.0; 2.4 high, taken as 2.5; steps and jumps 1 block; free falls), like a
big hero (1.4 -> 1.5 wide, 3 high) and like the crab (9 wide, 14 high). Exit code 1 when a rule is broken.
Also writes art/preview/map_reach.png: green = walkable, blue = low ceiling (< 5), red = trap, white = lane tracks."""
import argparse, json, math, os, sys, time
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, dijkstra
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nkmap import X0, Y0, Z0, SX, SY, SZ, native
from nkmap import io as arena_io
from nkmap.states import RES, ROOT
from nkmap.layout import *

DATA = os.path.join(RES, 'data', 'niskowoda', 'arena')
BASE = os.path.join(HERE, 'layout_baseline.npz')
fails, warns = [], []


def rule(ok, text, warn=False):
    print(('  ok    ' if ok else '  WARN  ' if warn else '  FAIL  ') + text)
    if not ok:
        (warns if warn else fails).append(text)
    return ok


def cell(p, w):
    """World point (feet) -> minimum corner of a w-cell wide box in half cells."""
    return [int(round((p[0] - X0) * 2 - w / 2)), int(round((p[1] - Y0) * 2)), int(round((p[2] - Z0) * 2 - w / 2))]


def world(n, w):
    n = np.atleast_2d(n)
    return np.stack([(n[:, 0] + w / 2) / 2 + X0, n[:, 1] / 2 + Y0, (n[:, 2] + w / 2) / 2 + Z0], 1)


class Walk:
    def __init__(self, grid, w, h, seeds, links=(), step=2):
        self.w = w
        self.f = native.freemask(grid, w, h)
        s = [cell(p, w) for p in seeds]
        self.nodes, edges, cost, self.death = native.flood(self.f, s, step, (KILL_Y - Y0) * 2)
        self.pos = world(self.nodes, w) if len(self.nodes) else np.zeros((0, 3))
        src, dst, c = edges[:, 0], edges[:, 1], cost
        for l in links:
            a = np.nonzero(np.linalg.norm(self.pos - np.array(l['a']), axis=1) < 1.6)[0]
            b, d = self.near(l['b'])
            if len(a) and d < 2.5:
                src, dst, c = np.concatenate([src, a]), np.concatenate([dst, np.full(len(a), b)]), np.concatenate([c, np.full(len(a), 6.)])
        n = len(self.nodes)
        self.n = n
        self.g = csr_matrix((c, (src, dst)), shape=(n, n))
        self.gt = self.g.T.tocsr()

    def near(self, p, down=1.5):
        d = np.linalg.norm((self.pos - np.array(p)) * [1, 2, 1], axis=1)
        i = int(np.argmin(d))
        return i, float(d[i])

    def reach(self, i, back=False):
        m = np.zeros(self.n, bool)
        m[breadth_first_order(self.gt if back else self.g, i, return_predecessors=False)] = True
        return m


def clusters(P, r=3.0):
    """Group points for readable messages."""
    out = []
    P = [tuple(p) for p in P]
    for p in P[:6000]:
        for c in out:
            if abs(p[0] - c[0][0]) < 6 and abs(p[2] - c[0][2]) < 6 and abs(p[1] - c[0][1]) < 6:
                c[1] += 1
                break
        else:
            out.append([p, 1])
    return ', '.join(f'({c[0][0]:.0f} {c[0][1]:.1f} {c[0][2]:.0f})x{c[1]}' for c in sorted(out, key=lambda c: -c[1])[:8])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--arena', default=os.path.join(DATA, 'arena.bin.gz'))
    ap.add_argument('--save-baseline', action='store_true', help='remember the current walkable layout as the reference')
    ap.add_argument('--quick', action='store_true', help='skip sight lines and the crab')
    ap.add_argument('--out', default=os.path.join(ROOT, 'art', 'preview'))
    a = ap.parse_args()
    t0 = time.time()
    w = arena_io.read_arena(a.arena)
    M = json.load(open(os.path.join(DATA, 'markers.json')))
    E = json.load(open(os.path.join(DATA, 'layout_extra.json')))
    bits = w.pal.bits()
    grid = native.halfgrid(w.a, bits)

    # the same invisible cores the game places
    solidS = grid.copy()
    def core(p, r, h, g):
        x, y, z = cell((math.floor(p[0]) - r, p[1], math.floor(p[2]) - r), 0)
        g[y:y + 2 * h, z:z + 4 * r + 2, x:x + 4 * r + 2] = 1
    busy = 0
    for s in M['structures']:
        W, H = {'LAMP_SMALL': (2.2, 8), 'LAMP_BIG': (2.8, 11), 'CRANE_SMALL': (2.2, 7), 'CRANE_BIG': (2.8, 10), 'BELL': (4.5, 7), 'GATE': (1, 7)}[s['type']]
        dz = 9 if s['type'] == 'GATE' else W
        x, y, z = s['pos']
        lo, hi = cell((x - W / 2 + .1, y, z - dz / 2 + .1), 0), cell((x + W / 2 - .1, y + H, z + dz / 2 - .1), 0)
        busy += int(grid[lo[1]:hi[1], lo[2]:hi[2], lo[0]:hi[0]].sum())
        if s['type'] != 'GATE':
            core(s['pos'], max(0, int(W / 2 - .3)), min(H, 6), solidS)
    print('Markers')
    rule(busy == 0, f'free air for all {len(M["structures"])} building models')
    for s in M['structures']:
        if s['type'] == 'GATE':
            x, y, z = s['pos']
            c = cell((x, y, z - 5), 0)
            row = grid[c[1]:c[1] + 14, c[2] - 1:c[2] + 21, c[0]]
            frame = row[:, 0].all() and row[:, -1].all()
            rule(bool(frame), f'gate {s["team"]}{s["lane"]} is sealed left and right of its 9 blocks')

    print('Reaching')
    seeds = M['spawns']['a'] + M['spawns']['b'] + [l['b'] for l in M['links']]
    P = Walk(solidS, 2, 5, seeds, M['links'])
    ia = P.near(M['spawns']['a'][0])[0]
    ra = P.reach(ia)
    key = {'Falochron middle': [0, 76, -46], 'Kanal middle': [0, 58, 41], 'cathedral': [0, 64, 4], 'crypt': [-10, 48, 8], 'pond a': [-46, 63, -3], 'pond b': [46, 63, -3],
           'shelf middle': [0, 68, -56], 'wreck': [0, 76, 58], 'gallery low': [-34, 63, 60], 'gallery high': [-52, 67, 65], 'house lookout': [-33, 69, -24],
           'bell a': [-109, 66, 0.5], 'bell b': [109, 66, .5], 'altar N': M['altars'][0], 'altar S': M['altars'][1], 'crypt chamber': [-66, 48, 4]}
    for i, c in enumerate(M['camps']):
        key[f'camp {c["type"]} {i}'] = c['pos']
    for i, s in enumerate(M['shops']):
        key[f'shop {i} {s["team"]}'] = s['pos']
    bad = []
    for k, p in key.items():
        i, d = P.near(p)
        if d > 1.6 or not ra[i]:
            bad.append(f'{k} {p}')
    rule(not bad, f'{len(key)} key places reachable from spawn A' + (': missing ' + '; '.join(bad) if bad else ''))
    target = P.near(key['Falochron middle'])[0]
    back = P.reach(target, back=True)
    stuck = ra & ~back
    rule(not stuck.any(), f'no traps: every reachable spot leads back to the lane ({int(stuck.sum())} trapped cells)' + (' ' + clusters(P.pos[stuck]) if stuck.any() else ''))
    inside = (P.pos[:, 0] < -128.5) & (P.pos[:, 1] > 70.4) & (P.pos[:, 1] < 72) & (np.abs(P.pos[:, 2] - .5) < 9)
    fromb = P.reach(P.near(key['bell b'])[0])
    rule(not (fromb & inside).any(), 'spawn room is one-way: nobody walks in')
    dead = P.death[ra[P.death]] if len(P.death) else P.death
    rule(len(dead) == 0, f'no walkable edge drops into the deadly zone ({len(dead)} cells)' + (' ' + clusters(P.pos[dead]) if len(dead) else ''))
    q = P.pos[ra]
    out = (np.abs(q[:, 0]) > 137) | (q[:, 2] < -62.6) | (q[:, 2] > 69)
    rule(not out.any(), f'nobody walks out of the playable box ({int(out.sum())} cells)' + (' ' + clusters(q[out]) if out.any() else ''))
    N = Walk(solidS, 2, 5, M['spawns']['a'] + M['spawns']['b'])
    r2 = N.reach(N.near(M['spawns']['a'][0])[0])
    miss = [k for k, p in key.items() if N.near(p)[1] > 1.6 or not r2[N.near(p)[0]]]
    rule(not miss, 'everything is also reachable on foot, without geysers' + (': ' + ', '.join(miss) if miss else ''))

    print('Main routes, hero 1.5 wide 3 high, buildings standing')
    B = Walk(solidS, 3, 6, M['spawns']['a'] + M['spawns']['b'], M['links'])
    rb = B.reach(B.near(M['spawns']['a'][0])[0])
    bad = [k for k, p in key.items() if B.near(p)[1] > 2.2 or not rb[B.near(p)[0]]]
    rule(not bad, 'big hero reaches everything' + (': ' + ', '.join(bad) if bad else ''))
    for i, l in enumerate(M['lanes']):
        wrong, prev, steep = [], None, 0
        for p, r in zip(l[:-1], l[1:]):
            L = math.hypot(r[0] - p[0], r[2] - p[2])
            nx, nz = -(r[2] - p[2]) / L, (r[0] - p[0]) / L
            for t in np.arange(0, 1, 1 / max(2, int(L * 2))):
                q = [p[k] + (r[k] - p[k]) * t for k in range(3)]
                for o in (E['minion_offsets'] if abs(q[0]) < 98 else (0,)):
                    c = [q[0] + nx * o, q[1], q[2] + nz * o]
                    if not ((np.abs(B.pos[:, 0] - c[0]) < .6) & (np.abs(B.pos[:, 2] - c[2]) < .6) & (np.abs(B.pos[:, 1] - c[1]) < 1.6)).any():
                        wrong.append(c)
        rule(not wrong, f'lane {i} track walkable with three files' + (' ' + clusters(wrong) if wrong else ''))
        gap = max(math.hypot(r[0] - p[0], r[2] - p[2]) for p, r in zip(l[:-1], l[1:]))
        rule(gap <= 12, f'lane {i}: {len(l)} points, longest gap {gap:.1f}')
    for k in ('a',):
        s = [p for p in M['snail'][k]]
        ok = all(B.near(p)[1] < 1.6 for p in s)
        rule(ok, 'snail track walkable')

    cx, cy, cz = M['lobby']['look']
    st = grid[(int(cy) - Y0) * 2:(int(cy) - Y0) * 2 + 10, int((cz - 6 - Z0) * 2):int((cz + 5.5 - Z0) * 2), int((cx - 7 - X0) * 2):int((cx + 7 - X0) * 2)]
    fl = grid[(int(cy) - Y0) * 2 - 1, int((cz - 3 - Z0) * 2):int((cz + 5.5 - Z0) * 2), int((cx - 7 - X0) * 2):int((cx + 7 - X0) * 2)]
    rule(st.sum() == 0 and fl.all(), 'hero select stage: 14 x 8.5 flat floor, nothing on it, 5 high')
    print('Flights and geysers')
    fm = native.freemask(grid, 6, 5)
    for k, l in M['mantas'].items():
        hit = []
        for p, r in zip(l[:-1], l[1:]):
            n = max(2, int(np.linalg.norm(np.subtract(r, p)) * 2))
            for t in np.arange(n) / n:
                q = [p[j] + (r[j] - p[j]) * t for j in range(3)]
                c = cell([q[0], q[1] - .4, q[2]], 6)
                if not fm[c[1], c[2], c[0]]:
                    hit.append(q)
        rule(not hit, f'manta {k}: 3 wide path is clear' + (' ' + clusters(hit) if hit else ''))
    fh = native.freemask(grid, 3, 6)
    for g in E['geysers']:
        p, v = np.array(g['pos'], float), np.array(g['velocity'], float)
        hit = None
        for t in range(g['ticks']):
            for s in range(4):
                q = p + v * s / 4
                c = cell(q, 3)
                if q[1] > g['pos'][1] + .3 and not fh[c[1], c[2], c[0]] and t < g['ticks'] - 1 and hit is None:
                    hit = q.round(1)
            p = p + v
            v = np.array([v[0] * .91, (v[1] - .08) * .98, v[2] * .91])
        rule(hit is None and np.hypot(p[0] - g['land'][0], p[2] - g['land'][2]) < 1, f'geyser at {g["pos"][0]:.0f} lands on the breakwater' + (f', but hits {hit}' if hit is not None else ''))

    print('Ceilings and cover')
    f5 = native.freemask(grid, 2, 10)
    n = P.nodes
    low = ra & (f5[n[:, 1], n[:, 2], n[:, 0]] == 0)
    share = low.sum() / ra.sum() * 100
    rule(share < 6, f'{share:.1f} % of the walkable area has a ceiling under 5 blocks: ' + clusters(P.pos[low]), warn=True)
    # brightness where players stand (block light or sky light)
    sky, blk = native.light(w.pal.occludes()[w.a].astype(np.uint8), w.pal.light()[w.a])
    m = n[ra]
    lv = np.maximum(sky, blk)[np.minimum(m[:, 1] // 2 + 1, SY - 1), m[:, 2] // 2, m[:, 0] // 2]
    rule((lv < 7).mean() < .01, f'{(lv < 7).mean() * 100:.1f} % of the walkable area is darker than light level 7: ' + clusters(P.pos[ra][lv < 7]), warn=True)
    # things 1 block high that are neither cover nor floor
    top = {}
    H = np.full((2 * SZ, 2 * SX), -1, np.int16)
    odd = []
    lift = native.freemask(grid, 1, 3)
    raw = Walk.__new__(Walk)
    nn = P.nodes[ra]
    hmap = {}
    for x, y, z in nn:
        hmap.setdefault((int(x), int(z)), []).append(int(y))
    seen = set()
    for (x, z), ys in list(hmap.items())[::7]:
        for y in ys:
            if (x, y, z) in seen:
                continue
            # flood the plateau of equal height, at most 120 cells
            st, pl, edge = [(x, z)], {(x, z)}, []
            while st and len(pl) <= 120:
                cx, cz = st.pop()
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    k = (cx + dx, cz + dz)
                    if k in pl:
                        continue
                    yy = hmap.get(k, [])
                    if y in yy:
                        pl.add(k), st.append(k)
                    else:
                        e = [v - y for v in yy if -4 <= v - y <= 4]
                        edge.append(min(e, key=abs) if e else 99)
            for c in pl:
                seen.add((c[0], y, c[1]))
            if len(pl) <= 120 and edge and all(e in (-2,) for e in edge):
                odd.append(((x + 1) / 2 + X0, y / 2 + Y0, (z + 1) / 2 + Z0))
    rule(not odd, f'nothing exactly one block high pretends to be cover ({len(odd)})' + (' ' + clusters(odd) if odd else ''), warn=True)

    print('Walking (blocks; seconds at 5.2 blocks/s)')
    names = {'spawn': M['spawns']['a'][1], 'gate N': [-103, 76, -44], 'gate S': [-103, 58, 43], 'big lamp': [-78.5, 76, -42], 'big crane': [-78, 58, 47], 'small lamp': [-47, 76, -47], 'small crane': [-47, 58, 45],
             'Falochron mid': [0, 76, -46], 'Kanal mid': [0, 58, 41], 'cathedral': [0, 64, 4], 'pond': [-46, 63, -3], 'plaza': [-71, 64, -3], 'crypt': [-10, 48, 8], 'shelf mid': [0, 68, -56], 'wreck': [0, 76, 58]}
    ids = {k: P.near(v)[0] for k, v in names.items()}
    pairs = [('spawn', 'gate N'), ('spawn', 'gate S'), ('spawn', 'big lamp'), ('spawn', 'big crane'), ('spawn', 'small lamp'), ('spawn', 'small crane'), ('spawn', 'Falochron mid'), ('spawn', 'Kanal mid'),
             ('Falochron mid', 'Kanal mid'), ('Kanal mid', 'Falochron mid'), ('small lamp', 'small crane'), ('big lamp', 'big crane'), ('small lamp', 'pond'), ('pond', 'small lamp'), ('small crane', 'pond'), ('pond', 'cathedral'),
             ('small lamp', 'crypt'), ('crypt', 'small crane'), ('shelf mid', 'small lamp'), ('pond', 'wreck'), ('plaza', 'pond')]
    dist = {}
    for s in sorted({p[0] for p in pairs}):
        dist[s] = dijkstra(P.g, indices=ids[s])
    print('   ' + '   '.join(f'{s} -> {t}: {dist[s][ids[t]]:.0f} ({dist[s][ids[t]] / 5.2:.0f} s)' + ('\n   ' if i % 3 == 2 else '') for i, (s, t) in enumerate(pairs)))
    dl = [dist['spawn'][ids[k]] for k in ('Falochron mid', 'Kanal mid')]
    rule(abs(dl[0] - dl[1]) < 14, f'both lanes are equally far from the base ({dl[0]:.0f} / {dl[1]:.0f})', warn=True)

    if not a.quick:
        print('Sight lines (eye 1.7 above the lane floor, target chest 1.2)')
        for name, y, z0, z1, want, cap in (('Falochron', FALO, FZ0, FZ1, (34, 50), 56), ('Kanal', KANAL, KZ0, KZ1, (20, 30), 44)):
            pts = []
            for x in range(-97, 98, 2):
                for z in range(z0 + 1, z1, 3):
                    c = cell((x + .5, y, z + .5), 2)
                    if P.f[c[1], c[2], c[0]] and not P.f[c[1] - 1, c[2], c[0]]:
                        pts.append((x + .5, y, z + .5))
            pts = np.array(pts)
            A, Bq = np.meshgrid(np.arange(len(pts)), np.arange(len(pts)), indexing='ij')
            m = A != Bq
            A, Bq = A[m], Bq[m]
            to = lambda p, h: (p + [0, h, 0] - [X0, Y0, Z0]) * 2
            vis = native.los(grid, to(pts[A], 1.7), to(pts[Bq], 1.2))
            d = np.linalg.norm(pts[A] - pts[Bq], axis=1) * vis
            far = np.zeros(len(pts))
            np.maximum.at(far, A, d)
            p50, p90, mx = np.percentile(far, 50), np.percentile(far, 90), far.max()
            seen_ = np.zeros(len(pts))
            np.add.at(seen_, A, vis & (np.linalg.norm(pts[A] - pts[Bq], axis=1) < 50))
            rule(want[0] <= p50 <= want[1] and p90 <= cap, f'{name}: longest view per spot: median {p50:.0f}, 90 % under {p90:.0f}, max {mx:.0f} (wanted median {want[0]}-{want[1]}, 90 % under {cap})')
            worst = np.argsort(-far)[:400]
            print('          longest from ' + clusters(pts[worst]))
        print('The crab (9 wide, 14 high)')
        def crab(p, w_, h_, r=7):
            if (w_, h_) not in crabs:
                C = Walk(grid, w_, h_, [M['boss']])
                crabs[w_, h_] = C, (C.reach(0) if C.n else np.zeros(0, bool))
            C, rc = crabs[w_, h_]
            return C.n and (rc & (np.abs(C.pos[:, 0] - p[0]) < r) & (np.abs(C.pos[:, 1] - p[1]) < 1.2) & (np.abs(C.pos[:, 2] - p[2]) < r)).any()
        crabs = {}
        for k, p in (('arena', (0, 64, 4)), ('Falochron middle', (0, 76, -44)), ('Kanal middle', (0, 58, 40))):
            rule(bool(crab(p, 18, 28)), f'9 x 14 crab reaches {k}')
        for k, p in (('arena', (0, 64, 4)), ('Falochron middle', (0, 76, -44)), ('small lamp b', (45, 76, -44)), ('big lamp b', (77, 76, -44)), ('gate N b', (92, 76, -44)),
                     ('Kanal middle', (0, 58, 42)), ('small crane b', (45, 58, 44)), ('big crane b', (77, 58, 44)), ('gate S b', (92, 58, 44))):
            rule(bool(crab(p, 10, 14)), f'real crab (5 x 7) reaches {k}')

    print('Budget')
    occ = w.pal.occludes()[w.a]
    vis = np.array([nme != 'minecraft:air' and nme != 'minecraft:barrier' for nme in w.pal.names])[w.a]
    faces = np.zeros(w.a.shape, np.uint8)
    for ax in range(3):
        for s in (1, -1):
            nb = np.roll(occ, s, axis=ax)
            idx = [slice(None)] * 3
            idx[ax] = 0 if s == 1 else -1
            nb[tuple(idx)] = True                      # the world border is never seen
            faces += (vis & ~nb).astype(np.uint8)
    sec = faces[:112, :, :].reshape(7, 16, 15, 16, 21, 16).sum(axis=(1, 3, 5))
    used = sec[sec > 0]
    rule(used.mean() < 4000, f'{int(faces.sum())} visible block faces, {len(used)} sections, mean {used.mean():.0f}, max {used.max()} per section (budget: mean 4000)')
    print(f'          palette {len(w.pal.names)} states')

    # walkable layout: compare with the frozen one
    cur = np.zeros(grid.shape, bool)
    cur[n[ra][:, 1], n[ra][:, 2], n[ra][:, 0]] = True
    if a.save_baseline:
        np.savez_compressed(BASE, cur=np.packbits(cur))
        print(f'baseline saved ({int(cur.sum())} cells)')
    elif os.path.exists(BASE):
        old = np.unpackbits(np.load(BASE)['cur'], count=cur.size).reshape(cur.shape).astype(bool)
        lost, new = old & ~cur, cur & ~old
        pl, pn = (world(np.stack([q[2], q[0], q[1]], 1), 2) if len(q[0]) else np.zeros((0, 3)) for q in (np.nonzero(lost), np.nonzero(new)))
        r = max(len(pl), len(pn)) / max(1, old.sum()) * 100
        rule(r < 3, f'layout vs baseline: {len(pl)} walkable half-cells lost, {len(pn)} new ({r:.1f} %; over 3 % needs the level designer)' + (' lost: ' + clusters(pl) if len(pl) else '') + (' new: ' + clusters(pn) if len(pn) else ''), warn=True)

    # picture
    im = np.zeros((2 * SZ, 2 * SX, 3), np.uint8) + 18
    order = np.argsort(n[:, 1])
    for sel, col in ((ra, None), (low, (70, 110, 230)), (stuck, (255, 40, 40))):
        s = order[sel[order]]
        if col is None:
            h = (n[s, 1] / 2 + Y0 - 46) / 34
            c = np.stack([60 + 150 * h, 90 + 140 * h, 60 + 70 * h], 1).clip(0, 255).astype(np.uint8)
        else:
            c = np.array(col, np.uint8)
        for dx in (0, 1):
            for dz in (0, 1):
                im[n[s, 2] + dz, n[s, 0] + dx] = c
    im = Image.fromarray(im).resize((4 * SX, 4 * SZ), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    for l in M['lanes']:
        dr.line([((p[0] - X0) * 4, (p[2] - Z0) * 4) for p in l], fill=(255, 255, 255), width=2)
    os.makedirs(a.out, exist_ok=True)
    im.save(os.path.join(a.out, 'map_reach.png'))
    print(f'validate: {"OK" if not fails else str(len(fails)) + " FAILED"}, {len(warns)} warnings, {time.time() - t0:.1f} s')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
