#!/bin/sh
# Writes which function each call is to, as the Swift compiler sees it, to OUT/NAME.official for each folder. A line has the file,
# the place, the name, and where the function is or `outside` for one in a library. `blood run mop.checks.main -- calls` uses this.
# Usage: calls.sh OUT FOLDER...     Needs Xcode. Each folder is compiled on its own.
set -eu
export LC_ALL=C
out=$1
shift
for folder; do
  name=$(basename "$folder")
  # Every name with a place, and where what it stands for is declared.
  (cd "$folder" && xcrun swiftc -swift-version 5 -suppress-warnings -typecheck -dump-ast ./*.swift) > "$out/$name.ast" 2>&1 ||
    { grep -A3 ' error: ' "$out/$name.ast" >&2; echo "$name doesn't compile" >&2; exit 1; }
  sed -nE '/\((declref_expr|other_constructor_ref_expr|member_ref_expr|dynamic_member_ref_expr) /{
    / implicit /d
    s/^.* location=(\.\/)?([^ :]+):([0-9]+:[0-9]+) .* decl="[^"]*@(\.\/)?([^" :@]+):([0-9]+:[0-9]+)[" ].*$/\2	\3	-	\5 \6/p
    t
    s/^.* location=(\.\/)?([^ :]+):([0-9]+:[0-9]+) .*$/\2	\3	-	outside/p
  }' "$out/$name.ast" > "$out/$name.official"
done
