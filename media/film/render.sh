#!/usr/bin/env bash
# render.sh [OUT.mp4]: renders the film, and checks it. The first time, this downloads Bloodshot.
# It goes to ~/.cache/mop-film, or to $BLOODSHOT.
set -euo pipefail

film=$(cd "$(dirname "$0")" && pwd)
out=${1:-mop.mp4}
case $out in /*) ;; *) out=$PWD/$out ;; esac
bloodshot=${BLOODSHOT:-$HOME/.cache/mop-film/bloodshot}

if [ ! -d "$bloodshot" ]; then
  git clone --quiet https://github.com/anomalyco/bloodshot "$bloodshot"
  git -C "$bloodshot" checkout --quiet 476feb6c4628605832fedeeea257ca92ed5d82a7
  (cd "$bloodshot" && ./scripts/bloodshot setup --no-oidn)
fi

cd "$bloodshot"
rm -rf src/examples/studies/mop
mkdir -p src/examples/studies/mop assets/fonts/mop assets/sounds/mop
uv run --quiet "$film/tools/voices.py" assets/sounds/mop/voices.wav
cp "$film"/*.blood src/examples/studies/mop/
cp "$film"/../fonts/*.ttf assets/fonts/mop/

./scripts/bloodshot build mop
./scripts/bloodshot verify mop
./scripts/bloodshot render mop "$out"

# Nothing may flash. The other checks can complain, such as `hf_floor`, because the sound has so little treble.
ffmpeg -v error -y -i "$out" -vn -c:a pcm_s16le target/mop.wav
./scripts/bloodshot qa --video "$out" --audio target/mop.wav --json > target/mop-qa.json || true
python3 - target/mop-qa.json <<'PY'
import re, sys
text = open(sys.argv[1]).read()
spans = re.findall(r'"start_frame":(\d+),"end_frame":(\d+),"peak_flashes_per_s":(\d+).*?"warning":(\w+)', text)
bad = [(int(a) / 60, int(b) / 60, n) for a, b, n, warning in spans if warning == "false"]
for a, b, n in bad:
    print(f"flashes {n} times a second from {a:.2f} to {b:.2f} s")
if '"flash_spans"' not in text:
    sys.exit("couldn't check for flashing")
print("sound checks that failed:", ", ".join(re.findall(r'"(\w+)":false', "".join(re.findall(r'"checks":\{[^}]*\}', text)))) or "none")
sys.exit("the film flashes" if bad else 0)
PY
