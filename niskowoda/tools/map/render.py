#!/usr/bin/env python3
"""Previews of the arena (reads arena.bin.gz; --build runs the zones first without saving).
  render.py persp [names...|all]   perspective shots from the named cameras (nkmap/cameras.py), or --cam x,y,z --at x,y,z
  render.py top [y ...]            top-down maps cut at these heights (default: the four floors)
  render.py section [x ...]        cross-sections north-south; use z=NN for a west-east one
  render.py sheet                  contact sheet of all cameras
Options: --out DIR --size 1280x720 --ss 2 --fov 70 --sun 1 (fake sun shadows) --marks (tracks, buildings, camps) --arena FILE"""
import argparse, json, os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nkmap import X0, Y0, Z0, SX, SY, SZ
from nkmap import io as arena_io
from nkmap.states import RES, ROOT
from nkmap.scene import Scene
from nkmap.cameras import CAMS

DATA = os.path.join(RES, 'data', 'niskowoda', 'arena')
FONT = None
for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
    if os.path.exists(f):
        FONT = f


def font(n):
    return ImageFont.truetype(FONT, n) if FONT else ImageFont.load_default()


def load_markers():
    m, e = os.path.join(DATA, 'markers.json'), os.path.join(DATA, 'layout_extra.json')
    return (json.load(open(m)) if os.path.exists(m) else {}), (json.load(open(e)) if os.path.exists(e) else {})


TEAM = {'a': (.36, .42, 1.0), 'b': (1.0, .35, .31), 'n': (.9, .9, .9)}
SIZE = {'LAMP_SMALL': (2.2, 8), 'LAMP_BIG': (2.8, 11), 'CRANE_SMALL': (2.2, 7), 'CRANE_BIG': (2.8, 10), 'BELL': (4.5, 7)}


def mark_boxes(M, E):
    b = []
    def add(p, w, h, c, a=1.0, d=None):
        d = d or w
        b.append((p[0] - w / 2, p[1], p[2] - d / 2, p[0] + w / 2, p[1] + h, p[2] + d / 2, *c, a))
    for s in M.get('structures', []):
        if s['type'] == 'GATE':
            add(s['pos'], 1, 7, TEAM[s['team']], .55, 9)
        else:
            add(s['pos'], *SIZE[s['type']], TEAM[s['team']], .8)
    for l in M.get('lanes', []):
        for p, q in zip(l[:-1], l[1:]):
            n = max(1, int(np.hypot(q[0] - p[0], q[2] - p[2])))
            for t in np.arange(n) / n:
                add([p[i] + (q[i] - p[i]) * t for i in range(3)], .3, .12, (.95, .95, .95), .9)
    for c in M.get('camps', []):
        add(c['pos'], 1.2, 1.6, (.75, .45, .85), .9)
    for k, l in M.get('mantas', {}).items():
        for p in l:
            add(p, .7, .4, TEAM[k[0]], .9)
    for l in M.get('links', []):
        add(l['a'], .8, .25, (.3, .95, .8), .9), add(l['b'], .5, .25, (.2, .6, .5), .9)
    for h in E.get('scale_figures', []):
        add(h, .8, 2.0, (.85, .25, .75), 1)
    return np.array(b, np.float32).reshape(-1, 10)


def draw_marks(dr, M, sc, ox, oz, ylo, yhi, f):
    P = lambda p: ((p[0] - ox) * sc, (p[2] - oz) * sc)
    rgb = lambda c: tuple(int(255 * v) for v in c)
    for l in M.get('lanes', []):
        for p, q in zip(l[:-1], l[1:]):
            if ylo <= p[1] <= yhi:
                dr.line([P(p), P(q)], fill=(250, 250, 250), width=2)
    for s in M.get('structures', []):
        if ylo <= s['pos'][1] <= yhi:
            x, y = P(s['pos'])
            dr.rectangle([x - 6, y - 6, x + 6, y + 6], outline=(0, 0, 0), fill=rgb(TEAM[s['team']]))
            dr.text((x + 8, y - 7), s['type'].lower(), fill=(0, 0, 0), font=f)
    for key, col in (('camps', (160, 90, 200)), ('shops', (240, 220, 90))):
        for s in M.get(key, []):
            if ylo <= s['pos'][1] <= yhi:
                x, y = P(s['pos'])
                dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=col, outline=(0, 0, 0))
    for l in M.get('links', []):
        if ylo <= l['a'][1] <= yhi:
            dr.line([P(l['a']), P(l['b'])], fill={'geyser': (40, 220, 200), 'slide': (40, 160, 60), 'drop': (230, 140, 40)}[l['type']], width=2)
            x, y = P(l['a'])
            dr.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(0, 0, 0))


