"""The halted wave and the sea bed around the town. Scenery only: an invisible wall stands on the old water line (ring()),
everything beyond it is a picture. y < 44 kills.

The wave is one implicit shape described along the shore: every column gets s (way along the shore: 0 = north, middle of
the map; 121 = north-west corner; 162-262 = west; 303 = south-west corner; 424 = south, middle) and q (blocks out from the
foot of the water). KEYS gives crest height, how far the water stands back and how much it curls for every s.
Wave.tone (0 deep .. 6 foam) picks skin and core from SKIN. The lip is hollow glass: sky light falls through it, there are
no light blocks. At the north-west corner the crest closes to a ring around the low sun (the Eye), in line with Falochron.
Drawings (Art) are stamped into the skin as silhouettes, see the list in decorate(): at = blocks along the shore, minus = west.
The two bays behind Falochron differ: lighthouse, road and tram in the west, steamer and whale bones in the east."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from nkmap import World, noise, By, Fam, Mix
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

#        s   crest  back  curl     Long level crests that break off steeply at both ends, never a peak: a peak reads as a mountain.
#        north: middle, bay, shoulder, corner; west: low saddle in front of the sun; south-west; south
KEYS = [(0, 121, 5, .80), (18, 122, 5, .85), (34, 119, 8, .70), (43, 108, 17, .25), (54, 97, 25, .05), (70, 97, 25, .08), (79, 108, 18, .50),
        (87, 124, 10, .90), (98, 128, 7, 1.0), (122, 131, 5, .80), (138, 129, 4, .40), (150, 114, 2, .10), (162, 97, 0, 0), (182, 94, 0, 0),
        (206, 92, 0, 0), (230, 94, 0, .05), (246, 104, 0, .40), (256, 115, 0, .85), (270, 118, 0, 1.0), (288, 118, 0, .95), (300, 110, 0, .50),
        (312, 103, 0, .25), (326, 104, 0, .30), (336, 114, 0, .75), (346, 122, 0, 1.0), (374, 123, 0, 1.0), (386, 118, 0, .80), (398, 108, 0, .40), (424, 107, 3, .40)]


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


def _track(c, sig=4.0):
    v = np.interp(np.arange(-40, 465.0), np.concatenate([-_k[:0:-1, 0], _k[:, 0], 848 - _k[-2::-1, 0]]), np.concatenate([_k[:0:-1, c], _k[:, c], _k[-2::-1, c]]))
    g = np.exp(-(np.arange(-20, 21) / sig) ** 2 / 2)
    return np.convolve(v, g / g.sum(), 'same')[40:465]


CREST, BACK, CURL = _track(1), _track(2), _track(3)
CREST = CREST + 2.6 * (noise.fbm(_t, 0, 0, 24, 2, 901) - .5)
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
        crown = 1.4 * np.clip(noise.fbm(s, 7, q * .4, 5, 2, 909) - .42, 0, 1) * (1 + 1.5 * K)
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
        calm = fK * smooth((h - .42) / .2) * smooth((1.02 - h) / .1)              # under the lip the light comes from above: even, pale, quiet
        t = np.minimum(t + (3.5 + .8 * (flow - .5) - t) * calm, 4.9 - calm)
        t = t + 1.1 * smooth((S - 140) / 25) * smooth((325 - S) / 30) * smooth((h - .08) / .2)     # far from the lanes the haze eats dark water
        # foam drawn out of the crest: long fingers that grow thin on the way down, a lace edge around them
        pen = np.abs(flow - .60)
        thick = .012 + .02 * noise.fbm(S, V, 0, 22, 2, 913) + (.05 + .06 * fK) * smooth((h - .78) / .22) ** 1.5
        gate = noise.fbm(S, V * .5, 0, 26, 2, 911) + .9 * smooth((h - .55) / .4) - .62 - 1.5 * fK * smooth((h - .48) / .2)
        t = np.where((gate > -.02) & (pen < thick + .02), np.maximum(t, 5.4), t)
        t = np.where((gate > 0) & (pen < thick), 6.5, t)
        # foam that ran out over the sand
        f = 1.6 * (noise.fbm(S, V * 2, 0, 8, 3, 914) + .25) - h / .045
        t = np.where(f > .35, 6.5, np.where(f > 0, 5.4, t))
        t, fl = self.flat(t), self.flat(flow)
        # the falling lip: glass above and below, foam where it breaks
        fringe = 1.0 + (3.0 * F + 4 * noise.fbm(s, 11, 0, 6, 2, 918)) * (0.3 + .7 * K) * np.where(Y + 2.5 > self.top, 1, .55)
        stripe = noise.fbm(s + .25 * q, q * .08, 0, 5.0, 2, 922)
        o = 3.5 + .9 * u + np.where(stripe > .58, .9, np.where(stripe < .42, -1.0, 0)) * (Y + 2.5 > self.top)
        o = np.where(edge < fringe, 6.5, np.where(edge < fringe + 1.8, 5.4, o))
        t = np.where(self.lip, np.where(Y + 2.5 > self.top, o, np.maximum(np.minimum(t, 4.4), o)), t)
        # the sea behind: calm dark water, foam on the swell
        r = noise.ridge(X + .4 * Z, 0, Z, 44, 915)
        b = 2.6 + 3.2 * (noise.fbm(s, 0, q * 2.5, 15, 2, 916) - .5) - 1.2 * smooth((q - 8) / 20)
        b = np.where(r > .95, 6.5, np.where(r > .90, 5.4, b))
        t = np.where((q > QC) & (Y + 4 > self.back), b, t)
        # a crown of foam along the crest line, thick here and thin there
        crest = .6 + 3.6 * np.clip(noise.fbm(s, 21, 0, 9, 2, 919) - .30, 0, 1) * (0.5 + .5 * K) - np.abs(q - QC + 1)
        c = np.where(crest > 0, 6.5, np.where(crest > -1.0, 5.4, 0))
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
        t = np.where(rim < 2.6 + 3.5 * noise.fbm(X, a / 9.0, 0, 5, 2, 945), np.where(noise.fbm(X, a / 6.0, 0, 4, 2, 946) > .42, 6.5, 5.4), t)
        lead = (a - 3 * comb)
        t = np.where((a < 60) & (a > -60) & (lead < 22), np.where(lead < 14, 6.5, 5.4), t)
        t = np.where((np.abs(band - .6) < .03) & (a > 10), 5.6, t)
        self.tone = np.where(claw, t, self.tone)
        self.eye = claw


# skin and what is behind it, from the foot to the crest. The clear water blocks have no top and bottom face, so what is
# behind shows raw on every ledge: keep it in the colour of water
SKIN = [(N + 'wave_abyss', N + 'black_silt'), (N + 'wave_deep', 'dark_prismarine'), (N + 'wave_mid', 'prismarine'), (N + 'wave_glass', 'prismarine'),
        (N + 'wave_pale', N + 'plaster_teal'), (N + 'wave_lace', N + 'plaster_teal'), (N + 'wave_foam', 'snow_block')]


BLUE = [N + 'black_silt', 'blue_ice', 'blue_ice', 'blue_ice', 'packed_ice', 'snow_block', 'snow_block']     # behind closed glass: only tints it
CORE = [b for _, b in SKIN] + BLUE


def shell(m):
    """Cells of m that touch something else; the edges of the world and the middle line do not count."""
    p = np.pad(m, 1, mode='edge')
    return m & ~(p[2:, 1:-1, 1:-1] & p[:-2, 1:-1, 1:-1] & p[1:-1, 2:, 1:-1] & p[1:-1, :-2, 1:-1] & p[1:-1, 1:-1, 2:] & p[1:-1, 1:-1, :-2])


ALL = (-168, 32, -120, -1, 143, 119)
cell = lambda a: lambda X, Y, Z: a[Y - 32, Z + 120, X + 168]


def water(w, wave):
    k = np.clip(np.floor(wave.tone + .22 * (noise.white(wave.X, wave.Y, wave.Z, 921) - .5)), 0, len(SKIN) - 1).astype(np.uint8)
    wave.skin = skin = shell(wave.solid)
    # thin water that is seen from below or from above needs a block with all six faces; the sea behind is not seen through at all
    flat = np.zeros_like(skin)
    flat[1:] |= skin[1:] & ~wave.solid[:-1]
    flat[:-1] |= skin[:-1] & ~wave.solid[1:]
    raw = ndimage.binary_dilation(flat | (wave.over & ~skin), np.ones((3, 3, 3), bool), iterations=2)
    wave.raw = raw
    w.put(ALL, cell(wave.solid & ~skin & ~wave.over), By(cell(k + len(SKIN) * ~wave.raw), CORE))
    w.put(ALL, cell(skin), By(cell(k), [a for a, _ in SKIN]))
    w.put(ALL, cell(flat & wave.over & (k < 5)), 'cyan_stained_glass')
    w.put(ALL, cell(skin & ~wave.over & (k < 5) & (wave.q > QC + 1.5) & (wave.q + wave.flat(wave.push) > 6)), By(cell(k), ['cyan_concrete', 'cyan_concrete', 'cyan_concrete', 'prismarine', 'prismarine']))


def spray(w, wave):
    """Drops that left the lip and never came down: clusters torn off the fingers, single beads further out."""
    s, q, H = wave.s[None], wave.q[None], wave.H[None]
    K = along(CURL, wave.s)[None]
    Lr, _, _, F = (v[None] for v in lip(wave.s))
    out, up = -q - Lr, wave.Y - H                                              # in front of the edge, above the crest
    near = np.exp(-np.maximum(out, 0) / 3.0 - np.maximum(up, 0) / 3.2 - np.maximum(-up - 10, 0) / 3.0)
    p = near * K * smooth((noise.fbm(s, 3, 0, 11, 2, 951) - .52) / .25) * (out > -Lr) * (.4 + F)
    n = noise.white(wave.X, wave.Y, wave.Z, 952)
    lumps = ndimage.binary_dilation(n < p * .0045, np.ones((2, 2, 2), bool)) & (noise.white(wave.X, wave.Y, wave.Z, 953) < .8)
    m = (lumps | (n < p * .009)) & ~wave.solid & (wave.Y > 100) & (wave.Y < 143)
    m &= np.sqrt((wave.X + 120) ** 2 + (wave.Y - 118) ** 2 + (wave.Z - 70) ** 2) > 14            # the intro camera starts here
    w.put(ALL, cell(m & lumps), N + 'wave_foam', where='air')
    w.put(ALL, cell(m & ~lumps), {'snow[layers=4]': 2, 'snow[layers=2]': 2, 'snow[layers=6]': 1}, where='air')


# ---------------------------------------------------------------- shapes caught in the water --------------------------
class Art:
    """A small drawing in block units (x to the right as seen from the town, y up). ink 0 = black, 1 = far away; lamps glow."""
    R = 8

    def __init__(self, wide, high):
        self.w, self.h = wide, high
        self.im = {k: Image.new('L', (wide * self.R, high * self.R), 0) for k in ('ink', 'haze', 'lamp', 'pale')}

    def _p(self, pts):
        return [(x * self.R, (self.h - y) * self.R) for x, y in pts]

    def poly(self, pts, k='ink', v=255):
        ImageDraw.Draw(self.im[k]).polygon(self._p(pts), fill=v)
        return self

    def line(self, pts, t=1.0, k='ink', v=255):
        ImageDraw.Draw(self.im[k]).line(self._p(pts), fill=v, width=max(1, int(t * self.R)), joint='curve')
        return self

    def oval(self, x, y, rx, ry, k='ink', v=255):
        ImageDraw.Draw(self.im[k]).ellipse([(x - rx) * self.R, (self.h - y - ry) * self.R, (x + rx) * self.R, (self.h - y + ry) * self.R], fill=v)
        return self

    def rect(self, x0, y0, x1, y1, k='ink', v=255):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], k, v)

    def smooth(self, pts, k='ink', v=255):
        return self.poly(World.catmull([(*p, 0) for p in pts + pts[:1]], .5)[:, :2], k, v)

    def look(self, k, U, V):
        """Share of ink around the points U, V (block units)."""
        a = ndimage.uniform_filter(np.asarray(self.im[k], np.float32) / 255, self.R)
        i, j = np.round((self.h - V) * self.R).astype(int), np.round(U * self.R).astype(int)
        ok = (i >= 0) & (j >= 0) & (i < a.shape[0]) & (j < a.shape[1])
        return np.where(ok, a[i.clip(0, a.shape[0] - 1), j.clip(0, a.shape[1] - 1)], 0)


def three_master():
    a = Art(56, 38)
    a.smooth([(5, 14), (4, 9.5), (8, 4), (18, 1.5), (35, 1.5), (45, 5), (51, 12), (41, 10), (28, 9), (16, 10.5), (13, 14.5)])
    a.line([(47, 11), (55.5, 15)], 1.1).line([(8, 13), (8, 19)], 1.0)
    for x, top, n in ((15, 27, 1), (28, 37, 2), (41, 31, 2)):
        a.line([(x, 8), (x + .4, top)], 1.2)
        a.poly([(x, top), (x, top - 2.4), (x - 6, top - .6)])
        y = 13.2
        for i in range(n):
            hgt, half = (10.5, 5.6) if i == 0 else (8, 4.4)
            a.poly([(x - half, y), (x + half + 1, y + .6), (x + half + 2, y + hgt * .5), (x + half, y + hgt - 1.6), (x - half + .4, y + hgt - 1.6), (x - half + 1.4, y + hgt * .5)], 'haze')
            a.line([(x - half - .6, y + hgt - .8), (x + half + .8, y + hgt - .8)], 1.0)
            y += hgt
    a.poly([(47, 26), (47.6, 13), (54, 14.6)], 'haze')
    for x in (9, 16, 21, 26, 31, 36, 41):
        a.rect(x, 5.6, x + 1.1, 6.8, 'lamp')
    return a.rect(7.2, 19, 8.8, 20.6, 'lamp')


def whale():
    a = Art(58, 26)
    a.smooth([(6, 11), (9, 7), (17, 4.5), (27, 5), (37, 8.5), (45, 13), (50, 17.5), (46, 17), (37, 16.5), (26, 18), (15, 18), (8, 15)])
    a.smooth([(48, 15), (55, 14), (57.5, 17), (52, 18.5), (52, 24), (48.5, 24), (47, 19)])
    a.poly([(18, 6), (25, 7), (33, 1), (30, .3), (22, 2)]).poly([(33, 16.5), (37, 19.5), (37.5, 16)])
    for y in (6.5, 8.6, 10.7):
        a.line([(7.5 + (10 - y) * .3, y), (18, y - .8), (25, y + .4)], .55, 'ink', 0).line([(7.5 + (10 - y) * .3, y), (18, y - .8), (25, y + .4)], .7, 'haze')
    a.rect(14, 12, 15.2, 13.2, 'pale')
    for x, y, r in ((9, 21, .9), (12, 23.5, .7), (7, 24.6, .6)):
        a.oval(x, y, r, r, 'pale')
    return a


def calf():
    a = Art(24, 12)
    a.smooth([(2, 5), (5, 2.6), (11, 2.6), (17, 5.5), (20, 8), (15, 8.4), (8, 8.4), (3.5, 7.5)])
    return a.poly([(19, 7), (23, 6.6), (21, 9), (21, 11.6), (18.6, 9)]).poly([(8, 3.4), (12, 3.6), (13, .6)])


def shoal(rng):
    """They all swim one way, apart from Wiesiek."""
    a = Art(50, 34)
    for i, (x, y) in enumerate(((8, 18), (18, 27), (17, 9), (27, 19), (36, 29), (35, 8), (44, 19))):
        n, d = 5.4 + 1.2 * (i % 3 == 0), -1 if i == 5 else 1
        a.smooth([(x - n * d, y), (x - n * .3 * d, y + n * .42), (x + n * .6 * d, y + n * .12), (x + n * .6 * d, y - n * .12), (x - n * .3 * d, y - n * .42)])
        a.poly([(x + n * .5 * d, y), (x + n * 1.15 * d, y + n * .42), (x + n * 1.15 * d, y - n * .42)])
    return a


def drowned_street():
    """The street behind the wave: everybody is at home, the tram is late."""
    a = Art(66, 36)
    a.rect(0, 0, 66, 2.4)
    for x, wd, h, r in ((1, 9, 13, 6), (10.6, 7, 19, 5), (18, 10, 12, 8), (45, 9, 15, 7), (54.5, 10, 11, 6)):
        a.rect(x, 0, x + wd, h, 'haze').poly([(x - .8, h), (x + wd / 2, h + r), (x + wd + .8, h)], 'haze')
        for yy in np.arange(5, h - 1, 4.4):
            for xx in np.arange(x + 1.6, x + wd - 1.6, 3):
                if (xx * 7 + yy * 3) % 5 > 1.9:
                    a.rect(xx, yy, xx + 1.1, yy + 1.8, 'lamp')
    a.rect(31, 0, 37, 24, 'haze').poly([(30, 24), (34, 35), (38, 24)], 'haze').rect(33, 17, 35, 19.4, 'lamp')
    a.rect(38.5, 2, 39.5, 11).line([(39, 10.6), (42, 10.6)], .8).rect(41.2, 8.6, 42.6, 10.2, 'lamp')
    a.smooth([(9, 3.6), (9, 9), (10.5, 10.4), (28, 10.4), (29.5, 9), (29.5, 3.6)]).line([(18, 10), (23, 14.5)], .6).line([(0, 14.6), (66, 14.6)], .35)
    for x in np.arange(10.6, 28, 3.1):
        a.rect(x, 6, x + 1.9, 8.4, 'lamp')
    for x in (13, 25):
        a.oval(x, 3, 1.4, 1.4)
    return a


def jellies():
    a = Art(48, 34)
    for x, y, r in ((14, 22, 8.5), (32, 27, 5.5), (39, 14, 4.2)):
        a.poly([(x + r * np.cos(t), y + r * .82 * np.sin(t)) for t in np.linspace(0, np.pi, 24)] + [(x - r * .6, y - 1), (x - r * .2, y + .4), (x + r * .2, y - 1), (x + r * .6, y + .4)], 'pale')
        for i, k in enumerate(np.linspace(-.75, .75, 5)):
            n = r * (1.5 + .5 * (i % 2))
            a.line([(x + k * r + 1.1 * np.sin(t * .9 + i), y - t) for t in np.linspace(0, n, 18)], .8, 'pale')
        a.oval(x, y + r * .36, max(1, r * .2), max(1, r * .16), 'lamp')
    return a


def octopus():
    """It keeps the umbrella up and the street light on."""
    a = Art(54, 36)
    a.smooth([(20, 13), (18, 20), (20, 27), (27, 30), (34, 27), (36, 20), (34, 13), (27, 11)])
    arms = [[(21, 14), (13, 10), (8, 14), (4, 11), (3, 6)], [(23, 13), (18, 6), (11, 6), (8, 2)], [(26, 12), (24, 5), (27, 1)], [(30, 12), (33, 5), (39, 3), (42, 6)],
            [(33, 14), (40, 10), (46, 11), (49, 6)], [(20, 17), (12, 19), (9, 25), (11, 29)], [(34, 17), (42, 17), (46, 22), (45, 26)]]
    for p in arms:
        c = World.catmull([(*q, 0) for q in p], .4)[:, :2]
        for i, (x, y) in enumerate(c):
            r = 2.0 - 1.3 * i / len(c)
            a.oval(x, y, r, r)
    a.poly([(3, 29), (6, 33.5), (11, 35), (16, 33.5), (19, 29), (15, 30.2), (11, 29.2), (7, 30.2)]).line([(11, 35), (11, 24)], .7)
    a.line([(45, 20), (45, 32)], .9).line([(45, 32), (41, 32)], .8).rect(40, 29.4, 42, 31.4, 'lamp')
    return a.rect(23, 19, 24.6, 21, 'pale').rect(29.6, 19, 31.2, 21, 'pale')


def anchor():
    a = Art(30, 40)
    a.line([(15, 4), (15, 30)], 2.2).line([(9, 26), (21, 26)], 1.8)
    a.line([(4, 13), (7, 7), (15, 4), (23, 7), (26, 13)], 2.4).poly([(1, 11), (4.5, 17), (8, 11)]).poly([(22, 11), (25.5, 17), (29, 11)])
    a.oval(15, 32, 2.6, 2.6).oval(15, 32, 1.3, 1.3, 'ink', 0)
    for i in range(3):
        a.oval(15 + (i % 2) * .5, 35.5 + i * 2.2, 1.2, 1.4)
    return a


def stamp(w, wave, art, at, y, tilt=0.0, far=0):
    """Hang a drawing into the skin of the wave: its middle `at` blocks along the shore (0 = north, minus = west), foot at y."""
    for side in ((-1, 1) if abs(at) < art.w / 2 + 8 else (int(np.sign(at)),)):
        U = side * wave.s[None] - at + art.w / 2
        V = wave.Y + .5 - y - tilt * (U - art.w / 2)
        deep = wave.q[None] + wave.flat(wave.push)
        m = wave.solid & (deep < 5) & ~wave.lip & (wave.Y + 4 < wave.top[None]) & (U > -8) & (U < art.w + 8) & (V > -8) & (V < art.h + 8)
        yy, zz, xx = np.nonzero(m)
        u, v = np.broadcast_to(U, m.shape)[m], np.broadcast_to(V, m.shape)[m]
        ink, haze, lamp, pale = (art.look(k, u, v) for k in ('ink', 'haze', 'lamp', 'pale'))
        t = wave.sides[side][m]                                                  # what is there now, earlier drawings included
        a = ndimage.gaussian_filter(sum(np.asarray(art.im[k], np.float32) for k in ('ink', 'haze', 'pale')).clip(0, 255) / 255, 3.2 * Art.R, mode='constant')
        pad = np.pad(a, 8 * Art.R)
        i, j = np.round((art.h - v + 8) * Art.R).astype(int).clip(0, pad.shape[0] - 1), np.round((u + 8) * Art.R).astype(int).clip(0, pad.shape[1] - 1)
        halo = np.minimum(1, pad[i, j] * 2.2)
        dark = pale.max() > .5 and ink.max() < .5                                # glowing animals want dark water around them
        t = np.where((t > 5) & ((halo < .5) | (t > len(SKIN))), t, np.where(halo > .12, (np.minimum(t, 1.6) if dark else np.minimum(np.maximum(t, 1.9 + 2.3 * halo), 4.4)), t))
        t = np.where(haze > .5, 1.4 + .5 * far, t)
        t = np.where(ink > .5, .4 + far, t)
        t = np.where(pale > .5, 4.5, t)
        t = np.where(lamp > .45, len(SKIN) + .5, t)
        wave.sides[side][m] = t
        k = np.floor(t).astype(int).clip(0, len(SKIN))
        full = np.zeros(m.shape, np.uint8)
        full[m] = k
        lampb = N + ('lamp_medusa' if dark else 'lamp_lens')
        box = ALL if side < 0 else (0, 32, -120, 167, 143, 119)
        c = cell if side < 0 else (lambda a: lambda X, Y, Z: a[Y - 32, Z + 120, 167 - X])
        w.put(box, c(m & wave.skin), By(c(full), [a for a, _ in SKIN] + [lampb]))
        lit = full == len(SKIN)
        w.put(box, c(m & ~wave.skin & ~wave.over), By(c(np.where(lit, len(CORE), full + len(SKIN) * ~wave.raw * (full < len(SKIN)))), CORE + ['shroomlight']))


# ---------------------------------------------------------------- the sea bed ---------------------------------------------
def bed(X, Z):
    """Height of the sand: flat ribs near the town, a dune where the wave stopped."""
    q = ring(X, Z) - along(BACK, shore(X, Z))
    return 37.5 + 4.0 * smooth((q + 14) / 14) + 3.5 * (noise.fbm(X, 0, Z, 24, 3, 3) - .4) + .8 * noise.fbm(X, 9, Z, 6, 2, 4)


def seabed(w, wave):
    d, q = wave.d, wave.q
    wet = lambda X, Y, Z: (3.2 * noise.fbm(X, 0, Z, 13, 2, 61) + np.clip((ring(X, Z) - along(BACK, shore(X, Z)) + 9) / 5.0, 0, 2) * 1.4 - .9).clip(0, 4.9)
    w.terrain(-168, -120, -1, 119, bed, [(2, By(wet, [N + 'ribbed_sand', N + 'sea_sand', N + 'shell_sand', N + 'damp_sand', N + 'wet_sand'])), (None, 'stone')])
    # reefs left behind by the water, thicker where nobody walks
    r = lambda X, Y, Z: (noise.fbm(X, Y * 1.4, Z, 9, 2, 63) > .66 - .10 * (Y < 41)) & (Y < 40 + 7 * noise.fbm(X, 0, Z, 12, 2, 64)) & (ring(X, Z) > 2.5) & ((ring(X, Z) < 6) | (ring(X, Z) - along(BACK, shore(X, Z)) > -5))
    w.put((-168, 37, -118, -1, 47, -79), r, Mix({N + 'dead_coral_mauve': 3, N + 'dead_coral_bone': 3, N + 'mussel_bed': 2, N + 'sea_moss': 2, N + 'kelp_turf': 2}, 4, 65), where='air')
    w.put((-168, 37, 73, -1, 45, 118), r, Mix({N + 'dead_coral_mauve': 3, N + 'dead_coral_bone': 3, N + 'mussel_bed': 2, N + 'kelp_turf': 2}, 4, 66), where='air')


def dress_bed(w, rng, x0, x1, z0, z1, n):
    """Life that sat down where the water left it."""
    kinds = ['kelp_tall', 'kelp_tuft', 'sea_grass', 'anemone', 'coral_antler', 'coral_fan', 'sea_stars', 'shells_scatter', 'sea_urchins', 'mussel_clump', 'tube_sponge', 'coral_brain', 'giant_clam', 'driftwood', 'tide_puddle']
    p = np.array([5, 4, 5, 2, 3, 3, 1, 2, 1, 2, 2, 1.5, 1, 1.5, 2.0])
    top = w.top(x0, z0, x1, z1, 60)
    for _ in range(n):
        x, z = int(rng.integers(x0, x1 + 1)), int(rng.integers(z0, z1 + 1))
        y = int(top[z - z0, x - x0]) + 1
        if noise.fbm(x, 0, z, 11, 2, 67) > .47 and w.get(x, y, z) == 'minecraft:air' and 34 < y < 50 and 'wave' not in w.get(x, y - 1, z):
            w.prop(x, y, z, N + str(rng.choice(kinds, p=p / p.sum())), facing=str(rng.choice(['north', 'south', 'east', 'west'])))


def kelp(w, rng, spots):
    """Groves of tall kelp that still stand as if there were water around them. Some berries of light are left."""
    for x, z, h in spots:
        y = int(w.top(x, z, x, z, 60)[0, 0]) + 1
        if not 34 < y < 50 or w.get(x, y, z) != 'minecraft:air' or not any(q in w.get(x, y - 1, z) for q in ('sand', 'moss', 'turf', 'coral')):
            continue
        h = int(h * rng.uniform(.6, 1.1))
        if rng.random() < .5:
            for i in range(0, h, 2):
                if w.get(x, y + i, z) == 'minecraft:air':
                    w.prop(x, y + i, z, N + 'kelp_tall', facing=str(rng.choice(['north', 'south', 'east', 'west'])))
        else:
            w.fill(x, y, z, x, y + h - 1, z, {'cave_vines_plant[berries=false]': 7, 'cave_vines_plant[berries=true]': 1}, where='air')


# ---------------------------------------------------------------- big things in the bays -------------------------------
def frame(p0, p1, roll=0.0):
    """Local axes of a thing that lies from p0 to p1: -> fn(X,Y,Z) = (along, up, across) in blocks."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    a = (p1 - p0) / np.linalg.norm(p1 - p0)
    c = np.cross(a, [0, 1, 0.])
    c /= np.linalg.norm(c)
    u = np.cross(c, a)
    cr, sr = np.cos(np.radians(roll)), np.sin(np.radians(roll))
    u, c = u * cr + c * sr, c * cr - u * sr

    def f(X, Y, Z):
        d = (X + .5 - p0[0], Y + .5 - p0[1], Z + .5 - p0[2])
        return tuple(d[0] * k[0] + d[1] * k[1] + d[2] * k[2] for k in (a, u, c))
    return f


