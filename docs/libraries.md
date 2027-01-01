# Describing libraries

`mop` doesn't read the code of libraries, so it can't know what their functions return. You can tell it, with the
declarations of those functions in Kotlin or Swift:

```kotlin
// example.mop.kt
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

val user = currentUser()        // typed "User" and typed "example.User"
val member = signIn("Ada")      // typed "Member" and typed "User"
val session = Session.start()   // typed "Session"
```

`typed`, `returns` and `inferred` then know these types. Nothing is built, run or downloaded for this.

## Where they go

Put the files next to `.mop` files, in any folder that a `rules` line in `.mop/config` names, or below `mop-rules` in a
repository that shares rules. Every `.mop.kt` and `.mop.swift` file there is used, by the rules from all sources. So a
team can share what it knows of a library together with its rules, and a folder can also have only declarations.

- **Kotlin:** the name of the file is up to you, and `package` says what it's about.
- **Swift:** the file has the name of the module: `Example.mop.swift` is about what `import Example` brings in.

These files are never checked, and what's in them never counts as a use of anything, wherever they are. `mop test` says
when one can't be read. `mop facts FILE` shows the types that it worked out in your code, as in `inferred=example.User`.

## What to declare

Only what your rules need. Functions don't need a body, and `public` isn't needed either.

- Functions outside of types, and those that are called on a type itself: in a Kotlin `object` or `companion object`, or
  `static` in Swift.
- **All overloads** of a function, with their parameters and defaults. `mop` can't know that one is missing.
- The types they return. A type that no file declares is taken to be from the same package or module. For others, use
  an import with its name in Kotlin, and write `Foundation.URL` in Swift. The languages' basic types, such as `String`
  and `List`, are known.
- A `typealias` at the top of a file, which also matches what it stands for.

## When there's no type

A rule says that code is wrong because of these types, so there's none whenever there's doubt:

- The function isn't imported. In examples of rules it doesn't have to be, because those rarely show imports.
- Several overloads take what the call gives, and return different types. Only the number, names and labels of
  arguments count, not their types. Kotlin extensions are never clear, because `mop` doesn't know what they're called on.
- Two imported libraries have the function, or two files declare the same one differently.
- The project may have its own. A function, property or type with that name goes first when it's in the same package, in
  one that's imported with `*`, or anywhere in a Swift project. So does a member with that name, when the call is in a
  type that extends something, an extension or a Kotlin lambda. An import of the library's function by its name goes
  before others in the package, as in Kotlin itself.

To look for those, `mop check FILE` reads the whole project when rules that ask for types run.

## Limits

- Functions that need an object, such as `store.load()`, and properties such as `Store.shared` aren't known yet.
- Whether a function can return `null` isn't known either.
- The alias of a library only stands for its type in what a call gives, not where code writes the alias itself.
- Swift modules that come with another one, as Foundation does with UIKit, need an import of their own.
- `Call calls Helper` never leads to a declaration, because there's no code to look at.
