# bursztyn (currency on the ground)

A lump of amber with a seahorse in it. About 9 units high, stands on y 0. 22 cubes, 7 bones, texture 32x32 with golden glow. Translucent bones `zywica`, `kaluza`.
Sockets `chest`, `overhead`.

| Clip | Length | Look |
|---|---|---|
| `idle` L | 2.4 | soft: low, wobbling, puddle and drips, seahorse looks round, no sparkle |
| `hard` L | 6.0 | set: tall, hovers 2 units up, one slow turn, reflections on the sides, a star flashes at 0.55, 2.85 and 4.4 |

**State:** `animator.loop("hard", unit.aux[0])` every frame. The clips scale the bones, so nothing has to be shown or hidden: `kaluza` (puddle) is only seen while soft, `fasety` and `blask` (reflections, star) only when hard, and a weight between 0 and 1 gives a clean blend.
