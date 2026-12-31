"""Sir Kiel, Zefka and Gruda, Bolko, Glusza."""
from heroes_a import BIG, GUN, VOX, clod
from instruments import *
from registry import snd
from textures import *
from voices import *
from world import rubble, rumble, splash


# ================================================================ SIR KIEL: clockwork, graphite, glass. Never raises his voice.

def tock(r, f=1250, g=1.0):
    """One beat of an escapement: brass on ruby, wooden case behind it."""
    return g * norm(mix((iron(f, 0.12, r, 0.045, 0.22, 0.25, 0.0, 0.1), 0, 0.8), (wood(f * 0.34, 0.12, r, 0.045, 0.6, 1.1, 0.3), 0, 0.9)))


def hinge(r, f=640, d=0.4):
    """Brass leg snaps shut against brass."""
    return norm(mix((iron(f, d, r, 0.28, 0.25, 0.3, 0.005, 0.02), 0, 1), (wood(f * 0.5, 0.1, r, 0.03, 0.4, 0.8), 0, 0.5)))


def verre(note, d, r, att=0.12, rel=0.5):
    return rub(note, d, r, 1, att, rel, 0.14)


@snd("sirkiel.primary", n=4, lufs=-19, dist=52, pitches=(1.0, 0.97))
def f(r, v):
    """The legs close, a line is drawn. Dry, exact, over at once."""
    q = (1, 1.05, 0.95, 1.02)[v]
    line = air(0.14, lambda F, t: bump(F, 2300 * q - 5000 * t, 0.32) + 0.3 * bump(F, 900, 0.5), r, 256) * dec(0.14, 0.10, 0.0008)
    return mix((hinge(r, 700 * q, 0.25), 0, 0.8), (norm(line), 0.002, 0.7), (thump(130 * q, 0.14, r, 0.06, 1.0, 0.2, 2.5), 0, 0.7), (tock(r, 1500 * q), 0.0, 0.5), (tock(r, 1150 * q), 0.085, 0.16))


@snd("sirkiel.exact", n=2, lufs=-16, dist=56, space="port", wet=0.1)
def f(r, v):
    """The right distance: a glass chord, and for once he is satisfied."""
    ch = (("D5", "A5", "D6"), ("F5", "A5", "D6"))[v]
    return mix(*[(glass(hz(n), 1.2, r, 0.9 - 0.15 * i, 0.4, 0.04), 0.004 * i, 0.5 - 0.1 * i) for i, n in enumerate(ch)], (verre(ch[0], 0.35, r, 0.03, 0.6), 0.01, 0.35), (tock(r, 1650), 0, 0.5), (thump(110, 0.2, r, 0.09, 1, 0.2, 3), 0, 0.5), (handbell(ch[1], r, 1, 1.2, 1.0), 0.002, 0.3))


@snd("sirkiel.charge", lufs=-23, dist=28)
def f(r, v):
    """1.2 s: the screw turns, 8 to 36 blocks, a tooth for every block."""
    return mix((ratchet(1.2, r, [(0, 18), (1.2, 27)], 820, 0.75), 0, 1), (verre("D4", 1.0, r, 0.6, 0.2) * fit(pts(1.2, [(0, 0.3), (1.2, 1)]), ns(1.2)), 0, 0.22), (creak(1.2, [(0, 90), (1.2, 210)], metal_body(r, 700, 0.05), r, 0.1, env=swell(1.2, 0.5, 0.1)), 0, 0.12))


@snd("sirkiel.secondary", n=2, lufs=-21, dist=28)
def f(r, v):
    """Radius locked."""
    q = (1, 0.94)[v]
    return mix((ratchet(0.12, r, [(0, 36), (0.12, 30)], 950 * q, 0.3), 0, 0.6), (hinge(r, 520 * q, 0.35), 0.13, 1), (wood(300 * q, 0.15, r, 0.06), 0.13, 0.6))


@snd("sirkiel.impact", n=3, lufs=-22, dist=36, pitches=(1.0, 1.05))
def f(r, v):
    q = (1, 1.1, 0.92)[v]
    return mix((stone(1300 * q, 0.06, r, 0.018, 0.3), 0, 0.7), (scratch(0.09, r, 2100 * q, dec(0.09, 0.07, 0.001), 120), 0.002, 0.5), (thump(180 * q, 0.1, r, 0.05, 0.6, 0.2, 2.5), 0, 0.7), (iron(1450 * q, 0.2, r, 0.12, 0.25, 0.2, dull=0.15), 0, 0.22))


@snd("sirkiel.reload", lufs=-20, dist=24)
def f(r, v):
    """1.8 s: five clicks of a propelling pencil, the lead slides out, the hinge closes."""
    cl = [(tock(r, 1500 + 60 * i), 0.10 + 0.19 * i, 0.75) for i in range(5)] + [(tock(r, 1050 + 60 * i), 0.155 + 0.19 * i, 0.35) for i in range(5)]
    return mix(*cl, (scratch(0.35, r, 1900, swell(0.35, 0.08, 0.2), 60), 1.08, 0.3), (hinge(r, 610, 0.35), 1.55, 0.9), (wood(290, 0.12, r, 0.05), 1.55, 0.5))


@snd("sirkiel.a1", n=2, lufs=-18, **GUN)
def f(r, v):
    """Turn: the needle bites, the other leg swings round in 0.6 s."""
    q = (1, 1.06)[v]
    arc = scratch(0.6, r, 1700, pts(0.6, [(0, 0), (0.08, 0.6), (0.34, 1), (0.6, 0)]), 110, 0.4, [(0, 1300 * q), (0.33, 2500 * q), (0.6, 1500 * q)])
    return mix((stone(900 * q, 0.1, r, 0.03, 0.3), 0, 0.7), (iron(1050 * q, 0.35, r, 0.22, 0.25, 0.2, dull=0.1), 0, 0.45), (thump(105, 0.2, r, 0.1, 0.8, 0.2, 3), 0, 0.7), (arc, 0.02, 0.6), (whoosh(0.55, [(0, 260), (0.3, 900 * q), (0.55, 380)], 0.5, r, pts(0.55, [(0, 0), (0.28, 1), (0.55, 0)])), 0.03, 0.8), (tock(r, 1200), 0.6, 0.55))


@snd("sirkiel.a2", lufs=-18, **GUN)
def f(r, v):
    """Chord: a string drawn tight between two people."""
    return mix((creak(0.18, [(0, 80), (0.18, 260)], wood_body(r, 650, 0.03), r, 0.1), 0, 0.2), (pluck(220, 1.3, r, 1.3, 0.7, 0.08), 0.13, 0.9), (pluck(330, 1.1, r, 0.9, 0.6, 0.1), 0.135, 0.3), (verre("A4", 0.7, r, 0.25, 0.5), 0.16, 0.3), (hinge(r, 760, 0.25), 0.13, 0.35))


@snd("sirkiel.a3", lufs=-18, **GUN)
def f(r, v):
    """Correction: three strokes of the rubber, a breath to clear the crumbs."""
    st = lambda f0: norm(air(0.12, lambda F, t: bump(F, f0, 0.35) + 0.2 * bump(F, f0 * 2.6, 0.5), r, 256) * smooth_noise(0.12, 90, r, 0.4, 1) * swell(0.12, 0.04, 0.06))
    return mix((st(620), 0, 0.8), (st(760), 0.13, 0.85), (st(640), 0.25, 0.9), (breath(0.35, [(0, 900), (0.35, 1700)], r, 0.5, pts(0.35, [(0, 0), (0.04, 1), (0.35, 0)])), 0.38, 0.8), (gravel(0.25, [(0, 160), (0.25, 10)], r, 1500, 5000, 0.002), 0.40, 0.2), (glass(1174.7, 0.5, r, 0.35), 0.40, 0.22))


