"""Time queries about types in one file and in a whole project while unrelated files are added, including CLI startup, and
measure their memory. Nothing is cached by mop.

Every binary runs each case on the same files. `opens` is a control that #72 and later answer by looking for aliases in the
whole project, so it shows what opening the files costs on its own."""

import argparse
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

COMPOSE = """package app
import androidx.compose.runtime.*
import loadLabel
@Composable
fun Screen(model: Model, onOpen: (Int) -> Unit) {
    val state by model.state.collectAsState()
    val scroll = rememberScrollState()
    val title = remember(state) { makeTitle(state) }
    Column(Modifier.verticalScroll(scroll)) {
        Text(title)
        val label = loadLabel()
        Button(onClick = { onOpen(1) }) { Text(label) }
    }
}
"""
SWIFTUI = """import SwiftUI
struct Screen: View {
    @State private var isOpen = false
    let model: Model
    var body: some View {
        let label = loadLabel()
        VStack { Text(label); Button("Open") { isOpen.toggle() } }.padding()
    }
}
"""

# Name, extension, the file that's checked, and how many properties in it are a `String`.
CASES = [
    ("literal", "kt", "val item = 1", 0),
    ("opens", "kt", "val item: Other = other", 0),
    ("miss", "kt", "val item = missing()", 0),
    ("hit", "kt", "val item = load()", 1),
    ("hit+println", "kt", "val item = load()\nfun unrelated() { println(1) }", 1),
    ("miss-in-class", "kt", "class Use { val item = missing() }", 0),
    ("hit-in-class", "kt", "class Use { val item = load() }", 1),
    ("hit-inherited", "kt", "class Use : Base() { val item = inherited() }", 1),
    ("hit-receiver", "kt", "class Use(val repo: Repo) { val item = repo.fetch() }", 1),
    ("transitive", "kt", "val item = relay()", 1),
    ("comments", "kt", "val item = commented()", 0),
    ("common-name", "kt", "val item = method1(1)", 0),
    ("compose", "kt", COMPOSE, 1),
    # The file with `loadNext` also has a function that leads to a name that all files declare.
    ("hit-next-to-common", "kt", "val item = loadNext()", 1),
    ("hit-over-common", "kt", "val item = load()\nfun unused(c: Class1) = c.method1(1)", 1),
    # Nothing in another file can be meant by these.
    ("local-private", "kt", 'private fun load(): String = ""\nval item = load()', 1),
    ("local-member", "kt", 'class Use { private fun load(x: Int): String = ""\nval item = load(1) }', 1),
    # Something in another file can. In a class, that could be an extension.
    ("local-in-class", "kt", 'private fun load(): String = ""\nclass Use { val item = load() }', 1),
    ("local-overload", "kt", 'private fun load(x: Int): String = ""\nval item = load(1)', 1),
    ("argument", "kt", "val name = load()\nval item = convert(name)\nval other = convert(1)", 1),
    ("large", "kt", "val item = load()\nclass Use {\n" + "".join(f"fun other{i}(x: Int) {{ println(x) }}\n" for i in range(5000)) + "}", 1),
    ("swift-miss", "swift", "let item = missing()", 0),
    ("swift-hit", "swift", "let item = load()", 1),
    ("swiftui", "swift", SWIFTUI, 1),
]
API = {
    "kt": """fun load(): String = ""
fun relay() = load()
fun commented(): Int = 1
fun loadLabel(): String = ""
fun convert(x: String): String = x
fun convert(x: Int): Int = x
open class Base { fun inherited(): String = "" }
interface Repo { fun fetch(): String }
""",
    "swift": """func load() -> String { "" }
func loadLabel() -> String { "" }
""",
}

# `Api.kt` leads nowhere else, so this has its own file.
NEXT = """fun loadNext(): String = ""
fun unused(c: Class1) = c.method1(1)
"""
# Name, what one more file for each class has, and how many properties in the project are a `String`, by the number of classes.
FULL = [
    ("full-literal", lambda i: f"val literal{i} = 1", lambda n: 0),
    ("full-calls", lambda i: f"val called{i} = load()", lambda n: n),
    ("full-members", lambda i: f"fun f{i}(c: Class{i}) {{ val called = c.method1(1) }}", lambda n: 0),
]
# A different file with another question each time.
SUCCESSIVE = "successive"
NAMES = [c[0] for c in CASES] + [SUCCESSIVE] + [c[0] for c in FULL]


