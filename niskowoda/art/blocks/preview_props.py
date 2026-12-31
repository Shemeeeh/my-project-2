"""Contact sheets of the props, drawn from the written JSON exactly as the game bakes it: back faces culled, Minecraft's own
face shading (nearest axis: up 1, down .5, north/south .8, east/west .6), light_emission, cutout and translucent layers.

    python3 art/blocks/preview_props.py                    every area: art/preview/props_<area>_1.png ...
    python3 art/blocks/preview_props.py harbour            one area
    python3 art/blocks/preview_props.py --big bollard ...  four large views + texture: art/preview/_props_big.png
    python3 art/blocks/preview_props.py --scene            a few props standing together: art/preview/props_scene.png
"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nk.fast import Target                                          # noqa: E402
from nk.geom import FACES, about, face_rect                          # noqa: E402
from nk.preview import Camera, Sheet, fit, recentre                  # noqa: E402

A = os.path.join(ROOT, 'src/main/resources/assets/niskowoda')
OUT = os.path.join(ROOT, 'art/preview')
SKY = np.array([188, 176, 160], float)
FLOOR = np.array([142, 134, 124], float)
SUN = np.array([1.03, .985, .92])                                    # a hint of the golden hour
AXES = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
BRIGHT = np.array([.6, .6, 1.0, .5, .8, .8])


def props():
    return json.load(open(os.path.join(ROOT, 'src/main/resources/data/niskowoda/props.json')))['blocks']


class Block:
    """Quads of one block model in block units (0..16), optionally turned like a blockstate and moved."""
    cache = {}

    def __init__(self, name):
        self.name = name
        j = json.load(open(os.path.join(A, 'models/block/prop', name + '.json')))
        self.elements = j['elements']
        self.tex = np.array(Image.open(os.path.join(A, 'textures/block/prop', name + '.png')).convert('RGBA'))
        th, tw = self.tex.shape[:2]
        V, UV, N, E, K, S = [], [], [], [], [], []
        for i, e in enumerate(j['elements']):
            M = np.eye(4)
            if 'rotation' in e:
                r = e['rotation']
                a = [0, 0, 0]
                if 'axis' in r:
                    a['xyz'.index(r['axis'])] = r['angle']
                else:
                    a = [r.get(k, 0) for k in 'xyz']
                M = about(r['origin'], a)
            for f, q in e['faces'].items():
                O, U, W, n = face_rect(f, e['from'], e['to'])
                P = np.array([O, O + U, O + U + W, O + W])
                V.append(P @ M[:3, :3].T + M[:3, 3])
                u0, v0, u1, v1 = q['uv']
                UV.append(np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]) * [tw / 16, th / 16])
                N.append(M[:3, :3] @ n), E.append(e.get('light_emission', 0)), K.append(i)
                S.append({'up': 1.0, 'down': .5, 'north': .8, 'south': .8, 'east': .6, 'west': .6}.get(e.get('shade_direction_override'), 0))
        self.V, self.UV, self.N, self.E, self.K = np.array(V), np.array(UV), np.array(N), np.array(E), np.array(K)
        self.S = np.array(S, float)
        a = self.tex[..., 3]
        self.trans = np.array([self._soft(uv) for uv in self.UV]) if ((a > 0) & (a < 250)).any() else np.zeros(len(V), bool)

    def _soft(self, uv):
        a, b = np.floor(uv.min(0) + 1e-3).astype(int), np.ceil(uv.max(0) - 1e-3).astype(int)
        t = self.tex[a[1]:b[1], a[0]:b[0], 3]
        return bool(((t > 0) & (t < 250)).any())

    @classmethod
    def get(cls, name):
        if name not in cls.cache:
            cls.cache[name] = cls(name)
        return cls.cache[name]

    def placed(self, pos=(0, 0, 0), y=0):
        M = about((8, 8, 8), (0, -y, 0))
        return self.V @ M[:3, :3].T + M[:3, 3] + np.asarray(pos, float) * 16, self.N @ M[:3, :3].T


def light(N, E, S, dim=1.0):
    s = np.where(S > 0, S, BRIGHT[(N @ AXES.T).argmax(1)])
    e = E / 15.0
    return s * (dim + (1 - dim) * e)


def paint(cam, tgt, items, dim=1.0):
    """items = [(Block, V, N)]"""
    late = []
    for b, V, N in items:
        P = cam.project(V.reshape(-1, 3)).reshape(-1, 4, 3)
        s = light(N, b.E, b.S, dim)
        k = ~b.trans
        tgt.draw(P[k], b.UV[k], s[k], b.tex, cull=np.ones(k.sum()))
        if b.trans.any():
            late.append((b, P[b.trans], b.UV[b.trans], s[b.trans]))
    for b, P, UV, s in late:
        o = np.argsort(-P[..., 2].mean(1))
        tgt.draw(P[o], UV[o], s[o], b.tex, cull=np.ones(len(o)), mode=1)


def floor(cam, tgt, wall=False, half=72, dim=1.0, hang=False, foot=None):
    """Paving: 16 unit blocks with thin joints. A wall block line at z = 16 for wall pieces."""
    step = 4.0
    g = np.arange(-half + 8 - 8, half + 8, step)
    X, Z = [a.ravel() for a in np.meshgrid(g, g)]
    y = -.02
    V = np.stack([np.stack([X, 0 * X + y, Z], -1), np.stack([X + step, 0 * X + y, Z], -1), np.stack([X + step, 0 * X + y, Z + step], -1),
                  np.stack([X, 0 * X + y, Z + step], -1)], 1)
    chk = (np.floor(X / 16) + np.floor(Z / 16)) % 2
    c = FLOOR + chk[:, None] * 7
    r = np.hypot(X + step / 2 - 8, Z + step / 2 - 8)
    if foot is not None:                                             # soft contact shade under the visual footprint
        dx = np.maximum(np.maximum(foot[0] - X - 2, X + 2 - foot[2]), 0)
        dz = np.maximum(np.maximum(foot[1] - Z - 2, Z + 2 - foot[3]), 0)
        c = c * (1 - .24 * np.clip(1 - np.hypot(dx, dz) / 5, 0, 1))[:, None]
    f = np.clip((r - half * .5) / (half * .4), 0, 1)[:, None]
    c = (c * (1 - f) + SKY * f)
    if hang:
        V, c = V[:0], c[:0]
    if wall:
        a, b = np.meshgrid(np.arange(-16, 32, 8.), np.arange(-16, 32, 8.))
        a, b = a.ravel(), b.ravel()
        W = np.stack([np.stack([a + 8, b + 8, 0 * a + 16.02], -1), np.stack([a, b + 8, 0 * a + 16.02], -1), np.stack([a, b, 0 * a + 16.02], -1),
                      np.stack([a + 8, b, 0 * a + 16.02], -1)], 1)
        k = (np.floor(a / 16) + np.floor(b / 16)) % 2
        V, c = (W, (np.array([172, 160, 144.]) * .88 + k[:, None] * 6))
    if len(V):
        flat = np.concatenate([c * dim, np.full((len(c), 1), 255.)], 1)
        tgt.draw(cam.project(V.reshape(-1, 3)).reshape(-1, 4, 3), np.zeros((len(V), 4, 2)), 1.0, np.zeros((1, 1, 4), np.uint8), mode=2, flat=flat)


def shot(items, w, h, yaw, pitch, place='floor', fov=28, dim=1.0, ss=3, margin=.86, frame=None, min_box=True):
    P = np.concatenate([V.reshape(-1, 3) for _, V, _ in items]) if frame is None else frame
    if min_box:                                                      # tiny things stay tiny, a third of a block at least fills the frame
        c = (P.min(0) + P.max(0)) / 2
        P = np.concatenate([P, c + np.array([[-6, -3, 0], [6, 3, 0], [0, 0, 6], [0, 0, -6]])])
    c, d, sh = fit(P, yaw, pitch, fov, w, h, margin)
    t = Target(w * ss, h * ss, tuple(SKY * (.35 + .65 * dim)) + (255,))
    cam = Camera(c, d, yaw, pitch, fov, w * ss, h * ss, (sh[0] * ss, sh[1] * ss))
    Q = P[P[:, 1] < P[:, 1].min() + 4]
    foot = (Q[:, 0].min(), Q[:, 2].min(), Q[:, 0].max(), Q[:, 2].max())
    floor(cam, t, place in ('wall', 'against'), dim=dim, hang=place in ('hanging', 'line'), foot=foot)
    paint(cam, t, items, dim)
    im = t.image(ss)[..., :3].astype(float) * SUN
    return Image.fromarray(im.clip(0, 255).astype(np.uint8))


def names(e):
    n = e.get('variants', 1)
    return [e['id']] if n == 1 else ['%s_%d' % (e['id'], i + 1) for i in range(n)]


def sheets(area, blocks):
    todo = [(n, e) for e in blocks if e['area'] == area for n in names(e)]
    per, cols, w, h = 12, 3, 330, 380
    out = []
    for s in range(0, len(todo), per):
        part = todo[s:s + per]
        rows = math.ceil(len(part) / cols)
        S = Sheet(cols * (2 * w + 6), rows * (h + 4))
        for i, (n, e) in enumerate(part):
            b = Block.get(n)
            it = [(b, *b.placed())]
            x, y = (i % cols) * (2 * w + 6), (i // cols) * (h + 4)
            low = -8 if e['place'] in ('hanging', 'line') else 4
            S.put(shot(it, w, h, 35, 24, e['place']), x, y, '%s  (%d)' % (n, len(b.elements)), 15)
            S.put(shot(it, w, h, -38 if e['place'] in ('wall', 'against') else 215 if i % 2 else -35, low, e['place']), x + w, y)
        p = os.path.join(OUT, 'props_%s_%d.png' % (area, s // per + 1))
        S.save(p)
        out.append(p)
    n = len(out) + 1                                                  # drop sheets of an earlier, longer run
    while os.path.exists(os.path.join(OUT, 'props_%s_%d.png' % (area, n))):
        os.unlink(os.path.join(OUT, 'props_%s_%d.png' % (area, n)))
        n += 1
    return out


def big(ids, path=None, dim=1.0):
    P = {n: e for e in props() for n in names(e)}
    todo = [n for i in ids for n in (names(next(e for e in P.values() if e['id'] == i)) if i not in P else [i])]
    w, h = 470, 470
    S = Sheet(4 * w, len(todo) * h)
    for r, n in enumerate(todo):
        b, e = Block.get(n), P[n]
        it = [(b, *b.placed())]
        low = -10 if e['place'] in ('hanging', 'line') else 3
        for c, (y, p) in enumerate(((32, 22), (-40, low), (205 if e['place'] != 'wall' else 0, 20 if e['place'] != 'wall' else 2))):
            S.put(shot(it, w, h, y, p, e['place'], dim=dim), c * w, r * h, n if c == 0 else None)
        t = b.tex
        k = max(1, min(w // t.shape[1], h // t.shape[0]))
        chk = (np.indices(t.shape[:2]).sum(0) % 2 * 20 + 90)[..., None]
        a = t[..., 3:] / 255.0
        S.put(Image.fromarray((t[..., :3] * a + chk * (1 - a)).astype(np.uint8)).resize((t.shape[1] * k, t.shape[0] * k), 0), 3 * w, r * h)
    return S.save(path or os.path.join(OUT, '_props_big.png'))


def scene(path, items, yaw=30, pitch=16, w=1800, h=900, dim=1.0, fov=40):
    """items = [(name, (x, y, z) in blocks, facing)]"""
    F = dict(north=0, east=90, south=180, west=270)
    it = []
    for n, pos, f in items:
        b = Block.get(n)
        it.append((b, *b.placed(pos, F[f])))
    return shot(it, w, h, yaw, pitch, fov=fov, dim=dim, ss=2, margin=.94, min_box=False).save(path) or print('wrote', path)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--big':
        big(a[1:])
    elif a and a[0] == '--dark':
        big(a[1:], dim=.35)
    elif a and a[0] == '--scene':
        from props_scenes import SCENES
        for n, (it, kw) in SCENES.items():
            if len(a) < 2 or n in a[1:]:
                scene(os.path.join(OUT, 'props_scene_%s.png' % n), it, **kw)
    else:
        B = props()
        for ar in a or list(dict.fromkeys(e['area'] for e in B)):
            sheets(ar, B)
