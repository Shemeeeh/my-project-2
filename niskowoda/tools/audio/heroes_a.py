"""Hopsa, Krynia, Kafel, Pomalu."""
from instruments import *
from registry import snd
from textures import *
from voices import *
from world import rubble, rumble, splash

GUN = dict(dist=40)
BIG = dict(dist=72, space="port", wet=0.18, tail=0.4)
VOX = dict(dist=32)


# ================================================================ HOPSA: jaw harp, springs, one enormous foot

def foot(r, q=1.0, d=0.22):
    """A wide leathery sole meets the ground."""
    sl = air(0.05, lambda F, t: bump(F, 700 * q, 0.8) + 0.4 * bump(F, 2300, 0.6), r, 256) * dec(0.05, 0.035, 0.0006)
    return norm(mix((thump(92 * q, d, r, 0.13, 0.7, 0.15, 6), 0, 1), (norm(sl), 0, 0.55)))


def lips(r, f=520, d=0.045):
    """Pop of two lips: 'p'."""
    x = np.sin(phase(pts(d, [(0, f * 0.7), (0.012, f * 1.7), (d, f * 1.2)], "exp"))) * dec(d, 0.035, 0.002)
    return norm(fade(x, 0.0005, 0.008))


def hm(r, a, b, d=0.26, v="m", size=0.62, soft=1.0):
    """Hopsa asks. The answer does not matter."""
    return voice(d, [(0, a), (d * 0.35, a * 0.95), (d, b)], [(0, v), (d * 0.5, v), (d, "u" if v == "m" else "i")], r, size, 0.07, 0, swell(d, 0.03, d * 0.45), 0.01, 1.15)


@snd("hopsa.primary", n=4, lufs=-22, pitches=(1.0, 1.06), **GUN)
def f(r, v):
    q = (1, 1.12, 0.92, 1.05)[v]
    spit = air(0.05, lambda F, t: bump(F, 2300 * q, 0.6), r, 256) * dec(0.05, 0.035, 0.002)
    return mix((lips(r, 560 * q), 0, 1), (norm(spit), 0.003, 0.4), (stone(1500 * q, 0.03, r, 0.01, 0.3, 0.3), 0.004, 0.25), (whoosh(0.09, [(0, 1500), (0.09, 2600)], 0.35, r, pts(0.09, [(0, 0), (0.02, 1), (0.09, 0)])), 0.012, 0.22))


@snd("hopsa.spit", n=3, lufs=-21, **GUN)
def f(r, v):
    n = (3, 4, 3)[v]
    return mix(*[(lips(r, 480 * r.uniform(0.85, 1.3)), 0.032 * i + 0.006 * r.random(), 1 - 0.18 * i) for i in range(n)], (whoosh(0.16, [(0, 900), (0.16, 2200)], 0.5, r, pts(0.16, [(0, 0), (0.03, 1), (0.16, 0)])), 0.0, 0.3), (bubbles(0.12, 60, r, 900, 2500), 0, 0.2))


@snd("hopsa.impact", n=3, lufs=-24, dist=32, pitches=(1.0, 1.07))
def f(r, v):
    q = (1, 1.15, 0.9)[v]
    return mix((wood(980 * q, 0.06, r, 0.02, 0.4, 0.5, 0.5), 0, 0.8), (thump(190 * q, 0.07, r, 0.04, 0.4, 0.3, 2.5), 0, 0.7), (gravel(0.05, [(0, 300), (0.05, 30)], r, 1500, 4500, 0.002), 0.002, 0.4))


@snd("hopsa.secondary", n=2, lufs=-16, dist=44, space="port", wet=0.1)
def f(r, v):
    """Plask: straight down, flat, and up again."""
    q = (1, 1.06)[v]
    fall = whoosh(0.09, [(0, 1900), (0.09, 700)], 0.4, r, pts(0.09, [(0, 0.2), (0.07, 1), (0.09, 0.2)]))
    slap = air(0.12, lambda F, t: bump(F, 900, 0.9) + 0.35 * bump(F, 2600, 0.6), r, 256) * dec(0.12, 0.07, 0.0006)
    return mix((fall, 0, 0.35), (thump(62 * q, 0.5, r, 0.26, 1.8, 0.2, 4), 0.085, 1), (norm(slap), 0.085, 0.7), (boing(165 * q, 0.5, r, 0.45, 11, True, 0.4), 0.10, 0.4), (gravel(0.25, [(0, 350), (0.25, 10)], r, 700, 3200), 0.09, 0.35))


@snd("hopsa.reload", n=3, lufs=-22, dist=20)
def f(r, v):
    """Five kernels drop into the cheeks."""
    k = [(wood(r.uniform(850, 1250), 0.05, r, 0.018, 0.5, 0.7), 0.035 + 0.028 * i + 0.008 * r.random(), 0.45) for i in range(5)]
    return mix((foot(r, (1, 1.08, 0.94)[v]), 0, 0.8), *k, (lips(r, 330, 0.06), 0.17, 0.4))


@snd("hopsa.a1", lufs=-18, **GUN)
def f(r, v):
    """Parasol: flop on the back, the sole opens like an umbrella."""
    whomp = air(0.22, lambda F, t: bump(F, 260 + 500 * np.exp(-t / 0.04), 0.7) + 0.15 * bump(F, 2200, 0.7), r, 512) * dec(0.22, 0.16, 0.012)
    return mix((thump(110, 0.25, r, 0.13, 0.5, 0.3, 8), 0, 0.7), (gravel(0.12, [(0, 250), (0.12, 10)], r, 800, 3000), 0, 0.3), (flutter(0.12, r, [(0, 40), (0.12, 70)], tone=1100), 0.07, 0.25), (norm(whomp), 0.13, 1),
               (twang(98, 0.6, r, ((0, 700), (0.10, 1500), (0.5, 900)), 0.5), 0.14, 0.5), (boing(196, 0.35, r, 0.2, 14, False, 0.25), 0.14, 0.25))


@snd("hopsa.a2", lufs=-18, **GUN)
def f(r, v):
    """A long leap and a question."""
    return mix((foot(r, 0.9), 0, 0.6), (twang(82.4, 0.8, r, ((0, 450), (0.45, 2100), (0.8, 2300)), 0.8, bend=-0.12), 0.0, 0.8), (whoosh(0.7, [(0, 400), (0.35, 1500), (0.7, 900)], 0.5, r), 0.02, 0.35), (hm(r, 420, 760, 0.3), 0.24, 0.6))


@snd("hopsa.a3", n=2, lufs=-19, **GUN)
def f(r, v):
    """A bottle cap flicked off the thumb: it sings as it spins."""
    q = (1, 1.09)[v]
    ring = iron(1500 * q, 0.7, r, 0.55, 0.3, 0.1, 0.006, 0.35)
    return mix((iron(900 * q, 0.1, r, 0.05, 0.3, 0.3, dull=0.2), 0, 0.6), (wood(500, 0.06, r, 0.02), 0, 0.4), (spin(ring, [(0, 34), (0.6, 22)], r, 0.85), 0.006, 0.55), (whoosh(0.35, [(0, 900), (0.35, 1900)], 0.4, r, pts(0.35, [(0, 0), (0.05, 1), (0.35, 0)])), 0.01, 0.35))


