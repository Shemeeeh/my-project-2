# glusza (hero, hunter)

A drowned bell on four stilts. The bell hangs tilted where a head should be; its clapper is a heart and a tongue. Two rows of teeth and one pale eye inside, the eye is the only thing that glows. Cast into the bell: NIE PATRZ (do not look).

| | |
|---|---|
| Size | 3.25 high with the yoke, 2.5 wide with the arms. Hitbox 0.9 x 2.7, she sinks to about 1.6 in `stalk` |
| Weak point | the eye: sphere r 0.3 at height 2.1, 0.42 in front (`HitShape` in `GluszaKit`). Without the bell there is none |
| Cost | 189 cubes, 76 bones, texture 128x64 + glow, no translucent pass |
| `stride` | 3.2 blocks per loop for `run`, `stalk` and `headless` alike |
| Look | `neck` 0.3 / 0.2, `bell` 0.4 / 0.5 |
| Limbs | keyed at 8-12 poses a second on purpose, as if frames were missing. Springs stay smooth |

**Bones for code**

| Bone | Use |
|---|---|
| `bell` | the whole head. Hide it while the bell is thrown |
| `stump` | neck with four links of chain, hidden by default. Show it exactly while `bell` is hidden |
| `tongue1`..`tongue6` | hanging tongue, heart on `tongue6`, springs. Hide `tongue1` while code draws the long tongue |
| `eye`, `pupil` | move by up to 2 units in x and y; `pupil` may be scaled 0.4..1.5 |
| `teeth_in` | inner row of teeth, turns around its own y |
| `lid_up`, `lid_lo` | eyelids, scale y |

**Sockets:** `muzzle` (mouth of the bell, the tongue starts here), `head`, `eye`, `heart` (tip of the hanging tongue), `chest`, `overhead`, `feet`, `hand_l`, `hand_r`.

| Clip | Length | Key moments |
|---|---|---|
| `idle` L | 5.0 | stands still, one wrong movement at 2.95, blinks 0.5 and 4.4 |
| `run` `run_back` `strafe_l` `strafe_r` L | 0.60 | |
| `stalk` L | 0.46 | instead of `run` while nobody looks: belly to the floor, heart held between the teeth |
| `headless` L | 0.48 | instead of `run` while the bell is away |
| `air` L, `land` | 0.80, 0.42 | |
| `dodge` | 0.42 | flat on the floor from 0.075 to 0.25 |
| `primary` | 0.45 | mark `hit` **0.15**: tongue at full length |
| `secondary` | 0.60 | mark `hit` **0.29**: the heart strikes the lip |
| `reload` | 1.60 | chews on her heart. Not used by the kit (no magazine), free for an emote |
| `a1` | 0.50 | mark `fire` **0.20**: finger to the bell |
| `a2` | 0.60 | `hit` 0.17 bell torn off, `fire` **0.41** bell leaves the hands and scales to nothing: swap `bell` for `stump` here |
| `a3` | 0.50 | mark `fire` **0.18**: feet leave the ground, then `leap` L 0.40 until she lands |
| `ult` | 0.80 | rises to full height, mark `hit` **0.80** first toll, runs into `ult_loop` |
| `ult_loop` L | 2.00 | one toll per loop, exactly at 0.0 |
| `hit` 0.35, `stun` L 1.0 | | |
| `death` | 1.90, holds | the bell hits the floor at 0.80 |
| `spawn` | 1.50 | the bell falls from above, `hit` 0.16, limbs grow out |
| `select` L | 7.60 | an ordinary bell on the floor lifts its rim, sees you, comes to look, and sits down again |
| `victory` L 4.8, `emote` 3.2 | | |

**Extra models**

| Id | Size | Pivot |
|---|---|---|
| `glusza_dzwon` | the thrown bell, 1.87 wide, 2.02 high at scale 1 (the worn one is about 0.66 of it) | middle of the mouth. `idle` L |
| `glusza_serce` | heart at the end of the drawn tongue, 0.6 wide | middle of the heart, chain upwards. `idle` L 1.2 beats twice |

`glusza_lib.py` holds the palette, bell and heart for all three scripts: after a change there run `glusza.py`, `glusza_dzwon.py` and `glusza_serce.py`, or the bells differ.
Textures of her effects: `art/fx/glusza.py`.
