"""Charts that follow the house rules by construction. Plotly figures, shown
with @kit.plot; every figure gets the brand's colours and a plain layout,
bars carry their values, and there is no pie here on purpose."""
from __future__ import annotations

from kit.look import look, ramp
from kit.theme import palette

import functools
import logging
from numbers import Real
from pathlib import Path

import plotly
import plotly.graph_objects as go
from htmltools import HTMLDependency
from shiny import render
from shiny import ui as cui

log = logging.getLogger("kit.charts")

# plotly.js as it ships inside the plotly package, so it always matches the
# figures. Shiny sends it to a browser once, with the first chart, and the
# browser keeps it; a redraw then sends only the figure.
PLOTLY_JS = HTMLDependency("plotly.js", plotly.__version__,
                           source={"subdir": str(Path(plotly.__file__).parent / "package_data")},
                           script={"src": "plotly.min.js"})


# Keeps charts sized and frees a chart's memory when its output is redrawn (kit.page adds it).
JS = """
(function () {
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


def _same_length(**named) -> None:
    """zip would cut the longer lists to the shortest and drop rows without a word: stop instead."""
    if len({len(v) for v in named.values()}) > 1:
        raise ValueError("these lists must be as long as each other: " + ", ".join(f"{k} has {len(v)}" for k, v in named.items()))


def _number(v) -> str:
    """A value as a bar writes it: a whole number with thousands commas, otherwise two decimals (0.4 is "0.4", not "0")."""
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}".rstrip("0").rstrip(".")


def plot(fn):
    """Show the plotly figure a function returns (None shows nothing):

        @kit.plot
        def by_schema():
            return kit.bar(...)

    It is a render.ui: the figure goes to the page as plotly's own HTML, and
    the kit's script (kit.clicks) makes a click on it an input. Use this,
    not shinywidgets: a widget sends the whole plotly library again with
    every redraw."""
    @render.ui
    @functools.wraps(fn)
    def _out():
        fig = fn()
        if fig is None:
            return None
        html = fig.to_html(full_html=False, include_plotlyjs=False, validate=False,
                           config={"responsive": True, "displaylogo": False},
                           default_height=f"{fig.layout.height or 360}px",
                           post_script="kitPlot('{plot_id}');")
        return cui.TagList(PLOTLY_JS, cui.HTML(html))
    return _out


def figure(fig: go.Figure, *, title: str | None = None, height: int = 360) -> go.Figure:
    """Apply the house layout to any plotly figure."""
    p = palette()
    L = look()
    fig.update_layout(
        title={"text": title, "x": 0, "xanchor": "left", "font": {"size": L["type"]["h"][0]}} if title else None,
        font={"family": L["font"], "size": L["chart_text"], "color": L["ink"]},
        paper_bgcolor=p.get("paper", "#ffffff"),
        plot_bgcolor=p.get("paper", "#ffffff"),
        margin={"l": 8, "r": 8, "t": 40 if title else 8, "b": 8},
        height=height,
        showlegend=len(fig.data) > 1,
        legend={"orientation": "h", "y": -0.15},
        colorway=[p.get(k) for k in ("blue", "teal", "amber", "red", "grey") if p.get(k)] or None,
        hoverlabel={"bgcolor": L["ink"], "bordercolor": L["ink"], "align": "left",
                    "font": {"family": L["font"], "size": L["type"]["s"][0], "color": "#ffffff"}},
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=p.get("line", "#d9dde3"))
    fig.update_yaxes(gridcolor=p.get("line", "#d9dde3"), zeroline=False)
    return fig


def bar(x, y, *, title: str | None = None, height: int | None = None, text: list[str] | None = None,
        hover: list[str] | None = None) -> go.Figure:
    """One series of vertical bars, values shown on each bar (for long names, kit.bar_rows: it
    puts the name above the bar on a phone). Assumes y holds numbers (numpy ones too) that are not negative: the axis starts at 0.
    text: what each bar shows instead of its value (e.g. "37 · 54%");
    hover: a full line per bar."""
    _same_length(x=x, y=y, **({"text": text} if text else {}), **({"hover": hover} if hover else {}))
    text = text or [_number(v) if isinstance(v, Real) else str(v) for v in y]
    hover = hover or [f"{k}: {t}" for k, t in zip(x, text)]
    fig = go.Figure(go.Bar(x=x, y=y, text=text, textposition="outside", name="", hovertext=hover,
                           hovertemplate="%{hovertext}<extra></extra>"))
    fig.update_traces(cliponaxis=False, marker_line_width=0)
    # Room past the longest bar for its value, and air between the bars.
    longest = max([len(t) for t in text] or [1])
    top = max([v for v in y if isinstance(v, Real)] or [0]) * (1.12 + 0.02 * longest) or 1
    fig.update_yaxes(range=[0, top])
    fig.update_xaxes(automargin=True)
    fig.update_layout(bargap=0.35)
    return figure(fig, title=title, height=height or 360)


def empty(title: str, reason: str = "no data", *, height: int = 200) -> go.Figure:
    """What a chart shows when it has nothing: the title and the reason, no
    axes pretending otherwise."""
    fig = go.Figure()
    fig.add_annotation(text=reason, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False,
                       font={"size": look()["type"]["b"][0], "color": palette().get("grey", look()["muted"])})
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return figure(fig, title=title, height=height)


def world(iso2, values, names, *, title: str | None = None, height: int = 420, label: str = "commitments",
          hover: list[str] | None = None) -> go.Figure:
    """A world map of where something is. Every country with a value gets the
    same colour (hover gives the number). Countries come as ISO 3166 alpha-2 codes; a code that is
    not a country (a region) is left off: how many were, is
    fig.layout.meta["left_off"], and the log says so, so a page can say beside the map what it does
    not show. hover: a full line per country, in place of "name: value label"."""
    import pycountry

    def a3(code):
        c = pycountry.countries.get(alpha_2=str(code).upper()) if code else None
        return c.alpha_3 if c else None

    _same_length(iso2=iso2, values=values, names=names, **({"hover": hover} if hover is not None else {}))
    hover = list(hover) if hover is not None else [f"{n}: {v:,} {label}" for v, n in zip(values, names)]
    rows = [(a3(c), v, n, h) for c, v, n, h in zip(iso2, values, names, hover) if a3(c)]
    left_off = len(hover) - len(rows)
    if left_off:
        log.warning("world: %d of %d places have no country code and are not on the map", left_off, len(hover))
    fig = go.Figure(go.Choropleth(
        locations=[r[0] for r in rows], z=[r[1] for r in rows], text=[r[2] for r in rows],
        locationmode="ISO-3",
        colorscale=[[0, ramp(0.7)], [1, ramp(0.7)]], showscale=False, marker_line_color="#ffffff", marker_line_width=0.5,
        hovertext=[r[3] for r in rows], hovertemplate="%{hovertext}<extra></extra>"))
    L = look()
    fig.update_geos(projection_type="natural earth", showframe=False, showcoastlines=False,
                    showcountries=True, countrycolor=L["line"], showland=True,
                    landcolor=L["mist"], bgcolor="rgba(0,0,0,0)", lataxis_range=[-50, 75])
    fig = figure(fig, title=title, height=height)
    fig.update_layout(margin={"l": 0, "r": 0, "t": 40 if title else 0, "b": 0})
    fig.layout.meta = {"left_off": left_off}
    return fig
