"""init_db() migrates a pre-#20 `features` table in place, without assembling SQL from values."""

from __future__ import annotations

import sqlite3

from src import database

_OLD_FEATURES = """
CREATE TABLE features (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    comparison_id    INTEGER NOT NULL,
    feature_name     TEXT NOT NULL,
    feature_category TEXT,
    value_a_raw      TEXT,
    value_a_numeric  REAL,
    value_b_raw      TEXT,
    value_b_numeric  REAL,
    winner           TEXT
)
"""


def test_init_db_adds_missing_columns(tmp_path, monkeypatch):
    db_file = tmp_path / "old.sqlite"
    with sqlite3.connect(db_file) as conn:
        conn.execute(_OLD_FEATURES)
    monkeypatch.setattr(database, "db_path", lambda: db_file)

    database.init_db()
    database.init_db()  # idempotent: a second run adds nothing and does not fail

    with database.connect() as conn:
        columns = database._column_names(conn, "features")
    assert {"value_a_abbreviated", "value_b_abbreviated"} <= columns


def test_quote_identifier_escapes_embedded_quotes():
    assert database.quote_identifier("features") == '"features"'
    assert database.quote_identifier('a"b') == '"a""b"'