@snd("hopsa.ult", lufs=-13, longest=2.4, **BIG)
def f(r, v):
    """Up out of sight; knock, knock on the moon; its lid creaks; down she comes."""
    chest = lambda q: norm(mix((wood(98 * q, 0.6, r, 0.3, 1.0, 1.4), 0, 1), (stone(260 * q, 0.3, r, 0.1), 0, 0.5), (thump(58 * q, 0.6, r, 0.3, 1, 0.1), 0, 0.7)))
    up = whoosh(0.8, [(0, 300), (0.7, 2600)], 0.4, r, pts(0.8, [(0, 0.3), (0.15, 1), (0.8, 0.1)]))
    down = whoosh(0.55, [(0, 2400), (0.55, 500)], 0.35, r, pts(0.55, [(0, 0), (0.45, 1), (0.55, 0.2)]))
    return mix((thump(66, 0.6, r, 0.3, 1.5, 0.2), 0, 0.7), (boing(110, 0.7, r, 0.5, 10, True, 0.6), 0, 0.6), (twang(73.4, 0.8, r, ((0, 400), (0.7, 2600)), 0.8), 0, 0.55), (up, 0, 0.4),
               (chest(1), 0.74, 1.1), (chest(0.94), 0.93, 1.25), (creak(0.34, [(0, 38), (0.2, 90), (0.34, 70)], wood_body(r, 340, 0.08), r, 0.12, env=swell(0.34, 0.06, 0.12)), 1.08, 0.45), (down, 1.2, 0.35), (hm(r, 520, 800, 0.22, "u"), 1.18, 0.2))


@snd("hopsa.ult_end", lufs=-12, **BIG)
def f(r, v):
    """A piece of moon lands. Then nothing weighs much."""
    floaty = [(rub(n, 1.0, r, 1, 0.5, 0.9, 0.25), 0.12 + 0.13 * i, 0.13) for i, n in enumerate(("D4", "A4", "E5", "B5"))]
    return mix((thump(42, 1.2, r, 0.6, 2.2, 0.3, 4), 0, 1), (stone(180, 0.4, r, 0.14, 1.4), 0, 0.6), (wood(120, 0.5, r, 0.2, 1, 1.2), 0, 0.4), (rubble(0.9, r, 0.9), 0.02, 0.4), *floaty, (boing(82, 1.0, r, 0.25, 5, True, 0.9), 0.1, 0.22))


@snd("hopsa.step", n=4, lufs=-26, dist=20, pitches=(1.0, 0.95))
def f(r, v):
    q = (1, 1.07, 0.93, 1.03)[v]
    return mix((foot(r, q), 0, 1), (boing(210 * q, 0.16, r, 0.3, 16, True, 0.12), 0.01, 0.16), (gravel(0.10, [(0, 220), (0.1, 10)], r, 900, 3200), 0.003, 0.25))


@snd("hopsa.hurt", n=3, lufs=-20, **VOX)
def f(r, v):
    a, b, d = ((620, 420, 0.17), (560, 700, 0.15), (690, 380, 0.2))[v]
    return mix((voice(d, [(0, a * 0.85), (0.03, a), (d, b)], [(0, "e"), (d, "u")], r, 0.62, 0.12, 0.1, swell(d, 0.012, d * 0.6)), 0, 1), (twang(147, 0.14, r, ((0, 1500), (0.14, 700)), 0.1), 0, 0.3))


@snd("hopsa.death", lufs=-16, dist=44, space="port", wet=0.15)
def f(r, v):
    d = 1.1
    w = voice(0.75, [(0, 640), (0.12, 700), (0.6, 260), (0.75, 330)], [(0, "e"), (0.3, "o"), (0.75, "u")], r, 0.65, 0.12, 0, swell(0.75, 0.02, 0.3), vib=0.03, vib_rate=8)
    return mix((w, 0, 0.8), (twang(98, d, r, ((0, 1900), (0.9, 380)), 0.9, bend=0.3) * 1.0, 0.0, 0.6), (boing(180, 0.7, r, 0.6, 7, False, 0.6), 0.1, 0.35), (foot(r, 0.8), 0.72, 0.8), (gravel(0.3, [(0, 250), (0.3, 10)], r, 600, 2600), 0.73, 0.4), (foot(r, 0.95), 0.92, 0.25))


@snd("hopsa.emote", lufs=-18, **VOX)
def f(r, v):
    return mix((hm(r, 400, 620, 0.22), 0, 0.8), (hm(r, 440, 520, 0.13), 0.36, 0.7), (hm(r, 470, 840, 0.30), 0.52, 0.9), (twang(110, 0.4, r, ((0, 700), (0.2, 1800)), 0.35), 0.0, 0.35), (twang(110, 0.5, r, ((0, 700), (0.3, 2300)), 0.45), 0.52, 0.4), (foot(r, 1.1), 0.9, 0.35))


@snd("hopsa.select", lufs=-15, dist=32, space="port", wet=0.12)
def f(r, v):
    """Jaw harp skips on one leg: long short-short long ... and up into a question mark."""
    hits = [(0, 73.4, ((0, 600), (0.2, 1500), (0.3, 1000)), 0.34, 1), (0.30, 73.4, ((0, 900), (0.1, 900)), 0.14, 0.65), (0.45, 73.4, ((0, 1200), (0.1, 1200)), 0.14, 0.7),
            (0.60, 98.0, ((0, 1700), (0.25, 700)), 0.32, 1), (0.90, 73.4, ((0, 800), (0.1, 1000)), 0.16, 0.7), (1.05, 110.0, ((0, 1100), (0.1, 1300)), 0.16, 0.7), (1.20, 73.4, ((0, 450), (0.35, 2500), (0.6, 2700)), 0.75, 1)]
    return mix(*[(twang(fr, d + 0.12, r, m, d * 1.3), t, g) for t, fr, m, d, g in hits], *[(foot(r, q), t, 0.4) for t, q in ((0, 0.95), (0.60, 1.05), (1.20, 0.9))], (boing(147, 0.6, r, 0.35, 9, True, 0.5), 1.22, 0.25), (hm(r, 440, 830, 0.32), 1.5, 0.55))


@snd("hopsa.bounce", n=4, lufs=-19, dist=36, pitches=(1.0, 1.05))
def f(r, v):
    """Someone's head is a floor."""
    q = (1, 1.12, 0.94, 1.06)[v]
    return mix((wood(310 * q, 0.2, r, 0.07, 0.9, 1.2, 0.6), 0, 0.8), (thump(130 * q, 0.2, r, 0.1, 0.8, 0.2, 3), 0, 0.6), (boing(230 * q, 0.4, r, 0.5, 13, True, 0.28), 0.006, 0.6), (twang(110 * q, 0.35, r, ((0, 600), (0.2, 1900)), 0.28), 0.004, 0.45))


# ================================================================ KRYNIA: two buckets, a yoke, a dry sense of humour

