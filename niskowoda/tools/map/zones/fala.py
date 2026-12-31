"""The halted wave and the sea bed around the town. Scenery only: an invisible wall stands on the old water line (ring()),
everything beyond it is a picture. y < 44 kills.

The wave is one implicit shape described along the shore: every column gets s (way along the shore: 0 = north, middle of
the map; 121 = north-west corner; 162-262 = west; 303 = south-west corner; 424 = south, middle) and q (blocks out from the
foot of the water). KEYS gives crest height, how far the water stands back and how much it curls for every s."""
import numpy as np
from nkmap import noise, By, Fam
from nkmap.layout import *
from nkmap.palette import P

NAME = 'fala'
BOUNDS = (-168, 32, -120, -1, 143, 119)
ORDER = 0
BIOME = 'fala'

N = 'niskowoda:'
W0, H0, D0 = 168, 112, 240                      # west half: x -168..-1, y 32..143, z -120..119
AX, BZ, RC, CZ = 147.0, 76.0, 26.0, -2.5        # ring: half sizes, corner radius, centre z
ARC = RC * np.pi / 2
S_NW, S_W0, S_W1, S_SW, S_END = 121.0, 121 + ARC, 221 + ARC, 221 + 2 * ARC, 342 + 2 * ARC

#        s   crest  back  curl
KEYS = [(0, 119, 5, .45), (18, 121, 5, .60), (34, 114, 9, .45), (50, 99, 22, .10), (66, 98, 26, .10), (80, 110, 17, .45),
        (92, 119, 9, .75), (106, 130, 6, 1.0), (128, 136, 4, 1.0), (150, 128, 2, .9), (166, 108, 0, .5), (182, 95, 0, .15),
        (212, 91, 0, 0), (240, 94, 0, .1), (258, 104, 0, .4), (282, 115, 0, .7), (304, 112, 0, .5), (322, 108, 0, .45),
        (340, 119, 0, .9), (356, 127, 0, 1.0), (374, 124, 0, 1.0), (392, 117, 0, .75), (408, 109, 1, .45), (424, 104, 3, .2)]


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def ring(X, Z):
    """Distance to the shore ring, positive = outside."""
    qx, qz = np.abs(X + 0.5) - (AX - RC), np.abs(Z + 0.5 - CZ) - (BZ - RC)
    return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - RC


def shore(X, Z):
    """Way along the shore, see above."""
    u, v = np.abs(X + 0.5), Z + 0.5 - CZ
    ex, ez = AX - RC, BZ - RC
    a_n, a_s = np.arctan2(u - ex, np.maximum(-v - ez, 1e-6)), np.arctan2(v - ez, np.maximum(u - ex, 1e-6))
    s = np.where(v < 0, u, S_END - u)
    s = np.where((u > ex) & (np.abs(v) <= ez), S_W0 + v + ez, s)
    s = np.where((u > ex) & (v < -ez), S_NW + RC * a_n, s)
    return np.where((u > ex) & (v > ez), S_W1 + RC * a_s, s)


def spot(s, d):
    """Inverse: way along the shore and distance out of the ring -> continuous x, z of the west half."""
    ex, ez = AX - RC, BZ - RC
    if s <= S_NW:
        return -s, CZ - BZ - d
    if s <= S_W0:
        a = (s - S_NW) / RC
        return -(ex + np.sin(a) * (RC + d)), CZ - ez - np.cos(a) * (RC + d)
    if s <= S_W1:
        return -(AX + d), CZ - ez + s - S_W0
    if s <= S_SW:
        a = (s - S_W1) / RC
        return -(ex + np.cos(a) * (RC + d)), CZ + ez + np.sin(a) * (RC + d)
    return -(S_END - s), CZ + BZ + d


_t = np.arange(0, 425.0)
_k = np.array(KEYS, float)


def _track(c, sig=5.0):
    v = np.interp(np.arange(-40, 465.0), np.concatenate([-_k[:0:-1, 0], _k[:, 0], 848 - _k[-2::-1, 0]]), np.concatenate([_k[:0:-1, c], _k[:, c], _k[-2::-1, c]]))
    g = np.exp(-(np.arange(-20, 21) / sig) ** 2 / 2)
    return np.convolve(v, g / g.sum(), 'same')[40:465]


CREST, BACK, CURL = _track(1), _track(2), _track(3)
CREST = CREST + 4.0 * (noise.fbm(_t, 0, 0, 17, 2, 901) - .5)
FOOT = 36.0


def along(tab, s):
    return np.interp(s, _t, tab)


def lip(s):
    """reach, droop and thickness of the falling lip"""
    k = along(CURL, s)
    j = noise.fbm(s, 3, 0, 13, 2, 902) - .5
    return 3 + 13 * k + 6 * j * k, 3 + 11 * k + 4 * j * k, 3.5 + 5 * k


