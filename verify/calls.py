"""Compares which function mop says each call is to with what the compilers say, for the projects in
`languages/*/compare/calls`.

The compilers' answers are in `expected.txt` next to those, with what they were made from. mop always runs again."""

from collections import namedtuple
import hashlib
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from common import Failed, MOP, ROOT, Skipped, run

# `target` is the file and place of the function, or `outside` for one in a library.
Call = namedtuple("Call", "place name target")
Expected = namedtuple("Expected", "compiler tools folders")
Folder = namedtuple("Folder", "sources calls")
Compared = namedtuple("Compared", "right wrong unresolved")


def digest(files):
    out = hashlib.sha256()
    for f in sorted(f for f in files if not f.name.startswith(".")):
        code = f.read_bytes()
        out.update(f"{f.name}\0{len(code)}\0".encode() + code)
    return out.hexdigest()[:16]


class Language:
    def __init__(self, name, tools, root=ROOT):
        self.name = name
        self.compare = root / "languages" / name / "compare"
        self.calls = self.compare / "calls"
        self.tools = [self.compare / t for t in tools]

    def folders(self):
        return {f.name: f for f in sorted(self.calls.iterdir()) if f.is_dir()}

    def compiler(self):
        """Which compiler would answer now, or nothing when there isn't one."""
        if self.name == "kotlin":
            return "Kotlin " + re.search(r"^kotlin=(\S+)", (self.compare / "jars.sh").read_text(), re.M)[1]
        if not shutil.which("xcrun"):
            return None
        said = subprocess.run(["xcrun", "swiftc", "--version"], capture_output=True, text=True)
        version = re.search(r"Swift version .*", said.stdout)
        return version[0].strip() if version else None

    def compile(self, names):
        """The compiler's answers for these folders."""
        if self.name == "kotlin" and not shutil.which("javac"):
            raise Skipped("needs Java 17 or later")
        if self.name == "swift" and not self.compiler():
            raise Skipped("needs a Mac with Xcode")
        out = {}
        with TemporaryDirectory() as temp:
            run("sh", self.compare / "calls.sh", temp, *(self.calls / n for n in names))
            for n in names:
                with open(f"{temp}/{n}.official", encoding="utf-8") as f:
                    rows = {tuple(line.rstrip("\n").split("\t")) for line in f}
                if not rows:
                    raise Failed(f"The compiler says nothing about {self.name}/{n}")
                out[n] = [Call(f"{file}:{place}", name, target) for file, place, name, target in sorted(rows, key=in_order)]
        return out

    def read(self):
        """What's in `expected.txt`."""
        compiler, tools, folders = "", "", {}
        path = self.calls / "expected.txt"
        for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
            kind, *rest = line.split("\t")
            if kind == "compiler":
                compiler = rest[0]
            elif kind == "tools":
                tools = rest[0]
            elif kind == "folder":
                calls = []
                folders[rest[0]] = Folder(rest[1], calls)
            elif not kind.startswith("#"):
                calls.append(Call(kind, *rest))
        return Expected(compiler, tools, folders)

    def write(self, answers):
        lines = [
            "# What the compiler says each call is to. `python3 verify calls --refresh` writes this.",
            f"compiler\t{self.compiler()}",
            f"tools\t{digest(self.tools)}",
        ]
        for name, folder in self.folders().items():
            lines.append(f"folder\t{name}\t{digest(folder.iterdir())}")
            lines += ["\t".join(call) for call in answers[name]]
        (self.calls / "expected.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def stale(self, expected):
        """Why each folder's answers can't be used, by its name."""
        now = self.compiler()
        everywhere = []
        if now and now != expected.compiler:
            everywhere.append(f"the compiler is {now} and was {expected.compiler or 'never asked'}")
        if digest(self.tools) != expected.tools:
            everywhere.append("the scripts that ask the compiler changed")
        out = {}
        for name, folder in self.folders().items():
            why = list(everywhere)
            if name not in expected.folders:
                why.append("it's new")
            elif digest(folder.iterdir()) != expected.folders[name].sources:
                why.append("its code changed")
            if why:
                out[name] = " and ".join(why)
        for name in expected.folders:
            if name not in self.folders():
                out[name] = "it's gone"
        return out


def in_order(row):
    line, column = row[1].split(":")
    return row[0], int(line), int(column), row[2:]


LANGUAGES = {
    "kotlin": Language("kotlin", ["Calls.java", "calls.sh", "jars.sh"]),
    "swift": Language("swift", ["calls.sh"]),
}


def compare(facts, calls, official):
    """Compares what `mop facts` and `mop facts --calls` print with the compiler's answers."""
    short = lambda path: path.rsplit("/", 1)[-1]
    rows = [line.split("\t") for line in facts.splitlines()]
    functions = {f"{short(r[0])} {r[1]}" for r in rows if r[2] == "function"}
    wanted = {c.place: c.target for c in official}
    right, wrong, unresolved = 0, [], []
    for file, place, name, said in (line.split("\t")[:4] for line in calls.splitlines()):
        key, said = f"{short(file)}:{place}", short(said)
        target = wanted.get(key, "outside")
        note = f"{key} {name}: it is to {target}, and mop says {said}"
        if said in ("ambiguous", "unknown"):
            # Calls of parameters and properties aren't about functions.
            if target in functions:
                unresolved.append(note)
        elif said == target:
            right += 1
        else:
            wrong.append(note)
    return Compared(right, wrong, unresolved)


def check(language, mop=MOP, names=(), accept=False):
    """Compares mop with `expected.txt`. Gives a summary, and what changed about the calls that mop doesn't resolve."""
    expected = language.read()
    stale = language.stale(expected)
    if stale:
        why = "\n".join(f"  {name}: {reason}" for name, reason in stale.items())
        raise Failed(f"The compiler has to be asked again about these in {language.name}:\n{why}\nRun `python3 verify calls {language.name} --refresh`, and check what that changes.")
    names = names or list(language.folders())
    if not set(names) <= set(language.folders()):
        raise Failed(f"{language.name} has no such folder. These are there: {' '.join(language.folders())}")
    right, wrong, unresolved = 0, [], []
    for name in names:
        folder = language.calls / name
        one = compare(run(mop, "facts", folder), run(mop, "facts", folder, "--calls"), expected.folders[name].calls)
        right += one.right
        wrong += [f"{name}/{w}" for w in one.wrong]
        unresolved += [f"{name}/{u}" for u in one.unresolved]
    if wrong:
        raise Failed(f"mop picks the wrong function in {language.name}:\n" + "\n".join(f"  {w}" for w in wrong))
    if not right:
        raise Failed(f"mop resolves nothing in {language.name}")
    list_ = language.calls / "unresolved.txt"
    before = [line for line in list_.read_text(encoding="utf-8").splitlines() if line.split("/")[0] in names]
    if accept:
        list_.write_text("\n".join(unresolved) + "\n", encoding="utf-8")
        before = unresolved
    changes = [f"  resolved or gone: {b}" for b in before if b not in unresolved]
    changes += [f"  not resolved anymore, or new: {u}" for u in unresolved if u not in before]
    summary = f"{language.name}: {right} right, 0 wrong, {len(unresolved)} not resolved"
    if changes:
        summary += f" ({len(changes)} changed)"
        changes = [f"Calls that {language.name}'s unresolved.txt doesn't have right:", *changes, f"If that's fine, run `python3 verify calls {language.name} --accept`."]
    if not language.compiler():
        summary += ", no compiler here to compare versions with"
    return summary, "\n".join(changes)


def refresh(language):
    """Asks the compiler about what changed, and keeps the other answers."""
    expected = language.read()
    stale = language.stale(expected)
    if not stale:
        return f"{language.name}: nothing changed"
    if not language.compiler():
        raise Skipped("needs a Mac with Xcode")
    answers = {name: folder.calls for name, folder in expected.folders.items()}
    names = [n for n in stale if n in language.folders()]
    if names:
        answers.update(language.compile(names))
    language.write(answers)
    return f"{language.name}: {', '.join(names) or 'removed what is gone'}"


def verify_expected(language):
    """Asks the compiler about everything again, and compares that with `expected.txt`."""
    expected = language.read().folders
    wrong = []
    for name, calls in language.compile(list(language.folders())).items():
        before = expected[name].calls if name in expected else []
        wrong += [f"  {name}/{' '.join(c)}: only in expected.txt" for c in before if c not in calls]
        wrong += [f"  {name}/{' '.join(c)}: only from the compiler" for c in calls if c not in before]
    if wrong:
        raise Failed(f"expected.txt isn't what {language.name}'s compiler says:\n" + "\n".join(wrong))
    return f"{language.name}: {sum(len(f.calls) for f in expected.values())} answers of {language.compiler()}"
