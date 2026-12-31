"""Bolko's own effect textures: light on a ball of glass, glass that bursts (4 frames), light on the floor under water. White-mint, code tints them."""
import math
import os
import random
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/main/resources/assets/niskowoda/textures/fx/')
W, M, S = (255, 255, 255), (228, 251, 240), (178, 228, 211)


def save(name, a):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(OUT + name + '.png')


def ball(n=44):
    """The light that sits on a glass ball and turns with the viewer: hard rim, a soft band inside it, a bent window upper left, its echo lower right."""
    a = np.zeros((n, n, 4))
    y, x = np.mgrid[0:n, 0:n] + .5 - n / 2
    r, R = np.hypot(x, y), n / 2 - .5
    ang = np.degrees(np.arctan2(-y, x)) % 360                                  # 0 = right, 90 = up

    def put(k, c, al):
        a[k, :3] = c
        a[k, 3] = np.maximum(a[k, 3], al)
    band = lambda lo, hi: (r > R - hi) & (r <= R - lo)
    arc = lambda m, w: np.abs((ang - m + 180) % 360 - 180) < w
    put(r <= R - 1, S, 10)
    put(band(6, 9), S, 22)
    put(band(3.5, 6), S, 46)
    put(band(1, 3.5), S, 86)
    put(band(0, 1.05), M, 190)
    put(band(0, 1.05) & (arc(125, 48) | arc(305, 38)), W, 255)
    put(band(1, 2.1) & arc(128, 30), W, 225)
    put(band(1, 3.2) & arc(303, 24), M, 190)
    put(band(3.4, 4.4) & arc(300, 13), W, 150)
    # the window: a patch in polar coordinates with a cross in it
    q, w = (R - r), (ang - 132 + 180) % 360 - 180
    win = (q > 4.6) & (q < 13.6) & (np.abs(w) < 25)
    put(win & ~((np.abs(q - 9) < .6) | (np.abs(w) < 2.4)), W, 232)
    put((q > 15) & (q < 16.2) & (np.abs(w - 4) < 12), W, 90)
    save('bolko_szklo', a)


def pop(n=64, frames=4):
    """The wall breaks into splinters that fly apart and turn. Seen from the front, crisp triangles with a lit edge."""
    rnd = random.Random(5)
    bits = [(i * 360 / 15 + rnd.uniform(-8, 8), rnd.uniform(.75, 1.25), rnd.uniform(0, 360), rnd.uniform(-60, 60), rnd.uniform(.85, 1.1)) for i in range(15)]
    bits += [(rnd.uniform(0, 360), rnd.uniform(.45, .7), rnd.uniform(0, 360), rnd.uniform(-90, 90), rnd.uniform(.35, .6)) for _ in range(9)]
    a = np.zeros((n * frames, n, 4))
    y, x = np.mgrid[0:n, 0:n] + .5 - n / 2
    for f, (rad, size, al) in enumerate(((17.5, 6.6, 255), (22, 5.4, 245), (26, 3.8, 215), (29, 2.2, 160))):
        g = np.zeros((n, n, 4))
        if f == 0:                                                              # the first frame still remembers the ball
            r = np.hypot(x, y)
            k = np.abs(r - 18.4) < .8
            g[k] = (*M, 120)
        for ang, big, turn, spin, far in bits:
            t = math.radians(ang)
            cx, cy, s = math.cos(t) * rad * far, -math.sin(t) * rad * far, size * big
            b = math.radians(turn + spin * f)
            pts = [(cx + math.cos(b + d) * s * l, cy + math.sin(b + d) * s * l) for d, l in ((0, 1.25), (2.2, .8), (3.9, .7))]
            e = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                L = max(math.hypot(bx - ax, by - ay), 1e-6)
                e.append(((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / L)
            e = np.array(e)
            inside = (e > -.35).all(0) | (e < .35).all(0)
            near = np.abs(e[0]) < 1
            g[inside] = (*S, al * .62)
            g[inside & near] = (*W, al)
            g[inside & (np.abs(e[1]) < .8)] = (*M, al * .85)
        a[f * n:(f + 1) * n] = g
    save('bolko_pek', a)


def caustics(n=96):
    """Net of light on the floor of an aquarium, faded to a round edge."""
    rnd = random.Random(11)
    p = np.array([((i + .5 + rnd.uniform(-.42, .42)) * 14, (j + .5 + rnd.uniform(-.42, .42)) * 14) for i in range(-1, 8) for j in range(-1, 8)])
    y, x = np.mgrid[0:n, 0:n] + .5
    x = x + 2.2 * np.sin(y / 7.)
    y = y + 2.2 * np.sin(x / 6.)
    d = np.sort(np.hypot(x[..., None] - p[:, 0], y[..., None] - p[:, 1]), -1)
    e = d[..., 1] - d[..., 0]
    a = np.zeros((n, n, 4))
    for w, c, al in ((3.0, S, 60), (1.6, M, 130), (.7, W, 235)):
        a[e < w] = (*c, al)
    yy, xx = np.mgrid[0:n, 0:n] + .5 - n / 2
    r = np.hypot(xx, yy) / (n / 2)
    a[..., 3] *= np.select([r < .72, r < .84, r < .93, r < .985], [1, .75, .5, .25], 0)
    save('bolko_swiatlo', a)


ball()
pop()
caustics()
