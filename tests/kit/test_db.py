import pytest

psycopg = pytest.importorskip("psycopg")

from kit import db


@pytest.fixture(scope="module", autouse=True)
def _database():
    try:
        db.query("select 1")
    except psycopg.Error as exc:
        pytest.skip(f"no database: {type(exc).__name__}")


def test_query_returns_rows():
    assert db.query("select 1 as a, 'x' as b") == [(1, "x")]


def test_query_df_names_columns_and_takes_params():
    df = db.query_df("select %s::int as n", (5,))
    assert list(df.columns) == ["n"] and df["n"].tolist() == [5]


def test_connections_are_read_only_unless_asked():
    with pytest.raises(psycopg.errors.ReadOnlySqlTransaction):
        db.query("create temp table kit_t (a int)")
    with db.connect(read_only=False) as conn:
        conn.execute("create temp table kit_t (a int)")
