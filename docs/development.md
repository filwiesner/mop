# Working on mop

## Layout

| Folder | What's in it |
|---|---|
| `main.blood` | The command line |
| `project.blood` | Finding a project, its config and its source files |
| `scan.blood` | Running rules on a project, and which findings it ignores |
| `docs/` | These pages |
| `mop-rules/` | The general guidelines, and [how to change them](../mop-rules/README.md) |
| `engine/` | The rule language, matching, running examples, fetching them, ignoring findings and what's known of libraries |
| `languages/` | What rules can see in a file: functions, parameters, calls and so on |
| `languages/kotlin/` | Reading Kotlin with our own parser, and comparing it with the Kotlin compiler's |
| `languages/swift/` | Reading Swift with our own parser, and comparing it with the Swift compiler's |
| `checks/` | [Checking a change](#checking-a-change) |
| `vendor/` | mimalloc, for the Linux build. [Where it's from](../vendor/README.md) |

A parser turns tokens straight into the things rules can see, without a syntax tree in between. `languages/reading.blood`
has those, and `languages/nesting.blood` puts operators in the right order. To add a language, add it to `Lang` and write
one like `languages/swift/`.

After changing a parser, build `mop` and compare it with the language's own on a few codebases. These scripts list every
difference between the two, and `blood run mop.checks.main -- full` runs them on three projects where there are none:

- `languages/kotlin/compare/run.sh PATH` needs Java 17, and downloads the Kotlin compiler the first time.
- `languages/swift/compare/run.sh PATH` needs a Mac with Xcode, which has Swift's parser.

Some differences between the parsers are fine, because the compilers' side also has to choose what to call things. When
mop's reading is the right one, fix the script.

## Checking a change

```sh
blood run mop.checks.main -- quick --tests "smart cast"   # while editing
blood run mop.checks.main -- standard                     # before a review
blood run mop.checks.main -- full                         # before merging
```

Each builds `mop` first and prints a table with what passed, failed or was skipped, and how long it took. Put the table
of the last run in the pull request. Setup is counted on its own.

| Check | What it does | quick | standard | full |
|---|---|:---:|:---:|:---:|
| `check`, `lint` | `blood check` and `blood lint` | only `check` | ✓ | ✓ |
| `tests` | `blood test` | `--tests`, or the changed `_tests.blood` files | ✓ | ✓ |
| `rules` | The examples of `mop-rules/` and of the skill | | ✓ | ✓ |
| `calls` | [Which function calls are to](#which-function-a-call-is-to), next to the compilers' saved answers | ✓ | ✓ | ✓ |
| `generated` | [Random projects](#generated-projects) | 20 | 100 | 1,000 |
| `projects` | Files and folders of real projects have the same findings on their own as in the whole project | | 2 projects | 4 projects |
| `compilers` | The compilers still give the saved answers | | | ✓ |
| `release` | `mop-rules/` with the newest release, which is what people use them with | | | ✓ |
| `parsers` | Our parsers next to the compilers' | | | ✓ |
| `changes` | What's found in real projects that the base doesn't find, and the other way around | | | ✓ |
| `benchmark` | [Time and memory](speed/README.md#type-resolution) next to the base | `--cases` | some cases | ✓ |
| | **Seconds on an M5 Pro with 18 cores** | 5 with `--tests` | 27 | 160–180 |

- The base is where the branch left `origin/main`, or `--base COMMIT`. It's built the same way.
- `--only calls,generated` runs just those, and `--skip release` leaves one out.
- `changes` never fails, because finding something else can be the point. Explain what's in
  `.checks/PROJECT-changes.txt` in the pull request.
- No other checks run during the benchmark, also in other worktrees. Close what else keeps the computer busy.

### What it needs

Blood and Clang, [as for building](#building), and Python 3.9 for the benchmark. `blood run mop.checks.main -- setup`
downloads the real projects, each at a fixed commit, to `~/.cache/mop-checks` or `$MOP_CHECKS_CACHE`. With `--small` it
only gets the two for `standard`. `full` also needs Java 17, and a Mac with Xcode.

What can't run is skipped, and the table says why. `quick` and `standard` can still pass then, but `full` fails until
it's there or you leave it out with `--skip`. Say in the pull request what was left out, so that someone who has it can
run it.

### Which checks a change needs

Every change needs `standard` before a review and `full` before merging, unless it's only to the docs. Also:

| Change | While editing | Before merging |
|---|---|---|
| A parser | `compare/run.sh` on a project that has the syntax | `compare/run.sh` on more projects with it |
| Which function a call is to, or types | `quick`, and a new case in `calls/` | What's different in `.checks/PROJECT-changes.txt` |
| Rules in `mop-rules/` | `mop test mop-rules` | `release` passes, so nobody gets rules that their `mop` can't read |
| Performance | `quick --cases` with the cases it's about | The whole table, and the instructions when times are close |

### Which function a call is to

`languages/kotlin/compare/calls` and `languages/swift/compare/calls` have small projects. `expected.txt` next to them
has what the compiler says each call is to, so that only `mop` has to run.

- It fails when `mop` picks another function than the compiler.
- Leaving a call unresolved is fine. `unresolved.txt` lists those, and what changed since is shown. When that's fine
  too, run `blood run mop.checks.main -- calls --accept`.
- To add a case, change one of those folders or add another one, and run `blood run mop.checks.main -- calls --refresh`.
  Each has to compile on its own. Only the folders that changed are compiled again.
- Saved answers aren't used anymore once the code, the scripts that ask the compiler, or the compiler's version changes.
  Without Xcode, the version of Swift can't be compared, and the table says so.
- `mop facts PATH --calls` prints which function each call is to. `blood run mop.checks.main -- calls` uses the `./mop`
  that's there.

### Generated projects

`generated_tests.blood` makes small Kotlin and Swift projects of random declarations and calls. What rules find has to
be the same for the project, each folder, each file, and with everything known from the start, also for conditions with
`not`.

One that fails is made smaller and printed, with its seed. To run only that one again, and to try others:

```sh
blood run mop.checks.main -- quick --only generated --seed 3 --count 1
blood run mop.checks.main -- quick --only generated --seed 5000 --count 2000
```

Add the smaller project to `alias_scan_tests.blood` as a test with `same_either_way`. Seeds make other projects once the
generator changes, so they don't replace that test.

### Example: a small change to how calls are resolved

1. Add the code to `languages/kotlin/compare/calls/overloads/a.kt`, and run
   `blood run mop.checks.main -- calls kotlin --refresh`. It lists the new call as not resolved.
2. Change `engine/calls.blood` and add a test. Run `blood run mop.checks.main -- quick --tests "overload"` until it
   passes. When a call is resolved now, it's listed under `calls`, and `blood run mop.checks.main -- calls --accept`
   saves that.
3. Time what it could make slower:
   `blood run mop.checks.main -- quick --only benchmark --cases local-overload,full-calls --runs 15`
4. Run `blood run mop.checks.main -- standard`, and put its table in the pull request.

### Example: before merging

1. `git fetch`, and merge or rebase on `origin/main`, so that the base is what it's merged into.
2. Commit everything and run `blood run mop.checks.main -- setup`, then `blood run mop.checks.main -- full`.
3. Read `.checks/PROJECT-changes.txt` for each project that differs, and explain it.
4. Look at time and memory for one file and for whole projects. If the findings differ there too, the two don't do the
   same work, so explain that first. Run a case that got slower again with `--runs 31`.
5. Put the tables in the pull request, with what was skipped and why.

## What mop knows of libraries

`engine/own_declarations.blood` has the functions and types of the languages' own libraries that `mop` knows without any
rules. They're written and read like [the ones that come with rules](libraries.md). To add a function, declare all of its
overloads there, and add a case to `engine/declarations_tests.blood`. Only add what every project can use without an
import. Anything else belongs in a file next to the rules that need it.

Other lists in the code are about more than types, such as which lambdas change `this` in `engine/lambdas.blood`. They can
move once declarations are used for that too.

## Building

```sh
blood build mop.main -o ./mop     # needs Blood 0.0.30 and Clang 16+ (for ARM64 except Windows, Clang 18+ or Apple Clang 17+)
blood test
```

To release, set the same version in `package.blood` and `main.blood`, build for each system, and attach
the binaries to a GitHub release, each in an archive with `LICENSE` and `THIRD-PARTY.txt`. When the
version of Blood changes, copy its `THIRD-PARTY-NOTICES.md` into `THIRD-PARTY.txt`. There's no CI, so this is done by hand:

- **Every system** gets `--lto full`, which makes a check take about 10% less processor time.
- **Linux** builds on a Mac with `--target x86_64-unknown-linux-musl`, which gives one static binary for
  every distribution. It needs LLVM's Clang and `ld.lld` (`BLOOD_CC`), and a folder with Alpine's
  `musl-dev`, `gcc` and `linux-headers` packages (`BLOOD_MUSL_SYSROOT`).
- **Windows** has to be built on Windows, with Clang and Visual Studio's build tools.

Then run `./update.sh` in [homebrew-tap](https://github.com/filwiesner/homebrew-tap), and commit and push what it changes.
Until then, Homebrew keeps installing the version before.
