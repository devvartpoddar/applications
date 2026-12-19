# AGENTS.md — the applications repo

This repo is the host for every Shiny app on yggdrasil. The box serves its
`main` checkout at `/ygg/projects/applications`: `apps/<name>/app.py` is
`https://apps.<domain>/<name>/`, and the landing page at the root groups
them by `apps/catalog.json`. `README.md` has the layout, `kit` and how to
run an app locally; this file has the rules and the process.

## Two kinds of app — decide before writing code

1. **An app over a project** (a repo under `/ygg/projects` with its own
   code and data — carbon, wbg). **The project owns the app.** It lives in
   the project's repo, runs there with `shiny run`, is tested there, and
   ships when the project merges. This repo only mounts it: a path
   dependency, a two-line `apps/<name>/app.py`, and a catalog entry.
   `apps/carbon` is the model for an app with its own page, `apps/wbg`
   for one built on `kit`: its pages are `wbg_portfolio.web` in
   the `wbg-portfolio` repository and import `kit` from this repo. Such an app
   runs in this repo's environment, where `kit` is (`uv run shiny run
   apps/wbg/app.py`), and its project does not list `kit`, shiny or
   plotly as dependencies of its own: this repo depends on the project,
   so the project cannot depend on this repo.
2. **An app over the box's own data, with no project** (fitness, habits,
   the ledger, `hello`): it lives here, in `apps/<name>/`, built on `kit`.

## Mounting a project's app

In the project's repo:
- a `pyproject.toml` naming its package, and a Shiny `App` object the
  package exposes (carbon: `carbon.web:app`; wbg: `wbg_portfolio.web:app`,
  a Shiny Express file wrapped with `shiny.express.wrap_express_app`);
- keys read from environment variables (the box puts `.secrets/env` in the
  environment before the app is imported; a laptop sets them itself) —
  never a file under a box path;
- tables of its own in schema `apps`, created by the app at start (the
  agents' account cannot write there; the app's role owns it).

Here:
1. Add the package to `dependencies` and its checkout to `[tool.uv.sources]`
   (`name = { path = "/ygg/projects/<repo>", editable = true }`), then
   `uv lock` — the path must exist where you lock (in a cloud session,
   clone the project at that path first).
2. `apps/<name>/app.py`, exactly (`ruff.toml` keeps `import kit` first):
   ```python
   import kit  # noqa: F401  — puts the box's keys in the environment first

   from <package>.web import app  # noqa: F401
   ```
3. An entry in `apps/catalog.json`.

After that, a merge in the project reaches the app at the next apps sync:
it fast-forwards the box's checkout and restarts the apps. Lock here again
(`uv lock`, in a PR) only when the project's own dependencies change:
until that lock is merged the sync fails, restarts nothing and says so.

## Rules for every app

- **One process serves every visitor, on one event loop.** While one
  session blocks — a slow query, a model call, building a big page —
  everyone's clicks wait. So:
  - Read what does not change between visits once per process
    (`kit.cached`; the kit already keeps its theme) and narrow it in
    pandas. Do not send one query per filter value.
  - Fill those caches when the process starts, not when the first visitor
    comes: a background thread reads what the first pages need (wbg's
    `keep_warm`, carbon's `boot`). The apps sync starts every app right
    after a restart (yggdrasil 1.7.3), so this runs before anyone visits.
    An app whose reads take well under a second (`hello`) needs none.
  - Notice new data by a cheap stamp on a timer (wbg looks at
    `wbg.data_as_of` every few minutes), never by reading again on each
    visit; then drop the old keys and fill the caches again in the
    background.
  - Keep what goes to the browser small: aggregate before plotting, and
    show a chart with `@kit.plot`, never shinywidgets (a widget sends the
    whole plotly library, about 5 MB, with every chart).
  - A list that can run to hundreds of items shows the first few dozen and
    says where the rest are (a download, another view): `kit.bar_rows` and
    `kit.cards` do this themselves (48, then "and N more"); a page that
    builds its own list does it by hand.
- **A dropped connection comes back by itself** (a laptop that slept, a
  network that changed, the restart of a sync): `kit.page` switches on
  Shiny's `session.allow_reconnect`, and an app that is not on `kit.page`
  (carbon) calls it in its server function. The page comes back as a new
  session, and the browser sends it again everything the page last sent:
  every input, the count of every button, every `Shiny.setInputValue`. So
  nothing that pays, deletes or writes may run on such a value alone: it
  goes by a token the server gave this session when it showed the
  confirmation (carbon's plan and remove), which a message sent again does
  not carry. Reads and moves between views may run again.
- **A step that costs money or takes more than a few seconds** goes behind
  a button with a confirmation and says how long it took. If it runs for
  minutes, it runs as its own process (carbon starts `python -m carbon run`
  detached and the page polls the database), never inside the app's
  process: an apps sync restarts the apps, and a run inside one would
  end with it. Files it needs or writes go under the app role's home
  (`~/.local/share/<app>`), never the temporary folder: the box empties
  that at every restart of the apps, also under a run still going.
- **Read-only on the agents' data.** Apps read `work` as `ygg-apps`; their
  own state goes in schema `apps`.
- **Keys** live in `.secrets/env` on the box (`ygg-apps`, 0600), named
  after the app (`CARBON_OPENROUTER_KEY`). Never committed.
- **No error page shows a traceback.** A failed read says what is missing
  in the page and logs the rest.

## What CI cannot check

CI installs without the mounted projects (`--no-install-package carbon --no-install-package wbg-portfolio`): they are
path dependencies on checkouts under `/ygg/projects`, which only the box has, and this repository does not clone
another repository over the network in CI. So `apps/wbg/app.py` and `apps/carbon/app.py` are never imported in CI,
`tests/apps/test_wbg.py` skips for want of `wbg_portfolio`, and `tests/kit/test_db.py` skips for want of a database.
They run where the packages and the database are (the box, or a session with both); the projects' own CI covers
their pages. Nor can CI check that `uv.lock` matches `pyproject.toml`; the box's sync does. Nor does CI look at a page: the phone
tests in `tests/kit` compare CSS text, so a layout that scrolls sideways or cuts a label off is found only by
looking (Shipping, point 3, at 1280 and 390).

## Shipping

1. A branch and a PR; CI (lint, the tests, `kit`, the catalog,
   `hello` starting) must pass; the lock is checked only by the box's sync. Claude may merge this repo; the agents
   open PRs.
2. The apps sync puts it on the box: Dev runs `sudo ygg apps sync`, or asks
   Iris to sync the apps. Only Dev starts it — not Claude, not a card.
   When code moved it restarts every app and starts each again; a page
   someone has open says "Disconnected from the server" until they reload.
   A merge of only documents or tests restarts nothing.
3. Look before calling it done: `app_screenshot(<name>)`, or
   `app_interact(<name>, steps)` for a tab or a window behind a click —
   never a button that spends money or changes data. The screenshot browser
   has no internet: what an app loads from a CDN (fonts, scripts) is missing
   from it. `kit`'s charts load from the box and show.
4. Sharing (who can open the app) is Dev's, in Cloudflare Access.
