import os
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from dotenv import load_dotenv

from .team import load_access

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / "backend" / ".env")
RENDER = os.getenv("RENDER") == "true"
ENVIRONMENT = os.getenv("LAMATHO_ENV", "cloud" if RENDER else "local")
CLOUD = ENVIRONMENT == "cloud"
if ENVIRONMENT not in {"local", "cloud"} or (RENDER and not CLOUD):
    raise RuntimeError("Invalid LAMATHO_ENV")
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
try:
    database = urlsplit(DATABASE_URL)
    if DATABASE_URL and (database.scheme not in {"postgresql", "postgres"} or not database.hostname):
        raise ValueError
    if CLOUD and (not DATABASE_URL or parse_qs(database.query, keep_blank_values=True).get("sslmode") not in
                  (["require"], ["verify-ca"], ["verify-full"])):
        raise ValueError
except ValueError:
    raise RuntimeError("DATABASE_URL must identify a PostgreSQL server and require TLS in cloud mode") from None

MODE = os.getenv("LAMATHO_MODE", "local_demo")
if MODE not in {"local_demo", "adult_demo", "authoring"} or (CLOUD and MODE == "authoring"):
    raise RuntimeError("Invalid LAMATHO_MODE")
PACK3_DEMO = os.getenv("LAMATHO_PACK3_DEMO") == "1"
PACK15_DEMO = os.getenv('LAMATHO_PACK15_DEMO') == '1'

DB_PATH = Path(os.getenv("LAMATHO_DB", ROOT / "backend" / "lamatho.sqlite3"))
ADULT_DB = Path(os.environ["LAMATHO_ADULT_DB"]) if os.getenv("LAMATHO_ADULT_DB") else None
ADULT_USER_ID = os.getenv("LAMATHO_ADULT_USER_ID")
ADULT_LOGIN = os.getenv("LAMATHO_ADULT_LOGIN", "").casefold()
if bool(ADULT_DB) != bool(ADULT_USER_ID and ADULT_LOGIN) or (
    ADULT_DB and (CLOUD or DATABASE_URL or MODE != "adult_demo" or ADULT_DB.resolve() == DB_PATH.resolve())
):
    raise RuntimeError("Invalid dedicated adult demo configuration")
GROQ_BUDGET_DB = os.getenv("LAMATHO_GROQ_BUDGET_DB") or None
if CLOUD and (GROQ_BUDGET_DB or os.getenv("LAMATHO_DB")):
    raise RuntimeError("Use only DATABASE_URL for cloud storage and its Groq budget")
DIST = ROOT / "frontend" / "dist"
origins = os.getenv("LAMATHO_ORIGINS") or (os.getenv("RENDER_EXTERNAL_URL", "") if CLOUD else
    "http://127.0.0.1:8000,http://localhost:8000,http://127.0.0.1:5173,http://localhost:5173")
ORIGINS = {value.strip().rstrip("/") for value in origins.split(",") if value.strip()}
if CLOUD:
    try:
        for origin in ORIGINS:
            parsed = urlsplit(origin)
            if parsed.scheme != "https" or not parsed.hostname or any(
                (parsed.username, parsed.password, parsed.path, parsed.query, parsed.fragment)
            ):
                raise ValueError
        if not ORIGINS:
            raise ValueError
    except ValueError:
        raise RuntimeError("Cloud mode requires an HTTPS origin in LAMATHO_ORIGINS or RENDER_EXTERNAL_URL") from None
TEAM_AUTH_REQUIRED = os.getenv("LAMATHO_TEAM_AUTH", "1") == "1"

TEAM_ACCESS = (
    load_access(os.getenv("LAMATHO_TEAM_ACCESS", ""))
    if CLOUD and TEAM_AUTH_REQUIRED
    else {}
)
SECURE = CLOUD or os.getenv("LAMATHO_SECURE_COOKIE") == "1"
GROQ_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "").strip()
GROQ_CONFIGURED = bool(GROQ_KEY and GROQ_MODEL)
SHARED_GROQ = os.getenv("LAMATHO_SHARED_GROQ") == "1"
if SHARED_GROQ and (CLOUD or MODE != "local_demo" or DATABASE_URL or GROQ_MODEL != "openai/gpt-oss-20b"):
    raise RuntimeError("Shared Groq authoring requires the local demo and openai/gpt-oss-20b")
GROQ_ALLOWED = GROQ_CONFIGURED and MODE != "local_demo" and os.getenv("LAMATHO_ALLOW_GROQ") == "1"
SHARED_GROQ_ENABLED = SHARED_GROQ and GROQ_CONFIGURED and os.getenv("LAMATHO_ALLOW_GROQ") == "1"
if CLOUD and GROQ_ALLOWED and GROQ_MODEL != "openai/gpt-oss-20b":
    raise RuntimeError("Cloud demo Groq model must be openai/gpt-oss-20b")
POOL_THRESHOLD = int(os.getenv("LAMATHO_POOL_THRESHOLD", "3"))
GROQ_DAILY_LIMIT = min(200, int(os.getenv("LAMATHO_GROQ_DAILY_LIMIT", "200")))
GROQ_CAMPAIGN_LIMIT = int(os.getenv("LAMATHO_GROQ_CAMPAIGN_LIMIT", "0"))
GROQ_DAILY_TOKEN_LIMIT = min(180000, int(os.getenv("LAMATHO_GROQ_DAILY_TOKEN_LIMIT", "180000")))
GROQ_MINUTE_LIMIT = min(30, int(os.getenv("LAMATHO_GROQ_MINUTE_LIMIT", "30")))
GROQ_MINUTE_TOKEN_LIMIT = min(8000, int(os.getenv("LAMATHO_GROQ_MINUTE_TOKEN_LIMIT", "8000")))

_adult_session = ContextVar("adult_demo_session", default=False)
_shared_authoring = ContextVar("shared_authoring", default=False)


@contextmanager
def adult_session(enabled):
    token = _adult_session.set(enabled)
    try:
        yield
    finally:
        _adult_session.reset(token)


def effective_mode():
    return "local_demo" if ADULT_DB and not _adult_session.get() else MODE


def groq_allowed():
    if SHARED_GROQ:
        return SHARED_GROQ_ENABLED and _shared_authoring.get()
    return GROQ_ALLOWED and (not ADULT_DB or _adult_session.get())


@contextmanager
def shared_authoring():
    token = _shared_authoring.set(True)
    try:
        yield
    finally:
        _shared_authoring.reset(token)


def database_path():
    return ADULT_DB if ADULT_DB and _adult_session.get() else DB_PATH
