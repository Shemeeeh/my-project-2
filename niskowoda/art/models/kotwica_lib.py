"""The anchor of the harbour cranes as a part: used by kotwica.py (the one that falls) and dzwig_wielki.py (the one that hangs).
Both must look the same, because the code swaps one for the other in the middle of a throw."""
from _budowle import *

RUST = ramp(['#33262a', '#4d342f', '#6b4637', '#8c5f43', '#a97c58'])
shank_m = mat.iron(IRON, hammered=.5, shine=.35, patina=RUST, patina_share=.10)
arm_m = mat.iron(IRON, hammered=.5, shine=.4, patina=RUST, patina_share=.26, level=.56)
palm_m = mat.iron(IRON, hammered=.6, shine=.5, patina=RUST, patina_share=.12, level=.66)          # scoured bright by the sand
bill_m = mat.iron(IRON, hammered=.4, shine=.6, level=.80)
stock_m = mat.wood(TIMBER, plank=0, knots=0, detail=.8, level=.56)


def anchor_iron(b, x, y, z, ring=True, rich=True):
    """34 units tall, arms along x, stock along z, (x, y, z) = the lowest point of the crown. Returns nothing, adds 25 to 34 cubes."""
    P = lambda dx, dy, dz=0.0: (x + dx, y + dy, z + dz)
    # crown: a diamond, so the arms seem to flow out of it
    b.box(P(0, 4.5), (6.2, 6.2, 5.6), arm_m, rot=(0, 0, 45))
    b.box(P(0, 9.4), (5.4, 6.4, 5.0), shank_m)
    b.box(P(0, 18.0), (4.0, 14, 4.0), shank_m)
    b.box(P(0, 25.4), (5.6, 6.4, 5.6), shank_m)
    b.box(P(0, 29.2), (3.6, 3, 3.6), shank_m)
    first = {}
    for k in (-1, 1):
        def limb_(n, p, q, th, mt, **kw):
            c = b.limb(P(k * q[0], q[1]), P(k * p[0], p[1]), th, mt, like=first.get(n), mirror=k > 0, **kw)
            first.setdefault(n, c)
        limb_('a', (1.6, 3.4), (7.4, 5.2), (4.8, 4.6), arm_m, grow=.8)
        limb_('b', (7.0, 5.0), (11.8, 9.6), (4.4, 4.2), arm_m, grow=.7)
        limb_('c', (11.6, 9.2), (13.8, 14.6), (3.4, 3.4), arm_m, grow=.4)
        limb_('d', (13.7, 14.2), (14.6, 18.0), (2, 2.4), bill_m, grow=.3)            # bill
        limb_('e', (8.8, 8.8), (11.0, 14.0), (1.8, 10), palm_m, grow=0)               # palm: a spade, three steps
        limb_('f', (10.9, 13.7), (12.4, 17.2), (1.8, 7), palm_m, grow=0)
        if rich:
            limb_('g', (12.3, 17.0), (13.4, 19.6), (1.8, 3.4), palm_m, grow=0)
    # stock: thick in the middle, tapered, four iron bands
    b.box(P(0, 25.4), (4.6, 4.6, 12), stock_m)
    for k in (-1, 1):
        b.box(P(0, 25.4 - .3 * k, 9.0 * k), (4, 4, 7), stock_m, rot=(1.5, 0, 0))
        b.box(P(0, 25.4, 5.4 * k), (5.6, 5.6, 1.6), iron)
        b.box(P(0, 25.4 - .4 * k, 11.4 * k), (4.8, 4.8, 1.8), iron, rot=(1.5, 0, 0))
    if ring:
        b.box(P(0, 31.0), (8, 7, 2), ringm)
    if rich:
        # worming rope where the chain chafes, shells where the sea sat the longest
        b.box(P(0, 14.2), (5.2, 4, 5.2), rope, rot=(0, 0, 2))
        for dx, dy, dz, s, rx, rz in ((2.6, 11.2, 1.0, 2, 0, -80), (2.6, 9.0, -1.4, 1, 10, -70), (-8.6, 6.4, 2.2, 2, 70, 0), (-6.2, 6.8, 2.6, 1, 80, 0), (5.2, 6.9, -.6, 1, 0, -10)):
            b.box(P(dx, dy, dz), (s + 1, s, s + 1), shellm, rot=(rx, 20 * s, rz))


def anchor_rust(m, bone, y):
    """Rust that crept up from the crown, in patches. y = the same y as in anchor_iron. One call per anchor, so the two anchors match."""
    m.decal(below(y + 5.0, 6.5, 2.6), ramp=RUST, bones=[bone], mats=[arm_m, shank_m], level=-.03, space='bone', halo=.04)