def top_map(sc, M, ycut, ylow, path, scale=4, marks=True):
    """First block at or below ycut, shaded by height relative to the floor; everything under ylow is dark."""
    w = sc.w
    col = sc.assets.top_colors(w.pal, sc.baked)
    vis = np.array([n not in ('minecraft:air', 'minecraft:barrier', 'minecraft:light') for n in w.pal.names])
    a = w.a[:ycut - Y0 + 1]
    v = vis[a][::-1]
    d = np.argmax(v, axis=0)
    y = ycut - d
    zz, xx = np.ogrid[:SZ, :SX]
    c = col[w.a[y - Y0, zz, xx]]
    h = y.astype(float)
    gx, gz = np.zeros_like(h), np.zeros_like(h)
    gx[:, 1:] = h[:, 1:] - h[:, :-1]
    gz[1:] = h[1:] - h[:-1]
    sh = 1 + np.clip((gx + gz) * .10, -.35, .3)
    depth = np.clip((y - ylow) / max(1, ycut - ylow), -1.2, 1)
    sh = sh * np.where(depth < 0, .55 + .2 * depth, .85 + .25 * depth)
    im = np.clip(c * sh[..., None], 0, 255).astype(np.uint8)
    im[d == 0] = (im[d == 0] * .35 + np.array([40, 44, 60]) * .65).astype(np.uint8)       # solid at the cut: outside
    im = Image.fromarray(im).resize((SX * scale, SZ * scale), Image.NEAREST)
    dr = ImageDraw.Draw(im, 'RGBA')
    f = font(11)
    for x in range(-160, 168, 20):
        dr.line([((x - X0) * scale, 0), ((x - X0) * scale, SZ * scale)], fill=(255, 255, 255, 40 if x else 110))
        dr.text(((x - X0) * scale + 2, 2), str(x), fill=(255, 255, 255), font=f)
    for z in range(-120, 120, 20):
        dr.line([(0, (z - Z0) * scale), (SX * scale, (z - Z0) * scale)], fill=(255, 255, 255, 40 if z else 110))
        dr.text((2, (z - Z0) * scale + 2), str(z), fill=(255, 255, 255), font=f)
    if marks:
        draw_marks(dr, M, scale, X0, Z0, ylow - 3, ycut, f)
    dr.text((8, SZ * scale - 20), f'cut at y {ycut}', fill=(255, 255, 255), font=font(14))
    im.save(path)


