"""
scripts/load_test_exam.py — ensayo de carga de una prueba de la olimpiada (spec 006 LT).

Cientos de estudiantes presentan la misma prueba a la vez, por la API HTTP real: entran con su
documento, abren la prueba, marcan cada respuesta (que se guarda en el servidor al marcarla),
algunos se caen a mitad y la retoman, suben la foto del procedimiento y envían. Al final, un
informe con los tiempos de cada paso, los errores y un veredicto.

    # Todo en esta máquina: un servidor propio sobre una base desechable.
    python scripts/load_test_exam.py local --students 100

    # Contra un entorno de ensayo (NUNCA producción), en dos pasos:
    LOAD_ADMIN_USER=admin LOAD_ADMIN_PASSWORD=… python scripts/load_test_exam.py prepare \\
        --base-url https://ensayo.example.org --confirm ensayo.example.org \\
        --students 400 --institutions 12 --grade 8 --plan ensayo.json
    python scripts/load_test_exam.py run --plan ensayo.json --confirm ensayo.example.org \\
        --ramp 120 --think 3-10 --report ensayo-informe.json

`prepare` crea, por la API del administrador, una docente, un grupo por institución con la materia
Olimpiada del grado, los estudiantes inventados (importados como lo hará el formulario, con fin de
acceso en pocos días) y una prueba asignada, y deja en `--plan` sus credenciales inventadas. `run`
los hace presentar la prueba. El script nunca lee `DATABASE_URL`: solo habla HTTP con el destino.

Se niega a correr contra producción (`levelup-elo.onrender.com`) y contra cualquier `*.vercel.app`,
porque el frontend reenvía `/api` a la API de producción; cualquier otro destino que no sea esta
máquina pide escribir su nombre en `--confirm`.

Lo que este ensayo NO cubre, y hay que tener presente al leerlo:
  - El navegador: no carga el frontend ni las imágenes de las preguntas, solo las llamadas a la
    API que hace la prueba.
  - El tiempo de pensar se comprime (`--think`): en la fase real, 20 preguntas en 60 minutos son
    unos 3 minutos por pregunta; aquí, segundos. El ensayo pide más por segundo que la realidad.
  - Todos los estudiantes salen de una IP: cuenta para el límite global de ingresos por minuto
    (300), que en la realidad también comparten. Un ingreso rechazado se reintenta como lo haría
    una persona, y el informe cuenta cada rechazo.
  - Si el destino tiene una clave de IA, cada foto enviada pasa por el modelo de visión, que cobra:
    use `--no-photo` o un entorno de ensayo sin clave.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import io
import json
import os
import random
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# FR-123: the production API, and every Vercel deployment (its rewrite sends /api to production).
PRODUCTION_HOSTS = {"levelup-elo.onrender.com"}
PRODUCTION_SUFFIXES = (".vercel.app",)
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}

GRADE_WORDS = {6: "Sexto", 7: "Séptimo", 8: "Octavo", 9: "Noveno", 10: "Décimo", 11: "Undécimo"}
SHORT = {"kind": "short", "statement": "¿Cuánto es 10 ÷ 4?", "accepted_answers": ["5/2"]}
PROCEDURE = {
    "kind": "procedure",
    "statement": "Demuestra que la suma de dos números pares es par.",
    "reference_solution": "2a + 2b = 2(a + b).",
}
_HEADER = ["Número de documento", "Nombres", "Apellidos", "Grado que cursas en 2027", "Institución"]
_SURNAMES = "Pérez Gómez Rodríguez López Martínez García Sánchez Ramírez Torres Rojas".split()
_NAMES = "Ana Bruno Carla Diego Elena Felipe Gloria Hugo Inés Julián Karen Luis".split()

# FR-126: the verdict. A step's 95th percentile, in seconds, at or under its bound; no server error
# (5xx), no request without an answer, and every student's test submitted.
P95_BOUNDS = {
    "login": 5.0,
    "pending": 2.0,
    "start": 3.0,
    "resume": 3.0,
    "save": 1.0,
    "save_open": 1.0,
    "photo": 5.0,
    "submit": 5.0,
    "health": 1.0,
}
STEPS = list(P95_BOUNDS)
LOGIN_TRIES = 6  # a refused sign-in (429) is tried again, as a person would, up to this many times


# ── Pure parts (tested on their own) ────────────────────────────────────────────────────────


def refuse_target(base_url: str, confirm: str | None) -> str | None:
    """FR-123: why the rehearsal must not run against `base_url`, or None when it may.

    Production — the API's host, or any Vercel deployment — is refused whatever `confirm` says.
    This machine needs no confirmation; any other host must be named exactly in `confirm`.
    """
    parts = urlsplit(base_url)
    host = (parts.hostname or "").lower().rstrip(".")
    if parts.scheme not in ("http", "https") or not host:
        return f"«{base_url}» no es una URL http(s) con un servidor."
    if host in PRODUCTION_HOSTS or host.endswith(PRODUCTION_SUFFIXES):
        return f"«{host}» es producción: el ensayo de carga nunca corre contra producción."
    if host in LOCAL_HOSTS:
        return None
    if (confirm or "").strip().lower().rstrip(".") != host:
        return f"Para correr contra «{host}», escriba exactamente ese nombre en --confirm."
    return None


def parse_range(text: str) -> tuple[float, float]:
    """`"3-10"` → (3.0, 10.0); `"5"` → (5.0, 5.0). Seconds, never negative."""
    low, _, high = text.partition("-")
    a, b = float(low), float(high or low)
    if a < 0 or b < a:
        raise argparse.ArgumentTypeError(f"«{text}» no es un rango de segundos como 3-10.")
    return a, b


def synthetic_identifications(count: int, rng: random.Random) -> list[str]:
    """`count` distinct invented document numbers of ten digits, all starting with 9."""
    base = rng.randrange(10**8) * 10**1
    width = 10**9 // max(count, 1)
    return [str(9_000_000_000 + (base + n * width) % 10**9) for n in range(count)]


def percentile(values: list[float], p: float) -> float | None:
    """The `p`-th percentile (0–100) by the nearest-rank method; None for no values."""
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, -(-len(ordered) * p // 100))
    return ordered[int(rank) - 1]


@dataclass
class Recorder:
    """Every request the virtual students made: (step, HTTP status — 0 without an answer —,
    seconds), and how each student ended."""

    calls: list[tuple[str, int, float]] = field(default_factory=list)
    outcomes: dict[str, int] = field(default_factory=dict)

    def call(self, step: str, status: int, seconds: float) -> None:
        self.calls.append((step, status, seconds))

    def outcome(self, name: str) -> None:
        self.outcomes[name] = self.outcomes.get(name, 0) + 1


def summarize(recorder: Recorder, students: int, wall_seconds: float) -> dict:
    """FR-126: per step, how many requests, how many answered 2xx, the others by status, and the
    50th, 95th and 99th percentile and the maximum of the answered ones; then the verdict."""
    steps: dict = {}
    for name in STEPS:
        mine = [(s, t) for step, s, t in recorder.calls if step == name]
        if not mine:
            continue
        timed = [t for s, t in mine if s]
        errors: dict = {}
        for s, _ in mine:
            if not 200 <= s < 300:
                errors[str(s)] = errors.get(str(s), 0) + 1
        steps[name] = {
            "requests": len(mine),
            "ok": sum(1 for s, _ in mine if 200 <= s < 300),
            "errors": errors,
            "p50": _round(percentile(timed, 50)),
            "p95": _round(percentile(timed, 95)),
            "p99": _round(percentile(timed, 99)),
            "max": _round(max(timed) if timed else None),
        }
    submitted = recorder.outcomes.get("submitted", 0)
    failures = []
    for name, row in steps.items():
        if row["p95"] is not None and row["p95"] > P95_BOUNDS[name]:
            failures.append(f"{name}: p95 {row['p95']} s > {P95_BOUNDS[name]} s")
        server = sum(n for code, n in row["errors"].items() if code.startswith("5"))
        if server:
            failures.append(f"{name}: {server} errores del servidor (5xx)")
        if row["errors"].get("0"):
            failures.append(f"{name}: {row['errors']['0']} peticiones sin respuesta")
    if submitted < students:
        failures.append(f"{students - submitted} de {students} estudiantes no enviaron la prueba")
    requests = len(recorder.calls)
    return {
        "students": students,
        "submitted": submitted,
        "outcomes": dict(sorted(recorder.outcomes.items())),
        "wall_seconds": round(wall_seconds, 1),
        "requests": requests,
        "requests_per_second": round(requests / wall_seconds, 1) if wall_seconds else None,
        "steps": steps,
        "passed": not failures,
        "failures": failures,
    }


def _round(value: float | None) -> float | None:
    return None if value is None else round(value, 3)


def format_report(summary: dict) -> str:
    """The summary as the table printed at the end of a run."""
    lines = [
        f"Estudiantes: {summary['students']} · enviaron: {summary['submitted']} · "
        f"{summary['requests']} peticiones en {summary['wall_seconds']} s "
        f"({summary['requests_per_second']}/s)",
        "",
        f"{'paso':<10}{'pet.':>7}{'ok':>7}{'p50':>8}{'p95':>8}{'p99':>8}{'máx':>8}  errores",
    ]
    for name, row in summary["steps"].items():
        cells = [row[k] if row[k] is not None else "—" for k in ("p50", "p95", "p99", "max")]
        errors = ", ".join(f"{code}×{n}" for code, n in sorted(row["errors"].items())) or "—"
        lines.append(
            f"{name:<10}{row['requests']:>7}{row['ok']:>7}"
            + "".join(f"{c:>8}" for c in cells)
            + f"  {errors}"
        )
    lines.append("")
    if summary["passed"]:
        lines.append("Veredicto: APROBADO")
    else:
        lines.append("Veredicto: NO APROBADO")
        lines.extend(f"  - {f}" for f in summary["failures"])
    return "\n".join(lines)


# ── prepare (FR-124) ─────────────────────────────────────────────────────────────────────────


def _ok(response, expected=(200, 201, 202, 204)):
    if response.status_code not in expected:
        raise SystemExit(
            f"{response.request.method} {response.request.url.path} → {response.status_code}: "
            f"{response.text[:300]}"
        )
    return response.json() if response.content else None


def _import_file(identifications: list[str], institutions: list[str], grade: int) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(_HEADER)
    for n, identification in enumerate(identifications):
        writer.writerow(
            [
                identification,
                _NAMES[n % len(_NAMES)],
                f"{_SURNAMES[n // len(_NAMES) % len(_SURNAMES)]} Ensayo",
                GRADE_WORDS[grade],
                institutions[n % len(institutions)],
            ]
        )
    return buffer.getvalue().encode("utf-8")


def _spread(items: list[dict], count: int) -> list[str]:
    """`count` item ids evenly spread over the catalogue, sorted by difficulty."""
    ordered = sorted(items, key=lambda it: (it["difficulty"], it["id"]))
    if count >= len(ordered):
        return [it["id"] for it in ordered]
    step = len(ordered) / count
    return [ordered[int(k * step)]["id"] for k in range(count)]


def prepare(
    client,
    *,
    admin_user: str,
    admin_password: str,
    students: int,
    institutions: int,
    grade: int,
    items: int,
    draw: int,
    minutes: int,
    days: int,
    seed: int | None = None,
    poll_seconds: float = 0.5,
) -> dict:
    """FR-124: everything a run needs, created through the target's own API — a teacher, one group
    per institution with the grade's olympiad course, the students imported as the form will be
    (access ending in `days`), and a test assigned to every group. Returns the plan."""
    rng = random.Random(seed)
    tag = uuid.UUID(int=rng.getrandbits(128)).hex[:8]
    admin = _ok(
        client.post("/api/auth/login", json={"username": admin_user, "password": admin_password})
    )
    admin_h = {"Authorization": f"Bearer {admin['access_token']}"}

    teacher = _ok(
        client.post(
            "/api/admin/teachers", headers=admin_h, json={"username": f"ensayo_docente_{tag}"}
        )
    )
    teacher_password = "Ensayo-" + secrets.token_urlsafe(12)
    first = _ok(
        client.post(
            "/api/auth/login",
            json={"username": teacher["username"], "password": teacher["temporary_password"]},
        )
    )
    changed = _ok(
        client.post(
            "/api/auth/password",
            headers={"Authorization": f"Bearer {first['access_token']}"},
            json={
                "current_password": teacher["temporary_password"],
                "new_password": teacher_password,
            },
        )
    )
    teacher_h = {"Authorization": f"Bearer {changed['access_token']}"}

    names = [f"Colegio Ensayo {tag} {k + 1:02d}" for k in range(institutions)]
    made = _ok(
        client.post(
            f"/api/admin/teachers/{teacher['user_id']}/groups/batch",
            headers=admin_h,
            json={"institutions": names, "grades": [grade], "olympiad": True, "dry_run": False},
        )
    )
    group_ids = [r["group_id"] for r in made["rows"] if r.get("group_id")]
    if len(group_ids) != institutions:
        raise SystemExit(f"Se esperaban {institutions} grupos y se crearon {len(group_ids)}.")

    identifications = synthetic_identifications(students, rng)
    data = _import_file(identifications, names, grade)
    last_day = (datetime.now(timezone.utc) + timedelta(days=days)).date().isoformat()
    form = {
        "mapping": json.dumps(
            {
                "identification": _HEADER[0],
                "name": [_HEADER[1], _HEADER[2]],
                "grade": _HEADER[3],
                "institution": _HEADER[4],
            }
        ),
        "batch": json.dumps({"level": "semillero", "access_until": last_day}),
        "pairing": "[]",
    }
    files = {"file": ("ensayo.csv", data, "text/csv")}
    preview = _ok(
        client.post("/api/admin/imports/preview", headers=admin_h, files=files, data=form)
    )
    if preview["counts"].get("new") != students:
        raise SystemExit(
            f"La vista previa de la importación no da {students} nuevos: {preview['counts']} "
            f"{json.dumps(preview.get('rows', [])[:2], ensure_ascii=False)[:400]}"
        )
    confirmed = _ok(
        client.post(
            "/api/admin/imports",
            headers=admin_h,
            files=files,
            data={**form, "digest": preview["digest"]},
        )
    )
    while True:
        record = _ok(client.get(f"/api/admin/imports/{confirmed['import_id']}", headers=admin_h))
        if record["state"] != "running":
            break
        time.sleep(poll_seconds)
    if record["counts"].get("created") != students:
        raise SystemExit(f"La importación terminó «{record['state']}»: {record['counts']}.")

    course_id = f"olimpiada_{grade}"
    catalogue = _ok(
        client.get("/api/teacher/items", headers=teacher_h, params={"course_id": course_id})
    )
    template = _ok(
        client.post(
            "/api/teacher/exam-templates",
            headers=teacher_h,
            json={
                "course_id": course_id,
                "title": f"Ensayo de carga {tag}",
                "time_limit_min": minutes,
                "item_ids": _spread(catalogue, items),
                "open_questions": [SHORT, PROCEDURE],
                "max_attempts": 2,
                "draw_count": draw,
            },
        )
    )
    ends = datetime.now(timezone.utc) + timedelta(days=days)
    _ok(
        client.post(
            f"/api/teacher/exam-templates/{template['id']}/assignments",
            headers=teacher_h,
            json={"group_ids": group_ids, "starts_at": None, "ends_at": ends.isoformat()},
        )
    )
    return {
        "tag": tag,
        "course_id": course_id,
        "template_id": template["id"],
        "minutes": minutes,
        "teacher": {"username": teacher["username"], "password": teacher_password},
        "institutions": names,
        # Invented documents: an imported student's username and first password are both it.
        "students": [{"username": i, "password": i} for i in identifications],
    }


# ── run (FR-125) ─────────────────────────────────────────────────────────────────────────────


@dataclass
class RunSettings:
    ramp: float = 60.0
    think: tuple[float, float] = (3.0, 10.0)
    resume_share: float = 0.1
    photo_kb: int = 300  # 0 = no procedure photo
    seed: int | None = None


def noise_photo(kilobytes: int, rng: random.Random) -> bytes:
    """A JPEG of about `kilobytes` KB that does not compress away, like a phone's photo of a page."""
    from PIL import Image

    side = max(16, int((kilobytes * 1024 / 1.6) ** 0.5))
    pixels = rng.randbytes(side * side * 3)
    buffer = io.BytesIO()
    Image.frombytes("RGB", (side, side), pixels).save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