@snd("sirkiel.ult", lufs=-15, **BIG)
def f(r, v):
    """1.2 s round the circle, the teeth run faster, the glass climbs; then it closes, and it has corners."""
    arc = scratch(1.2, r, 1500, pts(1.2, [(0, 0.2), (1.0, 1), (1.2, 0.6)]), 120, 0.4, [(0, 1100), (1.2, 2400)])
    gl = [(verre(n, 1.2 - t + 0.35, r, 0.3, 0.8), t, g) for n, t, g in (("D4", 0, 0.32), ("A4", 0.3, 0.28), ("D5", 0.6, 0.24), ("F5", 0.9, 0.2))]
    return mix((arc, 0, 0.4), (ratchet(1.15, r, [(0, 7), (1.15, 26)], 700, 0.7), 0, 0.5), (whoosh(1.2, [(0, 180), (1.2, 700)], 0.6, r, pts(1.2, [(0, 0.1), (1.1, 1), (1.2, 0)])), 0, 0.4), *gl,
               (hinge(r, 330, 0.9), 1.2, 1), (thump(55, 0.8, r, 0.35, 1.6, 0.3, 4), 1.2, 1), (stone(330, 0.3, r, 0.08), 1.2, 0.5), (tower("D4", r, 1, 1.4, 2), 1.2, 0.3))


@snd("sirkiel.ult_end", lufs=-17, **BIG)
def f(r, v):
    """Glass goes quiet one voice at a time. Tock. ... Tock."""
    gl = [(verre(n, d, r, 0.03, 0.5), 0, g) for n, d, g in (("F5", 0.12, 0.25), ("D5", 0.32, 0.28), ("A4", 0.55, 0.3), ("D4", 0.8, 0.34))]
    return mix(*gl, (tock(r, 900), 0.0, 0.7), (tock(r, 900), 0.42, 0.55), (tock(r, 820), 0.98, 0.45), (scratch(0.3, r, 1400), 0.02, 0.2))


@snd("sirkiel.step", n=4, lufs=-31, dist=16, pitches=(1.0, 0.95))
def f(r, v):
    """Long silent strides: a needle point, then graphite."""
    q = (1, 1.06, 0.94, 1.03)[v]
    return mix(((stone(1100 * q, 0.04, r, 0.014, 0.4) if v % 2 == 0 else scratch(0.05, r, 1500 * q)), 0, 0.6), (wood(420 * q, 0.06, r, 0.025, 1, 0.8), 0, 0.8), (iron(900 * q, 0.12, r, 0.07, 0.6, 0.05, dull=0.3), 0.004, 0.12))


@snd("sirkiel.hurt", n=3, lufs=-20, **VOX)
def f(r, v):
    """Brass takes a bend; he does not comment."""
    q = (1, 1.1, 0.9)[v]
    ring = strike(0.4, np.array([1, 2.1, 3.4, 5.2]) * 430 * q, [0.22, 0.16, 0.1, 0.06], [1, 0.6, 0.4, 0.2], 0.4, r, 0.3, bend=-0.10, bend_t=0.05, split=0.006)
    return mix((norm(ring), 0, 1), (creak(0.12, [(0, 300), (0.12, 220)], metal_body(r, 900, 0.03), r, 0.1), 0, 0.3), (tock(r, 1300 * q), 0, 0.5), (verre(("A5", "C6", "G5")[v], 0.06, r, 0.03, 0.14), 0.01, 0.2))


@snd("sirkiel.death", lufs=-16, dist=48, space="port", wet=0.18, tail=0.4)
def f(r, v):
    """The mainspring lets go. The clock counts on for a moment. One degree, he says, and stops."""
    un = ratchet(0.75, r, [(0, 46), (0.75, 9)], 1100, -0.8)
    drop = [(iron(f, 0.6, r, 0.35, 0.4, 0.3), t, g) for f, t, g in ((420, 0.62, 0.6), (610, 0.78, 0.45), (350, 0.95, 0.5), (820, 1.03, 0.25))]
    return mix((hinge(r, 480, 0.6), 0, 0.8), (boing(220, 0.8, r, 0.5, 11, False, 0.7), 0.01, 0.35), (un, 0.02, 0.6), *drop, (thump(75, 0.4, r, 0.2, 0.8), 0.62, 0.6), (verre("D5", 0.9, r, 0.2, 0.8) * np.linspace(1, 0.9, ns(1.7)), 0.5, 0.2), (tock(r, 950), 1.35, 0.6), (tock(r, 900), 1.80, 0.42))


@snd("sirkiel.emote", lufs=-19, **VOX)
def f(r, v):
    """Tick, tick, tick. Correction. Tick."""
    return mix((tock(r, 1150), 0, 0.9), (tock(r, 1150), 0.24, 0.9), (tock(r, 1150), 0.48, 0.9), (ratchet(0.10, r, [(0, 34), (0.1, 34)], 900, 0.2), 0.78, 0.35), (tock(r, 1220), 0.98, 1), (verre("A5", 0.3, r, 0.05, 0.4), 0.99, 0.35), (glass(1760, 0.6, r, 0.4), 0.99, 0.15))


@snd("sirkiel.select", lufs=-16, dist=32, space="port", wet=0.18, tail=0.3)
def f(r, v):
    """Steady ticking. A glass melody whose last note is a hair flat, until he corrects it."""
    b = 0.24
    ticks = [(tock(r, 1200 if i % 2 == 0 else 1000), b * i, 0.55 if i % 2 == 0 else 0.4) for i in range(9)]
    last = 1.05
    D = last + 0.6
    t = tt(D)
    bend_ = -100 * (1 - 1 / (1 + np.exp(-(t - 0.42) / 0.025)))  # one semitone, then right
    e = np.sin(np.clip(t / 0.08, 0, 1) * np.pi / 2) ** 2 * np.where(t > last, np.exp(-5 * np.maximum(t - last, 0) / 0.6), 1)
    fr = hz("D6") * 2 ** (bend_ / 1200)
    fix = wave(phase(fr), table([1, 0.10, 0.045, 0.018])) + 0.6 * wave(phase(fr * 1.0013), table([1, 0.10, 0.045]))
    fix = norm(fix * (1 + 0.12 * np.sin(TAU * 4.8 * t)) * e)
    return mix(*ticks, (verre("D5", 0.42, r, 0.06, 0.6), 0, 0.5), (verre("A5", 0.42, r, 0.06, 0.6), b * 2, 0.45), (verre("F5", 0.40, r, 0.06, 0.6), b * 4, 0.45), (fix, b * 6, 0.42), (ratchet(0.09, r, [(0, 34), (0.1, 34)], 900, 0.2), b * 6 + 0.36, 0.3), (verre("D4", 1.0, r, 0.3, 0.8), b * 6, 0.3), (bass_pizz("D2", r, 1), 0, 0.3), (bass_pizz("D2", r, 1), b * 6, 0.35))


# ================================================================ ZEFKA (paper, wind, a high thin voice) and GRUDA (a stone who grumbles)

