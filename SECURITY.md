# Security

Please report security problems through **Security > Report a vulnerability** on GitHub, not in a public issue.
Only the latest release gets fixes.

## What rules can do

Rules come from the repositories and files in a project's `.mop/config`, and `mop` looks for new ones once a day,
or as often as that file says. They only describe code. A rule can't run a program, write a file or use the network,
and `mop` never runs anything from the repository it's in. Rules that nest too deeply or multiply too much are refused,
or left out for a file when they'd take too long. The same goes for code that nests too deeply and for files over 50 MB.

Two things are left for you to decide:

- **People and agents read what rules say.** A rule's message, reason and examples end up in front of a coding agent,
  which may do what they say. A bad rule could tell it to weaken some code or to run a command. Only use rules from
  repositories where you trust everyone who can merge, and protect their main branch. For a file on a server, trust
  everyone who can change it. A project can also [pin a repository to a commit](docs/projects.md#choosing-rules), so
  that new rules only arrive through a review. Files can't be pinned.
- **`mop` fetches the addresses in `.mop/config`** with your own Git access, or with `curl` for files. In a project
  you don't trust, look at that file before running `mop` there, or before letting an agent do it.
- **`--changed`, `--since` and the hook use Git in the project.** That's fine in anything you cloned. A project you
  unpacked from an archive can come with its own `.git/config`, and Git runs programs that are set there as filters.

Anything that gets around this is a security problem, so please report it.
