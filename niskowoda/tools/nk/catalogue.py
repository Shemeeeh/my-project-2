"""python3 -m nk.catalogue : paints every material on the same form -> tools/nk/materials.png"""
import os
from . import mat
from .model import Model
from .preview import Sheet, bounds, fit, shot
from .runtime import Rig

CUP = """
..####..
.#++++#.
##++++##
.#++++#.
..####..
"""
CAT = """
#...#...
##.##..#
#####..#
#o#o####
########
.######.
.#.##.#.
"""


def swatches():
    return [
        ("fur('#8fd3b6')", mat.fur('#8fd3b6')),
        ("fur('#6b4636', second='#8f6040')", mat.fur('#6b4636', second='#8f6040')),
        ("hair('#8a7f78')", mat.hair('#8a7f78')),
        ("skin('#d39a78')", mat.skin('#d39a78')),
        ("linen('#cdbb9a', hem=True)", mat.linen('#cdbb9a', hem=True)),
        ("wool('#8c4a4a', stripes=..)", mat.wool('#8c4a4a', stripes='#d9c08a')),
        ("leather('#8a5636', stitch=..)", mat.leather('#8a5636', stitch='#dcc08c')),
        ("wood('#a77a4e', nails=..)", mat.wood('#a77a4e', nails='#5a5f6a')),
        ("bark('#6a5644')", mat.bark('#6a5644')),
        ("driftwood('#a79c8a')", mat.driftwood('#a79c8a')),
        ("iron('#4a4e58', rivets=True)", mat.iron('#4a4e58', rivets=True)),
        ("iron(.., patina='#8a5238')", mat.iron('#565a64', patina='#8a5238')),
        ("brass('#b8893c')", mat.brass('#b8893c')),
        ("copper(.., patina='#5fa08c')", mat.copper('#b5673f', patina='#5fa08c', patina_share=.35)),
        ("tile(.., motif=[A, B])", mat.tile('#e9e2cf', motif=[CUP, CAT], size=(12, 12), ink='#4f4a7a', ink2='#e9c27a')),
        ("tile('#7fa79a', size=(6,6))", mat.tile('#7fa79a', size=(6, 6))),
        ("brick('#a5583f')", mat.brick('#a5583f')),
        ("stone('#8c8f8a', moss=..)", mat.stone('#8c8f8a', moss='#6f8a4a', moss_share=.2)),
        ("bone('#e6dcc0')", mat.bone('#e6dcc0')),
        ("paper('#ece4d0', fold=8)", mat.paper('#ece4d0', fold=8)),
        ("kelp('#6d8a3c')", mat.kelp('#6d8a3c')),
        ("mud('#5b4636')", mat.mud('#5b4636')),
        ("ember('#3a3034', heat=.5)", mat.ember('#3a3034', heat=.5)),
        ("shell('#c4623c', freckles=..)", mat.shell('#c4623c', freckles='#ecc99a')),
        ("rubber('#3f5a4a')", mat.rubber('#3f5a4a')),
        ("rope('#c2a573')", mat.rope('#c2a573')),
        ("scales('#5f8f95')", mat.scales('#5f8f95')),
        ("moss('#7d9a4a')", mat.moss('#7d9a4a')),
        ("glass('#8fc4bc')", mat.glass('#8fc4bc')),
        ("fur(.., ragged=3) on a plane", mat.fur('#8fd3b6', ragged=3)),
    ]


def main():
    sw = swatches()
    cols, w, h = 6, 330, 300
    S = Sheet(cols * w, -(-len(sw) // cols) * h)
    for i, (n, x) in enumerate(sw):
        m = Model('_swatch', tex='auto')
        b = m.bone('a')
        g = m.bone('g')
        if x.name == 'glass':
            m.glassy('g')
            b = g
        if x.ragged:
            b.cube((-7, 6, -3), (14, 10, 6), mat.fur('#8fd3b6'))
            b.plane((-7, 1, -3.1), (14, 6, 0), x)
            b.plane((-7.1, 1, -3), (0, 6, 6), x)
            b.plane((7.1, 1, -3), (0, 6, 6), x)
        else:
            b.cube((-7, 0, -4), (14, 14, 8), x)
            b.cube((-3, 14, -3), (6, 3, 6), x)
            b.cube((-11, 0, -3), (3, 12, 3), x)
        m.save(quiet=True)
        r = Rig('_swatch')
        W = r.bind()
        P = bounds(r, [W])
        c, d, sh = fit(P, -28, 14, 26, w, h, 0.88)
        S.put(shot(r, W, w, h, -28, 14, 26, c, d, sh=sh), (i % cols) * w, (i // cols) * h, n, 13)
    S.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'materials.png'))


if __name__ == '__main__':
    main()
