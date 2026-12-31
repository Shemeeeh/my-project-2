"""A tiny circular tape: everything that rings past the end comes in again at the beginning, so loops have no seam."""
import functools

import numpy as np

import instruments as I
from dsp import *


@functools.lru_cache(4000)
def _note(name, take, args, kw):
    return getattr(I, name)(*args, r=rng(name, take, args, kw), **dict(kw))


class Song:
    def __init__(self, name, bpm, beats, bars, loop=True, tail=0.0, lilt=(0, 0, 0, 0), breathe=0.0, phrase=24):
        self.name, self.spb, self.beats, self.bars = name, 60 / bpm, beats, bars
        self.len = self.spb * beats * bars + tail
        self.n = ns(self.len)
        self.loop, self.lilt, self.breathe, self.phrase = loop, lilt, breathe, phrase
        self.bus = {}
        self.r = rng("song", name)
        self.count = 0

    def time(self, bar, beat=0.0, human=0.006):
        """Seconds of a beat; the pulse breathes with the phrase and the waltz leans on its second beat."""
        b = bar * self.beats + beat
        t = b * self.spb + self.breathe * np.sin(TAU * b / self.phrase)
        w = beat % self.beats
        i = int(w)
        if abs(w - i) < 0.01:
            t += self.lilt[i % len(self.lilt)]
        return t + self.r.normal(0, human)

    def put(self, x, t, gain=1.0, pan=0.0, bus="near"):
        if bus not in self.bus:
            self.bus[bus] = np.zeros((2, self.n))
        b = self.bus[bus]
        x = np.atleast_2d(x)
        if x.shape[0] == 1:
            a = (pan + 1) * np.pi / 4
            d = int(abs(pan) * 0.00035 * SR)
            l, rr = np.cos(a) * x[0], np.sin(a) * x[0]
            if d:
                z = np.zeros(d)
                l, rr = (np.concatenate([z, l]), np.concatenate([rr, z])) if pan > 0 else (np.concatenate([l, z]), np.concatenate([z, rr]))
            x = np.stack([l, rr])
        s = int(round(t * SR))
        m = x.shape[1]
        if self.loop:
            s %= self.n
            while m > 0:
                k = min(m, self.n - s)
                b[:, s:s + k] += gain * x[:, :k]
                x, m, s = x[:, k:], m - k, 0
        else:
            s = max(s, 0)
            k = min(m, self.n - s)
            if k > 0:
                b[:, s:s + k] += gain * x[:, :k]

    def play(self, inst, bar, beat, *args, gain=1.0, pan=0.0, bus="near", human=0.006, **kw):
        """Play an instrument function; arguments in the order of the function, without the rng."""
        self.count += 1
        take = self.count % 3
        x = _note(inst, take, tuple(args), tuple(sorted(kw.items())))
        self.put(x, self.time(bar, beat, human), gain * (1 + self.r.normal(0, 0.05)), pan, bus)

    def circ(self, x, H):
        return np.fft.irfft(np.fft.rfft(x, axis=-1) * H, self.n, axis=-1)

    def wet(self, x, kind):
        out = []
        for ch in (0, 1):
            h = room(kind, ch + 1)
            if self.loop:
                k = np.zeros(self.n)
                k[:min(len(h), self.n)] = h[:self.n]
                out.append(self.circ(x[ch], np.fft.rfft(k)))
            else:
                out.append(conv(x[ch], h)[:self.n])
        return np.stack(out)

    def mixdown(self, sends, low=32, shelf_db=0.0, shelf_hz=2500, width=1.0, drive=0.35):
        """sends: bus -> (dry, wet, room)."""
        y = np.zeros((2, self.n))
        for k, b in self.bus.items():
            dry, wet, kind = sends[k]
            y += dry * b
            if wet:
                y += wet * self.wet(b, kind)
        f = np.maximum(np.fft.rfftfreq(self.n, 1 / SR), 1)
        H = rise(f, low, 2) * cut(f, 14500, 3) * db(shelf_db / (1 + (shelf_hz / f) ** 2))
        y = self.circ(y, H)
        if width != 1:
            m, s = y.mean(0), (y[0] - y[1]) / 2 * width
            y = np.stack([m + s, m - s])
        y /= np.max(np.abs(y))
        y = np.tanh(y * (1 + drive)) / np.tanh(1 + drive)
        return y


def wrap(x, over):
    """Make a texture seamless: its last `over` seconds are laid under its beginning."""
    k = ns(over)
    x = np.atleast_2d(x)
    u = np.linspace(0, np.pi / 2, k)
    y = x[:, :-k].copy()
    y[:, :k] = y[:, :k] * np.sin(u) + x[:, -k:] * np.cos(u)
    return y
