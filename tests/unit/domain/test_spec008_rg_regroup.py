"""Spec 008 delivery RG (FR-066 … FR-070): the 10.° course regrouped into the topics of its map.

The 104 items of `trigonometria` leave «Trigonometría» for the six topics of the 10.° map, with
their subtopics; their olympiad copies follow. The id manifest records the change once, through
`items/topic_regroups.json` — the one exception to FR-011 — and the ratings on the old topic are
split by a repair (`scripts/repairs/split_topic_ratings.py`).
"""

import json
import subprocess
import sys
from pathlib import Path

from src.domain.bank import rules
from src.domain.bank.catalogue import COURSES
from src.domain.bank.mapa_10_11 import TRIGONOMETRIA_TOPICS, map_problem
from src.domain.bank.pensamiento import ESPACIAL, METRICO, VARIACIONAL, pensamiento_of
from src.domain.elo.regrouping import plan_topic_split

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts" / "update_id_manifest.py"
OLD = "Trigonometría"


def _record(**change):
    regroup = {
        "from": "Viejo",
        "courses": ["c1", "c2"],
        "topics": ["Nuevo A", "Nuevo B"],
        "items": {"x1": "Nuevo A", "x2": "Nuevo B"},
    }
    regroup.update(change)
    return {"rg": regroup}


def _load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


# ── FR-066: the record ───────────────────────────────────────────────────────


def test_spec008_rg_the_record_is_checked():
    assert rules.regroups_problems(_record()) == []
    assert rules.regroups_problems([]) != []
    assert "topics" in rules.regroups_problems(_record(items={"x1": "Otro"}))[0]
    assert "no cambia" in rules.regroups_problems(_record(items={"x1": "Viejo"}))[-1]
    assert "from" in rules.regroups_problems(_record(**{"from": ""}))[0]
    two = {**_record(), "rg2": _record()["rg"]}
    assert any("dos reagrupaciones" in p for p in rules.regroups_problems(two))


def test_spec008_rg_the_committed_record_is_the_10_map():
    regroups = _load(rules.REGROUPS_PATH)
    assert rules.regroups_problems(regroups) == []
    assert list(regroups) == ["trigonometria-2026-12"]
    regroup = regroups["trigonometria-2026-12"]
    assert regroup["from"] == OLD
    assert regroup["topics"] == list(TRIGONOMETRIA_TOPICS)
    assert regroup["courses"] == ["olimpiada_10", "olimpiada_11", "trigonometria"]


# ── FR-067, FR-068: the manifest changes once, only as recorded ───────────────


def test_spec008_rg_only_a_recorded_change_is_allowed():
    record = _record()
    assert rules.is_allowed_change("x1", ["c1", "Viejo"], ["c1", "Nuevo A"], record)
    assert not rules.is_allowed_change("x1", ["c1", "Viejo"], ["c1", "Nuevo B"], record)
    assert not rules.is_allowed_change("x1", ["c3", "Viejo"], ["c3", "Nuevo A"], record)
    assert not rules.is_allowed_change("x1", ["c1", "Viejo"], ["c2", "Nuevo A"], record)
    assert not rules.is_allowed_change("x1", ["c1", "Otro"], ["c1", "Nuevo A"], record)
    assert not rules.is_allowed_change("y9", ["c1", "Viejo"], ["c1", "Nuevo A"], record)
    base = {"x1": ["c1", "Viejo"], "x2": ["c2", "Viejo"], "z": ["c1", "Viejo"]}
    head = {"x1": ["c1", "Nuevo A"], "x2": ["c2", "Nuevo B"], "z": ["c1", "Nuevo A"]}
    changes = rules.manifest_changes(base, head, record)
    assert len(changes) == 1 and "'z'" in changes[0]
    assert len(rules.manifest_changes(base, head)) == 3  # without the record, FR-011 as before


def test_spec008_rg_the_manifest_takes_the_record_once():
    record = _record()
    manifest = {"x1": ["c1", "Viejo"], "x2": ["c2", "Nuevo B"], "z": ["c1", "Viejo"]}
    moved = rules.regrouped_manifest(manifest, record)
    assert moved == {"x1": ["c1", "Nuevo A"], "x2": ["c2", "Nuevo B"], "z": ["c1", "Viejo"]}
    assert rules.regrouped_manifest(moved, record) == moved
    # an entry already on another topic is not dragged back by the record
    assert rules.regrouped_manifest({"x1": ["c1", "Otro"]}, record) == {"x1": ["c1", "Otro"]}


def _script(tmp_path, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=tmp_path, capture_output=True, text=True
    )


