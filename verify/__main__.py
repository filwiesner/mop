"""Checks a change to mop. See "Checking a change" in docs/development.md.

  python3 verify quick      while editing
  python3 verify standard   before a review
  python3 verify full       before merging
  python3 verify setup      downloads the projects that standard and full use
  python3 verify calls      compares which function calls are to with the compilers, or saves the compilers' answers
"""

import argparse
import fcntl
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
from time import perf_counter

import calls
from common import CACHE, Failed, MOP, OUT, ROOT, Skipped, run
import projects

RELEASES = "https://github.com/filwiesner/mop/releases"
# These cover a file that needs nothing else, looking for aliases, each way to follow a call, and whole projects.
SOME_CASES = ["literal", "opens", "hit", "hit-in-class", "local-private", "swift-hit", "full-literal", "full-calls"]


def last(text):
    return text.strip().splitlines()[-1]


def build():
    run("blood", "build", "mop.main", "-o", "./mop")
    return run(MOP, "--version").strip()


def build_base(commit):
    """Builds another commit the same way as this one."""
    folder = CACHE / "base" / commit
    binary = folder / "mop"
    if not binary.exists():
        folder.mkdir(parents=True, exist_ok=True)
        archive = folder / "source.tar"
        run("git", "archive", "-o", archive, commit)
        run("tar", "-xf", archive, "-C", folder)
        archive.unlink()
        run("blood", "build", "mop.main", "-o", "./mop.part", cwd=folder)
        (folder / "mop.part").rename(binary)
    return binary


def changed_blood(base):
    """The Blood files that are different from the base, also when that's not committed."""
    named = run("git", "diff", "--name-only", "--diff-filter=d", base, "--", "*.blood").splitlines()
    return named + run("git", "ls-files", "-o", "--exclude-standard", "--", "*.blood").splitlines()


def tests(*which):
    said = last(run("blood", "test", *which, "--skip-tag", "generated"))
    passed = re.search(r"passed=(\d+) failed=0 skipped=0 refused=0", said)
    if not passed or passed[1] == "0":
        raise Failed(f"Not every test ran: {said}")
    return f"{passed[1]} passed"


def focused_tests(text, base):
    if text:
        return tests("-k", text)
    files = [f for f in changed_blood(base) if f.endswith("_tests.blood") and f != "generated_tests.blood"]
    if not files:
        raise Skipped("no file with tests changed; `--tests TEXT` runs those with this in their name")
    return tests(*files)


def generated(count, seed):
    said = run("blood", "test", "-k", "generated projects", "--release", "--seeds", f"{seed}:{count}")
    if f"cases={count}" not in said:
        raise Failed(f"Not every project was checked:\n{said}")
    return f"seeds {seed} to {seed + count - 1}"


def compare_calls():
    notes = [calls.check(language) for language in calls.LANGUAGES.values()]
    return "; ".join(n[0] for n in notes), "\n".join(n[1] for n in notes if n[1])


def ask_compilers():
    return "; ".join(calls.verify_expected(language) for language in calls.LANGUAGES.values())


def own_tests():
    run(sys.executable, ROOT / "verify/tests.py")
    return "notices wrong and old answers"


def rules():
    return "; ".join(last(run(MOP, "test", folder)) for folder in ("mop-rules", "skills/mop/examples"))


def rules_with_release():
    """mop-rules are published by merging them, so people use them with the newest release."""
    assets = {("Darwin", "arm64"): "mop-macos-arm64.tar.gz", ("Linux", "x86_64"): "mop-linux-x86_64.tar.gz"}
    asset = assets.get((platform.system(), platform.machine()))
    if not asset:
        raise Skipped("there's no release for this system that this can use")
    try:
        tag = last(run("curl", "-fsSLI", "-o", os.devnull, "-w", "%{url_effective}", f"{RELEASES}/latest")).rsplit("/", 1)[-1]
    except Failed:
        raise Skipped("GitHub can't be reached to see which release is the newest")
    folder = CACHE / "release" / tag
    found = list(folder.rglob("mop"))
    if not found:
        folder.mkdir(parents=True, exist_ok=True)
        for name in (asset, "SHA256SUMS.txt"):
            run("curl", "-fsSL", "-o", folder / name, f"{RELEASES}/download/{tag}/{name}")
        sums = [line for line in (folder / "SHA256SUMS.txt").read_text().splitlines() if line.endswith(asset)]
        (folder / "sum.txt").write_text("\n".join(sums) + "\n")
        run("shasum", "-a", "256", "-c", "sum.txt", cwd=folder)
        run("tar", "-xzf", asset, cwd=folder)
        found = list(folder.rglob("mop"))
    binary = next(f for f in found if f.is_file())
    return f"{tag}: {last(run(binary, 'test', 'mop-rules'))}"


