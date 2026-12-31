#!/bin/bash
# Start the real game without a display, run a command script, write screenshots, quit.
#   tools/play.sh <script file> [output folder]
# Compile first with tools/check.sh. Commands: see tools/README.md.
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
export NK_AGENT=${NK_AGENT:-lead}; OUT=${NK_OUT:-/tmp/nk/$NK_AGENT}
SCRIPT=$(readlink -f "$1"); SHOTS=${2:-$OUT/shots}; mkdir -p "$SHOTS" "$OUT/run"; SHOTS=$(readlink -f "$SHOTS")
JH=${NK_JAVA:-/usr/lib/jvm/java-25-openjdk-amd64}
[ -d "$OUT/classes" ] || { echo "run tools/check.sh first"; exit 1; }
mkdir -p "$OUT/res"; rsync -a --delete src/main/resources/ "$OUT/res/main/"; rsync -a --delete src/client/resources/ "$OUT/res/client/"
sed -i 's/\${version}/0.0.0-dev/' "$OUT/res/main/fabric.mod.json"
[ -f "$OUT/run/options.txt" ] || cp tools/dev-options.txt "$OUT/run/options.txt"
MC=.gradle/loom-cache/minecraftMaven/net/minecraft
COMMON=$(ls $PWD/$MC/minecraft-common-*/26.4.1/minecraft-common-*-26.4.1.jar | grep -v sources | head -1)
CLIENT=$(ls $PWD/$MC/minecraft-clientOnly-*/26.4.1/minecraft-clientOnly-*-26.4.1.jar | grep -v sources | head -1)
G="$OUT/classes:$OUT/res/main:$OUT/res/client"
# NK_JAR=<mod file>: play with the built file in the mods folder, like a player does, instead of the compiled classes
if [ -n "$NK_JAR" ]; then mkdir -p "$OUT/run/mods" "$OUT/empty"; rm -f "$OUT/run/mods"/niskowoda*.jar; cp "$NK_JAR" "$OUT/run/mods/"; G="$OUT/empty"; fi
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
export LIBGL_ALWAYS_SOFTWARE=1 SDL_VIDEO_FORCE_EGL=1 SDL_VIDEO_X11_FORCE_EGL=1 ALSOFT_DRIVERS=null XDG_RUNTIME_DIR=$OUT LP_NUM_THREADS=${LP_NUM_THREADS:-3}
SIZE=${NK_SIZE:-1280x720}; W=${SIZE%x*}; H=${SIZE#*x}
# at most two games at once on this machine
TOLD=; while [ -z "$NK_NOW" ]; do   # NK_NOW=1: do not wait for a slot, for something urgent
  exec 9>/tmp/nk/slot1; flock -n 9 && break; exec 9>/tmp/nk/slot2; flock -n 9 && break
  [ -z "$TOLD" ] && echo "waiting for a free game slot" && TOLD=1; sleep 2
done
rm -f "$OUT/game.log"; START=$(date +%s)
timeout ${NK_TIMEOUT:-240} /usr/bin/xvfb-run -a -s "-screen 0 ${W}x${H}x24" "$JH/bin/java" -Xmx${NK_MEM:-2200M} -XX:+UseSerialGC -XX:TieredStopAtLevel=${NK_TIER:-4} \
  --enable-native-access=ALL-UNNAMED --sun-misc-unsafe-memory-access=allow \
  -Dfabric.development=true -Dfabric.defaultModDistributionNamespace=official -Dfabric.gameJarPath="$COMMON" -Dfabric.gameJarPath.client="$CLIENT" \
  -Dfabric.classPathGroups="$G" -Dmixin.debug.export=false -Dniskowoda.script="$SCRIPT" -Dniskowoda.shots="$SHOTS" -Dniskowoda.tools="$ROOT/tools" $NK_JVM \
  -cp "$G:$(cat $OUT/cp.txt)${NK_EXTRA_CP:+:$NK_EXTRA_CP}" net.fabricmc.loader.impl.launch.knot.KnotClient \
  --assetIndex $(ls ~/.gradle/caches/fabric-loom/assets/indexes | grep 26.4.1 | head -1 | sed 's/.json//') --assetsDir ~/.gradle/caches/fabric-loom/assets \
  --gameDir "$OUT/run" --width $W --height $H --username ${NK_NAME:-Tester} --version 26.4.1 --accessToken 0 > "$OUT/game.log" 2>&1 9>&- # a display left behind must not keep the slot
RC=$?
echo "game: exit $RC after $(( $(date +%s) - START ))s, log $OUT/game.log"
grep -E "\[nk-script\]" "$OUT/game.log" | sed 's/.*\[nk-script\]/[nk]/' | tail -${NK_LINES:-60}
grep -nE "(ERROR|FATAL|Exception|Caused by)" "$OUT/game.log" | grep -viE "minecraftservices|authlib|Realms|UnknownHost|Services|Anisotropic|narrator|libflite|Vulkan|BackendCreation|OpenAL|yggdrasil" | head -25
