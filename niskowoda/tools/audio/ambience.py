"""Three one-minute places. Stereo, seamless."""
from registry import track
from song import Song, wrap
from textures import *
from voices import *
import instruments as I


def bed(d, shape, seed, over=5.0, nfft=2048):
    """Two independent channels of painted noise, joined end to start. shape(F, t, channel)."""
    return np.stack([wrap(air(d + over, lambda F, t, c=c: shape(F, t, c), rng("bed", seed, c), nfft), over)[0] for c in (0, 1)])


def slow(d, rate, seed, lo, hi, over=5.0):
    """Slow curve as a function of time that fits a bed (it is wrapped with the noise)."""
    c = smooth_noise(d + over, rate, rng("slow", seed), lo, hi)[::256]
    x = np.arange(len(c)) * 256 / SR
    return lambda t: np.interp(t, x, c)


D = 60.0


def tape(name):
    return Song(name, 60, 4, 15)


def gull(r, d=0.55, f=900, laugh=1):
    """Not quite a gull: a glissando with a crack in it, heard across water."""
    out = []
    t = 0
    for i in range(laugh):
        k = d * (0.62 if laugh > 1 else 1) * r.uniform(0.9, 1.1)
        g = f * r.uniform(0.94, 1.06) * (1 - 0.03 * i)
        x = voice(k, [(0, g * 0.72), (k * 0.22, g * 1.12), (k * 0.6, g), (k, g * 0.62)], [(0, "i"), (k * 0.3, "a"), (k, "o")], r, 0.55, 0.12, 0.25, swell(k, 0.03, k * 0.5), 0.02, 0.8, vib=0.01, vib_rate=17)
        out.append((x, t, 1 - 0.1 * i))
        t += k * r.uniform(0.95, 1.2)
    return norm(lp(mix(*out), 3800, 1))


@track("ambient.port", lufs=-31, q=1.0)
def f(r, v):
    s = tape("port")
    g = [slow(D, 0.16, ("gust", c), 0.25, 1.0) for c in (0, 1)]
    h = [slow(D, 0.30, ("tone", c), 260, 620) for c in (0, 1)]
    # the wind itself, and the same wind in rigging
    w = bed(D, lambda F, t, c: g[c](t) * (bump(F, h[c](t), 0.75) + 0.20 * bump(F, h[c](t) * 3.1, 0.45)) + 0.10 * cut(F, 200, 1), "wind")
    whis = bed(D, lambda F, t, c: np.clip(g[c](t) - 0.6, 0, 1) ** 1.5 * (bump(F, 880 * (0.9 + 0.2 * g[c](t)), 0.05) + 0.6 * bump(F, 1320 * (0.9 + 0.2 * g[c](t)), 0.05)), "rigging", nfft=4096)
    # the standing wall of water: a hush far behind everything, like breath held
    wall = bed(D, lambda F, t, c: cut(F, 240, 1) * rise(F, 45, 2) * (0.8 + 0.2 * np.sin(TAU * t / 10.0 + c)), "wall", nfft=4096)
    s.put(w / np.std(w) * 0.05, 0, 1, bus="far")
    s.put(whis / np.std(whis) * 0.007, 0, 1, bus="far")
    s.put(wall / np.std(wall) * 0.035, 0, 1, bus="far")
    for t, n, g_, p in ((3.0, "D3", 0.09, -0.5), (7.6, "A3", 0.05, 0.6), (11.0, "D3", 0.07, -0.5), (24.5, "F3", 0.06, 0.3), (28.4, "C4", 0.035, 0.7), (41.0, "D3", 0.08, -0.5), (44.4, "A3", 0.05, 0.6), (47.2, "G3", 0.05, 0.2)):
        s.put(lp(I.tower(n, rng("tower", t), 1, 7.0, 9, 0.6), 1500, 1), t, g_, p, "bells")
    for t, f_, n, p, g_ in ((5.2, 880, 1, 0.7, 0.05), (16.0, 960, 3, -0.6, 0.045), (19.4, 830, 1, -0.3, 0.028), (33.5, 900, 1, 0.4, 0.045), (35.0, 1010, 4, 0.75, 0.04), (52.0, 860, 2, -0.7, 0.05)):
        s.put(gull(rng("gull", t), 0.6, f_, n), t, g_, p, "sky")
    for t, p in ((9.5, -0.35), (21.8, 0.4), (38.6, -0.2), (50.3, 0.5), (56.7, -0.4)):
        q = rng("rope", t)
        s.put(creak(0.9, [(0, 30), (0.45, 62), (0.9, 26)], wood_body(q, 320, 0.08), q, 0.2, env=swell(0.9, 0.3, 0.4)), t, 0.03, p, "near")
        s.put(creak(0.7, [(0, 160), (0.7, 220)], wood_body(q, 800, 0.03), q, 0.5, env=swell(0.7, 0.3, 0.3)), t + 0.1, 0.010, p, "near")
    for i in range(26):  # halyards tick against masts when the gust is up
        t = r.uniform(0, D)
        if g[0](np.array([t]))[0] > 0.55:
            s.put(I.tick(rng("mast", i), 1, r.uniform(900, 1500)), t, r.uniform(0.006, 0.014), r.uniform(-0.8, 0.8), "near")
    return s.mixdown({"near": (1, 0.35, "port"), "far": (1, 0, "port"), "bells": (0.35, 0.9, "far"), "sky": (0.35, 0.8, "far")}, low=35, drive=0.1)


