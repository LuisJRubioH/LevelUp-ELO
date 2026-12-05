"""Spec 006 delivery LT (US22; FR-123, FR-126): the exam load rehearsal's own rules — it never
runs against production, and its report and verdict come from what the virtual students saw."""

import random
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

import load_test_exam as lt  # noqa: E402


def test_spec006_lt_never_runs_against_production_nor_an_unconfirmed_host():
    """US22-AS2, FR-123: the production API and every Vercel deployment are refused whatever the
    confirmation says; this machine needs none; any other host only with its exact name."""
    for url in (
        "https://levelup-elo.onrender.com",
        "https://LevelUp-ELO.onrender.com/api",
        "https://luislevelupelo.vercel.app",
        "https://luislevelupelo-git-rama-luisjrubiohs-projects.vercel.app",
    ):
        host = url.split("/")[2].lower()
        assert "producción" in lt.refuse_target(url, confirm=host)
    assert lt.refuse_target("http://127.0.0.1:8000", None) is None
    assert lt.refuse_target("http://localhost:9000", None) is None
    assert "--confirm" in lt.refuse_target("https://ensayo.example.org", None)
    assert "--confirm" in lt.refuse_target("https://ensayo.example.org", "otro.example.org")
    assert lt.refuse_target("https://ensayo.example.org", "Ensayo.Example.org") is None
    assert lt.refuse_target("ensayo.example.org", "ensayo.example.org") is not None


def test_spec006_lt_the_report_counts_each_step_and_gives_a_verdict():
    """FR-126: per step the requests, the answered ones, the others by status and the percentiles
    of the answered; the verdict fails on a slow 95th percentile, a server error, a request
    without an answer or a student who did not submit — never on a sign-in refused and retried."""
    recorder = lt.Recorder()
    for k in range(1, 101):
        recorder.call("save", 204, k / 100)  # 0.01 … 1.00 s
    recorder.call("login", 429, 0.05)
    recorder.call("login", 200, 0.2)
    recorder.call("login", 200, 0.3)
    recorder.outcome("submitted")
    recorder.outcome("submitted")
    passed = lt.summarize(recorder, students=2, wall_seconds=10)
    assert passed["passed"], passed["failures"]
    assert passed["steps"]["save"] == {
        "requests": 100, "ok": 100, "errors": {}, "p50": 0.5, "p95": 0.95, "p99": 0.99, "max": 1.0,
    }  # fmt: skip
    assert passed["steps"]["login"]["errors"] == {"429": 1}
    assert passed["requests_per_second"] == 10.3
    assert "APROBADO" in lt.format_report(passed)

    for _ in range(10):
        recorder.call("save", 204, 3.0)  # now more than 5 % of the saves take 3 s
    recorder.call("submit", 503, 0.1)
    recorder.call("photo", 0, 60.0)
    failed = lt.summarize(recorder, students=3, wall_seconds=10)
    assert not failed["passed"]
    assert failed["steps"]["photo"]["p95"] is None  # an unanswered request has no time
    assert sorted(f.split(":")[0] for f in failed["failures"]) == [
        "1 de 3 estudiantes no enviaron la prueba",
        "photo",
        "save",
        "submit",
    ]
    assert "NO APROBADO" in lt.format_report(failed)


def test_spec006_lt_invented_documents_and_think_ranges():
    """FR-124: invented documents are distinct, ten digits, starting with 9; FR-125: a think time
    is a range of seconds."""
    ids = lt.synthetic_identifications(720, random.Random(7))
    assert len(set(ids)) == 720
    assert all(len(i) == 10 and i.isdigit() and i.startswith("9") for i in ids)
    assert lt.parse_range("3-10") == (3.0, 10.0) and lt.parse_range("0") == (0.0, 0.0)
    for bad in ("10-3", "-1"):
        with pytest.raises(Exception):
            lt.parse_range(bad)
    assert lt.percentile([], 95) is None and lt.percentile([4.0], 99) == 4.0
