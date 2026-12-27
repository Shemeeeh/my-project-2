"""Wordless voices by formant synthesis, and the jaw harp, which is a voice without a throat."""
import numpy as np

from dsp import *

# formant frequencies, bandwidths, levels (dB) of an average adult
VOW = {
    "a": ((750, 1220, 2550, 3500), (90, 110, 160, 220), (0, -4, -14, -22)),
    "o": ((480, 860, 2450, 3300), (70, 90, 150, 220), (0, -7, -24, -30)),
    "u": ((320, 720, 2300, 3200), (60, 80, 150, 220), (0, -12, -32, -38)),
    "e": ((520, 1780, 2500, 3500), (70, 110, 160, 220), (0, -9, -14, -22)),
    "i": ((300, 2150, 2900, 3600), (60, 100, 170, 220), (0, -15, -18, -24)),
    "y": ((380, 1650, 2400, 3400), (70, 110, 160, 220), (0, -13, -20, -26)),
    "m": ((250, 1050, 2150, 3200), (60, 180, 260, 300), (0, -24, -34, -42)),
    "n": ((260, 1450, 2300, 3300), (60, 200, 260, 300), (0, -24, -32, -40)),
}


def formants(d, path, size):
    """path [(t, vowel)] -> list of 4 (freq curve, bandwidth curve, gain curve)."""
    out = []
    for i in range(4):
        out.append(tuple(pts(d, [(t, (VOW[v][j][i] / size if j == 0 else VOW[v][j][i] if j == 1 else db(VOW[v][j][i]))) for t, v in path]) for j in range(3)))
    return out


def reson(f, fm):
    """Complex response of parallel resonances at frequencies f (array along time)."""
    h = np.zeros(len(f), complex)
    for i, (fc, bw, g) in enumerate(fm):
        h += (1 if i % 2 == 0 else -1) * g * (bw * fc) / (fc ** 2 - f ** 2 + 1j * f * bw)
    return h


def voice(d, pitch, vowels, r, size=1.0, breath=0.12, rough=0.0, env=None, jitter=0.012, tilt_=1.1, vib=0.0, vib_rate=5.5, top=9000, breath_hi=1.0):
    """pitch [(t, Hz)], vowels [(t, name)], size > 1 = bigger body. Returns a mono murmur."""
    n = ns(d)
    if len(vowels) == 1:
        vowels = [(0, vowels[0][1]), (d, vowels[0][1])]
    f0 = pts(d, pitch, "cos")
    f0 = f0 * (1 + jitter * smooth_noise(d, 28, r, -1, 1) + jitter * 0.8 * smooth_noise(d, 9, r, -1, 1))
    if vib:
        f0 = f0 * (1 + vib * np.sin(phase(np.full(n, vib_rate) * (1 + 0.1 * smooth_noise(d, 3, r, -1, 1)))) * np.clip(tt(d) / 0.18, 0, 1))
    e = swell(d, 0.03, d * 0.4) if env is None else fit(env, n)
    fm = formants(d, vowels, size)
    shim = 1 + 0.10 * smooth_noise(d, 40, r, -1, 1)
    eff = 0.55 + 0.45 * e / max(e.max(), 1e-9)  # louder voice is brighter
    src = lambda k, f: reson(f, fm) * k ** (-tilt_) * eff ** (0.25 * min(k, 12))
    y = harm(f0, src, 70, top)
    if rough:
        sub = np.sin(phase(f0) / 2 + 0.7) * 0.6 + 0.4 * smooth_noise(d, 70, r, -1, 1)
        y = y * (1 + rough * sub)
    pul = 0.55 + 0.45 * np.cos(phase(f0) + 1.0)
    asp = white(d, r) * pul
    fi = [(lambda t, c=c: np.interp(t, tt(d)[::64], c[::64])) for c, _, _ in fm]
    asp = tvf(asp, lambda F, t: sum(bump(F, q(t), 0.17) * g for q, g in zip(fi, (0.5, 0.9, 0.8, 0.6))) * rise(F, 300, 1) * cut(F, 6500 * breath_hi, 2), 512)
    y = norm(y) * (1 - 0.5 * breath) + breath * 1.2 * norm(asp) * (0.6 + 0.4 * smooth_noise(d, 20, r))
    return norm(y * e * shim)


