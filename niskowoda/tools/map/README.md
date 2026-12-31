# nkmap: how the Niskowoda arena is built

The arena is a Python program. `zones/*.py` write blocks into a numpy world, `build.py` mirrors it and writes
`src/main/resources/data/niskowoda/arena/{arena.bin.gz, markers.json, layout_extra.json}`. Never edit those by hand.
Needs python3 with numpy, scipy and Pillow, and gcc (compiled once into `~/.cache/nkmap`).

The greybox is final in **layout and collision** and a placeholder in **look**. Your job in a zone is the look.

## Working on one zone (several people at once)

```
cd niskowoda
python3 tools/map/build.py --mine rynek                       # 5 s, whole map, private file /tmp/nk/map/rynek.bin.gz
python3 tools/map/render.py persp rynek_pond rynek_plaza --arena /tmp/nk/map/rynek.bin.gz --out /tmp/you
python3 tools/map/render.py persp --cam=-60,66.4,-10 --at=-34,65,2 --arena ... --out /tmp/you     # any view; note the "="
python3 tools/map/validate.py --quick --arena /tmp/nk/map/rynek.bin.gz --out /tmp/you             # 6 s, must end with OK
```

* Edit only your `zones/<zone>.py`. Shared parts go into `nkmap/parts.py`; do not import one zone from another.
* With `--mine` your own errors stop the build; a zone somebody else broke is replaced by its last version that worked.
* The shipped files are written by plain `python3 tools/map/build.py` followed by `validate.py` (all checks). Leave that
  to whoever integrates, who also runs `python3 tools/map/minimap.py` (HUD minimap from `layout_baseline.npz` and `nkmap/layout.py`).
* Compared with the real game the previews match in shape and texture. Not in: sky (orange horizon, lilac above), the crypt
  (clearly brighter in the game), water in channels and pools (previews show them empty), large props (previews cut them at 16 px).
* `parts.way_marks` puts the round wave mosaic at both mouths of a way that leads through a wall or under a lane. New way: new mark.
* `render.py sheet` = contact sheet of all cameras in 5 s; `top 62` = map cut at y 62; `section -50` = cut at x -50,
  `section z=44` = along the canal. Add cameras in `nkmap/cameras.py`. Look at your zone at player height first.

## A zone module

```python
from nkmap import Fam, Mix, Grad, noise
from nkmap.layout import *            # every shared coordinate and floor height
from nkmap.palette import P           # named materials
from nkmap.parts import crates, parapet, ruin, rail

NAME, ORDER = 'rynek', 40
BOUNDS = (-99, 61, -36, -1, 111, 30)  # inclusive x0 y0 z0 x1 y1 z1, or a list of boxes; writes outside are dropped
ASYMMETRIC = []                       # optional boxes (both halves) where decorate() may change collision. Keep empty.

def build(w, rng):    ...             # west half and centre: x -168..-1
def decorate(w, rng): ...             # after mirroring, both halves, for what must not repeat: signs, moss, banners
```

* The east half is the mirror `x -> -1-x`, with facings, stair shapes, hinges and rotations flipped. Whatever touches
  x = -1 meets its twin at x = 0, so odd-width centre pieces are impossible: make them 2, 4, 6 ... wide.
* `decorate` may not change what blocks a player or a shot. Such writes are undone and reported.
* Zones run in ORDER; a later zone overwrites an earlier one, so carve neighbours only inside your bounds.
* Fences, panes, walls and stair corners connect by themselves after everything ran. Do not set `shape=`, `north=` ...
  unless you want to lock it.
* Everything is deterministic: use `rng` or `noise`, never `random`.

| zone | ORDER | bounds (x0 y0 z0 .. x1 y1 z1, west half) | what |
|---|---|---|---|
| fala | 0 | -168 32 -120 .. -1 143 119 | halted wave, seabed; scenery outside the play box |
| ground | 10 | -146 32 -63 .. -1 143 73 | raw masses, lids of barrier blocks, biomes. Level designer only |
| krypta | 20 | -84 40 -36 .. -1 63 30; -54 44 -53 .. -21 75 -36; -73 47 28 .. -67 63 31 | crypt hall, west chamber, both entrances |
| falochron | 30 | -99 58 -77 .. -1 111 -30; -99 33 -77 .. -1 57 -62 | north lane, lower shelf, the foot in the sea |
| rynek | 40 | -99 61 -36 .. -1 111 30 | market, houses, pond, camps, city wall |
| kanal | 50 | -99 57 17 .. -1 111 73; -10 72 60 .. -1 111 85 | south lane, house fronts, slides, gangway, wreck |
| katedra | 60 | -26 57 -37 .. -1 111 37 | cathedral arena, grand stair north, boss ramp south |
| baza | 70 | -146 57 -62 .. -100 143 62 | bell foundry, spawn room, gate yards |