def each(some, check):
    return "; ".join(check(p) for p in some)


def benchmark(base, options, types):
    """Times the base and this, which take turns. Nothing else of `verify` runs at the same time."""
    command = [sys.executable, ROOT / "docs/speed/call_results.py", base, MOP, *options]
    done = subprocess.run([str(c) for c in command], capture_output=True, text=True)
    if done.returncode != 0:
        raise Failed(f"The benchmark stopped.\n{done.stdout}{done.stderr}")
    (OUT / "benchmark.csv").write_text(done.stdout)
    rows = [row for row in (line.split(",") for line in done.stdout.splitlines()[1:]) if row[0] != "successive"]
    most = max((int(row[1]) for row in rows), default=0)
    notes = f"Medians with {most} unrelated files. The other sizes are in {(OUT / 'benchmark.csv').relative_to(ROOT)}."
    for title, is_full in (("One file", False), ("Whole project", True)):
        some = [r for r in rows if r[0].startswith("full-") == is_full and int(r[1]) == most]
        if some:
            notes += f"\n\n| {title} | Base ms / MB | Now ms / MB | Time |\n|---|---:|---:|---:|"
        for name, _, ms, mb, _, ms_now, mb_now, _ in some:
            notes += f"\n| {name} | {ms} / {mb} | {ms_now} / {mb_now} | {100 * (float(ms_now) / float(ms) - 1):+.0f}% |"
    detail = f"{len(rows)} rows, and the same findings"
    if done.stderr:
        detail = f"{len(rows)} rows, and different findings to explain first"
        notes += "\n\n" + done.stderr.strip()
    if types:
        (OUT / "types.csv").write_text(run(sys.executable, ROOT / "docs/speed/type_resolution.py", base, MOP))
        notes += f"\n\nTimings of aliases are in {(OUT / 'types.csv').relative_to(ROOT)}."
    return detail, notes


def stages(args, base):
    """The name of each check in this profile and what it does."""
    profile = args.profile
    some = projects.ALL if profile == "full" else projects.SMALL
    count = args.count or {"quick": 20, "standard": 100, "full": 1000}[profile]
    base_binary = lambda: build_base(base)
    out = {"check": lambda: last(run("blood", "check"))}
    if profile == "quick":
        out["tests"] = lambda: focused_tests(args.tests, base)
    else:
        out["lint"] = lambda: last(run("blood", "lint"))
        out["tests"] = tests
        out["rules"] = rules
        out["verify"] = own_tests
    out["calls"] = compare_calls
    out["generated"] = lambda: generated(count, args.seed)
    if profile != "quick":
        out["projects"] = lambda: each(some, lambda p: projects.scopes(MOP, p, *((40, 10) if profile == "full" else (12, 4))))
    if profile == "full":
        out["compilers"] = ask_compilers
        out["release"] = rules_with_release
        out["parsers"] = lambda: each([p for p in some if p.name in projects.SAME_PARSE], projects.parsing)
        out["changes"] = lambda: each(some, lambda p: projects.since(base_binary(), MOP, p))
    if profile != "quick" or args.cases:
        runs, sizes = (15, [0, 100, 1000]) if profile == "full" else (5, [1000])
        options = ["--runs", args.runs or runs, "--sizes", *(args.sizes or sizes)]
        if args.cases or profile != "full":
            options += ["--cases", *(args.cases or SOME_CASES)]

        def timed():
            if not args.cases and not [f for f in changed_blood(base) if not f.endswith("_tests.blood")]:
                return "nothing to compare: mop's own code is the same as the base's", ""
            return benchmark(base_binary(), options, profile == "full" and not args.cases)

        # The last one, so that it has the computer to itself.
        out["benchmark"] = timed
    return out


def report(name, check):
    """Runs one check and prints its row. Gives the result, how long it took and what else there is to say."""
    start = perf_counter()
    try:
        result, said = "pass", check()
    except Failed as e:
        result, said = "**fail**", ("see below", str(e))
    except Skipped as e:
        result, said = "skip", str(e)
    except FileNotFoundError as e:
        result, said = "skip", f"`{e.filename}` isn't there"
    detail, notes = said if isinstance(said, tuple) else (said, "")
    seconds = perf_counter() - start
    print(f"| {name} | {result} | {seconds:.1f} | {detail} |", flush=True)
    return result, seconds, notes


