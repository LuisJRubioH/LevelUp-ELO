"""Spec 008 delivery RM: the route of the 10.° and 11.° map — what a student walks on the trail.

The route is the map's own order (`Implementacion/MAPA_CONTENIDO_10_11.md` § 3): each table row of
a course's section is a step, under the unit (`**N<k> · <title>**`) above it. A subtopic row names
a subtopic of the course's closed lists (`mapa_10_11.py`); an «Apartado» row is an entry lesson
without a rating (delivery LE). `parse_route` reads the document; `route_steps` gives each step
its state from the student's answers. Pure: `api/ruta.py` reads the file.

What reaches the student never carries a map id (`T10.F2`) nor a DBA note: the objective is
cleaned (FR-094). A step is open when it is the first of its unit or the step before it in the
unit is done; any other step not done is locked (delivery EU, FR-117: the owner's decision of
2026-12-18). Each unit opens on its own, so a class working on unit 3 is never held by unit 1, and
a step done before the lock existed stays done. A step's prerequisites stay advice.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from src.domain.bank.mapa_10_11 import (
    ESTADISTICA_10,
    ESTADISTICA_11,
    MAPS,
    PRECALCULO,
    TRIGONOMETRIA,
)

# The section of § 3 that holds each course's tables.
_SECTIONS = {"### 10.°": TRIGONOMETRIA, "### 11.°": PRECALCULO}
# Spec 008 ES (FR-109): the statistics map (`MAPA_ESTADISTICA_10_11.md`) has the same § 3.
STATISTICS_SECTIONS = {"### 10.°": ESTADISTICA_10, "### 11.°": ESTADISTICA_11}
_ID = re.compile(r"^(?P<prefix>T10|C11|E10|E11)\.(?P<letter>[A-Z])(?P<num>\d+)$")
_UNIT = re.compile(r"^\*\*(?P<code>N\d+)\s*·\s*(?P<title>[^*]+)\*\*")
_CELL_SPLIT = re.compile(r"(?<!\\)\|")
_ROW = re.compile(r"^\|\s*(?P<id>(?:T10|C11|E10|E11)\.[A-Z]\d+)\s*\|")
# «T10.G4–G6»: a range of the same topic letter.
_RANGE = re.compile(
    r"(?P<prefix>T10|C11|E10|E11)\.(?P<letter>[A-Z])(?P<a>\d+)\s*[–-]\s*[A-Z]?(?P<b>\d+)"
)
_ANY_ID = re.compile(r"(?:T10|C11|E10|E11)\.[A-Z]\d+")
# A note the student does not need: «(DBA 4)», «(DBA 3, 6, 7)», «(Saber 11)», «(Estándares)».
_NOTE = re.compile(r"\s*\((?:DBA[^)]*|Saber 11[^)]*|Estándares[^)]*)\)")
_CITED_ID = re.compile(r"\s*\(?(?:T10|C11|E10|E11)\.[A-Z]\d+\)?")

# A subtopic step is done with this many valid answers and this share right (FR-094).
DONE_ANSWERS = 5
DONE_SHARE = 0.7
# Delivery VE (FR-128): a step is also done when DONE_RUN of DONE_ANSWERS consecutive valid answers
# are right, so a student who missed the first questions of a short step is not held by them.
DONE_RUN = 4


def best_run(results: list[bool], size: int = DONE_ANSWERS) -> int:
    """FR-128: the most right answers in any `size` consecutive answers, in the order given; with
    fewer than `size` answers, none (a short run never completes a step)."""
    if len(results) < size:
        return 0
    right = sum(results[:size])
    best = right
    for i in range(size, len(results)):
        right += results[i] - results[i - size]
        best = max(best, right)
    return best


@dataclass(frozen=True)
class Step:
    id: str
    kind: str  # "subtopic" | "lesson"
    course_id: str
    unit: str  # "N1"
    unit_title: str
    subtopic: str  # empty for a lesson
    topic: str  # empty for a lesson: its file says where it goes (delivery LE)
    objective: str
    prerequisites: tuple[str, ...] = field(default=())


class RouteError(ValueError):
    """A route that does not match the map's closed lists (FR-093)."""


