# zefka: model sheet

Two bodies in one model. **Zefka** the kite: 2.2 blocks wide, sail 1.4 x 2.2 blocks, crown 3.8 blocks above the ground when she hangs low. **Gruda** the stone:
0.9 blocks, 1.2 with his arms up. 96 bones, 171 cubes, texture 128 x 128, glow only in the knot. Stride 2.4 (one `run` loop).
Unit variant 1 of the same model is Gruda alone (`hero/zefka/Gruda.java`), the client hides the kite.

## Bones moved by code
| Bone | Meaning |
|---|---|
| `gruda` | the stone, stands at the origin. Hidden on the hero while he is a unit of his own |
| `kite` | the kite, pivot = the knot of the bridle, 24 units above the ground. `ZefkaClient.pose` adds (height - 1.5) * 16 to y, so aux[0] = height of the knot in blocks |
| `knot_glow` | glowing knot, hidden by default, shown above 70 % fear, scaled with a heartbeat |
| `panel1` .. `panel6` | crown, left and right wing root, lower left and right, tail panel: free for extra flutter. Clips and springs already move them |

The line is not modelled: code draws it from socket `line_hand` to socket `line_top`.

## Sockets
`muzzle head chest overhead feet` (kite; feet = the stone), `line_top` (knot), `line_hand` (winder in his fists), `wingtip_l/r`, `tailtip_l/r`, and for the stone `g_head g_chest g_overhead g_back`.

## Clips (seconds; L = loop)
| Clip | Length | Key moments |
|---|---|---|
| `idle` L, `run` `run_back` `strafe_l` `strafe_r` L, `air` L | 4.8, 0.5, 0.8 | he runs, she trails behind |
| `land`, `dodge`, `hit`, `stun` L, `spawn` | 0.42, 0.5, 0.34, 1.6, 1.35 | dodge: he rolls. spawn: thud 0.26, she unfolds 0.52 |
| `primary` | 0.18 | fire 0.045, may repeat five times a second |
| `primary_2` | 0.5 | bow bent 0.13, fire 0.22. Played at speed 1.7, the shot leaves after 2 ticks |
| `secondary` | 0.4 | hug 0.15 |
| `reload` | 1.2 | he winds, she calms down (not used by the kit) |
| `a1`, `carried` L | 0.7, 3.6 | throw 0.27; he sits alone, arms crossed, legs swinging |
| `a2`, `gruda_fly` L, `a2_end` | 0.6, 1.2, 0.75 | let go 0.40; touchdown 0.05, "ta-da" 0.40 |
| `a3` | 0.5 | flap 0.22. Played at speed 0.8, the gust comes after 6 ticks |
| `ult`, `glide` L, `dive` L, `ult_drop`, `ult_end`, `cling` L | 1.6, 1.6, 0.4, 0.38, 0.9, 1.0 | line snaps 0.30, joy 0.98; glide and dive lie flat by themselves (pitch -72 and -128 degrees), code adds only the rest of the look; drop 0.13; cling = Gruda on a friend's back |
| `scared` L, `panic`, `blind` L | 1.6, 0.5, 1.2 | fear above 55 %; the moment of 100 %; the three seconds after it. Kite only, they go over any walk |
| `death` (holds), `select` L, `victory` L, `emote` | 1.9, 7.4, 3.6, 3.9 | death: he falls 0.92, she covers him 1.36. emote: rock, paper |

## Extra models
| Model | Size | Notes |
|---|---|---|
| `zefka_wycinanka` | flower of 10 units, faces -Z, pivot in the middle | the shot. Fuchsia in front, lime leaves behind, so the owner sees the green side and the enemy the pink one. `idle` L 0.5 spins it |
| `zefka_wycinanka_duza` | rooster of 32 x 32 units lying flat (picture up, head to -X -Z), pivot in the middle, both sides painted | the bomb and its print on the ground. Bones `ogon`, `skrzydlo`, `skrzydlo_dol` are folded paper; `idle` L 0.8 flutters them |

Built by `art/models/zefka.py` (which runs `zefka_part2` .. `zefka_part7`), `zefka_wycinanka.py`, `zefka_wycinanka_duza.py`.