def whistle(d, path, r, env=None, air_=0.25, vib=0.012):
    """Wind through a slit in paper: a soft whistled tone wrapped in its own noise."""
    f0 = pts(d, path, "cos") * (1 + vib * np.sin(TAU * 6.3 * tt(d)) + 0.004 * smooth_noise(d, 20, r, -1, 1))
    c = [f0[min(len(f0) - 1, int(i * len(f0) / 64))] for i in range(65)]
    cc = lambda t: np.interp(t, np.linspace(0, d, 65), c)
    n = air(d, lambda F, t: bump(F, cc(t), 0.05) + 0.12 * bump(F, cc(t), 0.4), r, 2048)
    y = wave(phase(f0), table([1, 0.16, 0.05, 0.02]))
    e = swell(d, 0.03, d * 0.4) if env is None else fit(env, ns(d))
    return norm((y * (0.8 + 0.2 * smooth_noise(d, 30, r)) + air_ * 2.5 * norm(n)) * e)


def eep(r, a, b, d, v0="i", v1="e", shake=0.0):
    """Zefka: tiny, papery, always slightly alarmed."""
    x = voice(d, [(0, a), (d * 0.3, max(a, b) * 1.03), (d, b)], [(0, v0), (d, v1)], r, 0.56, 0.22, 0.0, swell(d, 0.015, d * 0.5), 0.015, 1.25, vib=shake, vib_rate=11)
    return norm(x * (1 - 0.35 * flutter_am(d, r)))


def flutter_am(d, r, rate=31):
    return 0.5 + 0.5 * np.sin(phase(np.full(ns(d), rate) * (1 + 0.2 * smooth_noise(d, 6, r, -1, 1))))


def grum(r, a, b, d, v0="m", v1="o"):
    """Gruda: a pebble's bass."""
    return norm(mix((voice(d, [(0, a), (d, b)], [(0, v0), (d * 0.4, v1), (d, "m")], r, 1.15, 0.12, 0.45, swell(d, 0.02, d * 0.5), 0.02, 0.9), 0, 1), (gravel(d, [(0, 90), (d, 30)], r, 500, 1700, 0.004), 0, 0.25)))


def pebble(r, q=1.0):
    return norm(mix((stone(780 * q, 0.09, r, 0.035, 0.6), 0, 1), (thump(165 * q, 0.1, r, 0.05, 0.5, 0.2, 3), 0, 0.8)))


def snip(r, q=1.0):
    """Two paper scissors blades meet."""
    s = air(0.045, lambda F, t: bump(F, 2300 * q + 40000 * t, 0.35), r, 128) * pts(0.045, [(0, 0.2), (0.034, 1), (0.045, 0)])
    return norm(mix((norm(s), 0, 0.5), (iron(1750 * q, 0.12, r, 0.05, 0.22, 0.3, dull=0.25), 0.032, 0.8), (wood(700 * q, 0.06, r, 0.02, 0.4), 0.032, 0.5)))


@snd("zefka.primary", n=4, lufs=-21, dist=44, pitches=(1.0, 1.05))
def f(r, v):
    """Snip: a paper cut-out leaves at eighty blocks a second."""
    q = (1, 1.09, 0.93, 1.04)[v]
    fly = air(0.16, lambda F, t: bump(F, 1500 * q + 5000 * t, 0.4), r, 256) * dec(0.16, 0.12, 0.003) * (0.55 + 0.45 * np.sin(TAU * 62 * tt(0.16)))
    return mix((snip(r, q)[ns(0.026):], 0, 0.9), (norm(fly), 0.006, 0.75), (thump(170 * q, 0.1, r, 0.05, 0.8, 0.2, 3), 0.004, 0.6), (pluck(294 * q, 0.14, r, 0.08, 0.5, 0.1), 0.004, 0.3))


@snd("zefka.secondary", lufs=-19, dist=32)
def f(r, v):
    """Reeled in and hugged."""
    return mix((ratchet(0.24, r, [(0, 55), (0.24, 34)], 900, -0.4), 0, 0.4), (whoosh(0.26, [(0, 1900), (0.26, 600)], 0.45, r, pts(0.26, [(0, 0), (0.05, 1), (0.26, 0.3)])), 0, 0.5), (flutter(0.26, r, [(0, 42), (0.26, 24)], tone=1500), 0, 0.5), (crumple(0.2, r, 1700), 0.25, 0.55), (pebble(r), 0.25, 0.5), (eep(r, 880, 660, 0.2, "u", "u"), 0.26, 0.3), (grum(r, 131, 123, 0.22, "m", "m"), 0.30, 0.35))


@snd("zefka.impact", n=3, lufs=-23, dist=36, pitches=(1.0, 1.07))
def f(r, v):
    q = (1, 1.12, 0.9)[v]
    return mix((tear(0.07, r, 1500 * q, 2600, (160, 260)), 0, 0.7), (wood(620 * q, 0.06, r, 0.02, 0.4, 0.8), 0, 0.7), (thump(190 * q, 0.08, r, 0.045, 0.5, 0.2, 2.5), 0, 0.7))


@snd("zefka.reload", lufs=-23, dist=20)
def f(r, v):
    """Folding the next sheet."""
    return mix((crumple(0.16, r, 1800, 200), 0, 0.6), (scratch(0.14, r, 1700, grit=50), 0.18, 0.5), (crumple(0.12, r, 2100, 160), 0.34, 0.5), (snip(r, 0.9), 0.46, 0.6))


@snd("zefka.a1", lufs=-18, **GUN)
def f(r, v):
    """The line leaves the stone and ties itself to a friend."""
    return mix((whoosh(0.34, [(0, 500), (0.2, 1700), (0.34, 1100)], 0.4, r, pts(0.34, [(0, 0), (0.05, 0.8), (0.24, 1), (0.34, 0)])), 0, 0.7), (pluck(196, 0.4, r, 0.3, 0.5, 0.1), 0, 0.5), (creak(0.13, [(0, 90), (0.13, 230)], wood_body(r, 600, 0.03), r, 0.12), 0.27, 0.35), (pluck(392, 0.7, r, 0.6, 0.6, 0.12), 0.39, 0.75), (wood(520, 0.1, r, 0.04), 0.39, 0.5), (flutter(0.4, r, [(0, 18), (0.4, 30)]), 0.36, 0.35), (eep(r, 780, 990, 0.18), 0.42, 0.25), (grum(r, 123, 110, 0.2), 0.62, 0.25))


@snd("zefka.a2", lufs=-17, **GUN)
def f(r, v):
    """'LECE!' The string snaps straight and a stone has the best 0.7 s of its life."""
    d = 0.7
    yell = voice(d, [(0, 150), (0.12, 262), (0.4, 330), (d, 262)], [(0, "e"), (0.25, "e"), (d, "e")], r, 1.05, 0.15, 0.2, swell(d, 0.04, 0.2), 0.02, 0.8, vib=0.02, vib_rate=7)
    return mix((pluck(110, 0.5, r, 0.4, 0.7, 0.08), 0, 0.9), (thump(95, 0.25, r, 0.12, 0.9, 0.2, 3), 0, 0.6), (yell, 0.05, 0.65), (whistle(d, [(0, 700), (0.35, 1250), (d, 620)], r, swell(d, 0.1, 0.25), 0.5), 0.02, 0.28), (whoosh(d, [(0, 400), (0.35, 1100), (d, 500)], 0.5, r), 0.02, 0.45), (flutter(0.3, r, [(0, 34), (0.3, 20)]), 0.0, 0.3))


