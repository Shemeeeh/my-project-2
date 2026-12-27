#!/usr/bin/env python3
"""Build the arena: python3 tools/map/build.py                 the real thing: writes src/main/resources/.../arena
                 python3 tools/map/build.py --mine rynek    while you work on one zone: writes /tmp/nk/map/rynek.bin.gz only
Runs every zone (west half), mirrors, runs `decorate`, connects fences and stairs, writes arena.bin.gz + markers.json."""
import argparse, importlib, os, shutil, sys, time, types, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nkmap import World, X0, Y0, Z0, X1, Y1, Z1, SX, SY, SZ
from nkmap.connect import connect
from nkmap.states import RES
from nkmap import io as arena_io

OUT = os.path.join(RES, 'data', 'niskowoda', 'arena')


GOOD = os.path.join(os.environ.get('XDG_CACHE_HOME', os.path.expanduser('~/.cache')), 'nkmap', 'good')   # last version of each zone that built
broken = []


def last_good(n, why):
    """Somebody else's zone is half finished right now: use its last version that worked, so everyone can keep building."""
    p = os.path.join(GOOD, n + '.py')
    print(f'  ! zone {n} is broken: {type(why).__name__}: {why}' + (' -> using its last good version' if os.path.exists(p) else ' -> left out'))
    broken.append(n)
    if not os.path.exists(p):
        return None
    m = types.ModuleType('zones.' + n)
    exec(compile(open(p).read(), p, 'exec'), m.__dict__)
    return m


def load_zones(only=None, mine=None):
    mods = []
    for f in sorted(os.listdir(os.path.join(HERE, 'zones'))):
        if f.endswith('.py') and not f.startswith('_'):
            n = f[:-3]
            if only and n not in only:
                continue
            try:
                m = importlib.import_module('zones.' + n)
                m.ORDER, m.BOUNDS, m.build
            except Exception as e:
                if n == mine:
                    raise
                m = last_good(n, e)
            if m:
                mods.append(m)
    return sorted(mods, key=lambda m: m.ORDER)


def run(w, m, fn, bounds, seed, mine):
    """Run one zone function; if it throws, undo it and run the last good version."""
    n = m.__name__[6:]
    before = w.a.copy()
    try:
        getattr(m, fn)(w.view(bounds, m.__name__), np.random.default_rng(seed))
    except Exception as e:
        if n == mine or n in broken:
            raise
        w.a[...] = before
        m = last_good(n, e)
        if m and hasattr(m, fn):
            getattr(m, fn)(w.view(bounds, m.__name__), np.random.default_rng(seed))
    return before


def west(b):
    return (b[0], b[1], b[2], min(b[3], -1), b[4], b[5])


def boxes(m):
    b = m.BOUNDS
    return [tuple(b)] if np.isscalar(b[0]) else [tuple(q) for q in b]


def build_world(only=None, verbose=True, mine=None):
    t0 = time.time()
    w = World()
    mods = load_zones(only, mine)
    for m in mods:
        t = time.time()
        run(w, m, 'build', [west(b) for b in boxes(m)], zlib.crc32(m.__name__.encode()), mine)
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
            bs = boxes(m)
            both = bs + [(-1 - b[3], b[1], b[2], -1 - b[0], b[4], b[5]) for b in bs]
            before = run(w, m, 'decorate', both, zlib.crc32(m.__name__.encode()) + 1, mine)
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
    ap.add_argument('--mine', metavar='ZONE', help='private build of everything for the author of this zone; never touches the shipped files')
    ap.add_argument('--zones', help='comma separated, only these, nothing around them')
    ap.add_argument('--out')
    ap.add_argument('--no-markers', action='store_true')
    a = ap.parse_args()
    t0 = time.time()
    if not a.out:
        name = a.mine or (a.zones and a.zones.replace(',', '_'))
        a.out = f'/tmp/nk/map/{name}.bin.gz' if name else os.path.join(OUT, 'arena.bin.gz')
    w = build_world(a.zones.split(',') if a.zones else None, mine=a.mine)
    ok = check(w)
    if ok and not a.zones:                                     # remember the sources that worked
        os.makedirs(GOOD, exist_ok=True)
        for f in os.listdir(os.path.join(HERE, 'zones')):
            if f.endswith('.py') and f[:-3] not in broken:
                shutil.copyfile(os.path.join(HERE, 'zones', f), os.path.join(GOOD, f))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    n = arena_io.write_arena(w, a.out)
    print(f'  wrote {a.out} ({n / 1e6:.1f} MB raw, {os.path.getsize(a.out) / 1e6:.2f} MB)')
    if not a.no_markers and not a.zones and not a.mine:
        from nkmap import markers
        markers.write(w, OUT)
    if a.mine:
        me = os.path.relpath(HERE)
        print(f'  look:  python3 {me}/render.py persp <camera> --arena {a.out} --out <your folder>\n  check: python3 {me}/validate.py --quick --arena {a.out}')
    ok = ok and not broken
    print(f'build: {"OK" if ok else "FAILED" + (" (broken zones: " + ", ".join(broken) + ")" if broken else "")} in {time.time() - t0:.1f} s')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
