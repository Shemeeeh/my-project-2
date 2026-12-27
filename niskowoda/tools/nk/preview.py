"""Review sheets, rendered from the written files.

    cd niskowoda/tools
    python3 -m nk.preview <id>                       art/preview/<id>_sheet.png
    python3 -m nk.preview <id> --clip run            <id>_run.png     ten frames, 3/4 and side view
    python3 -m nk.preview <id> --at primary:0.22     <id>_at.png      one moment, large, four views
    python3 -m nk.preview <id> --clips               <id>_clips.png   every clip, eight small frames each
    python3 -m nk.preview <id> --face head           <id>_face.png    close-up of a bone and its children
    python3 -m nk.preview <id> --texture             <id>_texture.png 6x, base and glow
Options: --frames N, --yaw DEG (0 front, 90 its right hand side, 180 back), --pitch DEG, --look YAW,PITCH, --show bone,bone,
--dark (night light, to judge the glow)
"""
import argparse
import math
import sys
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .fast import Target
from .model import paths
from .runtime import Rig

BG = np.array([164, 170, 168], float)
GROUND = np.array([128, 131, 124], float)
SS = 2


def font(n):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


class Camera:
    """yaw 0 looks at the front, 90 at the model's right hand side, 180 at the back. Units are model units."""

    def __init__(self, target, dist, yaw, pitch, fov, w, h, shift=(0, 0)):
        a, b = math.radians(yaw), math.radians(pitch)
        d = np.array([math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)])
        self.pos = np.asarray(target, float) + d * dist
        self.f = -d
        r = np.cross(self.f, [0, 1, 0])
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.r, self.f)
        self.F = h / 2 / math.tan(math.radians(fov) / 2)
        self.w, self.h, self.yaw, self.shift = w, h, yaw, shift

    def project(self, P):
        q = P - self.pos
        z = q @ self.f
        zz = np.maximum(z, 1e-3)
        return np.stack([self.w / 2 + self.F * (q @ self.r) / zz + self.shift[0], self.h / 2 - self.F * (q @ self.u) / zz + self.shift[1], z], -1)

    def shade(self, N):
        """Minecraft's face light (top 1, bottom .5, sides .8/.6), turned a little so 3/4 views show form."""
        a = math.radians(self.yaw + 35)
        fz = np.array([math.sin(a), 0, -math.cos(a)])
        z = (N @ fz) ** 2
        y = N[:, 1] ** 2
        x = np.clip(1 - y - z, 0, 1)
        return x * 0.6 + z * 0.8 + y * np.where(N[:, 1] > 0, 1.0, 0.5)


def ground(cam, tgt, W=None, rig=None, half=96, step=4, scroll=(0, 0), shadow=9.0, center=(0, 0)):
    """Flat blocks with a soft contact shadow."""
    g = np.arange(-half, half, step, float)
    X, Z = [a.ravel() for a in np.meshgrid(g, g)]
    V = np.stack([np.stack([X, 0 * X, Z], -1), np.stack([X + step, 0 * X, Z], -1), np.stack([X + step, 0 * X, Z + step], -1),
                  np.stack([X, 0 * X, Z + step], -1)], 1)
    V[..., 1] -= 0.02
    cx, cz = X + step / 2 - scroll[0], Z + step / 2 - scroll[1]
    chk = ((np.floor(cx / 16) + np.floor(cz / 16)) % 2)
    line = ((np.floor(cx / step) % 4 == 0) | (np.floor(cz / step) % 4 == 0))
    c = GROUND + chk[:, None] * 7 - line[:, None] * 5
    r = np.hypot(X + step / 2 - center[0], Z + step / 2 - center[1])
    c = c * (1 - 0.34 * np.clip(1 - r / shadow, 0, 1) ** 0.8)[:, None]
    fade = np.clip((r - half * 0.45) / (half * 0.5), 0, 1)[:, None]
    c = c * (1 - fade) + BG * fade
    flat = np.concatenate([c, np.full((len(c), 1), 255.)], 1)
    P = cam.project(V.reshape(-1, 3)).reshape(-1, 4, 3)
    tgt.draw(P, np.zeros((len(P), 4, 2)), 1.0, np.zeros((1, 1, 4), np.uint8), mode=2, flat=flat)


