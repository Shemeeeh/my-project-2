# dzwon (structure, the Great Bell)

The heart of a base. Four waves of stone stopped in the moment they broke and hold the bell between their crests. Twelve cast pictures tell what happened here, one side of the
bell is one chapter: NISKOWODA (front, the town), DOM CZUWA (its right, the sea people), DZWON GRA (back, the bell and its ringers), MORZE SPI (its left, the wave).
The clapper is a glowing heart. A gull, a hermit crab in a hand bell and gifts of the town live on the steps.

65 bones, 508 cubes, 2416 faces, texture 512x512 with glow (heart, ripples). 7.8 x 10.3 x 7.8 blocks (w h d) with the outer crests, feet 7 x 7. Faces -Z.
The crown of the waves is at y 138, above it only the chain: it ends at y 160 units (10 blocks) and meets the copper chain of the map.

Files: `dzwon.py` (shape, runs the next one), `dzwon_clips.py` (clips). Full build about 40 to 110 s.

## Bones for the code

| bone | use |
|---|---|
| `quarter1` .. `quarter4` | the four sides of the shell: 1 front (-Z), 2 its right (+X), 3 its left (-X), 4 back (+Z). Hide 1, 2, 3 one after another. Torn edges and the dark inside are already there. Never hide 4: `death` needs it |
| `crack1`, `crack2`, `crack3` | hidden. Cracks in the waves and the fallen quarter of the same number, lying in front of the steps (up to 7.2 blocks from the middle, no collision) |
| `heart` | the heart on the clapper, beats every 2 s in `idle` |
| `clapper` | spring. It hits the lip by itself when `bell` swings |
| `bell` | everything that hangs, pivot y 117. `ring` and `hoist` stay still |
| `team_cloth*` | four banners on the outer crests. Dyed by prefix |
| `gull`, `crab`, `water`, `ripple` | small life, driven by the clips |
| `rubble` | only for `death`, scaled to 0 elsewhere |

How a quarter breaks: on break number N play `crack_N` and show `crackN` in the same tick. Hide `quarterN` between 1.65 s and 2.6 s after that (the clip keeps it at scale 0 then).
Hide it earlier and the fall is not seen, later and it jumps back up. A player who joins late only needs `crackN` shown and `quarterN` hidden.

## Sockets

`muzzle` (front lip), `heart`, `head`, `chest`, `overhead`, `feet`.

## Clips

| clip | length | key times |
|---|---|---|
| `idle`, `run` | 8.0 L | slow sway, heart beats at 0, 2, 4, 6, crab walks 1.0 to 2.9 and back 4.6 to 6.5 |
| `attack`, `attack_2` | 3.0 | rings. The heart hits the lip at **.87**, 1.36, 2.05 (marks `ring`, measured with the spring) |
| `hit` | 0.5 | |
| `crack` | 2.4 | break .05. The lurch alone, nothing falls |
| `crack_1`, `crack_2`, `crack_3` | 2.6 | break .05, impact .72 (lip), .95 (pictures), 1.6 the shards of `crackN` take over |
| `death` | 3.2, holds | break .05, chain .34, ring .74 (falls into the basin), impact 1.50 (rolls on its back), 1.62, 1.88 (waves), dust 1.7, last_beat 2.45. Works with quarters hidden or not |
| `spawn` | 2.6 | waves rise 0 to 1.2, the hoist pulls the bell out of the basin .9 to 1.8, ring 2.05. Parts start under the ground |
