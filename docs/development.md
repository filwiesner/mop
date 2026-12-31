# Working on mop

## Layout

| Folder | What's in it |
|---|---|
| `main.blood` | The command line |
| `docs/` | These pages |
| `rules/` | The general guidelines, and [how to change them](../rules/README.md) |
| `engine/` | The rule language, matching, running examples, fetching them and ignoring findings |
| `languages/` | What rules can see in a file: functions, parameters, calls and so on |
| `languages/kotlin/` | Reading Kotlin with our own parser, and comparing it with the Kotlin compiler's |
| `languages/swift/` | Reading Swift with our own parser, and comparing it with the Swift compiler's |
| `vendor/` | mimalloc, for the Linux build. [Where it's from](../vendor/README.md) |

A parser turns tokens straight into the things rules can see, without a syntax tree in between. `languages/reading.blood`
has those, and `languages/nesting.blood` puts operators in the right order. To add a language, add it to `Lang` and write
one like `languages/swift/`.

After changing a parser, build `mop` and compare it with the language's own on a few codebases. Both scripts list every
difference between the two:

- `languages/kotlin/compare/run.sh PATH` needs Java 17, and downloads the Kotlin compiler the first time.
- `languages/swift/compare/run.sh PATH` needs a Mac with Xcode, which has Swift's parser.

Some differences are fine, because the compilers' side also has to choose what to call things. When mop's reading is the
right one, fix the script.

## Building

```sh
blood build mop.main -o ./mop     # needs Blood 0.0.26 and Clang 16+
blood test
```

When you add something that rules can use, raise the version in `package.blood` and `main.blood` to the next one if
that hasn't happened since the last release. Rules that use it say `needs mop` with that version, and your build would
skip them otherwise. For the shared rules, there's a test that none are skipped.

An older `mop` still has to find where a rule that's too new for it ends. So quotes, `"""`, `/`, `#` and braces have to
keep their meaning, and `/` can't become an operator. The first line of a `when` or example block is always read too:
if that changes, the whole rule needs the newer version.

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
