# Comparing linters

These are the rules and settings behind [the comparison](../speed.md#next-to-other-linters), so you can check or repeat it.
Set `MOP` to this folder.

## Type resolution

For a change to mop, `blood run mop.checks.main -- quick --only benchmark --cases hit,full-calls` builds the branch and
its base the same way and runs the first script below with both. `--sizes` and `--runs` say how many unrelated files
there are and how often it measures. [Checking a change](../development.md#checking-a-change) has more.

Run `python3 "$MOP/call_results.py" ./mop-before ./mop-after` to time `mop find` on a single file, and on the whole
project in the `full-` rows, as unrelated Kotlin and Swift files are added. For each binary it gives the median of 15
runs in milliseconds, including startup, the median peak memory in MB, and how many properties it found. The binaries
take turns on the same files. It stops when the last one finds something wrong, and says when another one finds
something else. `opens` is a control: a type that could be an alias, which also takes opening every other file.
`--cases`, `--sizes` and `--runs` select what to measure, and `--help` lists the cases.

Two builds of the same code can differ by 0.7 MB and a few percent, because the binary is laid out differently.
Instructions are steadier than time: `/usr/bin/time -l` shows them on a Mac.

Run `python3 "$MOP/type_resolution.py" ./mop-before ./mop-after` with release binaries that resolve aliases. It checks
the exact findings and reports median wall time in milliseconds over five runs after warm-up. In Swift, the same generic
aliases are declared inside structs, in extensions, then in extensions with the same alias name on every struct. It also
times properties that use an alias by its unqualified name, in Swift structs and in Kotlin classes (the `kotlin-` rows),
once with the same alias name in every type and once with a unique name in each. `--cases` selects some of them. Each
row is a single generated Swift or Kotlin file with one use per alias.

Add `--inherited` on macOS to run a separate regression check instead, which reports median wall time and peak memory
(resident set size) per `mop find` process. A base class declares 200, 400 or 800 aliases and as many classes extend
it, each with its own alias. The control leaves out `: Base`. Each run has to find exactly one property.

## Kotlin

`Checks.kt` is used by both ktlint and detekt. Compile each with its own version of Kotlin, 2.5.0 for ktlint 2.0.0 and
2.0.21 for detekt 1.23.8:

- For ktlint, `Checks.kt` and `Ktlint.kt`, with ktlint as the classpath and `-no-stdlib`. ktlint is a script and a jar in
  one, so first save it as a normal `ktlint.jar`.
- For detekt, `Checks.kt` and `Detekt.kt`, with `detekt-cli-1.23.8-all.jar` as the classpath. Its Kotlin has another name
  for one package: change `com.intellij` to `org.jetbrains.kotlin.com.intellij` in the imports.

Both jars need a file in `META-INF/services` with the name of the provider: `bench.KtlintProvider` in
`io.github.ktlint.core.cli.ruleset.core.api.RuleSetV2Provider`, and `bench.DetektProvider` in
`io.gitlab.arturbosch.detekt.api.RuleSetProvider`.

```sh
mop check . --rules $MOP/kotlin
java -Xmx512m -jar ktlint.jar --log-level=none -R ktlint-bench.jar --editorconfig=$MOP/kotlin/ktlint.editorconfig
java -Xmx2g -jar detekt-cli-1.23.8-all.jar --parallel -dd --plugins detekt-bench.jar --config $MOP/kotlin/detekt.yml
```

For the startup cache, run each once with `-XX:AOTCacheOutput=FILE`, and then with `-XX:AOTCache=FILE`. This needs Java 25.

## Swift

`Checks.swift` is used by both SwiftLint and swift-format. Neither can load compiled rules, so they were built with it:

- **SwiftLint 0.65.1:** add `Checks.swift` and `SwiftLint.swift` to `Source/SwiftLintBuiltInRules/Rules/Lint`, and
  `BenchRule.self` to `BuiltInRules.swift`. Then `swift build -c release --product swiftlint -Xlinker -dead_strip`.
- **swift-format 604.0.0:** add `Checks.swift` and `SwiftFormat.swift` to `Sources/SwiftFormat/Rules`. Then
  `swift run -c release generate-swift-format` and `swift build -c release --product swift-format`.

```sh
mop check . --rules $MOP/swift
swiftlint lint --no-cache --quiet --config $MOP/swift/swiftlint.yml
swift-format lint -r -p --debug-disable-pretty-print --configuration $MOP/swift/swift-format.json .
```
