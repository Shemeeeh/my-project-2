"""Signal toolbox of the Niskowoda sound kit: envelopes, noise shaping, modal banks, strings, bubbles, rooms, loudness.

Everything is mono float64 at 44.1 kHz unless a function says stereo (shape (2, n)). No randomness without an explicit rng.
"""
import functools
import subprocess
import zlib

import numpy as np
from scipy import ndimage, signal

SR = 44100
TAU = 2 * np.pi


# ---------------------------------------------------------------- basics

def rng(*key):
    """Deterministic generator for a name, the same on every machine."""
    return np.random.default_rng(zlib.crc32("/".join(map(str, key)).encode()))


def ns(d):
    return max(1, int(round(d * SR)))


def tt(d):
    return np.arange(ns(d)) / SR


def db(x):
    return 10 ** (x / 20)


NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(n):
    """'D4', 'Bb3', 'F#5' or a number -> midi number."""
    if not isinstance(n, str):
        return n
    p = NAMES[n[0]]
    i = 1
    while n[i] in "#b":
        p += 1 if n[i] == "#" else -1
        i += 1
    return p + 12 * (int(n[i:]) + 1)


def hz(n):
    return 440.0 * 2 ** ((midi(n) - 69) / 12)


def pts(d, points, kind="cos"):
    """Curve through (time, value) points. kind: lin, cos (smooth), exp (geometric)."""
    t = tt(d)
    px = np.array([p[0] for p in points], float)
    py = np.array([p[1] for p in points], float)
    if kind == "exp":
        return np.exp(np.interp(t, px, np.log(np.maximum(py, 1e-6))))
    if kind == "lin":
        return np.interp(t, px, py)
    i = np.clip(np.searchsorted(px, t, side="right") - 1, 0, len(px) - 2)
    u = np.clip((t - px[i]) / np.maximum(px[i + 1] - px[i], 1e-9), 0, 1)
    return py[i] + (py[i + 1] - py[i]) * (0.5 - 0.5 * np.cos(np.pi * u))


def dec(d, t60, a=0.0008):
    """Struck envelope: raised-cosine attack a, exponential decay t60."""
    t = tt(d)
    e = np.exp(-6.908 * np.maximum(t - a, 0) / t60)
    k = min(ns(a), len(t))
    e[:k] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(k) / k)
    return e


def swell(d, a, r, p=1.0):
    """Rise for a seconds, hold, fall for r seconds."""
    n = ns(d)
    e = np.ones(n)
    ka, kr = min(ns(a), n), min(ns(r), n)
    e[:ka] = 0.5 - 0.5 * np.cos(np.pi * np.arange(ka) / ka)
    e[n - kr:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(kr) / kr)
    return e ** p


def fade(x, a=0.002, r=0.01):
    x = np.array(x, float)
    n = x.shape[-1]
    ka, kr = min(ns(a), n), min(ns(r), n)
    x[..., :ka] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(ka) / ka)
    x[..., n - kr:] *= 0.5 + 0.5 * np.cos(np.pi * (np.arange(kr) + 1) / kr)
    return x


def mix(*layers, dur=None):
    """mix((signal, start seconds, gain), ...) or bare signals."""
    ls = [(l if isinstance(l, tuple) else (l,)) for l in layers]
    ls = [(l[0], ns(l[1]) if len(l) > 1 and l[1] > 0 else 0, l[2] if len(l) > 2 else 1.0) for l in ls]
    n = ns(dur) if dur else max(len(x) + s for x, s, _ in ls)
    out = np.zeros(n)
    for x, s, g in ls:
        m = min(len(x), n - s)
        if m > 0:
            out[s:s + m] += g * x[:m]
    return out


def norm(x, peak=1.0):
    m = np.max(np.abs(x))
    return x * (peak / m) if m > 1e-12 else x


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)) + 1e-20))


