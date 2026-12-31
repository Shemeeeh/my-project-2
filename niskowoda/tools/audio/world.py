"""Sounds of the town: waves, creatures, the bell, structures, amber, pickups."""
from instruments import *
from registry import snd
from voices import *


# ---------------------------------------------------------------- the wave horn and the boss

@snd("fala.rog", n=2, lufs=-15, dist=96, space="far", wet=0.5, low=60, tail=0.4)
def f(r, v):
    a, b = (("D3", "A3"), ("A2", "D3"))[v]
    x = horn(a, 0.75, r, 0.8, 0.10, 0.25, bright=0.8)
    y = horn(b, 1.5, r, 1.0, 0.16, 0.7, bright=0.95, vib=0.004)
    y2 = horn(b, 1.45, r, 0.6, 0.2, 0.7, bright=0.7)
    return mix((x, 0, 0.75), (y, 0.68, 1), (y2 * 1.0, 0.71, 0.5))


def rubble(d, r, big=1.0):
    """Falling masonry: stones of every size and grit."""
    g = grains(d, [(0, 60 * big), (d * 0.4, 30 * big), (d, 4)], lambda i, t: stone(r.uniform(240, 1300), 0.16, r, 0.06, 0.9, 0.6) * r.uniform(0.15, 0.8) ** 1.2, r)
    crumble = air(d, lambda F, t: bump(F, 900, 1.1), r, 512) * smooth_noise(d, 90, r) ** 2.5 * pts(d, [(0, 0.6), (0.05, 1), (d * 0.5, 0.35), (d, 0)])
    return mix((g, 0, 0.9), (norm(crumble), 0, 0.7), (gravel(d, [(0, 420 * big), (d * 0.5, 160), (d, 10)], r, 350, 3200), 0, 0.7))


def rumble(d, r, f0=30, f1=140, env=None):
    x = air(d, lambda F, t: rise(F, f0, 3) * cut(F, f1, 2), r, 4096)
    x = x * (0.7 + 0.3 * smooth_noise(d, 9, r))
    return norm(x * (swell(d, 0.05, d * 0.7) if env is None else fit(env, ns(d))))


@snd("pustelnik.uderzenie", n=3, lufs=-13, dist=64, space="port", wet=0.25, low=32)
def f(r, v):
    q = (1, 0.93, 1.07)[v]
    return mix((thump(44 * q, 1.0, r, 0.55, 2.0, 0.3, 5), 0, 1),
               (wood(210 * q, 0.4, r, 0.14, 1.2, 1.2), 0, 0.5), (stone(330 * q, 0.3, r, 0.09, 1.5), 0.006, 0.45),
               (rubble(0.8, r, 0.8), 0.02, 0.30), (rumble(0.9, r), 0.01, 0.5),
               (bell(146.8 * q, 1.3, r, 2.2, 0.6, 3), 0.05, 0.10))


@snd("pustelnik.smierc", lufs=-12, dist=96, space="port", wet=0.3, low=32, tail=0.6)
def f(r, v):
    moan = voice(1.7, [(0, 78), (0.35, 96), (1.7, 44)], [(0, "o"), (0.6, "a"), (1.7, "u")], r, 1.9, 0.25, 0.5, pts(1.7, [(0, 0), (0.15, 1), (0.8, 0.8), (1.7, 0)]))
    toll = [(bell(f, 2.6, r, 3.5, 0.8, 1.4), t, g) for f, t, g in ((146.8, 1.15, 0.32), (138.5, 1.75, 0.24), (130.8, 2.45, 0.30))]
    return mix((moan, 0, 0.8), (thump(40, 1.1, r, 0.6, 1.6, 0.3), 1.15, 1), (thump(36, 1.3, r, 0.7, 1.6, 0.3), 2.45, 0.9),
               (rubble(2.6, r, 1.2), 0.9, 0.5), (rumble(3.2, r, env=pts(3.2, [(0, 0), (0.9, 0.5), (1.6, 1), (3.2, 0)])), 0.4, 0.6), *toll, dur=4.6)


