# Describing libraries

`mop` doesn't read the code of libraries, so it can't know what their functions return. You can tell it, with the
declarations of those functions in Kotlin or Swift:

```kotlin
// example.kotlin.mop
package example

class User
typealias Member = User

fun currentUser(): User
fun signIn(name: String): Member

object Session {
    fun start(): Session
}
```

```kotlin
import example.*

val user = currentUser()            // typed "User" and typed "example.User"
val member = signIn("Ada")          // typed "Member" and typed "User"
val other: Member = signIn("Bob")   // the same, and it has a written type
val session = Session.start()       // typed "Session"
```

`typed` and `returns` then know these types, and with `resolves-to` they know what a library's
[type aliases](rules.md#type-aliases) stand for. To find only what has no written type, add
[`not Property has type Type`](rules.md#types). Nothing is built, run or downloaded for this.

## Where they go

Put the files next to `.mop` files, in any folder that a `rules` line in `.mop/config` names, or below `mop-rules` in a
repository that shares rules. Every file there that ends in `.kotlin.mop` or `.swift.mop` is used, by the rules from all
sources. So a team can share what it knows of a library together with its rules, and a folder can also have only
declarations. They use the syntax of Kotlin and Swift declarations, where a function's body is optional. So they don't have
to compile, and they aren't in the language of rules.

- **Kotlin:** the name of the file is up to you, and `package` says what it's about.
- **Swift:** the file has the name of the module: `Example.swift.mop` is about what `import Example` brings in.

These files are never checked, and what's in them never counts as a use of anything. `mop facts FILE` shows the types that
`mop` worked out in your code, as in `inferred=example.User`. They're the same ones that a check uses.

## What to declare

Only what your rules need, and `public` can be left out. `mop` trusts these files: they have to describe the version of the
library that your project uses. It doesn't know which one that is, so update them together with the library.

- Functions outside of types, and those that are called on a type itself: in a Kotlin `object` or `companion object`, or
  `static` in Swift.
- **All overloads** of a function, with their parameters and defaults. `mop` can't know that one is missing.
- The types they return, or an import of those. The languages' basic types, such as `String` and `List`, are known.
- Every `typealias` that your code or those functions use, also in a type, as in `Session.Owner`. It matches its own name
  and everything it stands for, both in what a call gives and where code writes it.

Something `private` is only there for the file that declares it. That file's functions can return it, but your code and other
files with declarations can't mean it, even in the same package or module.

## Where a type is from

A type means what it does in the file with the declarations, whatever the code that calls the function imports. If
`getUsername()` returns Kotlin's `String`, it's `typed "String"` and `typed "kotlin.String"`, and never
`typed "custom.String"`, also in a file that imports `custom.String`.

So the file has to say where each type is from, as it would for the compiler:

```swift
// Example.swift.mop
import Foundation

struct User {}

func currentUser() -> User            // typed "User" and typed "Example.User"
func endpoint() -> Foundation.URL     // typed "URL" and typed "Foundation.URL"
func other() -> URL                   // only typed "URL"
```

- **Swift** needs `import Foundation` for `Foundation.URL`. Without it, `Foundation` could also be a type in `Example`, so
  only the short name matches: `typed "URL"`. `URL` alone could be from any import, so that's the same. To use short
  names, import the type itself: `import struct Foundation.URL`.
- **Kotlin** needs an import with the type's name, or the whole name, as in `java.util.UUID`. An import with `*` only
  counts for types that are declared in another of these files.

`mop test` lists types for which nothing says where they're from.

## Generated files

Files can also come from a tool that writes down the API of a library. They can have anything in them: `mop` skips what
it doesn't use, and reads around a declaration that it doesn't understand. Functions with the same name as one in there
have no type, because it could be another overload. When brackets don't pair up, `mop` leaves out everything that could be
inside something else. An `import` or `package` that can't be read leaves out the whole
file.

`mop test` also says when two files, for example from different repositories, declare that one function returns different
types. Calls to it have none then.

None of that makes `mop test` fail. It has one line for each reason, and `mop test --all` lists every place:

```
note: Example.swift.mop:12 and 340 more: mop doesn't use functions that are called on an object yet
```

`mop` only reads the files for the languages in your project, and only when a rule asks for types. Large files are fine:
185,000 lines of Apple's own interfaces add about 35 milliseconds and 30 MB.

## When there's no type

A rule says that code is wrong because of these types, so there's none whenever there's doubt:

- The function isn't imported. In examples of rules it doesn't have to be, because those rarely show imports.
- Several overloads take what the call gives, and return different types. Only the number, names and labels of
  arguments count, not their types. Kotlin extensions are never clear, because `mop` doesn't know what they're called on.
- Two imported libraries have the function or alias, or two files declare the same one differently. An alias still has its
  own name then.
- The project may have its own. A function, property or type with that name goes first when it's in the same package, in
  one that's imported with `*`, or anywhere in a Swift project. So does a member with that name, when the call is in a
  type that extends something, an extension or a Kotlin lambda. With `import example.currentUser as me`, that's a member
  called `me`. An import of the library's function by its name goes before others in the package, as in Kotlin itself.
  When it's clear that the call is to the project's function, it has [that one's type](rules.md#types) instead.
- The project has its own type with the name of a library's alias. Where code writes that name, it's for the type that's
  closer by, as for the [project's own aliases](rules.md#type-aliases). What a library's function returns doesn't change.

`mop check FILE` looks for those in the rest of the project too, so it finds the same in `FILE` as `mop check .` does. It only
does that when `FILE` calls such a function or writes such an alias.

## Limits

- Functions that need an object, such as `store.load()`, and properties such as `Store.shared` aren't known yet.
- Whether a function can return `null` isn't known either.
- What's between `<` and `>` in a function's result isn't kept. With `typealias Provider<T> = () -> T`, a call to
  `fun provider(): Provider<User>` is `typed "Provider"`, but not `returns "User"`. A property that says
  `: Provider<User>` is both.
- Newer Swift interfaces write `Swift::Int` for `Swift.Int`. `mop` can't read a declaration with that, and large files full of
  them take much longer. Replace `::` with `.` in those.
- Swift modules that come with another one, as Foundation does with UIKit, need an import of their own.
- `Call calls Helper` never leads to a declaration, because there's no code to look at.