def fit(x, n):
    return x[..., :n] if x.shape[-1] >= n else np.concatenate([x, np.zeros(x.shape[:-1] + (n - x.shape[-1],))], -1)


def conv(x, h):
    return signal.fftconvolve(x, h)


def smooth_noise(d, rate, r, lo=0.0, hi=1.0):
    """Slow random curve, about `rate` turns a second, values within lo..hi."""
    n = ns(d)
    k = max(4, int(d * rate) + 4)
    g = max(64, int(d * rate * 12))  # drawn coarse, then stretched
    c = np.interp(np.arange(g) / g * (k - 3) + 1, np.arange(k), r.random(k))
    c = ndimage.gaussian_filter1d(c, max(g / (d * max(rate, 0.01)) * 0.22, 0.6), mode="nearest")
    m, M = c.min(), c.max()
    return np.interp(np.arange(n) / n * (g - 1), np.arange(g), lo + (hi - lo) * (c - m) / max(M - m, 1e-9))


# ---------------------------------------------------------------- filters

def _sos(kind, f, order):
    return signal.butter(order, np.clip(np.array(f, float) / (SR / 2), 1e-5, 0.98), kind, output="sos")


def lp(x, f, order=2):
    return signal.sosfilt(_sos("low", f, order), x)


def hp(x, f, order=2):
    return signal.sosfilt(_sos("high", f, order), x)


def bp(x, f0, f1, order=2):
    return signal.sosfilt(_sos("band", [f0, f1], order), x)


def eq(x, f, gain_db, q=1.0):
    """Peaking equaliser."""
    a, w = 10 ** (gain_db / 40), TAU * f / SR
    al = np.sin(w) / (2 * q)
    b = [1 + al * a, -2 * np.cos(w), 1 - al * a]
    c = [1 + al / a, -2 * np.cos(w), 1 - al / a]
    return signal.lfilter(np.array(b) / c[0], np.array(c) / c[0], x)


def shelf(x, f, gain_db, high=True):
    a, w = 10 ** (gain_db / 40), TAU * f / SR
    al = np.sin(w) / 2 * np.sqrt(2)
    s, c = (1 if high else -1), np.cos(w)
    k = 2 * np.sqrt(a) * al
    b = [a * ((a + 1) + s * (a - 1) * c + k), -2 * s * a * ((a - 1) + s * (a + 1) * c), a * ((a + 1) + s * (a - 1) * c - k)]
    d = [(a + 1) - s * (a - 1) * c + k, 2 * s * ((a - 1) - s * (a + 1) * c), (a + 1) - s * (a - 1) * c - k]
    return signal.lfilter(np.array(b) / d[0], np.array(d) / d[0], x)


def tvf(x, shape, nfft=1024):
    """Time-varying filter: shape(F, t) -> gain, F column of Hz, t row of seconds."""
    hop = nfft // 4
    win = np.sqrt(np.hanning(nfft + 1)[:-1])
    n = len(x)
    y = np.concatenate([np.zeros(nfft), x, np.zeros(nfft + hop)])
    fr = np.lib.stride_tricks.sliding_window_view(y, nfft)[::hop]
    F = np.maximum(np.fft.rfftfreq(nfft, 1 / SR), 8.0)[:, None]
    t = ((np.arange(len(fr)) * hop + nfft / 2 - nfft) / SR)[None, :]
    S = np.fft.rfft(fr * win, axis=1).T * shape(F, np.clip(t, 0, n / SR))
    g = np.fft.irfft(S.T, nfft, axis=1) * win / 2
    out = np.zeros(len(y) + nfft)
    for k in range(4):
        part = g[k::4].reshape(-1)
        out[k * hop:k * hop + len(part)] += part
    return out[nfft:nfft + n]


def bump(F, fc, w):
    """Gaussian band around fc, w = half width in octaves."""
    return np.exp(-0.5 * (np.log2(F / fc) / w) ** 2)