@snd("pustelnik.kamien", n=3, lufs=-15, dist=48, space="port", wet=0.2)
def f(r, v):
    q = r.uniform(0.9, 1.1)
    return mix((thump(66 * q, 0.6, r, 0.3, 1.5, 0.4), 0, 1), (stone(420 * q, 0.25, r, 0.08), 0, 0.7), (stone(900 * q, 0.2, r, 0.05), 0.018, 0.4), (rubble(0.55, r, 0.9), 0.015, 0.45))


@snd("pustelnik.dzwon", lufs=-12, dist=80, space="port", wet=0.25, tail=0.8)
def f(r, v):
    spin = air(1.3, lambda F, t: bump(F, 260 * (1 + 0.8 * np.sin(TAU * 2.4 * t)), 0.6), r) * pts(1.3, [(0, 0.2), (0.35, 1), (1.3, 0)])
    return mix((bell(146.8, 3.4, r, 5, 1.3, 0.5, 0.25), 0, 1), (bell(155.0, 3.0, r, 3, 0.7, 1.2), 0.012, 0.18), (norm(spin), 0, 0.35), (thump(52, 0.7, r, 0.4), 0, 0.5))


@snd("pustelnik.ryk", n=2, lufs=-12, dist=80, space="port", wet=0.3, tail=0.3)
def f(r, v):
    d = (1.9, 2.2)[v]
    q = (1, 0.88)[v]
    e = pts(d, [(0, 0), (0.10, 0.5), (0.45, 1), (d * 0.6, 0.75), (d * 0.8, 0.5), (d, 0)])
    torn = 0.55 + 0.45 * np.clip(smooth_noise(d, 26, r, -0.6, 1.2), 0, 1)
    a = voice(d, [(0, 62 * q), (0.4, 124 * q), (d * 0.7, 92 * q), (d, 50 * q)], [(0, "u"), (0.18, "o"), (0.45, "a"), (d * 0.6, "a"), (d * 0.85, "o"), (d, "u")], r, 1.55, 0.18, 0.8, e, 0.05, 0.7)
    b = voice(d, [(0, 43 * q), (0.4, 81 * q), (d, 38 * q)], [(0, "u"), (0.5, "o"), (d, "u")], r, 2.4, 0.15, 0.6, e, 0.05, 0.9)
    gargle = bubbles(d, [(0, 20), (0.5, 90), (d, 15)], r, 140, 700, 0.3)
    shell = creak(d, [(0, 30), (d * 0.5, 75), (d, 25)], wood_body(r, 240, 0.09), r, 0.3, env=e)
    hum = modal(d, [146.8, 174.6, 293.7, 441], [1.6, 1.4, 1.2, 0.9], [0.8, 0.6, 0.5, 0.3], r, split=0.004) * swell(d, 0.6, 0.8)
    return mix((a * torn, 0, 1), (b, 0, 0.5), (norm(gargle), 0.05, 0.22), (shell, 0, 0.3), (rumble(d, r, 35, 120, e), 0, 0.2), (norm(hum), 0, 0.28))


# ---------------------------------------------------------------- line creatures, camps, mantas

@snd("procarz.strzal", n=3, lufs=-22, dist=28, pitches=(1.0, 1.06))
def f(r, v):
    q = (1, 1.08, 0.94)[v]
    sling = whoosh(0.13, [(0, 500 * q), (0.08, 1700 * q), (0.13, 1200)], 0.5, r, pts(0.13, [(0, 0.1), (0.075, 1), (0.13, 0)]))
    cord = pluck(190 * q, 0.16, r, 0.10, 0.5, 0.1)
    return mix((sling, 0, 0.7), (cord, 0.07, 0.6), (stone(1100 * q, 0.06, r, 0.02), 0.075, 0.25))


@snd("procarz.atak", n=3, lufs=-23, dist=24, pitches=(1.0, 1.06))
def f(r, v):
    q = (1, 1.1, 0.92)[v]
    return mix((stone(760 * q, 0.1, r, 0.03), 0, 0.8), (thump(150 * q, 0.16, r, 0.09, 0.6, 0.3, 3), 0, 0.7), (gravel(0.12, [(0, 160), (0.12, 10)], r, 900, 3500), 0.01, 0.5))


