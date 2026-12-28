# Installing by hand

An agent can do all of this for you: paste [these lines](install.md) to it.

## macOS

You need a Mac with Apple silicon and macOS 15 or newer. With [Homebrew](https://brew.sh):

```sh
brew install filwiesner/tap/mop
```

`brew upgrade mop` updates it later. Without Homebrew:

```sh
mkdir -p ~/.local/bin
curl -fsSL https://github.com/filwiesner/mop/releases/latest/download/mop-macos-arm64.tar.gz | tar xz -C ~/.local/bin mop
```

`~/.local/bin` has to be on your `PATH`. Any other folder that is works too.

## Linux

You need an x86-64 processor with AVX2. The same file works on every distribution. If you use Homebrew,
`brew install filwiesner/tap/mop` works here too.

```sh
mkdir -p ~/.local/bin
curl -fsSL https://github.com/filwiesner/mop/releases/latest/download/mop-linux-x86_64.tar.gz | tar xz -C ~/.local/bin mop
```

`~/.local/bin` has to be on your `PATH`. Any other folder that is works too.

## Windows

You need an x86-64 processor with AVX2. In PowerShell:

```powershell
$dir = "$env:LOCALAPPDATA\Programs\mop"
New-Item -ItemType Directory -Force $dir
curl.exe -fsSL -o "$dir\mop.zip" https://github.com/filwiesner/mop/releases/latest/download/mop-windows-x86_64.zip
Expand-Archive -Force "$dir\mop.zip" $dir
Remove-Item "$dir\mop.zip"
```

Then add that folder to your `PATH`, and open a new terminal:

```powershell
$path = [Environment]::GetEnvironmentVariable("Path", "User")
[Environment]::SetEnvironmentVariable("Path", "$path;$env:LOCALAPPDATA\Programs\mop", "User")
```

If Windows says that `VCRUNTIME140.dll` is missing, install Microsoft's Visual C++ Redistributable:

```powershell
winget install Microsoft.VCRedist.2015+.x64
```

## Set up a project

Run `mop version` to see if it works. Then choose rules for your project, in its root. On macOS and Linux:

```sh
mkdir -p .mop && echo 'rules https://github.com/filwiesner/mop.git' > .mop/config
```

In PowerShell:

```powershell
New-Item -ItemType Directory -Force .mop
Set-Content -Encoding ascii .mop\config 'rules https://github.com/filwiesner/mop.git'
```

And check it:

```sh
mop check .
```

[Using mop in a project](projects.md) explains the config. To have agents check their own work,
[add a few lines to `AGENTS.md` and a Git hook](agents.md).