def cut(F, f, o=2):
    """Low-pass gain."""
    return 1 / np.sqrt(1 + (F / f) ** (2 * o))


def rise(F, f, o=2):
    """High-pass gain."""
    return 1 / np.sqrt(1 + (f / F) ** (2 * o))


# ---------------------------------------------------------------- noise

def white(d, r):
    return r.standard_normal(ns(d)) * 0.35


def tilt(d, r, slope=-3.0, lo=20, hi=18000):
    """Noise with a spectral slope in dB per octave."""
    n = ns(d)
    S = np.fft.rfft(r.standard_normal(n))
    f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)
    S *= (f / 1000) ** (slope / 6.02) * (f > lo) * cut(f, hi, 4)
    x = np.fft.irfft(S, n)
    return x / (np.std(x) + 1e-12) * 0.35


def air(d, shape, r, nfft=1024):
    """Noise painted by a time-varying spectrum."""
    return tvf(white(d, r), shape, nfft)


def sweep_curve(points, kind="exp"):
    """Points in seconds -> function of the STFT time row."""
    px = np.array([p[0] for p in points], float)
    py = np.array([p[1] for p in points], float)
    if kind == "exp":
        return lambda t: np.exp(np.interp(t, px, np.log(np.maximum(py, 1e-6))))
    return lambda t: np.interp(t, px, py)


def whoosh(d, path, width, r, env=None, nfft=1024, tail_lp=9000):
    """Moving band of noise; path [(t, Hz)], width in octaves."""
    c = sweep_curve(path)
    x = air(d, lambda F, t: bump(F, c(t), width) * cut(F, tail_lp, 2), r, nfft)
    e = swell(d, d * 0.35, d * 0.6) if env is None else fit(env, ns(d))
    return norm(x * e)


# ---------------------------------------------------------------- oscillators

def phase(f):
    return TAU * np.cumsum(f) / SR