Floors (feet height): Falochron 76, shelf 68, market 64, canal 58, crypt 48, base 66, spawn room 71, galleries 63 and 67,
wreck deck 76. "Feet 76" means the solid block is at y 75.

## Rules that keep the map playable

`validate.py` checks most of these; fix every FAIL, read every WARN.

1. **Walkable space is frozen.** `layout_baseline.npz` remembers it; more than 3 % change is reported with coordinates.
   Freely add detail on walls, under ceilings above 5 blocks, on roofs, behind parapets, in floors (same height).
2. **Cover is 1.5 high, or 3 and more.** Nothing between 0.5 and 1.0 that looks like cover, no 2-high boxes in a lane
   (players see over them, small heroes do not). Half slabs, carpets and flowers must read as floor.
3. **Tunnels stay 5 wide and 5 high**, main routes 5 high. Hanging things end 5 above the floor.
4. Lane floors are flat and quiet: no steps higher than 1, no loose props on the minion tracks
   (`render.py top --marks` draws them).
5. Free air for the buildings (`markers.json`, `structures`): keep 9 x 7 in the gates and the listed volumes empty.
6. Sight lines: median longest view 34-50 on Falochron, 20-30 in the canal. Do not open windows in the lane blockers.
7. Light level 7 or more wherever people walk. Lamps sit at 3 up a wall or higher.
8. The middle of Falochron (x -7..6, z -48..-37) is also the hero select stage: flat, empty, 5 high.

## Look

* **One idea per zone.** Falochron: pale salt stone, patina, sun, wind. Kanal: wet brick, algae, warm lamps. Rynek and
  cathedral: grey stone, mosaic, bronze. Krypta: cold, blue-green light. Base: dark stone, bronze, ember.
* **Floors are calm, walls carry detail, detail grows upwards.** Fighters are 2 blocks high; the band from 0 to 3
  above a lane floor is where they are read, so keep contrast low there: 2-3 close tones, blobs of 6 or more blocks.
  Leave rest areas; put clusters of detail at landmarks, corners and door frames, about one third of the surface.
* Reserve saturated blue and red for the teams, bright amber for pick-ups. Mark geysers, slides and drops with the
  patina green used in the greybox: players learn it as "shortcut".
* Use `Mix(..., scale)` (blobs), not per-block noise. Use `Grad` from wet at the bottom to dry at the top.
* Depth: pull pilasters, cornices and window frames 1 out, push windows 1 in. Break long roof lines.
* Weathering in this order: `cracks`, `moss`, `recolor` for stairs and slabs, `chip` only above 4 blocks
  (it removes blocks and changes collision), then `hang` and `scatter`.
* Performance: hidden blocks are free, visible faces cost. Budget: 4000 visible faces per 16^3 section on average
  (validate prints it). Avoid whole walls of leaves, panes, fences and other see-through blocks.

## Brushes (`w.` methods; every place that takes a block also takes a paint)

Paints: `'stone_bricks'`, `'oak_stairs[facing=east]'`, `{'a': 5, 'b': 1}` per-block random, `Mix({...}, scale, seed)` blobs,
`Grad([a, b, c], from, to, 'y', wobble, scale, seed)`, `By(fn(x,y,z) -> index, [...])`, `'air'`.
Families: `Fam(block, slab, stairs, wall, fence, sub=)` or `Fam('stone_bricks')`, which finds the members itself.
`where=` limits any brush: `'air' 'solid' 'open' 'full'`, a name or pattern `'*_bricks'`, `'!air'`, a list, or `fn(X,Y,Z)`.

