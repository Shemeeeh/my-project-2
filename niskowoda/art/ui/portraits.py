"""Hero portraits (64x64) taken from the finished models, so that face and model always agree.

    python3 art/ui/portraits.py                 every hero whose model files exist
    python3 art/ui/portraits.py hopsa zefka     only these
    python3 art/ui/portraits.py _example_crab   test

Writes textures/gui/portrait/<hero>.png and art/preview/icons_portraits.png. Run it again whenever a model changed.
How: pose from the `select` clip (idle if there is none yet), close camera, lamp from the top left with a cool rim from behind,
drawn 6x too large, then every pixel takes the most common colour of its cell: hard pixels, no blur. A dark contour and the hero's
icon ground finish it.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '../../tools'))
sys.dont_write_bytecode = True

import numpy as np                                               # noqa: E402
from PIL import Image                                            # noqa: E402

from _grounds import GROUND                                      # noqa: E402
from nk.color import from_oklab, rgb, to_oklab                   # noqa: E402
from nk.fast import Target                                       # noqa: E402
from nk.preview import Camera                                    # noqa: E402
from nk.runtime import Rig                                       # noqa: E402

HEROES = 'hopsa krynia kafel pomalu sirkiel zefka bolko glusza'.split()
OUT = os.path.join(HERE, '../../src/main/resources/assets/niskowoda/textures/gui/portrait')
PREV = os.path.join(HERE, '../preview')
N, K = 64, 6

# bone: whose cubes (with children) make the face; skip: children that may leave the frame; zoom: >1 = closer; shift: in frame widths;
# yaw 0 looks at the front, + = camera at its right hand side; t: seconds in the clip; clips: first one that exists
FACE = {
    'hopsa':   dict(bone='head', skip=('ear_l1', 'ear_r1', 'prop_kapsel', 'wisior1'), yaw=-28, pitch=4, zoom=.80, shift=(0, .07), t=1.0),
    'krynia':  dict(bone='head', skip=('braid1', 'knot_l1', 'knot_r1'), yaw=26, pitch=2, zoom=.92, shift=(0, .02), t=1.0),
    'kafel':   dict(bone='torso', only=('brow_l', 'brow_r', 'pupil_l', 'pupil_r', 'nose', 'mous_l', 'mous_r', 'door', 'eyelid_l', 'eyelid_r'), yaw=-24, pitch=4, zoom=.86, shift=(0, 0), t=1.0),
    'pomalu':  dict(bone='head', skip=('beard1', 'straw1'), yaw=-30, pitch=2, zoom=.86, shift=(0, 0), t=1.0),
    'sirkiel': dict(bone='head', skip=('link1',), yaw=-30, pitch=0, zoom=.80, shift=(0, .04), t=1.0),
    'zefka':   dict(bone='k_body', skip=('tail_l1', 'tail_r1', 'finger_l1', 'finger_r1'), yaw=-20, pitch=0, zoom=1.12, shift=(0, .02), t=1.0),
    'bolko':   dict(bone='head', skip=(), yaw=-28, pitch=2, zoom=.92, shift=(0, .02), t=1.0),
    'glusza':  dict(bone='bell', skip=('tongue1', 'rope1_1', 'rope2_1', 'rope3_1', 'weed1_1', 'weed2_1', 'weed3_1', 'weed4_1'), yaw=-26, pitch=-4, zoom=.90, shift=(0, .02), t=1.0),
    '_example_crab': dict(bone='body', yaw=30, pitch=6, zoom=1.2, shift=(0, 0), t=.5),
}


def light(cam, N3):
    """Warm key from the upper left of the picture, soft fill, cool rim from behind. Returns per-face colour factors."""
    side, up, front = N3 @ cam.r, N3 @ cam.u, N3 @ -cam.f
    key = np.clip(-side * .50 + up * .62 + front * .60, 0, 1)
    rim = np.clip(side * .75 + up * .25 - front * .15, 0, 1) ** 2
    warm, cool = np.array([1.05, 1.0, .92]), np.array([.80, .96, 1.12])
    return (.56 + .52 * key)[:, None] * warm + (.16 * rim)[:, None] * cool


def cells(img):
    """Most common colour of every KxK cell (ties: nearest to the middle)."""
    out = np.zeros((N, N, 4), np.uint8)
    h = N * K
    B = img.reshape(N, K, N, K, 4).swapaxes(1, 2).reshape(N, N, K * K, 4)
    mid = np.hypot(*(np.indices((K, K)).reshape(2, -1) - (K - 1) / 2))
    for y in range(N):
        for x in range(N):
            c = B[y, x]
            op = c[:, 3] > 127
            if op.mean() < .5:
                continue
            c, w = c[op][:, :3], 1.2 - mid[op] / K
            q = (c.astype(int) // 12) @ (1, 64, 4096)
            u, inv = np.unique(q, return_inverse=True)
            s = np.bincount(inv.ravel(), w)
            out[y, x, :3] = np.round(c[inv.ravel() == s.argmax()].mean(0))
            out[y, x, 3] = 255
    assert h == img.shape[0]
    return out


def reduce(img, n=40):
    """Few colours, like a painted sprite: greedy merge in OKLab, weighted by area."""
    m = img[..., 3] > 0
    c, inv, cnt = np.unique(img[m][:, :3], axis=0, return_inverse=True, return_counts=True)
    lab = to_oklab(c)
    k = min(n, len(c))
    pick = [int(cnt.argmax())]
    d = np.linalg.norm(lab - lab[pick[0]], axis=1)
    for _ in range(k - 1):                                       # far and frequent colours first
        i = int((d * cnt ** .35).argmax())
        pick.append(i)
        d = np.minimum(d, np.linalg.norm(lab - lab[i], axis=1))
    P = lab[pick]
    for _ in range(12):
        a = np.linalg.norm(lab[:, None] - P[None], axis=2).argmin(1)
        P = np.array([np.average(lab[a == j], axis=0, weights=cnt[a == j]) if (a == j).any() else P[j] for j in range(len(P))])
    a = np.linalg.norm(lab[:, None] - P[None], axis=2).argmin(1)
    img = img.copy()
    img[m, :3] = from_oklab(P)[a][inv.ravel()]
    return img


def back(hero):
    """Painted ground: the hero's icon colour, a pale disc of the huge moon low behind the head, three flat steps of dusk."""
    e, b, p, l, _ = [to_oklab(rgb(c)) for c in GROUND.get(hero, GROUND['krynia'])]
    y, x = np.indices((N, N)) + .5
    img = np.tile(b, (N, N, 1))
    s = (x + y * 1.4) / (N * 2.4)
    for lo, t, q in ((0, .30, l), (.24, .0, l), (.62, .28, e), (.82, .55, e)):
        m = s >= lo
        img[m] = b * (1 - t) + q * t
    moon = (np.abs(x - 40) < 21) & (np.abs(y - 26) < 21)         # the moon is square here
    img[moon] = img[moon] * .62 + l * .38
    edge = moon & ~((np.abs(x - 40) < 19) & (np.abs(y - 26) < 19))
    img[edge] = img[edge] * .8 + l * .2
    for cx, cy, w, h in ((28, 12, 6, 5), (50, 34, 7, 5), (52, 11, 4, 4)):
        c = (np.abs(x - cx) < w / 2) & (np.abs(y - cy) < h / 2)
        img[c] = img[c] * .82 + b * .18
    m = (x < 1) | (y < 1)
    img[m] = img[m] * .6 + l * .4
    m = (x > N - 1) | (y > N - 1)
    img[m] = img[m] * .4 + e * .6
    return from_oklab(img).astype(np.uint8)


