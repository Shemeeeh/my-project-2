"""One ground per hero: a clear colour and a simple pattern. The ultimate gets rays, the passive sits in a darker medallion."""
import numpy as np

from _pix import N, _CX, _CY, from_oklab, rgb, to_oklab

#          edge       body       pattern    light      outline of the subject
GROUND = {
    'hopsa':   ('#3f8a7c', '#5fae96', '#79c4a8', '#a2dcbd', '#2c1a26'),
    'krynia':  ('#662c30', '#964a35', '#ab5d40', '#cf8456', '#2a1420'),
    'kafel':   ('#a08a74', '#d2be98', '#b7a184', '#ebdcb8', '#2a1628'),
    'pomalu':  ('#434c30', '#697042', '#7e8550', '#a3a768', '#241d1f'),
    'sirkiel': ('#2d3344', '#465064', '#59647a', '#7b889a', '#191824'),
    'zefka':   ('#74205a', '#a83478', '#bf4c8c', '#dd7aaa', '#1c0f24'),
    'bolko':   ('#1d6072', '#2f8794', '#46a0a6', '#7cc8c2', '#231723'),
    'glusza':  ('#0f211f', '#1c3a35', '#274b43', '#3f6c5d', '#070f12'),
}


def _pattern(hero):
    x, y = _CX.astype(int), _CY.astype(int)
    if hero == 'hopsa':                         # square moons, hopping
        c, r = x // 8, (y + 4 * (x // 8 % 2)) // 8
        u, v = x % 8, (y + 4 * (c % 2)) % 8
        return (u >= 2) & (u <= 5) & (v >= 2) & (v <= 5) & ~((u >= 3) & (u <= 4) & (v >= 3) & (v <= 4))
    if hero == 'krynia':                        # calm waves
        w = np.array([0, 0, 1, 2, 2, 2, 1, 0])
        return (y + w[x % 8]) % 7 == 3
    if hero == 'kafel':                         # tiles
        return (x % 11 == 10) | (y % 11 == 10)
    if hero == 'pomalu':                        # kelp hanging down
        w = np.array([0, 0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1])
        k = (x + w[(y + 3 * (x // 7)) % 14]) % 7
        return (k == 2) | (k == 3)
    if hero == 'sirkiel':                       # graph paper
        return (x % 6 == 1) | (y % 6 == 1)
    if hero == 'zefka':                         # paper-cut diamonds
        u, v = x % 10 - 4.5, y % 10 - 4.5
        d = np.abs(u) + np.abs(v)
        return (d <= 4) & (d > 1.5)
    if hero == 'bolko':                         # bubbles
        m = np.zeros((N, N), bool)
        for cx, cy, r in ((5, 26, 4.2), (27, 7, 5.2), (13, 5, 2.6), (25, 24, 3.2), (4, 11, 2.4), (15, 29, 2.2), (17, 16, 5.6)):
            m |= np.abs(np.hypot(_CX - cx, _CY - cy) - r) < .55
        return m
    if hero == 'glusza':                        # rings of a sound nobody hears
        d = np.hypot(_CX - 16, _CY + 3)
        return (d % 7) < 2


def ground(hero, kind):
    e, b, p, l, _ = [to_oklab(rgb(c)) for c in GROUND[hero]]
    img = np.tile(b, (N, N, 1))
    d = np.hypot(_CX - 16, _CY - 16)
    if kind == 'ult':
        a = (np.degrees(np.arctan2(_CY - 16, _CX - 16)) + 9) % 45
        m = a < 22.5
        img[m] = b * .45 + l * .55
        img[~m] = b * .85 + e * .15
    else:
        m = _pattern(hero)
        img[m] = p
    s = (_CX + _CY) / 64                       # light falls in from the top left, in three flat steps
    for lo, hi, t, q in ((0, .30, .16, l), (.70, .86, .16, e), (.86, 1.01, .34, e)):
        m = (s >= lo) & (s < hi)
        img[m] = img[m] * (1 - t) + q * t
    if kind == 'passive':
        m = d > 14.6
        img[m] = img[m] * .35 + e * .65
        m = (d > 13.6) & (d <= 14.6)
        img[m] = img[m] * .5 + l * .5
    x, y = _CX.astype(int), _CY.astype(int)
    m = (x == 0) | (y == 0)
    img[m] = img[m] * .6 + l * .4
    m = (x == N - 1) | (y == N - 1)
    img[m] = img[m] * .4 + e * .6
    return from_oklab(img).astype(float)
