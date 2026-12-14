"""Response types for the public FastAPI contract."""
from typing import Literal

from typing_extensions import NotRequired, TypedDict


class Text(TypedDict):
    fr: str
    en: str
    ar: str


class Health(TypedDict):
    status: Literal["ok", "degraded"]
    mode: Literal["local_demo", "adult_demo", "authoring"]
    groq_configured: bool


class World(TypedDict):
    id: str
    title: Text
    description: Text
    course_count: int


class CourseEntry(TypedDict):
    id: str
    world_id: str
    order: int
    title: Text
    prerequisites: list[str]
    status: Literal["draft", "reference", "approved"]


class Catalog(TypedDict):
    worlds: list[World]
    courses: list[CourseEntry]


class Player(TypedDict):
    user_id: str
    pseudonym: str
    guest: bool


class Ack(TypedDict):
    ok: Literal[True]


class CourseProgress(TypedDict):
    course_id: str
    level: Literal[1, 2, 3]
    status: Literal["locked", "available", "in_progress", "completed"]
    mastery: float


class Progress(TypedDict):
    xp: int
    courses: list[CourseProgress]
    reward_ids: list[str]


class Session(TypedDict):
    session_id: str
    course_id: str
    level: Literal[1, 2, 3]
    kind: Literal["course", "bonus"]
    status: Literal["active", "finished"]


class Choice(TypedDict):
    id: str
    label: Text


class Figure(TypedDict):
    shape: Literal["square", "rectangle", "rhombus", "triangle"]
    turn: Literal[0, 45]


class PublicExercise(TypedDict):
    exercise_id: str
    skill_id: str
    level: Literal[1, 2, 3]
    question: Text
    answer_type: Literal["integer", "decimal", "fraction", "choice"]
    choices: list[Choice]
    source: Literal["reference", "algorithmic", "groq_validated"]
    visuals: NotRequired[dict[str, Figure]]
    interaction: NotRequired[dict[str, str | int | list[str] | list[int]]]


class PublicDiagnosis(TypedDict):
    diagnosis_id: str
    question: Text
    choices: list[Choice]
    source: NotRequired[Literal["groq_validated", "local"]]
    visuals: NotRequired[dict[str, Figure]]


class WorkedExample(TypedDict):
    question: Text
    explanation: Text
    interaction: NotRequired[dict[str, str | int | list[str] | list[int]]]
    steps: NotRequired[list[dict]]
    figures: NotRequired[dict[str, Figure]]
    solution_choice: NotRequired[str]


class Coach(TypedDict):
    source: Literal["groq_validated", "local"]
    hint: Text
    encouragement: Text
    example: NotRequired[WorkedExample]
    diagnosis: NotRequired[PublicDiagnosis]


class CompanionSceneAction(TypedDict):
    kind: Literal["show_animation", "highlight", "recommend_manipulation"]
    course: str
    card: str
    step: int


class CompanionStrategyAction(TypedDict):
    kind: Literal["review_prerequisite", "explain_strategy", "show_example", "check_understanding"]
    course: str
    card: str
    method: NotRequired[str]


class CompanionTurn(TypedDict):
    source: Literal["groq_validated", "local"]
    hint: Text
    strategy: NotRequired[str]
    example: NotRequired[WorkedExample]
    question: NotRequired[PublicExercise | None]
    guided: NotRequired[dict]
    action: NotRequired[CompanionSceneAction | CompanionStrategyAction]


class Next(TypedDict):
    action: Literal["exercise", "diagnosis", "finish"]
    exercise: PublicExercise | None
    diagnosis: PublicDiagnosis | None


class Feedback(TypedDict):
    correct: bool
    message: Text
    hint: Text | None
    explanation: Text | None
    next_action: Literal["retry", "exercise", "diagnosis", "finish"]
    diagnosis: PublicDiagnosis | None
    encouragement: NotRequired[Text]


class DiagnosisResult(TypedDict):
    correct: bool
    remediation: Text
    next_action: Literal["exercise"]
    source: NotRequired[Literal["groq_validated", "local"]]
    example: NotRequired[WorkedExample]


class Assessment(TypedDict):
    autonomous: int
    solved: int
    assisted: int
    total: int
    missing_skills: list[Text]
    mastered_level: int


class Finish(TypedDict):
    completed: bool
    mastery: float
    xp_awarded: int
    new_reward_ids: list[str]
    coach_summary: NotRequired[Coach]
    assessment: Assessment
