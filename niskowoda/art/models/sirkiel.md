# sirkiel (hero)

A navigator's dividers with a face: a Greek lambda, no arms, no torso, you see (and shoot) through between the legs. His LEFT leg (+X in files, screen right from the front) is the needle, the RIGHT one the graphite. The right leg stands one degree too wide on purpose.

| | |
|---|---|
| Size | 1.65 x 3.58 x 1.01 blocks with the knob, hinge at 2.4, eyes at 3.1. Collision 0.8 x 2.7 |
| Weak point | the head: sphere at y 3.08, radius 0.36 |
| Cost | 46 bones, 151 cubes, texture 128x64, one glowing line (0.2 %), translucent pass only for the monocle |
| `stride` | 3.6 blocks per `run` loop, so 0.72 s at 5 blocks/s |
| Look | `head` yaw 0.7 pitch 0.6, `stem` yaw 0.2 pitch 0.15 |
| Springs | monocle chain `link1-5`, ribbon `tail_a1-5`, `tail_b1-4` |
| Sockets | `muzzle` tip of the graphite, `needle` tip of the needle, `head` `chest` (hinge) `overhead` `feet` |

Bone chain of a leg: `leg_x` (clips) > `snap_x` (code or clip) > `shin_x` > `flex_x` (knee, code or clip); on the right leg then `holder_r` > `lead`. `root` > `body` (lean, recoil) > `sway` (bob of the walk) > `hips` > legs, `yoke`, `screw`, `neck` > `stem` > `collar` + `head`.

| State bone | Meaning | Range |
|---|---|---|
| `snap_l`, `snap_r` | opens the legs, rotation Z, mirrored | -14..+10 degrees over the clip `charge`, -5..+8 over the walk |
| `flex_l`, `flex_r` | stretches the knees, rotation Z, mirrored | 0..38 degrees over `charge` |
| `body` | code sinks it so that the points stay on the floor (`SirkielClient.height`) | -12..+4 units |
| `screw` | wing nut on the hinge | any angle, Z |
| `pointer` | hand on the protractor | -82 (36 blocks) .. +82 (8 blocks), Z |
| `holder_r`, `lead` | used up graphite: `holder_r` down and `lead` up by the same amount | 0..3.4 units |
| `tick_glow` | the one lit line of the scale, hidden by default | shown 9 ticks after an exact hit |
| `eye_l` `eye_r` `lid_l` `brow` `caliper_l` `caliper_r` `monocle` `knob` | face, driven by the clips | |

| Clip | Length | Key moments |
|---|---|---|
| `idle` L | 5.0 | head moves in exact little jumps |
| `run` `run_back` `strafe_l` `strafe_r` L | 0.72 | swings one leg around the other, `step` 0.0 and 0.36 |
| `crossing` L | 1.0 | leg folded up high over an obstacle, `step` 0.0 and 0.5 |
| `air` L, `land`, `dodge` | 1.0, 0.4, 0.5 | |
| `charge` L | 1.2 | bent knees, leans in; the code adds the opening on top |
| `primary` | 0.35 | snaps shut and recoils, `fire` 0.05 |
| `secondary` | 0.30 | tightens the screw, `lock` 0.14 |
| `reload` | 1.8 | `click` 0.55 0.95 1.35, `done` 1.57 |
| `a1` | 0.6 | half turn: `plant` 0.13, `hit` 0.34, `release` 0.48. The code turns `root` so that the needle leg points at the needle |
| `a2` | 0.8 | bows and pulls the cord out: `fire` 0.45, `drawn` 0.62 |
| `a3` | 0.6 | kicks the rubber off the graphite leg, `fire` 0.24 |
| `ult` | 1.8 | turns on the needle faster and faster: `start` 0.2, `hit` 1.2, then dead still |
| `hit`, `stun` L, `spawn` | 0.34, 1.6, 1.4 | `spawn`: drops point first, `hit` 0.2, `open` 0.95 |
| `death` | 2.4, holds | `unscrew` 0.42, falls flat apart 1.02 |
| `select` L | 7.0 | the monocle slips off, `twang` 3.42 |
| `victory` L, `emote` | 4.2, 4.0 | clicks his heels and bows; steps out a square, `corner` x4 |

## Extra models

| Id | Size | Pivot, clips, use |
|---|---|---|
| `sirkiel_gumka` | 10 units, two-tone rubber with a paper sleeve and a bite | centre; `idle` L tumbling, `rub` L 0.4; drawn at 1.4 in flight and 1.5 while rubbing |
| `sirkiel_grafit` | 5 units, splinter of lead, point to -Z | centre; `idle` L; debris of every shot |
| `sirkiel_szpilka` | 14 units high, brass map pin through a scrap of chart with a paper tag | on the ground; `spawn` 0.45, `idle` L 2.4, spring `tag`, socket `line` at y 10.4 |
