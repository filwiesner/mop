# Installing by hand

An agent can do all of this for you: paste [these lines](install.md) to it.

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

[Using mop in a project](projects.md) explains the config. To have agents check their own work,
[add a few lines to `AGENTS.md` and a Git hook](agents.md).