@snd("tarczak.atak", n=3, lufs=-21, dist=28, pitches=(1.0, 0.95))
def f(r, v):
    q = (1, 1.09, 0.93)[v]
    return mix((wood(230 * q, 0.3, r, 0.11, 1.2, 1.3), 0, 1), (pail(410 * q, 0.4, r, 0.22, 0.6, 0.2, 0.3), 0.004, 0.35), (thump(95 * q, 0.25, r, 0.12, 0.8, 0.2), 0, 0.7))


@snd("taran.atak", n=3, lufs=-17, dist=40, space="port", wet=0.12)
def f(r, v):
    q = (1, 1.06, 0.94)[v]
    return mix((creak(0.10, [(0, 60), (0.1, 110)], wood_body(r, 300), r), 0, 0.16), (thump(58 * q, 0.7, r, 0.34, 1.6, 0.3), 0.06, 1),
               (wood(150 * q, 0.4, r, 0.16, 1.6, 1.3), 0.06, 0.8), (chain(0.45, [(0, 40), (0.45, 6)], r, 1300), 0.09, 0.14))


def flap(d, r, f0=180):
    """One slow beat of a very large wet wing."""
    x = air(d, lambda F, t: bump(F, f0 * (1 + 1.5 * np.sin(np.pi * np.clip(t / d, 0, 1))), 0.7) + 0.12 * bump(F, 1500, 0.8), r, 2048)
    return norm(x * swell(d, d * 0.45, d * 0.55))


def manta_call(d, r, f=150):
    return voice(d, [(0, f * 0.8), (d * 0.35, f * 1.5), (d, f * 1.12)], [(0, "u"), (d * 0.4, "o"), (d, "u")], r, 1.7, 0.09, 0.0, swell(d, 0.12, d * 0.55), 0.008, 1.3, vib=0.012)


@snd("plaszczka.wsiadanie", n=2, lufs=-19, dist=28, space="port", wet=0.12)
def f(r, v):
    q = (1, 1.12)[v]
    slap = air(0.12, lambda F, t: bump(F, 420, 0.8) + 0.3 * bump(F, 1900, 0.6), r, 256) * dec(0.12, 0.09, 0.002)
    return mix((norm(slap), 0, 0.8), (thump(92 * q, 0.3, r, 0.16, 0.6, 0.1, 8), 0, 0.8), (bubbles(0.5, [(0, 40), (0.5, 8)], r, 400, 1600), 0.03, 0.35), (manta_call(0.7, r, 165 * q), 0.12, 0.55))


@snd("plaszczka.lot", lufs=-17, dist=40, space="port", wet=0.2, tail=0.3)
def f(r, v):
    rush = air(2.2, lambda F, t: bump(F, 300 + 500 * np.clip(t / 0.9, 0, 1) - 200 * np.clip((t - 1.2), 0, 1), 0.8), r) * pts(2.2, [(0, 0), (0.7, 1), (2.2, 0)])
    return mix((flap(0.7, r, 130), 0, 1), (flap(0.62, r, 150), 0.62, 0.9), (flap(0.6, r, 160), 1.2, 0.7), (norm(rush), 0.1, 0.22), (manta_call(1.3, r, 150), 0.35, 0.75), (bubbles(0.8, [(0, 60), (0.8, 5)], r, 500, 1800), 0.0, 0.25))


@snd("meduza.strzal", n=3, lufs=-20, dist=28, pitches=(1.0, 1.07))
def f(r, v):
    q = (1, 1.14, 0.9)[v]
    d = 0.32
    blop = fade(np.sin(phase(pts(d, [(0, 190 * q), (0.05, 260 * q), (0.16, 620 * q), (d, 700 * q)], "exp"))) * dec(d, 0.26, 0.012))
    g = glass(980 * q, 0.5, r, 0.35, 0.5, 0.04)
    buzz = harm(np.full(ns(0.25), 118 * q), lambda k, fk: np.exp(-0.5 * (np.log2(fk / 1500) / 0.5) ** 2), 40, 5000) * dec(0.25, 0.16, 0.01)
    return mix((blop, 0, 0.9), (g, 0.035, 0.3), (norm(buzz), 0.02, 0.18), (bubbles(0.3, [(0, 50), (0.3, 5)], r, 500, 2200), 0.03, 0.4))


