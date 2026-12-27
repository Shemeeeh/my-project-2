# Niskowoda: technical contract

Read this before touching anything. Design intent: `docs/PLAN.md` (Polish). Hero kits: `docs/POSTACIE.md` (Polish).
Where this file and the plan disagree, this file wins. Code, ids and comments are English. Player-facing text goes
through `assets/niskowoda/lang/pl_pl.json` and `en_us.json`.

Stack: Minecraft 26.4.1 (unobfuscated, official names), Java 25, Fabric loader 0.20.1, Fabric API (bundled in our jar).
No GeckoLib: we have our own small model engine, because GeckoLib cannot replace player models.
Must run with Sodium. So: no raw OpenGL, only vanilla RenderTypes / RenderPipelines, and block models stay plain JSON.

## 1. Folders

```
niskowoda/
  src/main/java/niskowoda/...            common + server
  src/client/java/niskowoda/client/...   client only
  src/main/resources/assets/niskowoda/   everything the game loads (generated files are committed too)
  src/main/resources/data/niskowoda/
  tools/nk/          python package: modelkit (models, textures, animation, previews)
  tools/map/         python package: world builder
  tools/audio/       python sound synthesis
  art/models/<id>.py one script per animated model; running it writes all of its assets
  art/blocks/*.py    block + prop textures and models
  art/preview/       review sheets (PNG), not shipped
```

Heroes: `hopsa krynia kafel pomalu sirkiel zefka bolko glusza`.

## 2. Units and axes

- 16 model units = 1 block. Texel density is 16 px per block everywhere, so 1 unit = 1 texel. Never stretch a texture.
- Kit coordinates are Blockbench's: right handed, +Y up, **the model faces -Z (north)**, **+X is the model's right hand side**
  (facing -Z with Y up, right is +X). Origin is on the ground between the feet.
- Rotations are degrees, applied in ZYX order (matrix = Rz * Ry * Rx) around the pivot, right handed.
- Files use the Bedrock convention, exactly as Blockbench exports it: on writing, X of every origin, pivot and position
  key is mirrored (`origin.x = -(from.x + size.x)`, `pivot.x = -pivot.x`) and X and Y rotations are negated.
  So every file opens in Blockbench as a Bedrock entity, and both our loaders undo the same flip.

## 3. Animated model assets, per `<id>`

| File | Content |
|---|---|
| `assets/niskowoda/nkmodels/<id>.geo.json` | Bedrock geometry 1.12.0, cubes with **per-face UV** objects, `rotation`+`pivot` per cube allowed |
| `assets/niskowoda/nkmodels/<id>.animation.json` | Bedrock animations 1.8.0, clip key `animation.<id>.<clip>`; numeric keys only (no Molang); keyframes `[x,y,z]` or `{"post":[..],"lerp_mode":"catmullrom"}` |
| `assets/niskowoda/nkmodels/<id>.rig.json` | our extras, see below |
| `assets/niskowoda/textures/entity/<id>.png` | base texture |
| `assets/niskowoda/textures/entity/<id>_glow.png` | optional, same UVs, only the glowing pixels, transparent elsewhere |

`rig.json`:
```json
{
  "scale": 1.0,
  "translucent_bones": ["glass"],
  "look": [{"bone":"head","yaw":0.7,"pitch":0.6}],
  "springs": [{"bone":"ear_l1","stiffness":60,"damping":7,"gravity":0.2,"drag":1.0,"max":45}],
  "sockets": {"muzzle":{"bone":"arm_r","pos":[0,12,-8]}, "head":{...}, "chest":{...}, "overhead":{...}},
  "aim_bones": ["torso"],
  "hidden": ["prop_mug"],
  "stride": 1.6
}
```
- `translucent_bones`: drawn in a second, translucent pass. `hidden`: bones that start invisible, code shows them.
- `look`: share of the look yaw (relative to the body) and pitch added to that bone.
- `springs`: secondary motion computed live by the engine from the movement of the parent. Chain bones each get an entry.
- `stride`: blocks travelled per one loop of `run`.
- `sockets`: named points, kit coordinates (not flipped). Every hero has `muzzle`, `head`, `chest`, `overhead`, `feet`.

Hero clips (exact names). L = loop: `idle` L, `run` L, `run_back` L, `strafe_l` L, `strafe_r` L, `air` L, `land`,
`dodge`, `primary`, `secondary`, `reload`, `a1`, `a2`, `a3`, `ult`, `hit`, `stun` L, `death` (holds last frame), `spawn`,
`select` L (hero select showcase, 4-8 s, full of character), `victory` L, `emote`.
A hero may add its own: `primary_2`, `primary_3`, `charge` L (while holding), `a1_loop` L, `a1_end`, `ult_loop` L, `ult_end`, ...
Layering: locomotion clips are the base layer. An action clip replaces **only the bones it keys**, fading in and out over
~0.1 s. So upper-body actions must not key the legs, and full-body actions key everything they need.

