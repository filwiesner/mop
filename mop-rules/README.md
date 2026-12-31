# General rules

Rules for any Kotlin, Compose, Swift or SwiftUI project. Merging a change here publishes it: every project
that uses these rules picks it up within a day, unless its config says otherwise. What only one
team or project does belongs in its own rules.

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
   Write the reason and examples yourself too. Link to guidance with `source` instead of copying from it.
3. Run `mop test mop-rules`, and `mop check PATH_TO_A_PROJECT --rules mop-rules` to see what it finds in real code.
4. Only use what the newest release of `mop` knows. Projects with an older one can't read anything newer, and keep the
   rules from before it. So a new kind of condition is released first, and rules use it after that.
5. Open a pull request. The examples are the quickest way to review one.

## Thanks

Many of these rules follow guidance that others worked out first, and link to it:

- [Android's Compose guidelines](https://android.googlesource.com/platform/frameworks/support/+/androidx-main/compose/docs/)
  and documentation
- [Slack's Compose lints](https://slackhq.github.io/compose-lints/)
- [Compose Rules](https://mrmans0n.github.io/compose-rules/)
- [JetBrains' Kotlin inspections](https://github.com/JetBrains/intellij-community)
- [detekt](https://detekt.dev) and [SwiftLint](https://realm.github.io/SwiftLint/)
- Agent skills for [SwiftUI](https://github.com/twostraws/SwiftUI-Agent-Skill) by Paul Hudson and
  [Swift concurrency](https://github.com/AvdLee/Swift-Concurrency-Agent-Skill) by Antoine van der Lee
- Apple's documentation and Swift Evolution