def table(amps, n=4096, r=None):
    """One cycle from harmonic amplitudes (index 0 = fundamental)."""
    k = np.arange(1, len(amps) + 1)
    ph = np.zeros(len(amps)) if r is None else r.random(len(amps)) * TAU
    S = np.zeros(n // 2 + 1, complex)
    S[k] = np.asarray(amps) * np.exp(1j * (ph - np.pi / 2)) * n / 2
    return np.fft.irfft(S, n)


def wave(ph, tab):
    """Read a one-cycle table by phase (radians)."""
    n = len(tab)
    p = (ph / TAU % 1.0) * n
    i = p.astype(int)
    f = p - i
    ta = np.concatenate([tab, tab[:2]])
    return ta[i] * (1 - f) + ta[i + 1] * f


def harm(f0, amp, kmax=60, top=11000):
    """Additive harmonics of a pitch curve; amp(k, f) -> gain (array or complex) per harmonic."""
    ph = phase(f0)
    y = np.zeros(len(f0))
    K = min(kmax, int(top / np.min(f0)))
    for k in range(1, K + 1):
        f = k * f0
        a = amp(k, f) * np.clip((SR * 0.45 - f) / 2000, 0, 1)
        if np.iscomplexobj(a):
            y += np.abs(a) * np.sin(k * ph + np.angle(a))
        else:
            y += a * np.sin(k * ph)
    return y


# ---------------------------------------------------------------- struck things

def modal(d, f, t60, a, r=None, bend=0.0, bend_t=0.03, split=0.0):
    """Sum of decaying modes. split = relative detune of a twin mode (slow beating), bend = relative pitch drop at the start."""
    t = tt(d)
    y = np.zeros(len(t))
    warp = t + bend * bend_t * (1 - np.exp(-t / bend_t))
    f, t60, a = np.broadcast_arrays(np.atleast_1d(np.asarray(f, float)), np.asarray(t60, float), np.asarray(a, float))
    for fi, ti, ai in zip(f, t60, a):
        if fi > SR * 0.45 or fi < 12:
            continue
        m = min(len(t), ns(ti * 1.25) + 8)
        e = ai * np.exp(-6.908 * t[:m] / ti)
        s = np.sin(TAU * fi * warp[:m])
        if split and r is not None:
            g = r.uniform(0.35, 0.8)
            s = s * (1 - g * 0.4) + g * 0.6 * np.sin(TAU * fi * (1 + split * r.uniform(0.5, 1.5)) * warp[:m])
        y[:m] += e * s
    return fade(y, 0.0, 0.004)


def contact(ms, r=None, noise=0.0):
    """Shape of a hit: short pulse, softer = longer; optional gritty part."""
    n = max(3, ns(ms / 1000))
    p = np.sin(np.pi * (np.arange(n) + 0.5) / n) ** 1.3
    if noise and r is not None:
        m = ns(max(ms, 1.5) * 2.5 / 1000)
        q = np.zeros(max(n, m))
        q[:n] = p
        q[:m] += noise * r.standard_normal(m) * np.exp(-np.arange(m) / m * 5) * np.sqrt(n)
        p = q
    return p / np.sqrt(np.sum(p ** 2))


def strike(d, f, t60, a, ms, r, noise=0.15, bend=0.0, split=0.0, bend_t=0.03):
    return fit(conv(modal(d, f, t60, a, r, bend, bend_t, split), contact(ms, r, noise)), ns(d))


BELL = np.array([0.5, 1.0, 1.19, 1.5, 2.0, 2.52, 2.66, 3.01, 3.35, 4.16, 5.43, 6.79, 8.21, 9.7, 11.3, 12.9, 14.6, 16.5, 18.6, 21.0, 23.7])
BELL_A = np.array([0.34, 0.55, 0.6, 0.22, 1.0, 0.22, 0.26, 0.72, 0.18, 0.56, 0.44, 0.35, 0.28, 0.24, 0.2, 0.17, 0.14, 0.12, 0.10, 0.08, 0.06])
BELL_T = np.array([1.0, 0.6, 0.55, 0.34, 0.34, 0.2, 0.2, 0.2, 0.15, 0.13, 0.09, 0.07, 0.056, 0.046, 0.04, 0.035, 0.03, 0.027, 0.024, 0.021, 0.018])
WRONG = np.array([0, 0.055, -0.07, 0.09, 0.052, -0.06, 0.04, 0.07, -0.05, 0.06, -0.04, 0.05, 0.03, -0.05, 0.04, -0.03, 0.05, -0.04, 0.03, -0.05, 0.04])


def bell(f, d, r, t60=8.0, bright=1.0, ms=0.9, noise=0.1, wrong=0.0, split=0.0012):
    """Cast bell with church partials; f = strike note, t60 = hum decay. wrong > 0 bends the partials away from the truth."""
    ratio = BELL * (1 + r.normal(0, 0.0025, len(BELL)))
    if wrong:
        ratio = ratio * (1 + wrong * WRONG)
    amp = BELL_A * bright ** (np.arange(len(BELL)) / 4)
    return strike(d, f * ratio, t60 * BELL_T, amp, ms, r, noise, split=split)


BAR = np.array([1, 2.756, 5.404, 8.933, 13.34])
PLATE = np.array([1, 1.73, 2.33, 3.91, 4.11, 6.30, 6.71, 9.0, 10.7, 12.3])
GLASS = np.array([1, 2.32, 4.25, 6.63, 9.38, 12.2])
PAIL = np.array([1, 1.41, 2.13, 2.72, 3.58, 4.21, 4.95, 6.4, 7.9])


def wood(f, d, r, t60=0.09, ms=0.8, body=1.0, noise=0.3, bend=0.02):
    """Knocked wood: bar modes that die faster the higher they are, and a hollow body under them."""
    k = BAR * (1 + r.normal(0, 0.02, 5))
    a = np.array([1, 0.7, 0.5, 0.32, 0.2])
    x = strike(d, f * k, t60 / np.sqrt(k), a, ms * 0.7, r, noise * 1.3, bend)
    cav = strike(d, np.array([0.53, 0.81]) * f, [t60 * 1.2, t60 * 0.8], [0.5, 0.35], ms * 3, r, 0.05)
    return norm(x + body * 0.8 * cav)


def iron(f, d, r, t60=0.5, ms=0.5, noise=0.2, split=0.003, dull=0.0):
    k = PLATE * (1 + r.normal(0, 0.015, 10))
    a = np.array([0.8, 0.9, 1, 0.7, 0.75, 0.55, 0.45, 0.3, 0.2, 0.12]) * np.exp(-dull * np.arange(10))
    return norm(strike(d, f * k, t60 / k ** 0.55, a, ms, r, noise, split=split))


def pail(f, d, r, t60=0.7, ms=0.6, noise=0.15, fill=0.0):
    """Copper bucket. fill 0..1 lowers and damps it like water inside does."""
    k = PAIL * (1 + r.normal(0, 0.012, 9))
    a = np.array([1, 0.5, 0.8, 0.45, 0.5, 0.3, 0.25, 0.15, 0.08])
    return norm(strike(d, f * (1 - 0.22 * fill) * k, t60 * (1 - 0.6 * fill) / k ** 0.6, a, ms, r, noise, split=0.004, bend=-0.03 * fill, bend_t=0.12))


def glass(f, d, r, t60=0.8, ms=0.35, noise=0.06, a=(1, 0.5, 0.28, 0.13, 0.06, 0.03), split=0.002):
    k = GLASS * (1 + r.normal(0, 0.01, 6))
    return norm(strike(d, f * k, t60 / k ** 0.8, np.array(a), ms, r, noise, split=split))


def stone(f, d, r, t60=0.035, ms=0.7, noise=0.8):
    """Two dry stones."""
    k = np.sort(r.uniform(1, 7, 9))
    k[0] = 1
    x = strike(d, f * k, t60 / k ** 0.4, 1 / k ** 0.7, ms, r, noise)
    return norm(x)


def thump(f, d, r, t60=0.22, drop=1.2, click=0.2, soft=6.0):
    """Low soft body: pitch falls quickly to f."""
    x = strike(d, np.array([1, 1.52, 2.1, 3.3]) * f, [t60, t60 * 0.7, t60 * 0.5, t60 * 0.3], [1, 0.5, 0.35, 0.25], soft * 0.6, r, 0.1, bend=drop, bend_t=0.022)
    x = np.tanh(1.9 * norm(x) + 0.12) - np.tanh(0.12)  # overtones let small speakers hear it
    n = lp(white(d, r), 1800, 1) * dec(d, 0.035, 0.0008)
    return norm(fade(norm(x) + click * norm(n), 0.0003, 0.01))


# ---------------------------------------------------------------- strings

def pluck(f, d, r, t60=1.6, bright=0.5, pos=0.18, soft=0.0, pol=0.0012):
    """Karplus-Strong string with exact tuning, two polarisations, plucked at pos."""
    n = ns(d)
    out = np.zeros(n)
    for j, (det, amp) in enumerate(((1, 0.62), (1 + pol, 0.38))):
        P = SR / (f * det)
        N = int(P)
        fr = P - N
        x = 1 + fr  # Lagrange order 3 around the middle
        lag = np.array([-(x - 1) * (x - 2) * (x - 3) / 6, x * (x - 2) * (x - 3) / 2, -x * (x - 1) * (x - 3) / 2, x * (x - 1) * (x - 2) / 6])
        s = 0.02 + 0.40 * (1 - bright)
        h = np.convolve(lag, [s / 2, 1 - s, s / 2])
        g = 10 ** (-3 * P / SR / (t60 * (1 if j == 0 else 0.7)))
        a = np.zeros(N + 5)
        a[0] = 1
        a[N - 2:N + 4] -= g * h
        ex = np.zeros(n)
        m = int(np.ceil(P)) + 1
        b = r.standard_normal(m) * 0.5 + np.linspace(1, -1, m) * 0.8
        b -= b.mean()
        ex[:m] = b
        ex = lp(ex, 1200 + 9000 * bright * (1 - soft), 1)
        k = max(1, int(P * pos))
        c = ex.copy()
        c[k:] -= 0.92 * ex[:-k]
        out += amp * signal.lfilter([1.0], a, c)
    out = hp(out, max(30, f * 0.5), 1)
    return norm(fade(out, 0.0006, min(0.05, d / 4)))


# ---------------------------------------------------------------- water, sand, grains

def bubble(f, r=None, rise_=0.1, a=1.0):
    """One air bubble in water: a short tone whose pitch climbs while it dies."""
    dmp = 9 + 0.075 * f + 0.002 * f ** 1.25
    d = min(0.5, 6.5 / dmp)
    t = tt(d)
    ph = TAU * f * (t + 0.2 * rise_ * dmp * t ** 2)
    return a * fade(np.sin(ph) * np.exp(-dmp * t), 0.0012, 0.003)


def bubbles(d, rate, r, lo=300, hi=2500, rise_=0.15, power=1.0, amp_pow=0.6):
    """Poisson stream of bubbles; rate = number per second or curve [(t, rate)]."""
    out = np.zeros(ns(d) + SR // 2)
    curve = rate if isinstance(rate, (list, tuple)) else [(0, rate), (d, rate)]
    cx, cy = zip(*curve)
    top = max(cy)
    t = 0.0
    while top > 0:
        t += r.exponential(1 / top)
        if t >= d:
            break
        if r.random() * top > np.interp(t, cx, cy):
            continue
        f = lo * (hi / lo) ** (r.random() ** power)
        b = bubble(f, r, rise_ * r.uniform(0.2, 1.8), (lo / f) ** amp_pow * r.uniform(0.25, 1) ** 1.5)
        i = int(t * SR)
        out[i:i + len(b)] += b
    return out[:ns(d)]


def grains(d, rate, make, r):
    """Scatter make(i, t) -> signal by a rate curve [(t, per second)]."""
    out = np.zeros(ns(d))
    cx, cy = zip(*rate)
    top = max(cy)
    t, i = 0.0, 0
    while True:
        t += r.exponential(1 / top)
        if t >= d:
            break
        if r.random() * top > np.interp(t, cx, cy):
            continue
        g = make(i, t)
        s = int(t * SR)
        m = min(len(g), len(out) - s)
        out[s:s + m] += g[:m]
        i += 1
    return out


def gravel(d, rate, r, lo=500, hi=5000, size=0.004):
    """Rattling grit: many tiny resonant grains."""
    def g(i, t):
        f = lo * (hi / lo) ** r.random()
        l = size * r.uniform(0.5, 2.2) * (1200 / f) ** 0.4
        x = r.standard_normal(ns(l * 4)) * dec(l * 4, l * 3, 0.0003)
        return bp(x, f * 0.75, min(f * 1.4, 18000), 1) * (lo / f) ** 0.35 * r.uniform(0.2, 1) ** 2
    return grains(d, rate, g, r)


def creak(d, path, body, r, jitter=0.18, sharp=0.6, env=None):
    """Stick-slip: irregular pulses at the rate path [(t, Hz)] ring a body response."""
    ex = np.zeros(ns(d))
    c = sweep_curve(path)
    t = 0.0
    while t < d:
        k = int(t * SR)
        if k < len(ex):
            ex[k] += r.uniform(0.5, 1) * (1 if r.random() > 0.04 else 0.2)
        t += (1 / float(c(t))) * max(0.3, 1 + r.normal(0, jitter))
    ex = conv(ex, contact(0.25 + 1.2 * (1 - sharp), r, 0.2))[:ns(d)]
    if env is not None:
        ex = ex * fit(env, len(ex))
    return norm(conv(ex, body))


def wood_body(r, f=420, t60=0.06):
    k = np.sort(r.uniform(1, 9, 12))
    return modal(0.2, f * k, t60 / k ** 0.5, 1 / k ** 0.6)


def metal_body(r, f=300, t60=0.25):
    k = np.sort(r.uniform(1, 11, 14))
    return modal(0.6, f * k, t60 / k ** 0.35, 1 / k ** 0.5)


# ---------------------------------------------------------------- rooms

ROOMS = {  # early gap ms, number of echoes, t60 low, t60 high, tail level, tone Hz
    "port": (17, 7, 1.0, 0.35, 0.5, 5200),
    "wood": (4, 9, 0.28, 0.14, 0.8, 5000),
    "krypta": (23, 9, 3.4, 1.1, 1.0, 3200),
    "hall": (19, 12, 2.6, 1.2, 0.9, 6000),
    "far": (60, 5, 3.0, 0.7, 1.4, 1800),
    "sub": (9, 5, 1.6, 0.25, 1.0, 700),
}


@functools.lru_cache(None)
def room(kind, ch=0):
    gap, echoes, tl, th, lev, tone = ROOMS[kind]
    r = rng("room", kind, ch)
    d = tl * 1.1
    F0 = lambda F: tl + (th - tl) * np.clip(np.log2(F / 250) / 5, 0, 1)
    tail = tvf(r.standard_normal(ns(d)), lambda F, t: np.exp(-6.908 * t / F0(F)) * cut(F, tone, 1) * rise(F, 90, 1), 1024)
    tail *= np.clip(tt(d) / (gap * 2.2 / 1000), 0, 1) ** 1.5
    tail = tail / np.sqrt(np.sum(tail ** 2)) * lev
    e = np.zeros(len(tail))
    rr = rng("early", kind)  # shared positions, small per-channel shifts
    pos = np.cumsum(rr.uniform(0.35, 1.25, echoes)) * gap / 1000
    for i, p in enumerate(pos):
        s = int((p + r.uniform(0, 0.0007)) * SR)
        if s < len(e):
            e[s] += (0.62 * 0.8 ** i) * (1 if rr.random() > 0.3 else -1) * r.uniform(0.75, 1)
    e = lp(e, tone * 0.9, 1)
    return tail + e


def space(x, kind, wet=0.15, keep=True):
    """Mono sound in a room. wet = level of the room against the dry sound."""
    y = conv(x, room(kind))
    y *= wet
    if keep:
        y[:len(x)] += x
    return y


def space2(x, kind, wet=0.2, dry=1.0):
    """Stereo (2, n) in, stereo out."""
    y = np.stack([conv(x[0], room(kind, 1)), conv(x[1], room(kind, 2))]) * wet
    y[:, :x.shape[1]] += dry * x
    return y


# ---------------------------------------------------------------- finishing

def kweight(x):
    """BS.1770 loudness weighting at 44.1 kHz."""
    b1, a1 = [1.5308412300498355, -2.6509799951536985, 1.1690790799210682], [1.0, -1.6636551132560204, 0.7125954280732254]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.9891696736297957, 0.9891990357870394]
    return signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=-1), axis=-1)


