"""Clicks as Shiny inputs. `click_js` writes the one line every clickable HTML thing runs (a bar, a heat
cell, a card): it sets an input to a payload. `on_click` hands a click on any plotly chart to the server:
a click on the chart whose output id is `name` sets input[f"{name}_click"] to the clicked point
({x, y, customdata, text, location, point}). Works for bars, heatmaps, maps and scatters alike; put what
the server needs to know in customdata.

JS is the page script kit.page adds: kitPlot is called by every chart @kit.plot draws, once it is drawn."""
from __future__ import annotations

import json

JS = """
(function () {
  window.kitPlot = function (id) {
    var gd = document.getElementById(id), out = gd && gd.closest('.shiny-bound-output');
    if (!out || !gd.on) return;
    gd.on('plotly_click', function (ev) {
      var p = ev.points && ev.points[0]; if (!p) return;
      Shiny.setInputValue(out.id + '_click', {x: p.x, y: p.y, customdata: p.customdata, text: p.text,
        location: p.location, point: p.pointNumber}, {priority: 'event'});
    });
  };
})();
"""


def click_js(input_id: str, payload) -> str:
    """The onclick of a button that sets input[input_id] to payload, a new value on every click. A value
    json cannot write (a numpy integer, a date) is written as its text."""
    return f"Shiny.setInputValue({json.dumps(input_id)}, {json.dumps(payload, default=str)}, {{priority: 'event'}})"


def on_click(input, name: str, fn):
    """Call fn(point) when the chart `name` is clicked (Express: call at the top level of app.py; it
    returns nothing, so Express shows nothing)."""
    from shiny import reactive

    @reactive.effect
    @reactive.event(input[f"{name}_click"])
    def _clicked():
        fn(input[f"{name}_click"]())
