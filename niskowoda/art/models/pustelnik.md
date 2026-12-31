# pustelnik (boss)

The hermit crab that wears the cathedral tower. About 9.4 blocks wide, 10 high (10.7 with the stork), reaches 7.5 blocks in front of its origin (crusher claw).
Faces -Z, origin on the ground between the feet, tower axis at z +14 units. Texture 512x512 with glow (only the lamp).
79 bones, 262 cubes (two of them are the hidden rubble), 27 springs.
Scripts: `pustelnik.py` (form, paint, rig), `pustelnik_anim.py` (clips), `pustelnik_lib.py` (masonry, ivy; shared with `pustelnik_kamien`).

## Sockets
| socket | bone | what |
|---|---|---|
| head | head | between the eyes |
| muzzle | claw_r | centre of the crusher, where the rubble sits in `throw` |
| slam | claw_r | fixed finger of the crusher, touches the ground at the hit of `attack` |
| chest | body | below the chin |
| overhead | body | above the mitre (not above the tower) |
| tower_bell | bell | lip of the real bell, use for sound and rings |
| lamp | lantern | centre of the light |
| feet | root | origin |

## State bones
- `light`: glowing glass of the lamp. Clips scale it (death: goes out at 2.62 s, spawn: flickers on at 1.06 s). Code may hide it.
- `rubble`: stone in the crusher. `idle` keeps it at scale 0, only `throw` shows it (0.43 to 1.20 s). No code needed.
- `stork`, `bell`, `clapper`, `hand_min`, `hand_hour`, `mitre`, `banner1..3`: free for code, they have their own tracks.

## Clips
| clip | length | key times |
|---|---|---|
| idle L | 6.0 | breathes, chews, looks around, the clock hand tries to move on and falls back, the stork clatters |
| run L | 1.16 | stride 3.2 blocks, two tripods, marks `step` |
| attack | 1.5 | claw up 0.55, **hit 0.90**, the claw lies flat 4.6 to 7.8 blocks ahead, on the middle line |
| attack_2 | 2.3 | winds up to 0.74, tower spins three times, body drops at **hit 1.20**, spin ends 2.02 |
| attack_3 | 1.3 | what `Boss.java` plays now: bucks, stones leave the tower at once, `fire` 0.12 |
| throw | 1.9 | digs in (`grab` 0.46), hauls back, **fire 1.20** from socket `muzzle` |
| roar | 2.4 | crouch 0.34, rears up with open arms, `roar` 0.62 to 1.6, front feet land 1.86 |
| hit | 0.5 | head, tower and arms only, so it may be played while walking |
| stun L | 2.0 | dizzy, tower circles |
| spawn | 2.1 | at 0 only a ruined tower and a dark street lamp stand there; legs break out 0.5 to 1.1, up 1.3, lamp lights 1.06, `roar` 1.42 |
| death | 4.0, holds | left knee 0.62, right 0.98, claw `drop` 1.12, bell `toll` 1.90 and 2.60, `light_out` 2.62, sinks to 3.4; the stork flies off from 0.7 |

All full-body clips key the legs: do not let it walk during `attack` (1.5 s), `attack_2` (2.3 s), `attack_3` (1.3 s), `throw`, `roar`, `spawn`.

## Notes for the code
- The lamp post is balanced in world space by the clips and never sinks into the floor; the same holds for the crusher.
- Extremes: claw 7.8 blocks ahead of the origin, 7 blocks up at the wind-up of `attack`. In `death` the stork flies about 7 blocks up and to the side, then shrinks to nothing.
- `attack_2`: `tower` turns to 1080 degrees and jumps to 0 at 2.02 s (same picture), so the end of the clip never unwinds it. Cutting it off earlier does spin back for 0.1 s.
- Best weak point: the beard and mouth, socket `chest` is behind it; centre (0, 30, -50) units = 1.9 up, 3.1 ahead.
