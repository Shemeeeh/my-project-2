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

#        s   crest  back  curl         north: middle, bay, shoulder, corner; west: low saddle in front of the sun; south-west, south
KEYS = [(0, 119, 5, .70), (16, 122, 5, .85), (32, 116, 8, .60), (44, 104, 18, .20), (56, 97, 25, .05), (72, 98, 25, .10), (83, 110, 16, .60),
        (94, 121, 8, 1.0), (108, 128, 6, .95), (122, 131, 5, .65), (138, 127, 4, .30), (152, 110, 2, .10), (162, 97, 0, 0), (182, 94, 0, 0),
        (206, 92, 0, 0), (230, 95, 0, .05), (248, 104, 0, .45), (264, 114, 0, .85), (282, 119, 0, 1.0), (300, 110, 0, .60), (318, 102, 0, .25),
        (338, 111, 0, .70), (354, 123, 0, 1.0), (372, 121, 0, 1.0), (390, 111, 0, .55), (408, 105, 1, .30), (424, 109, 3, .50)]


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
    """reach, droop, thickness of the falling lip, and its fingers: 0..1, a tooth every 5 to 8 blocks"""
    k = along(CURL, s)
    j = noise.fbm(s, 3, 0, 13, 2, 902) - .5
    f = smooth((noise.value(s, 0, 0, 3.1, 931) - .42) / .30) * smooth((k - .15) / .4)
    return 3 + 11 * k + 6 * j * k + 6 * k * f, 3 + 11 * k + 4 * j * k, 3.2 + 4 * k, f


