"""Block states: parsing, validation, mirroring, collision boxes. Vanilla facts come from data/vanilla_states.json.gz
(dumped from the real game by dev/DumpStates.java), custom ones from data/niskowoda/blocks.json."""
import gzip, json, os, itertools
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
RES = os.path.join(ROOT, 'src', 'main', 'resources')
BLOCKS_JSON = os.path.join(RES, 'data', 'niskowoda', 'blocks.json')

BOOL = ['true', 'false']
HFACE = ['north', 'south', 'west', 'east']
KIND_PROPS = {
    'cube': {}, 'glass': {}, 'cross': {}, 'carpet': {}, 'leaves': {},
    'pillar': {'axis': ['x', 'y', 'z']},
    'stairs': {'facing': HFACE, 'half': ['top', 'bottom'],
               'shape': ['straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'], 'waterlogged': BOOL},
    'slab': {'type': ['top', 'bottom', 'double'], 'waterlogged': BOOL},
    'wall': {'east': ['none', 'low', 'tall'], 'north': ['none', 'low', 'tall'], 'south': ['none', 'low', 'tall'],
             'up': BOOL, 'waterlogged': BOOL, 'west': ['none', 'low', 'tall']},
    'fence': {k: BOOL for k in ('east', 'north', 'south', 'waterlogged', 'west')},
    'pane': {k: BOOL for k in ('east', 'north', 'south', 'waterlogged', 'west')},
    'trapdoor': {'facing': HFACE, 'half': ['top', 'bottom'], 'open': BOOL, 'powered': BOOL, 'waterlogged': BOOL},
    'prop': {'facing': HFACE},
}
KIND_DEFAULT = {'axis': 'y', 'facing': 'north', 'half': 'bottom', 'shape': 'straight', 'type': 'bottom', 'up': 'true',
                'open': 'false', 'powered': 'false', 'waterlogged': 'false'}
# vanilla block used as the collision template of a custom kind
KIND_TEMPLATE = {'stairs': 'minecraft:stone_brick_stairs', 'slab': 'minecraft:stone_brick_slab',
                 'wall': 'minecraft:stone_brick_wall', 'fence': 'minecraft:oak_fence', 'pane': 'minecraft:glass_pane',
                 'trapdoor': 'minecraft:oak_trapdoor', 'carpet': 'minecraft:white_carpet'}
FULL = ((0., 0., 0., 16., 16., 16.),)
MIRROR_DIR = {'east': 'west', 'west': 'east'}


class BlockError(ValueError):
    pass


