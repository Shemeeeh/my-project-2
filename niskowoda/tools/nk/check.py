"""Automatic review of the written files:  python3 -m nk.check <id>

ERROR = breaks the contract or looks broken in game. WARN = almost always worth fixing. info = numbers to read.
Creature mode (fewer required clips) is chosen when there is an `attack` clip; force with --hero / --creature / --prop.
"""
import argparse
import json
import sys
import numpy as np
from scipy import ndimage
from .color import TEAM, rgb, to_oklab
from .geom import coplanar, obb_gap
from .runtime import Rig

HERO = 'idle run run_back strafe_l strafe_r air land dodge primary secondary reload a1 a2 a3 ult hit stun death spawn select victory emote'.split()
CREATURE = 'idle run attack hit death spawn'.split()
LOOPS = set('idle run run_back strafe_l strafe_r air stun select victory'.split())
SOCKETS = 'muzzle head chest overhead feet'.split()


class Report:
    def __init__(self):
        self.n = {'ERROR': 0, 'WARN': 0}

    def __call__(self, kind, text, items=None, limit=6):
        if kind in self.n:
            self.n[kind] += 1
        print('%-5s %s' % (kind, text))
        for x in (items or [])[:limit]:
            print('        ' + str(x))
        if items and len(items) > limit:
            print('        ... and %d more' % (len(items) - limit))


def cube_name(rig, i):
    b, M, lo, hi, _ = rig.cubes[i]
    n = [k for k, c in enumerate(rig.cubes) if c[0] == b].index(i)
    return '%s[%d] size %s' % (rig.names[b], n, 'x'.join('%g' % round(v, 2) for v in hi - lo))


