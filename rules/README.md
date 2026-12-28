# General rules

Rules for any Kotlin, Compose, Swift or SwiftUI project. Merging a change here publishes it: every project
that uses these rules picks it up within an hour. What only one team or project does belongs in its own rules.

Each folder is a subject, and each file in it a topic: `compose/naming.mop`, for example. A rule's name
says which folder it's in.

`matchers/` holds what rules are made of: descriptions of code, such as `compose.composable`, that report
nothing themselves. There are no imports. Every file can use every matcher by its name, whatever folder
it's in, and so can a team's or a project's own rules. Look there before describing the same thing again, and
move a condition there once a second rule needs it.

## Add or change a rule

1. Edit a `.mop` file. [Writing rules](../docs/rules.md) explains how.
2. Give each rule a `bad` example with the mistake that prompted it, and a `good` one that shows what to write
   instead. Special cases go into `engine/rules_tests.blood`. Nothing here should need knowledge of one library.
   Make up the code and its names: these files are public, and the project it came from may not be.
3. Run `mop test rules`, and `mop check PATH_TO_A_PROJECT --rules rules` to see what it finds in real code.
4. Open a pull request. The examples are the quickest way to review one.
