"""The page frame and the number tile — the two things every app starts
with, so they look the same everywhere.

Express shows an expression statement in app.py by handing it to the
display hook; code in this module is not transformed that way, so what it
wants on the page it hands to `sys.displayhook` itself.
"""
from __future__ import annotations

from kit import bars, card_grid, charts, clicks, heat, look, marks, tip
from kit.theme import theme
from kit.theme import use as use_brand

import sys
from contextlib import contextmanager

from shiny import render
from shiny import ui as cui
from shiny.express import ui as xui

CSS = """
.kit-tile { background: var(--bs-body-bg, #fff); border: 1px solid var(--bs-border-color, var(--k-line)); border-radius: var(--k-radius-lg);
  padding: 10px 14px; display: flex; flex-direction: column; gap: 2px; min-width: 0; height: 100%; }
.kit-tile-label { font-size: var(--k-fs-b); color: var(--bs-secondary-color, var(--k-muted)); }
.kit-tile-value { font-size: var(--k-fs-t); font-weight: 600; line-height: var(--k-lh-t); font-variant-numeric: tabular-nums; }
.kit-tile-note { font-size: var(--k-fs-s); color: var(--bs-secondary-color, var(--k-muted)); }
.kit-base { font-size: var(--k-fs-s); color: var(--k-muted); margin: 6px 0 0; }
.kit-tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: var(--k-gap); margin-bottom: var(--k-gap); }
/* a phone: two tiles to a row, so the first screen shows content and not a column of tiles */
@media (max-width: 576px) { .kit-tiles { grid-template-columns: 1fr 1fr; gap: 8px; } .kit-tile { padding: 8px 10px; } }
"""


def _show(tag) -> None:
    sys.displayhook(tag)


def assets(css: str | None = None, script: str | None = None) -> tuple[str, str]:
    """The stylesheet and the script every kit page carries, then the app's own."""
    sheet = look.css() + CSS + card_grid.CSS + marks.CSS + heat.CSS + bars.CSS + tip.CSS + (css or "")
    return sheet, clicks.JS + charts.JS + tip.JS + (script or "")


def page(title: str, *, subtitle: str | None = None, navbar: str | None = None, brand_file: str | None = None,
         css: str | None = None, script: str | None = None) -> None:
    """Call once at the top of an Express app: title, theme, the dashboard
    background. Everything after it is the page.

    navbar="<id>": an app of several views gets a dark bar across the top
    with the title and its tabs (top-level `with ui.nav_panel(...)` blocks;
    the id is the one ui.update_navset names), and a top-level right-hand
    `ui.sidebar` beside every view. The subtitle then belongs on the first
    view, not in the bar.

    brand_file: the path of the app's own `_brand.yml`, for the Shiny theme, the CSS variables and the charts alike; without it the house look (the repo's `_brand.yml`).
    css / script: an app's own rules and script, added to the kit's."""
    _reconnect()
    use_brand(brand_file)
    sheet, js = assets(css, script)
    if navbar:
        # A navbar page takes only tabs at its top level: the style and the
        # click script go in its header.
        xui.page_opts(title=title, window_title=title, theme=theme(), id=navbar,
                      navbar_options=cui.navbar_options(bg=look.look()["ink"], theme="dark"),
                      header=cui.TagList(cui.tags.style(sheet), cui.tags.script(js)))
        return
    xui.page_opts(window_title=title, theme=theme())
    _show(cui.tags.style(sheet))
    _show(cui.tags.script(js))
    with xui.div(class_="kit-header"):
        _show(cui.h2(title, class_="mt-3 mb-0"))
        if subtitle:
            _show(cui.p(subtitle, class_="text-secondary mb-3"))


def _reconnect() -> None:
    """A page whose connection drops (a laptop that slept, a network that changed, a restart of the
    apps) comes back by itself: Shiny's own switch, which Shiny Server allows. Without it the page
    turns grey and says "Disconnected from the server" until the visitor reloads. It comes back as a
    new session, which is sent the page's inputs again: see AGENTS.md on what that asks of a button."""
    from shiny.session import get_current_session
    s = get_current_session()
    if s is not None and not s.is_stub_session():
        s.allow_reconnect(True)


@contextmanager
def section(title: str, note: str | None = None):
    """A titled block of the page. Use as `with kit.section("Projects"):`."""
    with xui.div(class_="kit-section mb-4"):
        _show(cui.h4(title, class_="mb-1"))
        if note:
            _show(cui.p(note, class_="text-secondary small mb-2"))
        yield


@contextmanager
def tiles():
    """A row of number tiles (`with kit.tiles():` around `kit.tile` calls): as many to a row as fit, two on a phone."""
    with xui.div(class_="kit-tiles"):
        yield


def base_line(shown, of: str):
    """The line under a figure that says what it counts: `kit.base_line(12, "schemas in work")` reads "Base: 12 schemas in work"."""
    return cui.p(f"Base: {shown:,} {of}", class_="kit-base")


def tile(label: str, value=None, note: str | None = None, *, color: str = "primary"):
    """One number, labelled so it needs no hover.

    Two spellings, both in Express pages:
        kit.tile("Python", "3.12.3", "on the box")       # a plain value
        @kit.tile("Rows", note="in work")                 # a function returning the text
        def rows(): return f"{n:,}"
    """
    # A small white card with the number in the colour: a row of these reads
    # as a strip, not a wall of colour. Plain HTML, so it lays out the same
    # in every container.
    def card(val):
        return cui.div(cui.div(label, class_="kit-tile-label"),
                       cui.div(val, class_=f"kit-tile-value text-{color}"),
                       cui.div(note, class_="kit-tile-note") if note else None,
                       class_="kit-tile")

    if value is not None:
        return card(value)

    def wrap(fn):
        # A decorator's result is bound, not shown; the renderer tagifies
        # to its output slot inside the card.
        _show(card(render.text(fn, inline=True)))
        return fn

    return wrap