def boxes(cam, tgt, items, color=(150, 152, 156)):
    from .geom import FACES, face_rect
    V, N = [], []
    for lo, hi in items:
        for f in FACES:
            o, u, v, n = face_rect(f, lo, hi)
            V.append([o, o + u, o + u + v, o + v]), N.append(n)
    V, N = np.array(V), np.array(N)
    s = cam.shade(N)[:, None]
    flat = np.concatenate([np.array(color, float) * s, np.full((len(V), 1), 255.)], 1)
    tgt.draw(cam.project(V.reshape(-1, 3)).reshape(-1, 4, 3), np.zeros((len(V), 4, 2)), 1.0, np.zeros((1, 1, 4), np.uint8), mode=2, flat=flat)


def human(cam, tgt, x=0.0, z=0.0, color=(150, 152, 156)):
    """A 1.8 block person."""
    k = 28.8 / 32
    b = [((-4, 24, -4), (4, 32, 4)), ((-4, 12, -2), (4, 24, 2)), ((-7.9, 12, -2), (-4.1, 24, 2)), ((4.1, 12, -2), (7.9, 24, 2)),
         ((-3.9, 0, -2), (-.1, 12, 2)), ((.1, 0, -2), (3.9, 12, 2))]
    o = np.array([x, 0, z])
    boxes(cam, tgt, [(np.array(lo) * k + o, np.array(hi) * k + o) for lo, hi in b], color)


def draw(rig, W, cam, tgt, mode='lit', only=None, light=1.0, scale=1.0, show=False):
    """mode lit | unlit | black"""
    V, N, ok = rig.quads(W, show)
    if only is not None:
        ok &= np.isin(rig.B, list(only))
    V = V * scale
    P = cam.project(V.reshape(-1, 3)).reshape(-1, 4, 3)
    s = cam.shade(N) * light if mode == 'lit' else np.full(len(V), 1.0 if mode == 'unlit' else 0.12)
    glow = rig.glow if mode != 'black' else None
    tr = np.isin(rig.B, list(rig.trans))
    a = ok & ~tr
    tex = rig.tex
    if mode == 'black':
        tex = tex.copy()
        tex[..., :3] = 160
    tgt.draw(P[a], rig.UVs[a], s[a], tex, glow, cull=rig.cull[a], ids=np.nonzero(a)[0])
    a = np.nonzero(ok & tr)[0]
    if len(a):
        a = a[np.argsort(-P[a][..., 2].mean(1))]
        tgt.draw(P[a], rig.UVs[a], s[a], tex, glow, cull=np.zeros(len(a)), mode=1, ids=a)


def bounds(rig, Ws, only=None, scale=1.0):
    P = []
    for W in Ws:
        V, _, ok = rig.quads(W)
        if only is not None:
            ok &= np.isin(rig.B, list(only))
        P.append(V[ok].reshape(-1, 3))
    P = np.concatenate(P) * scale
    return P


def fit(P, yaw, pitch, fov, w, h, margin=0.88, target=None):
    """Camera that frames the points."""
    c = (P.min(0) + P.max(0)) / 2 if target is None else target
    lo, hi = 1.0, 4000.0
    for _ in range(26):
        d = (lo + hi) / 2
        cam = Camera(c, d, yaw, pitch, fov, w, h)
        s = cam.project(P)
        ok = s[:, 2].min() > 0.1 and np.ptp(s[:, 0]) < w * margin and np.ptp(s[:, 1]) < h * margin
        lo, hi = (lo, d) if ok else (d, hi)
    return c, hi, recentre(P, c, hi, yaw, pitch, fov, w, h)


def recentre(P, c, d, yaw, pitch, fov, w, h):
    s = Camera(c, d, yaw, pitch, fov, w, h).project(P)
    return (w - s[:, 0].min() - s[:, 0].max()) / 2, (h - s[:, 1].min() - s[:, 1].max()) / 2


