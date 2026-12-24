"""Spec 008 delivery TG (FR-076 … FR-078): the 10.° course's bank, its base and the builder's new
questions (encargo 03: oblique triangles, analytic geometry and conics)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts import build_trigonometria_bank as script
from src.domain.bank.mapa_10_11 import TRIGONOMETRIA_TOPICS, map_problem
from src.domain.bank.nuevos_10_11 import TRIGONOMETRIA_COURSE, new_id
from src.domain.bank.trigonometria import COURSE_ID, compose

ROOT = Path(__file__).resolve().parents[3]


def _base(ident="trig1", **change) -> dict:
    item = {
        "id": ident,
        "content": f"¿Cuánto es $\\sin 30^\\circ$? ({ident})",
        "difficulty": 700,
        "topic": "Triángulo rectángulo",
        "subtopic": "razones trigonométricas",
        "options": ["$\\frac{1}{2}$", "$1$", "$0$", "$2$"],
        "correct_option": "$\\frac{1}{2}$",
    }
    item.update(change)
    return item


def _question(**change) -> dict:
    question = {
        "grade": 10,
        "nivel": "N4",
        "topic": "Geometría analítica y cónicas",
        "subtopic": "parábola",
        "content": "¿Dónde está el foco de la parábola $x^2=12y$?",
        "options": ["$\\left(0,3\\right)$", "$\\left(0,12\\right)$", "$(0,-3)$", "$(3,0)$"],
        "correct_option": "$\\left(0,3\\right)$",
        "difficulty": 800,
        "demanda": "rutina",
        "distractores": {"$\\left(0,12\\right)$": "a", "$(0,-3)$": "b", "$(3,0)$": "c"},
        "solucion": "4p = 12, p = 3.",
        "fuente": "propia",
    }
    question.update(change)
    return question


def _compose(base=(), batches=(), images=(), published=(), previous=None):
    return compose(list(base), list(batches), set(images), list(published), previous or {})


def test_spec008_tg_the_base_comes_first_as_written():
    """FR-076: the base's items enter first, verbatim, with their ids; a base item named like a
    new question, or a repeated base id, stops the build."""
    base = [_base("trig1"), _base("trig2", retired=True, tags=["x"])]
    bank, problems, waiting = _compose(base, [("conicas_01.json", [_question()])])
    assert problems == [] and waiting == []
    assert bank[:2] == base and len(bank) == 3
    _, problems, _ = _compose([_base("TG10-abc"), _base("trig1"), _base("trig1")])
    assert any("TG10-abc" in p for p in problems)
    assert any("trig1: id duplicado" in p for p in problems)


def test_spec008_tg_a_new_question_enters_with_its_id_tag_and_image():
    """FR-077, US14-AS1: a new 10.° question enters with `TG10-<hash>`, the bank's fields, its
    demand as a tag and its image under the course's assets; an 11.° question is another
    course's; a null `duda` is no doubt."""
    question = _question(image="conicas_01_02.png", duda=None)
    eleven = _question(grade=11, topic="Funciones", subtopic="dominio y rango")
    bank, problems, waiting = _compose(
        batches=[("conicas_01.json", [question, eleven])], images={"conicas_01_02.png"}
    )
    assert problems == [] and waiting == []
    assert bank == [
        {
            "id": new_id(
                TRIGONOMETRIA_COURSE, question["topic"], question["content"], question["options"]
            ),
            "content": question["content"],
            "difficulty": 800,
            "topic": "Geometría analítica y cónicas",
            "subtopic": "parábola",
            "options": question["options"],
            "correct_option": "$\\left(0,3\\right)$",
            "tags": ["Rutina"],
            "image_url": "items/assets/trigonometria/conicas_01_02.webp",
        }
    ]
    assert bank[0]["id"].startswith("TG10-") and len(bank[0]["id"]) == len("TG10-") + 10


def test_spec008_tg_a_new_question_is_checked_against_the_10_map():
    """FR-077, FR-078: a 10.° question off the 10.° map, without its image or with a doubt does
    not enter; the same question twice is one."""
    _, problems, _ = _compose(batches=[("a.json", [_question(subtopic="la hipérbola")])])
    assert problems and "lista cerrada" in problems[0]
    _, problems, _ = _compose(batches=[("a.json", [_question(image="falta.png")])])
    assert problems and "nuevos/img" in problems[0]
    bank, problems, waiting = _compose(batches=[("a.json", [_question(duda="¿clave?")])])
    assert bank == [] and problems == [] and waiting == ["a.json #1: ¿clave?"]
    _, problems, _ = _compose(batches=[("a.json", [_question()]), ("b.json", [_question()])])
    assert problems == ["b.json #1: la misma pregunta que a.json #1"]


def test_spec008_tg_a_published_item_never_leaves():
    """FR-077 (FR-011): a published id no source yields any more stays, retired, as it was."""
    old = _base("trig9")
    bank, problems, _ = _compose(published=["trig9"], previous={"trig9": old})
    assert problems == [] and bank == [{**old, "retired": True}]
    _, problems, _ = _compose(published=["TG10-0000000000"])
    assert problems and "FR-011" in problems[0]


