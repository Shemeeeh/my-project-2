# bolko (hero)

Glassblower's apprentice, 2.2 blocks to the hair (collision height 2.2), blowpipe 2.4 blocks. 58 bones, 208 cubes, texture 128x128 with glow (only the hot end of the pipe).
Scripts: `bolko.py` (body, rig), `bolko_anim.py` (clips), `bolko_lib.py` (glass, lead, the hands that never let go of the pipe). Weak point: head, middle 1.93 blocks up, 0.05 forward.

## Bones for code

| bone | meaning |
|---|---|
| `bubble` | bubble at the end of the pipe, pivot at the pipe. Radius 0.547 blocks at scale 1. Clips rest at scale 0.35 and act with it (`a3`, `ult`, `select`, `spawn`, `death` blow it up or pop it), so **multiply** the clip's scale: `wanted / 0.35` |
| `chest_air` | lungs, scale 1..1.25 on top of the clips (they use `chest_breath`) |
| `cheek_l cheek_r` | scale up to 1.45 while he blows |
| `balloon` | the bubble he hangs from with its glass loop, hidden until code shows it (from 0.18 s of `a3`, all of `float`). Scale it round its pivot = his left hand; the game uses 1.25 (radius 1.1, middle 4.05 blocks above the feet) |
| `tip_glow` | hot end of the pipe, may be hidden |

Sockets: `muzzle` (end of the pipe) `head chest overhead feet` and `balloon` (middle of that bubble) `hand_l` `breath` (in front of the mouth). `socketDir("muzzle")` = direction of the pipe; the middle of the blown bubble is `muzzle + dir * radius`.

## Clips (seconds, L = loop, key moment in brackets, also in the timeline)

idle L 5.2 - run L 0.56 (stride 3.0) - run_back, strafe_l, strafe_r L 0.6 - air L 0.72 - land 0.36 - dodge 0.46 (puff 0.06) - hit 0.3 - stun L 1.6 - death 1.7 (pop 0.31, thud 1.08) - spawn 1.25 (pop 0.34) -
primary 0.22 (fire 0.065) - charge L 0.9: blowing - primary_2 0.4 (fire 0.165): shakes the big bubble off - secondary 0.35 (hit 0.165): fingernail against glass - reload 0.95 (unused) -
a1 0.5 (fire 0.25) - a2 0.6 (fire 0.31) - a3 0.55 (grab 0.2), then float L 2.8 and float_primary 0.22 (fire 0.065, one hand) - ult 1.0 (blow 0.4, fire 0.8), then ult_end 1.3: dizzy, fans himself -
select L 7.4 (blow 2.68 3.08 3.46, pop 4.65) - victory L 4.0 (toot 0.55 0.95 1.55) - emote 3.3 (slip 1.3) - talk L 3.4: mouth and free hand only, meant to lie on top of others.

## Extra models. All glass is in translucent bones; sockets `mid` and `rim` give the middle and the wall, so code can scale them to a radius

| id | size in units | use |
|---|---|---|
| `bolko_kulka` | ball of 6, centre on the origin | marble with a hot thread; `idle` L 0.6 spins, or spin it by code |
| `bolko_odlamek` | 6 x 9, centre on the origin, point up | splinter for debris, floors and enemies; two cards, cheap |
| `bolko_banka` | ball of 28, stands on the origin (middle y 14), warm curl on top | the hanging bubble; `idle` L 4 wobble, `death` 0.3 pop |
| `bolko_klosz` | 40 wide, 41 high + curl, stands on the origin | bell over a hero; `spawn` 0.45 (lands 0.18), `idle` L 2.4, `death` 0.3 |
| `bolko_kopula` | radius 112 = 7 blocks, 250 cubes | the Aquarium; `spawn` 0.7 ring by ring (stands at 0.26), `idle` L 6, `death` 0.3 caves in. Bones `ring0..ring4 galka` can be rattled by code |

Effect textures of his own: `art/fx/bolko.py` writes `bolko_szklo` (light on a glass ball, always faces the camera), `bolko_pek` (4 frames, wall of glass bursting; ring radius 18.4 of 64 px in the first), `bolko_swiatlo` (net of light under water).
