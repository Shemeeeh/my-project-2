# procarz (slinger, lane wave)

A prawn that lives under a lost umbrella: turned-up brim, hook handle for a tail, small galoshes, a kelp sling with a pebble.

| | |
|---|---|
| Size | 1.76 high with spike and rag (body to about 1.35), 1.27 x 1.45. Fits the 0.7 x 1.35 hitbox |
| Cost | 45 cubes, 34 bones, texture 64x64, no glow, no translucent pass |
| `stride` | 1.7 blocks per `run` loop, so 0.425 s at 4 blocks/s |
| Sockets | `head` `chest` `overhead` `feet`, `muzzle` = the pebble in the sling |
| Look | `head` 0.5 / 0.4, `parasol` 0.25 / 0.15 |

**Team tint:** `team_cloth` (rag on the ferrule, spring).

| Clip | Length | Key moments |
|---|---|---|
| `idle` L | 4.4 | holds a claw out from 1.8 to 2.9 to check for rain |
| `run` L | 0.425 | umbrella lifted, sling swinging |
| `attack` | 1.0 | `whirl` 0.10 to about 0.32, mark `fire` 0.40 |
| `attack_2` | 1.0 | mark `fire` 0.40: underhand lob |
| `hit` | 0.38 | |
| `death` | 1.15, holds | `gust` 0.24: umbrella turns inside out and lifts it, `thud` 0.74 |
| `spawn` | 1.20 | starts under the ground with a closed umbrella. `peek` 0.16, `pop` 0.66: umbrella opens, `land` 0.82 |

The pebble is bone `kamien`. Both attacks scale it to almost nothing at `fire` and bring it back at the end, so nothing has to be hidden by code.
The projectile is `procarz_kamien`. The umbrella panels are `dach1`..`dach6` (x rotation opens them), `daszek` is the brim.
