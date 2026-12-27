#!/usr/bin/env python3
"""Ears made of numbers: spectrogram sheets and a table of levels, attacks, seams.

  check.py sheet <out.png> <id or glob> ...   picture of the built ogg files
  check.py report [glob]                      numbers for every file, problems marked with !!
"""
import fnmatch
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from dsp import *

ASSETS = Path(__file__).resolve().parents[2] / "src/main/resources/assets/niskowoda"


def _ramp():
    c = np.array([(12, 14, 28), (38, 34, 84), (92, 44, 116), (170, 62, 96), (232, 118, 62), (250, 196, 92), (255, 250, 220)], float)
    x = np.linspace(0, len(c) - 1, 256)
    return np.stack([np.interp(x, range(len(c)), c[:, i]) for i in range(3)], 1).astype(np.uint8)


RAMP = _ramp()


def spectro(x, w, h, fmin=40, fmax=16000, dur=None, rng_db=72):
    """Log-frequency spectrogram as an RGB array; two window sizes joined so both hits and pitches are sharp."""
    d = dur or len(x) / SR
    n = ns(d)
    x = fit(x, n)
    cols = np.zeros((h, w))
    f = np.geomspace(fmax, fmin, h)
    for nfft, lo, hi in ((4096, 0, 700), (1024, 700, 1e9)):
        pad = np.concatenate([np.zeros(nfft // 2), x, np.zeros(nfft)])
        at = np.linspace(0, n - 1, w).astype(int)
        win = np.hanning(nfft)
        fr = np.stack([pad[a:a + nfft] for a in at]) * win
        S = np.abs(np.fft.rfft(fr, axis=1)) / win.sum() * 2
        fi = f / (SR / nfft)
        i = np.clip(fi.astype(int), 0, S.shape[1] - 2)
        v = S[:, i] * (1 - (fi - i)) + S[:, i + 1] * (fi - i)
        sel = (f >= lo) & (f < hi)
        cols[sel] = v.T[sel]
    L = 20 * np.log10(cols + 1e-9)
    top = L.max()
    k = np.clip((L - top + rng_db) / rng_db * 255, 0, 255).astype(int)
    return RAMP[k]


def panel(x, title, w=300, h=150, dur=None):
    im = Image.new("RGB", (w, h + 58), (24, 24, 30))
    dr = ImageDraw.Draw(im)
    d = dur or len(x) / SR
    im.paste(Image.fromarray(spectro(x, w, h, dur=d)), (0, 14))
    for f in (100, 1000, 10000):
        y = 14 + int(np.log(16000 / f) / np.log(16000 / 40) * h)
        dr.line([(0, y), (5, y)], fill=(200, 200, 200))
    dr.text((2, 1), title, fill=(255, 236, 190), font=ImageFont.load_default(11))
    y0 = 14 + h + 16
    xs = fit(x, ns(d))
    m = np.array_split(xs, w)
    for i, c in enumerate(m):
        if len(c):
            dr.line([(i, y0 - c.max() * 15), (i, y0 - c.min() * 15)], fill=(140, 200, 210))
    s = stats(x)
    dr.text((2, h + 45), f"{len(x) / SR:.2f}s {s['lufs']:.0f}LU pk{s['peak']:.1f} at{s['attack']:.0f}ms c{s['centroid']:.0f} p{s['pres']:.0f}", fill=(170, 176, 190), font=ImageFont.load_default(10))
    return im


def stats(x):
    a = np.abs(x)
    e = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(a, 45), 30)
    p = e.max()
    i9 = int(np.argmax(e > 0.8 * p))
    i1 = int(np.argmax(e > 0.1 * p))
    S = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return dict(dur=len(x) / SR, lufs=loud(x), peak=20 * np.log10(a.max() + 1e-9), attack=(i9 - i1) / SR * 1000, delay=i1 / SR * 1000,
                dc=float(np.mean(x)), centroid=float((S * f).sum() / S.sum()), ear=share(x, 2300, 5500), high=share(x, 8000, 20000), low=share(x, 0, 60),
                pres=presence(x), start=float(a[:3].max()), end=float(a[-20:].max()), hole=0)


def sheet(items, path, cols=5, w=300, h=150):
    """items [(title, signal)]"""
    ps = [panel(x, t, w, h) for t, x in items]
    rows = (len(ps) + cols - 1) // cols
    im = Image.new("RGB", (cols * (w + 6), rows * (h + 64)), (8, 8, 12))
    for i, p in enumerate(ps):
        im.paste(p, ((i % cols) * (w + 6), (i // cols) * (h + 64)))
    im.save(path)


def files(globs):
    js = json.loads((ASSETS / "sounds.json").read_text())
    for k, v in js.items():
        if any(fnmatch.fnmatch(k, g) for g in globs):
            seen = set()
            for s in v["sounds"]:
                n = s["name"] if isinstance(s, dict) else s
                n = n.split(":")[1]
                if n not in seen:
                    seen.add(n)
                    yield k, n, ASSETS / "sounds" / (n + ".ogg")


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        sheet([(n, decode(p).mean(0)) for _, n, p in files(sys.argv[3:])], sys.argv[2])
    else:
        bad = 0
        for k, n, p in files(sys.argv[2:] or ["*"]):
            x = decode(p)
            s = stats(x.mean(0))
            flags = []
            if s["peak"] > -0.3: flags.append("peak")
            if abs(s["dc"]) > (0.002 if s["dur"] > 0.3 else 0.02): flags.append("dc")
            if s["start"] > 0.06: flags.append("start")
            if s["end"] > 0.01: flags.append("end")
            if s["ear"] > 0.42: flags.append("ear")
            if s["low"] > 0.5: flags.append("sub")
            if not -26 < s["pres"] < -2 : flags.append("dull" if s["pres"] < -20 else "bright")
            bad += bool(flags)
            print(f"{n:28s} {x.shape[0]}ch {s['dur']:6.2f}s {s['lufs']:6.1f}LUFS pk{s['peak']:6.1f} att{s['attack']:6.1f}ms +{s['delay']:.0f}ms cen{s['centroid']:6.0f} pres{s['pres']:6.1f} ear{s['ear'] * 100:4.0f}% hi{s['high'] * 100:3.0f}% low{s['low'] * 100:3.0f}% {p.stat().st_size / 1024:6.1f}K {'!! ' + ','.join(flags) if flags else ''}")
        print("problems:", bad)