def shot(rig, W, w, h, yaw, pitch, fov, c, d, mode='lit', sh=(0, 0), gnd=True, extra=None, scroll=(0, 0), only=None, bg=None, light=1.0,
         scale=1.0, ss=SS, show=False):
    t = Target(w * ss, h * ss, tuple(BG if bg is None else bg) + (255,))
    cam = Camera(c, d, yaw, pitch, fov, w * ss, h * ss, (sh[0] * ss, sh[1] * ss))
    if light < 1:
        t.col[..., :3] *= light * 0.8
    if gnd:
        V, _, ok = rig.quads(W)
        f = V[ok].reshape(-1, 3) * scale
        low = f[f[:, 1] < f[:, 1].min() + 10]
        ctr = (low.min(0) + low.max(0)) / 2
        r = np.ptp(low, axis=0)[[0, 2]].max() / 2 + 4
        ground(cam, t, scroll=scroll, shadow=r, center=(ctr[0], ctr[2]))
        if light < 1:
            t.col[..., :3] *= light
    if extra:
        extra(cam, t)
    draw(rig, W, cam, t, mode, only, light, scale, show)
    return Image.fromarray(t.image(ss)[..., :3])


class Sheet:
    def __init__(self, w, h, bg=(58, 60, 64)):
        self.im = Image.new('RGB', (w, h), bg)
        self.d = ImageDraw.Draw(self.im)

    def put(self, im, x, y, label=None, size=16):
        self.im.paste(im, (x, y))
        if label:
            f = font(size)
            b = self.d.textbbox((0, 0), label, font=f)
            self.d.rectangle((x + 4, y + 4, x + 12 + b[2], y + 10 + b[3]), fill=(40, 42, 46))
            self.d.text((x + 8, y + 6), label, font=f, fill=(226, 226, 220))

    def save(self, path, quiet=False):
        self.im.save(path)
        if not quiet:
            print('wrote', path)
        return path


def rest(rig, look=(0, 0)):
    """Idle at its first frame with settled springs."""
    if 'idle' in rig.clips:
        return rig.play('idle', [0.0], look=look, warm=2.5)[0]
    return rig.bind()


VIEWS = [(0, 'front'), (45, '3/4 right'), (90, 'its right side'), (135, 'back right'), (180, 'back'), (225, 'back left'), (270, 'its left side'), (315, '3/4 left')]


