"""kit — what every app on the box shares: the page frame and theme, number
tiles, charts that follow the house rules (shown with @kit.plot), and the
database.

The rules are Dev's, set while Metabase was still the tool, and they live
in code here so no app has to remember them:
- every tile and chart says what it shows without hovering;
- a bar chart always shows its values;
- titles are short;
- no pies or donuts for counts, no stacked bars.
"""
from kit import keys
from kit.bars import bar_rows
from kit.cache import cached, forget, peek, put
from kit.cards import board, card, cards
from kit.charts import bar, empty, figure, plot, world
from kit.clicks import on_click
from kit.db import query, query_df
from kit.frame import page, section, tile
from kit.heat import heat_table
from kit.marks import dot, fold, quote, tag
from kit.theme import brand, theme

keys.load()          # every app that imports kit has the keys of .secrets/env in its environment

__all__ = ["bar", "bar_rows", "board", "brand", "cached", "card", "cards", "dot", "empty", "figure", "fold", "forget",
           "heat_table", "on_click", "page", "peek", "plot", "put", "query", "query_df", "quote", "section", "tag", "theme",
           "tile", "world"]
