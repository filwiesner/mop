"""Time a single-file query with unrelated Kotlin files, including CLI startup."""

import argparse
import os
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter


def compare(root, binaries, runs):
    # Keep one-time executable verification out of the empty-cache measurement.
    for binary in binaries:
        subprocess.run([binary, "help"], cwd=root, capture_output=True, check=True)
    (root / ".mop").mkdir()
    (root / "Api.kt").write_text('fun load(): String = ""\n')
    methods = "".join(f"fun method{i}(x: Int): Int = x + 1\n" for i in range(30))
    print("case,files,binary,first_ms,warm_ms,findings")
    previous = 0
    for count in (0, 100, 1000):
        for i in range(previous, count):
            (root / f"Class{i}.kt").write_text(f"class Class{i} {{\n{methods}}}\n")
        previous = count
        for case, expr in [("miss", "libraryCall()"), ("hit", "load()"), ("literal", "1")]:
            (root / "Use.kt").write_text(f"val item = {expr}\n")
            samples = {b: [] for b in binaries}
            found = {}
            for i in range(runs + 1):
                offset = i % len(binaries)
                for j in range(len(binaries)):
                    k = (j + offset) % len(binaries)
                    b = binaries[k]
                    env = dict(os.environ, XDG_CACHE_HOME=str(root / f"cache-{k}-{count}-{case}"))
                    cmd = [b, "find", "Use.kt", "Prop is property", 'Prop typed "String"']
                    start = perf_counter()
                    result = subprocess.run(cmd, env=env, cwd=root, capture_output=True, check=True)
                    samples[b].append(1000 * (perf_counter() - start))
                    hits = len(result.stdout.splitlines())
                    if hits != found.setdefault(b, hits) or (hits and case != "hit"):
                        raise RuntimeError(result)
            for b, times in samples.items():
                print(case, count, b.name, round(times[0], 2), round(median(times[1:]), 2), found[b], sep=",")
            if found[binaries[-1]] != int(case == "hit"):
                raise RuntimeError("Last binary must resolve load()")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", type=Path, nargs="+")
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        compare(Path(folder), [b.resolve() for b in args.binaries], args.runs)
