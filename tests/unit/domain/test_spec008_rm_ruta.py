"""Spec 008 delivery RM (FR-093, FR-094): the route of the 10.° and 11.° map, read and walked.

The route is the map's own order (`Implementacion/MAPA_CONTENIDO_10_11.md` § 3); a step's state
comes from the student's answers of its subtopic, and nothing is ever locked.
"""

import re

import pytest

from api.ruta import MAP_FILE, routes
from src.domain.bank.mapa_10_11 import MAPS, PRECALCULO, TRIGONOMETRIA
from src.domain.bank.ruta_10_11 import (
    DONE_ANSWERS,
    DONE_RUN,
    RouteError,
    best_run,
    clean_objective,
    parse_route,
    route_steps,
)


def _map(rows_10: str, rows_11: str) -> str:
    """A small map with the same shape as § 3 (every closed subtopic, to pass the checks)."""
    return f"""# Mapa

## 2. Convenciones

| Id | Subtema | Objetivo | Prerreq. | Hay |
|---|---|---|---|---|
| T10.Z9 | no es de § 3 | nada | — | 0 |

## 3. El mapa

### 10.° — Trigonometría y Geometría Analítica

**N1 · Primera unidad** (periodo 1)

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay |
|---|---|---|---|---|
{rows_10}

### 11.° — Precálculo y cálculo

**N1 · Reales** (periodo 1)

| Id | Apartado | Objetivo: el estudiante… | Viene de | Lo usa |
|---|---|---|---|---|
| C11.R0 | repaso | reduce términos (DBA 1) | ALG-N1 (O01–O04) | C11.R4 |

| Id | Subtema | Objetivo: el estudiante… | Prerreq. | Hay |
|---|---|---|---|---|
{rows_11}

### Olimpiada 10.° y 11.°

## 4. Brechas

| Subtema | Falta |
|---|---|
| T10.F3 modelación · T10.F4 | 8 |
"""


def _rows(course: str, prefix: str, skip: str = "", extra: str = "") -> str:
    rows = []
    n = 0
    for subtopics in MAPS[course][1].values():
        for sub in subtopics:
            if sub == skip:
                continue
            n += 1
            prereq = f"{prefix}.X{n - 1}" if n > 1 else "ALG proporciones"
            rows.append(f"| {prefix}.X{n} | {sub} | hace algo con {sub} (DBA 4) | {prereq} | 1 |")
    return "\n".join(rows + ([extra] if extra else []))


def _good() -> str:
    return _map(_rows(TRIGONOMETRIA, "T10"), _rows(PRECALCULO, "C11"))


def test_spec008_rm_the_route_is_read_in_the_maps_order():
    """FR-093: each row of § 3 is a step in the document's order, under its unit; an «Apartado»
    row is a lesson; tables outside § 3 are not read."""
    route = parse_route(_good())
    trig = route[TRIGONOMETRIA]
    closed = [sub for subs in MAPS[TRIGONOMETRIA][1].values() for sub in subs]
    assert [s.subtopic for s in trig] == closed
    assert {s.unit for s in trig} == {"N1"} and trig[0].unit_title == "Primera unidad"
    assert all(s.kind == "subtopic" for s in trig)
    assert trig[1].prerequisites == ("T10.X1",) and trig[0].prerequisites == ()
    pre = route[PRECALCULO]
    assert pre[0].kind == "lesson" and pre[0].id == "C11.R0" and pre[0].subtopic == ""
    assert pre[1].topic == "Números reales y desigualdades"
    assert "T10.Z9" not in {s.id for steps in route.values() for s in steps}


def test_spec008_rm_a_route_off_the_closed_lists_is_refused():
    """FR-093: a missing, repeated or unknown subtopic, or a prerequisite that is no step, fails."""
    with pytest.raises(RouteError, match="faltan"):
        parse_route(_map(_rows(TRIGONOMETRIA, "T10", skip="elipse"), _rows(PRECALCULO, "C11")))
    twice = "| T10.X99 | elipse | otra vez | — | 1 |"
    with pytest.raises(RouteError, match="repetidos"):
        parse_route(_map(_rows(TRIGONOMETRIA, "T10", extra=twice), _rows(PRECALCULO, "C11")))
    unknown = "| T10.X98 | trigonometría esférica | nada | — | 0 |"
    with pytest.raises(RouteError, match="listas cerradas"):
        parse_route(_map(_rows(TRIGONOMETRIA, "T10", extra=unknown), _rows(PRECALCULO, "C11")))
    orphan = "| T10.X97 | elipse | nada | T10.Q1 | 0 |"
    with pytest.raises(RouteError, match="prerrequisitos|repetidos"):
        parse_route(_map(_rows(TRIGONOMETRIA, "T10", extra=orphan), _rows(PRECALCULO, "C11")))