@snd("dzwoniak.uderzenie", n=3, lufs=-18, dist=32, space="port", wet=0.12)
def f(r, v):
    q = (1, 1.06, 0.945)[v]
    b = bell(392 * q, 1.0, r, 1.1, 0.9, 0.6, 0.25, 0.5, 0.004)  # small and cracked
    crack = creak(0.25, [(0, 392 * q), (0.25, 380 * q)], metal_body(r, 1500, 0.03), r, 0.05)  # the lips of the crack rattle
    crack = crack * np.exp(-tt(1)[:len(crack)] / 0.05)
    return mix((thump(88 * q, 0.5, r, 0.22, 1.2, 0.3), 0, 0.9), (b, 0, 0.6), (crack, 0.003, 0.10), (gravel(0.25, [(0, 200), (0.25, 10)], r, 600, 2800), 0.01, 0.5))


# ---------------------------------------------------------------- the Great Bell

@snd("dzwon.wielki", lufs=-11, dist=200, space="far", wet=0.35, low=38, tail=1.5, q=5)
def f(r, v):
    a = bell(146.8, 7.0, r, 13, 1.3, 0.5, 0.15, split=0.0016)
    sub = strike(6.0, [73.4, 73.7], [9, 8], [1, 0.8], 8, r, 0.0)
    clap = iron(620, 0.4, r, 0.12, 0.7, 0.3, dull=0.2)
    return mix((a, 0, 1), (norm(sub), 0, 0.16), (clap, 0, 0.16), (thump(60, 0.8, r, 0.4), 0, 0.3))


@snd("dzwon.trafienie", n=4, lufs=-18, dist=64, space="port", wet=0.15)
def f(r, v):
    q = (1, 1.004, 0.996, 1.002)[v]
    b = bell(293.7 * q, 1.5, r, 1.6, (0.8, 1, 0.7, 0.9)[v], (0.6, 0.4, 0.9, 0.5)[v], 0.3)
    return mix((b, 0, 0.9), (bell(146.8 * q, 1.5, r, 2.0, 0.6, 1.6), 0, 0.35), (stone(700 * r.uniform(0.8, 1.2), 0.1, r, 0.03), 0, 0.3))


# ---------------------------------------------------------------- common movement

@snd("common.dodge", n=3, lufs=-21, dist=20)
def f(r, v):
    q = (1, 1.12, 0.9)[v]
    w = whoosh(0.30, [(0, 420 * q), (0.09, 1500 * q), (0.30, 600)], 0.55, r, pts(0.3, [(0, 0.05), (0.07, 1), (0.3, 0)]))
    cloth = air(0.2, lambda F, t: bump(F, 2600, 0.8), r, 256) * smooth_noise(0.2, 45, r) ** 2 * dec(0.2, 0.18, 0.01)
    return mix((w, 0, 1), (norm(cloth), 0.0, 0.22), (thump(120 * q, 0.14, r, 0.07, 0.6, 0.4, 4), 0, 0.35))


@snd("common.land", n=3, lufs=-23, dist=16, pitches=(1.0, 0.94))
def f(r, v):
    q = (1, 1.1, 0.92)[v]
    return mix((thump(88 * q, 0.22, r, 0.12, 0.8, 0.25, 6), 0, 1), (gravel(0.16, [(0, 380), (0.16, 20)], r, 700, 3600), 0.004, 0.7), (wood(260 * q, 0.1, r, 0.04, 2, 0.6), 0, 0.2))


@snd("common.jumppad", n=2, lufs=-18, dist=32, space="port", wet=0.1)
def f(r, v):
    q = (1, 1.07)[v]
    plank = strike(0.5, np.array([1, 2.0, 3.6]) * 105 * q, [0.35, 0.16, 0.08], [1, 0.6, 0.3], 2.5, r, 0.3, bend=-0.35, bend_t=0.09)
    rope = pluck(98 * q, 0.6, r, 0.5, 0.4, 0.12)
    return mix((creak(0.09, [(0, 70), (0.09, 160)], wood_body(r, 380), r), 0, 0.2), (norm(plank), 0.04, 1), (rope, 0.045, 0.6),
               (whoosh(0.5, [(0, 350), (0.35, 1900), (0.5, 2300)], 0.5, r, pts(0.5, [(0, 0), (0.12, 1), (0.5, 0)])), 0.06, 0.45))