def loud(x, win=0.4, integrated=False):
    """Loudness in LUFS: the loudest 400 ms (effects) or gated over the whole file (music)."""
    y = kweight(np.atleast_2d(x))
    p = np.sum(y ** 2, axis=0)
    n = ns(win)
    if len(p) < n:
        p = np.concatenate([p, np.zeros(n - len(p))])
    c = np.concatenate([[0], np.cumsum(p)])
    m = (c[n:] - c[:-n])[::max(1, n // 8)] / n
    if not integrated:
        return -0.691 + 10 * np.log10(m.max() + 1e-12)
    l = -0.691 + 10 * np.log10(m + 1e-12)
    g = m[l > -70]
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    return -0.691 + 10 * np.log10(m[(l > -70) & (l > rel)].mean())


def limit(x, ceil_db=-1.5, look=0.0022):
    """Look-ahead peak limiter without overs."""
    x2 = np.atleast_2d(x)
    c = db(ceil_db)
    pk = np.max(np.abs(x2), axis=0)
    if pk.max() <= c:
        return x
    g = np.minimum(1, c / np.maximum(pk, 1e-9))
    w = 2 * ns(look) + 1
    g = ndimage.minimum_filter1d(g, w)
    win = np.hanning(w + 2)[1:-1]
    g = ndimage.convolve1d(g, win / win.sum(), mode="nearest")
    return (x2 * g).reshape(np.shape(x))


def warm(x, drive=1.0):
    """Gentle saturation, a trace of even harmonics."""
    p = norm(x) * drive
    return np.tanh(p + 0.06 * p * p) / np.tanh(max(drive, 0.2))


def share(x, lo, hi):
    S = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return float(S[(f >= lo) & (f < hi)].sum() / (S.sum() + 1e-20))


def tame(x, most=0.30):
    """If the ear-sensitive band 2.3-5.5 kHz holds too much of the energy, pull it down (at most 7 dB)."""
    s = share(x, 2300, 5500)
    if s > most:
        x = eq(x, 3500, -min(7.0, 10 * np.log10(s / most) + 1.0), 0.8)
    return x


def trim(x, floor_db=-52, head_db=-46):
    """Cut dead air before the attack and the inaudible end."""
    e = ndimage.maximum_filter1d(np.abs(x), 221)
    p = e.max()
    on = np.nonzero(e > p * db(head_db))[0]
    a = max(0, on[0] - ns(0.0015) + 110)
    on = np.nonzero(e > p * db(floor_db))[0]
    return x[a:min(len(x), on[-1] + ns(0.01))]


def presence(x):
    """Level of the 1.5-7 kHz band against everything, dB. Around -20..-6 a sound is clear without biting."""
    return 10 * np.log10(share(x, 1500, 7000) + 1e-9)


def clarify(x, least=-17.0, most_db=9.0):
    """Lift a muffled sound with a wide shelf until the band that carries detail is present."""
    for _ in range(3):
        p = presence(x)
        if p >= least - 0.5:
            break
        g = min(least - p, most_db)
        x = shelf(x, 1300, g)
        most_db -= g
        if most_db < 0.5:
            break
    return x


def finish(x, lufs=-18, space_=None, wet=0.0, low=45, high=15000, soft=0.0015, tail=0.05, keep_head=False, most=0.30, drive=0.5, longest=None, clear=-17.0):
    """Common last step of every effect."""
    x = np.asarray(x, float)
    if space_:
        x = space(norm(x), space_, wet)
    x = hp(x, low, 2)
    x = lp(x, high, 2)
    if clear is not None:
        x = clarify(x, clear)
    x = tame(x, most)
    if drive:
        x = warm(x, drive)
    if longest and len(x) > ns(longest):
        x = fade(x[:ns(longest)], 0, longest * 0.3)
    if not keep_head:
        x = trim(x)
    x = fade(x, soft, min(tail, len(x) / SR * 0.35))
    x = x * db(lufs - loud(x))
    x = limit(x)
    return x


def encode(path, x, q=4.0):
    """Ogg Vorbis through ffmpeg, bit exact so that a rebuild gives the same file."""
    x = np.atleast_2d(x)
    raw = x.T.astype("<f4").tobytes()
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[0]), "-i", "-",
           "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", str(q), "-f", "ogg", str(path)]
    subprocess.run(cmd, input=raw, check=True)


def decode(path):
    import soundfile as sf
    x, sr = sf.read(str(path), always_2d=True)
    assert sr == SR, path
    return x.T
