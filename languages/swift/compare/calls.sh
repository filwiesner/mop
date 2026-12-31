#!/bin/sh
# Compares which function `mop` says a call is to with what the Swift compiler says, for the code in calls/.
# Usage: calls.sh [FOLDER...]     Needs Xcode. Each folder is compiled on its own. Writes to out/ next to this script.
set -eu
export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd)
out="$here/out/calls"
rm -rf "$out"
mkdir -p "$out"
[ $# -gt 0 ] || set -- "$here"/calls/*/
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
"$here/../../compare-calls.sh" "$out" "$@"