def gust(d, r, f0=420, f1=1300):
    c = sweep_curve([(0, f0), (d * 0.3, f1), (d, f0 * 0.8)])
    x = air(d, lambda F, t: bump(F, c(t), 0.55) + 0.3 * bump(F, c(t) * 0.35, 0.6), r, 1024)
    return norm(x * pts(d, [(0, 0), (0.05, 1), (d * 0.4, 0.6), (d, 0)]) * (0.75 + 0.25 * smooth_noise(d, 14, r)))


def sail(r, q=1.0, d=0.16):
    """One hard flap of the whole kite."""
    x = air(d, lambda F, t: bump(F, 330 * q + 900 * np.exp(-t / 0.02), 0.8) + 0.25 * bump(F, 2300, 0.7), r, 256) * dec(d, 0.12, 0.002)
    return norm(mix((norm(x), 0, 1), (thump(105 * q, 0.2, r, 0.09, 0.5, 0.1, 5), 0, 0.7), (crumple(0.08, r, 2000, 300), 0.004, 0.3)))


@snd("zefka.a3", lufs=-17, **GUN)
def f(r, v):
    """Flap! Everything not nailed down leaves."""
    return mix((sail(r, 0.92), 0, 1), (gust(0.8, r), 0.02, 0.75), (sail(r, 1.05), 0.13, 0.6), (flutter(0.6, r, [(0, 38), (0.6, 16)]), 0.1, 0.45), (eep(r, 700, 930, 0.16, "e", "a"), 0.0, 0.25))


@snd("zefka.flap", n=4, lufs=-26, dist=28, pitches=(1.0, 1.06))
def f(r, v):
    q = (1, 1.1, 0.92, 1.05)[v]
    return mix((sail(r, 1.25 * q, 0.12), 0, 0.9), (whoosh(0.16, [(0, 500), (0.08, 1100 * q), (0.16, 800)], 0.5, r), 0.01, 0.35))


@snd("zefka.scared", n=2, lufs=-20, dist=32)
def f(r, v):
    """Too high, too high, too high."""
    d = (0.8, 0.7)[v]
    return mix((eep(r, (880, 990)[v], (1050, 930)[v], d, "i", "i", 0.045), 0, 0.7), (flutter(d, r, [(0, 30), (d, 52)], pts(d, [(0, 0.4), (d * 0.7, 1), (d, 0)])), 0, 0.6), (pluck(294, 0.3, r, 0.2, 0.4, 0.1), 0, 0.25))


@snd("zefka.ult", lufs=-14, **BIG)
def f(r, v):
    """The string breaks. And then, for the first time, no fear at all."""
    d = 1.7
    tune = [("A4", 0.12, 0.3), ("D5", 0.36, 0.3), ("E5", 0.58, 0.26), ("A5", 0.80, 0.9)]
    wh = [(whistle(l + 0.1, [(0, hz(n) * 0.94), (0.06, hz(n)), (l + 0.1, hz(n))], r, swell(l + 0.1, 0.05, 0.12 if l < 0.5 else 0.6), 0.35), t, 0.5) for n, t, l in tune]
    return mix((pluck(147, 0.4, r, 0.25, 0.9, 0.05), 0, 1), (wood(540, 0.1, r, 0.03, 0.3, 0.6, 0.9), 0, 0.6), (tear(0.06, r, 1600, 2600, (200, 300)), 0, 0.4), (sail(r, 0.9), 0.09, 0.7), (gust(d, r, 300, 1000), 0.06, 0.6), *wh, (flutter(1.2, r, [(0, 34), (1.2, 12)]), 0.15, 0.35), *[(lute(n, r, 1, 1.2), t, 0.22) for n, t, _ in tune], (grum(r, 165, 110, 0.35, "o", "a"), 0.14, 0.3))


@snd("zefka.ult_end", lufs=-17, **BIG)
def f(r, v):
    """Straight back to the stone. A knot. A small relieved grunt."""
    d = 0.6
    return mix((whistle(d, [(0, 1175), (d, 587)], r, swell(d, 0.05, 0.15), 0.5), 0, 0.5), (gust(0.7, r, 900, 700), 0, 0.5), (flutter(0.6, r, [(0, 20), (0.6, 36)]), 0, 0.35), (pebble(r), 0.6, 0.8), (creak(0.12, [(0, 90), (0.12, 220)], wood_body(r, 600, 0.03), r), 0.62, 0.3), (pluck(294, 0.7, r, 0.6, 0.5, 0.1), 0.74, 0.7), (eep(r, 780, 620, 0.25, "u", "u"), 0.8, 0.25), (grum(r, 139, 110, 0.3, "m", "m"), 0.92, 0.45))


@snd("zefka.step", n=4, lufs=-28, dist=18, pitches=(1.0, 0.95))
def f(r, v):
    """Two stubby stone feet."""
    q = (1, 1.1, 0.92, 1.05)[v]
    return mix((pebble(r, q), 0, 1), (pebble(r, q * 1.18), 0.055, 0.35), (gravel(0.08, [(0, 150), (0.08, 10)], r, 900, 3200, 0.003), 0.003, 0.25))


@snd("zefka.hurt", n=3, lufs=-20, **VOX)
def f(r, v):
    a, b, d = ((990, 740, 0.15), (880, 1050, 0.13), (1100, 700, 0.17))[v]
    return mix((eep(r, a, b, d, "e", "i"), 0.003, 0.8), (crumple(0.12, r, 1700, 320) * dec(0.12, 0.12, 0.001), 0, 0.7), (pluck(262, 0.15, r, 0.1, 0.5, 0.1), 0, 0.35), (thump(160, 0.1, r, 0.06, 0.5), 0, 0.4))


@snd("zefka.death", lufs=-16, dist=44, space="port", wet=0.16)
def f(r, v):
    """A long rip, a slow fall, a stone that sits down hard."""
    fall = flutter(1.1, r, [(0, 26), (1.1, 9)], pts(1.1, [(0, 1), (1.1, 0.35)]))
    return mix((tear(0.35, r, 1000, 2400, (90, 240)), 0, 0.8), (sail(r, 0.9), 0, 0.5), (eep(r, 1100, 520, 0.6, "i", "u", 0.03), 0.05, 0.6), (fall, 0.35, 0.6), (whistle(0.8, [(0, 900), (0.8, 330)], r, swell(0.8, 0.1, 0.4), 0.6), 0.3, 0.2), (pebble(r, 0.8), 1.12, 1), (thump(95, 0.3, r, 0.14, 0.8), 1.12, 0.7), (grum(r, 123, 82, 0.5, "o", "u"), 1.2, 0.6), (crumple(0.3, r, 1500, 120), 1.42, 0.3))


@snd("zefka.emote", lufs=-18, **VOX)
def f(r, v):
    """The argument about the length of the string, abridged."""
    return mix((eep(r, 780, 880, 0.12, "e", "i"), 0, 0.7), (eep(r, 880, 780, 0.12, "i", "e"), 0.15, 0.7), (eep(r, 930, 1110, 0.2, "e", "i"), 0.30, 0.8), (grum(r, 131, 117, 0.2, "m", "o"), 0.58, 0.9), (grum(r, 110, 98, 0.26, "o", "o"), 0.82, 0.9), (eep(r, 880, 1250, 0.24, "u", "i"), 1.12, 0.8), (pebble(r, 0.9), 1.40, 0.8), (flutter(0.4, r, [(0, 24), (0.4, 40)]), 1.08, 0.3))


