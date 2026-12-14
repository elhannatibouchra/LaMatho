import asyncio
from collections import Counter
from collections.abc import Mapping
from contextlib import asynccontextmanager, suppress
import json
import secrets
import time
from typing import Annotated, Literal
import unicodedata
from uuid import uuid4

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Path, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StringConstraints
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import coach_context, contracts, dialogue, groq_pool, learning, premium, settings, shared_curriculum, team, tutor
from .content import CATALOG, COURSES, ENTRIES, NUMERIA, REWARDS, course_summary
from .db import DatabaseUnavailable, close, initialize, transaction, unique_violation
from .math_engine import ascii_digits, lesson_slots, normalize_response

COOKIE = "lamatho_session"
TTL = 21 * 86400
PASSWORDS = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)
DUMMY_HASH = PASSWORDS.hash(secrets.token_urlsafe(32))
DEFAULT_AVATAR = {"shape": "square", "color": "purple", "accessory_ids": ["cap", "backpack"]}
STARTER_ACCESSORIES = {"cap", "backpack", "glasses", "bow", "scarf", "crown"}
API = "/api/v1"
PROTECTED = {"POST", "PUT", "PATCH", "DELETE"}
ASSET_TYPES = {".webp": "image/webp", ".woff2": "font/woff2", ".webmanifest": "application/manifest+json"}
Id = Annotated[str, StringConstraints(min_length=1, max_length=80)]
CourseId = Annotated[str, StringConstraints(pattern=r"^[NGM]0[1-5]$")]
Locale = Literal["fr", "en", "ar"]
Shape = Literal["circle", "square", "triangle", "rectangle", "hexagon"]
Color = Literal["purple", "gold", "blue", "green", "coral", "teal", "peach", "mint", "lilac", "sky", "honey"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Credentials(Input):
    pseudonym: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=8, max_length=128)


class Avatar(Input):
    shape: Shape
    color: Color
    accessory_ids: list[Id] = Field(max_length=10)
    eyes: Literal["round", "oval", "sparkle", "dots", "happy"] = "round"
    expression: Literal["happy", "thinking", "encouraging", "celebrate", "speaking", "smile", "curious"] = "happy"
    companion: Literal["spark", "prism", "orbit", "comet", "petal"] = "spark"


class JourneyAdvance(Input):
    step: Literal[0, 1, 2, 3]
    locale: Locale | None = None


class GuideState(Input):
    state: dict[str, StrictInt | list[StrictInt]]


class GuideCheck(GuideState):
    choice: str = Field(min_length=1, max_length=30)


class BonusStart(Input):
    locale: Locale


class Start(BonusStart):
    course_id: CourseId
    level: Literal[1, 2, 3]


class Attempt(Input):
    exercise_id: Id
    client_attempt_id: Id
    response: str = Field(min_length=1, max_length=128)


class DiagnosisAnswer(Input):
    diagnosis_id: Id
    choice_id: Id


class CoachRequest(Input):
    exercise_id: Id
    kind: Literal["hint", "explain"]


class CompanionScope(Input):
    phase: Literal["intro", "guide", "manipulation", "review", "play", "result"]
    session_id: Id | None = None


class CompanionFrame(Input):
    step: Annotated[StrictInt, Field(ge=0, le=32)]
    completed: bool = Field(default=False, strict=True)


class CompanionRequest(CompanionScope):
    intent: Literal["hint", "explain", "simple", "example", "another", "why", "question", "practice", "steps", "summary", "step", "prerequisite"]
    exercise_id: Id | None = None
    locale: Locale = "fr"
    concept_id: Annotated[str, StringConstraints(pattern=premium.CONCEPT_ID)] | None = None
    frame: CompanionFrame | None = None


class ConceptCheck(Input):
    response: str = Field(min_length=1, max_length=12)


class CompanionAnswer(CompanionScope):
    exercise_id: Id
    response: str = Field(min_length=1, max_length=12)


