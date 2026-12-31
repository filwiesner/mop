# Speed

A full check with mop 0.2.1 and the general rules, on an Apple M5 Pro:

| Project | Language | Lines | Time | Memory |
|---|---|---|---|---|
| [Now in Android](https://github.com/android/nowinandroid) | Kotlin | 31,000 | 0.05 s | 19 MB |
| [Ice Cubes](https://github.com/Dimillian/IceCubesApp) | Swift | 45,000 | 0.05 s | 29 MB |
| [Wikipedia for iOS](https://github.com/wikimedia/wikipedia-ios) | Swift | 283,000 | 0.12 s | 62 MB |
| [DuckDuckGo for Android](https://github.com/duckduckgo/Android) | Kotlin | 1,112,000 | 0.40 s | 184 MB |
| [DuckDuckGo for macOS](https://github.com/duckduckgo/apple-browsers) | Swift | 1,176,000 | 0.37 s | 134 MB |

These are medians of 11 runs, without the time to fetch the rules, which happens once a day by default. `mop` uses up to
six cores. On a small CI machine with two, DuckDuckGo for Android took 2.1 s with mop 0.1.4.

## Next to other linters

This compares linters when they do the same work: over a million lines of code, with the same rules, and finding exactly
the same places. Everything else is turned off.

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/speed-dark.svg">
  <img alt="How long a check of over a million lines takes when all linters have the same rules. Kotlin with 14 rules: mop 0.28 seconds, detekt 1.5 (2.1 without a startup cache), ktlint 1.9 (2.4 without a startup cache). Swift with 13 rules: mop 0.24 seconds, SwiftLint 0.41, swift-format 1.9. Measured with mop 0.2.1, detekt 1.23.8, ktlint 2.0.0, SwiftLint 0.65.1 and swift-format 604.0.0." src="images/speed.svg">
</picture></p>

detekt and ktlint run on Java, which can keep a cache that makes it start faster. CI often doesn't have one, so there are
times without it too. The others don't have such a cache.

And the most memory that they needed at any time:

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/memory-dark.svg">
  <img alt="How much memory the same checks need. Kotlin with 14 rules: mop 122 MB, detekt 2.2 GB, ktlint 585 MB. Swift with 13 rules: mop 65 MB, SwiftLint 172 MB, swift-format 337 MB. Measured with mop 0.2.1, detekt 1.23.8, ktlint 2.0.0, SwiftLint 0.65.1 and swift-format 604.0.0." src="images/memory.svg">
</picture></p>

| Code | Linter | Time | Processor time | Memory |
|---|---|---|---|---|
| Kotlin, 14 rules | mop | 0.28 s | 1.2 s | 122 MB |
| | detekt | 1.51 s | 17.2 s | 2.2 GB |
| | detekt, without cache | 2.13 s | 23.8 s | 2.2 GB |
| | ktlint | 1.89 s | 16.1 s | 585 MB |
| | ktlint, without cache | 2.43 s | 20.8 s | 540 MB |
| Swift, 13 rules | mop | 0.24 s | 1.3 s | 65 MB |
| | SwiftLint | 0.41 s | 4.5 s | 172 MB |
| | swift-format | 1.92 s | 8.7 s | 337 MB |

### The rules

The rules that come with these linters differ in small ways, and some only exist in one. So all of them got rules
written for this, [which are here](speed/README.md) with all the settings. Each linter found this many places:

| Kotlin | Places | Swift | Places |
|---|---|---|---|
| `lateinit` | 3,326 | `try!` | 230 |
| Wildcard imports | 762 | `as!` | 221 |
| Catching `Exception` and similar | 355 | Delegates that aren't `weak` | 73 |
| 6 or more parameters | 313 | Several test classes in a file | 50 |
| `TODO()` | 84 | `fatalError` without a message | 33 |
| Names of types | 48 | Tuples with 5 or more values | 24 |
| Throwing `Exception` and similar | 41 | `Type.init()` | 5 |
| Names of constructor parameters | 28 | `arc4random` and similar | 4 |
| `System.gc()` | 3 | `XCTFail` without a message | 0 |
| Names of functions | 2 | Old functions like `CGRectMake` | 0 |
| Names of parameters | 2 | `Bundle()`, `NSError()` and `UIDevice()` | 0 |
| Names of enum entries | 0 | Delegate protocols for any type | 0 |
| Empty `catch` | 0 | `fileprivate` at the top level | 0 |
| `return` in `finally` | 0 | | |

Three of the Swift rules check less than SwiftLint's own, mostly because of what mop can't see yet. They do in all three
linters, so the work is still the same:

- **Tuples:** those in a `typealias` don't count. SwiftLint's own rule finds 28 places instead of 24.
- **Delegates that aren't `weak`:** computed properties count too, although they can't be `weak`. SwiftLint's own rule finds
  69 places instead of 73.
- **Delegate protocols:** these only count when they don't extend anything. SwiftLint also looks at what they extend,
  which mop could do too, and at `where Self: AnyObject`, which it can't. SwiftLint's own rule finds none here either.

There are issues for [the first two](https://github.com/filwiesner/mop/issues/23) and [for `where`](https://github.com/filwiesner/mop/issues/25).

### Making the others fast

- **All of them:** the rules are in one piece of code that goes through each file once. In detekt that took a third less time than
  its own rules, and in SwiftLint a fifth less.
- **detekt:** `--parallel`, without its metrics and reports. It has 2 GB of memory: more didn't help, and with 1 GB it took
  3.3 s instead of 2.0 s.
- **ktlint and detekt:** Java 21 and 25 were tried with different kinds of garbage collection. Java 25 with the cache was the
  fastest for both.
- **SwiftLint:** without its cache of results, because mop reads every file again too.
- **swift-format:** `--parallel`, and a hidden option that turns off formatting. It took over 8 s with it. It still opens
  all files one by one before checking them.

### How this was measured

- On 29 December 2026, with mop 0.2.1, detekt 1.23.8, ktlint 2.0.0, SwiftLint 0.65.1 and swift-format 604.0.0, on an M5 Pro
  with 18 cores and 64 GB of memory. These are medians of 11 runs, taking turns. Other programs were running.
- The code is 1,112,000 lines of Kotlin from DuckDuckGo for Android, and 1,176,000 lines of Swift from the `macOS` and
  `SharedPackages` folders of [apple-browsers](https://github.com/duckduckgo/apple-browsers). Comments and annotations
  that turn off rules were disabled, because mop doesn't know those of other linters.
- SwiftLint and swift-format can't load compiled rules, so they were built from source. That SwiftLint is as fast as the
  released one.
- detekt and ktlint ran without Gradle, and detekt didn't look up types.
- Most rules of ktlint and swift-format are about layout, which mop doesn't check. This says nothing about how fast those are.
