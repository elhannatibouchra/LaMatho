from contextlib import contextmanager
from pathlib import Path
import sqlite3

from . import settings


class DatabaseUnavailable(Exception):
    """The configured PostgreSQL server is temporarily inaccessible."""


def unique_violation(exc):
    return isinstance(exc, sqlite3.IntegrityError) or getattr(exc, "sqlstate", None) == "23505"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY, pseudonym TEXT NOT NULL, normalized TEXT UNIQUE, password TEXT
);
CREATE TABLE IF NOT EXISTS auth_sessions (
    token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), expires INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS avatars (
    user_id TEXT PRIMARY KEY REFERENCES users(id), payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS progress (
    user_id TEXT REFERENCES users(id), course TEXT, level INTEGER NOT NULL DEFAULT 0,
    mastery REAL NOT NULL DEFAULT 0, PRIMARY KEY(user_id, course)
);
CREATE TABLE IF NOT EXISTS rewards (
    user_id TEXT REFERENCES users(id), reward TEXT, PRIMARY KEY(user_id, reward)
);
CREATE TABLE IF NOT EXISTS xp (
    user_id TEXT REFERENCES users(id), event TEXT, amount INTEGER NOT NULL,
    PRIMARY KEY(user_id, event)
);
CREATE TABLE IF NOT EXISTS lessons (
    id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS attempts (
    lesson_id TEXT REFERENCES lessons(id), client_id TEXT, exercise_id TEXT NOT NULL,
    response TEXT NOT NULL, feedback TEXT NOT NULL, PRIMARY KEY(lesson_id, client_id)
);
CREATE TABLE IF NOT EXISTS served (
    user_id TEXT REFERENCES users(id), course TEXT, content_hash TEXT
);
CREATE INDEX IF NOT EXISTS served_user_course ON served(user_id,course);
CREATE TABLE IF NOT EXISTS pool (
    course TEXT, level INTEGER, kind TEXT, hash TEXT, skill TEXT NOT NULL,
    payload TEXT NOT NULL, locale TEXT NOT NULL, provenance TEXT NOT NULL,
    generator TEXT NOT NULL, validated_at TEXT NOT NULL,
    PRIMARY KEY(course, level, kind, hash)
);
CREATE TABLE IF NOT EXISTS groq_budget (
    day TEXT PRIMARY KEY, count INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS groq_throttle (
    scope TEXT PRIMARY KEY, updated INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS auth_limit (
    client TEXT, bucket INTEGER, count INTEGER NOT NULL, PRIMARY KEY(client, bucket)
);
PRAGMA user_version=1;
"""

JOURNEY_MIGRATION = """
CREATE TABLE IF NOT EXISTS journeys (
    user_id TEXT PRIMARY KEY REFERENCES users(id),
    step INTEGER NOT NULL CHECK(step BETWEEN 0 AND 4),
    locale TEXT CHECK(locale IN ('fr','en','ar'))
);
INSERT OR IGNORE INTO journeys(user_id,step) SELECT id,4 FROM users;
CREATE TABLE IF NOT EXISTS lesson_guides (
    user_id TEXT REFERENCES users(id), course TEXT, PRIMARY KEY(user_id,course)
);
PRAGMA user_version=2;
"""

TUTOR_MIGRATION = """
CREATE TABLE IF NOT EXISTS tutor_plans (
    key TEXT PRIMARY KEY, payload TEXT NOT NULL, validated_at INTEGER NOT NULL
);
PRAGMA user_version=3;
"""

DIALOGUE_MIGRATION = """
CREATE TABLE IF NOT EXISTS tutor_dialogues (
    user_id TEXT REFERENCES users(id), scope TEXT, payload TEXT NOT NULL, updated INTEGER NOT NULL,
    PRIMARY KEY(user_id,scope)
);
PRAGMA user_version=4;
"""

METER_MIGRATION = """
CREATE TABLE IF NOT EXISTS groq_usage (
    id INTEGER PRIMARY KEY, day TEXT NOT NULL, started REAL NOT NULL, feature TEXT NOT NULL,
    estimate INTEGER NOT NULL, input_tokens INTEGER, output_tokens INTEGER, total_tokens INTEGER,
    status TEXT NOT NULL, accepted INTEGER NOT NULL DEFAULT 0, rejected INTEGER NOT NULL DEFAULT 0, reason TEXT
);
CREATE INDEX IF NOT EXISTS groq_usage_day ON groq_usage(day,started);
CREATE INDEX IF NOT EXISTS groq_usage_recent ON groq_usage(started);
CREATE TABLE IF NOT EXISTS groq_windows (
    kind TEXT PRIMARY KEY, hard_limit INTEGER, remaining INTEGER, expires REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS groq_fallback (
    day TEXT, feature TEXT, reason TEXT, count INTEGER NOT NULL, PRIMARY KEY(day,feature,reason)
);
PRAGMA user_version=5;
"""

PREMIUM_MIGRATION = """
CREATE TABLE IF NOT EXISTS premium_checks (
    user_id TEXT NOT NULL REFERENCES users(id), course TEXT NOT NULL,
    version TEXT NOT NULL, concept TEXT NOT NULL, PRIMARY KEY(user_id,course,version,concept)
);
PRAGMA user_version=6;
"""

def connect(path=None):
    if settings.CLOUD:
        raise DatabaseUnavailable
    db = sqlite3.connect(path or settings.database_path(), timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize(path=None):
    if path is None and settings.DATABASE_URL:
        from . import postgres

        postgres.initialize(settings.DATABASE_URL)
        return
    if settings.CLOUD:
        raise DatabaseUnavailable
    target = Path(path or settings.DB_PATH)
    target.parent.mkdir(parents=True, exist_ok=True)
    db = connect(target)
    try:
        db.execute("PRAGMA journal_mode=WAL")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version > 6:
            raise RuntimeError("This database requires a newer LaMatho version")
        if version == 0:
            db.executescript(f"BEGIN IMMEDIATE; {SCHEMA} COMMIT;")
        if version < 2:
            db.executescript(f"BEGIN IMMEDIATE; {JOURNEY_MIGRATION} COMMIT;")
        if version < 3:
            db.executescript(f"BEGIN IMMEDIATE; {TUTOR_MIGRATION} COMMIT;")
        if version < 4:
            db.executescript(f"BEGIN IMMEDIATE; {DIALOGUE_MIGRATION} COMMIT;")
        if version < 5:
            db.executescript(f"BEGIN IMMEDIATE; {METER_MIGRATION} COMMIT;")
        if version < 6:
            db.executescript(f"BEGIN IMMEDIATE; {PREMIUM_MIGRATION} COMMIT;")
    finally:
        db.close()
    if path is None and settings.GROQ_BUDGET_DB and target.resolve() != Path(settings.GROQ_BUDGET_DB).resolve():
        initialize(settings.GROQ_BUDGET_DB)


@contextmanager
def transaction(write=False, path=None):
    if path is None and settings.DATABASE_URL:
        from . import postgres

        with postgres.transaction(settings.DATABASE_URL, write) as db:
            yield db
        return
    db = connect(path)
    try:
        if write:
            db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def close():
    if settings.DATABASE_URL:
        from . import postgres

        postgres.close()