class DB:
    def __init__(self):
        d = json.load(gzip.open(os.path.join(HERE, 'data', 'vanilla_states.json.gz')))
        self.shapes = [tuple(tuple(b) for b in s) for s in d['shapes']]
        self.vanilla = d['blocks']
        self.custom = {}
        self.warned = set()
        for path in (BLOCKS_JSON.replace('blocks.json', 'props.json'), BLOCKS_JSON):     # both are being written by the block artists
            if not os.path.exists(path):
                continue
            try:
                data = json.load(open(path))
            except ValueError as e:
                print(f'  ! {path} cannot be read right now: {e}')
                continue
            if isinstance(data, dict):
                data = data.get('blocks', list(data.values()))
            for b in data:
                self.custom['niskowoda:' + b['id'].split(':')[-1]] = b

    # -- description of one block -----------------------------------------------------------------------------
    def props(self, name):
        if name in self.vanilla:
            return self.vanilla[name]['props']
        if name in self.custom:
            return KIND_PROPS.get(self.custom[name].get('kind', 'cube'), {})
        return None

    def default(self, name):
        if name in self.vanilla:
            return self.vanilla[name]['default']
        p = self.props(name) or {}
        out = {}
        for k in p:
            out[k] = KIND_DEFAULT.get(k, 'none' if 'none' in p[k] else 'false')
        return out

    def kind(self, name):
        """stairs, slab, wall, fence, fence_gate, pane or None: what the connection pass needs."""
        if name in self.custom:
            return self.custom[name].get('kind', 'cube')
        v = self.vanilla.get(name)
        if not v:
            return None
        o = set(v['order'])
        if {'facing', 'half', 'shape'} <= o and 'hinge' not in o:
            return 'stairs'
        if 'type' in o and name.endswith('_slab'):
            return 'slab'
        if name.endswith('_wall') and 'up' in o:
            return 'wall'
        if name.endswith('_fence'):
            return 'fence'
        if name.endswith('_fence_gate'):
            return 'fence_gate'
        if (name.endswith('_pane') or name.endswith('_bars')) and 'north' in o:
            return 'pane'
        return None

    # -- parsing ----------------------------------------------------------------------------------------------
    def parse(self, s):
        """'oak_stairs[facing=east]' -> (full name, full property dict, set of explicitly given properties)"""
        s = s.strip()
        name, _, rest = s.partition('[')
        if ':' not in name:
            name = 'minecraft:' + name
        given = {}
        if rest:
            for kv in rest.rstrip(']').split(','):
                if kv.strip():
                    k, _, v = kv.partition('=')
                    given[k.strip()] = v.strip()
        p = self.props(name)
        if p is None:
            if name.startswith('niskowoda:'):
                if name not in self.warned:
                    self.warned.add(name)
                    print(f'  ! unknown custom block {name}: not in blocks.json yet, drawn and tested as a full cube')
                return name, dict(given), set(given)
            raise BlockError(f'unknown block {name!r} (from {s!r})' + self._near(name))
        for k, v in given.items():
            if k not in p:
                raise BlockError(f'{name} has no property {k!r}; it has {list(p)}')
            if v not in p[k]:
                raise BlockError(f'{name}[{k}={v}]: allowed values are {p[k]}')
        full = dict(self.default(name))
        full.update(given)
        return name, full, set(given)

    def _near(self, name):
        import difflib
        c = difflib.get_close_matches(name, list(self.vanilla) + list(self.custom), 5)
        return f'. Close: {c}' if c else ''

    # -- physical facts ---------------------------------------------------------------------------------------
    def state_info(self, name, props):
        """-> (collision boxes in 1/16, light, occludes, fluid)"""
        v = self.vanilla.get(name)
        if v:
            st = v['states']
            i = 0
            if len(st) > 1:
                for k in v['order']:
                    i = i * len(v['props'][k]) + v['props'][k].index(props[k])
            s, light, fl = st[i]
            return self.shapes[s], light, bool(fl & 1), bool(fl & 2)
        c = self.custom.get(name)
        if not c:
            return FULL, 0, True, False
        light = c.get('light', 0)
        kind = c.get('kind', 'cube')
        solid = c.get('solid', kind not in ('cross',))
        if kind in KIND_TEMPLATE:
            t = KIND_TEMPLATE[kind]
            p = dict(self.default(t))
            p.update({k: x for k, x in props.items() if k in p})
            boxes = self.state_info(t, p)[0]
            return (boxes if solid else ()), light, kind in ('stairs', 'slab'), props.get('waterlogged') == 'true'
        if not solid:
            return (), light, False, False
        if kind == 'prop':
            sh = c.get('shape', [0, 0, 0, 16, 16, 16])
            shs = sh if sh and isinstance(sh[0], (list, tuple)) else [sh]
            out = []
            for b in shs:
                x0, y0, z0, x1, y1, z1 = b
                f = props.get('facing', 'north')
                if f == 'south':
                    x0, x1, z0, z1 = 16 - x1, 16 - x0, 16 - z1, 16 - z0
                elif f == 'east':       # north -> east is a quarter turn clockwise seen from above
                    x0, x1, z0, z1 = 16 - z1, 16 - z0, x0, x1
                elif f == 'west':
                    x0, x1, z0, z1 = z0, z1, 16 - x1, 16 - x0
                out.append((x0, y0, z0, x1, y1, z1))
            return tuple(out), light, False, False
        return FULL, light, kind in ('cube', 'pillar'), False

    def mirror_props(self, name, props):
        """Reflection x -> -1-x."""
        out = {}
        for k, v in props.items():
            nk, nv = MIRROR_DIR.get(k, k), v
            if k in ('facing', 'horizontal_facing') or (k not in ('shape',) and v in ('east', 'west')):
                nv = MIRROR_DIR.get(v, v)
            elif k == 'shape':
                if v in ('inner_left', 'inner_right', 'outer_left', 'outer_right'):
                    nv = v[:-4] + 'right' if v.endswith('left') else v[:-5] + 'left'
                else:       # rails
                    nv = '_'.join(MIRROR_DIR.get(q, q) for q in v.split('_'))
                    if nv == 'west_east':
                        nv = 'east_west'
            elif k == 'hinge' or (k == 'type' and v in ('left', 'right')):
                nv = {'left': 'right', 'right': 'left'}.get(v, v)
            elif k == 'rotation':
                nv = str((16 - int(v)) % 16)
            elif k == 'orientation':
                nv = '_'.join(MIRROR_DIR.get(q, q) for q in v.split('_'))
            out[nk] = nv
        return out


def occupancy_bits(boxes):
    """Collision boxes -> 8 bits, one per half-block cell (bit = x + 2*z + 4*y), plus 'taller than a block' flag.
    A cell counts as filled when a box covers its centre region (>= 4/16 in each axis overlap)."""
    bits, tall = 0, False
    for b in boxes:
        if b[4] > 16.01:
            tall = True
        for y, z, x in itertools.product((0, 1), repeat=3):
            ox = min(b[3], 8 * x + 8) - max(b[0], 8 * x)
            oy = min(b[4], 8 * y + 8) - max(b[1], 8 * y)
            oz = min(b[5], 8 * z + 8) - max(b[2], 8 * z)
            if ox > 0.9 and oy > 2.9 and oz > 0.9:
                bits |= 1 << (x + 2 * z + 4 * y)
    return bits, tall


db = DB()
