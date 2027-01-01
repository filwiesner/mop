# mop

<p><picture>
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="docs/images/header-dark.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/header-dark.gif">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/header.svg">
  <img alt="mop: Checks what coding agents write against your rules." src="docs/images/header.gif">
</picture></p>

`mop` checks Kotlin and Swift code against your team's guidelines, mostly so that coding agents follow them.
When someone finds code they don't like in a review, an agent turns it into a rule and a person approves it.
From then on, every project is checked for it.

```
$ mop check .
app/Stops.kt:13:5: warning: `refresh` is a suspend function, so it doesn't need
`runBlocking` [kotlin.no-run-blocking-in-suspend]
    why: `runBlocking` holds the thread until it is done, which other coroutines may be
    waiting for. A suspend function can call the code directly.
```

It comes with [general rules](mop-rules) for Kotlin, Compose, Swift and SwiftUI. Teams and projects can add their own.

> [!WARNING]
> `mop` is experimental. Everything about the syntax of `.mop` files can still change, and a new version may not
> understand rules that worked before.

## Install

Paste this to your coding agent, in the root of your project:

```
Set up mop in this project. Read this page and follow it:
https://raw.githubusercontent.com/filwiesner/mop/main/docs/install.md
```

It asks what you want first. Then it installs `mop` and a [skill](skills/mop-code-guidelines/SKILL.md) for writing rules,
and sets up `AGENTS.md` and a Git hook. It doesn't touch your code.

You can [read what it's told](docs/install.md) first, or [install it by hand](docs/install-by-hand.md).

`mop` is written in [Blood](https://github.com/anomalyco/blood).

## How it works

<p><picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="docs/images/how-it-works-phone-dark.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/how-it-works-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/images/how-it-works-phone.svg">
  <img alt="How mop works: someone finds a mistake in review. An agent writes a rule, and a person approves it. mop checks every project and says why. The agent fixes it." src="docs/images/how-it-works.svg">
</picture></p>

A rule describes code in small conditions, and says what to do about it. Its examples are its tests:

```
rule kotlin.no-run-blocking-in-suspend {
  filed 2026-12-24
  reason "`runBlocking` holds the thread until it is done, which other coroutines may be waiting for."

  when kotlin {
    Fun is function
    Fun is "suspend"
    Fun contains call Blocking
    Blocking calls "runBlocking"
  }
  warning at Blocking "`{Fun}` is a suspend function, so it doesn't need `runBlocking`"

  kotlin {
    bad """
      suspend fun load() {
          runBlocking { api.stops() }
      }
    """
  }
}
```

You don't have to write these yourself: show your agent some code you don't like, and say "write a rule for this".
[Writing rules](docs/rules.md) explains the language.

## Speed

`mop` is fast enough to run on every commit. This is a full check with mop 0.2.3 on an Apple M5 Pro:

| Project | Language | Lines | Time | Memory |
|---|---|---|---|---|
| [Now in Android](https://github.com/android/nowinandroid) | Kotlin | 31,000 | 0.03 s | 21 MB |
| [Ice Cubes](https://github.com/Dimillian/IceCubesApp) | Swift | 45,000 | 0.03 s | 33 MB |
| [Wikipedia for iOS](https://github.com/wikimedia/wikipedia-ios) | Swift | 283,000 | 0.08 s | 73 MB |
| [DuckDuckGo for Android](https://github.com/duckduckgo/Android) | Kotlin | 1,112,000 | 0.28 s | 195 MB |
| [DuckDuckGo for macOS](https://github.com/duckduckgo/apple-browsers) | Swift | 1,176,000 | 0.22 s | 143 MB |

And this is how long linters take for the same work: over a million lines, with the same rules and the same findings.

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/speed-dark.svg">
  <img alt="How long a check of over a million lines takes when all linters have the same rules. Kotlin with 14 rules: mop 0.19 seconds, detekt 1.5 (2.1 without a startup cache), ktlint 1.8 (2.5 without a startup cache). Swift with 13 rules: mop 0.16 seconds, SwiftLint 0.43, swift-format 2.0. Measured with mop 0.2.3, detekt 1.23.8, ktlint 2.0.0, SwiftLint 0.65.1 and swift-format 604.0.0." src="docs/images/speed.svg">
</picture></p>

[How this was measured, and how much memory they need](docs/speed.md#next-to-other-linters)

## Documentation

- [Installing by hand](docs/install-by-hand.md): commands for macOS, Linux and Windows
- [Using mop in a project](docs/projects.md): choosing rules, checking only new code, ignoring findings, and what
  `mop` can't see
- [Setting up agents](docs/agents.md): `AGENTS.md` and the Git hook
- [Writing rules](docs/rules.md): the language, examples and trying a change
- [Describing libraries](docs/libraries.md): telling `mop` what the functions of a library return
- [Finding code](docs/finding.md): trying conditions on real code, without writing a rule
- [Working on mop](docs/development.md): layout, building and releasing

## License

mop is [MIT licensed](LICENSE). [THIRD-PARTY.txt](THIRD-PARTY.txt) has the licences of the code it's built with.
Some examples in the rules follow ones from Slack's
[compose-lints](https://github.com/slackhq/compose-lints), Google's Compose guidelines and IntelliJ's inspections, which
are licensed under Apache 2.0. Those rules link to them.
