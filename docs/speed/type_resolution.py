"""Time Swift and Kotlin alias lookups with one or more release binaries."""

import argparse
from pathlib import Path
import re
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter


# Each case with its numbers of types.
CASES = {
    "struct": [400, 800, 1600],
    "extension": [400, 800, 1600],
    "shared": [400, 800, 1600],
    "unqualified-shared": [400, 800, 1600, 3200],
    "unqualified-unique": [400, 800, 1600, 3200],
    "kotlin-unqualified-shared": [400, 800, 1600, 3200],
    "kotlin-unqualified-unique": [400, 800, 1600, 3200],
}


def unqualified_fixture(count, shared, kotlin):
    for i in range(count):
        name = "Value" if shared else f"Value{i}"
        if kotlin:
            yield f'class Box{i} {{\n    typealias {name} = String\n    val x: {name} = ""\n}}\n'
        else:
            yield f"struct Box{i} {{\n    typealias {name} = String\n    let x: {name}\n}}\n"


def fixture(count, case):
    if "unqualified" in case:
        yield from unqualified_fixture(count, case.endswith("shared"), case.startswith("kotlin"))
        return
    extension, shared = case != "struct", case == "shared"
    for i in range(count):
        name = "Value" if shared else f"Value{i}"
        if extension:
            yield f"struct Box{i}<T> {{}}\nextension Box{i} {{ typealias {name} = T }}\n"
        else:
            yield f"struct Box{i}<T> {{ typealias {name} = T }}\n"
        yield f'let x{i}: Box{i}<String>.{name} = ""\n'


def inherited_fixture(count, inherits):
    yield "typealias Label = String\nclass Base {\n"
    for i in range(count):
        yield f"    typealias V{i} = Int\n"
    yield "}\n"
    base = ": Base" if inherits else ""
    for i in range(count):
        yield f"class Child{i}{base} {{ typealias Made = Label }}\n"
    yield 'let a: Child0.Made = ""\n'


def compare_inherited(folder, binaries, runs):
    """Time and peak RSS of each process, from macOS's /usr/bin/time."""
    columns = (f"{b} {unit}" for unit in ("ms", "MiB") for b in binaries)
    print("case,classes," + ",".join(columns))
    for case, inherits in (("inherited", True), ("control", False)):
        for n in [200, 400, 800]:
            (folder / "Uses.swift").write_text("".join(inherited_fixture(n, inherits)))
            samples = {b: [] for b in binaries}
            for i in range(runs + 1):
                offset = i % len(binaries)
                for binary in binaries[offset:] + binaries[:offset]:
                    command = ["/usr/bin/time", "-l", binary, "find", ".", "Prop is property", 'Prop typed "String"']
                    start = perf_counter()
                    done = subprocess.run(command, cwd=folder, capture_output=True, check=True)
                    elapsed = perf_counter() - start
                    expected = f'Uses.swift:{2 * n + 4}:5: let a: Child0.Made = ""\n'
                    if done.stdout != expected.encode() or b"1 found in 1 files\n" not in done.stderr:
                        raise RuntimeError(f"{binary} failed {case} at {n}: {done.stdout[-200:]!r}")
                    peak = int(re.search(rb"(\d+) +maximum resident set size", done.stderr)[1])
                    if i:
                        samples[binary].append((elapsed * 1000, peak / 2**20))
            values = (round(median(s[k] for s in samples[b]), 2) for k in (0, 1) for b in binaries)
            print(case, n, *values, sep=",", flush=True)


def compare(folder, binaries, runs, cases):
    rules = folder / ".mop/rules"
    rules.mkdir(parents=True)
    (folder / ".mop/config").write_text("rules .mop/rules\n")
    (rules / "types.mop").write_text("""rule bench.text {
  filed 2026-12-31
  reason "Check generic substitution."
  when {
    Prop is property
    Prop typed "String"
  }
  info at Prop "matched"
  swift { bad "let x: String" }
  kotlin { bad "val x: String" }
}
""")
    print("case,types," + ",".join(map(str, binaries)))
    for case in cases:
        for n in CASES[case]:
            source = folder / ("Uses.kt" if case.startswith("kotlin") else "Uses.swift")
            source.write_text("".join(fixture(n, case)))
            # The line of each alias use, and the column of its name.
            if "unqualified" in case:
                places = [(4 * i + 3, 9) for i in range(n)]
            else:
                size = 2 if case == "struct" else 3
                places = [(size * (i + 1), 5) for i in range(n)]
            expected = [f"{source.name}:{line}:{column}: info: matched [bench.text]".encode() for line, column in places]
            summary = f"1 files: {n} findings, 0 ignored, 0 not fully checked\n".encode()
            samples = {b: [] for b in binaries}
            for i in range(runs + 1):
                offset = i % len(binaries)
                for binary in binaries[offset:] + binaries[:offset]:
                    start = perf_counter()
                    out = subprocess.check_output([binary, "check", "."], cwd=folder)
                    elapsed = perf_counter() - start
                    found = [line for line in out.splitlines() if line.startswith(b"Uses.")]
                    if found != expected or not out.endswith(summary):
                        raise RuntimeError(f"{binary} failed {case} at {n}: {out[-200:]!r}")
                    if i:
                        samples[binary].append(elapsed * 1000)
            print(case, n, *(round(median(samples[b]), 2) for b in binaries), sep=",", flush=True)
            source.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", type=Path, nargs="+")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--cases", nargs="+", default=list(CASES), choices=list(CASES), metavar="CASE", help="only these: " + ", ".join(CASES))
    parser.add_argument("--inherited", action="store_true", help="measure inherited aliases instead (macOS)")
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        binaries = [p.resolve() for p in args.binaries]
        if args.inherited:
            compare_inherited(Path(temp), binaries, args.runs)
        else:
            compare(Path(temp), binaries, args.runs, args.cases)