def section(sc, at, axis, path):
    """Orthographic look at the cut plane, with height lines."""
    w = sc.w
    keep = w.a.copy()
    if axis == 'x':
        w_, h_ = 1500, 560
        half = 45
        cut = sc.a.copy()
        cut[:, :, :at - X0] = 0
        sc.a = np.ascontiguousarray(cut)
        im = sc.shot((at - .02, 88, 0), (at + 10, 88, 0), size=(w_, h_), ortho=half, sun=0)
        px = h_ / (2 * half)
        u0 = 0 - (w_ / 2) / px
        lab = lambda y: h_ / 2 - (y - 88) * px
    else:
        w_, h_ = 1800, 500
        half = 46
        cut = sc.a.copy()
        cut[:, at - Z0 + 1:, :] = 0
        sc.a = np.ascontiguousarray(cut)
        im = sc.shot((-60, 88, at + 1.02), (-60, 88, at - 10), size=(w_, h_), ortho=half, sun=0)
        px = h_ / (2 * half)
        lab = lambda y: h_ / 2 - (y - 88) * px
    sc.a = np.ascontiguousarray(keep)
    im = Image.fromarray(im)
    dr = ImageDraw.Draw(im, 'RGBA')
    for y in (48, 58, 64, 68, 76, 90, 110):
        dr.line([(0, lab(y)), (im.width, lab(y))], fill=(255, 60, 60, 90))
        dr.text((4, lab(y) - 13), f'y {y}', fill=(200, 0, 0), font=font(12))
    dr.text((60, 6), f'{axis} = {at}', fill=(0, 0, 0), font=font(16))
    im.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['persp', 'top', 'section', 'sheet'])
    ap.add_argument('names', nargs='*')
    ap.add_argument('--out', default=os.path.join(ROOT, 'art', 'preview'))
    ap.add_argument('--size', default='1280x720')
    ap.add_argument('--ss', type=int, default=1)
    ap.add_argument('--fov', type=float, default=70)
    ap.add_argument('--sun', type=float, default=0)
    ap.add_argument('--marks', action='store_true')
    ap.add_argument('--build', action='store_true')
    ap.add_argument('--zones')
    ap.add_argument('--arena', default=os.path.join(DATA, 'arena.bin.gz'))
    ap.add_argument('--cam'), ap.add_argument('--at'), ap.add_argument('--look', default=None)
    a = ap.parse_args()
    t0 = time.time()
    if a.build or a.zones:
        import build
        w = build.build_world(a.zones.split(',') if a.zones else None, verbose=False)
    else:
        w = arena_io.read_arena(a.arena)
    sc = Scene(w)
    if sc.assets.missing:
        print('no asset yet for:', ', '.join(sorted(sc.assets.missing)[:12]))
    M, E = load_markers()
    os.makedirs(a.out, exist_ok=True)
    size = tuple(int(v) for v in a.size.split('x'))
    if a.marks:
        sc.boxes = mark_boxes(M, E)
    out = []
    if a.mode == 'persp':
        jobs = {}
        if a.cam:
            jobs['custom'] = ([float(v) for v in a.cam.split(',')], [float(v) for v in a.at.split(',')], a.look or 'day')
        for n in (list(CAMS) if a.names == ['all'] else a.names):
            jobs.update({k: v for k, v in CAMS.items() if k == n or k.startswith(n)})
        for n, (p, t, look) in jobs.items():
            im = sc.shot(p, t, size, a.fov, a.look or look, a.sun, a.ss)
            f = os.path.join(a.out, f'map_{n}.png')
            Image.fromarray(im).save(f)
            out.append(f)
    elif a.mode == 'sheet':
        cols, tw, th = 4, 480, 270
        rows = -(-len(CAMS) // cols)
        sheet = Image.new('RGB', (cols * tw, rows * (th + 18)), (24, 26, 32))
        dr = ImageDraw.Draw(sheet)
        for i, (n, (p, t, look)) in enumerate(CAMS.items()):
            im = Image.fromarray(sc.shot(p, t, (tw, th), a.fov, look, a.sun, 2))
            x, y = i % cols * tw, i // cols * (th + 18)
            sheet.paste(im, (x, y + 18))
            dr.text((x + 4, y + 2), n, fill=(235, 235, 235), font=font(12))
        f = os.path.join(a.out, 'map_sheet.png')
        sheet.save(f)
        out.append(f)
    elif a.mode == 'top':
        cuts = [(int(v), int(v) - 6) for v in a.names] or [(140, 60), (82, 75), (71, 63), (62, 57), (53, 47)]
        for c, lo in cuts:
            f = os.path.join(a.out, f'map_top_{c}.png')
            top_map(sc, M, c, lo, f, marks=not a.zones)
            out.append(f)
    else:
        for v in a.names or ['-1', '-30', '-50', '-66', '-82', 'z=43', 'z=-45']:
            ax, at = ('z', int(v[2:])) if v.startswith('z=') else ('x', int(v))
            f = os.path.join(a.out, f'map_section_{ax}{at}.png')
            section(sc, at, ax, f)
            out.append(f)
    print('\n'.join(out))
    print(f'{time.time() - t0:.1f} s')


if __name__ == '__main__':
    main()
