"""Join a tutoring turn to the validated lesson card and the visible frame."""
from typing import Literal

from fastapi import HTTPException

from . import premium
from .content import tr
from .tutor import joins


PREREQUISITES = {
    "n01_read": "n01_place", "n01_compose": "n01_place", "n01_compare": "n01_place",
    "n02_add": "n01_compose", "n02_sub": "n01_compose",
    "n03_multiply": "n02_add", "n03_divide": "n03_multiply",
    "n04_calculate": "n04_compare", "n05_compare": "n01_place", "n05_calculate": "n05_compare",
    "g01_perimeter": "g01_properties", "m01_convert": "n01_place",
}

PRACTICE = tr("Relis la question et choisis ce que tu dois trouver. Utilise la méthode de la démonstration.",
              "Read the question and decide what you need to find. Use the method from the demonstration.",
              "اقرأ السؤال وحدّد المطلوب. استعمل طريقة العرض.")
TRY = tr("Essaie la manipulation sur le tableau. Observe ce qui change.",
         "Try the action on the board. Look at what changes.", "جرّب الحركة على اللوحة ولاحظ ما يتغيّر.")


def scene(course, card_id, card, step, completed):
    concept, example, _ = card
    stages = premium.teach_stages(concept, example)
    if step > len(stages) or (completed and (step == len(stages) or not stages[step].get("action"))):
        raise HTTPException(422, "invalid_answer")
    stage = stages[step] if step < len(stages) else None
    action = stage.get("action") if stage else None
    return {"course": course, "card": card_id, "step": step, "completed": completed, "stage": stage,
            "introduction": premium.PLAIN_INTRODUCTIONS.get(concept["variant"], concept["introduction"]),
            "manipulation": action["kind"] if action else None}


def knowledge(course, card_id, candidate, level, locale):
    concept, _, practice = premium.card(course, card_id)
    sheet = premium.sheet_for(candidate, level)
    prerequisite = next(iter(sheet["prerequisite_ids"]), None) or PREREQUISITES.get(candidate.skill)
    prerequisite_card = next(((cid, key) for (cid, key), (_, example, _) in premium.load()[1].items()
                              if example.skill == prerequisite and cid in premium.COURSE_IDS), None)
    previous = premium.load()[3].get((prerequisite_card[0], prerequisite)) if prerequisite_card else None
    return {"objective": concept["learning_outcome"][locale], "definition": sheet["definition"][locale],
            "situations": sheet.get("reference_dialogues", []), "vocabulary": sheet["vocabulary"],
            "prerequisite": prerequisite_card, "review": previous["definition"] if previous else concept["introduction"],
            "methods": sheet["methods"], "mistakes": sheet["misconceptions"],
            "assessment": premium.stable_exercise(practice, level)["answer_type"]}


def scene_action(current, kind: Literal["show_animation", "highlight", "recommend_manipulation"]):
    return {"kind": kind, "course": current["course"], "card": current["card"], "step": current["step"]}


def stage_help(current):
    """Use the real stage only when it is visible and its answer can be shown."""
    stage = current["stage"]
    if not stage:
        return PRACTICE, scene_action(current, "highlight")
    if current["manipulation"] and not current["completed"]:
        return TRY, scene_action(current, "recommend_manipulation")
    action = scene_action(current, "show_animation" if current["completed"] else "highlight")
    return joins(current["introduction"], stage["text"]) if current["step"] == 0 else stage["text"], action
