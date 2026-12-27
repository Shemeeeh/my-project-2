"""Interface and match announcements. All pitches from D minor pentatonic (D F G A C) so they sit in the music."""
from instruments import *
from registry import snd
from voices import *
from world import rumble, splash

UI = dict(dist=16, preload=True, low=70)


@snd("ui.ready", lufs=-21, **UI)
def f(r, v):
    return mix((marimba("D5", r, 1, 0.5, 0.3, 0.3), 0, 0.6), (tine("A5", r, 1, 0.8), 0.07, 0.6), (glass(hz("D6"), 0.7, r, 0.5), 0.07, 0.16), (tick(r, 1, 1300), 0, 0.12))


@snd("ui.buy", n=2, lufs=-19, **UI)
def f(r, v):
    beads = [(stone(r.uniform(1500, 2300), 0.05, r, 0.016, 0.3, 0.25), t, g) for t, g in ((0, 0.5), (0.045, 0.35), (0.08, 0.3), (0.13, 0.2))]
    return mix((wood(520, 0.15, r, 0.06, 0.8, 1), 0, 0.7), *beads, (handbell("D5", r, 1, 1.0, 1.0), 0.05, 0.4), (handbell(("A5", "F5")[v], r, 1, 1.1, 1.0), 0.12, 0.4))


@snd("ui.deny", n=2, lufs=-20, clear=-22, **UI)
def f(r, v):
    """Two knocks on a door that stays shut."""
    q = (1, 0.95)[v]
    return mix((slit(147 * q, r, 1, 0.3, 0.12), 0, 0.9), (slit(117 * q, r, 1, 0.4, 0.16), 0.11, 1), (thump(80, 0.2, r, 0.1, 0.4, 0.1, 7), 0.11, 0.4), (creak(0.1, [(0, 90), (0.1, 60)], wood_body(r, 500, 0.03), r, 0.3), 0.02, 0.08))


@snd("ui.kill", lufs=-15, space="port", wet=0.14, tail=0.3, **UI)
def f(r, v):
    """The foe goes down with one clean stroke of a ship's bell."""
    return mix((wood(330, 0.3, r, 0.12, 0.5, 1.2, 0.5), 0, 0.8), (thump(73, 0.5, r, 0.25, 1.2, 0.2), 0, 0.7), (tower("D4", r, 1, 1.6, 2.2, 0.8), 0.0, 0.5),
               (handbell("A4", r, 1, 1.5, 1.6), 0.09, 0.5), (handbell("D5", r, 1, 1.6, 1.8), 0.18, 0.55), (glass(hz("A5"), 0.9, r, 0.7), 0.18, 0.14))


@snd("ui.death", lufs=-16, space="krypta", wet=0.2, tail=0.5, clear=-24, **UI)
def f(r, v):
    """Going under: the toll sinks, the last air leaves."""
    d = 2.0
    toll = bell(146.8, d, r, 4, 1.0, 1.2, 0.1)
    c = sweep_curve([(0, 5000), (0.35, 900), (d, 160)])
    toll = tvf(toll, lambda F, t: cut(F, c(t), 2)) * (1 + 0.15 * np.sin(TAU * 2.2 * tt(d)))
    out = breath(0.8, [(0, 900), (0.8, 350)], r, 0.5, pts(0.8, [(0, 0), (0.1, 1), (0.8, 0)]))
    return mix((norm(toll), 0, 1), (thump(55, 0.7, r, 0.4, 0.8, 0.1, 9), 0, 0.6), (out, 0.15, 0.22), (bubbles(1.2, [(0, 5), (0.3, 45), (1.2, 4)], r, 160, 900, 0.3), 0.4, 0.45), (norm(lp(bow("D2", 1.0, r, 1, "bass", 2, 0.2, 0.6), 500)), 0.1, 0.25))


@snd("ui.hit", n=3, lufs=-24, pitches=(1.0, 1.05, 0.96), **UI)
def f(r, v):
    """Soft wooden tick, over before it is noticed."""
    q = (1, 1.07, 0.94)[v]
    return mix((wood(880 * q, 0.07, r, 0.028, 0.7, 0.9, 0.2), 0, 1), (thump(210 * q, 0.06, r, 0.035, 0.3, 0.0, 2), 0, 0.35))


@snd("ui.hit_weak", n=3, lufs=-22, pitches=(1.0, 1.04), **UI)
def f(r, v):
    q = (1, 1.06, 0.95)[v]
    return mix((wood(1150 * q, 0.07, r, 0.026, 0.45, 0.8, 0.2), 0, 1), (glass(1760 * q, 0.22, r, 0.13, 0.4, 0.03), 0.001, 0.42), (handbell("A5", r, 1, 0.25, 0.22), 0.001, 0.3))