def run(id, kind=None):
    rig, out = Rig(id), Report()
    if kind is None:
        kind = 'creature' if 'attack' in rig.clips else ('hero' if 'primary' in rig.clips or len(rig.clips) > 3 else 'prop')
    print('== %s (%s) ==' % (id, kind))
    W = rig.bind()
    V, N, ok = rig.quads(W)
    P = V.reshape(-1, 3) * rig.rig.get('scale', 1)
    size = np.ptp(P, axis=0) / 16
    out('info', '%d bones, %d cubes, %d faces, %.2f x %.2f x %.2f blocks (w h d), texture %dx%d'
        % (len(rig.names), len(rig.cubes), len(rig.V), size[0], size[1], size[2], rig.tw, rig.th))
    if P[:, 1].min() < -0.6 or P[:, 1].min() > 2 and kind != 'prop':
        out('WARN', 'lowest point is at y %.2f, the ground is y 0' % P[:, 1].min())

    # ---- texel density
    bad = []
    for q in range(len(rig.V)):
        w, h = np.linalg.norm(rig.V[q][1] - rig.V[q][0]), np.linalg.norm(rig.V[q][3] - rig.V[q][0])
        a, b = np.abs(rig.UV[q][1] - rig.UV[q][0]).max(), np.abs(rig.UV[q][3] - rig.UV[q][0]).max()
        for s, t in ((w, a), (h, b)):
            if s > 0 and not (0.92 <= t / s <= 1.08 or t <= 1.01 and 0.8 <= t / s <= 1.25):
                bad.append('%s %s: %.2f units show %.2f texels' % (cube_name(rig, rig.C[q]), rig.F[q], s, t))
                break
    if bad:
        out('ERROR', '%d stretched faces (1 texel must be 1 unit)' % len(bad), bad)
    if rig.UV.min() < 0 or rig.UV[..., 0].max() > rig.tw or rig.UV[..., 1].max() > rig.th:
        out('ERROR', 'UV outside the texture')

    # ---- z-fighting
    B, Ms = rig.boxes(W)
    z = coplanar([(M, c[2], c[3], c[4]) for M, c in zip(Ms, rig.cubes)], B, eps=0.008)
    z = [p for p in z if rig.cubes[p[0]][0] not in rig.hidden and rig.cubes[p[2]][0] not in rig.hidden]
    if z:
        out('ERROR', '%d pairs of faces fight for the same plane' % len(z),
            ['%s %s / %s %s, %.1f texels' % (cube_name(rig, a), f, cube_name(rig, b), g, ar) for a, f, b, g, ar in z])

    # ---- loose parts
    n = len(rig.cubes)
    par = list(range(n))

    def find(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    obb = [(M, c[2], c[3]) for M, c in zip(Ms, rig.cubes)]
    cen = np.array([(M[:3, :3] @ ((lo + hi) / 2) + M[:3, 3]) for M, lo, hi in obb])
    rad = np.array([np.linalg.norm(hi - lo) / 2 for _, lo, hi in obb])
    D = np.linalg.norm(cen[:, None] - cen[None], axis=-1) - rad[:, None] - rad[None]
    for i, j in np.argwhere(np.triu(D < 0.3, 1)):
        if find(i) != find(j) and obb_gap(obb[i], obb[j]) < 0.26:
            par[find(i)] = find(j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    g = sorted(groups.values(), key=len, reverse=True)
    fl = set(rig.meta.get('floating', []))
    loose = [x for x in g[1:] if not any(rig.names[rig.cubes[i][0]] in fl or rig.cubes[i][0] in rig.hidden for i in x)]
    if loose:
        out('WARN', '%d groups of cubes float free of the body (m.floating.add(bone) if you mean it)' % len(loose),
            ['%s%s' % (cube_name(rig, x[0]), ' and %d more' % (len(x) - 1) if len(x) > 1 else '') for x in loose])

    # ---- texture
    used = np.zeros((rig.th, rig.tw), bool)
    fid = np.full((rig.th, rig.tw), -1)
    for q in range(len(rig.UV)):
        a, b = rig.UV[q].min(0), rig.UV[q].max(0)
        s = np.s_[int(a[1] + 1e-6):int(np.ceil(b[1] - 1e-6)), int(a[0] + 1e-6):int(np.ceil(b[0] - 1e-6))]
        used[s] = True
        fid[s] = q
    op = used & (rig.tex[..., 3] > 0)
    px = rig.tex[op][:, :3]
    cols, cnt = np.unique(px, axis=0, return_counts=True)
    nc = len(cols)
    main = (cnt >= max(2, len(px) * 0.0004)).sum()
    if kind != 'prop' and not 24 <= main <= 84:
        out('WARN', '%d colours in real use, aim for 32-72' % main)
    else:
        out('info', '%d colours (%d in real use), %d%% of the texture used' % (nc, main, 100 * used.mean()))
    lab = to_oklab(cols)
    for t in TEAM:
        d = np.linalg.norm(lab - to_oklab(rgb(t)), axis=1)
        if cnt[d < 0.055].sum() > 1:
            out('ERROR', 'team colour %s is used (%d texels), pick another hue' % (t, cnt[d < 0.055].sum()))
    if cnt[(lab[:, 0] < 0.10)].sum() > len(px) * 0.002 or cnt[lab[:, 0] > 0.992].sum() > len(px) * 0.002:
        out('WARN', 'pure black or pure white in the texture')
    # noise: texels unlike all four neighbours on their own face; art is exempt
    c = (rig.tex[..., 0].astype(int) << 16) | (rig.tex[..., 1].astype(int) << 8) | rig.tex[..., 2]
    lone, inner = np.ones_like(op), np.zeros(op.shape, int)
    step = np.zeros(op.shape)
    L = to_oklab(rig.tex[..., :3].reshape(-1, 3))[:, 0].reshape(op.shape)
    k = np.zeros(op.shape)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        same_face = np.roll(fid, (dy, dx), (0, 1)) == fid
        lone &= ~(same_face & (np.roll(c, (dy, dx), (0, 1)) == c))
        inner = inner + same_face
        step += same_face * np.abs(np.roll(L, (dy, dx), (0, 1)) - L)
        k += same_face
    m = op & (inner >= 3)
    lock = np.zeros(op.shape, bool)
    if rig.meta.get('lock'):
        b = np.unpackbits(np.frombuffer(bytes.fromhex(rig.meta['lock']), np.uint8))[:op.size]
        if len(b) == op.size:
            lock = b.reshape(op.shape).astype(bool)
    m &= ~lock
    noise = lone[m].mean() if m.any() else 0
    rough = (step / np.maximum(k, 1))[m].mean() if m.any() else 0
    txt = 'noise: %.1f%% lonely texels, mean step between neighbours %.3f' % (100 * noise, rough)
    out('WARN' if noise > 0.07 or rough > 0.062 else 'info', txt + (' (busy: lower `detail`, add rest areas)' if noise > 0.07 or rough > 0.062 else ''))
    if rough < 0.012 and kind != 'prop':
        out('WARN', 'texture is very flat, forms will not read')
    if rig.glow is not None:
        s = (rig.glow[..., 3] > 0)[used].mean()
        if s > 0.03 and kind == 'hero':
            out('WARN', 'glow covers %.1f%% of the texture, limit is 3%%' % (100 * s))
        else:
            out('info', 'glow covers %.1f%% of the texture' % (100 * s))
    # value against the ground
    v = L[op]
    out('info', 'value: darkest 10%% L %.2f, median %.2f, lightest 10%% %.2f (ground is about 0.60)' % tuple(np.percentile(v, (10, 50, 90))))
    if kind == 'hero' and abs(np.median(v) - 0.60) < 0.035 and np.ptp(np.percentile(v, (15, 85))) < 0.22:
        out('WARN', 'the hero has the same value as the ground and little contrast, it will vanish at 40 blocks')

    # ---- rig
    s = rig.rig.get('sockets', {})
    need = SOCKETS if kind == 'hero' else ['head', 'chest', 'overhead'] if kind == 'creature' else []
    miss = [x for x in need if x not in s]
    if miss:
        out('ERROR' if kind == 'hero' else 'WARN', 'missing sockets: ' + ' '.join(miss))
    for k_, e in list(s.items()) + [(x['bone'], x) for x in rig.rig.get('springs', []) + rig.rig.get('look', [])]:
        if e['bone'] not in rig.names:
            out('ERROR', 'rig.json names unknown bone %s' % e['bone'])
    if kind == 'hero' and not rig.rig.get('springs'):
        out('WARN', 'no springs: nothing on this hero has secondary motion')

    # ---- clips
    miss = [x for x in (HERO if kind == 'hero' else CREATURE if kind == 'creature' else []) if x not in rig.clips]
    if miss:
        out('ERROR', 'missing clips: ' + ' '.join(miss))
    size_kb = sum(len(json.dumps(a)) for a in rig.anim.values()) / 1024
    out('info', '%d clips, %.0f KB: %s' % (len(rig.clips), size_kb, ' '.join('%s %.2f%s' % (n_, x['length'], 'L' if x['loop'] is True else '') for n_, x in rig.clips.items())))
    for nm, x in rig.clips.items():
        if (nm in LOOPS or nm.endswith('_loop')) and x['loop'] is not True and kind != 'prop':
            out('ERROR', 'clip %s must loop' % nm)
        if nm == 'death' and x['loop'] != 'hold_on_last_frame':
            out('ERROR', 'death must hold its last frame')
        if nm == 'select' and not 4 <= x['length'] <= 8:
            out('WARN', 'select should last 4-8 s, it lasts %.1f' % x['length'])
        if not x['ch']:
            out('WARN', 'clip %s moves nothing' % nm)
            continue
        if x['loop'] is True and x['length']:
            e = 1 / 60
            r, p, sc = rig.sample(nm, [0, e, x['length'] - e, x['length'] - 1e-7], base=nm)
            gap = [(np.abs(a[3] - a[0]).max(1) / t).max() for a, t in ((r, 1.0), (p, 0.12), (sc, 0.02))]
            if max(gap) > 1:
                i = int(np.abs(r[3] - r[0]).max(1).argmax())
                out('ERROR', 'loop %s does not close (worst bone %s)' % (nm, rig.names[i]))
            kink = np.abs((r[3] - r[2]) - (r[1] - r[0])).max(1)
            kink[[i for i, b in enumerate(rig.names) if b in rig.meta.get('ik', [])]] = 0      # feet do hit the ground hard
            if kink.max() > 5:
                out('WARN', 'loop %s jerks at the seam (%s changes speed by %.0f deg/s)' % (nm, rig.names[int(kink.argmax())], kink.max() * 60))
    legs = {rig.names[i] for i in range(len(rig.names)) if any(w in rig.names[i] for w in ('thigh', 'shin', 'leg', 'foot'))}
    for nm in ('primary', 'secondary', 'reload', 'primary_2', 'primary_3'):
        if kind == 'hero' and nm in rig.clips:
            k_ = {rig.names[i] for i, _ in rig.clips[nm]['ch']} & legs
            if k_:
                out('WARN', 'upper-body clip %s keys the legs (%s): running and shooting will freeze them' % (nm, ' '.join(sorted(k_)[:4])))
    # ---- feet
    feet = rig.meta.get('feet', [])
    if feet:
        for nm in ('run', 'run_back', 'strafe_l', 'strafe_r'):
            x = rig.clips.get(nm)
            if not x or not x['length']:
                continue
            nt = 120
            ts = np.arange(nt) * x['length'] / nt
            L_ = rig.locals(nm, ts)
            tr = []
            y0 = [(W[rig.names.index(f['bone'])] @ np.append(f['pos'], 1))[1] for f in feet]
            for t in range(nt):
                M = rig.world(L_[t])
                tr.append([(M[rig.names.index(f['bone'])] @ np.append(f['pos'], 1))[:3] for f in feet])
            tr = np.array(tr)
            v = rig.travel(nm)
            for i, f in enumerate(feet):
                q = tr[:, i]
                y = q[:, 1]
                down = (y < y0[i] + 0.35) & (np.roll(y, -1) < y0[i] + 0.35)
                if not down.any():
                    out('WARN', '%s: %s never touches the ground (lowest %.1f)' % (nm, f['bone'], y.min() - y0[i]))
                    continue
                d = (np.roll(q, -1, 0) - q + v * x['length'] / nt)[down][:, [0, 2]]
                slide = np.linalg.norm(d, axis=1).sum()
                if slide > 2.0:
                    out('WARN', '%s: %s slides %.1f units per loop (stride %.2f blocks)' % (nm, f['bone'], slide, rig.rig.get('stride', 0)))
                if y.min() < y0[i] - 1.2:
                    out('WARN', '%s: %s sinks %.1f units into the ground' % (nm, f['bone'], y0[i] - y.min()))
    elif kind != 'prop':
        out('info', 'no m.foot(...) declared, foot sliding was not checked')
    print('-- %d errors, %d warnings' % (out.n['ERROR'], out.n['WARN']))
    return out.n


def main(argv=None):
    a = argparse.ArgumentParser(prog='nk.check', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('id')
    for k in ('hero', 'creature', 'prop'):
        a.add_argument('--' + k, action='store_const', const=k, dest='kind')
    o = a.parse_args(argv)
    sys.exit(1 if run(o.id, o.kind)['ERROR'] else 0)


if __name__ == '__main__':
    main()
