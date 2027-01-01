# Setting up agents

An agent can do all of this for you: paste [these lines](install.md) to it. By hand, put this in the project's
`AGENTS.md`, which Codex, OpenCode and most others read:

```
## Code guidelines

Before you finish, run `mop check . --changed` and fix what it reports. If a finding is wrong for this
code, don't work around it: add it with `mop ignore`, with the reason, and mention it in your summary.
Don't skip the pre-commit hook unless a person agrees. If `mop` isn't installed, skip the check and say
so in your summary. To add or change one of our code guidelines, use the `mop-code-guidelines` skill, if
you have it.
```

Claude Code only reads `AGENTS.md` when there's no `CLAUDE.md`. If you have both, add a line with `@AGENTS.md` to
`CLAUDE.md`.

Agents can forget that, so add a Git hook too. Git doesn't share hooks, so everyone runs this once in their copy
of the project:

```sh
mop install-hook
```

It stops commits when `mop` finds an error or a warning in the changed code. It also stops them when the project's own
rules, or anything else in `.mop`, can't be read, because nothing is checked then. Problems with fetching shared rules
don't stop them. Worktrees share the hook. If there already is a `pre-commit` hook, it leaves that alone and prints what
to add to it. After updating `mop`, run `mop install-hook` again to get the newest hook.

Agents and the hook only see findings in changed code. A change can also make code elsewhere break a rule, so
[run a full check in CI](projects.md#checking-new-code-only).

Some agents run in a sandbox where `mop` can't fetch rules or save them. It then uses the copy it already
has and says so. Run `mop update` once outside the sandbox to get one.

## The skill

[`mop-code-guidelines`](../skills/mop-code-guidelines/SKILL.md) teaches agents to handle findings and to write rules.
With it, "write a rule for this" is enough. Copy its folder to `~/.agents/skills`, where Codex, OpenCode and many others
look, or to `~/.claude/skills` for Claude Code. If you have Node.js, this does it for the agents you choose:

```sh
npx skills add filwiesner/mop -g
```
