"""kit — what every app on the box shares: the page frame and theme, number
tiles, charts that follow the house rules (shown with @kit.plot), and the
database.

The house rules live in code here so no app has to remember them:
- every tile and chart says what it shows without hovering;
- a bar chart always shows its values;
- titles are short;
- no pies or donuts for counts, no stacked bars.
"""
from kit import keys
from kit.bars import bar_rows
from kit.cache import cached, forget, peek, put
from kit.card_grid import board, card, cards
from kit.charts import bar, empty, figure, plot, world
from kit.clicks import on_click
from kit.db import query_df
from kit.frame import base_line, page, section, tile, tiles
from kit.heat import heat_table
from kit.marks import dot, fold, nothing, quote, tag

keys.load()          # every app that imports kit has the keys of .secrets/env in its environment

__all__ = ["bar", "bar_rows", "base_line", "board", "cached", "card", "cards", "dot", "empty", "figure", "fold", "forget",
           "heat_table", "nothing", "on_click", "page", "peek", "plot", "put", "query_df", "quote", "section", "tag", "tile",
           "tiles", "world"]
