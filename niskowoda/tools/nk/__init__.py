"""nk: the Niskowoda model kit. Read README.md in this folder first.

    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../tools'))
    from nk import *
    m = Model('hopsa')
"""
from . import mat
from .anim import EASE, Pose, Clip, rot
from .color import Ramp, ramp, skin_ramp, metal_ramp, rgb, hexs
from .model import Model, Bone, Cube, ROOT
from .paint import Shape, ball, band, below, facing, line, spots, noise3, hash01, stamp

__all__ = ['mat', 'EASE', 'Pose', 'Clip', 'rot', 'Ramp', 'ramp', 'skin_ramp', 'metal_ramp', 'rgb', 'hexs', 'Model', 'Bone', 'Cube',
           'ROOT', 'Shape', 'ball', 'band', 'below', 'facing', 'line', 'spots', 'noise3', 'hash01', 'stamp']
