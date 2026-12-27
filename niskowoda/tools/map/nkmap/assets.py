"""Block models and textures for the previews: vanilla ones from the development client jar, ours from
src/main/resources. Produces flat arrays for native.render, so previews show stairs, fences, props and cut-out plants
the way the game does."""
import glob, io, json, math, os, zipfile, zlib
import numpy as np
from PIL import Image
from .states import ROOT, RES, db
from .native import QUAD, MODEL

FACE = ['down', 'up', 'north', 'south', 'west', 'east']
NORMAL = {'down': (0, -1, 0), 'up': (0, 1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0), 'east': (1, 0, 0)}
GRASS, FOLIAGE, WATER = (.55, .72, .42), (.45, .62, .30), (.30, .50, .72)
TRANSLUCENT = ('water', 'stained_glass', 'ice', 'slime', 'honey', 'tinted_glass')


def _corners(face, a, b):
    """TL, BL, BR, TR seen from outside"""
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {'north': [(x1, y1, z0), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0)],
            'south': [(x0, y1, z1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1)],
            'west': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
            'east': [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)],
            'up': [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)],
            'down': [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)]}[face]


def _default_uv(face, a, b):
    (x0, y0, z0), (x1, y1, z1) = a, b
    return {'north': (16 - x1, 16 - y1, 16 - x0, 16 - y0), 'south': (x0, 16 - y1, x1, 16 - y0), 'west': (z0, 16 - y1, z1, 16 - y0),
            'east': (16 - z1, 16 - y1, 16 - z0, 16 - y0), 'up': (x0, z0, x1, z1), 'down': (x0, 16 - z1, x1, 16 - z0)}[face]


def _rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    if abs(c) < 1e-9: c = 0.0
    if abs(s) < 1e-9: s = 0.0
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