def clean_objective(text: str) -> str:
    """The map's objective as the student reads it: no DBA note, no map id, a capital first."""
    text = _CITED_ID.sub("", _NOTE.sub("", " ".join(text.split()))).strip()
    return text[:1].upper() + text[1:]


def _prerequisites(cell: str) -> tuple[str, ...]:
    """The map ids of a «Prerreq.» cell; `ALG …` (the Álgebra básica route) is not a step."""
    found: list[str] = []
    for part in (p.strip() for p in cell.split(",")):
        span = _RANGE.search(part)
        if span:
            for n in range(int(span["a"]), int(span["b"]) + 1):
                found.append(f"{span['prefix']}.{span['letter']}{n}")
        else:
            found.extend(_ANY_ID.findall(part))
    return tuple(found)


def _topic_of(course_id: str, subtopic: str) -> str | None:
    for topic, subtopics in MAPS[course_id][1].items():
        if subtopic in subtopics:
            return topic
    return None


def parse_route(text: str, sections: dict[str, str] | None = None) -> dict[str, list[Step]]:
    """Course id → its steps in the map's order. Raises RouteError when a row names a subtopic off
    the closed lists, a subtopic is missing or repeated, or a prerequisite names no step.

    `sections` maps a § 3 heading to its course: the 10.°–11.° map's by default,
    `STATISTICS_SECTIONS` for the statistics map."""
    sections = sections or _SECTIONS
    routes: dict[str, list[Step]] = {course: [] for course in sections.values()}
    course = unit = unit_title = None
    lesson_table = False
    in_map = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_map = line.startswith("## 3.")
            course = None
            continue
        if not in_map:
            continue
        if line.startswith("### "):
            course = next((c for head, c in sections.items() if line.startswith(head)), None)
            unit = unit_title = None
            continue
        if course is None:
            continue
        head = _UNIT.match(line)
        if head:
            unit, unit_title = head["code"], head["title"].strip()
            continue
        if line.startswith("| Id |"):
            lesson_table = "| Apartado |" in line
            continue
        row = _ROW.match(line)
        if not row:
            continue
        # A cell may hold an escaped pipe, «\\|x − a\\|».
        cells = [
            c.strip().replace("\\|", "|")
            for c in _CELL_SPLIT.split(line.strip().removeprefix("|").removesuffix("|"))
        ]
        if unit is None:
            raise RouteError(f"{row['id']}: fila fuera de una unidad «**N<k> · …**»")
        if lesson_table:
            # | Id | Apartado | Objetivo | Viene de / Prerreq. | Lo usa |
            routes[course].append(
                Step(
                    id=cells[0],
                    kind="lesson",
                    course_id=course,
                    unit=unit,
                    unit_title=unit_title,
                    subtopic="",
                    topic="",
                    objective=clean_objective(cells[2]),
                    prerequisites=_prerequisites(cells[3]),
                )
            )
            continue
        subtopic = cells[1]
        topic = _topic_of(course, subtopic)
        if topic is None:
            raise RouteError(f"{cells[0]}: subtema {subtopic!r} no está en las listas cerradas")
        routes[course].append(
            Step(
                id=cells[0],
                kind="subtopic",
                course_id=course,
                unit=unit,
                unit_title=unit_title,
                subtopic=subtopic,
                topic=topic,
                objective=clean_objective(cells[2]),
                prerequisites=_prerequisites(cells[3]),
            )
        )
    _check(routes)
    return routes


def _check(routes: dict[str, list[Step]]) -> None:
    ids = {step.id for steps in routes.values() for step in steps}
    for course, steps in routes.items():
        named = [s.subtopic for s in steps if s.kind == "subtopic"]
        closed = [sub for subs in MAPS[course][1].values() for sub in subs]
        missing = sorted(set(closed) - set(named))
        if missing:
            raise RouteError(f"{course}: faltan en la ruta {missing}")
        repeated = sorted({sub for sub in named if named.count(sub) > 1})
        if repeated:
            raise RouteError(f"{course}: subtemas repetidos {repeated}")
        for step in steps:
            unknown = [p for p in step.prerequisites if p not in ids]
            if unknown:
                raise RouteError(f"{step.id}: prerrequisitos que no son pasos {unknown}")


