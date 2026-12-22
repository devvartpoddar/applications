# applications

![checks](https://github.com/devvartpoddar/applications/actions/workflows/ci.yml/badge.svg)
![audit](https://img.shields.io/badge/audit-level_3_·_2026--12--19-blue)
![fix first](https://img.shields.io/badge/fix_first-0-green)
![standard](https://img.shields.io/badge/standard-7_of_7_kept-green)

Every Shiny app hosted on yggdrasil, one folder each under `apps/`. The box
serves this repo's `main` checkout at `/ygg/projects/applications` with Shiny
Server: `apps/<name>/app.py` is `https://apps.<domain>/<name>/`, and the
root lists them.

## Layout

```
apps/<name>/app.py      one app per folder (Shiny for Python, Express style)
apps/<name>/_brand.yml  optional: an app's own look, named with `kit.page(brand_file=...)`, which sets the Shiny theme, the CSS variables and the charts; otherwise the house one
apps/catalog.json       how the landing page names, groups and describes each app
kit/                    what every app shares — page frame, tiles, charts, the database, the cache
_brand.yml              the house look (colours, fonts); kit.page reads it (`kit.theme.theme()`)
pyproject.toml, uv.lock one environment for every app (.venv, built on the box by uv)
.secrets/env            KEY=value lines the apps get as environment (never committed)
AGENTS.md               the rules every app follows, and how an app ships
ruff.toml, .github/     lint (import kit first, imports sorted) and CI
CODEMAP.md              every folder and file of kit/ and apps/, and what it is for
tests/                  pytest: a file per kit file (test_shape.py checks), the catalog, CODEMAP.md's shape
```

## Adding an app

`AGENTS.md` has the rules and the process: which of the two kinds of app it
is (a project's own app, mounted here, or an app over the box's data, built
here), how a project's app is mounted, and how an app ships. For an app
built here, start from `apps/hello/app.py`: `kit.page(...)` first, then
tiles, sections and charts from `kit`. A library goes in `pyproject.toml`,
then `uv lock`, and the lock is committed.

The house rules are in `kit` so nobody has to remember them: every tile and
chart is labelled, bars show their values, titles are short, no pies, no
stacked bars; long names on a bar chart or a grid are wrapped, never cut or
turned. A chart is a plotly figure from `kit.bar` (vertical bars; for long names use `kit.bar_rows`), `kit.world`, `kit.empty`
or `kit.figure`, shown with `@kit.plot` on the function that returns it.
Do not use shinywidgets for plotly: a widget sends the whole plotly library
(about 5 MB) with every chart, where `@kit.plot` sends it once and then
only the figure. `kit` also has bars as rows (`bar_rows`), a grid of counts
with totals (`heat_table`), a world map from ISO country codes (`world`; a code that is not a country is logged and counted in `fig.layout.meta["left_off"]`), clickable cards and a board of columns
(`card`, `cards`, `board`; `cards` and `bar_rows` show the first 48 and say how many more; `bar_rows`, `cards`, `board` and `heat_table` given nothing show `kit.nothing()`, the line "Nothing to show."), and `base_line(n, what)` (the line under a figure that says what it counts), `on_click(input, "<chart id>", fn)`, which
hands a click on any plotly chart to the server (put the key you need in the
trace's customdata). For lists of findings (`kit.marks`) there are tags told apart by form
(`tag`: solid, tint, outline), a status dot (`dot`), quoted text that clips
and opens in place (`quote`), a block that opens on a click (`fold`), and a
cache shared by every session of an app (`cached`, with `put`, `peek` and `forget` to set, look at and drop what it keeps; Express runs `app.py`
again for each visitor, so a dict in the app is new every time).

## Keys

What an app needs goes in `.secrets/env` on the box (owned by `ygg-apps`,
mode 0600, one `KEY=value` per line, no spaces around the `=`; a line that is not that is skipped and logged by name). Shiny Server starts an app with
`HOME`, `LANG` and `PATH` only, so the service's own environment never
reaches it: `kit.keys` reads the file instead, when an app imports `kit`,
and puts each line in the app's environment. Example:

```
WBG_OPENROUTER_KEY=sk-...
```

Then `sudo systemctl restart yggdrasil-apps`. Nothing here is ever committed.
An app that does not use the kit's page still writes `import kit` first.

## The database

`kit.query_df(sql)` reads `work` (every project's schema) as the `ygg-apps`
role: read on everything the agents made, write only in schema `apps`.
On the box there is no password (peer auth over the socket); on a laptop
set `KIT_DATABASE_URL`, in the environment or in `.secrets/env`.

## Running locally

```
uv sync --no-install-package carbon --no-install-package wbg-portfolio
uv run shiny run --reload apps/hello/app.py
```

The two projects are path dependencies at `/ygg/projects/<repo>`; without
a clone there, leave them out as above (CI does the same). A project's own
app runs in its own repo. Set `KIT_DATABASE_URL` (in the environment or in `.secrets/env`) to read a database. Tests: `uv run pytest` (the database and
WBG tests skip without a database or the `wbg_portfolio` package).

## What the kit assumes

- `bar` and `bar_rows`: values are numbers (numpy ones too), not negative and not None (a bar's length is the value over the longest).
- `heat_table`: counts start at 1; None, NaN or 0 is a blank cell, and the colour step is (count - 1) over the group's largest count less 1.
- `bar`'s lists (`x`, `y`, `text`, `hover`) and `world`'s are as long as each other; if not, the call stops and says which.
- Phone: cells, name links, cards, folds and a quote's "show more" are 44 px high below 576 px wide; `heat_table` row names shrink to 120 px there.
