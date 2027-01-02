#!/bin/sh
# Writes which function each call is to, as the Kotlin compiler sees it, to OUT/NAME.official for each folder. A line has the file,
# the place, the name, and where the function is or `outside` for one in a library. `blood run mop.checks.main -- calls` uses this.
# Usage: calls.sh OUT FOLDER...     Needs Java 17 or later. Each folder is compiled on its own.
set -eu
export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd)
out=$1
shift
. "$here/jars.sh"
mkdir -p "$out/plugin/META-INF/services"
javac -nowarn -cp "$cp" -d "$out/plugin" "$here/Calls.java"
echo Calls > "$out/plugin/META-INF/services/org.jetbrains.kotlin.compiler.plugin.CompilerPluginRegistrar"
java -cp "$cp:$out/plugin" Calls "$out/plugin" "$lib/kotlin-stdlib-$kotlin.jar" "$out" "$@"