@snd("zefka.select", lufs=-16, dist=32, space="port", wet=0.16)
def f(r, v):
    """A whistled tune on a string of paper; the stone marks the end of the phrase."""
    tune = [("D5", 0, 0.30), ("F5", 0.30, 0.16), ("G5", 0.46, 0.16), ("A5", 0.62, 0.46), ("G5", 1.08, 0.16), ("D5", 1.24, 0.55)]
    wh = [(whistle(l + 0.08, [(0, hz(n) * 0.95), (0.045, hz(n)), (l + 0.08, hz(n))], r, swell(l + 0.08, 0.035, 0.12), 0.3), t, 0.62) for n, t, l in tune]
    return mix(*wh, (flutter(1.9, r, [(0, 14), (0.6, 24), (1.2, 16), (1.9, 26)], swell(1.9, 0.2, 0.4)), 0, 0.4), (gust(1.6, r, 350, 800), 0.05, 0.16), *[(lute(n, r, 1, 1.0), t, 0.28) for n, t in (("D3", 0), ("A3", 0.31), ("F3", 0.62), ("A3", 0.93), ("D3", 1.24))], (pebble(r), 1.62, 0.8), (pebble(r, 1.15), 1.74, 0.6), (grum(r, 117, 110, 0.28, "m", "m"), 1.86, 0.55))


# ================================================================ BOLKO: breath, a long pipe, glass

def blow(r, d, f=165, env=None, bright=0.5):
    """Air through two metres of iron pipe: the pipe sings a little."""
    x = air(d, lambda F, t: sum(bump(F, f * k, 0.05) * (0.9 / k ** 0.6) for k in range(1, 9)) + 0.16 * bump(F, 1500, 0.9) * bright, r, 4096 if d > 0.35 else 1024)
    return norm(x * (swell(d, 0.03, d * 0.5) if env is None else fit(env, ns(d))) * (0.85 + 0.15 * smooth_noise(d, 18, r)))


def cup(note, r, d=0.9, t60=0.7, soft=0.5):
    """Blown vessel tapped with a knuckle: warm, a little breathy."""
    f = hz(note)
    return norm(mix((glass(f, d, r, t60, soft, 0.05, (1, 0.35, 0.16, 0.07, 0.03, 0.01)), 0, 1), (glass(f * 1.007, d, r, t60 * 0.8, soft, 0.05, (0.5, 0.2, 0.08, 0.03, 0.01, 0.0)), 0, 0.4)))


def gulp_air(r, d, up=True):
    return breath(d, [(0, 700), (d, 1500)] if up else [(0, 1500), (d, 600)], r, 0.4, swell(d, d * 0.6, d * 0.12) if up else pts(d, [(0, 0), (0.05, 1), (d, 0)]))


@snd("bolko.primary", n=4, lufs=-20, dist=40, pitches=(1.0, 1.05))
def f(r, v):
    """Fwt! A bead of glass out of the pipe."""
    q = (1, 1.06, 0.94, 1.03)[v]
    puff = air(0.11, lambda F, t: bump(F, 1300 * q + 900 * np.exp(-t / 0.015), 0.5), r, 256) * dec(0.11, 0.07, 0.0012)
    tube = strike(0.2, 172 * q * np.arange(1, 7), 0.10 / np.arange(1, 7) ** 0.4, 1 / np.arange(1, 7) ** 0.5, 1.4, r, 0.4)
    return mix((norm(puff), 0, 0.8), (norm(tube), 0, 0.95), (thump(150 * q, 0.1, r, 0.05, 0.7, 0.1, 2.5), 0, 0.5), (glass(1320 * q, 0.25, r, 0.12, 0.3, 0.05), 0.008, 0.28))


@snd("bolko.inflate", lufs=-22, dist=32)
def f(r, v):
    """1.2 s of patience: the bubble grows, so its note sinks while the breath rises."""
    d = 1.25
    f0 = pts(d, [(0, 880), (d, 294)], "exp")
    note_ = wave(phase(f0), table([1, 0.12, 0.05, 0.02])) + 0.35 * np.sin(phase(f0 * 2.32))
    note_ = note_ * pts(d, [(0, 0), (0.15, 0.7), (1.1, 1), (d, 0)]) * (0.8 + 0.2 * smooth_noise(d, 12, r))
    sq = creak(d, [(0, 420), (d, 260)], modal(0.1, [900, 1450, 2100], [0.03, 0.02, 0.015], [1, 0.6, 0.3]), r, 0.12, 0.5, env=smooth_noise(d, 7, r) ** 3)
    return mix((blow(r, d, 165, pts(d, [(0, 0), (0.1, 0.6), (1.1, 1), (d, 0)])), 0, 0.9), (norm(note_), 0, 0.45), (sq, 0, 0.08))


@snd("bolko.pop", n=3, lufs=-20, dist=36, pitches=(1.0, 1.06))
def f(r, v):
    """Thin glass gives up politely."""
    q = (1, 1.12, 0.92)[v]
    p = np.sin(phase(pts(0.06, [(0, 330 * q), (0.008, 800 * q), (0.06, 520 * q)], "exp"))) * dec(0.06, 0.04, 0.001)
    return mix((fade(p, 0, 0.01), 0, 1), (shards(0.4, r, 1500 * q, 60, 0.35, 2.2, 0.15), 0.002, 0.45), (cup(("A5", "C6", "G5")[v], r, 0.4, 0.25), 0.002, 0.3))


@snd("bolko.shatter", n=3, lufs=-15, dist=56, space="port", wet=0.14)
def f(r, v):
    q = (1, 1.08, 0.93)[v]
    return mix((shards(0.95, r, 1250 * q, 170, 0.6, 2.7, 0.3), 0, 1), (thump(95 * q, 0.35, r, 0.16, 1.3, 0.3, 2.5), 0, 0.9), (stone(620 * q, 0.1, r, 0.03, 0.3), 0, 0.4), (glass(740 * q, 0.7, r, 0.4, 0.3), 0, 0.3))


@snd("bolko.secondary", n=2, lufs=-19, dist=32)
def f(r, v):
    """Tap of the pipe on glass, then the crack."""
    q = (1, 1.07)[v]
    return mix((iron(840 * q, 0.2, r, 0.10, 0.3, 0.2, dull=0.15), 0, 0.5), (cup("D5", r, 0.5, 0.35, 0.3), 0.0, 0.8), (shards(0.3, r, 1700 * q, 80, 0.4, 2, 0.12), 0.075, 0.55), (wood(480 * q, 0.08, r, 0.03), 0, 0.3))


@snd("bolko.impact", n=3, lufs=-22, dist=36, pitches=(1.0, 1.07))
def f(r, v):
    q = (1, 1.1, 0.92)[v]
    return mix((glass(1450 * q, 0.2, r, 0.08, 0.25, 0.1), 0, 0.8), (stone(980 * q, 0.06, r, 0.02, 0.3), 0, 0.6), (thump(170 * q, 0.1, r, 0.05, 0.7, 0.2, 2.5), 0, 0.7), (shards(0.16, r, 1900 * q, 70, 0.3, 1.8, 0.06), 0.004, 0.35))


@snd("bolko.reload", lufs=-21, dist=24)
def f(r, v):
    """Fills one lung for the pipe and one for talking."""
    return mix((gulp_air(r, 0.75), 0, 1), (blow(r, 0.3, 172), 0.80, 0.3), (iron(700, 0.12, r, 0.06, 0.4, 0.2), 0.78, 0.25))


