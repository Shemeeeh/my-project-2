"""Instruments of the harbour band. Every function returns one mono note; d is the held length, the tail is added."""
import numpy as np

from dsp import *
from voices import VOW


def _body(f, peaks):
    """Response of a wooden box: list of (Hz, octaves, gain)."""
    f = np.asarray(f, float)
    return 0.25 + sum(g * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / c) / w) ** 2) for c, w, g in peaks)


CELLO = ((230, 0.45, 1.0), (420, 0.35, 0.7), (900, 0.5, 0.45), (2200, 0.5, 0.22))
BASS = ((110, 0.5, 1.0), (240, 0.4, 0.7), (600, 0.5, 0.35), (1400, 0.5, 0.12))
VIOLA = ((300, 0.4, 0.8), (520, 0.35, 0.9), (1150, 0.45, 0.6), (2600, 0.45, 0.28))
BOXES = {"cello": CELLO, "bass": BASS, "viola": VIOLA}


def accordion(note, d, r, vel=0.7, reeds=2, spread=7.0, att=0.055, rel=0.11, swell_=0.0, dark=0.0):
    """Free reeds: two or three detuned tongues, bellows breath, key felt. spread in cents."""
    f = hz(note)
    D = d + rel
    n = ns(D)
    t = tt(D)
    e = np.clip(t / att, 0, 1) ** 1.3 * np.where(t > d, np.clip(1 - (t - d) / rel, 0, 1) ** 1.5, 1)
    press = 1 + swell_ * np.sin(np.pi * np.clip(t / d, 0, 1)) + 0.035 * smooth_noise(D, 4, r, -1, 1)
    e = e * press
    det = {1: [0], 2: [-0.35, 0.65], 3: [-1, 0, 1]}[reeds]
    K = int(min(26, 7500 / f))
    k = np.arange(1, K + 1)
    out = np.zeros(n)
    for i, c in enumerate(det):
        irregular = 1 + 0.35 * np.sin(k * (1.7 + i) + r.uniform(0, 6))
        a = k ** -0.75 * irregular * (0.45 + _body(k * f, ((520, 0.5, 0.55), (1250, 0.55, 0.45), (2500, 0.4, 0.18)))) / np.sqrt(1 + (k * f / (2600 - 1100 * dark)) ** 4)
        a[0] *= 1.25
        lo = table(a / np.sqrt(1 + (k * f / (700 + 500 * vel)) ** 3), r=r)
        hi = table(a, r=r)
        ph = phase(f * 2 ** (c * spread / 1200) * (1 - 0.006 * np.exp(-t / 0.03)) * np.ones(n)) + r.uniform(0, TAU)
        b = np.clip(e * (0.35 + 0.65 * vel), 0, 1) ** 1.5
        out += wave(ph, lo) * (1 - b) + wave(ph, hi) * b
    out = out / np.sqrt(len(det)) * e
    out = norm(out)
    wind = air(D, lambda F, tm: bump(F, 1500, 0.9) * cut(F, 4000, 1), r, 512) * e
    out += 0.012 * norm(wind)
    key = strike(0.05, [310, 720], [0.03, 0.02], [1, 0.4], 2.5, r, 0.3)
    return mix((out, 0, vel), (key, 0, 0.025 * vel))