def test_spec008_rg_the_ci_check_accepts_only_the_recorded_regroup(tmp_path):
    base = tmp_path / "base.json"
    base.write_text(json.dumps({"x1": ["c1", "Viejo"], "z": ["c1", "Viejo"]}))
    head = tmp_path / "items" / "id_manifest.json"
    head.parent.mkdir(parents=True)
    head.write_text(json.dumps({"x1": ["c1", "Nuevo A"], "z": ["c1", "Viejo"]}))
    assert _script(tmp_path, "--against", str(base)).returncode == 1  # no record yet

    (tmp_path / "items" / "topic_regroups.json").write_text(json.dumps(_record()))
    accepted = _script(tmp_path, "--against", str(base))
    assert accepted.returncode == 0, accepted.stdout + accepted.stderr
    assert "1 de las 2" in accepted.stdout

    head.write_text(json.dumps({"x1": ["c1", "Nuevo A"], "z": ["c1", "Nuevo A"]}))
    refused = _script(tmp_path, "--against", str(base))
    assert refused.returncode == 1 and "'z'" in refused.stdout


def test_spec008_rg_the_bank_the_record_and_the_manifest_agree():
    """Every item the course held before TG and every olympiad copy of one left «Trigonometría»
    for its recorded topic, and the manifest says so; no other entry is in the record. The new
    questions of TG (`TG10-…`, spec 008 FR-077) were born on the map's topics."""
    record = _load(rules.REGROUPS_PATH)["trigonometria-2026-12"]["items"]
    manifest = _load(rules.MANIFEST_PATH)
    trig = {
        i["id"]: i
        for i in _load("items/bank/trigonometria.json")
        if not i["id"].startswith("TG10-")
    }
    copies = {}
    for grade in ("10", "11"):
        for item in _load(f"items/bank/semillero/olimpiada_{grade}.json"):
            source = item["id"].split("-", 1)[1]
            if item["id"].startswith(f"OLI{grade}-") and source in trig:
                copies[item["id"]] = item
    assert len(trig) == 104 and len(copies) == 208
    assert set(record) == set(trig) | set(copies)
    for item_id, item in {**trig, **copies}.items():
        assert item["topic"] == record[item_id] != OLD, item_id
        assert manifest[item_id][1] == record[item_id], item_id
    for item_id, item in copies.items():
        assert item["subtopic"] == trig[item_id.split("-", 1)[1]]["subtopic"]


# ── FR-069: the ratings on the old topic ─────────────────────────────────────


def test_spec008_rg_a_rating_is_copied_to_every_new_topic():
    rows = [
        {"user_id": 1, "course_id": "c1", "topic": "Viejo", "current_elo": 1234.5, "rd": 90.0},
        {"user_id": 2, "course_id": "c1", "topic": "Viejo", "current_elo": 800, "rd": 10.0},
    ]
    splitting = {"c1": {"Viejo": ["Nuevo A", "Nuevo B"]}}
    planned = plan_topic_split(rows, splitting, existing={(1, "c1", "Nuevo B")})
    assert [(p["user_id"], p["topic"], p["rating"], p["rd"]) for p in planned] == [
        (1, "Nuevo A", 1234.5, 90.0),  # Nuevo B already rated: untouched
        (2, "Nuevo A", 800.0, 30.0),  # RD within 30–350
        (2, "Nuevo B", 800.0, 30.0),
    ]
    assert all(p["source"] == "spec 008 RG split: Viejo" for p in planned)


def test_spec008_rg_the_repair_splits_the_three_courses_into_six_topics():
    splitting = rules.rating_splitting(_load(rules.REGROUPS_PATH))
    assert splitting == {
        course: {OLD: list(TRIGONOMETRIA_TOPICS)}
        for course in ("olimpiada_10", "olimpiada_11", "trigonometria")
    }


# ── FR-070: the 10.° map, the course's name, the institutions' report ────────


def test_spec008_rg_every_item_of_the_course_is_on_the_map():
    for item in _load("items/bank/trigonometria.json"):
        reserved = item.get("reserved") is True  # spec 008 DE: entry topics
        problem = map_problem(item["topic"], item.get("subtopic"), reserved=reserved)
        assert problem is None, item["id"]
    assert map_problem("Trigonometría", "razones trigonométricas")
    assert map_problem("Triángulo rectángulo", "ley del seno")
    assert COURSES["trigonometria"] == ("Colegio", "Trigonometría y Geometría Analítica")


def test_spec008_rg_the_report_reads_each_new_topic():
    expected = {
        "Ángulos y su medida": METRICO,
        "Triángulo rectángulo": ESPACIAL,
        "Triángulos oblicuángulos": ESPACIAL,
        "Funciones trigonométricas": VARIACIONAL,
        "Identidades y ecuaciones trigonométricas": VARIACIONAL,
        "Geometría analítica y cónicas": ESPACIAL,
    }
    assert {topic: pensamiento_of(topic) for topic in TRIGONOMETRIA_TOPICS} == expected
