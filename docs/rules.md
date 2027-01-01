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

## One file or the whole project

**Names such as `Fun` and `Call` stand for code in one source file.** A rule can't take `Call` from one file and `Fun`
from another, and then compare them. Only these conditions look at the rest of the project:

| Condition | What it asks about other files |
|---|---|
| `Call calls team.blocking` | Does `Call` call something that the matcher `team.blocking` finds? |
| `Fun used-in team.screen` | Does something that `team.screen` finds use `Fun`? |
| `Fun used-outside team.screen` | Does something that it doesn't find use `Fun`? |
| `State is passed` | Does a call give this Swift property a value by name, as in `Row(isOpen: true)`? |

Each is only true or false. It doesn't give the rule a name for the code in the other file, so whatever has to be true
there goes into the matcher.

Say these are two files in the same package:

```kotlin
// Load.kt
fun load() {
    refresh()
}

// Refresh.kt
fun refresh() = runBlocking { api.reload() }
```

To find the call in `load`, this doesn't work:

```
Helper is function
Helper contains call Blocking
Blocking calls "runBlocking"
Call is call
Call named Helper
```

`Call named Helper` only compares the names of two things in the same file. It doesn't go looking for the declaration
of what `Call` calls, so `Helper` can't be `refresh` in `Refresh.kt`. Put what's true of `Helper` into a matcher instead:

```
matcher team.blocking(Fun) {
  reason "It holds the thread until it is done."

  when kotlin {
    Fun is function
    Fun contains call Blocking
    Blocking calls "runBlocking"
  }
}
```

Then `Call calls team.blocking` finds `refresh()`. Writing `calls` with something else doesn't reach into other files:

- `Call calls "refresh"` compares the name in the call. With a package, as in
  `Blocking calls "kotlinx.coroutines.runBlocking"`, it also reads the imports and package of the file with the call.
- `First calls Slot` finds a call of a parameter or property in the same file.

What's followed into other files is matched by names, not the way a compiler would:

- `calls` with a matcher goes by the name, package and imports. For a call on a value, such as `store.refresh()`, the
  value's type isn't known, so any member or extension with that name that isn't private counts.
- `used-in` and `used-outside` only compare names, and `is passed` only the names of the type and the property.

