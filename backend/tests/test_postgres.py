import os
import secrets
import time
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import conninfo, sql

from backend.app import groq_meter, groq_metrics, groq_pool, learning, premium, settings, team
from backend.app.db import DatabaseUnavailable, close, initialize, transaction
from backend.app.main import COOKIE, app

ORIGIN = "https://team.test"
API = "/api/v1"
COURSES = ("N01", "N02", "N03", "N04", "N05", "G01", "M01")


@pytest.fixture
def postgres_demo(monkeypatch, tmp_path):
    url = os.getenv("LAMATHO_TEST_POSTGRES_URL")
    if not url:
        pytest.skip("Set LAMATHO_TEST_POSTGRES_URL for the disposable PostgreSQL instance")
    config = conninfo.conninfo_to_dict(url)
    assert config.get("host") in {"127.0.0.1", "::1"} and config.get("dbname") == "lamatho_test"
    assert not {"hostaddr", "service", "servicefile"}.intersection(config)
    name = "lamatho_test_" + secrets.token_hex(6)
    with psycopg.connect(url, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {} TEMPLATE template0").format(sql.Identifier(name)))
        tokens = {f"member{i}": secrets.token_urlsafe(32) for i in range(4)}
        monkeypatch.setattr(settings, "TEAM_ACCESS", {name: team.digest(token) for name, token in tokens.items()})
        monkeypatch.setattr(settings, "CLOUD", True)
        monkeypatch.setattr(settings, "SECURE", True)
        monkeypatch.setattr(settings, "ORIGINS", {ORIGIN})
        monkeypatch.setattr(settings, "DATABASE_URL", conninfo.make_conninfo(url, dbname=name))
        monkeypatch.setattr(settings, "DB_PATH", tmp_path / "should-not-exist.sqlite3")
        monkeypatch.setattr(settings, "GROQ_BUDGET_DB", None)
        monkeypatch.setattr(settings, "GROQ_ALLOWED", False)
        monkeypatch.setattr(settings, "MODE", "local_demo")
        monkeypatch.setattr(groq_pool, "Groq", lambda **_: pytest.fail("Unexpected Groq call"))
        try:
            yield tokens
            assert not settings.DB_PATH.exists()
        finally:
            close()
            admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


def authorization(member, token):
    return "Basic " + b64encode(f"{member}:{token}".encode()).decode()


def request(client, method, path, status=200, **kwargs):
    result = client.request(method, API + path, **kwargs)
    assert result.status_code == status, result.text
    assert "no-store" in result.headers["cache-control"]
    return result


def solve(client, course, level=1, *, locale="fr", bonus=False):
    path = f"/courses/{course}/pedagogy"
    prepared = request(client, "GET", f"{path}/{level}").json()
    for concept in prepared["bonus_required" if bonus else "required"]:
        practice = premium.card(course, concept)[2]
        answer = premium.stable_exercise(practice, level)["answer"]
        assert request(client, "POST", f"{path}/{concept}/check", json={"response": answer}).json()["correct"]
    route = f"/bonus/{course}/start" if bonus else "/learning/sessions"
    body = {"locale": locale} if bonus else {"course_id": course, "level": level, "locale": locale}
    created = request(client, "POST", route, 201, json=body).json()
    session_id = created["session_id"]
    path = f"/learning/sessions/{session_id}"
    with transaction() as db:
        queue = learning.load(db, client.user_id, session_id)["queue"]
    for index, item in enumerate(queue):
        exercise = item["exercise"]
        current = request(client, "GET", path + "/next").json()["exercise"]
        assert current["exercise_id"] == exercise["exercise_id"] and "answer" not in current
        answer = {"client_attempt_id": str(index), "exercise_id": exercise["exercise_id"], "response": exercise["answer"]}
        assert request(client, "POST", path + "/attempts", json=answer).json()["correct"]
    result = request(client, "POST", path + "/finish").json()
    assert result["completed"]
    assert request(client, "POST", path + "/finish").json() == result
    return result


def test_postgres_course_progress_and_sessions_survive_restart(postgres_demo):
    tokens = postgres_demo
    auth = authorization("member0", tokens["member0"])
    headers = {"authorization": auth, "origin": ORIGIN}
    credentials = {"pseudonym": "Fictif42", "password": "fiction-42-demo"}
    with TestClient(app, base_url=ORIGIN, headers=headers) as client:
        guest = request(client, "POST", "/auth/guest", 201).json()
        registered = request(client, "POST", "/auth/register", 201, json=credentials)
        client.user_id = registered.json()["user_id"]
        assert client.user_id == guest["user_id"]
        assert {"secure", "httponly", "samesite=lax"} <= {part.strip() for part in registered.headers["set-cookie"].lower().split(";")}
        request(client, "POST", "/auth/register", 409, json=credentials)
        cookie = client.cookies.get(COOKIE)
        for course, locale in zip(COURSES, ("fr", "en", "ar", "fr", "en", "ar", "fr")):
            assert solve(client, course, locale=locale)["xp_awarded"] == 20
        for level in (2, 3):
            assert solve(client, "N01", level)["xp_awarded"] == 20 * level
        assert solve(client, "N01", 3, bonus=True)["new_reward_ids"] == ["reward_n01"]
        expected = request(client, "GET", "/progress").json()
        assert expected["xp"] == 275
        with transaction() as db:
            assert db.execute("SELECT password FROM users WHERE id=?", (client.user_id,)).fetchone()[0].startswith("$argon2id$")
            assert db.execute("SELECT count(*) FROM auth_sessions WHERE token_hash=?", (cookie,)).fetchone()[0] == 0
            versions = "SELECT count(*) FROM lamatho_schema_version"
            assert db.execute(versions).fetchone()[0] == 1

    with TestClient(app, base_url=ORIGIN, headers=headers) as restarted:
        restarted.cookies.set(COOKIE, cookie)
        assert request(restarted, "GET", "/me").json()["pseudonym"] == credentials["pseudonym"]
        assert request(restarted, "GET", "/progress").json() == expected
        request(restarted, "GET", "/me", 401, headers={"authorization": authorization("member1", tokens["member1"])})
        request(restarted, "POST", "/auth/logout")
        restarted.cookies.set(COOKIE, cookie)
        request(restarted, "GET", "/me", 401)
        request(restarted, "POST", "/auth/login", json=credentials)
        assert request(restarted, "GET", "/progress").json() == expected
        with transaction() as db:
            assert db.execute(versions).fetchone()[0] == 1


def test_postgres_quota_concurrency_and_validated_pool(postgres_demo, monkeypatch):
    initialize()
    premium.load()
    monkeypatch.setattr(settings, "GROQ_DAILY_LIMIT", 3)
    monkeypatch.setattr(settings, "GROQ_DAILY_TOKEN_LIMIT", 1500)

    def reserve(_):
        try:
            return groq_meter.admit("exercise_proposals", 500)[0]
        except groq_meter.BudgetExhausted as exc:
            return str(exc)

    with ThreadPoolExecutor(max_workers=8) as threads:
        reservations = list(threads.map(reserve, range(8)))
    tickets = {item for item in reservations if isinstance(item, int)}
    assert len(tickets) == 3 and reservations.count("daily_requests") == 5
    monkeypatch.setattr(settings, "GROQ_DAILY_LIMIT", 4)
    assert reserve(None) == "daily_tokens"

    def proposals(_feature, _schema, _instructions, payload, _output):
        data = {key: {"side_cm": 2 + index % 11} if operation == "perimeter" else {"scene": index % 6}
                for index, (key, operation) in enumerate(payload["slots"].items())}
        return groq_meter.Proposal(data, min(tickets), None)

    monkeypatch.setattr(groq_pool, "structured_call", proposals)
    monkeypatch.setattr(settings, "GROQ_ALLOWED", True)
    plan = learning.plan_for("G01", 1, "course")
    saved = groq_pool.refresh("G01", 1, "course", "fr", plan, cooldown=0)
    assert saved > 0 and groq_pool.refresh("G01", 1, "course", "fr", plan, cooldown=0) == 0
    groq_meter.settle(min(tickets), None, "200", headers={"x-ratelimit-remaining-requests": "5"})
    groq_meter.fallback("exercise_proposals", "fictional_scenario")
    with pytest.raises(RuntimeError, match="rollback"):
        with transaction(write=True) as db:
            db.execute("INSERT INTO users(id,pseudonym) VALUES(?,?)", ("rollback-fixture", "Fictif"))
            raise RuntimeError("rollback")
    close()
    initialize()
    monkeypatch.setattr(settings, "MODE", "adult_demo")
    with transaction() as db:
        assert db.execute("SELECT count(*) FROM pool WHERE provenance=?", ("groq_validated",)).fetchone()[0] == saved
        exercise = learning.select_exercise(db, "G01", 1, "course", "g01_perimeter", {"perimeter"}, set(), set(), "fr")
        assert exercise["source"] == "groq_validated"
        assert db.execute("SELECT count(*) FROM users WHERE id=?", ("rollback-fixture",)).fetchone()[0] == 0
        report = groq_metrics.snapshot(db, groq_meter.utc_day(time.time()))
    assert report["internal_requests"] == 3 and report["internal_tokens_left_after_reservations"] == 0
    assert report["features"][0]["accepted"] == saved
    assert report["fallbacks"][0]["count"] == 1


def test_private_demo_routes_rate_and_rotation(postgres_demo, monkeypatch):
    issued = postgres_demo
    signed = {"authorization": authorization("member0", issued["member0"]), "origin": ORIGIN}
    monkeypatch.setattr(settings, "MODE", "adult_demo")
    with TestClient(app, base_url=ORIGIN) as client:
        assert client.get("/healthz").content == b"" and client.head("/healthz").status_code == 200
        for path in ("/", "/icon.svg", "/world/numeria", "/openapi.json", API + "/health", API + "/catalog"):
            denied = client.get(path)
            assert denied.status_code == 401 and denied.headers["www-authenticate"] == team.CHALLENGE
        request(client, "GET", "/catalog", 401, headers={"authorization": authorization("member0", secrets.token_urlsafe(32))})
        assert client.get("/sw.js", headers=signed).status_code == 404
        request(client, "POST", "/auth/guest", 403, headers=signed | {"origin": "https://foreign.test"})
        request(client, "POST", "/auth/guest", 413, headers=signed, content=b"x" * 8193)
        request(client, "POST", "/auth/guest", 201, headers=signed)
        request(client, "GET", "/me", headers=signed)
        token = secrets.token_urlsafe(32)
        monkeypatch.setitem(settings.TEAM_ACCESS, "member0", team.digest(token))
        request(client, "GET", "/me", 401, headers=signed)
        request(client, "GET", "/me", 401, headers={"authorization": authorization("member0", token)})
        monkeypatch.setattr(team, "API_LIMIT", 2)
        for _ in range(2):
            request(client, "GET", "/catalog", headers={"authorization": authorization("member2", issued["member2"])})
        limited = request(client, "GET", "/catalog", 429, headers={"authorization": authorization("member2", issued["member2"])})
        assert 1 <= int(limited.headers["retry-after"]) <= 300
        request(client, "GET", "/catalog", headers={"authorization": authorization("member3", issued["member3"])})


def test_cloud_never_opens_sqlite_when_postgres_fails(postgres_demo, monkeypatch):
    with psycopg.connect(settings.DATABASE_URL) as db:
        assert db.execute("SELECT 1").fetchone() == (1,)
    if "sslmode=require" in settings.DATABASE_URL:
        with psycopg.connect(settings.DATABASE_URL) as db:
            assert db.execute("SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()").fetchone() == (True,)
    monkeypatch.setattr(settings, "DATABASE_URL", "")
    with pytest.raises(DatabaseUnavailable):
        initialize()
    with pytest.raises(DatabaseUnavailable):
        with transaction():
            pytest.fail("SQLite was opened in cloud mode")