@asynccontextmanager
async def lifespan(_app):
    premium.load()
    authoring = None
    try:
        initialize()
        if settings.SHARED_GROQ:
            shared_curriculum.initialize()
        if settings.SHARED_GROQ_ENABLED:
            authoring = asyncio.create_task(shared_curriculum.run())
        yield
    finally:
        if authoring:
            authoring.cancel()
            with suppress(asyncio.CancelledError):
                await authoring
        close()


app = FastAPI(title="LaMatho", version="0.2.2", lifespan=lifespan, docs_url=None, redoc_url=None,
              openapi_url=None if settings.CLOUD else "/openapi.json")


def error(status, code):
    return JSONResponse(
        {"code": code, "message": code.replace("_", " "), "request_id": uuid4().hex},
        status, headers={"Cache-Control": "no-store"},
    )


@app.middleware("http")
async def protect(request: Request, call_next):
    api = request.url.path.startswith("/api/")
    member = None
    if settings.CLOUD and settings.TEAM_AUTH_REQUIRED and not (request.url.path == "/healthz" and request.method in {"GET", "HEAD"}):
        member = team.authenticate(request.headers.get("authorization", ""), settings.TEAM_ACCESS)
        if not member:
            denied = error(401, "team_access_required")
            denied.headers["WWW-Authenticate"] = team.CHALLENGE
            return denied
        request.state.team_member = member
    if api and request.method in PROTECTED:
        if request.headers.get("origin") not in settings.ORIGINS:
            return error(403, "origin_denied")
        length = request.headers.get("content-length")
        if request.headers.get("transfer-encoding") or (length and (not length.isascii() or not length.isdigit() or len(length) > 6 or int(length) > 8192)):
            return error(413, "body_too_large")
    if api and settings.CLOUD:
        address = request.client.host if request.client else "unknown"
        scope = f"team/{member}" if member else f"ip/{address}"
        try:
            allowed = await run_in_threadpool(consume_limit, scope, team.API_LIMIT)
        except DatabaseUnavailable:
            return error(503, "database_unavailable")
        if not allowed:
            limited = error(429, "try_later")
            limited.headers["Retry-After"] = str(300 - int(time.time()) % 300)
            return limited
    adult = api and settings.ADULT_DB and await run_in_threadpool(has_adult_session, request)
    with settings.adult_session(bool(adult)):
        response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Permissions-Policy"] = "camera=(), geolocation=(), microphone=(self), on-device-speech-recognition=(self)"
    if settings.CLOUD:
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    elif api:
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(StarletteHTTPException)
async def http_error(_request, exc):
    code = exc.detail if isinstance(exc.detail, str) and exc.detail.isidentifier() else "request_failed"
    return error(exc.status_code, code)


@app.exception_handler(RequestValidationError)
async def invalid_request(_request, _exc):
    return error(422, "invalid_input")


@app.exception_handler(DatabaseUnavailable)
async def database_unavailable(_request, _exc):
    return error(503, "database_unavailable")


def session_key(request, token):
    return team.session_digest(token, getattr(request.state, "team_member", None), settings.TEAM_ACCESS)


def lookup(db, request):
    token = request.cookies.get(COOKIE)
    if not token or len(token) > 80:
        return None
    return db.execute(
        """SELECT u.* FROM users u JOIN auth_sessions a ON a.user_id=u.id
           WHERE a.token_hash=? AND a.expires>?""", (session_key(request, token), int(time.time()))
    ).fetchone()


def has_adult_session(request):
    if not request.cookies.get(COOKIE):
        return False
    with transaction(path=settings.ADULT_DB) as db:
        row = lookup(db, request)
    return bool(row and row["id"] == settings.ADULT_USER_ID and row["password"])


def user(request: Request):
    with transaction() as db:
        row = lookup(db, request)
    if not row:
        raise HTTPException(401, "login_required")
    return row