The project is everything below the folder with `.mop` or `.git`. It's read for these conditions also when you check
only one file or folder, though findings are only reported there. [Conditions](#conditions) has more about each.

## What code is made of

`mop facts FILE` lists everything rules can see in a file. There are two kinds of things:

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

This finds loops that only do something under a condition, which could be a `where` instead:

```
Loop named "for"
Loop has body Body
Body contains-directly if Inner
Inner is alone
```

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

Statements don't change what the code in them belongs to: in `Button(onClick = { if (ok) save() })`,
`Button encloses call Save` is still true.

### Bodies of functions

A function has a `body` too, also when it's an expression: in `fun a() = b()` that's `b()`. So do `init`, `deinit` and
Kotlin's `constructor`. What's `abstract`, `expect` or `external` has none, and neither does what an interface or protocol only asks for. This
finds parameters that nothing uses, without reporting those:

```
Fun has parameter Param
Fun has body Body
not Body uses Param
```

- Only `has` finds the body of a function. `Code is body` and `Code contains body Inner` are about the other ones.
- It isn't a block of its own: what `Fun contains-directly`, `Body` does too.
- The code of a `get`, `set` or `didSet` is the `body` of that [`accessor`](#accessors), and works the same way. That of an
  anonymous function isn't a `body`. A lambda is a `lambda`.

### Accessors

What a property does when it's read or changed is an `accessor`, named after its keyword: `"get"`, `"set"`, and in Swift
also `"willSet"`, `"didSet"` or a rare one such as `"_read"`, `"_modify"` or `"init"`. This finds delegates that should be `weak`, without those that are computed:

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
- They're what the code says. `var size: Int { get }` in a protocol has a `"get"`, and Kotlin's `private set` is a `"set"`.
- Only one with code has a `body`, so `Getter has body Body` leaves those two out. `Setter is empty` finds `set { }`.
- What's in front of one, or Swift's `async` and `throws` after it, is about that one: `Getter annotated "MainActor"`,
  `Setter is "private"`.
- In Kotlin, a property with a `get` can still store a value, when that uses `field`. Add `not Getter uses "field"` to find
  only those that are computed.
- `Setter contains call Save` asks about the code in one, and `Setter before Getter` about their order.
- `Setter uses "newValue"` only finds setters that don't name the value themselves, as in Swift's `set(size) { }`. Rules
  can't see that name.
- An accessor isn't a block of its own: what it contains, `Prop contains-directly` too.
- Swift's `subscript` isn't something rules can see, so neither are its accessors.

## Lines

These verbs compare a number:

```
Block lines 1
Fun lines at-least 60
Block line-length at-least 90
```

- `lines` is how many lines something is on, with empty ones and comments in it. A declaration or call starts at its
  name, so annotations above a function don't count.
- `line-length` is how many characters are on the line where something starts. It doesn't count the spaces in front, so
  the same code is as long in an `if` as outside of it. That's why it's less than what an editor or formatter shows.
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

This finds a lambda inside another one, all on one line:

```
Outer is lambda
Outer lines 1
Outer contains lambda Inner
```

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

`uses` asks whether some code uses a parameter, variable or property, in any way. This finds parameters that nothing uses:

```
Fun has parameter Param
not Fun uses Param
```

- In `Text(title = "a")`, `title` is a label, so it doesn't use a parameter called `title`.
- Something private can be used anywhere in its file, also in an extension of its type: `not file uses State`.
- `uses` also takes a name: `Content uses /^(maxWidth|maxHeight)$/`.
- Types aren't references. For those there are `typed`, `extends` and similar words.
- Kotlin's `::save` is a reference that is `callable`.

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

- `(Int) -> Unit` has no name, but it's a `function-type`. It has an `input` for each parameter, a `result`, and in Kotlin
  maybe a `receiver`, as in `RowScope.() -> Unit`.
- Swift's `(Int, Int)` has no name either. It's a `tuple`, with a `type-argument` for each value.
- These two words go without quotes, because they aren't names from the code: `Type is function-type`,
  `Param typed function-type`, `Fun returns tuple`. `Param typed "function"` is refused. For a type that's really called
  that, use `/^function$/`.
- Swift's `[Int]` is named `"Array"`, `[String: Int]` is `"Dictionary"` and `()` is `"Void"`. To find only one way of writing
  it, use `written`: `Type written /^Array</`.
- `some View` and `any View` are both named `"View"`, and are `"some"` and `"any"`. Swift's `View!` is `forced`.
- A function that doesn't say what it returns still has a `result` named `"Unit"` or `"Void"`, but that isn't
  `written` as anything.
- In Swift, `protocol A: B, C`, `protocol A: B & C` and `protocol A where Self: B & C` mean the same, so each has the
  supertypes `B` and `C`. An extension's `where Self: B` is only a condition, which rules can't see yet.
- A `type-parameter` has a `type` for each thing it has to be: `T` in `<T : Shape>` has the type `Shape`, and in Swift's
  `<T: Shape & Sendable>` it has two.

Many types aren't written down. `typed` and `returns` also find those that are clear from the rest of the file:

```
val state = MutableStateFlow(0)     // typed "MutableStateFlow"
val names = load()                  // typed "List", because of the next line
fun load() = listOf("a", "b")       // returns "List"
```

- `mop` understands a constructor, a text, number or `true`, a cast, a comparison, a function or property from the
  same file, and Kotlin's own functions such as `listOf`. A call that starts with a capital letter counts as a
  constructor.
- It doesn't look into other files or libraries, so `val stops = repository.stops()` has no type. Neither does anything
  that isn't clear, such as an `if` or a chain of calls.
- That's why `not Property typed "Foo"` is also true when the type isn't known. To report something because of the type
  it has, say which types are wrong instead of which are right.
- `has type` and `has result` only find types that are written down, and `inferred` only the others.
- `mop facts FILE` shows the types it worked out, as in `inferred=List`, or `inferred=<function-type>` for one without a
  name.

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

- `mop verbs` lists the verbs and the words they know. `any { }` and `all { }` combine conditions.
- Blocks inside of blocks are hard to read. Before one goes three deep, move the inner part into a matcher with a name
  that says what it means. It can be [private](#private-matchers).
- `when swift { }` and `when kotlin { }` refuse words the language doesn't have, such as `when` in Swift. `mop verbs`
  shows which those are.
- `named` is a thing's own name: `named "launch"` finds `scope.launch { }` too. `written` compares how it's
  written: `Wait written "it.await"`. Without quotes, `named` compares two names: `Type named Fun`, or
  `file named Type`.
- For types, annotations and `calls`, what a regex matches can start at any part of a name with dots, but has to reach
  the last one. So `State annotated /^FocusState/` finds `@FocusState` and `@SwiftUI.FocusState`, but not
  `@FocusState.Binding`. `/^FocusState(\.Binding)?$/` finds all three, and `calls /^Log\.[de]$/` finds `Log.d()`.
  Leave out a `.*` at the end: `calls /^hide.*/` also finds `hideButton.tap()`, and `/^hide/` doesn't. A regex sees the
  name as it's written, without looking at imports.
- An argument or default can be `null` (also `nil`), `string`, `number` or `boolean`, when that's all it is:
  `x ?: null` isn't `null`. For anything else, use `written`, as in `Color written /^0x/`. A lambda or function is
  `empty` when it has no code in it. Comments don't count.
- `calls` is for calls: `Blocking calls "runBlocking"`. A name with its package, such as
  `Waiting calls "kotlin.coroutines.suspendCoroutine"`, only matches that one.
- `First calls Slot` finds calls of a parameter or property, such as `content()`. When `Slot` is a function,
  [there's more to it](#from-a-call-to-its-function).
- `calls` also takes a matcher: `Inner calls compose.drawing` is true when `Inner` calls something in
  the project that `compose.drawing` finds, in any file. A matcher can use itself this way, which is how
  `compose.drawing` finds composables that put something on screen, however many calls down.
- `used-in` and `used-outside` look the other way, from a Kotlin function or Swift type to what uses it.
  `Fun used-in compose.composable` is true when a composable anywhere in the project calls `Fun` or refers to
  it as `::Fun`, and `used-outside` when something else does. For a Swift type every mention counts, such as
  `Card()`, `Card.self` or `Host<Card>`, and code in an extension belongs to the type it extends. They only
  compare names, so functions or types that share one share their uses. With `--changed`, rules that ask this
  also report code that didn't change itself, when the change removed a use.
- `State is passed` is true when a call anywhere in the project gives a Swift type's property its value by name, as in
  `Row(isOpen: true)` or `let row: Row = .init(isOpen: true)`. It's for finding properties that could be private.
- Swift macros are `macro`, named without the `#`: `Code is macro` and `Code named "Preview"` find `#Preview { }`.
- Names with dots are resolved through the file's imports, so androidx's `Modifier` and another
  library's are different.

## From a call to its function

`Call calls Helper` goes from a call to the function that it's to, in whichever file that is. Everything else can then be
asked about `Helper`. This finds taps that move the focus, also when a function does it:

```
Tap named "onTapGesture"
Tap contains call Call
Call calls Step
Focus is property
Focus annotated "FocusState"
Step uses Focus
```

`Call named Step` would be about something else: whether they have the same name. In a view with its own `edit()`, it's
also true for `model.edit()` and for the `edit()` of another view in the file. Use it when the name is what matters, as
when looking for overloads.

**When `mop` says which function a call is to, it should be the one that the compiler picks.** When it can't be sure, it says
nothing. A wrong answer is a bug, and a missing one usually isn't. It goes by:

- **Whose it is:** `edit()` and `self.edit()` are looked for in the type around them, its extensions and what it extends, and
  `edit()` then outside of it. For `model.edit()`, the type of `model` has to be [clear from the file](#types).
  `Editor.edit()` is a `static` function, or one in an `object` or companion.
- **What it takes:** the number of arguments, their labels, defaults, `vararg` or `...`, and lambdas at the end. Between
  texts, numbers and truth values, types count too, so `show("a")` isn't a call to `show(count: Int)`.
- **What can be seen:** `private`, and in Kotlin packages and imports, also with `as`. Members go before what's
  imported. A variable, parameter or local function that's closer goes first. A Kotlin local function counts from where it's
  declared, and a Swift one in all of its block. What's in a
  `private extension` is private too.

**When it isn't clear, `Call calls Helper` isn't true for any function.** `mop` doesn't pick the most likely one. That happens when:

- two functions fit, such as overloads that only differ in types like `Stop` and `Route`, also when one of them is inherited, a
  protocol's function and its default in an extension, `expect` and `actual`, or the same function in two targets
- the type of what it's called on isn't known, as in `repository.stops().show()`, or several types have its name
- it's in a Kotlin lambda that may have another `this`, as in `with(model) { edit() }` or `val block: Editor.() -> Unit = { edit() }`.
  `mop` knows the lambdas of the project's own functions, of common library functions such as `forEach`, `launch` and `Column`, and
  those for `onClick` and other parameters that start with `on`. In any other, only local functions are clear
- Kotlin code before it checks the type of what it's called on, as in `if (a is Row) a.edit()`
- it's in an anonymous object, and something else in the project has a function with that name
- the type is written with a `typealias`, or both the type and its optional have the function, as with `fun Row?.edit()`
- it's `super.edit()`, or the parser lost track in the file

So `not` is also true for calls that aren't clear. When a rule reports something because a function *doesn't* do something, name
the function outside of the `not`. This leaves out calls that aren't clear:

```
Call calls Helper
not Helper contains call Log
```

And this doesn't:

```
not {
  Call calls Helper
  Helper contains call Log
}
```

These are the places where `mop` can still differ from the compiler, because it only knows the project's own code:

- When a type extends one from a library, that can have a function with the same name. `mop` doesn't see it, and may go on
  to one further out.
- When only one function in the project has the name, a library's overload for other types, such as an extension, isn't
  considered. Types only count between texts, numbers and truth values.
- `mop` trusts names of library functions. A function called `forEach` or a parameter called `onClick` whose lambda does have
  another `this` is taken for the usual one.
- It's not known which files belong to one module or target, or whether something is `internal`.

Good to know:

- It's the function that's declared, not one that overrides it: for `val shape: Shape`, `shape.draw()` is to the one in `Shape`.
- `Call calls Helper` is only about functions, parameters and properties. Creating something, as in `Editor()`, isn't a call to one,
  and neither is `::edit`.
- What's found through `Helper` is in the file of `Helper`: `Helper contains call Inner`, and then
  `Inner calls Other` goes on from there. Something that's named on its own, like `Focus` above, is in the file that's being checked.
- The order of lines doesn't matter, but in `not { Call calls Helper }`, a `Helper` that's only named outside of the `not` is
  one in the file that's being checked.
- Between two files, only `calls`, `uses`, `named` and `written` can be true. `Helper uses Focus` then also asks whether both
  belong to the same type.
- `warning at Helper` reports it in its own file, once, however many calls there are.

### A function or a matcher after `calls`

`Call calls Helper` and `Call calls team.matcher` look alike, but they don't work the same yet:

| | `Call calls Helper` | `Call calls team.matcher` |
|---|---|---|
| Finds the function by | what's declared: types, arguments, visibility | name, package and imports |
| `model.edit()` | is to the `edit` of the type of `model` | fits when any member or extension called `edit` fits the matcher |
| When it isn't clear | isn't true | can still be true |
| Gives you | the function, for more conditions | only whether it fits |
| Can follow itself | no, each step is written out | yes, a matcher can name itself after `calls`, however deep that goes |

So this can find fewer calls than `Call calls team.matcher`, and is the exact way to ask it:

```
Call calls Helper
team.matcher(Helper)
```

### One file or the whole project

| Condition | What it knows |
|---|---|
| `Call calls Helper` | the whole project, by what's declared. Nothing when it isn't clear |
| `Call calls Slot`, for a parameter or property | the file |
| `Call calls "launch"` | the name, through the file's imports |
| `Call calls team.matcher` | the whole project, by name, package and import. For `value.edit()` it's true when any member or extension called `edit` fits the matcher |
| `Fun used-in team.matcher`, `used-outside` | the whole project, only by name |
| `State is passed` | the whole project, by the names of the type and the property |
| `Fun uses Param`, `file uses Param` | the file, by name, and what hides that name. Between two files, also the type |
| `First named Second`, `written` | only the text |
| `typed`, `returns`, `inferred` | the file |
| `has`, `contains`, `encloses` and all others | the file that the thing is in |

Conditions that know the whole project read all of it, even when you check one folder. For calls to functions, that only
happens when a rule that's turned on asks. It's faster and takes less memory when a rule also says something about the call or the
name of the function, such as `Helper named "edit"`.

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
`team.launches-in(Button, "onClick")`. Many of mop's own words are made this way, such as `typed`, `annotated` and
`returns`, and `mop show typed` prints how. Names without a dot belong to mop, so that new words never clash with yours.

Names from the code go in quotes there too. Without quotes, a matcher only takes mop's own words: a kind, as in
`Call takes call Work`, or `function-type` and `tuple` when it passes them on to `typed`, `returns`, `inferred` or `named`.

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

- Two files can use the same private name for different things. In its own file it wins over a word from mop with
  that name, so a newer mop can't change what it means.
- `mop list` leaves them out, and `mop show` prints them below what uses them.
- When three files write the same private matcher, `mop test` suggests sharing one of them. It also says when a
  shared matcher already says the same. Those are only notes. They ignore the names of variables and the order of
  conditions, but not other differences, such as another regex for the same names.
- To share one, remove `private` and give it a name with a dot.

## Files and names

- A repository shares only what's in its top-level `mop-rules` folder, and any folders in that.
- There are no imports. Every `.mop` file under a rules folder is read together, so any of them can use
  any matcher by its name, unless it's private, and names have to be unique. A project's rules can use the shared matchers too.
- A matcher can have one `when` block per language, like expect/actual. `ui.element` in
  `mop-rules/matchers/ui.mop` is a composable in Kotlin and a `View` struct in Swift, and rules that use it
  cover both.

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
- Code is put on one line, and cut after 60 characters. Any space or line break in it becomes a single space, also inside
  quotes: `"a   b"` is shown as `"a b"`.
- Messages can end up in CI logs and in front of coding agents. A rule about passwords or keys in code shouldn't show
  them: leave out `{Value written}`, and `{Value}` when it can be something without a name.
- Other braces stay as they are, as in `= remember { ... }`. So does a name that the rule doesn't have, or one that
  isn't always found.

## What a rule needs

- Every rule needs at least one `bad` example, and can have `good` ones, grouped in a `kotlin { }` or
  `swift { }` block. `mop test` runs the rule on each: it has to report every bad one and none of the
  good ones. For rules that look at `file path`, put a path before the code:
  `bad "items/domain/Item.kt" """`.
- Examples are there to teach the idea, and agents copy them. Keep each one to the point, and leave out special cases.
  When the code doesn't show why it's good, say so in a comment in it. `mop test` mentions good examples that another
  rule reports. That's only a note, because an example isn't a whole file.
- `mop test` also refuses conditions that can never be true, such as a function that has an `argument`, and says why.
- In each block, all `bad` examples come first, then the `good` ones. `mop test` checks that too.
- A rule's `filed` is when it was added, and `source` can link to where it comes from. `author` can name the
  person to ask when it doesn't make sense, which helps in a team.
- Matchers only need a `reason`, saying what they find.
- `optional` keeps a rule off until a project turns it on with `use`. A shared rule should be on only when it needs
  nothing but the language and its UI toolkit, and either prevents a real problem or follows advice most people accept.
  Put the group into the name of an optional one, so that projects can turn on all of it: `kotlin.style.…` when the code
  does the same either way, `kotlin.strict.…` when it can cause problems but is sometimes fine, and
  `kotlin.readable.…` when it works but is hard to follow in a review.
- `needs app` keeps a rule out of projects whose config says `library`.
- `needs kotlin "2.4"` keeps a rule out of projects that use an older version. It knows `kotlin`, `swift`
  and `ios`, which is the oldest iOS the app supports.

## Trying a change

[`mop find`](finding.md) shows what some conditions find in a project, before there's a rule.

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
