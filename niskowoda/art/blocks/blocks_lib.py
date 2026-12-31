"""Painting helpers and file writers for the Niskowoda block set.

A canvas stores a material (= ramp) and a level per texel; colours are looked up at the very end. So shading operations
('one step darker here') work across materials and every colour on a texture comes from a small hand-made ramp.
All coordinates wrap around, which makes every texture tile by construction. Everything is seeded by name."""
import json, math, os, zlib
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.abspath(os.path.join(HERE, '..', '..', 'src', 'main', 'resources'))
ASSETS = os.path.join(RES, 'assets', 'niskowoda')
MANIFEST = os.path.join(HERE, 'blocks_manifest.json')
NS = 'niskowoda:block/'

# ---------------------------------------------------------------------------------------------------------- colour
# dark -> light, shadows lean cool, lights lean warm. Levels are 0..6.
RAMPS = {
    'salt':     '6f6b7c 918b95 aea6a8 c8c0b9 dbd3c7 e9e3d5 f6f1e5',
    'saltrose': '76677a 987f8b b59b9f cdb4b0 dfcabf ebdcd0 f6ece1',
    'saltsea':  '657080 85919a a3aeae bec7c1 d2d8cd e2e6da f1f3e8',
    'ivory':    '85788a a4958f c1b2a1 d3c5b0 ddd0bb e5dac7 efe6d6',
    'teal':     '4a5f70 607b85 7b9798 8eaaa6 9ab4ae a7bfb6 bccfc2',
    'rose':     '65506a 85677a a5848b b9989a c4a5a4 ceb2ae dcc6bd',
    'lath':     '4d3d4a 6b5257 866a66 9d8074 b19687 c4ac9a d6c3ae',   # brick under the plaster
    'timber':   '332d38 473d43 5d4f4e 72625b 86746a 9b887a b09e8d',
    'timberend': '3d3540 57494b 73605a 8f796b a78f7d bfa790 d3bfa6',
    'tar':      '191922 23232d 2d2d38 393943 484850 5d5e65 7c8289',
    'plum':     '271d33 382844 4b3654 604763 775b74 947888 b8a2a7',
    'glaze':    '1c2f3c 27434f 345a63 467277 5d8b8b 7fa8a2 aeccc0',
    'cath':     '1f222c 2d313d 3c414d 4d525d 60656d 777b80 959692',
    'cathlit':  '2b2e39 3d414c 50545f 656971 7c7f84 95968f b0ada1',
    'sand':     '8a7a78 a49188 bba693 cbb79f d6c4ab dfcfb7 eaddc8',
    'wet':      '4b4650 5c5559 6c6362 7b716c 897e76 988c81 b0a595',
    'silt':     '1c1b24 26252e 302f38 3a3942 46454c 57555a 77757a',
    'pebble':   '4c4a55 646069 7b757a 918a8a a59d98 b9b1a7 d0c8bb',
    'mussel':   '1d1f29 292d39 383f4c 4c545f 687079 8f959a b9bdbd',
    'nacre':    '7d7f92 9a9cab b5b6bf cccbce dcd9d6 e8e4dc f3efe5',
    'bone':     '6d6874 8b8589 a49d9b b8b1aa c8c1b7 d6d0c4 e6e1d5',
    'mauve':    '4f4458 695a6c 82707f 988692 aa99a0 bcadae d0c4c0',
    'kelp':     '2a3339 374340 48544a 5a6552 6d765d 868a69 a8a688',
    'moss':     '2f3d3e 3d504b 4d6355 607561 778a70 92a081 b3bb9b',
    'hull':     '29222c 3b3038 503f43 65504e 7a625b 92786c ae9684',
    'paint':    '3b5562 4e6f78 658a8c 7da19c 95b4aa aec6b8 c9d8c9',   # worn sea-green ship paint
    'cream':    '8d8089 aba09c c5baae d8cebf e6dece efe9dc f8f4ea',
    'bronze':   '2f242c 48343a 664b46 856753 a48365 c4a582 e3cfae',
    'verdi':    '27464c 365e61 487874 5f9085 7ba797 9bbfac c1d8c5',
    'iron':     '23242d 32343e 444751 585b64 70737a 8e9093 b4b4b0',
    'pave':     '4b4a57 615f6a 777379 8b8585 9c9591 aca59d c3bcb0',
    'paveblue': '444b59 59626d 6f7a80 838d8f 959e9c a7aea8 bfc4ba',
    'paverose': '51475a 6a5c6b 82727a 978688 a99895 baaaa3 cec1b7',
    'grout':    '3a3944 4a4852 5a5760 6a666c 7b7679 8d8786 a29b97',
    'deep':     '1d2d39 263c4a 33505e 446975 5a8088 7b9ea0 a3c0b8',
    'water':    '2a4a57 3a626e 4c7d86 659899 84b2ad aaccc0 d0e7da',
    'foam':     '6fa5a8 8ebdb9 aed2ca cae3da deeee6 ecf5ee f8fbf5',
    'crypt':    '181923 232530 2f323e 3c404d 4c505c 60636c 7c7e82',
    'plankton': '1f5563 2c7a86 42a0a5 66c2bf 93dcd2 bdeee1 e2faf0',
    'rope':     '51434a 6e5b56 8b7566 a68f79 bda78d d1bea3 e4d6bd',
    'net':      '2b3b40 3c5253 506b66 678578 829d8a a1b79f c3d1b8',
    'herring':  '39465a 54667a 72869a 93a5b1 b4c2c6 d1dad8 eaeee7',
    'barrel':   '3a2d33 523f41 6c534f 856a5f 9d8172 b59a87 cdb59f',
    'lampsea':  '4f8f8d 74b3a8 98cfbf b7e2d1 cfefe0 e1f7ec f3fdf6',
    'lampcream': '94867f b8aa99 d5c9b4 e8dfca f3ecdb f9f5e8 fffdf5',
    'glassdeep': '2a4c5b 3b6673 53838a 6e9e9e 8cb7b0 aecec2 d2e5d8',
    'glassrose': '5e4058 7c5569 9a6e7b b48a8f caa7a5 dcc4bc eee0d5',
    'glassplum': '38294a 4d3a5e 655073 806b8a 9d8aa2 bbacba d8cfd5',
    'glasscream': '8f8a8a aca79f c6c2b3 dbd8c8 e8e6d8 f2f1e6 fafaf3',
    'glassmoss': '35514d 4a6b60 638672 7ea088 9cb8a0 bcd0ba dae5d3',
    'lead':     '1e1f28 2b2d37 3b3d47 4e5059 666870 85878a a7a8a6',
    'shell':    '8d7683 ab929a c7afae dcc7bf e9d9cd f3e8dc fbf6ec',
    'damp':     '69606a 7f7472 938680 a5978c b4a698 c3b6a5 d6cab9',   # sand between the wet and the dry
    'sail':     '8a8089 a89d9a c3b7ab d6cbbb e2d8c8 ece4d5 f7f2e6',
    'tealcloth': '2b4b57 38626a 4a7a7e 619391 7aaaa3 98c0b5 bcd6ca',
    'brickcloth': '4c3038 653e42 814e4b 9b6357 b07b69 c49882 dabba3',
    'rosecloth': '5d4555 7d5f6c 99767c b4908f cbaaa4 dcc2b9 ecdcd0',
    'stainrose': '54445a 6f5a6a 896f79 9f838a b2989a c5adaa d8c8c1',   # paving that kept the light of the rose window; as light as 'pave'
    'stainteal': '435360 566c78 6a8484 7f9994 94aca5 abc1b7 c6d7cb',
    'staingold': '5f4e52 7b685f 947f6b a99579 bda98c d0c0a4 e4d9c2',
    'tin':      '4b4c5c 676977 868790 a5a4a5 c0bcb6 d8d3c8 efebdf',
}
def _hex(s):
    s = s.replace(' ', '')
    return [tuple(int(s[i + k:i + k + 2], 16) for k in (0, 2, 4)) for i in range(0, len(s), 6)]
