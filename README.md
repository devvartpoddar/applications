# shiny

Every Shiny app hosted on yggdrasil, one folder each under `apps/`. The box
serves this repo's `main` checkout at `/ygg/projects/applications` with Shiny
Server: `apps/<name>/app.py` is `https://apps.<domain>/<name>/`, and the
root lists them.

## Layout

```
apps/<name>/app.py      one app per folder (Shiny for Python, Express style)
apps/<name>/_brand.yml  optional: an app's own look, otherwise the house one
kit/                    what every app shares — page frame, tiles, charts, the database
_brand.yml              the house look (colours, fonts); kit.theme() reads it
pyproject.toml, uv.lock one environment for every app (.venv, built on the box by uv)
.secrets/env            KEY=value lines the apps get as environment (never committed)
```

## Adding an app

1. `mkdir apps/<name>` and write `app.py`. Start from `apps/hello/app.py`:
   `kit.page(...)` first, then tiles, sections and charts from `kit`.
2. Need a library? Add it to `pyproject.toml`, run `uv lock`, commit the lock.
3. Merge to `main`. On the box: `sudo ygg apps sync`, or ask Iris to sync
   the apps. It pulls, brings the project checkouts the apps import to
   their `main`, rebuilds `.venv` if the lock moved, and restarts and
   starts only the apps whose code moved. It refuses while a run is going
   (see "Long or paid steps").
4. Share it: a Cloudflare Access application for `apps.<domain>/<name>`
   with the emails that may open it — Dev's, in the Cloudflare dashboard.

The house rules are in `kit` so nobody has to remember them: every tile and
chart is labelled, bars show their values, titles are short, no pies, no
stacked bars; long names on a bar chart or a grid are wrapped, never cut or
turned. `kit` also has bars as rows (`bar_rows`), a grid of counts with totals (`heat_table`), a world map from
ISO country codes (`world`), clickable cards and a board of columns
(`card`, `cards`, `board`), and `on_click(input, "<chart id>", fn)`, which
hands a click on any plotly chart to the server (put the key you need in the
trace's customdata). For lists of findings there are tags told apart by form
(`tag`: solid, tint, outline), a status dot (`dot`), quoted text that clips
and opens in place (`quote`), a block that opens on a click (`fold`), and a
cache shared by every session of an app (`cached`; Express runs `app.py`
again for each visitor, so a dict in the app is new every time).

## Linking an analysis repo

An app imports a project's code, it does not copy it. Once the project repo
has a `pyproject.toml` naming its package, add it here (the WBG one is):

```toml
[project]
dependencies = [..., "wbg_portfolio"]

[tool.uv.sources]
wbg_portfolio = { path = "/ygg/projects/wbg-digital-resilience", editable = true }
```

`uv lock` (the path must exist where you lock: on a laptop or in a cloud
session, link your clone there first), commit, `sudo ygg apps sync`. The app
then does `from wbg_portfolio import app` and runs the box's checkout of
that repo: a merge there reaches the app at the next apps sync, which
fast-forwards the checkout and restarts the apps that import it, with no
lock change here. Lock again here only when the project's own dependencies change.

## Keys

What an app needs goes in `.secrets/env` on the box (owned by `ygg-apps`,
mode 0600, one `KEY=value` per line). Shiny Server starts an app with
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
set `KIT_DATABASE_URL`.

## Long or paid steps

One Python process serves every visitor of an app, on one event loop:
while one session's code blocks (a slow query, a model call, building a
big widget), everyone else's clicks wait. So:

- Build what every visitor gets once per process, not per session:
  `kit.cached` for reads, and `kit.theme()` already keeps its compiled
  theme.
- A step that costs money or takes more than a few seconds goes behind a
  button with a confirmation, says how long it took, and runs inside
  `kit.running("<app>")`:

  ```python
  with kit.running("carbon") as run:
      result = the_paid_step()
  ui.notification_show(f"Done in {run.seconds:.0f} s")
  ```

  It tells the box a run is going (a file under `/ygg/apps/shiny/busy`,
  kept fresh while it lasts and removed at the end, failed or not), so an
  apps sync never restarts the app under it. Off the box it only times.

## Running locally

```
uv sync
uv run shiny run --reload apps/hello/app.py
```

Before saying a page is done, look at it: Claude's `app_screenshot(app)`
returns what the box serves.