def unrelated(i, ending):
    if ending == "kt":
        body = "".join(f"fun method{k}(x: Int): Int = x + 1\n" for k in range(30))
        return f"// commented, and not commented()\nclass Class{i} {{\n{body}}}\n"
    body = "".join(f"func method{k}(x: Int) -> Int {{ x + 1 }}\n" for k in range(30))
    return f"// commented\nstruct Class{i} {{\n{body}}}\n"


def check(binary, root, path):
    """Milliseconds, peak memory in MB and the number of findings."""
    read, write = os.pipe()
    start = perf_counter()
    process = subprocess.Popen([binary, "find", path, "Prop is property", 'Prop typed "String"'], cwd=root, stdout=write, stderr=subprocess.DEVNULL)
    os.close(write)
    with os.fdopen(read, "rb") as out:
        found = len(out.read().splitlines())
    _, status, usage = os.wait4(process.pid, 0)
    ms = 1000 * (perf_counter() - start)
    process.returncode = os.waitstatus_to_exitcode(status)
    if process.returncode != 0:
        raise SystemExit(f"{binary} failed on {path}")
    return ms, usage.ru_maxrss / (1_000_000 if sys.platform == "darwin" else 1000), found


def measure(case, count, binaries, root, path, wanted, runs):
    """Prints the medians of each binary, which take turns. The first run of each isn't counted."""
    samples = [[] for _ in binaries]
    for i in range(runs + 1):
        for j in range(len(binaries)):
            k = (i + j) % len(binaries)
            samples[k].append(check(binaries[k], root, path))
    print(case, count, *(f"{median(x[0] for x in s[1:]):.2f},{median(x[1] for x in s[1:]):.1f},{s[0][2]}" for s in samples), sep=",", flush=True)
    found = [{x[2] for x in s} for s in samples]
    if found[-1] != {wanted}:
        raise SystemExit(f"The last binary found {found[-1]} in {case} and not {wanted}")
    if any(f != found[-1] for f in found):
        print(f"{case} with {count} files: the binaries find {found}, so they don't do the same work", file=sys.stderr)


def compare(root, binaries, sizes, runs, cases):
    (root / ".mop").mkdir()
    for ending, code in API.items():
        (root / f"Api.{ending}").write_text(code)
    (root / "Next.kt").write_text(NEXT)
    print("case,files," + ",".join(f"{b.parent.name}/{b.name}_ms,mb,found" for b in binaries))
    previous = 0
    for count in sizes:
        for i in range(previous, count):
            for ending in API:
                (root / f"Class{i}.{ending}").write_text(unrelated(i, ending))
        previous = count
        for case, ending, code, wanted in CASES:
            if case not in cases:
                continue
            path = root / f"Use.{ending}"
            path.write_text(code)
            measure(case, count, binaries, root, path.name, wanted, runs)
            path.unlink()
        for binary in binaries if SUCCESSIVE in cases else []:
            times = []
            for i in range(runs + 1):
                path = root / f"Next{i}.kt"
                path.write_text(f"class Next{i} {{ val item = missing{i}(); fun other() {{ println({i}) }} }}")
                times.append(check(binary, root, path.name)[0])
                path.unlink()
            print(SUCCESSIVE, count, f"{binary.parent.name}/{binary.name}", f"{median(times[1:]):.2f}", sep=",", flush=True)
        (root / "more").mkdir()
        for case, code, wanted in FULL:
            if case not in cases:
                continue
            for i in range(count):
                (root / "more" / f"More{i}.kt").write_text(code(i))
            measure(case, count, binaries, root, ".", wanted(count), runs)
        for path in (root / "more").iterdir():
            path.unlink()
        (root / "more").rmdir()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", type=Path, nargs="+")
    parser.add_argument("--runs", type=int, default=15)
    parser.add_argument("--sizes", type=int, nargs="+", default=[0, 100, 1000])
    parser.add_argument("--cases", nargs="+", default=NAMES, choices=NAMES, metavar="CASE", help="only these: " + ", ".join(NAMES))
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        compare(Path(folder), [b.resolve() for b in args.binaries], sorted(args.sizes), args.runs, args.cases)
