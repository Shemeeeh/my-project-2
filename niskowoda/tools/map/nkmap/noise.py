"""Seeded, coherent noise. Everything takes world coordinates (arrays), so neighbouring zones match at their seams."""
import numpy as np


def _hash(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647
         + np.asarray(seed, dtype=np.int64) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 2246822519) & 0xFFFFFFFF
    return (h ^ (h >> 15)) & 0xFFFFFFFF


def white(x, y, z, seed=0):
    """0..1, no coherence, same value for the same voxel every time."""
    x, y, z = np.broadcast_arrays(np.asarray(x), np.asarray(y), np.asarray(z))
    return _hash(np.floor(x), np.floor(y), np.floor(z), seed) / 4294967295.0


def value(x, y, z, scale=8, seed=0):
    """Smooth value noise, 0..1. scale = size of a blob in blocks."""
    x, y, z = (np.asarray(q, dtype=np.float32) / scale for q in (x, y, z))
    ix, iy, iz = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = (f * f * (3 - 2 * f) for f in (fx, fy, fz))
    ix, iy, iz = (i.astype(np.int64) for i in (ix, iy, iz))
    out = 0
    for dx in (0, 1):
        wx = fx if dx else 1 - fx
        for dy in (0, 1):
            wy = fy if dy else 1 - fy
            for dz in (0, 1):
                wz = fz if dz else 1 - fz
                out = out + wx * wy * wz * (_hash(ix + dx, iy + dy, iz + dz, seed) / 4294967295.0)
    return out


def fbm(x, y, z, scale=12, octaves=3, seed=0, stretch=(1, 1, 1)):
    """Fractal noise, roughly 0..1 with mean 0.5. stretch > 1 makes blobs longer on that axis."""
    x, y, z = (np.asarray(q, dtype=np.float32) / s for q, s in zip((x, y, z), stretch))
    tot, amp, norm = 0, 1.0, 0
    for o in range(octaves):
        tot = tot + amp * value(x, y, z, scale / 2 ** o, seed + 101 * o)
        norm += amp
        amp *= 0.5
    v = tot / norm
    return np.clip((v - 0.5) * 1.6 + 0.5, 0, 1)


def ridge(x, y, z, scale=12, seed=0):
    """Thin bright lines (cracks, veins): 1 on the line, falling to 0."""
    return 1 - np.abs(2 * fbm(x, y, z, scale, 2, seed) - 1)


def cells(x, z, size=6, seed=0, jitter=0.8):
    """2D Voronoi: -> (cell id 0..1 random per cell, distance to nearest centre, distance to the border)."""
    x, z = np.broadcast_arrays(np.asarray(x, dtype=np.float32), np.asarray(z, dtype=np.float32))
    gx, gz = np.floor(x / size).astype(np.int64), np.floor(z / size).astype(np.int64)
    d1 = np.full(x.shape, 1e9, np.float32)
    d2 = d1.copy()
    cid = np.zeros(x.shape, np.float32)
    zero = np.zeros_like(gx)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            cx, cz = gx + dx, gz + dz
            jx = _hash(cx, zero, cz, seed) / 4294967295.0
            jz = _hash(cx, zero + 1, cz, seed) / 4294967295.0
            px = (cx + 0.5 + (jx - 0.5) * jitter) * size
            pz = (cz + 0.5 + (jz - 0.5) * jitter) * size
            d = np.hypot(x - px, z - pz)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            cid = np.where(near, _hash(cx, zero + 2, cz, seed) / 4294967295.0, cid)
            d1 = np.where(near, d, d1)
    return cid, d1, d2 - d1