@snd("bolko.a1", lufs=-17, **GUN)
def f(r, v):
    """A glass bell closes over a friend."""
    d = 0.35
    return mix((blow(r, d, 196, pts(d, [(0, 0), (0.04, 1), (d, 0.1)])), 0, 0.7), (whoosh(d, [(0, 400), (d, 1300)], 0.5, r), 0, 0.4), (cup("D4", r, 1.4, 1.2, 0.6), 0.26, 0.9), (cup("A4", r, 1.2, 1.0, 0.6), 0.29, 0.5), (verre("D5", 0.4, r, 0.1, 0.6), 0.3, 0.25), (thump(105, 0.25, r, 0.12, 0.7, 0.1, 5), 0.26, 0.6))


@snd("bolko.a2", lufs=-17, **GUN)
def f(r, v):
    """Everything he has got, straight ahead; the hanging bubbles ring as they go."""
    d = 0.95
    bl = air(d, lambda F, t: bump(F, 600 + 900 * np.exp(-t / 0.2), 0.7) + 0.3 * bump(F, 220, 0.6), r) * pts(d, [(0, 0), (0.03, 1), (0.4, 0.7), (d, 0)])
    return mix((norm(bl), 0, 0.9), (blow(r, d, 147, pts(d, [(0, 0), (0.03, 1), (d, 0)])), 0, 0.8), (thump(90, 0.3, r, 0.15, 0.6, 0.1, 6), 0, 0.5), *[(cup(n, r, 0.8, 0.6), t, 0.24) for n, t in (("A4", 0.06), ("D5", 0.14), ("F5", 0.2), ("G5", 0.31))])


@snd("bolko.a3", lufs=-18, **GUN)
def f(r, v):
    """Hup! Hanging on to his own bubble."""
    d = 0.8
    f0 = pts(d, [(0, 330), (d, 700)], "exp")
    sq = wave(phase(f0), table([1, 0.25, 0.12, 0.06, 0.03])) * smooth_noise(d, 20, r, 0.2, 1) * swell(d, 0.08, 0.35)
    hup = voice(0.16, [(0, 175), (0.05, 220), (0.16, 262)], [(0, "a"), (0.16, "u")], r, 1.0, 0.3, 0.05, swell(0.16, 0.012, 0.08))
    return mix((hup, 0, 0.8), (norm(sq), 0.08, 0.35), (whoosh(d, [(0, 300), (d, 1300)], 0.5, r), 0.05, 0.5), (cup("D4", r, 0.9, 0.7), 0.08, 0.45), (blow(r, 0.6, 196), 0.05, 0.4))


@snd("bolko.ult", lufs=-14, **BIG)
def f(r, v):
    """One second of breath and a dome big enough to live in."""
    d = 1.0
    f0 = pts(d, [(0, 587), (d, 147)], "exp")
    swellg = (wave(phase(f0), table([1, 0.15, 0.06, 0.03])) + 0.4 * np.sin(phase(f0 * 2.32)) + 0.2 * np.sin(phase(f0 * 4.25))) * pts(d, [(0, 0), (0.2, 0.7), (0.95, 1), (d, 0)])
    return mix((gulp_air(r, 0.14), 0, 0.3), (blow(r, d, 110, pts(d, [(0, 0), (0.06, 0.7), (0.9, 1), (d, 0)])), 0.06, 0.9), (norm(swellg), 0.06, 0.5), (rumble(1.3, r, 32, 120, pts(1.3, [(0, 0), (1.0, 1), (1.3, 0)])), 0, 0.4),
               (cup("D3", r, 2.0, 1.9, 1.2), 1.04, 1), (cup("A3", r, 1.8, 1.6, 0.9), 1.05, 0.6), (cup("D4", r, 1.6, 1.4, 0.7), 1.07, 0.45), (verre("A4", 0.8, r, 0.2, 0.8), 1.05, 0.22), (thump(60, 0.7, r, 0.32, 1.0, 0.2, 7), 1.04, 0.8))


@snd("bolko.ult_end", lufs=-12, **BIG)
def f(r, v):
    """The dome breathes in, and then it is everywhere."""
    suck = air(0.42, lambda F, t: bump(F, 300 + 2600 * (t / 0.42) ** 2, 0.6), r, 512) * pts(0.42, [(0, 0), (0.40, 1), (0.42, 0)]) ** 1.6
    return mix((norm(suck), 0, 0.5), (verre("D4", 0.3, r, 0.25, 0.1), 0, 0.3), (thump(48, 1.0, r, 0.5, 2.2, 0.3, 3), 0.42, 1), (shards(1.6, r, 950, 230, 0.8, 3.2, 0.45), 0.42, 0.9), (glass(294, 1.2, r, 0.7, 0.4), 0.42, 0.45), (rubble(0.5, r, 0.4), 0.43, 0.2))


@snd("bolko.step", n=4, lufs=-28, dist=18, pitches=(1.0, 0.95))
def f(r, v):
    """Thin leather soles and three glass balls on a belt."""
    q = (1, 1.07, 0.94, 1.03)[v]
    return mix((thump(140 * q, 0.1, r, 0.055, 0.5, 0.3, 4), 0, 1), (wood(330 * q, 0.07, r, 0.025, 1.0, 0.6), 0, 0.4), (gravel(0.07, [(0, 180), (0.07, 10)], r, 900, 3200, 0.003), 0.002, 0.3), (glass(1500 * r.uniform(0.9, 1.2), 0.2, r, 0.09, 0.4), 0.03, 0.10), (glass(1850 * r.uniform(0.9, 1.1), 0.2, r, 0.08, 0.4), 0.048, 0.07))


@snd("bolko.hurt", n=3, lufs=-20, **VOX)
def f(r, v):
    a, b, d = ((196, 147, 0.2), (220, 165, 0.17), (185, 220, 0.16))[v]
    return mix((voice(d, [(0, a), (d, b)], [(0, ("u", "a", "e")[v]), (d, "u")], r, 1.0, 0.4, 0.08, swell(d, 0.01, d * 0.6)), 0, 1), (gulp_air(r, 0.16, False), 0.005, 0.35), (glass(1600, 0.15, r, 0.07, 0.3), 0, 0.15), (thump(140, 0.12, r, 0.06, 0.5), 0, 0.35))


@snd("bolko.death", lufs=-16, dist=44, space="port", wet=0.16)
def f(r, v):
    """A long leak, a rolling ball, a small crash."""
    d = 1.0
    sigh = voice(d, [(0, 220), (0.15, 240), (d, 110)], [(0, "a"), (0.5, "o"), (d, "u")], r, 1.0, 0.45, 0.05, swell(d, 0.03, 0.6))
    roll = spin(cup("A5", r, 0.7, 1.6), [(0, 13), (0.7, 7)], r, 0.8) * pts(0.7, [(0, 0.3), (0.3, 1), (0.7, 0.8)])
    return mix((sigh, 0, 0.8), (blow(r, 0.9, 130, pts(0.9, [(0, 1), (0.9, 0)])), 0.05, 0.3), (thump(85, 0.35, r, 0.16, 0.8, 0.2, 6), 0.72, 0.7), (iron(520, 0.5, r, 0.3, 0.4, 0.2), 0.78, 0.4), (iron(560, 0.3, r, 0.2, 0.4, 0.2), 0.93, 0.25), (roll, 0.8, 0.4), (shards(0.5, r, 1600, 80, 0.5, 2.3, 0.2), 1.52, 0.6))


