# taran (siege, lane wave)

The bow of the ship Ola, walking home on six oars. The figurehead is a ram. Somebody still lives in the hold: only the eyes are seen, from behind.

| | |
|---|---|
| Size | 2.85 high at the horns, deck at 1.5, 2.23 wide, 3.7 long with the anchor. Hull and head fit the 1.7 x 2.1 hitbox, horns and oars stick out |
| Cost | 80 cubes, 36 bones, texture 256x128, no glow, no translucent pass |
| `stride` | 3.0 blocks per `run` loop, so 0.75 s at 4 blocks/s |
| Sockets | `head` `chest` `overhead` `feet`, `muzzle` = iron plate on the forehead (impact point) |
| Look | `head` 0.5 / 0.4, `neck` 0.2 / 0.1 |

**Team tint:** `team_cloth` (cloth round the neck) and `team_cloth_2` (flag on the mast stump).

| Clip | Length | Key moments |
|---|---|---|
| `idle` L | 5.2 | rocks as if afloat, chews at 0.3 and 4.3, looks round at 2.6, the lodger blinks |
| `run` L | 0.75 | six oars in a wave |
| `attack` | 1.5 | `windup` 0.10, held to 0.60, mark `hit` **0.70**: head-butt, dizzy until 1.1 |
| `attack_2` | 1.5 | `windup` 0.14, rears up, mark `hit` **0.70**: drops the bow on it |
| `hit` | 0.40 | |
| `death` | 1.15, holds | `thud` 0.46 hull, `thud` 0.70 head; the eyes in the hold close at 1.1 |
| `spawn` | 1.20 | starts 50 units under the ground. `peek` 0.22: horns and mast, `land` 1.00 |

Other bones: `oczy` (eyes in the hold), `lina1`..`lina3` and `kotwica` (anchor on a rope, springs), `wioslo_* pioro_*` (oars), `koniec_*` (empty bones at the oar tips, use them for footstep dust).
The anchor hangs about one unit into the ground in the bind pose; it is meant to drag.
