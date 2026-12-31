# hopsa: model sheet

One-legged furry question mark. 63 bones, 123 cubes, texture 128x128. Collision height 1.9 (width 0.8), weak point `sphere(0, 1.62, 0.18, r 0.3)` = head.
She stands 1.75 blocks high to the top of the head, 3.3 with both ears; foot 1.1 x 0.7 blocks. Faces -Z like every model. `stride` 1.7.

## Bones that code drives

| Bone | Meaning | Range |
|---|---|---|
| `cheek_l` `cheek_r` | seeds in her cheeks, uniform scale | 0.6 (0 seeds) .. 1.5 (10 seeds) |
| `foot` | spring in `HopsaClient.pose`: flat after a landing, big while she stomps; scale (wide, high, wide) | wide 0.85..1.9, high 0.5..1.45 |
| `pupils_glow` | glowing pupils, hidden by default, shown only between take-off and landing of the ultimate | show/hide |
| `prop_kapsel` | the cap between the ears, shown by the timeline of `a3` | show/hide |
| `prop_ksiezyc` | small square moon with a lid (`ks_wieko`) and a smaller moon inside (`ks_maly`), only for `select` | show/hide |

Springs run by themselves: `ear_l1..5`, `ear_r1..5`, `kita1..5` (tail on the nape), `wisior1..2` (cap on the ear ring), `kosmyk1..2`, `pouch_l/r`, `hand_l/r`.
Look: head 0.55, neck 0.15/0.2, chest 0.15/0.1.

Timeline words `show <bone>` / `hide <bone>` switch bones; `HopsaClient.event` and the lobby stage listen to them. A key may hold several words, all are fired.

## Sockets

`muzzle` (tip of the nose), `head`, `chest`, `overhead`, `feet`, `cheek_l`, `cheek_r`,
`sole` (middle of the sole, moves with the foot: dust, trails, stamp),
`odlamek` (in `ult_loop`: origin of the model `hopsa_odlamek`, she looks into it from above).

## Clips

L = loop, key = moment of the hit or throw in seconds (also in the timeline).

| Clip | Length | Key | Notes |
|---|---|---|---|
| `idle` L | 3.6 | | cannot stand still: balances, three tiny hops, drums her toes |
| `run` `strafe_l` `strafe_r` L | 0.32 | | one hop per loop, only seen while she touches the ground |
| `run_back` L | 0.34 | | |
| `air` L / `fall` L | 1.2 / 0.8 | | rising with the foot tucked / foot stretched to the ground; code fades `fall` in below -0.12 blocks per tick |
| `land` | 0.4 | 0.03 hit | plays by itself on every landing |
| `dodge` | 0.45 | | |
| `primary` | 0.12 | 0.03 fire | head and cheeks only, may restart 8 times a second |
| `secondary` | 0.3 | 0.12 fire | knee to the chin, then the stamp; keys the leg on purpose (only used in the air) |
| `reload` | 0.5 | 0.17 fire | not used by the kit: she reloads by landing |
| `bounce` | 0.3 | 0.04 hit | kick-off from a head, also the start of the long leap |
| `a1` / `a1_loop` L / `a1_end` | 0.25 / 1.0 / 0.35 | 0.17 hit / - / 0.13 fire | falls on her back / foot as an umbrella / kicks up |
| `a2` / `a2_end` | 1.0 / 0.6 | 0.13 fire / 0.12 hit | long leap, kit scales the speed to the flight / looks into a pocket |
| `a3` | 0.5 | 0.26 fire | cap in the ears like a sling; the kit plays it at 1.3x and throws after 4 ticks |
| `ult` / `ult_loop` L / `ult_end` | 0.5 / 0.5 / 0.7 | 0.30 fire / - / 0.02 hit | crouch and rocket (kit: 0.85x, leaves at tick 7) / head first with the piece of moon / crash, dizzy, back on the foot at 0.32 |
| `hit` `stun` L `death` `spawn` | 0.3, 1.2, 1.8, 1.3 | death 1.05, spawn 0.26 | `death` holds its last frame |
| `select` L | 7.4 | knocks 1.43 1.63 2.39 2.51, box opens 3.57, shut 6.0 | showcase: somebody lives in the moon |
| `victory` L / `emote` | 5.0 / 3.0 | photo 0.3 / knocks 0.57 .. | |

## Extra models

| Id | Size | Pivot | Clips |
|---|---|---|---|
| `hopsa_pestka` | 4 units long, flies along -Z | centre | `idle` L 0.3 (tumbles) |
| `hopsa_kapsel` | crown cap, 11 units wide, picture (square moon over the sea) towards -Z | centre: pitch 90 lays it flat with the picture up | `idle` L 2.4, `fly` L 0.24, `stick` 0.4, `drop` 0.6 |
| `hopsa_odlamek` | 44 x 37 x 41 units, moon crust outside, crate boards and straw inside, a smaller moon in it | bottom centre | `fall` L 0.5 (under Hopsa), `land` 0.6 (hit 0.05), `idle` L 4.0 (crumbs float), `gone` 0.8 |

The big moon she hits (`BigMoon`) and the holes in the sky moon (`SkyMoon`) are drawn by code from `textures/fx/hopsa_ksiezyc*.png` and the vanilla moon.