def sheet(id, rig=None, W=None, name='sheet', title='', look=(0, 0), show=False):
    t0 = time.time()
    rig = rig or Rig(id)
    W = rest(rig, look) if W is None else W
    k = rig.rig.get('scale', 1.0)
    P = bounds(rig, [W], scale=k)
    S = Sheet(2000, 1700)
    c = (P.min(0) + P.max(0)) / 2
    c[[0, 2]] *= 0.5
    d = max(fit(P, y, 12, 30, 500, 500, 0.9, c)[1] for y, _ in VIEWS)
    for i, (y, n) in enumerate(VIEWS):
        S.put(shot(rig, W, 500, 500, y, 12, 30, c, d, sh=recentre(P, c, d, y, 12, 30, 500, 500), scale=k, show=show), (i % 4) * 500, (i // 4) * 500, n)
    cc, dd, sh = fit(P, 32, 6, 40, 700, 700, 0.86)
    side = P[:, 0].min() - 14
    S.put(shot(rig, W, 700, 700, 32, 6, 40, cc, dd, sh=sh, scale=k, show=show), 0, 1000, 'hero shot ' + title)
    ds = max(fit(P, y, 0, 20, 325, 330, 0.92, c)[1] for y in (0, 90, 180))
    for i, (y, n) in enumerate(((0, 'silhouette front'), (90, 'side'), (180, 'back'))):
        S.put(shot(rig, W, 325, 330, y, 0, 20, c, ds, 'black', sh=recentre(P, c, ds, y, 0, 20, 325, 330), gnd=False, bg=(186, 190, 186), scale=k), 700 + i * 325, 1000, n, 13)
    cu, du, su = fit(P, 32, 12, 30, 325, 330, 0.92)
    S.put(shot(rig, W, 325, 330, 32, 12, 30, cu, du, 'unlit', sh=su, bg=(120, 122, 122), gnd=False, scale=k), 1675, 1000, 'unlit', 13)
    # in game, true 1080p pixels, FOV 70
    fov = 2 * math.degrees(math.atan(math.tan(math.radians(35)) * 370 / 1080))
    tall = P[:, 1].max()
    hx = P[:, 0].max() + 13
    S.put(shot(rig, W, 520, 370, 205, 14, fov, (hx / 2, max(tall, 28.8) * 0.47, 0), max(72, max(tall, 28.8) * 2.5, (hx + np.abs(P[:, [0, 2]]).max()) * 1.7), scale=k, show=show,
               extra=lambda cam, t: human(cam, t, hx, 0)), 700, 1330, 'third person, 1:1 pixels, 1.8 m human', 13)
    x = 1220
    for dist in (25, 40):
        for y in (20, 160):
            w = 97
            f = 2 * math.degrees(math.atan(math.tan(math.radians(35)) * 185 / 1080))
            im = shot(rig, W, w, 185, y, 6, f, (hx / 2, max(tall, 28) / 2, 0), 16 * dist, scale=k, extra=lambda cam, t: human(cam, t, hx, 0))
            S.put(im.resize((w * 2, 370), 0), x, 1330, '%d blocks' % dist, 13)
            x += w * 2 + 1
    return S.save(paths(id)['sheet'] + '_%s.png' % name)


def frames(rig, clip, n):
    L = rig.clips[clip]['length']
    loop = rig.clips[clip]['loop'] is True
    return np.arange(n) * L / n if loop else np.linspace(0, L, n)


def strip(id, clip, n=10, yaw=35, pitch=10, rig=None, look=(0, 0), show=False):
    rig = rig or Rig(id)
    if clip not in rig.clips:
        raise SystemExit('no clip %r, there are: %s' % (clip, ' '.join(rig.clips)))
    ts = frames(rig, clip, n)
    Ws = rig.play(clip, ts, look=look)
    k = rig.rig.get('scale', 1.0)
    P = bounds(rig, Ws, scale=k)
    P = np.concatenate([P, [[P[:, 0].mean(), 0, P[:, 2].mean()]]])
    cols = 5 if n > 6 else n
    rows = math.ceil(n / cols)
    w = 2000 // cols
    asp = np.ptp(P[:, 1]) / max(np.hypot(np.ptp(P[:, 0]), np.ptp(P[:, 2])), 1)
    h = int(w * np.clip(asp * 1.15, 0.7, 1.15))
    S = Sheet(w * cols, h * rows * 2)
    v = rig.travel(clip) * k
    for r, (y, p) in enumerate(((yaw, pitch), (90, 2))):
        c, d, sh = fit(P, y, p, 30, w, h, 0.94)
        for i, W in enumerate(Ws):
            s = -v * ts[i]
            S.put(shot(rig, W, w, h, y, p, 30, c, d, sh=sh, scroll=(s[0], s[2]), scale=k, show=show), (i % cols) * w, (r * rows + i // cols) * h,
                  '%s %.2f s' % (clip, ts[i]), 14)
    return S.save(paths(id)['sheet'] + '_%s.png' % clip)


def moment(id, clip, t, look=(0, 0), show=False):
    rig = Rig(id)
    W = rig.play(clip, [t], look=look)[0]
    k = rig.rig.get('scale', 1.0)
    P = bounds(rig, [W], scale=k)
    S = Sheet(1800, 1800)
    for i, (y, p) in enumerate(((35, 8), (0, 4), (90, 4), (205, 14))):
        c, d, sh = fit(P, y, p, 34, 900, 900, 0.9)
        S.put(shot(rig, W, 900, 900, y, p, 34, c, d, sh=sh, scale=k, show=show), (i % 2) * 900, (i // 2) * 900, '%s @ %.2f' % (clip, t))
    return S.save(paths(id)['sheet'] + '_at.png')


def overview(id, n=8, yaw=40):
    rig = Rig(id)
    k = rig.rig.get('scale', 1.0)
    names = list(rig.clips)
    w, h = 220, 230
    half = math.ceil(len(names) / 1)
    S = Sheet(w * n, h * half)
    for r, c in enumerate(names):
        ts = frames(rig, c, n)
        Ws = rig.play(c, ts)
        P = bounds(rig, Ws, scale=k)
        cc, d, sh = fit(P, yaw, 10, 30, w, h, 0.95)
        for i, W in enumerate(Ws):
            S.put(shot(rig, W, w, h, yaw, 10, 30, cc, d, sh=sh, scale=k), i * w, r * h, '%s %.2f' % (c, ts[i]), 11)
    return S.save(paths(id)['sheet'] + '_clips.png')


def face(id, bone, yaw=None, look=(0, 0), show=False):
    rig = Rig(id)
    if bone not in rig.names:
        raise SystemExit('no bone %r, there are: %s' % (bone, ' '.join(rig.names)))
    W = rest(rig, look)
    only = rig._sub([bone])
    P = bounds(rig, [W], only)
    S = Sheet(1950, 1300)
    ys = (0, 35, -35, 90, 180) if yaw is None else (yaw,) * 5
    for i, y in enumerate(ys):
        s = 1300 if i == 0 else 325
        p = (4, 12, -8, 4, 10)[i]
        s, x, yy = ((1300, 0, 0), (650, 1300, 0), (325, 1300, 650), (325, 1625, 650), (325, 1300, 975))[i]
        c, d, sh = fit(P, y, p, 26, s, s, 0.86)
        S.put(shot(rig, W, s, s, y, p, 26, c, d, sh=sh, gnd=False, bg=(140, 146, 146), show=show), x, yy, bone if i == 0 else None)
    c, d, sh = fit(P, 20, 8, 26, 325, 325, 0.86)
    S.put(shot(rig, W, 325, 325, 20, 8, 26, c, d, 'unlit', sh=sh, gnd=False, only=only, bg=(120, 122, 122)), 1625, 975, 'unlit', 12)
    return S.save(paths(id)['sheet'] + '_face.png')


def texture(id):
    rig = Rig(id)
    k = 6 if rig.tw <= 256 else 4
    ims = [rig.tex] + ([rig.glow] if rig.glow is not None else [])
    S = Sheet((rig.tw * k + 10) * len(ims), rig.th * k)
    chk = np.indices((rig.th, rig.tw)).sum(0) % 2 * 14 + 92
    for i, a in enumerate(ims):
        A = a[..., 3:] / 255.0
        o = (a[..., :3] * A + chk[..., None] * (1 - A)).astype(np.uint8)
        S.put(Image.fromarray(o).resize((rig.tw * k, rig.th * k), 0), i * (rig.tw * k + 10), 0)
    return S.save(paths(id)['sheet'] + '_texture.png')


def main(argv=None):
    a = argparse.ArgumentParser(prog='nk.preview', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('id')
    a.add_argument('--clip'), a.add_argument('--at'), a.add_argument('--clips', action='store_true'), a.add_argument('--face')
    a.add_argument('--texture', action='store_true'), a.add_argument('--frames', type=int, default=10), a.add_argument('--yaw', type=float)
    a.add_argument('--pitch', type=float, default=10), a.add_argument('--look', default='0,0'), a.add_argument('--show'), a.add_argument('--dark', action='store_true')
    o = a.parse_args(argv)
    look = tuple(float(x) for x in o.look.split(','))
    t0 = time.time()
    if o.dark:
        global shot
        base = shot
        shot = lambda *x, **k: base(*x, **{**k, 'light': 0.35})
    show = bool(o.show)
    if o.clip:
        strip(o.id, o.clip, o.frames, 35 if o.yaw is None else o.yaw, o.pitch, look=look, show=show)
    elif o.at:
        c, t = o.at.split(':')
        moment(o.id, c, float(t), look, show)
    elif o.clips:
        overview(o.id)
    elif o.face:
        face(o.id, o.face, o.yaw, look, show)
    elif o.texture:
        texture(o.id)
    else:
        sheet(o.id, look=look, show=show)
    print('%.1f s' % (time.time() - t0))


if __name__ == '__main__':
    main()
