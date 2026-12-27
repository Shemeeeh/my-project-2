#!/usr/bin/env python3
"""Build the arena: python3 tools/map/build.py [--zones a,b] [--out FILE] [--no-markers]
Runs every zone (west half), mirrors, runs `decorate`, connects fences and stairs, writes arena.bin.gz + markers.json."""
import argparse, importlib, inspect, os, sys, time, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nkmap import World, X0, Y0, Z0, X1, Y1, Z1, SX, SY, SZ
from nkmap.connect import connect
from nkmap.states import RES
from nkmap import io as arena_io

OUT = os.path.join(RES, 'data', 'niskowoda', 'arena')


def load_zones(only=None):
    mods = []
    for f in sorted(os.listdir(os.path.join(HERE, 'zones'))):
        if f.endswith('.py') and not f.startswith('_'):
            n = f[:-3]
            if only and n not in only:
                continue
            mods.append(importlib.import_module('zones.' + n))
    return sorted(mods, key=lambda m: m.ORDER)


def west(b):
    return (b[0], b[1], b[2], min(b[3], -1), b[4], b[5])


def boxes(m):
    b = m.BOUNDS
    return [tuple(b)] if np.isscalar(b[0]) else [tuple(q) for q in b]


def build_world(only=None, verbose=True):
    t0 = time.time()
    w = World()
    mods = load_zones(only)
    for m in mods:
        t = time.time()
        rng = np.random.default_rng(zlib.crc32(m.__name__.encode()))
        m.build(w.view([west(b) for b in boxes(m)], m.__name__), rng)
        if verbose:
            print(f'  {m.__name__[6:]:<10} {time.time() - t:5.1f} s')
    w.mirror()
    # asymmetric dressing: may never change what blocks players or shots, except inside declared ASYMMETRIC boxes
    free = np.zeros((SY, SZ, SX), bool)
    for m in mods:
        for x0, y0, z0, x1, y1, z1 in getattr(m, 'ASYMMETRIC', []):
            free[y0 - Y0:y1 - Y0 + 1, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1] = True
    w.asymmetric = free
    for m in mods:
        if hasattr(m, 'decorate'):
            t = time.time()
            before = w.a.copy()
            bs = boxes(m)
            both = bs + [(-1 - b[3], b[1], b[2], -1 - b[0], b[4], b[5]) for b in bs]
            m.decorate(w.view(both, m.__name__), np.random.default_rng(zlib.crc32(m.__name__.encode()) + 1))
            bits = w.pal.bits()
            bad = (bits[w.a] != bits[before]) & ~free
            n = int(bad.sum())
            if n:
                w.a[bad] = before[bad]
                y, z, x = (int(q[0]) for q in np.nonzero(bad))
                print(f'  ! {m.NAME}.decorate changed collision in {n} blocks; undone. First at {x + X0},{y + Y0},{z + Z0}')
            if verbose:
                print(f'  {m.NAME:<10} {time.time() - t:5.1f} s (decorate)')
    c = connect(w)
    w.compact()
    if verbose:
        print(f'  connected {c}, palette {len(w.pal.names)}, {time.time() - t0:.1f} s')
    return w


def check(w):
    """Quick sanity checks that make the build fail loudly; validate.py does the gameplay checks."""
    from nkmap.states import db
    ok = True
    unknown = sorted({n for n in w.pal.names if db.props(n) is None})
    if unknown:
        print('  ! blocks missing from blocks.json:', ', '.join(unknown))
    bits = w.pal.bits()[w.a]
    m = bits.copy()
    flip = np.zeros(512, np.uint16)
    for b in range(512):
        flip[b] = (b & 256) | sum(1 << (k ^ 1) for k in range(8) if b >> k & 1)
    bad = (flip[m[:, :, ::-1]] != m) & ~w.asymmetric & ~w.asymmetric[:, :, ::-1]
    if bad.any():
        y, z, x = np.nonzero(bad)
        print(f'  ! collision is not symmetric in {len(y)} blocks, first at {x[0] + X0},{y[0] + Y0},{z[0] + Z0}: {w.get(int(x[0] + X0), int(y[0] + Y0), int(z[0] + Z0))}')
        ok = False
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--zones', help='comma separated, only these (for quick looks; do not ship)')
    ap.add_argument('--out', default=os.path.join(OUT, 'arena.bin.gz'))
    ap.add_argument('--no-markers', action='store_true')
    a = ap.parse_args()
    t0 = time.time()
    w = build_world(a.zones.split(',') if a.zones else None)
    ok = check(w)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    n = arena_io.write_arena(w, a.out)
    print(f'  wrote {a.out} ({n / 1e6:.1f} MB raw, {os.path.getsize(a.out) / 1e6:.2f} MB)')
    if not a.no_markers and not a.zones:
        from nkmap import markers
        markers.write(w, OUT)
    print(f'build: {"OK" if ok else "FAILED"} in {time.time() - t0:.1f} s')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
