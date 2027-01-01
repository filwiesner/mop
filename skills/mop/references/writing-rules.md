# Writing rules for mop

## Workflow

1. **Understand the guideline.** Read all of it, and find real code that breaks it and real code that follows it. Write
   down why it's a problem and what to write instead. If you can't say why, ask, or write your best guess and tell the
   person that it's yours. If the replacement doesn't exist in the project yet, say so, and suggest where to put it.
   List the different ways in which code can break the guideline, so that you don't only cover the one you saw first.
2. **Decide where it goes.**
   - Only true for this project: a `.mop` file in the project's own folder, usually `.mop/rules`. If this is the first
     rule, wait until step 5 to add the folder to the config.
   - True for all of the team's projects: a pull request in the team's rules repository. Only its top-level `mop-rules`
     folder is shared.
3. **Look for what's there.** `mop list` has all rules and matchers, and `mop show NAME` prints one. Change an existing
   rule instead of adding a second one, and use matchers such as `compose.composable` instead of describing it again.
   In `mop` 0.2.3, an empty rules folder blocks `list` and `show` until you add the first rule. `mop find`, `mop facts`
   and `mop verbs` still work.
4. **Find the conditions** with `mop find`. `mop facts FILE` prints everything that `mop` sees in a file, which tells
   you the right words. It's long, so pipe it through `grep` for a name or a line. `mop verbs` lists all conditions.
5. **Write the rule**, with the code from step 1 as the `bad` example. Make up names if the code is private and the
   rules aren't. [Keep it readable](#keep-it-readable). For a new project rules folder, add `rules .mop/rules` to
   `.mop/config` below the shared rules, so you can use their matchers.
6. **Test it:** `mop test`, or `mop test FOLDER` in a rules repository. The number it prints includes shared rules, so
   run `mop show NAME` to be sure that yours is one of them.
7. **Try it on real code:** `mop check .` in the project, or `mop check PROJECT --rules FOLDER` from a rules repository.
   Read every finding, or a good part of them. **It's better to miss something than to report code that's fine**, so
   narrow the conditions until the wrong ones are gone. Then search more widely with `mop find` or `grep`, for code that
   the rule should have found.
