import json
from collections import Counter

from .settings import PACK3_DEMO, PACK15_DEMO, ROOT

SOURCE = ROOT / "content"
CATALOG = json.loads((SOURCE / "catalog.json").read_text(encoding="utf-8"))
NUMERIA = json.loads((SOURCE / "numeria-pack3.json").read_text(encoding="utf-8"))
EXTENDED_COURSES = {'G02', 'G03', 'G04', 'G05', 'M02', 'M03', 'M04', 'M05'}
for entry in CATALOG["courses"]:
    entry["prerequisites"] = []
    if entry['status'] == 'draft' and ((PACK3_DEMO or PACK15_DEMO) and entry['id'] in NUMERIA
                                       or PACK15_DEMO and entry['id'] in EXTENDED_COURSES):
        entry.update(status="reference", file=f"courses/{entry['id']}.json")
ENTRIES = {entry["id"]: entry for entry in CATALOG["courses"]}
COURSES = {
    entry["id"]: json.loads((SOURCE / entry["file"]).read_text(encoding="utf-8"))
    for entry in ENTRIES.values() if entry["status"] != "draft"
}
REWARDS = {item["bonus"]["reward_id"]: item["bonus"]["reward_name"] for item in COURSES.values()}


def tr(fr, en, ar):
    return {"fr": fr, "en": en, "ar": ar}


def course_summary(course):
    guide = NUMERIA.get(course["id"])
    public_guide = {"guide": {key: value for key, value in guide["guide"].items() if key not in {"correct", "explain"}},
                    "manipulation": {"initial": guide["manipulation"]["initial"]}} if guide else {}
    return {
        **{key: course[key] for key in ("id", "world_id", "title", "duration_minutes", "objectives", "skills", "intro", "examples")},
        "levels": [{k: item[k] for k in ("level", "label")} for item in course["levels"]],
        "bonus": {k: v for k, v in course["bonus"].items() if k != "exercises"},
        **public_guide,
    }


def essential(course):
    return [skill["id"] for skill in course["skills"] if skill["essential"]]


def lesson_skills(course, level, kind):
    if kind == "bonus":
        return [exercise["skill_id"] for exercise in course["bonus"]["exercises"]]
    reference = course["levels"][level - 1]["exercises"]
    active = [skill["id"] for skill in course["skills"]]
    counts = Counter(e["skill_id"] for e in reference)
    return (active + sorted(active, key=lambda skill: -counts[skill]) * 5)[:5]
