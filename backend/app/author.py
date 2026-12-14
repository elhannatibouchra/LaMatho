"""Explicit adult CLI for model verification and generic pool generation."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from groq import GroqError

from . import groq_pool, settings, tutor
from .content import COURSES
from .db import initialize, transaction
from .learning import plan_for, start


def verify_renewal(level, locale, courses):
    root = settings.ROOT / ".cache"
    root.mkdir(exist_ok=True)
    original = settings.DB_PATH
    initialize()
    try:
        with TemporaryDirectory(prefix="groq-check-", dir=root) as directory:
            settings.DB_PATH = Path(directory) / "verification.sqlite3"
            initialize()
            with transaction(write=True) as db:
                db.execute("INSERT INTO users(id,pseudonym) VALUES(?,?)", ("verification-adulte", "Fictif"))
                mastered = {course: level - 1 for course in courses} if level > 1 else {}
                db.executemany("INSERT INTO progress(user_id,course,level) VALUES(?,?,?)",
                               [("verification-adulte", course, rank) for course, rank in mastered.items()])
            verified = True
            for course in courses:
                stored = groq_pool.refresh(course, level, "course", locale, plan_for(course, level, "course"), budget_path=original)
                with transaction(write=True) as db:
                    samples = []
                    for _ in range(2):
                        session = start(db, "verification-adulte", course, level, "course", locale)
                        row = db.execute("SELECT payload FROM lessons WHERE id=?", (session["session_id"],)).fetchone()
                        samples.append([item["exercise"] for item in json.loads(row[0])["queue"]])
                hashes = [{exercise["content_hash"] for exercise in items} for items in samples]
                real = sum(exercise["source"] == "groq_validated" for items in samples for exercise in items)
                passed = real == sum(map(len, samples)) and hashes[0].isdisjoint(hashes[1])
                verified &= passed
                print(f"{course} | {stored} propositions stockées, {real} exercices Groq sur {sum(map(len, samples))}. Renouvellement {'vérifié' if passed else 'à confirmer'}.")
            return verified
    finally:
        settings.DB_PATH = original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--course", choices=COURSES)
    parser.add_argument("--locale", choices=("fr", "en", "ar"), default="fr")
    parser.add_argument("--level", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--bonus", action="store_true")
    parser.add_argument("--tutor", action="store_true", help="Generate and cache generic tutoring plans by skill")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verify-renewal", action="store_true", help="Verify two distinct Groq sessions per course using temporary fictional data")
    args = parser.parse_args()
    if args.verify_renewal and settings.DATABASE_URL:
        parser.error("Renewal verification requires a local SQLite budget and temporary SQLite database.")
    if not settings.GROQ_ALLOWED:
        parser.exit(2, "Groq indisponible. Configuration adulte et autorisation explicites requises.\n")
    try:
        if not groq_pool.check_model():
            parser.exit(2, "Modèle absent du compte Groq.\n")
    except GroqError:
        parser.exit(2, "La vérification du compte Groq a échoué.\n")
    if args.check:
        print("Modèle accessible sur le compte Groq.")
        return
    if args.verify_renewal:
        if not verify_renewal(args.level, args.locale, [args.course] if args.course else list(COURSES)):
            parser.exit(3, "Mélange de secours ou renouvellement incomplet. Aucun lot invalide publié.\n")
        return
    if settings.MODE != "authoring":
        parser.exit(2, "La génération via ce script nécessite le mode authoring.\n")
    initialize()
    if args.tutor:
        contexts = list(tutor.author_contexts([args.course] if args.course else COURSES, args.level))
        available = sum(tutor.get_plan(context, generate=True) is not None for context in contexts)
        print(f"Tutor plans ready: {available}/{len(contexts)}")
        if available != len(contexts):
            parser.exit(3, "Some generic tutoring plans are unavailable.\n")
        return
    kind, level = ("bonus", 3) if args.bonus else ("course", args.level)
    for course in [args.course] if args.course else COURSES:
        count = groq_pool.refresh(course, level, kind, args.locale, plan_for(course, level, kind))
        print(f"{course} : {count} nouveaux exercices Groq validés et stockés")


if __name__ == "__main__":
    main()