def test_spec008_rm_the_committed_map_holds_every_subtopic_once():
    """FR-093: the committed map reads; each course walks every subtopic of its closed lists once,
    and 11.° has its two entry lessons, before inequalities and before limits."""
    route = parse_route(MAP_FILE.read_text(encoding="utf-8"))
    assert route == {course: routes()[course] for course in route}
    for course, steps in route.items():
        closed = {sub for subs in MAPS[course][1].values() for sub in subs}
        named = [s.subtopic for s in steps if s.kind == "subtopic"]
        assert sorted(named) == sorted(closed)
        assert {s.unit for s in steps} == {"N1", "N2", "N3", "N4"}
    ids = [s.id for s in route[PRECALCULO]]
    assert ids.index("C11.R0") < ids.index("C11.R4")
    assert ids.index("C11.L0") < ids.index("C11.L1")


def _steps():
    return parse_route(_good())[PRECALCULO]


def _live(steps, *subtopics):
    return {
        (s.topic, s.subtopic): 3 for s in steps if s.kind == "subtopic" and s.subtopic in subtopics
    }


def test_spec008_rm_step_states_follow_the_answers():
    """FR-094, FR-097: only steps with live items show; a subtopic is done with 5 answers and 70 %
    right; a lesson only once marked read, never by answers of a later step; the first step not
    done is current. FR-117 (delivery EU): a step not done is blocked until the one before it in
    its unit is done; a preview opens every step."""
    steps = _steps()
    live = _live(steps, "sistemas numéricos", "intervalos", "valor absoluto")
    lessons = {"C11.R0": ("Números reales y desigualdades", "Repaso de expresiones")}
    topic = "Números reales y desigualdades"

    fresh = route_steps(steps, live=live, answers={}, lessons=lessons)
    assert [r["kind"] for r in fresh] == ["lesson", "subtopic", "subtopic", "subtopic"]
    assert [r["state"] for r in fresh] == ["current", "blocked", "blocked", "blocked"]
    assert (
        fresh[0]["title"] == "Repaso de expresiones" and fresh[1]["title"] == "Sistemas numéricos"
    )

    answers = {(topic, "sistemas numéricos"): (DONE_ANSWERS, 4)}
    walked = route_steps(steps, live=live, answers=answers, lessons=lessons)
    assert [r["state"] for r in walked] == ["current", "completed", "available", "blocked"]
    assert walked[1]["answers"] == DONE_ANSWERS and walked[1]["correct"] == 4
    read = route_steps(steps, live=live, answers=answers, lessons=lessons, read_lessons={"C11.R0"})
    assert [r["state"] for r in read] == ["completed", "completed", "current", "blocked"]

    weak = {(topic, "sistemas numéricos"): (DONE_ANSWERS, 3)}  # 60 %: not yet
    assert [
        r["state"]
        for r in route_steps(
            steps, live=live, answers=weak, lessons=lessons, read_lessons={"C11.R0"}
        )
    ] == [
        "completed",
        "current",
        "blocked",
        "blocked",
    ]
    preview = route_steps(steps, live=live, answers=answers, lessons=lessons, preview=True)
    assert {r["state"] for r in preview} == {"available"}

    # a lesson whose topic has no live item, and a subtopic without items, wait off the trail
    only_limits = {("Límites y continuidad", "continuidad"): 2}
    rows = route_steps(steps, live=only_limits, answers={}, lessons=lessons)
    assert [r["subtopic"] for r in rows] == ["continuidad"]


def test_spec008_rm_the_student_never_receives_an_internal_code():
    """FR-094: objectives lose DBA notes and map ids; prerequisites are titles, never ids."""
    assert clean_objective("halla el dominio (DBA 7) como en T10.F2 (C11.F4)") == (
        "Halla el dominio como en"
    )
    route = routes()
    from api.ruta import every_step

    for course, steps in route.items():
        live = {(s.topic, s.subtopic): 1 for s in steps if s.kind == "subtopic"}
        rows = route_steps(steps, live=live, answers={}, lessons={}, every_step=every_step())
        for row in rows:
            shown = " ".join([row["title"], row["objective"], *row["prerequisites"]])
            assert not re.search(r"(?:T10|C11)\.[A-Z]\d+|DBA", shown), shown
    pre = {
        r["subtopic"]: r
        for r in route_steps(
            route[PRECALCULO],
            live={(s.topic, s.subtopic): 1 for s in route[PRECALCULO] if s.kind == "subtopic"},
            answers={},
            lessons={},
            every_step=every_step(),
        )
    }
    assert pre["transformaciones de gráficas"]["prerequisites"] == [
        "Clasificación y propiedades",
        "Gráficas y transformaciones (10.°)",
    ]