def hum(r, notes, d, f="m", size=1.02):
    """Low woman's hum through (time, note) points with small glides."""
    p = []
    for i, (t, n) in enumerate(notes):
        e = notes[i + 1][0] if i + 1 < len(notes) else d
        p += [(t + (0.05 if i else 0), hz(n)), (max(e - 0.02, t + 0.06), hz(n) * 0.995)]
    return voice(d, p, [(0, f), (d, f)], r, size, 0.06, 0, swell(d, 0.07, 0.25), 0.006, 1.15, vib=0.008, vib_rate=5.2)


def yoke(r, d=0.14):
    return creak(d, [(0, 55), (d * 0.5, 95), (d, 70)], wood_body(r, 420, 0.06), r, 0.15, env=swell(d, d * 0.3, d * 0.5))


@snd("krynia.primary", n=4, lufs=-20, **GUN)
def f(r, v):
    """Chlust: the yoke dips, the bucket kicks, the load flies."""
    q = (1, 1.07, 0.94, 1.03)[v]
    return mix((yoke(r, 0.09), 0, 0.14), (pail(300 * q, 0.4, r, 0.22, 0.5, 0.2, 0.6), 0.004, 0.75), (bubble(230 * q, r, 1.2), 0.012, 0.7), (slosh(0.30, r, 480 * q) * pts(0.30, [(0, 1), (0.08, 0.8), (0.30, 0)]), 0.006, 0.85), (thump(120 * q, 0.15, r, 0.08, 0.8, 0.2, 3), 0.002, 0.55))


@snd("krynia.crit", n=2, lufs=-17, dist=48, space="port", wet=0.1)
def f(r, v):
    """The clean 'dzyn' of a full bucket at the very top of its swing."""
    q = (1, 1.004)[v]
    return mix((handbell("A5", r, 1, 1.3, 1.5, 0.9), 0, 0.9), (pail(880 * q, 1.0, r, 0.9, 0.35, 0.08), 0, 0.5), (glass(1760 * q, 0.9, r, 0.7), 0, 0.22), (handbell("D6", r, 1, 1.0, 0.9), 0.05, 0.35), (wood(700, 0.08, r, 0.03), 0, 0.25))


@snd("krynia.secondary", lufs=-19, **GUN)
def f(r, v):
    """Pouring from the fuller one into the emptier one, 0.6 s."""
    return mix((pail(330, 0.4, r, 0.3, 0.8, 0.1, 0.4), 0, 0.35), (pour(0.6, r, 330, 860), 0.03, 1), (steam(0.6, r, swell(0.6, 0.15, 0.3), 3200), 0.05, 0.16), (pail(392, 0.5, r, 0.4, 0.6, 0.1, 0.2), 0.62, 0.4))


@snd("krynia.impact", n=3, lufs=-22, dist=32, pitches=(1.0, 1.06))
def f(r, v):
    q = (1, 1.12, 0.9)[v]
    return mix((splash(0.32, r, 0.8), 0, 0.9), (thump(140 * q, 0.14, r, 0.07, 0.6, 0.2, 3), 0, 0.6), (steam(0.35, r), 0.02, 0.25))


@snd("krynia.reload", lufs=-22, dist=20)
def f(r, v):
    return mix((pail(294, 0.6, r, 0.4, 0.9, 0.15, 0.6), 0, 0.7), (bubbles(0.7, [(0, 50), (0.7, 20)], r, 250, 900), 0.05, 0.6), (yoke(r, 0.2), 0.18, 0.25), (pail(349, 0.5, r, 0.35, 0.9, 0.15, 0.6), 0.34, 0.6))


@snd("krynia.a1", lufs=-17, **GUN)
def f(r, v):
    """A strip of water runs away over the stones."""
    d = 1.2
    run = air(d, lambda F, t: bump(F, 700 + 700 * np.clip(t / 0.5, 0, 1), 0.7) + 0.12 * bump(F, 3400, 0.7), r, 512) * pts(d, [(0, 0), (0.08, 1), (0.6, 0.55), (d, 0)]) * (0.75 + 0.25 * smooth_noise(d, 16, r))
    return mix((pail(300, 0.5, r, 0.35, 0.8, 0.15, 0.6), 0, 0.5), (slosh(0.5, r, 420, 1.4), 0.01, 0.9), (norm(run), 0.08, 0.6), (bubbles(d, [(0, 110), (d, 20)], r, 350, 2200), 0.1, 0.5), (yoke(r), 0, 0.12))


@snd("krynia.a2", lufs=-17, **GUN)
def f(r, v):
    """Ember pours thick and slow, and the ground complains."""
    d = 1.2
    glug = bubbles(d, [(0, 24), (0.6, 14), (d, 5)], r, 85, 260, 0.35, 1.0, 0.3)
    low = air(d, lambda F, t: bump(F, 150, 0.7), r, 2048) * pts(d, [(0, 0), (0.1, 1), (d, 0)])
    return mix((pail(262, 0.5, r, 0.3, 0.9, 0.15, 0.7), 0, 0.45), (norm(glug), 0.02, 0.9), (norm(low), 0.02, 0.5), (steam(d, r, pts(d, [(0, 0), (0.1, 0.8), (0.4, 1), (d, 0)]), 2600, 0.5), 0.05, 0.35), (embers(d, r, 45, 1000, pts(d, [(0, 0.3), (0.3, 1), (d, 0)])), 0.05, 0.5))


def basalt(r, q=1.0, n=5):
    """Cooling stone jumps up in steps: each knock higher and tighter."""
    k = [(norm(mix((stone(260 * q * 1.13 ** i, 0.2, r, 0.07, 0.8), 0, 1), (thump(95 * q * 1.08 ** i, 0.2, r, 0.1, 0.5, 0.1), 0, 0.6))), 0.065 * i * (1 - 0.03 * i) + 0.006 * r.random(), 0.75 + 0.06 * i) for i in range(n)]
    return norm(mix(*k, (tear(0.3, r, 700, 1900, (50, 150)), 0, 0.25)))


@snd("krynia.basalt", n=2, lufs=-17, dist=44, space="port", wet=0.12)
def f(r, v):
    return mix((steam(0.8, r, f=3300), 0, 0.5), (basalt(r, (1, 0.93)[v]), 0.06, 1), (glass(1400, 0.4, r, 0.2), 0.36, 0.08))


@snd("krynia.a3", lufs=-17, **GUN)
def f(r, v):
    """The yoke turns once: two buckets, two passes."""
    sw = lambda f0: whoosh(0.3, [(0, f0), (0.14, f0 * 3), (0.3, f0 * 1.3)], 0.45, r, pts(0.3, [(0, 0), (0.12, 1), (0.3, 0)]))
    return mix((yoke(r, 0.2), 0, 0.22), (sw(380), 0.0, 0.8), (sw(330), 0.17, 0.8), (pail(311, 0.5, r, 0.4, 0.7, 0.2, 0.3), 0.11, 0.55), (pail(415, 0.5, r, 0.4, 0.7, 0.2, 0.3), 0.27, 0.5), (slosh(0.35, r, 520), 0.10, 0.4), (thump(80, 0.35, r, 0.18, 1, 0.2), 0.11, 0.6), (basalt(r, 1.3, 3), 0.28, 0.35))