QC = 4.0                                        # the crest line stands this far behind the foot
# the Eye: at the north-west corner the crest breaks sideways, to the south, and closes a ring around the low sun
EZ, EY = -44.0, 112.0                           # its middle, straight in line with Falochron
EX = -148                                       # it begins here and runs out of the world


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
        # the water runs up the face, leans over the higher it gets and is drawn out thin towards the lip
        sway = 11 * (noise.fbm(S, V * .4, 0, 40, 2, 903) - .5)
        lean = S + sway + 22 * np.clip(h, 0, 1) ** 2.4 - 6 * h
        pull = 1 + .9 * smooth((h - .35) / .6)                              # streaks get narrower on the way up
        a, b = (noise.fbm(lean / 9.0 * k, V * .012, 0, 1.0, 2, 904) for k in (1.0, 1.9))
        m = smooth((h - .42) / .45)
        flow = a * (1 - m) + b * m
        toe = 6.5 * np.exp(-(h / .10) ** 1.5) * (0.5 + noise.fbm(S, 1, 0, 9, 2, 905)) * np.where(S < 262, 1, .3)
        push = toe - (3 + 6 * fK) * np.sin(np.pi * np.clip(h / .92, 0, 1)) ** 1.2 + (1.5 + 2 * fK) * smooth((h - .8) / .2)
        push = push + 4.2 * (flow - .5) * np.sin(np.pi * np.clip(h, 0, 1)) ** .7 + 4 * (noise.fbm(S, V * .6, 0, 34, 2, 906) - .5)
        self.push, self.h2 = push, h
        self.ix = np.round(s * 2).astype(int).clip(0, S.size - 1)
        self.flat = lambda v: v[:, self.ix].astype(np.float32)
        front = self.flat(push)
        # back of the wave: long swell down to the sea that waits behind it
        sea = np.minimum(H - 3, 91 + 3.5 * np.sin((s * .35 + q) / 3.4 + 4 * noise.fbm(X, 0, Z, 40, 2, 907)) * smooth(q / 10) + 5 * (noise.fbm(X, 5, Z, 26, 2, 908) - .5))
        crown = 3.0 * np.clip(noise.fbm(s, 7, q * .4, 5, 2, 909) - .42, 0, 1) * (1 + 1.5 * K)
        self.back = back = np.where(q > QC, H - (H - sea) * smooth((q - QC) / (18 + 8 * K)), H) + crown * np.exp(-((q - QC) / 4) ** 2)
        body = (q + front > 0) & (Y + .5 <= back) & (q > QC - 9 - 5 * K)
        body |= (q + front > 0) & (Y + .5 <= H - 7 - 5 * K)
        Lr, D, T0, F = (v.astype(np.float32) for v in lip(s))
        u = (QC - q) / (Lr + QC)
        uc = np.clip(u, 0, 1)
        self.top = top = np.where(u > 0, H + crown * (1 - uc) ** 2 - D * uc ** 2.5, back)
        self.edge = edge = (1 - u) * (Lr + QC)                               # blocks to the edge of the lip
        drip = F * K * 5 * np.clip(noise.value(s, 5, q, 2.1, 932) - .25, 0, 1) * (edge < 3.5)
        under = top - (1.6 + T0 * (1 - uc) ** 1.2) - drip
        self.lip = tip = (u >= 0) & (u <= 1) & (Y + .5 <= top) & (Y + .5 > under)
        self.solid = (body | tip) & (q > -30) & (Y < 143)
        self.tone = self._tone(S, V, h, flow, fK, K, u, edge, F)
        self._eye()
        # glass alone hangs over the hollow face, so that the sun falls through the lip as in real water
        air = np.maximum.accumulate(~self.solid & (Y > 44), axis=0)
        self.over = self.solid & air

    def _tone(self, S, V, h, flow, fK, K, u, edge, F):
        s, q, Y, X, Z = self.s, self.q, self.Y, self.X, self.Z
        # face: indigo foot, light crest, and streaks that follow the water
        t = np.interp(h, [0, .12, .30, .50, .72, .90, 1.0], [0, .5, 1.3, 2.3, 3.3, 4.2, 4.9])
        t = t + np.where(flow > .56, .4 + 1.3 * smooth((flow - .56) / .12), -1.0 * smooth((.44 - flow) / .12)) * smooth((h - .04) / .15)
        # foam drawn out of the crest: long fingers that grow thin on the way down, a lace edge around them
        pen = np.abs(flow - .60)
        thick = .012 + .02 * noise.fbm(S, V, 0, 22, 2, 913) + (.10 + .16 * fK) * smooth((h - .74) / .26) ** 1.5
        gate = noise.fbm(S, V * .5, 0, 26, 2, 911) + .9 * smooth((h - .55) / .4) - .62
        t = np.where((gate > -.04) & (pen < thick + .035), np.maximum(t, 5.4), t)
        t = np.where((gate > 0) & (pen < thick), 6.5, t)
        # foam that ran out over the sand
        f = 1.6 * (noise.fbm(S, V * 2, 0, 8, 3, 914) + .25) - h / .045
        t = np.where(f > .35, 6.5, np.where(f > 0, 5.4, t))
        t, fl = self.flat(t), self.flat(flow)
        # the falling lip: glass above and below, foam where it breaks
        fringe = 1.2 + (3.5 * F + 5 * noise.fbm(s, 11, 0, 6, 2, 918)) * (0.3 + .7 * K)
        o = 3.7 + 1.5 * (fl - .5) + .8 * u
        o = np.where(edge < fringe, 6.5, np.where(edge < fringe + 1.8, 5.4, o))
        t = np.where(self.lip, np.where(Y + 2.5 > self.top, o, np.maximum(np.minimum(t, 4.4), o)), t)
        # the sea behind: calm dark water, foam on the swell
        r = noise.ridge(X + .4 * Z, 0, Z, 44, 915)
        b = 2.6 + 3.2 * (noise.fbm(s, 0, q * 2.5, 15, 2, 916) - .5) - 1.2 * smooth((q - 8) / 20)
        b = np.where(r > .95, 6.5, np.where(r > .90, 5.4, b))
        t = np.where((q > QC) & (Y + 4 > self.back), b, t)
        # a crown of foam along the crest line, thick here and thin there
        crest = 1.0 + 7.0 * np.clip(noise.fbm(s, 21, 0, 9, 2, 919) - .30, 0, 1) * (0.5 + .5 * K) - np.abs(q - QC + 1)
        c = np.where(crest > 0, 6.5, np.where(crest > -1.6, 5.4, 0))
        return np.where(Y + 3 > self.top, np.maximum(t, c), t)

    def _eye(self):
        X, Y, Z = self.X[None] + .5, self.Y + .5, self.Z[None] + .5
        e = np.clip((EX - X) / 20.0, 0, 1)
        dz, dy = Z - EZ, Y - EY
        r = np.hypot(dz, dy)
        th = np.arctan2(dy, dz)                                                # 0 = south, 90 = up, 180 = north
        R2 = 18.5 - 4 * e + 1.2 * (noise.fbm(X, Y * .5, Z * .5, 9, 2, 941) - .5)
        R1 = 22.5 + 8.5 * smooth(e * 1.5)
        ro = np.hypot(dz + 9.5, dy + 1.5)
        comb = 5 * noise.value(X, 0, 0, 3.0, 942)                              # the tip ends in fingers
        near = (X < EX + .1) & (self.d[None] > 1.5)
        claw = near & (ro < R1) & (r > R2) & ((dz < 0) | (dy > -4 + 1.5 * comb)) & (Y > 84)
        hole = near & (r <= R2) & (Y > 95 + 1.5 * noise.fbm(X, 0, Z, 12, 2, 943))
        self.solid = (self.solid & ~hole) | (claw & (Y < 143))
        a = np.degrees(th)
        a = np.where(a < -90, a + 360, a)                                      # 0 tip ... 90 top ... 200 where it leaves the wall
        band = noise.fbm(e * 26 + a * .05, a / 90.0, 0, 5.5, 2, 944)
        t = np.interp(a, [-20, 30, 90, 150, 215], [4.4, 4.0, 3.2, 2.2, 1.4])
        t = t + np.where(band > .56, 1.2, np.where(band < .42, -.9, 0))
        rim = R1 - ro
        t = np.where(rim < 1.8 + 3 * noise.fbm(X, a / 9.0, 0, 5, 2, 945), np.where(noise.fbm(X, a / 6.0, 0, 4, 2, 946) > .42, 6.5, 5.4), t)
        lead = (a - 3 * comb)
        t = np.where((a < 60) & (a > -60) & (lead < 22), np.where(lead < 14, 6.5, 5.4), t)
        t = np.where((np.abs(band - .6) < .03) & (a > 10), 5.6, t)
        self.tone = np.where(claw, t, self.tone)
        self.eye = claw


