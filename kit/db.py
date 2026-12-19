"""The agents' database `work`, as the apps see it: read on every schema the
agents made, write only in schema `apps`. On the box an app runs as the
ygg-apps account and Postgres logs it in as the role of that name over the
local socket — no password anywhere. Elsewhere (your laptop) set
KIT_DATABASE_URL, e.g. postgresql://user:pw@host/work: in the environment or
in `.secrets/env`, read each time a connection opens, so either works."""
from __future__ import annotations

import os
from contextlib import contextmanager

import pandas as pd
import psycopg

CONNECT_TIMEOUT = 5         # seconds to reach the database before giving up
STATEMENT_TIMEOUT = 30000   # milliseconds one statement may run: the one event loop serves everyone


def database_url() -> str:
    return os.environ.get("KIT_DATABASE_URL", "postgresql:///work")


@contextmanager
def connect(*, read_only: bool = True):
    """A connection, read-only by default (writes to schema `apps` need
    read_only=False). Closed on exit."""
    with psycopg.connect(database_url(), connect_timeout=CONNECT_TIMEOUT, application_name="shiny app",
                         options=f"-c statement_timeout={STATEMENT_TIMEOUT}") as conn:
        conn.read_only = read_only
        yield conn


def query_df(sql: str, params=None) -> pd.DataFrame:
    """One statement as a DataFrame, columns named as the query names them."""
    with connect() as conn, conn.cursor() as cur:
        cur.execute(sql, params)
        if not cur.description:
            return pd.DataFrame()
        cols = [d.name for d in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=cols)