@snd("krynia.shell_break", n=3, lufs=-17, dist=44, pitches=(1.0, 1.06))
def f(r, v):
    q = (1, 1.1, 0.92)[v]
    return mix((stone(420 * q, 0.2, r, 0.06, 0.5), 0, 0.9), (thump(105 * q, 0.25, r, 0.12, 1, 0.3, 3), 0, 0.7), (shards(0.45, r, 1100 * q, 90, 0.3, 2.0, 0.08), 0.004, 0.45), (gravel(0.35, [(0, 500), (0.35, 20)], r, 700, 4000), 0.004, 0.6))


@snd("krynia.ult", lufs=-14, **BIG)
def f(r, v):
    """She puts the yoke down. Both buckets at once."""
    return mix((wood(180, 0.4, r, 0.14, 1.4, 1.2), 0, 0.6), (wood(230, 0.3, r, 0.1, 1.2, 1.2), 0.07, 0.4), (pail(262, 0.7, r, 0.5, 0.8, 0.2, 0.5), 0.16, 0.45), (pail(294, 0.7, r, 0.5, 0.8, 0.2, 0.5), 0.22, 0.45),
               (slosh(0.8, r, 300, 1.8), 0.22, 0.8), (norm(bubbles(1.0, [(0, 26), (1, 8)], r, 80, 240, 0.3, 1, 0.3)), 0.25, 0.6), (steam(1.2, r, pts(1.2, [(0, 0), (0.7, 0.7), (1.05, 1), (1.2, 0.3)]), 2900, 0.4), 0.2, 0.42),
               (rumble(1.3, r, 32, 130, pts(1.3, [(0, 0), (1.15, 1), (1.3, 0.4)])), 0.1, 0.8), (hum(r, [(0, "D4"), (0.45, "A3")], 0.9), 0.2, 0.22))


@snd("krynia.ult_end", lufs=-13, **BIG)
def f(r, v):
    """Six columns, each taller than the last."""
    col = [(norm(mix((stone(150 * 1.14 ** i, 0.4, r, 0.12, 1.0), 0, 0.8), (thump(46 * 1.1 ** i, 0.5, r, 0.26, 1.4, 0.2, 4), 0, 1), (rubble(0.25, r, 0.7), 0.01, 0.35))), 0.17 * i, 0.65 + 0.07 * i) for i in range(6)]
    return mix(*col, (steam(1.4, r, f=3000), 0, 0.22), (rumble(1.4, r), 0, 0.35), (pail(587, 1.0, r, 0.9, 0.5, 0.1), 1.02, 0.12))


@snd("krynia.step", n=4, lufs=-28, dist=18, pitches=(1.0, 0.95))
def f(r, v):
    q = (1, 1.08, 0.93, 1.04)[v]
    return mix((thump(120 * q, 0.12, r, 0.06, 0.5, 0.2, 5), 0, 1), (squish(0.09, r, 520 * q), 0.004, 0.35), (pail(620 * q, 0.2, r, 0.12, 0.6, 0.1, 0.3), 0.03, 0.10))


@snd("krynia.hurt", n=3, lufs=-20, **VOX)
def f(r, v):
    a, b, d = ((250, 190, 0.2), (280, 215, 0.17), (235, 165, 0.24))[v]
    return mix((voice(d, [(0, a * 0.9), (0.04, a), (d, b)], [(0, ("e", "a", "e")[v]), (d, "m")], r, 0.98, 0.14, 0.12, swell(d, 0.012, d * 0.55)), 0, 1), (pail(330, 0.25, r, 0.15, 0.6, 0.2, 0.5), 0, 0.22))


@snd("krynia.death", lufs=-16, dist=44, space="port", wet=0.15)
def f(r, v):
    d = 0.9
    sigh = voice(d, [(0, 250), (0.1, 270), (d, 140)], [(0, "a"), (0.5, "o"), (d, "m")], r, 1.0, 0.3, 0.05, swell(d, 0.03, 0.55))
    roll = [(pail(300 * q, 0.5, r, 0.4, 0.6, 0.2), t, g) for q, t, g in ((1, 0.55, 0.8), (1.3, 0.72, 0.6), (1.02, 0.95, 0.4), (1.31, 1.08, 0.3), (1.0, 1.17, 0.22), (1.3, 1.24, 0.14))]
    return mix((sigh, 0, 0.8), *roll, (wood(210, 0.4, r, 0.14, 1.2), 0.62, 0.5), (thump(80, 0.4, r, 0.2, 0.7, 0.2, 8), 0.6, 0.6), (slosh(0.8, r, 340, 1.5), 0.57, 0.6), (steam(0.9, r), 0.65, 0.2))


@snd("krynia.emote", lufs=-18, **VOX)
def f(r, v):
    """'Heh.' A tap on the bucket. 'Heh-heh.'"""
    heh = lambda a, d: voice(d, [(0, a), (d, a * 0.82)], [(0, "e"), (d, "e")], r, 0.98, 0.28, 0.08, swell(d, 0.02, d * 0.7))
    return mix((heh(225, 0.14), 0, 0.8), (pail(440, 0.6, r, 0.5, 0.5, 0.15), 0.3, 0.5), (heh(235, 0.12), 0.62, 0.7), (heh(210, 0.14), 0.80, 0.8), (hum(r, [(0, "A3"), (0.16, "D4")], 0.42), 1.02, 0.45))


@snd("krynia.select", lufs=-15, dist=32, space="port", wet=0.14)
def f(r, v):
    """Two buckets keep time, she hums the tune of a street that is gone."""
    b = [(0, 294, 1), (0.28, 440, 0.55), (0.42, 440, 0.45), (0.56, 294, 0.8), (0.84, 440, 0.6), (1.12, 294, 0.95), (1.40, 440, 0.55), (1.68, 587, 0.7)]
    return mix(*[(pail(fr, 0.8, r, 0.55, 0.6, 0.12, 0.15), t, 0.5 * g) for t, fr, g in b], *[(thump(73, 0.3, r, 0.16, 0.6, 0.1, 6), t, 0.5) for t in (0, 0.56, 1.12)],
               (hum(r, [(0, "D4"), (0.56, "F4"), (0.84, "E4"), (1.12, "D4"), (1.40, "A3")], 2.0), 0.02, 0.75), (slosh(0.4, r, 420), 0.1, 0.18), (pour(0.5, r, 500, 900), 1.6, 0.12), (yoke(r, 0.2), 0.9, 0.08))


# ================================================================ KAFEL: a stove that is always cold

def lid(r, f=520, t60=0.4, d=0.6):
    """Cast iron ring falls back on its seat: clank and a short rattle."""
    return norm(mix((iron(f, d, r, t60, 0.4, 0.3, 0.004, 0.05), 0, 1), (iron(f * 1.02, 0.2, r, 0.1, 0.4, 0.3), 0.045, 0.35), (iron(f * 0.99, 0.15, r, 0.08, 0.4, 0.3), 0.075, 0.2)))


def flame(r, d, env=None):
    x = air(d, lambda F, t: bump(F, 85, 0.7) + 0.10 * bump(F, 500, 0.8), r, 4096) * (0.6 + 0.4 * smooth_noise(d, 11, r))
    return norm(x * (swell(d, 0.08, d * 0.5) if env is None else fit(env, ns(d))))