async def _timed(recorder: Recorder, step: str, call):
    started = time.perf_counter()
    try:
        response = await call()
    except Exception:  # noqa: BLE001 — a request that got no answer counts as status 0
        recorder.call(step, 0, time.perf_counter() - started)
        return None
    recorder.call(step, response.status_code, time.perf_counter() - started)
    return response


async def _sign_in(client, recorder: Recorder, student: dict, rng: random.Random, step="login"):
    for _ in range(LOGIN_TRIES):
        response = await _timed(
            recorder,
            step,
            lambda: client.post(
                "/api/auth/login",
                json={"username": student["username"], "password": student["password"]},
            ),
        )
        if response is not None and response.status_code == 200:
            return {"Authorization": f"Bearer {response.json()['access_token']}"}
        if response is None or response.status_code != 429:
            return None
        await asyncio.sleep(rng.uniform(5, 15))  # «demasiados intentos»: wait and try again
    return None


async def take_test(make_client, plan: dict, student: dict, offset: float, cfg: RunSettings,
                    recorder: Recorder, photo: bytes | None, rng: random.Random) -> None:  # fmt: skip
    """One virtual student, from sign-in to submission (FR-125). Ends in `recorder.outcomes`."""
    await asyncio.sleep(offset)

    async def think():
        await asyncio.sleep(rng.uniform(*cfg.think))

    async with make_client() as client:
        headers = await _sign_in(client, recorder, student, rng)
        if headers is None:
            return recorder.outcome("login_failed")
        listed = await _timed(
            recorder, "pending", lambda: client.get("/api/student/exam/pending", headers=headers)
        )
        if listed is None or listed.status_code != 200:
            return recorder.outcome("pending_failed")
        if not any(p["template_id"] == plan["template_id"] for p in listed.json()):
            return recorder.outcome("not_listed")
        body = {"course_id": plan["course_id"], "template_id": plan["template_id"]}
        started = await _timed(
            recorder,
            "start",
            lambda: client.post("/api/student/exam/start", headers=headers, json=body),
        )
        if started is None or started.status_code != 200:
            return recorder.outcome("start_failed")
        exam = started.json()
        session = exam["session_id"]
        drops_at = len(exam["items"]) // 2 if rng.random() < cfg.resume_share else None
        answers = []
        for k, item in enumerate(exam["items"]):
            if k == drops_at:  # the phone drops: sign in again and open the test again
                headers = await _sign_in(client, recorder, student, rng, step="login")
                if headers is None:
                    return recorder.outcome("login_failed")
                again = await _timed(
                    recorder,
                    "resume",
                    lambda: client.post("/api/student/exam/start", headers=headers, json=body),
                )
                if again is None or again.status_code != 200:
                    return recorder.outcome("resume_failed")
                if not again.json().get("resumed") or again.json()["session_id"] != session:
                    return recorder.outcome("resume_lost")
            await think()
            choice = rng.choice(item["options"])
            answers.append({"item_id": item["id"], "selected_option": choice})
            await _timed(
                recorder,
                "save",
                lambda: client.put(
                    "/api/student/exam/saved-answer",
                    headers=headers,
                    json={"session_id": session, "item_id": item["id"], "selected_option": choice},
                ),
            )
        open_answers = []
        for question in exam.get("open_questions", []):
            await think()
            if question["kind"] == "short":
                open_answers.append({"question_id": question["id"], "text": "5/2"})
                await _timed(
                    recorder,
                    "save_open",
                    lambda: client.put(
                        "/api/student/exam/saved-open-answer",
                        headers=headers,
                        json={"session_id": session, "question_id": question["id"], "text": "5/2"},
                    ),
                )
            elif question["kind"] == "procedure" and photo is not None:
                await _timed(
                    recorder,
                    "photo",
                    lambda: client.post(
                        "/api/student/exam/open-photo",
                        headers=headers,
                        data={"session_id": session, "question_id": str(question["id"])},
                        files={"file": ("hoja.jpg", photo, "image/jpeg")},
                    ),
                )
        sent = await _timed(
            recorder,
            "submit",
            lambda: client.post(
                "/api/student/exam/submit",
                headers=headers,
                json={**body, "session_id": session, "answers": answers,
                      "open_answers": open_answers},  # fmt: skip
            ),
        )
        if sent is None or sent.status_code != 200:
            return recorder.outcome("submit_failed")
        recorder.outcome("resumed_and_submitted" if drops_at is not None else "submitted_once")
        recorder.outcome("submitted")


