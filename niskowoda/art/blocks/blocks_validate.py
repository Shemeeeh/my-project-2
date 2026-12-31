"""Checks the finished block set: JSON, every blockstate combination, models, textures, items, colour rules.
python3 art/blocks/blocks_validate.py   -> exit code 1 when something is wrong"""
import colorsys, itertools, json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
RES = os.path.join(ROOT, 'src/main/resources'); MOD = os.path.join(RES, 'assets/niskowoda'); VAN = '/opt/mcdata/assets/minecraft'
B, H = ['true', 'false'], ['north', 'south', 'west', 'east']; W = ['none', 'low', 'tall']
PROPS = {'cube': {}, 'glass': {}, 'cross': {}, 'carpet': {}, 'leaves': {}, 'pillar': {'axis': ['x', 'y', 'z']}, 'prop': {'facing': H},
         'stairs': {'facing': H, 'half': ['top', 'bottom'], 'shape': ['straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'], 'waterlogged': B},
         'slab': {'type': ['top', 'bottom', 'double'], 'waterlogged': B}, 'wall': {**{d: W for d in H}, 'up': B, 'waterlogged': B},
         'fence': {**{d: B for d in H}, 'waterlogged': B}, 'pane': {**{d: B for d in H}, 'waterlogged': B},
         'trapdoor': {'facing': H, 'half': ['top', 'bottom'], 'open': B, 'powered': B, 'waterlogged': B}}
SOUNDS = set('''WOOD GRAVEL GRASS STONE METAL GLASS WOOL SAND WET_GRASS CORAL_BLOCK MOSS MOSS_CARPET CALCITE COPPER COPPER_GRATE DEEPSLATE DEEPSLATE_BRICKS
DEEPSLATE_TILES POLISHED_DEEPSLATE MUD MUD_BRICKS PACKED_MUD TUFF TUFF_BRICKS NETHER_WOOD CHAIN LANTERN'''.split())
DEFAULT_RENDER = {'cross': 'cutout', 'leaves': 'cutout', 'prop': 'cutout', 'pane': 'cutout', 'trapdoor': 'cutout', 'glass': 'translucent'}
TEAM = [np.array([0x5B, 0x6C, 0xFF]), np.array([0xFF, 0x5A, 0x4F])]
bad, notes, used = [], [], set()


def load(p):
    try: return json.load(open(p))
    except FileNotFoundError: bad.append(f'missing {os.path.relpath(p, ROOT)}')
    except ValueError as e: bad.append(f'broken json {os.path.relpath(p, ROOT)}: {e}')


def where(rid, folder, ext):
    ns, _, p = rid.rpartition(':')
    if ns == 'niskowoda': used.add(f'{folder}/{p}{ext}')
    return os.path.join(MOD if ns == 'niskowoda' else VAN, folder, p + ext)


CACHE = {}
def model(rid, who):
    if rid in CACHE: return CACHE[rid]
    j = load(where(rid, 'models', '.json'))
    if j is None: CACHE[rid] = ({}, None); return CACHE[rid]
    t, e = model(j['parent'], who) if 'parent' in j and not j['parent'].startswith('builtin') else ({}, None)
    t = {**t, **j.get('textures', {})}; e = j.get('elements', e)
    CACHE[rid] = (t, e); return t, e


TEX = {}
def check_model(rid, who):
    t, els = model(rid, who); out = set()
    def res(r):
        for _ in range(10):
            if isinstance(r, dict): return r
            if not r.startswith('#'): return r
            if r[1:] not in t: bad.append(f'{who}: model {rid} has no texture {r}'); return None
            r = t[r[1:]]
    refs = [(res(f['texture']), f, el) for el in els or [] for f in el['faces'].values()]
    if 'layer0' in t: refs.append((res(t['layer0']), {}, {}))
    if not refs: bad.append(f'{who}: model {rid} draws nothing')
    for r, f, el in refs:
        if r is None: continue
        s = r['sprite'] if isinstance(r, dict) else r
        p = where(s, 'textures', '.png')
        if s not in TEX:
            if not os.path.exists(p): bad.append(f'{who}: missing texture {s}'); TEX[s] = None; continue
            a = np.array(Image.open(p).convert('RGBA')); TEX[s] = a
            if a.shape[:2] != (16, 16): bad.append(f'{s}: size {a.shape}')
        if any(not 0 <= v <= 16 for v in f.get('uv', [])): bad.append(f'{rid}: uv outside 0..16 {f["uv"]}')
        out.add((s, isinstance(r, dict) and r.get('force_translucent', False)))
    if 'particle' not in t and els: bad.append(f'{rid}: no particle texture')
    else: res(t.get('particle', ''))
    return out


