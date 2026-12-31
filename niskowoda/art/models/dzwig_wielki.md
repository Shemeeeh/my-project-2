# dzwig_wielki (structure)

Double harbour crane on a salt tower, built like a crane bird. The front head is awake and holds the anchor in its bill. The back head sleeps in a nightcap
and holds a rowing boat as counterweight. A crab in a sweatband drives the treadwheel.

90 bones, 389 cubes (the brief said 160), 1973 faces, texture 512x512 with glow (eyes, lantern). 5.7 x 13.6 x 14.0 blocks (w h d).
The foot fits 5x5 blocks. The booms reach about 7 blocks to the front (-Z) and to the back. Faces -Z. The wheel is on its right (+X).

Files: `dzwig_wielki.py` (shape, runs the next one), `dzwig_wielki_clips.py` (clips), `kotwica_lib.py` (the anchor, shared with `kotwica`).
A change in `kotwica_lib.py` means building both models again. Full build about 60 to 90 s.

## Bones for the code

| bone | use |
|---|---|
| `jib` | turn by y only. Carries mill, both necks, wheel, crab and `anchor_fallen`. No clip rotates it, so any yaw works in every clip, death too |
| `anchor`, `hook` | anchor on the chain. `attack` hides and brings back `anchor` by itself (scale) |
| `crack1`, `crack2`, `crack3` | hidden. 75 %: cracks in the lower tower. 50 %: torn roof, sprung planks. 25 %: split neck with splints and rope |
| `crack2_tower`, `crack3_tower`, `crack3_head` | hidden. Second half of the same steps on other parents: upper tower, tower, cracked eyes. Show them together with their number |
| `team_cloth*` | scarf, front banner, gallery banner. Dyed by prefix |
| `anchor_fallen`, `rubble` | only for `death`, scaled to 0 elsewhere |

## Sockets

`muzzle` (under the hook), `anchor` (crown of the anchor), `head`, `eye_l`, `eye_r`, `crab`, `chimney` (smoke), `chest`, `overhead`, `feet`.

## Clips

| clip | length | key times |
|---|---|---|
| `idle`, `run` | 9.0 L | the guard scans, the sleeper nods off and jerks awake 3.6 to 4.2, the crab rests 5.4 to 7.2 |
| `attack` | 3.6 | bell .05, winch .1, **drop .66**, **land 1.20**, winch 1.8, ready 3.05. Anchor gone .78 to 1.95, whole again 2.9 |
| `attack_2` | 3.0 | the same, 1.2 times faster (drop .55, land 1.0) |
| `hit` | 0.5 | |
| `death` | 3.6, holds | snap .30, impact .82, fall .85, impact 1.04, 1.16, dust 1.42, impact 1.5, 1.74, 2.42 (wheel keels over), sigh 3.1. Ends as low rubble with the crab on the wheel |
| `spawn` | 2.4 | rise .1, call 1.66, ready 2.3. Parts start under the ground |

The wheel must stay 4-fold symmetric, `spin()` in the clips folds its angle into 90 degrees.