async def _watch_health(make_client, recorder: Recorder, stop: asyncio.Event, every=5.0):
    async with make_client() as client:
        while not stop.is_set():
            await _timed(recorder, "health", lambda: client.get("/api/health"))
            try:
                await asyncio.wait_for(stop.wait(), timeout=every)
            except asyncio.TimeoutError:
                pass


async def run(make_client, plan: dict, cfg: RunSettings, students: int | None = None) -> dict:
    """FR-125, FR-126: the plan's students (or the first `students`) take the test, their starts
    spread evenly over `cfg.ramp` seconds; returns the summary."""
    rng = random.Random(cfg.seed)
    chosen = plan["students"][: students or len(plan["students"])]
    photo = noise_photo(cfg.photo_kb, rng) if cfg.photo_kb else None
    recorder = Recorder()
    stop = asyncio.Event()
    watcher = asyncio.create_task(_watch_health(make_client, recorder, stop))
    started = time.perf_counter()
    gap = cfg.ramp / len(chosen) if chosen else 0
    await asyncio.gather(
        *(
            take_test(
                make_client,
                plan,
                s,
                k * gap,
                cfg,
                recorder,
                photo,
                random.Random(rng.getrandbits(64)),
            )  # fmt: skip
            for k, s in enumerate(chosen)
        )
    )
    wall = time.perf_counter() - started
    stop.set()
    await watcher
    return summarize(recorder, len(chosen), wall)