def pipe(r, a, b, d, g="o"):
    """A voice that comes out of a chimney."""
    x = voice(d, [(0, a), (d * 0.3, a * 1.06), (d, b)], [(0, "u"), (d * 0.3, g), (d, "u")], r, 1.45, 0.10, 0.12, swell(d, 0.03, d * 0.5), 0.008, 1.0)
    y = x.copy()
    k = ns(0.0052)  # length of the flue
    for i in range(1, 5):
        y[k * i:] += x[:-k * i] * 0.55 ** i
    return norm(y)


def pop(r, q=1.0):
    """One kernel."""
    d = 0.05
    b = np.sin(phase(pts(d, [(0, 260 * q), (0.006, 700 * q), (d, 480 * q)], "exp"))) * dec(d, 0.028, 0.0012)
    n = air(0.03, lambda F, t: bump(F, 1900 * q, 0.7), r, 128) * dec(0.03, 0.016, 0.0004)
    return norm(mix((fade(b, 0, 0.01), 0, 1), (norm(n), 0, 0.6)))


@snd("kafel.primary", n=3, lufs=-17, **GUN)
def f(r, v):
    """The lid jumps, twelve kernels go."""
    t = np.sort(r.beta(1.1, 1.6, 12)) * 0.5
    return mix((lid(r, 480), 0, 0.5), (thump(95, 0.3, r, 0.15, 0.9, 0.2), 0, 0.6), (flame(r, 0.5, dec(0.5, 0.4, 0.02)), 0, 0.4), *[(pop(r, r.uniform(0.8, 1.35)), 0.01 + a, r.uniform(0.45, 0.9)) for a in t], (whoosh(0.45, [(0, 700), (0.45, 1500)], 0.6, r), 0, 0.2))


@snd("kafel.popcorn", n=4, lufs=-23, dist=32, pitches=(1.0, 1.08))
def f(r, v):
    q = (1, 1.15, 0.88, 1.06)[v]
    return mix((pop(r, q), 0, 1), (iron(640 * q, 0.09, r, 0.05, 0.4, 0.2, dull=0.2), 0.006, 0.16))


@snd("kafel.secondary", n=2, lufs=-19, **GUN)
def f(r, v):
    """A loaf slides off the peel."""
    return mix((scratch(0.10, r, 900, grit=60, width=0.6), 0, 0.35), (whoosh(0.3, [(0, 280), (0.15, 800), (0.3, 500)], 0.6, r, pts(0.3, [(0, 0), (0.1, 1), (0.3, 0)])), 0.05, 0.8), (thump(110, 0.25, r, 0.12, 0.6, 0.1, 9), 0.08, 0.8), (wood(330, 0.15, r, 0.05, 1, 1), 0.08, 0.35), (pipe(r, 147, 165, 0.2), 0.05, 0.3))


@snd("kafel.impact", n=3, lufs=-24, dist=32, pitches=(1.0, 1.07))
def f(r, v):
    q = (1, 1.12, 0.9)[v]
    puff = air(0.09, lambda F, t: bump(F, 1100 * q, 0.7), r, 256) * dec(0.09, 0.05, 0.002)
    return mix((norm(puff), 0, 0.8), (thump(170 * q, 0.1, r, 0.05, 0.5, 0.2, 4), 0, 0.8), (gravel(0.07, [(0, 300), (0.07, 20)], r, 1400, 4200, 0.002), 0.004, 0.35))


@snd("kafel.reload", lufs=-20, dist=24)
def f(r, v):
    """Grain rattles into the pan, the lid goes back on."""
    g = grains(0.6, [(0, 60), (0.25, 110), (0.6, 10)], lambda i, t: iron(r.uniform(900, 1700), 0.08, r, 0.04, 0.3, 0.3, dull=0.2) * r.uniform(0.2, 0.8), r)
    return mix((g, 0, 0.8), (gravel(0.6, [(0, 200), (0.6, 20)], r, 1200, 4200, 0.003), 0, 0.5), (flame(r, 0.9), 0, 0.35), (lid(r, 440), 0.62, 0.7))


@snd("kafel.a1", lufs=-17, **GUN)
def f(r, v):
    """Smokehouse: one deep breath out of the chimney."""
    d = 1.3
    puff = air(d, lambda F, t: bump(F, 230 + 500 * np.exp(-t / 0.12), 0.8) + 0.10 * bump(F, 1600, 0.9), r, 2048) * pts(d, [(0, 0), (0.05, 1), (0.4, 0.5), (d, 0)])
    return mix((thump(70, 0.5, r, 0.28, 0.9, 0.2, 9), 0, 0.9), (norm(puff), 0.01, 0.9), (pipe(r, 98, 82, 0.8), 0.03, 0.55), (lid(r, 420), 0.05, 0.22), (embers(d, r, 22, env=pts(d, [(0, 0.5), (d, 0)])), 0, 0.2))


@snd("kafel.a2", lufs=-19, dist=32, space="port", wet=0.1)
def f(r, v):
    """Come and sit on the warm ledge: quilt patted twice, a warm chord."""
    pat = lambda q: norm(mix((thump(105 * q, 0.2, r, 0.1, 0.4, 0.05, 11), 0, 1), (flutter(0.08, r, [(0, 30), (0.08, 30)], tone=700, low=0), 0, 0.25)))
    ch = [(accordion(n, 0.8, r, 1, 2, 5, 0.18, 0.4, dark=0.6), 0.2, g) for n, g in (("D3", 0.3), ("A3", 0.26), ("F#4", 0.2))]
    return mix((pat(1), 0, 0.8), (pat(1.1), 0.16, 0.7), *ch, (flame(r, 1.2), 0, 0.2), (pipe(r, 147, 185, 0.4), 0.3, 0.35), (stone(900, 0.08, r, 0.03), 0.2, 0.15))


@snd("kafel.creak", lufs=-17, dist=36)
def f(r, v):
    """0.4 s of warning: the oven door."""
    d = 0.42
    return creak(d, [(0, 48), (0.15, 85), (0.32, 150), (d, 120)], metal_body(r, 380, 0.12), r, 0.08, 0.7, env=pts(d, [(0, 0), (0.04, 0.7), (0.33, 1), (d, 0)]))


@snd("kafel.clack", n=2, lufs=-15, dist=44, space="port", wet=0.12)
def f(r, v):
    q = (1, 0.95)[v]
    return mix((iron(250 * q, 0.9, r, 0.5, 0.5, 0.4, 0.004, 0.0), 0, 1), (thump(75 * q, 0.5, r, 0.24, 1.3, 0.3, 3), 0, 0.9), (lid(r, 470 * q), 0.03, 0.4), (iron(900 * q, 0.15, r, 0.06, 0.3, 0.4), 0.0, 0.4), (embers(0.5, r, 60, env=dec(0.5, 0.4)), 0.01, 0.25))


