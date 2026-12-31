# pomalu: model sheet

Giant marine sloth on three limbs, a borrowed block above his right shoulder. Faces -Z. 136 bones, 271 cubes, 256x256 + glow (only the two fresh cuts on the stick).
Back 2.7 blocks high, block in the paw up to 4.4. Body 1.2 wide in the rules, shoulders 2.6 wide, tail reaches 2.6 behind. Weak point: hanging head, 1.5 up, 1.05 in front. `stride` 3.1.

## Bones for code

| Bone | Meaning |
|---|---|
| `peg1`..`peg6` | wooden pegs on his back. Push them out 0..3 units along their **own** Y (rotate the offset by the bind rotation, see `PomaluClient.pose`): number of borrowed blocks |
| `block_hand` | upright on the right palm, pivot in the middle of the block's bottom. Clips scale it to 0.01 when the paw is empty, so draw a real block here with the bone's scale. Socket `muzzle` = the middle of that block |
| `clod_hand` | child of `block_hand`: default clod with a periwinkle (`tenant`, `tenant_body`, `tenant_eye_l/r`). Hide it when a real block is drawn |
| `slab_hold` | foot of the 3x3 clump in his arms (`a1`, `a1_loop`, `a1_end`); scale 0.01 while there is none. Socket `slab` = its pivot. `pomalu_bryla` fits exactly |
| `lid_l` `lid_r` `jaw` `brow_*` | face, used by the clips |

Sockets: `muzzle head chest overhead feet`, `claw_l` (tip of the walking hand), `stick_cut` (fresh cut on the stick), `mouth`, `slab`, `grab` (between the claws when he hangs from a block, 4.9 blocks above the feet).
Springs: 81 (mane, cuffs, back, beard, skirt, tail, stick, grass straw in his mouth). Nothing to do for code.

## Clips (seconds; bold = the moment that counts)

| Clip | Length | Marks | Notes |
|---|---|---|---|
| idle L | 4.8 | | two unequal breaths, half-second blink |
| run, run_back, strafe_l, strafe_r L | 0.62 | | three-limbed gait, the block stays level |
| air L, land, dodge | 1.0, 0.55, 0.7 | thud 0.07 / thud 0.20 | |
| primary | 0.60 | **fire 0.25**, scoop 0.40 | overhead throw with the whole back; the next block rises from 0.40 |
| secondary | 0.55 | **fire 0.24** | beckoning claws, upper body only |
| reload | 1.30 | hit 0.24, **dig 0.45 0.64 0.78**, ready 1.1 | block is back in the paw from 0.77 |
| a1 | 0.50 | hit 0.17, **lift 0.41** | both paws into the ground; `slab_hold` visible from 0.17. The kit plays it at 0.72 speed |
| a1_loop L | 1.24 | | hugging the clump, upper body only, over walking |
| a1_end | 0.55 | **fire 0.21** | throws it |
| a2 | 0.75 | cut 0.29, **fire 0.40** | cuts the stick, flicks the splinter. The kit plays it at 1.6 speed |
| a3 | 0.80 | grab 0.14, **fire 0.46** | yanks the ground like a rug, full body |
| ult | 1.20 | dig 0.24, lift 0.95, **fire 1.06** | ends with both arms up |
| ult_loop L | 1.20 | | holds the slab up, trembling; keys the legs, use it only while he stands |
| ult_end | 0.75 | **hit 0.21** | brings both arms down, keys the legs |
| grab L | 1.10 | | hangs from a flying block (socket `grab`) |
| hit, stun L, death | 0.36, 2.4, 2.4 (holds) | thump 0.46, laid 1.48 | |
| spawn | 1.50 | peek 0.36, yawn 0.82, dig 1.18 | |
| select L | 7.40 | put 1.96, click 2.12, pat, snatch 4.9, pop 4.97 | gives the periwinkle its floor back, looks away, takes it again |
| victory L, emote | 4.0, 2.8 | toss, nose, flip, catch / wag 0.74 1.32, nod 1.96 | |

## Extra models

| Id | Size (units) | Pivot | Notes |
|---|---|---|---|
| `pomalu_gruda` | 12 | centre | soft clod for places where he must not dig; also debris. Clip `idle` L tumbles |
| `pomalu_karb` | 3 x 3 x 11 | centre, flies along -Z | splinter with the glowing notch. Clip `idle` L spins |
| `pomalu_bryla` | 48 x 32 x 48, roots down to -13 | middle of the bottom | everything between y 16 and 32 lies inside 47.6 x 47.6, so a layer of real blocks covers it; grass and coral stick out above, ragged earth and roots below |

Effect textures: `art/fx/pomalu.py` (hole rim, arrow of the way home, torn outlines 3x3, 9x9 and 3x9, tally stroke, claw rake).