def frame(rig, W, f, w):
    """Camera fitted to the face cubes."""
    V, _, ok = rig.quads(W)
    if f.get('only'):
        keep = rig._sub([n for n in f['only'] if n in rig.names]) or rig._sub([f['bone']])
    else:
        keep = bones(rig, f)
    P = V[ok & np.isin(rig.B, list(keep))].reshape(-1, 3)
    c = (P.min(0) + P.max(0)) / 2
    lo, hi = 1., 2000.
    for _ in range(30):
        d = (lo + hi) / 2
        s = Camera(c, d, f['yaw'], f['pitch'], 24, w, w).project(P)
        ok2 = s[:, 2].min() > .5 and max(np.ptp(s[:, 0]), np.ptp(s[:, 1])) < w * f.get('zoom', 1)
        lo, hi = (lo, d) if ok2 else (d, hi)
    s = Camera(c, hi, f['yaw'], f['pitch'], 24, w, w).project(P)
    sh = ((w - s[:, 0].min() - s[:, 0].max()) / 2 + f['shift'][0] * w, (w - s[:, 1].min() - s[:, 1].max()) / 2 + f['shift'][1] * w)
    return Camera(c, hi, f['yaw'], f['pitch'], 24, w, w, sh)


def draw(rig, W, cam, f, w, face=None):
    """(rgba, depth) at w x w. Everything that is not the face steps back: darker and a little into the ground colour."""
    V, Nn, ok = rig.quads(W)
    P = cam.project(V.reshape(-1, 3)).reshape(-1, 4, 3)
    ok &= P[..., 2].min(1) > .5
    fac = light(cam, Nn)
    if face is not None:
        fac = fac * np.where(np.isin(rig.B, list(face)), 1.0, f.get('body', .74))[:, None]
    img, dep = np.zeros((w, w, 4)), None
    tr = np.isin(rig.B, list(rig.trans))
    a, q = np.nonzero(ok & ~tr)[0], np.nonzero(ok & tr)[0]
    q = q[np.argsort(-P[q][..., 2].mean(1))]
    for ch in range(3):                                          # the rasteriser shades grey, so one pass per channel tint
        t = Target(w, w, (0, 0, 0, 0))
        t.draw(P[a], rig.UVs[a], fac[a, ch], rig.tex, rig.glow, cull=rig.cull[a], ids=a)
        if len(q):
            t.draw(P[q], rig.UVs[q], fac[q, ch], rig.tex, rig.glow, cull=np.zeros(len(q)), mode=1, ids=q)
        c = np.asarray(t.image(1)).reshape(w, w, 4)
        img[..., ch] = c[..., ch]
        img[..., 3] = np.maximum(img[..., 3], c[..., 3])
        dep = t.dep
    return img.astype(np.uint8), dep, t.ids


