# CODEMAP

Where each part of the repository lives. `tests/test_shape.py` fails when a
file in `kit/` or `apps/` is missing from the Files column.

| Folder | Job | Files | Document |
|---|---|---|---|
| `kit/` | What every app shares; `import kit` also puts the box's keys in the environment | `__init__.py` (the public names), `keys.py` (`.secrets/env` into the environment), `db.py` (`work` over `ygg-apps`), `cache.py` (shared time-limited cache), `theme.py` (`_brand.yml` to a Shiny theme), `look.py` (type scale, ramp, CSS variables), `frame.py` (page, section, tile), `charts.py` (plot, bar, world, figure, empty), `bars.py` (bars as rows), `heat.py` (grid of counts), `cards.py` (cards and board), `marks.py` (tag, dot, quote, fold), `clicks.py` (plotly clicks as inputs) | README.md, AGENTS.md |
| `apps/` | One folder per app; the landing page reads the catalog | `catalog.json` (names, groups, descriptions) | AGENTS.md |
| `apps/hello/` | Proves the setup: page, chart, round trip, database link | `app.py` | README.md |
| `apps/wbg/` | Mounts the WBG Portfolio Review from its own repository | `app.py` | AGENTS.md |
| `apps/carbon/` | Mounts the carbon tool from its own repository | `app.py` | AGENTS.md |
| `tests/` | `pytest`: a test file per kit file, the catalog, the shape of this map | `test_shape.py`, `kit/test_*.py`, `apps/test_*.py` | this file |
| `.github/` | CI: lint, lock check, tests, `hello` serving | `workflows/ci.yml`, `ci-requirements.txt` | AGENTS.md (Shipping) |