User = Annotated[Mapping[str, object], Depends(user)]


def profile(row):
    return {"user_id": row["id"], "pseudonym": row["pseudonym"], "guest": row["password"] is None}


def establish(db, request, response, user_id):
    token = secrets.token_urlsafe(36)
    previous = request.cookies.get(COOKIE, "")
    if previous and len(previous) <= 80:
        db.execute("DELETE FROM auth_sessions WHERE token_hash=?", (session_key(request, previous),))
    now = int(time.time())
    db.execute("DELETE FROM auth_sessions WHERE expires<=?", (now,))
    db.execute("INSERT INTO auth_sessions VALUES(?,?,?)", (session_key(request, token), user_id, now + TTL))
    response.set_cookie(COOKIE, token, max_age=TTL, httponly=True, secure=settings.SECURE, samesite="lax", path="/")


def revoke_other_session(request, database):
    if not settings.ADULT_DB:
        return
    token = request.cookies.get(COOKIE, "")
    if not token or len(token) > 80:
        return
    other = settings.DB_PATH if database == settings.ADULT_DB else settings.ADULT_DB
    with transaction(write=True, path=other) as db:
        db.execute("DELETE FROM auth_sessions WHERE token_hash=?", (session_key(request, token),))


def consume_limit(scope, limit, path=None):
    bucket = int(time.time()) // 300
    key = team.digest(scope)
    with transaction(write=True, path=path) as db:
        db.execute("DELETE FROM auth_limit WHERE bucket<?", (bucket - 2,))
        count = db.execute(
            """INSERT INTO auth_limit VALUES(?,?,1) ON CONFLICT(client,bucket)
               DO UPDATE SET count=auth_limit.count+1 RETURNING count""", (key, bucket)
        ).fetchone()[0]
    return count <= limit


def auth_rate(request, action, limit):
    address = request.client.host if request.client else "local"
    member = getattr(request.state, "team_member", None)
    scope = f"team/{member}/{action}" if member else f"{address}/{action}"
    if not consume_limit(scope, limit, settings.DB_PATH if settings.ADULT_DB else None):
        raise HTTPException(429, "try_later")


def name(value):
    text = ascii_digits(unicodedata.normalize("NFKC", value).strip())
    if not 3 <= len(text) <= 32 or not all(ch.isalnum() or ch in "_-" for ch in text):
        raise HTTPException(422, "invalid_pseudonym")
    return text, text.casefold()


@app.api_route("/healthz", methods=["GET", "HEAD"], include_in_schema=False)
def liveness():
    return Response(status_code=200, headers={"Cache-Control": "no-store"})


@app.get(f"{API}/health", operation_id="health")
def health() -> contracts.Health:
    mode = settings.effective_mode()
    degraded = mode != "local_demo" and (not settings.groq_allowed() or groq_pool.status() == "fallback")
    configured = settings.SHARED_GROQ_ENABLED if settings.SHARED_GROQ else (
        settings.GROQ_CONFIGURED and (not settings.ADULT_DB or mode == "adult_demo")
    )
    return {"status": "degraded" if degraded else "ok", "mode": mode, "groq_configured": configured}


@app.get(f"{API}/catalog", operation_id="catalog")
def catalog() -> contracts.Catalog:
    return {"worlds": CATALOG["worlds"], "courses": [{k: v for k, v in item.items() if k != "file"} for item in ENTRIES.values()]}


@app.get(f"{API}/courses/{{course_id}}")
def course_details(course_id: CourseId):
    if course_id not in COURSES:
        raise HTTPException(404, "course_unavailable")
    public = course_summary(COURSES[course_id])
    if course_id in premium.COURSE_IDS:
        public["detailed_lesson"] = True
        public["lesson_format"] = premium.VERSION
    return public


