import pytest

psycopg = pytest.importorskip("psycopg")

from kit import db


@pytest.fixture(scope="module")
def _database():
    try:
        db.query_df("select 1")
    except psycopg.Error as exc:
        pytest.skip(f"no database: {type(exc).__name__}")


def test_query_df_names_columns_and_takes_params(_database):
    df = db.query_df("select %s::int as n", (5,))
    assert list(df.columns) == ["n"] and df["n"].tolist() == [5]


def test_connections_are_read_only_unless_asked(_database):
    with pytest.raises(psycopg.errors.ReadOnlySqlTransaction):
        db.query_df("create temp table kit_t (a int)")
    with db.connect(read_only=False) as conn:
        conn.execute("create temp table kit_t (a int)")


def test_the_database_url_is_read_when_a_connection_opens_so_a_keys_file_can_set_it(tmp_path, monkeypatch):
    from kit import keys
    monkeypatch.delenv("KIT_DATABASE_URL", raising=False)
    seen = []
    monkeypatch.setattr(db.psycopg, "connect", lambda url, **kw: seen.append(url) or (_ for _ in ()).throw(RuntimeError("stop")))
    f = tmp_path / "env"
    f.write_text("KIT_DATABASE_URL=postgresql://laptop/work\n")
    try:
        keys.load(f)                       # after kit was imported, as `import kit` does it
        with pytest.raises(RuntimeError):
            db.query_df("select 1")
        assert seen == ["postgresql://laptop/work"]
    finally:
        monkeypatch.delenv("KIT_DATABASE_URL", raising=False)
