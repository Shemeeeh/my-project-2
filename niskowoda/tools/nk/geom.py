"""Matrices, box faces, coplanar and connectivity tests. Kit axes: +Y up, model faces -Z, +X = its right hand."""
import numpy as np

FACES = ('north', 'south', 'east', 'west', 'up', 'down')
#        normal, u direction, v direction, u axis, v axis   (seen from outside, texture upright)
FACE = {
    'north': ((0, 0, -1), (-1, 0, 0), (0, -1, 0), 0, 1),
    'south': ((0, 0, 1), (1, 0, 0), (0, -1, 0), 0, 1),
    'east': ((1, 0, 0), (0, 0, -1), (0, -1, 0), 2, 1),
    'west': ((-1, 0, 0), (0, 0, 1), (0, -1, 0), 2, 1),
    'up': ((0, 1, 0), (1, 0, 0), (0, 0, 1), 0, 2),
    'down': ((0, -1, 0), (1, 0, 0), (0, 0, -1), 0, 2),
}
FACE = {k: tuple(np.array(x, float) if isinstance(x, tuple) else x for x in v) for k, v in FACE.items()}


def rot3(r):
    """Euler degrees -> 3x3, matrix = Rz * Ry * Rx."""
    x, y, z = np.radians(np.asarray(r, float))
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
                     [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
                     [-sy, cy * sx, cy * cx]])


def euler(R):
    """3x3 -> Euler degrees in the same order."""
    y = np.arcsin(np.clip(-R[2, 0], -1, 1))
    if abs(R[2, 0]) < 0.99999:
        x, z = np.arctan2(R[2, 1], R[2, 2]), np.arctan2(R[1, 0], R[0, 0])
    else:
        x, z = 0.0, np.arctan2(-R[0, 1], R[1, 1])
    return np.degrees([x, y, z])


def about(pivot, rot=(0, 0, 0), pos=(0, 0, 0), scale=(1, 1, 1)):
    """T(pivot + pos) * R * S * T(-pivot) as 4x4."""
    M = np.eye(4)
    p = np.asarray(pivot, float)
    M[:3, :3] = rot3(rot) * np.asarray(scale, float)
    M[:3, 3] = p + np.asarray(pos, float) - M[:3, :3] @ p
    return M


def face_rect(name, lo, hi):
    """origin (u=0, v=0 corner), full u vector, full v vector, normal."""
    n, du, dv, ua, va = FACE[name]
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    s = hi - lo
    mid = lo + s / 2
    o = mid + n * s / 2 - du * s / 2 - dv * s / 2
    return o, du * s, dv * s, n


def texels(s):
    """Face side length in units -> (texels reserved, texels shown). Density stays 1 texel per unit.

    Near-integers (cubes inflated a hair) snap. Otherwise the visible window is centred on the reserved texels,
    so a 0.5 wide strip shows half a texel and a 3.5 wide one trims both edge texels evenly.
    """
    r = round(s)
    if r >= 1 and abs(s - r) <= 0.2 and (r == 1 or abs(s - r) / r <= 0.07):
        return r, float(r)
    n = int(np.ceil(s - 1e-6))
    return max(n, 1), float(s)


def world_faces(M, lo, hi):
    """Six faces of a transformed box: dict name -> (origin, uvec, vvec, normal) in world space."""
    out = {}
    for f in FACES:
        o, u, v, n = face_rect(f, lo, hi)
        out[f] = (M[:3, :3] @ o + M[:3, 3], M[:3, :3] @ u, M[:3, :3] @ v, M[:3, :3] @ n)
    return out


def coplanar(items, boxes=None, eps=0.012, min_area=0.4):
    """Pairs of faces of different cubes that lie in one plane, look the same way, overlap and are visible.

    items: list of (M, lo, hi, faces) ; returns [(i, face, j, face, area)].
    """
    O, U, V, N, who = [], [], [], [], []
    for i, (M, lo, hi, faces) in enumerate(items):
        wf = world_faces(M, lo, hi)
        for f in faces:
            o, u, v, n = wf[f]
            if np.linalg.norm(u) < 0.05 or np.linalg.norm(v) < 0.05:
                continue
            O.append(o), U.append(u), V.append(v), N.append(n / (np.linalg.norm(n) + 1e-9)), who.append((i, f))
    if not O:
        return []
    O, U, V, N = map(np.array, (O, U, V, N))
    idx = np.array([w[0] for w in who])
    d = (O * N).sum(1)
    dots = N @ N.T
    cand = np.argwhere(np.triu((dots > 0.9995) & (np.abs(d[:, None] - d[None]) < eps * 3) & (idx[:, None] != idx[None]), 1))
    g = (np.arange(8) + 0.5) / 8
    gu, gv = [x.ravel() for x in np.meshgrid(g, g)]
    out = []
    for a, b in cand:
        area = [np.linalg.norm(U[k]) * np.linalg.norm(V[k]) for k in (a, b)]
        if area[1] < area[0]:
            a, b = b, a
        P = O[a] + gu[:, None] * U[a] + gv[:, None] * V[a]
        if abs(((P - O[b]) @ N[b])).max() > eps:
            continue
        q = P - O[b]
        s, t = q @ U[b] / (U[b] @ U[b]), q @ V[b] / (V[b] @ V[b])
        ok = (s > 0.002) & (s < 0.998) & (t > 0.002) & (t < 0.998)
        if boxes is not None and ok.any():
            w, _ = boxes.inside(P + N[a] * 0.05, -1, -1, 0, 1.0)
            ok &= w == 0
        ar = ok.mean() * min(area)
        if ar >= min_area:
            out.append((who[a][0], who[a][1], who[b][0], who[b][1], round(float(ar), 2)))
    return out


def obb_gap(A, B):
    """Largest separating distance between two boxes (<=0 when they touch). Each is (M, lo, hi)."""
    def parts(X):
        M, lo, hi = X
        c = (np.asarray(lo) + hi) / 2
        return M[:3, :3] @ c + M[:3, 3], M[:3, :3], (np.asarray(hi) - lo) / 2
    ca, Ra, ea = parts(A)
    cb, Rb, eb = parts(B)
    axes = [Ra[:, i] for i in range(3)] + [Rb[:, i] for i in range(3)]
    axes += [np.cross(Ra[:, i], Rb[:, j]) for i in range(3) for j in range(3)]
    best = -1e9
    for x in axes:
        l = np.linalg.norm(x)
        if l < 1e-6:
            continue
        x = x / l
        g = abs(x @ (cb - ca)) - np.abs(Ra.T @ x) @ ea - np.abs(Rb.T @ x) @ eb
        best = max(best, g)
    return best