@snd("kafel.a3", lufs=-15, **GUN)
def f(r, v):
    """Slammed door: 0.4 s creak, then iron."""
    d = 0.40
    c = creak(d, [(0, 48), (0.15, 85), (d, 150)], metal_body(r, 380, 0.12), r, 0.08, 0.7, env=pts(d, [(0, 0), (0.05, 0.7), (0.36, 1), (d, 0)]))
    return mix((c, 0, 0.35), (iron(250, 0.9, r, 0.5, 0.5, 0.4, 0.004, 0.0), 0.4, 1), (thump(72, 0.5, r, 0.26, 1.4, 0.3, 3), 0.4, 1), (lid(r, 470), 0.43, 0.4), (iron(900, 0.15, r, 0.06, 0.3, 0.4), 0.4, 0.4), (embers(0.5, r, 60, env=dec(0.5, 0.4)), 0.41, 0.25))


@snd("kafel.ult", lufs=-14, **BIG)
def f(r, v):
    """The table lands. Plates, forks, and one warm chord: there is a free seat."""
    plates = [(pail(r.uniform(900, 1500), 0.5, r, 0.3, 0.35, 0.1), t, g) for t, g in ((0.02, 0.24), (0.07, 0.2), (0.11, 0.18), (0.2, 0.14), (0.27, 0.1))]
    forks = [(iron(r.uniform(1500, 2300), 0.25, r, 0.16, 0.25, 0.1, dull=0.35), t, 0.12) for t in (0.05, 0.13, 0.17, 0.24, 0.33)]
    ch = [(accordion(n, 1.3, r, 1, 3, 6, 0.12, 0.6, 0.3, 0.3), 0.3, g) for n, g in (("D2", 0.22), ("D3", 0.2), ("A3", 0.18), ("D4", 0.15), ("F#4", 0.15))]
    return mix((wood(105, 0.6, r, 0.26, 1.4, 1.4), 0, 1), (thump(56, 0.7, r, 0.34, 1.4, 0.2), 0, 0.9), (wood(150, 0.4, r, 0.16, 1.2, 1.2), 0.09, 0.6), *plates, *forks, *ch, (pipe(r, 110, 147, 0.6), 0.45, 0.35), (flame(r, 1.8), 0, 0.14))


@snd("kafel.ult_end", lufs=-16, **BIG)
def f(r, v):
    """Chairs back, crumbs off the cloth."""
    scrape = creak(0.35, [(0, 70), (0.35, 110)], wood_body(r, 250, 0.08), r, 0.2, env=swell(0.35, 0.08, 0.1))
    return mix((scrape, 0, 0.5), (wood(170, 0.4, r, 0.15, 1.2, 1.3), 0.34, 0.8), (wood(125, 0.5, r, 0.2, 1.2, 1.3), 0.46, 0.9), (flutter(0.3, r, [(0, 16), (0.3, 26)], tone=900), 0.1, 0.4), *[(pail(q, 0.5, r, 0.3, 0.35, 0.1), t, 0.2) for q, t in ((1180, 0.38), (1390, 0.44), (990, 0.55))],
               (accordion("A3", 0.4, r, 1, dark=0.5, rel=0.3), 0.5, 0.18), (accordion("D3", 0.7, r, 1, dark=0.5, rel=0.5), 0.72, 0.26), (thump(70, 0.4, r, 0.2, 0.8), 0.46, 0.6))


@snd("kafel.step", n=4, lufs=-25, dist=24, pitches=(1.0, 0.95))
def f(r, v):
    """A wardrobe walks: one corner at a time."""
    q = (1, 1.08, 0.92, 1.04)[v]
    return mix((thump(74 * q, 0.24, r, 0.13, 0.7, 0.2, 5), 0, 1), (stone(620 * q, 0.08, r, 0.03, 0.6), 0, 0.35), (iron(430 * q, 0.16, r, 0.07, 0.6, 0.2, dull=0.2), 0.02, 0.14), (gravel(0.1, [(0, 200), (0.1, 10)], r, 800, 3000), 0.004, 0.25))


@snd("kafel.hurt", n=3, lufs=-19, **VOX)
def f(r, v):
    q = (1, 1.12, 0.92)[v]
    return mix((iron(300 * q, 0.35, r, 0.16, 0.6, 0.3, dull=0.1), 0, 0.7), (stone(700 * q, 0.1, r, 0.03), 0, 0.4), (pipe(r, 165 * q, 120 * q, 0.24, "o"), 0.01, 0.9))


@snd("kafel.death", lufs=-15, dist=48, space="port", wet=0.15)
def f(r, v):
    """The fire goes out."""
    lids = [(lid(r, f), t, g) for f, t, g in ((430, 0.55, 0.7), (540, 0.78, 0.55), (390, 1.0, 0.5))]
    roll = spin(iron(610, 0.9, r, 0.8, 0.4, 0.2, dull=0.1), [(0, 9), (0.8, 26)], r, 0.8)
    return mix((pipe(r, 147, 62, 1.1), 0, 0.8), (steam(1.6, r, pts(1.6, [(0, 0), (0.25, 1), (0.7, 0.5), (1.6, 0)]), 2700), 0.1, 0.35), (flame(r, 1.5, pts(1.5, [(0, 1), (1.5, 0)])), 0, 0.5), *lids, (roll, 1.05, 0.3), (thump(58, 0.8, r, 0.36, 1.2), 0.55, 0.9), (iron(250, 0.7, r, 0.35, 0.6, 0.3), 1.62, 0.45))


@snd("kafel.emote", lufs=-17, **VOX)
def f(r, v):
    """Ho, ho. The lids clap."""
    return mix((pipe(r, 147, 131, 0.2), 0, 0.9), (lid(r, 520, 0.2), 0.02, 0.35), (pipe(r, 165, 147, 0.2), 0.27, 0.9), (lid(r, 610, 0.2), 0.29, 0.35), (pipe(r, 196, 147, 0.42), 0.55, 1), (lid(r, 430, 0.3), 0.57, 0.45), (flame(r, 1.1), 0, 0.16), (pop(r), 0.9, 0.4), (pop(r, 1.2), 1.02, 0.35))


@snd("kafel.select", lufs=-15, dist=32, space="port", wet=0.12)
def f(r, v):
    """Oom-pah-pah on a kitchen stove."""
    beat = 0.32
    low = [(thump(73.4, 0.4, r, 0.2, 0.6, 0.1, 6), beat * i, 0.9) for i in (0, 3)] + [(accordion(n, 0.24, r, 1, 1, dark=0.6), beat * i, 0.35) for i, n in ((0, "D2"), (3, "A2"))]
    pah = [(lid(r, f, 0.22), beat * i, 0.4) for i, f in ((1, 523), (2, 587), (4, 523), (5, 659))]
    ch = [(accordion(n, 0.16, r, 1, 2, dark=0.3), beat * i, 0.17) for i in (1, 2, 4, 5) for n in ("F3", "A3", "D4")]
    end = [(accordion(n, 0.5, r, 1, 2, dark=0.3, rel=0.3), beat * 6, 0.2) for n in ("D2", "D3", "F#3", "A3")]
    return mix((flame(r, 2.4), 0, 0.2), (embers(2.4, r, 14, env=swell(2.4, 0.1, 0.8)), 0, 0.18), *low, *pah, *ch, *end, (lid(r, 440, 0.6), beat * 6, 0.45), (pipe(r, 147, 185, 0.45), beat * 6 + 0.02, 0.6), (pop(r), beat * 5.5, 0.4))


