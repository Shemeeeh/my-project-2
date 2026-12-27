"""Final pass: fence / pane / wall connections and stair corners, exactly as vanilla neighbour updates would set them.
A state written with an explicit shape= or side property is left alone."""
import numpy as np
from .states import db

KIND = {'stairs': 1, 'wall': 2, 'fence': 3, 'pane': 4, 'fence_gate': 5}
FACES = ['north', 'south', 'west', 'east']
OFF = {'north': (0, -1, 0), 'south': (0, 1, 0), 'west': (0, 0, -1), 'east': (0, 0, 1)}   # y z x
FI = {'north': 0, 'east': 1, 'south': 2, 'west': 3}                                       # clockwise
SHAPES = ['straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right']
EXC = ('pumpkin', 'melon', 'barrier', 'shulker_box', 'jack_o_lantern', 'leaves')
POST_OVERRIDE = ('torch', 'sign', 'banner', 'pressure_plate', 'tripwire')


def _face(boxes, side):
    """16x16 raster of the part of a block face that is touched by its collision boxes."""
    g = np.zeros((16, 16), bool)
    for b in boxes:
        x0, y0, z0, x1, y1, z1 = (int(round(v)) for v in b)
        if side == 'down' and y0 <= 0:
            g[z0:z1, x0:x1] = True
        elif side == 'north' and z0 <= 0:
            g[y0:y1, x0:x1] = True
        elif side == 'south' and z1 >= 16:
            g[y0:y1, x0:x1] = True
        elif side == 'west' and x0 <= 0:
            g[y0:y1, z0:z1] = True
        elif side == 'east' and x1 >= 16:
            g[y0:y1, z0:z1] = True
    return g