def test_spec008_eu_each_unit_opens_on_its_own_and_done_steps_stay_done():
    """FR-117, US24-AS2: the first step of every unit is open, whatever the units before it; a
    step done while the one before it was not (before the lock) stays done and opens the next."""
    steps = routes()[PRECALCULO]  # the committed map: four units
    live = _live(steps, "sistemas numéricos", "intervalos", "valor absoluto", "continuidad")
    lessons = {
        "C11.R0": ("Números reales y desigualdades", "Repaso de expresiones"),
        "C11.L0": ("Límites y continuidad", "Exploración de lo infinitesimal"),
    }
    topic = "Números reales y desigualdades"
    rows = route_steps(steps, live=live, answers={}, lessons=lessons)
    by_id = {r["step_id"]: r["state"] for r in rows}
    assert by_id["C11.R0"] == "current" and by_id["C11.L0"] == "available"
    assert by_id["C11.L5"] == "blocked"

    # «intervalos» was done before the lock, with the lesson and «sistemas» still open
    answers = {(topic, "intervalos"): (DONE_ANSWERS, DONE_ANSWERS)}
    rows = route_steps(steps, live=live, answers=answers, lessons=lessons)
    by_id = {r["step_id"]: r["state"] for r in rows}
    assert by_id["C11.R2"] == "completed"
    assert by_id["C11.R1"] == "blocked" and by_id["C11.R3"] == "available"


def test_spec008_ve_best_run_counts_consecutive_answers():
    """FR-128: the most right answers in any five in a row, in the order answered; fewer than five
    answers make no run."""
    assert best_run([True] * 4) == 0
    assert best_run([False] * 5) == 0
    assert best_run([False] * 5 + [True] * 4) == 4
    assert best_run([True, False, True, False, True, True, True, False]) == 4
    assert best_run([True, True, False, True, True, True, True, False, False]) == 4
    assert best_run([False] + [True] * 6) == 5


def test_spec008_ve_a_run_completes_a_step_the_share_has_not():
    """FR-128, US27-AS1: a student who missed the first five answers of a step completes it with
    four right in five in a row, though the share of all answers is under 70 %; one right short
    of the run leaves it as it was; the share alone still completes a step."""
    steps = routes()[PRECALCULO]
    live = _live(steps, "sistemas numéricos", "intervalos")
    topic = "Números reales y desigualdades"
    key = (topic, "sistemas numéricos")
    answers = {key: (9, 4)}  # 44 % right
    lessons = {"C11.R0": (topic, "Repaso de expresiones")}
    read = {"C11.R0"}

    def state(runs, answers=answers):
        rows = route_steps(
            steps, live=live, answers=answers, lessons=lessons, read_lessons=read, runs=runs
        )
        return {r["step_id"]: r["state"] for r in rows}

    assert state({key: DONE_RUN - 1})["C11.R1"] == "current"
    done = state({key: DONE_RUN})
    assert done["C11.R1"] == "completed" and done["C11.R2"] == "current"
    assert state({}, answers={key: (DONE_ANSWERS, DONE_ANSWERS)})["C11.R1"] == "completed"


def test_spec008_vp_every_subtopic_step_holds_eight_live_questions():
    """FR-130, US28-AS1: every subtopic step of Trigonometría and Precálculo y cálculo holds at
    least 8 live questions of its topic and subtopic, so the rotation of FR-129 has room."""
    import json
    from pathlib import Path

    bank_dir = Path(__file__).resolve().parents[3] / "items" / "bank"
    for course in (TRIGONOMETRIA, PRECALCULO):
        bank = json.loads((bank_dir / f"{course}.json").read_text(encoding="utf-8"))
        live = [i for i in bank if not i.get("retired")]
        for step in routes()[course]:
            if step.kind != "subtopic":
                continue
            key = (step.topic, step.subtopic)
            held = sum(1 for i in live if (i["topic"], i.get("subtopic")) == key)
            assert held >= 8, (course, step.subtopic, held)