def splash(d, r, big=1.0):
    """Water thrown up and falling back: a hollow gulp, spray, then drops."""
    spray = air(d, lambda F, t: bump(F, 900 + 2200 * np.exp(-t / (d * 0.18)), 0.9) * cut(F, 7000, 1), r, 512) * pts(d, [(0, 0), (0.012, 1), (d * 0.35, 0.35), (d, 0)])
    gulp = bubbles(d, [(0, 90 * big), (d * 0.25, 60 * big), (d, 10)], r, 180 / big ** 0.5, 1500, 0.2, 1.4)
    return norm(mix((norm(spray), 0, 0.55), (norm(gulp), 0.005, 0.8)))


@snd("common.geyser", n=2, lufs=-16, dist=40, space="port", wet=0.15)
def f(r, v):
    d = 1.5
    pre = bubbles(0.35, [(0, 20), (0.35, 160)], r, 160, 900, 0.3)
    jet = air(d, lambda F, t: bump(F, 380 + 900 * np.clip(t / 0.3, 0, 1), 0.9) + 0.25 * bump(F, 3200, 0.7), r) * pts(d, [(0, 0), (0.06, 1), (0.6, 0.7), (d, 0)])
    return mix((norm(pre), 0, 0.5), (thump(70, 0.5, r, 0.3, 0.6, 0.2, 9), 0.28, 0.7), (norm(jet), 0.28, 0.9), (splash(1.1, r, 1.4), 0.55, 0.45))


# ---------------------------------------------------------------- structures

def timber(r, f=170, d=0.5):
    """A beam that snaps: a few splits, then the crack."""
    s = mix(*[(wood(f * r.uniform(2, 5), 0.06, r, 0.02, 0.3, 0.2, 0.8), t, g) for t, g in ((0, 0.3), (0.035, 0.4), (0.055, 0.5))])
    return norm(mix((s, 0, 0.6), (wood(f, d, r, 0.18, 0.7, 1.1, 0.8), 0.075, 1), (gravel(0.2, [(0, 600), (0.2, 20)], r, 1200, 6000), 0.075, 0.6)))


@snd("budowla.upadek", lufs=-12, dist=128, space="port", wet=0.3, low=32, tail=0.8, longest=5.0)
def f(r, v):
    falls = [(rubble(1.6, r, 1.2), 0.75, 0.55), (rubble(1.8, r, 0.8), 1.7, 0.4)]
    beams = [(timber(r, f, 0.6), t, g) for f, t, g in ((190, 0, 0.8), (150, 0.32, 0.7), (230, 0.62, 0.5), (120, 1.25, 0.6))]
    hits = [(thump(f, 1.0, r, 0.55, 1.5, 0.3), t, g) for f, t, g in ((50, 0.78, 1), (44, 1.26, 0.9), (38, 1.95, 1))]
    chim = [(glass(f, 1.0, r, 0.6), t, 0.10) for f, t in ((1250, 1.3), (1710, 1.42), (980, 2.02))]
    toll = (bell(220, 3.0, r, 3.5, 0.6, 1.2), 1.96, 0.16)
    lean = creak(0.9, [(0, 22), (0.9, 90)], wood_body(r, 230, 0.1), r, 0.25, env=pts(0.9, [(0, 0.2), (0.75, 1), (0.9, 0)]))
    return mix((lean, 0.0, 0.4), (rumble(3.6, r, 30, 130, pts(3.6, [(0, 0), (0.7, 0.6), (1.7, 1), (3.6, 0)])), 0.3, 0.7), *falls, *beams, *hits, *chim, toll, dur=4.8)


@snd("budowla.trafienie", n=4, lufs=-21, dist=48, pitches=(1.0, 0.95))
def f(r, v):
    q = (1, 1.12, 0.9, 1.05)[v]
    return mix((stone(520 * q, 0.14, r, 0.045), 0, 0.8), (wood(240 * q, 0.2, r, 0.07, 1.0, 1.2), 0.002, 0.7), (thump(110 * q, 0.18, r, 0.09, 0.8, 0.2), 0, 0.6), (gravel(0.2, [(0, 220), (0.2, 10)], r, 700, 3200), 0.012, 0.5))