def bones(rig, f):
    if f['bone'] not in rig.names:
        f['bone'] = rig.rig['sockets']['head']['bone']
    return rig._sub([f['bone']]) - rig._sub([n for n in f.get('skip', ()) if n in rig.names])


def eyes_seen(rig, W, f, w=96):
    """How well both eyes show in this pose: closed lids and turned heads score low."""
    V, Nn, ok = rig.quads(W)
    cam = frame(rig, W, f, w)
    P = cam.project(V.reshape(-1, 3)).reshape(-1, 4, 3)
    a = np.nonzero(ok & (P[..., 2].min(1) > .5) & ~np.isin(rig.B, list(rig.trans)))[0]
    t = Target(w, w)
    t.draw(P[a], rig.UVs[a], np.ones(len(a)), rig.tex, None, cull=rig.cull[a], ids=a)
    b = rig.B[t.ids[t.ids >= 0]]
    return sum(math.sqrt((b == rig.names.index(e)).sum()) for e in f['eyes'] if e in rig.names)


def pose(rig, f):
    """Clip, second and world matrices. The clip's moment is given (t) or the one where the eyes show best."""
    clip = next((c for c in f.get('clips', ('select', 'idle')) if c in rig.clips), None)
    if clip is None:
        return 'bind', 0, rig.bind()
    L = rig.clips[clip]['length']
    if 't' in f:
        ts = [min(f['t'], L)]
    else:
        ts = list(np.linspace(0, L, 14)[1:-1])
    Ws = rig.play(clip, ts, look=f.get('look', (0, 0)))
    if len(ts) == 1:
        return clip, ts[0], Ws[0]
    s = [eyes_seen(rig, W, f) for W in Ws]
    i = int(np.argmax(np.round(s, 1)))
    return clip, ts[i], Ws[i]


