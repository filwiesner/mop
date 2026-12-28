# mop

<p><picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/images/header.svg">
  <img alt="mop: Checks what coding agents write against your rules." src="docs/images/header.gif">
</picture></p>

`mop` checks Kotlin and Swift code against your team's guidelines, mostly so that coding agents follow them.
When someone finds code they don't like in a review, an agent turns it into a rule and a person approves it.
From then on, every project is checked for it.

<p><picture>
  <source media="(max-width: 600px)" srcset="docs/images/how-it-works-phone.svg">
  <img alt="How mop works: someone finds a mistake in review. An agent writes a rule, and a person approves it. mop checks every project and says why. The agent fixes it." src="docs/images/how-it-works.svg">
</picture></p>

```
$ mop check .
app/Stops.kt:8:5: warning: `StopName` emits UI but has no `modifier: Modifier = Modifier` parameter [compose.element-takes-modifier]
    why: Without a modifier parameter, callers have to wrap the element in another layout to position or style it.
app/Stops.kt:13:5: warning: `refresh` is a suspend function, so it doesn't need `runBlocking` [kotlin.no-run-blocking-in-suspend]
    why: `runBlocking` holds the thread until it is done, which other coroutines may be waiting for. A suspend function can call the code directly.
```

It comes with [general rules](rules) for Kotlin, Compose, Swift and SwiftUI. Teams and projects can add their own.

This is a prototype, written in [Blood](https://github.com/anomalyco/blood).

## Install

Paste this to your coding agent, in the root of your project:

```
Set up mop in this project. Read https://raw.githubusercontent.com/filwiesner/mop/main/docs/install.md
and follow it.
```

It asks what you want first. Then it installs `mop` and a [skill](skills/mop-code-guidelines/SKILL.md) for writing rules,
and sets up `AGENTS.md` and a Git hook. It doesn't touch your code. You can [read what it's told](docs/install.md) first.

### By hand

On a Mac with Apple silicon and macOS 15 or newer:

```sh
mkdir -p ~/.local/bin
curl -fsSL https://github.com/filwiesner/mop/releases/latest/download/mop-macos-arm64.tar.gz | tar xz -C ~/.local/bin mop
```

`~/.local/bin` has to be on your `PATH`; any other folder that is works too. For Linux and Windows, get
`mop-linux-x86_64.tar.gz` or `mop-windows-x86_64.zip` from the
[latest release](https://github.com/filwiesner/mop/releases/latest). Both need a processor with AVX2.

Then choose rules for your project, and check it:

```sh
mkdir -p .mop && echo 'rules https://github.com/filwiesner/mop.git' > .mop/config
mop check .
```

To have agents check their own work, [add a few lines to `AGENTS.md` and a Git hook](docs/agents.md).

## Rules and matchers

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

Conditions that several rules need go into a matcher, such as `compose.composable`.
[Writing rules](docs/rules.md) explains both.

## Speed

A full check with mop 0.1.4 and the general rules, on an Apple M5 Pro:

| Project | Language | Lines | Time | Memory |
|---|---|---|---|---|
| [Now in Android](https://github.com/android/nowinandroid) | Kotlin | 31,000 | 0.04 s | 19 MB |
| [Ice Cubes](https://github.com/Dimillian/IceCubesApp) | Swift | 45,000 | 0.09 s | 31 MB |
| [Wikipedia for iOS](https://github.com/wikimedia/wikipedia-ios) | Swift | 283,000 | 0.36 s | 74 MB |
| [DuckDuckGo for Android](https://github.com/duckduckgo/Android) | Kotlin | 1,112,000 | 0.44 s | 193 MB |

These are medians of 11 runs, without the time to fetch the rules, which happens at most once an hour. `mop` uses up to
six cores. On a small CI machine with two, the largest one takes 2.1 s.

## Documentation

- [Using mop in a project](docs/projects.md): choosing rules, checking only new code, ignoring findings, and what
  `mop` can't see
- [Setting up agents](docs/agents.md): `AGENTS.md` and the Git hook
- [Writing rules](docs/rules.md): the language, examples and trying a change
- [Finding code](docs/finding.md): trying conditions on real code, without writing a rule
- [Working on mop](docs/development.md): layout, building and releasing

## License

mop is [MIT licensed](LICENSE). [THIRD-PARTY.txt](THIRD-PARTY.txt) has the licences of the code it's built with.
Some examples in the rules follow ones from Slack's
[compose-lints](https://github.com/slackhq/compose-lints), Google's Compose guidelines and IntelliJ's inspections, which
are licensed under Apache 2.0. Those rules link to them.
