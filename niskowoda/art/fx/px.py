"""Tiny pixel painting kit shared by art/fx/fx.py and art/ui/ui.py.

A picture is a float array (h, w, 4), channels 0..1. Shapes are boolean or distance arrays on pixel centres, so every edge is a clean pixel edge.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEX = os.path.join(ROOT, 'src/main/resources/assets/niskowoda/textures')
PREVIEW = os.path.join(ROOT, 'art/preview')


def hx(c, a=1.0):
    c = c.lstrip('#')
    if len(c) == 8:
        a = int(c[6:8], 16) / 255
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [a])


def blank(w, h):
    return np.zeros((h, w, 4))


def grid(w, h, cx=None, cy=None):
    """Pixel centres relative to a point (default: the middle)."""
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    y, x = np.mgrid[0:h, 0:w]
    return x + 0.5 - cx, y + 0.5 - cy


def put(img, mask, col):
    """Replace pixels under a mask. col: '#hex', (v, a) grey or rgba."""
    if isinstance(col, str):
        col = hx(col)
    elif len(col) == 2:
        col = np.array([col[0]] * 3 + [col[1]])
    img[mask] = col
    return img


def over(dst, src, x=0, y=0):
    """Alpha composite src onto dst at a position (clipped)."""
    H, W = dst.shape[:2]
    h, w = src.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1:
        return dst
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    d = dst[y0:y1, x0:x1]
    a = s[..., 3:4]
    oa = a + d[..., 3:4] * (1 - a)
    rgb = np.where(oa > 0, (s[..., :3] * a + d[..., :3] * d[..., 3:4] * (1 - a)) / np.maximum(oa, 1e-6), 0)
    dst[y0:y1, x0:x1] = np.concatenate([rgb, oa], -1)
    return dst


def art(text, pal, flip=False):
    """Pixel art from letters; '.' and ' ' are empty. pal: letter -> '#hex' or (value, alpha)."""
    rows = [r.strip() for r in text.strip('\n').split('\n')]
    rows = [r for r in rows if r]
    w = max(len(r) for r in rows)
    out = blank(w, len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in '. ':
                continue
            c = pal[ch]
            out[y, x] = hx(c) if isinstance(c, str) else np.array([c[0]] * 3 + [c[1]]) if len(c) == 2 else c
    return out[:, ::-1].copy() if flip else out


def stroke(w, h, pts, r0, r1=None):
    """Distance based brush along a polyline; radius goes from r0 to r1. Returns mask-like signed value (<0 inside)."""
    x, y = grid(w, h, 0, 0)
    r1 = r0 if r1 is None else r1
    pts = [tuple(p) for p in pts]
    seg = [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(seg) or 1
    best = np.full((h, w), 1e9)
    run = 0
    for (a, b), l in zip(zip(pts, pts[1:]), seg):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / max(l * l, 1e-9), 0, 1)
        d = np.hypot(x - a[0] - t * dx, y - a[1] - t * dy)
        best = np.minimum(best, d - (r0 + (r1 - r0) * (run + t * l) / total))
        run += l
    return best


def poly(w, h, pts, ss=8, share=0.5):
    """Filled polygon, a pixel is taken when at least `share` of it is covered."""
    im = Image.new('L', (w * ss, h * ss), 0)
    ImageDraw.Draw(im).polygon([(px * ss, py * ss) for px, py in pts], fill=255)
    a = np.asarray(im, float).reshape(h, ss, w, ss).mean((1, 3)) / 255
    return a >= share


def shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape[:2]
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = m[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def grow(m, diag=False):
    o = m | shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)
    if diag:
        o |= shift(m, 1, 1) | shift(m, -1, 1) | shift(m, 1, -1) | shift(m, -1, -1)
    return o


def outline(img, col, diag=False):
    """Paints a one pixel outline around everything opaque."""
    m = img[..., 3] > 0
    return put(img, grow(m, diag) & ~m, col)


def to_image(img):
    a = np.clip(np.round(img * 255), 0, 255).astype(np.uint8)
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a, 'RGBA')


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = to_image(img) if isinstance(img, np.ndarray) else img
    im.save(path, optimize=True)
    return im


FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 11)


def sheet(items, path, scale=4, width=1960, grounds=('#1d2230', '#cfc6b2'), frames_of=None, tint=None, pad=10, label=True):
    """Contact sheet: every picture on a dark and on a light ground. items: list of (name, PIL image)."""
    cells = []
    for name, im in items:
        n = (frames_of or {}).get(name, 1)
        if n > 1:                                                # show frames side by side
            fh = im.height // n
            wide = Image.new('RGBA', (im.width * n, fh))
            for i in range(n):
                wide.paste(im.crop((0, i * fh, im.width, (i + 1) * fh)), (i * im.width, 0))
            im = wide
        cells.append((name, im.resize((im.width * scale, im.height * scale), Image.NEAREST)))
    rows, row, x = [], [], pad
    for name, im in cells:
        w = max(im.width * 2 + 4, 7 * len(name) if label else 0)
        if row and x + w + pad > width:
            rows.append(row); row, x = [], pad
        row.append((x, name, im)); x += w + pad
    rows.append(row)
    H = pad + sum(max(im.height for _, _, im in r) + 16 + pad for r in rows)
    out = Image.new('RGB', (width, H), '#5a5d66')
    d = ImageDraw.Draw(out); y = pad
    for r in rows:
        for x, name, im in r:
            if label:
                d.text((x, y), name, fill='#ffffff', font=FONT)
            for i, g in enumerate(grounds):
                bg = Image.new('RGBA', im.size, g); bg.alpha_composite(im); out.paste(bg.convert('RGB'), (x + i * (im.width + 4), y + 14))
        y += max(im.height for _, _, im in r) + 16 + pad
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path, optimize=True)
    return out