@app.get(f"{API}/courses/{{course_id}}/pedagogy/{{level}}")
def pedagogy_lesson(course_id: CourseId, level: Annotated[int, Path(ge=1, le=3)], actor: User):
    if course_id not in premium.COURSE_IDS:
        raise HTTPException(404, "course_unavailable")
    with transaction() as db:
        learning.check_access(db, actor["id"], course_id, 1, "course")
        required, checked = learning.lesson_preparation(db, actor["id"], course_id, level, "course")
        bonus, bonus_checked = learning.lesson_preparation(db, actor["id"], course_id, 3, "bonus")
    return {**premium.public_lesson(course_id, level), "required": sorted(required), "checked": sorted(checked),
            "bonus_required": sorted(bonus), "bonus_checked": sorted(bonus_checked)}


@app.post(f"{API}/courses/{{course_id}}/pedagogy/{{concept_id}}/check")
def pedagogy_check(course_id: CourseId, concept_id: Annotated[str, Path(pattern=premium.CONCEPT_ID)],
                   body: ConceptCheck, actor: User):
    with transaction(write=True) as db:
        learning.check_access(db, actor["id"], course_id, 1, "course")
        try:
            result = premium.check_lesson(course_id, concept_id, normalize_response(body.response))
        except ValueError:
            raise HTTPException(422, "invalid_answer") from None
        if result is None:
            raise HTTPException(404, "course_unavailable")
        if result["correct"]:
            db.execute("INSERT INTO premium_checks VALUES(?,?,?,?) ON CONFLICT DO NOTHING",
                       (actor["id"], course_id, premium.VERSION, concept_id))
    return result


@app.post(f"{API}/auth/guest", status_code=201, operation_id="guest")
def guest(request: Request, response: Response) -> contracts.Player:
    with transaction() as db:
        existing = lookup(db, request)
    if existing:
        return profile(existing)
    auth_rate(request, "guest", 60)
    user_id = uuid4().hex
    with transaction(write=True) as db:
        db.execute("INSERT INTO users(id,pseudonym) VALUES(?,?)", (user_id, "Voyageur"))
        db.execute("INSERT INTO journeys(user_id,step) VALUES(?,0)", (user_id,))
        establish(db, request, response, user_id)
    return {"user_id": user_id, "pseudonym": "Voyageur", "guest": True}


@app.post(f"{API}/auth/register", status_code=201, operation_id="register")
def register(body: Credentials, request: Request, response: Response) -> contracts.Player:
    auth_rate(request, "register", 10)
    pseudonym, normalized = name(body.pseudonym)
    if settings.ADULT_DB and normalized == settings.ADULT_LOGIN:
        raise HTTPException(409, "pseudonym_unavailable")
    database = settings.DB_PATH if settings.ADULT_DB else None
    password = PASSWORDS.hash(body.password)
    try:
        with transaction(write=True, path=database) as db:
            existing = lookup(db, request)
            user_id = existing["id"] if existing and existing["password"] is None else uuid4().hex
            if existing and user_id == existing["id"]:
                db.execute("UPDATE users SET pseudonym=?,normalized=?,password=? WHERE id=?", (pseudonym, normalized, password, user_id))
            else:
                db.execute("INSERT INTO users VALUES(?,?,?,?)", (user_id, pseudonym, normalized, password))
                db.execute("INSERT INTO journeys(user_id,step) VALUES(?,0)", (user_id,))
            establish(db, request, response, user_id)
    except Exception as exc:
        if not unique_violation(exc):
            raise
        raise HTTPException(409, "pseudonym_unavailable") from None
    revoke_other_session(request, database)
    return {"user_id": user_id, "pseudonym": pseudonym, "guest": False}


