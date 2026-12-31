#!/bin/sh
# The last step of kotlin/compare/calls.sh and swift/compare/calls.sh. For each folder, OUT has a file with a line for each call,
# as the compiler sees it: the file, the place, the name, and where the function is or `outside` for one in a library.
# Usage: compare-calls.sh OUT FOLDER...     Fails when mop says that a call is to something else.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=$1
shift
: > "$out/wrong.txt"
: > "$out/unresolved.txt"
for folder; do
  name=$(basename "$folder")
  "$here/../mop" facts "$folder" --calls > "$out/$name.mop"
  # Calls of parameters and properties aren't about functions.
  "$here/../mop" facts "$folder" | awk -F'\t' '$3 == "function"' > "$out/$name.functions"
  awk -F'\t' -v name="$name" -v wrong="$out/wrong.txt" -v unresolved="$out/unresolved.txt" '
    { sub(/.*\//, "", $1); key = $1 ":" $2 }
    FILENAME == ARGV[1] { functions[$1 " " $2] = 1; next }
    FILENAME == ARGV[2] { official[key] = $4; next }
    { said = $4; sub(/.*\//, "", said); wanted = (key in official) ? official[key] : "outside"
      if (said == "ambiguous" || said == "unknown") {
        if (!(wanted in functions)) next
        left++; print name "/" key, $3 ": it is to " wanted ", and mop says " said >> unresolved
      } else if (said == wanted) right++
      else { bad++; print name "/" key, $3 ": it is to " wanted ", and mop says " said >> wrong } }
    END { printf "%-12s %3d right, %d wrong, %d not resolved\n", name, right, bad, left }' "$out/$name.functions" "$out/$name.official" "$out/$name.mop"
done
if [ -s "$out/unresolved.txt" ]; then
  echo
  echo "Not resolved, which is fine but could be better:"
  cat "$out/unresolved.txt"
fi
if [ -s "$out/wrong.txt" ]; then
  echo
  echo "Wrong:"
  cat "$out/wrong.txt"
  exit 1
fi