@snd("kafel.eat", n=3, lufs=-20, dist=24)
def f(r, v):
    """Crust, crumb, contentment."""
    crust = lambda: norm(tear(0.10, r, 900, 2300, (120, 260))) + 0.5 * norm(gravel(0.10, [(0, 500), (0.1, 60)], r, 1100, 4200, 0.003))
    mm = voice(0.3, [(0, 150), (0.12, 185), (0.3, 160)], [(0, "m"), (0.3, "m")], r, 1.1, 0.08, 0, swell(0.3, 0.05, 0.15))
    return mix((crust(), 0, 0.7), (squish(0.08, r, 380), 0.09, 0.35), (crust(), 0.17, 0.5), (squish(0.08, r, 340), 0.26, 0.35), (bubble(210, r, 0.8), 0.36, 0.5), (mm, 0.42, 0.4 + 0.1 * v))


# ================================================================ POMALU: a very large, very calm debtor

def moan(r, a, b, d, v0="m", v1="o", size=1.75, rough=0.15):
    return voice(d, [(0, a), (d * 0.35, a * 1.12), (d, b)], [(0, v0), (d * 0.4, v1), (d, "m")], r, size, 0.10, rough, swell(d, d * 0.18, d * 0.45), 0.012, 0.95)


def clod(r, q=1.0, d=0.3):
    """A whole block of ground lands."""
    return norm(mix((thump(78 * q, d + 0.1, r, 0.17, 1.0, 0.2, 5), 0, 1), (stone(340 * q, 0.15, r, 0.05, 1.0), 0, 0.45), (gravel(d, [(0, 420), (d, 10)], r, 500, 2800, 0.005), 0.004, 0.55)))


@snd("pomalu.primary", n=4, lufs=-19, **GUN)
def f(r, v):
    """Loan: an arm like a crane, a block of sea bed."""
    q = (1, 1.07, 0.93, 1.03)[v]
    return mix((clod(r, 1.2 * q, 0.1), 0, 0.6), (dig(0.09, r, 320 * q) * dec(0.09, 0.09, 0.001), 0, 0.5), (slit(98 * q, r, 1, 0.4, 0.2), 0.002, 0.7), (whoosh(0.32, [(0, 200 * q), (0.08, 700 * q), (0.32, 320)], 0.6, r, pts(0.32, [(0, 0), (0.06, 1), (0.32, 0)])), 0.015, 0.8), (gravel(0.25, [(0, 100), (0.25, 20)], r, 600, 2600), 0.05, 0.25))


@snd("pomalu.return", n=3, lufs=-18, **GUN)
def f(r, v):
    """Always given back: it comes in fast and fits exactly."""
    q = (1, 1.06, 0.94)[v]
    come = whoosh(0.22, [(0, 260), (0.22, 900 * q)], 0.5, r, pts(0.22, [(0, 0), (0.2, 1), (0.22, 0.3)]))
    return mix((come, 0, 0.55), (clod(r, 1.05 * q), 0.21, 1), (slit("D3", r, 1, 0.5, 0.25), 0.21, 0.6), (slit("A3", r, 1, 0.4, 0.18), 0.27, 0.25))


@snd("pomalu.rip", n=3, lufs=-18, **GUN)
def f(r, v):
    q = (1, 1.08, 0.92)[v]
    return mix((dig(0.34, r, 260 * q, 1.2), 0, 1), (tear(0.3, r, 350, 1100, (40, 130), 0.4), 0, 0.5), (thump(66 * q, 0.4, r, 0.2, 0.9, 0.2, 6), 0.2, 0.7), (creak(0.22, [(0, 40), (0.22, 110)], wood_body(r, 230, 0.05), r, 0.3), 0.02, 0.18))


@snd("pomalu.secondary", lufs=-17, **GUN)
def f(r, v):
    """'Zaraz oddam.' Everything turns round."""
    come = [(whoosh(0.3, [(0, 240), (0.3, 800 * q)], 0.5, r, pts(0.3, [(0, 0), (0.24, 1), (0.3, 0)])), 0.10 + 0.07 * i, 0.45) for i, q in enumerate((1, 1.15, 0.9))]
    return mix((slit("A2", r, 1, 0.5), 0, 0.8), (slit("D3", r, 1, 0.6), 0.13, 0.9), *come, (moan(r, 92, 78, 0.42), 0.05, 0.45))


@snd("pomalu.impact", n=3, lufs=-18, dist=40, pitches=(1.0, 0.95))
def f(r, v):
    return mix((clod(r, (1, 1.1, 0.92)[v], 0.35), 0, 1), (stone(600, 0.12, r, 0.04), 0.012, 0.35), (squish(0.12, r, 330), 0.01, 0.2))


@snd("pomalu.reload", lufs=-19, dist=28)
def f(r, v):
    """1.3 s: paw in, three blocks out."""
    k = []
    for i, t in enumerate((0.0, 0.42, 0.84)):
        k += [(dig(0.26, r, 250 * (1 + 0.08 * i)), t, 0.8), (clod(r, 0.95 + 0.07 * i, 0.2), t + 0.24, 0.5)]
    return mix((thump(72, 0.3, r, 0.16, 0.9, 0.2), 0, 0.7), *k, (moan(r, 78, 70, 0.4, "m", "u"), 0.1, 0.18))


@snd("pomalu.a1", lufs=-15, **BIG)
def f(r, v):
    """A piece of the street, 3 by 3, roots and all."""
    strain = pts(0.5, [(0, 0.35), (0.12, 0.5), (0.38, 1), (0.44, 0.25), (0.5, 0)])  # the last roots hold, silence, it gives
    return mix((dig(0.5, r, 180, 1.5) * strain, 0, 0.55), (tear(0.5, r, 260, 900, (18, 110), 0.6) * strain, 0, 0.45), (moan(r, 73, 92, 0.45), 0.0, 0.3), (rumble(0.8, r, 32, 140, dec(0.8, 0.7, 0.004)), 0.48, 0.5),
               (thump(48, 0.8, r, 0.4, 1.6, 0.3, 4), 0.48, 1), (stone(210, 0.4, r, 0.12, 0.9), 0.48, 0.55), (wood(190, 0.2, r, 0.06, 0.6, 0.8, 0.8), 0.476, 0.4), (rubble(0.7, r, 0.6), 0.50, 0.35), (slit("D2", r, 1, 0.9, 0.6), 0.48, 0.45))


@snd("pomalu.a2", lufs=-18, **GUN)
def f(r, v):
    """A notch in the stick with your name on it."""
    carve = scratch(0.16, r, 1200, pts(0.16, [(0, 0), (0.12, 1), (0.16, 0)]), 70, 0.5)
    return mix((carve, 0, 0.6), (creak(0.15, [(0, 60), (0.15, 130)], wood_body(r, 500, 0.05), r, 0.15), 0, 0.35), (wood(370, 0.25, r, 0.1, 0.5, 1.2, 0.6), 0.15, 0.9), (slit("A2", r, 1, 0.5, 0.35), 0.15, 0.6), (whoosh(0.4, [(0, 400), (0.4, 1200)], 0.5, r, pts(0.4, [(0, 0), (0.1, 1), (0.4, 0)])), 0.18, 0.45))


