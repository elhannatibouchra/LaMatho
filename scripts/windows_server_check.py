"""Check the local task's HTTP service without printing credentials."""

import argparse
import json
import re
import sqlite3

import httpx

from windows_server import ROOT, STATE

ORIGIN = "http://localhost:8000"


def curriculum_status():
    db_path = (STATE / "adult.sqlite3").as_uri() + "?mode=ro"
    with sqlite3.connect(db_path, uri=True) as db:
        calls = db.execute("""SELECT status,total_tokens,accepted,rejected FROM groq_usage
                              WHERE feature='dialogue' ORDER BY id DESC LIMIT 3""").fetchall()
    with sqlite3.connect((STATE / "local.sqlite3").as_uri() + "?mode=ro", uri=True) as db:
        courses = db.execute("SELECT count(*) FROM shared_curriculum").fetchone()[0]
    return {"published_courses": courses, "recent_dialogue_calls": calls}


def check(groq):
    with httpx.Client(base_url=ORIGIN, trust_env=False, timeout=25) as client:
        client.headers["Origin"] = ORIGIN
        health = client.get("/api/v1/health").raise_for_status().json()
        catalog = client.get("/api/v1/catalog").raise_for_status().json()
        page = client.get("/").raise_for_status()
        if "WWW-Authenticate" in page.headers or client.get("/api/v1/me").status_code != 401:
            raise SystemExit("Unexpected public or account access")
        dist = ROOT / "frontend" / "dist"
        assets = re.findall(r'/assets/index-[^"]+\.(?:js|css)', (dist / "index.html").read_text(encoding="utf-8"))
        if len(assets) != 2 or any(asset not in page.text or client.get(asset).raise_for_status().content
                                  != (dist / asset.lstrip("/")).read_bytes() for asset in assets):
            raise SystemExit("The server is not serving the current frontend build")
        if health["mode"] != "local_demo" or len(catalog["courses"]) != 15:
            raise SystemExit("Unexpected mode or course count")
        print(json.dumps({"public_health": health, "courses": len(catalog["courses"]),
                          "native_auth": True, "bundle": "verified"}))
        if groq:
            status = curriculum_status()
            print(json.dumps(status))
            if not health["groq_configured"] or status["published_courses"] != 15:
                raise SystemExit("Shared Groq content is not ready for all courses")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--groq", action="store_true", help="check published Groq content and metering without a provider call")
    try:
        check(parser.parse_args().groq)
    except (OSError, sqlite3.Error, httpx.HTTPError) as error:
        raise SystemExit(f"Local check failed: {type(error).__name__}") from None