@snd("ui.hit_kill", n=2, lufs=-18, **UI)
def f(r, v):
    q = (1, 0.96)[v]
    return mix((wood(560 * q, 0.16, r, 0.07, 0.6, 1.3, 0.3), 0, 1), (thump(120 * q, 0.2, r, 0.1, 0.9, 0.1, 3), 0, 0.7), (handbell("D5", r, 1, 0.8, 0.7), 0.012, 0.42), (handbell("A5", r, 1, 0.7, 0.5), 0.05, 0.28))


@snd("ui.ping", lufs=-18, space="port", wet=0.1, **UI)
def f(r, v):
    """A drop, then a cup touched twice."""
    return mix((bubble(700, r, 0.3), 0, 0.5), (glass(hz("A5"), 0.7, r, 0.5), 0.03, 0.5), (handbell("A4", r, 1, 0.8, 0.8), 0.03, 0.5), (glass(hz("D6"), 0.8, r, 0.6), 0.17, 0.45), (handbell("D5", r, 1, 0.9, 0.9), 0.17, 0.5))


@snd("ui.levelup", lufs=-16, space="port", wet=0.16, tail=0.4, **UI)
def f(r, v):
    ns_ = ("D4", "A4", "D5", "F#5", "A5")
    return mix(*[(lute(n, r, 1, 1.3), 0.075 * i, 0.5) for i, n in enumerate(ns_)], *[(handbell(n, r, 1, 1.8, 1.8), 0.075 * i + 0.30, 0.22) for i, n in enumerate(("D5", "F#5", "A5"))],
               (accordion("D4", 0.8, r, 1, att=0.2, rel=0.4), 0.2, 0.18), (accordion("A4", 0.8, r, 1, att=0.2, rel=0.4), 0.22, 0.14), (glass(hz("D6"), 1.0, r, 0.9), 0.42, 0.12), (whoosh(0.5, [(0, 400), (0.5, 1800)], 0.6, r), 0, 0.14))


@snd("ui.countdown", n=2, lufs=-19, **UI)
def f(r, v):
    n = ("D4", "A3")[v]
    return mix((wood((640, 520)[v], 0.2, r, 0.09, 0.7, 1.3), 0, 0.9), (tower(n, r, 1, 0.8, 1.0, 0.6), 0, 0.35), (iron(1500, 0.08, r, 0.04, 0.3, 0.3, dull=0.2), 0, 0.12))


@snd("ui.start", lufs=-13, space="port", wet=0.25, tail=0.7, **UI)
def f(r, v):
    return mix((barrel(r, 1), 0, 0.8), (tower("D3", r, 1, 3.0, 5, 0.9), 0, 0.6), (horn("D3", 1.3, r, 0.9, 0.12, 0.6), 0.02, 0.45), (horn("A3", 1.2, r, 0.9, 0.16, 0.6), 0.14, 0.38), (horn("D4", 1.1, r, 0.9, 0.16, 0.7), 0.28, 0.34),
               *[(handbell(n, r, 1, 1.8, 1.8), 0.28 + 0.07 * i, 0.16) for i, n in enumerate(("A4", "D5", "F#5", "A5"))], (rumble(1.4, r, 40, 160), 0, 0.2))


@snd("ui.click", n=2, lufs=-26, **UI)
def f(r, v):
    q = (1, 1.08)[v]
    return mix((wood(700 * q, 0.06, r, 0.024, 0.6, 0.9, 0.3), 0, 1), (iron(1900 * q, 0.05, r, 0.02, 0.3, 0.3, dull=0.3), 0.012, 0.12))


@snd("ui.hover", n=2, lufs=-33, **UI)
def f(r, v):
    q = (1, 1.1)[v]
    return mix((wood(1050 * q, 0.04, r, 0.014, 1.1, 0.6, 0.15), 0, 1), (air(0.03, lambda F, t: bump(F, 1700, 0.7), r, 256) * dec(0.03, 0.02), 0, 0.3))


# ---------------------------------------------------------------- announcements

EV = dict(dist=64, space="port", wet=0.22, tail=0.6)


@snd("event.good", lufs=-15, **EV)
def f(r, v):
    ch = [(accordion(n, 0.9, r, 1, att=0.09, rel=0.5), 0.30, g) for n, g in (("D3", 0.22), ("A3", 0.2), ("D4", 0.2), ("F#4", 0.17))]
    return mix((tower("D4", r, 1, 2.2, 3), 0, 0.5), (tower("A4", r, 1, 2.2, 2.6), 0.15, 0.45), (tower("D5", r, 1, 2.2, 2.4), 0.30, 0.45), *ch, (lute("D3", r, 1, 1.5), 0.0, 0.35), (barrel(r, 1), 0.30, 0.3))


