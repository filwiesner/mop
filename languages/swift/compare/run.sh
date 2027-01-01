#!/bin/sh
# Compares mop's reading of a Swift codebase with the Swift compiler's own parser, which comes with Xcode.
# Usage: run.sh PATH_TO_GIT_REPO     Writes to out/ next to this script.
# Lines starting with < are the compiler's and lines starting with > are mop's.
set -eu
export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$1" && pwd)
out="$here/out"
mkdir -p "$out"
if [ ! -x "$out/facts" ] || [ "$here/Facts.swift" -nt "$out/facts" ]; then
  host=$(dirname "$(dirname "$(xcrun --find swiftc)")")/lib/swift/host
  xcrun swiftc -O -swift-version 5 -I "$host" -L "$host" -lSwiftSyntax -lSwiftParser -lSwiftOperators \
    -Xlinker -rpath -Xlinker "$host" "$here/Facts.swift" -o "$out/facts"
fi
"$here/../../../mop" facts "$repo" | grep -E '^[^	]*\.swift	' > "$out/mop-raw.txt" || true
# The same six columns as the compiler's: names without what's before them, what it's in by place, and written types.
awk -F'\t' '
  BEGIN { OFS = "\t"; split("class struct enum actor protocol enum-entry extension function init deinit parameter property accessor type result supertype annotation argument call reference macro lambda array dictionary element entry key assignment operation ternary if guard switch return throw break continue loop do catch defer try await", k, " "); for (i in k) kinds[k[i]] = 1
    split("lambda array dictionary element entry key assignment ternary if guard switch return throw break continue loop do catch defer try await extension type result supertype", k, " "); for (i in k) nameless[k[i]] = 1
    split("class struct enum actor protocol enum-entry extension function init deinit parameter property accessor supertype macro", k, " "); for (i in k) holders[k[i]] = 1 }
  $3 == "not-fully-checked" { print $1, $2, $3; next }
  !($3 in kinds) { next }
  { name = ($3 in nameless) ? "" : $4; owner = ""; written = ""
    if ($3 == "call" || $3 == "reference") sub(/.*\./, "", name)
    gsub(/[ `]/, "", name)
    for (i = 5; i <= NF; i++) { if ($i ~ /^in=/) { owner = $i; sub(/.*@/, "", owner); within = $i } if ($i ~ /^written=/) written = substr($i, 9) }
    if ($3 == "type" && within !~ /^in=(property|parameter) /) next
    # Attributes are in a declaration or supertype. The compiler says what that is in.
    if ($3 in holders) around[$1, $2] = owner
    if ($3 == "annotation") { holder = within; sub(/^in=/, "", holder); sub(/[ @].*/, "", holder); if (!(holder in holders)) next; owner = around[$1, owner] }
    if ($3 != "type" && $3 != "result" && $3 != "supertype") written = ""
    if ($3 == "result" && (written == "" || within !~ /^in=function /)) next
    # These are in a part of something: an argument, the `do` or a collection.
    if ($3 == "lambda" || $3 == "catch" || $3 == "element" || $3 == "entry" || $3 == "key") owner = ""
    print $1, $2, $3, name, owner, written }' "$out/mop-raw.txt" | sort > "$out/mop-all.txt"
(cd "$repo" && git -c core.quotepath=off ls-files -co --exclude-standard '*.swift') | grep -v -E '(^|/)\.' | "$out/facts" "$repo" | sort > "$out/official-all.txt"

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
