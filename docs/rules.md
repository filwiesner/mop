# Writing rules

> [!WARNING]
> `mop` is experimental, and all of this syntax can still change. After updating `mop`, run `mop test` to see whether
> your rules still work.

A **matcher** describes a pattern and gives it a name. A **rule** combines matchers and conditions, and
says what to report.

Words that start with a capital letter, like `Fun` and `Modifier` below, are names you pick for a piece of
code. Nothing about them is built in: `mop` looks for code that makes every line true, so `Fun` is a
composable function only because a condition says so. A condition starts with such a name, followed by a verb:
in `Fun has parameter Modifier`, `has` is the verb, and `Modifier` becomes the name of that parameter. Within
one rule, the same name is the same piece of code on every line. Names and keywords from the code itself are
always in quotes or a `/regex/`.

Most conditions look at one file, and [some at the whole project](#one-file-or-the-whole-project).

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/matching-dark.svg">
  <img alt="Three conditions, each connected to the code that makes it true: Fun is &quot;suspend&quot; to the word suspend, Fun contains call Block to the whole call, and Block calls &quot;runBlocking&quot; to its name." src="images/matching.svg">
</picture></p>

```
matcher compose.modifier-parameter(Fun, Modifier) {
  reason "Callers style an element through its Modifier parameter."

  when kotlin {
    Fun has parameter Modifier
    Modifier typed "androidx.compose.ui.Modifier"
  }
}

rule compose.element-takes-modifier {
  filed 2026-12-24
  reason "Without it, callers have to wrap the element to position or style it."

  when {
    compose.unit-composable(Fun)
    not compose.modifier-parameter(Fun, Modifier)
  }
  warning at Fun "`{Fun}` emits UI but has no modifier parameter"

  kotlin {
    bad """
      @Composable
      fun PrimaryButton(text: String) { Text(text) }
    """
  }
}
```

## What code is made of

`mop facts FILE` lists what `mop` sees in that file alone. There are two kinds of things:

- **Declarations and calls**, such as `function`, `class`, `struct`, `property`, `parameter`, `call` or `try`. `init`,
  Swift's `deinit` and Kotlin's `constructor` are kinds of their own, not functions. A primary constructor's parameters
  belong to the class.
- **Parts** of those:

| Part | Of |
|---|---|
| `argument` | a call. Its name is its label, if it has one |
| `lambda` | a call, an argument, or other code |
| `receiver` | a call or reference, such as `scope` in `scope.launch { }`, or an extension |
| `type` | a parameter, property, `catch`, `is` or `as` |
| `input`, `result` | a function type. A function also has a `result` |
| `type-argument` | a type or call, such as `Text` in `List<Text>` or `load<Text>()` |
| `type-parameter` | a declaration, such as `T` in `class Box<T>` |
| `default` | a parameter or property |
| `accessor` | a property, such as [`get` or `didSet`](#accessors) |
| `annotation`, `supertype` | a declaration. Types have annotations too |
| `doc` | a declaration |

These verbs say how things are related:

- `has`: it's one of its parts or members. `Fun has parameter Slot`, `Call has argument Click`,
  `Click has lambda Block`, `Class has function Fun`
- `contains`: it's anywhere inside it. Use this for code: `Block contains call Save`.
- `contains-directly`: it's inside it, but not in a lambda, branch or other block in there.
- `encloses`: the closest call or declaration around it, through arguments and lambdas. In
  `Button(onClick = { save() })`, `Button encloses call Save`, but `Button` doesn't directly have it.

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/names-dark.svg">
  <img alt="Three conditions and the code each new name stands for. Click is the argument onClick = { save() }, Block is the lambda { save() }, and Save is the call save()." src="images/names.svg">
</picture></p>

This finds an icon without a description:

```
Icon calls "Icon"
Icon has argument Description
Description named "contentDescription"
Description is null
```

## Statements

`if`, `when`, `switch`, `guard`, `loop`, `return`, `throw`, `break`, `continue`, `defer` and `assignment` are things too.
Most have parts of their own:

| Part | Of |
|---|---|
| `condition` | `if`, `guard`, `when`, `switch`, a `while` loop, a Swift `for … where` or `catch` |
| `branch` | `if`, `when`, `switch`. The last one can be `else`. A `guard` only has an `else` |
| `subject` | what a `when` or `switch` looks at, or what a `for` loop goes through |
| `body` | a loop, a Kotlin `try`, a Swift `do` or `defer`, a [function](#bodies-of-functions) or an [accessor](#accessors) |
| `catch`, `finally` | a Kotlin `try`. A Swift `do` has `catch` |
| `value` | `return`, `throw` and `assignment` |
| `target` | what an `assignment` changes. `a++` and `a += 1` are assignments too |

An `else if` isn't an `if` of its own. It adds a condition and a branch to the first one, so
`at-least 4 Branch { Choice has branch Branch }` finds long chains. A loop is named after its keyword, as in
`Loop named "for"`.

In Swift, `try` and `await` are the words in front of code. `try!` is `forced` and `try?` is `optional`.

What `if let user = load()`, `guard let` and `while let` declare is a `local` `property` in the `condition`:

```
Check has condition Bind
Bind has property User
User typed "User"
```

`if let user` declares one too, and what it evaluates to is the outer `user`. The names in patterns, such as `user` in
`case .loaded(let user)`, aren't properties.

An assignment is named after what it changes: `Change named "text"` finds `view.text = "a"`.

These words help with statements:

- `empty`: there's no code in it.
- `leaving`: a branch or body that ends with `return`, `throw`, `break` or `continue`.
- `alone`: the only statement in its block, such as a call or an `if`.
- `unused`: a call or `if` whose result nothing uses. In Swift this is only known in functions that return
  nothing, including `init` and `didSet`, because a result builder like SwiftUI's uses results that look unused.

This finds local variables that never change, so they could be `val`:

```
Fun contains-directly property Variable
Variable is "var"
Variable has-default
not {
  Fun contains assignment Change
  Change named Variable
}
```

### Bodies of functions

A function has a `body` too, also when it's an expression: in `fun a() = b()` that's `b()`. So do `init`, `deinit` and
Kotlin's `constructor`. What's `abstract`, `expect` or `external` has none, and neither does what an interface or protocol
only asks for. This finds parameters that nothing uses, without reporting those:

```
Fun has parameter Param
Fun has body Body
not Body uses Param
```

Only `has` finds the body of a function or accessor. `Code is body` and `Code contains body Inner` are about the other
ones. An anonymous function has none.

### Accessors

What a property does when it's read or changed is an `accessor`, named after its keyword: `"get"`, `"set"`, and in Swift
also `"willSet"`, `"didSet"` or a rare one such as `"_modify"`. This finds delegates that should be `weak`, without those
that are computed:

```
Home is class
Home has property Prop
Prop named /[dD]elegate$/
not Prop is "weak"
not {
  Prop has accessor Getter
  Getter named "get"
}
```

- Swift can leave out the `get`, as in `var size: Int { width * height }`. That's a `"get"` too.
- `var size: Int { get }` in a protocol has a `"get"`, and Kotlin's `private set` is a `"set"`, but neither has a `body`.
- Modifiers belong to the accessor they're on: `Getter annotated "MainActor"`, `Setter is "private"`.
- In Kotlin, a property with a `get` can still store a value, when that uses `field`. Add `not Getter uses "field"` to
  find only those that are computed.
- `Setter uses "newValue"` misses setters that name the value themselves, as in Swift's `set(size) { }`. Rules can't see
  that name, and nothing of Swift's `subscript`.

## Order

Three verbs compare where two things are in a file:

| Condition | When it's true |
|---|---|
| `First before Second` | `First` starts earlier, and both are directly in the same declaration or call |
| `First runs-before Second` | `First` starts earlier, and no branch or early `return` keeps both from running |
| `First instead-of Second` | `First` starts earlier, but when it runs, `Second` doesn't: they're in different branches, or `First` is in one that leaves before `Second` |

This finds code that saves before it checks:

```
Fun is function
Fun contains call Save
Save calls "save"
Fun contains call Check
Check calls "validate"
Save runs-before Check
```

- Say that one function contains both, as here. `runs-before` is also true for code in two different functions.
- For code, `runs-before` is usually the right one. `before` suits things side by side, such as parameters. It misses
  `val user = load()` followed by `save(user)`, because `load()` is in the variable and not directly in the function.
- All three go by where something starts in the text. In `log(load())`, `log` comes first, and in `user = await load()`
  the assignment does.
- `runs-before` doesn't promise that either one runs. It says nothing about when a lambda runs, doesn't know that the
  end of a loop comes before its next round, and counts a `try` and its `catch` as code that can both run.

## Lines

These verbs compare a number:

```
Block lines 1
Fun lines at-least 60
Block line-length at-least 90
```

- `lines` counts empty ones and comments too. A declaration or call starts at its name, so annotations above a function
  don't count.
- `line-length` is how many characters are on the line where something starts, without the spaces in front.
- `at-least` and `at-most` include the number itself. Without either, it has to be exactly that many.

Each call in a chain starts at its own name too, and ends where its own arguments do:

```swift
Text("Hi")         // 1 line
    .padding()     // 1 line
    .onAppear {    // 3 lines
        load()
    }
```

To ask about the whole chain, ask about what it's given to, such as the `value` of a `return` or the `default` of a
property. Those are all 5 lines.

## Operators

Everything with an operator is an `operation`, named after it: `"=="`, `"&&"`, `"?:"`, `"!"`, `"!!"`, `"as?"`, `"is"`, or an
infix function such as `"until"`. What it works on are its operands, which can be `left` or `right`:

```
Check is operation
Check named "=="
Check has operand Size
Size written /\.size$/
Check has operand Zero
Zero written "0"
```

That finds both `a.size == 0` and `0 == a.size`. Add `Size is left` when the side matters. To compare the two sides, write
`First written Second`.

- `evaluates-to` says that all of an operand, condition, argument or value is one call or operation. In
  `if (a.find { b } != null)`, `Side evaluates-to Call` finds `find`, and in `!(a == b)` it finds the `==`.
- `is` and `as` have one operand and a `type`: `Cast has type Target`.
- `forced` is what can crash: `a!!`, and Swift's `a!`, `as!` and `try!`. `as?` and `try?` are `optional`.
- `a && b && c` is `(a && b) && c`, as in the languages themselves. `-1` is a number, not an operation.
- Changing something is an `assignment`, also with `+=` or `++`.
- Swift's `a ? b : c` is a `ternary`, with a `condition` and two branches.

## Names

A name that's used without calling it is a `reference`, together with the names before it. In
`if (Build.VERSION.SDK_INT > 30)` that's one reference: it's `named "SDK_INT"`, and `written "Build.VERSION.SDK_INT"`.
In `a.b.c()`, the call is `c` and `a.b` is a reference.

What comes after a call, `?.`, `!!` or `[ ]` starts a new one. Its `receiver` says what it's used on, so this finds
`list.filter { it.isNew }.size`:

```
Count is reference
Count named "size"
Count has receiver List
List evaluates-to Filter
Filter named "filter"
```

### Receivers and defaults

**`contains` and `uses` find nothing in a `receiver` or a `default`**, and nothing says so. Go to the code itself
instead:

| To look into | Write |
|---|---|
| the receiver of a call or reference | `Save has receiver On`, `On evaluates-to Make`, and then `Make contains call Inner` |
| a property's value | `Prop evaluates-to Make` for all of it, or `Prop contains call Inner` and `Prop uses Other` for something in it |
| a parameter's default | `Param contains call Inner` or `Param uses Other`. `evaluates-to` doesn't work for parameters |

A call also doesn't contain what it's chained onto: in `make { load() }.save()`, `save` doesn't contain `load`, but
`make` does. The function around them contains all three.

### What uses a name

`uses` asks whether some code uses a parameter, variable or property, in any way. This finds parameters that nothing uses:

```
Fun has parameter Param
not Fun uses Param
```

- In `Text(title = "a")`, `title` is a label, so it doesn't use a parameter called `title`.
- **It compares names, not what they stand for.** It knows when a local variable or a Kotlin lambda's parameter hides a
  property, but for a property called `zone` it also finds `order.zone`, a function's own parameter `zone`, and a `zone`
  in another class of the file. So `uses` can be true too often, and `not … uses` can miss something.
- `file uses State` asks about the whole file, which is where something private can be used.
- `uses` also takes a name: `Content uses /^(maxWidth|maxHeight)$/`.
- `Value uses Prop` is also true for `zone.size`. `Value written Prop` is only true when the value is exactly `zone`.
- Types aren't references. For those there are `typed`, `extends` and similar words.
- Kotlin's `::save` is a reference that is `callable`.

When it has to be the class's own property, say where the code is and how the name is written, and leave out functions
with a parameter of that name:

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

This can still be wrong when a loop's variable has the same name.

## Modifiers

Keywords before a declaration are in quotes, as they're written in the code:

```
Fun is "suspend"
not Property is "private"
Property is "private(set)"
```

- They're only what the code says. A Kotlin function without a modifier is public, but it isn't `"public"`.
- `val`, `var` and `let` are included. For Kotlin's `private set`, use `State is "private set"`.
- In Swift that also goes for `"async"` and `"throws"`, and for a parameter's `"inout"` or `"..."`.
- Words without quotes are mop's own, such as `Property is local` or `Type is nullable`.
- `mop verbs` lists the modifiers mop knows, but others work too.

## Types

A `type` is `named` without its type arguments, and `written` as it is in the code. `Param typed "List"` finds
both `List<String>` and `List<Int>?`. Annotations and attributes have neither those nor arguments in their name:
`State annotated "FocusState"` also finds `@FocusState<Field?>`. This finds a list of things that can be null:

```
Param has type Type
Type named "List"
Type has type-argument Item
Item is nullable
```

- `(Int) -> Unit` has no name. It's a `function-type`, with an `input` for each parameter, a `result`, and in Kotlin maybe
  a `receiver`, as in `RowScope.() -> Unit`. Swift's `(Int, Int)` is a `tuple`, with a `type-argument` for each value.
  Both words go without quotes: `Type is function-type`, `Param typed function-type`, `Fun returns tuple`. So does
  `nullable`: `Param typed nullable`.
- Swift's `[Int]` is named `"Array"`, `[String: Int]` is `"Dictionary"` and `()` is `"Void"`. To find only one way of
  writing it, use `written`: `Type written /^Array</`.
- `some View` and `any View` are both named `"View"`, and are `"some"` and `"any"`. Swift's `View!` is `forced`.
- A function that doesn't say what it returns still has a `result` named `"Unit"` or `"Void"`, but that isn't
  `written` as anything.
- The names that `mop` makes up for `[Int]`, `[String: Int]`, `()` and an unwritten result aren't looked up, so a
  `typealias Array<T> = Box<T>` or `typealias Unit = String` doesn't change what those are. Where the code says `Array<Int>`
  or `Unit`, the alias counts.
- In Swift, `protocol A: B, C`, `protocol A: B & C` and `protocol A where Self: B & C` mean the same, so each has the
  supertypes `B` and `C`. An extension's `where Self: B` is only a condition, which rules can't see yet.
- A `type-parameter` has a `type` for each thing it has to be: `T` in `<T : Shape>` has the type `Shape`, and in Swift's
  `<T: Shape & Sendable>` it has two.

Many types aren't written down. `typed` and `returns` also find types that `mop` can infer:

```
val state = MutableStateFlow(0)     // typed "MutableStateFlow"
val names = load()                  // typed "List", because of the next line
fun load() = listOf("a", "b")       // returns "List"
```

- `mop` understands a constructor, a text, number or `true`, a cast, a comparison, a function or property from the
  same file, and Kotlin's own functions such as `listOf`. A call that starts with a capital letter counts as a
  constructor.
- `load` above can be in another project file. When [the call is unambiguous](#from-a-call-to-its-function),
  `typed` and `returns` use the declared result type (including aliases) or infer it from a simple Kotlin
  expression body. They follow only short chains of calls and don't substitute argument types for type parameters.
  When it isn't clear, the type is only known if the file has a function for it and no other file has one that could fit.
- For functions of other libraries, [declare what they return](libraries.md).
- Anything that isn't clear has no type, such as an `if` or a chain of calls.
- That's why `not Property typed "Foo"` is also true when the type isn't known. To report something because of the type
  it has, say which types are wrong instead of which are right.
- `has type` and `has result` don't find types that were worked out. To find only those, add `not`:

  ```
  Property is property
  Property typed "List"
  not Property has type Type
  ```

  For a function:

  ```
  Fun is function
  Fun returns "List"
  not Fun has result Result
  ```

  Keep `Fun is function`: a parameter with a function type can satisfy the other two lines too. Kotlin block bodies
  and Swift functions have a `result` even for an unwritten `"Unit"` or `"Void"`. The second example finds Kotlin
  expression bodies such as `fun load() = listOf("a")`.
- `mop facts FILE` shows only types inferred within that file or from a library, as in `inferred=Foo`, or
  `inferred=kotlin.collections.List` for what `listOf` returns.

### Type aliases

A `typealias` gives a type another name. Rules can check the type where the alias is used.

`is`, `has` and `named` are about the code as it's written. `typed`, `returns` and `resolves-to` are about
what the type means, so they follow aliases, including those in other project files and those
[declared for a library](libraries.md):

| About the code | About the type |
|---|---|
| `Type named "Username"` | `Type resolves-to "String"` |
| `Property is nullable`, `Type is nullable`: there's a `?` right there | `Property typed nullable`, `Fun returns nullable`, `Type resolves-to nullable` |
| `Type is function-type`, `Type is tuple` | `Property typed function-type`, `Fun returns tuple`, `Type resolves-to function-type` |

`written`, `extends` and `returns-value` don't follow aliases either. With `typealias Done = Unit`, `fun save(): Done` still
counts as returning a value.

For example:

```kotlin
typealias Saved = String?
typealias Username = Saved
val name: Username = null
val copy = name
```

Both properties are `typed "Username"`, `typed "Saved"`, `typed "String"` and `typed nullable`. Neither `is nullable`,
because there's no `?` on them. Only `name` has a written type, so `not Property has type Type` leaves just `copy`. To check
the spelling, use `Property has type Type` and `Type named "Username"` or `Type written "Username"`. There's just one
such `type`, on `name`.

The result of `as?` can be null even when its target type has no `?`. In `val label = value as? String`,
both `label` and `val copy = label` match `typed nullable`. The written `String` doesn't match
`Type is nullable`. Swift's `if let`, `guard let` and `while let` take one null away: with
`if let label = value as? String`, `label` isn't `typed nullable`.

With `typealias Callback<T> = (T) -> Unit` and `typealias OnClick = Callback<Int>`, a parameter of type `OnClick`
is `typed function-type` and `returns "Unit"`. The parameter's written type `OnClick` has no `input` or `result`.
The same applies to Swift aliases for function types and tuples.

For example, `kotlin.no-swallowed-cancellation` checks for a broad `catch` in a coroutine. With
`typealias Failure = Exception` in another file, `catch (e: Failure)` still matches `Catch typed "Exception"`.

Lookup uses the scope and imports where each name appears. It stops at a cycle, after 128 expansions or when there's
no clear declaration. Swift files are treated as one module. Rules can't see Swift's `associatedtype`. A conformance or
generic extension split across files can hide a name that mop still takes for an alias.

- **Qualified names.** Mop looks up `Box.Value` as a whole. With `typealias Alias = Box`, it won't expand the
  `Alias` part of `Alias.Value`. A rule can miss that `Alias.Value` stands for `String` even when it knows
  `Box.Value` does.
- **Inherited Swift types.** A type or alias in a superclass hides an alias with the same name outside of the class.
  Mop knows that when both classes are in the same file, but doesn't look up what the inherited name stands for. When
  the superclass is in another file, it can still take the name for the outer alias.
- **Nested Swift optionals.** Mop tracks whether a type can be null, without counting every `?`. After unwrapping
  `String??` once, `typed nullable` can miss that the value is still optional.
- **Overloads.** When two functions in the same scope both return `Label`, mop can follow `Label` through a call
  to either one. If the annotations differ, for example `Box<Int>` and `Box<String>`, it can keep the name
  `Box` without knowing which argument was used.

#### Comparing a type yourself

`typed` starts from a declaration. For a type inside another one, or a supertype, there's `resolves-to`. It's true of the
name that's written and of everything that's an alias for:

```
Property has type Type
Type has type-argument Item
Item resolves-to "String"
```

That finds `List<Username>` as well as `List<String>`. `Class has supertype Parent` with `Parent resolves-to "Base"` is
`extends` that follows aliases. `resolves-to` needs a type that's written down.

#### What calling something gives

`returns` works for a function, for a function type, and for everything that has one, such as a parameter or property. With
`typealias Load = () -> Username`, `val load: Load` and its written type both `returns "String"`, and so does
`val copy = load`.

For a function, it's about the function's own result. With `fun make(): Load`, `make` `returns function-type` and not
`returns "String"`. Its `result` does: `Make has result Result`, `Result returns "String"`.

`nullable` is about the same type. With `val find: () -> User?`, `find` `returns nullable`, but isn't `typed nullable`. With
`val find: (() -> User)?` it's the other way around.

#### Coming from mop 0.2.3

Rules you already have can report more or less than before:

- **`typed` and `returns` follow aliases.** With `not`, they find less.
- **`returns` knows inferred function types, also without aliases.** With `val load: () -> String`, `val copy = load` also
  `returns "String"`.
- **`typed` and `returns` are verbs.** Replace `returns(Fun, "String")` with `Fun returns "String"`, and the same for
  `typed`. See `mop verbs` for their arguments.
- **`inferred` is gone.** Specify the kind as in the [examples above](#types). For a property, use `Property typed "String"`
  and `not Property has type Type`. For a function, use `Fun returns "String"` and `not Fun has result Result`.
  To negate the check, keep the kind outside `not { }` and put both other conditions inside.

`is nullable` still means a `?` in the code. Use `typed nullable` or `returns nullable` to also find aliases and inferred
types.

Run `mop check` after updating. Entries in `.mop/ignore` that no longer match anything are pointed out.

## Comments

A `comment` can be anywhere in code. What kind it is goes in quotes, and `written` is what it says, without the
`//` or `*`:

```
Note is comment
Note is "//"
Note written /^TODO\b/
```

- Lines of `//` right below each other, with the same indentation, are one comment.
- A block with only a comment is still `empty`. `not Body contains comment Note` finds those without one.

Documentation isn't a `comment` but a `doc`, which is part of what it documents. Entries such as `@param size` or
`- Parameter size:` are its `tag`s, and a tag's `subject` is the name it's about. This finds documentation for parameters
that are gone:

```
Fun has doc Doc
Doc has tag Tag
Tag named "param"
Tag has subject Name
not {
  Fun has parameter Param
  Param named Name
}
```

- In Swift, tags are named `"Parameter"`, `"Returns"` and `"Throws"`. Items below `- Parameters:` count as `"Parameter"`.
- A tag is `empty` when it says nothing after the name.
- A `/** */` or `///` that documents nothing is a `comment`. That includes Kotlin's when it comes after an
  annotation.

## Conditions

- `mop verbs` lists the verbs, the words they know, and which of those are only for Kotlin or Swift.
- `any { }` needs one of the conditions in it, and `all { }` needs all of them. Before blocks go three deep, move the
  inner part into a matcher with a name that says what it means. It can be [private](#private-matchers).
- `named` is a thing's own name: `named "launch"` finds `scope.launch { }` too. `written` compares how it's
  written: `Wait written "it.await"`. Without quotes, `named` compares two names: `Type named Fun`, or
  `file named Type`.
- For types, annotations and `calls`, a regex can start at any part of a name with dots, but has to reach the last one.
  `State annotated /^FocusState/` finds `@FocusState` and `@SwiftUI.FocusState`, but not `@FocusState.Binding`.
  `/^FocusState(\.Binding)?$/` finds all three. Leave out a `.*` at the end: `calls /^hide.*/` also finds
  `hideButton.tap()`. A regex sees the name as it's written, without looking at imports.
- An argument or default can be `null` (also `nil`), `string`, `number` or `boolean`, when that's all it is:
  `x ?: null` isn't `null`. For anything else, use `written`, as in `Color written /^0x/`. A lambda or function is
  `empty` when it has no code in it. Comments don't count.
- Swift macros are `macro`, named without the `#`: `Code is macro` and `Code named "Preview"` find `#Preview { }`.
- Names with dots are looked up through the file's imports, so `typed "androidx.compose.ui.Modifier"` doesn't find another
  library's `Modifier`.
- What Kotlin imports by itself counts too: `calls "java.lang.Thread.sleep"` finds `Thread.sleep(1)`, unless `Thread` is
  a parameter or property there. An import such as `import x.Thread` goes first. `mop` 0.2.3 and older miss it, so write
  `calls /^(java\.lang\.)?Thread\.sleep$/` for those.
- The `subject` of a documentation tag is compared as it's written. `IOException` and `java.io.IOException` aren't the
  same there, so a rule that compares it with a type's name can miss some.
- A rule that takes too long in a file is left out there, and `mop check` lists the file as "not fully checked". That
  happens when conditions that aren't about each other multiply, or with a slow regex.

## One file or the whole project

Most conditions only know the file that something is in. These look at the whole project, which is everything below the
folder with `.mop` or `.git`:

| Condition | What it asks | What it goes by |
|---|---|---|
| `Call calls Helper` | Which function is this call to? | types, arguments, visibility and imports |
| `typed` and `returns` for [call results](#types) | What does the function return? | the same lookup as `Call calls Helper` |
| `Call calls team.blocking` | Is it to something that the matcher `team.blocking` finds? | name, package and imports |
| `Fun used-in team.screen` | Does something that `team.screen` finds use this Kotlin function or Swift type? | name |
| `Fun used-outside team.screen` | Does something else use it? | name |
| `State is passed` | Does a call give this Swift property a value by name, as in `Row(isOpen: true)`? | names of the type and property |
| `Param typed "String"`, and others that [follow type aliases](#type-aliases) | Is the type an alias for this? | name, scope and imports |

These conditions can make `mop` read the whole project even when you check one file or folder.
Findings are only reported in what you check.

### From a call to its function

`Call calls Helper` goes to the function, in whichever file that is, and `Helper` can then have conditions of its own.
This finds suspend functions that call one with `runBlocking` in it:

```
Fun is "suspend"
Fun contains call Call
Call calls Helper
Helper contains call Blocking
Blocking calls "runBlocking"
```

From there, `Blocking calls Other` would go on to the next function. `warning at Helper` reports it in its own file, once,
however many calls there are.

`mop` looks for the function that the compiler would pick. **When it isn't clear which one that is, `Call calls Helper`
isn't true for any function**, and nothing says so. That happens when:

- two functions fit, such as overloads that only differ in types like `Stop` and `Route`, a protocol's function and its
  default in an extension, or `expect` and `actual`. Of the types of arguments, only texts, numbers and truth values count.
  They don't when they come from a call, as in `show(load())` or `val a = load()` and then `show(a)`, or when the project has
  its own type with that name, such as a class `Int`
- it's unclear in this way whether the closest function fits, and the call could also be to one further out
- the type of what it's called on isn't [clear from the file](#types), as in `repository.stops().show()`, or is written
  with a `typealias`, or several types have its name
- it's in a Kotlin lambda that may have another `this`, as in `with(model) { edit() }`. `mop` knows the lambdas of the
  project's own functions, of common ones such as `forEach`, `launch` and `Column`, and those for `onClick` and the like
- Kotlin code before the call checks the type of what it's called on, as in `if (a is Row) a.edit()`
- it's in an anonymous object or a Kotlin extension property and another type has a function with that name, it's
  `super.edit()`, or the parser lost track in the file

So `not` is also true for calls that aren't clear. To report what a function *doesn't* do, name it outside of the `not`:

```
Call calls Helper
not Helper contains call Log
```

`mop` can pick the wrong function when a library has one with the same name, because it only reads the project's own code.
It doesn't when [the library's function is declared](libraries.md): if both fit and no import decides, neither is picked.
It also doesn't know which files belong to one module or target. And for arguments of other types, or ones that are more than a
name, literal or call, such as `show(user.name)`, `mop` only counts them. So it picks the closest function that takes as many, even if
the types don't fit and the compiler goes on to an extension or a function further out.

- Creating something, as in `Editor()`, isn't a call to a function, and neither is `::edit`.
- For `val shape: Shape`, `shape.draw()` is to the function in `Shape`, not to one that overrides it.
- What's found through `Helper` is in the file of `Helper`, and everything else in the file that's being checked. So
  `Helper is function` and `not { Call calls Helper }` doesn't find unused functions: calls from other files don't count.
- Between things in two files, only `calls`, `uses`, `named` and `written` can be true.
- It's faster when a rule also says something about the call or the function's name, such as `Helper named "edit"`.

### Other ways to use `calls`

- **With a name:** `Blocking calls "runBlocking"`. One with its package, as in
  `Waiting calls "kotlin.coroutines.suspendCoroutine"`, only matches that one, through the file's imports.
- **With a parameter or property:** `First calls Slot` finds calls such as `content()` in the same file.
- **With a matcher:** `Inner calls compose.drawing` is true when `Inner` calls something that `compose.drawing` finds.
  For `value.edit()`, any member or extension called `edit` that isn't private counts. To ask exactly, write
  `Inner calls Helper` and `compose.drawing(Helper)`.

A matcher can use itself after `calls`, to follow calls however many functions down:

```
matcher team.saves(Fun) {
  reason "Saves, itself or through other functions."

  when kotlin {
    Fun is function
    Fun contains call Call
    any {
      Call calls "save"
      Call calls team.saves
    }
  }
}
```

That goes by name. `Call calls Helper` with `team.saves(Helper)` is refused in there, because a matcher can't use itself
directly. A rule can still be exact about the first step, with `Call calls Helper` and `team.saves(Helper)`.

`Call named Helper` is something else. It only compares two names, so `model.edit()` fits every `edit()` in the
file. Use it when the name is what matters, as when looking for overloads.

### What uses it

`Fun used-in compose.composable` is true when a composable calls `Fun` or refers to it as `::Fun`. For a Swift type every
mention counts, such as `Card()`, `Card.self` or `Host<Card>`, and code in an extension belongs to the type it extends.
Functions or types that share a name share their uses.

## What isn't there

`not` means that nothing fits. Conditions that belong together go in one block:

```
# A test without any assert
not {
  Test contains call Assert
  Assert calls /^assert/
}
```

On separate lines they'd mean something else: `Test contains call Any` and then `not Any calls /^assert/` finds
tests with *some* call that isn't an assert, which is nearly all of them. A name that's first used inside `not` can't
be used outside it.

### Names in `any`

What `any` finds can be used after it, in conditions and in matchers. Two things are easy to get wrong:

- **Each alternative has to find it.** Here `Exit` has no value when the first alternative is true, so the last line
  looks for any `return` in the file, also in other functions:

  ```
  # Wrong
  any {
    Fun named "close"
    Fun contains return Exit
  }
  Exit is return
  ```

- **A message needs more.** `warning at Exit` is refused when only `any` names `Exit`. A later condition or matcher
  about it is enough.

When each alternative finds it, put the `any` in a matcher, with a name that says what they have in common:

```
private matcher exit(Fun, Exit) {
  reason "Where a function stops early."

  when kotlin {
    any {
      Fun contains return Exit
      Fun contains throw Exit
    }
  }
}
```

After `exit(Fun, Exit)`, a rule can report `Exit`.

### Counting

`at-least` counts, and what it counts can't be used outside it either:

```
at-least 7 Param {
  Fun has parameter Param
  not Param has-default
}
```

## Your own words

A matcher can take texts, regexes and kinds as well as code. Those parameters start with a small letter:

```
matcher team.launches-in(Call, name) {
  reason "The lambda given as this argument starts a coroutine."

  when kotlin {
    Call has argument Argument
    Argument named name
    Argument has lambda Block
    Block contains call Launch
    Launch calls "launch"
  }
}
```

Any matcher whose first parameter is code can be used like a verb: `Button team.launches-in "onClick"` is the same as
`team.launches-in(Button, "onClick")`. Some of mop's own words are made this way, such as `annotated` and
`extends`, and `mop show extends` prints how. Names without a dot belong to mop, so that new words never clash with yours.

Names from the code go in quotes there too. Without quotes, a matcher only takes mop's own words: a kind, as in
`Call takes call Work`, or `function-type`, `tuple` and `nullable`.

### Private matchers

A long condition is easier to read when its parts have names. When only one file needs such a part, make it private.
Its name then has no dot, and nothing outside the file can use it:

```
private matcher callback(Callback) {
  reason "Something whose code runs later, on its own."

  when kotlin {
    any {
      Callback is object
      Callback calls /(Listener|Callback)$/
    }
  }
}

matcher team.outside-callbacks(Outer, Call) {
  reason "A call that isn't in a callback."

  when kotlin {
    Outer contains call Call
    not {
      Outer contains call Callback
      callback(Callback)
      Callback contains call Call
    }
  }
}
```

- Two files can use the same private name for different things.
- `mop list` leaves them out, and `mop show` prints them below what uses them.
- `mop test` notes when three files write the same one, or when a shared matcher already says the same. To share one,
  remove `private` and give it a name with a dot.

## Files and names

- A repository shares only what's in its top-level `mop-rules` folder, and the folders in that.
- There are no imports. Every file can use every matcher by its name, unless it's private, and names have to be unique. A
  project's rules can use the shared matchers too.
- A matcher can have one `when` block per language. `ui.element` in `mop-rules/matchers/ui.mop` is a composable in Kotlin
  and a `View` struct in Swift, and rules that use it cover both.

## Messages

A name in braces shows the name of what was found, and with `written` its code:

```
Call calls "delay"
Call has argument Time
warning at Time "`{Call}({Time written})` doesn't say which unit it is"
```

| `Found` is | `{Found}` | `{Found written}` |
|---|---|---|
| the argument in `delay(5000)` | `5000` | `5000` |
| the argument in `delay(timeMillis = 5000)` | `timeMillis` | `5000` |
| the type in `names: List<String>?` | `List` | `List<String>?` |
| the operation `names == null` | `==` | `names == null` |

- What has no name, such as a comment, a condition or an argument without a label, always shows its code.
- `written` is the same as in conditions. For a call or declaration that's only its name: `scope.launch` for
  `scope.launch { }`.
- Code is put on one line, and cut after 60 characters.
- Messages can end up in CI logs and in front of coding agents. A rule about passwords or keys in code shouldn't show
  them: leave out `{Value written}`, and `{Value}` when it can be something without a name.
- Other braces stay as they are, as in `= remember { ... }`. So does a name that the rule doesn't always find.

## What a rule needs

- Every rule needs at least one `bad` example, and can have `good` ones after those, in a `kotlin { }` or `swift { }`
  block. `mop test` runs the rule on each: it has to report every bad one and none of the good ones. For rules that look
  at `file path`, put a path before the code: `bad "items/domain/Item.kt" """`.
- Agents copy examples. Keep each one to the point, and leave out special cases. When the code doesn't show why it's good,
  say so in a comment in it. `mop test` notes when another rule reports a good example.
- `mop test` also refuses conditions that can never be true, such as a function that has an `argument`, and says why.
- A rule's `filed` is when it was added, and `source` can link to where it comes from. `author` can name the
  person to ask when it doesn't make sense, which helps in a team.
- Matchers only need a `reason`, saying what they find.
- `optional` keeps a rule off until a project turns it on with `use`. A shared rule should be on only when it needs
  nothing but the language and its UI toolkit, and either prevents a real problem or follows advice most people accept.
  Start the name of an optional one with its [group](projects.md#choosing-rules), so that projects can turn on all of it:
  `kotlin.style.…` when the code does the same either way, `kotlin.strict.…` when it can cause problems but is sometimes
  fine, and `kotlin.readable.…` when it's hard to follow in a review.
- `needs app` keeps a rule out of projects whose config says `library`.
- `needs kotlin "2.4"` keeps a rule out of projects that use an older version. It knows `kotlin`, `swift`
  and `ios`, which is the oldest iOS the app supports.

## What rules can't see

A rule that runs into one of these finds too little or too much, and nothing says so:

- **Names that aren't declared like a variable**: those of a `for` loop, a lambda's parameters, Kotlin's
  `val (a, b) = pair` and Swift's `case .loaded(let user)`. Code that uses them has a `reference`, but there's no
  `property` or `parameter` to go with it.
- **When code runs.** A lambda may run now, later, often or never, and [`runs-before`](#order) doesn't know about rounds
  of a loop.
- **Most types**, unless they're [clear from the project](#types). Of a library's type aliases, only the name is known,
  unless they're [declared](libraries.md).
- **Declarations in other files.** `Param has type Type` and `Type named Model` find a class only in the same file. Just
  the conditions [about the whole project](#one-file-or-the-whole-project) go further, such as `typed` for
  [type aliases](#type-aliases), and of those only
  `Call calls Helper` gives a name to what's there.
- **Calls that [aren't clear](#from-a-call-to-its-function)**, and the code of libraries.

Say so when a rule covers only a part of its guideline, in its pull request and in a comment (`#`) above the rule.
Otherwise people trust it with the rest.

## Keeping rules readable

Someone has to approve a rule, and change it later. There's no limit on its length, but each line should say something
about the guideline:

- **Describe the idea, not each way to write it.** A rule with a copy of the same conditions for each depth of nesting,
  each number of arguments or each letter of the alphabet is hard to check, and still misses the next case.
- **Use what's there first:** `contains` for any depth, `at-least` for a number, a matcher that
  [uses itself](#other-ways-to-use-calls) for a chain of calls, `named` without quotes to compare names, and `(?i)` at
  the start of a regex to ignore case.
- **Give parts a name** with a [matcher](#your-own-words) when the same conditions come twice, or blocks go three deep.
- **Split a rule** when its parts need different messages or reasons.
- **Leave out the rare case** when it takes a trick. A short rule that misses something, and says so, is better than a
  long one that nobody can check.

## Trying a change

[`mop find`](finding.md) shows what some conditions find in a project, before there's a rule.

Examples only prove that a rule finds what its author thought of. Before sharing it, try it on two more things:

- **Real code**, with `mop check`. Read what it finds, and look for code that it should have found with a wider
  `mop find`.
- **A scratch project** outside the real one, with code that breaks the guideline in other ways, and code that looks
  similar but is fine. Spread it over several files when the rule follows calls. Its `.mop/config` can name the folder
  with the rules by its full path. Put the lines for shared rules above that, as in the project's own config.

In a new project, `mop` 0.2.3 stops with "there are no .mop files" until the folder from `.mop/config` has one. `mop find`
works without the project's matchers. `0 definitions work` means that the files are there, but have no rule or matcher
yet.

To try shared rules before merging them, use `mop check PATH --rules FOLDER`. While changing rules,
`mop compare main PATH` shows what that adds and removes in a project, compared with `main`.
In a project, `mop compare main .` does the same for its own rules.

## Requiring an author

A team that wants a name on each of its rules adds `require author` to the `.mop/config` of the repository they
are in. `mop test` then fails for a rule that has none. Projects that use the rules aren't affected:

```
rules mop-rules
require author
```