def test_spec008_tg_the_script_writes_and_checks_the_bank(tmp_path, monkeypatch, capsys):
    """FR-076, FR-077: the script writes the bank and each image as WebP under the course's
    assets; `--check` fails until the bank is, byte for byte, its output."""
    pytest.importorskip("PIL")
    from PIL import Image

    new = tmp_path / "nuevos"
    (new / "img").mkdir(parents=True)
    Image.new("RGB", (2400, 1200), "white").save(new / "img" / "conicas_01_02.png")
    question = _question(image="conicas_01_02.png")
    (new / "conicas_01.json").write_text(json.dumps({"items": [question]}), encoding="utf-8")
    base = tmp_path / "trigonometria_base.json"
    base.write_text(json.dumps([_base()]), encoding="utf-8")
    manifest = tmp_path / "id_manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    bank = tmp_path / f"{COURSE_ID}.json"
    demand = tmp_path / "demanda_existentes.json"
    demand.write_text(
        json.dumps([{"id": "trig1", "banco": COURSE_ID, "demanda": "rutina", "duda": None}]),
        encoding="utf-8",
    )
    for name, value in {
        "NEW": new,
        "BASE": base,
        "DEMAND": demand,
        "BANK": bank,
        "MANIFEST": manifest,
        "ROOT": tmp_path,
    }.items():
        monkeypatch.setattr(script, name, value)
    monkeypatch.setattr(script.sys, "argv", ["build_trigonometria_bank.py", "--check"])
    assert script.main() == 1  # no bank yet
    monkeypatch.setattr(script.sys, "argv", ["build_trigonometria_bank.py"])
    assert script.main() == 0
    items = json.loads(bank.read_text(encoding="utf-8"))
    assert [i["id"] for i in items][0] == "trig1" and len(items) == 2
    webp = tmp_path / items[1]["image_url"]
    assert items[1]["image_url"].startswith("items/assets/trigonometria/")
    with Image.open(webp) as picture:
        assert max(picture.size) == 1600
    monkeypatch.setattr(script.sys, "argv", ["build_trigonometria_bank.py", "--check"])
    assert script.main() == 0
    bank.write_text(bank.read_text(encoding="utf-8").replace("800", "810"), encoding="utf-8")
    assert script.main() == 1
    assert "no es la salida del generador" in capsys.readouterr().out


def test_spec008_tg_the_committed_bank_is_the_generators_output():
    """FR-076, FR-077, US14-AS1: the committed bank is the generator's output; it starts with the
    base, as written; the manifest binds each id to the course and its topic; each image it names
    is served."""
    text, problems, waiting = script.build()
    assert problems == [] and waiting == []
    assert script.BANK.read_text(encoding="utf-8") == text
    bank = json.loads(text)
    base = json.loads(script.BASE.read_text(encoding="utf-8"))
    assert [{k: v for k, v in i.items() if k != "tags"} for i in bank[: len(base)]] == base
    manifest = json.loads((ROOT / "items" / "id_manifest.json").read_text(encoding="utf-8"))
    for item in bank:
        assert manifest[item["id"]][:2] == [COURSE_ID, item["topic"]], item["id"]
        if item.get("image_url"):
            assert (ROOT / item["image_url"]).is_file(), item["image_url"]


def test_spec008_tg_encargo_03_fills_the_two_empty_topics():
    """FR-078, US14-AS1: the 10.° course's items are all on its map, and encargo 03 brings
    oblique triangles to 25 items and analytic geometry and conics from 0 to 40; with the 8 of
    calidad_conicas_01 (QA 2026-12-11: a step takes 5 answers) every conics subtopic has 6. The
    preuniversity questions adapted on 2026-12-22 add 2 oblique triangles, and the short steps'
    questions of 2026-12-23 (delivery VP) 4 oblique triangles and 32 conics."""
    bank = json.loads(script.BANK.read_text(encoding="utf-8"))
    for item in bank:
        reserved = item.get("reserved") is True  # spec 008 DE: entry topics
        problem = map_problem(item["topic"], item.get("subtopic"), reserved=reserved)
        assert problem is None, item["id"]
    live = [i for i in bank if not i.get("retired")]
    count = {t: sum(1 for i in live if i["topic"] == t) for t in TRIGONOMETRIA_TOPICS}
    assert count["Triángulos oblicuángulos"] == 31
    assert count["Geometría analítica y cónicas"] == 80
    conics = {i["subtopic"] for i in live if i["topic"] == "Geometría analítica y cónicas"}
    assert conics == set(TRIGONOMETRIA_TOPICS["Geometría analítica y cónicas"])


