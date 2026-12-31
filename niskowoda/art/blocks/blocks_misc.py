"""Rope, nets, casks and lamp glass."""
from blocks_lib import *


# ------------------------------------------------------------------------------------------------------------ rope
def coil_side(v):
    c = Canvas('rope', 3); c.soft = True
    for row in range(4):
        y = row * 4
        for x in range(16):
            k = (x + row * 2 + v) % 4
            for j in range(4): c.px(x, y + j, (4.2, 3.8, 3, 1)[j])
            for j in range(3):                                            # the lay of the strands
                if (k + j) % 4 == 0: c.add(x, y + j, -1.2)
                if (k + j) % 4 == 1: c.add(x, y + j, .8)
    if v:
        for j, l in enumerate((4, 3, 3, 2)): c.px(9 + j, 5 + j, l); c.px(10 + j, 5 + j, l + .8)      # one turn slips over another
    return c


def coil_top():
    c = Canvas('rope', 3); c.soft = True
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            a = math.atan2(dy, dx); r = math.hypot(dx, dy) * .72 + max(abs(dx), abs(dy)) * .28
            t = (r + a / (2 * math.pi) * 2.9) / 2.9; f = t % 1
            l = 4.4 if f < .34 else 3.6 if f < .7 else 1.4
            if f < .7 and int((a + math.pi) * (1.4 + r * .8)) % 2: l -= .7
            c.px(x, y, l if r > 1.3 else .8)
    return c


def netting(c, mat, lv, step=4, knots=True, a=255):
    for y in range(16):
        for x in range(16):
            p, q = (x + y) % (2 * step), (x - y) % (2 * step)
            if p == 0 or q == 0:
                c.px(x, y, lv + (.6 if p == 0 else 0), mat, a)
                if knots and p == 0 and q == 0: c.px(x, y, lv + 1.8, mat, a)


def bale(v):
    """nets heaped and tied, with cork floats caught in the folds"""
    c = Canvas('net', 1.2); c.soft = True
    f = patches(('bale', v), (3, 4), .45, 8); c.on(f, d=-.6)
    for k in range(5):                                                     # folds of twine
        for x in range(16):
            y = round(k * 3.2 + math.sin((x + k * 5 + v * 4) / 16 * 2 * math.pi) * 1.4)
            c.px(x, y, 3.2 + (.8 if (x + k) % 3 == 0 else 0), 'net'); c.add(x, y + 1, -.6)
            if (x + k) % 3 == 0: c.px(x, y + 1, 2.6, 'net'); c.px(x + 1, y + 2, 2.2, 'net')
    for x, y in ([(3, 3), (10, 10)], [(11, 2), (4, 9)], [(7, 6)])[v]:
        c.stamp('.65.\n6554\n5543\n.32.', x, y, {'6': ('lath', 6), '5': ('lath', 5), '4': ('lath', 4), '3': ('lath', 2.5), '2': ('lath', 1.5)})
        c.px(x + 1, y + 1, 1.5, 'net'); c.px(x + 2, y + 2, 1.5, 'net')
    return c


def hanging_net():
    c = Canvas('net', 3); c.a[:] = 0; c.soft = True
    netting(c, 'net', 3.4)
    for x, y in ((4, 4), (12, 12)):
        for dx, dy, l in ((-1, -1, 5.5), (0, -1, 5), (-1, 0, 4.5), (0, 0, 3), (1, 0, 2), (0, 1, 2)): c.px(x + dx, y + dy, l, 'lath', 255)
    return c