def bow(note, d, r, vel=0.7, box="cello", players=3, att=0.16, rel=0.35, vib=13, sul=0.0):
    """Small string section. att small and d short gives spiccato. sul > 0 = darker, over the fingerboard."""
    f = hz(note)
    D = d + rel
    n = ns(D)
    t = tt(D)
    e = np.clip(t / att, 0, 1)
    e = np.sin(e * np.pi / 2) ** 1.4 * np.where(t > d, np.exp(-5.5 * np.maximum(t - d, 0) / rel), 1)
    k = np.arange(1, int(min(48, 8500 / f)) + 1)
    out = np.zeros(n)
    for p in range(players):
        a = 1 / k * _body(k * f * r.uniform(0.96, 1.04), BOXES[box]) * (1 + 0.25 * r.standard_normal(len(k))) / np.sqrt(1 + (k * f / (3200 - 1900 * sul)) ** 4)
        hi = table(a)
        lo = table(a / np.sqrt(1 + (k * f / 650) ** 2.4))
        rate = r.uniform(4.9, 6.0)
        cents = vib * np.clip((t - 0.15) / 0.5, 0, 1) * np.sin(TAU * rate * t + r.uniform(0, 6)) + r.uniform(-5, 5) + 4 * smooth_noise(D, 2.5, r, -1, 1)
        ph = phase(f * 2 ** (cents / 1200)) + r.uniform(0, TAU)
        b = np.clip(e * vel, 0, 1)
        late = int(r.uniform(0, 0.012) * SR)
        y = (wave(ph, lo) * (1 - b) + wave(ph, hi) * b) * (1 + 0.10 * smooth_noise(D, 7, r, -1, 1))
        out[late:] += y[:n - late]
    out = norm(out * e)
    hiss = air(D, lambda F, tm: bump(F, 2200, 0.7) * cut(F, 6000, 1), r, 512) * e * (1 + 2.0 * np.exp(-t / 0.05))
    return vel * (out + 0.018 * norm(hiss)) * fade(np.ones(n), 0.001, 0.03)


def bass_pizz(note, r, vel=0.7, d=1.1):
    f = hz(note)
    x = pluck(f, d, r, t60=1.0, bright=0.22, pos=0.27, soft=0.6)
    x = norm(lp(x, 1500, 1) + 0.5 * bp(x, 80, 260, 1))
    return vel * mix((x, 0, 1), (thump(f, 0.2, r, 0.12, 0.3, 0.1), 0, 0.22), dur=d)


def lute(note, r, vel=0.7, d=1.8, bright=0.55, t60=1.9):
    """Mandola-like plucked double string in a small box."""
    f = hz(note)
    a = pluck(f, d, r, t60 * (220 / f) ** 0.35, bright * (0.6 + 0.4 * vel), 0.16 + 0.05 * r.random())
    b = pluck(f * 1.0022, d, r, t60 * (220 / f) ** 0.35, bright * 0.8, 0.22)
    x = mix((a, 0, 0.7), (b, 0.004, 0.45), dur=d)
    y = x + 0.5 * bp(x, 150, 330, 1) + 0.25 * bp(x, 480, 900, 1)
    return vel * norm(lp(y, 5200, 1))


def harp(note, r, vel=0.7, d=2.6):
    f = hz(note)
    x = pluck(f, d, r, 2.6 * (220 / f) ** 0.4, 0.32 + 0.2 * vel, 0.32, 0.4)
    return vel * norm(lp(x, 3800, 1))


def handbell(note, r, vel=0.6, d=2.8, t60=3.2, bright=0.7):
    """Tuned hand bell: strong fundamental and twelfth, soft clapper."""
    f = hz(note)
    m = np.array([1, 2.0, 3.0, 4.2, 5.4, 6.8])
    a = np.array([1, 0.14, 0.42, 0.10, 0.10, 0.04]) * (0.5 + 0.7 * bright) ** np.arange(6)
    T = t60 * np.array([1, 0.7, 0.45, 0.25, 0.14, 0.09]) * (520 / f) ** 0.35
    return vel * norm(strike(d, f * m, T, a, 0.9, r, 0.05, split=0.0011))


def tower(note, r, vel=0.6, d=5.0, t60=9.0, bright=0.7):
    return vel * norm(bell(hz(note), d, r, t60, bright, 1.6, 0.06))


def marimba(note, r, vel=0.7, d=0.9, t60=0.55, hard=0.3):
    """Rosewood bar over a tube."""
    f = hz(note)
    x = strike(d, f * np.array([1, 3.93, 9.3]), t60 * np.array([1, 0.3, 0.12]) * (330 / f) ** 0.4, [1, 0.28 * (0.4 + hard), 0.1 * hard], 2.6 - 1.8 * hard, r, 0.12)
    return vel * norm(x)