def breath(d, path, r, width=0.35, env=None, throat=0.35):
    """Blown or drawn breath: path [(t, Hz)] of the mouth resonance."""
    c = sweep_curve(path)
    x = air(d, lambda F, t: bump(F, c(t), width) + throat * bump(F, c(t) * 2.3, width * 0.9) * 0.6 + 0.12 * bump(F, 5200, 0.7), r, 512)
    e = swell(d, d * 0.3, d * 0.5) if env is None else fit(env, ns(d))
    return norm(x * e * (0.85 + 0.15 * smooth_noise(d, 30, r)))


def twang(f, d, r, mouth=((0, 600), (0.15, 1700), (0.4, 700)), t60=0.7, q=0.16, bend=0.0, bright=1.0):
    """Jaw harp: a buzzing reed whose overtones are picked out by the moving mouth. mouth [(t, Hz)]."""
    n = ns(d)
    f0 = f * (1 + bend * np.exp(-tt(d) / 0.05)) * (1 + 0.002 * smooth_noise(d, 6, r, -1, 1))
    m = pts(d, list(mouth) + [(max(d, mouth[-1][0]) + 0.01, mouth[-1][1])], "exp")
    e = dec(d, t60, 0.002)
    t = tt(d)

    def amp(k, fk):
        body = 0.75 / k ** 0.9
        res = np.exp(-0.5 * (np.log2(fk / m) / q) ** 2) * 1.0 + 0.4 * np.exp(-0.5 * (np.log2(fk / (m * 2.6)) / (q * 1.3)) ** 2)
        return (body + res * bright) * np.exp(-2.4 * t * k ** 0.45 / t60 * 0.6) * (1 if k % 2 else 0.8)
    y = harm(f0, amp, 60, 7000)
    y *= e * (1 + 0.12 * np.sin(phase(np.full(n, f / 2.0))))
    tick = strike(0.03, np.array([1900, 3100, 4300]), [0.018, 0.012, 0.008], [1, 0.6, 0.3], 0.25, r, 0.4)
    return norm(mix(norm(y), (tick, 0, 0.18), dur=d))


def boing(f, d, r, depth=0.5, rate=9.0, up=False, t60=0.6):
    """Wobbling spring: pitch swings that calm down, over inharmonic steel."""
    t = tt(d)
    wob = depth * np.exp(-t / (d * 0.35)) * np.sin(TAU * rate * (t + 0.25 * t ** 2 / d))
    base = f * (2 ** (0.9 * t / d) if up else 2 ** (-0.5 * t / d))
    f0 = base * 2 ** wob
    y = harm(f0, lambda k, fk: 1 / k ** 1.5 * (1 if k in (1, 2, 3, 5, 8) else 0.25) * np.exp(-0.5 * (np.log2(fk / 1100) / 1.6) ** 2), 12, 6000)
    chirp = air(d, lambda F, tm: bump(F, 900 + 1400 * np.exp(-tm * 6), 0.4), r, 512) * dec(d, d * 0.4)
    return norm(norm(y) * dec(d, t60, 0.004) + 0.10 * norm(chirp))


def purr(d, f, r, rate=24, env=None, size=1.6):
    """Low rolling throat."""
    e = swell(d, 0.08, d * 0.5) if env is None else env
    am = 0.35 + 0.65 * np.clip(np.sin(phase(np.full(ns(d), rate) * (1 + 0.15 * smooth_noise(d, 8, r, -1, 1)))), 0, 1) ** 0.7
    return norm(voice(d, [(0, f), (d, f * 0.9)], [(0, "o"), (d, "u")], r, size, 0.2, 0.3, e) * am)