@app.post(f"{API}/auth/login", operation_id="login")
def login(body: Credentials, request: Request, response: Response) -> contracts.Player:
    auth_rate(request, "login", 12)
    _, normalized = name(body.pseudonym)
    adult = settings.ADULT_DB and normalized == settings.ADULT_LOGIN
    database = (settings.ADULT_DB if adult else settings.DB_PATH) if settings.ADULT_DB else None
    with transaction(path=database) as db:
        row = db.execute("SELECT * FROM users WHERE normalized=?", (normalized,)).fetchone()
    if adult and (not row or row["id"] != settings.ADULT_USER_ID or not row["password"]):
        row = None
    try:
        PASSWORDS.verify(row["password"] if row else DUMMY_HASH, body.password)
    except VerificationError:
        raise HTTPException(401, "invalid_credentials") from None
    if not row:
        raise HTTPException(401, "invalid_credentials")
    with transaction(write=True, path=database) as db:
        establish(db, request, response, row["id"])
    revoke_other_session(request, database)
    return profile(row)


@app.post(f"{API}/auth/logout", operation_id="logout")
def logout(request: Request, response: Response, _user: User) -> contracts.Ack:
    with transaction(write=True) as db:
        db.execute("DELETE FROM auth_sessions WHERE token_hash=?", (session_key(request, request.cookies[COOKIE]),))
    response.delete_cookie(COOKIE, path="/", secure=settings.SECURE, httponly=True, samesite="lax")
    return {"ok": True}


@app.get(f"{API}/me", operation_id="me")
def me(actor: User) -> contracts.Player:
    return profile(actor)


@app.get(f"{API}/progress", operation_id="progress")
def progress(actor: User) -> contracts.Progress:
    uid = actor["id"]
    with transaction() as db:
        records = {row["course"]: row for row in db.execute("SELECT * FROM progress WHERE user_id=?", (uid,))}
        rewards = [row["reward"] for row in db.execute("SELECT reward FROM rewards WHERE user_id=? ORDER BY reward", (uid,))]
        xp = db.execute("SELECT coalesce(sum(amount),0) FROM xp WHERE user_id=?", (uid,)).fetchone()[0]
    courses = []
    for entry in ENTRIES.values():
        course = entry["id"]
        record = records.get(course)
        mastered = record["level"] if record else 0
        locked = course not in COURSES
        status = "locked" if locked else "completed" if mastered == 3 else "in_progress" if record else "available"
        courses.append({"course_id": course, "level": max(1, mastered), "status": status, "mastery": record["mastery"] if record else 0})
    return {"xp": xp, "courses": courses, "reward_ids": rewards}


@app.get(f"{API}/profile/details")
def profile_details(actor: User):
    with transaction() as db:
        levels = {row["course"]: row["level"] for row in db.execute("SELECT course,level FROM progress WHERE user_id=?", (actor["id"],))}
        guides = [row["course"] for row in db.execute("SELECT course FROM lesson_guides WHERE user_id=?", (actor["id"],))]
    return {"mastered_levels": levels, "reward_names": REWARDS, "completed_guides": guides}


@app.get(f"{API}/journey")
def journey(actor: User):
    with transaction() as db:
        return dict(db.execute("SELECT step,locale FROM journeys WHERE user_id=?", (actor["id"],)).fetchone())


@app.post(f"{API}/journey")
def advance_journey(body: JourneyAdvance, actor: User):
    if (body.step == 0) != (body.locale is not None):
        raise HTTPException(422, "invalid_input")
    with transaction(write=True) as db:
        row = db.execute("SELECT step,locale FROM journeys WHERE user_id=?", (actor["id"],)).fetchone()
        if body.step > row["step"]:
            raise HTTPException(409, "journey_step")
        if body.step == row["step"]:
            db.execute("UPDATE journeys SET step=step+1,locale=coalesce(?,locale) WHERE user_id=?", (body.locale, actor["id"]))
        return dict(db.execute("SELECT step,locale FROM journeys WHERE user_id=?", (actor["id"],)).fetchone())


