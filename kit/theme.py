"""The house theme: _brand.yml at the repo root, or an app's own beside its
app.py when it has one."""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import yaml
from shiny import ui

ROOT = Path(__file__).resolve().parent.parent


def _brand_path(start: Path | None) -> Path:
    here = start or ROOT
    for d in (here, *here.parents):
        if (d / "_brand.yml").is_file():
            return d / "_brand.yml"
        if d == ROOT:
            break
    return ROOT / "_brand.yml"


def _caller_dir() -> Path | None:
    f = sys._getframe(2)
    while f is not None:
        p = Path(f.f_code.co_filename)
        if p.name == "app.py":
            return p.parent
        f = f.f_back
    return None


def brand(path: str | None = None) -> dict:
    """The brand file as a dict (colors, fonts) — for charts and custom CSS:
    the app's own `_brand.yml` when it has one, else the house one."""
    p = Path(path) if path else _brand_path(_caller_dir())
    return _brand(str(p.resolve()))


@lru_cache(maxsize=8)
def _brand(path: str) -> dict:
    with open(path) as fh:
        return yaml.safe_load(fh) or {}


def theme(path: str | None = None) -> ui.Theme:
    """The Shiny theme built from the brand file. Pass to ui.page_opts(theme=...).
    One per brand file per process: Shiny Express runs app.py again for every
    visitor, and a new Theme compiles its Sass again (0.7 to 1.2 s), on the
    one event loop that serves everyone else's clicks. Shiny keeps the
    compiled CSS on the instance, so the instance is what is kept."""
    p = Path(path) if path else _brand_path(_caller_dir())
    return _theme(str(p.resolve()))


@lru_cache(maxsize=8)
def _theme(path: str) -> ui.Theme:
    return ui.Theme.from_brand(path)


def palette() -> dict[str, str]:
    b = brand()
    return dict((b.get("color") or {}).get("palette") or {})
