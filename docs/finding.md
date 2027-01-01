# Finding code

`mop find` searches a project with the conditions that [rules](rules.md) are made of, without writing a rule.
Use it to try conditions on real code before they become a rule, or for questions about how code is built. For a
name on its own, `grep` is simpler.

```
$ mop find . 'Fun is "suspend"' 'Fun contains call Block' 'Block calls "runBlocking"'
app/Stops.kt:14:9: runBlocking { api.stops() }
1 found in 2 files
```

Each condition is one line. They can also come from standard input:

```sh
mop find . <<'END'
Fun is function
at-least 8 Param { Fun has parameter Param }
END
```

- It shows the last thing the conditions name. `--show Fun` picks another one.
- Names such as `Fun` are up to you. The same name always means the same piece of code.
- What's only named inside `not` or `at-least` can't be shown.
- The matchers of the project's rules work too. `mop list` has them all.
- `--changed` and `--since main` search only code that changed, and `--json` is for scripts.
- Ignored findings don't matter here, and finding something isn't an error.
- Conditions that aren't about each other multiply, such as every pair of calls in a file. When that or a slow regex takes
  too long in a file, the last line says so. To count things, use `at-least`.

`mop verbs` lists every verb and kind, and `mop facts FILE` prints what `mop` sees in a file, which helps
when a search finds nothing.

## Examples

| To find | Conditions |
|---|---|
| Coroutines started in a button | `Button calls "Button"` `Button contains call Launch` `Launch calls "launch"` |
| Composables without documentation | `compose.composable(Fun)` `not Fun has doc Any` |
| Composables that no other composable uses | `compose.composable(Fun)` `not Fun used-in compose.composable` |
| Functions that a button calls | `Button calls "Button"` `Button contains call Call` `Call calls Helper` |
| Private classes that nothing uses | `Type is class` `Type is "private"` `not Type used-in compose.composable` `not Type used-outside compose.composable` |
| Classes that extend something | `Type is class` `Type extends "ViewModel"` |
| Calls without a named argument | `Call calls "AsyncImage"` `not { Call has argument Text` `Text named "contentDescription" }` |

A search that turns out useful can become a rule: put the same conditions in its `when` block.
