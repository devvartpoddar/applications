"""Small marks for lists of findings: tags (told apart by form), a status dot,
quoted text that clips and opens in place, and a block that opens on a click.
Plain HTML and CSS, no script."""
from __future__ import annotations

from shiny import ui

CSS = """
/* Tags: one look per kind of thing, told apart by form (solid, tint, outline), not by a colour each. */
.kit-tag { display: inline-block; font-size: var(--k-fs-s); line-height: var(--k-lh-s); padding: 2px 8px; border-radius: 4px; margin: 0 4px 4px 0;
  border: 1px solid transparent; vertical-align: top; }
.kit-tag-solid { background: var(--bs-dark, #1b1f24); color: #fff; font-weight: 600; }
.kit-tag-tint { background: #e3ebf8; color: #1a4287; border-color: #c5d5f0; }
.kit-tag-outline { background: var(--bs-body-bg, #fff); color: var(--bs-body-color, #1b1f24); border-color: #9aa3af; }
.kit-tag-plain { background: var(--bs-light, #f4f5f7); color: var(--k-ink2); }
.kit-dot { display: inline-flex; align-items: center; gap: 5px; font-size: var(--k-fs-s); font-weight: 600; white-space: nowrap; }
.kit-dot::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: currentColor; flex: none; }
.kit-dot.hollow::before { background: transparent; border: 1.5px dashed currentColor; }
.kit-quote { border-left: 3px solid var(--bs-border-color, #d9dde3); padding: 2px 0 2px 10px; margin: 4px 0 6px; font-size: var(--k-fs-b);
  line-height: var(--k-lh); color: var(--bs-body-color, #1b1f24); }
.kit-quote details { display: inline; }
.kit-quote details > summary { display: inline; cursor: pointer; color: var(--bs-primary, #2458b3); list-style: none; font-weight: 600; }
.kit-quote details > summary::-webkit-details-marker { display: none; }
.kit-quote details[open] > summary { display: none; }
.kit-quote .foot { display: block; margin-top: 2px; font-size: var(--k-fs-s); color: var(--k-ink2); }
.kit-fold { border: 1px solid var(--bs-border-color, #d9dde3); border-radius: 6px; margin-bottom: 8px; background: var(--bs-body-bg, #fff); }
.kit-fold > summary { cursor: pointer; padding: 8px 10px; list-style: none; display: flex; gap: 8px; align-items: baseline; }
.kit-fold > summary::-webkit-details-marker { display: none; }
.kit-fold > summary::before { content: "▸"; color: var(--k-ink2); flex: none; }
.kit-fold[open] > summary::before { content: "▾"; }
.kit-fold[open] > summary { border-bottom: 1px solid var(--bs-border-color, #d9dde3); }
.kit-fold > .body { padding: 10px; }
@media (max-width: 576px) { .kit-fold > summary { min-height: 44px; align-items: center; } }
.kit-fold .t { font-weight: 600; color: var(--bs-primary, #2458b3); }
.kit-fold .s { font-size: var(--k-fs-b); color: var(--k-ink2); }
"""

TAG_KINDS = ("solid", "tint", "outline", "plain")


def tag(text: str, kind: str = "plain", *, title: str | None = None):
    """A small label. kind is its form: 'solid' (dark, the headline thing),
    'tint' (blue wash), 'outline' (white with a border) or 'plain' (grey).
    Give each kind of thing on a page one form, so they can be told apart
    without reading."""
    return ui.span(text, class_=f"kit-tag kit-tag-{kind if kind in TAG_KINDS else 'plain'}", **({"data-tip": title, "tabindex": "0"} if title else {}))


def dot(text: str, color: str | None = None, *, hollow: bool = False):
    """A status: a coloured dot and the word in that colour. hollow=True for
    a status that means nothing is there yet."""
    return ui.span(text, class_="kit-dot" + (" hollow" if hollow else ""), style=f"color:{color}" if color else None)


def quote(text: str, *foot, limit: int = 280):
    """Quoted text with a rule down its left. Past `limit` characters it is
    cut at the end of a word and "show more" opens the rest in place (no
    script). foot: what goes under it, small (a page link, a count)."""
    text = (text or "").strip()
    body: list = [text]
    if len(text) > limit + 60:
        cut = text.rfind(" ", 0, limit)
        cut = cut if cut > limit // 2 else limit
        body = [text[:cut], ui.tags.details(ui.tags.summary(" … show more"), text[cut:])]
    foot = [f for f in foot if f]
    return ui.tags.blockquote(*body, ui.span(*foot, class_="foot") if foot else None, class_="kit-quote")


def fold(title, lines: list, *body, open: bool = False):
    """A block that opens on a click: a title and grey lines on its bar,
    anything inside. For a long list whose items each hold more."""
    return ui.tags.details(
        ui.tags.summary(ui.div(ui.div(title, class_="t"), *[ui.div(x, class_="s") for x in lines if x])),
        ui.div(*body, class_="body"), class_="kit-fold", open="" if open else None)
