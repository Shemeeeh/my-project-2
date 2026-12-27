# nk, the Niskowoda model kit

One python script per creature. It builds the model, paints the texture, animates, and writes the files the game loads.
`docs/DEV.md` is the contract, this is the how. Worked example: `art/models/_example_crab.py`. All materials: `tools/nk/materials.png`
(look at it before you choose; regenerate with `python3 -m nk.catalogue`).

```
cd niskowoda
python3 art/models/hopsa.py                      # builds and writes the files (1-3 s)
cd tools
python3 -m nk.check hopsa                        # finds mistakes, 0 errors before you hand over
python3 -m nk.preview hopsa                      # art/preview/hopsa_sheet.png  (open it with Read, every time)
python3 -m nk.preview hopsa --clip run           # 10 frames, 3/4 view + side view
python3 -m nk.preview hopsa --at primary:0.22    # one moment, four large views
python3 -m nk.preview hopsa --clips              # every clip in small frames
python3 -m nk.preview hopsa --face head          # close-up of a bone and its children
python3 -m nk.preview hopsa --texture            # texture at 6x        (more: --yaw --pitch --look Y,P --frames N --dark --show x)
```
Sheets are drawn from the written files with simulated springs, so what you see is what the game gets.
Ids starting with `_` are experiments: they go to `art/preview/_assets`, never into the mod.

## 1. What separates outstanding from mediocre

1. **Silhouette first.** Block in 8-15 plain cubes, look only at the black silhouettes and the 40-block crops. If you cannot name the
   hero from them, no texture will save it. Put holes and gaps in the outline (between arm and body, under a bucket handle).
2. **Big, medium, small.** One dominant mass, two or three medium ones, then small detail in *few* places. Even spacing and even sizes look generated.
3. **Asymmetry.** Tilt the head, lower one shoulder, one lazy eyelid, different pockets, one patch. Mirror limbs, then break one of them.
4. **Layer and tilt.** Cloth, plates, hair and brows are extra cubes 0.25-1 unit proud of the form, turned 3-12 degrees. The tilted plane
   catches another light than its neighbour; that is where the richness comes from. Never leave a bare 8x8x8 head.
5. **No naked boxes.** Big forms are 2-3 overlapping cubes (`soft`), limbs change thickness, cylinders are `cylinder`/`ring`, ends taper (`taper`).
6. **The face carries the character.** Eyes big and set by hand with pixel art, brows and lids as own bones, a nose or muzzle that sticks out. A face must read at 10 blocks.
7. **Restrained palette.** 3 main ramps + 1 accent (under 5 %). Large quiet areas next to small busy ones. Leave the biggest plane calm.
8. **Value plan.** Squint at the "unlit" crop: head or chest lightest, feet darkest, the hero lighter or darker than the ground (L 0.60), never the same.
9. **Animation is weight.** Anticipate, move fast, overshoot, settle. Hips lead, chest follows, head and hands last, springs do the rest.

## 2. Steps for a hero

1. Read the hero's section in `docs/POSTACIE.md`. Write down height, silhouette sentence, the 3 ramps, what must be visible in play (ammo, state).
2. Skeleton: `root > hips/body > torso > head`, limbs `thigh_l shin_l foot_l`, `arm_l fore_l hand_l`. Pivots exactly at joints.
3. Blockout with `mat.plain`. Preview. Fix silhouettes until front, side and back are all readable.
4. Second pass: layers, face, hands, prop. 90-135 cubes in total. Preview `--face head` often.
5. Materials, then decals (`below` for dirt, `line` for cracks, `band` for trims), then hand pixel art for eyes, motifs, wear.
6. Springs, sockets (`muzzle head chest overhead feet`), `look`, `foot`, `aim`, `hide`.
7. `idle` and `run` first, preview both. Then the attacks, then the rest. `select` is your showcase, give it real acting.
8. `nk.check` clean, sheet honestly 8/10 or better. Compare with the example crab.

## 3. Building

Units: 16 = 1 block, 1 unit = 1 texel. +Y up, the model faces **-Z**, **+X is its right hand** (so `_l` parts have negative x).
All coordinates are model space *before* any bone rotation, as in Blockbench. Rotations are degrees, matrix `Rz*Ry*Rx`, right handed:

