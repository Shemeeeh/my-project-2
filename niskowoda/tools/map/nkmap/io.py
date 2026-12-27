"""arena.bin.gz, see DEV.md section 5."""
import gzip, os, struct
import numpy as np
from .world import World, X0, Y0, Z0, SX, SY, SZ


def _utf(s):
    b = s.encode('utf-8')
    return struct.pack('>H', len(b)) + b


def write_arena(w, path, level=6):
    head = b'NKA1' + struct.pack('>6i', X0, Y0, Z0, SX, SY, SZ)
    pal = [w.pal.text(i) for i in range(len(w.pal.names))]
    head += struct.pack('>i', len(pal)) + b''.join(_utf(s) for s in pal)
    bios = w.biomes or ['minecraft:beach']
    head += struct.pack('>i', len(bios)) + b''.join(_utf(s) for s in bios)
    raw = head + w.bio.tobytes() + w.a.astype('>u2').tobytes()
    tmp = f'{path}.{os.getpid()}.tmp'
    with open(tmp, 'wb') as f:         # mtime=0: same world -> same bytes, so git shows real changes only
        with gzip.GzipFile(filename='', mode='wb', fileobj=f, compresslevel=level, mtime=0) as g:
            g.write(raw)
    os.replace(tmp, path)
    return len(raw)


def read_arena(path):
    d = gzip.open(path, 'rb').read()
    assert d[:4] == b'NKA1'
    p = 4
    x0, y0, z0, sx, sy, sz = struct.unpack_from('>6i', d, p)
    assert (x0, y0, z0, sx, sy, sz) == (X0, Y0, Z0, SX, SY, SZ)
    p += 24
    w = World()

    def strings(p):
        n, = struct.unpack_from('>i', d, p)
        p += 4
        out = []
        for _ in range(n):
            k, = struct.unpack_from('>H', d, p)
            out.append(d[p + 2:p + 2 + k].decode())
            p += 2 + k
        return out, p
    pal, p = strings(p)
    w.biomes, p = strings(p)
    w.bio = np.frombuffer(d, np.uint8, sx * sz, p).reshape(sz, sx).copy()
    p += sx * sz
    a = np.frombuffer(d, '>u2', sx * sy * sz, p).reshape(sy, sz, sx)
    ids = np.array([w.pal.add(*_split(s)) for s in pal], np.uint16)
    w.a = ids[a]
    return w


def _split(s):
    from .states import db
    n, p, _ = db.parse(s)
    return n, p, False
