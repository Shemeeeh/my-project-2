# tarczak (melee, lane wave)

A herring that lives in its barrel. Barrel lid with a chalk face as a shield, table fork as a lance, one green rubber boot and one brown leather boot.

| | |
|---|---|
| Size | 1.58 high with the fork, about 1.27 x 1.19. Fits the 0.9 x 1.5 hitbox |
| Cost | 44 cubes, 22 bones, texture 128x64, no glow, no translucent pass |
| `stride` | 1.3 blocks per `run` loop, so 0.325 s at 4 blocks/s |
| Sockets | `head` `chest` `overhead` `feet`, `muzzle` = tip of the fork |
| Look | `head` yaw 0.5, pitch 0.4 |

**Team tint:** multiply `team_cloth` (scarf on the barrel rim) and `team_cloth_2` (pennon on the fork). Both are plain grey on purpose and have springs.

| Clip | Length | Key moments |
|---|---|---|
| `idle` L | 4.0 | stands to attention, ducks behind the lid at 1.7, peeps out at 2.7 |
| `run` L | 0.325 | |
| `attack` | 0.95 | mark `hit` 0.40: fork jab |
| `attack_2` | 0.95 | mark `hit` 0.40: bash with the lid |
| `hit` | 0.38 | |
| `death` | 1.15, holds | mark `thud` 0.52: barrel on its back |
| `spawn` | 1.20 | starts 27 units under the ground. `peek` 0.18: fork and eyes, `land` 0.96: boots |

Other bones: `shield` (whole lid), `fork`, `jaw`, `lid_l/r` (eyelids, scale y), `fish` (slides up and down in the barrel).