def tine(note, r, vel=0.7, d=1.3):
    """Thumb piano: steel tongue on a wooden box with a trace of rattle."""
    f = hz(note)
    x = strike(d, f * np.array([1, 2.0, 5.42, 9.1]), np.array([0.9, 0.5, 0.16, 0.06]) * (440 / f) ** 0.3, [1, 0.12, 0.22, 0.08], 1.0, r, 0.1)
    b = strike(0.12, [260, 410], [0.08, 0.05], [1, 0.6], 2, r, 0.2)
    return vel * norm(mix((norm(x), 0, 1), (norm(b), 0, 0.16), dur=d))


def rub(note, d, r, vel=0.6, att=0.35, rel=0.7, trem=0.12):
    """Glass harmonica: a wet finger on a rim, so a tone, its breath and a slow beat."""
    f = hz(note)
    D = d + rel
    n = ns(D)
    t = tt(D)
    e = np.sin(np.clip(t / att, 0, 1) * np.pi / 2) ** 2 * np.where(t > d, np.exp(-5 * np.maximum(t - d, 0) / rel), 1)
    e *= 1 + trem * np.sin(TAU * r.uniform(4.2, 5.4) * t + r.uniform(0, 6)) * np.clip(t / 0.5, 0, 1) + 0.08 * smooth_noise(D, 5, r, -1, 1)
    fw = f * 2 ** ((3 * smooth_noise(D, 1.5, r, -1, 1) - 9 * np.exp(-t / 0.09)) / 1200)
    y = np.zeros(n)
    tab = table([1, 0.10, 0.045, 0.018, 0.01])
    for det, g in ((-0.0009, 0.6), (0.0011, 0.5)):
        y += g * wave(phase(fw * (1 + det)) + r.uniform(0, 6), tab)
    y += 0.05 * np.sin(phase(fw * 2.32) + 1) * e
    rubn = air(D, lambda F, tm: bump(F, f, 0.10) + 0.10 * bump(F, f * 2.3, 0.3) + 0.05 * bump(F, 3500, 0.5), r, 2048)
    return vel * norm((norm(y) + 0.10 * norm(rubn)) * e) * fade(np.ones(n), 0.002, 0.05)


def horn(note, d, r, vel=0.8, att=0.12, rel=0.35, rough=0.0, bright=1.0, scoop=0.06, vib=0.0):
    """Conch and wooden ship horn: the louder, the brighter."""
    f = hz(note)
    D = d + rel
    t = tt(D)
    e = np.sin(np.clip(t / att, 0, 1) * np.pi / 2) ** 1.6 * np.where(t > d, np.exp(-5 * np.maximum(t - d, 0) / rel), 1)
    e *= 1 + 0.06 * smooth_noise(D, 6, r, -1, 1)
    f0 = f * (1 - scoop * np.exp(-t / (att * 0.7)) - 0.02 * np.clip((t - d) / rel, 0, 1)) * (1 + 0.003 * smooth_noise(D, 9, r, -1, 1) + vib * np.sin(TAU * 5.1 * t))
    fc = f * (1.6 + 7.5 * bright * vel * e)
    y = harm(f0, lambda k, fk: k ** -0.35 * np.exp(-(fk / fc) ** 1.25) * _body(fk, ((430, 0.6, 1.0), (1100, 0.5, 0.4))), 36, 6000)
    if rough:
        y *= 1 + rough * np.sin(phase(f0) / 2)
    wind = air(D, lambda F, tm: bump(F, f * 3, 0.8) + 0.4 * bump(F, 1800, 0.7), r, 512) * e
    return vel * norm(norm(y * e) + 0.05 * norm(wind)) * fade(np.ones(len(t)), 0.002, 0.04)


