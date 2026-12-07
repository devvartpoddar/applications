"""Clicks on any plotly chart, as a Shiny input: a click on the chart whose
output id is `name` sets input[f"{name}_click"] to the clicked point
({x, y, customdata, text, location, point}). Works for bars, heatmaps, maps
and scatters alike; put what the server needs to know in customdata.

JS is the page script kit.page adds. kitPlot is called by every chart
@kit.plot draws, once it is drawn; the rest keeps charts sized and frees a
chart's memory when its output is redrawn."""
from __future__ import annotations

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
  function each(el, fn) { if (window.Plotly) el.querySelectorAll('.js-plotly-plot').forEach(fn); }
  // An output about to be redrawn: let go of the chart it holds.
  $(document).on('shiny:value', function (e) { each(e.target, function (gd) { Plotly.purge(gd); }); });
  // A chart drawn in a view that was hidden since, or before the window
  // changed size, fits its box again when the view is shown.
  $(document).on('shown.bs.tab', function () {
    each(document, function (gd) { if (gd.offsetParent) Plotly.Plots.resize(gd); });
  });
})();
"""


def on_click(input, name: str, fn):
    """Call fn(point) when the chart `name` is clicked (Express: call at the
    top level of app.py; it returns nothing, so Express shows nothing)."""
    from shiny import reactive

    @reactive.effect
    @reactive.event(input[f"{name}_click"])
    def _clicked():
        fn(input[f"{name}_click"]())
