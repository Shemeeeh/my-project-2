"""Small isometric scenes for the review sheets: every family used the way the map will use it."""
import math, zlib


def h(*k): return zlib.crc32(repr(k).encode()) % 1000 / 1000


def harbour(Scene):
    s = Scene()
    s.fill(0, 0, 0, 13, 0, 11, lambda x, y, z: 'paving' if z < 8 else ('cobbles' if z < 10 else 'timber_planks'))
    s.fill(0, 0, 10, 13, 0, 11, 'timber_planks')
    def house(x0, x1, z0, z1, hgt, col, roof):
        for y in range(1, hgt + 1):
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if x0 < x < x1 and z0 < z < z1: continue
                    corner = x in (x0, x1) and z in (z0, z1)
                    b = 'timber_beam' if corner else 'old_brick' if y == 1 else f'plaster_{col}_foot' if y == 2 else f'plaster_{col}_peeled' if h(x, y, z) < .12 else f'plaster_{col}'
                    if y == hgt and not corner: b = 'timber_beam[axis=x]' if z in (z0, z1) else 'timber_beam[axis=z]'
                    s.set(x, y, z, b)
        d = z1 - z0 + 1
        for k in range((d + 1) // 2 + 1):
            for x in range(x0 - (k == 0), x1 + 1 + (k == 0)):
                a, b = z0 - 1 + k, z1 + 1 - k
                if a > b: break
                if a == b: s.set(x, hgt + 1 + k, a, roof + '_slab[type=bottom]')
                else: s.set(x, hgt + 1 + k, b, roof + '_stairs[facing=north]'); s.set(x, hgt + 1 + k, a, roof + '_stairs[facing=south]')
            for z in range(z0 + k, z1 + 1 - k): s.set(x0, hgt + 1 + k, z, f'plaster_{col}'); s.set(x1, hgt + 1 + k, z, f'plaster_{col}')
    house(0, 4, 1, 5, 4, 'ivory', 'roof_plum'); house(6, 9, 0, 4, 5, 'teal', 'roof_teal'); house(11, 13, 2, 5, 3, 'rose', 'roof_plum')
    for x, y, z, b in ((2, 3, 5, 'lamp_seafoam'), (8, 3, 4, 'lamp_lens'), (12, 2, 5, 'timber_trapdoor[facing=south,open=true]'), (3, 1, 7, 'cask_herring'), (4, 1, 7, 'cask_salt'), (4, 1, 6, 'cask'), (1, 1, 7, 'net_bale'),
                       (10, 1, 6, 'rope_block'), (9, 1, 7, 'tarred_slab'), (12, 1, 8, 'salt_brick_shells')): s.set(x, y, z, b)
    for x in range(0, 14): s.set(x, 1, 11, f'timber_fence[east={str(x < 13).lower()},west={str(x > 0).lower()}]')
    return s.render(35, 32, 56)


def walls(Scene):
    s = Scene()
    s.fill(0, 0, 0, 15, 0, 6, lambda x, y, z: 'paving_large' if z > 1 else 'salt_brick')
    s.fill(0, 1, 0, 15, 5, 0, lambda x, y, z: 'salt_brick_mossy' if h(x, y) < .10 + .5 * (y == 1) else 'salt_brick_cracked' if h(x, y) > .9 else 'salt_brick_shells' if h(x, y) > .85 else 'salt_brick')
    for x in range(16): s.set(x, 6, 0, 'salt_brick_slab' if x % 2 else 'salt_brick'); s.set(x, 1, 1, 'salt_brick_stairs[facing=north]')
    for x in (3, 8, 13): s.fill(x, 1, 1, x, 5, 1, 'salt_brick'); s.set(x, 6, 1, 'lamp_medusa')
    for x in range(5, 12): s.set(x, 1, 5, f'salt_brick_wall[east={"low" if x < 11 else "none"},west={"low" if x > 5 else "none"},up={str(x in (5, 8, 11)).lower()}]')
    for x, z in ((1, 3), (2, 3), (1, 4)): s.set(x, 1, z, 'sea_moss_carpet')
    s.fill(13, 1, 4, 14, 2, 5, lambda x, y, z: ('bronze_plate', 'verdigris_plate')[y - 1]); s.set(13, 3, 4, 'verdigris_slab'); s.set(14, 3, 5, 'verdigris_stairs[facing=west]')
    return s.render(30, 32, 56)


def cathedral(Scene):
    s = Scene()
    s.fill(0, 0, 0, 14, 0, 9, lambda x, y, z: 'cathedral_stone' if (x + z) % 7 else 'crypt_tiles')
    for i, (x, z) in enumerate(((6, 4), (7, 4), (7, 5), (6, 5))): s.set(x, 0, z, 'mosaic_bell[facing=%s]' % ('north', 'east', 'south', 'west')[i])
    for i, (x, z) in enumerate(((10, 6), (11, 6), (11, 7), (10, 7))): s.set(x, 0, z, 'mosaic_wave[facing=%s]' % ('north', 'east', 'south', 'west')[i])
    s.fill(2, 0, 7, 5, 0, 9, 'mosaic_currents'); s.fill(0, 0, 7, 1, 0, 9, 'mosaic_plain')
    for y in range(1, 9):
        for x in range(15):
            col = x % 5 == 2
            win = x % 5 in (4, 0) and 3 <= y <= 6
            b = 'cathedral_pillar' if col else f'stained_glass_{("bell", "wave", "moon")[(x // 5 + y) % 3]}[east=true,west=true]' if win else 'cathedral_rosette' if y == 7 and x % 5 in (4, 0) else 'cathedral_carved' if y == 2 else 'cathedral_bricks'
            s.set(x, y, 0, b)
        for z in range(10):
            col = z % 5 == 2; win = z % 5 in (4, 0) and 3 <= y <= 6 and z
            s.set(0, y, z, 'cathedral_pillar' if col else f'stained_glass_{("moon", "bell", "wave")[(z // 5 + y) % 3]}[north=true,south=true]' if win else 'cathedral_carved' if y == 2 else 'cathedral_bricks')
    for x in range(1, 15): s.set(x, 1, 1, 'cathedral_stairs[facing=north]')
    for z in range(2, 10): s.set(1, 1, z, 'cathedral_stairs[facing=west]')
    s.set(1, 1, 1, 'cathedral_stairs[facing=north,shape=inner_left]')
    for x in (4, 9): s.fill(x, 1, 7, x, 3, 7, 'cathedral_pillar'); s.set(x, 4, 7, 'cathedral_slab')
    return s.render(-32, 34, 52) if False else s.render(38, 34, 52)


def seafloor(Scene):
    s = Scene()
    def g(x, y, z):
        d = math.hypot(x - 5, z - 6) + 1.5 * math.sin(x * .9) + 1.2 * math.cos(z * 1.1)
        if d > 8.5: return 'shell_sand' if h(x, z) < .35 else 'sea_sand'
        if d > 5.5: return 'ribbed_sand'
        if d > 3.6: return 'wet_sand'
        if d > 2.2: return 'kelp_turf'
        return 'black_silt'
    s.fill(0, 0, 0, 16, 0, 11, g)
    for x, z in ((13, 1), (14, 1), (14, 2), (15, 2), (13, 2)): s.set(x, 1, z, 'dead_coral_bone')
    s.set(14, 2, 1, 'dead_coral_bone'); s.set(12, 1, 1, 'dead_coral_mauve'); s.set(15, 1, 1, 'dead_coral_mauve'); s.set(16, 1, 2, 'dead_coral_mauve')
    s.fill(0, 0, 8, 3, 0, 11, 'glass_gravel'); s.fill(1, 1, 9, 2, 1, 10, 'mussel_bed'); s.fill(11, 0, 9, 14, 0, 11, 'sea_moss'); s.set(12, 1, 10, 'sea_moss_carpet')
    for x in range(1, 11):                                  # a bit of wreck
        s.set(x, 1, 1, 'hull_planks'); s.set(x, 2, 1, 'hull_planks'); s.set(x, 3, 1, 'hull_trim')
        if x % 3 == 1: s.fill(x, 1, 0, x, 5, 0, 'hull_rib')
        if x < 8: s.set(x, 4, 1, 'hull_planks')
    s.set(8, 4, 1, 'hull_stairs[facing=west]'); s.set(11, 1, 1, 'hull_stairs[facing=west]'); s.set(5, 1, 2, 'hull_slab'); s.set(6, 1, 3, 'hull_rib[axis=x]')
    return s.render(28, 34, 56)


def wave(Scene):
    s = Scene()
    s.fill(0, 0, 0, 14, 0, 7, lambda x, y, z: 'ribbed_sand' if z > 3 else 'wet_sand')
    for x in range(15):
        z = 1 if 3 < x < 11 else 0
        for y in range(1, 14):
            t = y + 1.3 * math.sin(x * .7)
            t += h(x, y) * 1.6 - .8; b = 'wave_abyss' if t < 3 else 'wave_deep' if t < 5.4 else 'wave_mid' if t < 7.6 else 'wave_glass' if t < 9.6 else 'wave_pale' if t < 11.2 else 'wave_lace' if t < 12.6 else 'wave_crest'
            if y < 12 + round(math.sin(x * .7) * -1): s.set(x, y, z, b)
            elif y == 12 + round(math.sin(x * .7) * -1): s.set(x, y, z, 'wave_crest'); s.set(x, y + 1, z, 'wave_foam' if x % 3 else None)
    for x in range(0, 15, 1): s.set(x, 1, 2, 'wave_foam' if h(x) < .5 else 'wave_lace')
    return s.render(24, 22, 44, bg=(196, 158, 142))


def crypt(Scene):
    s = Scene()
    s.fill(0, 0, 0, 12, 0, 8, 'crypt_tiles')
    s.fill(0, 1, 0, 12, 5, 0, lambda x, y, z: 'crypt_plankton' if h(x, y, 'a') < .22 else 'crypt_stone')
    s.fill(0, 1, 0, 0, 5, 8, lambda x, y, z: 'crypt_plankton' if h(z, y, 'b') < .22 else 'crypt_stone')
    for x in range(4, 9): s.set(x, 1, 1, 'crypt_stairs[facing=north]')
    for x in (3, 9): s.fill(x, 1, 3, x, 3, 3, 'crypt_stone'); s.set(x, 4, 3, 'crypt_slab')
    s.set(6, 1, 5, 'lamp_medusa'); s.set(11, 1, 6, 'verdigris_grate'); s.set(11, 1, 7, 'bronze_grate'); s.set(10, 1, 7, 'bronze_trim')
    return s.render(35, 32, 56, night=True)


def shapes(Scene):
    """every orientation, to catch wrong rotations"""
    s = Scene(); D = ('north', 'east', 'south', 'west')
    for i, d in enumerate(D):
        for j, sh in enumerate(('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right')):
            s.set(j * 2, 0, i * 2, f'roof_plum_stairs[facing={d},shape={sh}]'); s.set(j * 2 + 11, 0, i * 2, f'timber_stairs[facing={d},half=top,shape={sh}]')
        s.set(22, 0, i * 2, f'timber_trapdoor[facing={d},open=true]'); s.set(24, 0, i * 2, f'timber_trapdoor[facing={d},half={"top" if i % 2 else "bottom"}]')
    for i, t in enumerate(('bottom', 'top', 'double')): s.set(26, 0, i * 2, f'salt_brick_slab[type={t}]')
    for i, a in enumerate('xyz'): s.set(28, 0, i * 2, f'timber_beam[axis={a}]'); s.set(30, 0, i * 2, f'cask[axis={a}]'); s.set(26, 0, 7, 'rope_block')
    for k, (a, b) in enumerate((('timber_fence', 'true'), ('salt_brick_wall', 'tall'), ('fishing_net', 'true'), ('stained_glass_moon', 'true'))):
        x = k * 5; no = 'none' if 'wall' in a else 'false'
        s.set(x + 1, 0, 10, f'{a}[east={b},west={b},south={b},north={b}]'); s.set(x, 0, 10, f'{a}[east={b}]'); s.set(x + 2, 0, 10, f'{a}[west={b}]'); s.set(x + 1, 0, 9, f'{a}[south={b}]'); s.set(x + 1, 0, 11, f'{a}[north={b}]')
    return s.render(30, 38, 36)


SCENES = {'harbour': harbour, 'walls': walls, 'cathedral': cathedral, 'seafloor': seafloor, 'wave': wave, 'crypt': crypt, 'shapes': shapes}