@app.post(f"{API}/courses/{{course_id}}/guide")
def complete_guide(course_id: CourseId, actor: User, body: GuideCheck | None = None) -> contracts.Ack:
    if course_id not in COURSES:
        raise HTTPException(404, "course_unavailable")
    with transaction(write=True) as db:
        if course_id in NUMERIA:
            learning.check_access(db, actor["id"], course_id, 1, "course")
            if body is None or not verify_guide(course_id, body)["correct"]:
                raise HTTPException(422, "invalid_answer")
        db.execute("INSERT INTO lesson_guides VALUES(?,?) ON CONFLICT DO NOTHING", (actor["id"], course_id))
    return {"ok": True}


def verify_guide(course_id, body):
    data = NUMERIA[course_id]
    guide = data["guide"]
    if body.choice not in guide["options"] or body.state != data["manipulation"]["success"]:
        raise HTTPException(422, "invalid_answer")
    correct = body.choice == guide["correct"]
    return {"correct": correct, "explanation": guide["explain"] if correct else guide["see"]}


@app.post(f"{API}/courses/{{course_id}}/guide/activity")
def check_activity(course_id: CourseId, body: GuideState, actor: User):
    if course_id not in COURSES or course_id not in NUMERIA:
        raise HTTPException(404, "course_unavailable")
    with transaction() as db:
        learning.check_access(db, actor["id"], course_id, 1, "course")
    return {"correct": body.state == NUMERIA[course_id]["manipulation"]["success"]}


@app.post(f"{API}/courses/{{course_id}}/guide/check")
def check_guide(course_id: CourseId, body: GuideCheck, actor: User):
    if course_id not in COURSES or course_id not in NUMERIA:
        raise HTTPException(404, "course_unavailable")
    with transaction() as db:
        learning.check_access(db, actor["id"], course_id, 1, "course")
    return verify_guide(course_id, body)


def companion_activity(db, actor, course_id, body):
    if course_id not in COURSES:
        raise HTTPException(404, "course_unavailable")
    if body.phase in {"play", "result"}:
        if not body.session_id:
            raise HTTPException(422, "invalid_answer")
        lesson = learning.load(db, actor["id"], body.session_id)
        if lesson["info"]["course_id"] != course_id or (body.phase == "result" and not lesson["result"]):
            raise HTTPException(409, "no_pending_exercise")
        return f"{course_id}/lesson/{body.session_id}", lesson, lesson["info"]["level"]
    if body.session_id:
        raise HTTPException(422, "invalid_answer")
    scope = "review" if body.phase == "review" else "guide"
    return f"{course_id}/{scope}", None, max(1, learning.mastered_level(db, actor["id"], course_id))


@app.post(f"{API}/courses/{{course_id}}/companion")
def companion(course_id: CourseId, body: CompanionRequest, actor: User) -> contracts.CompanionTurn:
    user = actor["id"]
    with transaction(write=True) as db:
        scope, lesson, level = companion_activity(db, actor, course_id, body)
        if body.frame is not None and body.concept_id is None:
            raise HTTPException(422, "invalid_answer")
        exchange = dialogue.load(db, user, scope)
        item = learning.current(lesson) if lesson and body.phase == "play" and not lesson["diagnosis"] else None
        exercise = item["exercise"] if item else None
        if body.concept_id:
            if lesson or body.phase not in {"intro", "guide", "manipulation", "review"}:
                raise HTTPException(409, "no_pending_exercise")
            level = int(body.concept_id[0])
            examples = premium.card(course_id, body.concept_id)
            if not examples:
                raise HTTPException(404, "course_unavailable")
            exercise = premium.stable_exercise(examples[1], level)
        if body.exercise_id and lesson and (not item or item["exercise"]["exercise_id"] != body.exercise_id):
            slot = next((slot for slot in lesson["queue"] if slot["exercise"]["exercise_id"] == body.exercise_id), None)
            if slot is None:
                raise HTTPException(409, "no_pending_exercise")
            exercise = slot["exercise"]
            item = None
        context = dialogue.make_context(db, user, course_id, body.intent, body.phase, level, exchange["history"],
                                        exercise, lesson, body.locale, visited=exchange.get("visited", []))
        if body.concept_id:
            context["concept_id"] = body.concept_id
        if body.frame is not None:
            context["scene"] = coach_context.scene(course_id, body.concept_id, examples, body.frame.step, body.frame.completed)
        context["practice"] = exchange.get("practice", [])
        context["hint_count"] = item.get("hint_count", 0) if item else 0
        if item and body.intent in dialogue.HELP:
            item["assisted"] = True
            if body.intent == "hint":
                item["hint_count"] = min(context["hint_count"] + 1, 3)
            learning.save(db, lesson)
    result, entry, question = dialogue.intervention(context, exchange["history"], exercise)
    with transaction(write=True) as db:
        state = dialogue.load(db, user, scope)
        if state["turn"] != exchange["turn"]:
            raise HTTPException(409, "companion_changed")
        state["turn"] += 1
        if entry:
            state["history"] = [*state["history"], entry][-256:]
        if body.concept_id:
            state["visited"] = [*(key for key in state.get("visited", []) if key != body.concept_id), body.concept_id][-32:]
        state["question"] = question
        dialogue.save(db, user, scope, state)
    return result


