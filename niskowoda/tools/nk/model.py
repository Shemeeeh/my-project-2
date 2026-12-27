"""Model, bones, cubes, helper shapes, texture packing and file output."""
import copy
import json
import os
import re
import time
import zlib
import numpy as np
from PIL import Image
from . import paint
from .anim import Clip, Pose
from .color import Ramp, ramp as make_ramp
from .fast import Boxes
from .geom import FACE, FACES, about, coplanar, euler, face_rect, rot3, texels

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SIDE = re.compile(r'_([lr])(?=\d|_|$)')


def asset_root(id):
    """Ids starting with '_' are experiments: they never land in the shipped resources."""
    return os.path.join(ROOT, 'art/preview/_assets' if id.startswith('_') else 'src/main/resources/assets/niskowoda')


def paths(id):
    a = asset_root(id)
    return dict(geo='%s/nkmodels/%s.geo.json' % (a, id), anim='%s/nkmodels/%s.animation.json' % (a, id),
                rig='%s/nkmodels/%s.rig.json' % (a, id), tex='%s/textures/entity/%s.png' % (a, id),
                glow='%s/textures/entity/%s_glow.png' % (a, id), meta=os.path.join(ROOT, 'art/preview/_meta/%s.json' % id),
                sheet=os.path.join(ROOT, 'art/preview/%s' % id))


def swap_side(name):
    return SIDE.sub(lambda m: '_r' if m[1] == 'l' else '_l', name)


class Cube:
    def __init__(self, bone, frm, size, mat, rot=(0, 0, 0), pivot=None, inflate=0.0, name=None, faces=None, drop='',
                 only=None, tone=0.0, like=None, solid=None, seed=None, mirror=False):
        self.bone, self.frm, self.size, self.mat = bone, tuple(map(float, frm)), tuple(map(float, size)), mat
        self.rot, self.inflate, self.name, self.tone = tuple(map(float, rot)), float(inflate), name, tone
        self.pivot = tuple(map(float, pivot)) if pivot is not None else tuple(f + s / 2 for f, s in zip(self.frm, self.size))
        self.face_mat = {}
        for k, v in (faces or {}).items():
            for f in expand(k):
                self.face_mat[f] = v
        flat = [i for i in range(3) if self.size[i] + 2 * self.inflate < 0.01]
        self.flat = bool(flat)
        if only is None and flat:
            only = ('west', 'up', 'north')[flat[0]]            # a plane needs one face, drawn from both sides
        self.drop = set(expand(drop)) | (set(FACES) - set(expand(only)) if only else set())
        self.like, self.flip = (like, bool(mirror)) if like is not None else (None, False)
        self.mirror = mirror
        self.solid = solid
        self.arts, self.paints = [], []
        self.seed = seed if seed is not None else zlib.crc32(('%s/%s/%d' % (bone.model.id, bone.name, len(bone.cubes))).encode()) % 100000

    @property
    def lo(self):
        return tuple(f - self.inflate for f in self.frm)

    @property
    def hi(self):
        return tuple(f + s + self.inflate for f, s in zip(self.frm, self.size))

    def center(self):
        return tuple(f + s / 2 for f, s in zip(self.frm, self.size))

    # -- drawing on faces
    def art(self, face, art, palette, at='center', flip=False):
        """Pixel art on one or several faces, see paint.stamp and the README."""
        for f in expand(face):
            self.arts.append((f, art, palette, at, flip))
        return self

    def paint(self, face, fn):
        """fn(t) draws on the face after the material; t is a paint.Tex."""
        for f in expand(face):
            self.paints.append((f, fn))
        return self

    def hide(self, faces):
        self.drop |= set(expand(faces))
        return self


def expand(f):
    if f is None:
        return ()
    if not isinstance(f, str):
        return tuple(f)
    out = []
    for x in f.replace(',', ' ').split():
        out += {'all': FACES, 'sides': FACES[:4], 'ends': ('up', 'down'), 'ew': ('east', 'west'), 'ns': ('north', 'south')}.get(x, (x,))
    for x in out:
        if x not in FACES:
            raise ValueError('unknown face %r' % x)
    return tuple(out)


