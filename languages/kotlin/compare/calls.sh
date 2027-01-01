#!/bin/sh
# Compares which function `mop` says a call is to with what the Kotlin compiler says, for the code in calls/.
# Usage: calls.sh [FOLDER...]     Needs Java 17 or later. Each folder is compiled on its own. Writes to out/ next to this script.
set -eu
export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd)
out="$here/out/calls"
. "$here/jars.sh"
rm -rf "$out"
mkdir -p "$out/plugin/META-INF/services"
javac -nowarn -cp "$cp" -d "$out/plugin" "$here/Calls.java"
echo Calls > "$out/plugin/META-INF/services/org.jetbrains.kotlin.compiler.plugin.CompilerPluginRegistrar"
[ $# -gt 0 ] || set -- "$here"/calls/*/
for folder; do
  name=$(basename "$folder")
  java -cp "$cp:$out/plugin" Calls "$out/plugin" "$lib/kotlin-stdlib-$kotlin.jar" "$out/classes/$name" "$folder"/*.kt > "$out/$name.official" 2> "$out/errors.txt" ||
    { cat "$out/errors.txt" >&2; echo "$name doesn't compile" >&2; exit 1; }
done
"$here/../../compare-calls.sh" "$out" "$@"
