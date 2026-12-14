"""Entry point for the Windows task. The app and its existing data stay in place."""

import logging
import argparse
import os
import json
import secrets
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / ".cache" / "agent-validation-v030" / "final"
LOG_DIR = ROOT / ".cache" / "windows-server"
ADULT_LOGIN = "LaMathoDemo"
ADULT_ACCESS = STATE / "native-adult-access.json"


class ServerFormatter(logging.Formatter):
    secret = ""

    def format(self, record):
        message = super().format(record)
        return message.replace(self.secret, "[redacted]") if self.secret else message


def credentials():
    STATE.mkdir(parents=True, exist_ok=True)
    if not ADULT_ACCESS.exists():
        temporary = ADULT_ACCESS.with_suffix(".tmp")
        temporary.write_text(json.dumps({
            "user_id": uuid4().hex, "pseudonym": ADULT_LOGIN, "password": secrets.token_urlsafe(24),
        }, indent=2), encoding="ascii")
        temporary.replace(ADULT_ACCESS)
    return json.loads(ADULT_ACCESS.read_text(encoding="ascii"))


def serve(formatter, port):
    import uvicorn
    from starlette.middleware.trustedhost import TrustedHostMiddleware

    sys.path.insert(0, str(ROOT))
    os.chdir(ROOT)
    database = STATE / "adult.sqlite3"
    shared = port == 8000
    access = None if shared else credentials()
    os.environ.update(
        RENDER="false", DATABASE_URL="", LAMATHO_ENV="local", LAMATHO_MODE="local_demo" if shared else "adult_demo",
        LAMATHO_SHARED_GROQ="1" if shared else "0",
        LAMATHO_ALLOW_GROQ="1", LAMATHO_PACK3_DEMO="1", LAMATHO_PACK15_DEMO="1",
        GROQ_MODEL="openai/gpt-oss-20b", LAMATHO_SECURE_COOKIE="0",
        LAMATHO_DB=str(STATE / "local.sqlite3"), LAMATHO_GROQ_BUDGET_DB=str(database),
        LAMATHO_ADULT_DB="" if shared else str(database),
        LAMATHO_ADULT_USER_ID="" if shared else access["user_id"], LAMATHO_ADULT_LOGIN="" if shared else ADULT_LOGIN,
        LAMATHO_ORIGINS=f"http://localhost:{port},http://127.0.0.1:{port}",
    )
    from backend.app import settings

    formatter.secret = settings.GROQ_KEY
    if not (settings.DIST / "index.html").is_file():
        logging.error("Startup prerequisite missing: built frontend")
        return 1
    from backend.app.db import initialize, transaction
    from backend.app.main import PASSWORDS, app

    if access:
        initialize(database)
        with transaction(write=True, path=database) as db:
            existing = db.execute("SELECT id, password FROM users WHERE normalized=?", (ADULT_LOGIN.casefold(),)).fetchone()
            if existing is None:
                db.execute("INSERT INTO users(id,pseudonym,normalized,password) VALUES(?,?,?,?)",
                           (access["user_id"], ADULT_LOGIN, ADULT_LOGIN.casefold(), PASSWORDS.hash(access["password"])))
                db.execute("INSERT INTO journeys(user_id,step) VALUES(?,0)", (access["user_id"],))
            elif existing["id"] != access["user_id"] or not existing["password"]:
                raise RuntimeError("Dedicated adult account identity mismatch")

    logging.info("Starting localhost:%s pid=%s mode=%s shared_authoring=%s Groq=%s model=%s",
                 port, os.getpid(), settings.MODE, shared,
                 settings.SHARED_GROQ_ENABLED if shared else settings.GROQ_ALLOWED, settings.GROQ_MODEL)
    local_app = TrustedHostMiddleware(app, allowed_hosts=["localhost", "127.0.0.1"])
    server = uvicorn.Server(uvicorn.Config(local_app, host="127.0.0.1", port=port,
                                          proxy_headers=False, access_log=False, log_config=None, log_level=None))
    server.run()
    return 0 if server.started else 1


def main():
    import msvcrt

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", choices=(8000, 8047), type=int, default=8047)
    options = parser.parse_args()
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with (LOG_DIR / "instance.lock").open("a+b") as instance:
        try:
            msvcrt.locking(instance.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return 1
        handler = RotatingFileHandler(LOG_DIR / "server.log", maxBytes=1024 * 1024, backupCount=3, encoding="utf-8")
        formatter = ServerFormatter("%(asctime)s %(levelname)s %(message)s")
        handler.setFormatter(formatter)
        logging.basicConfig(handlers=[handler], level=logging.INFO)
        logging.getLogger("httpx").setLevel(logging.WARNING)
        try:
            return serve(formatter, options.port)
        except Exception as error:
            logging.error("Startup or server failure: %s", type(error).__name__)
            return 1


if __name__ == "__main__":
    sys.exit(main())
