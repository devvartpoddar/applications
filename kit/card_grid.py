"""Cards that are buttons: a board of columns (where each item stands) and a
grid of labelled cards. A click sends the card's payload to the server as
one input, so a page can open what lies behind it. Plain HTML and a few
lines of CSS; the only script is Shiny.setInputValue on click (kit.clicks). (Tags,
dots, quotes and folds are in kit.marks.)"""
from __future__ import annotations

from kit.clicks import click_js
from kit.look import LIST_LIMIT
from kit.marks import nothing

from shiny import ui

BOARD_LIMIT = 12        # cards a board's column shows before "and N more"

CSS = """
.kit-board { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; align-items: start; }
.kit-col { background: var(--bs-light, var(--k-mist)); border-radius: var(--k-radius-lg); padding: 8px; display: flex; flex-direction: column; gap: 6px; min-width: 0; }
.kit-col > header { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: var(--k-fs-s); }
.kit-col .count { color: var(--bs-body-color, var(--k-ink)); font-weight: 600; }
.kit-pill { display: inline-block; font-size: var(--k-fs-b); font-weight: 600; padding: 1px 8px; border-radius: 99px; background: var(--bs-body-bg, #fff); }
.kit-card { text-align: left; width: 100%; background: var(--bs-body-bg, #fff); border: 1px solid var(--bs-border-color, var(--k-line)); border-radius: var(--k-radius-lg);
  padding: 6px 9px; display: flex; flex-direction: column; gap: 2px; font-size: var(--k-fs-b); cursor: pointer; color: inherit; }
@media (max-width: 576px) { .kit-card { min-height: 44px; padding: 8px 10px; } }
.kit-card:hover { border-color: var(--bs-primary, var(--k-blue)); }
.kit-card .t { font-weight: 600; color: var(--bs-primary, var(--k-blue)); }
.kit-card .s { font-size: var(--k-fs-b); line-height: var(--k-lh-s); color: var(--k-ink2); }
.kit-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 8px; }
.kit-more { font-size: var(--k-fs-b); color: var(--bs-secondary, var(--k-muted)); padding: 2px; }
"""


def card(title: str, lines: list[str], *, input_id: str, payload: dict):
    """One clickable card: a title and grey lines under it. A click sets
    input[input_id] to payload (a new value every click)."""
    return ui.tags.button({"type": "button", "class": "kit-card", "onclick": click_js(input_id, payload)},
                          ui.span(title, class_="t"), *[ui.span(x, class_="s") for x in lines if x])


def cards(items, *, limit: int = LIST_LIMIT):
    """A grid of cards (each from card()): the first `limit`, and a line saying how many more there are;
    no cards say so."""
    items = list(items)
    if not items:
        return nothing()
    more = len(items) - limit
    return ui.div(*items[:limit], ui.span(f"and {more} more", class_="kit-more") if more > 0 else None, class_="kit-cards")


def board(columns, *, limit: int = BOARD_LIMIT):
    """Columns of cards: [(title, pill_style, [card, ...]), ...]. A column
    shows its first `limit` cards and says how many more there are; no columns say so."""
    columns = list(columns)
    if not columns:
        return nothing()
    cols = []
    for title, style, items in columns:
        shown = items[:limit]
        cols.append(ui.div(
            ui.tags.header(ui.span(title, class_="kit-pill", style=style),
                           ui.span(f"{len(items)}", class_="count")),
            *shown,
            ui.span(f"and {len(items) - len(shown)} more", class_="kit-more") if len(items) > len(shown) else None,
            class_="kit-col"))
    return ui.div(*cols, class_="kit-board")
