# Writing rules for mop

## Workflow

1. **Understand the complaint.** Start from real code that someone doesn't like. Write down why it's a problem and what
   to write instead. If you can't say why, ask, or write your best guess and tell the person that it's yours.
   If the replacement doesn't exist in the project yet, say so, and suggest where to put it.
2. **Decide where it goes.**
   - Only true for this project: a `.mop` file in the project's own folder, usually `.mop/rules`. Create it if needed and
     add `rules .mop/rules` to `.mop/config`.
   - True for all of the team's projects: a pull request in the team's rules repository. Only its top-level `mop-rules`
     folder is shared.
3. **Look for what's there.** `mop list` has all rules and matchers, and `mop show NAME` prints one. Change an existing
   rule instead of adding a second one, and use matchers such as `compose.composable` instead of describing it again.
4. **Find the conditions** with `mop find`. `mop facts FILE` prints everything that `mop` sees in a file, which tells
   you the right words. It's long, so pipe it through `grep` for a name or a line. `mop verbs` lists all conditions.
5. **Write the rule**, with the code from step 1 as the `bad` example. Make up names if the code is private and the
   rules aren't.
6. **Test it:** `mop test`, or `mop test FOLDER` in a rules repository. The number it prints includes shared rules, so
   run `mop show NAME` to be sure that yours is one of them.
7. **Try it on real code:** `mop check .` in the project, or `mop check PROJECT --rules FOLDER` from a rules repository.
   Read every finding, or a good part of them. **It's better to miss something than to report code that's fine**, so
   narrow the conditions until the wrong ones are gone.
8. **Show the person** the examples, what it finds, and what it misses. Old code is reported too: ask whether to fix it,
   leave it, or accept it with `mop baseline`.

## A rule

```
rule shop.no-run-blocking {
  filed 2026-12-28
  reason "`runBlocking` holds the thread until it's done, which other coroutines may be waiting for."

  when kotlin {
    Fun is function
    Fun is "suspend"
    Fun contains call Blocking
    Blocking calls "runBlocking"
  }
  warning at Blocking "`{Fun}` is a suspend function, so it can call this directly"

  kotlin {
    bad """
      suspend fun load() {
          runBlocking { api.stops() }
      }
    """

    good """
      suspend fun load() {
          api.stops()
      }
    """
  }
}
```

- **Names** have a dot. Start a project's own with the project's name.
- **`filed`** is today's date. **`reason`** says why, for someone who disagrees. `source "https://…"` can link to
  guidance, and `author "NAME"` can say who to ask. Some teams require that.
- **`Fun`** and **`Blocking`** are names you pick, with a capital letter and more than one letter. The same name is the
  same piece of code on every line. Names from the code itself go in quotes or a `/regex/`.
- **The message** goes to whoever wrote the code. Say what to do. `{Fun}` puts in the name, or the code of what has none,
  and `{Fun written}` always the code. Never show what could be a password or a key.
- **How serious:** `error` fails every check, `warning` stops commits, `info` stops nothing.
- **Examples** show the idea and nothing else, because agents copy them. Add another `good` one for code that's allowed on
  purpose. All `bad` ones come first. If the code doesn't show why it's good, say so in a comment in it.
- `when swift { }` is for Swift, and `when { }` for both. A rule can have one block for each language.
- `#` starts a comment.
- `optional`, on a line of its own, keeps a rule off until a project has a `use` line for it.

## Conditions

