# Speed

A full check with mop 0.2.1 and the general rules, on an Apple M5 Pro:

| Project | Language | Lines | Time | Memory |
|---|---|---|---|---|
| [Now in Android](https://github.com/android/nowinandroid) | Kotlin | 31,000 | 0.05 s | 19 MB |
| [Ice Cubes](https://github.com/Dimillian/IceCubesApp) | Swift | 45,000 | 0.05 s | 29 MB |
| [Wikipedia for iOS](https://github.com/wikimedia/wikipedia-ios) | Swift | 283,000 | 0.12 s | 62 MB |
| [DuckDuckGo for Android](https://github.com/duckduckgo/Android) | Kotlin | 1,112,000 | 0.40 s | 184 MB |
| [DuckDuckGo for macOS](https://github.com/duckduckgo/apple-browsers) | Swift | 1,176,000 | 0.37 s | 134 MB |

These are medians of 11 runs, without the time to fetch the rules, which happens at most once an hour. `mop` uses up to
six cores. On a small CI machine with two, DuckDuckGo for Android took 2.1 s with mop 0.1.4.

## Next to other linters

This compares how fast linters are and how much memory they need when they do the same work: over a million lines of code,
with the same rules and everything else turned off. mop had rules written for this.

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/speed-dark.svg">
  <img alt="How long a check of over a million lines takes when both linters have the same rules. Kotlin with 14 rules: mop 0.38 seconds, detekt 4.3. Kotlin with 8 rules: mop 0.35 seconds, ktlint 4.3. Swift with 13 rules: mop 0.29 seconds, SwiftLint 0.65." src="images/speed.svg">
</picture></p>

And the most memory that they needed at any time:

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/memory-dark.svg">
  <img alt="How much memory the same checks need. Kotlin with 14 rules: mop 133 MB, detekt 2.4 GB. Kotlin with 8 rules: mop 125 MB, ktlint 526 MB. Swift with 13 rules: mop 73 MB, SwiftLint 184 MB." src="images/memory.svg">
</picture></p>

| Code | Rules | Linter | Time | Processor time | Memory |
|---|---|---|---|---|---|
| DuckDuckGo for Android | 14 | mop | 0.38 s | 1.6 s | 133 MB |
| | | detekt, with a 2 GB heap | 4.33 s | 48.6 s | 2.4 GB |
| | | detekt, with a 1 GB heap | 7.92 s | 90.4 s | 1.4 GB |
| | | detekt, without a limit | 4.07 s | 44.9 s | 5.6 GB |
| DuckDuckGo for Android | 8 | mop | 0.35 s | 1.4 s | 125 MB |
| | | ktlint | 4.34 s | 29.5 s | 526 MB |
| DuckDuckGo for macOS | 13 | mop | 0.29 s | 1.4 s | 73 MB |
| | | SwiftLint | 0.65 s | 6.1 s | 184 MB |

Java takes more memory when there's a lot of it, so the charts have detekt with a 2 GB heap: that's almost as fast. With
512 MB it ran out. ktlint sets its own limit of 512 MB.

### What they looked for

These are the places that each found, and how many of those are the same:

| Same rules as detekt | mop | detekt | Both |
|---|---|---|---|
| `FunctionNaming` | 7,297 | 7,295 | 7,294 |
| `LateinitUsage` | 3,326 | 3,325 | 3,325 |
| `WildcardImport` | 762 | 762 | 762 |
| `TooGenericExceptionCaught` | 355 | 355 | 355 |
| `LongParameterList`, for functions | 313 | 313 | 313 |
| `NotImplementedDeclaration` | 84 | 78 | 78 |
| `TooGenericExceptionThrown` | 41 | 41 | 41 |
| `ClassNaming` | 37 | 37 | 37 |
| `ConstructorParameterNaming` | 28 | 28 | 28 |
| `ExplicitGarbageCollectionCall` | 3 | 3 | 3 |
| `FunctionParameterNaming` | 1 | 1 | 1 |
| `EmptyCatchBlock`, `EnumNaming`, `ReturnFromFinally` | 0 | 0 | 0 |

| Same rules as ktlint | mop | ktlint | Both |
|---|---|---|---|
| `function-expression-body` | 3,227 | 3,283 | 3,225 |
| `no-wildcard-imports` | 762 | 762 | 762 |
| `function-naming` | 451 | 451 | 451 |
| `property-naming` | 244 | 242 | 242 |
| `class-naming` | 48 | 48 | 48 |
| `mixed-condition-operators` | 9 | 9 | 9 |
| `no-unit-return` | 4 | 4 | 4 |
| `enum-entry-name-case` | 0 | 0 | 0 |

| Same rules as SwiftLint | mop | SwiftLint | Both |
|---|---|---|---|
| `force_try` | 230 | 230 | 230 |
| `force_cast` | 221 | 221 | 221 |
| `weak_delegate` | 73 | 69 | 69 |
| `single_test_class` | 50 | 50 | 50 |
| `fatal_error_message` | 33 | 33 | 33 |
| `large_tuple` | 24 | 28 | 24 |
| `explicit_init` | 5 | 5 | 5 |
| `legacy_random` | 4 | 4 | 4 |
| `class_delegate_protocol`, `discouraged_direct_init`, `legacy_constructor`, `private_over_fileprivate`, `xctfail_message` | 0 | 0 | 0 |

- **SwiftLint:** DuckDuckGo uses these rules itself, though not in every folder. Two more of its rules are regexes that it wrote. With those, SwiftLint took
  2.0 s and 1.7 GB, and mop as long as before.
- **ktlint:** almost all of its rules are about layout, such as spaces and line breaks. mop doesn't look at that, so these
  are the only ones that they share. DuckDuckGo has an older ktlint, where only `class-naming`, `enum-entry-name-case` and
  `no-unit-return` are on.
- **detekt:** DuckDuckGo doesn't use it, so these are rules that mop can check too.

### How this was measured

- On 29 December 2026, with mop 0.2.1, detekt 1.23.8, ktlint 2.0.0 and SwiftLint 0.65.1, on an M5 Pro with 18 cores and
  64 GB of memory. These are medians of 11 runs, taking turns. Other programs were running.
- The code is 1,112,000 lines of Kotlin, and 1,176,000 lines of Swift from the `macOS` and `SharedPackages` folders of
  [apple-browsers](https://github.com/duckduckgo/apple-browsers). Comments and annotations that turn off rules were
  disabled, because mop doesn't know those of other linters.
- detekt and ktlint ran from the command line on Java 21, without Gradle. detekt had `--parallel`, which is faster, and
  didn't look up types. ktlint also comes as a program that doesn't need Java, but the one for macOS crashed.
- SwiftLint ran without its cache, because mop reads every file again too.