def route_steps(
    steps: list[Step],
    *,
    live: dict[tuple[str, str], int],
    answers: dict[tuple[str, str], tuple[int, int]],
    lessons: dict[str, tuple[str, str]],
    read_lessons: set[str] | frozenset[str] = frozenset(),
    every_step: list[Step] | None = None,
    preview: bool = False,
    runs: dict[tuple[str, str], int] | None = None,
) -> list[dict]:
    """The steps a course shows, each with its state (FR-094).

    `live` counts the course's live items per (topic, subtopic); `answers` the student's valid
    (answers, right) per (topic, subtopic); `lessons` the entry lessons that exist, id →
    (topic, title); `read_lessons` those the student marked read (FR-097). A subtopic step needs
    live items; a lesson needs live items of its topic. A step not done is `blocked` unless it is
    the first shown of its unit or the step shown before it in its unit is done (FR-117); the first
    step not done is `current`, and it is never blocked. A preview shows every step `available`.
    `runs` gives per (topic, subtopic) the student's best run (`best_run`, FR-128): a step whose
    run reaches DONE_RUN is done even when its share of all answers is below DONE_SHARE.
    """
    runs = runs or {}
    topics_live = {topic for (topic, _sub), n in live.items() if n > 0}
    shown: list[tuple[Step, str]] = []  # (step, topic)
    for step in steps:
        if step.kind == "lesson":
            topic = lessons.get(step.id, ("", ""))[0]
            if topic and topic in topics_live:
                shown.append((step, topic))
        elif live.get((step.topic, step.subtopic), 0) > 0:
            shown.append((step, step.topic))

    def done_subtopic(step: Step) -> bool:
        key = (step.topic, step.subtopic)
        n, right = answers.get(key, (0, 0))
        share = n >= DONE_ANSWERS and right / n >= DONE_SHARE
        return share or runs.get(key, 0) >= DONE_RUN

    done: list[bool] = []
    for i, (step, _topic) in enumerate(shown):
        if preview:
            done.append(False)
        elif step.kind == "subtopic":
            done.append(done_subtopic(step))
        else:
            done.append(step.id in read_lessons)

    current = None if preview else next((i for i, d in enumerate(done) if not d), None)
    # FR-117: within a unit, a step opens when the one before it is done.
    is_open = [
        preview or i == 0 or shown[i - 1][0].unit != step.unit or done[i - 1]
        for i, (step, _topic) in enumerate(shown)
    ]
    course = steps[0].course_id if steps else ""
    titles = {
        step.id: title_of(step, lessons)
        + ("" if step.course_id == course else f" ({MAPS[step.course_id][0]})")
        for step in (every_step or steps)
        if step.kind == "subtopic" or step.id in lessons  # a lesson not written is not named
    }
    rows = []
    for i, (step, topic) in enumerate(shown):
        n, right = (0, 0) if step.kind == "lesson" else answers.get((topic, step.subtopic), (0, 0))
        rows.append(
            {
                "step_id": step.id,
                "kind": step.kind,
                "unit": step.unit,
                "unit_title": step.unit_title,
                "title": titles[step.id],
                "topic": topic,
                "subtopic": step.subtopic,
                "objective": step.objective,
                "prerequisites": [titles[p] for p in step.prerequisites if p in titles],
                "item_count": 0 if step.kind == "lesson" else live.get((topic, step.subtopic), 0),
                "answers": n,
                "correct": right,
                "state": (
                    "completed"
                    if done[i]
                    else "current" if i == current else "available" if is_open[i] else "blocked"
                ),
            }
        )
    return rows


def title_of(step: Step, lessons: dict[str, tuple[str, str]] | None = None) -> str:
    """What the student reads: the subtopic with a capital, or the lesson's own title."""
    if step.kind == "lesson" and lessons and step.id in lessons:
        return lessons[step.id][1]
    text = step.subtopic or step.id
    return text[:1].upper() + text[1:]
