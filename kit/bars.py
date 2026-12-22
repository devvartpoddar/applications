"""Bars as rows: a label, a bar, its value. The same row height, radius and
label style as the heat map and the lists, so a chart reads as part of the
same page. A click on a row's bar sends its payload as one Shiny input, as
every other clickable thing does (see kit.heat, kit.cards); a row may also
have a `nav` payload, which the click on its name sends instead."""
from __future__ import annotations

from kit.clicks import click_js
from kit.look import LIST_LIMIT
from kit.marks import more, nothing

from shiny import ui

LABEL_W = 220       # px for a row's name, above the phone width
VALUE_W = 96        # px kept free at the end of the track for the value

CSS = """
.kb { container-type: inline-size; display: flex; flex-direction: column; gap: 2px; }
.kb-row { display: grid; grid-template-columns: var(--kb-l) minmax(60px, 1fr); gap: 12px; align-items: center; width: 100%;
  min-height: var(--k-row-h); padding: 2px 4px; border-radius: var(--k-radius); }
.kb-l { font-size: var(--k-size-s); line-height: var(--k-lh-s); text-align: right; overflow-wrap: normal; }
button.kb-l { background: none; border: 0; padding: 0; font: inherit; font-size: var(--k-size-s); color: inherit; cursor: pointer; }
button.kb-l:hover { color: var(--k-blue); text-decoration: underline; }
.kb-t { display: flex; align-items: center; gap: 8px; min-height: 18px; flex-wrap: wrap; min-width: 0; }
button.kb-t { background: none; border: 0; padding: 0; font: inherit; color: inherit; text-align: left; width: 100%; }
.kb-f { display: block; flex: none; height: 18px; min-width: 2px; background: var(--k-bar); border-radius: var(--k-radius); }
.kb-v { font-size: var(--k-fs-b); font-variant-numeric: tabular-nums; white-space: normal; }
.kb-v b { font-weight: 600; }
/* narrow (a phone): the name sits above its bar, which then keeps the whole width; the value never wraps under it */
@container (max-width: 480px) {
  .kb-row { grid-template-columns: minmax(0, 1fr); gap: 0; padding: 4px 0; }
  .kb-l { text-align: left; font-weight: 600; }
  .kb-t { min-height: 44px; flex-wrap: nowrap; }
  .kb-v { flex: none; }
  button.kb-l { min-height: 44px; text-align: left; }
}
"""


def bar_rows(rows, *, label_w: int = LABEL_W, value_w: int = VALUE_W, input_id: str = "card", limit: int = LIST_LIMIT):
    """rows: dicts label, value, text (what is written at the end), tip (the tooltip: what it is, a line break,
    the count; without it, the label and the text, or the label alone when the text is not a string), payload (what a click on the bar sends; none: not clickable), nav (what a click on the
    name sends; none: the name is plain text) and color (a bar's own colour).
    Shows the first `limit` rows (bars still scaled to the longest of all) and says how many more; no rows
    say so. Assumes every value is a number, not negative and not None: a bar's length is value / the longest."""
    rows = list(rows)
    if not rows:
        return nothing()
    top = max([r["value"] for r in rows] or [0]) or 1
    out = []
    for r in rows[:limit]:
        fill = {"style": f"width:calc((100% - {value_w}px) * {r['value'] / top:.4f})" + (f";background:{r['color']}" if r.get("color") else "")}
        track = [ui.span(fill, class_="kb-f"), ui.span(r["text"], class_="kb-v")]
        if r.get("payload") is not None:
            track = ui.tags.button({"type": "button", "class": "kb-t", "onclick": click_js(input_id, r["payload"])}, *track)
        else:
            track = ui.span(*track, class_="kb-t")
        label = (ui.tags.button(r["label"], {"type": "button", "class": "kb-l", "onclick": click_js(input_id, r["nav"])})
                 if r.get("nav") is not None else ui.span(r["label"], class_="kb-l"))
        attrs = {"class": "kb-row", "data-tip": r.get("tip") or (f"{r['label']}\n{r['text']}" if isinstance(r["text"], str) else str(r["label"])), "tabindex": "0"}
        if r.get("payload") is None:
            attrs["style"] = "cursor:default"
        out.append(ui.div(attrs, label, track))
    if len(rows) > limit:
        out.append(more(len(rows) - limit))
    return ui.div(*out, class_="kb", style=f"--kb-l:{label_w}px")
