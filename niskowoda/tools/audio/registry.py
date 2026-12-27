"""List of sounds. @snd("id", ...) registers a recipe f(r, v) -> mono signal; build.py runs, finishes and encodes it."""
REG = {}


def snd(ids, n=1, lufs=-18.0, dist=32, pitches=(1.0,), space=None, wet=0.12, q=4.0, volume=1.0, preload=False, **fin):
    """n = variants, dist = audible blocks at volume 1, pitches = extra pitch copies listed in sounds.json."""
    def deco(f):
        for i in (ids if isinstance(ids, (list, tuple)) else [ids]):
            assert i not in REG, i
            REG[i] = dict(id=i, f=f, n=n, lufs=lufs, dist=dist, pitches=pitches, space=space, wet=wet, q=q, volume=volume, preload=preload, fin=fin, stream=False)
        return f
    return deco


def track(id_, lufs, q=2.0, loop=True, stream=True, dist=16, volume=1.0):
    """Long stereo piece: f(r, v) -> (2, n), already finished except for loudness. loop = the end meets the start."""
    def deco(f):
        REG[id_] = dict(id=id_, f=f, n=1, lufs=lufs, dist=dist, pitches=(1.0,), q=q, volume=volume, preload=False, stream=stream, loop=loop, stereo=True)
        return f
    return deco
