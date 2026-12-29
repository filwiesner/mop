# Speed

A full check with mop 0.2.1 and the general rules, on an Apple M5 Pro:

| Project | Language | Lines | Time | Memory |
|---|---|---|---|---|
| [Now in Android](https://github.com/android/nowinandroid) | Kotlin | 31,000 | 0.05 s | 19 MB |
| [Ice Cubes](https://github.com/Dimillian/IceCubesApp) | Swift | 45,000 | 0.05 s | 29 MB |
| [Wikipedia for iOS](https://github.com/wikimedia/wikipedia-ios) | Swift | 283,000 | 0.12 s | 62 MB |
| [DuckDuckGo for Android](https://github.com/duckduckgo/Android) | Kotlin | 1,112,000 | 0.40 s | 184 MB |

These are medians of 11 runs, without the time to fetch the rules, which happens at most once an hour. `mop` uses up to
six cores. On a small CI machine with two, the largest one took 2.1 s with mop 0.1.4.

## Next to other linters

This only compares how fast they are, so each linter had the same few rules and everything else turned off:

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/speed-dark.svg">
  <img alt="How long a check takes when each linter has the same rules. 1.1 million lines of Kotlin with 2 rules: mop 0.33 seconds, ktlint 3.4, detekt 3.6. 283,000 lines of Swift with 3 rules: mop 0.07 seconds, SwiftLint 0.17." src="images/speed.svg">
</picture></p>

| Project | Rules | Linter | Time | Processor time | Memory |
|---|---|---|---|---|---|
| Now in Android | 2 | mop | 0.02 s | 0.05 s | 10 MB |
| | | ktlint | 0.83 s | 5.3 s | 436 MB |
| | | detekt | 1.02 s | 6.9 s | 341 MB |
| DuckDuckGo for Android | 2 | mop | 0.33 s | 1.3 s | 122 MB |
| | | ktlint | 3.35 s | 24.8 s | 506 MB |
| | | detekt | 3.63 s | 39.8 s | 4.5 GB |
| DuckDuckGo for Android | 5 | mop | 0.37 s | 1.5 s | 130 MB |
| | | detekt | 3.81 s | 41.0 s | 5.0 GB |
| Ice Cubes | 3 | mop | 0.01 s | 0.06 s | 14 MB |
| | | SwiftLint | 0.08 s | 0.30 s | 70 MB |
| Wikipedia for iOS | 3 | mop | 0.07 s | 0.38 s | 43 MB |
| | | SwiftLint | 0.17 s | 1.3 s | 104 MB |

ktlint and detekt need about half a second to start, even for a single file. That's most of their time in a small project.

### What they looked for

mop had rules written for this. These are the places that each linter found in the two large projects:

| Rule | mop | ktlint | detekt | SwiftLint |
|---|---|---|---|---|
| Wildcard imports | 762 | 762 | 762 | |
| Names of classes | 48 | 35 | 37 | |
| Names of functions | 7,297 | | 7,295 | |
| `catch` for any exception | 355 | | 355 | |
| Functions with 6 parameters or more | 313 | | 309 | |
| `as!` | 310 | | | 310 |
| `try!` | 14 | | | 14 |
| Functions with 6 parameters or more, without those that have a default | 50 | | | 50 |

The first two are the "2 rules" and the first five the "5 rules". ktlint and detekt leave out classes with a `@Suppress` for
them, which mop doesn't know about. ktlint can check the names of functions too, but it skips tests, so that isn't the
same.

### How this was measured

- On 29 December 2026, with mop 0.2.1, detekt 1.23.8, ktlint 2.0.0 and SwiftLint 0.65.1, on an M5 Pro with 18 cores and
  64 GB of memory.
- Each checked the same Kotlin or Swift files. These are medians of 11 runs, taking turns. Other programs were running.
- ktlint and detekt ran from the command line on Java 21, without Gradle. ktlint also comes as a program that doesn't need
  Java, but the one for macOS crashed.
- detekt had `--parallel`, which is faster, and didn't look up types. Java takes more memory when there's a lot of it.
- SwiftLint ran without its cache, because mop reads every file again too.
- With more rules, each of them takes longer. mop's general rules also need to know what's in other files, so checking one
  file with them takes almost as long as checking them all.