@snd("latarnia.namierza", n=2, lufs=-18, dist=48, space="port", wet=0.12)
def f(r, v):
    """The lens turns on brass teeth and the light finds you."""
    teeth = [(iron(1150 * r.uniform(0.96, 1.04), 0.09, r, 0.05, 0.3, 0.3, dull=0.15), 0.055 * i + 0.012 * r.random(), 0.32 - 0.02 * i) for i in range(7)]
    lens = rub("A4", 0.65, r, 1, 0.3, 0.3, 0.2) + 0.5 * fit(rub("D5", 0.55, r, 1, 0.35, 0.3, 0.2), ns(0.95))
    e = pts(0.95, [(0, 0), (0.55, 1), (0.95, 0)])
    return mix((lens * e, 0.0, 0.6), *teeth, (glass(1174.7, 0.5, r, 0.4), 0.52, 0.28))


@snd("latarnia.uderzenie", n=2, lufs=-14, dist=56, space="port", wet=0.18)
def f(r, v):
    q = (1, 1.06)[v]
    d = 0.8
    fw = air(d, lambda F, t: bump(F, 260 + 1500 * np.exp(-t / 0.07), 0.9), r, 512) * dec(d, 0.5, 0.008)
    shim = [(glass(f * q, 0.9, r, 0.6), 0.01 + 0.02 * i, 0.16) for i, f in enumerate((880, 1174.7, 1760, 2349))]
    siz = gravel(0.6, [(0, 260), (0.6, 10)], r, 2000, 6000, 0.002)
    return mix((norm(fw), 0, 1), (thump(74 * q, 0.6, r, 0.3, 1.8, 0.3, 4), 0, 0.9), *shim, (siz, 0.04, 0.35))


@snd("dzwig.skrzyp", n=2, lufs=-18, dist=48, space="port", wet=0.12)
def f(r, v):
    d = (0.95, 1.05)[v]
    p = ([(0, 34), (0.4, 88), (0.7, 60), (d, 100)], [(0, 60), (0.3, 42), (0.8, 105), (d, 84)])[v]
    w = creak(d, p, wood_body(r, 260, 0.10), r, 0.16, env=pts(d, [(0, 0), (0.1, 0.8), (d * 0.7, 1), (d, 0)]))
    rope = creak(d, [(0, 140), (d, 260)], wood_body(r, 700, 0.03), r, 0.4, 0.9, env=swell(d, 0.3, 0.4))
    pawl = [(iron(760, 0.12, r, 0.07, 0.4, 0.3), 0.14 + 0.19 * i, 0.3) for i in range(4)]
    return mix((w, 0, 1), (rope, 0, 0.18), *pawl)


@snd("dzwig.kotwica", n=2, lufs=-13, dist=64, space="port", wet=0.2, low=36)
def f(r, v):
    q = (1, 0.93)[v]
    run = chain(0.24, [(0, 60), (0.24, 160)], r, 1500)
    return mix((run, 0, 0.22), (whoosh(0.24, [(0, 300), (0.24, 900)], 0.6, r, pts(0.24, [(0, 0), (0.2, 1), (0.24, 0.2)])), 0, 0.25),
               (thump(48 * q, 1.0, r, 0.5, 1.8, 0.3, 4), 0.2, 1), (iron(196 * q, 1.4, r, 1.2, 0.5, 0.3, 0.004, 0.05), 0.2, 1.0), (iron(523 * q, 0.8, r, 0.45, 0.3, 0.3), 0.202, 0.4),
               (rubble(0.6, r, 0.6), 0.21, 0.35), (chain(0.5, [(0, 50), (0.5, 5)], r, 1400), 0.25, 0.15))


# ---------------------------------------------------------------- amber, snail, items