8. **Try to break it** in a [scratch project](#a-scratch-project), with the other ways from step 1.
9. **Show the person** the examples, what it finds, and which parts of the guideline it doesn't cover. Say what you
   didn't check. Old code is reported too: ask whether to fix it, leave it, or accept it with `mop baseline`.

### A scratch project

Examples in a rule only prove that it finds what you thought of. Make a folder outside the project, so that nothing in
it gets committed:

```
scratch/.mop/config     the project's lines, but with the full path for its own folder:
                          rules https://github.com/filwiesner/mop.git
                          rules /full/path/to/project/.mop/rules
scratch/src/Bad.kt      code that breaks the guideline in different ways
scratch/src/Good.kt     code that looks similar, but is fine
```

Run `mop check .` in it, and compare the findings with what you expected for each function. Try the code in a lambda, in
a branch, after an early `return`, with another receiver, and with a second thing of the same name. If the rule follows
calls, put the functions in different files. Fix the rule when the difference matters in real code. Otherwise, tell the
person about it.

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
| its type | `Param typed "Modifier"`, `Fun returns "Flow"`. Without quotes: `Param typed function-type`, `Fun returns tuple`, `Param typed nullable` |
| what calling a parameter or property gives | `Param returns "Unit"` |
| what a type alias stands for | `Alias is typealias`, `Alias typed function-type`, `Alias has type Type` |
| a supertype, as written on the class itself | `Type extends "ViewModel"`. Through aliases: `Type has supertype Parent`, `Parent resolves-to "ViewModel"` |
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

Kinds are words such as `function`, `parameter`, `property`, `class`, `call`, `argument`, `lambda`, `if`, `when`, `loop`,
`try`, `return`, `assignment`, `operation`, `comment` and `doc`. `mop verbs` has all of them.

## What has which parts

Ask for these with `has`. `mop` refuses most other combinations, because they can never be true.

| Thing | Parts |
|---|---|
| `function` | `parameter`, `result`, `body`, `receiver` for an extension |
| Kotlin `class` | `parameter` for the primary constructor. A secondary `constructor` has its own, which `mop` 0.2.3 and older reject |
| `call` | `receiver`, `argument`, and `lambda` for one after the `)` |
| `argument` | `lambda` |
| `reference` | `receiver`, such as `view` in `view.text` |
| `property` | `type`, `default`, and `accessor`, named `"get"`, `"set"`, `"didSet"` or `"willSet"` |
| `parameter` | `type`, `default` |
| `typealias` | `type`, which is what it stands for |
| `assignment` | `target`, `value`. `a += 1` and `a++` are assignments too, and `a++` has no `value` |
| `operation`, such as `==`, `&&`, `?:` or `!!` | `operand`, which `is left` or `is right` when there are two |
| `if` | `condition`, `branch`. The last branch can be `else` |
| `when`, `switch` | `subject`, `condition`, `branch`. Each case, such as `is Foo`, is a `condition` of the `when`, not of its branch |
| `guard` | `condition`, and one `branch`, which is its `else` |
| `loop` | `body`, `subject` for what a `for` goes through, `condition` for a `while` or Swift's `for … where` |
| `try` in Kotlin, `do` in Swift | `body`, `catch`, and in Kotlin `finally` |
| `catch` | `type`. It has no `body`: write `Catch contains call Log` |
| `defer` | `body` |
| `return`, `throw` | `value` |
| `doc` | `tag`, named `"param"`, `"throws"` and so on in Kotlin. Its `subject` is the name that it's about |

- **`evaluates-to`** goes from a part to the one call, operation or reference that is all of it: `Exit has value Value`,
  `Value evaluates-to Call`. An `if`, `when` or `a ? b : c` isn't one of those, so look at its branches.
- **An assignment** is named after the last part of what it changes. `view.text = a` and `text[0] = a` are both
  `named "text"`. To tell them apart, use `Change has target Target` and `Target written /^text$/`.
- **Only `+=`:** `Change written /^\S+ *\+=/`. Without the start, it also finds `a = "x += y"`.

## What comes first

| Condition | When it's true |
|---|---|
| `First before Second` | `First` starts earlier, and both are directly in the same declaration or call |
| `First runs-before Second` | `First` starts earlier, and no branch or early `return` keeps both from running |
| `First instead-of Second` | `First` starts earlier, but when it runs, `Second` doesn't: they're in different branches, or `First` is in one that leaves before `Second` |

```
Fun is function
Fun contains call Save
Save calls "save"
Fun contains call Check
Check calls "validate"
Save runs-before Check
```

- Always say that the same function contains both. `runs-before` is also true for code in two different functions.
- For code, use `runs-before`. `before` is for things side by side, such as parameters. It misses calls that are in a
  local variable, in an argument or in a lambda.
- They go by where something starts in the text. In `log(load())`, `log` comes first, and in `user = await load()` the
  assignment does. To find a value that's waited for, write `Change contains await Wait`.
- `runs-before` doesn't promise that either one runs. It says nothing about when a lambda runs, and doesn't know that
  the end of a loop comes before its next round.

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

**Every alternative in `any` has to find the name that you use after it.** If one doesn't, the next condition or matcher
looks for it in the whole file:

```
# Wrong: for `close`, Exit is any `return` in the file
any {
  Fun named "close"
  Fun contains return Exit
}
Exit is return
```

A message can't be `at` a name that only `any` has. A later condition or matcher about it is enough, but it's clearer to
put the `any` in a matcher, such as `exit(Fun, Exit)`, and use that.

**A `receiver` or `default` can't be searched.** `contains` and `uses` find nothing in them, without an error:

- For a receiver, `Save has receiver On` and `On evaluates-to Make`. Then ask about `Make`.
- For a property, leave out the default: `Prop evaluates-to Make`, `Prop contains call Inner` or `Prop uses Other`.
- For a parameter, `Param contains call Inner` or `Param uses Other`. It has no `evaluates-to`.

A call doesn't contain what it's chained onto either. In `make { load() }.save()`, only `make` contains `load`.

**`uses` compares names.** `Fun uses Prop` knows when a local variable hides the property. But for a property called
`zone`, it's also true for `order.zone`, for the function's own parameter `zone`, and for a `zone` in another class of
the file. When it has to be the class's own:

```
Type is class
Type has property Prop
Type contains function Fun
Fun contains reference Name
Name uses Prop
Name written /^((this|self)\.)?\w+$/
not {
  Fun has parameter Param
  Param named Prop
}
```

`Value uses Prop` is also true for `zone.size`. `Value written Prop` is only true for exactly `zone`.

**`contains` and `has` need a kind**, also for a name that you have already: `Block contains call Save`, not
`Block contains Save`.

**Many types aren't known.** `mop` knows those that are written down or clear from the same file, such as
`val state = Foo()`. `val names = repository.load()` has none, and `not Names typed "List"` is true for it. So say which
types are wrong, not which are right. `mop facts FILE | grep inferred` shows what it worked out.

**Only types that aren't written.** Keep the kind, to exclude callbacks, and combine conditions. A property whose
type is a nullable `String` that isn't written, such as `val name = value as? String`:

```
Prop is property
Prop typed "String"
Prop typed nullable
not Prop has type Type
```

For functions, use `returns` and `not Fun has result Result`. Up to 0.2.3 there was `inferred` for this. A Kotlin
block body without a type, `fun save() { }`, already has a `result` named `"Unit"`, so these are different:

```
# Inferred Unit: `fun save() = store()`, when `store` is clearly `Unit`
Fun is function
Fun returns "Unit"
not Fun has result Result
```

```
# Implicit Unit: `fun save() { }`, but not `fun save(): Unit { }`
Fun is function
Fun has result Result
Result named "Unit"
not Result written /./
```

The second also finds an interface's `fun save()`.

**Don't find `Unit` results with `returns-value`.** It means a `result` is there and isn't named `Unit` or `Void`, so
`not Fun returns-value` is also true for `fun load() = repository.load()`, whatever that gives. And with
`typealias Done = Unit`, `fun save(): Done` counts as `returns-value`. Use `Fun returns "Unit"`.

**`has` or `contains`.** Parts and members use `has`. Code inside a body uses `contains`.

**`named` or `written`.** `scope.launch { }` is `named "launch"`. It's `written "scope.launch"`.

**What's written or what it means.** After 0.2.3, `typed`, `returns` and `resolves-to` follow type aliases, also
from other files. `is`, `has`, `named`, `written`, `extends` and `returns-value` only look at the code. With
`typealias Saved = String?`:

- `val name: Saved` is `typed "Saved"`, `typed "String"` and `typed nullable`, and so is `val copy = name`. Neither
  `is nullable`, because there's no `?` on them.
- `fun load(): Saved` `returns "String"` and `returns nullable`.
- For the name in the code, use `Property has type Type` and `Type named "Saved"`.
- For a type you've named yourself, such as a type argument or supertype, use `Item resolves-to "String"`.

**`returns` is about what a call gives.** For `val load: () -> User`, `Load returns "User"`, and so does its type. For a
function it's the function's own result: `fun make(): () -> User` `returns function-type`, not `returns "User"`.

**`calls` or `named`.** `Call calls Helper` finds the function that's really called, in any file. `Call named Helper` only
compares names in one file, so `model.edit()` fits every `edit()`.

**`not` with calls that aren't clear.** When more than one function fits, or the type before the dot isn't known,
`Call calls Helper` is true for none, and `not { Call calls Helper … }` is true. To report what a function doesn't do,
put `Call calls Helper` outside of the `not`.

**Only `call`s are calls.** A name without `()` is a `reference`.

**`mop` 0.2.3 and older miss Kotlin's implicit `java.lang` import.** There, `calls "java.lang.Thread.sleep"` misses
`Thread.sleep(1)`. Write `calls /^(java\.lang\.)?Thread\.sleep$/`.

**Names in documentation are compared as they're written.** `@throws java.io.IOException` and `throw IOException()`
don't match in `Subject named New`. Don't rebuild that comparison out of regexes. Tell the person that the rule needs
the same form in both.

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
- A `private` one has no dot and only works in its file: `private matcher exit(Fun, Exit) { … }`. Others work in every
  file, without importing them.
- `Call calls shop.some-matcher` is true when it calls something that the matcher finds, in any file. It goes by name and
  imports, so it can be wrong about `value.edit()`. `Call calls Helper` and then `shop.some-matcher(Helper)` is exact.
- A matcher can use itself after `calls`, to follow calls however many functions down:

```
matcher shop.saves(Fun) {
  reason "Saves, itself or through other functions."

  when kotlin {
    Fun is function
    Fun contains call Call
    any {
      Call calls "save"
      Call calls shop.saves
    }
  }
}
```

In there, only `Call calls shop.saves` works, which goes by name. `shop.saves(Helper)` is refused, because a matcher
can't use itself directly. A rule can be exact about the first call, with `Call calls Helper` and `shop.saves(Helper)`.

## Keep it readable

A person has to approve the rule, and someone has to change it later. It can be as long as the guideline needs, but each
line should say something about the guideline.

- **Describe the idea, not each way to write it.** Don't copy the same conditions for each depth of nesting, number of
  arguments or letter of the alphabet. Nobody can check that, and it still misses the next case.
- **Use what's there:** `contains` for any depth, `at-least` for a number, a matcher that uses itself for a chain of
  calls, `Type named Fun` to compare names, and `(?i)` at the start of a regex to ignore case.
- **Name the parts** with matchers, and split a rule when its parts need different messages.
- **If only a trick can find a case, leave it out**, and say so. Cover the common ways to break the guideline well.
  Don't fit the rule to your examples or to the code you happened to see.

## What rules can't see

Tell the person when one of these matters for the guideline. Also put it in a comment (`#`) above the rule:

- **Names from loops, lambdas and patterns**, such as `row` in `for (row in rows)`, `item` in `{ item -> }` or `a` in
  `val (a, b) = pair`. Only the code that uses them is there, as a `reference`. There's no `property` or `parameter` for
  them.
- **When a lambda runs**, or whether it does, and what an earlier round of a loop did.
- **Most types** that aren't written down, and the code of libraries, including its type aliases.
- **Aliases used as qualifiers.** With `typealias Alias = Box`, mop doesn't expand `Alias` in `Alias.Value`.
  In Swift it can also miss that a value is still optional after unwrapping a nested optional once.
- **Declarations in other files**, apart from what [type aliases](#easy-mistakes) stand for. `Param has type Type` and
  `Type named Model` find a class only in the same file.
  `Call calls Helper` does go to a function in another file. `Call calls shop.some-matcher`, `used-in` and
  `used-outside` look at the whole project too, but don't give you a name for what's there.

## Not a rule

Say so when a guideline doesn't fit, for example when it needs types that aren't written down, depends on taste case by
case, or is something the compiler or a formatter already does. When a rule can check one part well, write that one, and
say which part is left to people. A sentence in `AGENTS.md` can be better then.

The [full documentation](https://github.com/filwiesner/mop/blob/main/docs/rules.md) also covers statements, operators,
types, comments, matchers that take texts, and versions.
