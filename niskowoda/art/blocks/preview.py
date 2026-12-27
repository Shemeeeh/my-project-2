"""Review sheets for the block set: contact sheet of every texture, tiled 12x8 walls and floors, small isometric scenes.
Reads the finished blockstates and models from the resources folder (vanilla parents from /opt/mcdata), so what is seen
here has gone through the same files the game loads.

  python3 art/blocks/preview.py                 everything
  python3 art/blocks/preview.py sheet flat iso  parts;  flat:salt,plaster restricts the families"""
import json, math, os, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'art', 'preview')
ROOTS = {'niskowoda': os.path.join(ROOT, 'src/main/resources/assets/niskowoda'), 'minecraft': '/opt/mcdata/assets/minecraft'}
FACES = {'down': (0, -1, 0), 'up': (0, 1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0), 'east': (1, 0, 0)}
SHADE = {'up': (1.04, 1.0, .95), 'down': (.50, .50, .58), 'south': (.93, .88, .82), 'north': (.80, .77, .76), 'east': (.66, .66, .74), 'west': (.70, .69, .75)}
try: FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
except OSError: FONT = ImageFont.load_default()


def corners(f, a, b):
    """top left, bottom left, bottom right, top right, seen from outside"""
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {'north': [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)], 'south': [(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)],
            'west': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 'east': [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)],
            'up': [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], 'down': [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)]}[f]


def auto_uv(f, a, b):
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {'north': (16 - x1, 16 - y1, 16 - x0, 16 - y0), 'south': (x0, 16 - y1, x1, 16 - y0), 'west': (z0, 16 - y1, z1, 16 - y0),
            'east': (16 - z1, 16 - y1, 16 - z0, 16 - y0), 'up': (x0, z0, x1, z1), 'down': (x0, 16 - z1, x1, 16 - z0)}[f]


def rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


class Assets:
    def __init__(self):
        self.tex, self.models, self.states, self.baked = {}, {}, {}, {}

    @staticmethod
    def path(rid, folder, ext):
        ns, _, p = rid.rpartition(':')
        return os.path.join(ROOTS[ns or 'minecraft'], folder, p + ext)

    def texture(self, rid):
        if rid not in self.tex:
            im = np.array(Image.open(self.path(rid, 'textures', '.png')).convert('RGBA'))
            self.tex[rid] = im[:16, :16].astype(float)
        return self.tex[rid]

    def model(self, rid):
        if rid not in self.models:
            j = json.load(open(self.path(rid, 'models', '.json')))
            t, e = self.model(j['parent']) if 'parent' in j else ({}, None)
            self.models[rid] = ({**t, **j.get('textures', {})}, j.get('elements', e))
        return self.models[rid]

    def state(self, name):
        if name not in self.states:
            self.states[name] = json.load(open(self.path(name, 'blockstates', '.json')))
        return self.states[name]

    def bake(self, v):
        key = json.dumps(v, sort_keys=True)
        if key in self.baked: return self.baked[key]
        tex, els = self.model(v['model'])
        R = rot('y', -v.get('y', 0)) @ rot('x', -v.get('x', 0)) @ rot('z', -v.get('z', 0))
        out = []
        for e in els or []:
            a, b = e['from'], e['to']
            for f, fd in e['faces'].items():
                t = fd['texture']
                while isinstance(t, str) and t.startswith('#'): t = tex[t[1:]]
                if isinstance(t, dict): t = t['sprite']
                P = np.array(corners(f, a, b), float)
                uv = fd.get('uv') or auto_uv(f, a, b)
                k = fd.get('rotation', 0) // 90
                uvs = [((uv[0] if i in (0, 1) else uv[2]), (uv[1] if i in (0, 3) else uv[3])) for i in [(q + k) % 4 for q in range(4)]]
                n = np.array(FACES[f], float)
                r = e.get('rotation')
                if r and r.get('angle'):
                    E = rot(r['axis'], r['angle']); o = np.array(r['origin'], float)
                    P = (P - o) @ E.T
                    if r.get('rescale'):
                        k = 1 / math.cos(math.radians(r['angle']))
                        P = P * [1 if r['axis'] == ax else k for ax in 'xyz']
                    P = P + o; n = E @ n
                P = (P - 8) @ R.T + 8
                n = R @ n
                ff = max(FACES, key=lambda q: np.dot(n, FACES[q]))
                if v.get('uvlock'):
                    P = np.array(corners(ff, P.min(0), P.max(0)), float)
                    uv = auto_uv(ff, P.min(0), P.max(0))
                    uvs = [(uv[0], uv[1]), (uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1])]
                cull = None
                if fd.get('cullface'):
                    c = R @ np.array(FACES[fd['cullface']], float)
                    cull = max(FACES, key=lambda q: np.dot(c, FACES[q]))
                out.append((P / 16, np.array(uvs, float), t, ff, cull, e.get('light_emission', 0)))
        self.baked[key] = out
        return out

    def quads(self, name, props, seed):
        j = self.state(name)
        pick = []
        def choose(v):
            if isinstance(v, list):
                w = np.array([x.get('weight', 1) for x in v], float)
                pick.append(v[int(np.searchsorted(np.cumsum(w) / w.sum(), (zlib.crc32(repr(seed).encode()) % 9973) / 9973))])
            else: pick.append(v)
        if 'variants' in j:
            for k, v in j['variants'].items():
                c = dict(q.split('=') for q in k.split(',')) if k else {}
                if all(props.get(a) == b for a, b in c.items()):
                    choose(v); break
        else:
            for p in j['multipart']:
                w = p.get('when', {})
                if all(props.get(a) in b.split('|') for a, b in w.items()): choose(p['apply'])
        return [q for v in pick for q in self.bake(v)]


