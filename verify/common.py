"""What the other files here share."""

import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
MOP = ROOT / "mop"
# Details of the last run, such as the timings.
OUT = ROOT / ".verify"
# Downloads and builds of other commits, which all worktrees share.
CACHE = Path(os.environ.get("MOP_VERIFY_CACHE") or Path.home() / ".cache/mop-verify")


class Failed(Exception):
    """A check that found a problem, with what to show about it."""


class Skipped(Exception):
    """A check that can't run here, and why."""


def run(*command, cwd=ROOT):
    """What a command prints. Fails with everything it said when it does."""
    done = subprocess.run([str(c) for c in command], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace")
    if done.returncode != 0:
        raise Failed(f"`{' '.join(str(c) for c in command)}` exited with {done.returncode}\n{done.stdout}{done.stderr}".rstrip())
    return done.stdout