# skin and what shines through it, from the foot to the crest
SKIN = [(N + 'wave_abyss', N + 'black_silt'), (N + 'wave_deep', N + 'black_silt'), (N + 'wave_mid', 'blue_ice'), (N + 'wave_glass', 'blue_ice'),
        (N + 'wave_pale', 'packed_ice'), (N + 'wave_lace', 'snow_block'), (N + 'wave_foam', 'snow_block')]


def shell(m):
    """Cells of m that touch something else; the edges of the world and the middle line do not count."""
    p = np.pad(m, 1, mode='edge')
    return m & ~(p[2:, 1:-1, 1:-1] & p[:-2, 1:-1, 1:-1] & p[1:-1, 2:, 1:-1] & p[1:-1, :-2, 1:-1] & p[1:-1, 1:-1, 2:] & p[1:-1, 1:-1, :-2])


ALL = (-168, 32, -120, -1, 143, 119)
cell = lambda a: lambda X, Y, Z: a[Y - 32, Z + 120, X + 168]


def water(w, wave):
    k = np.clip(np.floor(wave.tone + .22 * (noise.white(wave.X, wave.Y, wave.Z, 921) - .5)), 0, len(SKIN) - 1).astype(np.uint8)
    wave.skin = skin = shell(wave.solid)
    w.put(ALL, cell(wave.solid & ~skin & ~wave.over), By(cell(k), [b for _, b in SKIN]))
    w.put(ALL, cell(skin), By(cell(k), [a for a, _ in SKIN]))


def spray(w, wave):
    """Drops that left the lip and never came down."""
    s, q, H = wave.s[None], wave.q[None], wave.H[None]
    K = along(CURL, wave.s)[None]
    Lr = lip(wave.s)[0][None]
    out = -q - Lr                                                              # in front of the edge
    up = wave.Y - H
    near = np.exp(-(np.maximum(out, 0) / 5.0) - np.maximum(up, 0) / 5.0 - np.maximum(-up - 12, 0) / 3.0)
    p = near * K * .075 * smooth((noise.fbm(s, 3, 0, 14, 2, 951) - .35) / .3) * (out > -Lr - 2)
    m = (noise.white(wave.X, wave.Y, wave.Z, 952) < p) & ~wave.solid & (wave.Y > 100) & (wave.Y < 143)
    w.put(ALL, cell(m), {N + 'wave_foam': 4, 'snow[layers=4]': 2, 'snow[layers=2]': 2}, where='air')


def seabed(w, wave):
    w.terrain(-168, -120, -1, 119, lambda X, Z: 36.5 + 5 * (noise.fbm(X, 0, Z, 22, 3, 3) - .4) + 2 * noise.fbm(X, 9, Z, 6, 2, 4),
              [(2, P['dno']), (None, 'stone')])


def build(w, rng):
    wave = Wave()
    seabed(w, wave)
    water(w, wave)
    spray(w, wave)
    # nobody leaves over the edge: the old water line stays as an invisible wall
    w.put((-168, 44, -120, -1, 118, 119), lambda X, Y, Z: (ring(X, Z) > 0) & (ring(X, Z) <= 1.2), 'barrier', 'air')