def _client_factory(base_url: str, timeout: float):
    import httpx

    limits = httpx.Limits(max_connections=4, max_keepalive_connections=2)
    return lambda: httpx.AsyncClient(base_url=base_url, timeout=timeout, limits=limits)


# ── local (FR-127) ───────────────────────────────────────────────────────────────────────────


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _postgres_admin_url() -> str:
    url = os.environ.get("POSTGRES_TEST_DATABASE_URL", "")
    if urlsplit(url).hostname not in LOCAL_HOSTS:
        raise SystemExit("POSTGRES_TEST_DATABASE_URL debe apuntar a un PostgreSQL local.")
    return url


def _postgres_command(statement: str) -> None:
    import psycopg2

    conn = psycopg2.connect(_postgres_admin_url())
    conn.autocommit = True
    try:
        with conn.cursor() as cursor:
            cursor.execute(statement)
    finally:
        conn.close()


def _fresh_postgres() -> str:
    """A new, empty database beside the one POSTGRES_TEST_DATABASE_URL names, dropped at the end:
    the server seeds its own admin only into an empty database."""
    name = f"ensayo_carga_{uuid.uuid4().hex[:8]}"
    try:
        _postgres_command(f"CREATE DATABASE {name}")
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(
            "No se pudo crear la base del ensayo: el usuario de POSTGRES_TEST_DATABASE_URL necesita "
            f"el permiso CREATEDB ({type(exc).__name__})."
        )
    _FRESH_DATABASES.append(name)
    return urlsplit(_postgres_admin_url())._replace(path=f"/{name}").geturl()