QC = 4.0                                        # the crest line stands this far behind the foot


class Wave:
    """All fields of the west half, order [y, z, x]. Everything that belongs to the face is first drawn flat on (s, y)."""

    def __init__(self):
        X, Z = np.arange(-168, 0)[None, :], np.arange(-120, 120)[:, None]
        Y = np.arange(32, 144)[:, None, None].astype(np.float32)
        self.X, self.Y, self.Z = X, Y, Z
        self.s = s = shore(X, Z)
        self.d = ring(X, Z)
        self.q = q = (self.d - along(BACK, s)).astype(np.float32)
        self.H = H = along(CREST, s).astype(np.float32)
        K = along(CURL, s).astype(np.float32)
        # the unrolled face, half a block per step along the shore
        S = np.arange(0, 424.5, .5)[None, :]
        V = np.arange(32, 144)[:, None]
        fH, fK = along(CREST, S), along(CURL, S)
        h = np.clip((V + .5 - FOOT) / (fH - FOOT), 0, 1.2)
        # flow lines run up the face and lean along the shore; the same bands carry relief and colour
        lean = S + 0.30 * (V - 60) + 8 * (noise.fbm(S, V * .5, 0, 36, 2, 903) - .5)
        flow = noise.fbm(lean, V * .11, 0, 8.5, 2, 904)
        toe = 6.5 * np.exp(-(h / .10) ** 1.5) * (0.5 + noise.fbm(S, 1, 0, 9, 2, 905)) * np.where(S < 262, 1, .3)
        push = toe - (3 + 6 * fK) * np.sin(np.pi * np.clip(h / .92, 0, 1)) ** 1.2 + (1.5 + 2 * fK) * smooth((h - .8) / .2)
        push = push + 3.0 * (flow - .5) * np.sin(np.pi * np.clip(h, 0, 1)) + 5 * (noise.fbm(S, V, 0, 30, 2, 906) - .5)
        self.push, self.h2 = push, h
        self.ix = np.round(s * 2).astype(int).clip(0, S.size - 1)
        self.flat = lambda a: a[:, self.ix].astype(np.float32)
        front = self.flat(push)
        # back of the wave: long swell down to the sea that waits behind it
        sea = np.minimum(H - 4, 89 + 3.0 * np.sin((s + q * .5) / 7.5 + 4 * noise.fbm(X, 0, Z, 40, 2, 907)) * smooth(q / 14) + 5 * (noise.fbm(X, 5, Z, 26, 2, 908) - .5))
        crown = 3.4 * np.clip(noise.fbm(s, 7, q * .4, 6, 2, 909) - .40, 0, 1) * (1 + 1.5 * K)
        self.back = back = np.where(q > QC, H - (H - sea) * smooth((q - QC) / (18 + 8 * K)), H) + crown * np.exp(-((q - QC) / 4) ** 2)
        body = (q + front > 0) & (Y + .5 <= back) & (q > QC - 9 - 5 * K)
        body |= (q + front > 0) & (Y + .5 <= H - 7 - 5 * K)
        Lr, D, T0 = (v.astype(np.float32) for v in lip(s))
        u = (QC - q) / (Lr + QC)
        self.u = uc = np.clip(u, 0, 1)
        self.top = top = np.where(u > 0, H + crown * (1 - uc) ** 2 - D * uc ** 2.5, back)
        under = top - (1.6 + T0 * (1 - uc) ** 1.2)
        self.lip = tip = (u >= 0) & (u <= 1) & (Y + .5 <= top) & (Y + .5 > under)
        self.solid = (body | tip) & (q > -26) & (Y < 143)
        self.tone = self._tone(S, V, h, flow, K, Lr)

    def _tone(self, S, V, h, flow, K, Lr):
        s, q, Y, X, Z, u = self.s, self.q, self.Y, self.X, self.Z, self.u
        # face: dark foot, light crest; bands follow the flow
        t = np.interp(h, [0, .10, .32, .50, .70, .86, 1.0], [0, .8, 2.0, 3.4, 5.0, 6.0, 7.0])
        t = t + np.where(flow > .60, 1.6 * smooth((flow - .60) / .12), -1.1 * smooth((.42 - flow) / .16)) * (0.7 + .5 * h)
        # long written lines of foam: the pen presses more and less
        loops = V * .050 + 1.35 * noise.fbm(S, V * .8, 0, 34, 2, 911) + .5 * np.abs(np.sin(S / 13.0 + 3 * noise.fbm(S, 0, 0, 50, 1, 912)))
        fr = np.abs(loops - np.round(loops)) / .050 / 1.6
        line = 3.4 * noise.fbm(S, V, 0, 18, 2, 913) - .9 - fr
        fade = smooth((h - .06) / .2)
        t = np.where((line > 0) & (fade > .3), 8.2, np.where((line > -1.3) & (fade > .3), np.maximum(t + 1.0, 5.6), t))
        # foam that ran out over the sand
        f = 1.6 * (noise.fbm(S, V * 2, 0, 8, 3, 914) + .25) - h / .045
        t = np.where(f > .35, 8.6, np.where(f > 0, 7.2, t))
        t = self.flat(t)
        fl = self.flat(flow)
        # the falling lip: glass above and below, foam where it breaks
        edge = (1 - u) * (Lr + QC)                                              # blocks to the edge of the lip
        fringe = 1.5 + 8 * noise.fbm(s, 11, 0, 5.5, 2, 918) * (0.35 + .65 * K)
        o = 5.0 + 2.6 * (fl - .5) + 1.6 * u
        o = np.where(edge < fringe, 8.6, np.where(edge < fringe + 2.2, 7.3, o))
        t = np.where(self.lip, np.where(Y + 2.5 > self.top, o, np.maximum(t, o)), t)
        # the sea behind: calm dark water, foam streaks along the swell
        r = noise.ridge(X + .4 * Z, 0, Z, 44, 915)
        b = 4.3 + 4.2 * (noise.fbm(s, 0, q * 2.5, 15, 2, 916) - .5) - 1.5 * smooth((q - 8) / 20)
        b = np.where(r > .94, 8.6, np.where(r > .89, 7.0, b))
        t = np.where((q > QC) & (Y + 4 > self.back), b, t)
        # a crown of foam along the crest line, thick here and thin there
        crest = 1.0 + 7.5 * np.clip(noise.fbm(s, 21, 0, 9, 2, 919) - .30, 0, 1) * (0.5 + .5 * K) - np.abs(q - QC + 1)
        c = np.where(crest > 0, 9.2, np.where(crest > -1.6, 7.4, 0))
        return np.where(Y + 3 > self.top, np.maximum(t, c), t)