class Assets:
    def __init__(self):
        jars = [j for j in glob.glob(os.path.join(ROOT, '.gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-*/*/*.jar')) if 'sources' not in j]
        self.zip = zipfile.ZipFile(jars[0]) if jars else None
        self.names = set(self.zip.namelist()) if self.zip else set()
        self.tex, self.tex_index, self.avg = [], {}, []
        self.models, self.quads = {}, []
        self.missing = set()

    def _read(self, path):
        ns, _, rest = path.partition('/')
        f = os.path.join(RES, 'assets', ns, rest)
        if os.path.exists(f):
            return open(f, 'rb').read()
        p = f'assets/{path}'
        return self.zip.read(p) if p in self.names else None

    @staticmethod
    def _rid(s, folder, ext):
        ns, _, p = s.rpartition(':')
        return f'{ns or "minecraft"}/{folder}/{p}{ext}'

    def texture(self, rid):
        if isinstance(rid, dict):       # newer format: {"sprite": id, ...}
            rid = rid.get('sprite', '')
        i = self.tex_index.get(rid)
        if i is not None:
            return i
        d = self._read(self._rid(rid, 'textures', '.png'))
        if d is None:
            self.missing.add('texture ' + rid)
            h = zlib.crc32(rid.encode())
            t = np.zeros((16, 16, 4), np.uint8)
            t[..., 0], t[..., 1], t[..., 2], t[..., 3] = 90 + h % 90, 90 + (h >> 8) % 90, 90 + (h >> 16) % 90, 255
        else:
            im = Image.open(io.BytesIO(d)).convert('RGBA')
            s = im.width
            im = im.crop((0, 0, s, min(s, im.height)))
            if im.size != (16, 16):
                im = im.resize((16, 16), Image.NEAREST)
            t = np.array(im)
        i = self.tex_index[rid] = len(self.tex)
        self.tex.append(t)
        m = t[..., 3] > 20
        self.avg.append(t[m][:, :3].mean(0) if m.any() else np.array([128, 128, 128.]))
        return i

    def model(self, rid):
        """-> (textures dict, elements or None)"""
        if rid in self.models:
            return self.models[rid]
        d = self._read(self._rid(rid, 'models', '.json'))
        if d is None:
            if not rid.startswith('builtin/') and 'builtin' not in rid:
                self.missing.add('model ' + rid)
            r = ({}, None)
        else:
            j = json.loads(d)
            tex, el = ({}, None)
            if 'parent' in j:
                tex, el = self.model(j['parent'] if ':' in j['parent'] else 'minecraft:' + j['parent'])
            tex = {**tex, **j.get('textures', {})}
            r = (tex, j.get('elements', el))
        self.models[rid] = r
        return r

    def _tint(self, name, idx):
        if idx is None or idx < 0:
            return (1, 1, 1)
        n = name.split(':')[1]
        if 'water' in n or 'cauldron' in n:
            return WATER
        if any(k in n for k in ('leaves', 'vine')):
            return FOLIAGE
        if any(k in n for k in ('grass', 'fern', 'bush', 'cane', 'petals', 'wildflowers', 'stem')):
            return GRASS if name.startswith('minecraft:') else (1, 1, 1)
        return (1, 1, 1)

    def bake(self, name, model, rx=0, ry=0, uvlock=False, rz=0):
        """-> list of quads (dicts)"""
        tex, els = self.model(model if ':' in model else 'minecraft:' + model)
        if not els:
            return []
        R = _rot('y', -ry) @ _rot('x', -rx) @ _rot('z', -rz)
        out = []
        for e in els:
            a, b = [float(v) for v in e['from']], [float(v) for v in e['to']]
            er = e.get('rotation')
            ER, eo, esc = None, None, None
            if er:
                eo = np.array(er.get('origin', [8, 8, 8]), float)
                if 'axis' in er:
                    ER = _rot(er['axis'], er['angle'])
                    if er.get('rescale') and er['angle']:
                        k = 1 / math.cos(math.radians(er['angle'])) if abs(er['angle']) <= 45 else 1
                        esc = np.array([1 if er['axis'] == ax else k for ax in 'xyz'])
                else:
                    ER = _rot('z', er.get('z', 0)) @ _rot('y', er.get('y', 0)) @ _rot('x', er.get('x', 0))
            for f, fd in e.get('faces', {}).items():
                t = fd.get('texture', '')
                for _ in range(8):
                    if isinstance(t, str) and t.startswith('#'):
                        t = tex.get(t[1:], None)
                if not t:
                    continue
                if isinstance(t, dict):
                    t = t.get('sprite', '')
                P = np.array(_corners(f, a, b), float)
                uv = fd.get('uv') or _default_uv(f, a, b)
                k = int(fd.get('rotation', 0)) // 90
                uvs = [((uv[0] if i in (0, 1) else uv[2]), (uv[1] if i in (0, 3) else uv[3])) for i in [(q + k) % 4 for q in range(4)]]
                if ER is not None:
                    P = P - eo
                    P = P @ ER.T
                    if esc is not None:
                        P = P * esc
                    P = P + eo
                P = (P - 8) @ R.T + 8
                if uvlock and ER is None:
                    n = np.cross(P[1] - P[0], P[3] - P[0])
                    n = n / max(np.linalg.norm(n), 1e-9)
                    ff = max(FACE, key=lambda q: np.dot(n, NORMAL[q]))
                    P = np.array(_corners(ff, P.min(0), P.max(0)))
                    uv = _default_uv(ff, P.min(0), P.max(0))
                    uvs = [(uv[0], uv[1]), (uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1])]
                out.append(dict(P=P / 16, uv=np.array(uvs) / 16, tex=t if ':' in t else 'minecraft:' + t,
                                tint=self._tint(name, fd.get('tintindex')), shade=e.get('shade', True)))
        return out

    def _boxes_model(self, name, boxes, tex):
        out = []
        for b in boxes:
            for f in FACE:
                a, c = b[:3], b[3:]
                uv = _default_uv(f, a, c)
                out.append(dict(P=np.array(_corners(f, a, c), float) / 16, uv=np.clip(np.array([(uv[0], uv[1]), (uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1])]) / 16, 0, 1),
                                tex=tex, tint=(1, 1, 1), shade=True))
        return out

    def state(self, name, props):
        """-> list of alternative quad lists (random variants)"""
        ns, p = name.split(':')
        if p in ('barrier', 'light', 'structure_void', 'air', 'cave_air'):
            return [[]]
        if p in ('water', 'bubble_column'):
            top = 14.2 if props.get('level', '0') == '0' else max(2, 14 - 1.7 * (int(props['level']) & 7))
            q = self._boxes_model(name, [(0, 0, 0, 16, top, 16)], 'minecraft:block/water_still')
            for x in q:
                x['tint'] = WATER
            return [q]
        if p == 'lava':
            return [self._boxes_model(name, [(0, 0, 0, 16, 14.2, 16)], 'minecraft:block/lava_still')]
        d = self._read(f'{ns}/blockstates/{p}.json')
        alts = None
        if d:
            j = json.loads(d)

            def bake(v):
                return self.bake(name, v['model'], v.get('x', 0), v.get('y', 0), v.get('uvlock', False), v.get('z', 0))
            if 'variants' in j:
                for key, v in j['variants'].items():
                    want = dict(kv.split('=') for kv in key.split(',') if '=' in kv)
                    if all(props.get(k) == x for k, x in want.items()):
                        alts = [bake(q) for q in (v if isinstance(v, list) else [v])[:6]]
                        break
            else:
                def ok(c):
                    if 'OR' in c: return any(ok(q) for q in c['OR'])
                    if 'AND' in c: return all(ok(q) for q in c['AND'])
                    return all(props.get(k) in str(v).lower().split('|') for k, v in c.items())
                quads = []
                for part in j['multipart']:
                    if 'when' not in part or ok(part['when']):
                        ap = part['apply']
                        quads += bake(ap[0] if isinstance(ap, list) else ap)
                alts = [quads]
        else:
            self.missing.add('blockstate ' + name)
        if not alts or not any(alts):
            boxes = db.state_info(name, props)[0]
            t = None
            if d:       # block entities (chests, signs, bells...): boxes with the particle texture
                j = json.loads(d)
                vs = list(j.get('variants', {}).values()) or [q['apply'] for q in j.get('multipart', [])]
                if vs:
                    v = vs[0][0] if isinstance(vs[0], list) else vs[0]
                    m = v['model']
                    t = self.model(m if ':' in m else 'minecraft:' + m)[0].get('particle')
                    t = t.get('sprite') if isinstance(t, dict) else t
            if not t:
                tt = f'{ns}:block/{p}'
                t = tt if self._read(self._rid(tt, 'textures', '.png')) else f'{ns}:missing/{p}'
            alts = [self._boxes_model(name, boxes, t if ':' in t else 'minecraft:' + t)]
        return alts

    def bake_palette(self, pal):
        """-> dict of arrays for native.Scene"""
        quads, models, vstart, vcount = [], [], [], []
        cache = {}
        for i in range(len(pal.names)):
            pr = {k: v for k, v in pal.props[i].items() if k != 'waterlogged'}
            key = (pal.names[i], tuple(sorted(pr.items())))
            if key in cache:
                a, b = cache[key]
                vstart.append(a), vcount.append(b)
                continue
            s0 = len(models)
            for alt in self.state(pal.names[i], pal.props[i]):
                start = len(quads)
                arr = []
                full = {}
                for q in alt:
                    P = q['P']
                    U, V = P[3] - P[0], P[1] - P[0]
                    n = np.cross(V, U)
                    ln = np.linalg.norm(n)
                    if ln < 1e-9:
                        continue
                    n = n / ln
                    uv = q['uv']
                    r = np.zeros((), QUAD)
                    r['o'], r['u'], r['v'], r['n'] = P[0], U, V, n
                    r['uu'], r['vv'] = 1 / max(U @ U, 1e-9), 1 / max(V @ V, 1e-9)
                    r['t0'], r['tu'], r['tv'] = uv[0], uv[3] - uv[0], uv[1] - uv[0]
                    r['tint'], r['tex'], r['shade'] = q['tint'], self.texture(q['tex']), int(bool(q['shade']))
                    arr.append(r)
                    for fi, f in enumerate(FACE):
                        if np.dot(n, NORMAL[f]) > .999 and abs(U @ U - 1) < 1e-6 and abs(V @ V - 1) < 1e-6:
                            pl = P[0][{'d': 1, 'u': 1, 'n': 2, 's': 2, 'w': 0, 'e': 0}[f[0]]]
                            if abs(pl - (1 if f in ('up', 'south', 'east') else 0)) < 1e-6:
                                full[fi] = r
                alpha = any(t in pal.names[i] for t in TRANSLUCENT)
                kind = 0 if not arr else (3 if pal.names[i] in ('minecraft:water', 'minecraft:lava') else 2)
                if len(arr) == 6 and len(full) == 6:
                    kind, arr = 1, [full[k] for k in range(6)]
                quads += arr
                models.append((kind, start, len(arr), int(alpha)))
            cache[key] = (s0, len(models) - s0)
            vstart.append(s0), vcount.append(len(models) - s0)
        return dict(q=np.array(quads, QUAD) if quads else np.zeros(1, QUAD), m=np.array(models, MODEL), vstart=np.array(vstart, np.int32),
                    vcount=np.array(vcount, np.int32), tex=np.array(self.tex or [np.zeros((16, 16, 4), np.uint8)], np.uint8))

    def top_colors(self, pal, baked):
        """Average colour of the upward faces per palette id."""
        out = np.zeros((len(pal.names), 3))
        for i in range(len(pal.names)):
            m = baked['m'][baked['vstart'][i]]
            best, area = np.array([150, 150, 150.]), 0
            acc = np.zeros(3)
            for q in baked['q'][m['start']:m['start'] + m['count']]:
                w = 0.02 + max(0, q['n'][1])
                w *= math.sqrt(float((q['u'] ** 2).sum() * (q['v'] ** 2).sum()))
                acc += self.avg[q['tex']] * q['tint'] * w
                area += w
            out[i] = acc / area if area else best
        return out