| rotation | a hanging limb or tail | an upright neck, head, ear |
|---|---|---|
| +x | swings forward | tips backwards (looks up) |
| +z | swings to its right (+x) | tips to its left (-x) |
| +y | turns to its left | turns to its left |

```python
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
from nk import *

m = Model('hopsa', stride=1.6)                 # tex='auto' picks the smallest power of two; tex=(128,128) forces a size
root = m.bone('root')
body = root.bone('body', (0, 8, 0), rot=(5, 0, 0))              # name, pivot, bind rotation; tone=-0.05 darkens a whole bone
c = body.cube((-4, 8, -3), (8, 9, 6), fur, rot=(0, 0, 4), inflate=.25, drop='down')   # lowest corner, size, material
body.box((0, 12, 0), (4, 4, 4), fur)                            # from the centre
body.cube(..., faces={'up': moss, 'ns': cloth}, tone=.06)       # material per face; face sets: north south east west up down sides ends ns ew all
```
Cube options: `rot`, `pivot` (default its centre), `inflate`, `drop` / `only` faces, `faces`, `tone`, `seed` (another roll of the pattern), `like=other_cube`
(reuse its painted faces, `mirror=True` flips them), `solid=False` (casts no occlusion). Sizes such as 0.5 or 2.5 are fine: the face shows a cut texel, never a stretched one.
Faces buried in a neighbour of the same bone are dropped, identical pictures share texture space, and when two cubes share a plane the later one grows by 0.02 so nothing flickers.

Shapes (methods of a bone, all return cubes):

| call | use |
|---|---|
| `soft(frm, size, mat, r=1, axes='y')` | box with stepped corners, `axes='xyz'` for round heads and bodies |
| `limb(a, b, thick, mat, grow=.3, roll=0)` | box between two points: arms, legs, handles, poles. No angles to compute |
| `cylinder(center, radius, height, mat, sides=8, axis='y')` | posts, barrels, lids, noses |
| `ring(center, radius, height, thick, mat, sides=8, skip=(2,))` | hollow: buckets, bell lips, collars, gears |
| `taper(frm, size, mat, to=.4, steps=3, axis='y', shift=(.5,0))` | horns, claws, chimneys, tail tips |
| `plane(frm, size_with_one_0, mat)` | card visible from both sides: fur fringes, leaves, apron hems, ribbons (use materials with `ragged=`) |
| `chain('ear_l', 5, start, seg, mat, axis='y', first=(..), curve=(..), spring={..})` | bones `ear_l1..5` in a row; `seg`, `mat`, `curve` may be functions of i |
| `at(point)` | where a typed point ends up after the bind rotations |

`m.mirror('arm_l')` copies the finished tree to `_r` with springs, feet and sockets. `share=True` (default) reuses the texture; `share=False` paints it anew.
Names decide the pairing: `_l`/`_r` at the end, before a digit or before `_` (`ear_l3`, `arm_l_cuff`).

## 4. Painting

You choose a material and a ramp; light is painted for you: steps of a hue-shifted ramp, gradient over the whole model, key light from the front left,
occlusion between cubes, lit upper edges, dark contact lines. It is all done in *levels* (0 dark .. 1 light) that are cut into ramp steps at the end.

```python
MINT = ramp('#8fd3b6')                                    # options: n=6, dark=.30, light=.17, shift=26, cool=280, warm=92
own  = ramp(['#2b2540', '#4c4a6e', '#7d86a8', '#b9c6d4'])  # or every step by hand, dark to light
MINT.tweak(dl=-.05, dc=.9, dh=10); MINT.mix('#5b4636', .3)  # relatives: use them for second tones and dirt
fur = mat.fur(MINT, second=MINT.tweak(dh=-14), clump=(3, 4), density=.5)
```
Materials: `fur hair skin cloth linen wool leather wood bark driftwood iron brass copper tile brick stone bone paper kelp mud glass ember shell plain rubber rope scales moss flat custom`.
All take `level` (base tone), `detail` (0 = flat pattern), `edge contact ao grad face` (strength of each light part), `flow` (`'-y'` down, `'z'` back), `ragged=3` (torn or tufted free end),
`glow`. Own options are in the class docstrings of `mat.py`: e.g. `wood(plank=4, nails='#555', knots=.3)`, `tile(size=(8,8), motif=[ART, ART2], ink=, ink2=, grout=)`,
`cloth(folds=.6, hem=True, stripes=, patch=)`, `metal: shine, hammered, rivets=True, patina=, patina_share=.25`, `leather(stitch=)`, `glass(alpha=.38)`.
`mat.custom(ramp, fn=lambda t: ...)` runs your own code after the light. `skin` keeps shadows warm; paint cheeks and nose yourself.

