"""kit.keys — the apps' keys, read from the repo's `.secrets/env`.

Shiny Server starts each app with HOME, LANG and PATH only, so what the
service itself was given never reaches an app. The app reads the file
instead, as the apps user (the file is that user's alone, mode 0600): one
`KEY=value` per line, read the same way `apps-run.sh` reads it on the box.
A name the environment already holds is left as it is, so a laptop's own
variable wins. A process the app starts gets the keys with the rest of its
environment.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / ".secrets" / "env"
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def parse(text: str) -> dict[str, str]:
    """{name: value} of the KEY=value lines; comments, blanks and bare words are skipped."""
    out = {}
    for line in text.splitlines():
        line = line.rstrip("\r")
        if not line or line[0] in "#;" or "=" not in line:
            continue
        key, val = line.removeprefix("export ").split("=", 1)
        if not NAME.fullmatch(key):
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":      # one pair of surrounding quotes comes off
            val = val[1:-1]
        out[key] = val
    return out


def load(path: Path = FILE) -> list[str]:
    """Put the file's keys in this process's environment; returns the names it set (never a value).
    No file, a link in its place, or a file this user may not read: nothing is set."""
    try:
        if path.is_symlink() or not path.is_file():
            return []
        found = parse(path.read_text(encoding="utf-8"))
    except OSError:
        return []
    new = [k for k in found if k not in os.environ]
    os.environ.update({k: found[k] for k in new})
    return new