class Bone:
    def __init__(self, model, name, parent, pivot, rot, tone=0.0):
        self.model, self.name, self.parent, self.tone = model, name, parent, tone
        self.pivot, self.rot = tuple(map(float, pivot)), tuple(map(float, rot))
        self.cubes, self.children = [], []
        self.seed = zlib.crc32(('%s/%s' % (model.id, name)).encode()) % 10007

    def __repr__(self):
        return 'Bone(%s)' % self.name

    def bone(self, name, pivot=None, rot=(0, 0, 0), **kw):
        return self.model.bone(name, self, self.pivot if pivot is None else pivot, rot, **kw)

    def matrix(self):
        M = about(self.pivot, self.rot)
        return self.parent.matrix() @ M if self.parent else M

    def tree(self):
        yield self
        for c in self.children:
            yield from c.tree()

    # -- cubes
    def cube(self, frm, size, mat, **kw):
        """Box from its lowest corner. Coordinates are model space before any bone rotation (as in Blockbench).
        rot turns the cube around `pivot` (default: its own centre)."""
        c = Cube(self, frm, size, mat, **kw)
        self.cubes.append(c)
        return c

    def box(self, center, size, mat, **kw):
        """Box from its centre."""
        return self.cube([c - s / 2 for c, s in zip(center, size)], size, mat, **kw)

    def plane(self, frm, size, mat, **kw):
        """Card with one zero dimension, visible from both sides. For fringes, leaves, ribbons, feathers."""
        assert min(size) == 0, 'a plane needs one zero dimension'
        return self.cube(frm, size, mat, solid=False, **kw)

    def at(self, p):
        """Where a point typed in cube coordinates ends up in model space once the bind rotations are applied."""
        return tuple((self.matrix() @ np.append(np.asarray(p, float), 1))[:3])

    # -- helper shapes; each returns its cubes
    def limb(self, a, b, thick, mat, roll=0.0, grow=0.0, **kw):
        """Box stretched from point a (its top) to point b. thick = (across x, across z) before turning or one number.
        grow lengthens both ends so joints overlap. Arms, legs, sticks, handles: no angle arithmetic needed."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        L = np.linalg.norm(a - b)
        u = (a - b) / L
        t = np.broadcast_to(np.asarray(thick, float), 2)
        r = (np.degrees(np.arcsin(np.clip(u[2], -1, 1))), 0.0, np.degrees(np.arctan2(-u[0], u[1])))
        if roll:
            q = np.radians(roll)
            Y = np.array([[np.cos(q), 0, np.sin(q)], [0, 1, 0], [-np.sin(q), 0, np.cos(q)]])
            r = euler(rot3(r) @ Y)
        return self.box((a + b) / 2, (t[0], L + 2 * grow, t[1]), mat, rot=[round(float(x), 3) for x in r], **kw)

    def soft(self, frm, size, mat, r=1, axes='y', **kw):
        """Box with stepped corners: a core plus slightly smaller slabs. axes = which directions the slabs stick out
        ('y' rounds the top and bottom, 'xyz' rounds everything)."""
        f, s = np.array(frm, float), np.array(size, float)
        out = []
        for a in axes:
            k = 'xyz'.index(a)
            g = np.full(3, float(r))
            g[k] = 0
            out.append(self.cube(f + g, s - 2 * g, mat, **kw))
        if len(axes) == 1:
            k = 'xyz'.index(axes)
            g = np.zeros(3)
            g[k] = r
            out.insert(0, self.cube(f + g, s - 2 * g, mat, **kw))
        return out

    def cylinder(self, center, radius, height, mat, sides=8, axis='y', twist=0.0, **kw):
        """Round post from sides/2 crossed boxes. center is the middle of the axis."""
        k = 'xyz'.index(axis)
        n = max(sides // 2, 1)
        w = 2 * radius * np.tan(np.pi / sides)
        out = []
        for i in range(n):
            s = [2 * radius, 2 * radius, 2 * radius]
            s[k] = height - 0.04 * i                             # caps never share a plane
            s[(k + 1) % 3] = w
            r = [0, 0, 0]
            r[k] = 360 / sides * i + twist
            out.append(self.box(center, s, mat, rot=r, **kw))
        return out

    def ring(self, center, radius, height, thick, mat, sides=8, axis='y', skip=(), twist=0.0, **kw):
        """Hollow ring of `sides` staves: bucket walls, bell lips, collars, cogs. radius is the outer apothem."""
        k = 'xyz'.index(axis)
        w = 2 * radius * np.tan(np.pi / sides)
        c = np.array(center, float)
        out = []
        for i in range(sides):
            if i in skip:
                continue
            s = [0, 0, 0]
            s[k], s[(k + 1) % 3], s[(k + 2) % 3] = height - 0.03 * (i % 2), w, thick
            r = [0, 0, 0]
            r[k] = 360 / sides * i + twist
            p = np.array([0.0, 0.0, 0.0])
            p[(k + 2) % 3] = radius - thick / 2
            out.append(self.cube(c + p - np.array(s) / 2, s, mat, rot=r, pivot=c, **kw))
        return out

    def taper(self, frm, size, mat, to=0.5, steps=3, axis='y', shift=(0, 0), **kw):
        """Stack of shrinking boxes along +axis (or '-y' ...): horns, claws, chimneys, tail tips."""
        neg, k = axis[0] == '-', 'xyz'.index(axis[-1])
        f, s = np.array(frm, float), np.array(size, float)
        o = [i for i in range(3) if i != k]
        out = []
        for i in range(steps):
            q = 1 - (1 - to) * i / max(steps - 1, 1)
            ss, ff = s.copy(), f.copy()
            ss[o] = np.maximum((s[o] * q * 2).round() / 2, 0.5)
            ss[k] = s[k] / steps
            ff[o] = f[o] + (s[o] - ss[o]) / 2 + np.array(shift, float) * i
            j = steps - 1 - i if neg else i
            ff[k] = f[k] + s[k] / steps * j
            out.append(self.cube(ff, ss, mat, **kw))
        return out

    def chain(self, name, n, start, seg, mat, axis='-y', curve=(0, 0, 0), first=None, overlap=0.0, spring=None, **kw):
        """n bones in a row, each a child of the previous: ears, tails, braids, scarves, ropes.

        seg = (across1, across2, length) or a function i -> that tuple (the two across axes in x,y,z order).
        mat may be a function i -> material. curve = bind rotation added at every joint, first = at the root.
        Names are name1..nameN. spring = dict(stiffness=..) registers all of them as springs (looser to the tip).
        """
        neg, k = axis[0] == '-', 'xyz'.index(axis[-1])
        o = [i for i in range(3) if i != k]
        p = np.array(start, float)
        parent, out = self, []
        for i in range(n):
            a, b, L = seg(i) if callable(seg) else seg
            r = curve(i) if callable(curve) else (first if i == 0 and first is not None else curve)
            bn = parent.bone('%s%d' % (name, i + 1), p, r)
            s = np.zeros(3)
            s[o[0]], s[o[1]], s[k] = a, b, L + (overlap if i < n - 1 else 0)
            f = p - s / 2
            f[k] = p[k] - s[k] if neg else p[k]
            bn.cube(f, s, mat(i) if callable(mat) else mat, solid=False if min(a, b) == 0 else None, **kw)
            p[k] += -L if neg else L
            parent = bn
            out.append(bn)
        if spring is not None:
            for i, bn in enumerate(out):
                q = dict(spring)
                q['stiffness'] = q.get('stiffness', 60) * (1 - 0.35 * i / max(n - 1, 1))
                self.model.spring(bn.name, **q)
        return out


class Model:
    def __init__(self, id, tex='auto', scale=1.0, stride=1.6, gradient=1.0):
        """gradient: strength of the tone running from the feet (darker) to the head (lighter)."""
        self.id, self.tex, self.scale, self.stride, self.gradient = id, tex, scale, stride, gradient
        self.bones, self._by, self.clips, self.poses = [], {}, {}, {}
        self.decals, self.lights, self._ramps, self._ramp_ids = [], [], [], {}
        self.springs, self.sockets, self.looks = [], {}, []
        self.aim_bones, self.hidden, self.translucent = [], [], []
        self.floating, self.feet = set(), []
        self.notes = []

    # -- structure
    def bone(self, name, parent=None, pivot=(0, 0, 0), rot=(0, 0, 0), **kw):
        if name in self._by:
            raise ValueError('bone %s exists' % name)
        b = Bone(self, name, self[parent] if isinstance(parent, str) else parent, pivot, rot, **kw)
        if b.parent:
            b.parent.children.append(b)
        self.bones.append(b)
        self._by[name] = b
        return b

    def __getitem__(self, n):
        return n if isinstance(n, Bone) else self._by[n]

    def __contains__(self, n):
        return n in self._by

    def cubes(self):
        return [c for b in self.bones for c in b.cubes]

    def mirror(self, name, share=True):
        """Copy a finished `_l` bone tree to `_r` (or back) across x = 0. share=True reuses the painted faces flipped,
        which saves texture; share=False paints the copy on its own, so the two sides differ slightly.
        Springs, feet and sockets are copied too."""
        root = self[name]
        out = []

        def go(b, parent):
            n = swap_side(b.name)
            if n == b.name:
                n = b.name + ('_r' if SIDE.search(name)[1] == 'l' else '_l')
            nb = self.bone(n, parent, (-b.pivot[0], b.pivot[1], b.pivot[2]), (b.rot[0], -b.rot[1], -b.rot[2]), tone=b.tone)
            out.append(nb)
            for c in b.cubes:
                k = copy.copy(c)
                k.bone = nb
                k.frm = (-(c.frm[0] + c.size[0]),) + c.frm[1:]
                k.pivot = (-c.pivot[0],) + c.pivot[1:]
                k.rot = (c.rot[0], -c.rot[1], -c.rot[2])
                sw = {'east': 'west', 'west': 'east'}
                k.drop = {sw.get(f, f) for f in c.drop}
                k.face_mat = {sw.get(f, f): v for f, v in c.face_mat.items()}
                if c.flat and c.size[0] + 2 * c.inflate < 0.01:
                    k.drop = set(c.drop)
                    k.face_mat = dict(c.face_mat)
                    sw = {}
                k.arts = [(sw.get(f, f), a, p, at, fl) for f, a, p, at, fl in c.arts] if not share else []
                k.arts = [(f, [r[::-1] for r in paint.rows(a)] if isinstance(a, str) else [r[::-1] for r in a], p,
                           at if isinstance(at, str) or at[0] == 'center' else (-1 - at[0], at[1]), fl) for f, a, p, at, fl in k.arts]
                k.paints = [] if share else [(sw.get(f, f), fn) for f, fn in c.paints]
                if share:
                    k.like, k.flip = c, True
                else:
                    k.seed = c.seed + 77
                nb.cubes.append(k)
            for ch in list(b.children):
                go(ch, nb)
            for s in [s for s in self.springs if s['bone'] == b.name]:
                self.springs.append({**s, 'bone': n})
        go(root, root.parent if swap_side(root.parent.name) == root.parent.name else self[swap_side(root.parent.name)] if root.parent else None)
        names = {b.name for b in root.tree()}
        for f in [f for f in self.feet if f['bone'] in names]:
            self.foot(swap_side(f['bone']), (-f['pos'][0],) + tuple(f['pos'][1:]))
        for k, v in list(self.sockets.items()):
            if v['bone'] in names and swap_side(k) != k:
                self.socket(swap_side(k), swap_side(v['bone']), (-v['pos'][0],) + tuple(v['pos'][1:]))
        return out

    # -- painting
    def _ramp_id(self, r):
        r = make_ramp(r)
        key = r.colors.tobytes()
        if key not in self._ramp_ids:
            self._ramp_ids[key] = len(self._ramps)
            self._ramps.append(r)
        return self._ramp_ids[key]

    def decal(self, shape, ramp=None, level=0.0, color=None, **kw):
        """Paint that ignores cube borders: shape in model space (nk.band, ball, line, below, spots ...).
        ramp repaints but keeps the light, level shifts the light, color is exact. rim / halo shade the inner / outer
        border texels. bones=[names] and mats=[materials] limit it. space='bone' reads the shape in cube coordinates,
        before the bone's bind rotation, so a hoop stays a hoop on a tilted barrel."""
        d = paint.Decal(shape, make_ramp(ramp) if ramp is not None else None, level, color, **kw)
        self.decals.append(d)
        return d

    def spotlight(self, center, radius, amount=0.08):
        """Lift the tone around a point (the face) so the eye goes there."""
        self.lights.append((np.array(center, float), float(radius), amount))

    # -- rig
    def spring(self, bone, stiffness=60, damping=7, gravity=0.2, drag=1.0, max=45, inertia=1.0):
        names = [bone] if isinstance(bone, (str, Bone)) else bone
        for b in names:
            b = self[b].name
            self.springs = [s for s in self.springs if s['bone'] != b]
            self.springs.append(dict(bone=b, stiffness=stiffness, damping=damping, gravity=gravity, drag=drag, max=max, inertia=inertia))

    def socket(self, name, bone, pos):
        self.sockets[name] = dict(bone=self[bone].name, pos=[float(v) for v in pos])

    def look(self, bone, yaw=0.7, pitch=0.6):
        self.looks.append(dict(bone=self[bone].name, yaw=yaw, pitch=pitch))

    def aim(self, *bones):
        self.aim_bones += [self[b].name for b in bones]

    def hide(self, *bones):
        self.hidden += [self[b].name for b in bones]

    def glassy(self, *bones):
        """These bones are drawn in the translucent pass."""
        self.translucent += [self[b].name for b in bones]

    def foot(self, bone, pos):
        """Where a sole touches the ground, in cube coordinates. Used by Clip.step and by the checker."""
        self.feet.append(dict(bone=self[bone].name, pos=[float(v) for v in pos]))

    # -- animation
    def pose(self, name, bones, base=None):
        self.poses[name] = Pose(self, bones, base)
        return self.poses[name]

    def clip(self, name, length, loop=False, **kw):
        c = self.clips[name] = Clip(self, name, length, loop, **kw)
        return c

    def clip_from(self, name, src, reverse=False, mirror=False, speed=1.0, loop=None):
        """New clip from an existing one: run_back = reversed run, strafe_r = mirrored strafe_l."""
        c = self.clips[name] = self.clips[src].derive(name, reverse, mirror, speed, loop)
        return c

    # -------------------------------------------------------------------------------------------- build
    def _order(self):
        out = []
        for b in self.bones:
            if not b.parent:
                out += list(b.tree())
        return out

    def _boxes(self, cubes, for_paint=False):
        bi = {b.name: i for i, b in enumerate(self.bones)}
        mats = {}
        inv, lo, hi, bone, solid, Ms = [], [], [], [], [], []
        for c in cubes:
            if c.bone.name not in mats:
                mats[c.bone.name] = c.bone.matrix()
            M = mats[c.bone.name] @ about(c.pivot, c.rot)
            Ms.append(M)
            inv.append(np.linalg.inv(M)[:3])
            lo.append(c.lo), hi.append(c.hi), bone.append(bi[c.bone.name])
            s = c.solid if c.solid is not None else (not c.flat and c.mat.opaque and not getattr(c.mat, 'ragged', 0)
                                                     and c.bone.name not in self.translucent)
            solid.append(s and c.bone.name not in self.hidden)
        return Boxes(inv, lo, hi, bone, solid), Ms

    def _unfight(self, cubes):
        """Cubes declared later win a shared plane: they grow by 0.02."""
        for _ in range(4):
            B, Ms = self._boxes(cubes)
            pairs = coplanar([(M, c.lo, c.hi, [f for f in FACES if f not in c.drop]) for M, c in zip(Ms, cubes)], B)
            pairs = [p for p in pairs if not cubes[p[0]].flat or not cubes[p[2]].flat]
            if not pairs:
                return
            for j in sorted({max(p[0], p[2]) for p in pairs}):
                cubes[j].inflate = round(cubes[j].inflate + 0.02, 4)
                self._grown = getattr(self, '_grown', 0) + 1

    def build(self):
        """Paint every face and pack the texture. Returns (faces, rgba, glow)."""
        cubes = self.cubes()
        self._grown = 0
        self._unfight(cubes)
        B, Ms = self._boxes(cubes)
        bi = {b.name: i for i, b in enumerate(self.bones)}
        ci = {id(c): i for i, c in enumerate(cubes)}
        # 1. geometry of every texel
        jobs = []
        for i, c in enumerate(cubes):
            for f in FACES:
                if f in c.drop:
                    continue
                o, U, V, n = face_rect(f, c.lo, c.hi)
                w, h = np.linalg.norm(U), np.linalg.norm(V)
                if w < 1e-6 or h < 1e-6:
                    continue
                (tw, sw), (th, sh) = texels(w), texels(h)
                au = np.clip((np.arange(tw) + 0.5 - (tw - sw) / 2) / sw, 0.02, 0.98)
                av = np.clip((np.arange(th) + 0.5 - (th - sh) / 2) / sh, 0.02, 0.98)
                L = o + au[None, :, None] * U + av[:, None, None] * V
                R, T = Ms[i][:3, :3], Ms[i][:3, 3]
                C = about(c.pivot, c.rot)
                jobs.append(dict(c=c, i=i, f=f, w=tw, h=th, sw=sw, sh=sh, lpos=L, pos=L @ R.T + T, n=R @ n, nl=n,
                                 bpos=L @ C[:3, :3].T + C[:3, 3],
                                 du=R @ (U / w), dv=R @ (V / h)))
        cnt = [j['w'] * j['h'] for j in jobs]
        P = np.concatenate([j['pos'].reshape(-1, 3) for j in jobs])
        rep = lambda k: np.repeat(np.array([j[k] for j in jobs]), cnt, 0)
        N, DU, DV, S = rep('n'), rep('du'), rep('dv'), rep('i')
        BN = np.array([bi[cubes[i].bone.name] for i in range(len(cubes))])[S]
        cover, _ = B.inside(P + N * 0.04, S, BN, 0, 0.99)
        ao = B.ao(P, N, S, BN)
        uu = np.concatenate([np.tile(np.arange(j['w']), j['h']) for j in jobs])
        vv = np.concatenate([np.repeat(np.arange(j['h']), j['w']) for j in jobs])
        W, H = np.repeat([j['w'] for j in jobs], cnt), np.repeat([j['h'] for j in jobs], cnt)
        wall1, wall2, opened = [], [], []
        for D, dist in ((-DU, uu), (DU, W - 1 - uu), (-DV, vv), (DV, H - 1 - vv)):
            w1, _ = B.inside(P + N * 0.55 + D * 1.0, S, BN, 0, 0.55)
            w2, _ = B.inside(P + N * 0.55 + D * 2.0, S, BN, 0, 0.45)
            fl, _ = B.inside(P - N * 0.45 + D * 1.0, S, BN, 0, 1.0)
            wall1.append(w1), wall2.append(np.maximum(w1, w2)), opened.append((dist == 0) & (fl == 0) & (w1 == 0))
        vis = [c for c in cubes if c.bone.name not in self.hidden]
        ys = P[:, 1]
        y0, y1 = ys.min(), ys.max()
        at = 0
        faces, img = {}, {}
        for j, k in zip(jobs, cnt):
            sl, sh = slice(at, at + k), (j['h'], j['w'])
            at += k
            c, f = j['c'], j['f']
            cov = cover[sl].reshape(sh)
            if (cov >= 1).all() and not c.flat:
                continue                                           # buried in a neighbour of the same bone
            faces[(j['i'], f)] = j
            if c.like is not None and (id(c.like) in ci):
                continue
            j['geo'] = dict(w=j['w'], h=j['h'], pos=j['pos'], bpos=j['bpos'], lpos=j['lpos'], n=j['n'], nl=j['nl'], ao=ao[sl].reshape(sh), cover=cov,
                            dirs=[-j['du'], j['du'], -j['dv'], j['dv']],
                            wall1=[x[sl].reshape(sh) for x in wall1], wall2=[x[sl].reshape(sh) for x in wall2],
                            open=[x[sl].reshape(sh) for x in opened], yrel=((j['pos'][..., 1] - y0) / max(y1 - y0, 1e-6)))
        # 2. paint
        def source(i, f):
            c = cubes[i]
            if c.like is not None and id(c.like) in ci:
                sw = {'east': 'west', 'west': 'east'} if c.flip and not (c.flat and c.size[0] < 0.01) else {}
                s, g, fl = source(ci[id(c.like)], sw.get(f, f))
                return s, g, fl ^ c.flip
            return i, f, False
        for (i, f), j in list(faces.items()):
            s = source(i, f)
            if (s[0], s[1]) not in faces:                          # original face was buried, paint this one itself
                j['src'] = (i, f, False)
                if 'geo' not in j:
                    oc = cubes[i]
                    j['geo'] = self._plain_geo(j, y0, y1)
            else:
                j['src'] = s
        for key in dict.fromkeys(j['src'][:2] for j in faces.values()):         # ordered: the same script always gives the same texture
            j = faces[key]
            c = cubes[key[0]]
            t = paint.Tex(self, c, key[1], j['geo'])
            t.mat = c.face_mat.get(key[1], c.mat)
            t.mat.paint(t)
            for d in self.decals:
                d.paint(t)
            for ff, fn in c.paints:
                if ff == key[1]:
                    fn(t)
            for ff, a, pal, pos, fl in c.arts:
                if ff == key[1]:
                    paint.stamp(t, a, pal, pos, fl)
            img[key] = t.render()
        # 3. identical pictures share one place; pack
        uniq, place = {}, {}
        for key, (a, g, l) in img.items():
            uniq.setdefault((a.shape, a.tobytes(), g.tobytes()), []).append(key)
        rects = sorted(((a[0][1], a[0][0], ks) for a, ks in uniq.items()), key=lambda r: (-max(r[0], r[1]), -r[0] * r[1], r[2][0]))
        size = None if self.tex == 'auto' else tuple(self.tex)
        sizes = [size] if size else [(32, 32), (64, 32), (64, 64), (128, 64), (128, 128), (256, 128), (256, 256), (512, 256), (512, 512)]
        for sz in sizes:
            for pad in (1, 0):
                pos = pack([(r[0], r[1]) for r in rects], sz, pad)
                if pos:
                    break
            if pos:
                break
        else:
            raise ValueError('%s: %d texels do not fit %s' % (self.id, sum(r[0] * r[1] for r in rects), sizes[-1]))
        rgba, glow = np.zeros((sz[1], sz[0], 4), np.uint8), np.zeros((sz[1], sz[0], 4), np.uint8)
        lock = np.zeros((sz[1], sz[0]), bool)
        used = np.zeros_like(lock)
        for (w, h, ks), (x, y) in zip(rects, pos):
            a, g, l = img[ks[0]]
            rgba[y:y + h, x:x + w], glow[y:y + h, x:x + w], lock[y:y + h, x:x + w] = a, g, l
            used[y:y + h, x:x + w] = True
            for k in ks:
                place[k] = (x, y)
        # bleed one texel of colour into the gutter so a sampling error on an edge never shows a hole
        for _ in range(1):
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                sh = np.roll(rgba, (dy, dx), (0, 1))
                src = np.roll(used, (dy, dx), (0, 1))
                k = src & ~used & (rgba[..., 3] == 0) & (sh[..., 3] > 0)
                rgba[k] = sh[k]
        for j in faces.values():
            i, f, fl = j['src']
            x, y = place[(i, f)]
            u, v = x + (j['w'] - j['sw']) / 2, y + (j['h'] - j['sh']) / 2
            j['uv'] = (u + j['sw'], v, -j['sw'], j['sh']) if fl else (u, v, j['sw'], j['sh'])
        self._used, self._lock, self._size, self._pad = used, lock, sz, pad
        return cubes, faces, rgba, glow

    def _plain_geo(self, j, y0, y1):
        sh = (j['h'], j['w'])
        z = np.zeros(sh)
        return dict(w=j['w'], h=j['h'], pos=j['pos'], bpos=j['bpos'], lpos=j['lpos'], n=j['n'], nl=j['nl'], ao=np.ones(sh), cover=z,
                    dirs=[-j['du'], j['du'], -j['dv'], j['dv']], wall1=[z] * 4, wall2=[z] * 4, open=[z.astype(bool)] * 4,
                    yrel=(j['pos'][..., 1] - y0) / max(y1 - y0, 1e-6))

    # -------------------------------------------------------------------------------------------- files
    def save(self, check=False, preview=False, quiet=False):
        t0 = time.time()
        cubes, faces, rgba, glow = self.build()
        p = paths(self.id)
        for k in ('geo', 'tex', 'meta'):
            os.makedirs(os.path.dirname(p[k]), exist_ok=True)
        # geometry (Bedrock flips X)
        lo = np.min([c.lo for c in cubes], 0)
        hi = np.max([c.hi for c in cubes], 0)
        by = {}
        for (i, f), j in faces.items():
            by.setdefault(i, {})[f] = j['uv']
        idx = {id(c): i for i, c in enumerate(cubes)}
        lines = []
        for b in self._order():
            e = {'name': b.name}
            if b.parent:
                e['parent'] = b.parent.name
            e['pivot'] = nums((-b.pivot[0], b.pivot[1], b.pivot[2]))
            if any(b.rot):
                e['rotation'] = nums((-b.rot[0], -b.rot[1], b.rot[2]))
            cs = []
            for c in b.cubes:
                uv = {}
                for f in FACES:
                    if f not in by.get(idx[id(c)], {}):
                        continue
                    u, v, w, h = by[idx[id(c)]][f]
                    if f in ('up', 'down'):                        # Bedrock stores these two turned by 180 degrees
                        u, v, w, h = u + w, v + h, -w, -h
                    uv[f] = {'uv': nums((u, v)), 'uv_size': nums((w, h))}
                q = {'origin': nums((-(c.frm[0] + c.size[0]), c.frm[1], c.frm[2])), 'size': nums(c.size)}
                if c.inflate:
                    q['inflate'] = num(c.inflate)
                if any(c.rot):
                    q['pivot'] = nums((-c.pivot[0], c.pivot[1], c.pivot[2]))
                    q['rotation'] = nums((-c.rot[0], -c.rot[1], c.rot[2]))
                q['uv'] = uv
                cs.append('\t\t\t\t\t\t' + json.dumps(q))
            s = json.dumps(e)[:-1]
            if cs:
                s += ', "cubes": [\n%s\n\t\t\t\t\t]' % ',\n'.join(cs)
            lines.append('\t\t\t\t\t' + s + '}')
        wd = max(abs(lo[0]), abs(hi[0]), abs(lo[2]), abs(hi[2])) / 8
        desc = json.dumps({'identifier': 'geometry.' + self.id, 'texture_width': self._size[0], 'texture_height': self._size[1],
                           'visible_bounds_width': num(np.ceil(wd) + 1), 'visible_bounds_height': num(np.ceil(hi[1] / 16) + 1),
                           'visible_bounds_offset': [0, num(np.ceil(hi[1] / 16) / 2), 0]})
        with open(p['geo'], 'w') as fh:
            fh.write('{\n\t"format_version": "1.12.0",\n\t"minecraft:geometry": [\n\t\t{\n\t\t\t"description": %s,\n\t\t\t"bones": [\n%s\n\t\t\t]\n\t\t}\n\t]\n}\n'
                     % (desc, ',\n'.join(lines)))
        Image.fromarray(rgba).save(p['tex'], optimize=True)
        if glow[..., 3].any():
            Image.fromarray(glow).save(p['glow'], optimize=True)
        elif os.path.exists(p['glow']):
            os.unlink(p['glow'])
        # animations
        out = []
        for c in self.clips.values():
            out.append('\t\t%s: %s' % (json.dumps('animation.%s.%s' % (self.id, c.name)), c.to_json()))
        with open(p['anim'], 'w') as fh:
            fh.write('{\n\t"format_version": "1.8.0",\n\t"animations": {\n%s\n\t}\n}\n' % ',\n'.join(out))
        # rig
        rig = {'scale': num(self.scale), 'translucent_bones': self.translucent, 'look': self.looks,
               'springs': [self._spring_entry(s) for s in self.springs],
               'sockets': {k: dict(bone=v['bone'], pos=nums(v['pos'])) for k, v in self.sockets.items()},
               'aim_bones': self.aim_bones, 'hidden': self.hidden, 'stride': num(self.stride)}
        with open(p['rig'], 'w') as fh:
            fh.write('{\n' + ',\n'.join('\t%s: %s' % (json.dumps(k), json.dumps(v) if k != 'springs' or not v else
                                        '[\n%s\n\t]' % ',\n'.join('\t\t' + json.dumps(s) for s in v)) for k, v in rig.items()) + '\n}\n')
        lk = np.packbits(self._lock).tobytes().hex()
        with open(p['meta'], 'w') as fh:
            json.dump(dict(ik=sorted({b for c in self.clips.values() for b, _ in c.fixed}), feet=self.feet, floating=sorted(self.floating), lock=lk, script=os.path.basename(
                __import__('__main__').__file__) if hasattr(__import__('__main__'), '__file__') else ''), fh)
        if not quiet:
            u = self._used.sum()
            print('%s: %d bones, %d cubes, %d faces, texture %dx%d (%d%% used), %d clips, %d springs, %d planes auto-separated, %.1f s'
                  % (self.id, len(self.bones), len(cubes), len(faces), *self._size, round(100 * u / self._used.size),
                     len(self.clips), len(self.springs), self._grown, time.time() - t0))
        if check:
            from . import check as ck
            ck.run(self.id)
        if preview:
            from . import preview as pv
            pv.sheet(self.id)
        return self

    def _spring_entry(self, s):
        """Adds dir (unit vector the bone points along, kit axes, bone space) and len (units)."""
        b = self[s['bone']]
        P, w = [], []
        for x in b.tree():
            for c in x.cubes:
                # children are seen through their bind rotation
                M = np.eye(4)
                q = x
                while q is not b:
                    M = about(q.pivot, q.rot) @ M
                    q = q.parent
                P.append((M @ about(c.pivot, c.rot) @ np.append(c.center(), 1))[:3])
                w.append(max(np.prod(np.maximum(c.size, 0.3)), 0.05) * (1.0 if x is b else 0.5))
        d = np.average(P, axis=0, weights=w) - np.array(b.pivot) if P else np.array([0, -4.0, 0])
        L = float(np.linalg.norm(d))
        d = d / L if L > 0.3 else np.array([0, -1.0, 0])
        e = {k: num(v) for k, v in s.items() if k != 'bone'}
        return {'bone': s['bone'], **e, 'dir': nums(d), 'len': num(max(L, 1.5))}