Creature and structure clips: `idle` L, `run` L, `attack`, `attack_2`, `hit`, `death`, `spawn` + extras.

## 4. Colour rules

- Team colours `#5B6CFF` (allies) and `#FF5A4F` (enemies) never appear on models, blocks or props. Golden glow is only for amber.
- Heroes must separate from the ground by value. Glow covers under 3 % of a hero's texture.
- Big map surfaces stay calm and under 45 % HSV saturation; accents may break that on under 5 % of the area.
- No random per-pixel noise, no pillow shading, no pure black or white. Hue-shifted ramps: shadows cooler, lights warmer.

## 5. Map coordinates

World box x -168..167, y 32..143, z -120..119. Centre (0,64,0). North is -Z, west is -X. The west half is built and mirrored to the east (x -> -1-x).
Team A = west, team B = east. (On screen your own team is always indigo and the enemy coral.)

| Thing | Where (west half) |
|---|---|
| Bell | x -116, z 0, floor y 66 |
| Base | x -136..-100, z -26..26, floor y 66 |
| Falochron (north lane) | z -52..-37 (16 wide), floor y 76; lower shelf z -62..-53, floor y 68 |
| Kanal (south lane) | z 31..56 (26 wide), floor y 58 |
| Rynek (middle) | x -84..83, z -35..29, floor y 64; cathedral 48 x 44 centred at (0,-3) |
| Krypta | under the Rynek, floor y 48, at least 5 high |
| Small / big lane building | x -50 / x -82, on each lane's centre line |
| Gate | x -100 on each lane |
| Halted wave | sea wall z <= -78 and z >= 74 and beyond both bases, 48 high, scenery only |

"Floor y 76" means feet stand at y 76 (the solid block is 75).

`data/niskowoda/arena/arena.bin.gz`, big endian after gunzip: magic `NKA1`; int x0,y0,z0,sx,sy,sz; int paletteSize; that many
UTF strings (u16 length + UTF-8) such as `niskowoda:salt_brick_stairs[facing=east,half=bottom]`; int biomePaletteSize; that many
UTF strings; then sx*sz bytes of biome index (order z, x); then sy*sz*sx u16 palette indices (order y, z, x). Index 0 is air.

`data/niskowoda/arena/markers.json`: every gameplay position. Code holds no coordinates.

## 6. Blocks

`assets/../data/niskowoda/blocks.json` lists every custom block, the Java side registers them generically:
`{"id":"salt_brick","kind":"cube","sound":"stone","light":0,"hardness":2,"solid":true}`.
Kinds: `cube pillar stairs slab wall fence pane carpet prop cross trapdoor leaves glass`. `prop` = custom JSON model with horizontal
`facing`, optional `"shape":[x0,y0,z0,x1,y1,z1]` in units, `"solid":false` for no collision, `"render":"cutout|translucent|solid"`.
`"variants":3` = random model variants through the blockstate file. Vanilla blocks may be used too.

## 7. Checking work

- `tools/check.sh` compiles with javac against the dev classpath in seconds. `tools/play.sh <script>` starts the real game
  without a display, runs a script of commands and writes screenshots (see `tools/README.md`).
- Never run Gradle inside an agent task. Never start more than one game at a time per agent (the script queues for you).
- Do not commit; the lead commits.

## 8. Writing a hero (server side)

One package `niskowoda.hero.<id>` with `<Id>Kit extends Kit` (`public static final HeroDef DEF`, constructor with `Hero`). Found by name, nothing to register.
**Read `hero/hopsa/HopsaKit.java` first, it is the reference**, then `Kit`, `Hero`, `HeroDef`, `Clip`, `Stats` in `hero/`, and `Combat`, `Projectile`, `Zone`,
`Deployable`, `Status`, `Unit` in `core/`, `TempBlocks` and `Match` in `match/`. Everything is ticks (20/s) and blocks. Units are not Minecraft entities.

- Ability ids are always `a1 a2 a3 ult`, in this order (icons, texts and sounds depend on it). Cooldowns start when `cast` returns true; for recasts of a running
  ability read `h.in.pressed(Input.A1)` in `tick()` and set `h.abilities[i].active`. The ultimate opens at level 5.
- Aim kinds: `PRESS GROUND LINE CONE SELF ALLY HOLD`; the client draws the marker while the key is held. Use `h.aimPoint/aimDir/aimGround/aimAlly/aimEnemy`, never raw look vectors: the camera is over the shoulder.
- Weapon: `combat.shoot(...)` for hits at once (lag compensated), `m.projectile(...)` for flying things. Always multiply delays with `h.fireDelay`, magazines through `Clip`, ranges with `h.stats.range`.
  Damage numbers written in a kit are level 1; level and items scale them by themselves. Heal through `combat.heal(h, target, amount * h.stats.healDone)`, shields through `h.giveShield`.
