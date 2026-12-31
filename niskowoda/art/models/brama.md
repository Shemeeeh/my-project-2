# brama (structure, sea gate)

Two leaves of wet harbour timber carry the whole town in bronze: houses, cathedral, lighthouse and crane over three rows of waves. A square moon sleeps
exactly where the leaves meet. It is the lock: it peeks once in every idle, opens both eyes wide when it pushes a stranger away, and stays awake while the gate is open.
The back (its own base) shows the far side of the moon, gears, bolts and the bar.

50 bones, 267 cubes, 1289 faces, texture 512x512 with glow (lighthouse, windows, eyes). 9.1 x 8.5 x 2.3 blocks (w h d). Faces -Z (the enemy).
Fits the hole of the map, 9 x 7 blocks: posts at x 56..72 units, clear way of 7 blocks (x -56..56) between them. The crest stands in front of z -8, so in front of the map lintel, y 112 to 136.

Files: `brama.py` (shape, runs the next one), `brama_clips.py` (clips). Full build about 40 to 80 s.

## Bones for the code

| bone | use |
|---|---|
| `leaf_l`, `leaf_r` | the leaves, pivots at x -56 / +56, z 0. Open = clip `open` with weight 0..1, see below. By hand: `leaf_l` y -100 * open, `leaf_r` y +100 * open. They swing to +Z, into the own base |
| `crack1` | hidden, 75 %: splits and sprung planks on `leaf_l`, a crack in the cheek of the moon |
| `crack2` | hidden, 50 %: the same on `leaf_r`, a crack in the brow |
| `crack3` | hidden, 25 %: broken posts, split lintel, a prop somebody has put under it, rubble. On `root`, it does not turn with the leaves |
| `team_cloth*` | four long banners on the posts, front and back. Dyed by prefix |
| `lid_l`, `lid_r` | eyelids, y scale 1 = shut, .1 = wide open |
| `bar`, `bolt_l/r`, `gear_l/r`, `gear2_l/r` | lock on the back, moved by `open` |
| `scars`, `prop` | children of `crack3`, used by `death` |
| `rubble` | only for `death`, scaled to 0 elsewhere |

Springs: `chime_l/r` (small bells under the lintel), `ring_l/r` (fish door knockers), banners.

## Sockets

`muzzle` (the moon), `head`, `chest`, `overhead`, `feet`.

## Clips

| clip | length | key times |
|---|---|---|
| `idle`, `run` | 8.0 L | sea on rails, ship rolls, gears tick at 1, 3, 5, 7, one eye peeks 1.9 to 4.2, fish leaps 4.9 to 5.85 |
| `open` | 4.0 L | holds the finished open pose: leaves 100 degrees, bar 26 units aside, bolts up, moon awake, blinks at 3.0. Use it as a layer with weight = how far open |
| `attack`, `attack_2` | 0.9 | **push .05**, slam .12. Eyes fly open, sea jumps |
| `hit` | 0.5 | |
| `death` | 3.2, holds | crack .06, **break .36**, impact 1.30, 1.52, dust 1.5, impact 1.95, sleep 2.9 (the moon shuts its eyes for good). Ends 2 blocks high, leaves lie up to 7.3 blocks behind the gate |
| `spawn` | 2.0 | slam .86 (lintel), 1.42 (leaves). Parts start under the ground |
