"""Colour: OKLab maths, hue-shifted ramps. All public colours are '#rrggbb' strings or (r,g,b) 0..255."""
import numpy as np

_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])
_M1i, _M2i = np.linalg.inv(_M1), np.linalg.inv(_M2)

TEAM = ('#5B6CFF', '#FF5A4F')


def rgb(c):
    """'#rrggbb' or (r,g,b) -> uint8 array of 3."""
    if isinstance(c, str):
        c = c.lstrip('#')
        if len(c) == 3:
            c = ''.join(ch * 2 for ch in c)
        return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)
    return np.asarray(c, float)[:3].round().clip(0, 255).astype(np.uint8)


def hexs(c):
    return '#%02x%02x%02x' % tuple(int(v) for v in rgb(c))


def to_oklab(c):
    c = np.asarray(c, float) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.cbrt(lin @ _M1.T) @ _M2.T


def _lin(lab):
    return ((np.asarray(lab, float) @ _M2i.T) ** 3) @ _M1i.T


def from_oklab(lab):
    lin = np.clip(_lin(lab), 0, 1)
    s = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return (s * 255).round().clip(0, 255).astype(np.uint8)


def to_lch(c):
    L, a, b = to_oklab(rgb(c))
    return float(L), float(np.hypot(a, b)), float(np.degrees(np.arctan2(b, a)) % 360)


def from_lch(L, C, h):
    """OKLCH -> rgb, chroma reduced until the colour is inside sRGB (never clips the hue)."""
    L = float(np.clip(L, 0.02, 0.985))
    r = np.radians(h)
    for _ in range(40):
        lin = _lin([L, C * np.cos(r), C * np.sin(r)])
        if lin.min() > -0.002 and lin.max() < 1.002:
            break
        C *= 0.94
    return from_oklab([L, C * np.cos(r), C * np.sin(r)])


def _turn(h, target, amount):
    d = (target - h + 180) % 360 - 180
    return h + np.clip(d, -amount, amount)


class Ramp:
    """Colours ordered dark -> light. `mid` is the index painted at level 0.5."""

    def __init__(self, colors, name=None):
        self.colors = np.array([rgb(c) for c in colors], np.uint8)
        self.name = name or hexs(self.colors[len(self.colors) // 2])

    def __len__(self):
        return len(self.colors)

    def __getitem__(self, i):
        return hexs(self.colors[i])

    def hex(self):
        return [hexs(c) for c in self.colors]

    def at(self, level):
        n = len(self.colors)
        return self.colors[np.clip((np.asarray(level) * n).astype(int), 0, n - 1)]

    def tweak(self, dl=0.0, dc=1.0, dh=0.0):
        """A related ramp: lightness offset, chroma factor, hue offset."""
        out = []
        for c in self.colors:
            L, C, h = to_lch(c)
            out.append(from_lch(L + dl, C * dc, h + dh))
        return Ramp(out)

    def mix(self, color, amount=0.3):
        """Every step pulled towards one colour in OKLab (stains, wetness, dust)."""
        t = to_oklab(rgb(color))
        return Ramp([from_oklab(to_oklab(c) * (1 - amount) + t * amount) for c in self.colors])


def ramp(mid, n=6, dark=0.30, light=0.17, shift=26, cool=280, warm=92, sat_dark=None, sat_light=0.72, tint=0.2):
    """Hue-shifted ramp around `mid`.

    dark/light: how far in OKLab lightness the ends go. shift: degrees the hue travels towards
    `cool` in the shadows and `warm` in the lights. sat_*: chroma factor at the ends. tint: how much of `cool`
    is mixed into the darkest step.
    """
    if isinstance(mid, Ramp):
        return mid
    if isinstance(mid, (list, tuple)) and (isinstance(mid[0], str) or not np.isscalar(mid[0])):      # every step given by hand
        return Ramp(mid)
    L, C, h = to_lch(mid)
    if sat_dark is None:                                         # pale colours need richer shadows or they turn grey
        sat_dark = float(np.clip(1.32 - 3.2 * C, 0.86, 1.2))
    k = (n - 1) * 0.52
    out = []
    for i in range(n):
        t = (i - k) / (k if i < k else (n - 1 - k))      # -1..1
        if t < 0:
            a = -t
            LL = L - min(dark, (L - 0.08) * 0.70) * a ** 1.05        # dark colours keep readable shadows
            hh = _turn(h, cool, shift * a ** 0.9)
            CC = C * (1 + (sat_dark - 1) * a)
            r = np.radians(hh)
            t = np.array([CC * np.cos(r), CC * np.sin(r)])             # shadows also take a little of the cool sky
            q = np.radians(cool)
            t = t * (1 - tint * a) + np.array([np.cos(q), np.sin(q)]) * 0.045 * tint * 2.2 * a
            CC, hh = float(np.hypot(*t)), float(np.degrees(np.arctan2(t[1], t[0])))
        else:
            a = t
            LL = L + min(light, 0.972 - L) * a
            hh = _turn(h, warm, shift * 0.75 * a)
            CC = C * (1 + (sat_light - 1) * a)
        out.append(from_lch(LL, CC, hh))
    return Ramp(out)


def skin_ramp(mid, n=6, dark=0.26, light=0.10):
    """Skin: shadows go warm (towards red), never grey or blue."""
    return ramp(mid, n, dark, light, shift=24, cool=18, warm=78, sat_dark=1.2, sat_light=0.8, tint=0.1)


def metal_ramp(mid, n=7, dark=0.32, light=0.28):
    """Metal: longer range, brighter end, so a one-pixel glint reads as polished."""
    c = to_lch(mid)[1]                                           # brass keeps its yellow in the lights, iron goes pale
    return ramp(mid, n, dark, light, shift=30, sat_dark=0.9, sat_light=0.55 + min(c, 0.1) * 3.5, tint=0.2)
