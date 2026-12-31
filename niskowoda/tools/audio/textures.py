"""Materials in motion: paper, tearing, scratching, shards, steam, pouring, digging."""
from dsp import *


def flutter(d, r, rate, env=None, tone=1500, low=0.4, papery=1.0):
    """Paper or thin cloth beating in the wind: one short slap per beat, never two alike. rate [(t, beats per second)]."""
    c = sweep_curve(rate, "lin")
    out = np.zeros(ns(d) + ns(0.1))
    t = r.uniform(0, 0.01)
    while t < d:
        l = min(0.05, 0.8 / float(c(t)))
        f = tone * r.uniform(0.7, 1.4)
        x = air(l, lambda F, tm: bump(F, f, 0.6) * papery + 0.3 * bump(F, f * 2.4, 0.5) * papery, r, 256) * dec(l, l * 1.1, 0.0015)
        b = strike(l, np.array([1, 1.7]) * r.uniform(105, 150), [l, l * 0.7], [1, 0.6], 5, r, 0.1)
        s = int(t * SR)
        g = r.uniform(0.45, 1)
        out[s:s + len(x)] += g * (norm(x) + low * norm(b))[:len(x)]
        t += r.uniform(0.75, 1.3) / float(c(t))
    out = out[:ns(d)]
    return norm(out * (swell(d, 0.02, d * 0.4) if env is None else fit(env, len(out))))


def crumple(d, r, f=1900, rate=260):
    """Paper crushed in the hand."""
    x = gravel(d, [(0, rate), (d * 0.4, rate * 0.8), (d, rate * 0.1)], r, f * 0.5, f * 2.4, 0.003)
    y = air(d, lambda F, t: bump(F, f * 0.7, 0.9), r, 256) * smooth_noise(d, 70, r) ** 3
    return norm(norm(x) + 0.7 * norm(y))


def tear(d, r, f0=900, f1=2600, rate=(70, 190), low=0.0):
    """Ripping: fibres let go faster and faster."""
    out = np.zeros(ns(d) + ns(0.05))
    t = 0.0
    while t < d:
        u = t / d
        f = f0 * (f1 / f0) ** u * r.uniform(0.75, 1.3)
        l = 0.012
        x = air(l, lambda F, tm: bump(F, f, 0.7), r, 128) * dec(l, 0.011, 0.0004)
        s = int(t * SR)
        out[s:s + len(x)] += norm(x) * r.uniform(0.3, 1) * (0.5 + 0.5 * np.sin(np.pi * min(1, u * 1.15 + 0.1)))
        t += r.uniform(0.6, 1.5) / (rate[0] + (rate[1] - rate[0]) * u)
    out = out[:ns(d)]
    if low:
        out = norm(out) + low * norm(air(d, lambda F, t: bump(F, 220, 0.9), r, 1024) * smooth_noise(d, 40, r) ** 1.5 * swell(d, d * 0.5, d * 0.3))
    return norm(fade(out, 0.001, 0.02))


def scratch(d, r, f=2100, env=None, grit=95, width=0.32, path=None):
    """Graphite on a rough board: a narrow hush, chopped by the grain of the wood."""
    c = sweep_curve(path or [(0, f), (d, f)])
    x = air(d, lambda F, t: bump(F, c(t), width) + 0.35 * bump(F, c(t) * 0.42, 0.4) + 0.12 * bump(F, c(t) * 2.2, 0.5), r, 512)
    chop = 0.35 + 0.65 * smooth_noise(d, grit, r) ** 1.4
    return norm(x * chop * (swell(d, 0.01, 0.05) if env is None else fit(env, ns(d))))


def shards(d, r, f=1500, dens=140, burst=0.6, spread=2.6, ring=0.22):
    """Breaking glass: one bright crack, then pieces that land later and later."""
    def g(i, t):
        q = f * spread ** r.uniform(-0.4, 1)
        return glass(q, 0.35, r, ring * r.uniform(0.4, 1.5) * (1500 / q) ** 0.5, 0.25, 0.1) * r.uniform(0.15, 1) ** 1.3 * (f / q) ** 0.8 * np.exp(-1.5 * t / d)
    x = grains(d, [(0, dens * 2.2), (0.05, dens), (d * 0.45, dens * 0.25), (d, 2)], g, r)
    b = air(0.09, lambda F, t: bump(F, f * 1.9, 0.8) * cut(F, 7500, 2), r, 256) * dec(0.09, 0.05, 0.0004)
    return norm(mix((norm(x), 0, 1), (norm(b), 0, burst), dur=d))


def steam(d, r, env=None, f=3600, crackle=0.25):
    """Water meets heat: soft hiss under pressure, with spitting."""
    x = air(d, lambda F, t: bump(F, f, 0.75) * cut(F, 7000, 2) + 0.25 * bump(F, 900, 0.8), r, 512) * (0.7 + 0.3 * smooth_noise(d, 24, r))
    e = pts(d, [(0, 0), (0.03, 1), (d * 0.3, 0.55), (d, 0)]) if env is None else fit(env, ns(d))
    y = gravel(d, [(0, 120), (d * 0.5, 60), (d, 10)], r, 1200, 5000, 0.002)
    return norm(norm(x) * e + crackle * norm(y) * e)