**Pixel art on a face** (seen from outside, upright; the texel grid is the face in units):
```python
head_cube.art('north', '''
    .oKK
    .KKK
    .KKg
''', {'K': '#2c1d2b', 'o': '#fffaf0', 'g': '#7a4a63'}, at=(0, 1))     # at: (col,row), negative from the far edge, 'center', ('center', 2)
```
Palette values: `'#hex'` exact colour - `('#aaffee', 'glow')` or `('#aaffee', .5)` exact and glowing - `3` or `-1` step of the ramp underneath - `'+1'`, `'-2'` lighter/darker by steps
(keeps the light: best for wrinkles, cheeks, seams) - `(ramp, '+0')` other ramp, same light - `(ramp, 2)` - `'cut'` hole. `flip=True` mirrors. Dots and unknown letters are skipped.

**Decals** cross cube borders:
```python
m.decal(band('y', 9, 10.5), ramp=RED)                                     # belt. band(axis, lo, hi, tilt=(a, b))
m.decal(line([(3, 20, -4), (2, 16, -4), (4, 13, -4)], .5), level=-.25)    # crack, scar, strap
m.decal(below(6, rough=2), ramp=MINT.mix('#5b4636', .5), bones=['shin_l', 'foot_l'])   # mud with a ragged border
m.decal(ball((0, 22, -5), (3, 2, 2)), ramp=CREAM, rim=-.08)               # belly, cheek, muzzle patch
m.decal(spots(3, .15) & facing((0, 1, 0)), ramp=MOSS)                     # combine with & | -
```
`ramp` keeps the light, `level` shifts it, `color` is exact, `glow`, `cut=True`, `rim`/`halo` shade the inner/outer border. `space='bone'` uses cube coordinates before the bind rotation (hoops on a tilted barrel).
On fur, soft decals follow the tufts by themselves. `m.spotlight(center, radius, .08)` lifts the tone around the face.

Per-texel code: `cube.paint('up', fn)`; `fn(t)` gets a `Tex`: `t.u t.v t.w t.h t.pos t.n t.ao t.border`, `t.grain('y')`, `t.noise(3)`, `t.blobs(4, .2)`,
`t.add(mask, ±level)`, `t.set(mask, ramp=, level=, add=)`, `t.color(mask, '#hex', glow=1)`, `t.cut(mask)`.

Colour rules checked for you: no team colours, no pure black/white, 32-72 colours, glow under 3 %, calm texture.

## 5. Rig

```python
m.spring(['ear_l1', 'ear_l2'], stiffness=60, damping=7, gravity=.2, drag=1, max=45, inertia=1)   # chain(..., spring={...}) does it for a chain
m.socket('muzzle', 'hand_r', (6, 12, -8))      # cube coordinates of that bone
m.look('head', yaw=.7, pitch=.6); m.look('torso', .25, .2)
m.aim('torso'); m.hide('prop_mug'); m.glassy('water')     # glassy = translucent pass
m.foot('foot_l', (-2, 0, 0))                    # sole point, needed by step()/plant() and the slide check
m.floating.add('kite')                          # this bone is meant to hang free
```
Feel: stiffness 30 heavy and slow, 60 ears, 140 twitchy; damping about `sqrt(stiffness)` gives one soft overshoot. Hanging things want gravity 0.3-0.9, standing things 0-0.1. `drag` streams back at speed, `inertia` is the kick from jumps and stops.

## 6. Animation

Values are added to the bind pose. `_l`/`_r` mirroring works for poses and clips. Everything is baked to linear keys.