@track("ambient.krypta", lufs=-32, q=0.5)
def f(r, v):
    s = tape("krypta")
    b = [slow(D, 0.12, ("breath", c), 0.35, 1.0) for c in (0, 1)]
    dr = bed(D, lambda F, t, c: b[c](t) * (bump(F, 73.4, 0.06) + 0.55 * bump(F, 110, 0.05) + 0.22 * bump(F, 174.6, 0.04) + 0.10 * bump(F, 311, 0.05)) + 0.05 * bump(F, 95, 0.7) + 0.012 * bump(F, 600, 0.8), "drone", nfft=8192)
    air_ = bed(D, lambda F, t, c: b[1 - c](t) * bump(F, 420, 0.6), "vault")
    s.put(dr / np.std(dr) * 0.06, 0, 1, bus="far")
    s.put(air_ / np.std(air_) * 0.012, 0, 1, bus="far")
    t = 0.7
    i = 0
    while t < D - 0.2:  # drops: three places in the vault, each with its own pool
        k = int(r.integers(0, 3))
        q = rng("drop", i)
        f_ = (720, 1040, 560)[k] * q.uniform(0.94, 1.06)
        x = mix((bubble(f_, q, 0.5), 0.012, 1), (stone(2100, 0.03, q, 0.01, 0.3, 0.3), 0, 0.25), (bubble(f_ * 1.9, q, 0.6), 0.03, 0.3), (bubble(f_ * 0.7, q, 0.4), 0.05, 0.25))
        s.put(x, t, 0.09 * q.uniform(0.3, 1), (-0.65, 0.1, 0.7)[k], "drip")
        t += r.exponential(1.5) + 0.35
        i += 1
    for t, n, g_, p in ((12.0, "D3", 0.035, 0.3), (31.0, "Eb3", 0.022, -0.6), (49.0, "D3", 0.03, 0.5)):  # what is left of bells, felt more than heard
        s.put(lp(I.tower(n, rng("under", t), 1, 7.0, 9, 0.4), 420, 2), t, g_, p, "deep")
    for t, p in ((20.5, -0.5), (43.0, 0.6)):
        q = rng("groan", t)
        s.put(lp(creak(2.2, [(0, 16), (1.2, 34), (2.2, 14)], metal_body(q, 190, 0.5), q, 0.15, env=swell(2.2, 0.9, 1.0)), 900, 1), t, 0.03, p, "deep")
    for t, p in ((8.0, 0.7), (26.4, -0.7), (37.2, 0.2), (55.0, -0.3)):
        q = rng("grit", t)
        s.put(gravel(0.5, [(0, 60), (0.5, 8)], q, 700, 3000, 0.004), t, 0.02, p, "drip")
    return s.mixdown({"far": (1, 0, "krypta"), "drip": (0.5, 0.8, "krypta"), "deep": (0.3, 0.9, "krypta")}, low=34, drive=0.1)


