#!/bin/sh
# The last step of kotlin/compare/calls.sh and swift/compare/calls.sh. For each folder, OUT has a file with a line for each call,
# as the compiler sees it: the file, the place, the name, and where the function is or `outside` for one in a library.
# Usage: compare-calls.sh OUT FOLDER...     Fails when mop says that a call is to something else. What it doesn't resolve is
# compared with `unresolved.txt` next to the folders, so that it shows when that changes.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=$1
shift
: > "$out/wrong.txt"
: > "$out/counts.txt"
: > "$out/unresolved.txt"
: > "$out/before.txt"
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
    END { printf "%-12s %3d right, %d wrong, %d not resolved\n", name, right, bad, left }' "$out/$name.functions" "$out/$name.official" "$out/$name.mop" | tee -a "$out/counts.txt"
  known="$(dirname "$folder")/unresolved.txt"
  [ ! -f "$known" ] || grep "^$name/" "$known" >> "$out/before.txt" || true
done
awk '{ right += $2; bad += $4; left += $6 } END { printf "%-12s %3d right, %d wrong, %d not resolved\n", "all", right, bad, left }' "$out/counts.txt"
if ! diff "$out/before.txt" "$out/unresolved.txt" > "$out/changes.txt"; then
  echo
  echo "Changed since unresolved.txt was written (> isn't resolved anymore or is new, < is resolved or gone):"
  grep '^[<>]' "$out/changes.txt"
  echo "If that's fine, copy $out/unresolved.txt over the one in calls/."
fi
if [ -s "$out/wrong.txt" ]; then
  echo
  echo "Wrong:"
  cat "$out/wrong.txt"
  exit 1
fi
