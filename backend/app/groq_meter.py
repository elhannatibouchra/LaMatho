"""Shared provider admission and aggregate diagnostics; no request content is recorded."""
from contextvars import ContextVar
from datetime import datetime, timezone
import json
import re
import time

from . import settings
from .db import transaction

PAUSE = "provider/pause_until"
_budget_override = ContextVar("groq_budget_override", default=None)
NUMERIC = re.compile(r"[0-9]{1,9}")
RESET = re.compile(r"([0-9]+(?:\.[0-9]+)?)([dhms])")
FEATURES = {"exercise_proposals": "exercises", "tutor_plan": "tutoring", "companion_dialogue": "dialogue",
            "curriculum_support": "dialogue"}
HISTORICAL_ESTIMATE = 1050


class BudgetExhausted(ValueError):
    """The service should answer locally instead of sending another provider request."""


class Proposal(dict):
    def __init__(self, value, ticket, path):
        super().__init__(value)
        self.ticket = ticket
        self.path = path


def path_for_budget():
    return _budget_override.get() or settings.GROQ_BUDGET_DB


def scope(db_path):
    return _budget_override.set(db_path)


def reset_scope(token):
    _budget_override.reset(token)


def utc_day(now):
    return datetime.fromtimestamp(now, timezone.utc).date().isoformat()


def measure_request(schema, instructions, payload, output):
    data = json.dumps([schema, instructions, payload], ensure_ascii=False, separators=(",", ":")).encode()
    return (len(data) + 2) // 3 + 128 + output


def block_reason(db, now, estimate=0):
    if settings.GROQ_CAMPAIGN_LIMIT and db.execute("SELECT count(*) FROM groq_usage").fetchone()[0] >= settings.GROQ_CAMPAIGN_LIMIT:
        return "campaign_requests"
    pause = db.execute("SELECT updated FROM groq_throttle WHERE scope=?", (PAUSE,)).fetchone()
    if pause and pause[0] > now:
        return "provider_pause"
    date = utc_day(now)
    count = db.execute("SELECT count FROM groq_budget WHERE day=?", (date,)).fetchone()
    if (count[0] if count else 0) >= settings.GROQ_DAILY_LIMIT:
        return "daily_requests"
    if not estimate:
        return None
    active = "coalesce(total_tokens, estimate)"
    recorded, used = db.execute(f"SELECT count(*),coalesce(sum({active}),0) FROM groq_usage WHERE day=?", (date,)).fetchone()
    used += max(0, (count[0] if count else 0) - recorded) * HISTORICAL_ESTIMATE
    if used + estimate > settings.GROQ_DAILY_TOKEN_LIMIT:
        return "daily_tokens"
    calls, tokens = db.execute(f"SELECT count(*),coalesce(sum({active}),0) FROM groq_usage WHERE started>?", (now - 60,)).fetchone()
    if calls >= settings.GROQ_MINUTE_LIMIT:
        return "minute_requests"
    if tokens + estimate > settings.GROQ_MINUTE_TOKEN_LIMIT:
        return "minute_tokens"
    for kind, remaining in db.execute("SELECT kind,remaining FROM groq_windows WHERE expires>?", (now,)):
        if remaining is not None and remaining < (estimate if kind == "tokens" else 1):
            return "provider_" + kind
    return None


def admit(name, estimate):
    if settings.SHARED_GROQ and (
        name not in {"curriculum_support", "exercise_proposals"} or not settings.groq_allowed()
    ):
        raise BudgetExhausted("shared_authoring_only")
    if settings.ADULT_DB and not settings.groq_allowed():
        raise BudgetExhausted("adult_session_required")
    now = time.time()
    path = path_for_budget()
    with transaction(write=True, path=path) as db:
        reason = block_reason(db, now, estimate)
        if not reason:
            day = utc_day(now)
            db.execute("INSERT INTO groq_budget VALUES(?,1) ON CONFLICT(day) DO UPDATE SET count=groq_budget.count+1", (day,))
            db.execute("""UPDATE groq_windows SET remaining=CASE
                          WHEN remaining < CASE WHEN kind='tokens' THEN ? ELSE 1 END THEN 0
                          ELSE remaining - CASE WHEN kind='tokens' THEN ? ELSE 1 END END WHERE expires>?""",
                       (estimate, estimate, now))
            ticket = db.execute("INSERT INTO groq_usage(day,started,feature,estimate,status) VALUES(?,?,?,?,?) RETURNING id",
                                (day, now, FEATURES[name], estimate, "pending")).fetchone()[0]
            return ticket, path
    raise BudgetExhausted(reason)


