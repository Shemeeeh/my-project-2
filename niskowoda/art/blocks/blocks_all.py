"""Paints the whole block set: python3 art/blocks/blocks_all.py"""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocks_lib import Set

PARTS = ['blocks_walls', 'blocks_stone', 'blocks_wood', 'blocks_roof', 'blocks_ground', 'blocks_metal', 'blocks_sea', 'blocks_misc', 'blocks_extra']


def main():
    S = Set()
    for p in PARTS:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), p + '.py')):
            importlib.import_module(p).build(S)
    S.write()


if __name__ == '__main__':
    main()