def num(v):
    v = round(float(v), 4)
    return int(v) if v == int(v) else v


def nums(v):
    return [num(x) for x in v]


def pack(rects, size, pad):
    """Skyline packing. Returns positions or None."""
    W, H = size[0] + pad, size[1] + pad
    if sum((w + pad) * (h + pad) for w, h in rects) > W * H:
        return None
    sky = [(0, 0, W)]                                              # x, y, width
    out = []
    for w, h in rects:
        w, h = w + pad, h + pad
        best = None
        for i, (x, _, _) in enumerate(sky):
            if x + w > W:
                break
            y, rest, k, waste = 0, w, i, 0
            while rest > 0:
                y = max(y, sky[k][1])
                rest -= sky[k][2]
                k += 1
            if y + h > H:
                continue
            rest, k = w, i
            while rest > 0:
                waste += (y - sky[k][1]) * min(rest, sky[k][2])
                rest -= sky[k][2]
                k += 1
            key = (waste, y, x)
            if best is None or key < best[0]:
                best = (key, i, x, y)
        if best is None:
            return None
        _, i, x, y = best
        out.append((x, y))
        new, end, k = [], x + w, i
        while k < len(sky) and sky[k][0] < end:
            sx, sy, sw = sky[k]
            if sx + sw > end:
                new.append((end, sy, sx + sw - end))
            k += 1
        sky[i:k] = [(x, y + h, w)] + new
        m = [sky[0]]
        for s in sky[1:]:
            if s[1] == m[-1][1]:
                m[-1] = (m[-1][0], s[1], m[-1][2] + s[2])
            else:
                m.append(s)
        sky = m
    return out