- Movement of heroes: `dash leap path launch push attach teleport`. A player's own client moves the body; these methods tell it how. Never set `h.pos` of a hero. For a path of another hero call the methods on that hero.
- Wind-ups: `h.afterUnlessStunned(ticks, ...)`, `h.busy(ticks)`, `h.hold(ticks)`. Hard control (stun, root) never longer than 1.5 s.
- Terrain: only through `m.blocks.place(...)`; walls with health get a `Deployable(...).ghost()` as `unit` (shots at those blocks then hurt it). Everything undoes itself. Check `m.arena.isProtected(pos)`.
- State the model must show goes to `h.aux[0..5]` (floats, replicated) and `h.flags` (bits). Values only for the own HUD go to `hud[0..7]`, which arrive as `World.gauges`.
- Visuals are started by name: `m.fx("hopsa.stomp", unit, at, dir, a, b)`, projectile kinds, zone kinds. Prefix all names with the hero id. A long-lived visual is a `Zone` without rules.
- Sounds: `h.sound("<id>.<name>")`; the sound agent makes `primary secondary impact reload a1 a2 a3 ult ult_end step hurt death emote select` for every hero plus the extras listed in `assets/niskowoda/sounds.json`.
- `think(Brain b)`: the bot's fighting style, about 15-30 lines. It must use the whole kit sensibly, including the duet ability with a friend, with `b.feels(chancePerSecond)` so that it is not a machine.
- `onSpawn` resets everything, `onDeath/onStunned` clean up. No static mutable state: there can be two of the same hero in a match.

## 9. Writing a hero (client side)

`niskowoda.client.hero.<id>.<Id>Client extends HeroClient`; reference `HopsaClient`. Shared object per hero kind, per-unit things in `u.data`.

- `register()`: a look for every fx, projectile and zone name of the kit (`Looks.onFx/onProjectile/onZone`). A missing one prints `[nk-script] no look for ...`.
- `animate`: keep loops with `a.loop(clip, weight)`; `pose`: move bones by code (`addRot addPos scale show`) after clips; `draw`: things around the hero (ropes, beams, auras); `hud`: own crosshair and gauges around the screen centre; `aim`, `zoom`, `camera`: optional.
- Drawing: `Draw` (sprite, beam, ribbon, ground, strip, quad, mesh = any nk model) with materials `Mat.CUTOUT` (lit, hard edge), `SOFT` (lit, alpha), `GLOW` (bright, alpha), `ADD` (adds light, rare). Particles: `Fx.p("spark").at(..)...spawn(n)`, `Fx.ring/mark/beam/paint/later/shake`.
- Quality bar: every hit has impact (flash of 2-3 frames + chunky debris + ring or mark), every ability is readable by enemies from 30 blocks before it lands, colours come from the hero's palette (never team colours; danger areas may use `z.enemy()` to warm the rim). At most about 60 particles per event, trails 1-2 per tick.
- Fx textures (white-grey, tinted by code, `textures/fx/<name>.png`): dot streak circle ring ring_dashed ring_double star spark flash smoke(4) puff(4) flame(4) flame_big(4) drop splash(4) bubble bubble_pop(3) foam plus shadow shield status_* aim_* crack crack_small scorch wave_arc slash slash_heavy feather paper(4) chalk_line note zzz bread_crumb popcorn leaf_kelp(3) shell salt dust(4) glint lightning(3) beam_core beam_soft fog sand_spray moon_dust rune_wave bell_wave eye heart arrow_up target. (n) = frames stacked downwards, use `.frames(n)`.

- Sight: `Vision.limit(tag, blocks, rgb)` every tick while this player stands in smoke or darkness; it fades by itself and works with Sodium.

## 10. Texts

Never edit `lang/*.json` by hand. Write `art/lang/<topic>.json` = `{"pl_pl": {key: text}, "en_us": {...}}`; `python3 tools/lang.py` merges all of them.
Hero keys: `hero.niskowoda.<id>`, `.title` (short motto), `.story` (2 sentences), `.passive`, `.passive.desc`, `.primary`, `.primary.desc`, `.secondary`, `.secondary.desc`, and `.a1 .a2 .a3 .ult` each with `.desc` (at most 140 characters, plain words, numbers that matter).

## 11. Testing in the game

See `tools/README.md`. Compile with `NK_AGENT=<you> tools/check.sh hero/<id>`, run `NK_AGENT=<you> tools/play.sh <script>`, put screenshots together with `tools/sheet.py` and look at them.