def main():
    data = load(os.path.join(RES, 'data/niskowoda/blocks.json')); ids = [b['id'] for b in data]
    for i in {i for i in ids if ids.count(i) > 1}: bad.append(f'{i} listed twice')
    pj = os.path.join(RES, 'data/niskowoda/props.json')
    if os.path.exists(pj):
        p = json.load(open(pj)); p = p if isinstance(p, list) else p.get('blocks', p.get('props', []))
        for i in set(ids) & {b['id'] for b in p}: bad.append(f'{i} is in props.json too')
    combos = 0
    for b in data:
        i, k = b['id'], b['kind']
        if k not in PROPS: bad.append(f'{i}: unknown kind {k}'); continue
        if b['sound'].upper() not in SOUNDS: bad.append(f'{i}: sound {b["sound"]} not in the checked list')
        if not 0 <= b['light'] <= 15: bad.append(f'{i}: light')
        st = load(where('niskowoda:' + i, 'blockstates', '.json')); it = load(where('niskowoda:' + i, 'items', '.json'))
        if it: check_model(it['model']['model'], i + ' item')
        if not st: continue
        P = PROPS[k]; keys = list(P); tex = set()
        ap = []
        if 'variants' in st:
            for q in st['variants']:
                c = dict(z.split('=') for z in q.split(',')) if q else {}
                for a, v in c.items():
                    if a not in P or v not in P[a]: bad.append(f'{i}: no property {a}={v}')
                ap.append((c, st['variants'][q]))
        else:
            for m in st['multipart']:
                for a, v in m.get('when', {}).items():
                    if a not in P or any(z not in P[a] for z in v.split('|')): bad.append(f'{i}: no property {a}={v}')
                ap.append((m.get('when', {}), m['apply']))
        for vals in itertools.product(*P.values()):
            s = dict(zip(keys, vals)); combos += 1
            hit = [v for c, v in ap if all(s[a] in x.split('|') for a, x in c.items())]
            if 'variants' in st and len(hit) != 1: bad.append(f'{i}: {s} matches {len(hit)} variants')
            if 'multipart' in st and not hit and not (k == 'wall' and s['up'] == 'false' and all(s[d] == 'none' for d in H)): bad.append(f'{i}: {s} draws nothing')
        for _, v in ap:
            for m in v if isinstance(v, list) else [v]:
                if any(m.get(a, 0) not in (0, 90, 180, 270) for a in 'xyz'): bad.append(f'{i}: rotation {m}')
                tex |= check_model(m['model'], i)
        r = b.get('render', DEFAULT_RENDER.get(k, 'solid'))
        al = [TEX[s][..., 3] for s, _ in tex if TEX.get(s) is not None and s.startswith('niskowoda')]
        half = any(((a > 0) & (a < 255)).any() for a in al); hole = any((a == 0).any() for a in al) and not any('_glow' in s for s, _ in tex)
        if r == 'solid' and (half or hole): bad.append(f'{i}: transparent texture on a solid block')
        if r == 'cutout' and half: bad.append(f'{i}: half transparent texels on a cutout block')
        if r == 'translucent' and not all(f for _, f in tex): bad.append(f'{i}: translucent block without force_translucent')
        if k in ('cube', 'pillar') and (half or hole): bad.append(f'{i}: see-through block of an occluding kind')
    # leftovers and colours
    man = json.load(open(os.path.join(HERE, 'blocks_manifest.json')))
    for f in man:
        if f not in used and not f.endswith('.mcmeta'): notes.append(f'never used: {f}')
        if not os.path.exists(os.path.join(MOD, f)): bad.append(f'in the manifest but gone: {f}')
    worst = []
    for s, a in TEX.items():
        if a is None or not s.startswith('niskowoda'): continue
        c = a[a[..., 3] > 0][:, :3].astype(float)
        for t in TEAM:
            if np.abs(c - t).sum(1).min() < 60: bad.append(f'{s}: too close to a team colour')
        if c.min(1).max() >= 255 and (c.min(1) >= 255).any(): bad.append(f'{s}: pure white')
        if (c.max(1) < 12).any(): bad.append(f'{s}: near black')
        hsv = np.array([colorsys.rgb_to_hsv(*(x / 255)) for x in c])
        worst.append((hsv[:, 1].mean(), s.split('/')[-1], len({tuple(x) for x in c}), c.mean(1).std()))
        gold = (hsv[:, 0] > .09) & (hsv[:, 0] < .16) & (hsv[:, 1] > .5) & (hsv[:, 2] > .7)
        if gold.any(): bad.append(f'{s}: golden texels')
    worst.sort(reverse=True)
    print('most saturated:', ', '.join(f'{n} {v:.0%}' for v, n, *_ in worst[:6]))
    print('most contrast :', ', '.join(f'{n} {q:.0f}' for _, n, _, q in sorted(worst, key=lambda x: -x[3])[:8]))
    print('most colours  :', ', '.join(f'{n} {q}' for _, n, q, _ in sorted(worst, key=lambda x: -x[2])[:6]))
    for n in notes: print('note', n)
    for x in sorted(set(bad)): print('BAD ', x)
    print(f'{len(data)} blocks, {combos} states, {len(CACHE)} models, {len(TEX)} textures: ' + ('OK' if not bad else f'{len(set(bad))} problems'))
    return bool(bad)


if __name__ == '__main__': sys.exit(main())