def verify(args):
    OUT.mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    base = run("git", "rev-parse", "--verify", f"{args.base}^{{commit}}").strip() if args.base else run("git", "merge-base", "HEAD", "origin/main").strip()
    checks = stages(args, base)
    for name in [*args.only, *args.skip]:
        if name not in checks:
            raise SystemExit(f"{args.profile} has no `{name}`. It has: {' '.join(checks)}")
    dirty = " with uncommitted changes" if run("git", "status", "--porcelain") else ""
    print(f"`{args.profile}` of {run('git', 'rev-parse', '--short', 'HEAD').strip()}{dirty}, compared with {base[:7]}")
    print(f"{run('blood', '--version').strip()}, {platform.platform()}, {os.cpu_count()} cores\n")
    print("| Check | Result | Seconds | |\n|---|---|---:|---|")
    results = {"build": report("build (setup)", build)}
    if "benchmark" in checks or "changes" in checks:
        results["build-base"] = report("build base (setup)", lambda: build_base(base) and base[:7])
    setup = sum(r[1] for r in results.values())
    if any(r[0] != "pass" for r in results.values()):
        checks = {}
    with open(CACHE / "lock", "w") as lock:
        for name, check in checks.items():
            if name in args.skip or (args.only and name not in args.only):
                results[name] = ("skip", 0, "")
                print(f"| {name} | skip | | not asked for |")
                continue
            # Runs in other worktrees wait for a benchmark, and a benchmark waits for them.
            fcntl.flock(lock, fcntl.LOCK_UN)
            fcntl.flock(lock, fcntl.LOCK_EX if name == "benchmark" else fcntl.LOCK_SH)
            results[name] = report(name, check)
    print(f"\n{sum(r[1] for r in results.values()) - setup:.1f} s, and {setup:.1f} s of setup")
    for name, (_, _, notes) in results.items():
        if notes:
            print(f"\n{name}:\n\n{notes}")
    failed = [name for name, r in results.items() if r[0] == "**fail**" or name.startswith("build") and r[0] == "skip"]
    missing = [name for name, r in results.items() if r[0] == "skip" and name not in failed]
    if failed:
        print(f"\nFailed: {', '.join(failed)}")
    if missing:
        print(f"\nDidn't run: {', '.join(missing)}")
    # Before merging, everything has to run, apart from what someone decided to leave out.
    return 1 if failed or args.profile == "full" and not args.only and set(missing) - set(args.skip) else 0


def setup(args):
    for project in projects.SMALL if args.small else projects.ALL:
        print(projects.download(project), flush=True)
    return 0


def answers(args):
    for language in [calls.LANGUAGES[args.language]] if args.language else calls.LANGUAGES.values():
        if args.refresh:
            print(calls.refresh(language))
        if args.fresh:
            print(calls.verify_expected(language))
        for line in calls.check(language, MOP, args.folders, args.accept):
            if line:
                print(line)
    return 0


def number(least):
    def read(text):
        if int(text) < least:
            raise argparse.ArgumentTypeError(f"has to be {least} or more")
        return int(text)
    return read


def arguments():
    parser = argparse.ArgumentParser(prog="python3 verify", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="profile", required=True, metavar="COMMAND")
    for name in ("quick", "standard", "full"):
        one = commands.add_parser(name)
        one.set_defaults(do=verify, tests=None)
        one.add_argument("--base", help="the commit to compare with, instead of where this branch left origin/main")
        one.add_argument("--only", nargs="+", default=[], metavar="CHECK", help="run only these checks")
        one.add_argument("--skip", nargs="+", default=[], metavar="CHECK", help="leave these checks out")
        one.add_argument("--seed", type=number(0), default=0, help="the first generated project")
        one.add_argument("--count", type=number(1), help="how many generated projects")
        one.add_argument("--cases", nargs="+", metavar="CASE", help="benchmark only these; see docs/speed/README.md")
        one.add_argument("--sizes", type=number(0), nargs="+", help="how many unrelated files there are in the benchmark")
        one.add_argument("--runs", type=number(1), help="how often the benchmark measures each")
        if name == "quick":
            one.add_argument("--tests", metavar="TEXT", help="run the tests with this in their name, instead of the changed files with tests")
    one = commands.add_parser("setup")
    one.add_argument("--small", action="store_true", help="only what `standard` needs")
    one.set_defaults(do=setup)
    one = commands.add_parser("calls")
    one.add_argument("language", nargs="?", choices=list(calls.LANGUAGES))
    one.add_argument("folders", nargs="*", help="only these folders")
    one.add_argument("--refresh", action="store_true", help="ask the compilers about what changed, and save that")
    one.add_argument("--fresh", action="store_true", help="ask the compilers about everything, and compare that with what's saved")
    one.add_argument("--accept", action="store_true", help="save which calls mop doesn't resolve")
    one.set_defaults(do=answers)
    return parser.parse_args()


if __name__ == "__main__":
    args = arguments()
    try:
        sys.exit(args.do(args))
    except (Failed, Skipped) as e:
        sys.exit(str(e))
