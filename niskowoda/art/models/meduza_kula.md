# meduza_kula (projectile)

Slow jelly ball in Meduza's own colours: sea-glass skin, dusty rose underside with three stubby tentacles, glowing mint core, small lightning.
8 units across (11 with tentacles), 12 cubes, texture 64x32 with glow. **Centre on the origin.** Translucent bone `galareta`. Socket `trail`.

`idle` L, 1.2 s: the skin wobbles, the core `rdzen` pulses, the lightning `iskry` jumps and goes out. Without the clip the lightning is always on and nothing wobbles, so please play it:
`d.mesh("meduza_kula", "idle", t / 20, at, yaw, pitch, 0, 1, -1, 0)`. Keep the added spin slow, the tentacles look best pointing down.