A = Assets()
DEF = {'axis': 'y', 'facing': 'north', 'half': 'bottom', 'shape': 'straight', 'type': 'bottom', 'up': 'true', 'open': 'false',
       'north': 'none', 'south': 'none', 'east': 'none', 'west': 'none'}
try: KIND = {b['id']: b for b in json.load(open(os.path.join(ROOT, 'src/main/resources/data/niskowoda/blocks.json')))}
except OSError: KIND = {}


class Scene:
    def __init__(self): self.b = {}

    def set(self, x, y, z, s):
        if s is None: self.b.pop((x, y, z), None); return
        n, _, r = s.partition('[')
        p = dict(DEF)
        k = KIND.get(n, {}).get('kind')
        if k in ('fence', 'pane'): p.update({d: 'false' for d in ('north', 'south', 'east', 'west')})
        if r: p.update(q.split('=') for q in r.rstrip(']').split(','))
        self.b[x, y, z] = (n if ':' in n else 'niskowoda:' + n, p)

    def fill(self, x0, y0, z0, x1, y1, z1, s):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                for x in range(x0, x1 + 1): self.set(x, y, z, s(x, y, z) if callable(s) else s)

    def opaque(self, p):
        b = self.b.get(p)
        return bool(b) and KIND.get(b[0].split(':')[1], {}).get('kind') in ('cube', 'pillar')

    def render(self, yaw=45, pitch=30, scale=48, ss=2, bg=(58, 56, 68), night=False, pad=6):
        S = scale * ss
        cy, sy, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        right = np.array([cy, 0, -sy]); back = np.array([sy * cp, sp, cy * cp]); up = np.array([-sy * sp, cp, -cy * sp])
        M = np.stack([right * S, -up * S, back])
        quads = []
        for (x, y, z), (n, p) in self.b.items():
            o = np.array([x, y, z], float)
            for P, uv, t, f, cull, emi in A.quads(n, p, (x, y, z)):
                N = np.array(FACES[f])
                q = P + o
                nn = np.cross(q[1] - q[0], q[3] - q[0])
                if np.dot(nn, back) <= 1e-9: continue
                if cull:
                    c = (x + FACES[cull][0], y + FACES[cull][1], z + FACES[cull][2])
                    if self.opaque(c) or (c in self.b and self.b[c][0] == n and KIND.get(n.split(':')[1], {}).get('kind') == 'glass'): continue
                ao = []
                for v in q:      # corner occlusion like smooth lighting
                    k = 0
                    for d in ((-.3, -.3), (-.3, .3), (.3, -.3), (.3, .3)):
                        w = v + N * .1; ax = [i for i in range(3) if N[i] == 0]
                        w[ax[0]] += d[0]; w[ax[1]] += d[1]
                        k += self.opaque(tuple(np.floor(w).astype(int)))
                    ao.append(1 - .16 * k)
                quads.append((q @ M.T, uv, A.texture(t), np.array(SHADE[f]), ao, emi))
        allp = np.concatenate([q[0] for q in quads])
        lo, hi = allp.min(0)[:2] - pad * ss, allp.max(0)[:2] + pad * ss
        W, H = [int(math.ceil((hi - lo)[i] / ss)) * ss for i in (0, 1)]
        img = np.ones((H, W, 3)) * np.array(bg, float); z = np.full((H, W), -1e9)
        def draw(q, trans):
            P, uv, t, sh, ao, emi = q
            o = P[0, :2] - lo; U = P[3, :2] - P[0, :2]; V = P[1, :2] - P[0, :2]
            det = U[0] * V[1] - U[1] * V[0]
            if abs(det) < 1e-6: return
            pts = P[:, :2] - lo
            x0, y0 = np.maximum(np.floor(pts.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(pts.max(0)).astype(int) + 1, (W, H))
            X, Y = np.meshgrid(np.arange(x0, x1) + .5 - o[0], np.arange(y0, y1) + .5 - o[1])
            u = (X * V[1] - Y * V[0]) / det; v = (Y * U[0] - X * U[1]) / det
            m = (u >= -1e-9) & (u < 1) & (v >= -1e-9) & (v < 1)
            d = P[0, 2] + u * (P[3, 2] - P[0, 2]) + v * (P[1, 2] - P[0, 2])
            m &= d >= z[y0:y1, x0:x1] - 1e-6
            tu = uv[0, 0] + u * (uv[3, 0] - uv[0, 0]) + v * (uv[1, 0] - uv[0, 0]); tv = uv[0, 1] + u * (uv[3, 1] - uv[0, 1]) + v * (uv[1, 1] - uv[0, 1])
            c = t[np.clip(tv.astype(int), 0, 15), np.clip(tu.astype(int), 0, 15)]
            al = c[..., 3] / 255
            m &= al > .1
            if not trans: al = np.ones_like(al)
            l = (ao[0] * (1 - u) + ao[3] * u) * (1 - v) + (ao[1] * (1 - u) + ao[2] * u) * v
            k = l[..., None] * sh
            if night: k = k * np.array([.30, .34, .46])
            if emi: k = np.maximum(k, emi / 15)
            sub = img[y0:y1, x0:x1]; a = al[..., None]
            sub[m] = (c[..., :3] * np.minimum(k, 1.08) * a + sub * (1 - a))[m]
            if not trans: z[y0:y1, x0:x1][m] = d[m]
        for q in quads:
            if not ((q[2][..., 3] > 0) & (q[2][..., 3] < 255)).any(): draw(q, False)
        for q in sorted((q for q in quads if ((q[2][..., 3] > 0) & (q[2][..., 3] < 255)).any()), key=lambda q: q[0][:, 2].mean()): draw(q, True)
        img = img.reshape(H // ss, ss, W // ss, ss, 3).mean((1, 3))
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def paste_grid(items, cols, path, bg=(40, 39, 47)):
    """items: (label, image)"""
    rows = [items[i:i + cols] for i in range(0, len(items), cols)]
    W = max(sum(im.width + 10 for _, im in r) for r in rows) + 10; H = sum(max(im.height for _, im in r) + 24 for r in rows) + 8
    s = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(s); y = 6
    for r in rows:
        x = 10
        for l, im in r:
            s.paste(im, (x, y)); d.text((x, y + im.height + 3), l, fill=(222, 218, 210), font=FONT); x += im.width + 10
        y += max(im.height for _, im in r) + 24
    s.save(path); print(os.path.relpath(path, ROOT), s.size)


def families(): return json.load(open(os.path.join(HERE, 'blocks_families.json')))


FLOOR = {'seafloor', 'paving'}


def flat(id, floor, w=12, h=8, scale=32, props=''):
    sc = Scene()
    for a in range(w):
        for b in range(h):
            if floor: sc.set(a, 0, b, id + props)
            else: sc.set(a, h - 1 - b, 0, id + props)
    return sc.render(0, 90 if floor else 0, scale, 1, pad=0)


def do_sheet(only):
    man = json.load(open(os.path.join(HERE, 'blocks_manifest.json')))
    names = [os.path.basename(p)[:-4] for p in man if p.endswith('.png')]
    fam = families(); ids = [(i, f) for f, l in fam.items() for i in l]
    for f in fam:
        if only and f not in only: continue
        mine = [n for n in names if (lambda best: best and best[1] == f)(max(((i, g) for i, g in ids if n == i or n.startswith(i + '_')), key=lambda q: len(q[0]), default=None))]
        it = []
        for n in mine:
            im = Image.open(os.path.join(ROOTS['niskowoda'], 'textures/block', n + '.png')).convert('RGBA').crop((0, 0, 16, 16)).resize((112, 112), 0)
            b = Image.new('RGB', im.size, (70, 66, 80)); b.paste(im, (0, 0), im); it.append((n[:19], b))
        if it: paste_grid(it, 11, os.path.join(OUT, f'blocks_{f}_tex.png'))


def do_flat(only):
    for f, l in families().items():
        if only and f not in only: continue
        it = []
        for i in l:
            k = KIND[i]['kind']
            if k in ('cube', 'glass', 'leaves', 'pillar'):
                it.append((i, flat(i, f in FLOOR)))
            elif k == 'pane': it.append((i, flat(i, False, props='[east=true,west=true]')))
        if it: paste_grid(it, 3, os.path.join(OUT, f'blocks_{f}_flat.png'))


def do_iso(only):
    import blocks_scenes
    for n, fn in blocks_scenes.SCENES.items():
        if only and n not in only: continue
        im = fn(Scene)
        p = os.path.join(OUT, f'blocks_{n}_iso.png'); im.save(p); print(os.path.relpath(p, ROOT), im.size)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); sys.path.insert(0, HERE)
    args = sys.argv[1:] or ['sheet', 'flat', 'iso']
    for a in args:
        k, _, r = a.partition(':')
        {'sheet': do_sheet, 'flat': do_flat, 'iso': do_iso}[k](set(r.split(',')) if r else None)
