# Setting up mop, for agents

These are instructions for a coding agent. A person pastes this, from the root of their project:

```
Set up mop in this project. Read this page and follow it:
https://raw.githubusercontent.com/filwiesner/mop/main/docs/install.md
```

You are that agent. `mop` checks Kotlin and Swift code against written guidelines. Go through the steps in order.
Leave the project's code alone, don't commit, and don't use `sudo`. When a step fails, say what happened instead of
working around it.

## 1. Look around

Change nothing yet.

- Find the root of the Git repository. Stop if there's no Kotlin or Swift code in it.
- Check that there's a build for this computer:

  | System | File |
  |---|---|
  | macOS 15 or newer, Apple silicon | `mop-macos-arm64.tar.gz` |
  | Linux, x86-64 with AVX2 | `mop-linux-x86_64.tar.gz` |
  | Windows, x86-64 with AVX2 | `mop-windows-x86_64.zip` |

- Find out what the project uses, from its build files. Leave out what you can't find.
  - Kotlin's version: often in `gradle/libs.versions.toml` or a `build.gradle.kts`
  - Swift's language version and the oldest iOS it supports: in the Xcode project or `Package.swift`
  - whether it's published for other projects to use. Modules inside an app don't count.

## 2. Ask

**If `.mop/config` exists**, the project is already set up and only this computer isn't. Ask whether you may install what
step 3 describes, and whether they want the Git hook. Then do steps 3 and 6, run `mop check .`, and finish.

Otherwise ask all of this in one message, with what you'd suggest, and wait for the answers:

1. **Is it fine to install these?** The program goes to `~/.local/bin`, or comes from Homebrew if they
   have it, and a skill for agents to `~/.agents/skills`,
   with a link in `~/.claude/skills` if they use Claude Code. In the project, you'll add `.mop/config` and a few lines
   to `AGENTS.md`, which everyone's agents will read.
2. **Does the team have a repository with its own rules?** If so, you need its Git address.
3. **Should new rules arrive on their own?** By default, a project uses new rules within a day after they're
   published. A line such as `update-hours 6` in the config changes that. With `update-hours 0`, this project only looks
   with `mop update`, but still uses what another project on the computer got. Pinned to a commit, they only change when
   someone changes the config.
   Suggest pinning the general rules, and any other repository that the team doesn't control.
4. **Which optional rules do they want?** Leave out the ones that don't fit the project.
   - `compose.collect-with-lifecycle`: `collectAsStateWithLifecycle` instead of `collectAsState`, so that collecting
     stops in the background. It's for Android apps with the `lifecycle-runtime-compose` library.
   - `compose.style`, a matter of taste: composables that only run an effect are called `…Effect`.
   - `kotlin.style`, a matter of taste: `a to b` instead of `Pair(a, b)`, sealed interfaces instead of sealed classes
     without state, and explicit backing fields from Kotlin 2.4 on.
   - `kotlin.readable`, for code that's hard to follow in a review: lambdas inside each other on one line, long
     conditions with both `&&` and `||`, and small private functions that are only used once. Useful when agents write
     much of the code.
   - `swift.style`, a matter of taste: `if let user` instead of `if let user = user`.
   - `swiftui.style`, a matter of taste: `foregroundStyle` instead of the deprecated `foregroundColor`. Older projects
     can have hundreds of those.
   - `kotlin.strict` and `swift.strict`: a `catch` has to do something with the error, or say in a comment why not.
   - `swiftui.strict`, for real problems that a project may have accepted: lists use the ids of their items instead of
     their positions, `.task` instead of a `Task` in `onAppear`, `@Observable` instead of `ObservableObject` from iOS 17
     on, and no error for a task that SwiftUI cancelled.
5. **Should `mop` stop commits** that add errors or warnings? It's a Git hook that only looks at changed code.

## 3. Install the program and the skill

Skip the program if `mop version` prints 0.2.2 or newer. If `mop` is installed but older, update it the way it
was installed, so that there aren't two. Otherwise, if there's Homebrew on macOS or Linux:

```sh
brew install filwiesner/tap/mop
```

Without Homebrew, with the right file name in the first line:

```sh
file=mop-macos-arm64.tar.gz
dir=$(mktemp -d) && cd "$dir"
curl -fsSLO "https://github.com/filwiesner/mop/releases/latest/download/$file"
curl -fsSLO https://github.com/filwiesner/mop/releases/latest/download/SHA256SUMS.txt
grep " $file\$" SHA256SUMS.txt | shasum -a 256 -c - && mkdir -p ~/.local/bin && tar xzf "$file" -C ~/.local/bin mop
cd - && rm -r "$dir"
```

- Without `shasum`, use `sha256sum -c -`.
- On Windows, download the same two files, compare the checksum, and put `mop.exe` in a folder on the `PATH`. If it
  doesn't start, it may need Microsoft's Visual C++ Redistributable. Ask before you install that.
- If `mop version` isn't found now, `~/.local/bin` isn't on the `PATH`. Show the person the line to add to their
  shell's settings, and use the full path until then.

The skill explains findings and how to write rules. This also updates an older copy:

```sh
skill=~/.agents/skills/mop
mkdir -p "$skill/references" "$skill/examples"
for file in SKILL.md references/writing-rules.md references/troubleshooting.md \
            examples/missing-check.mop examples/early-exit.mop; do
  curl -fsSL "https://raw.githubusercontent.com/filwiesner/mop/main/skills/mop/$file" -o "$skill/$file"
done
link=~/.claude/skills/mop
if [ -d ~/.claude ] && [ ! -e "$link" ]; then mkdir -p ~/.claude/skills && ln -s "$skill" "$link"; fi
```

Codex, OpenCode and many others look in `~/.agents/skills`, and Claude Code in `~/.claude/skills`. On Windows, copy the
folder instead of linking it. If the old `mop-code-guidelines` skill is still installed, ask before removing it.
Update references to it in the project's agent instructions to use `mop`.

## 4. Write `.mop/config`

Only include lines that apply. This is one with everything:

```
rules https://github.com/filwiesner/mop.git at COMMIT
rules git@github.com:team/rules.git
kotlin 2.3
swift 6.2
ios 17
library
use compose.collect-with-lifecycle
use kotlin.style
```

- `COMMIT` is a whole one. This prints the newest: `git ls-remote https://github.com/filwiesner/mop.git HEAD`.
  Leave out `at COMMIT` for rules that should arrive on their own.
- `library` is for code that's published for other projects. It turns off rules about code that nothing uses.
- Don't add a folder for the project's own rules yet. It can't be empty.

Then run `mop check .`, and this to count the findings of each rule. Don't fix or ignore any of them now.

```sh
mop check . | grep -oE '\[[a-z.-]+\]$' | sort | uniq -c | sort -rn
```

## 5. Tell agents about it

Add this to the project's `AGENTS.md`, as a section of its own. Create the file if there's neither that nor a
`CLAUDE.md`:

```
## Code guidelines

Before you finish, run `mop check . --changed` and fix what it reports. If a finding is wrong for this
code, don't work around it: add it with `mop ignore`, with the reason, and mention it in your summary.
Don't skip the pre-commit hook unless a person agrees. If `mop` isn't installed, skip the check and say
so in your summary. To add or change one of our code guidelines, use the `mop` skill if you have it.
```

Claude Code only reads `AGENTS.md` when there's no `CLAUDE.md`. If the project has a `CLAUDE.md` that doesn't contain
`@AGENTS.md`, put the lines there too.

## 6. Add the Git hook

If they want it, run `mop install-hook`. If there's already a hook, `mop` leaves it alone and prints lines to add to it.
Ask before you change that hook.

## 7. Finish

Tell the person, briefly:

- which files in the project you added or changed. They should look at them and commit them.
- what's only on their computer: the program, the skill and the hook. Everyone else on the team needs those too, and can
  paste the same lines from the top of this page to their agent.
- that the hook lets everything through when it can't find `mop`. Git apps and IDEs may have another `PATH` than the
  terminal.
- how many findings each rule has, with an example of the most common ones. They can:
  - **Leave them.** The hook and agents only report changed code. This is a good start for most projects.
  - **Turn a rule off** that doesn't suit the project: `mop ignore RULE --project --by WHO --reason WHY`
  - **Accept all that's there now** and keep the list empty from here on: `mop baseline . --by WHO`
- that a change can make code elsewhere break a rule, which the hook doesn't report. `mop check .` in CI does.
- how to try it: "Write a rule for this", next to some code they don't like.