def choir(note, d, r, vel=0.6, vowel="m", people=4, att=0.4, rel=0.6, size=1.0):
    """People humming on the quay."""
    f = hz(note)
    D = d + rel
    n = ns(D)
    t = tt(D)
    e = np.sin(np.clip(t / att, 0, 1) * np.pi / 2) ** 2 * np.where(t > d, np.exp(-5 * np.maximum(t - d, 0) / rel), 1)
    k = np.arange(1, int(min(40, 6500 / f)) + 1)
    fc, bw, g = VOW[vowel]
    out = np.zeros(n)
    for p in range(people):
        s = size * r.uniform(0.94, 1.07)
        h = sum(db(g[i]) * (0.35 * bw[i] + 20) ** 0 / np.sqrt(1 + ((k * f - fc[i] / s) / (bw[i] * 0.8)) ** 2) for i in range(4))
        tab = table(k ** -0.9 * (h + 0.01), r=r)
        cents = 14 * np.sin(TAU * r.uniform(4.6, 5.6) * t + r.uniform(0, 6)) * np.clip(t / 0.8, 0, 1) + r.uniform(-9, 9) + 9 * smooth_noise(D, 3, r, -1, 1) - 60 * np.exp(-t / 0.05)
        out += wave(phase(f * 2 ** (cents / 1200)) + r.uniform(0, 6), tab) * (1 + 0.15 * smooth_noise(D, 5, r, -1, 1))
    br = air(D, lambda F, tm: sum(db(g[i] * 0.6) * bump(F, fc[i], 0.2) for i in range(3)), r, 1024) * e
    return vel * norm(norm(out * e) + 0.03 * norm(br)) * fade(np.ones(n), 0.002, 0.05)


# ---------------------------------------------------------------- hits

def barrel(r, vel=0.8, f=62, d=0.9):
    """Big empty cask struck with a fist."""
    x = thump(f, d, r, 0.45, 0.6, 0.25, 7)
    b = strike(d, np.array([2.3, 3.1, 4.4, 6.2]) * f, [0.16, 0.12, 0.09, 0.05], [0.4, 0.35, 0.25, 0.15], 2.5, r, 0.3)
    return vel * norm(mix((x, 0, 1), (norm(b), 0, 0.35), dur=d))


def frame(r, vel=0.7, f=118, d=0.5, slap=0.4):
    """Goat-skin frame drum."""
    k = np.array([1, 1.59, 2.14, 2.30, 2.65, 2.92, 3.5])
    x = strike(d, f * k, 0.22 / k ** 0.8, 1 / k ** 0.6, 2.0, r, 0.3, bend=0.25)
    s = air(0.06, lambda F, t: bump(F, 1800, 0.9), r, 256) * dec(0.06, 0.04, 0.0005)
    return vel * norm(mix((norm(x), 0, 1), (norm(s), 0, slap * 0.5), dur=d))


def tick(r, vel=0.5, f=1500, d=0.12):
    return vel * wood(f * r.uniform(0.98, 1.02), d, r, 0.035, 0.5, 0.4, 0.2)


def shaker(r, vel=0.3, d=0.09, f=5200, sharp=0.35):
    """Sand in a paper tube."""
    x = air(d, lambda F, t: bump(F, f, 0.45), r, 256) * pts(d, [(0, 0), (d * sharp, 1), (d, 0)])
    return vel * norm(x * (0.4 + 0.6 * np.abs(smooth_noise(d, 400, r, -1, 1))))


def slit(note, r, vel=0.8, d=0.9, t60=0.45, ms=2.6):
    """Slit drum: a thick wooden tongue over a hollow log; speaks low, round and a bit nasal."""
    f = hz(note) if isinstance(note, str) else note
    x = strike(d, f * np.array([1, 2.71, 4.3, 6.1]), t60 * np.array([1, 0.35, 0.2, 0.1]), [1, 0.22, 0.12, 0.05], ms, r, 0.25, bend=0.04)
    cav = strike(d, f * np.array([1.48, 2.02]), [t60 * 0.5, t60 * 0.35], [0.4, 0.3], ms * 1.6, r, 0.1)
    k = wood(f * 6.5, 0.08, r, 0.03, 0.8, 0.2, 0.4)
    return vel * norm(mix((norm(x), 0, 1), (norm(cav), 0, 0.35), (k, 0, 0.10), dur=d))


def chain(d, rate, r, f=1900, level=1.0):
    """Iron links falling over each other."""
    def g(i, t):
        q = f * r.uniform(0.6, 1.6)
        return iron(q, 0.12, r, 0.09, 0.3, 0.25, 0.0, 0.25) * r.uniform(0.25, 1) ** 1.5
    return norm(grains(d, rate, g, r)) * level
