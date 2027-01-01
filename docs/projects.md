# Using mop in a project

`mop help` lists every command. `check` exits 1 when it finds errors, and with `--strict` also for warnings.
What is only `info` never fails it. It exits 2 when it couldn't run.

## Choosing rules

The rules in [`rules/`](../rules) are general ones for Kotlin, Compose, Swift and SwiftUI. A team can keep its own
in another Git repository. Merging a pull request in either is the approval, and publishes the rule. Each
project says which rules it uses in `.mop/config`:

```
rules https://github.com/filwiesner/mop.git
rules git@github.com:team/rules.git
```

`check` fetches each repository's default branch with your own Git access, tests every rule against
its examples, and keeps a copy in `~/.cache/mop` (or `$XDG_CACHE_HOME/mop`). It looks for newer rules
once a day; `mop update` looks right away. When the newest ones can't be fetched or don't
work, it says so and keeps using the last ones that did. That includes shared rules that no longer fit the
project's own, because both define the same name or a matcher the project uses is gone.

To look more or less often, add a line with the number of hours between looks:

```
update-hours 6
```

After a look that failed, such as without a network, `mop` tries again within an hour.

Agents do what rules say, so only use repositories where you trust everyone who can merge. To look at new rules before
they arrive, pin a repository to a commit. That's a good idea for rules from outside your team:

```
rules https://github.com/filwiesner/mop.git at fa2acda7449c26c3306e63cc2e4f7e3e96476cd0
```

The rules then only change when that line does. `mop update` says when there are newer ones and prints the new line.
The commit has to be a whole one from the default branch, because tags and branches can move.
[Security](../SECURITY.md#what-rules-can-do) has more about what rules can and can't do.

Rules can also come from a single file on a server, instead of a Git repository:

```
rules https://example.com/team.mop
```

- When the file changes, everyone gets the new rules as soon as from a repository. It can't be pinned, because
  a server only has the newest one.
- Its rules can't use matchers from the other lines.
- `mop` downloads files with `curl`, without logging in, and only over `https://`. It leaves out your
  `~/.curlrc`, but uses a proxy from variables such as `HTTPS_PROXY`.
- When the file is empty or doesn't work, the last rules that did stay in use.

An address has to end in `.git` for a repository, or in `.mop` for a file. Only after `.mop` can something like `?v=2`
follow. Any other address is an error, and nothing is checked until it's fixed.

A project can have rules of its own too. Add a line for a folder in the project:

```
rules https://github.com/filwiesner/mop.git
rules .mop/rules
```

Those can build on matchers from the lines above, such as `compose.composable`. `mop test` in the project
tests them. Start their names with the project's, as in `shop.no-legacy-cart`, so they never clash with
shared ones.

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

Both only make the report shorter. `mop` still reads the whole project, because some rules follow calls into other
files, so they take slightly longer than a full check.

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

- Types are only known when they're written down or [clear from the same file](rules.md#types), and libraries' code isn't
  read. A library's composable, for example, is assumed to draw something unless its name ends in `Effect`, `Provider`
  or the like.
- Whether something can be null is only known when it's written down. A rule about that misses
  `fun state() = saved` and `fun state(): Saved` with `typealias Saved = String?`. Nothing says so when that happens:
  "not fully checked" is only about code that `mop` couldn't read, or where a rule had too many combinations to try.
- Files with a part the parser didn't understand are listed as "not fully checked".
- All branches of Swift's `#if` are read as if they were compiled together.
- `--by` is taken on trust.