@app.post(f"{API}/courses/{{course_id}}/companion/answer")
def companion_answer(course_id: CourseId, body: CompanionAnswer, actor: User):
    with transaction(write=True) as db:
        scope, _, _ = companion_activity(db, actor, course_id, body)
        state = dialogue.load(db, actor["id"], scope)
        question = state.get("question") or {}
        skill = question["points"][question["index"]]["question"]["skill_id"] if (
            "points" in question and question["index"] < len(question["points"])
        ) else question.get("skill_id")
        result = dialogue.answer(state, body.exercise_id, body.response)
        state["practice"] = [*state.get("practice", []), {"skill": skill, "correct": result["correct"]}][-6:]
        state["turn"] += 1
        dialogue.save(db, actor["id"], scope, state)
    return result


@app.get(f"{API}/avatar", response_model=Avatar)
def avatar(actor: User):
    with transaction() as db:
        row = db.execute("SELECT payload FROM avatars WHERE user_id=?", (actor["id"],)).fetchone()
    return json.loads(row[0]) if row else DEFAULT_AVATAR


@app.put(f"{API}/avatar", response_model=Avatar, operation_id="avatar")
def set_avatar(body: Avatar, actor: User):
    uid = actor["id"]
    with transaction(write=True) as db:
        owned = {row[0] for row in db.execute("SELECT reward FROM rewards WHERE user_id=?", (uid,))}
        if not set(body.accessory_ids) <= (owned | STARTER_ACCESSORIES):
            raise HTTPException(403, "reward_locked")
        body.accessory_ids = list(dict.fromkeys(body.accessory_ids))
        db.execute("INSERT INTO avatars VALUES(?,?) ON CONFLICT(user_id) DO UPDATE SET payload=excluded.payload", (uid, body.model_dump_json()))
    return body


def start(uid, course_id, level, kind, locale, background):
    with transaction() as db:
        learning.check_access(db, uid, course_id, level, kind)
        recent = learning.recent_hashes(db, uid, course_id)
    if settings.effective_mode() == "adult_demo" and settings.groq_allowed():
        plan = learning.plan_for(course_id, level, kind)
        available = groq_pool.count_available(course_id, level, kind, recent)
        needed = Counter(lesson_slots(plan, level))
        buffers = [sum(available[skill, variant] for variant in variants) - count for (skill, variants), count in needed.items()]
        if min(buffers) < 0:
            groq_pool.refresh(course_id, level, kind, locale, plan)
        else:
            low = min(buffers) < settings.POOL_THRESHOLD
            background.add_task(groq_pool.refresh, course_id, level, kind, locale, plan, 30 if low else 120)
    with transaction(write=True) as db:
        return learning.start(db, uid, course_id, level, kind, locale)