@snd("bursztyn.miekki", n=3, lufs=-21, dist=20)
def f(r, v):
    """Still resin: it comes off the ground with a sticky pop and a warm wooden note."""
    n = ("D4", "F4", "G4")[v]
    d = 0.16
    pop = fade(np.sin(phase(pts(d, [(0, 240), (0.03, 210), (0.08, 520), (d, 640)], "exp"))) * pts(d, [(0, 0), (0.02, 0.5), (0.05, 1), (d, 0)]))
    stick = air(0.08, lambda F, t: bump(F, 1500, 0.6), r, 256) * smooth_noise(0.08, 160, r) ** 2 * swell(0.08, 0.03, 0.04)
    return mix((pop, 0, 0.7), (norm(stick), 0, 0.18), (marimba(n, r, 1, 0.5, 0.35, 0.2), 0.045, 0.55))


@snd("bursztyn.twardy", n=3, lufs=-19, dist=20)
def f(r, v):
    """Set amber: a hard bead against a bead, two warm notes."""
    a, b = (("D5", "A5"), ("F5", "C6"), ("A4", "D5"))[v]
    return mix((stone(1700, 0.05, r, 0.018, 0.3, 0.3), 0, 0.3), (stone(2100, 0.05, r, 0.015, 0.3, 0.3), 0.055, 0.2),
               (tine(a, r, 1, 0.8), 0, 0.7), (glass(hz(a) * 2, 0.4, r, 0.25), 0, 0.10), (tine(b, r, 1, 0.9), 0.06, 0.8), (glass(hz(b) * 2, 0.5, r, 0.3), 0.06, 0.12))


@snd("slimak.radosc", n=2, lufs=-16, dist=64, space="port", wet=0.2)
def f(r, v):
    d = (1.5, 1.3)[v]
    p = ([(0, 180), (0.22, 262), (0.5, 220), (0.85, 330), (d, 294)], [(0, 220), (0.25, 196), (0.55, 294), (d, 349)])[v]
    hoot = voice(d, p, [(0, "u"), (0.3, "o"), (0.55, "u"), (0.9, "o"), (d, "u")], r, 1.6, 0.05, 0.0, swell(d, 0.06, 0.5), 0.008, 1.2, vib=0.02, vib_rate=6.5)
    horn_ = horn(("D3", "A3")[v], d * 0.7, r, 0.5, 0.2, 0.4, bright=0.4)
    return mix((hoot, 0, 1), (horn_, 0.05, 0.25), (bubbles(d, [(0, 10), (d * 0.6, 45), (d, 10)], r, 300, 1500, 0.3), 0, 0.4),
               *[(handbell(n, r, 1, 1.2, 1.2), 0.5 + 0.09 * i, 0.10) for i, n in enumerate(("D5", "F5", "A5", "D6"))])


@snd("item.buy", n=2, lufs=-19, dist=16, preload=True)
def f(r, v):
    """Amber beads poured into a wooden bowl, the lid of a chest."""
    beads = [(mix((stone(r.uniform(1400, 2300), 0.05, r, 0.016, 0.3, 0.25), 0, 0.5), (wood(r.uniform(620, 860), 0.08, r, 0.04, 0.5, 0.8), 0.0, 0.6)), t, g) for t, g in ((0, 0.8), (0.05, 0.6), (0.085, 0.7), (0.15, 0.45), (0.19, 0.35), (0.26, 0.2))]
    return mix(*beads, (tine("D5", r, 1, 0.8), 0.10, 0.4), (tine(("A5", "F5")[v], r, 1, 0.9), 0.20, 0.45))


@snd("item.active", n=2, lufs=-18, dist=28)
def f(r, v):
    """Brass latch, then the thing inside wakes up."""
    q = (1, 1.12)[v]
    return mix((iron(900 * q, 0.12, r, 0.06, 0.3, 0.4, dull=0.15), 0, 0.5), (wood(420 * q, 0.12, r, 0.05), 0.0, 0.5),
               (whoosh(0.45, [(0, 500), (0.3, 1800 * q), (0.45, 1300)], 0.45, r, pts(0.45, [(0, 0), (0.12, 1), (0.45, 0)])), 0.02, 0.4),
               (handbell("A4", r, 1, 0.9, 0.9), 0.03, 0.35), (glass(1174.7 * q, 0.7, r, 0.5), 0.06, 0.22))
