"""Halted wave and the seabed outside the playable area. Scenery only: nobody can stand here (y < 44 kills)."""
import numpy as np
from nkmap import noise, Mix, Grad
from nkmap.palette import P

NAME = 'fala'
BOUNDS = (-168, 32, -120, -1, 143, 119)
ORDER = 0
BIOME = 'fala'


def sdf(X, Z, r=26):
    """Signed distance to the rounded rectangle that the wave surrounds (positive = inside the water)."""
    qx = np.abs(X + 0.5) - (147 - r)
    qz = np.abs(Z + 0.5 + 2) - (76 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r


def front(X, Y, Z):
    """How far the water stands forward (+) or back (-) at this height: a hollow face with a curling crest."""
    t = (Y - 34) / 74.0
    n = noise.fbm(X, Y * 0.6, Z, 26, 3, 5) - 0.5
    return -3.0 * np.sin(np.clip(t, 0, 1) * np.pi) * 1.2 + 5.0 * np.clip((t - 0.80) / 0.2, 0, 1) ** 2 + n * 5


def build(w, rng):
    # seabed
    w.terrain(-168, -120, -1, 119, lambda X, Z: 36.5 + 5 * (noise.fbm(X, 0, Z, 22, 3, 3) - .4) + 2 * noise.fbm(X, 9, Z, 6, 2, 4),
              [(2, P['dno']), (None, 'stone')])
    top = lambda X, Z: 108 + 7 * noise.fbm(X, 0, Z, 18, 2, 6) + np.clip(sdf(X, Z), 0, 30) * 0.18
    water = Grad(['dark_prismarine', 'dark_prismarine', 'cyan_terracotta', 'prismarine_bricks', 'light_blue_terracotta', 'packed_ice', 'packed_ice', 'snow_block'], 36, 113, 'y', .16, 11, 7)
    w.put((-168, 33, -120, -1, 126, 119), lambda X, Y, Z: (sdf(X, Z) + front(X, Y, Z) > 0) & (Y < top(X, Z)), water)
