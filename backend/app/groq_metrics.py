"""Read-only Groq report for operators with access to the budget database."""
import argparse
from contextlib import closing
import json
import sqlite3
from pathlib import Path
from time import time

from . import settings
from .db import close, transaction
from .groq_meter import HISTORICAL_ESTIMATE, utc_day


def snapshot(db, day):
    calls = db.execute("SELECT count FROM groq_budget WHERE day=?", (day,)).fetchone()
    features = [dict(row) for row in db.execute("""
        SELECT feature, count(*) AS requests_tracked, sum(coalesce(input_tokens,0)) AS input_tokens_measured,
               sum(coalesce(output_tokens,0)) AS output_tokens_measured, sum(coalesce(total_tokens,0)) AS tokens_measured,
               sum(CASE WHEN total_tokens IS NULL THEN estimate ELSE 0 END) AS tokens_estimated,
               sum(accepted) AS accepted, sum(rejected) AS rejected,
               sum(CASE WHEN status='429' THEN 1 ELSE 0 END) AS http_429,
               sum(CASE WHEN status NOT IN ('200','pending') THEN 1 ELSE 0 END) AS provider_errors
        FROM groq_usage WHERE day=? GROUP BY feature ORDER BY feature
    """, (day,))]
    for row in features:
        proposals = row["accepted"] + row["rejected"]
        row["validation_rate"] = round(row["accepted"] / proposals, 3) if proposals else None
    reasons = [dict(row) for row in db.execute("""
        SELECT feature, reason, count(*) AS events FROM groq_usage
        WHERE day=? AND reason IS NOT NULL GROUP BY feature,reason ORDER BY feature,reason
    """, (day,))]
    fallbacks = [dict(row) for row in db.execute(
        "SELECT feature,reason,count FROM groq_fallback WHERE day=? ORDER BY feature,reason", (day,))]
    windows = [dict(row) for row in db.execute(
        "SELECT kind,hard_limit,remaining,expires FROM groq_windows WHERE expires>?", (time(),))]
    accounted = calls[0] if calls else 0
    charged = sum(row["tokens_measured"] + row["tokens_estimated"] for row in features)
    historical_calls = max(0, accounted - sum(row["requests_tracked"] for row in features))
    historical_tokens = historical_calls * HISTORICAL_ESTIMATE
    return {"day_utc": day, "internal_requests": accounted, "internal_requests_left": max(0, settings.GROQ_DAILY_LIMIT - accounted),
            "calls_without_token_history": historical_calls, "historical_tokens_estimated": historical_tokens,
            "internal_tokens_left_after_reservations": max(0, settings.GROQ_DAILY_TOKEN_LIMIT - charged - historical_tokens),
            "features": features, "reasons": reasons, "fallbacks": fallbacks,
            "provider_header_windows_with_local_reservations": windows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, help="Read a specific local SQLite database")
    parser.add_argument("--day", default=utc_day(time()))
    args = parser.parse_args()
    if args.database is None and settings.DATABASE_URL:
        try:
            with transaction() as db:
                report = snapshot(db, args.day)
        finally:
            close()
    else:
        if settings.CLOUD:
            parser.error("Cloud metrics must use DATABASE_URL.")
        path = args.database or Path(settings.GROQ_BUDGET_DB or settings.DB_PATH)
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            report = snapshot(db, args.day)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