RAMPS = {k: np.array(_hex(v), float) for k, v in RAMPS.items()}
for _k in ('saltrose', 'saltsea'): RAMPS[_k] = RAMPS[_k] * .7 + RAMPS['salt'] * .3        # keep the street calm
for _k, _v in RAMPS.items():
    assert _v.shape == (7, 3), _k
NAMES = list(RAMPS)
MID = {n: i for i, n in enumerate(NAMES)}
TABLE = np.stack([RAMPS[n] for n in NAMES])


def rng(*key):
    return np.random.default_rng(zlib.crc32('|'.join(map(str, key)).encode()))


# ---------------------------------------------------------------------------------------------------------- shapes
def noise(key, n=4, w=16, h=16):
    """Smooth wrapping field, zero mean, unit range: used only for the outline of patches, never as texel noise."""
    ny, nx = (n, n) if isinstance(n, int) else n
    g = rng('noise', key).random((ny, nx))
    ys, xs = (np.arange(h) + .5) / h * ny - .5, (np.arange(w) + .5) / w * nx - .5
    def s(t): return t * t * (3 - 2 * t)
    y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
    fy, fx = s(ys - y0)[:, None], s(xs - x0)[None]
    a = lambda i, j: g[np.ix_((y0 + i) % ny, (x0 + j) % nx)]
    v = (a(0, 0) * (1 - fx) + a(0, 1) * fx) * (1 - fy) + (a(1, 0) * (1 - fx) + a(1, 1) * fx) * fy
    v = v - v.min()
    return v / max(v.max(), 1e-9)


