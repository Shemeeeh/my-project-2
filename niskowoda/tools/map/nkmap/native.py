"""Builds native.c once into a cache folder and wraps it. Needs gcc or clang; only previews and the validator use it."""
import ctypes as C, hashlib, os, subprocess, shutil, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.environ.get('XDG_CACHE_HOME', os.path.expanduser('~/.cache')), 'nkmap')


def _lib():
    src = os.path.join(HERE, 'native.c')
    h = hashlib.sha1(open(src, 'rb').read()).hexdigest()[:12]
    so = os.path.join(CACHE, f'native-{h}.so')
    if not os.path.exists(so):
        os.makedirs(CACHE, exist_ok=True)
        cc = shutil.which('gcc') or shutil.which('clang') or shutil.which('cc')
        if not cc:
            raise RuntimeError('previews and validate need gcc or clang')
        tmp = tempfile.mktemp(suffix='.so', dir=CACHE)
        subprocess.check_call([cc, '-O3', '-march=native', '-ffast-math', '-fno-finite-math-only', '-fopenmp', '-shared', '-fPIC', '-w', src, '-o', tmp, '-lm'])
        os.replace(tmp, so)
    return C.CDLL(so)


lib = _lib()


def ptr(a):
    return a.ctypes.data_as(C.c_void_p)


class Quad(C.Structure):
    _fields_ = [('o', C.c_float * 3), ('u', C.c_float * 3), ('v', C.c_float * 3), ('n', C.c_float * 3), ('t0', C.c_float * 2),
                ('tu', C.c_float * 2), ('tv', C.c_float * 2), ('uu', C.c_float), ('vv', C.c_float), ('tint', C.c_float * 3),
                ('tex', C.c_int32), ('shade', C.c_int32)]


QUAD = np.dtype([('o', 'f4', 3), ('u', 'f4', 3), ('v', 'f4', 3), ('n', 'f4', 3), ('t0', 'f4', 2), ('tu', 'f4', 2), ('tv', 'f4', 2),
                 ('uu', 'f4'), ('vv', 'f4'), ('tint', 'f4', 3), ('tex', 'i4'), ('shade', 'i4')])
MODEL = np.dtype([('kind', 'i4'), ('start', 'i4'), ('count', 'i4'), ('alpha', 'i4')])


class Scene(C.Structure):
    _fields_ = [(k, C.c_int32) for k in ('sx', 'sy', 'sz', 'x0', 'y0', 'z0')] + \
               [(k, C.c_void_p) for k in ('a', 'vstart', 'vcount', 'm', 'q', 'tex', 'op', 'sky', 'blk')] + \
               [('sky_top', C.c_float * 3), ('sky_hor', C.c_float * 3), ('fog', C.c_float * 3), ('fog0', C.c_float), ('fog1', C.c_float),
                ('bright', C.c_float), ('ambient', C.c_float), ('sun', C.c_float * 3), ('sun_amt', C.c_float), ('nbox', C.c_int32), ('box', C.c_void_p)]


def light(op, emit):
    sy, sz, sx = op.shape
    op, emit = np.ascontiguousarray(op, np.uint8), np.ascontiguousarray(emit, np.uint8)
    sky, blk = np.zeros(op.shape, np.uint8), np.zeros(op.shape, np.uint8)
    lib.light(sx, sy, sz, ptr(op), ptr(emit), ptr(sky), ptr(blk))
    return sky, blk


def halfgrid(a, bits):
    sy, sz, sx = a.shape
    g = np.zeros((2 * sy, 2 * sz, 2 * sx), np.uint8)
    a, bits = np.ascontiguousarray(a, np.uint16), np.ascontiguousarray(bits, np.uint16)
    lib.halfgrid(sx, sy, sz, ptr(a), ptr(bits), ptr(g))
    return g


def freemask(g, w, h):
    Y, Z, X = g.shape
    f = np.zeros_like(g)
    lib.freemask(X, Y, Z, ptr(g), w, h, ptr(f))
    return f


def flood(f, seeds, step=2, kill_y=-1):
    """-> nodes[n,3] (x,y,z half cells), edges[m,2], cost[m], indices of nodes one step away from a deadly fall"""
    Y, Z, X = f.shape
    s = np.ascontiguousarray(np.asarray(seeds, np.int32).reshape(-1, 3))
    pn, pe, pc, pd = C.c_void_p(), C.c_void_p(), C.c_void_p(), C.c_void_p()
    ne, nd = C.c_long(), C.c_long()
    lib.flood.restype = C.c_long
    n = lib.flood(X, Y, Z, ptr(f), step, kill_y, len(s), ptr(s), C.byref(pn), C.byref(pe), C.byref(pc), C.byref(ne), C.byref(nd), C.byref(pd))

    def take(p, count, dt):
        r = np.frombuffer((C.c_char * (count * np.dtype(dt).itemsize)).from_address(p.value), dt).copy() if count else np.zeros(0, dt)
        lib.freeptr(p)
        return r
    return (take(pn, n * 3, np.int32).reshape(-1, 3), take(pe, ne.value * 2, np.int32).reshape(-1, 2),
            take(pc, ne.value, np.float32), take(pd, nd.value, np.int32))


def los(g, p0, p1):
    """p0, p1: [n,3] in half cells (x,y,z)"""
    Y, Z, X = g.shape
    seg = np.ascontiguousarray(np.hstack([p0, p1]).astype(np.float32))
    out = np.zeros(len(seg), np.uint8)
    lib.los(X, Y, Z, ptr(g), C.c_long(len(seg)), ptr(seg), ptr(out))
    return out.astype(bool)
