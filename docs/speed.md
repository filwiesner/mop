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

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/speed-dark.svg">
  <img alt="How long a check takes. 1.1 million lines of Kotlin: mop 0.40 seconds, detekt 6.9, ktlint 25.6. 283,000 lines of Swift: mop 0.12 seconds, SwiftLint 0.32 with its cache and 1.22 without." src="images/speed.svg">
</picture></p>

They don't do the same work. ktlint is about formatting, and detekt and SwiftLint have many general rules that mop
doesn't. mop has fewer rules, about how a team wants its code to be. So this says how long you wait for each, not which one
to use. Many projects can use mop next to one of them.

| Project | Linter | Time | Processor time | Memory |
|---|---|---|---|---|
| Now in Android | mop | 0.05 s | 0.08 s | 19 MB |
| | detekt | 1.17 s | 10.8 s | 659 MB |
| | ktlint | 1.33 s | 12.9 s | 455 MB |
| DuckDuckGo for Android | mop | 0.40 s | 1.6 s | 184 MB |
| | detekt | 6.9 s | 99 s | 7.8 GB |
| | ktlint | 25.6 s | 134 s | 605 MB |
| Ice Cubes | mop | 0.05 s | 0.12 s | 29 MB |
| | SwiftLint, cached | 0.10 s | 0.42 s | 64 MB |
| | SwiftLint | 0.25 s | 3.1 s | 183 MB |
| Wikipedia for iOS | mop | 0.12 s | 0.46 s | 62 MB |
| | SwiftLint, cached | 0.32 s | 1.4 s | 133 MB |
| | SwiftLint | 1.22 s | 18.3 s | 598 MB |

### One file

For a single file of 200 lines, mop still reads the rest of the project, because some rules need to know what's in other
files. In a large Swift project, SwiftLint is faster for that:

| Project | mop | detekt | ktlint | SwiftLint |
|---|---|---|---|---|
| Now in Android | 0.05 s | 0.61 s | 0.54 s | |
| DuckDuckGo for Android | 0.34 s | 0.63 s | 0.55 s | |
| Ice Cubes | 0.05 s | | | 0.05 s |
| Wikipedia for iOS | 0.10 s | | | 0.05 s |

### How this was measured

- On 29 December 2026, with mop 0.2.1, detekt 1.23.8, ktlint 2.0.0 and SwiftLint 0.65.1, on an M5 Pro with 18 cores and
  64 GB of memory.
- Each checked the same Kotlin or Swift files, with the rules that are on by default and without the project's own
  settings. ktlint and detekt ran from the command line on Java 21, without Gradle.
- These are medians of 11 runs, taking turns, or of 5 for detekt and ktlint on DuckDuckGo. Other programs were running.
- detekt had `--parallel`, which is faster, and didn't look up types. Java takes more memory when there's a lot of it: with
  at most 2 GB for its heap, detekt needed 2.5 GB on DuckDuckGo and took 7.5 s.
- ktlint also comes as a program that doesn't need Java, but the one for macOS crashed.
- "Cached" means that no file had changed since SwiftLint's last run. mop reads every file again each time.