| group | methods |
|---|---|
| boxes | `set(x,y,z,b)` `fill(x0,y0,z0,x1,y1,z1,b)` `clear(box)` `walls` `hollow` `edges_of` |
| free form | `put(box, fn(X,Y,Z) -> mask, b)`: everything else is built on it |
| round | `cylinder(cx,cz,y0,y1,r,b,t=)` `disc` `sphere` `ellipsoid` `dome` `cone` |
| curves | `curve(points,b,r,r_end)` `line` `rope(p0,p1,b,sag)` `World.catmull(points)` |
| arches | `tunnel(x0,z0,x1,z1,y0,spring,axis,style,rise,b,band)` `vault(...)` `arch_rib(...)`; styles round, pointed, segment, flat |
| walkable | `ramp([(x,z,feet),...],width,mat)` `surface(x0,z0,x1,z1,fn,mat)` `stairs(x,feet,z,dir,width,steps,mat)` `spiral(...)` |
| roofs, ground | `gable` `hip` `terrain` `rubble` |
| change | `replace(box,from,to)` `recolor(box,{'stone_brick':'niskowoda:x'})` keeps shapes; `cracks` `moss` `chip` |
| dressing | `scatter(box,b,density)` on floors, `hang(box,b,density,length)` from ceilings, `prop(x,y,z,name,facing=)`, `fence_line` |
| ask | `get(x,y,z)` `region(box)` `solid(box)` `top(x0,z0,x1,z1)` `exposed(box, 'top'/'side'/'edge')` |

`noise.fbm(x,y,z,scale,octaves,seed)`, `noise.ridge`, `noise.value`, `noise.white`, `noise.cells` return 0..1 arrays.

Custom blocks and props: as soon as an id is in `data/niskowoda/blocks.json` or `props.json`, `'niskowoda:<id>[props]'` works everywhere, with its
shape, light, model and texture in the previews. Until then it is drawn as a plain cube and the build names it.
List them: `python3 -c "import sys; sys.path.insert(0, 'tools/map'); from nkmap.states import db; print(sorted(db.custom))"`.
To swap a material in all zones, change `nkmap/palette.py`. Biomes are per column: `niskowoda:port` (default), `:kanal`,
`:morze`; `:krypta` cannot be used by columns, because the market lies above the crypt.

## validate.py

Player flood fill (0.8 wide, 2.4 high, step 1, jump 1, free fall): key places reachable, no traps, spawn room one-way, no
way out; a 1.4 x 3 hero reaches everything; minion tracks walkable in three files; manta flights and geyser arcs free;
crab routes; ceilings, light, cover heights, sight lines, walking distances, faces per section. Writes `map_reach.png`.
`--save-baseline` freezes the walkable layout: level designer only. `dev/sight.py falochron 55` lists the longest views.

## markers.json (read by `niskowoda.match.Arena`)

Positions are `[x, y, z]` in world coordinates at feet height. Yaw is Minecraft's: 0 south, 90 west, -90 east. Team `a` is west,
`b` east. Lane 0 is Falochron, 1 Kanal. Made by `nkmap/markers.py` from `layout.py`; heights are snapped to the built floor.

| key | content |
|---|---|
| `spawns` | `{a: [4 points], b: [4]}` |
| `fountain` | `{a, b, radius}` |
| `structures` | `[{type: LAMP_SMALL, LAMP_BIG, CRANE_SMALL, CRANE_BIG, GATE or BELL, team, lane, pos, yaw}]`, lane -1 for the bell |
| `lanes` | two polylines west to east, bell to bell, points at most 5 apart |
| `camps` | `[{type: dzwoniak or meduza, pos}]` |
| `shops` | `[{team: a, b or n, pos}]` |
| `boss`, `altars` | start of the crab; two altars |
| `snail` | `{a: path, b: path}` from the shared start to each team's pond |
| `mantas` | `{a0, a1, b0, b1}` flight polylines from the dock to the own small building |
| `links` | `[{type: geyser, slide or drop, a, b}]` one-way shortcuts for bots |
| `areas` | `[{id, zone, box}]`, the first box that contains a point wins |
| `lobby` | `{camera, look}` hero select; `look` is where the hero's feet stand |

## layout_extra.json (not read by the game yet)

| key | content |
|---|---|
| `kill_y`, `playable` | below this height you die; box of the playable space |
| `geysers` | `pos`, `radius`, `velocity` (blocks per tick, vanilla player physics without input), `ticks`, `land` |
| `slides` | `points` of the kelp chutes, `width` |
| `gates` | `min`, `max` of the openings per team and lane |
| `snail_ponds`, `snail_start`, `moray_holes`, `boss_tracks` | extra spots; `boss_tracks.north/south.to_lane`, then follow `lanes[0/1]` |
| `minion_offsets` | sideways offsets of the three files that are known to be free |
| `tide_strip`, `flood` | middle strip of the canal; what is under water when the tide comes |
| `intro_spline` | camera flight, `pos` and `look` |
| `ambience` | boxes with fog start and end |