_FRESH_DATABASES: list[str] = []


def _drop_fresh_databases() -> None:
    while _FRESH_DATABASES:
        _postgres_command(f"DROP DATABASE IF EXISTS {_FRESH_DATABASES.pop()} WITH (FORCE)")


def _start_server(postgres: bool) -> tuple[subprocess.Popen, str, str, str]:
    """A server of this checkout on a throwaway database: a new SQLite file, or the local
    PostgreSQL named by POSTGRES_TEST_DATABASE_URL (localhost only)."""
    password = secrets.token_urlsafe(16)
    env = {
        **os.environ,
        "ENVIRONMENT": "development",
        "RUN_MIGRATIONS": "1",
        "ADMIN_USER": "admin",
        "ADMIN_PASSWORD": password,
    }
    env.pop("DATABASE_URL", None)
    for key in ("SYSTEM_AI_API_KEY", "AI_KEY_PROCEDURE", "AI_KEY_KATIA", "AI_KEY_TEACHER_ANALYSIS"):
        env.pop(key, None)  # no photo goes to a paid model from a rehearsal
    if postgres:
        env["DATABASE_URL"] = _fresh_postgres()
        env.setdefault("DATABASE_SSLMODE", "disable")
    else:
        env["DB_PATH"] = os.path.join(tempfile.mkdtemp(prefix="ensayo-carga-"), "ensayo.db")
    port = _free_port()
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "api.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],  # fmt: skip
        cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        env=env,
    )
    base_url = f"http://127.0.0.1:{port}"
    import httpx

    deadline = time.time() + 180
    while time.time() < deadline:
        if server.poll() is not None:
            raise SystemExit("El servidor local no arrancó.")
        try:
            if httpx.get(base_url + "/api/health", timeout=2).status_code == 200:
                return server, base_url, "admin", password
        except httpx.HTTPError:
            pass
        time.sleep(1)
    server.terminate()
    raise SystemExit("El servidor local no respondió en 3 minutos.")


