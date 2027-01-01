# Speed

A full check with mop 0.2.3 and the general rules, on an Apple M5 Pro:

| Project | Language | Lines | Time | Memory |
|---|---|---|---|---|
| [Now in Android](https://github.com/android/nowinandroid) | Kotlin | 31,000 | 0.03 s | 21 MB |
| [Ice Cubes](https://github.com/Dimillian/IceCubesApp) | Swift | 45,000 | 0.03 s | 33 MB |
| [Wikipedia for iOS](https://github.com/wikimedia/wikipedia-ios) | Swift | 283,000 | 0.08 s | 73 MB |
| [DuckDuckGo for Android](https://github.com/duckduckgo/Android) | Kotlin | 1,112,000 | 0.28 s | 195 MB |
| [DuckDuckGo for macOS](https://github.com/duckduckgo/apple-browsers) | Swift | 1,176,000 | 0.22 s | 143 MB |

These are medians of 11 runs, without the time to fetch the rules. mop 0.2.3 checks up to ten files at the same time. On a small
CI machine with two cores, DuckDuckGo for Android took 2.1 s with mop 0.1.4.

## Next to other linters

This compares linters when they do the same work: over a million lines of code, with the same rules, and finding exactly
the same places. Everything else is turned off.

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/speed-dark.svg">
  <img alt="How long a check of over a million lines takes when all linters have the same rules. Kotlin with 14 rules: mop 0.19 seconds, detekt 1.5 (2.1 without a startup cache), ktlint 1.8 (2.5 without a startup cache). Swift with 13 rules: mop 0.16 seconds, SwiftLint 0.43, swift-format 2.0. Measured with mop 0.2.3, detekt 1.23.8, ktlint 2.0.0, SwiftLint 0.65.1 and swift-format 604.0.0." src="images/speed.svg">
</picture></p>

detekt and ktlint run on Java, which can keep a cache that makes it start faster. CI often doesn't have one, so there are
times without it too. The others don't have such a cache.

And the most memory that they needed at any time:

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/memory-dark.svg">
  <img alt="How much memory the same checks need. Kotlin with 14 rules: mop 130 MB, detekt 2.2 GB, ktlint 590 MB. Swift with 13 rules: mop 83 MB, SwiftLint 170 MB, swift-format 336 MB. Measured with mop 0.2.3, detekt 1.23.8, ktlint 2.0.0, SwiftLint 0.65.1 and swift-format 604.0.0." src="images/memory.svg">
</picture></p>

| Code | Linter | Time | Processor time | Memory |
|---|---|---|---|---|
| Kotlin, 14 rules | mop | 0.19 s | 1.7 s | 130 MB |
| | detekt | 1.51 s | 16.6 s | 2.2 GB |
| | detekt, without cache | 2.15 s | 21.7 s | 2.2 GB |
| | ktlint | 1.82 s | 15.6 s | 590 MB |
| | ktlint, without cache | 2.47 s | 20.6 s | 529 MB |
| Swift, 13 rules | mop | 0.16 s | 1.4 s | 83 MB |
| | SwiftLint | 0.43 s | 4.4 s | 170 MB |
| | swift-format | 2.00 s | 8.6 s | 336 MB |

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

Three of the Swift rules check less than SwiftLint's own. They were written for mop 0.2.1, and stayed the same so that
results can be compared. They check less in all three linters, so the work is still the same:

- **Tuples:** the measurements exclude tuples in a `typealias`. SwiftLint's own rule finds 28 places instead of 24.
  Since these measurements, mop and `Checks.swift` have both started counting tuples in [type aliases](rules.md#type-aliases).
- **Delegates that aren't `weak`:** computed properties count too, although they can't be `weak`. Since 0.2.2, rules can
  [leave those out](rules.md#accessors). SwiftLint's own rule finds 69 places instead of 73.
- **Delegate protocols:** these only count when they don't extend anything. SwiftLint also looks at what they extend,
  which mop could do too, and at `where Self: AnyObject`, which it can't. SwiftLint's own rule finds none here either.

mop still can't see [that `where`](https://github.com/filwiesner/mop/issues/25).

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

- On 1 January 2027, with mop 0.2.3, detekt 1.23.8, ktlint 2.0.0, SwiftLint 0.65.1 and swift-format 604.0.0, on an M5 Pro
  with 18 cores and 64 GB of memory. These are medians of 11 runs, taking turns. Other programs were running.
- The code is 1,112,000 lines of Kotlin from DuckDuckGo for Android, and 1,176,000 lines of Swift from the `macOS` and
  `SharedPackages` folders of [apple-browsers](https://github.com/duckduckgo/apple-browsers). Comments and annotations
  that turn off rules were disabled, because mop doesn't know those of other linters.
- SwiftLint and swift-format can't load compiled rules, so they were built from source. That SwiftLint is as fast as the
  released one.
- detekt and ktlint ran without Gradle, and detekt didn't look up types.
- Most rules of ktlint and swift-format are about layout, which mop doesn't check. This says nothing about how fast those are.
