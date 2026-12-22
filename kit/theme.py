"""The house theme: `_brand.yml` at the repo root, or the file an app names (kit.page(brand_file=...), which then governs everything kit draws)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml
from shiny import ui

HOUSE = Path(__file__).resolve().parent.parent / "_brand.yml"
_current = HOUSE    # the brand file of this process's app (one app per process): kit.page sets it, look and charts read it


def use(path: str | None) -> None:
    """Make `path` (None: the house file) the brand of everything kit draws: theme, CSS variables, charts."""
    global _current
    _current = Path(path or HOUSE).resolve()


def brand(path: str | None = None) -> dict:
    """The brand file as a dict (colors, fonts): the house one, or the file at `path`."""
    return _brand(str(Path(path).resolve() if path else _current))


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
    return _theme(str(Path(path).resolve() if path else _current))


@lru_cache(maxsize=8)
def _theme(path: str) -> ui.Theme:
    return ui.Theme.from_brand(path)


def palette() -> dict[str, str]:
    """The palette of the app's brand file (the house one unless kit.page named another): name to colour."""
    return dict((brand().get("color") or {}).get("palette") or {})
