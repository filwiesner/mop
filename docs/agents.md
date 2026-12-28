# Setting up agents

This works for any agent, and for people. Put this in the project's `AGENTS.md`, which Codex, OpenCode
and most others read:

```
Before you finish, run `mop check . --changed` and fix what it reports. If a finding is wrong for this
code, don't work around it: add it with `mop ignore`, with the reason, and mention it in your summary.
Never skip the pre-commit hook. If `mop` isn't installed, skip the check and say so in your summary.
```

Agents can forget that, so add a Git hook too. Git doesn't share hooks, so everyone runs this once in their copy
of the project:

```sh
mop install-hook
```

It stops commits when `mop` finds an error or a warning in the changed code. It also stops
them when the project's own rules, or anything else in `.mop`, can't be read, because nothing is checked then. Problems
with fetching shared rules don't stop them. After updating `mop`, run `mop install-hook` again to get the newest hook.
Worktrees share the hook, and it needs nothing from the branch except `.mop/config`. If there already is a
`pre-commit` hook, it leaves that alone and prints what to add to it.

Some agents run in a sandbox where `mop` can't fetch rules or save them. It then uses the copy it already
has and says so. Run `mop update` once outside the sandbox to get one.