def connect(w):
    a, pal = w.a, w.pal
    n = len(pal.names)
    kind = np.array([KIND.get(db.kind(x), 0) for x in pal.names], np.uint8)
    locked = np.array(pal.locked, bool)
    facing = np.array([FI.get(p.get('facing'), 0) for p in pal.props], np.int8)
    half = np.array([p.get('half') == 'top' for p in pal.props], np.int8)
    exc = np.array([any(e in x for e in EXC) or db.kind(x) == 'leaves' for x in pal.names], bool)
    override = np.array([x.endswith(POST_OVERRIDE) for x in pal.names], bool)
    nether = np.array([x == 'minecraft:nether_brick_fence' for x in pal.names], bool)
    infos = [pal.info(i)[0] for i in range(n)]
    sturdy = {f: np.array([_face(b, f).all() for b in infos], bool) & ~exc for f in FACES}
    down = [_face(b, 'down') for b in infos]
    cov = {'post': np.array([g[7:9, 7:9].all() for g in down], bool),
           'north': np.array([g[0:9, 7:9].all() for g in down], bool),
           'south': np.array([g[7:16, 7:9].all() for g in down], bool),
           'west': np.array([g[7:9, 0:9].all() for g in down], bool),
           'east': np.array([g[7:9, 7:16].all() for g in down], bool)}

    pad = np.pad(a, 1)      # zero = air
    K = kind[a]
    counts = {}

    def nb(idx, d):
        return pad[idx[0] + 1 + d[0], idx[1] + 1 + d[1], idx[2] + 1 + d[2]]

    out = {}

    # stairs ---------------------------------------------------------------------------------------------------
    idx = np.nonzero(K == 1)
    if len(idx[0]):
        me = a[idx]
        f, h = facing[me].astype(int), half[me]
        dz, dx = np.array([-1, 0, 1, 0]), np.array([0, 1, 0, -1])

        def at(fdir):
            return pad[idx[0] + 1, idx[1] + 1 + dz[fdir % 4], idx[2] + 1 + dx[fdir % 4]]

        def can(fdir):
            o = at(fdir)
            return ~((kind[o] == 1) & (facing[o] == f) & (half[o] == h))
        shape = np.zeros(len(me), int)
        front = at(f)
        ff = facing[front].astype(int)
        c1 = (kind[front] == 1) & (half[front] == h) & ((ff - f) % 2 == 1) & can(ff + 2)
        back = at(f + 2)
        bf = facing[back].astype(int)
        c2 = (kind[back] == 1) & (half[back] == h) & ((bf - f) % 2 == 1) & can(bf)
        shape = np.where(c2, np.where((bf - f) % 4 == 3, 1, 2), shape)
        shape = np.where(c1, np.where((ff - f) % 4 == 3, 3, 4), shape)
        shape = np.where(locked[me], -1, shape)
        out[1] = (idx, me, shape)
        counts['stair corners'] = int((shape > 0).sum())

    # fences and panes -----------------------------------------------------------------------------------------
    for k in (3, 4):
        idx = np.nonzero(K == k)
        if not len(idx[0]):
            continue
        me = a[idx]
        code = np.zeros(len(me), int)
        for i, d in enumerate(FACES):
            o = nb(idx, OFF[d])
            opp = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[d]
            c = sturdy[opp][o]
            if k == 3:
                axis = (facing[o] % 2 == 1) if d in ('north', 'south') else (facing[o] % 2 == 0)
                c = c | ((kind[o] == 3) & (nether[o] == nether[me])) | ((kind[o] == 5) & axis)
            else:
                c = c | (kind[o] == 4) | (kind[o] == 2)
            code += c.astype(int) << i
        out[k] = (idx, me, np.where(locked[me], -1, code))
        counts['fences' if k == 3 else 'panes'] = len(me)

    # walls, top layer first because posts and tall sides depend on the block above -------------------------------
    idx = np.nonzero(K == 2)
    if len(idx[0]):
        order = np.argsort(-idx[0], kind='stable')
        idx = tuple(q[order] for q in idx)
        me = a[idx]
        side = np.zeros((4, len(me)), np.int8)          # 0 none 1 low 2 tall
        for i, d in enumerate(FACES):
            o = nb(idx, OFF[d])
            opp = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[d]
            axis = (facing[o] % 2 == 1) if d in ('north', 'south') else (facing[o] % 2 == 0)
            side[i] = sturdy[opp][o] | (kind[o] == 2) | (kind[o] == 4) | ((kind[o] == 5) & axis)
        up = np.zeros(len(me), bool)
        wall_up = np.zeros(pad.shape, bool)
        wall_side = np.zeros((4,) + pad.shape, np.int8)
        ys = idx[0]
        for y in np.unique(ys)[::-1]:
            s = np.nonzero(ys == y)[0]
            p = (np.full(len(s), y + 2), idx[1][s] + 1, idx[2][s] + 1)
            ab = pad[p]
            aw = kind[ab] == 2
            au = wall_up[p]
            asd = [wall_side[(i,) + p] > 0 for i in range(4)]
            for i, d in enumerate(FACES):
                c = np.where(aw, asd[i], cov[d][ab])
                side[i, s] = np.where(side[i, s] > 0, np.where(c, 2, 1), 0)
            N, S, W_, E = (side[i, s] for i in range(4))
            corner = ((N == 0) & (S == 0) & (W_ == 0) & (E == 0)) | ((N == 0) != (S == 0)) | ((W_ == 0) != (E == 0))
            high = ((N == 2) & (S == 2)) | ((E == 2) & (W_ == 2))
            post = np.where(aw, au | (asd[0] & asd[1]) | (asd[2] & asd[3]), cov['post'][ab])
            up[s] = au | corner | (~high & (override[ab] | post))
            q = (np.full(len(s), y + 1), idx[1][s] + 1, idx[2][s] + 1)
            wall_up[q] = up[s]
            for i in range(4):
                wall_side[(i,) + q] = side[i, s]
        code = side[0].astype(int) + 3 * side[1] + 9 * side[2] + 27 * side[3] + 81 * up
        out[2] = (idx, me, np.where(locked[me], -1, code))
        counts['walls'] = len(me)

    # write back -----------------------------------------------------------------------------------------------
    lv = ['none', 'low', 'tall']
    for k, (idx, me, code) in out.items():
        key = me.astype(np.int64) * 1024 + (code + 1)
        uq, inv = np.unique(key, return_inverse=True)
        new = np.zeros(len(uq), np.uint16)
        for j, q in enumerate(uq):
            i, c = int(q // 1024), int(q % 1024) - 1
            if c < 0:
                new[j] = i
                continue
            p = dict(pal.props[i])
            if k == 1:
                p['shape'] = SHAPES[c]
            elif k == 2:
                p.update(north=lv[c % 3], south=lv[c // 3 % 3], west=lv[c // 9 % 3], east=lv[c // 27 % 3], up='true' if c >= 81 else 'false')
            else:
                p.update({d: 'true' if c >> b & 1 else 'false' for b, d in enumerate(FACES)})
            new[j] = pal.add(pal.names[i], p, False)
        a[idx] = new[inv]
    return counts