def number(value):
    return int(value) if isinstance(value, str) and NUMERIC.fullmatch(value) else None


def seconds(value):
    if not value or len(value) > 30:
        return None
    parts = RESET.findall(value.strip())
    if not parts or "".join(amount + unit for amount, unit in parts) != value.strip():
        return None
    return min(86400, sum(float(amount) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[unit]
                          for amount, unit in parts))


def windows(db, headers, now):
    for kind, duration in (("requests", 60), ("tokens", 60)):
        remaining = number(headers.get("x-ratelimit-remaining-" + kind))
        limit = number(headers.get("x-ratelimit-limit-" + kind))
        if remaining is None and limit is None:
            continue
        reset = seconds(headers.get("x-ratelimit-reset-" + kind))
        expires = now + max(1, duration if reset is None else reset)
        previous = db.execute("SELECT remaining,expires FROM groq_windows WHERE kind=?", (kind,)).fetchone()
        if previous and previous[1] > now and previous[0] is not None and remaining is not None:
            remaining = min(previous[0], remaining)
            expires = min(previous[1], expires)
        db.execute("""INSERT INTO groq_windows VALUES(?,?,?,?) ON CONFLICT(kind) DO UPDATE SET
                      hard_limit=excluded.hard_limit, remaining=excluded.remaining, expires=excluded.expires""",
                   (kind, limit, remaining, expires))


def settle(ticket, path, status, usage=None, headers=None, reason=None, *, retrying=False):
    input_tokens = getattr(usage, "prompt_tokens", None)
    output_tokens = getattr(usage, "completion_tokens", None)
    total_tokens = getattr(usage, "total_tokens", None)
    if total_tokens is None and input_tokens is not None and output_tokens is not None:
        total_tokens = input_tokens + output_tokens
    now = time.time()
    with transaction(write=True, path=path) as db:
        db.execute("UPDATE groq_usage SET input_tokens=?,output_tokens=?,total_tokens=?,status=?,reason=? WHERE id=?",
                   (input_tokens, output_tokens, total_tokens, status, reason, ticket))
        if headers is not None:
            windows(db, headers, now)
        if not retrying and status in {"401", "403", "429", "timeout", "connection", "5xx"}:
            delay = (number((headers or {}).get("retry-after")) or 60) if status in {"429", "401", "403"} else 10
            db.execute("""INSERT INTO groq_throttle VALUES(?,?) ON CONFLICT(scope) DO UPDATE SET updated=CASE
                          WHEN groq_throttle.updated > excluded.updated THEN groq_throttle.updated ELSE excluded.updated END""",
                       (PAUSE, int(now + min(86400, delay))))


def validated(proposal, accepted, rejected=0, reason=None):
    if isinstance(proposal, Proposal):
        with transaction(write=True, path=proposal.path) as db:
            db.execute("UPDATE groq_usage SET accepted=?,rejected=?,reason=? WHERE id=?",
                       (accepted, rejected, reason, proposal.ticket))


def fallback(name, reason):
    with transaction(write=True, path=path_for_budget()) as db:
        db.execute("""INSERT INTO groq_fallback VALUES(?,?,?,1) ON CONFLICT(day,feature,reason)
                      DO UPDATE SET count=groq_fallback.count+1""",
                   (utc_day(time.time()), FEATURES[name], reason))
