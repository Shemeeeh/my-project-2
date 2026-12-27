#!/bin/bash
# Compile the mod with javac (seconds, no Gradle).
#   tools/check.sh                     everything
#   tools/check.sh hero/hopsa ...      only core + the named packages (hero/<id>), so another
#                                      author's half-finished hero cannot break your build
# Output goes to $NK_OUT (default /tmp/nk/$NK_AGENT). Set NK_AGENT to your own name when several people work at once.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
export NK_AGENT=${NK_AGENT:-lead}; OUT=${NK_OUT:-/tmp/nk/$NK_AGENT}
JH=${NK_JAVA:-/usr/lib/jvm/java-25-openjdk-amd64}
mkdir -p "$OUT"
CP=$(tail -n +3 build/dev-classpath.txt | grep -v '/build/' | paste -sd:)
echo "$CP" > "$OUT/cp.txt"
SRC=$(find src/main/java src/client/java -name '*.java')
if [ $# -gt 0 ]; then
  SRC=$(echo "$SRC" | grep -vE '/hero/(hopsa|krynia|kafel|pomalu|sirkiel|zefka|bolko|glusza)/' || true)
  for p in "$@"; do SRC="$SRC $(find src/main/java src/client/java -path "*/$p/*" -name '*.java')"; done
fi
rm -rf "$OUT/classes.new"; mkdir -p "$OUT/classes.new"
unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
if "$JH/bin/javac" -nowarn -proc:none --release 25 -Xlint:-options -Xmaxerrs 60 -cp "$CP" -d "$OUT/classes.new" $SRC 2> "$OUT/javac.log"; then
  rm -rf "$OUT/classes"; mv "$OUT/classes.new" "$OUT/classes"; echo "check: OK"
else grep -v '^Note:' "$OUT/javac.log" | head -${NK_LINES:-80}; echo "check: FAILED"; exit 1; fi
