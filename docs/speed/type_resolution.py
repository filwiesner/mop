"""Time Swift generic alias lookups with one or more release binaries."""

import argparse
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter


def fixture(count, extension, shared):
    for i in range(count):
        name = "Value" if shared else f"Value{i}"
        if extension:
            yield f"struct Box{i}<T> {{}}\nextension Box{i} {{ typealias {name} = T }}\n"
        else:
            yield f"struct Box{i}<T> {{ typealias {name} = T }}\n"
        yield f'let x{i}: Box{i}<String>.{name} = ""\n'


def compare(folder, binaries, runs):
    rules = folder / ".mop/rules"
    rules.mkdir(parents=True)
    (folder / ".mop/config").write_text("rules .mop/rules\n")
    (rules / "types.mop").write_text("""rule bench.text {
  filed 2026-12-31
  reason "Check generic substitution."
  when swift {
    Prop is property
    Prop typed "String"
  }
  info at Prop "matched"
  swift { bad "let x: String" }
}
""")
    print("case,types," + ",".join(map(str, binaries)))
    for case in ["struct", "extension", "shared"]:
        for n in [400, 800, 1600]:
            (folder / "Uses.swift").write_text("".join(fixture(n, case != "struct", case == "shared")))
            samples = {b: [] for b in binaries}
            for i in range(runs + 1):
                offset = i % len(binaries)
                for binary in binaries[offset:] + binaries[:offset]:
                    start = perf_counter()
                    out = subprocess.check_output([binary, "check", "."], cwd=folder)
                    elapsed = perf_counter() - start
                    if out.count(b"[bench.text]") != n or b"0 not fully checked" not in out:
                        raise RuntimeError(f"{binary} failed {case} at {n}: {out[-200:]!r}")
                    if i:
                        samples[binary].append(elapsed * 1000)
            print(case, n, *(round(median(samples[b]), 2) for b in binaries), sep=",", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", type=Path, nargs="+")
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        compare(Path(temp), [p.resolve() for p in args.binaries], args.runs)