# ----------------------------------------------------------------------------------------------------------- casks
def staves(v):
    c = Canvas('barrel', 3); c.soft = True
    x = 0
    for i, w in enumerate(([4, 4, 5, 3], [3, 5, 4, 4])[v]):
        c.rect(x, 0, w - 1, 16, 3.3 + (0, .5, -.4, .2)[i])
        for y in range(16): c.add(x, y, .7); c.px(x + w - 1, y, 1.3)
        c.add(x + 1, 6 + i, -.6); c.add(x + 1, 7 + i, -.6); c.add(x + 1, 8 + i, -.6)
        x += w
    for y0 in (2, 12):
        for x in range(16):
            for j, l in enumerate((4, 2.6)): c.px(x, y0 + j, l + (.7 if x % 7 == 2 else 0), 'iron')
            c.add(x, y0 + 2, -1)
        c.px(5 + y0 // 2, y0, 6, 'iron'); c.px(5 + y0 // 2, y0 + 1, 1.5, 'iron')
    for x in range(16): c.add(x, 0, .5); c.add(x, 15, -.6)
    return c


def lid(kind):
    c = Canvas('barrel', 2); c.soft = True
    for y in range(16):
        for x in range(16):
            r = math.hypot(x - 7.5, y - 7.5) * .8 + max(abs(x - 7.5), abs(y - 7.5)) * .2
            up = x + y < 15
            if r > 7.6: c.px(x, y, 1.4, 'barrel')
            elif r > 6.5: c.px(x, y, 4.4 if up else 2.4, 'iron')
            elif r > 5.4: c.px(x, y, 4.6 if not up else 3.4, 'barrel')
            else:
                c.px(x, y, 3.6 + (.5, 0, -.3)[(x // 4) % 3] if x % 4 != 3 else 1.6, 'barrel')
                if r > 4.7 and up: c.add(x, y, -.8)
    if kind == 'lid':
        c.stamp('.55.\n5123\n5113\n.33.', 6, 8, {'5': ('bronze', 5), '1': ('bronze', .6), '2': ('bronze', 1), '3': ('bronze', 3)})
    elif kind == 'salt':
        for y in range(16):
            for x in range(16):
                r = math.hypot(x - 7.5, y - 7.5) * .8 + max(abs(x - 7.5), abs(y - 7.5)) * .2
                if r <= 5.4: c.px(x, y, 4.6 - ((x - 6) * .5 + (y - 6) * .8) * .22 - (1.6 if r > 4.7 and x + y < 15 else 0), 'salt')
        for x, y in ((5, 5), (6, 4), (9, 6), (6, 8), (10, 9), (8, 10)): c.add(x, y, .9); c.add(x + 1, y + 1, -.7)
        c.line([(8, 7), (12, 2)], 4, 'timberend'); c.line([(9, 7), (12, 3)], 2, 'timberend'); c.rect(6, 7, 3, 2, 3, 'iron'); c.px(6, 7, 5, 'iron')        # the scoop
    else:
        for y in range(16):
            for x in range(16):
                r = math.hypot(x - 7.5, y - 7.5) * .8 + max(abs(x - 7.5), abs(y - 7.5)) * .2
                if r <= 5.4: c.px(x, y, .8, 'herring')
        fish = '''
.2333...
145554.3
15e66543
.24443.3'''
        for x, y, f in ((3, 3, 0), (5, 9, 1), (4, 6, 1), (4, 11, 0), (6, 1, 1)):
            for j, q in enumerate(art(fish)):
                for i, ch in enumerate(q[::-1] if f else q):
                    X, Y = x + i, y + j; r = math.hypot(X - 7.5, Y - 7.5) * .8 + max(abs(X - 7.5), abs(Y - 7.5)) * .2
                    if ch != '.' and r <= 5.4: c.px(X, Y, 0 if ch == 'e' else int(ch), 'herring')
    return c


# ----------------------------------------------------------------------------------------------------------- lamps
def cage(c, mat):
    for i in range(16):
        for x, y, l in ((i, 0, 4.5), (0, i, 4), (i, 15, 1.5), (15, i, 2)): c.px(x, y, l, mat)
    for x, y in ((1, 1), (14, 1), (1, 14), (14, 14)): c.px(x, y, 3, mat)
    for x, y in ((0, 0), (14, 0), (0, 14), (14, 14)): c.px(x, y, 5.5, mat); c.px(x + 1, y, 3.5, mat); c.px(x, y + 1, 3.5, mat); c.px(x + 1, y + 1, 1.8, mat)


def lamp_bullseye():
    """thick bottle glass, blown and spun"""
    c = Canvas('lampsea', 3); c.soft = True
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5; r = math.hypot(dx, dy)
            l = 6 if r < 2.2 else 5 if r < 3.4 else 5.5 if r < 4.4 else 4 if r < 5.6 else 4.5 if r < 6.4 else 3
            if 3.4 < r < 6.6 and dx + dy > 3: l -= .7
            c.px(x, y, l)
    for p in ((4, 3), (3, 4), (3, 5)): c.px(*p, 6)
    cage(c, 'verdi'); return c


def lamp_lens():
    """lighthouse glass: stacked prisms round a clear eye"""
    c = Canvas('lampcream', 4); c.soft = True
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5; r = math.hypot(dx, dy)
            if r < 4.6: l = 6 if r < 2.6 else 5 if r < 3.6 else 3
            else: l = (5.2, 4.4, 3)[(y + 1) % 3 if y < 8 else (16 - y) % 3] - (.4 if abs(dx) > 5.4 else 0)
            c.px(x, y, l)
    cage(c, 'bronze'); return c


def lamp_medusa():
    """a jellyfish that moved in"""
    c = Canvas('lampsea', 2.5); c.soft = True
    for y in range(16):
        for x in range(16):
            r = math.hypot(x - 7.5, y - 6.5)
            c.px(x, y, 3.4 if r < 5 else 2.6 if r < 7 else 1.8)
    c.stamp('''
...5555...
..566655..
.56665554.
.56655544.
5665555444
5555544443
.4.44.44.4
.5..4.4..4
.5.4..4.4.
..5.4..4.4
..4..4.4..
.4..4...4.''', 3, 2, mat='lampcream')
    for x, y in ((6, 6), (9, 6)): c.px(x, y, 3, 'saltrose')
    cage(c, 'verdi'); return c


def lamp(S, id, pl, en, t, light):
    el = [{'from': [0, 0, 0], 'to': [16, 16, 16], 'light_emission': 15, 'faces': {f: {'texture': '#all', 'cullface': f} for f in ('down', 'up', 'north', 'south', 'west', 'east')}}]
    S.model(id, 'block', {'particle': t, 'all': t}, el)
    S.state(id, {'variants': {'': {'model': NS + id}}}); S.item(id, NS + id)
    S.block(id, 'cube', pl, en, sound='glass', hardness=.5, light=light)


def build(S):
    n = lambda i: f'_{i}' if i else ''
    T = lambda name, cs: [S.texture(name + n(i), c) for i, c in enumerate(cs)]
    S.cur = 'harbour'
    S.pillar('rope_block', 'Sterta liny', 'Stacked Rope', T('rope_block', [coil_side(i) for i in range(2)]), [S.texture('rope_block_top', coil_top())], sound='wool', hardness=.8)
    S.cube('net_bale', 'Bela sieci', 'Net Bale', T('net_bale', [bale(i) for i in range(3)]), sound='wool', hardness=.8)
    S.pane('fishing_net', 'Rozwieszona sieć', 'Hanging Net', S.texture('fishing_net', hanging_net()), NS + 'rope_lashing', translucent=False, sound='wool', hardness=.5, render='cutout')
    st = T('cask', [staves(i) for i in range(2)]); lt = S.texture('cask_lid', lid('lid'))
    S.pillar('cask', 'Beczka', 'Cask', st, [lt], sound='wood')
    S.cube('cask_salt', 'Beczka soli', 'Salt Cask', [{'side': s, 'top': S.texture('cask_salt', lid('salt')) if not i else NS + 'cask_salt', 'bottom': lt} for i, s in enumerate(st)], model='cube_bottom_top', sound='wood')
    S.cube('cask_herring', 'Beczka śledzi', 'Herring Cask', [{'side': s, 'top': S.texture('cask_herring', lid('herring')) if not i else NS + 'cask_herring', 'bottom': lt} for i, s in enumerate(st)], model='cube_bottom_top', sound='wood')
    lamp(S, 'lamp_seafoam', 'Lampa z butelkowego szkła', 'Seafoam Lamp', S.texture('lamp_seafoam', lamp_bullseye()), 14)
    lamp(S, 'lamp_lens', 'Soczewka latarni', 'Lighthouse Lens Lamp', S.texture('lamp_lens', lamp_lens()), 15)
    lamp(S, 'lamp_medusa', 'Lampa z meduzą', 'Jellyfish Lamp', S.texture('lamp_medusa', lamp_medusa()), 12)
