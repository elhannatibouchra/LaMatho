"""PostgreSQL connections and schema migrations for LaMatho."""
from collections.abc import Sequence
from contextlib import contextmanager
import logging
from pathlib import Path
from threading import Lock

import psycopg
from psycopg_pool import ConnectionPool, PoolTimeout

from .db import DatabaseUnavailable

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations" / "postgresql"
WRITE_LOCK = 1075822041
_pool = None
_pool_lock = Lock()
# Connection errors are reported via DatabaseUnavailable, without libpq diagnostics.
logging.getLogger("psycopg.pool").disabled = True


class Row(Sequence):
    """Match SQLite's named, positional and iterable row reads."""

    def __init__(self, columns, values):
        self.columns = columns
        self.values = values

    def keys(self):
        return self.columns

    def __len__(self):
        return len(self.values)

    def __getitem__(self, key):
        if isinstance(key, str):
            key = self.columns.index(key)
        return self.values[key]


def row_factory(cursor):
    columns = tuple(field.name for field in cursor.description or ())
    return lambda values: Row(columns, values)


class Connection:
    def __init__(self, conn):
        self.conn = conn

    def execute(self, sql, params=()):
        # Application statements use qmark parameters. Migration SQL goes straight to psycopg.
        return self.conn.execute(sql.replace("?", "%s"), params)

    def executemany(self, sql, rows):
        cursor = self.conn.cursor()
        cursor.executemany(sql.replace("?", "%s"), rows)
        return cursor


def pool_for(url):
    global _pool
    with _pool_lock:
        if _pool is None:
            try:
                _pool = ConnectionPool(
                    url, open=True, min_size=0, max_size=4, timeout=10, max_idle=60,
                    kwargs={
                        "connect_timeout": 7, "row_factory": row_factory, "prepare_threshold": None,
                        "application_name": "lamatho",
                        "options": "-c statement_timeout=15000 -c lock_timeout=8000",
                    },
                )
            except (ValueError, psycopg.Error):
                raise DatabaseUnavailable from None
        return _pool


def close():
    global _pool
    with _pool_lock:
        if _pool is not None:
            _pool.close()
            _pool = None


@contextmanager
def transaction(url, write=False):
    try:
        with pool_for(url).connection() as conn:
            if write:
                # SQLite write transactions were serialized. This transaction-scoped lock keeps
                # the same contract across Uvicorn processes and overlapping Render instances.
                conn.execute("SELECT pg_advisory_xact_lock(%s)", (WRITE_LOCK,))
            else:
                conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            yield Connection(conn)
    except (PoolTimeout, psycopg.OperationalError):
        raise DatabaseUnavailable from None


def initialize(url):
    files = sorted(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))
    versions = [int(path.name[:3]) for path in files]
    if not versions or versions != list(range(1, len(files) + 1)):
        raise RuntimeError("PostgreSQL migrations must be present and consecutively numbered")
    try:
        with transaction(url, write=True) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS lamatho_schema_version (
                version INTEGER PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            applied = [row[0] for row in db.execute("SELECT version FROM lamatho_schema_version ORDER BY version")]
            if applied != versions[:len(applied)]:
                raise RuntimeError("PostgreSQL schema requires a different LaMatho version")
            for version, path in zip(versions[len(applied):], files[len(applied):]):
                db.conn.execute(path.read_text(encoding="utf-8"))
                db.execute("INSERT INTO lamatho_schema_version (version) VALUES (?)", (version,))
    except psycopg.Error as exc:
        raise RuntimeError(f"PostgreSQL migration failed (SQLSTATE {exc.sqlstate or 'unknown'})") from None
