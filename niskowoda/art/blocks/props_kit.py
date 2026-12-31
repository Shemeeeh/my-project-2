"""Small kit for the decorative blocks (props). The painting comes from tools/nk, this file turns a painted model into a
vanilla block model: elements with free rotations, one texture per model, blockstates and the entry in props.json.

    @prop('bollard', 'harbour', 'Poler z lina', 'Mooring bollard', sound='metal')
    def bollard(p, v):                      # p = Prop, v = variant number
        p.cylinder((8, 5, 8), 4, 10, IRON_)
        with_tilt = p.group((8, 0, 8), (0, 0, 7))      # everything added to it is turned around the pivot
        with_tilt.cube((6, 0, 6), (4, 9, 4), OAK)

Units: the block is 0..16, +Y up, the front looks to -Z (north). Hard limit of the format: -16..32 on every axis.
"""
import copy
import json
import os
import sys
import zlib
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from nk import *                                                                        # noqa: E402,F401,F403
from nk.geom import FACES, about, euler, face_rect, texels                                          # noqa: E402
from nk.mat import Material                                                             # noqa: E402
from nk.model import Bone, Cube, Model                                                  # noqa: E402

ASSETS = os.path.join(ROOT, 'src/main/resources/assets/niskowoda')
DATA = os.path.join(ROOT, 'src/main/resources/data/niskowoda')
AREAS = ('harbour', 'market', 'cathedral', 'wreck', 'sealife', 'roofs')
REG = {}


def prop(id, area, pl, en, sound='wood', shape=None, solid=True, light=0, variants=1, place='floor', hardness=1):
    """place: floor | against (floor, leans on a wall at z = 16) | wall (back at z = 16) | hanging (top at y = 16) | line (runs on between x neighbours)."""
    def deco(fn):
        assert id not in REG, id
        REG[id] = dict(id=id, area=area, pl=pl, en=en, sound=sound, shape=shape, solid=solid, light=light, variants=variants,
                       place=place, hardness=hardness, fn=fn)
        return fn
    return deco


class _Cover:
    """Wraps the kit's box queries. The kit drops a face when the middle of every texel is buried; on thin crossed boxes that
    also drops faces whose rim is still visible, so those get a second, dense look here."""

    def __init__(self, B, cubes, Ms):
        self.B, self.cubes, self.Ms = B, cubes, Ms

    def __getattr__(self, k):
        return getattr(self.B, k)

    def inside(self, P, self_id, bone, eps=0.0, other=0.7):
        w, hit = self.B.inside(P, self_id, bone, eps, other)
        if other == 0.99:
            at = 0
            for i, c in enumerate(self.cubes):
                for f in FACES:
                    if f in c.drop:
                        continue
                    o, U, V, n = face_rect(f, c.lo, c.hi)
                    a, b = np.linalg.norm(U), np.linalg.norm(V)
                    if a < 1e-6 or b < 1e-6:
                        continue
                    k = texels(a)[0] * texels(b)[0]
                    if (w[at:at + k] >= 1).all():
                        q = [np.linspace(min(.12 / x, .3), 1 - min(.12 / x, .3), int(np.ceil(x * 2)) + 1) for x in (a, b)]
                        L = o + n * .04 + q[0][None, :, None] * U + q[1][:, None, None] * V
                        L = L.reshape(-1, 3) @ self.Ms[i][:3, :3].T + self.Ms[i][:3, 3]
                        d, _ = self.B.inside(L, i, bone[at] if np.ndim(bone) else bone, 0, .99)
                        if (d < 1).mean() > .04:
                            w[at:at + k] = .985
                    at += k
        return w, hit


class PModel(Model):
    def _boxes(self, cubes, for_paint=False):
        B, Ms = super()._boxes(cubes, for_paint)
        return _Cover(B, cubes, Ms), Ms