def test_spec008_tg_the_olympiads_copy_the_new_questions():
    """FR-078, US14-AS2: Olimpiada 10.° and 11.° copy every new 10.° question, as they copy the
    rest of the course (FR-038)."""
    bank = json.loads(script.BANK.read_text(encoding="utf-8"))
    # DE: reserved, not copied
    new = [i for i in bank if i["id"].startswith("TG10-") and not i.get("reserved")]
    live = [i for i in new if not i.get("retired")]
    # encargo 03 (60), the first cycle of the content map (RC, 15), encargo 06 (46), 08 (28) and
    # calidad_conicas_01 (8), the 31 adapted preuniversity questions (2026-12-22) and the 64 of
    # the short steps (VP, 2026-12-23); the bank review of 2026-12-24 rewrote 32 of them, whose
    # old ids stay retired (FR-011) and are still copied
    assert len(live) == 252
    assert len(new) == 284
    new = [i["id"] for i in new]
    for grade in ("10", "11"):
        path = ROOT / "items" / "bank" / "semillero" / f"olimpiada_{grade}.json"
        ids = {i["id"] for i in json.loads(path.read_text(encoding="utf-8"))}
        assert {f"OLI{grade}-{ident}" for ident in new} <= ids, grade


def _rate_of_change_goals(bank: list[dict], goals: dict[str, int], prefix: str) -> None:
    """FR-082: each subtopic of the content map's first cycle holds its goal of live items, at
    least two of difficulty ≥ 1100, and at most half of its new questions are routine."""
    for subtopic, goal in goals.items():
        live = [i for i in bank if i.get("subtopic") == subtopic and not i.get("retired")]
        assert len(live) >= goal, subtopic
        assert sum(1 for i in live if i["difficulty"] >= 1100) >= 2, subtopic
        new = [i for i in live if i["id"].startswith(prefix)]
        assert new and all(len(i["tags"]) == 1 for i in new), subtopic
        assert sum(1 for i in new if i["tags"] == ["Rutina"]) * 2 <= len(new), subtopic


def test_spec008_rc_rate_of_change_reaches_the_maps_goals_in_10():
    """FR-082, US16-AS1: «modelación de fenómenos periódicos» (T10.F3) and «razón de cambio»
    (T10.F4) reach the content map's goals."""
    bank = json.loads(script.BANK.read_text(encoding="utf-8"))
    goals = {"modelación de fenómenos periódicos": 8, "razón de cambio": 7}
    _rate_of_change_goals(bank, goals, "TG10-")


def test_spec008_tg_the_base_carries_its_demand_as_a_tag():
    """Encargo 07: each base item carries the demand the planner decided as its one tag, written
    as a new question's (before the image); a live base item with no demand, a demand still
    carrying a doubt, or one for an id the base does not hold stops the build; a retired item may
    lack it."""
    rows = [
        {"id": "trig1", "banco": COURSE_ID, "demanda": "modelacion", "duda": None},
        {"id": "trig2", "banco": COURSE_ID, "demanda": "rutina", "duda": None},
        {"id": "PC11-q1", "banco": "precalculo_calculo", "demanda": "rutina", "duda": None},
    ]
    base = [_base("trig1", image_url="a.webp"), _base("trig2"), _base("trig3", retired=True)]
    bank, problems, _ = compose(base, [], set(), [], {}, rows)
    assert problems == []
    assert bank[0]["tags"] == ["Modelación"] and list(bank[0])[-2:] == ["tags", "image_url"]
    assert bank[1]["tags"] == ["Rutina"] and "tags" not in bank[2]
    _, problems, _ = compose([_base("trig1"), _base("trig4")], [], set(), [], {}, rows)
    assert problems == [
        "trig4: le falta la demanda en demanda_existentes.json",
        "demanda trig2: no está en el banco",
    ]
    doubt = [{"id": "trig1", "banco": COURSE_ID, "demanda": "rutina", "duda": "¿mod?"}]
    _, problems, _ = compose([_base("trig1")], [], set(), [], {}, doubt)
    assert problems[0] == "demanda trig1: tiene duda; la decide el planeador"
    wrong = [{"id": "trig1", "banco": COURSE_ID, "demanda": "calculo", "duda": None}]
    _, problems, _ = compose([_base("trig1")], [], set(), [], {}, wrong)
    assert problems[0].startswith("demanda trig1: debe ser una de")


def test_spec008_tg_and_pc_every_live_item_carries_one_demand():
    """Encargo 07 (REVISION_ENTREGA_5): in both 10.°–11.° banks every live item carries exactly
    one demand tag, so a report can count them; the 204 inherited items carry the planner's
    decisions — 183 routine, 20 modelling, 1 argumentation."""
    from src.domain.bank.nuevos_10_11 import DEMAND_TAGS

    rows = json.loads(script.DEMAND.read_text(encoding="utf-8"))
    decided = {r["id"]: DEMAND_TAGS[r["demanda"]] for r in rows}
    inherited: dict[str, int] = {}
    for course in (COURSE_ID, "precalculo_calculo"):
        items = json.loads((ROOT / "items" / "bank" / f"{course}.json").read_text("utf-8"))
        for item in items:
            if item["id"] in decided:
                assert item["tags"] == [decided[item["id"]]], item["id"]
                inherited[item["tags"][0]] = inherited.get(item["tags"][0], 0) + 1
            elif not item.get("retired"):
                assert len(item.get("tags", [])) == 1, item["id"]
                assert item["tags"][0] in DEMAND_TAGS.values(), item["id"]
    assert inherited == {"Rutina": 183, "Modelación": 20, "Argumentación": 1}