@snd("bolko.emote", lufs=-18, **VOX)
def f(r, v):
    """He explains. He explains a bit more. Pop."""
    syl = [(0, 165, 196, 0.10, "a", "e"), (0.12, 185, 175, 0.09, "o", "a"), (0.24, 196, 220, 0.10, "i", "e"), (0.36, 220, 196, 0.08, "a", "o"), (0.47, 196, 175, 0.10, "u", "a"), (0.60, 208, 247, 0.09, "e", "i"), (0.72, 196, 294, 0.20, "a", "e")]
    return mix(*[(voice(d + 0.03, [(0, a), (d, b)], [(0, x), (d, y)], r, 0.98, 0.22, 0.03, swell(d + 0.03, 0.015, 0.05)), t, 0.8) for t, a, b, d, x, y in syl], (gulp_air(r, 0.16), 0.93, 0.35), (blow(r, 0.2, 196), 1.08, 0.35), (np.concatenate([fade(np.sin(phase(pts(0.06, [(0, 330), (0.008, 800), (0.06, 520)], "exp"))) * dec(0.06, 0.04, 0.001), 0, 0.01)]), 1.26, 0.7), (cup("A5", r, 0.5, 0.4), 1.262, 0.35))


@snd("bolko.select", lufs=-16, dist=32, space="port", wet=0.16)
def f(r, v):
    """In. Out. And out of the pipe come three glasses that agree with each other."""
    d = 0.75
    f0 = pts(d, [(0, 294), (0.25, 440), (d, 587)], "cos")
    gl = (wave(phase(f0), table([1, 0.12, 0.05, 0.02])) + 0.3 * np.sin(phase(f0 * 2.32))) * swell(d, 0.15, 0.2)
    return mix((gulp_air(r, 0.4), 0, 0.5), (blow(r, d, 147), 0.42, 0.6), (norm(gl), 0.42, 0.4), (cup("D5", r, 1.2, 0.9), 1.16, 0.7), (cup("A5", r, 1.1, 0.8), 1.32, 0.6), (cup("F5", r, 1.2, 0.9), 1.48, 0.65), (cup("D4", r, 1.4, 1.3), 1.48, 0.45), (bass_pizz("D2", r, 1), 1.48, 0.4), (glass(2349, 0.8, r, 0.5), 1.64, 0.10))


# ================================================================ GLUSZA: something is missing

QUIET = dict(clear=-34, low=38)


def dead(f, r, d=1.6, t60=2.2, muffle=1100):
    """The bell that hangs wrong. A semitone off the town, partials bent, wool inside."""
    b = bell(f, d, r, t60, 0.8, 2.2, 0.05, wrong=1.0, split=0.006)
    return norm(lp(b, muffle, 1))


def hush(d, r, up=True, f0=1600, f1=130):
    """Sound leaving the room: noise that closes, or the other way round."""
    c = sweep_curve([(0, f0), (d, f1)] if up else [(0, f1), (d, f0)])
    x = air(d, lambda F, t: cut(F, c(t), 3) * rise(F, 60, 1) * (F / 400) ** -0.5, r, 2048)
    return norm(x * (pts(d, [(0, 0), (d * 0.15, 1), (d, 0)]) if up else pts(d, [(0, 0), (d * 0.94, 1), (d, 0)]) ** 1.8))


def heart(r, f=46):
    return mix((thump(f, 0.35, r, 0.16, 0.5, 0.0, 12), 0, 1), (thump(f * 0.88, 0.35, r, 0.14, 0.4, 0.0, 12), 0.21, 0.6))


@snd("glusza.primary", n=4, lufs=-22, dist=32, clear=-24, low=40)
def f(r, v):
    """A wet weight on a chain, thrown and taken back. No crack; just the arrival."""
    q = (1, 1.06, 0.94, 1.03)[v]
    lash = whoosh(0.16, [(0, 300), (0.05, 900 * q), (0.16, 300)], 0.45, r, pts(0.16, [(0, 0), (0.03, 1), (0.16, 0)]))
    return mix((thump(82 * q, 0.28, r, 0.12, 0.9, 0.2, 5), 0.0, 1), (lash, 0, 0.7), (squish(0.12, r, 360 * q), 0.03, 0.45), (lp(chain(0.22, [(0, 60), (0.22, 20)], r, 1200), 1800, 1), 0.01, 0.16), (dead(156 * q, r, 0.35, 0.3, 700), 0.0, 0.25))


@snd("glusza.secondary", lufs=-17, dist=52, space="sub", wet=0.3, clear=-30, low=38, tail=0.4)
def f(r, v):
    """Beat: a wave you feel in the teeth."""
    return mix((dead(155.6, r, 1.8, 2.0, 1500), 0, 1), (thump(50, 0.7, r, 0.32, 1.0, 0.1, 9), 0, 0.8), (hush(0.8, r, True, 2200, 120), 0.0, 0.4), (iron(410, 0.25, r, 0.09, 1.4, 0.1, dull=0.3), 0, 0.2))


@snd("glusza.impact", n=3, lufs=-22, dist=32, clear=-22)
def f(r, v):
    q = (1, 1.08, 0.92)[v]
    return mix((thump(105 * q, 0.2, r, 0.09, 0.9, 0.2, 3.5), 0, 1), (squish(0.09, r, 420 * q), 0.0, 0.5), (stone(520 * q, 0.07, r, 0.02, 0.8), 0, 0.35), (dead(311 * q, r, 0.3, 0.2, 1400), 0, 0.25))


@snd("glusza.reload", lufs=-27, dist=16, clear=-24)
def f(r, v):
    return mix((lp(chain(0.7, [(0, 14), (0.4, 34), (0.7, 6)], r, 1100), 2200, 1), 0, 0.7), (squish(0.14, r, 300), 0.62, 0.6), (thump(90, 0.15, r, 0.07, 0.4, 0, 9), 0.70, 0.8))


@snd("glusza.a1", lufs=-20, dist=44, space="sub", wet=0.2, tail=0.3, **QUIET)
def f(r, v):
    """The sound goes out of the street."""
    back = dead(155.6, r, 0.9, 1.2, 1500)[::-1] * pts(0.9, [(0, 0), (0.85, 1), (0.9, 0)])
    return mix((back, 0, 0.7), (hush(1.0, r, True, 3200, 90), 0.0, 0.6), (thump(41, 0.8, r, 0.4, 0.4, 0, 14), 0.9, 1))


@snd("glusza.silence", lufs=-30, dist=40, space="sub", wet=0.3, tail=0.5, **QUIET)
def f(r, v):
    """Inside the silence: your own heart, and wool."""
    wool = air(1.9, lambda F, t: bump(F, 110, 0.6), r, 4096) * swell(1.9, 0.7, 0.8)
    return mix((heart(r), 0.1, 1), (heart(r, 45), 1.0, 0.85), (norm(wool), 0, 0.3))


@snd("glusza.toll", n=2, lufs=-13, dist=96, space="krypta", wet=0.3, clear=-30, low=36, tail=0.9)
def f(r, v):
    """One toll, wrong. The whole town is in D; this is not."""
    q = (1, 0.997)[v]
    lead = dead(155.6 * q, r, 0.35, 1.0, 2400)[::-1] * pts(0.35, [(0, 0), (0.34, 1), (0.35, 0.4)])
    return mix((lead, 0, 0.22), (dead(155.6 * q, r, 3.4, 5.5, 2600), 0.35, 1), (dead(77.8 * q, r, 3.0, 4.0, 700), 0.35, 0.4), (thump(40, 0.9, r, 0.45, 1.0, 0.1, 8), 0.35, 0.7), (iron(370, 0.4, r, 0.14, 0.9, 0.2, dull=0.2), 0.35, 0.2))