@app.post(f"{API}/learning/sessions", status_code=201, operation_id="start")
def start_lesson(body: Start, actor: User, background: BackgroundTasks) -> contracts.Session:
    return start(actor["id"], body.course_id, body.level, "course", body.locale, background)


@app.post(f"{API}/bonus/{{course_id}}/start", status_code=201, operation_id="bonus")
def start_bonus(course_id: CourseId, body: BonusStart, actor: User, background: BackgroundTasks) -> contracts.Session:
    return start(actor["id"], course_id, 3, "bonus", body.locale, background)


SessionId = Annotated[str, Path(min_length=1, max_length=80)]


@app.get(f"{API}/learning/sessions/{{session_id}}/next", operation_id="next")
def next_exercise(session_id: SessionId, actor: User) -> contracts.Next:
    with transaction() as db:
        return learning.next_item(learning.load(db, actor["id"], session_id))


@app.post(f"{API}/learning/sessions/{{session_id}}/hint")
def show_hint(session_id: SessionId, actor: User):
    with transaction(write=True) as db:
        return learning.hint(db, learning.load(db, actor["id"], session_id))


@app.post(f"{API}/learning/sessions/{{session_id}}/coach")
def coach(session_id: SessionId, body: CoachRequest, actor: User) -> contracts.Coach:
    uid = actor["id"]
    with transaction(write=True) as db:
        state = learning.load(db, uid, session_id)
        fallback, context = learning.prepare_coach(db, state, body.exercise_id, body.kind)
    if not context:
        return fallback
    plan = tutor.get_plan(context, generate=settings.effective_mode() == "adult_demo")
    if not plan:
        return fallback
    with transaction(write=True) as db:
        return learning.attach_coach(db, learning.load(db, uid, session_id), body.exercise_id, plan)


@app.post(f"{API}/learning/sessions/{{session_id}}/attempts", operation_id="attempt")
def check_answer(session_id: SessionId, body: Attempt, actor: User) -> contracts.Feedback:
    with transaction(write=True) as db:
        return learning.attempt(db, learning.load(db, actor["id"], session_id), body, normalize_response(body.response))


@app.post(f"{API}/learning/sessions/{{session_id}}/diagnosis", operation_id="diagnosis")
def answer_diagnosis(session_id: SessionId, body: DiagnosisAnswer, actor: User) -> contracts.DiagnosisResult:
    with transaction(write=True) as db:
        return learning.diagnose(db, learning.load(db, actor["id"], session_id), actor["id"], body)


@app.post(f"{API}/learning/sessions/{{session_id}}/finish", operation_id="finish")
def finish_lesson(session_id: SessionId, actor: User) -> contracts.Finish:
    with transaction(write=True) as db:
        state = learning.load(db, actor["id"], session_id)
        return {**learning.finish(db, state, actor["id"]), "assessment": learning.finish_details(db, state, actor["id"])}


@app.api_route("/{path:path}", methods=["GET", "HEAD"], include_in_schema=False)
def spa(path: str):
    if path.startswith("api/") or (settings.CLOUD and path in {"sw.js", "precache.js"}):
        raise HTTPException(404, "route_missing")
    candidate = (settings.DIST / path).resolve()
    if candidate.is_relative_to(settings.DIST) and candidate.is_file():
        cache = "public, max-age=31536000, immutable" if path.startswith("assets/") else "no-cache"
        return FileResponse(candidate, media_type=ASSET_TYPES.get(candidate.suffix), headers={"Cache-Control": cache})
    index = settings.DIST / "index.html"
    if not index.is_file() or "." in path.rsplit("/", 1)[-1]:
        raise HTTPException(404, "route_missing")
    return FileResponse(index, headers={
        "Cache-Control": "no-cache",
        "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
    })
