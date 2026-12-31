#!/bin/sh
# Compares mop's reading of a Kotlin codebase with the Kotlin compiler's own parser.
# Usage: run.sh PATH_TO_GIT_REPO     Needs Java 17 or later. Writes to out/ next to this script.
# Lines starting with < are the compiler's and lines starting with > are mop's.
set -eu
# Both sides have to be sorted the same way.
unset LC_ALL
export LC_COLLATE=C
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$1" && pwd)
out="$here/out"
mkdir -p "$out"
. "$here/jars.sh"
"$here/../../../mop" facts "$repo" | grep -E '^[^	]*\.kts?	' |
  # The compiler's side doesn't list some parts of other things, or say what's empty.
  awk -F'\t' '$3 !~ /^(argument|lambda|default)$/ && !($3 == "receiver" && $5 ~ /^in=(call|reference) /) && !($3 == "annotation" && $5 !~ /^in=(type|type-argument|type-parameter|supertype|receiver|input|result|accessor) /)' |
  sed -E 's/	inferred=[^	]*$//
  /	(comment|doc|tag)	|	in=tag /s/	written=[^	]*//
  /	(function|init|constructor|accessor|catch|tag)	/{
    s/	words=empty(	|$)/\1/
    s/(	words=[^	]*),empty/\1/
    s/(	words=)empty,/\1/
  }' | sort > "$out/mop-all.txt" || true
(cd "$repo" && git -c core.quotepath=off ls-files -co --exclude-standard '*.kt' '*.kts') |
  java -cp "$cp" "$here/Facts.java" "$repo" > "$out/official-all.txt" 2> "$out/errors.txt" ||
  { echo "the official parser stopped; see $out/errors.txt" >&2; exit 1; }

# Broken files only need to be noticed. Everything else has to match exactly.
broken() { awk -F'\t' '$3 == "not-fully-checked" { print $1 }' "$1" | sort -u; }
broken "$out/official-all.txt" > "$out/broken.txt"
broken "$out/mop-all.txt" > "$out/noticed.txt"
valid() { awk -F'\t' 'FILENAME == ARGV[1] { skip[$1] = 1; next } !($1 in skip)' "$out/broken.txt" "$1" | sort; }
valid "$out/official-all.txt" > "$out/official.txt"
valid "$out/mop-all.txt" > "$out/mop.txt"
diff "$out/official.txt" "$out/mop.txt" > "$out/diff.txt" || true
comm -23 "$out/broken.txt" "$out/noticed.txt" > "$out/unnoticed.txt"
count() { wc -l < "$1" | tr -d ' '; }
echo "valid files:  $(count "$out/official.txt") facts, $(grep -c '^<' "$out/diff.txt") missing, $(grep -c '^>' "$out/diff.txt") extra (diff.txt)"
echo "broken files: $(count "$out/broken.txt"), $(count "$out/unnoticed.txt") not noticed (unnoticed.txt)"
