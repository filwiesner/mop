# Using mop in a project

`mop help` lists every command. `check` exits 1 when it finds errors, and with `--strict` also for warnings.
What is only `info` never fails it. It exits 2 when it couldn't run.

## Choosing rules

The rules in [`mop-rules/`](../mop-rules) are general ones for Kotlin, Compose, Swift and SwiftUI. A team can keep its own
in another Git repository. Merging a pull request in either is the approval, and publishes the rule. Each
project says which rules it uses in `.mop/config`:

```
rules https://github.com/filwiesner/mop.git
rules git@github.com:team/rules.git
```

A repository shares what's in its top-level `mop-rules` folder. `mop` ignores `.mop` files anywhere else in it.

`check` fetches each repository's default branch with your own Git access, tests every rule against its examples, and
keeps a copy in `~/.cache/mop` (or `$XDG_CACHE_HOME/mop`). When the newest rules can't be fetched, don't work or don't fit
the project's own, it says so and keeps using the last ones that did.

It looks for newer rules once a day, and `mop update` looks right away. To look more or less often, add a line with the
number of hours between looks:

```
update-hours 6
```

With `update-hours 0`, only `mop update` looks. After a look that failed, such as without a network, `mop` tries again
within an hour. All projects on a computer share the copy, so when another project gets newer rules, this one uses them
too. Only a pin to a commit prevents that.

Agents do what rules say, so only use repositories where you trust everyone who can merge. To look at new rules before
they arrive, pin a repository to a commit that has a `mop-rules` folder. That's a good idea for rules from outside your
team:

```
rules https://github.com/filwiesner/mop.git at <full-commit-hash>
```

The rules then only change when that line does. `mop update` says when there are newer ones and prints the new line.
The commit has to be a whole one from the default branch, because tags and branches can move.
[Security](../SECURITY.md#what-rules-can-do) has more about what rules can and can't do.

A project can have rules of its own too. Add a line for a folder in the project:

```
rules https://github.com/filwiesner/mop.git
rules .mop/rules
```

Those can build on matchers from the lines above, such as `compose.composable`, so put the project's own folder last.
Add the first `.mop` file before listing the folder in the config. `mop` 0.2.3 stops on an empty folder. `mop test` here
tests them. Start their names with the project's, as in `shop.no-legacy-cart`, so they never clash with shared ones.

For rules that need a version, the config also says what the project uses. `mop` doesn't guess, because
projects often declare several. Until the config says, those rules don't run, and `check` points that out:

```
kotlin 2.3
ios 16
```

Some rules are off until a project asks for them. `mop list` shows which. Most are in one of three groups:

- `style` is a matter of taste. The code does the same either way.
- `strict` finds what can cause problems, but is sometimes fine or a lot of work to change.
- `readable` finds code that works, but is hard to follow in a review, such as a lambda inside another one on one line.
  So far it's only for Kotlin.

Turn them on in the config, one by one or by the first part of their names:

```
use kotlin.style.to-for-pairs
use compose.style
use swiftui.strict
use compose.one-layout as info
```

- `as info`, `as warning` or `as error` changes how serious any rule is. The hook stops commits for warnings and errors.
- A line with only `library` says that other projects use this code. Rules about code that nothing uses are off then.
- `mop check . --use NAME` tries a rule once, without changing the config. Add another `--use` for each one more.

## Checking new code only

- `mop check . --changed` reports only code with uncommitted changes.
- `mop check . --since main` reports only what changed since the branch left `main`, for pull requests.

A finding counts when anything inside what it reports changed. A composable with two layouts side by
side is reported once you touch either of them, not only when its first line changes.

Both only make the report shorter: `mop` still checks the whole project. **They can miss what a change breaks elsewhere.**
Some rules follow calls, so changing a function can make code that calls it break a rule. That code didn't change, so only
a full check reports it. Run `mop check .` in CI, and add `--strict` to fail on warnings too.

Rules about code that nothing uses are different. They also report code that didn't change, when the change removed a use.

## Ignoring findings

Each project lists the findings it accepts in `.mop/ignore`:

```
compose.element-takes-modifier app/ui/Banner.kt::OfflineBanner
  Always full width, callers never style it - Claude, 2026-12-24
```

- `mop ignore RULE FILE:LINE --by WHO --reason WHY` writes the entry from a finding's position.
- `mop ignore RULE --project --by WHO --reason WHY` turns a rule off for the whole project, also a shared one. With
  `FILE` instead of `--project`, it's off in that file.
- The part after `::` is the declaration, parameter or call that was reported, with what it's inside:
  `Screen.Column.Text#2` is the second `Text` directly in that `Column`. Without it the entry covers the
  whole file, and a path of `*` covers the project.
- A type alias has its kind in front, as in ``Types.swift::typealias `Size` ``, because Swift can have an
  `extension Size` in the same file.
- Entries use names, so edits elsewhere don't matter. Adding another `Text` before the second one does.
- `check` points out entries that no longer match anything.
- `mop baseline` accepts everything that is reported now, for starting in an old codebase.

## Common libraries

The general rules only know Kotlin, Compose, Swift and SwiftUI. Where a library works differently, they can be wrong
about your code:

| Library | What happens | What to do |
|---|---|---|
| Orbit, Mavericks | `viewModel.collectAsState()` is reported, though theirs stops in the background too | Leave `compose.collect-with-lifecycle` off |
| Coil | With `use compose.collect-with-lifecycle`, `painter.state.collectAsState()` is reported, though it's only about an image on screen | Ignore those places |
| Google Maps, MapLibre | Markers and layers are treated like ordinary UI | Annotate your composables that show them with `@GoogleMapComposable` or `@MaplibreComposable`, which also lets the compiler check them |
| Compose Destinations, Circuit | Screens that only generated code calls are reported as never shown | Ignore `compose.unused-element` in those files, or with `--project` |

A rule about one library fits better in the [project's or team's own rules](rules.md).

## Limits

- A single-file or directory check can search other project files for call results. For simple calls, `mop find`
  and `mop check` cache fingerprints of files that didn't mention the names or any aliases. Mop checks file identity,
  size and timestamps before reusing a fingerprint. The `discovery` folder in mop's cache holds no source text and
  can be deleted. Without a writable cache, mop still checks the project.
- Types are only known when they're written down or [clear from the project](rules.md#types), and libraries' code isn't
  read. A library's composable, for example, is assumed to draw something unless its name ends in `Effect`, `Provider`
  or the like.
- `typed nullable` follows a `?` through [type aliases](rules.md#type-aliases) and inferred call results.
  It doesn't track how a value changes after a null check.
- When it isn't clear which function a call is to, rules that [follow it](rules.md#from-a-call-to-its-function) find
  nothing there, and nothing says so.
- A file is listed as "not fully checked" when the parser didn't understand a part of it, or a rule took too long there
  and was left out.
- All branches of Swift's `#if` are read as if they were compiled together.
- `--by` is taken on trust.