```python
m.pose('wind', {'torso': (6, 25, 0), 'arm_r': dict(rot=(-50, 0, 20), pos=(0, 0, 1)), 'head': (0, -18, 0)})
m.pose('hit',  {'torso': (-8, -30, 0), 'arm_r': (95, 0, -5), 'head': (0, 20, 0)}, base='wind')
c = m.clip('primary', 0.45)
c.key(.10, 'wind', 'out_cubic').key(.15, 'wind', 'linear', amount=1.08)   # hold, still creeping
c.key(.20, 'hit', 'in_quart').key(.27, 'hit', 'out_quad', amount=.85).key(.45, 'rest', 'in_out_sine')
c.mark('fire', .20)                                     # goes to the file's timeline
```
`ease` says how the motion **arrives** at that key: `smooth` (default, flat at extremes), `catmullrom`, `linear`, `hold` (jump), `moving_hold`, `anticipate`, `settle`,
and `in_ out_ in_out_` + `sine quad cubic quart expo circ back elastic bounce`. One-shots start from rest unless keyed at 0; loops close by themselves (key 0, leave the end free).

| call | |
|---|---|
| `c.key(t, pose, ease, amount=1, mirror=False, only=[..])` | pose name, Pose or dict; `'rest'` returns all bones keyed so far |
| `c.rot/pos/scale(bone, {t: (x,y,z)} or [(t, v, ease)])` | single bone tracks |
| `c.squash(bone, {t: .7}, axis='y')` | squash and stretch, volume kept |
| `c.sway(bone, 'x', amp, period, phase=.25, bias=0, channel='rot', sharp=0)` | additive sine; phase in turns; snaps to the loop |
| `c.chain([bones], 'z', amp, period, lag=.08, grow=1.1)` | the same wave running down a chain |
| `c.follow('head', 'torso', lag=.06, amount=-.5)` | overlapping action |
| `c.shake(bone, (0,0,6), freq=12, start=.4)` | decaying rattle after an impact |
| `c.step(['thigh_l','shin_l','foot_l'], phase=0, duty=.38, lift=5, direction='forward')` | one leg of a gait, IK, foot never slides |
| `c.plant([...])` | foot stays nailed while the body moves (idle, wind-ups) |
| `m.clip_from('run_back', 'run', reverse=True)`, `m.clip_from('strafe_r', 'strafe_l', mirror=True)` | derived clips, you may add layers on top |

Gaits: key and sway the body first, then `step` every leg (it compensates hips and bob). Phase 0 / .5 for bipeds. duty .6 walk, .35-.45 run. If the check says a leg is too short: lower the
hips (`sway(... bias=-1)`), the duty, or use `cycles=2` (two shorter steps per loop: right for strafes and short legs). `bend=(15,-30)` picks the knee direction (birds `(-20, 40)`),
`axes=['xz','x']` the joints' axes. Legs without joints: `mode='slide'` with a single bone. Hoppers have no gait: key the arc on `root`/`body` position and leave `m.foot` out.

Layers: locomotion is the base, an action replaces only the bones it keys. So `primary secondary reload` must not touch legs; `ult`, `dodge`, `stun`, `death` key everything they need.
Speed guide: hits land 0.12-0.25 s after the start, recovery is twice the strike, idles 3-5 s with two unequal beats, `run` loop length = stride / hero speed (1.6 / 5.4 = 0.30 s per loop; choose `stride` for two real steps, usually 2-3 blocks).

## 7. Common mistakes

- Texture detail everywhere. Set `detail=.5` on the largest parts, keep one busy area.
- Everything axis-aligned. Give every bone and layer a small bind rotation.
- Contact stripes on stacked thin cubes: few tall tiers read better than many flat ones.
- Eyes hidden under hair or lids: look at `--face head` and the 25-block crop.
- Parts that float when they rotate: overlap joints by 0.5-1 unit (`limb(grow=)`, `chain(overlap=)`).
- Cream or skin going grey: raise the material's `level`, do not lighten the ramp's shadows by hand.
- Blinking: hinge the lid bone at the top of the eye and scale it down over the eye; a moving lid uncovers the skull.
- Too much glow. One small thing glows, the rest is light painted with ramps.
- Attack poses that differ by 15 degrees. Push extremes to 40-90, players see them for 0.1 s.

## 8. For the engine (Java): exact rules

Everything below is implemented in `runtime.py`; `Rig.quads`, `Rig.world` and `Spring.step` are the reference.

**Unflip on load** (file -> kit): `x' = -(origin.x + size.x)`, `pivot.x' = -pivot.x`, rotations `(-x, -y, z)`, animated rotation `(-x, -y, z)`, animated position `(-x, y, z)`. Sockets, `dir` and `len` in rig.json are already in kit axes.
`inflate` grows the box on all sides; `uv_size` already includes it.

