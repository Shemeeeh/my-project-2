# kotwica (prop)

The anchor that the cranes drop. Stands upright on its crown. 9 bones, 47 cubes, 223 faces, texture 64x64. 1.96 x 2.27 x 1.57 blocks (w h d).
The anchor itself is 34 units, the ring makes it 36. Origin = the ground: the crown is dug in 2.6 units, so draw it exactly at floor height.
The bind pose is the finished standing pose, drawing it without a clip is fine.

Shape in `kotwica_lib.py`, shared with `dzwig_wielki`: build both after a change there.

Sockets: `chest`, `head`, `ring` (rope or chain to the crane), `feet`. No state bones. Springs on `chain1..4`, clips also carry their own chain motion,
because `Draw.mesh` runs no springs.

| clip | length | key times |
|---|---|---|
| `idle` | 4.0 L | chain and weed sway |
| `fall` | 0.6 L | in the air, chain and weed stream upwards. The code moves the mesh |
| `land` | 0.9 | time 0 = touches the ground, impact .03, deepest .05 to .10, chain whips over .2 to .7. Starts in the pose of `fall` |
