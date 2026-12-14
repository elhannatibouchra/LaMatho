"""Run the bounded fictional Groq matrix or serve its isolated previews."""
import argparse
from base64 import b64encode
from hmac import compare_digest
import json
import os
from pathlib import Path
import secrets
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
CACHE = ROOT / ".cache" / "agent-validation-v030"
parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=("local", "adult", "matrix"))
parser.add_argument("--resume-budget", action="store_true", help="Resume rows previously blocked before any provider call")
parser.add_argument('--stage5', action='store_true', help='Use the isolated 15-course previews and 8-call matrix')
parser.add_argument('--final-preview', action='store_true', help='Serve the final preview with a separate database and access code')
args = parser.parse_args()
if args.final_preview:
    if args.mode == 'matrix' or args.stage5:
        parser.error('--final-preview requires local or adult without --stage5')
    args.stage5 = True
if args.stage5:
    CACHE /= 'final' if args.final_preview else 'stage5'
CACHE.mkdir(parents=True, exist_ok=True)
adult = args.mode != "local"
ports = (8047, 8048) if args.final_preview else (8038, 8039) if args.stage5 else (8036, 8037)
port = ports[adult]
base = f"http://localhost:{port}"
db_path = CACHE / ("adult.sqlite3" if adult else "local.sqlite3")
os.environ.update(RENDER="false", DATABASE_URL="", LAMATHO_ENV="local", LAMATHO_MODE="adult_demo" if adult else "local_demo",
                  LAMATHO_ALLOW_GROQ="1" if adult else "0", LAMATHO_PACK3_DEMO="1", LAMATHO_SECURE_COOKIE="0",
                  LAMATHO_DB=str(db_path), LAMATHO_GROQ_BUDGET_DB=str(db_path), LAMATHO_ORIGINS=base,
                  LAMATHO_GROQ_CAMPAIGN_LIMIT="24", LAMATHO_GROQ_DAILY_LIMIT="24", GROQ_MODEL="openai/gpt-oss-20b")
if args.stage5:
    os.environ.update(LAMATHO_PACK15_DEMO='1', LAMATHO_GROQ_DAILY_LIMIT='200',
                      LAMATHO_GROQ_CAMPAIGN_LIMIT='8' if args.mode == 'matrix' else '0')

from backend.app import groq_pool, learning, settings  # noqa: E402
from backend.app.db import transaction  # noqa: E402
from backend.app.main import app  # noqa: E402


def matrix():
    from fastapi.testclient import TestClient

    if not settings.GROQ_ALLOWED:
        raise SystemExit("Groq indisponible dans la configuration privée.")
    report_path = CACHE / "matrix.json"
    if report_path.exists() and not args.resume_budget:
        raise SystemExit("Une recette existe déjà dans matrix.json.")
    matrix_rows = [("N01", "fr", "another"), ("N02", "en", "explain"), ("N03", "ar", "example"),
                   ("N04", "fr", "question"), ("N05", "en", "another"), ("G01", "ar", "explain"),
                   ("M01", "fr", "example")]
    if args.stage5:
        matrix_rows = [('G02', 'fr', 'pool'), ('G03', 'en', 'steps'), ('G04', 'ar', 'pool'), ('G05', 'fr', 'example'),
                       ('M02', 'en', 'pool'), ('M03', 'ar', 'explain'), ('M04', 'fr', 'pool'), ('M05', 'en', 'question')]
    # One transport attempt per row. No retries and no provider debug logs.
    groq_pool.structured_call = lambda *call: groq_pool.request_json(*call, can_retry=False)
    rows = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else []
    completed = {row["course"] for row in rows if row["usage"]}
    if args.resume_budget:
        rows = [row for row in rows if row["course"] in completed]
    with TestClient(app, base_url=base, headers={"Origin": base}) as browser:
        guest = browser.post("/api/v1/auth/guest")
        if guest.status_code != 201:
            raise SystemExit("Impossible d’initialiser l’invité fictif.")
        for course, locale, intent in matrix_rows:
            if course in completed:
                continue
            start = perf_counter()
            with transaction() as db:
                latest = db.execute("SELECT coalesce(max(id),0) FROM groq_usage").fetchone()[0]
            if intent == 'pool':
                plan = learning.plan_for(course, 1, 'course')
                count = groq_pool.refresh_pool(course, 1, 'course', locale, plan, 0)
                with transaction() as db:
                    origin = next((learning.select_exercise(db, course, 1, 'course', skill, operations, set(), set(), locale)['source']
                                   for skill, operations in learning.lesson_slots(plan, 1)
                                   if db.execute('SELECT 1 FROM pool WHERE course=? AND skill=?', (course, skill)).fetchone()), None)
                body = {'source': 'groq_validated' if origin == 'groq_validated' else 'local', 'saved': count}
                status = None
            else:
                response = browser.post(f"/api/v1/courses/{course}/companion", json={"phase": "guide", "intent": intent,
                    "concept_id": "1.0", "frame": {"step": 0}, "locale": locale})
                status = response.status_code
                body = response.json() if response.is_success else {}
            duration = round(perf_counter() - start, 3)
            with transaction() as db:
                usage = [dict(row) for row in db.execute("SELECT status,reason,input_tokens,output_tokens,total_tokens,accepted,rejected FROM groq_usage WHERE id>? ORDER BY id", (latest,))]
            rows.append({"course": course, "locale": locale, "intent": intent, "strategy": body.get("strategy"),
                "action": (body.get("action") or {}).get("kind"), "origin": body.get("source"), "http": status,
                "elapsed_s": duration, "usage": usage})
            if intent == 'pool':
                rows[-1]['saved'] = body['saved']
            report_path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
            if status not in {None, 200} or any(item["status"] in {"401", "403", "429", "connection", "timeout"} for item in usage):
                break
            if len(rows) >= 2 and all(row["origin"] != "groq_validated" for row in rows[-2:]):
                break
    print(json.dumps(rows, indent=2))


def serve():
    import uvicorn
    from starlette.responses import PlainTextResponse

    target = app
    if adult:
        key_path = CACHE / "adult-access.txt"
        if not key_path.exists():
            key_path.write_text(secrets.token_urlsafe(24), encoding="utf-8")
        credential = b"Basic " + b64encode(b"demo:" + key_path.read_bytes().strip())

        async def guarded(scope, receive, send):
            if scope["type"] == "http" and not compare_digest(dict(scope["headers"]).get(b"authorization", b""), credential):
                await PlainTextResponse("Accès réservé à la démonstration adulte fictive.", status_code=401,
                                        headers={"WWW-Authenticate": 'Basic realm="LaMatho demo"', "Cache-Control": "no-store"})(scope, receive, send)
                return
            await app(scope, receive, send)

        target = guarded
    uvicorn.run(target, host="127.0.0.1", port=port, access_log=False)


if args.mode == "matrix":
    matrix()
else:
    serve()
