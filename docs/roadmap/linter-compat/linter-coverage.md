# Can teams replace their linters with mop 0.2.2?

Start with detekt in projects that run it without type resolution. Its default profile has 85 checks in that scope.
For 41, the main condition looks straightforward to write today. Another 32 have useful approximations.
The remaining 12 need syntax, layout or metrics work. Even the first 41 need rules, configuration and comparison tests.

[Rule-by-rule inventory](linter-coverage.csv) · [Release examined](https://github.com/filwiesner/mop/tree/v0.2.2) ·
[Rule language at that release](https://github.com/filwiesner/mop/blob/v0.2.2/docs/rules.md)

## What the counts mean

These are estimates of what an author can express, based on the upstream inventories, mop's documented facts and
conditions, and small probes. I have not run each upstream test suite against a port. **No row certifies parity.**
The unit is one upstream rule ID, so similar checks count again across tools. Reporting formatting problems counts;
rewriting code does not. Each row has one primary assessment:

- **Candidate:** the main check maps to existing facts and conditions. Exceptions, defaults, locations and options still need testing.
- **Partial:** a useful subset looks possible, but common cases or distinctions need more investigation or engine work.
- **Layout:** needs positions, whitespace, line breaks, indentation or relationships between tokens.
- **Syntax:** needs additional source facts or comparisons, such as a package declaration, modifier order or sorted names.
- **Metrics:** needs counting or scoring beyond simple thresholds, or a different definition of length.
- **Integration:** checks SwiftLint commands, suppressions or custom rules.
- **Excluded:** detekt rules marked `@RequiresTypeResolution` or SwiftLint analyzer rules. This is a scope filter.
  Some have useful source-only subsets. Some retained detekt rules also use optional type information; compare their
  behavior with type resolution off.

| Inventory | Total | Excluded | In scope | Candidate | Partial | Layout | Syntax | Metrics | Integration |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| detekt | 210 | 65 | 145 | 61 | 60 | 8 | 11 | 5 | 0 |
| ktlint | 107 | 0 | 107 | 5 | 17 | 78 | 7 | 0 | 0 |
| SwiftLint | 256 | 5 | 251 | 79 | 102 | 43 | 18 | 5 | 4 |
| swift-format | 43 | 0 | 43 | 10 | 23 | 3 | 7 | 0 | 0 |
| **Total** | **616** | **70** | **546** | **155** | **202** | **132** | **43** | **10** | **4** |

Even if teams leave all 132 layout checks to another tool, 259 of the remaining 414 are partial or blocked.
The partial column is the biggest uncertainty. For example, `large_tuple` can see written tuple types in ordinary
signatures but misses aliases. `ReturnCount` can count returns, but matching the upstream exclusions matters.
Moving a row to “candidate” should require a concrete rule and examples for the missing cases.

### What teams enable

| Selection, after exclusions | In scope | Candidate | Partial | Other gaps |
|---|---:|---:|---:|---:|
| detekt defaults | 85 | 41 | 32 | 12 |
| SwiftLint defaults | 102 | 25 | 42 | 35 |
| [Wikipedia iOS](https://github.com/wikimedia/wikipedia-ios/blob/d66122b86613ad694b1f0677ce4885c323b5efef/.swiftlint.yml) | 68 | 17 | 27 | 24 |
| [DuckDuckGo Apple](https://github.com/duckduckgo/apple-browsers/blob/f76d432bc9de031ce7a8b69305fe90f8ce721679/.swiftlint.yml) | 85 | 21 | 34 | 30 |

The last two apply root `disabled_rules` and `opt_in_rules` to SwiftLint 0.65.1 defaults, without running either project.
Wikipedia disables 34 checks including `force_try` and `force_cast`, but sets `vertical_whitespace.max_empty_lines`
to 2. DuckDuckGo disables 19 and adds `file_header` and `closure_spacing`. Its two custom regexes also need individual
ports, including path exclusions and which kinds of tokens count. They are outside the built-in ID counts.

## What the release changed

The [release rules](https://github.com/filwiesner/mop/tree/v0.2.2/mop-rules) have 78 `rule` declarations:
21 Kotlin, 9 Swift, 29 Compose, 18 SwiftUI and one shared UI rule. The 0.2.1 tag had 72.
The six additions are Kotlin readability checks. The larger gain is in what new rules can ask.
All 135 definitions (including matchers) passed `mop test` with the 0.2.2 binary and tag together.
The older checkout's rules failed under that binary on the quoted `function` type. Pin and test rule revisions
with their engine.

The [speed comparison](../../speed.md#the-rules) aligned 14 Kotlin and 13 Swift checks written for the benchmark.
It disabled native suppressions. The same finding counts there don't measure compatibility with upstream defaults.
Even similar shipped rules differ: `kotlin.strict.no-empty-catch` skips cleanup calls, some paths and documented
catches, and uses different exception-name logic from detekt's `EmptyCatchBlock`.

### Checks tried with 0.2.2

| Input | Observation |
|---|---|
| Kotlin `import foo.*`, empty `catch (e: Exception) {}`, unused parameter | `import` with `named /\.\*$/`, `Catch is empty` and `not Fun uses Param` each found the intended example. |
| `suspend fun run() { helper() }` with `fun helper() { runBlocking { work() } }` in a second file in the same package | Searching the folder followed `Call calls Helper` and reported `runBlocking` in the second file. Searching only the first file outside a project missed it. |
| Swift `input as! String` and `try! save(a)` | `operation` and `try` with `is forced` each matched once. |
| `protocol CarDelegate where Self: AnyObject {}` | `P extends "AnyObject"` matched. |
| Stored `delegate` beside `otherDelegate` with an explicit getter | Excluding properties with an accessor selected only the stored one. A complete rule must distinguish observers such as `didSet` from getters. |
| `typealias Triple = (Int, Int, Int)` | No tuple fact. |
| `file lines at-least 2` | Rejected. `lines` on a declaration and `line-length` at its start cannot check every physical line. |

Cross-file calls are useful for policies such as banning blocking helpers inside suspending code. The resolver can
silently leave calls unresolved, including ambiguous overloads, aliases and unknown receiver types. A negative query
can then report a false positive. Keep “unknown” separate from “no match” when comparing results. Run full projects
for comparison: the release's changed-only modes can miss effects in unchanged callers.

## What to build first

1. **Port a detekt profile and compare findings.** Start with `WildcardImport`, `EmptyCatchBlock`, `LongParameterList`,
   `FunctionNaming` and `TooGenericExceptionCaught`. On Swift add `force_try`, `force_cast`, `weak_delegate` and
   `class_delegate_protocol`. Run upstream good/bad fixtures and a pinned project with both tools. Compare by upstream
   ID, file and location; list misses, extras, suppressed findings and incompletely checked files separately. Test
   changed thresholds, excluded paths and inline suppressions. Reuse the benchmark examples as a starting point.
2. **Make adoption measurable.** Read detekt YAML, `.swiftlint.yml`, `.editorconfig` and `.swift-format` into a
   migration report. Map IDs, severities, options, paths and versions; report unsupported settings explicitly.
   Preserve `@Suppress`, SwiftLint disable/enable scopes and existing baselines. Provide CI adapters for the formats
   teams actually consume, such as Checkstyle, SARIF and Xcode diagnostics. mop already has JSON, severity controls,
   baselines and its own ignore file. Rebaselining everything would hide disagreements.
3. **Expose source positions without adding a formatter.** Start with physical lines including blank lines, raw
   indentation, trailing spaces and final newline. Then expose adjacent tokens, gaps, delimiters, comments, columns,
   and their enclosing constructs. Test tabs, CRLF, Unicode and multiline strings. This targets 78 of 107 ktlint
   entries; wrapping and indentation still require policy logic and `.editorconfig` handling.
4. **Expand syntax and measurements from failing examples.** Prioritize aliases, patterns, literals, package names,
   ordered modifiers, import sorting and explicit braces. Add filtered line counts, grouping by value, nesting depth
   and weighted counts for complexity. Simple `at-least` counts already cover many parameter and member limits.
5. **Keep the compiler boundary explicit.** For projects using analyzer rules or type resolution, retain those checks
   in the original tool or document the loss. More source inference can improve a subset. Without module, dependency
   and type information, exact equivalence across projects remains an unsafe promise.

## Inventory sources

Versions match the repository benchmark. Counts can be checked by grouping the CSV by tool, profile and assessment.

- [detekt 1.23.8](https://github.com/detekt/detekt/blob/v1.23.8/detekt-core/src/main/resources/default-detekt-config.yml):
  second-level rule entries, `active` for defaults, matched to same-named [source files](https://github.com/detekt/detekt/tree/v1.23.8)
  for the type-resolution marker. Excludes separate plugins, formatting wrappers and deprecated rules absent from the config.
- [ktlint 2.0.0](https://github.com/pinterest/ktlint/blob/2.0.0/ktlint-ruleset-standard/src/main/kotlin/io/github/ktlint/core/ruleset/standard/StandardRuleSetProvider.kt):
  registered standard providers and their `StandardRule` IDs, including experimental rules. No assumption that all run by default.
- [SwiftLint 0.65.1](https://realm.github.io/SwiftLint/rule-directory.html): directory sections for default, opt-in and
  analyzer rules. The live directory changes; the CSV records the selection.
- [swift-format 604.0.0](https://github.com/swiftlang/swift-format/blob/604.0.0/Documentation/RuleDocumentation.md):
  named rules only. Additional pretty-printer diagnostics and configuration are outside this count.