def lighthouse(w, wave):
    """It began to fall eighty years ago. The wave holds it, the keeper has not noticed: the lamp is burning."""
    p0, p1 = (-80, 36, -101), (-59, 84, -90)
    L = float(np.linalg.norm(np.subtract(p1, p0)))
    f = frame(p0, p1)
    box = (-94, 34, -112, -50, 100, -80)
    rad = lambda l: 6.6 - 2.3 * smooth(l / L) ** .8

    def shell_(X, Y, Z):
        l, u, c = f(X, Y, Z)
        r = np.hypot(u, c)
        return (l > -6) & (l < L) & (r < rad(l)) & (r > rad(l) - 1.35)
    band = lambda X, Y, Z: ((f(X, Y, Z)[0] + .5 * noise.fbm(X, Y, Z, 5, 2, 71)) // 8 % 2).astype(int) * 2 + (noise.fbm(X, Y, Z, 6, 2, 72) > .74)
    w.put(box, lambda X, Y, Z: (f(X, Y, Z)[0] < L) & (f(X, Y, Z)[0] > -6) & (np.hypot(*f(X, Y, Z)[1:]) < rad(f(X, Y, Z)[0]) - 1.3), 'air', where='!niskowoda:wave_*')
    w.put(box, shell_, By(band, [N + 'plaster_ivory', N + 'plaster_ivory_peeled', N + 'old_brick', N + 'salt_brick_mossy']))
    # a stair of light: windows that climb around it
    for i, l in enumerate(np.arange(9, L - 5, 6.5)):
        a = 2.2 + i * .9

        def win(X, Y, Z, l=l, a=a):
            q, u, c = f(X, Y, Z)
            return (np.abs(q - l) < 1.3) & (np.hypot(u - rad(l) * np.sin(a), c - rad(l) * np.cos(a)) < 1.4) & (np.hypot(u, c) < rad(l))
        w.put(box, win, N + 'lamp_lens', where='!air')
    # gallery, lantern room, cap
    part = lambda a, b, r0, r1: lambda X, Y, Z: (f(X, Y, Z)[0] >= a) & (f(X, Y, Z)[0] < b) & (np.hypot(*f(X, Y, Z)[1:]) >= r0) & (np.hypot(*f(X, Y, Z)[1:]) < r1)
    w.put(box, part(L - 2.4, L - 1.2, 0, 5.4), N + 'cathedral_bricks')
    w.put(box, part(L - 1.2, L + .2, 0, 6.6), N + 'bronze_plate')
    w.put(box, part(L + .2, L + 1.3, 5.6, 6.6), N + 'bronze_grate')
    w.put(box, part(L + .2, L + 6.2, 0, 3.7), N + 'lamp_lens')
    w.put(box, lambda X, Y, Z: part(L + .2, L + 6.2, 2.6, 3.8)(X, Y, Z) & (np.abs(np.sin(2 * np.arctan2(f(X, Y, Z)[1], f(X, Y, Z)[2]))) < .30), N + 'bronze_trim')
    w.put(box, part(L + 6.2, L + 7.4, 0, 5.2), N + 'verdigris_plate')
    w.put(box, lambda X, Y, Z: (f(X, Y, Z)[0] >= L + 7.4) & (np.hypot(*f(X, Y, Z)[1:]) < 4.3 - (f(X, Y, Z)[0] - L - 7.4) * .95), N + 'verdigris_tiles')
    # somebody propped it up with what was at hand
    for (x, z), (tx, ty, tz) in (((-57, -85), (-65, 68, -91)), ((-56, -95), (-65, 66, -96)), ((-68, -83), (-72, 54, -93))):
        w.curve([(x, 38, z), (tx, ty, tz)], N + 'timber_beam[axis=y]', .75, where='air')
    for x, y, z in ((-57, 39, -85), (-56, 40, -95), (-68, 39, -83)):
        w.fill(x - 1, y - 2, z - 1, x + 1, y + 1, z + 1, N + 'cask')


def steamer(w, wave):
    """The evening boat 'Zaraz Wracam' came through the wave as far as the wheelhouse."""
    p0, p1 = (78, 94, -118), (55, 80, -82.5)
    L = float(np.linalg.norm(np.subtract(p1, p0)))
    f = frame(p0, p1, 9)
    D, B = 11.5, 7.6
    box = (44, 62, -118, 92, 125, -80)

    def hull(X, Y, Z, t=0.0):
        l, u, c = f(X, Y, Z)
        k = np.clip(l / L, 0, 1)
        sheer = 2.2 * smooth((k - .55) / .45)
        v = np.clip((u + D) / (D + sheer), 0, 1)
        half = B * np.maximum(0, 1 - np.clip((k - .50 - .10 * v) / (.44 + .06 * v), 0, 1) ** 2.0) ** .75 * (.30 + .70 * v ** .55)
        return (l > 0) & (np.abs(c) < half - t) & (u > -D + t * .9) & (u < sheer), l, u, c, sheer
    w.put(box, lambda X, Y, Z: hull(X, Y, Z)[0], By(lambda X, Y, Z: np.select([hull(X, Y, Z)[2] < -5.6, hull(X, Y, Z)[2] < -4.4, hull(X, Y, Z)[2] < -1.2, True],
        [0, 1, 2, 3]).astype(int), [N + 'tarred_planks', N + 'bronze_plate', N + 'hull_planks', N + 'plaster_ivory']))
    w.put(box, lambda X, Y, Z: hull(X, Y, Z, 1.1)[0] & (hull(X, Y, Z)[2] > -1.1), 'air')                     # bulwark
    w.put(box, lambda X, Y, Z: hull(X, Y, Z, 1.1)[0] & (hull(X, Y, Z)[2] <= -1.1) & (hull(X, Y, Z)[2] > -2.2), N + 'timber_planks')
    # portholes: people are still having supper
    w.put(box, lambda X, Y, Z: hull(X, Y, Z)[0] & ~hull(X, Y, Z, 1.2)[0] & (np.abs(f(X, Y, Z)[1] + 3.0) < .6) & (np.abs((f(X, Y, Z)[0] - 1) % 4 - 2) < .62) & (f(X, Y, Z)[0] < L - 6), N + 'lamp_lens')
    blk = lambda l0, l1, u0, u1, c0: lambda X, Y, Z: (f(X, Y, Z)[0] >= l0) & (f(X, Y, Z)[0] < l1) & (f(X, Y, Z)[1] >= u0) & (f(X, Y, Z)[1] < u1) & (np.abs(f(X, Y, Z)[2]) < c0)
    w.put(box, blk(L - 28, L - 15, -1.1, 3.4, 5.0), N + 'plaster_ivory')
    w.put(box, lambda X, Y, Z: blk(L - 28, L - 14.8, .7, 2.3, 5.1)(X, Y, Z) & ((f(X, Y, Z)[0] % 3 < 1.7) | (np.abs(f(X, Y, Z)[2]) < 3.2)), N + 'lamp_lens')
    w.put(box, blk(L - 29, L - 13.6, 3.4, 4.5, 6.0), N + 'roof_plum')
    w.put(box, blk(L - 21, L - 16, 4.5, 8.0, 3.2), N + 'plaster_teal')
    w.put(box, blk(L - 20, L - 15.8, 5.6, 7.1, 3.3), N + 'lamp_lens')
    w.put(box, blk(L - 22, L - 15, 8.0, 9.0, 4.1), N + 'roof_plum')
    g = lambda l, u, c: tuple(np.array(p0, float) + l * A + u * U + c * C)
    A = np.subtract(p1, p0) / L
    C = np.cross(A, [0, 1, 0.])
    C /= np.linalg.norm(C)
    U = np.cross(C, A)
    w.line(g(L - 25, 4, 0), g(L - 26.5, 17, 0), By(lambda X, Y, Z: (f(X, Y, Z)[1] > 13).astype(int) + 2 * ((f(X, Y, Z)[1] > 10) & (f(X, Y, Z)[1] <= 13)), [N + 'tarred_planks', N + 'tarred_planks', N + 'plaster_ivory']), 2.2)
    m0, m1 = g(L - 9, -1, 0), g(L - 10, 15, 0)
    w.line(m0, m1, N + 'timber_beam[axis=y]', .6)
    w.set(*(int(np.floor(v)) for v in g(L - 10.2, 16, 0)), N + 'lamp_lens')
    for p, q in ((g(L - 10, 14, 0), g(L - 1, 3, 0)), (g(L - 10, 14, 0), g(L - 25, 15, 0))):
        n = 14
        for i in range(1, n):
            x, y, z = (int(np.floor(a + (b - a) * i / n - (1.4 * np.sin(np.pi * i / n) if j == 1 else 0))) for j, (a, b) in enumerate(zip(p, q)))
            w.set(x, y, z, ['white_wool', N + 'roof_teal', N + 'plaster_rose', N + 'bronze_plate'][i % 4] if i % 2 else N + 'rope_block')
    # the anchor went down first
    x, y, z = (int(np.floor(v)) for v in g(L - 5, -3, 5.0))
    low = int(w.top(x, z, x, z, 58)[0, 0]) + 1
    w.fill(x, low + 1, z, x, y, z, 'iron_chain[axis=y]', where='air')
    w.prop(x, low, z, N + 'anchor_leaning', facing='south')


def bones(w, x0, z, n, y):
    """A whale that had more time than the others."""
    w.curve([(x0 - 6, y + 3, z), (x0 + 6, y + 7, z - 1), (x0 + n * 3, y + 5.4, z + 1), (x0 + n * 3 + 11, y + .6, z + 4)], 'bone_block', 1.15, .6)
    for i in range(n):
        x, r = x0 + i * 3, 8.6 * np.sin(np.pi * (i + 1.6) / (n + 2.4)) + 1
        for s in (-1, 1):
            w.curve([(x, y + 6.6, z), (x + .6, y + 6.6 + r * .22, z + s * r * .5), (x + 1.2, y + 3.4 + r * .2, z + s * r * .86), (x + .4, y - 1, z + s * r * .62)], 'bone_block', .6)
    w.ellipsoid(x0 - 11, y + 3, z, 6.4, 3.6, 4.2, 'bone_block')
    w.ellipsoid(x0 - 16, y + 1.4, z, 6.0, 1.9, 2.6, 'air')
    for s in (-3.8, 3.8):
        w.sphere(x0 - 9, y + 4, z + s, 1.5, 'air')


def cabin(w, x, z, col, roof, lit=False, lean=0):
    """Beach cabin 4 x 4, door to the town."""
    y = int(np.median(w.top(x, z, x + 3, z + 3, 60))) + 1
    w.fill(x, y - 3, z, x + 3, y, z + 3, N + 'timber_planks')
    for i in range(5):
        dx = (i * lean) // 4
        w.put((x + dx, y + 1 + i, z, x + 3 + dx, y + 1 + i, z + 3), lambda X, Y, Z: (X == x + dx) | (X == x + 3 + dx) | (Z == z) | (Z == z + 3), By(lambda X, Y, Z: X % 2, [col, N + 'plaster_ivory']))
    w.fill(x + 1, y + 1, z + 3, x + 2, y + 3, z + 3, 'air' if lit else N + 'timber_beam[axis=y]')
    if lit:
        w.fill(x + 1, y + 4, z + 1, x + 2, y + 4, z + 2, N + 'lamp_lens')
        w.prop(x + 1, y + 1, z + 1, N + 'bathtub', facing='south')
    w.gable(x + lean, z, x + 3 + lean, z + 3, y + 6, roof, 'z', over=1)


def road(w, wave):
    """The street to the harbour goes on into the wave, lamps and all. The tram was just coming out."""
    pts = [(-28, -78.5), (-31, -83), (-38, -88), (-44, -94), (-47, -101), (-48.5, -110)]
    c = World.catmull([(x, 0, z) for x, z in pts], .4)[:, [0, 2]]

    def dist(X, Z):
        d = np.full(np.broadcast(X, Z).shape, 99.0)
        for x, z in c[::2]:
            d = np.minimum(d, np.hypot(X + .5 - x, Z + .5 - z))
        return d
    y = 40
    w.put((-64, y + 1, -106, -27, y + 9, -80), lambda X, Y, Z: dist(X, Z) < 3.6 + 1.3 * (Y - y), 'air', where='!niskowoda:wave_*')
    w.put((-64, y - 6, -106, -27, y - 1, -80), lambda X, Y, Z: dist(X, Z) < 3.6 + 1.3 * (y - Y), N + 'sea_sand', where='air')
    w.put((-64, y - 3, -106, -27, y, -80), lambda X, Y, Z: dist(X, Z) < 2.9 + .8 * noise.fbm(X, 0, Z, 4, 1, 81), By(lambda X, Y, Z: (dist(X, Z) > 2.4).astype(int), [N + 'cobbles', N + 'paving']))
    t = np.gradient(c, axis=0)
    t /= np.hypot(*t.T)[:, None]
    for o in (-1.3, 1.3):                                                       # tram rails
        for x, z in c + o * np.stack([t[:, 1], -t[:, 0]], 1):
            w.fill(x, y, min(z, -80.5), x, y, min(z, -80.5), N + 'black_silt')
    for i, side in ((8, 1), (20, -1), (32, 1), (44, -1), (58, 1)):
        x, z = c[i]
        dx, dz = c[i + 1] - c[i - 1]
        n = np.hypot(dx, dz)
        px, pz = int(np.floor(x + side * dz / n * 3.4)), int(np.floor(z - side * dx / n * 3.4))
        w.fill(px, y - 2, pz, px, y, pz, N + 'paving')
        w.prop(px, y + 1, pz, N + 'street_lamp_pole')
        w.prop(px, y + 2, pz, N + ('street_lamp_bent' if i == 32 else 'street_lamp'), facing='south')
    # tram, half in the water
    f = frame((-49.5, y + 1.0, -112), (-45, y + 1.0, -92), 0)
    bx = (-56, y, -114, -38, y + 9, -90)
    L = float(np.hypot(4.5, 20))
    blk = lambda l0, l1, u0, u1, c0: lambda X, Y, Z: (f(X, Y, Z)[0] >= l0) & (f(X, Y, Z)[0] < l1) & (f(X, Y, Z)[1] >= u0) & (f(X, Y, Z)[1] < u1) & (np.abs(f(X, Y, Z)[2]) < c0)
    w.put(bx, blk(0, L, .1, 5.2, 2.6), By(lambda X, Y, Z: np.select([f(X, Y, Z)[1] < 1, f(X, Y, Z)[1] < 2.2], [0, 1], 2), [N + 'tarred_planks', N + 'roof_teal', N + 'plaster_ivory']))
    w.put(bx, lambda X, Y, Z: blk(0, L + .1, 2.3, 4.2, 2.8)(X, Y, Z) & ((f(X, Y, Z)[0] % 2.6 < 1.7) & (np.abs(f(X, Y, Z)[2]) > 1.6) | (np.abs(f(X, Y, Z)[2]) < 1.6) & (f(X, Y, Z)[0] > L - 1.2)), N + 'lamp_lens')
    w.put(bx, blk(0, L + .8, 5.2, 6.3, 2.9), N + 'verdigris_plate')
    w.fill(-39, y - 3, -94, -38, y, -92, N + 'paving')
    w.prop(-39, y + 1, -94, N + 'tram_stop', facing='west')
    w.prop(-39, y + 1, -92, N + 'town_bench', facing='west')
    w.prop(-38, y + 1, -93, N + 'umbrella', facing='south')


def rowing_boat(w, x, y, z, axis='x', sail=False):
    """Somebody went out before breakfast."""
    f = (lambda X, Z: (X + .5 - x, Z + .5 - z)) if axis == 'x' else (lambda X, Z: (Z + .5 - z, X + .5 - x))
    def m(X, Y, Z):
        a, c = f(X, Z)
        k = np.abs(a) / 5.6
        return (k < 1) & (np.abs(c) < 2.3 * np.sqrt(np.maximum(0, 1 - k ** 2.2)) * np.where(Y < y + .5, .7, 1)) & (Y >= y + (k > .75)) & (Y <= y + 1 + (k > .8))
    b = (x - 7, y, z - 7, x + 7, y + 3, z + 7)
    w.put(b, m, By(lambda X, Y, Z: (Y > y).astype(int), [N + 'tarred_planks', N + 'hull_planks']))
    w.put(b, lambda X, Y, Z: (np.abs(f(X, Z)[0]) < 3.6) & (np.abs(f(X, Z)[1]) < 1.2) & (Y == y + 1), 'air')
    if sail:
        w.fill(x, y + 1, z, x, y + 11, z, N + 'timber_beam[axis=y]')
        for i in range(8):
            n = 6 - (i * 6) // 9
            dx, dz = (1, 0) if axis == 'x' else (0, 1)
            w.fill(x + dx, y + 3 + i, z + dz, x + dx * n, y + 3 + i, z + dz * n, 'white_wool' if i % 3 else N + 'plaster_rose')
    else:
        w.fill(x - 3, y + 1, z, x - 3, y + 3, z, N + 'timber_fence')
        w.prop(x - 3, y + 4, z, N + 'ship_lantern')
    w.prop(x + 2, y + 1, z, N + ('crate_fish' if not sail else 'crate_cat'), facing='south')


def build(w, rng):
    global WAVE
    WAVE = wave = Wave()
    seabed(w, wave)
    water(w, wave)
    spray(w, wave)
    # nobody leaves over the edge: the old water line stays as an invisible wall
    w.put((-168, 44, -120, -1, 118, 119), lambda X, Y, Z: (ring(X, Z) > 0) & (ring(X, Z) <= 1.2), 'barrier', 'air')


# the bays lie behind the invisible wall: there the two sides may differ in earnest
ASYMMETRIC = [(-100, 32, -119, -26, 142, -80), (25, 32, -119, 99, 142, -80), (-60, 95, -120, -4, 142, -80), (3, 95, -120, 59, 142, -80)]


def decorate(w, rng):
    wave = WAVE
    wave.sides = {-1: wave.tone.copy(), 1: wave.tone.copy()}
    for art, at, y, tilt, far in ((three_master(), 0, 78, .05, 0), (shoal(rng), -40, 80, -.08, 0), (jellies(), 39, 76, 0, 0), (whale(), -99, 80, .16, 0), (calf(), -72, 74, .2, 1),
                                  (drowned_street(), 104, 76, 0, 0), (anchor(), -140, 74, .1, 1), (octopus(), 142, 78, 0, 0),
                                  (jellies(), -384, 84, 0, 0), (whale(), 384, 88, -.1, 1), (shoal(rng), 340, 84, 0, 0), (three_master(), -338, 82, .05, 1)):
        stamp(w, wave, art, at, y, tilt, far)
    lighthouse(w, wave)
    road(w, wave)
    steamer(w, wave)
    bones(w, 52, -90, 8, 40)
    for i, (x, z, f) in enumerate(((44, -84, 'east'), (50, -98, 'north'), (59, -83, 'west'), (66, -82, 'south'), (73, -97, 'east'), (79, -84, 'north'), (47, -86, 'south'), (69, -98, 'west'))):
        t = int(w.top(x, z, x, z, 60).ravel()[0])                              # what the gulls carried off
        w.prop(x, t + 1, z, N + ('whale_rib' if i % 3 else 'whale_vertebra'), facing=f)
    for i, (x, z, col, roof) in enumerate(((-97, -84, 'plaster_rose', 'roof_teal'), (-91, -86, 'plaster_teal', 'roof_plum'), (-85, -89, 'plaster_rose', 'roof_teal'), (-79, -87, 'plaster_teal', 'roof_plum'))):
        cabin(w, x, z, N + col, Fam(N + roof), lit=i == 2, lean=i % 2)
    for i, (x, z, col, roof) in enumerate(((84, -88, 'plaster_teal', 'roof_plum'), (90, -85, 'plaster_rose', 'roof_teal'), (36, -87, 'plaster_rose', 'roof_plum'))):
        cabin(w, x, z, N + col, Fam(N + roof), lit=i == 1, lean=0)
    for x, sail in ((-43, False), (39, True)):                                    # out before breakfast, right on the crest
        z = int(CZ - BZ - np.interp(abs(x), _t, BACK) - QC + 1)
        rowing_boat(w, x, int(w.top(x - 2, z, x + 2, z, 142).max()) + 0, z, 'x', sail)
    for x0, x1 in ((-99, -28), (27, 98)):
        kelp(w, rng, [(int(x), int(z), 6 + 9 * noise.fbm(x, 0, z, 9, 1, 91)) for x, z in zip(rng.integers(x0, x1, 260), rng.integers(-106, -80, 260)) if noise.fbm(x, 0, z, 10, 2, 92) > .62])
        dress_bed(w, rng, x0, x1, -108, -80, 900)