def ink(spr, dep):
    """Contour inside the figure: a pixel right behind a much nearer one goes dark, as an outline would."""
    d = np.where(dep < 1e8, dep, np.nan).reshape(N, K, N, K).swapaxes(1, 2).reshape(N, N, -1)
    with np.errstate(all='ignore'):
        import warnings
        warnings.simplefilter('ignore')
        d = np.nanmedian(d, -1)
    d = np.where(np.isnan(d), 1e9, d)
    unit = np.nanmedian(d[d < 1e8]) * math.tan(math.radians(12)) * 2 / N       # model units per pixel
    P = np.pad(d, 1, constant_values=1e9)
    near = np.minimum.reduce([P[1:-1, :-2], P[1:-1, 2:], P[:-2, 1:-1], P[2:, 1:-1]])
    m = (spr[..., 3] > 0) & (d - near > max(3.2 * unit, 1.6)) & (near < 1e8)
    c = to_oklab(spr[m][:, :3])
    c[:, 0] *= .52
    c[:, 1:] *= .85
    spr[m, :3] = from_oklab(c)
    return spr


def render(hero, over=None):
    rig, f = Rig(hero), {**dict(bone='head', yaw=-28, pitch=3, zoom=.9, shift=(0, 0), eyes=('pupil_l', 'pupil_r')), **FACE.get(hero, {}), **(over or {})}
    clip, t, W = pose(rig, f)
    w = N * K
    img, dep, _ = draw(rig, W, frame(rig, W, f, w), f, w, bones(rig, f))
    return reduce(ink(cells(img), dep)), '%s %.2f' % (clip, t)


def finish(hero, spr):
    on = spr[..., 3] > 0
    bg = back(hero).astype(float)
    out = rgb(GROUND.get(hero, GROUND['krynia'])[4])

    def mv(m, dx, dy):
        P = np.pad(m, 2)
        return P[2 - dy:2 - dy + N, 2 - dx:2 - dx + N]
    ol = np.zeros_like(on)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1)):
        ol |= mv(on, dx, dy)
    ol &= ~on
    sh = (mv(on | ol, 2, 2) | mv(on | ol, 1, 1)) & ~on & ~ol
    bg[sh] = from_oklab(to_oklab(bg[sh]) * .62 + to_oklab(out) * .38)
    bg[ol] = out
    bg[on] = spr[on][:, :3]
    return Image.fromarray(bg.round().astype(np.uint8), 'RGB')


def main(names):
    os.makedirs(OUT, exist_ok=True)
    done = {}
    for h in names or HEROES:
        try:
            spr, info = render(h)
            im = finish(h, spr)
        except SystemExit as e:
            print('%-8s skipped: %s' % (h, e))
            continue
        except Exception as e:                                   # a model may be half written while its author works
            print('%-8s FAILED: %r' % (h, e))
            continue
        done[h] = im
        im.save(os.path.join(PREV, 'icons_portrait%s.png' % h) if h.startswith('_') else os.path.join(OUT, h + '.png'))
        print('%-8s %s' % (h, info))
    S = Image.new('RGB', (4 * 330 + 10, 2 * 330 + 60), (16, 18, 28))
    for i, h in enumerate(names or HEROES):
        if h in done:
            S.paste(done[h].resize((320, 320), 0), (10 + i % 4 * 330, 10 + i // 4 * 330))
            S.paste(done[h].resize((34, 34), 0), (10 + i * 44, 672))
    p = os.environ.get('PORTRAITS_OUT', os.path.join(PREV, 'icons_portraits.png'))
    S.save(p)
    print(p)


if __name__ == '__main__':
    main(sys.argv[1:])