def components(mask):
    h, w = mask.shape
    lab, n = np.zeros((h, w), int), 0
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not lab[y, x]:
                n += 1
                st = [(y, x)]
                lab[y, x] = n
                while st:
                    a, b = st.pop()
                    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                        p, q = (a + dy) % h, (b + dx) % w
                        if mask[p, q] and not lab[p, q]:
                            lab[p, q] = n
                            st.append((p, q))
    return lab, n


def clean(mask, small=4):
    """Drop specks and fill pinholes: clusters are always drawn, never sprinkled."""
    for flip in (False, True):
        m = mask if not flip else ~mask
        lab, n = components(m)
        for i in range(1, n + 1):
            c = lab == i
            if c.sum() < small:
                m = m & ~c
        mask = m if not flip else ~m
    return mask


def patches(key, n=4, frac=.3, small=4, w=16, h=16):
    f = noise(key, n, w, h)
    return clean(f >= np.quantile(f, 1 - frac), small)


def pool(key, n=3, frac=.25, small=6, soft=5.):
    """A patch that fades out before the border, so variants can sit side by side without cut edges."""
    f = noise(key, n)
    t = np.minimum(np.arange(16), 15 - np.arange(16)) / soft
    w = np.clip(np.minimum(t[:, None], t[None]), 0, 1) ** .6
    f = f * w
    return clean((f >= np.quantile(f, 1 - frac)) & (w > 0), small)


def border(soft=4.):
    """0 on the border texels, 1 in the middle"""
    t = np.clip(np.minimum(np.arange(16), 15 - np.arange(16)) / soft, 0, 1)
    return np.minimum(t[:, None], t[None])


def shared(key, v, n=4, frac=.3, small=6, soft=4.):
    """Patches that run on over the border: near it every variant follows the same field, inside each has its own."""
    w = border(soft)
    f = noise((key, 'all'), n) * (1 - w) + noise((key, v), n) * w
    ref = noise((key, 'all'), n)
    return clean(f >= np.quantile(ref, 1 - frac), small)


def inner(m, margin=1):
    m = m.copy()
    m[:margin] = m[-margin:] = False
    m[:, :margin] = m[:, -margin:] = False
    return m


def shift(m, dx, dy):
    return np.roll(np.roll(m, dy, 0), dx, 1)


def edge(m, dx, dy):
    """texels of m whose neighbour in that direction is outside m"""
    return m & ~shift(m, -dx, -dy)