@track("ambient.kanal", lufs=-30, q=1.0)
def f(r, v):
    s = tape("kanal")
    lap = [slow(D, 0.42, ("lap", c), 0.1, 1.0) for c in (0, 1)]
    wa = bed(D, lambda F, t, c: lap[c](t) ** 1.5 * (bump(F, 460 + 300 * lap[c](t), 0.7) + 0.10 * bump(F, 2400, 0.7)) + 0.22 * bump(F, 210, 0.7), "water")
    s.put(wa / np.std(wa) * 0.045, 0, 1, bus="far")
    for c in (0, 1):  # small bubbles and slaps under the quay follow the lapping
        q = rng("bub", c)
        curve = [(t, 1.5 + 16 * float(lap[c](np.array([t]))[0]) ** 2) for t in np.arange(0, D + 0.1, 0.5)]
        x = bubbles(D, curve, q, 260, 1500, 0.3, 1.3)
        s.put(x, 0, 0.05, -0.6 if c == 0 else 0.6, "near")
    for i, t in enumerate(np.arange(1.2, D, 3.7)):  # a slap against the hull now and then
        q = rng("slap", i)
        x = mix((bubble(q.uniform(130, 210), q, 0.4), 0, 1), (bubble(q.uniform(240, 340), q, 0.6), 0.03, 0.6), (norm(air(0.25, lambda F, tm: bump(F, 700, 0.8), q, 512) * swell(0.25, 0.04, 0.18)), 0, 0.25))
        s.put(x, t + q.uniform(-0.8, 0.8), 0.06 * q.uniform(0.4, 1), q.uniform(-0.8, 0.8), "near")
    hull = ((4.0, 1.6, 24, 48, 210, -0.5), (13.5, 1.1, 40, 70, 300, 0.6), (22.0, 2.0, 18, 40, 180, 0.2), (34.0, 1.3, 36, 58, 260, -0.7), (42.5, 1.7, 22, 52, 200, 0.5), (53.0, 1.2, 44, 76, 320, -0.2))
    for t, d, a, b, f_, p in hull:
        q = rng("hull", t)
        s.put(creak(d, [(0, a), (d * 0.5, b), (d, a * 0.9)], wood_body(q, f_, 0.11), q, 0.16, env=swell(d, d * 0.4, d * 0.4)), t, 0.045, p, "wood")
        s.put(wood(f_ * 0.6, 0.4, q, 0.16, 2.2, 1.4), t + d + q.uniform(0.0, 0.3), 0.05, p, "wood")
    for t, p in ((10.0, 0.75), (29.5, -0.6), (47.8, 0.7)):
        q = rng("links", t)
        s.put(lp(I.chain(0.8, [(0, 6), (0.3, 16), (0.8, 3)], q, 900), 2600, 1), t, 0.018, p, "wood")
    for t, n, p in ((17.5, "A3", -0.4), (57.0, "D3", 0.4)):
        s.put(lp(I.tower(n, rng("kt", t), 1, 6, 8, 0.5), 1000, 1), t, 0.03, p, "wood")
    return s.mixdown({"near": (1, 0.35, "port"), "far": (1, 0.1, "port"), "wood": (0.55, 0.7, "krypta")}, low=40, drive=0.1)
