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
| `languages/swift/` | Reading Swift, through tree-sitter |
| `vendor/` | Tree-sitter's C runtime and its Swift grammar, and mimalloc for the Linux build. [Where it's from](../vendor/README.md) |

To add a language, vendor its grammar, add it to `Lang`, and write one file like `languages/swift/swift.blood`.

After changing the Kotlin parser, build `mop` and run `languages/kotlin/compare/run.sh PATH` on a few Kotlin codebases.
It needs Java 17, downloads the Kotlin compiler the first time, and lists every difference between the two.

## Building

```sh
blood build mop.main -o ./mop     # needs Blood 0.0.25 and Clang 16+
blood test
```

To release, set the same version in `package.blood` and `main.blood`, build for each system, and attach
the binaries to a GitHub release, each in an archive with `LICENSE` and `THIRD-PARTY.txt`. When the
version of Blood changes, copy its `THIRD-PARTY-NOTICES.md` into `THIRD-PARTY.txt`. There's no CI, so this is done by hand:

- **Linux** builds on a Mac with `--target x86_64-unknown-linux-musl`, which gives one static binary for
  every distribution. It needs LLVM's Clang and `ld.lld` (`BLOOD_CC`), and a folder with Alpine's
  `musl-dev`, `gcc` and `linux-headers` packages (`BLOOD_MUSL_SYSROOT`).
- **Windows** has to be built on Windows, with Clang and Visual Studio's build tools.