class Group(Bone):
    """A Bone that only lends its helper shapes (soft, limb, ring, cylinder, taper ...). Cubes land in the single real bone with
    the group's transform folded into their own rotation, because block models know no hierarchy."""

    def __init__(self, base, M):
        self.model, self.base, self.M, self.name, self.tone = base.model, base, M, base.name, 0.0
        self.pivot, self.rot, self.children = (0, 0, 0), (0, 0, 0), []

    @property
    def cubes(self):
        return self.base.cubes

    def matrix(self):
        return self.M

    def group(self, pivot=(0, 0, 0), rot=(0, 0, 0), move=(0, 0, 0)):
        return Group(self.base, self.M @ about(pivot, rot, move))

    def cube(self, frm, size, mat, emit=0, **kw):
        c = Cube(self.base, frm, size, mat, **kw)
        M = self.M @ about(c.pivot, c.rot)
        w = (M @ np.append(c.center(), 1))[:3]
        r = euler(M[:3, :3])
        c.frm = tuple(float(a - s / 2) for a, s in zip(w, c.size))
        c.pivot = tuple(float(a) for a in w)
        c.rot = tuple(0.0 if abs(a) < 1e-4 else round(float(a), 3) for a in r)
        c.emit = emit
        self.base.cubes.append(c)
        return c

    # -- shapes the props need often
    def card(self, frm, art, palette, mat, face='north', emit=0, **kw):
        """Cut-out picture. frm = lowest corner, face = the side from which the art reads correctly, '.' = hole."""
        from nk.paint import rows
        r = rows(art) if isinstance(art, str) else list(art)
        H, W = len(r), max(map(len, r))
        s = {'n': (W, H, 0), 's': (W, H, 0), 'e': (0, H, W), 'w': (0, H, W), 'u': (W, 0, H), 'd': (W, 0, H)}[face[0]]
        c = self.cube(frm, s, mat, solid=False, only=face, emit=emit, **kw)
        c.art(face, r, {'.': 'cut', ' ': 'cut', **palette}, at=(0, 0))
        return c

    def cyl(self, c, r, h, m, sides=8, axis='y', cap=None, twist=0.0, step=.1, **kw):
        """Round body whose caps are clearly apart in height, so they never flicker. cap = material of both ends."""
        k = 'xyz'.index(axis)
        ends = ('west east', 'up down', 'north south')[k]
        w = 2 * r * np.tan(np.pi / sides)
        out = []
        if isinstance(m, Material) and getattr(m, 'axis', None) == 'auto':        # staves run along the barrel, not around it
            m = copy.copy(m)
            m.axis = axis
        for i in range(max(sides // 2, 1)):
            s = [2 * r] * 3
            s[k], s[(k + 1) % 3] = h - step * i, w
            a = [0, 0, 0]
            a[k] = 360 / sides * i + twist
            q = dict(kw)
            if cap is not None:
                q['faces'] = {ends: cap, **(kw.get('faces') or {})}
            out.append(self.box(c, s, m, rot=a, **q))
        return out

    def post(self, c, r, h, m, axis='y', cap=None, cut=1, **kw):
        """Pixel-round body from two crossed boxes: knobs, mugs, candles. cut = texels taken off each corner. Thin ones stay square."""
        k = 'xyz'.index(axis)
        ends = ('west east', 'up down', 'north south')[k]
        if isinstance(m, Material) and getattr(m, 'axis', None) == 'auto':
            m = copy.copy(m)
            m.axis = axis
        out = []
        if r < 1.3:
            s = [2 * r] * 3
            s[k] = h
            return [self.box(c, s, m, **({'faces': {ends: cap}} if cap is not None else {}), **kw)]
        for i in (0, 1):
            s = [2 * r] * 3
            s[k] = h - .1 * i
            s[(k + 1 + i) % 3] -= 2 * cut
            q = dict(kw)
            if cap is not None:
                q['faces'] = {ends: cap, **(kw.get('faces') or {})}
            out.append(self.box(c, s, m, **q))
        return out

    def rope(self, pts, thick, mat, grow=.25, **kw):
        """Boxes along a polyline."""
        return [self.limb(b, a, thick, mat, grow=grow, **kw) for a, b in zip(pts, pts[1:])]

    def round_(self, c, r, mat, tall=1.0, **kw):
        """Fruit, float, knob: a core and three slightly longer, slimmer boxes."""
        c = np.asarray(c, float)
        d, h = 2 * r, 2 * r * tall
        k = max(round(d * .3), 1) if d > 3 else d * .25
        return [self.box(c, (d - k, h, d - k), mat, **kw), self.box(c, (d, h - k, d - k), mat, **kw), self.box(c, (d - k, h - k, d), mat, **kw)]

    def fish(self, c, L, mat, belly=None, eye='#1f2430', yaw=0.0, pitch=0.0, roll=0.0, tall=1.0, fin=None):
        """Small fish swimming to -Z. c = its middle, L = length."""
        g = self.group(c, (pitch, yaw, roll))
        x, y, z = c
        h, w = max(round(L * .36 * tall), 2), max(round(L * .22), 1)
        B = {'down': belly} if belly is not None else None
        b = g.cube((x - w / 2, y - h / 2, z - L * .32), (w, h, L * .56), mat, faces=B)
        hd = g.cube((x - w / 2 + .1, y - h / 2 + .4, z - L * .5), (w - .2, h - .9, L * .2), mat, faces=B)
        g.cube((x - w / 4, y - h / 4, z + L * .22), (w / 2, h / 2, L * .16), mat)
        t = g.cube((x, y - h * .55, z + L * .34), (0, h * 1.1, L * .22), fin or mat, solid=False)
        hd.art('ew', 'o', {'o': eye}, at=('center', 0 if h < 4 else 1))
        del b, t
        return g


class Prop(Group):
    def __init__(self, d, v=0):
        self.d, self.v = d, v
        self.name_ = d['id'] if d['variants'] == 1 else '%s_%d' % (d['id'], v + 1)
        self.m = PModel('prop_' + self.name_, gradient=0.55)
        self.b = self.m.bone('p')
        super().__init__(self.b, np.eye(4))
        self.rng = np.random.default_rng(zlib.crc32(self.name_.encode()))
        g = self.m.bone('ground_')                                    # never exported, only casts occlusion
        pl = d['place']
        M = mat.plain('#808080')
        if pl in ('floor', 'against'):
            g.cube((-32, -8, -32), (80, 8, 80), M, drop='all')
        if pl in ('wall', 'against'):
            g.cube((-32, -32, 16), (80, 80, 8), M, drop='all')
        if pl == 'hanging':
            g.cube((-32, 16, -32), (80, 8, 80), M, drop='all')

    def decal(self, *a, **k):
        return self.m.decal(*a, **k)

    def spot(self, *a, **k):
        return self.m.spotlight(*a, **k)

    # ------------------------------------------------------------------------------------------ export
    def write(self):
        cubes, faces, rgba, _ = self.m.build()
        tw, th = self.m._size
        rgba = pad_colours(rgba, self.m._used)
        by = {}
        for (i, f), j in faces.items():
            by.setdefault(i, {})[f] = j
        els, lo_all, hi_all = [], [], []
        quads = 0
        for i, c in enumerate(cubes):
            if i not in by or c.bone.name != 'p':
                continue
            lo, hi = np.array(c.lo), np.array(c.hi)
            e = {'from': rn(lo), 'to': rn(hi)}
            if any(c.rot):
                o = rn(c.pivot)
                k = [a for a in range(3) if c.rot[a]]
                e['rotation'] = {'origin': o, 'axis': 'xyz'[k[0]], 'angle': rnd(c.rot[k[0]])} if len(k) == 1 else \
                    {'origin': o, 'x': rnd(c.rot[0]), 'y': rnd(c.rot[1]), 'z': rnd(c.rot[2])}
            if getattr(c, 'emit', 0):
                e['light_emission'] = int(c.emit)
                e['shade_direction_override'] = 'up'                  # a flame has no dark side
            F, inner = {}, []
            for f in FACES:
                if f not in by[i]:
                    continue
                u, v, w, h = by[i][f]['uv']
                F[f] = dict(uv=uvs(u, v, w, h, tw, th), texture='#t')
                x0, x1, y0, y1 = int(min(u, u + w) + 1e-6), int(np.ceil(max(u, u + w) - 1e-6)), int(v + 1e-6), int(np.ceil(v + h - 1e-6))
                holes = rgba[y0:y1, x0:x1, 3].min() < 8                    # see-through glass keeps a single skin
                b = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}[f]
                back = dict(uv=uvs(u + w, v, -w, h, tw, th) if f not in ('up', 'down') else uvs(u, v + h, w, -h, tw, th), texture='#t')
                if c.flat:
                    F[b] = back
                elif holes:
                    inner.append((f, b, back))
                if not c.flat and not any(c.rot) and flush(f, lo, hi):
                    F[f]['cullface'] = f
            e['faces'] = F
            els.append(e)
            quads += len(F)
            for f, b, back in inner:                                  # you can look into it, so it needs an inside
                a = 'xyz'.index({'n': 'z', 's': 'z', 'e': 'x', 'w': 'x', 'u': 'y', 'd': 'y'}[f[0]])
                at = hi[a] if f in ('south', 'east', 'up') else lo[a]
                l2, h2 = lo.copy(), hi.copy()
                l2[a] = h2[a] = at
                q = {'from': rn(l2), 'to': rn(h2)}
                if 'rotation' in e:
                    q['rotation'] = e['rotation']
                q['faces'] = {b: back}
                els.append(q)
                quads += 1
            M = about(c.pivot, c.rot)
            P = np.array([[(lo, hi)[a][0], (lo, hi)[b][1], (lo, hi)[k][2]] for a in (0, 1) for b in (0, 1) for k in (0, 1)])
            P = P @ M[:3, :3].T + M[:3, 3]
            lo_all.append(P.min(0)), hi_all.append(P.max(0))
        ext = np.concatenate([np.min(lo_all, 0), np.max(hi_all, 0)])
        big = max(ext[3] - ext[0], ext[4] - ext[1], ext[5] - ext[2])
        s = round(float(min(0.625, 0.625 * 17 / max(big, 1e-3))), 3) if big > 17 else 0.625
        mid = (ext[:3] + ext[3:]) / 2 - 8
        out = {'parent': 'minecraft:block/block', 'ambientocclusion': False,
               'textures': {'t': 'niskowoda:block/prop/' + self.name_, 'particle': '#t'},
               'display': {'gui': {'rotation': [30, 225, 0], 'translation': [0, rnd(-mid[1] * s * .8), 0], 'scale': [s, s, s]}},
               'elements': els}
        t = os.path.join(ASSETS, 'textures/block/prop', self.name_ + '.png')
        j = os.path.join(ASSETS, 'models/block/prop', self.name_ + '.json')
        for x in (t, j):
            os.makedirs(os.path.dirname(x), exist_ok=True)
        put(t, None, Image.fromarray(rgba))
        head = {k: v for k, v in out.items() if k != 'elements'}
        # the game refuses elements outside -16..32: shrink the whole prop a little around its foot
        k = min([1.0] + [(32 - o) / (e[q][n] - o) if e[q][n] > 32 else (o + 16) / (o - e[q][n]) for e in els for q in ('from', 'to') for n, o in enumerate((8, 0, 8)) if not -16 <= e[q][n] <= 32])
        if k < 1:
            k -= 1e-3
            fit = lambda v: rn(np.array((8, 0, 8)) + (np.array(v, float) - (8, 0, 8)) * k)
            for e in els:
                e['from'], e['to'] = fit(e['from']), fit(e['to'])
                if 'rotation' in e:
                    e['rotation']['origin'] = fit(e['rotation']['origin'])
        txt = json.dumps(head, indent=1)[:-2] + ',\n "elements": [\n  ' + ',\n  '.join(json.dumps(e) for e in els) + '\n ]\n}\n'
        put(j, txt)
        used = int(self.m._used.sum())
        a = rgba[self.m._used][:, 3]
        layer = 'translucent' if ((a > 0) & (a < 250)).any() else 'cutout' if (a == 0).any() else 'solid'
        return dict(name=self.name_, elements=len(els), quads=quads, tex='%dx%d' % (tw, th), fill=round(100 * used / (tw * th)),
                    extent=[round(float(x), 1) for x in ext], layer=layer, cutout=bool((a == 0).any()))


def rnd(v, n=3):
    v = round(float(v), n)
    return int(v) if v == int(v) else v


def rn(v):
    return [rnd(x) for x in v]


def uvs(u, v, w, h, tw, th):
    """Texel window -> 0..16, pulled in by a hair so that neighbours in the sheet never bleed."""
    e = .008
    su, sv = np.sign(w) * min(e, abs(w) / 8), np.sign(h) * min(e, abs(h) / 8)
    return [rnd(x, 5) for x in ((u + su) * 16 / tw, (v + sv) * 16 / th, (u + w - su) * 16 / tw, (v + h - sv) * 16 / th)]


def flush(f, lo, hi):
    """Only a face that lies in the block's own border may be culled by the neighbour, and only if it stays inside it."""
    a = {'n': 2, 's': 2, 'e': 0, 'w': 0, 'u': 1, 'd': 1}[f[0]]
    at = hi[a] if f in ('south', 'east', 'up') else lo[a]
    if abs(at - (16 if f in ('south', 'east', 'up') else 0)) > .03:
        return False
    o = [k for k in range(3) if k != a]
    return all(lo[k] >= -.05 and hi[k] <= 16.05 for k in o)


def pad_colours(rgba, used):
    """Fill the free space with the nearest colour, opaque, so mip levels neither darken nor open holes."""
    from scipy import ndimage
    out = rgba.copy()
    src = used & (rgba[..., 3] > 0)
    idx = ndimage.distance_transform_edt(~src, return_distances=False, return_indices=True)
    near = rgba[idx[0], idx[1]]
    free = ~used
    out[free] = near[free]
    out[free, 3] = 255
    hole = used & (rgba[..., 3] == 0)
    out[hole, :3] = near[hole, :3]
    return out


def put(path, text=None, img=None):
    """Atomic write."""
    tmp = '%s.%d.tmp' % (path, os.getpid())
    if img is not None:
        img.save(tmp, 'PNG', optimize=True)
    else:
        with open(tmp, 'w') as fh:
            fh.write(text)
    os.replace(tmp, path)


def build(id):
    d = REG[id]
    info = []
    for v in range(d['variants']):
        p = Prop(d, v)
        d['fn'](p, v)
        info.append(p.write())
    put(os.path.join(ASSETS, 'items', id + '.json'), json.dumps(
        {'model': {'type': 'minecraft:model', 'model': 'niskowoda:block/prop/' + info[0]['name']}}, indent=1) + '\n')
    st = {}
    for f, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
        l = [dict(model='niskowoda:block/prop/' + i['name'], **({'y': y} if y else {})) for i in info]
        st['facing=' + f] = l[0] if len(l) == 1 else l
    put(os.path.join(ASSETS, 'blockstates', id + '.json'), json.dumps({'variants': st}, indent=1) + '\n')
    ex = np.array([i['extent'] for i in info])
    lo, hi = ex[:, :3].min(0), ex[:, 3:].max(0)
    sh = d['shape']
    if sh is None:
        sh = [max(lo[0], 0), max(lo[1], 0), max(lo[2], 0), min(hi[0], 16), min(hi[1], 24), min(hi[2], 16)]
        sh = [float(np.clip(round(a * 2) / 2, 0, 24)) for a in sh]
    layer = max((i['layer'] for i in info), key=['solid', 'cutout', 'translucent'].index)
    e = dict(id=id, kind='prop', sound=d['sound'], light=d['light'], hardness=d['hardness'], solid=d['solid'], shape=rn(sh), render=layer)
    if d['variants'] > 1:
        e['variants'] = d['variants']
    e.update(area=d['area'], place=d['place'], extent=[rnd(x, 1) for x in (*lo, *hi)], pl=d['pl'], en=d['en'])
    return e, info


def _job(id):
    try:
        return id, *build(id), None
    except Exception:
        import traceback
        return id, None, None, traceback.format_exc()


def order():
    return sorted(REG, key=lambda i: AREAS.index(REG[i]['area']))


def main(ids=None, areas=None):
    """Build the registered props and merge them into props.json."""
    from multiprocessing import Pool
    import __main__
    own = os.path.basename(getattr(__main__, '__file__', '')).replace('props_', '').replace('.py', '')
    ids = [i for i in (ids or [k for k in REG if REG[k]['area'] == own or own == 'all'])]
    taken = set()
    if os.path.exists(os.path.join(DATA, 'blocks.json')):             # shared folders: never write over somebody else's block
        b = json.load(open(os.path.join(DATA, 'blocks.json')))
        taken = {e['id'] for e in (b['blocks'] if isinstance(b, dict) else b)}
    if taken & set(ids):
        sys.exit('id already belongs to blocks.json: ' + ', '.join(sorted(taken & set(ids))))
    n = min(len(ids), 4)
    if n > 1:
        with Pool(n) as pool:
            res = pool.map(_job, ids, chunksize=1)
    else:
        res = [_job(i) for i in ids]
    bad = [r for r in res if r[3]]
    for r in bad:
        print('FAILED', r[0], r[3])
    f = os.path.join(DATA, 'props.json')
    old = {}
    if os.path.exists(f):
        old = {e['id']: e for e in json.load(open(f))['blocks']}
    for id, e, info, err in res:
        if err:
            continue
        old[id] = e
        for i in info:
            print('%-24s %3d elements %3d quads  %-8s %3d%%  %-11s %s' % (i['name'], i['elements'], i['quads'], i['tex'], i['fill'], i['layer'], i['extent']))
    l = sorted(old.values(), key=lambda e: (AREAS.index(e['area']), e['id']))
    os.makedirs(DATA, exist_ok=True)
    put(f, '{"blocks": [\n' + ',\n'.join(json.dumps(e, ensure_ascii=False) for e in l) + '\n]}\n')
    if bad:
        sys.exit(1)