# skin and what shines through it, from the foot to the crest
SKIN = [(N + 'wave_abyss', N + 'black_silt'), (N + 'wave_abyss', 'snow_block'), (N + 'wave_deep', N + 'black_silt'), (N + 'wave_deep', 'snow_block'),
        (N + 'wave_glass', N + 'black_silt'), (N + 'wave_glass', N + 'plaster_teal'), (N + 'wave_glass', 'snow_block'), (N + 'wave_lace', 'snow_block'),
        (N + 'wave_foam', 'snow_block'), (N + 'wave_foam', 'snow_block'), ('snow_block', 'snow_block')]


def shell(m):
    """Cells of m that touch something else; the edges of the world and the middle line do not count."""
    p = np.pad(m, 1, mode='edge')
    return m & ~(p[2:, 1:-1, 1:-1] & p[:-2, 1:-1, 1:-1] & p[1:-1, 2:, 1:-1] & p[1:-1, :-2, 1:-1] & p[1:-1, 1:-1, 2:] & p[1:-1, 1:-1, :-2])


ALL = (-168, 32, -120, -1, 143, 119)
cell = lambda a: lambda X, Y, Z: a[Y - 32, Z + 120, X + 168]


def water(w, wave):
    k = np.clip(np.floor(wave.tone + .5 * (noise.white(wave.X, wave.Y, wave.Z, 921) - .5)), 0, len(SKIN) - 1).astype(np.uint8)
    skin = shell(wave.solid)
    w.put(ALL, cell(wave.solid & ~skin), By(cell(k), [b for _, b in SKIN]))
    w.put(ALL, cell(skin), By(cell(k), [a for a, _ in SKIN]))


def glow(w, wave):
    """Invisible lights float in front of the hollow face: the lip would throw it into the dark."""
    for i, s in enumerate(np.arange(3, 422, 6.0)):
        H = np.interp(s, _t, CREST)
        for y in range(50 + 3 * (i % 2), int(H) - 3, 6):
            q = -wave.push[y - 32, int(s * 2)] - 2.0
            x, z = spot(s, np.interp(s, _t, BACK) + q)
            lv = 15 if y > 72 else 11
            if s > 270 and y < 74:
                continue
            w.fill(x, y, z, x, y, z, f'light[level={lv}]', where='air')


def seabed(w, wave):
    w.terrain(-168, -120, -1, 119, lambda X, Z: 36.5 + 5 * (noise.fbm(X, 0, Z, 22, 3, 3) - .4) + 2 * noise.fbm(X, 9, Z, 6, 2, 4),
              [(2, P['dno']), (None, 'stone')])


def build(w, rng):
    wave = Wave()
    seabed(w, wave)
    water(w, wave)
    glow(w, wave)
    # nobody leaves over the edge: the old water line stays as an invisible wall
    d = wave.d
    w.put((-168, 44, -120, -1, 118, 119), lambda X, Y, Z: (ring(X, Z) > 0) & (ring(X, Z) <= 1.2), 'barrier', 'air')