@snd("event.bad", lufs=-15, **EV)
def f(r, v):
    ch = [(bow(n, 1.0, r, 1, b, 3, 0.12, 0.6), 0.34, g) for n, b, g in (("D2", "bass", 0.45), ("A2", "cello", 0.35), ("F3", "cello", 0.28), ("Bb3", "viola", 0.16))]
    return mix((tower("A3", r, 1, 2.4, 3, 0.7), 0, 0.45), (tower("F3", r, 1, 2.4, 3, 0.7), 0.17, 0.45), (tower("D3", r, 1, 2.6, 4, 0.7), 0.34, 0.6), *ch, (barrel(r, 1, 50), 0.34, 0.6))


@snd("event.boss", lufs=-13, **EV)
def f(r, v):
    """Something with a cathedral on its back gets up."""
    return mix((rumble(2.8, r, 32, 120, pts(2.8, [(0, 0), (0.8, 1), (2.8, 0)])), 0, 0.6), (horn("D2", 1.7, r, 1, 0.3, 0.7, 0.3, 1.0), 0.25, 0.7), (horn("Eb2", 1.4, r, 0.8, 0.5, 0.7, 0.2, 0.8), 0.45, 0.3),
               (tower("D3", r, 1, 3.2, 5, 0.9), 0.25, 0.5), (tower("Ab3", r, 1, 2.4, 3, 0.7), 1.0, 0.22), (thump(41, 1, r, 0.5, 1.5, 0.3), 0.25, 0.7), (thump(38, 1, r, 0.5, 1.5, 0.3), 1.0, 0.7),
               (creak(1.3, [(0, 20), (0.8, 60), (1.3, 30)], wood_body(r, 220, 0.12), r, 0.3, env=swell(1.3, 0.4, 0.6)), 0.4, 0.2))


@snd("event.snail", lufs=-16, **EV)
def f(r, v):
    """Slow, round and pleased with itself."""
    tune = [("D3", 0, 0.8), ("A3", 0.17, 0.6), ("F3", 0.34, 0.7), ("G3", 0.51, 0.6), ("D4", 0.72, 0.8)]
    hoot = voice(0.9, [(0, 220), (0.25, 294), (0.9, 262)], [(0, "u"), (0.3, "o"), (0.9, "u")], r, 1.6, 0.12, 0, swell(0.9, 0.08, 0.5), 0.008, 1.4, vib=0.02)
    return mix(*[(bass_pizz(n, r, g), t, 0.7) for n, t, g in tune], *[(marimba(midi(n) + 12, r, g), t, 0.45) for n, t, g in tune], (hoot, 0.72, 0.6), (bubbles(1.2, [(0, 8), (0.7, 35), (1.2, 5)], r, 300, 1400, 0.3), 0.3, 0.35), (handbell("D5", r, 1, 1.4, 1.4), 0.72, 0.2), (handbell("A5", r, 1, 1.4, 1.2), 0.80, 0.14))


@snd("event.sea", lufs=-12, dist=128, space="far", wet=0.4, tail=1.2, low=32)
def f(r, v):
    """The sea is coming back."""
    d = 5.0
    e = pts(d, [(0, 0), (1.8, 0.7), (2.6, 1), (d, 0)])
    surf = air(d, lambda F, t: cut(F, 180 + 1700 * np.clip(t / 2.6, 0, 1) ** 2 - 900 * np.clip((t - 2.6) / 2, 0, 1), 1) * rise(F, 40, 2), r, 2048) * e
    hiss = air(d, lambda F, t: bump(F, 2600, 0.9), r, 1024) * pts(d, [(0, 0), (2.2, 0.3), (2.7, 1), (d, 0)]) * (0.6 + 0.4 * smooth_noise(d, 12, r))
    return mix((norm(surf), 0, 1), (norm(hiss), 0, 0.22), (rumble(d, r, 30, 100, e), 0, 0.5), (splash(1.8, r, 2), 2.5, 0.2), (horn("D2", 1.6, r, 1, 0.4, 0.8, 0.15), 0.6, 0.55), (horn("A2", 1.4, r, 0.8, 0.4, 0.9), 0.9, 0.3),
               *[(tower(n, r, 1, 3.0, 5, 0.6), t, g) for n, t, g in (("D3", 0.6, 0.4), ("F3", 1.5, 0.28), ("D3", 2.4, 0.42), ("A3", 3.1, 0.2))], dur=5.6)
