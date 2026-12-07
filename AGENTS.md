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
   `apps/carbon` is the model. (`apps/wbg` predates this rule: its
   interface is still here. Moving it into wbg-digital-resilience is open.)
2. **An app over the box's own data, with no project** (fitness, habits,
   the ledger, `hello`): it lives here, in `apps/<name>/`, built on `kit`.

## Mounting a project's app

In the project's repo:
- a `pyproject.toml` naming its package, and a Shiny `App` object the
  package exposes (carbon: `carbon.web:app`);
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
it fast-forwards the box's checkout and restarts the apps that import it.
Lock here again only when the project's own dependencies change (the sync
warns when they do).

## Rules for every app

- **One process serves every visitor, on one event loop.** While one
  session blocks — a slow query, a model call, building a big widget —
  everyone's clicks wait. Build what every visitor gets once per process
  (`kit.cached`; `kit.theme()` already keeps its theme), keep what goes to
  the browser small (aggregate before plotting; charts through `kit.chart`,
  never shinywidgets), and run anything slow off the loop.
- **A step that costs money or takes more than a few seconds** goes behind
  a button with a confirmation, says how long it took, and runs inside
  `kit.running("<name>")` (`from kit.busy import running` in a project; it
  uses the standard library only). `<name>` is the folder under `apps/`:

  ```python
  with kit.running("carbon") as run:
      result = the_paid_step()
  ui.notification_show(f"Done in {run.seconds:.0f} s")
  ```

  It keeps a file fresh under `/ygg/apps/shiny/busy` while the step runs
  and removes it at the end, failed or not, so an apps sync never restarts
  the app under it. Off the box it only times.
- **Read-only on the agents' data.** Apps read `work` as `ygg-apps`; their
  own state goes in schema `apps`.
- **Keys** live in `.secrets/env` on the box (`ygg-apps`, 0600), named
  after the app (`CARBON_OPENROUTER_KEY`). Never committed.
- **No error page shows a traceback.** A failed read says what is missing
  in the page and logs the rest.

## Shipping

1. A branch and a PR; CI (lint, the lock, `kit`, the catalog, `hello`
   starting) must pass. Claude may merge this repo; the agents
   open PRs.
2. The apps sync puts it on the box: Dev runs `sudo ygg apps sync`, or asks
   Iris to sync the apps. Only Dev starts it — not Claude, not a card.
3. Look before calling it done: `app_screenshot(<name>)`, or
   `app_interact(<name>, steps)` for a tab or a window behind a click —
   never a button that spends money or changes data. The screenshot browser
   has no internet: what an app loads from a CDN (fonts, scripts) is missing
   from it. `kit`'s charts load from the box and show.
4. Sharing (who can open the app) is Dev's, in Cloudflare Access.
