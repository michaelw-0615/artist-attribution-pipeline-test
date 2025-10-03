"""Database utilities: create engine/session and run schema."""
import os, sqlite3, contextlib, pathlib

DEFAULT_DB_PATH = os.environ.get("DB_PATH", "attribution.db")

def get_conn():
    # For simplicity we use sqlite3; swappable to Postgres if desired.
    conn = sqlite3.connect(DEFAULT_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def run_schema():
    schema_path = pathlib.Path("db/schema.sql")
    with get_conn() as conn, open(schema_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
        conn.commit()