@snd("glusza.a2", lufs=-18, clear=-24, **{k: v for k, v in GUN.items()})
def f(r, v):
    """She throws her head: 0.6 s of a very large thing passing overhead. The landing is glusza.toll."""
    d = 0.7
    hollow = air(d, lambda F, t: bump(F, 156 * (1 + 0.25 * t / d), 0.12) + 0.6 * bump(F, 311 * (1 + 0.25 * t / d), 0.10) + 0.25 * bump(F, 470, 0.5), r, 4096) * pts(d, [(0, 0), (0.45, 1), (d, 0)])
    return mix((iron(330, 0.4, r, 0.18, 0.8, 0.2, dull=0.15), 0, 0.5), (lp(chain(0.2, [(0, 50), (0.2, 10)], r, 1100), 2200, 1), 0.01, 0.3), (norm(hollow), 0.03, 0.9), (whoosh(d, [(0, 250), (0.45, 700), (d, 380)], 0.6, r), 0.02, 0.6), (thump(72, 0.3, r, 0.14, 0.6, 0.1, 7), 0, 0.6))


@snd("glusza.a3", lufs=-22, dist=28, clear=-24, low=38)
def f(r, v):
    """You were not looking."""
    return mix((creak(0.10, [(0, 40), (0.1, 70)], wood_body(r, 260, 0.04), r, 0.4), 0, 0.3), (thump(64, 0.3, r, 0.13, 0.7, 0.1, 8), 0.02, 0.9), (whoosh(0.5, [(0, 180), (0.2, 520), (0.5, 240)], 0.5, r, pts(0.5, [(0, 0), (0.15, 1), (0.5, 0)])), 0.03, 0.8), (breath(0.35, [(0, 500), (0.35, 900)], r, 0.35, pts(0.35, [(0, 0), (0.3, 1), (0.35, 0)])), 0.12, 0.25))


@snd("glusza.ult", lufs=-13, space="krypta", wet=0.25, dist=96, tail=0.6, clear=-30, low=34)
def f(r, v):
    """It gets dark first. The three strokes themselves are glusza.toll."""
    d = 1.5
    back = dead(155.6, r, d, 3, 1800)[::-1] * pts(d, [(0, 0), (d - 0.03, 1), (d, 0)]) ** 1.3
    return mix((back, 0, 0.7), (hush(d, r, False, 1400, 90), 0, 0.35), (rumble(2.2, r, 28, 90, pts(2.2, [(0, 0), (1.5, 1), (2.2, 0)])), 0, 0.5), (heart(r, 42), 0.35, 0.5), (heart(r, 42), 1.02, 0.7), (thump(36, 1.2, r, 0.6, 0.8, 0, 12), 1.5, 1), (choir("D2", 0.9, r, 1, "o", 3, 0.6, 0.6, 1.3), 0.5, 0.18), (choir("Eb3", 0.9, r, 1, "u", 3, 0.7, 0.6, 1.2), 0.5, 0.14))


@snd("glusza.ult_end", lufs=-18, dist=80, space="port", wet=0.2, tail=0.5, clear=-24)
def f(r, v):
    """The town may be heard again: a door opens on wind and one honest little bell."""
    d = 1.1
    op = air(d, lambda F, t: cut(F, 120 + 3800 * np.clip(t / d, 0, 1) ** 2, 2) * rise(F, 90, 1), r) * pts(d, [(0, 0), (0.8, 1), (d, 0)])
    return mix((dead(155.6, r, 0.8, 0.8, 600), 0, 0.5), (norm(op), 0, 0.6), (handbell("D5", r, 1, 1.8, 1.8), 0.85, 0.35), (handbell("A5", r, 1, 1.6, 1.5), 1.0, 0.2))


@snd("glusza.step", n=4, lufs=-36, dist=10, clear=-26, pitches=(1.0, 0.94))
def f(r, v):
    q = (1, 1.08, 0.93, 1.04)[v]
    return mix((thump(95 * q, 0.09, r, 0.04, 0.4, 0.1, 9), 0, 1), (squish(0.06, r, 480 * q), 0.006, 0.3))


@snd("glusza.hurt", n=3, lufs=-22, clear=-26, **VOX)
def f(r, v):
    """Struck bronze with a hand laid on it at once."""
    q = (1, 1.09, 0.92)[v]
    return mix((dead(233 * q, r, 0.4, 0.28, 1500), 0, 1), (thump(98 * q, 0.2, r, 0.09, 0.7, 0.2, 5), 0, 0.7), (breath(0.18, [(0, 600), (0.18, 380)], r, 0.35, pts(0.18, [(0, 0), (0.02, 1), (0.18, 0)])), 0.02, 0.3))


@snd("glusza.death", lufs=-14, dist=72, space="krypta", wet=0.25, clear=-24, low=36, tail=0.9)
def f(r, v):
    """The bell falls the rest of the way."""
    clang = [(bell(f, 2.6, r, 2.6, 0.9, 1.0, 0.2, wrong=w, split=0.004), t, g) for f, t, g, w in ((155.6, 0.45, 1, 1.0), (151, 0.83, 0.6, 0.7), (147.5, 1.10, 0.42, 0.35), (146.8, 1.30, 0.32, 0.0))]
    return mix((creak(0.4, [(0, 30), (0.4, 75)], wood_body(r, 230, 0.06), r, 0.35, env=swell(0.4, 0.1, 0.1)), 0, 0.35), *clang, (thump(46, 1.0, r, 0.45, 1.4, 0.2, 5), 0.45, 0.9), (thump(58, 0.5, r, 0.25, 0.8, 0.2, 5), 0.83, 0.5), (chain(0.9, [(0, 60), (0.9, 5)], r, 1200), 0.47, 0.14), (squish(0.3, r, 280), 0.5, 0.25))


@snd("glusza.emote", lufs=-24, clear=-26, **VOX)
def f(r, v):
    """Teeth close, slowly. A very small breath."""
    teeth = [(iron(r.uniform(560, 760), 0.15, r, 0.05, 0.7, 0.15, dull=0.25), 0.07 * i + 0.01 * r.random(), 0.5 - 0.04 * i) for i in range(7)]
    return mix(*teeth, (breath(0.6, [(0, 420), (0.6, 800)], r, 0.3, swell(0.6, 0.4, 0.15)), 0.62, 0.45), (thump(60, 0.3, r, 0.12, 0.4, 0, 12), 1.22, 0.6))


@snd("glusza.select", lufs=-17, dist=32, space="krypta", wet=0.22, tail=0.4, clear=-28, low=36)
def f(r, v):
    """Almost nothing. Then one wrong toll, and a hand on it before it can finish."""
    b = dead(155.6, r, 1.5, 4.0, 2400) * pts(1.5, [(0, 1), (0.95, 1), (1.03, 0.03), (1.5, 0)])
    return mix((hush(0.75, r, True, 900, 80), 0, 0.14), (heart(r, 44), 0.18, 0.22), (b, 0.8, 1), (thump(42, 0.8, r, 0.35, 0.9, 0.1, 8), 0.8, 0.6), (thump(120, 0.12, r, 0.05, 0.2, 0, 8), 1.80, 0.16))