@snd("pomalu.a3", lufs=-16, **BIG)
def f(r, v):
    """The ground trembles for half a second, then goes, like a rug."""
    d = 1.35
    slide = air(d, lambda F, t: bump(F, 330, 0.9), r, 1024) * smooth_noise(d, 34, r) ** 1.3 * pts(d, [(0, 0.05), (0.46, 0.14), (0.5, 0.05), (0.56, 1), (0.9, 0.5), (d, 0)])
    shiver = [(clod(r, 1.5 + 0.1 * i, 0.08), t, 0.10 + 0.035 * i) for i, t in enumerate((0, 0.09, 0.17, 0.24, 0.30, 0.355, 0.40, 0.44))]
    return mix((norm(slide), 0, 0.8), *shiver, (gravel(d, [(0, 40), (0.5, 60), (0.56, 520), (0.95, 260), (d, 10)], r, 450, 2800, 0.005), 0, 0.6), (rumble(d, r, 32, 120, pts(d, [(0, 0.1), (0.48, 0.3), (0.56, 1), (d, 0)])), 0, 0.5), (thump(56, 0.7, r, 0.3, 1.2, 0.2), 0.5, 1), (clod(r, 0.8), 0.95, 0.6), (slit("A2", r, 1, 0.6), 0.5, 0.35), (moan(r, 78, 98, 0.5), 0.45, 0.3))


@snd("pomalu.ult", lufs=-12, longest=2.8, **BIG)
def f(r, v):
    """1.2 s of thunder under the paving, then nine by nine leaves the ground."""
    e = pts(2.4, [(0, 0), (0.6, 0.25), (1.08, 0.8), (1.16, 0.08), (1.2, 1), (1.6, 0.45), (2.4, 0)])  # one held breath before it lets go
    drums = [(slit("D2", r, 1, 0.6, 0.4), t, 0.3 + 0.35 * t) for t in (0, 0.3, 0.55, 0.75, 0.9, 1.02, 1.12)]
    return mix((rumble(2.4, r, 28, 130, e), 0, 0.9), (dig(1.2, r, 170, 1.0) * pts(1.2, [(0, 0.05), (0.7, 0.3), (1.08, 1), (1.16, 0.05), (1.2, 0)]), 0, 0.4), *drums, (thump(38, 1.3, r, 0.7, 2.2, 0.3, 5), 1.2, 1), (tear(0.6, r, 220, 900, (35, 120), 0.6) * pts(0.6, [(0, 1), (0.6, 0)]), 1.2, 0.6), (stone(160, 0.5, r, 0.16, 1.2), 1.2, 0.6), (rubble(1.2, r, 0.8), 1.24, 0.4), (moan(r, 62, 98, 1.05, "m", "a", 1.9, 0.3), 0.1, 0.4),
               (whoosh(1.0, [(0, 150), (1.0, 500)], 0.7, r), 1.25, 0.3))


@snd("pomalu.ult_end", lufs=-11, longest=2.8, **BIG)
def f(r, v):
    """Returned, with interest."""
    come = whoosh(0.4, [(0, 700), (0.4, 160)], 0.6, r, pts(0.4, [(0, 0), (0.36, 1), (0.4, 0.4)]))
    return mix((come, 0, 0.4), (thump(34, 1.6, r, 0.85, 2.4, 0.3, 5), 0.38, 1), (thump(68, 0.7, r, 0.3, 1.4, 0.4, 3), 0.38, 0.7), (stone(170, 0.5, r, 0.16, 1.6), 0.38, 0.6), (rubble(1.5, r, 1.3), 0.4, 0.5), (rumble(1.8, r), 0.38, 0.6), (slit("D2", r, 1, 1.0, 0.8), 0.40, 0.4), (slit("A2", r, 1, 0.8, 0.5), 0.62, 0.2))


@snd("pomalu.step", n=4, lufs=-24, dist=28, pitches=(1.0, 0.94))
def f(r, v):
    q = (1, 1.07, 0.93, 1.04)[v]
    return mix((thump(60 * q, 0.35, r, 0.17, 0.7, 0.15, 9), 0, 1), (squish(0.16, r, 300 * q), 0.012, 0.35), (gravel(0.14, [(0, 160), (0.14, 10)], r, 500, 2200, 0.005), 0.006, 0.35), (bubbles(0.2, 18, r, 500, 1400), 0.05, 0.12))


@snd("pomalu.hurt", n=3, lufs=-19, **VOX)
def f(r, v):
    a, b, d = ((98, 78, 0.32), (110, 82, 0.28), (87, 73, 0.38))[v]
    return mix((moan(r, a, b, d, "m", ("o", "a", "a")[v], 1.75, 0.3), 0, 1), (thump(90, 0.2, r, 0.1, 0.5, 0.2, 7), 0, 0.4))


@snd("pomalu.death", lufs=-14, dist=56, space="port", wet=0.18, tail=0.4)
def f(r, v):
    """He lies down the way hills do."""
    return mix((moan(r, 104, 48, 1.7, "o", "a", 1.9, 0.2), 0, 0.9), (creak(0.8, [(0, 24), (0.8, 50)], wood_body(r, 210, 0.1), r, 0.3, env=swell(0.8, 0.3, 0.3)), 0.6, 0.2), (thump(42, 1.2, r, 0.6, 1.2, 0.2, 10), 1.35, 1), (thump(50, 0.7, r, 0.35, 0.9, 0.2, 10), 1.72, 0.5), (squish(0.5, r, 260), 1.38, 0.35), (rubble(0.7, r, 0.5), 1.4, 0.3), (slit("A2", r, 1, 0.7, 0.5), 1.72, 0.3), (slit("D2", r, 1, 1.0, 0.9), 2.05, 0.5))


@snd("pomalu.emote", lufs=-18, **VOX)
def f(r, v):
    """'Mm-hmm.' Two taps of a claw: noted."""
    return mix((moan(r, 82, 80, 0.38, "m", "m"), 0, 0.8), (moan(r, 92, 110, 0.55, "m", "m"), 0.45, 0.9), (slit("A2", r, 1, 0.5, 0.35), 1.1, 0.6), (slit("D3", r, 1, 0.5, 0.35), 1.32, 0.5))


@snd("pomalu.select", lufs=-14, dist=32, space="port", wet=0.16)
def f(r, v):
    """A slit log answers itself across a bay."""
    hits = [(0, "D2", 1), (0.42, "A2", 0.6), (0.63, "A2", 0.45), (0.84, "F2", 0.8), (1.26, "D2", 1), (1.47, "D2", 0.45), (1.68, "A2", 0.7)]
    return mix(*[(slit(n, r, 1, 1.0, 0.7), t, 0.8 * g) for t, n, g in hits], *[(slit(midi(n) + 12, r, 1, 0.6, 0.3), t, 0.25 * g) for t, n, g in hits], (moan(r, 73.4, 55, 1.2, "m", "o", 1.8, 0.1), 1.0, 0.5), (dig(0.25, r, 260), 1.24, 0.15), (bubbles(1.2, [(0, 10), (1.2, 10)], r, 300, 900), 0.8, 0.15))
