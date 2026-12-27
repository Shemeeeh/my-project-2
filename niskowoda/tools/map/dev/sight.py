#!/usr/bin/env python3
"""Where do long views come from? dev/sight.py falochron|kanal [min length]. Prints the channels: groups of long sight
lines and where they cross x = -90, -80, ... (z of the ray)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from collections import Counter
from nkmap import X0, Y0, Z0, native, io
from nkmap.layout import *
from validate import cell, DATA
name, lim = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 60
y, z0, z1 = (FALO, FZ0, FZ1) if name.startswith('f') else (KANAL, KZ0, KZ1)
w = io.read_arena(os.path.join(DATA, 'arena.bin.gz'))
g = native.halfgrid(w.a, w.pal.bits())
f = native.freemask(g, 2, 5)
pts = np.array([(x + .5, y, z + .5) for x in range(-97, 98, 2) for z in range(z0 + 1, z1, 2)
                if (lambda c: f[c[1], c[2], c[0]] and not f[c[1] - 1, c[2], c[0]])(cell((x + .5, y, z + .5), 2))])
A, B = np.triu_indices(len(pts), 1)
to = lambda p, h: (p + [0, h, 0] - [X0, Y0, Z0]) * 2
d = np.linalg.norm(pts[A] - pts[B], axis=1)
m = d > lim
A, B, d = A[m], B[m], d[m]
v = native.los(g, to(pts[A], 1.7), to(pts[B], 1.2))
A, B, d = A[v], B[v], d[v]
print(len(d), 'pairs over', lim)
c = Counter()
ex = {}
for a, b, q in zip(pts[A], pts[B], d):
    if a[0] > b[0]:
        a, b = b, a
    if a[0] + b[0] > 0.1:
        a, b = np.array([-b[0], b[1], b[2]]), np.array([-a[0], a[1], a[2]])
    k = (int(a[0] // 8 * 8), int(a[2] // 5 * 5), int(b[0] // 8 * 8), int(b[2] // 5 * 5))
    c[k] += 1
    ex[k] = (a, b)
for k, n in c.most_common(18):
    a, b = ex[k]
    xs = np.arange(np.ceil(a[0] / 10) * 10, b[0], 10)
    zs = a[2] + (b[2] - a[2]) * (xs - a[0]) / (b[0] - a[0])
    print(f'{n:5d}  {a[0]:.0f},{a[2]:.0f} -> {b[0]:.0f},{b[2]:.0f}  ' + ' '.join(f'{int(x)}:{z:.0f}' for x, z in zip(xs, zs)))