def embers(d, r, rate=26, f=900, env=None):
    """Crackle of a wood fire: sparse dry snaps of every size over a breathing low flame."""
    def g(i, t):
        q = f * r.uniform(0.5, 3.2)
        return stone(q, 0.05, r, 0.012, 0.3, 0.8) * r.uniform(0.1, 1) ** 2.2
    x = grains(d, [(0, rate), (d, rate)], g, r)
    fl = air(d, lambda F, t: bump(F, 95, 0.8) + 0.12 * bump(F, 420, 0.8), r, 4096) * (0.55 + 0.45 * smooth_noise(d, 8, r))
    y = norm(x) * 0.7 + norm(fl) * 0.6
    return norm(y * (np.ones(ns(d)) if env is None else fit(env, ns(d))))


def pour(d, r, f0=320, f1=900, env=None, wet=0.6):
    """Liquid filling a vessel: the note of the hollow climbs as it fills."""
    c = sweep_curve([(0, f0), (d, f1)])
    x = air(d, lambda F, t: bump(F, c(t), 0.16) + 0.4 * bump(F, c(t) * 2.9, 0.18) + 0.10 * bump(F, 2600, 0.8), r, 2048)
    b = bubbles(d, [(0, 60), (d, 60)], r, f0 * 0.9, f1 * 2.0, 0.2, 1.2)
    return norm((norm(x) * 0.7 + wet * norm(b)) * (0.8 + 0.2 * smooth_noise(d, 14, r)) * (swell(d, 0.06, d * 0.3) if env is None else fit(env, ns(d))))


def slosh(d, r, f=480, big=1.0):
    """A bucketful thrown: a hollow gulp and a rounded sheet of water."""
    sheet_ = air(d, lambda F, t: bump(F, f * 1.6 * (1 + 1.4 * np.sin(np.pi * np.clip(t / d, 0, 1))), 0.65) + 0.10 * bump(F, 3300, 0.7), r, 512) * pts(d, [(0, 0), (0.05, 1), (d * 0.45, 0.6), (d, 0)])
    b = bubbles(d, [(0, 90 * big), (d * 0.4, 50 * big), (d, 8)], r, f * 0.5, f * 3.2, 0.2, 1.3)
    return norm(norm(sheet_) * 0.6 + norm(b) * 0.7)


def squish(d, r, f=420):
    """Wet weed or mud under a sole."""
    x = air(d, lambda F, t: bump(F, f * (1 + 2.2 * np.clip(t / d, 0, 1)), 0.4) + 0.2 * bump(F, f * 5, 0.6), r, 256) * smooth_noise(d, 60, r) ** 1.5 * swell(d, d * 0.25, d * 0.6)
    return norm(norm(x) + 0.5 * norm(bubbles(d, 45, r, f, f * 3.5, 0.2)))


def dig(d, r, f=300, big=1.0):
    """Claws into packed sea bed: a crunch with roots and small stones."""
    x = tear(d, r, f, f * 3.2, (60, 130))
    y = gravel(d, [(0, 300 * big), (d * 0.5, 420 * big), (d, 60)], r, f * 1.3, f * 9, 0.005)
    z = air(d, lambda F, t: bump(F, f * 0.45, 0.7), r, 1024) * swell(d, d * 0.35, d * 0.5) * (0.6 + 0.4 * smooth_noise(d, 30, r))
    return norm(norm(x) * 0.6 + norm(y) * 0.7 + norm(z) * 0.7)


def spin(x, rate, r, depth=0.7, d=None):
    """Amplitude turning, for coins and wheels. rate [(t, turns per second)]."""
    n = len(x)
    c = sweep_curve(rate, "lin")(np.arange(n) / SR)
    return x * (1 - depth * (0.5 + 0.5 * np.sin(phase(c * np.ones(n)))) ** 1.5)


def ratchet(d, r, rate, f=1300, rise_=0.0, soft=0.0, t60=0.035):
    """Brass pawl over teeth. rate [(t, clicks per second)], rise_ = pitch climb in octaves."""
    c = sweep_curve(rate, "lin")
    out = np.zeros(ns(d) + ns(0.15))
    t = 0.0
    while t < d:
        q = f * 2 ** (rise_ * t / d) * r.uniform(0.985, 1.015)
        x = iron(q, 0.12, r, t60, 0.3 + soft, 0.3, 0.0, 0.18) + 0.5 * wood(q * 0.55, 0.12, r, 0.025, 0.5, 0.6)
        s = int(t * SR)
        out[s:s + len(x)] += x * r.uniform(0.7, 1)
        t += r.uniform(0.96, 1.04) / float(c(t))
    return norm(out)
