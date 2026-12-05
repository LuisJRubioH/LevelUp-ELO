"""
Spec 006 BK: the copy of a phase and the proof that it restores (`scripts/backup_phase.py`).

On a migrated source with a phase in it — a test, a submission, a sheet waiting on paper, an
exam photo in the bucket, a grade changed by hand — the backup records what it copied; the
verification restores it into an empty database and finds the same; a damaged copy, a copy that
does not match its record or a cited photo missing from the bucket copy fails.

Needs POSTGRES_TEST_DATABASE_URL (a local disposable server whose role may create databases),
`pg_dump`/`pg_restore` and `gpg` on the PATH; skipped otherwise.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import uuid
from urllib.parse import urlsplit, urlunsplit

import psycopg2
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
_PG_URL = os.environ.get("POSTGRES_TEST_DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not _PG_URL or not all(shutil.which(t) for t in ("pg_dump", "pg_restore", "gpg")),
    reason="Requiere POSTGRES_TEST_DATABASE_URL, pg_dump/pg_restore y gpg.",
)

PHOTO_PATH = "77/bk-exam/0f1e2d3c.jpg"
PROCEDURE_PATH = "77/bk-proc/a1b2c3d4.jpg"
STUDENT = "bk_estudiante_privado"


def _url_for(database):
    parts = urlsplit(_PG_URL)
    return urlunsplit(parts._replace(path=f"/{database}"))


def _execute(url, statement, params=()):
    conn = psycopg2.connect(url, sslmode="disable")
    try:
        with conn.cursor() as cur:
            cur.execute(statement, params)
            row = cur.fetchone() if cur.description else None
        conn.commit()
        return row
    finally:
        conn.close()


class _Databases:
    def __init__(self):
        self.names = []
        self.admin = psycopg2.connect(_PG_URL, sslmode="disable")
        self.admin.autocommit = True

    def new(self, kind):
        name = f"bk_{kind}_{uuid.uuid4().hex[:8]}"
        with self.admin.cursor() as cur:
            cur.execute(f'CREATE DATABASE "{name}"')
        self.names.append(name)
        return _url_for(name)

    def drop(self):
        with self.admin.cursor() as cur:
            for name in self.names:
                cur.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
        self.admin.close()


@pytest.fixture(scope="module")
def dbs():
    databases = _Databases()
    try:
        yield databases
    finally:
        databases.drop()


@pytest.fixture(scope="module")
def phase(dbs):
    """A migrated source holding one phase; returns (url, template id)."""
    source = dbs.new("source")
    env = dict(
        os.environ,
        DATABASE_URL=source,
        MIGRATION_DATABASE_URL=source,
        DATABASE_SSLMODE="disable",
        ENVIRONMENT="development",
        RUN_MIGRATIONS="1",
    )
    proc = subprocess.run(
        [sys.executable, "scripts/migrate.py"], cwd=ROOT, env=env, capture_output=True, text=True
    )
    assert proc.returncode == 0, (proc.stdout + proc.stderr)[-2000:]
    student = _execute(
        source,
        "INSERT INTO users (username, password_hash, role, approved)"
        " VALUES (%s, 'x', 'student', 1) RETURNING id",
        (STUDENT,),
    )[0]
    teacher = _execute(source, "SELECT id FROM users WHERE role = 'teacher' ORDER BY id LIMIT 1")[0]
    template = _execute(
        source,
        "INSERT INTO exam_templates (teacher_id, course_id, title, item_ids)"
        " VALUES (%s, 'olimpiada_9', 'Fase 1 · 9.°', '[]') RETURNING id",
        (teacher,),
    )[0]
    _execute(
        source,
        "INSERT INTO exam_sessions (user_id, course_id, n_questions, correct_count, score_pct,"
        " exam_template_id, ran_out) VALUES (%s, 'olimpiada_9', 10, 7, 70, %s, 1)",
        (student, template),
    )
    _execute(
        source,
        "INSERT INTO active_exam_sessions (id, user_id, course_id, exam_template_id, item_ids,"
        " expires_at, paper_by) VALUES ('bk-paper', %s, 'olimpiada_9', %s, '[]',"
        " NOW() + INTERVAL '1 year', %s)",
        (student, template, teacher),
    )
    question = _execute(
        source,
        "INSERT INTO exam_open_questions (template_id, position, kind, statement)"
        " VALUES (%s, 1, 'procedure', 'Demuestra') RETURNING id",
        (template,),
    )[0]
    answer = _execute(
        source,
        "INSERT INTO exam_open_answers (session_id, template_id, question_id, user_id,"
        " storage_url, file_hash, submitted_at) VALUES ('bk-done', %s, %s, %s, %s, 'h', NOW())"
        " RETURNING id",
        (template, question, student, PHOTO_PATH),
    )[0]
    _execute(
        source,
        "INSERT INTO exam_open_grade_changes (answer_id, changed_by, grade_after, reason)"
        " VALUES (%s, %s, '{\"correct\"}', 'revisión del comité')",
        (answer, teacher),
    )
    item = _execute(source, "SELECT id FROM items ORDER BY id LIMIT 1")[0]
    _execute(
        source,
        "INSERT INTO procedure_submissions (student_id, item_id, item_content, storage_url)"
        " VALUES (%s, %s, 'enunciado', %s)",
        (student, item, PROCEDURE_PATH),
    )
    return source, template


def _run(*args, env=None):
    proc = subprocess.run(
        [sys.executable, "scripts/backup_phase.py", *args],
        cwd=ROOT,
        env=env or {k: v for k, v in os.environ.items() if k != "BACKUP_PASSPHRASE"},
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout + proc.stderr


def _backup(source, out, *extra, env=None):
    return _run(
        "backup",
        "--database-url",
        source,
        "--sslmode",
        "disable",
        "--out",
        str(out),
        "--label",
        "fase 1, antes",
        *extra,
        env=env,
    )


def _verify(backup, scratch, *extra, env=None):
    return _run(
        "verify",
        *extra,
        "--backup",
        str(backup),
        "--scratch-url",
        scratch,
        "--scratch-sslmode",
        "disable",
        env=env,
    )


def _add_bucket(directory, paths):
    """What scripts/backup_storage_bucket.py leaves: objects/ and manifest.json; then the sums."""
    from backup_phase import write_sums

    objects = []
    for path in paths:
        body = f"foto {path}".encode()
        target = os.path.join(directory, "procedimientos", "objects", *path.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as fh:
            fh.write(body)
        objects.append(
            {"path": path, "size": len(body), "sha256": hashlib.sha256(body).hexdigest()}
        )
    with open(os.path.join(directory, "procedimientos", "manifest.json"), "w") as fh:
        json.dump({"bucket": "procedimientos", "objects": objects}, fh)
    write_sums(directory)


def test_spec006_bk_a_phase_backup_restores_with_the_same_content(phase, dbs, tmp_path):
    source, template = phase
    out = tmp_path / "fase1-antes"
    code, log = _backup(source, out, "--templates", str(template))
    assert code == 0, log[-3000:]
    meta = json.loads((out / "meta.json").read_text())
    assert meta["shared_snapshot"] is True and meta["label"] == "fase 1, antes"
    summary = meta["templates"][str(template)]
    assert summary == {
        "found": True,
        "title": "Fase 1 · 9.°",
        "course_id": "olimpiada_9",
        "submitted": 1,
        "students": 1,
        "ran_out": 1,
        "paper": 0,
        "running": 1,
        "paper_waiting": 1,
        "open_answers": 1,
        "photos": 1,
        "photos_in_bucket": 1,
        "grade_changes": 1,
        "paper_captures": 0,
    }
    assert meta["tables"]["exam_sessions"][0] >= 1 and meta["stored_photos"] == 2
    # FR-132: counts on the screen, never a student nor a stored path.
    assert STUDENT not in log and PHOTO_PATH not in log and "revisión" not in log

    # The phase goes on after the copy: the copy is compared with its own record.
    _execute(
        source,
        "INSERT INTO exam_sessions (user_id, course_id, n_questions, correct_count, score_pct,"
        " exam_template_id) SELECT id, 'olimpiada_9', 10, 9, 90, %s FROM users"
        " WHERE username = %s",
        (template, STUDENT),
    )
    _add_bucket(str(out), [PHOTO_PATH, PROCEDURE_PATH])
    code, log = _verify(out, dbs.new("scratch"))
    assert code == 0, log[-3000:]
    assert "RESULT: PASS" in log and "resumen de la prueba" in log
    assert STUDENT not in log and PHOTO_PATH not in log


def test_spec006_bk_an_encrypted_backup_decrypts_and_restores(phase, dbs, tmp_path):
    source, template = phase
    env = dict(os.environ, BACKUP_PASSPHRASE="una frase larga de prueba")
    out = tmp_path / "fase1-despues"
    code, log = _backup(source, out, "--templates", str(template), "--encrypt", env=env)
    assert code == 0, log[-3000:]
    encrypted = tmp_path / "fase1-despues.tar.gz.gpg"
    assert encrypted.exists() and not out.exists()
    assert not (tmp_path / "fase1-despues.tar.gz").exists()
    assert b"PGDMP" not in encrypted.read_bytes()[:4096]

    code, log = _verify(encrypted, dbs.new("scratch"), "--database-only", env=env)
    assert code == 0, log[-3000:]
    assert "copia sin bucket" in log

    wrong = dict(env, BACKUP_PASSPHRASE="otra frase cualquiera")
    code, log = _verify(encrypted, dbs.new("scratch"), env=wrong)
    assert code == 1 and "[FAIL] descifrado" in log

    short = dict(env, BACKUP_PASSPHRASE="corta")
    code, log = _backup(source, tmp_path / "otra", "--encrypt", env=short)
    assert code != 0 and "BACKUP_PASSPHRASE" in log


def test_spec006_bk_a_damaged_backup_fails_its_verification(phase, dbs, tmp_path):
    from backup_phase import write_sums

    source, template = phase
    out = tmp_path / "copia"
    code, log = _backup(source, out, "--templates", str(template))
    assert code == 0, log[-3000:]

    # A file changed after the copy: the sums catch it before any restore.
    damaged = tmp_path / "danada"
    shutil.copytree(out, damaged)
    with open(damaged / "public.dump", "r+b") as fh:
        fh.seek(-64, os.SEEK_END)
        fh.write(b"\0" * 16)
    code, log = _verify(damaged, dbs.new("scratch"))
    assert code == 1 and "[FAIL] SHA256SUMS" in log

    # A copy that does not hold what its record says: the restored content tells.
    mismatch = tmp_path / "otra-cuenta"
    shutil.copytree(out, mismatch)
    meta = json.loads((mismatch / "meta.json").read_text())
    meta["tables"]["exam_sessions"][0] += 1
    meta["templates"][str(template)]["submitted"] += 1
    (mismatch / "meta.json").write_text(json.dumps(meta))
    write_sums(str(mismatch))
    code, log = _verify(mismatch, dbs.new("scratch"))
    assert code == 1
    assert "[FAIL] cada tabla con sus filas y su huella" in log
    assert f"[FAIL] resumen de la prueba {template}" in log
    assert "[PASS] pg_restore sin errores" in log

    # Only into an empty database, never a remote one by default, never the source.
    code, log = _verify(out, source)
    assert code != 0 and "Refusing" in log
    used = dbs.new("scratch")
    _execute(used, "CREATE TABLE ya_hay_algo (id INT)")
    code, log = _verify(out, used)
    assert code == 1 and "[FAIL] la base de prueba está vacía" in log
    code, log = _verify(out, "postgresql://u:p@db.example.org:5432/scratch")
    assert code != 0 and "not local" in log

    # A folder that is not empty is never written into.
    code, log = _backup(source, out)
    assert code != 0 and "not empty" in log


def test_spec006_bk_every_cited_photo_is_in_the_bucket_copy(phase, dbs, tmp_path):
    from backup_storage_bucket import _expected

    source, _template = phase
    _catalogue, referenced = _expected(source, "disable", "procedimientos")
    assert {PHOTO_PATH, PROCEDURE_PATH} <= referenced

    out = tmp_path / "sin-foto"
    code, log = _backup(source, out)
    assert code == 0, log[-3000:]
    _add_bucket(str(out), [PROCEDURE_PATH])
    code, log = _verify(out, dbs.new("scratch"))
    assert code == 1
    assert "[FAIL] cada foto citada por la copia restaurada está en el bucket" in log
    assert PHOTO_PATH not in log

    # A copy without the bucket while the database cites photos does not pass either.
    bare = tmp_path / "sin-bucket"
    code, log = _backup(source, bare)
    assert code == 0, log[-3000:]
    code, log = _verify(bare, dbs.new("scratch"))
    assert code == 1 and "[FAIL] fotos citadas por la copia" in log
    code, log = _verify(bare, dbs.new("scratch"), "--database-only")
    assert code == 0 and "2 fotos sin comprobar" in log, log[-3000:]


def test_spec006_bk_the_copy_and_its_record_see_the_same_moment(phase, dbs, tmp_path):
    """Students keep answering while the copy is taken: the dump and the counts share one
    snapshot, so the restored copy matches its record however many rows arrived meanwhile."""
    import threading

    source, template = phase
    stop = threading.Event()
    written = []

    def answer():
        conn = psycopg2.connect(source, sslmode="disable")
        conn.autocommit = True
        try:
            with conn.cursor() as cur:
                while not stop.is_set():
                    cur.execute(
                        "INSERT INTO exam_sessions (user_id, course_id, n_questions,"
                        " correct_count, score_pct) SELECT id, 'olimpiada_9', 10, 5, 50"
                        " FROM users WHERE username = %s",
                        (STUDENT,),
                    )
                    written.append(1)
        finally:
            conn.close()

    writer = threading.Thread(target=answer)
    writer.start()
    try:
        out = tmp_path / "en-vivo"
        code, log = _backup(source, out, "--templates", str(template))
    finally:
        stop.set()
        writer.join()
    assert code == 0, log[-3000:]
    assert len(written) > 10
    recorded = json.loads((out / "meta.json").read_text())["tables"]["exam_sessions"][0]
    live = _execute(source, "SELECT COUNT(*) FROM exam_sessions")[0]
    assert recorded < live
    code, log = _verify(out, dbs.new("scratch"), "--database-only")
    assert code == 0, log[-3000:]
