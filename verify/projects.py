"""Real projects, each at one commit. `python3 verify setup` downloads them."""

from collections import Counter, namedtuple
from concurrent.futures import ThreadPoolExecutor
import os
import random
import shutil

from common import CACHE, Failed, OUT, ROOT, Skipped, run

Project = namedtuple("Project", "name url commit language ending")
SMALL = [
    Project("nowinandroid", "https://github.com/android/nowinandroid.git", "2982e63cb691ad49cd009aab43dc206fee6699c2", "kotlin", "kt"),
    Project("IceCubesApp", "https://github.com/Dimillian/IceCubesApp.git", "98098b9c4b5928f89f338203193c2bf40ab7f38c", "swift", "swift"),
]
ALL = SMALL + [
    Project("duckduckgo-android", "https://github.com/duckduckgo/Android.git", "a6bc491bc06cf7b5b057db24ade62796196001c8", "kotlin", "kt"),
    Project("wikipedia-ios", "https://github.com/wikimedia/wikipedia-ios.git", "d66122b86613ad694b1f0677ce4885c323b5efef", "swift", "swift"),
]
# The ones where our parsers and the compilers' agree on everything.
SAME_PARSE = ["nowinandroid", "IceCubesApp", "wikipedia-ios"]
QUERIES = [
    ["Prop is property", 'Prop typed "String"'],
    ["Prop is property", 'not Prop typed "String"'],
    ["Fun is function", "Fun returns nullable"],
]


def folder(project):
    return CACHE / "projects" / f"{project.name}-{project.commit[:12]}"


def download(project):
    path = folder(project)
    if path.exists():
        return f"{project.name}: there already"
    part = path.with_name(path.name + ".part")
    shutil.rmtree(part, ignore_errors=True)
    part.mkdir(parents=True)
    run("git", "init", "-q", cwd=part)
    run("git", "fetch", "-q", "--depth", "1", project.url, project.commit, cwd=part)
    run("git", "-c", "advice.detachedHead=false", "checkout", "-q", "FETCH_HEAD", cwd=part)
    part.rename(path)
    return f"{project.name}: downloaded"


def ready(project):
    """Where the project is, if that's exactly the commit."""
    path = folder(project)
    if not path.exists():
        raise Skipped(f"{project.name} isn't downloaded; run `python3 verify setup`")
    if run("git", "rev-parse", "HEAD", cwd=path).strip() != project.commit or run("git", "status", "--porcelain", cwd=path):
        raise Failed(f"{path} was changed. Delete it and run `python3 verify setup`.")
    return path


def find(mop, path, place, query):
    return [line for line in run(mop, "find", place, *query, cwd=path).splitlines() if line]


def scopes(mop, project, files, directories):
    """Checks that some files and directories have the same findings on their own as in the whole project."""
    path = ready(project)
    sources = sorted(run("git", "-c", "core.quotepath=off", "ls-files", f"*.{project.ending}", cwd=path).splitlines())
    random_ = random.Random(project.commit)
    parents = sorted({os.path.dirname(s) for s in sources} - {""})
    places = random_.sample(sources, files) + random_.sample(parents, directories)
    wrong = []
    for query in QUERIES:
        every = find(mop, path, ".", query)
        if not every:
            raise Failed(f"{project.name} has nothing for {query}")
        with ThreadPoolExecutor() as pool:
            alone = list(pool.map(lambda place: find(mop, path, place, query), places))
        for place, found in zip(places, alone):
            part = [line for line in every if line.startswith((place + ":", place + "/"))]
            if Counter(found) != Counter(part):
                wrong.append(f"{project.name}: mop find '{place}' {' '.join(repr(q) for q in query)}\n" + changes(part, found, "only in the project", "only on its own"))
    if wrong:
        raise Failed("\n".join(wrong))
    return f"{project.name}: {len(places)} places"


def changes(before, after, gone, new):
    before, after = Counter(before), Counter(after)
    return "\n".join([f"  {gone}: {x}" for x in (before - after).elements()] + [f"  {new}: {x}" for x in (after - before).elements()])


def since(base, mop, project):
    """What findings and call targets are different from the base. That can be the point of a change, so it's only reported."""
    path = ready(project)
    counts = []
    with open(OUT / f"{project.name}-changes.txt", "w", encoding="utf-8") as out:
        for title, command in [*((" and ".join(q), ["find", ".", *q]) for q in QUERIES), ("calls", ["facts", ".", "--calls"])]:
            before, after = (run(b, *command, cwd=path).splitlines() for b in (base, mop))
            if title == "calls" and not after:
                raise Failed(f"mop lists no calls in {project.name}")
            different = changes(before, after, "before", "after")
            counts.append(different.count("\n") + 1 if different else 0)
            out.write(f"{title}: {counts[-1]}\n{different}\n")
    if not sum(counts):
        return f"{project.name}: the same"
    return f"{project.name}: {sum(counts[:-1])} lines of findings and {counts[-1]} of calls differ"


def parsing(project):
    """Compares our parser with the compiler's own."""
    path = ready(project)
    tool = "java" if project.language == "kotlin" else "xcrun"
    if not shutil.which(tool):
        raise Skipped(f"{project.language} needs `{tool}`")
    said = run("sh", ROOT / "languages" / project.language / "compare/run.sh", path)
    if " facts, 0 missing, 0 extra" not in said or " 0 not noticed" not in said or "  0 facts" in said:
        raise Failed(f"{project.name} is read differently. The details are in languages/{project.language}/compare/out.\n{said}")
    return f"{project.name}: {said.split(':', 1)[1].split(' facts')[0].strip()} facts"
