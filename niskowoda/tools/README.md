# Tools

| | |
|---|---|
| `tools/check.sh [hero/<id> ...]` | compiles everything with javac in about 15 s. With arguments: the core plus only these packages, so that half-written work of others does not matter |
| `tools/play.sh <script> [folder]` | starts the real game without a display, runs the script, writes screenshots to `/tmp/nk/$NK_AGENT/shots`, prints `[nk]` lines and errors. At most two games run at once, others wait |
| `tools/serve.sh [seconds]` | starts a dedicated server with the compiled mod and stops it again; Minecraft asks for its EULA in `/tmp/nk/<name>/server/eula.txt` first |
| `tools/sheet.py out.png a.png b.png --cols 3 --width 640` | one picture from many screenshots |
| `tools/lang.py` | merges `art/lang/*.json` into the language files |
| `tools/nk`, `tools/map`, `tools/audio` | models, arena, sound; each has its own README |

Set `NK_AGENT=<your name>` in front of both commands: output goes to `/tmp/nk/<your name>`.
`NK_SIZE=1920x1080`, `NK_TIMEOUT=400` (seconds), `NK_LINES=200` are optional.
A start takes about 60 s and a few cores: collect many questions into one script instead of starting often.

## Script commands

One command per line, `#` starts a comment. 20 ticks = 1 second.

| | |
|---|---|
| `lobby`, `joined` | wait until hero select / the match is there. Every script starts with `lobby` |
| `wait N` | ticks |
| `built` | waits until the terrain in view is drawn completely; use it after a jump to another place |
| `shot name` | screenshot |
| `look yaw pitch`, `face <unit>` | turn the crosshair. yaw -90 = east (towards the enemy base for team A) |
| `move fwd left`, `move off` | walk, -1..1 |
| `hold <b> [ticks]`, `release <b>` or `release all`, `tap <b>` | buttons: `p` fire, `s` second fire, `1 2 3 4` abilities, `d` dodge, `r` reload, `j` jump, `c` crouch, `i1 i2` items. Aimed abilities fire on release: `hold 2 12` |
| `cam x y z yaw pitch`, `cam around <unit> dist height yaw`, `cam off` | free camera; yaw 0 = in front of the unit, 180 = behind |
| `hud on/off`, `screen shop/map/none`, `pick <hero>` | interface |
| `play <unit> <clip>` | plays a clip on this client only |
| `units [hero/minion/...]`, `self`, `score`, `fps [s]`, `log text` | prints facts |
| `host <port>`, `join <address>` | two-player test: the first game runs `lobby`, `host 25577`; the second starts with `title`, `join 127.0.0.1:25577` and `NK_NAME=Second` |
| `until_over [seconds]` | waits for the end of the match or for that match time |
| `cmd ...` | server commands below |

`<unit>` = `me`, a hero id (enemy first), an index 0..7 in the list of heroes, or a unit id.

| `cmd` | |
|---|---|
| `match [hero] [skill 0..2] [enemy hero]` | real match with bots; the last one picks the hero of the first enemy (index 4) |
| `sandbox [hero] [enemy hero]` | match without waves, other heroes stand still |
| `tp x y z`, `god`, `heal`, `ready` (all cooldowns), `level n`, `levels n` (both teams), `amber n`, `item id`, `hurt n` | me |
| `bring <hero> right up forward`, `put <hero> x y z [yaw]` | moves others |
| `press <hero> <0..3, p, s, d>` | a standing bot presses a button and aims at me |
| `brain <hero> [skill or off]`, `brains [all]` | bot control; `brains all` also lets a bot play my hero |
| `spawn tarczak, procarz, taran, dzwoniak, meduza or pustelnik [distance] [ally]` | |
| `slow n` | n ticks per second (20 = normal): with `slow 3` every single tick can be photographed, clips slow down too |
| `kill <hero or minions>`, `time s`, `win a or b`, `smash a or b lane small, big, gate or bell` | the bell breaks one quarter at a time |
| `killboss`, `angerboss` | the neutral boss leaves everybody alone until it is hit |
| `watch` | a bot takes over my hero for good and writes `LOST` into the log whenever a bot walks on the spot |
| `navtest` | tries every way between the places that matter, for every body size; must end with `0 impossible` |

Whole-game tests in `tools/scripts`: `navtest` (after every change of the map), `botmatch` (eight bots play to the end, about three minutes), `boss`, `world2` (geyser, slide, bell, rising sea), `mouse` and `mouse2` (real mouse and keys), `player` (the built jar, with `NK_JAR`), `duo_host` with `duo_guest` (two players), `sodium`.

Good places for tests: Falochron `cmd tp -20 77 -44` (open, sunny), Kanal `cmd tp -20 59 44` (narrow, water), Rynek `cmd tp -30 65 10`.
