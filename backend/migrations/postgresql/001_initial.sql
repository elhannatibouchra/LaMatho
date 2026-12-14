-- Initial cloud schema. SQLite keeps its own historical migrations.
CREATE TABLE users (
    id TEXT PRIMARY KEY, pseudonym TEXT NOT NULL, normalized TEXT UNIQUE, password TEXT
);
CREATE TABLE auth_sessions (
    token_hash TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), expires BIGINT NOT NULL
);
CREATE TABLE avatars (
    user_id TEXT PRIMARY KEY REFERENCES users(id), payload TEXT NOT NULL
);
CREATE TABLE progress (
    user_id TEXT REFERENCES users(id), course TEXT, level INTEGER NOT NULL DEFAULT 0,
    mastery DOUBLE PRECISION NOT NULL DEFAULT 0, PRIMARY KEY(user_id, course)
);
CREATE TABLE rewards (
    user_id TEXT REFERENCES users(id), reward TEXT, PRIMARY KEY(user_id, reward)
);
CREATE TABLE xp (
    user_id TEXT REFERENCES users(id), event TEXT, amount INTEGER NOT NULL,
    PRIMARY KEY(user_id, event)
);
CREATE TABLE lessons (
    rowid BIGINT GENERATED ALWAYS AS IDENTITY UNIQUE,
    id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), payload TEXT NOT NULL
);
CREATE TABLE attempts (
    lesson_id TEXT REFERENCES lessons(id), client_id TEXT, exercise_id TEXT NOT NULL,
    response TEXT NOT NULL, feedback TEXT NOT NULL, PRIMARY KEY(lesson_id, client_id)
);
CREATE TABLE served (
    rowid BIGINT GENERATED ALWAYS AS IDENTITY UNIQUE,
    user_id TEXT REFERENCES users(id), course TEXT, content_hash TEXT
);
CREATE INDEX served_user_course ON served(user_id,course);
CREATE TABLE pool (
    course TEXT, level INTEGER, kind TEXT, hash TEXT, skill TEXT NOT NULL,
    payload TEXT NOT NULL, locale TEXT NOT NULL, provenance TEXT NOT NULL,
    generator TEXT NOT NULL, validated_at TEXT NOT NULL,
    PRIMARY KEY(course, level, kind, hash)
);
CREATE TABLE groq_budget (
    day TEXT PRIMARY KEY, count INTEGER NOT NULL
);
CREATE TABLE groq_throttle (
    scope TEXT PRIMARY KEY, updated BIGINT NOT NULL
);
CREATE TABLE auth_limit (
    client TEXT, bucket BIGINT, count INTEGER NOT NULL, PRIMARY KEY(client, bucket)
);


CREATE TABLE journeys (
    user_id TEXT PRIMARY KEY REFERENCES users(id),
    step INTEGER NOT NULL CHECK(step BETWEEN 0 AND 4),
    locale TEXT CHECK(locale IN ('fr','en','ar'))
);
CREATE TABLE lesson_guides (
    user_id TEXT REFERENCES users(id), course TEXT, PRIMARY KEY(user_id,course)
);


CREATE TABLE tutor_plans (
    key TEXT PRIMARY KEY, payload TEXT NOT NULL, validated_at BIGINT NOT NULL
);


CREATE TABLE tutor_dialogues (
    user_id TEXT REFERENCES users(id), scope TEXT, payload TEXT NOT NULL, updated BIGINT NOT NULL,
    PRIMARY KEY(user_id,scope)
);


CREATE TABLE groq_usage (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, day TEXT NOT NULL, started DOUBLE PRECISION NOT NULL, feature TEXT NOT NULL,
    estimate INTEGER NOT NULL, input_tokens INTEGER, output_tokens INTEGER, total_tokens INTEGER,
    status TEXT NOT NULL, accepted INTEGER NOT NULL DEFAULT 0, rejected INTEGER NOT NULL DEFAULT 0, reason TEXT
);
CREATE INDEX groq_usage_day ON groq_usage(day,started);
CREATE INDEX groq_usage_recent ON groq_usage(started);
CREATE TABLE groq_windows (
    kind TEXT PRIMARY KEY, hard_limit INTEGER, remaining INTEGER, expires DOUBLE PRECISION NOT NULL
);
CREATE TABLE groq_fallback (
    day TEXT, feature TEXT, reason TEXT, count INTEGER NOT NULL, PRIMARY KEY(day,feature,reason)
);


CREATE TABLE premium_checks (
    user_id TEXT NOT NULL REFERENCES users(id), course TEXT NOT NULL,
    version TEXT NOT NULL, concept TEXT NOT NULL, PRIMARY KEY(user_id,course,version,concept)
);
