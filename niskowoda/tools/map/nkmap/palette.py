"""Named materials of the greybox. An artist zone may swap them (P['falo.floor'] = Fam(...)) or ignore them."""
from .paint import Mix, Grad, Fam

P = {
    # Falochron: salt, sandstone, patina
    'falo.floor': Fam(Mix({'smooth_sandstone': 5, 'cut_sandstone': 1.5}, 6, 11), 'smooth_sandstone_slab', 'smooth_sandstone_stairs', 'sandstone_wall', sub='sandstone'),
    'falo.body': Mix({'sandstone': 5, 'cut_sandstone': 2, 'smooth_sandstone': 1}, 7, 12),
    'falo.trim': Fam('smooth_quartz', 'smooth_quartz_slab', 'smooth_quartz_stairs', 'diorite_wall'),
    'falo.metal': Fam('waxed_oxidized_cut_copper', 'waxed_oxidized_cut_copper_slab', 'waxed_oxidized_cut_copper_stairs', 'prismarine_wall'),
    'falo.wood': Fam('stripped_spruce_wood', 'spruce_slab', 'spruce_stairs', None, 'spruce_fence'),
    'shelf.floor': Fam(Mix({'sandstone': 3, 'andesite': 1, 'tuff': 1}, 5, 13), 'sandstone_slab', 'sandstone_stairs', 'sandstone_wall', sub='stone'),
    'rock.wet': Mix({'tuff': 4, 'stone': 2, 'dead_brain_coral_block': 1, 'andesite': 2}, 6, 14),
    # Kanal: wet brick, algae, warm lamps
    'kanal.floor': Fam(Mix({'tuff_bricks': 5, 'polished_tuff': 2, 'mossy_cobblestone': 1}, 6, 21), 'tuff_brick_slab', 'tuff_brick_stairs', 'tuff_brick_wall', sub='tuff'),
    'kanal.quay': Grad(['mossy_cobblestone', 'mud_bricks', 'bricks'], 56, 64, 'y', .3, 5, 22),
    'kanal.house': Fam(Mix({'mud_bricks': 5, 'bricks': 1.4, 'packed_mud': .8}, 6, 23), 'mud_brick_slab', 'mud_brick_stairs', 'mud_brick_wall'),
    'kanal.wood': Fam('dark_oak_planks', 'dark_oak_slab', 'dark_oak_stairs', None, 'dark_oak_fence'),
    'kanal.roof': Fam('deepslate_tiles', 'deepslate_tile_slab', 'deepslate_tile_stairs', 'deepslate_tile_wall'),
    # Rynek and cathedral: grey stone, mosaic, bronze
    'rynek.floor': Fam(Mix({'andesite': 4, 'polished_andesite': 3, 'stone_bricks': 2, 'gravel': .4}, 7, 31), 'polished_andesite_slab', 'polished_andesite_stairs', 'stone_brick_wall', sub='stone'),
    'rynek.mosaic': Mix({'prismarine_bricks': 3, 'dark_prismarine': 2, 'polished_andesite': 1}, 4, 32),
    'rynek.house': Fam(Mix({'stone_bricks': 5, 'cracked_stone_bricks': 1, 'mossy_stone_bricks': 1.5}, 5, 33), 'stone_brick_slab', 'stone_brick_stairs', 'stone_brick_wall'),
    'katedra.wall': Fam(Mix({'stone_bricks': 4, 'polished_diorite': 1, 'cracked_stone_bricks': 1}, 6, 34), 'stone_brick_slab', 'stone_brick_stairs', 'stone_brick_wall'),
    'katedra.floor': Fam(Mix({'polished_diorite': 2, 'polished_andesite': 3}, 6, 35), 'polished_andesite_slab', 'polished_andesite_stairs', 'andesite_wall', sub='stone'),
    'masa': Mix({'stone_bricks': 4, 'andesite': 2, 'mossy_stone_bricks': 1.5, 'tuff_bricks': 1}, 8, 36),
    # Krypta
    'krypta.wall': Fam(Mix({'tuff_bricks': 5, 'deepslate_bricks': 1.5, 'polished_tuff': 1}, 6, 41), 'deepslate_brick_slab', 'deepslate_brick_stairs', 'deepslate_brick_wall'),
    'krypta.floor': Fam(Mix({'polished_deepslate': 3, 'deepslate_tiles': 2}, 5, 42), 'polished_deepslate_slab', 'polished_deepslate_stairs', 'polished_deepslate_wall', sub='deepslate'),
    # Bazy: dark bronze, ember
    'baza.floor': Fam(Mix({'deepslate_tiles': 4, 'polished_deepslate': 2}, 7, 51), 'polished_blackstone_brick_slab', 'polished_blackstone_brick_stairs', 'polished_blackstone_brick_wall', sub='blackstone'),
    'baza.wall': Fam(Grad(['polished_blackstone_bricks', 'deepslate_bricks', 'mud_bricks', 'mud_bricks', 'brown_terracotta', 'brown_terracotta'], 62, 92, 'y', .10, 8, 52), 'polished_blackstone_brick_slab', 'polished_blackstone_brick_stairs', 'polished_blackstone_brick_wall'),
    'baza.bronze': Fam('waxed_exposed_cut_copper', 'waxed_exposed_cut_copper_slab', 'waxed_exposed_cut_copper_stairs', 'polished_blackstone_wall'),
    # out of bounds
    'dno': Mix({'sand': 4, 'gravel': 2, 'clay': 1, 'dead_brain_coral_block': 1}, 9, 61),
}