# ── CLI ──────────────────────────────────────────────────────────────────────────────────────


def _add_prepare_args(parser) -> None:
    parser.add_argument("--students", type=int, default=100)
    parser.add_argument("--institutions", type=int, default=12)
    parser.add_argument("--grade", type=int, choices=sorted(GRADE_WORDS), default=8)
    parser.add_argument("--items", type=int, default=60, help="preguntas de la plantilla")
    parser.add_argument("--draw", type=int, default=20, help="preguntas que sortea cada intento")
    parser.add_argument("--minutes", type=int, default=60)
    parser.add_argument("--days", type=int, default=3, help="días de acceso de las cuentas")


def _add_run_args(parser) -> None:
    parser.add_argument("--ramp", type=float, default=60.0, help="segundos para que entren todos")
    parser.add_argument("--think", type=parse_range, default=(3.0, 10.0), help="p. ej. 3-10")
    parser.add_argument("--resume-share", type=float, default=0.1)
    parser.add_argument("--photo-kb", type=int, default=300)
    parser.add_argument("--no-photo", action="store_true")
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument("--report", help="archivo JSON con el informe")


def _settings(args) -> RunSettings:
    return RunSettings(
        ramp=args.ramp,
        think=args.think,
        resume_share=args.resume_share,
        photo_kb=0 if args.no_photo else args.photo_kb,
    )


