"""Small building parts that several zones use. Add your own shared parts here; do not import one zone from another."""
from . import noise
from .palette import P


def parapet(w, x0, x1, z, y, gaps=(), axis='x', cornice=True):
    """1.5 high: hides a crouch, not jumpable. Stands outside the walkway on its own cornice."""
    m = P['falo.trim']
    for a in range(x0, x1 + 1):
        x, zz = (a, z) if axis == 'x' else (z, a)
        if cornice:
            w.fill(x, y - 3, zz, x, y - 1, zz, P['falo.body'], where='air')
        if any(g0 <= a <= g1 for g0, g1 in gaps):
            continue
        w.set(x, y, zz, m.block)
        w.set(x, y + 1, zz, m.slab)


def crates(w, x0, z0, x1, z1, y, h):
    """Cover: whole blocks, h may end in .5. Only 1.5 or 3 and more."""
    f = int(h)
    w.fill(x0, y, z0, x1, y + f - 1, z1, 'spruce_planks')
    if h > f:
        w.fill(x0, y + f, z0, x1, y + f, z1, 'spruce_slab')


def ruin(w, box, y, h, mat, seed, floor=None, wall_low=3, t=1):
    """Roofless walls with a broken top edge that never drops into the 0.5..1.0 dead zone."""
    x0, x1, z0, z1 = box
    w.clear(x0, y, z0, x1, y + h + 2, z1)
    w.put((x0, y, z0, x1, y + h, z1), lambda X, Y, Z: ((X < x0 + t) | (X > x1 - t) | (Z < z0 + t) | (Z > z1 - t)) &
          (Y - y < wall_low + (h - wall_low) * noise.fbm(X, 0, Z, 5, 2, seed) * 1.25), mat)
    if floor:
        w.fill(x0, y - 1, z0, x1, y - 1, z1, floor)


def rail(w, pts, y, mat, gaps=()):
    """1.5 high balustrade along x at fixed z, or along z at fixed x: pts = (x0, z0, x1, z1)."""
    x0, z0, x1, z1 = pts
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            a = x if z0 == z1 else z
            if any(g0 <= a <= g1 for g0, g1 in gaps):
                continue
            w.set(x, y, z, mat.block)
            w.set(x, y + 1, z, mat.slab)


def way_marks(w, spots):
    """Sign language of the town: a round wave mosaic (2 x 2) in the floor at both mouths of every way that leads through a wall or
    under a lane. Call it from decorate(): spots = (x, y of the floor block, z) of the north-west corner in the west half."""
    for x0, y, z in spots:
        for x in (x0, -2 - x0):
            for f, dx, dz in (('north', 0, 0), ('east', 1, 0), ('south', 1, 1), ('west', 0, 1)):
                w.set(x + dx, y, z + dz, f'niskowoda:mosaic_wave[facing={f}]')
