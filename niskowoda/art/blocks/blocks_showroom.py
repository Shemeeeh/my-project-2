"""Puts the review scenes high above the town in a COPY of the arena, to look at the blocks in the real game.
python3 art/blocks/blocks_showroom.py <arena.bin.gz in> <arena.bin.gz out> <script out>"""
import gzip, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocks_scenes, preview

AT = {'harbour': (-60, 118, -20), 'walls': (-30, 118, -20), 'cathedral': (0, 118, -20), 'seafloor': (30, 118, -20), 'wave': (-60, 118, 20), 'crypt': (-30, 118, 20), 'shapes': (0, 122, 20)}
CAM = {'harbour': [(35, 26, 13), (10, 8, 8)], 'walls': [(30, 22, 13), (5, 6, 6)], 'cathedral': [(38, 26, 13), (15, 12, 8)], 'seafloor': [(28, 34, 13), (15, 18, 7)], 'wave': [(24, 10, 16)], 'crypt': [(35, 24, 11), (10, 8, 6)], 'shapes': [(30, 40, 20)]}


class Grab(preview.Scene):
    def render(self, *a, **k): return self


def main(src, dst, script):
    d = gzip.open(src, 'rb').read(); p = 4
    x0, y0, z0, sx, sy, sz = struct.unpack_from('>6i', d, p); p += 24
    def strings(p):
        n, = struct.unpack_from('>i', d, p); p += 4; o = []
        for _ in range(n):
            k, = struct.unpack_from('>H', d, p); o.append(d[p + 2:p + 2 + k].decode()); p += 2 + k
        return o, p
    pal, p = strings(p); bio, p = strings(p); bm = d[p:p + sx * sz]; p += sx * sz
    a = np.frombuffer(d, '>u2', sx * sy * sz, p).reshape(sy, sz, sx).copy()
    a[100 - y0:, 60 - 0 - 100 - z0:60 - z0, -70 - x0:60 - x0] = 0
    idx = {}
    out = ['lobby', 'hud off', 'cmd sandbox hopsa', 'joined', 'wait 60']
    for n, fn in blocks_scenes.SCENES.items():
        s = fn(Grab); ox, oy, oz = AT[n]
        P = np.array(list(s.b))
        for (x, y, z), (name, props) in s.b.items():
            k = preview.KIND[name.split(':')[1]]['kind']
            keep = {'stairs': ('facing', 'half', 'shape'), 'slab': ('type',), 'pillar': ('axis',), 'prop': ('facing',), 'trapdoor': ('facing', 'half', 'open'),
                    'wall': ('north', 'south', 'east', 'west', 'up'), 'fence': ('north', 'south', 'east', 'west'), 'pane': ('north', 'south', 'east', 'west')}.get(k, ())
            t = name + ('[' + ','.join(f'{q}={props[q]}' for q in keep) + ']' if keep else '')
            if t not in idx:
                if t not in pal: pal.append(t)
                idx[t] = pal.index(t)
            a[oy + y - y0, oz + z - z0, ox + x - x0] = idx[t]
        c = (P.min(0) + P.max(0) + 1) / 2 + [ox, oy, oz]
        for i, (yaw, pit, dist) in enumerate(CAM[n]):
            b = np.array([math.sin(math.radians(yaw)) * math.cos(math.radians(pit)), math.sin(math.radians(pit)), math.cos(math.radians(yaw)) * math.cos(math.radians(pit))])
            q = c + b * dist
            out += ['cam %.2f %.2f %.2f %.1f %.1f' % (*q, 180 - yaw, pit), 'wait 30', f'shot {n}_{i}']
    u = lambda s: struct.pack('>H', len(s.encode())) + s.encode()
    raw = d[:28] + struct.pack('>i', len(pal)) + b''.join(map(u, pal)) + struct.pack('>i', len(bio)) + b''.join(map(u, bio)) + bm + a.tobytes()
    with gzip.open(dst, 'wb', 3) as f: f.write(raw)
    open(script, 'w').write('\n'.join(out) + '\n')


if __name__ == '__main__': main(*sys.argv[1:4])
