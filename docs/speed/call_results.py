"""Time single-file queries about types while unrelated files are added, including CLI startup. Nothing is cached by mop.

Every binary runs each case on the same files. `opens` is a control that #72 and later answer by looking for aliases in the
whole project, so it shows what opening the files costs on its own."""

import argparse
from pathlib import Path
from statistics import median
import subprocess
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
    ("swift-miss", "swift", "let item = missing()", 0),
    ("swift-hit", "swift", "let item = load()", 1),
    ("swiftui", "swift", SWIFTUI, 1),
]
API = {
    "kt": """fun load(): String = ""
fun relay() = load()
fun commented(): Int = 1
fun loadLabel(): String = ""
open class Base { fun inherited(): String = "" }
interface Repo { fun fetch(): String }
""",
    "swift": """func load() -> String { "" }
func loadLabel() -> String { "" }
""",
}


def unrelated(i, ending):
    if ending == "kt":
        body = "".join(f"fun method{k}(x: Int): Int = x + 1\n" for k in range(30))
        return f"// commented, and not commented()\nclass Class{i} {{\n{body}}}\n"
    body = "".join(f"func method{k}(x: Int) -> Int {{ x + 1 }}\n" for k in range(30))
    return f"// commented\nstruct Class{i} {{\n{body}}}\n"


def check(binary, root, path):
    start = perf_counter()
    result = subprocess.run([binary, "find", path, "Prop is property", 'Prop typed "String"'], cwd=root, capture_output=True, check=True)
    return 1000 * (perf_counter() - start), len(result.stdout.splitlines())


def compare(root, binaries, sizes, runs):
    (root / ".mop").mkdir()
    for ending, code in API.items():
        (root / f"Api.{ending}").write_text(code)
    print("case,files," + ",".join(f"{b.parent.name}/{b.name}_ms,found" for b in binaries))
    previous = 0
    for count in sizes:
        for i in range(previous, count):
            for ending in API:
                (root / f"Class{i}.{ending}").write_text(unrelated(i, ending))
        previous = count
        for case, ending, code, wanted in CASES:
            path = root / f"Use.{ending}"
            path.write_text(code)
            samples = [[] for _ in binaries]
            found = [0 for _ in binaries]
            # The first run of each isn't counted.
            for i in range(runs + 1):
                for j in range(len(binaries)):
                    k = (i + j) % len(binaries)
                    ms, found[k] = check(binaries[k], root, path.name)
                    samples[k].append(ms)
            path.unlink()
            print(case, count, *(f"{median(s[1:]):.2f},{n}" for s, n in zip(samples, found)), sep=",", flush=True)
            if found[-1] != wanted:
                raise SystemExit(f"The last binary found {found[-1]} in {case} and not {wanted}")
        # A different file with another question each time.
        for k, binary in enumerate(binaries):
            times = []
            for i in range(runs + 1):
                path = root / f"Next{i}.kt"
                path.write_text(f"class Next{i} {{ val item = missing{i}(); fun other() {{ println({i}) }} }}")
                times.append(check(binary, root, path.name)[0])
                path.unlink()
            print("successive", count, f"{binary.parent.name}/{binary.name}", f"{median(times[1:]):.2f}", sep=",", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binaries", type=Path, nargs="+")
    parser.add_argument("--runs", type=int, default=15)
    parser.add_argument("--sizes", type=int, nargs="+", default=[0, 100, 1000])
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        compare(Path(folder), [b.resolve() for b in args.binaries], args.sizes, args.runs)
