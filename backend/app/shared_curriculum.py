"""Author reusable teaching material independently of learner requests."""
import asyncio
import logging
import time

from groq import GroqError
from starlette.concurrency import run_in_threadpool

from . import groq_meter, groq_pool, learning, settings
from .content import COURSES
from .db import transaction

SUPPORT = ("step", "reason", "model")
EXAMPLES = ("compact", "balanced", "varied")
REFRESH_AFTER = 86400
EXERCISE_INTERVAL = 1800
logger = logging.getLogger("lamatho.curriculum")


def initialize():
    with transaction(write=True) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS shared_curriculum (
            course TEXT PRIMARY KEY, support TEXT NOT NULL, example TEXT NOT NULL, updated INTEGER NOT NULL
        )""")


def strategy(course):
    with transaction() as db:
        row = db.execute("SELECT support,example FROM shared_curriculum WHERE course=?", (course,)).fetchone()
    if row and row["support"] in SUPPORT and row["example"] in EXAMPLES:
        return row["support"], EXAMPLES.index(row["example"])
    return None


def author_world(world, courses, now):
    with transaction() as db:
        fresh = {row[0] for row in db.execute("SELECT course FROM shared_curriculum WHERE updated>?", (now - REFRESH_AFTER,))}
    if fresh.issuperset(courses) or not groq_pool.reserve(f"curriculum/{world}", 900):
        return
    choice = groq_pool.closed({"support": groq_pool.enum(SUPPORT), "example": groq_pool.enum(EXAMPLES)})
    schema = groq_pool.closed({course: choice for course in courses})
    topics = {course: COURSES[course]["title"]["en"] for course in courses}
    instructions = (
        "Set reusable defaults for these public primary-school maths topics. Choose teaching support: step "
        "starts with a small calculation or observation, reason starts with the meaning, model starts with "
        "a visual representation. Select compact, balanced or varied examples as appropriate. "
        "Use the same preference for any learner; no names, prose, answers or learner information."
    )
    try:
        result = groq_pool.structured_call("curriculum_support", schema, instructions, {"topics": topics}, 700)
    except (GroqError, ValueError, TypeError, KeyError, IndexError) as exc:
        reason = str(exc) if isinstance(exc, groq_meter.BudgetExhausted) else type(exc).__name__
        groq_meter.fallback("curriculum_support", reason)
        logger.info("Shared curriculum unavailable (%s)", type(exc).__name__)
        return
    with transaction(write=True) as db:
        db.executemany("""INSERT INTO shared_curriculum VALUES (?,?,?,?)
            ON CONFLICT(course) DO UPDATE SET support=excluded.support,example=excluded.example,updated=excluded.updated""",
                       [(course, preset["support"], preset["example"], now) for course, preset in result.items()])
    groq_meter.validated(result, len(result))
    logger.info("Shared curriculum validated: %s topics", len(result))


def refresh(now):
    """Publish shared content on a clock, with inputs drawn only from the catalogue."""
    with settings.shared_authoring():
        for world in ("N", "G", "M"):
            courses = tuple(course for course in sorted(COURSES) if course.startswith(world))
            if courses:
                author_world(world, courses, now)
        slots = [(course, level, "course") for level in (1, 2, 3) for course in sorted(COURSES)]
        slots += [(course, 1, "bonus") for course in sorted(COURSES)]
        if slots:
            tick = now // EXERCISE_INTERVAL
            if groq_pool.reserve("curriculum/exercise-tick", EXERCISE_INTERVAL):
                course, level, kind = slots[tick % len(slots)]
                groq_pool.refresh_pool(course, level, kind, "fr", learning.plan_for(course, level, kind), EXERCISE_INTERVAL)


async def run():
    while True:
        try:
            await run_in_threadpool(refresh, int(time.time()))
        except Exception:
            # Do not stop the app or log provider exception contents.
            logger.error("Shared curriculum refresh failed")
        await asyncio.sleep(60)