**Faces.** Names are kit directions (east = +X, north = -Z = the front). Corners from outside, u to the right, v down. `up` and `down` are stored turned by 180 degrees: first do `u += w; v += h; w = -w; h = -h`.
A negative width means a mirrored face.

| face | corner u=0 v=0 | u runs | v runs |
|---|---|---|---|
| north | maxX maxY minZ | -X | -Y |
| south | minX maxY maxZ | +X | -Y |
| east | maxX maxY maxZ | -Z | -Y |
| west | minX maxY minZ | +Z | -Y |
| up | minX maxY minZ | +X | +Z |
| down | minX minY maxZ | +X | -Z |

Missing faces are not drawn. Shrink every UV window by 0.01 texel in total to be safe against bleeding. Draw with a **no-cull cutout** render type (flat cards have one face and are seen from both sides; alpha is 0 or 255 outside translucent bones).
Glow texture: same mesh again, full bright, alpha blended.

**Bone matrix** (kit axes): `M = parent * T(pivot + pos) * R(bind + anim) * S(scale) * T(-pivot)`, Euler angles of bind pose, clip and look are **summed per axis**, then `R = Rz * Ry * Rx`. Children inherit scale. A socket is `M * pos`. Vertices are in units, times `scale / 16` gives blocks.
`look`: add `yaw * lookYaw` to y and `pitch * lookPitch` to x, both in degrees and positive = to its left / up (Minecraft's yaw and pitch have the opposite sign).
Keys: linear between neighbours; `lerp_mode: catmullrom` on either end of a segment = uniform Catmull-Rom with end points repeated (the kit writes only linear keys). Loops wrap by `t % length`.
Clips may hold `"timeline": {"0.2": ["fire"]}`.

**Spring maths.** Per spring: offset `th` (rotation vector, radians, bone space) and speed `w`, both start at 0. Constants `G = 157`, `LINEAR = 0.22`, `DRAG = 1.4`. Bones are visited parent first; the parent matrix already contains the parent's spring.

```
F  = rotation of the bone's world matrix WITHOUT its own spring (columns normalised)      world = entity position * 16 / scale + body yaw + model, in units
P  = world position of the bone's pivot
first frame, or |P - P0| > 48 on any axis: F0=F; P0=P; V0=0; O0=0; keep th; done

V  = (P - P0) / dt                      pivot velocity
O  = rotvec(F * F0^T) / dt              angular velocity; rotvec(R): v = (R21-R12, R02-R20, R10-R01) / 2, s = |v|, c = (trace-1) / 2, v / s * atan2(s, c)
dV = clamp(F^T * (V - V0), +-400)       per axis
dO = clamp(F^T * (O - O0), +-40)
n  = max(1, ceil(dt * 60));  h = dt / n
pull = F^T * (0, -G * gravity, 0) - F^T * V * (DRAG * drag)
repeat n times:
    d  = rot(th) * dir                                                   rot = Rodrigues
    w -= dO / n + cross(d, dV) * (LINEAR * inertia / len / n)
    w += h * (-stiffness * th - damping * w + cross(d, pull) / len)
    w  = clamp(w, +-30)
    th += h * w
    a = |th|; if a > max: u = th / a; th = u * max; w -= u * max(0, dot(w, u))
F0=F; P0=P; V0=V; O0=O
bone world matrix = M * T(pivot) * rot(th) * T(-pivot)
```
`max` is in degrees in the file. `dir` is the unit vector from the pivot to the middle of the bone (bone space), `len` the distance in units; both are written by the kit, as is `inertia`. The steps use velocity *changes*, so the result barely depends on the frame rate. Reset `th`, `w` on spawn and teleport.

## 9. Files

`model.py` structure, packing, saving - `paint.py` light, art, decals - `mat.py` materials - `anim.py` clips and IK - `runtime.py` plays the files - `check.py` - `preview.py` - `fast.py` + `_fast.c` (compiled once into `__pycache__`; without a compiler numpy takes over, slower).
`art/preview/_meta/<id>.json` holds notes for the checker only. Limits: 512x512 texels, one texture per model, textures are not animated (use `glow`, scale or `hide` bones instead).
