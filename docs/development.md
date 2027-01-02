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
| `vendor/` | mimalloc, for the Linux build. [Where it's from](../vendor/README.md) |

A parser turns tokens straight into the things rules can see, without a syntax tree in between. `languages/reading.blood`
has those, and `languages/nesting.blood` puts operators in the right order. To add a language, add it to `Lang` and write
one like `languages/swift/`.

After changing a parser, build `mop` and compare it with the language's own on a few codebases. These scripts list every
difference between the two:

- `languages/kotlin/compare/run.sh PATH` needs Java 17, and downloads the Kotlin compiler the first time.
- `languages/swift/compare/run.sh PATH` needs a Mac with Xcode, which has Swift's parser.

After changing how `Call calls Helper` finds a function, compare that with the compilers too:

- `languages/kotlin/compare/calls.sh` and `languages/swift/compare/calls.sh` need the same as the scripts above. They
  compile the small projects in `calls/` next to them, and fail when `mop` picks another function than the compiler.
- Leaving a call unresolved is fine. `calls/unresolved.txt` lists those, and the scripts show what changed since. When
  that's fine too, commit the new list.
- To add a case, change one of those folders or add another one. Each has to compile on its own.
- `mop facts PATH --calls` prints which function each call is to.

Some differences between the parsers are fine, because the compilers' side also has to choose what to call things. When
mop's reading is the right one, fix the script.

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
