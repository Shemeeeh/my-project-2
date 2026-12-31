#!/usr/bin/env python3
"""Build every sound of the mod.

  build.py                 everything (about two minutes on four cores)
  build.py 'hopsa.*' ui.*  only these ids (sounds.json is always rewritten in full)
"""
import fnmatch
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import dsp
from registry import REG
from check import ASSETS

MODULES = ("world", "interface", "heroes_a", "heroes_b", "ambience", "music")


def load():
    import importlib
    for m in MODULES:
        if (Path(__file__).parent / (m + ".py")).exists():
            importlib.import_module(m)


def path_of(k, v, n):
    a, b = k.split(".", 1)
    return f"{a}/{b}" + (f"_{v + 1}" if n > 1 else "")


def make(k, v):
    """Finished signal of one variant."""
    s = REG[k]
    r = dsp.rng(k, v)
    x = s["f"](r, v)
    if s.get("stereo"):
        k = dsp.ns(1.0) if s["loop"] else 0
        y = np.concatenate([x[:, -k:], x, x[:, :k]], 1) if k else x  # level the loop with its own neighbours, so the seam stays
        y = dsp.limit(y * dsp.db(s["lufs"] - dsp.loud(x, integrated=True)), -1.2, 0.004)
        return y[:, k:y.shape[1] - k] if k else y
    return dsp.finish(x, s["lufs"], s["space"], s["wet"], **s["fin"])


def job(a):
    k, v = a
    s = REG[k]
    t = time.time()
    x = make(k, v)
    p = ASSETS / "sounds" / (path_of(k, v, s["n"]) + ".ogg")
    p.parent.mkdir(parents=True, exist_ok=True)
    dsp.encode(p, x, s["q"])
    return k, v, time.time() - t


ALIAS = {"music.win": "match.win", "music.lose": "match.lose"}


def write_json():
    out = {}
    for k, s in REG.items():
        l = []
        for v in range(s["n"]):
            for p in s["pitches"]:
                e = {"name": "niskowoda:" + path_of(k, v, s["n"])}
                if s["volume"] != 1: e["volume"] = s["volume"]
                if p != 1: e["pitch"] = p
                if s["dist"] != 16: e["attenuation_distance"] = s["dist"]
                if s["stream"]: e["stream"] = True
                if s["preload"]: e["preload"] = True
                l.append(e)
        out[k] = {"sounds": l}
    for a, b in ALIAS.items():
        out[a] = out[b]
    (ASSETS / "sounds.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    load()
    globs = sys.argv[1:] or ["*"]
    jobs = [(k, v) for k, s in REG.items() if any(fnmatch.fnmatch(k, g) for g in globs) for v in range(s["n"])]
    jobs.sort(key=lambda j: not REG[j[0]]["stream"])
    t = time.time()
    with Pool(4) as p:
        slow = sorted(p.imap_unordered(job, jobs), key=lambda j: -j[2])[:6]
    write_json()
    if globs == ["*"]:  # remove files no recipe makes any more
        keep = {ASSETS / "sounds" / (path_of(k, v, s["n"]) + ".ogg") for k, s in REG.items() for v in range(s["n"])}
        for f in (ASSETS / "sounds").rglob("*.ogg"):
            if f not in keep:
                f.unlink()
    size = sum(f.stat().st_size for f in (ASSETS / "sounds").rglob("*.ogg"))
    print(f"{len(jobs)} files in {time.time() - t:.0f}s, {len(REG)} ids, folder {size / 1e6:.2f} MB; slowest", ", ".join(f"{k}_{v + 1} {s:.1f}s" for k, v, s in slow))
