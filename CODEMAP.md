# CODEMAP

Where each part of the repository lives. `tests/test_shape.py` fails when a
file in `kit/` or `apps/` is missing from the Files column.

| Folder | Job | Files | Document |
|---|---|---|---|
| `kit/` | What every app shares; `import kit` also puts the box's keys in the environment | `__init__.py` (the public names), `keys.py` (`.secrets/env` into the environment), `db.py` (`work` over `ygg-apps`), `cache.py` (shared time-limited cache), `theme.py` (`_brand.yml` to a Shiny theme), `look.py` (type scale, ramp, CSS variables), `tip.py` (the one tooltip: CSS and script), `frame.py` (page, section, tiles, tile, base line, the tile CSS), `charts.py` (plot, bar, world, figure, empty; the script that frees and resizes charts), `bars.py` (bars as rows), `heat.py` (grid of counts), `card_grid.py` (cards and board), `marks.py` (tag, dot, quote, fold, the nothing-to-show line), `clicks.py` (a click as a Shiny input: HTML and plotly) | README.md, AGENTS.md |
| `apps/` | One folder per app; the landing page reads the catalog | `catalog.json` (names, groups, descriptions) | AGENTS.md |
| `apps/hello/` | Proves the setup: page, chart, round trip, database link | `app.py` | README.md |
| `apps/wbg/` | Mounts the WBG Portfolio Review from its own repository | `app.py` | AGENTS.md |
| `apps/carbon/` | Mounts the carbon tool from its own repository | `app.py` | AGENTS.md |
| `tests/` | `pytest`: a test file per kit file (`test_shape.py` fails without one), the catalog, the shape of this map | `test_shape.py`, `kit/test_*.py`, `apps/test_*.py` | this file |
| `.github/` | CI: lint, install from `uv.lock`, tests (which include the catalog and `hello` serving) | `workflows/ci.yml`, `ci-requirements.txt` | AGENTS.md (Shipping) |
