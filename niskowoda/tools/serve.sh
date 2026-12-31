#!/bin/bash
# Start a dedicated server with the compiled mod for a short check, then stop it.
#   tools/serve.sh [seconds] [port]        log: /tmp/nk/$NK_AGENT/server.log
# Compile first with tools/check.sh.
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
export NK_AGENT=${NK_AGENT:-lead}; OUT=${NK_OUT:-/tmp/nk/$NK_AGENT}; RUN=$OUT/server
JH=${NK_JAVA:-/usr/lib/jvm/java-25-openjdk-amd64}
mkdir -p "$OUT/res" "$RUN"; rsync -a --delete src/main/resources/ "$OUT/res/main/"; sed -i 's/\${version}/0.0.0-dev/' "$OUT/res/main/fabric.mod.json"
rm -rf "$RUN/world"; printf 'level-type=niskowoda:arena\ngamemode=adventure\nspawn-protection=0\nonline-mode=false\nserver-port=%s\nserver-ip=127.0.0.1\n' "${2:-25599}" > "$RUN/server.properties"
COMMON=$(ls $PWD/.gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-common-*/26.4.1/minecraft-common-*-26.4.1.jar | grep -v sources | head -1); G="$OUT/classes:$OUT/res/main"
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
( sleep "${1:-40}"; echo stop ) | ( cd "$RUN" && timeout $((${1:-40} + 60)) "$JH/bin/java" -Xmx2G -Dfabric.development=true -Dfabric.defaultModDistributionNamespace=official -Dfabric.gameJarPath="$COMMON" -Dfabric.classPathGroups="$G" $NK_JVM \
  -cp "$G:$(tr ':' '\n' < "$OUT/cp.txt" | grep -v clientOnly | paste -sd:)" net.fabricmc.loader.impl.launch.knot.KnotServer nogui ) > "$OUT/server.log" 2>&1
echo "server: exit $?"; grep -E "Done|ERROR|Exception|WARN|niskowoda|Stopping" "$OUT/server.log" | head -${NK_LINES:-40}
