`mop` checks Kotlin and Swift against rules in `.mop` files. Agents draft
rules; people review and approve them.

## Where to start

- Writing Blood: use the `blood` skill. See [development](docs/development.md)
  for the layout, compiler comparisons and releases.
- Rule language: [syntax](docs/rules.md), [authoring skill](skills/mop/SKILL.md)
  and [published rules](mop-rules/README.md). Use `mop verbs` for supported
  conditions and `mop facts FILE` to see what the parser found.

## Working together

- **The project owner maintains `AGENTS.md`.** Discuss proposed changes
  directly with the owner and get explicit approval before editing this file.
- Lead with the answer or recommendation. Explain the practical effect in
  plain language. Check assumptions, including the user's and your own.
- Show syntax proposals with a small rule and Kotlin or Swift it should
  and shouldn't match. For changes, show the difference before and after.
- Handle implementation details independently. For consequential changes
  to scope, semantics or performance, recommend an option and pause for a decision.

## Invariants

- **One concept, one implementation.** Extend the analysis that owns the
  answer. `languages/` extracts facts; `engine/` resolves calls and evaluates rules.
- **Syntax describes code.** Authors should be able to predict what a rule
  means without knowing how mop represents code internally.
- **Prefer composition.** Before adding syntax, try expressing the rule
  naturally with existing conditions and matchers.
- **Conservative resolution.** Leave ambiguous calls unresolved.
- **Lossless filtering.** `scan.blood` runs local rules early. A filter may
  retain extra files, but must never discard a possible cross-file match.
- **Pay for what's used.** Only collect call information, compute ignore
  anchors or run project-wide analysis when the check needs them.
- **Experimental syntax, published rules.** Remove superseded paths and
  update callers, tests, docs and the skill. Merging `mop-rules/` publishes
  rules, so release new syntax before using it there.
- **Reconsider recurring problems.** If successive reviews uncover the same
  class of bug, revisit the design before adding another special case.

## Implementation

- When a dependency lands, reconsider whether the updated base makes
  parts of the implementation redundant.
- Split code by responsibility, not size. For a new condition, trace a similar
  one through `engine/`: `rule.blood` (syntax and `mop verbs`), `sense.blood`
  (impossible combinations), `order.blood` (evaluation order) and `engine.blood` (matching).
- For recurring mistakes, consider whether a better API, diagnostic or test
  could prevent them. If agents struggle with a rule, try writing it using
  only the skill and docs.

## Verification

- Reproduce bugs independently and add a focused regression test. Run
  `blood test` for Blood changes.
- For parser or call resolution changes, follow the compiler comparisons
  in the development guide. Check both languages for shared changes.
  Inspect targets with `mop facts PATH --calls`.
- For cross-file changes, put the declaration and use in separate files.
  Check the caller alone and the whole project: `--changed` and `--since`
  can hide findings in unchanged callers.
- For `mop-rules/`, run `mop test mop-rules` with both the checkout and
  the latest release. `blood test engine/rules_tests.blood` also checks that
  `good` examples pass other rules. For skill examples run `mop test skills/mop/examples`.
- Aim for zero regression. Compare equivalent release builds against the
  PR base on identical inputs. Account for changes in findings, then compare
  time, memory and scaling. Measure single-file and project checks separately
  where relevant. Profile before optimizing; measure uncached costs before
  adding a cache. Keep runs focused. See [benchmarks](docs/speed.md).

## Reviews

- Stay read-only unless asked to fix issues. Lead with merge readiness.
  Separate regressions, existing limitations and optional improvements.
  Give evidence and the outcome needed; leave implementation to the author.