def _finish(summary: dict, report: str | None) -> int:
    print(format_report(summary))
    if report:
        with open(report, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    return 0 if summary["passed"] else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    commands = parser.add_subparsers(dest="command", required=True)
    local = commands.add_parser("local", help="servidor propio y base desechable en esta máquina")
    local.add_argument("--postgres", action="store_true")
    _add_prepare_args(local)
    _add_run_args(local)
    prep = commands.add_parser("prepare", help="crea los datos del ensayo en un destino")
    prep.add_argument("--base-url", required=True)
    prep.add_argument("--confirm")
    prep.add_argument("--plan", required=True, help="archivo donde queda el plan")
    _add_prepare_args(prep)
    go = commands.add_parser("run", help="hace presentar la prueba del plan")
    go.add_argument("--plan", required=True)
    go.add_argument("--confirm")
    go.add_argument("--students", type=int, help="solo los primeros N del plan")
    _add_run_args(go)
    args = parser.parse_args(argv)

    import httpx

    if args.command == "local":
        server, base_url, user, password = _start_server(args.postgres)
        try:
            with httpx.Client(base_url=base_url, timeout=args.timeout) as client:
                plan = prepare(client, admin_user=user, admin_password=password,
                               students=args.students, institutions=args.institutions,
                               grade=args.grade, items=args.items, draw=args.draw,
                               minutes=args.minutes, days=args.days)  # fmt: skip
            summary = asyncio.run(
                run(_client_factory(base_url, args.timeout), plan, _settings(args))
            )
        finally:
            server.terminate()
            server.wait(timeout=30)
            _drop_fresh_databases()
        return _finish(summary, args.report)

    if args.command == "prepare":
        refusal = refuse_target(args.base_url, args.confirm)
        if refusal:
            raise SystemExit(refusal)
        user, password = os.environ.get("LOAD_ADMIN_USER"), os.environ.get("LOAD_ADMIN_PASSWORD")
        if not user or not password:
            raise SystemExit("Defina LOAD_ADMIN_USER y LOAD_ADMIN_PASSWORD del entorno de ensayo.")
        with httpx.Client(base_url=args.base_url, timeout=120) as client:
            plan = prepare(client, admin_user=user, admin_password=password,
                           students=args.students, institutions=args.institutions,
                           grade=args.grade, items=args.items, draw=args.draw,
                           minutes=args.minutes, days=args.days)  # fmt: skip
        plan["base_url"] = args.base_url
        with open(args.plan, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
        print(
            f"Plan en {args.plan}: {len(plan['students'])} estudiantes, prueba {plan['template_id']}."
        )
        return 0

    with open(args.plan, encoding="utf-8") as f:
        plan = json.load(f)
    refusal = refuse_target(plan["base_url"], args.confirm)
    if refusal:
        raise SystemExit(refusal)
    summary = asyncio.run(
        run(_client_factory(plan["base_url"], args.timeout), plan, _settings(args), args.students)
    )
    return _finish(summary, args.report)


if __name__ == "__main__":
    sys.exit(main())
