# hello — the app that proves the setup: the kit's frame and theme, a chart
# that follows the house rules, an input that reaches the server and back,
# and the database link (what is in `work`, schema by schema). A comment,
# not a docstring: Express renders a module docstring onto the page.
from __future__ import annotations

import kit

import os
import platform
import sys
from datetime import UTC, datetime

from shiny import reactive, render
from shiny.express import input, ui

kit.page("Hello", subtitle="If you can read this, Shiny Server is serving the apps repo.")

# Express runs this file for every visitor: the process's start is kept once.
STARTED = kit.cached(("hello", "started"), lambda: datetime.now(UTC), seconds=None)


def _db_summary():
    """Tables per schema in work, or the reason the database is out of reach:
    one read per 30 s for every visitor, not four per visitor."""
    return kit.cached(("hello", "db"), _read_db, seconds=30)


def _read_db():
    try:
        df = kit.query_df(
            """
            SELECT n.nspname AS schema, count(c.oid) AS tables
            FROM pg_namespace n
            LEFT JOIN pg_class c ON c.relnamespace = n.oid AND c.relkind IN ('r', 'v', 'm', 'p')
            WHERE n.nspname <> 'information_schema' AND n.nspname !~ '^pg_'
            GROUP BY n.nspname ORDER BY tables DESC, schema
            """
        )
        return df, None
    except Exception as exc:  # noqa: BLE001 — the page says the database is out of reach, whatever the reason
        # The detail (socket paths, hosts) goes to the app's log, not to visitors.
        print(f"hello: database: {type(exc).__name__}: {str(exc).strip()[:500]}", file=sys.stderr, flush=True)
        return None, f"the database did not answer ({type(exc).__name__}); the app's log has the detail"


with kit.tiles():
    kit.tile("Python", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
             f"{platform.system()} · as {os.environ.get('USER') or os.environ.get('LOGNAME') or 'unknown'}")

    @kit.tile("Schemas in work", note="database link", color="success")
    def n_schemas():
        df, err = _db_summary()
        return "—" if err else str(len(df))

    @kit.tile("Tables in work", note="across every schema", color="success")
    def n_tables():
        df, err = _db_summary()
        return "—" if err else f"{int(df['tables'].sum()):,}"

    @kit.tile("Up since", note="this app's process", color="secondary")
    def up_since():
        return STARTED.strftime("%H:%M UTC")

with kit.section("The database", "Tables per schema in `work`. Empty means the role cannot reach Postgres — the reason is below."):

    @render.ui
    def db_status():
        _, err = _db_summary()
        if err:
            return ui.div(ui.strong("No database: "), err, class_="alert alert-warning")
        return None

    @render.ui
    def by_schema():
        df, err = _db_summary()
        if err or df is None or df.empty:
            return kit.nothing()
        rows = [{"label": r.schema, "value": float(r.tables), "text": ui.tags.b(f"{int(r.tables):,}"),
                 "tip": f"{r.schema}\n{int(r.tables):,} tables"} for r in df.itertuples()]
        return ui.div(kit.bar_rows(rows, label_w=160), kit.base_line(len(df), "schemas in work"))


with kit.section("The round trip", "Move the slider: the number comes back from the server."):
    ui.input_slider("n", "N", 0, 100, 20)

    @render.text
    @reactive.event(input.n)
    def doubled():
        return f"The server says: {input.n()} × 2 = {input.n() * 2}"