| To say | Write |
|---|---|
| what something is | `Fun is function`, `Call is call`, `Type is class` |
| a keyword in front of it | `Fun is "suspend"`, `Property is "private"` |
| its name | `Fun named "load"`, `Fun named /^load[A-Z]/` |
| how it's written in the code. `5000`, `5_000` and `5.seconds` are all different | `Size written "0"`, `Time written /^5_?000$/` |
| what its whole value is | `Arg evaluates-to Call` |
| a call to something | `Call calls "launch"`, which also finds `scope.launch { }` |
| the project's own function that a call is to, in any file | `Call calls Helper`, and then `Helper contains call Inner` |
| a part of it | `Fun has parameter Param`, `Call has argument Arg`, `Arg has lambda Block` |
| that a function has code, unlike an `abstract` one | `Fun has body Body` |
| that a property is computed, or what it does when it changes | `Prop has accessor Getter`, `Getter named "get"`. In Kotlin also `not Getter uses "field"`, because with that it stores a value |
| its type | `Param typed "Modifier"`, `Fun returns "Flow"`. Without quotes for types that have no name: `Param typed function-type`, `Fun returns tuple` |
| a supertype, as written on the class itself | `Type extends "ViewModel"` |
| an annotation | `Fun annotated "Composable"` |
| anywhere inside it | `Fun contains call Inner` |
| inside it, but not in a lambda or branch | `Fun contains-directly return Out` |
| the closest call around it | `Button encloses call Text` |
| that it's used | `Fun uses Param` |
| one of several | `any { … }`, with `all { … }` for conditions that belong together |
| how many | `at-least 7 Param { Fun has parameter Param }` |
| how many lines it's on | `Block lines 1`, `Fun lines at-least 60` |
| how long its line is, without indentation | `Block line-length at-least 90` |
| which file | `file path /\/domain\//`, `file imports "java.util"` |
| its Kotlin package | `Home is package`, `Home named /\.domain(\.\|$)/` |
| an import, by its full name | `Ref is import`, `Ref named /^com\.shop\.data\./` |
| what the file calls it, and that nothing uses it (Kotlin) | `Ref has local-name Name`, `not file uses Ref` |

Kinds are words such as `function`, `parameter`, `property`, `class`, `call`, `argument`, `lambda`, `if`, `when`, `loop`,
`try`, `return`, `assignment`, `operation`, `comment` and `doc`. `mop verbs` has all of them.

## Easy mistakes

**`not` means that nothing fits.** Conditions that belong together go in one block:

```
# A test without any assert
not {
  Test contains call Assert
  Assert calls /^assert/
}
```

As separate lines, `Test contains call Assert` and `not Assert calls /^assert/` find tests with *some* other call, which
is nearly all of them. A name that's first used inside `not` or `at-least` can't be used outside it.

**Many types aren't known.** `mop` knows those that are written down or clear from the same file, such as
`val state = Foo()`. `val names = repository.load()` has none, and `not Names typed "List"` is true for it. So say which
types are wrong, not which are right. `mop facts FILE | grep inferred` shows what it worked out.

**`has` or `contains`.** Parts and members use `has`. Code inside a body uses `contains`.

**`named` or `written`.** `scope.launch { }` is `named "launch"`. It's `written "scope.launch"`.

**`calls` or `named`.** `Call calls Helper` finds the function that's really called, in any file. `Call named Helper` only
compares names in one file, so `model.edit()` fits every `edit()`.

**`not` with calls that aren't clear.** When more than one function fits, or the type before the dot isn't known,
`Call calls Helper` is true for none, and `not { Call calls Helper … }` is true. To report what a function doesn't do,
put `Call calls Helper` outside of the `not`.

**Only `call`s are calls.** A name without `()` is a `reference`.

**Regexes match anywhere**, unless they have `^` and `$`. For types, annotations and `calls`, a match has to reach
the last part of a name with dots: `/^FocusState/` doesn't find `FocusState.Binding`, but `/^FocusState\.Binding$/` does.
Don't end one with `.*`, because `calls /^hide.*/` also finds `hideButton.tap()`.

**Nothing found?** Remove conditions until something is, and compare `mop facts FILE` with what you wrote.

## Matchers

A matcher gives conditions a name, so rules read like sentences. Make one when two rules need the same conditions, or
when blocks would go three deep:

```
matcher shop.view-model(Type) {
  reason "Our ViewModels, which all extend one of these."

  when kotlin {
    any {
      Type extends "ViewModel"
      Type extends "BaseViewModel"
    }
  }
}
```

- Use it in a rule as `shop.view-model(Model)`. A matcher can also take more than one name.
- A `private` one has no dot and only works in its file. Others work in every file, without importing them.
- `Call calls shop.some-matcher` is true when it calls something that the matcher finds, in any file. It goes by name and
  imports, so it can be wrong about `value.edit()`. `Call calls Helper` and then `shop.some-matcher(Helper)` is exact.
- A matcher can use itself after `calls`, to follow calls however many functions down.

## Not a rule

Say so when a guideline doesn't fit, for example when it needs types that aren't written down, depends on taste case by
case, or is something the compiler or a formatter already does. A sentence in `AGENTS.md` can be better then.

The [full documentation](https://github.com/filwiesner/mop/blob/main/docs/rules.md) also covers statements, operators,
types, comments, matchers that take texts, and versions.