def pack(key, radii, gap=.3, tries=400, w=16, h=16):
    """Round things thrown on a wrapping square, big ones first, never overlapping: [(x, y, r)]"""
    r = rng('pack', key); out = []
    for R in radii:
        for _ in range(tries):
            x, y = r.random() * w, r.random() * h
            if all(math.hypot((x - a + w / 2) % w - w / 2, (y - b + h / 2) % h - h / 2) >= R + c + gap for a, b, c in out):
                out.append((x, y, R)); break
    return out


def disc(x, y, R, w=16, h=16):
    """wrapping mask of a disc and the slope field across it (-1 lit upper left .. +1 shaded lower right)"""
    ys, xs = np.mgrid[0:h, 0:w] + .5
    dx, dy = (xs - x + w / 2) % w - w / 2, (ys - y + h / 2) % h - h / 2
    d = np.hypot(dx, dy)
    return d <= R, d, (dx * .55 + dy * .85) / max(R, .1)


def art(s):
    rows = [r for r in s.strip('\n').split('\n')]
    w = max(map(len, rows))
    return [r.ljust(w, '.') for r in rows]


class Canvas:
    def __init__(self, mat='salt', lv=3., w=16, h=16):
        self.w, self.h = w, h
        self.m = np.full((h, w), MID[mat])
        self.l = np.full((h, w), float(lv))
        self.a = np.full((h, w), 255)
        self.soft = False                # True: half steps between ramp colours, for very calm surfaces

    def copy(self):
        c = Canvas.__new__(Canvas)
        c.w, c.h, c.m, c.l, c.a, c.soft = self.w, self.h, self.m.copy(), self.l.copy(), self.a.copy(), self.soft
        return c

    # single texels
    def px(self, x, y, lv=None, mat=None, a=None):
        x, y = int(x) % self.w, int(y) % self.h
        if lv is not None: self.l[y, x] = lv
        if mat is not None: self.m[y, x] = MID[mat]
        if a is not None: self.a[y, x] = a

    def add(self, x, y, d):
        self.l[int(y) % self.h, int(x) % self.w] += d

    # areas
    def rect(self, x, y, w, h, lv=None, mat=None, d=0):
        for j in range(y, y + h):
            for i in range(x, x + w):
                if d: self.add(i, j, d)
                self.px(i, j, lv, mat)

    def on(self, mask, lv=None, mat=None, d=0, a=None):
        if mat is not None: self.m[mask] = MID[mat]
        if lv is not None: self.l[mask] = lv
        if d: self.l[mask] += d
        if a is not None: self.a[mask] = a

    def line(self, pts, lv=None, mat=None, d=0):
        """polyline through whole texels; returns the texels"""
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(n + 1):
                p = (round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n))
                if p not in out:
                    out.append(p)
        for x, y in out:
            if d: self.add(x, y, d)
            self.px(x, y, lv, mat)
        return out

    def crack(self, pts, deep=-2, light=1):
        """A crack: dark texels, with a lit lip below/right of it (light falls from the upper left)."""
        t = self.line(pts, d=deep)
        s = {((x) % self.w, (y) % self.h) for x, y in t}
        for x, y in t:
            q = ((x + 1) % self.w, (y + 1) % self.h)
            if light and q not in s and (x + y) % 2 == 0:
                self.add(q[0], q[1], light)

    def stamp(self, s, x, y, legend=None, mat=None, base=None, flip=False):
        """digits = absolute level, + - = one step, = : = two steps; other characters through legend {ch:(mat,lv)}"""
        for j, r in enumerate(art(s) if isinstance(s, str) else s):
            if flip: r = r[::-1]
            for i, ch in enumerate(r):
                if ch in '. ': continue
                if legend and ch in legend:
                    v = legend[ch]
                    if v is None: continue
                    if len(v) == 3: self.px(x + i, y + j, v[1], v[0], v[2])
                    else: self.px(x + i, y + j, v[1], v[0])
                elif ch.isdigit(): self.px(x + i, y + j, int(ch) + (base or 0), mat)
                elif ch == '+': self.add(x + i, y + j, 1)
                elif ch == '-': self.add(x + i, y + j, -1)
                elif ch == '=': self.add(x + i, y + j, -2)
                elif ch == '#': self.add(x + i, y + j, 2)

    def brick(self, x, y, w, h, lv=4., mat=None, top=1, bottom=-1, left=.0, right=-.0, corner=-1, radius=1):
        """One laid stone: lit upper edge, shaded lower edge, softened corners."""
        self.rect(x, y, w, h, lv, mat)
        for i in range(x, x + w):
            self.add(i, y, top); self.add(i, y + h - 1, bottom)
        for j in range(y + 1, y + h - 1):
            self.add(x, j, left); self.add(x + w - 1, j, right)
        if radius:
            for i, j in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
                self.add(i, j, corner)

    def rgba(self):
        if self.soft:
            l = np.clip(np.floor(self.l * 2 + .5) / 2, 0, 6); i = np.minimum(l.astype(int), 5)
            rgb = TABLE[self.m, i] * (1 - (l - i))[..., None] + TABLE[self.m, i + 1] * (l - i)[..., None]
        else:
            rgb = TABLE[self.m, np.clip(np.floor(self.l + .5).astype(int), 0, 6)]
        return np.dstack([rgb, self.a]).round().astype(np.uint8)

    def image(self):
        return Image.fromarray(self.rgba(), 'RGBA')

    def crop(self, x, y, w=16, h=16):
        c = self.copy()
        c.w, c.h = w, h
        c.m, c.l, c.a = c.m[y:y + h, x:x + w].copy(), c.l[y:y + h, x:x + w].copy(), c.a[y:y + h, x:x + w].copy()
        return c

    def flipped(self):
        c = self.copy()
        c.m, c.l, c.a = c.m[:, ::-1].copy(), c.l[:, ::-1].copy(), c.a[:, ::-1].copy()
        return c


