# kafel (hero)

A tiled stove, eighty years under water and still freezing. The mouth is an oven door, the lids jump like caps, the arms are telescopic stove pipes.

| | |
|---|---|
| Size | body 2 blocks wide and 2.25 high, chimney to 3.3. Collision 1.2 x 2.4. Weak point = the chimney (0.69 left, 2.35 to 3 high, 0.39 back) |
| Cost | 184 cubes, 59 bones, texture 256x256 plus glow (only the fire), 21 springs |
| `stride` | 2.2 blocks per `run` loop. He is walked corner to corner like a wardrobe, never glides |
| Look | `torso` 0.12 / 0.16, `pupil_l` `pupil_r` 0.28 / 0.30 |
| Files | `kafel.py` = model, `kafel_clips_wip.py` = all clips (executed by kafel.py), `kafel_clips_end.py` = last step, arms turn along the shortest arc |

**State bones** (driven in `KafelClient.pose`)

| Bone | Meaning |
|---|---|
| `flame1` `flame2` `flame3` | loaves ready; scale 0.12 = embers, 1 = burning, about 0.35 while the tide drowns the fire |
| `lid1`..`lid4` | stove lids. `lid1` is the popcorn pot, the muzzle is under it; position Y 0..8 and rotation are free |
| `door` | jaw, X rotation 0 (shut) to -80 (wide open) |
| `crown` | the whole cooktop, position Y rattles |
| `cap` | chimney hat, a spring; `chim1`..`chim3` are the crooked pipe |
| `prop_loaf` | loaf on the peel; every clip hides it by scale, only `secondary` and `select` show it |
| `tele_l` `tele_r` | inner pipe between forearm and wrist, set by the clips. Move `hand_*` by code and you must move this too |

**Sockets:** `muzzle` (popcorn pot) `head` `chest` `overhead` `feet` `smoke` (chimney mouth) `seat` (warm bench) `door` (mouth) `peel` (blade of the bread peel).

| Clip | Length | Key moments (s) |
|---|---|---|
| `idle` L | 4.8 | shivers and hugs himself at 2.45 |
| `run` `run_back` `strafe_l` `strafe_r` L | 0.48 | |
| `air` L, `land`, `dodge` | 0.8, 0.45, 0.6 | `land` hit 0.05; `dodge` tips over one corner |
| `charge` L | 2.4 | a low simmer while popcorn heats; `KafelClient.pose` adds the boiling on top (torso, crown, door, chimney shake with the share of the pot) |
| `primary` | 0.98 | `fire` 0.09, `pop` every 0.1 to 0.69, lid back `clack` 0.82 |
| `secondary` | 0.5 | overhead throw with the peel, loaf leaves at 0.195 |
| `reload` | 1.0 | a loaf is done: `ding` 0.04, `clack` 0.72 |
| `a1` | 0.95 | inhales, `fire` 0.48 out of the chimney |
| `a2` | 1.15 | pats the bench 0.29 and 0.5, then beckons |
| `carry` L | 2.4 | somebody sits on top |
| `a3` | 0.95 | `creak` 0.02, door shut `hit` 0.40 |
| `ult` | 2.1 | arms up 0.32, slam `hit` 0.62, dusts the chair from 1.1 |
| `hit` `stun` L | 0.36, 1.6 | |
| `death` | 2.7, holds | `creak` 0.42 0.72, falls 1.4, lids roll `clink` 1.78 |
| `spawn` | 1.9 | assembles from the feet up, fire `ignite` 1.3 |
| `select` L | 7.8 | loaf pops out 1.1, caught 1.48, offers it, sighs 3.6, eats it 5.82, `burp` 6.85 |
| `victory` L, `emote` | 2.0, 3.7 | dance on the beat; big sneeze 1.6, lids rain down |

## Extra models

| Id | Size | Pivot, bones, clips |
|---|---|---|
| `kafel_prazona` | 5 units | centre. `idle` L 0.8 tumbles |
| `kafel_bochenek` | 12 wide, 7 high | centre, foot at -3.4. Bone `para` = steam (translucent). `idle` L 1.6: breathes, steam climbs. Steam rests inside the crust at time 0 |
| `kafel_stol` | 128 x 14 x 22, chair to z +30, candles to 32 high | floor centre. Table along X, the cook stands on +Z |

`kafel_stol`: `chair_glow` is hidden, code shows it when the seat is ready. Sockets `chair` (seat), `zupa` (steam), `chest`, `overhead`. Every dish is a bone `dish_*`, the cat is `kot`.
Clips: `spawn` 1.1 (starts at the moment of impact: dishes and cat in the air, flames light from 0.56), `idle` L 4.8, `hit` 0.32, `death` 1.0 (breaks in the middle, the cat leaves),
`leave` 0.6 (dinner is over, everything hops and shrinks). The server removes the unit at once, so `death` and `leave` are drawn by `KafelTable` through `Draw.mesh`.

## Effect textures

`art/fx/kafel.py` paints `kafel_dym` (5 frames of 48: three billows, a torn one, crumbs; draw them upright, light comes from above), `kafel_szczeka` (one row of iron teeth in 5 pieces, used as a bent jaw by the oven door) and `kafel_ugryz` (the bite left on the ground, mouth at the bottom edge).
