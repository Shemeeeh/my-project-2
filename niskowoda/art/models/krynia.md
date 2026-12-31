# krynia

Stocky water carrier, a woman of about sixty. 1.9 blocks high (scarf at 1.98), yoke 2.8 to 3.1 blocks wide and turned 30 degrees against the hips. Water in the square copper bucket on her LEFT (-X), embers in the barrel on her RIGHT (+X).
Collision 0.85 x 1.9. Weak point: head, sphere of 0.34 at 1.62. Stride 1.82, `run` is 0.35 s long = 5.2 blocks/s.

## Bones driven by code

| bone | meaning | range |
|---|---|---|
| `water_l` | surface of the water, translucent, pivot on the bucket's bottom | scale Y 0.1..1 (`aux[0]`), hidden below 0.02 |
| `lava_r` | embers in the barrel | scale Y 0.1..1 (`aux[1]`), hidden below 0.02 |
| `chain_l1`, `chain_r1` (+ `chain_*2`) | swing of a bucket, +x = forward | -26..46 degrees; everything above is moved by springs |
| `yoke` | y = twist of the pendulum, z = the heavier side hangs lower | y -9..9, z -7..7 degrees |
| `prop_mug`, `drop` | cup in her hand and its last drop | scaled away in every clip except `select`; do not show |

Chains, buckets, plait, scarf ends, apron and bow are springs: never key them by code for long.

## Sockets

`muzzle` (mouth of the water bucket), `muzzle_r` (mouth of the barrel), `head`, `chest`, `overhead`, `feet`, `hand_l`, `hand_r`.

## Clips (seconds; L = loop)

| clip | length | key moment |
|---|---|---|
| `idle` L 6.0, `run` `run_back` `strafe_l` `strafe_r` L 0.35, `air` L 1.2, `land` 0.4, `dodge` 0.5 | | the head stays level, the buckets follow late |
| `primary` / `primary_2` | 0.5 | `fire` 0.18: left bucket (water) / right barrel (embers). Played at 1.6x in the kit |
| `secondary` / `secondary_2` | 0.6 | `pour` 0.19, `catch` 0.42: water into embers / embers into water |
| `reload` | 1.1 | `stroke` 0.16 0.40 0.62, `full` 0.84. Not used by the kit (buckets fill by themselves) |
| `a1` | 0.5 | `fire` 0.20: tips the water out in front of her feet |
| `a2` | 0.5 | `fire` 0.21: throws the embers in an arc, leaning away from the heat |
| `a3` | 0.6 | `hit` 0.35: full spin, both buckets out |
| `ult` | 2.2 | `down` 0.60, `fire` 1.20: yoke over her head and down, both buckets at once. Played at 1.5x, so it pours at 0.8 s and the rock rises at 1.2 s |
| `hit` 0.35, `stun` L 1.6, `spawn` 1.4 (`lift` 0.45, `stomp` 0.98), `death` 1.9 (`sit` 0.56, `thud` 1.02, holds) | | |
| `select` L 7.0, `victory` L 3.2, `emote` 3.2 (`stomp` 2.2) | | `select`: "Hold out your cup. No? Then hold out your head." |

The script plays every clip after building and lifts the buckets off the floor (`sinking`, `give_way`): the chain goes slack first, then the yoke gives way. A build therefore takes about a minute.

## Extra models

| id | size (units) | origin | clips |
|---|---|---|---|
| `krynia_woda` | 8 x 8 x 20, translucent | middle of the front lump, flies along -Z; socket `trail` | `idle` L 0.6 |
| `krynia_zar` | 9 x 9 x 18, glows in the gaps of the crust | the same | `idle` L 0.8 |
| `krynia_skorupa` | ring of radius 10, 28 high, seven slabs | on the ground between the feet of whoever wears it | `spawn` 0.35, `idle` L 2.0, `death` 0.55 (`hit` 0.05) |

`krynia_skorupa`: bones `plyta1..7` carry the slabs, `zyly1..7` the glowing inside. The client hides `zyly*` when the rock protects a friend, so glowing cracks always mean "hit it". Scale it with the height of the wearer and `Pose.wide` with the width (see `Stone.crust`).
