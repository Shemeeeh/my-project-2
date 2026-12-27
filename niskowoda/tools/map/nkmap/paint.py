"""Paints: what a brush writes. Anywhere a block is expected you may pass
  'stone_bricks'                                       one state (vanilla by default, 'niskowoda:...' for ours)
  {'stone_bricks': 6, 'cracked_stone_bricks': 1}       weighted, per block random
  Mix({...}, scale=7)                                  weighted, in blobs about 7 blocks across (looks far better)
  Grad(['a','b','c'], y0, y1)                          from the first (at y0) to the last (at y1), dithered by noise
  By(fn, ['a','b'])                                    fn(x,y,z) -> index into the list
  'air' / None                                         air
"""
import numpy as np
from . import noise

_CDF = {}


def _uniform(v, octaves):
    """Turn fbm values into a uniform 0..1 distribution so weights mean what they say."""
    if octaves not in _CDF:
        g = np.arange(0, 400) * 1.7
        s = np.sort(noise.fbm(g[:, None], 0, g[None, :] + 0.5, 9.3, octaves, 77).ravel())
        q = np.linspace(0, 1, 257)
        _CDF[octaves] = (np.maximum.accumulate(np.quantile(s, q) + np.arange(257) * 1e-9), q)
    xs, q = _CDF[octaves]
    return np.interp(v, xs, q)


class Paint:
    blocks = ()

    def pick(self, x, y, z):
        """arrays -> index into self.blocks"""
        raise NotImplementedError


class Mix(Paint):
    def __init__(self, weights, scale=None, seed=0, rough=0.25, octaves=2, stretch=(1, 1, 1)):
        self.blocks = list(weights)
        w = np.array([float(weights[b]) for b in self.blocks])
        self.cum = np.cumsum(w / w.sum())[:-1]
        self.scale, self.seed, self.rough, self.octaves, self.stretch = scale, seed, rough, octaves, stretch

    def pick(self, x, y, z):
        u = noise.white(x, y, z, self.seed + 5)
        if self.scale:
            v = _uniform(noise.fbm(x, y, z, self.scale, self.octaves, self.seed, self.stretch), self.octaves)
            u = np.clip(v + (u - 0.5) * self.rough, 0, 0.999999)
        return np.searchsorted(self.cum, u, side='right')


class Grad(Paint):
    def __init__(self, blocks, a0, a1, axis='y', wobble=0.35, scale=6, seed=0):
        self.blocks, self.a0, self.a1, self.axis = list(blocks), a0, a1, axis
        self.wobble, self.scale, self.seed = wobble, scale, seed

    def pick(self, x, y, z):
        v = {'x': x, 'y': y, 'z': z}[self.axis]
        t = (v - self.a0) / float(self.a1 - self.a0 or 1)
        n = noise.fbm(x, y, z, self.scale, 2, self.seed) * 0.7 + noise.white(x, y, z, self.seed) * 0.3
        t = t + (n - 0.5) * 2 * self.wobble
        return np.clip((t * len(self.blocks)).astype(int), 0, len(self.blocks) - 1)


class By(Paint):
    def __init__(self, fn, blocks):
        self.fn, self.blocks = fn, list(blocks)

    def pick(self, x, y, z):
        return np.broadcast_to(np.asarray(self.fn(x, y, z)).astype(int), np.broadcast(x, y, z).shape)


def as_paint(b):
    if isinstance(b, Paint):
        return b
    if isinstance(b, dict):
        return Mix(b)
    return b


class Fam:
    """A material family: .block .slab .stairs .wall .fence. Every attribute can be any paint."""

    def __init__(self, block, slab=None, stairs=None, wall=None, fence=None, sub=None):
        from .states import db
        if slab is None or stairs is None:
            base = block if isinstance(block, str) else list(block.blocks if isinstance(block, Paint) else block)[0]
            n = base if ':' in base else 'minecraft:' + base
            cand = [n, n[:-1] if n.endswith('s') else n, n.replace('_planks', ''), n.replace('_block', ''),
                    n.replace('_wood', ''), n.replace('_log', '')]

            def find(suf):
                for c in cand:
                    if db.props(c + suf) is not None:
                        return c + suf
                return None
            slab = slab or find('_slab')
            stairs = stairs or find('_stairs')
            wall = wall or find('_wall')
            fence = fence or find('_fence')
        self.block, self.slab, self.stairs, self.wall, self.fence = block, slab, stairs, wall, fence
        self.sub = sub or block      # what is under the walked surface


def fam(b):
    return b if isinstance(b, Fam) else Fam(b)