# ---------------------------------------------------------------------------------------------------------- output
class Set:
    """Collects every file, writes them at the end and removes what an earlier run wrote and this one did not."""
    def __init__(self):
        self.files, self.blocks, self.names, self.family, self.tex = {}, [], {}, {}, {}
        self.cur = None

    def _json(self, path, data):
        self.files[path] = (json.dumps(data, indent=1) + '\n').encode()

    def texture(self, name, canvas, meta=None):
        im = canvas.image() if isinstance(canvas, Canvas) else canvas
        assert name not in self.tex, name
        arr = np.array(im)
        if arr[..., 3].min() == 255:
            im = im.convert('RGB')
        self.tex[name] = arr
        import io
        b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
        self.files[f'textures/block/{name}.png'] = b.getvalue()
        if meta:
            self._json(f'textures/block/{name}.png.mcmeta', meta)
        return NS + name

    def model(self, name, parent=None, textures=None, elements=None, **kw):
        d = {}
        if parent: d['parent'] = parent if ':' in parent else 'minecraft:block/' + parent
        d.update(kw)
        if textures: d['textures'] = textures
        if elements: d['elements'] = elements
        self._json(f'models/block/{name}.json', d)
        return NS + name

    def state(self, id, data):
        self._json(f'blockstates/{id}.json', data)

    def item(self, id, model):
        self._json(f'items/{id}.json', {'model': {'type': 'minecraft:model', 'model': model}})

    def block(self, id, kind, pl, en, sound='stone', hardness=2, light=0, solid=True, **kw):
        assert id not in self.names, id
        self.blocks.append({'id': id, 'kind': kind, 'sound': sound, 'light': light, 'hardness': hardness, 'solid': solid, **kw})
        self.names[id] = (pl, en)
        self.family.setdefault(self.cur, []).append(id)

    # ---- block kinds ----
    def cube(self, id, pl, en, texs, rot=(0,), kind='cube', model='cube_all', weights=None, translucent=False, **kw):
        """texs: list of variants, each a texture id or a dict of model textures. rot: y rotations of every variant."""
        out = []
        for i, t in enumerate(texs):
            t = {'all': t} if isinstance(t, str) else dict(t)
            if translucent:
                t = {k: {'force_translucent': True, 'sprite': v} for k, v in t.items()}
            m = self.model(id + (f'_{i}' if i else ''), model, t)
            for r in rot:
                v = {'model': m}
                if r: v['y'] = r
                if weights and weights[i] != 1: v['weight'] = weights[i]
                out.append(v)
        self.state(id, {'variants': {'': out if len(out) > 1 else out[0]}})
        self.item(id, NS + id)
        self.block(id, kind, pl, en, **kw)
        return out

    def upright(self, id, pl, en, texs, **kw):
        """translucent cube without top and bottom: stacked over another kind of water no shelf shows through"""
        out = []
        for i, t in enumerate(texs):
            el = [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': {f: {'texture': '#all', 'cullface': f} for f in ('north', 'south', 'west', 'east')}}]
            q = {'force_translucent': True, 'sprite': t}
            out.append({'model': self.model(id + (f'_{i}' if i else ''), 'block', {'particle': q, 'all': q}, el)})
        self.state(id, {'variants': {'': out}})
        self.item(id, NS + id)
        self.block(id, 'glass', pl, en, **kw)

    def pillar(self, id, pl, en, sides, ends, **kw):
        """sides[i], ends[i]: variants. axis y upright, x and z lying."""
        up, x, z = [], [], []
        for i, s in enumerate(sides):
            e = ends[i % len(ends)]
            t = {'end': e, 'side': s} if isinstance(s, str) else s
            n = id + (f'_{i}' if i else '')
            m = self.model(n, 'cube_column', t)
            h = self.model(n + '_horizontal', 'cube_column_horizontal', t)
            up.append({'model': m}); x.append({'model': h, 'x': 90, 'y': 90}); z.append({'model': h, 'x': 90})
        one = lambda v: v if len(v) > 1 else v[0]
        self.state(id, {'variants': {'axis=x': one(x), 'axis=y': one(up), 'axis=z': one(z)}})
        self.item(id, NS + id)
        self.block(id, 'pillar', pl, en, **kw)

    def slab(self, id, pl, en, texs, double, **kw):
        """texs: variants {bottom,top,side}; double: the variant list of the full block"""
        b, t = [], []
        for i, x in enumerate(texs):
            x = {'bottom': x, 'top': x, 'side': x} if isinstance(x, str) else x
            n = id + (f'_{i}' if i else '')
            b.append({'model': self.model(n, 'slab', x)})
            t.append({'model': self.model(id + '_top' + (f'_{i}' if i else ''), 'slab_top', x)})
        one = lambda v: v if len(v) > 1 else v[0]
        self.state(id, {'variants': {'type=bottom': one(b), 'type=double': one(double), 'type=top': one(t)}})
        self.item(id, NS + id)
        self.block(id, 'slab', pl, en, **kw)

    def stairs(self, id, pl, en, texs, **kw):
        ms = []
        for i, x in enumerate(texs):
            x = {'bottom': x, 'top': x, 'side': x} if isinstance(x, str) else x
            n = f'_{i}' if i else ''
            ms.append({s: self.model(id + suf + n, par, x) for s, suf, par in
                       (('straight', '', 'stairs'), ('inner', '_inner', 'inner_stairs'), ('outer', '_outer', 'outer_stairs'))})
        base = {'east': 0, 'south': 90, 'west': 180, 'north': 270}
        var = {}
        for f, y0 in base.items():
            for half in ('bottom', 'top'):
                for sh in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
                    y = y0
                    if half == 'bottom' and sh.endswith('left'): y -= 90
                    if half == 'top' and sh.endswith('right'): y += 90
                    y %= 360
                    vs = []
                    for m in ms:
                        v = {'model': m[sh.split('_')[0]]}
                        if half == 'top': v['x'] = 180
                        if y: v['y'] = y
                        if half == 'top' or y: v['uvlock'] = True
                        vs.append(v)
                    var[f'facing={f},half={half},shape={sh}'] = vs if len(vs) > 1 else vs[0]
        self.state(id, {'variants': var})
        self.item(id, NS + id)
        self.block(id, 'stairs', pl, en, **kw)

    def wall(self, id, pl, en, tex, **kw):
        t = {'wall': tex}
        post, side, tall = (self.model(f'{id}_{a}', b, t) for a, b in
                            (('post', 'template_wall_post'), ('side', 'template_wall_side'), ('side_tall', 'template_wall_side_tall')))
        mp = [{'apply': {'model': post}, 'when': {'up': 'true'}}]
        for h, m in (('low', side), ('tall', tall)):
            for d, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
                a = {'model': m, 'uvlock': True}
                if y: a['y'] = y
                mp.append({'apply': a, 'when': {d: h}})
        self.state(id, {'multipart': mp})
        self.item(id, self.model(id + '_inventory', 'wall_inventory', t))
        self.block(id, 'wall', pl, en, **kw)

    def pane(self, id, pl, en, tex, edge, translucent=True, **kw):
        q = (lambda v: {'force_translucent': True, 'sprite': v}) if translucent else (lambda v: v)
        t = {'edge': q(edge), 'pane': q(tex)}
        m = {k: self.model(f'{id}_{k}', 'template_glass_pane_' + k, t) for k in ('post', 'side', 'side_alt', 'noside', 'noside_alt')}
        mp = [{'apply': {'model': m['post']}}]
        for d, k, y in (('north', 'side', 0), ('east', 'side', 90), ('south', 'side_alt', 0), ('west', 'side_alt', 90)):
            mp.append({'apply': {'model': m[k], **({'y': y} if y else {})}, 'when': {d: 'true'}})
        for d, k, y in (('north', 'noside', 0), ('east', 'noside_alt', 0), ('south', 'noside_alt', 90), ('west', 'noside', 270)):
            mp.append({'apply': {'model': m[k], **({'y': y} if y else {})}, 'when': {d: 'false'}})
        self.state(id, {'multipart': mp})
        self.item(id, self.model(id + '_item', 'minecraft:item/generated', {'layer0': q(tex)}))
        self.block(id, 'pane', pl, en, **kw)

    def trapdoor(self, id, pl, en, tex, **kw):
        m = {k: self.model(f'{id}_{k}', 'template_trapdoor_' + k, {'texture': tex}) for k in ('bottom', 'top', 'open')}
        var = {}
        for f, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
            for half in ('bottom', 'top'):
                var[f'facing={f},half={half},open=false'] = {'model': m[half]}
                var[f'facing={f},half={half},open=true'] = {'model': m['open'], **({'y': y} if y else {})}
        self.state(id, {'variants': var})
        self.item(id, m['bottom'])
        self.block(id, 'trapdoor', pl, en, **kw)

    # ---- everything to disk ----
    def write(self):
        old = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
        old = old if isinstance(old, dict) else {k: None for k in old}
        for p, b in self.files.items():
            f = os.path.join(ASSETS, p)
            os.makedirs(os.path.dirname(f), exist_ok=True)
            if not os.path.exists(f) or open(f, 'rb').read() != b:
                open(f, 'wb').write(b)
        gone = 0
        for p, crc in old.items():                       # only what this script wrote itself and nobody has replaced since
            f = os.path.join(ASSETS, p)
            if p not in self.files and os.path.exists(f) and crc in (None, zlib.crc32(open(f, 'rb').read())): os.remove(f); gone += 1
        json.dump({p: zlib.crc32(b) for p, b in sorted(self.files.items())}, open(MANIFEST, 'w'), indent=0)
        d = os.path.join(RES, 'data', 'niskowoda'); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'blocks.json'), 'w') as f:
            f.write('[\n' + ',\n'.join('  ' + json.dumps(b) for b in self.blocks) + '\n]\n')
        json.dump({f'block.niskowoda.{k}': {'pl': v[0], 'en': v[1]} for k, v in self.names.items()},
                  open(os.path.join(HERE, 'blocks_names.json'), 'w'), indent=1, ensure_ascii=False)
        json.dump(self.family, open(os.path.join(HERE, 'blocks_families.json'), 'w'), indent=1)
        print(f'{len(self.blocks)} blocks, {len(self.tex)} textures, {len(self.files)} files, removed {gone}')
