import json
import os
import re
import time
import functools
import threading
import logging
import psycopg2
import psycopg2.errors
import psycopg2.extras
import psycopg2.pool
from psycopg2.extras import RealDictCursor
from src.infrastructure.security.hashing_service import HashingService
from src.infrastructure.storage.paths import safe_path_component
from src.infrastructure.storage.supabase_storage import SupabaseStorage
from src.domain.elo.model import expected_score
from src.domain.invitations import (
    REDEEMED,
    USED,
    invitation_status,
    new_token,
    redemption_refusal,
    valid_invitation_count,
)
from src.domain.katia.conversation import close_outcome
from src.domain.procedures import ReviewRoundSuperseded
from src.domain.bank.catalogue import course_entry, fingerprint_view
from src.domain.bank.recalibration import sync_difficulty
from src.infrastructure.persistence.course_blocks import CourseBlockConstraintError
from src.infrastructure.persistence.times import _utc_text
from src.infrastructure.persistence.univ_schema import UnivSchemaPostgres
from src.infrastructure.persistence.univ_postgres import UnivPostgres
from src.infrastructure.persistence.schema_version import (
    REPAIR_GROUPS,
    SCHEMA_VERSION,
    MigrationFailed,
    MigrationNeedsRepair,
    bank_files,
    bank_fingerprint,
    bank_item_ids,
)


logger = logging.getLogger(__name__)


def _procedure_effect(row):
    """The rating effect a student sees for a procedure (spec 001 FR-024f): the amount its latest
    grading applied; None when nobody can know, as for one graded before block 7 (FR-024h)."""
    if row["applied"] is not None:
        return float(row["applied"])
    return None


def _timing(func):
    """Decorator que mide y reporta el tiempo de ejecución de cada método."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed_ms = (time.time() - start) * 1000
        print(f"[TIMING] {func.__name__}: {elapsed_ms:.0f}ms")
        return result

    return wrapper


def _retry_on_deadlock(max_retries=2, delay=0.05):
    """Reintenta automáticamente la función si PostgreSQL detecta un deadlock.

    Tras cada intento fallido hace rollback de la conexión y espera
    `delay * intento` segundos antes de reintentar. Si se agotan los reintentos
    propaga la excepción original.
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(self, *args, **kwargs):
            last_exc = None
            for attempt in range(max_retries + 1):
                try:
                    return func(self, *args, **kwargs)
                except psycopg2.errors.DeadlockDetected as exc:
                    last_exc = exc
                    if attempt < max_retries:
                        time.sleep(delay * (attempt + 1))
            raise last_exc

        return wrapper

    return decorator


# Spec 002 FR-025: per-thread depth of @_read_only calls; connections checked out inside one run
# in autocommit (no BEGIN, no ROLLBACK). `probe` forces the liveness check on the retry.
_READ_ONLY = threading.local()


def _read_only(func):
    """Marks a repository method that only reads (spec 002 FR-025, FR-023).

    On PostgreSQL its connection runs in autocommit, so the read costs one round trip instead of
    BEGIN + query + ROLLBACK; and when the first attempt finds the connection closed by the
    server, it is repeated once on a probed connection — safe because it writes nothing
    (tests/integration/test_spec002_d2_connections.py checks that). Only for methods whose
    statements are all reads; a writer keeps its transaction.
    """

    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        depth = getattr(_READ_ONLY, "depth", 0)
        _READ_ONLY.depth = depth + 1
        try:
            try:
                return func(self, *args, **kwargs)
            except (psycopg2.OperationalError, psycopg2.InterfaceError):
                if depth:
                    raise  # the outermost read retries
                _READ_ONLY.probe = True
                try:
                    return func(self, *args, **kwargs)
                finally:
                    _READ_ONLY.probe = False
        finally:
            _READ_ONLY.depth = depth

    wrapper._read_only = True
    return wrapper


def _pg_utc(moment):
    """A moment for comparison with a TIMESTAMP column written by NOW()/CURRENT_TIMESTAMP: an
    aware datetime, so PostgreSQL converts it in the session's time zone as it did on write; a
    naive datetime is taken as UTC."""
    from datetime import timezone

    return moment if moment.tzinfo is not None else moment.replace(tzinfo=timezone.utc)


def _env_number(name, default, low, high, cast=int):
    """A bounded number from the environment; the default when absent or not a number."""
    try:
        value = cast(os.environ.get(name, default))
    except ValueError:
        value = default
    return min(max(value, low), high)


def _migrations_enabled() -> bool:
    """Indica si este proceso debe crear esquema, seeds y backfills.

    Por defecto sí, para que desarrollo local y tests no cambien. En
    despliegue se pone RUN_MIGRATIONS=0 en el proceso web y el esquema lo
    aplica un paso previo (scripts/migrate.py): ver _bootstrap_schema().
    """
    return os.environ.get("RUN_MIGRATIONS", "1").strip().lower() not in (
        "0",
        "false",
        "no",
    )


def _iso_day(value) -> str | None:
    """A DATE column as SQLite stores it (`YYYY-MM-DD`), so both engines return the same text."""
    return value.isoformat() if value is not None else None


class PostgresRepository(UnivSchemaPostgres, UnivPostgres):
    # The item bank the start syncs (spec 002 FR-016); a test points it at a copy.
    BANK_DIR = os.path.join("items", "bank")

    _URL_RE = re.compile(r"^(?:postgresql|postgres)://([^:]+):(.+)@([^:]+):(\d+)/(.+)$")

    def __init__(self):
        self.database_url = os.environ.get("DATABASE_URL")
        if not self.database_url:
            raise RuntimeError(
                "DATABASE_URL environment variable is not defined. "
                "Set it to a PostgreSQL connection string, e.g. "
                "'postgresql://user:pass@host:5432/dbname'"
            )

        # Parsear URL una sola vez y crear pool de conexiones
        m = self._URL_RE.match(self.database_url)
        if not m:
            raise RuntimeError(f"Cannot parse DATABASE_URL: {self.database_url[:20]}…")
        user, password, host, port, dbname = m.groups()
        sslmode = os.environ.get("DATABASE_SSLMODE", "require")
        if sslmode not in {"disable", "allow", "prefer", "require", "verify-ca", "verify-full"}:
            raise RuntimeError(f"DATABASE_SSLMODE no válido: {sslmode}")
        self._conn_kwargs = dict(
            host=host,
            port=int(port),
            dbname=dbname,
            user=user,
            password=password,
            sslmode=sslmode,
            options="-c statement_timeout=60000",
        )
        _is_pooler = "pooler" in host
        _conn_mode = "pooler" if _is_pooler else "directa"
        print(f"[DB] Modo de conexión: {_conn_mode} ({host}:{port})")
        try:
            # Spec 002 FR-022: psycopg2 keeps at most `minconn` idle connections between
            # requests (owner decision N1: 2); maxconn stays 5 (R4, Supabase free tier).
            self._pool = psycopg2.pool.ThreadedConnectionPool(
                minconn=_env_number("DB_POOL_MIN_IDLE", 2, 1, 5),
                maxconn=5,
                **self._conn_kwargs,
            )
            # FR-023: a connection idle longer than this is probed before it is handed out.
            self._probe_after_s = _env_number("DB_POOL_PROBE_AFTER_S", 30.0, 0.0, 3600.0, float)
            self._returned_at: dict[int, float] = {}
        except psycopg2.OperationalError as exc:
            _hint = (
                "Usando pooler — verifica que el host sea accesible desde este entorno."
                if _is_pooler
                else "Usando conexión directa — verifica que el host sea accesible "
                "(en Streamlit Cloud usa el pooler: aws-...pooler.supabase.com:6543)."
            )
            raise RuntimeError(
                f"No se pudo conectar a PostgreSQL ({_conn_mode}). {_hint} Error: {exc}"
            ) from exc

        self.hashing = HashingService()
        self._storage = SupabaseStorage()
        # Bootstrap steps skipped because another session held their advisory lock. In-process
        # that is the intended no-op; scripts/migrate.py treats any entry as a failure (R17).
        self._skipped_locked_steps: list[str] = []
        if _migrations_enabled():
            self._bootstrap_schema()
        else:
            print("RUN_MIGRATIONS=0 — esquema y seeds los aplica el paso previo.")

    def _bootstrap_schema(self):
        """Esquema, seeds y backfills: un solo paso, fuera del arranque HTTP.

        Sobre el pooler de transacciones de Supabase (puerto 6543) la sesión
        no sobrevive al commit, así que el pg_try_advisory_lock que toma
        _migrate_db() puede terminar liberándose desde otra sesión física.
        Por eso esto corre una sola vez y por conexión directa o pooler de
        sesión — ver scripts/migrate.py y el startCommand de render.yaml.
        """
        print("Iniciando _migrate_db...")
        if not self._migrate_db():
            # Another session holds the migration lock and the schema is behind: every later
            # step reads that schema, so none runs (FR-011; tasks-d1 T002).
            self._skipped_locked_steps += self._steps_after_migration()
            print("_migrate_db omitido: otra sesión migra; no corre ningún paso más.")
            return
        print("_migrate_db OK")
        print("Iniciando _seed_admin...")
        self._seed_admin()
        print("_seed_admin OK")
        if os.environ.get("ENVIRONMENT", "development").lower() != "production":
            print("Iniciando _seed_demo_data...")
            self._seed_demo_data()
            print("_seed_demo_data OK")
        print("Iniciando sync_items_from_bank_folder...")
        self._sync_bank_if_changed()
        print("sync_items_from_bank_folder OK")
        if os.environ.get("ENVIRONMENT", "development").lower() != "production":
            print("Iniciando _seed_test_students...")
            self._seed_test_students()
            print("_seed_test_students OK")
        print("Iniciando _reconcile_legacy_ratings...")
        print("_reconcile_legacy_ratings OK: %d filas" % self._reconcile_legacy_ratings())
        self.expire_stale_pvp_matches()
        self.expire_stale_katia_conversations()
        self.expire_stale_exam_sessions()

    @staticmethod
    def _steps_after_migration() -> list[str]:
        steps = ["seed_admin", "seed_demo_data", "sync_items_from_bank_folder"]
        steps += ["seed_test_students", "reconcile_legacy_ratings"]
        if os.environ.get("ENVIRONMENT", "development").lower() == "production":
            steps = [s for s in steps if s not in ("seed_demo_data", "seed_test_students")]
        return steps

    def _sync_bank_if_changed(self):
        """Spec 002 FR-016: sync the item bank only when its fingerprint differs from the last
        one recorded, then record it; an unchanged bank writes nothing."""
        # Spec 008 O-C7: the catalogue's block and name of the bank's courses, with the files.
        paths = [os.path.relpath(p, self.BANK_DIR) for p in bank_files(self.BANK_DIR)]
        fingerprint = bank_fingerprint(self.BANK_DIR, fingerprint_view(paths))
        if fingerprint is None:
            return
        conn = self.get_connection()
        locked = False
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            # Compared under the sync's lock: another session syncing is reported (FR-011).
            cursor.execute("SELECT pg_try_advisory_lock(12348)")
            locked = cursor.fetchone()["pg_try_advisory_lock"]
            if not locked:
                self._skipped_locked_steps.append("sync_items_from_bank_folder")
                return
            cursor.execute("SELECT fingerprint FROM bank_syncs ORDER BY id DESC LIMIT 1")
            last = cursor.fetchone()
        finally:
            if locked:
                try:
                    conn.rollback()
                    cursor.execute("SELECT pg_advisory_unlock(12348)")
                    conn.commit()
                except Exception:
                    pass
            self.put_connection(conn)
        if last and last["fingerprint"] == fingerprint:
            return
        self.sync_items_from_bank_folder(self.BANK_DIR)
        if "sync_items_from_bank_folder" in self._skipped_locked_steps:
            return  # another session holds the sync lock: it did not run, nothing to record
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO bank_syncs (fingerprint) SELECT %s WHERE NOT EXISTS ("
                "SELECT 1 FROM bank_syncs WHERE fingerprint = %s"
                " AND id = (SELECT MAX(id) FROM bank_syncs))",
                (fingerprint, fingerprint),
            )
            conn.commit()
        finally:
            self.put_connection(conn)

    def bootstrap_skipped_steps(self) -> list[str]:
        """Bootstrap steps skipped because another session held their advisory lock (R17)."""
        return list(self._skipped_locked_steps)

    def get_connection(self, timeout: float = 30.0):
        """Obtiene una conexión del pool. Caller debe devolverla con put_connection().

        Reintenta durante `timeout` segundos si el pool está agotado (todas las
        conexiones en uso por otras peticiones concurrentes de FastAPI). A connection the
        server closed is replaced before it is handed out (spec 002 FR-023); inside a
        @_read_only call it runs in autocommit (FR-025).
        """
        deadline = time.monotonic() + timeout
        sleep_interval = 0.1
        while True:
            try:
                conn = self._pool.getconn()
            except psycopg2.pool.PoolError:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(sleep_interval)
                sleep_interval = min(sleep_interval * 1.5, 1.0)  # backoff hasta 1s
                continue
            if self._usable(conn):
                break
            self._discard(conn)
        if getattr(_READ_ONLY, "depth", 0):
            conn.autocommit = True
        return conn

    def _usable(self, conn) -> bool:
        """False for a connection known closed, or one idle past the threshold (or any, on a
        read's retry) that fails `SELECT 1`."""
        if conn.closed:
            return False
        returned = self._returned_at.get(id(conn))
        forced = getattr(_READ_ONLY, "probe", False)
        if not forced and (returned is None or time.monotonic() - returned < self._probe_after_s):
            return True
        try:
            conn.autocommit = True
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
            conn.autocommit = False
            return True
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            return False

    def _discard(self, conn):
        self._returned_at.pop(id(conn), None)
        try:
            self._pool.putconn(conn, close=True)
        except psycopg2.pool.PoolError:
            pass

    def get_submission_image_data(self, submission_id) -> bytes | None:
        """The bytes kept in the submission row (BYTEA), for when Storage cannot serve them (R9)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT image_data FROM procedure_submissions WHERE id = %s", (submission_id,)
            )
            row = cursor.fetchone()
            return bytes(row["image_data"]) if row and row["image_data"] is not None else None
        finally:
            self.put_connection(conn)

    def resolve_storage_image(self, storage_url: str) -> bytes | None:
        """Download procedure image bytes from Supabase Storage.

        Handles both legacy public URLs and plain storage paths stored in
        ``procedure_submissions.storage_url``.  Returns raw bytes suitable
        for ``st.image()``, or None if unavailable.
        """
        print(f"[RESOLVE_IMG] Intentando descargar: {storage_url}")
        if not storage_url:
            print("[RESOLVE_IMG] storage_url es None/vacío")
            return None
        result = self._storage.get_file("procedimientos", storage_url)
        print(f"[RESOLVE_IMG] Resultado: {'bytes:'+str(len(result)) if result else 'None'}")
        return result

    def put_connection(self, conn):
        """Devuelve una conexión al pool para reutilización.

        Siempre hace rollback antes de devolver al pool: es un no-op si la
        transacción ya fue committed o si no había transacción activa; pero
        limpia el estado de error si ocurrió un deadlock o cualquier otra
        excepción que dejó la conexión en estado abortado.
        """
        if conn.closed:
            self._discard(conn)
            return
        try:
            if conn.autocommit:
                conn.autocommit = False  # a @_read_only checkout: no transaction is open
            else:
                conn.rollback()
        except Exception:
            pass
        self._returned_at[id(conn)] = time.monotonic()
        self._pool.putconn(conn, close=bool(conn.closed))

    @_timing
    def init_db(self, cursor=None):
        """Base tables. With the migration's cursor, inside its transaction (spec 002 FR-017)."""
        if cursor is None:
            conn = self.get_connection()
            try:
                self.init_db(conn.cursor(cursor_factory=RealDictCursor))
                conn.commit()
            finally:
                self.put_connection(conn)
            return

        # Tabla de grupos
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS groups (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                teacher_id INTEGER NOT NULL,
                course_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # Tabla de usuarios
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'student' CHECK (role IN ('student', 'teacher', 'admin')),
                approved INTEGER DEFAULT 1,
                active INTEGER DEFAULT 1,
                group_id INTEGER,
                rating_deviation REAL DEFAULT 350.0,
                education_level TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # Tabla de intentos/progreso
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS attempts (
                id SERIAL PRIMARY KEY,
                user_id INTEGER,
                item_id TEXT,
                is_correct BOOLEAN,
                difficulty INTEGER,
                topic TEXT,
                elo_after REAL,
                prob_failure REAL,
                expected_score REAL,
                time_taken REAL,
                confidence_score REAL,
                error_type TEXT,
                rating_deviation REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # Tabla de ítems (preguntas con rating propio)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                content TEXT NOT NULL,
                options TEXT NOT NULL,
                correct_option TEXT NOT NULL,
                difficulty REAL NOT NULL,
                rating_deviation REAL DEFAULT 350.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at TIMESTAMP NOT NULL
            )
        """
        )

        # ── Índices para acelerar JOINs y filtros frecuentes ─────────
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_attempts_user_id ON attempts(user_id)")
        # Índice compuesto para DISTINCT ON (topic) ORDER BY topic, timestamp DESC
        # Acelera las consultas de intentos por (user_id, topic) de O(n_intentos) a O(log n)
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_attempts_user_topic_ts "
            "ON attempts(user_id, topic, timestamp DESC)"
        )
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_groups_teacher_id ON groups(teacher_id)")

    @_timing
    def get_student_procedure_scores(self, student_id):
        """Retorna notas de procedimientos validados, normalizadas a escala 0-100."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT
                    CASE
                        WHEN final_score IS NOT NULL THEN final_score
                        ELSE procedure_score * 20.0
                    END AS score,
                    submitted_at
                FROM procedure_submissions
                WHERE student_id = %s
                  AND (final_score IS NOT NULL OR procedure_score IS NOT NULL)
                ORDER BY submitted_at DESC
            """,
                (student_id,),
            )
            rows = cursor.fetchall()
            return [{"score": row["score"], "submitted_at": row["submitted_at"]} for row in rows]
        finally:
            self.put_connection(conn)

    @_timing
    def get_student_procedure_submissions(self, student_id, limit: int = 50):
        """Lista los últimos procedimientos enviados por el estudiante con
        estado, score docente, comentario y delta ELO. Usado por la vista
        de Feedback. NUNCA expone respuestas correctas (no aplica a procedimientos)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT ps.id AS submission_id, ps.item_id, ps.item_content, ps.status,
                       ps.ai_proposed_score, ps.ai_feedback, ps.teacher_score, ps.final_score,
                       ps.teacher_feedback, ps.elo_delta, ps.submitted_at, ps.reviewed_at,
                       ps.contribution, ps.contribution_origin, ps.is_copy,
                       (SELECT g.applied FROM procedure_gradings g
                         WHERE g.submission_id = ps.id
                         ORDER BY g.review_round DESC, g.id DESC LIMIT 1) AS applied
                FROM procedure_submissions ps
                WHERE ps.student_id = %s
                ORDER BY ps.submitted_at DESC
                LIMIT %s
                """,
                (student_id, limit),
            )
            rows = cursor.fetchall()
            return [
                {
                    "submission_id": r["submission_id"],
                    "item_id": r["item_id"],
                    "item_content": r["item_content"],
                    "status": r["status"],
                    "ai_proposed_score": r["ai_proposed_score"],
                    "teacher_score": r["teacher_score"],
                    "final_score": r["final_score"],
                    "teacher_feedback": r["teacher_feedback"],
                    # FR-024f: the rating effect is the amount the latest grading applied.
                    "elo_delta": _procedure_effect(r),
                    "computed_delta": r["elo_delta"],
                    "contribution": r["contribution"],
                    "is_copy": bool(r["is_copy"]),
                    "submitted_at": str(r["submitted_at"]) if r["submitted_at"] else None,
                    "reviewed_at": str(r["reviewed_at"]) if r["reviewed_at"] else None,
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def get_procedure_stats_by_course(self, student_id):
        """Retorna dict {course_id: {'course_name', 'avg_score', 'count'}} con el
        promedio de notas de procedimiento agrupadas por curso del estudiante."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT i.course_id, c.name AS course_name,
                       AVG(CASE
                           WHEN ps.final_score IS NOT NULL THEN ps.final_score
                           ELSE ps.procedure_score * 20.0
                       END) AS avg_score,
                       COUNT(ps.id) AS cnt
                FROM procedure_submissions ps
                JOIN items i ON ps.item_id = i.id
                LEFT JOIN courses c ON i.course_id = c.id
                WHERE ps.student_id = %s
                  AND (ps.final_score IS NOT NULL OR ps.procedure_score IS NOT NULL)
                GROUP BY i.course_id, c.name
            """,
                (student_id,),
            )
            rows = cursor.fetchall()
            return {
                row["course_id"]: {
                    "course_name": row["course_name"] or row["course_id"],
                    "avg_score": round(row["avg_score"], 2),
                    "count": row["cnt"],
                }
                for row in rows
                if row["course_id"]
            }
        finally:
            self.put_connection(conn)

    @_timing
    def get_students_procedure_summary_table(self, teacher_id):
        """Para el panel docente: lista de dicts con promedio de procedimiento
        por estudiante y curso, filtrado por los grupos del profesor."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT u.id AS student_id, u.username AS student, i.course_id,
                       c.name AS course_name,
                       AVG(ps.procedure_score) AS avg_score, COUNT(ps.id) AS count
                FROM procedure_submissions ps
                JOIN users u ON ps.student_id = u.id
                JOIN items i ON ps.item_id = i.id
                LEFT JOIN courses c ON i.course_id = c.id
                JOIN groups g ON u.group_id = g.id
                WHERE g.teacher_id = %s AND ps.procedure_score IS NOT NULL
                GROUP BY u.id, u.username, i.course_id, c.name
                ORDER BY u.username, i.course_id
            """,
                (teacher_id,),
            )
            rows = cursor.fetchall()
            result = []
            for row in rows:
                result.append(
                    {
                        "student_id": row["student_id"],
                        "student": row["student"],
                        "course_id": row["course_id"],
                        "course_name": row["course_name"],
                        "avg_score": round(row["avg_score"], 2),
                        "count": row["count"],
                    }
                )
            return result
        finally:
            self.put_connection(conn)

    def _column_exists(self, cursor, table: str, column: str) -> bool:
        """Devuelve True si `column` ya existe en `table` (usa pg_attribute, más rápido que information_schema)."""
        cursor.execute(
            "SELECT 1 FROM pg_attribute WHERE attrelid = %s::regclass AND attname = %s AND NOT attisdropped",
            (table, column),
        )
        return cursor.fetchone() is not None

    def _add_column_if_not_exists(self, cursor, table: str, column: str, definition: str) -> None:
        """Ejecuta ALTER TABLE ADD COLUMN IF NOT EXISTS — idempotente y sin query extra."""
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {column} {definition}")

    def _migrate_db(self) -> bool:
        """Brings the schema to SCHEMA_VERSION; True when it is there afterwards (spec 002 D1).

        Under pg_try_advisory_lock(12345) (non-blocking, session level): another instance holding
        it means this one skips and reports the step (FR-011). With the lock, a database already
        at the version issues no DDL (FR-016); otherwise the whole migration and its version row
        run in one transaction, so a failure commits nothing and names the step (FR-017).
        """
        conn = self.get_connection()
        locked = False
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("SELECT pg_try_advisory_lock(12345)")
            locked = cursor.fetchone()["pg_try_advisory_lock"]
            if not locked:
                self._skipped_locked_steps.append("migrate_db")
                return self._schema_version(cursor) >= SCHEMA_VERSION
            if self._schema_version(cursor) >= SCHEMA_VERSION:
                return True
            try:
                self._run_migration(cursor)
                cursor.execute(
                    "INSERT INTO schema_versions (version) VALUES (%s)", (SCHEMA_VERSION,)
                )
                conn.commit()
            except (MigrationNeedsRepair, CourseBlockConstraintError):
                conn.rollback()
                raise
            except Exception as exc:
                conn.rollback()
                raise MigrationFailed("migrate_db", exc) from exc
            return True
        finally:
            if locked:
                try:
                    conn.rollback()
                    cursor.execute("SELECT pg_advisory_unlock(12345)")
                    conn.commit()
                except Exception:
                    pass
            self.put_connection(conn)

    def _schema_version(self, cursor) -> int:
        """The highest recorded schema version; 0 for a database from before spec 002 D1."""
        cursor.execute("SELECT to_regclass('schema_versions') IS NOT NULL AS present")
        if not cursor.fetchone()["present"]:
            return 0
        cursor.execute("SELECT COALESCE(MAX(version), 0) AS version FROM schema_versions")
        return cursor.fetchone()["version"]

    def _run_migration(self, cursor):
        """Every DDL step of SCHEMA_VERSION, cumulative and idempotent, on the caller's
        transaction. Data repairs are not here: scripts/repairs/ (spec 002 FR-018)."""
        # First, before any change: an old courses.block CHECK stops the migration.
        self._check_courses_block_constraint(cursor)
        self.init_db(cursor)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_versions (
                version INTEGER PRIMARY KEY,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS bank_syncs (
                id SERIAL PRIMARY KEY,
                fingerprint TEXT NOT NULL,
                synced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # users
        self._add_column_if_not_exists(cursor, "users", "role", "TEXT DEFAULT 'student'")
        self._add_column_if_not_exists(cursor, "users", "approved", "INTEGER DEFAULT 1")
        self._add_column_if_not_exists(cursor, "users", "active", "INTEGER DEFAULT 1")
        self._add_column_if_not_exists(cursor, "users", "group_id", "INTEGER")
        self._add_column_if_not_exists(cursor, "users", "rating_deviation", "REAL DEFAULT 350.0")
        self._add_column_if_not_exists(cursor, "users", "education_level", "TEXT")
        self._add_column_if_not_exists(cursor, "users", "is_test_user", "INTEGER DEFAULT 0")
        # Grado escolar (solo para education_level = 'semillero'; valores '6'–'11')
        self._add_column_if_not_exists(cursor, "users", "grade", "TEXT")
        # ELO actual del estudiante — se actualiza al responder y al validar procedimientos
        self._add_column_if_not_exists(cursor, "users", "current_elo", "REAL DEFAULT 1000.0")
        # Correo electrónico — NULL para usuarios existentes, UNIQUE parcial (solo no-NULL)
        self._add_column_if_not_exists(cursor, "users", "email", "TEXT")
        # Spec 004 E2: security version checked on every credential, forced change of a
        # temporary password, who created the account.
        self._add_column_if_not_exists(
            cursor, "users", "security_version", "INTEGER NOT NULL DEFAULT 0"
        )
        self._add_column_if_not_exists(
            cursor, "users", "must_change_password", "INTEGER NOT NULL DEFAULT 0"
        )
        self._add_column_if_not_exists(cursor, "users", "created_by", "INTEGER")
        # Spec 004 E2 (FR-020): the name classmates and teachers see; NULL on existing
        # accounts, which then show their username (N5).
        self._add_column_if_not_exists(cursor, "users", "display_name", "TEXT")
        # Spec 004 E3 (FR-046): the last day of access, inclusive, Colombian time; NULL — every
        # existing account — never expires.
        self._add_column_if_not_exists(cursor, "users", "access_until", "DATE")
        cursor.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email
            ON users(email) WHERE email IS NOT NULL
        """
        )

        # Asegurar índices si no existen
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_groups_teacher ON groups(teacher_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_group ON users(group_id)")
        # Índice compuesto para consultas de intentos por (user_id, topic) y timestamp
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_attempts_user_topic_ts "
            "ON attempts(user_id, topic, timestamp DESC)"
        )

        # Migración: vincular grupos a un curso del catálogo (course_id nullable)
        self._add_column_if_not_exists(cursor, "groups", "course_id", "TEXT")

        # Asegurar tabla de auditoría
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_group_changes (
                id SERIAL PRIMARY KEY,
                student_id INTEGER NOT NULL,
                old_group_id INTEGER,
                new_group_id INTEGER,
                admin_id INTEGER NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        # Spec 004 E2: administrative account operations (password reset, teacher creation).
        # Never a password.
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_account_events (
                id SERIAL PRIMARY KEY,
                actor_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                detail TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # attempts
        self._add_column_if_not_exists(cursor, "attempts", "prob_failure", "REAL")
        self._add_column_if_not_exists(cursor, "attempts", "expected_score", "REAL")
        self._add_column_if_not_exists(cursor, "attempts", "time_taken", "REAL")
        self._add_column_if_not_exists(cursor, "attempts", "confidence_score", "REAL")
        self._add_column_if_not_exists(cursor, "attempts", "error_type", "TEXT")
        self._add_column_if_not_exists(cursor, "attempts", "rating_deviation", "REAL")
        # 1 = intento con tiempo válido (3-600s) → actualiza ELO
        # 0 = adivinanza (<3s) o sesión abandonada (>600s) → no actualiza ELO
        self._add_column_if_not_exists(cursor, "attempts", "elo_valid", "INTEGER DEFAULT 1")
        self._add_column_if_not_exists(cursor, "attempts", "elo_before", "REAL")
        self._add_column_if_not_exists(cursor, "attempts", "request_id", "TEXT")
        self._add_column_if_not_exists(cursor, "attempts", "request_fingerprint", "TEXT")
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_attempts_user_request_id "
            "ON attempts(user_id, request_id) WHERE request_id IS NOT NULL"
        )

        # Asegurar tabla items
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                content TEXT NOT NULL,
                options TEXT NOT NULL,
                correct_option TEXT NOT NULL,
                difficulty REAL NOT NULL,
                rating_deviation REAL DEFAULT 350.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # Tabla de procedimientos enviados por estudiantes para revisión del docente
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS procedure_submissions (
                id SERIAL PRIMARY KEY,
                student_id INTEGER NOT NULL,
                item_id TEXT NOT NULL,
                item_content TEXT NOT NULL,
                image_data BYTEA,
                mime_type TEXT DEFAULT 'image/jpeg',
                status TEXT DEFAULT 'pending',
                teacher_feedback TEXT,
                feedback_image BYTEA,
                feedback_mime_type TEXT,
                submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reviewed_at TIMESTAMP
            )
        """
        )

        # Migración de procedure_submissions: columnas añadidas en v2
        self._add_column_if_not_exists(cursor, "procedure_submissions", "procedure_score", "REAL")
        self._add_column_if_not_exists(
            cursor, "procedure_submissions", "procedure_image_path", "TEXT"
        )
        self._add_column_if_not_exists(
            cursor, "procedure_submissions", "feedback_image_path", "TEXT"
        )
        # v3 — flujo formal de validación docente
        self._add_column_if_not_exists(cursor, "procedure_submissions", "ai_proposed_score", "REAL")
        self._add_column_if_not_exists(cursor, "procedure_submissions", "teacher_score", "REAL")
        self._add_column_if_not_exists(cursor, "procedure_submissions", "final_score", "REAL")
        # v4 — delta ELO calculado al momento de la validación docente
        self._add_column_if_not_exists(cursor, "procedure_submissions", "elo_delta", "REAL")
        # v4b — marca de que elo_delta ya se aplicó al rating canónico
        self._add_column_if_not_exists(
            cursor, "procedure_submissions", "elo_applied", "INTEGER DEFAULT 0"
        )
        # v5 — retroalimentación textual generada por la IA
        self._add_column_if_not_exists(cursor, "procedure_submissions", "ai_feedback", "TEXT")
        # v6 — hash SHA-256 del archivo subido para detección anti-plagio
        self._add_column_if_not_exists(cursor, "procedure_submissions", "file_hash", "TEXT")
        # v7 — URL de Supabase Storage (reemplaza BYTEA para nuevos registros)
        self._add_column_if_not_exists(cursor, "procedure_submissions", "storage_url", "TEXT")
        # v7b — image_data ya no es obligatorio (NULL cuando se usa Storage)
        self._make_image_data_nullable(cursor)
        self._migrate_procedure_block7(cursor)

        # ── LMS: Cursos y Matrículas ─────────────────────────────────────

        # Catálogo de cursos (uno por archivo JSON en items/bank/)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS courses (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                block TEXT NOT NULL CHECK (block IN ('Universidad', 'Colegio', 'Concursos', 'Semillero')),
                description TEXT DEFAULT ''
            )
        """
        )

        # Matrículas: relación N-N entre estudiantes y cursos
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS enrollments (
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                group_id INTEGER,
                enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, course_id)
            )
        """
        )
        # Estas tablas se crean durante la migración, no en init_db().
        # Crear sus índices solo después de que ambas existan permite
        # inicializar una base PostgreSQL completamente vacía.
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_enrollments_user_id ON enrollments(user_id)")
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_procedure_submissions_student_id "
            "ON procedure_submissions(student_id)"
        )

        # Migración: asociar matrícula a un grupo (nullable)
        self._add_column_if_not_exists(cursor, "enrollments", "group_id", "INTEGER")

        # Vincular ítems a su curso (migración aditiva)
        self._add_column_if_not_exists(cursor, "items", "course_id", "TEXT")
        # T14: campo opcional para imagen/diagrama asociado a la pregunta
        self._add_column_if_not_exists(cursor, "items", "image_url", "TEXT")
        # Tags de taxonomía (JSON array): dimensión cognitiva, general y específica
        self._add_column_if_not_exists(cursor, "items", "tags", "TEXT")
        # Bloque temático dentro del curso (p.ej. "Constitución Política" en DIAN)
        self._add_column_if_not_exists(cursor, "items", "block", "TEXT DEFAULT ''")

        # ── Unicidad de nombre de grupo por profesor (case-insensitive) ─
        new_column = not self._column_exists(cursor, "groups", "name_normalized")
        self._add_column_if_not_exists(cursor, "groups", "name_normalized", "TEXT")
        if new_column:
            # The new column's first value, set by the migration that adds it — not a repair.
            cursor.execute("UPDATE groups SET name_normalized = LOWER(TRIM(name))")
        self._check_group_names(cursor)
        # Índice único: (teacher_id, nombre normalizado)
        cursor.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_groups_teacher_name_unique
            ON groups(teacher_id, name_normalized)
        """
        )

        # Código de invitación por grupo (opcional, generado por el docente)
        self._add_column_if_not_exists(cursor, "groups", "invite_code", "TEXT")
        cursor.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_groups_invite_code
            ON groups(invite_code) WHERE invite_code IS NOT NULL
        """
        )

        # Spec 001, delivery INV: single-use invitations replace the group's reusable code.
        # The `invite_code` column above stays (R8); V2 no longer reads or writes it.
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS group_invitations (
                id SERIAL PRIMARY KEY,
                group_id INTEGER NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
                token TEXT UNIQUE NOT NULL,
                created_by INTEGER,
                created_at TIMESTAMP DEFAULT NOW(),
                expires_at TIMESTAMP NOT NULL,
                used_by INTEGER,
                used_at TIMESTAMP,
                revoked_at TIMESTAMP
            )
        """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_group_invitations_group ON group_invitations(group_id)"
        )

        # ── Tabla problem_reports (reportes técnicos de usuarios) ─
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS problem_reports (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT NOW()
            )
        """
        )

        # ── Tabla weekly_rankings ─────────────────────────────────
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS weekly_rankings (
                id SERIAL PRIMARY KEY,
                week_start DATE NOT NULL,
                week_end DATE NOT NULL,
                group_id INTEGER NOT NULL,
                rank INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                global_elo REAL NOT NULL,
                attempts_count INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """
        )
        cursor.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_weekly_rankings_unique
            ON weekly_rankings(week_start, group_id, user_id)
        """
        )
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_weekly_rankings_week_group
            ON weekly_rankings(week_start, group_id)
        """
        )

        # ── Tabla katia_interactions (registro de interacciones con KatIA) ──
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS katia_interactions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                course_id TEXT,
                item_id TEXT,
                item_topic TEXT,
                student_message TEXT NOT NULL,
                katia_response TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_katia_interactions_user
            ON katia_interactions(user_id)
        """
        )

        # ── Tabla achievements (logros/badges del estudiante) ─────────────
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS achievements (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id),
                badge_id TEXT NOT NULL,
                earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, badge_id)
            )
        """
        )
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_achievements_user
            ON achievements(user_id)
        """
        )

        # ── Tabla student_topic_elo (ELO actual por materia, consultable) ──
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS student_topic_elo (
                user_id INTEGER NOT NULL REFERENCES users(id),
                topic TEXT NOT NULL,
                current_elo REAL NOT NULL DEFAULT 1000.0,
                rd REAL NOT NULL DEFAULT 350.0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, topic)
            )
        """
        )
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_student_topic_elo_topic
            ON student_topic_elo(topic)
        """
        )

        # ── student_course_topic_elo: the only rating state (spec 001, FR-029) ──
        # DOUBLE PRECISION, never REAL: REAL is 4-byte in PostgreSQL and would turn
        # 999.4999999 into 999.5 (FR-028i, research R20).
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS student_course_topic_elo (
                user_id INTEGER NOT NULL REFERENCES users(id),
                course_id TEXT NOT NULL REFERENCES courses(id),
                topic TEXT NOT NULL,
                current_elo DOUBLE PRECISION NOT NULL CHECK (current_elo >= 0),
                rd DOUBLE PRECISION NOT NULL DEFAULT 350 CHECK (rd >= 30 AND rd <= 350),
                origin TEXT NOT NULL CHECK (origin IN ('practice', 'diagnostic',
                    'legacy_topic_row', 'legacy_course_row', 'procedure')),
                approximate BOOLEAN NOT NULL DEFAULT FALSE,
                legacy_source_key TEXT,
                reconciled_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, course_id, topic)
            )
        """
        )
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_student_course_topic_elo_user_course
            ON student_course_topic_elo(user_id, course_id)
        """
        )

        # ── Tabla exam_sessions (historial de exámenes del estudiante) ────
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_sessions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                course_name TEXT NOT NULL DEFAULT '',
                n_questions INTEGER NOT NULL,
                correct_count INTEGER NOT NULL,
                score_pct REAL NOT NULL,
                global_elo_after REAL NOT NULL DEFAULT 0,
                exam_template_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS active_exam_sessions (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                exam_template_id INTEGER,
                item_ids TEXT NOT NULL,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                submitted_at TIMESTAMP,
                result_json TEXT
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_active_exam_sessions_user "
            "ON active_exam_sessions(user_id, submitted_at)"
        )
        # v7 — Vincula sesiones históricas con la plantilla usada. Debe
        # ejecutarse después del CREATE para soportar una base vacía.
        self._add_column_if_not_exists(cursor, "exam_sessions", "exam_template_id", "INTEGER")
        # Spec 001 (FR-028b): the overall rating's state at submission — 'rated' or 'pending'.
        # NULL = recorded before this column: unknown, never backfilled (see contracts/api.md).
        self._add_column_if_not_exists(
            cursor,
            "exam_sessions",
            "global_elo_status",
            "TEXT CHECK (global_elo_status IN ('rated', 'pending'))",
        )
        # ── Tabla exam_templates (plantillas de examen del docente) ──────
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_templates (
                id SERIAL PRIMARY KEY,
                teacher_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                title TEXT NOT NULL,
                time_limit_min INTEGER NOT NULL DEFAULT 20,
                item_ids TEXT NOT NULL DEFAULT '[]',
                archived BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_templates_course "
            "ON exam_templates(course_id, archived)"
        )

        # ── Tabla exam_assignments (asignaciones a grupos + ventana de tiempo) ──
        # Sin filas para un template => visible a todos los inscritos al curso
        # (backward-compat con plantillas creadas antes de esta tabla).
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_assignments (
                id SERIAL PRIMARY KEY,
                template_id INTEGER NOT NULL
                    REFERENCES exam_templates(id) ON DELETE CASCADE,
                group_id INTEGER NOT NULL
                    REFERENCES groups(id) ON DELETE CASCADE,
                starts_at TIMESTAMP NULL,
                ends_at TIMESTAMP NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (template_id, group_id)
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_assignments_template "
            "ON exam_assignments(template_id)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_assignments_group " "ON exam_assignments(group_id)"
        )

        # ── Tabla exam_responses (respuesta por pregunta de cada examen) ──
        # Habilita el análisis de resultados del docente. Evaluativo: NO
        # afecta ELO ni dificultad del ítem.
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_responses (
                id SERIAL PRIMARY KEY,
                session_id INTEGER NOT NULL,
                template_id INTEGER,
                user_id INTEGER NOT NULL,
                item_id TEXT NOT NULL,
                topic TEXT,
                is_correct INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_responses_template "
            "ON exam_responses(template_id)"
        )

        # ── Tabla diagnostics (examen diagnóstico de inicio de materia) ──
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS diagnostics (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                initial_elo REAL NOT NULL,
                score_pct REAL NOT NULL,
                result_json TEXT NOT NULL DEFAULT '{}',
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (user_id, course_id)
            )
            """
        )

        # Progreso curricular independiente del ELO (nodos de contenido).
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS lesson_progress (
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                state TEXT NOT NULL DEFAULT 'available',
                objectives_viewed INTEGER NOT NULL DEFAULT 0,
                math_convention_viewed INTEGER NOT NULL DEFAULT 0,
                viewed_at TIMESTAMP,
                completed_at TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, course_id, node_id)
            )
            """
        )

        # Respuestas cerradas de lecciones; por diseño no admite texto libre.
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS lesson_interactions (
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                interaction_id TEXT NOT NULL,
                selected_option TEXT NOT NULL,
                is_expected INTEGER,
                misconception_tag TEXT,
                answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, course_id, node_id, interaction_id)
            )
            """
        )

        # ── Tablas PvP (ligas en tiempo real) ────────────────────────────
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS pvp_matches (
                id SERIAL PRIMARY KEY,
                course_id TEXT NOT NULL,
                player1_id INTEGER NOT NULL,
                player2_id INTEGER NOT NULL,
                item_ids TEXT NOT NULL DEFAULT '[]',
                status TEXT NOT NULL DEFAULT 'active',
                winner_id INTEGER,
                score_p1 INTEGER NOT NULL DEFAULT 0,
                score_p2 INTEGER NOT NULL DEFAULT 0,
                elo_delta_p1 REAL,
                elo_delta_p2 REAL,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                finished_at TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS pvp_answers (
                id SERIAL PRIMARY KEY,
                match_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                item_id TEXT NOT NULL,
                is_correct INTEGER NOT NULL DEFAULT 0,
                answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_pvp_matches_players "
            "ON pvp_matches(player1_id, player2_id)"
        )
        # NULL = applied normally; 'no_rated_topics' = applied 0 (spec 001, FR-029c).
        self._add_column_if_not_exists(cursor, "pvp_matches", "elo_reason_p1", "TEXT")
        self._add_column_if_not_exists(cursor, "pvp_matches", "elo_reason_p2", "TEXT")
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_pvp_answers_match " "ON pvp_answers(match_id, user_id)"
        )
        self._create_lesson_history(cursor)
        self._create_katia_conversations(cursor)
        self._add_exam_selected_option(cursor)
        self._add_item_subtopics(cursor)
        self._create_student_imports(cursor)
        self._add_item_life(cursor)
        self._add_item_reserved(cursor)
        self._create_exam_open_questions(cursor)
        self._add_exam_attempts(cursor)
        self._add_exam_saved_answers(cursor)
        self._add_observer_accounts(cursor)
        self._add_exam_classification(cursor)
        self._add_exam_ran_out(cursor)
        self._create_pvp_exhibitions(cursor)
        self._add_imported_items(cursor)
        self._create_exam_template_organizers(cursor)
        self._add_paper_sheets(cursor)
        self._add_own_items(cursor)
        self._create_univ_tables(cursor)

    def _add_imported_items(self, cursor):
        """Spec 008 IM (FR-050 … FR-055): the unseen questions the admin imports — `imported_at` and
        `imported_by` on the item (NULL for every bank item: the orphan sweep leaves the imported
        ones alone) — and their images, served by an unguessable token."""
        self._add_column_if_not_exists(cursor, "items", "imported_at", "TIMESTAMP")
        self._add_column_if_not_exists(cursor, "items", "imported_by", "INTEGER")
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS imported_item_images (
                token TEXT PRIMARY KEY,
                item_id TEXT NOT NULL,
                content_type TEXT NOT NULL,
                data BYTEA NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    def _add_own_items(self, cursor):
        """Spec 008 MB (FR-170 … FR-175): a teacher's own questions — whose they are (NULL for
        every bank or imported item), whether one is still a draft and what each marks as correct
        while it is, and how its image is described and how wide it is shown."""
        self._add_column_if_not_exists(cursor, "items", "owner_id", "INTEGER")
        self._add_column_if_not_exists(cursor, "items", "own_draft", "INTEGER NOT NULL DEFAULT 0")
        self._add_column_if_not_exists(cursor, "items", "own_correct_index", "INTEGER")
        self._add_column_if_not_exists(cursor, "items", "image_alt", "TEXT")
        self._add_column_if_not_exists(cursor, "items", "image_size", "TEXT")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_items_owner ON items(owner_id)")

    def _add_paper_sheets(self, cursor):
        """Spec 006 PA (FR-117 … FR-122): a finalist's sheet on paper — the session a teacher
        printed (`paper_by`, `paper_at`), the submission it became once captured
        (`exam_sessions.paper`) and every capture and correction of it, with who, when and why."""
        self._add_column_if_not_exists(cursor, "active_exam_sessions", "paper_by", "INTEGER")
        self._add_column_if_not_exists(cursor, "active_exam_sessions", "paper_at", "TIMESTAMP")
        self._add_column_if_not_exists(
            cursor, "exam_sessions", "paper", "INTEGER NOT NULL DEFAULT 0"
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_paper_captures (
                id SERIAL PRIMARY KEY,
                session_id TEXT NOT NULL,
                template_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                captured_by INTEGER NOT NULL,
                kind TEXT NOT NULL,
                reason TEXT,
                before_json TEXT,
                after_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_paper_captures_template"
            " ON exam_paper_captures (template_id, session_id)"
        )

    def _create_exam_template_organizers(self, cursor):
        """Spec 006 OR (FR-112 … FR-116): the teachers a template's author made co-organisers — they
        grade its open answers and read its results, classification, record and board."""
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_template_organizers (
                template_id INTEGER NOT NULL,
                teacher_id INTEGER NOT NULL,
                added_by INTEGER NOT NULL,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (template_id, teacher_id)
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_template_organizers_teacher"
            " ON exam_template_organizers (teacher_id)"
        )

    def _create_pvp_exhibitions(self, cursor):
        """Spec 007 EX (FR-080 … FR-084): a subject's League exhibition, opened by a teacher
        until `ends_at` — while open, its queue pairs students of any institution, unrated."""
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS pvp_exhibitions (
                id SERIAL PRIMARY KEY,
                course_id TEXT NOT NULL,
                teacher_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                starts_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                ends_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_pvp_exhibitions_course"
            " ON pvp_exhibitions(course_id, ends_at)"
        )

    def _add_exam_ran_out(self, cursor):
        """Spec 006 AC (FR-100): whether a submission was sent by the time running out (GS), kept
        with the submission for the records — the session it came from is swept after a day."""
        self._add_column_if_not_exists(
            cursor, "exam_sessions", "ran_out", "INTEGER NOT NULL DEFAULT 0"
        )

    def _add_exam_classification(self, cursor):
        """Spec 006 CL (FR-092 … FR-097): how a template's classification is settled — how many
        of each institution and grade go on (0 = a ranking only), how a tie at the cut is settled
        (`all`: every tied student goes on; `break`: the tie-breaks), and the previous phase's
        template, whose classified students alone take this one."""
        self._add_column_if_not_exists(
            cursor, "exam_template_rules", "quota", "INTEGER NOT NULL DEFAULT 0"
        )
        self._add_column_if_not_exists(
            cursor, "exam_template_rules", "tie_rule", "TEXT NOT NULL DEFAULT 'all'"
        )
        self._add_column_if_not_exists(
            cursor, "exam_template_rules", "previous_template_id", "INTEGER"
        )

    def _add_observer_accounts(self, cursor):
        """Spec 006 OB (FR-085 … FR-088): a read-only account — a teacher account marked with the
        institution whose students it observes (NULL: an ordinary teacher). A new role would
        change the CHECK on `users.role`, which is not additive (R8)."""
        self._add_column_if_not_exists(cursor, "users", "observer_institution", "TEXT")

    def _add_exam_saved_answers(self, cursor):
        """Spec 006 GU (FR-078 … FR-081): every answer a student marks in an exam session, saved
        as they mark it — the option per item and the text per short open question — so a resume on
        any device gets them back and the final's board can read them."""
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_saved_answers (
                session_id TEXT NOT NULL,
                item_id TEXT NOT NULL,
                selected_option TEXT NOT NULL,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (session_id, item_id)
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_saved_open_texts (
                session_id TEXT NOT NULL,
                question_id INTEGER NOT NULL,
                answer_text TEXT NOT NULL,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (session_id, question_id)
            )
            """
        )

    def _add_exam_attempts(self, cursor):
        """Spec 006 IN (FR-068 … FR-073): a template's rules — how many attempts it allows (0 =
        unlimited), whether it is a practice test that never counts, how much its open questions
        weigh in an attempt's grade (0–100 %) and how many items each attempt draws (0 = all). A
        template with no row keeps the defaults: one attempt, not practice, no weight, all items."""
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_template_rules (
                template_id INTEGER PRIMARY KEY,
                max_attempts INTEGER NOT NULL DEFAULT 1,
                practice INTEGER NOT NULL DEFAULT 0,
                open_weight INTEGER NOT NULL DEFAULT 0,
                draw_count INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        # The session the student opened, beside the submission it became: an attempt's open
        # answers are keyed by the former, its responses by the latter (NULL before IN).
        self._add_column_if_not_exists(cursor, "exam_sessions", "active_session_id", "TEXT")
        # Spec 006 SO: the open questions a session drew (JSON ids; NULL = all of the template's).
        self._add_column_if_not_exists(cursor, "active_exam_sessions", "open_question_ids", "TEXT")

    def _create_exam_open_questions(self, cursor):
        """Spec 006 AB (FR-060 … FR-067): a template's open questions of two kinds — a short answer
        with its accepted answers, a procedure with its reference solution — each answer with its
        automatic grade or its photo (R9) and the AI's proposal, the teacher's decision beside it,
        and the record of every manual grade."""
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_open_questions (
                id SERIAL PRIMARY KEY,
                template_id INTEGER NOT NULL,
                position INTEGER NOT NULL,
                kind TEXT NOT NULL DEFAULT 'procedure',
                statement TEXT NOT NULL,
                accepted_answers TEXT NOT NULL DEFAULT '[]',
                reference_solution TEXT NOT NULL DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_open_questions_template "
            "ON exam_open_questions(template_id)"
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_open_answers (
                id SERIAL PRIMARY KEY,
                session_id TEXT NOT NULL,
                template_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                answer_text TEXT NOT NULL DEFAULT '',
                auto_correct INTEGER,
                mime_type TEXT,
                file_hash TEXT,
                storage_url TEXT,
                image_data BYTEA,
                submitted_at TIMESTAMP,
                ai_status TEXT NOT NULL DEFAULT 'pending',
                ai_levels TEXT,
                ai_feedback TEXT,
                ai_at TIMESTAMP,
                teacher_levels TEXT,
                verified_by INTEGER,
                verified_at TIMESTAMP,
                UNIQUE (session_id, question_id)
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_open_answers_template "
            "ON exam_open_answers(template_id)"
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS exam_open_grade_changes (
                id SERIAL PRIMARY KEY,
                answer_id INTEGER NOT NULL,
                changed_by INTEGER NOT NULL,
                changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                grade_before TEXT,
                grade_after TEXT NOT NULL,
                reason TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_exam_open_grade_changes_answer "
            "ON exam_open_grade_changes(answer_id)"
        )

    def _add_item_reserved(self, cursor):
        """Spec 008 R (FR-035): when an item was reserved for templates (NULL = served
        everywhere); a reserved item reaches students only through a teacher's template."""
        self._add_column_if_not_exists(cursor, "items", "reserved_at", "TIMESTAMP")

    def _add_item_life(self, cursor):
        """Spec 008 L (FR-030 … FR-032): when an item left circulation (NULL = served), the bank
        difficulty last synced (NULL until the first sync after this step, O-IL6), and the record
        of every difficulty change that is not an answer (sync, bank, dstar)."""
        self._add_column_if_not_exists(cursor, "items", "retired_at", "TIMESTAMP")
        self._add_column_if_not_exists(cursor, "items", "bank_difficulty", "INTEGER")
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS item_difficulty_changes (
                id SERIAL PRIMARY KEY,
                item_id TEXT NOT NULL,
                previous_difficulty DOUBLE PRECISION NOT NULL,
                new_difficulty DOUBLE PRECISION NOT NULL,
                source TEXT NOT NULL CHECK (source IN ('sync', 'bank', 'dstar')),
                detail TEXT,
                changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_item_difficulty_changes_item "
            "ON item_difficulty_changes(item_id)"
        )

    def _create_student_imports(self, cursor):
        """Spec 009 I1: an account's identification, apart from `users` (FR-013); each confirmed
        import and each row's result, with internal IDs and reason codes only (FR-009); the
        recovery e-mail (FR-018); and the institution and grade a group is for (N26 (a))."""
        self._add_column_if_not_exists(cursor, "users", "recovery_email", "TEXT")
        self._add_column_if_not_exists(cursor, "groups", "institution", "TEXT")
        self._add_column_if_not_exists(cursor, "groups", "grade", "INTEGER")
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS student_identifications (
                user_id INTEGER PRIMARY KEY REFERENCES users(id),
                identification TEXT NOT NULL UNIQUE,
                origin TEXT NOT NULL,
                linked_by INTEGER NOT NULL REFERENCES users(id),
                linked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS student_imports (
                id SERIAL PRIMARY KEY,
                import_id TEXT NOT NULL UNIQUE,
                admin_id INTEGER NOT NULL REFERENCES users(id),
                digest TEXT NOT NULL,
                state TEXT NOT NULL DEFAULT 'running',
                total_rows INTEGER NOT NULL DEFAULT 0,
                started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                finished_at TIMESTAMP
            )
            """
        )
        # FR-010: one running import per admin, held by the database across restarts.
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_student_imports_running "
            "ON student_imports(admin_id) WHERE state = 'running'"
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS student_import_rows (
                import_id TEXT NOT NULL REFERENCES student_imports(import_id),
                row_number INTEGER NOT NULL,
                result TEXT NOT NULL,
                user_id INTEGER REFERENCES users(id),
                reason TEXT,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (import_id, row_number)
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_student_import_rows_user "
            "ON student_import_rows(user_id)"
        )

    def _add_exam_selected_option(self, cursor):
        """Spec 006 X2 (FR-033): the option a student chose for each exam item; NULL on rows
        stored before X2."""
        self._add_column_if_not_exists(cursor, "exam_responses", "selected_option", "TEXT")

    def _add_item_subtopics(self, cursor):
        """Spec 008 T (FR-040): an item's optional `subtopic`, for study only — it never keys a
        rating. The archive keeps the fine-topic ratings the repair merges (plan-t.md, rule A);
        `approximate` is an integer on both engines there."""
        self._add_column_if_not_exists(cursor, "items", "subtopic", "TEXT")
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS student_course_topic_elo_archive (
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                current_elo DOUBLE PRECISION NOT NULL,
                rd DOUBLE PRECISION NOT NULL,
                origin TEXT NOT NULL,
                approximate INTEGER NOT NULL DEFAULT 0,
                legacy_source_key TEXT,
                reconciled_at TIMESTAMP,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                merged_into TEXT NOT NULL,
                archived_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, course_id, topic)
            )
            """
        )

    def _create_katia_conversations(self, cursor):
        """Spec 005 K3: one conversation per student and item, its summary when it closes
        (FR-031), and its message text only while it is open (FR-032)."""
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS katia_conversations (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                course_id TEXT,
                item_id TEXT NOT NULL,
                topic TEXT,
                opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_message_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                turns INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'open',
                outcome TEXT,
                difficulty TEXT,
                misconception_tag TEXT,
                closed_at TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_katia_conversations_user_status "
            "ON katia_conversations(user_id, status)"
        )
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_katia_conversations_open_item "
            "ON katia_conversations(user_id, item_id) WHERE status = 'open'"
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS katia_messages (
                id SERIAL PRIMARY KEY,
                conversation_id INTEGER NOT NULL
                    REFERENCES katia_conversations(id) ON DELETE CASCADE,
                role TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_katia_messages_conversation "
            "ON katia_messages(conversation_id)"
        )

    def _create_lesson_history(self, cursor):
        """Spec 003 L4: every answer to a lesson interaction, in order (FR-040), and each node's
        post-diagnostic outcome (FR-041). `lesson_interactions` stays the current answer."""
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS lesson_answers (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                interaction_id TEXT NOT NULL,
                selected_option TEXT NOT NULL,
                is_expected INTEGER,
                misconception_tag TEXT,
                answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_lesson_answers_user_node "
            "ON lesson_answers(user_id, course_id, node_id)"
        )
        # History before L4 starts with the last answer known: each one copied once.
        cursor.execute(
            """
            INSERT INTO lesson_answers
                (user_id, course_id, node_id, interaction_id, selected_option,
                 is_expected, misconception_tag, answered_at)
            SELECT li.user_id, li.course_id, li.node_id, li.interaction_id, li.selected_option,
                   li.is_expected, li.misconception_tag, li.answered_at
            FROM lesson_interactions li
            WHERE NOT EXISTS (
                SELECT 1 FROM lesson_answers a
                WHERE a.user_id = li.user_id AND a.course_id = li.course_id
                  AND a.node_id = li.node_id AND a.interaction_id = li.interaction_id
            )
            ORDER BY li.answered_at
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS lesson_outcomes (
                user_id INTEGER NOT NULL,
                course_id TEXT NOT NULL,
                node_id TEXT NOT NULL,
                diagnostic_correct INTEGER NOT NULL,
                post_correct INTEGER NOT NULL,
                items INTEGER NOT NULL,
                outcome TEXT NOT NULL,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, course_id, node_id)
            )
            """
        )

    def _migrate_procedure_block7(self, cursor):
        """Spec 001 block 7: one current contribution per procedure, its review round and copy
        mark; the history of gradings; each file's first sender; each student's uploads.
        Additive (R8), then the rating-neutral backfill and FR-024a's index where it fits."""
        for column, definition in (
            ("contribution", "DOUBLE PRECISION DEFAULT 0"),
            ("contribution_origin", "TEXT"),
            ("review_round", "INTEGER NOT NULL DEFAULT 1"),
            ("is_copy", "INTEGER NOT NULL DEFAULT 0"),
        ):
            self._add_column_if_not_exists(cursor, "procedure_submissions", column, definition)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS procedure_gradings (
                id SERIAL PRIMARY KEY,
                submission_id INTEGER NOT NULL,
                review_round INTEGER NOT NULL,
                grade DOUBLE PRECISION NOT NULL,
                computed_delta DOUBLE PRECISION NOT NULL,
                correction DOUBLE PRECISION,
                applied DOUBLE PRECISION NOT NULL,
                contribution_after DOUBLE PRECISION,
                grader_id INTEGER,
                reason TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (submission_id, review_round)
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS procedure_files (
                file_hash TEXT PRIMARY KEY,
                student_id INTEGER NOT NULL,
                item_id TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS procedure_uploads (
                id SERIAL PRIMARY KEY,
                student_id INTEGER NOT NULL,
                item_id TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                submission_id INTEGER,
                outcome TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (student_id, file_hash)
            )
        """
        )
        self._backfill_procedure_contributions(cursor)
        self._ensure_procedure_pair_index(cursor)

    def _backfill_procedure_contributions(self, cursor=None):
        """FR-024h, B7-P1 as amended 2026-10-18: every procedure graded before block 7 gets an
        unknown contribution — on production's data the stored delta does not identify the effect
        in the rating, whatever its sign — and their files are recorded. No rating is read or
        written; a second run changes nothing."""
        if cursor is None:
            conn = self.get_connection()
            try:
                self._backfill_procedure_contributions(conn.cursor(cursor_factory=RealDictCursor))
                conn.commit()
            finally:
                self.put_connection(conn)
            return
        cursor.execute(
            """
            UPDATE procedure_submissions
               SET contribution = NULL, contribution_origin = 'legacy_unknown'
             WHERE contribution_origin IS NULL AND elo_delta IS NOT NULL
        """
        )
        cursor.execute(
            """
            INSERT INTO procedure_files (file_hash, student_id, item_id, created_at)
            SELECT DISTINCT ON (file_hash) file_hash, student_id, item_id, submitted_at
              FROM procedure_submissions
             WHERE file_hash IS NOT NULL
             ORDER BY file_hash, submitted_at, id
            ON CONFLICT (file_hash) DO NOTHING
        """
        )
        cursor.execute(
            """
            INSERT INTO procedure_uploads
                (student_id, item_id, file_hash, submission_id, outcome, created_at)
            SELECT student_id, item_id, file_hash, id, 'accepted', submitted_at
              FROM procedure_submissions
             WHERE file_hash IS NOT NULL
            ON CONFLICT (student_id, file_hash) DO NOTHING
        """
        )

    def _ensure_procedure_pair_index(self, cursor=None) -> bool:
        """FR-024a: one procedure per student and item, as a unique index — created only when
        no duplicate pair exists. Duplicates are counted in production first and merged apart,
        with a backup (B7-P4 as replaced); until then the per-student lock prevents new ones."""
        if cursor is None:
            conn = self.get_connection()
            try:
                created = self._ensure_procedure_pair_index(
                    conn.cursor(cursor_factory=RealDictCursor)
                )
                conn.commit()
                return created
            finally:
                self.put_connection(conn)
        cursor.execute(
            """
            SELECT COUNT(*) AS n FROM (
                SELECT 1 FROM procedure_submissions
                 GROUP BY student_id, item_id HAVING COUNT(*) > 1
            ) duplicated
        """
        )
        duplicates = cursor.fetchone()["n"]
        if duplicates:
            logger.warning(
                "procedure_submissions: %d duplicate (student_id, item_id) pairs — unique index"
                " not created (spec 001 FR-024a)",
                duplicates,
            )
            return False
        cursor.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_procedure_submissions_student_item "
            "ON procedure_submissions(student_id, item_id)"
        )
        return True

    def _check_courses_block_constraint(self, cursor):
        """Read-only: the courses.block CHECK must accept the four blocks (spec 001 FR-028n).

        No DDL either way. PostgreSQL widens a CHECK only by DROP + ADD CONSTRAINT — not
        additive (AGENTS R8) — so a constraint that lacks a block stops the migration instead,
        and one that accepts them keeps its oid and any extra value it allows.
        """
        from src.infrastructure.persistence.course_blocks import require_course_blocks

        cursor.execute(
            """
            SELECT pg_get_constraintdef(oid) AS definition
            FROM pg_constraint
            WHERE conrelid = to_regclass('courses') AND contype = 'c'
        """
        )
        # A new database has no courses table yet: this migration creates it below.
        require_course_blocks(" ".join(r["definition"] for r in cursor.fetchall()))

    def _check_group_names(self, cursor):
        """Read-only: the unique index on (teacher_id, name_normalized) needs every group named
        and no duplicate. Renaming is a repair the owner runs (spec 002 FR-018), so the migration
        stops naming it instead."""
        cursor.execute(
            """
            SELECT COUNT(*) AS n FROM groups g
             WHERE g.name_normalized IS NULL
                OR EXISTS (SELECT 1 FROM groups o
                            WHERE o.teacher_id = g.teacher_id
                              AND o.name_normalized = g.name_normalized AND o.id < g.id)
        """
        )
        pending = cursor.fetchone()["n"]
        if pending:
            raise MigrationNeedsRepair(
                REPAIR_GROUPS, pending, "groups without a normalised name or with a repeated one"
            )

    def _make_image_data_nullable(self, cursor):
        """FR-014, the one accepted exception to R8: DROP NOT NULL only while the column is
        still NOT NULL, recorded by the version row that applies it."""
        cursor.execute(
            """
            SELECT is_nullable FROM information_schema.columns
             WHERE table_schema = current_schema()
               AND table_name = 'procedure_submissions' AND column_name = 'image_data'
        """
        )
        row = cursor.fetchone()
        if row and row["is_nullable"] == "NO":
            cursor.execute(
                "ALTER TABLE procedure_submissions ALTER COLUMN image_data DROP NOT NULL"
            )

    # ── Data repairs: run by the owner through scripts/repairs/, never at start ──
    # Spec 002 FR-018. Each returns the rows it changes; without apply=True it only counts.

    @_read_only
    def get_subtopic_attempts(self, user_id) -> list:
        """Spec 008 FR-042: per (course, topic, subtopic) of the student's valid attempts, how
        many and how many right — raw counts for the study report; nothing here keys a rating."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
            SELECT i.course_id, c.name AS course_name, i.topic, i.subtopic,
                   COUNT(*) AS attempts,
                   SUM(CASE WHEN a.is_correct THEN 1 ELSE 0 END) AS correct
            FROM attempts a
            JOIN items i ON i.id = a.item_id
            LEFT JOIN courses c ON c.id = i.course_id
            WHERE a.user_id = %s AND COALESCE(a.elo_valid, 1) = 1 AND i.subtopic IS NOT NULL
            GROUP BY i.course_id, c.name, i.topic, i.subtopic
                """,
                (user_id,),
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    @_read_only
    def get_subtopic_answer_sequence(self, user_id, course_id) -> list:
        """Spec 008 FR-128, FR-129 (delivery VE): the student's valid answers to items of
        `course_id` that have a subtopic, oldest first — topic, subtopic, item and whether it was
        right. The route reads consecutive answers from it and practice the item answered last."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
            SELECT i.topic, i.subtopic, a.item_id, a.is_correct
            FROM attempts a
            JOIN items i ON i.id = a.item_id
            WHERE a.user_id = %s AND i.course_id = %s AND COALESCE(a.elo_valid, 1) = 1
              AND i.subtopic IS NOT NULL
            ORDER BY a.timestamp ASC, a.id ASC
                """,
                (user_id, course_id),
            )
            return [
                {**dict(row), "is_correct": bool(row["is_correct"])} for row in cursor.fetchall()
            ]
        finally:
            self.put_connection(conn)

    def merge_fine_topic_ratings(self, regrouping: dict, apply: bool = False) -> int:
        """Spec 008 T, rule A (owner, 2026-10-20): per student and course, the stored ratings of
        the old fine topics of one coarse topic become one coarse row — the mean rating, the
        mean RD (within 30–350), approximate, the fine keys as provenance — unless the student
        already has that coarse row, which is never touched. Every fine row is copied to
        `student_course_topic_elo_archive` and removed from the live store; attempts are never
        touched. `regrouping` is {course_id: {old_topic: new_topic}}. Returns the fine rows
        found; writes only with `apply`."""
        from src.domain.elo.regrouping import plan_topic_merge

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            fine = []
            for course_id, mapping in regrouping.items():
                if not mapping:
                    continue
                cursor.execute(
                    "SELECT user_id, course_id, topic, current_elo, rd FROM student_course_topic_elo"
                    " WHERE course_id = %s AND topic = ANY(%s)",
                    (course_id, list(mapping)),
                )
                fine += [dict(row) for row in cursor.fetchall()]
            if not apply or not fine:
                return len(fine)
            cursor.execute(
                "SELECT user_id, course_id, topic FROM student_course_topic_elo"
                " WHERE user_id = ANY(%s)",
                (sorted({row["user_id"] for row in fine}),),
            )
            existing = {(r["user_id"], r["course_id"], r["topic"]) for r in cursor.fetchall()}
            for row in plan_topic_merge(fine, regrouping, existing):
                cursor.execute(
                    """INSERT INTO student_course_topic_elo
                        (user_id, course_id, topic, current_elo, rd, origin, approximate,
                         legacy_source_key, reconciled_at)
                    VALUES (%s, %s, %s, %s, %s, 'legacy_topic_row', TRUE, %s, NOW())""",
                    (
                        row["user_id"],
                        row["course_id"],
                        row["topic"],
                        row["rating"],
                        row["rd"],
                        row["source"],
                    ),
                )
            for row in fine:
                coarse = regrouping[row["course_id"]][row["topic"]]
                cursor.execute(
                    """INSERT INTO student_course_topic_elo_archive
                        (user_id, course_id, topic, current_elo, rd, origin, approximate,
                         legacy_source_key, reconciled_at, created_at, updated_at, merged_into)
                    SELECT user_id, course_id, topic, current_elo, rd, origin,
                           CASE WHEN approximate THEN 1 ELSE 0 END, legacy_source_key,
                           reconciled_at, created_at, updated_at, %s
                    FROM student_course_topic_elo
                    WHERE user_id = %s AND course_id = %s AND topic = %s
                    ON CONFLICT DO NOTHING""",
                    (coarse, row["user_id"], row["course_id"], row["topic"]),
                )
                cursor.execute(
                    "DELETE FROM student_course_topic_elo"
                    " WHERE user_id = %s AND course_id = %s AND topic = %s",
                    (row["user_id"], row["course_id"], row["topic"]),
                )
            conn.commit()
            return len(fine)
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def split_topic_ratings(self, splitting: dict, apply: bool = False) -> int:
        """Spec 008 RG (owner, 2026-12-09): each stored rating on a topic the bank split is copied
        to every new topic — the same rating and RD, approximate, the old key as provenance —
        unless the student already has that new row, which is never touched. The old row is
        copied to `student_course_topic_elo_archive` (`merged_into`: the new topics, as JSON) and
        removed from the live store; attempts are never touched. `splitting` is
        {course_id: {old_topic: [new topics]}}. Returns the old rows found; writes only with
        `apply`."""
        from src.domain.elo.regrouping import plan_topic_split

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            old = []
            for course_id, mapping in splitting.items():
                if not mapping:
                    continue
                cursor.execute(
                    "SELECT user_id, course_id, topic, current_elo, rd FROM student_course_topic_elo"
                    " WHERE course_id = %s AND topic = ANY(%s)",
                    (course_id, list(mapping)),
                )
                old += [dict(row) for row in cursor.fetchall()]
            if not apply or not old:
                return len(old)
            cursor.execute(
                "SELECT user_id, course_id, topic FROM student_course_topic_elo"
                " WHERE user_id = ANY(%s)",
                (sorted({row["user_id"] for row in old}),),
            )
            existing = {(r["user_id"], r["course_id"], r["topic"]) for r in cursor.fetchall()}
            for row in plan_topic_split(old, splitting, existing):
                cursor.execute(
                    """INSERT INTO student_course_topic_elo
                        (user_id, course_id, topic, current_elo, rd, origin, approximate,
                         legacy_source_key, reconciled_at)
                    VALUES (%s, %s, %s, %s, %s, 'legacy_topic_row', TRUE, %s, NOW())""",
                    (
                        row["user_id"],
                        row["course_id"],
                        row["topic"],
                        row["rating"],
                        row["rd"],
                        row["source"],
                    ),
                )
            for row in old:
                into = json.dumps(splitting[row["course_id"]][row["topic"]], ensure_ascii=False)
                cursor.execute(
                    """INSERT INTO student_course_topic_elo_archive
                        (user_id, course_id, topic, current_elo, rd, origin, approximate,
                         legacy_source_key, reconciled_at, created_at, updated_at, merged_into)
                    SELECT user_id, course_id, topic, current_elo, rd, origin,
                           CASE WHEN approximate THEN 1 ELSE 0 END, legacy_source_key,
                           reconciled_at, created_at, updated_at, %s
                    FROM student_course_topic_elo
                    WHERE user_id = %s AND course_id = %s AND topic = %s
                    ON CONFLICT DO NOTHING""",
                    (into, row["user_id"], row["course_id"], row["topic"]),
                )
                cursor.execute(
                    "DELETE FROM student_course_topic_elo"
                    " WHERE user_id = %s AND course_id = %s AND topic = %s",
                    (row["user_id"], row["course_id"], row["topic"]),
                )
            conn.commit()
            return len(old)
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def repair_users_without_password(self, apply: bool = False) -> int:
        """Deactivates active users whose password hash is empty (they cannot sign in)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            where = "active = 1 AND (password_hash IS NULL OR TRIM(password_hash) = '')"
            if not apply:
                cursor.execute(f"SELECT COUNT(*) AS n FROM users WHERE {where}")
                return cursor.fetchone()["n"]
            cursor.execute(f"UPDATE users SET active = 0 WHERE {where}")
            changed = cursor.rowcount
            conn.commit()
            return changed
        finally:
            self.put_connection(conn)

    def repair_group_names(self, apply: bool = False) -> int:
        """Fills groups.name_normalized where it is NULL and renames each repeated
        (teacher, name) group but the oldest to «<name>-DUP-<id>», as the migration did before
        spec 002 D1. Names are normalised as create_group does: strip, then lower."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT id, name, teacher_id, name_normalized FROM groups ORDER BY id")
            changes = {}
            seen = set()
            for row in cursor.fetchall():
                key = (row["teacher_id"], row["name_normalized"] or row["name"].strip().lower())
                if key not in seen:
                    seen.add(key)
                    if row["name_normalized"] is None:
                        changes[row["id"]] = (row["name"], key[1])
                    continue
                new_name = f"{row['name']}-DUP-{row['id']}"
                changes[row["id"]] = (new_name, new_name.strip().lower())
            if apply:
                for group_id, (name, normalised) in changes.items():
                    cursor.execute(
                        "UPDATE groups SET name = %s, name_normalized = %s WHERE id = %s",
                        (name, normalised, group_id),
                    )
                conn.commit()
            return len(changes)
        finally:
            self.put_connection(conn)

    def repair_prob_failure(self, apply: bool = False) -> int:
        """Fills attempts.prob_failure where it is NULL, from the rating reconstructed in
        chronological order for each student and topic (approximate: 1000 before the first)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT DISTINCT user_id FROM attempts WHERE prob_failure IS NULL")
            user_ids = [row["user_id"] for row in cursor.fetchall()]
            changed = 0
            for user_id in user_ids:
                cursor.execute(
                    "SELECT id, topic, difficulty, elo_after, prob_failure FROM attempts "
                    "WHERE user_id = %s ORDER BY timestamp ASC, id ASC",
                    (user_id,),
                )
                elo_by_topic = {}  # rating reconstructed before each attempt
                for attempt in cursor.fetchall():
                    if attempt["prob_failure"] is None:
                        elo_before = elo_by_topic.get(attempt["topic"], 1000.0)
                        prob_failure = 1.0 - expected_score(elo_before, attempt["difficulty"])
                        changed += 1
                        if apply:
                            cursor.execute(
                                "UPDATE attempts SET prob_failure = %s WHERE id = %s",
                                (prob_failure, attempt["id"]),
                            )
                    elo_by_topic[attempt["topic"]] = attempt["elo_after"]
            if apply:
                conn.commit()
            return changed
        finally:
            self.put_connection(conn)

    def _seed_admin(self):
        """Crea el usuario admin desde variables de entorno si no existe."""
        admin_password = os.getenv("ADMIN_PASSWORD")
        if not admin_password:
            return

        admin_user = os.getenv("ADMIN_USER", "admin")
        admin_hash = self.hashing.hash_password(admin_password)

        conn = self.get_connection()
        locked = False
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT pg_try_advisory_lock(12346)")
            locked = cursor.fetchone()["pg_try_advisory_lock"]
            if not locked:
                self._skipped_locked_steps.append("seed_admin")
                return
            try:
                cursor.execute("SELECT id FROM users WHERE username = %s", (admin_user,))
                if not cursor.fetchone():
                    cursor.execute(
                        "INSERT INTO users (username, password_hash, role, approved) VALUES (%s, %s, 'admin', 1)",
                        (admin_user, admin_hash),
                    )
                conn.commit()
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
                raise
        finally:
            if locked:
                try:
                    cursor.execute("SELECT pg_advisory_unlock(12346)")
                    conn.commit()
                except Exception:
                    pass
            self.put_connection(conn)

    def _seed_demo_data(self):
        """Crea usuarios, grupos y matrículas demo si no existen (idempotente).

        - profesor1 / demo1234 (docente pre-aprobado)
        - estudiante1 / demo1234 (universidad, Cálculo Diferencial)
        - estudiante2 / demo1234 (colegio, Álgebra Básica)
        - concursante1 / demo1234 (concursos, DIAN)
        """
        demo_hash = self.hashing.hash_password("demo1234")

        conn = self.get_connection()
        locked = False
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT pg_try_advisory_lock(12347)")
            locked = cursor.fetchone()["pg_try_advisory_lock"]
            if not locked:
                self._skipped_locked_steps.append("seed_demo_data")
                return
            try:

                # Profesor demo
                cursor.execute("SELECT id FROM users WHERE username = 'profesor1'")
                if not cursor.fetchone():
                    cursor.execute(
                        "INSERT INTO users (username, password_hash, role, approved) VALUES (%s, %s, 'teacher', 1)",
                        ("profesor1", demo_hash),
                    )

                conn.commit()

                # ID del profesor para crear grupos
                cursor.execute("SELECT id FROM users WHERE username = 'profesor1'")
                profesor_id = cursor.fetchone()["id"]

                # Grupos demo vinculados a cursos del catálogo
                _demo_groups = [
                    ("Grupo Demo - Cálculo", "calculo_diferencial"),
                    ("Grupo Demo - Álgebra", "algebra_basica"),
                    ("Grupo Demo - DIAN", "DIAN"),
                ]
                group_ids = {}
                for g_name, g_course in _demo_groups:
                    g_norm = g_name.strip().lower()
                    cursor.execute(
                        "SELECT id FROM groups WHERE name_normalized = %s AND teacher_id = %s",
                        (g_norm, profesor_id),
                    )
                    row = cursor.fetchone()
                    if not row:
                        cursor.execute(
                            "INSERT INTO groups (name, teacher_id, course_id, name_normalized) VALUES (%s, %s, %s, %s) RETURNING id",
                            (g_name, profesor_id, g_course, g_norm),
                        )
                        conn.commit()
                        group_ids[g_course] = cursor.fetchone()["id"]
                    else:
                        group_ids[g_course] = row["id"]
                        # Asegurar que el grupo tenga course_id (migra grupos legacy sin curso)
                        cursor.execute(
                            "UPDATE groups SET course_id = %s WHERE id = %s AND course_id IS NULL",
                            (g_course, row["id"]),
                        )

                conn.commit()

                # Estudiantes demo: cada uno en su nivel y grupo correspondiente
                _demo_students = [
                    ("estudiante1", "universidad", "calculo_diferencial"),
                    ("estudiante2", "colegio", "algebra_basica"),
                    ("concursante1", "concursos", "DIAN"),
                ]
                for username, edu_level, primary_course in _demo_students:
                    primary_gid = group_ids.get(primary_course)
                    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
                    row = cursor.fetchone()
                    if not row:
                        cursor.execute(
                            "INSERT INTO users (username, password_hash, role, approved, group_id, rating_deviation, education_level) "
                            "VALUES (%s, %s, 'student', 1, %s, 350.0, %s)",
                            (username, demo_hash, primary_gid, edu_level),
                        )
                    else:
                        # Asegurar que el estudiante tenga grupo y nivel asignados
                        cursor.execute(
                            "UPDATE users SET group_id = COALESCE(group_id, %s), "
                            "education_level = COALESCE(education_level, %s) "
                            "WHERE id = %s AND (group_id IS NULL OR education_level IS NULL)",
                            (primary_gid, edu_level, row["id"]),
                        )

                conn.commit()

                # Matrículas demo: cada estudiante se inscribe en su grupo principal
                for username, _edu, primary_course in _demo_students:
                    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
                    student_id = cursor.fetchone()["id"]
                    g_id = group_ids.get(primary_course)
                    cursor.execute(
                        "SELECT 1 FROM enrollments WHERE user_id = %s AND course_id = %s AND group_id = %s",
                        (student_id, primary_course, g_id),
                    )
                    if not cursor.fetchone():
                        cursor.execute(
                            "INSERT INTO enrollments (user_id, course_id, group_id) VALUES (%s, %s, %s)",
                            (student_id, primary_course, g_id),
                        )

                conn.commit()
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
                raise
        finally:
            if locked:
                try:
                    cursor.execute("SELECT pg_advisory_unlock(12347)")
                    conn.commit()
                except Exception:
                    pass
            self.put_connection(conn)

    def _update_password_hash(self, user_id, password):
        """Actualiza el hash de un usuario al nuevo estándar Argon2id."""
        new_hash = self.hashing.hash_password(password)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_hash, user_id))
            conn.commit()
        finally:
            self.put_connection(conn)

    @_timing
    def register_user(
        self,
        username,
        password,
        role="student",
        group_id=None,
        education_level=None,
        grade=None,
        email=None,
        display_name=None,
    ):
        """Registra un nuevo usuario.

        `grade` solo aplica cuando education_level = 'semillero' ('6'–'11').
        `email` opcional — si se provee, se valida formato y unicidad.
        `display_name` (spec 004 FR-020) se guarda normalizado; quien registra valida que el
        estudiante tenga uno.
        """
        from src.domain.identity import normalize_display_name

        display_name = normalize_display_name(display_name)
        if not password or not password.strip():
            return False, "La contraseña es obligatoria."
        if len(password.strip()) < 6:
            return False, "La contraseña debe tener al menos 6 caracteres."
        # Semillero sin grado 6–11 no tiene catálogo: no se registra (spec 001 FR-028m).
        from src.domain.entities import valid_semillero_grade

        if education_level == "semillero" and not valid_semillero_grade(grade):
            return False, "Semillero requiere un grado de 6.º a 11.º."
        # Validar email si se provee
        if email is not None:
            email = email.strip() or None
        if email is not None:
            if not self._valid_email_format(email):
                return False, "Formato de correo inválido."
            if self.email_exists(email):
                return False, "Este correo ya está registrado."
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            password_hash = self.hashing.hash_password(password)
            approved = 0 if role == "teacher" else 1
            _grade = str(grade) if education_level == "semillero" else None
            cursor.execute(
                "INSERT INTO users (username, password_hash, role, approved, group_id, "
                "rating_deviation, education_level, grade, email, display_name) "
                "VALUES (%s, %s, %s, %s, %s, 350.0, %s, %s, %s, %s)",
                (
                    username,
                    password_hash,
                    role,
                    approved,
                    group_id,
                    education_level,
                    _grade,
                    email,
                    display_name,
                ),
            )
            conn.commit()
            return True, "Registro exitoso."
        except psycopg2.IntegrityError:
            conn.rollback()
            return False, "Error: El nombre de usuario ya existe."
        finally:
            self.put_connection(conn)

    @_read_only
    def get_user_by_id(self, user_id: int) -> dict | None:
        """Retorna datos básicos de un usuario por su ID."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id, username, role, group_id, education_level, current_elo, active, approved, "
                "security_version, must_change_password, display_name, access_until, "
                "observer_institution "
                "FROM users WHERE id = %s",
                (user_id,),
            )
            row = cursor.fetchone()
        finally:
            self.put_connection(conn)
        if not row:
            return None
        return {
            "id": row["id"],
            "username": row["username"],
            "role": row["role"],
            "group_id": row["group_id"],
            "education_level": row["education_level"],
            "current_elo": row["current_elo"],
            "active": bool(row["active"]),
            "approved": bool(row["approved"]),
            "security_version": int(row["security_version"] or 0),
            "must_change_password": bool(row["must_change_password"]),
            "display_name": row["display_name"],
            "access_until": _iso_day(row["access_until"]),
            "observer_institution": row["observer_institution"],
        }

    @_timing
    def login_user(self, username, password):
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            # Buscar por username O email
            cursor.execute(
                "SELECT id, username, role, approved, password_hash "
                "FROM users WHERE (username = %s OR (email = %s AND email IS NOT NULL)) AND active = 1 "
                "LIMIT 1",
                (username, username),
            )
            row = cursor.fetchone()
        finally:
            self.put_connection(conn)

        if row:
            user_id = row["id"]
            uname = row["username"]
            role = row["role"]
            approved = row["approved"]
            stored_hash = row["password_hash"]

            # Rechazar cuentas con contraseña vacía o nula
            if not stored_hash or not stored_hash.strip():
                return None

            # 1. Intentar verificación con Argon2
            if stored_hash.startswith("$argon2id$"):
                try:
                    verified, new_hash = self.hashing.verify_and_update(password, stored_hash)
                    if verified:
                        if new_hash:
                            self._update_password_hash(user_id, password)
                        return (user_id, uname, role, approved)
                except Exception:
                    pass

            # 2. Si no es Argon2 o falló, intentar legado
            if self.hashing.verify_legacy_sha256(password, stored_hash):
                self._update_password_hash(user_id, password)
                return (user_id, uname, role, approved)

        return None  # Credenciales inválidas o usuario inactivo

    # ── Email helpers ────────────────────────────────────────────────────────

    @staticmethod
    def _valid_email_format(email: str) -> bool:
        import re

        return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))

    def get_user_by_login(self, login: str):
        """Busca usuario por username O email. Retorna dict o None."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id, username, role, approved, password_hash "
                "FROM users WHERE (username = %s OR (email = %s AND email IS NOT NULL)) AND active = 1 "
                "LIMIT 1",
                (login, login),
            )
            return cursor.fetchone()
        finally:
            self.put_connection(conn)

    def login_account_id(self, login: str):
        """Spec 004 FR-006: the id of the active account a sign-in names — exactly its username or
        its email, as `login_user` matches — or None. For the login limit; it checks no password."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id FROM users WHERE (username = %s OR (email = %s AND email IS NOT NULL))"
                " AND active = 1 ORDER BY id LIMIT 1",
                (login, login),
            )
            row = cursor.fetchone()
            return int(row["id"]) if row else None
        finally:
            self.put_connection(conn)

    def email_exists(self, email: str) -> bool:
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT COUNT(*) AS cnt FROM users WHERE email = %s AND email IS NOT NULL",
                (email,),
            )
            return cursor.fetchone()["cnt"] > 0
        finally:
            self.put_connection(conn)

    def update_user_email(self, user_id: int, email: str) -> None:
        if not self._valid_email_format(email):
            raise ValueError("Formato de correo inválido")
        if self.email_exists(email):
            raise ValueError("Este correo ya está registrado")
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("UPDATE users SET email = %s WHERE id = %s", (email, user_id))
            conn.commit()
        finally:
            self.put_connection(conn)

    def _set_course_topic_rating(self, cursor, user_id, course_id, topic, elo, rd, origin):
        """Write one (course, topic) rating; `origin` is kept from the row's first writer."""
        cursor.execute(
            """
            INSERT INTO student_course_topic_elo
                (user_id, course_id, topic, current_elo, rd, origin, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
            ON CONFLICT (user_id, course_id, topic) DO UPDATE
                SET current_elo = EXCLUDED.current_elo,
                    rd = EXCLUDED.rd,
                    updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, course_id, topic, float(elo), float(rd), origin),
        )

    def _bump_course_topic_rating(self, cursor, user_id, course_id, topic, delta, origin):
        """Add a domain-computed delta atomically, floor 0 (research R3: persistence, not
        arithmetic). An absent row starts from 1000 + delta with this `origin`."""
        cursor.execute(
            """
            INSERT INTO student_course_topic_elo
                (user_id, course_id, topic, current_elo, rd, origin, updated_at)
            VALUES (%s, %s, %s, %s, 350.0, %s, CURRENT_TIMESTAMP)
            ON CONFLICT (user_id, course_id, topic) DO UPDATE
                SET current_elo = GREATEST(0, student_course_topic_elo.current_elo + %s),
                    updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, course_id, topic, max(0.0, 1000.0 + float(delta)), origin, float(delta)),
        )

    def save_answer_transaction(
        self,
        user_id: int,
        item_id: str,
        compute,
        request_id: str | None = None,
        request_fingerprint: str | None = None,
    ) -> bool:
        """Unit of work of one answer: lock, read, compute, persist (spec 001, FR-010, FR-029).

        The rating is the item's own (course, topic) row. `compute` is the domain calculation:

            compute({"elo", "rd", "item_difficulty", "item_rd", "course_id", "topic",
                     "is_test_user"})
                -> (attempt_data, item_difficulty_new, item_rd_new)

        It runs on the locked state and must not do I/O. The attempt is always stored; the
        rating and the item move only when `attempt_data["elo_valid"]` (FR-008, FR-008a).
        Returns False when `request_id` was already recorded (a client retry).
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            # Orden de bloqueo fijo (estudiante → ítem) para no cruzar deadlocks.
            cursor.execute(
                "SELECT id, is_test_user FROM users WHERE id = %s FOR UPDATE", (user_id,)
            )
            user_row = cursor.fetchone()
            cursor.execute(
                "SELECT difficulty, rating_deviation, course_id, topic FROM items"
                " WHERE id = %s FOR UPDATE",
                (item_id,),
            )
            item = cursor.fetchone()
            if item is None:
                raise ValueError("Ítem '%s' no encontrado." % item_id)
            course_id, topic = item["course_id"], item["topic"]
            cursor.execute(
                "SELECT current_elo, rd FROM student_course_topic_elo"
                " WHERE user_id = %s AND course_id = %s AND topic = %s",
                (user_id, course_id, topic),
            )
            rating = cursor.fetchone()

            attempt_data, item_difficulty_new, item_rd_new = compute(
                {
                    "elo": float(rating["current_elo"]) if rating else 1000.0,
                    "rd": float(rating["rd"]) if rating else 350.0,
                    "item_difficulty": float(item["difficulty"]),
                    "item_rd": float(item["rating_deviation"] or 350.0),
                    "course_id": course_id,
                    "topic": topic,
                    "is_test_user": bool(user_row and user_row["is_test_user"]),
                }
            )
            elo_valid = bool(attempt_data["elo_valid"])

            # Siempre registrar el intento
            cursor.execute(
                """INSERT INTO attempts
                   (user_id, item_id, is_correct, difficulty, topic, elo_after,
                    prob_failure, expected_score, time_taken, confidence_score,
                    error_type, rating_deviation, elo_valid, elo_before,
                    request_id, request_fingerprint)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                   ON CONFLICT(user_id, request_id) WHERE request_id IS NOT NULL DO NOTHING""",
                (
                    user_id,
                    item_id,
                    attempt_data["is_correct"],
                    attempt_data.get("difficulty"),
                    topic,
                    attempt_data["elo_after"],
                    attempt_data.get("prob_failure"),
                    attempt_data.get("expected_score"),
                    attempt_data.get("time_taken"),
                    attempt_data.get("confidence_score"),
                    attempt_data.get("error_type"),
                    attempt_data.get("rating_deviation"),
                    1 if elo_valid else 0,
                    attempt_data.get("elo_before"),
                    request_id,
                    request_fingerprint,
                ),
            )
            inserted = cursor.rowcount == 1
            if inserted and elo_valid:
                cursor.execute(
                    "UPDATE items SET difficulty = %s, rating_deviation = %s WHERE id = %s",
                    (item_difficulty_new, item_rd_new, item_id),
                )
                self._set_course_topic_rating(
                    cursor,
                    user_id,
                    course_id,
                    topic,
                    attempt_data["elo_after"],
                    attempt_data["rating_deviation"],
                    "practice",
                )
            if inserted:
                # Spec 005 FR-031: the answer closes the item's KatIA conversation, in the same
                # transaction, so its outcome cannot disagree with the attempt.
                self._close_katia_conversations(
                    cursor,
                    user_id,
                    close_outcome("answer", bool(attempt_data["is_correct"])),
                    item_id,
                )
            conn.commit()
            return inserted
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_all_attempts_for_calibration(
        self,
        education_level: str = None,
        exclude_test_users: bool = True,
    ) -> list:
        """Retorna intentos filtrados para calibración ML.

        Filtra elo_valid=1 y opcionalmente is_test_user=0.
        luisito-s y torieg (is_test_user=1) siempre excluidos en análisis.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            params = []
            where = ["a.elo_valid = 1"]
            if exclude_test_users:
                where.append("COALESCE(u.is_test_user, 0) = 0")
            if education_level:
                where.append("u.education_level = %s")
                params.append(education_level)
            cursor.execute(
                f"""SELECT a.id, a.user_id, a.item_id, a.is_correct,
                           a.expected_score, a.elo_valid, a.time_taken,
                           u.education_level
                    FROM attempts a
                    JOIN users u ON a.user_id = u.id
                    WHERE {' AND '.join(where)}
                    ORDER BY a.timestamp""",
                params,
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    @_timing
    @_read_only
    def get_study_streak(self, user_id, course_id=None):
        """Calcula la racha de días consecutivos de estudio del estudiante.

        Si course_id se proporciona, solo cuenta los días con actividad en ese
        curso específico (racha independiente por materia). Sin course_id,
        cuenta cualquier actividad (racha global).
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if course_id:
                cursor.execute(
                    """
                    SELECT DISTINCT DATE(a.timestamp) AS d
                    FROM attempts a
                    JOIN items i ON i.id = a.item_id
                    WHERE a.user_id = %s AND i.course_id = %s
                    ORDER BY d DESC
                """,
                    (user_id, course_id),
                )
            else:
                cursor.execute(
                    """
                    SELECT DISTINCT DATE(timestamp) AS d FROM attempts WHERE user_id = %s
                    UNION
                    SELECT DISTINCT DATE(submitted_at) AS d FROM procedure_submissions WHERE student_id = %s
                    ORDER BY d DESC
                """,
                    (user_id, user_id),
                )
            dates = [str(row["d"]) for row in cursor.fetchall()]
        finally:
            self.put_connection(conn)

        if not dates:
            return 0

        from datetime import date, timedelta

        today = date.today()
        streak = 0
        expected = today if dates[0] == str(today) else today - timedelta(days=1)
        for d_str in dates:
            if d_str == str(expected):
                streak += 1
                expected -= timedelta(days=1)
            elif d_str < str(expected):
                break
        return streak

    def get_activity_heatmap(self, user_id: int, days: int = 70) -> dict:
        """Retorna {date: count} con el número de intentos por día (últimos N días)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT DATE(timestamp) AS d, COUNT(*) AS cnt
                FROM attempts
                WHERE user_id = %s AND timestamp >= NOW() - INTERVAL '%s days'
                GROUP BY d
            """,
                (user_id, days),
            )
            rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return {str(row["d"]): row["cnt"] for row in rows}

    def save_problem_report(self, user_id: int, description: str) -> None:
        """Guarda un reporte de problema técnico enviado por un usuario."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "INSERT INTO problem_reports (user_id, description) VALUES (%s, %s)",
                (user_id, description),
            )
            conn.commit()
        finally:
            self.put_connection(conn)

    def get_problem_reports(self, status: str = None) -> list:
        """Devuelve reportes de problemas. Con status='pending' solo los pendientes."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if status:
                cursor.execute(
                    """
                    SELECT pr.id, pr.user_id, u.username, pr.description, pr.status, pr.created_at
                    FROM problem_reports pr
                    JOIN users u ON u.id = pr.user_id
                    WHERE pr.status = %s
                    ORDER BY pr.created_at DESC
                """,
                    (status,),
                )
            else:
                cursor.execute(
                    """
                    SELECT pr.id, pr.user_id, u.username, pr.description, pr.status, pr.created_at
                    FROM problem_reports pr
                    JOIN users u ON u.id = pr.user_id
                    ORDER BY pr.created_at DESC
                """
                )
            return [dict(r) for r in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    def mark_problem_resolved(self, report_id: int) -> None:
        """Marca un reporte de problema como resuelto."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "UPDATE problem_reports SET status = 'resolved' WHERE id = %s", (report_id,)
            )
            conn.commit()
        finally:
            self.put_connection(conn)

    def get_audit_group_changes(self, limit: int = 100) -> list:
        """Devuelve las reasignaciones de grupo auditadas, más recientes primero."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT a.id, a.student_id, s.username AS student_username,
                       a.old_group_id, og.name AS old_group_name,
                       a.new_group_id, ng.name AS new_group_name,
                       a.admin_id, ad.username AS admin_username,
                       a.timestamp
                FROM audit_group_changes a
                LEFT JOIN users s ON s.id = a.student_id
                LEFT JOIN users ad ON ad.id = a.admin_id
                LEFT JOIN groups og ON og.id = a.old_group_id
                LEFT JOIN groups ng ON ng.id = a.new_group_id
                ORDER BY a.timestamp DESC
                LIMIT %s
            """,
                (limit,),
            )
            rows = []
            for r in cursor.fetchall():
                d = dict(r)
                if d.get("timestamp") is not None:
                    d["timestamp"] = str(d["timestamp"])
                rows.append(d)
            return rows
        finally:
            self.put_connection(conn)

    # ── KatIA conversations (spec 005 K3) ───────────────────────────────

    def _close_katia_conversations(
        self, cursor, user_id: int, outcome: str, item_id: str | None = None
    ) -> list:
        """Closes the student's open conversations (only `item_id`'s when given) with `outcome`:
        «sin_clasificar» until the difficulty is classified. Their text is read, then deleted in
        the caller's transaction (FR-032). Returns [{"id", "messages": [{"role", "text"}]}]."""
        if item_id is None:
            cursor.execute(
                "SELECT id FROM katia_conversations WHERE user_id = %s AND status = 'open'"
                " ORDER BY id FOR UPDATE",
                (user_id,),
            )
        else:
            cursor.execute(
                "SELECT id FROM katia_conversations"
                " WHERE user_id = %s AND item_id = %s AND status = 'open' ORDER BY id FOR UPDATE",
                (user_id, item_id),
            )
        closed = []
        for row in cursor.fetchall():
            conversation_id = row["id"]
            cursor.execute(
                "SELECT role, text FROM katia_messages WHERE conversation_id = %s ORDER BY id",
                (conversation_id,),
            )
            messages = [{"role": r["role"], "text": r["text"]} for r in cursor.fetchall()]
            cursor.execute(
                "UPDATE katia_conversations SET status = 'closed', outcome = %s,"
                " difficulty = 'sin_clasificar', closed_at = CURRENT_TIMESTAMP"
                " WHERE id = %s AND status = 'open'",
                (outcome, conversation_id),
            )
            cursor.execute(
                "DELETE FROM katia_messages WHERE conversation_id = %s", (conversation_id,)
            )
            closed.append({"id": conversation_id, "messages": messages})
        return closed

    def open_katia_conversation(
        self, user_id: int, course_id: str, item_id: str, topic: str, history_turns: int
    ) -> dict:
        """The student's open conversation about the item, opened if there is none, with its
        last `history_turns` turns in order (FR-030). Returns {"id", "history"}."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "INSERT INTO katia_conversations (user_id, course_id, item_id, topic)"
                " VALUES (%s, %s, %s, %s)"
                " ON CONFLICT (user_id, item_id) WHERE status = 'open' DO NOTHING",
                (user_id, course_id, item_id, topic),
            )
            cursor.execute(
                "SELECT id FROM katia_conversations"
                " WHERE user_id = %s AND item_id = %s AND status = 'open'",
                (user_id, item_id),
            )
            conversation_id = cursor.fetchone()["id"]
            cursor.execute(
                "SELECT role, text FROM katia_messages WHERE conversation_id = %s"
                " ORDER BY id DESC LIMIT %s",
                (conversation_id, 2 * history_turns),
            )
            history = [{"role": r["role"], "text": r["text"]} for r in reversed(cursor.fetchall())]
            conn.commit()
            return {"id": conversation_id, "history": history}
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def record_katia_turn(
        self, conversation_id: int, student_text: str, katia_text: str | None
    ) -> bool:
        """Adds a turn to an open conversation: the student's message and KatIA's reply, or no
        reply when it was replaced (FR-022). False when the conversation closed meanwhile."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "UPDATE katia_conversations SET turns = turns + 1,"
                " last_message_at = CURRENT_TIMESTAMP WHERE id = %s AND status = 'open'",
                (conversation_id,),
            )
            if cursor.rowcount != 1:
                conn.rollback()
                return False
            cursor.execute(
                "INSERT INTO katia_messages (conversation_id, role, text)"
                " VALUES (%s, 'student', %s)",
                (conversation_id, student_text),
            )
            if katia_text is not None:
                cursor.execute(
                    "INSERT INTO katia_messages (conversation_id, role, text)"
                    " VALUES (%s, 'katia', %s)",
                    (conversation_id, katia_text),
                )
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def open_katia_transcripts(self, user_id: int, item_id: str) -> list:
        """The text of the student's open conversation about the item, read before an answer
        closes it: [{"id", "messages"}]."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id FROM katia_conversations"
                " WHERE user_id = %s AND item_id = %s AND status = 'open'",
                (user_id, item_id),
            )
            transcripts = []
            for row in cursor.fetchall():
                cursor.execute(
                    "SELECT role, text FROM katia_messages WHERE conversation_id = %s"
                    " ORDER BY id",
                    (row["id"],),
                )
                messages = [{"role": r["role"], "text": r["text"]} for r in cursor.fetchall()]
                transcripts.append({"id": row["id"], "messages": messages})
            conn.commit()
            return transcripts
        finally:
            self.put_connection(conn)

    def close_katia_conversations(self, user_id: int, outcome: str) -> list:
        """Closes every open conversation of the student (another item, the end of the session)
        and deletes its text. Returns the closed ones with their text: [{"id", "messages"}]."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            closed = self._close_katia_conversations(cursor, user_id, outcome)
            conn.commit()
            return closed
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def expire_stale_katia_conversations(self, max_age_hours: int = 24) -> list:
        """Closes as «abandonado» every conversation with no message for `max_age_hours`, and
        deletes any text left of a closed one (FR-031, FR-032, SC-004). Returns the closed ones
        with their text: [{"id", "messages"}]."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT user_id, item_id FROM katia_conversations WHERE status = 'open'"
                " AND last_message_at < CURRENT_TIMESTAMP - %s * INTERVAL '1 hour'"
                " ORDER BY id",
                (max_age_hours,),
            )
            stale = [(row["user_id"], row["item_id"]) for row in cursor.fetchall()]
            closed = []
            for user_id, item_id in stale:
                closed += self._close_katia_conversations(cursor, user_id, "abandonado", item_id)
            cursor.execute(
                "DELETE FROM katia_messages WHERE conversation_id IN"
                " (SELECT id FROM katia_conversations WHERE status = 'closed')"
            )
            conn.commit()
            return closed
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def set_katia_difficulty(self, conversation_id: int, difficulty: str) -> None:
        """Records the kind of difficulty of a closed conversation (N2)."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE katia_conversations SET difficulty = %s"
                    " WHERE id = %s AND status = 'closed'",
                    (difficulty, conversation_id),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_katia_conversations(self, user_id: int, limit: int = 200) -> list:
        """The student's closed conversations, newest first: summaries, never text (FR-033)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT k.id, k.course_id, c.name AS course_name, k.topic, k.item_id, k.turns,
                       k.outcome, k.difficulty, k.misconception_tag, k.opened_at, k.closed_at
                FROM katia_conversations k
                LEFT JOIN courses c ON c.id = k.course_id
                WHERE k.user_id = %s AND k.status = 'closed'
                ORDER BY k.closed_at DESC, k.id DESC
                LIMIT %s
                """,
                (user_id, limit),
            )
            rows = []
            for row in cursor.fetchall():
                summary = dict(row)
                for key in ("opened_at", "closed_at"):
                    if summary[key] is not None:
                        summary[key] = str(summary[key])[:19]
                rows.append(summary)
            return rows
        finally:
            self.put_connection(conn)

    def export_teacher_katia_summary(self, teacher_id: int, group_id: int = None) -> list:
        """Closed conversations of the teacher's students, counted per course, topic and
        outcome: no student, no text (FR-033)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            _filter = "WHERE group_id = %s" if group_id else ""
            _params = [teacher_id, teacher_id] + ([group_id] if group_id else [])
            cursor.execute(
                f"""
                WITH {self._teacher_links_cte()}
                SELECT k.course_id, c.name AS course_name, k.topic, k.outcome,
                       COUNT(*) AS conversations
                FROM katia_conversations k
                LEFT JOIN courses c ON c.id = k.course_id
                -- Spec 006 FR-040: the teacher's set, in the courses that link them.
                WHERE k.status = 'closed'
                  AND k.user_id IN (SELECT user_id FROM teacher_links {_filter})
                  AND {self._linked_course("k.user_id", "k.course_id")}
                GROUP BY k.course_id, c.name, k.topic, k.outcome
                ORDER BY k.course_id, k.topic, k.outcome
                """,
                _params,
            )
            return [dict(row) for row in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    def repair_katia_texts(self, apply: bool = False) -> int:
        """Spec 005 N3: deletes the messages typed before K3, kept with no expiry in
        `katia_interactions` (no summary can be rebuilt from them)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not apply:
                cursor.execute("SELECT COUNT(*) AS n FROM katia_interactions")
                return cursor.fetchone()["n"]
            cursor.execute("DELETE FROM katia_interactions")
            changed = cursor.rowcount
            conn.commit()
            return changed
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    # ── KatIA interactions ──────────────────────────────────────────────

    def save_katia_interaction(
        self,
        user_id: int,
        course_id: str,
        item_id: str,
        item_topic: str,
        student_message: str,
        katia_response: str = None,
    ) -> None:
        """Registra una interacción del estudiante con el chat socrático de KatIA."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "INSERT INTO katia_interactions (user_id, course_id, item_id, item_topic, "
                "student_message, katia_response) VALUES (%s, %s, %s, %s, %s, %s)",
                (user_id, course_id, item_id, item_topic, student_message, katia_response),
            )
            conn.commit()
        finally:
            self.put_connection(conn)

    def get_katia_interactions(self, user_id: int, limit: int = 200) -> list:
        """Retorna las interacciones de un estudiante con KatIA."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT ki.id, ki.course_id, c.name AS course_name,
                       ki.item_id, ki.item_topic, ki.student_message,
                       ki.katia_response, ki.created_at
                FROM katia_interactions ki
                LEFT JOIN courses c ON c.id = ki.course_id
                WHERE ki.user_id = %s
                ORDER BY ki.created_at DESC
                LIMIT %s
            """,
                (user_id, limit),
            )
            rows = cursor.fetchall()
            return [dict(r) for r in rows]
        finally:
            self.put_connection(conn)

    def export_teacher_katia_interactions(self, teacher_id: int, group_id: int = None) -> list:
        """Exporta interacciones de KatIA de los estudiantes del docente."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            _filter = ""
            _params = [teacher_id]
            if group_id:
                _filter = "AND u.group_id = %s"
                _params.append(group_id)
            cursor.execute(
                f"""
                SELECT u.id AS student_id, COALESCE(u.display_name, u.username) AS name, g.name AS group_name,
                       ki.course_id, c.name AS course_name,
                       ki.item_topic, ki.student_message,
                       ki.katia_response, ki.created_at
                FROM katia_interactions ki
                JOIN users u ON u.id = ki.user_id
                JOIN groups g ON g.id = u.group_id
                LEFT JOIN courses c ON c.id = ki.course_id
                WHERE g.teacher_id = %s
                  AND COALESCE(u.is_test_user, 0) = 0
                  {_filter}
                ORDER BY ki.created_at DESC
            """,
                _params,
            )
            rows = cursor.fetchall()
            return [dict(r) for r in rows]
        finally:
            self.put_connection(conn)

    @_timing
    def save_weekly_ranking(self, group_id, rows):
        """Store `rows` (RatingReadService.ranking_view(scope="weekly") entries) as this week's
        snapshot (FR-028g). `rank` is the competition rank; pending rows (no rank) are not stored.
        Idempotent per week + group + user."""
        from datetime import date, timedelta

        today = date.today()
        week_start = today - timedelta(days=today.weekday())  # lunes
        week_end = week_start + timedelta(days=6)  # domingo
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                for r in rows:
                    if r["rank"] is None:
                        continue
                    cursor.execute(
                        """INSERT INTO weekly_rankings
                           (week_start, week_end, group_id, rank, user_id, username, global_elo,
                            attempts_count)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                           ON CONFLICT (week_start, group_id, user_id) DO NOTHING""",
                        (
                            week_start,
                            week_end,
                            group_id,
                            r["rank"],
                            r["user_id"],
                            r["username"],
                            r["rating"],
                            r["attempts_in_window"],
                        ),
                    )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_ranking_history(self, group_id, weeks=4):
        """Historial de rankings de las últimas N semanas."""
        from datetime import date, timedelta

        cutoff = date.today() - timedelta(weeks=weeks)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT week_start, week_end, rank, username, global_elo, attempts_count
                FROM weekly_rankings
                WHERE group_id = %s AND week_start >= %s
                ORDER BY week_start DESC, rank ASC
            """,
                (group_id, str(cutoff)),
            )
            rows = cursor.fetchall()
            return [
                {
                    "week_start": str(row["week_start"]),
                    "week_end": str(row["week_end"]),
                    "rank": row["rank"],
                    "username": row["username"],
                    "global_elo": float(row["global_elo"]),
                    "attempts_count": row["attempts_count"],
                }
                for row in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    @_read_only
    def get_total_attempts_count(self, user_id):
        """Retorna el número total de intentos de un estudiante."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT COUNT(*) AS cnt FROM attempts WHERE user_id = %s", (user_id,))
            count = cursor.fetchone()["cnt"]
            return count
        finally:
            self.put_connection(conn)

    @_timing
    def get_latest_attempts(self, user_id, limit=20):
        """Retorna los últimos N intentos con el resultado real, esperado, ELO y timestamp."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT is_correct, expected_score, prob_failure, elo_after, timestamp
                FROM attempts
                WHERE user_id = %s
                ORDER BY timestamp DESC
                LIMIT %s
            """,
                (user_id, limit),
            )
            rows = cursor.fetchall()
        finally:
            self.put_connection(conn)

        results = []
        for row in rows:
            is_correct = row["is_correct"]
            expected = row["expected_score"]
            prob_fail = row["prob_failure"]
            elo_after = row["elo_after"]
            timestamp = row["timestamp"]
            actual = 1.0 if is_correct else 0.0
            if expected is None and prob_fail is not None:
                expected = 1.0 - prob_fail
            elif expected is None:
                expected = 0.5
            results.append(
                {
                    "actual": actual,
                    "expected": expected,
                    "elo_after": elo_after,
                    "timestamp": str(timestamp)[:10] if timestamp else None,
                }
            )
        return results

    @_timing
    def get_attempts_for_ai(self, user_id, limit=20):
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT topic, difficulty, is_correct, timestamp
                FROM attempts
                WHERE user_id = %s
                ORDER BY timestamp DESC
                LIMIT %s
            """,
                (user_id, limit),
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            self.put_connection(conn)

    @_timing
    @_read_only
    def get_answered_item_ids(self, user_id):
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT DISTINCT item_id FROM attempts WHERE user_id = %s", (user_id,))
            rows = cursor.fetchall()
            return [r["item_id"] for r in rows]
        finally:
            self.put_connection(conn)

    # ── Spec 001: raw rating rows and ranking participants ───────────────────
    # Raw rows only: no averaging, rounding or ordering by rating (constitution III).

    @_timing
    @_read_only
    def get_course_topic_ratings(self, user_id, course_id=None):
        """Rows of student_course_topic_elo for one student (never the legacy store)."""
        rows = self.get_course_topic_ratings_bulk([user_id], course_id)
        return [{k: v for k, v in r.items() if k != "user_id"} for r in rows]

    @_timing
    @_read_only
    def get_course_topic_ratings_bulk(self, user_ids, course_id=None):
        if not user_ids:
            return []
        query = (
            "SELECT user_id, course_id, topic, current_elo, rd, origin, approximate"
            " FROM student_course_topic_elo WHERE user_id = ANY(%s)"
        )
        params = [list(user_ids)]
        if course_id is not None:
            query += " AND course_id = %s"
            params.append(course_id)
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query + " ORDER BY user_id, course_id, topic", params)
                rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return [
            {
                "user_id": r["user_id"],
                "course_id": r["course_id"],
                "topic": r["topic"],
                "elo": float(r["current_elo"]),
                "rd": float(r["rd"]),
                "origin": r["origin"],
                "approximate": bool(r["approximate"]),
            }
            for r in rows
        ]

    @_timing
    def get_current_context_course_ids(self, user_id):
        """Enrolled courses in the catalogue of the student's current level and grade."""
        return self.get_current_context_course_ids_bulk([user_id])[user_id]

    @_timing
    @_read_only
    def get_current_context_course_ids_bulk(self, user_ids):
        from src.domain.entities import in_catalogue

        result = {user_id: [] for user_id in user_ids}
        if not user_ids:
            return result
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT e.user_id, e.course_id, c.block, u.education_level, u.grade"
                    " FROM enrollments e JOIN courses c ON c.id = e.course_id"
                    " JOIN users u ON u.id = e.user_id"
                    " WHERE e.user_id = ANY(%s) ORDER BY e.user_id, e.course_id",
                    (list(user_ids),),
                )
                rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        for r in rows:
            if in_catalogue(r["education_level"], r["grade"], r["course_id"], r["block"]):
                result[r["user_id"]].append(r["course_id"])
        return result

    @_timing
    @_read_only
    def get_ranking_participants(
        self,
        scope,
        group_id=None,
        course_id=None,
        education_level=None,
        grade=None,
        window_days=7,
    ):
        """Who appears in a ranking (FR-028f) — never what they are ranked by."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                if scope == "group":
                    cursor.execute(
                        "SELECT id, username, COALESCE(display_name, username) AS name FROM users"
                        " WHERE group_id = %s AND role = 'student' AND active = 1"
                        " AND COALESCE(is_test_user, 0) = 0 ORDER BY id",
                        (group_id,),
                    )
                    return [
                        {
                            "user_id": r["id"],
                            "username": r["username"],
                            "name": r["name"],
                            "attempts_in_window": 0,
                        }
                        for r in cursor.fetchall()
                    ]
                where = ["u.role = 'student'", "a.timestamp >= NOW() - (%s * INTERVAL '1 day')"]
                params = [int(window_days)]
                if scope == "weekly":
                    where.append("u.group_id = %s")
                    params.append(group_id)
                elif scope == "global":
                    if education_level:
                        where.append("u.education_level = %s")
                        params.append(education_level)
                    if grade:
                        where.append("u.grade = %s")
                        params.append(grade)
                elif scope != "course" or course_id is None:
                    raise ValueError(f"Unknown ranking scope {scope!r} or missing course_id.")
                join = ""
                if course_id is not None and scope in ("course", "weekly"):
                    join = " JOIN items i ON i.id = a.item_id"
                    where.append("i.course_id = %s")
                    params.append(course_id)
                cursor.execute(
                    "SELECT u.id, u.username, COALESCE(u.display_name, u.username) AS name,"
                    " COUNT(a.id) AS attempts FROM attempts a"
                    f" JOIN users u ON u.id = a.user_id{join} WHERE {' AND '.join(where)}"
                    " GROUP BY u.id, u.username, u.display_name ORDER BY u.id",
                    params,
                )
                rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return [
            {
                "user_id": r["id"],
                "username": r["username"],
                "name": r["name"],
                "attempts_in_window": r["attempts"],
            }
            for r in rows
        ]

    @_timing
    def get_group_course_id(self, group_id):
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("SELECT course_id FROM groups WHERE id = %s", (group_id,))
                row = cursor.fetchone()
        finally:
            self.put_connection(conn)
        return row["course_id"] if row else None

    def get_student_group(self, user_id) -> dict | None:
        """Spec 001 FR-028v: the student's own group — `group_id`, its `course_id` and whether its
        teacher is an approved, active teacher (`teacher_ok`) — or None without one."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT g.id AS group_id, g.course_id,
                           (t.role = 'teacher' AND t.active = 1 AND t.approved = 1) AS teacher_ok
                    FROM users s
                    JOIN groups g ON g.id = s.group_id
                    JOIN users t ON t.id = g.teacher_id
                    WHERE s.id = %s
                """,
                    (user_id,),
                )
                row = cursor.fetchone()
        finally:
            self.put_connection(conn)
        if row is None:
            return None
        return {
            "group_id": row["group_id"],
            "course_id": row["course_id"],
            "teacher_ok": bool(row["teacher_ok"]),
        }

    def _reconcile_legacy_ratings(self) -> int:
        """One-time, idempotent: approximate baselines from legacy rows (spec 001, research R10).

        Reads raw rows, lets the domain plan which (course, topic) ratings to create, inserts
        them with ON CONFLICT DO NOTHING. Legacy rows are never changed. Runs under the
        migration advisory lock: another instance holding it reconciles instead (returns 0).
        """
        from src.domain.elo.reconciliation import plan_reconciliation

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT pg_try_advisory_xact_lock(12345) AS locked")
            if not cursor.fetchone()["locked"]:
                conn.rollback()
                self._skipped_locked_steps.append("reconcile_legacy_ratings")
                return 0
            results = []
            for query in (
                "SELECT user_id, topic, current_elo, rd, updated_at FROM student_topic_elo",
                "SELECT DISTINCT a.user_id, i.course_id, i.topic, a.topic AS rating_key FROM attempts a"
                " JOIN items i ON i.id = a.item_id WHERE a.topic IS NOT NULL",
                "SELECT user_id, course_id FROM diagnostics",
                "SELECT DISTINCT course_id, topic FROM items WHERE course_id IS NOT NULL",
                "SELECT id, name FROM courses",
                "SELECT user_id, course_id, topic FROM student_course_topic_elo",
            ):
                cursor.execute(query)
                results.append([tuple(r.values()) for r in cursor.fetchall()])
            legacy, attempts, diagnostics, topics, names, existing = results
            rows = plan_reconciliation(legacy, attempts, diagnostics, topics, dict(names), existing)
            created = 0
            for r in rows:
                cursor.execute(
                    """INSERT INTO student_course_topic_elo
                       (user_id, course_id, topic, current_elo, rd, origin, approximate,
                        legacy_source_key, reconciled_at, updated_at)
                       VALUES (%s, %s, %s, %s, %s, %s, TRUE, %s, NOW(), NOW())
                       ON CONFLICT (user_id, course_id, topic) DO NOTHING""",
                    (
                        r["user_id"],
                        r["course_id"],
                        r["topic"],
                        r["elo"],
                        r["rd"],
                        r["origin"],
                        r["legacy_source_key"],
                    ),
                )
                created += cursor.rowcount
            conn.commit()
            return created
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    @_timing
    def get_user_history_full(self, user_id):
        """Devuelve historial completo para gráficas."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT timestamp, topic, elo_after, time_taken FROM attempts WHERE user_id = %s ORDER BY timestamp ASC",
                (user_id,),
            )
            rows = cursor.fetchall()
            return [
                {
                    "timestamp": r["timestamp"],
                    "topic": r["topic"],
                    "elo": r["elo_after"],
                    "time_taken": r["time_taken"],
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    # ─── Métodos para ADMIN ─────────────────────────────────────────────────────

    @_timing
    def get_pending_teachers(self):
        """Retorna lista de teachers pendientes de aprobación."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id, username, created_at FROM users WHERE role = 'teacher' AND approved = 0 ORDER BY created_at DESC"
            )
            rows = cursor.fetchall()
            return [
                {"id": r["id"], "username": r["username"], "created_at": r["created_at"]}
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def get_approved_teachers(self):
        """Retorna lista de teachers aprobados y activos."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id, username, created_at FROM users WHERE role = 'teacher' AND approved = 1 AND active = 1 ORDER BY username ASC"
            )
            rows = cursor.fetchall()
            return [
                {"id": r["id"], "username": r["username"], "created_at": r["created_at"]}
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def deactivate_user(self, user_id):
        """Da de baja (desactiva) a un usuario por id."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("UPDATE users SET active = 0 WHERE id = %s", (user_id,))
            conn.commit()
        finally:
            self.put_connection(conn)

    @_timing
    def reactivate_user(self, user_id):
        """Reactiva un usuario dado de baja, conservando todo su progreso."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("UPDATE users SET active = 1 WHERE id = %s", (user_id,))
            conn.commit()
        finally:
            self.put_connection(conn)

    @_timing
    def approve_teacher(self, user_id):
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("UPDATE users SET approved = 1 WHERE id = %s", (user_id,))
            conn.commit()
        finally:
            self.put_connection(conn)

    @_timing
    def reject_teacher(self, user_id):
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("DELETE FROM users WHERE id = %s AND role = 'teacher'", (user_id,))
            conn.commit()
        finally:
            self.put_connection(conn)

    # ─── Métodos para TEACHER ────────────────────────────────────────────────────

    @_timing
    def get_all_students(self):
        """Retorna lista de todos los estudiantes activos."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id, username, created_at FROM users WHERE role = 'student' AND active = 1 ORDER BY username ASC"
            )
            rows = cursor.fetchall()
            return [
                {"id": r["id"], "username": r["username"], "created_at": r["created_at"]}
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def get_all_students_admin(self):
        """Retorna TODOS los estudiantes (activos e inactivos) con su grupo para el panel admin."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT u.id, u.username, u.role, u.education_level, u.active, u.created_at,
                       g.name as group_name
                FROM users u
                LEFT JOIN groups g ON u.group_id = g.id
                WHERE u.role = 'student'
                ORDER BY u.username ASC
            """
            )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["id"],
                    "username": r["username"],
                    "role": r["role"],
                    "education_level": r["education_level"],
                    "active": r["active"],
                    "created_at": r["created_at"],
                    "group_name": r["group_name"],
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    # ── Spec 004 E2: passwords, security version, administrative account operations ──────

    def get_accounts_admin(self):
        """Students and teachers for the admin panel: role, state, group, forced change, and the
        linked identification (spec 009 FR-013: the admin sees it)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT u.id, u.username, u.display_name, u.role, u.education_level, u.approved, u.active,
                       u.must_change_password, u.access_until, u.observer_institution,
                       u.created_at, g.name AS group_name, si.identification
                FROM users u
                LEFT JOIN groups g ON u.group_id = g.id
                LEFT JOIN student_identifications si ON si.user_id = u.id
                WHERE u.role IN ('student', 'teacher')
                ORDER BY u.role, u.username
            """
            )
            return [{**r, "access_until": _iso_day(r["access_until"])} for r in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    def verify_user_password(self, user_id, password):
        """FR-026: whether `password` is the current password of the active account."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT password_hash FROM users WHERE id = %s AND active = 1", (user_id,)
            )
            row = cursor.fetchone()
        finally:
            self.put_connection(conn)
        stored = row["password_hash"] if row else None
        if not stored or not stored.strip():
            return False
        if stored.startswith("$argon2id$"):
            try:
                verified, _ = self.hashing.verify_and_update(password, stored)
            except ValueError:  # malformed hash: not this password
                return False
            return bool(verified)
        return self.hashing.verify_legacy_sha256(password, stored)

    def set_user_password(self, user_id, password, must_change=False):
        """FR-028: replace the password (Argon2id), set or clear the forced change and advance the
        security version, in one transaction. The new version, or None without such an account."""
        password_hash = self.hashing.hash_password(password)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "UPDATE users SET password_hash = %s, must_change_password = %s,"
                " security_version = COALESCE(security_version, 0) + 1 WHERE id = %s"
                " RETURNING security_version",
                (password_hash, 1 if must_change else 0, user_id),
            )
            row = cursor.fetchone()
            conn.commit()
            return int(row["security_version"]) if row else None
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    @staticmethod
    def _is_active_admin(cursor, admin_id):
        cursor.execute("SELECT role FROM users WHERE id = %s AND active = 1", (admin_id,))
        row = cursor.fetchone()
        return bool(row) and row["role"] == "admin"

    def reset_user_password(self, admin_id, user_id, temporary_password):
        """FR-029: the admin gives a student or teacher a temporary password that must be changed;
        every earlier session ends (security version) and the operation is recorded, without the
        password. Returns (ok, message)."""
        password_hash = self.hashing.hash_password(temporary_password)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return False, "Solo un administrador puede restablecer el acceso."
            cursor.execute("SELECT role FROM users WHERE id = %s FOR UPDATE", (user_id,))
            row = cursor.fetchone()
            if not row or row["role"] not in ("student", "teacher"):
                conn.rollback()
                return False, "La cuenta no existe o no es de estudiante ni de docente."
            cursor.execute(
                "UPDATE users SET password_hash = %s, must_change_password = 1,"
                " security_version = COALESCE(security_version, 0) + 1 WHERE id = %s",
                (password_hash, user_id),
            )
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action)"
                " VALUES (%s, %s, 'password_reset')",
                (admin_id, user_id),
            )
            conn.commit()
            return True, "Contraseña restablecida."
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def teacher_reset_student_password(self, teacher_id, student_id, temporary_password):
        """Spec 004 FR-097: an active, approved teacher gives one of their own students — main
        group or enrolment through one of the teacher's groups, active, not a test account — a
        temporary password that must be changed; every earlier session ends and the operation is
        recorded with the teacher as actor, without the password. Returns (ok, message)."""
        password_hash = self.hashing.hash_password(temporary_password)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT 1 FROM users WHERE id = %s AND role = 'teacher' AND active = 1"
                " AND approved = 1",
                (teacher_id,),
            )
            if not cursor.fetchone():
                conn.rollback()
                return False, "Solo un docente aprobado puede restablecer el acceso."
            cursor.execute(
                "SELECT 1 FROM users u WHERE u.id = %s AND u.role = 'student' AND u.active = 1"
                " AND COALESCE(u.is_test_user, 0) = 0 AND ("
                " u.group_id IN (SELECT id FROM groups WHERE teacher_id = %s) OR EXISTS ("
                " SELECT 1 FROM enrollments e JOIN groups g ON g.id = e.group_id"
                " WHERE e.user_id = u.id AND g.teacher_id = %s)) FOR UPDATE",
                (student_id, teacher_id, teacher_id),
            )
            if not cursor.fetchone():
                conn.rollback()
                return False, "El estudiante no existe o no es de tus grupos."
            cursor.execute(
                "UPDATE users SET password_hash = %s, must_change_password = 1,"
                " security_version = COALESCE(security_version, 0) + 1 WHERE id = %s",
                (password_hash, student_id),
            )
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action)"
                " VALUES (%s, %s, 'password_reset')",
                (teacher_id, student_id),
            )
            conn.commit()
            return True, "Contraseña restablecida."
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def enroll_in_teacher_group(self, teacher_id, user_id, group_id):
        """Spec 001 FR-028x: enrol a student in the course of one of the teacher's groups, with
        that group, as a redeemed invitation does (`_enrol`), with no invitation. Returns "ok",
        "already_member" (enrolled in that course with that group) or "invalid" (not an active,
        approved teacher's group, or a group without a course)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT g.course_id AS course_id FROM groups g JOIN users t ON t.id = g.teacher_id"
                " WHERE g.id = %s AND g.teacher_id = %s AND t.role = 'teacher'"
                " AND t.active = 1 AND t.approved = 1",
                (group_id, teacher_id),
            )
            row = cursor.fetchone()
            course_id = row["course_id"] if row else None
            if not course_id:
                conn.rollback()
                return "invalid"
            cursor.execute(
                "SELECT 1 FROM enrollments WHERE user_id = %s AND course_id = %s"
                " AND group_id = %s",
                (user_id, course_id, group_id),
            )
            if cursor.fetchone():
                conn.rollback()
                return "already_member"
            self._enrol(cursor, user_id, course_id, group_id)
            conn.commit()
            return "ok"
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def create_teacher_account(
        self, admin_id, username, temporary_password, email=None, observer_institution=None
    ):
        """FR-031: an approved teacher with a temporary password to change at first access,
        recorded with who created it. Spec 006 OB (FR-085): with `observer_institution`, a
        read-only account of that institution, recorded as `observer_created` with the
        institution. Returns (ok, message, user_id)."""
        observer = (observer_institution or "").strip() or None
        if email is not None:
            email = email.strip() or None
        if email is not None:
            if not self._valid_email_format(email):
                return False, "Formato de correo inválido.", None
            if self.email_exists(email):
                return False, "Este correo ya está registrado.", None
        password_hash = self.hashing.hash_password(temporary_password)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return False, "Solo un administrador puede crear docentes.", None
            cursor.execute(
                "INSERT INTO users (username, password_hash, role, approved, active,"
                " rating_deviation, email, must_change_password, created_by,"
                " observer_institution)"
                " VALUES (%s, %s, 'teacher', 1, 1, 350.0, %s, 1, %s, %s) RETURNING id",
                (username, password_hash, email, admin_id, observer),
            )
            user_id = cursor.fetchone()["id"]
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action, detail)"
                " VALUES (%s, %s, %s, %s)",
                (
                    admin_id,
                    user_id,
                    "observer_created" if observer else "teacher_created",
                    json.dumps({"institution": observer}) if observer else None,
                ),
            )
            conn.commit()
            return True, "Observador creado." if observer else "Docente creado.", int(user_id)
        except psycopg2.IntegrityError:
            conn.rollback()
            return False, "El nombre de usuario ya existe.", None
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def set_display_name(self, actor_id, user_id, display_name):
        """FR-025, FR-033: a student changes their own display name, an active admin any student's;
        anyone else, a refused name (FR-020) or an account that is not a student's changes
        nothing. The account of an initial import is renamed only by the admin (spec 009 FR-014).
        Each change is recorded — who, which account, when — without the name.
        Returns (ok, message)."""
        from src.domain.identity import display_name_problem, normalize_display_name

        name = normalize_display_name(display_name)
        problem = display_name_problem(name)
        if problem:
            return False, problem
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT role FROM users WHERE id = %s AND active = 1", (actor_id,))
            actor = cursor.fetchone()
            cursor.execute("SELECT role FROM users WHERE id = %s", (user_id,))
            target = cursor.fetchone()
            if not target or target[0] != "student":
                return False, "Solo las cuentas de estudiante tienen nombre visible."
            if not actor or not (actor[0] == "admin" or actor_id == user_id):
                return False, "Solo el estudiante o un administrador cambian este nombre."
            if actor[0] != "admin" and self._imported(cursor, user_id):
                return False, "Tu nombre lo cambia el administrador."
            cursor.execute("UPDATE users SET display_name = %s WHERE id = %s", (name, user_id))
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action)"
                " VALUES (%s, %s, 'display_name_changed')",
                (actor_id, user_id),
            )
            conn.commit()
            return True, name
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    # ── Spec 004 E3: students created one by one, and the last day of access ─────────────

    def create_student_account(
        self,
        admin_id,
        username,
        temporary_password,
        display_name,
        group_id,
        education_level,
        grade=None,
        access_until=None,
    ):
        """FR-040, FR-043, FR-044: an active admin creates a student with their own username, a
        temporary password to change at first access, a display name under the filter, an
        existing group (and its course), a level and grade that go together and an optional last
        day of access. A username that is an identification linked to another account is refused
        (spec 009 FR-015). One transaction: a refusal creates nothing. Recorded with who created
        it, never the password. Returns (ok, message, user_id)."""
        from datetime import datetime, timezone

        from src.domain.identity import (
            access_expired,
            display_name_problem,
            normalize_display_name,
            parse_last_day,
            student_level_problem,
        )

        name = normalize_display_name(display_name)
        problem = display_name_problem(name) or student_level_problem(education_level, grade)
        if problem:
            return False, problem, None
        try:
            last_day = parse_last_day(access_until)
        except ValueError as exc:
            return False, str(exc), None
        if access_expired(last_day, datetime.now(timezone.utc)):
            return False, "El último día de acceso ya pasó.", None
        _grade = str(grade) if education_level == "semillero" else None
        password_hash = self.hashing.hash_password(temporary_password)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return False, "Solo un administrador puede crear estudiantes.", None
            cursor.execute(
                "SELECT 1 FROM student_identifications WHERE identification = %s", (username,)
            )
            if cursor.fetchone():
                conn.rollback()
                return False, "Ese usuario es la identificación vinculada a otra cuenta.", None
            # FOR SHARE: the group cannot be deleted while the student joins it.
            cursor.execute("SELECT course_id FROM groups WHERE id = %s FOR SHARE", (group_id,))
            group = cursor.fetchone()
            if group is None:
                conn.rollback()
                return False, "El grupo no existe.", None
            cursor.execute(
                "INSERT INTO users (username, password_hash, role, approved, active, group_id,"
                " rating_deviation, education_level, grade, display_name, must_change_password,"
                " created_by, access_until)"
                " VALUES (%s, %s, 'student', 1, 1, %s, 350.0, %s, %s, %s, 1, %s, %s)"
                " RETURNING id",
                (
                    username,
                    password_hash,
                    group_id,
                    education_level,
                    _grade,
                    name,
                    admin_id,
                    last_day,
                ),
            )
            user_id = cursor.fetchone()["id"]
            if group["course_id"]:
                cursor.execute(
                    "INSERT INTO enrollments (user_id, course_id, group_id) VALUES (%s, %s, %s)",
                    (user_id, group["course_id"], group_id),
                )
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action)"
                " VALUES (%s, %s, 'student_created')",
                (admin_id, user_id),
            )
            conn.commit()
            return True, "Estudiante creado.", int(user_id)
        except psycopg2.IntegrityError:
            conn.rollback()
            return False, "El nombre de usuario ya existe.", None
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def set_access_until(self, admin_id, user_id, access_until):
        """FR-046, FR-050: an active admin sets, changes, extends or removes (None) the last day
        of access of a student or a teacher — extending reactivates an expired account and
        deletes nothing. Each change is recorded with the new day. Returns (ok, message)."""
        from src.domain.identity import parse_last_day

        try:
            last_day = parse_last_day(access_until)
        except ValueError as exc:
            return False, str(exc)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return False, "Solo un administrador cambia el último día de acceso."
            cursor.execute("SELECT role FROM users WHERE id = %s FOR UPDATE", (user_id,))
            row = cursor.fetchone()
            if not row or row["role"] not in ("student", "teacher"):
                conn.rollback()
                return False, "La cuenta no existe o no es de estudiante ni de docente."
            cursor.execute("UPDATE users SET access_until = %s WHERE id = %s", (last_day, user_id))
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action, detail)"
                " VALUES (%s, %s, 'access_until_changed', %s)",
                (admin_id, user_id, last_day.isoformat() if last_day else "sin último día"),
            )
            conn.commit()
            return True, "Último día de acceso actualizado."
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_access_until_bulk(self, user_ids):
        """FR-047: {user_id: last day of access (YYYY-MM-DD) or None} for existing accounts."""
        ids = [int(u) for u in user_ids]
        if not ids:
            return {}
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT id, access_until FROM users WHERE id = ANY(%s)", (ids,))
            rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return {r["id"]: _iso_day(r["access_until"]) for r in rows}

    def get_access_batch_accounts(self):
        """Spec 009 EA (FR-028): every student and teacher with what the end of access of an
        institution reads — role, test user, last day, the main group's institution and the
        observed one (spec 006 OB). Raw rows; the domain chooses."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT u.id, u.role, u.is_test_user, u.access_until, g.institution,
                       u.observer_institution
                FROM users u
                LEFT JOIN groups g ON u.group_id = g.id
                WHERE u.role IN ('student', 'teacher')
                ORDER BY u.id
                """
            )
            rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return [{**r, "access_until": _iso_day(r["access_until"])} for r in rows]

    def set_access_until_batch(self, admin_id, user_ids, access_until):
        """Spec 009 EA (FR-030): an active admin gives the accounts one last day of access, in one
        transaction. Each account is locked (id order) and changed only while it is a student or a
        teacher without a last day or with a later one — an earlier day set meanwhile is kept —
        and each change is recorded as the one-by-one change is (spec 004 FR-050), marked «en
        bloque». Returns (ok, message, changed)."""
        from src.domain.identity import parse_last_day

        try:
            last_day = parse_last_day(access_until)
        except ValueError as exc:
            return False, str(exc), 0
        if last_day is None:
            return False, "Escribe el último día de acceso.", 0
        ids = sorted({int(u) for u in user_ids})
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return False, "Solo un administrador cambia el último día de acceso.", 0
            changed = 0
            if ids:
                cursor.execute(
                    "SELECT id, role, access_until FROM users WHERE id = ANY(%s)"
                    " ORDER BY id FOR UPDATE",
                    (ids,),
                )
                for row in cursor.fetchall():
                    current = row["access_until"]
                    if row["role"] not in ("student", "teacher"):
                        continue
                    if current is not None and parse_last_day(current) <= last_day:
                        continue
                    cursor.execute(
                        "UPDATE users SET access_until = %s WHERE id = %s", (last_day, row["id"])
                    )
                    cursor.execute(
                        "INSERT INTO audit_account_events (actor_id, user_id, action, detail)"
                        " VALUES (%s, %s, 'access_until_changed', %s)",
                        (admin_id, row["id"], f"{last_day.isoformat()} (en bloque)"),
                    )
                    changed += 1
            conn.commit()
            return True, "Último día de acceso actualizado.", changed
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_account_audit(self, limit=100):
        """FR-029, FR-031: administrative account operations, most recent first."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT e.id, e.action, e.detail, e.created_at,
                       e.actor_id, ad.username AS admin_username,
                       e.user_id, u.username AS user_username, u.role AS user_role
                FROM audit_account_events e
                LEFT JOIN users ad ON ad.id = e.actor_id
                LEFT JOIN users u ON u.id = e.user_id
                ORDER BY e.id DESC
                LIMIT %s
            """,
                (limit,),
            )
            return [dict(r) for r in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    # ── Spec 009 I1: the initial import, identifications and the recovery e-mail ─────────────

    _IMPORT_IDLE_SQL = "CURRENT_TIMESTAMP - %s * INTERVAL '1 second'"
    _IMPORT_STATE_SQL = (
        "CASE WHEN state = 'running' AND updated_at < "
        + _IMPORT_IDLE_SQL
        + " THEN 'interrupted' ELSE state END"
    )

    @staticmethod
    def _idle_window():
        from src.domain.student_import import IMPORT_IDLE_SECONDS

        return IMPORT_IDLE_SECONDS

    @staticmethod
    def _imported(cursor, user_id) -> bool:
        cursor.execute(
            "SELECT 1 FROM student_import_rows WHERE user_id = %s AND result = 'created' LIMIT 1",
            (user_id,),
        )
        return cursor.fetchone() is not None

    def get_import_lookups(self, identifications):
        """Plan § Preview: what `classify_rows` compares — each linked identification among
        `identifications` with its account's group, last day and recovery e-mail, and those that
        are usernames in use (FR-007). Reads only."""
        wanted = sorted({str(i) for i in identifications if i})
        if not wanted:
            return {"linked": {}, "usernames": set()}
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT si.identification, u.id, u.group_id, u.access_until, u.recovery_email"
                " FROM student_identifications si JOIN users u ON u.id = si.user_id"
                " WHERE si.identification = ANY(%s)",
                (wanted,),
            )
            linked = cursor.fetchall()
            cursor.execute("SELECT username FROM users WHERE username = ANY(%s)", (wanted,))
            usernames = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return {
            "linked": {
                r["identification"]: {
                    "user_id": r["id"],
                    "group_id": r["group_id"],
                    "access_until": _iso_day(r["access_until"]),
                    "recovery_email": r["recovery_email"],
                }
                for r in linked
            },
            "usernames": {r["username"] for r in usernames},
        }

    def start_import(self, admin_id, digest, total_rows):
        """FR-010, US1-AS8: opens a confirmed import for an active admin, one running per admin
        (the database's partial unique index). Returns (outcome, import): "started" with the new
        import; "retry" with the admin's running or finished import of the same digest — the same
        confirmation again; "busy" with the admin's running import of another; ("refused", None)
        for anyone else. An import idle for IMPORT_IDLE_SECONDS is first marked interrupted."""
        import uuid

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return "refused", None
            # The admin's row serialises their confirmations.
            cursor.execute("SELECT id FROM users WHERE id = %s FOR UPDATE", (admin_id,))
            cursor.execute(
                "UPDATE student_imports SET state = 'interrupted' WHERE admin_id = %s"
                " AND state = 'running' AND updated_at < " + self._IMPORT_IDLE_SQL,
                (admin_id, self._idle_window()),
            )
            cursor.execute(
                "SELECT import_id FROM student_imports WHERE admin_id = %s AND digest = %s"
                " AND state IN ('running', 'finished') ORDER BY id DESC LIMIT 1",
                (admin_id, digest),
            )
            same = cursor.fetchone()
            cursor.execute(
                "SELECT import_id FROM student_imports WHERE admin_id = %s AND state = 'running'",
                (admin_id,),
            )
            running = cursor.fetchone()
            if same:
                outcome, import_id = "retry", same["import_id"]
            elif running:
                outcome, import_id = "busy", running["import_id"]
            else:
                outcome, import_id = "started", uuid.uuid4().hex
                cursor.execute(
                    "INSERT INTO student_imports (import_id, admin_id, digest, total_rows)"
                    " VALUES (%s, %s, %s, %s)",
                    (import_id, admin_id, digest, int(total_rows)),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return outcome, self.get_import(import_id)

    def _create_imported_student(self, cursor, admin_id, import_id, group_id, creation, hashed):
        """One row of `import_student_chunk`, under a savepoint: checked again — an identification
        linked or a username taken since the confirmation, or a group gone, skips it (FR-006)."""
        identification = creation["identification"]

        def skipped(reason):
            return {"result": "skipped", "user_id": None, "reason": reason}

        def taken_reason():
            cursor.execute(
                "SELECT 1 FROM student_identifications WHERE identification = %s",
                (identification,),
            )
            if cursor.fetchone():
                return "identification_linked"
            cursor.execute("SELECT 1 FROM users WHERE username = %s", (identification,))
            return "identification_is_username" if cursor.fetchone() else None

        reason = taken_reason()
        if reason:
            return skipped(reason)
        # FOR SHARE: the group cannot be deleted while the student joins it.
        cursor.execute("SELECT course_id FROM groups WHERE id = %s FOR SHARE", (group_id,))
        group = cursor.fetchone()
        if group is None:
            return skipped("group_missing")
        cursor.execute("SAVEPOINT import_row")
        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash, role, approved, active, group_id,"
                " rating_deviation, education_level, grade, display_name, must_change_password,"
                " created_by, access_until, recovery_email)"
                " VALUES (%s, %s, 'student', 1, 1, %s, 350.0, %s, %s, %s, 0, %s, %s, %s)"
                " RETURNING id",
                (
                    identification,
                    hashed,
                    group_id,
                    creation["level"],
                    creation["grade"],
                    creation["display_name"],
                    admin_id,
                    creation["access_until"],
                    creation["recovery_email"],
                ),
            )
            user_id = cursor.fetchone()["id"]
            cursor.execute(
                "INSERT INTO student_identifications (user_id, identification, origin, linked_by)"
                " VALUES (%s, %s, 'import', %s)",
                (user_id, identification, admin_id),
            )
            if group["course_id"]:
                cursor.execute(
                    "INSERT INTO enrollments (user_id, course_id, group_id) VALUES (%s, %s, %s)",
                    (user_id, group["course_id"], group_id),
                )
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action, detail)"
                " VALUES (%s, %s, 'student_imported', %s)",
                (admin_id, user_id, import_id),
            )
            cursor.execute("RELEASE SAVEPOINT import_row")
            return {"result": "created", "user_id": int(user_id), "reason": None}
        except psycopg2.IntegrityError:
            cursor.execute("ROLLBACK TO SAVEPOINT import_row")
            cursor.execute("RELEASE SAVEPOINT import_row")
            return skipped(taken_reason() or "identification_is_username")

    def import_student_chunk(self, import_id, rows):
        """FR-003, FR-005, FR-006: creates a chunk of an import's new rows in one transaction —
        username and initial password the identification, no forced change, linked with origin
        `import`, enrolled in the group's course, with the last day and the recovery e-mail —
        through spec 004's validations (`import_creation`). Each row's result is recorded with a
        reason code (FR-009). Returns [{row, result, user_id, reason}], or None when the import is
        not running (finished, interrupted or idle) or its admin is no longer active."""
        from datetime import datetime, timezone

        from src.domain.student_import import import_creation

        now = datetime.now(timezone.utc)
        prepared = []
        for row in rows:
            creation, reason = import_creation(row, now)
            hashed = self.hashing.hash_password(creation["identification"]) if creation else None
            prepared.append((row, creation, reason, hashed))
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT admin_id FROM student_imports WHERE import_id = %s AND state = 'running'"
                " AND updated_at >= " + self._IMPORT_IDLE_SQL + " FOR UPDATE",
                (import_id, self._idle_window()),
            )
            found = cursor.fetchone()
            if found is None or not self._is_active_admin(cursor, found["admin_id"]):
                conn.rollback()
                return None
            results = []
            for row, creation, reason, hashed in prepared:
                result = {"row": int(row["row"]), "result": "error", "user_id": None}
                result["reason"] = reason
                if creation is not None:
                    result.update(
                        self._create_imported_student(
                            cursor,
                            found["admin_id"],
                            import_id,
                            row.get("group_id"),
                            creation,
                            hashed,
                        )
                    )
                cursor.execute(
                    "INSERT INTO student_import_rows (import_id, row_number, result, user_id,"
                    " reason) VALUES (%s, %s, %s, %s, %s)",
                    (
                        import_id,
                        result["row"],
                        result["result"],
                        result["user_id"],
                        result["reason"],
                    ),
                )
                results.append(result)
            cursor.execute(
                "UPDATE student_imports SET updated_at = CURRENT_TIMESTAMP WHERE import_id = %s",
                (import_id,),
            )
            conn.commit()
            return results
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def record_import_rows(self, import_id, rows):
        """FR-009: records the results of rows the import creates nothing for — existing
        (`unchanged` or `updated`), `duplicate`, `error` — each `{row, result, user_id?, reason?}`.
        False when the import is not running."""
        from src.domain.student_import import ROW_RESULTS

        for row in rows:
            if row["result"] not in ROW_RESULTS:
                raise ValueError(f"unknown row result: {row['result']}")
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT 1 FROM student_imports WHERE import_id = %s AND state = 'running'"
                " AND updated_at >= " + self._IMPORT_IDLE_SQL + " FOR UPDATE",
                (import_id, self._idle_window()),
            )
            if cursor.fetchone() is None:
                conn.rollback()
                return False
            psycopg2.extras.execute_batch(
                cursor,
                "INSERT INTO student_import_rows (import_id, row_number, result, user_id, reason)"
                " VALUES (%s, %s, %s, %s, %s)",
                [
                    (import_id, int(r["row"]), r["result"], r.get("user_id"), r.get("reason"))
                    for r in rows
                ],
            )
            cursor.execute(
                "UPDATE student_imports SET updated_at = CURRENT_TIMESTAMP WHERE import_id = %s",
                (import_id,),
            )
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def finish_import(self, import_id, state="finished"):
        """Ends a running import: `finished` when its worker completed it (not once it is idle),
        `interrupted` when its worker failed. False when it was not running."""
        if state not in ("finished", "interrupted"):
            raise ValueError(f"an import ends finished or interrupted, not {state}")
        idle = " AND updated_at >= " + self._IMPORT_IDLE_SQL if state == "finished" else ""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE student_imports SET state = %s, finished_at = CURRENT_TIMESTAMP,"
                " updated_at = CURRENT_TIMESTAMP WHERE import_id = %s AND state = 'running'" + idle,
                (state, import_id) + ((self._idle_window(),) if idle else ()),
            )
            changed = cursor.rowcount == 1
            conn.commit()
            return changed
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_confirmed_import(self, admin_id, digest):
        """FR-010: the admin's running or finished import of this confirmation key, or None — so a
        resent confirmation is recognised before anything is recomputed. An interrupted or idle
        import is not one."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT import_id FROM student_imports WHERE admin_id = %s AND digest = %s"
                " AND (state = 'finished' OR (state = 'running' AND updated_at >= "
                + self._IMPORT_IDLE_SQL
                + ")) ORDER BY id DESC LIMIT 1",
                (admin_id, digest, self._idle_window()),
            )
            found = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        return self.get_import(found["import_id"]) if found else None

    @staticmethod
    def _import_counts(cursor, import_ids) -> dict:
        from src.domain.student_import import ROW_RESULTS

        counts = {i: dict.fromkeys(ROW_RESULTS, 0) for i in import_ids}
        if import_ids:
            cursor.execute(
                "SELECT import_id, result, COUNT(*) AS n FROM student_import_rows"
                " WHERE import_id = ANY(%s) GROUP BY import_id, result",
                (list(import_ids),),
            )
            for r in cursor.fetchall():
                counts[r["import_id"]][r["result"]] = int(r["n"])
        return counts

    @staticmethod
    def _import_record(row) -> dict:
        def text(value):
            return str(value) if value is not None else None

        return {
            "import_id": row["import_id"],
            "admin_id": row["admin_id"],
            "digest": row["digest"],
            "state": row["state"],
            "total_rows": int(row["total_rows"]),
            "started_at": text(row["started_at"]),
            "updated_at": text(row["updated_at"]),
            "finished_at": text(row["finished_at"]),
        }

    def get_import(self, import_id):
        """US1-AS7, FR-009: an import — admin, times, operation identifier, state (`running`,
        `finished`, or `interrupted` once idle for IMPORT_IDLE_SECONDS), counts per result — and
        each row's number, result, internal account ID and reason code. None if unknown."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                f"SELECT import_id, admin_id, digest, {self._IMPORT_STATE_SQL} AS state,"
                " total_rows, started_at, updated_at, finished_at FROM student_imports"
                " WHERE import_id = %s",
                (self._idle_window(), import_id),
            )
            found = cursor.fetchone()
            rows, counts = [], None
            if found is not None:
                cursor.execute(
                    "SELECT row_number, result, user_id, reason FROM student_import_rows"
                    " WHERE import_id = %s ORDER BY row_number",
                    (import_id,),
                )
                rows = cursor.fetchall()
                counts = self._import_counts(cursor, [import_id])[import_id]
            conn.commit()
        finally:
            self.put_connection(conn)
        if found is None:
            return None
        record = self._import_record(found)
        record["counts"] = counts
        record["rows"] = [
            {
                "row": r["row_number"],
                "result": r["result"],
                "user_id": r["user_id"],
                "reason": r["reason"],
            }
            for r in rows
        ]
        return record

    def list_imports(self, admin_id, limit=50):
        """An admin's imports, most recent first, with their counts and without their rows."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                f"SELECT import_id, admin_id, digest, {self._IMPORT_STATE_SQL} AS state,"
                " total_rows, started_at, updated_at, finished_at FROM student_imports"
                " WHERE admin_id = %s ORDER BY id DESC LIMIT %s",
                (self._idle_window(), admin_id, int(limit)),
            )
            found = cursor.fetchall()
            counts = self._import_counts(cursor, [r["import_id"] for r in found])
            conn.commit()
        finally:
            self.put_connection(conn)
        return [{**self._import_record(r), "counts": counts[r["import_id"]]} for r in found]

    def link_identification(self, admin_id, user_id, identification):
        """FR-007, US1-AS5: an active admin links an identification (digits, FR-004) to a student
        account that has none, if no other account has it linked or as its username. The username
        and credentials do not change; recorded without the identification. Returns (ok, msg)."""
        from src.domain.student_import import read_identification

        value, problem = read_identification(identification)
        if problem:
            return False, "La identificación solo puede tener dígitos."
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            message = None
            if not self._is_active_admin(cursor, admin_id):
                message = "Solo un administrador vincula identificaciones."
            else:
                cursor.execute("SELECT role FROM users WHERE id = %s FOR UPDATE", (user_id,))
                target = cursor.fetchone()
                cursor.execute(
                    "SELECT user_id FROM student_identifications"
                    " WHERE user_id = %s OR identification = %s",
                    (user_id, value),
                )
                linked = [r["user_id"] for r in cursor.fetchall()]
                cursor.execute(
                    "SELECT 1 FROM users WHERE username = %s AND id <> %s", (value, user_id)
                )
                username_elsewhere = cursor.fetchone() is not None
                if not target or target["role"] != "student":
                    message = "Solo una cuenta de estudiante tiene identificación."
                elif user_id in linked:
                    message = "Esta cuenta ya tiene una identificación vinculada."
                elif linked:
                    message = "Esa identificación ya está vinculada a otra cuenta."
                elif username_elsewhere:
                    message = "Esa identificación es el usuario de otra cuenta."
            if message:
                conn.rollback()
                return False, message
            cursor.execute(
                "INSERT INTO student_identifications (user_id, identification, origin, linked_by)"
                " VALUES (%s, %s, 'admin_link', %s)",
                (user_id, value, admin_id),
            )
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action)"
                " VALUES (%s, %s, 'identification_linked')",
                (admin_id, user_id),
            )
            conn.commit()
            return True, "Identificación vinculada."
        except psycopg2.IntegrityError:
            conn.rollback()
            return False, "Esa identificación ya está vinculada a otra cuenta."
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def unlink_identification(self, admin_id, user_id):
        """FR-017 (N18): an active admin removes an account's link made by mistake, recorded with
        who and when; the username and credentials do not change. Returns (ok, message)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return False, "Solo un administrador quita un vínculo."
            cursor.execute("DELETE FROM student_identifications WHERE user_id = %s", (user_id,))
            if cursor.rowcount == 0:
                conn.rollback()
                return False, "Esta cuenta no tiene una identificación vinculada."
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action)"
                " VALUES (%s, %s, 'identification_unlinked')",
                (admin_id, user_id),
            )
            conn.commit()
            return True, "Vínculo quitado."
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_student_identification(self, user_id):
        """FR-013, FR-014: the account's own linked identification and its origin (`import` or
        `admin_link`), and whether the import created the account — which stays true once its
        link is removed. For the account itself and the admin only."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT identification, origin FROM student_identifications WHERE user_id = %s",
                (user_id,),
            )
            link = cursor.fetchone()
            imported = self._imported(cursor, user_id)
            conn.commit()
        finally:
            self.put_connection(conn)
        return {
            "identification": link["identification"] if link else None,
            "origin": link["origin"] if link else None,
            "imported": imported,
        }

    def set_recovery_email(self, admin_id, user_id, recovery_email):
        """FR-018, N27: an active admin sets (or clears with an empty value) a student's recovery
        e-mail — never unique, never used to sign in; `users.email` stays as it is. Recorded
        without the address. Returns (ok, message)."""
        from src.domain.student_import import read_recovery_email

        email, problem = read_recovery_email(recovery_email)
        if problem:
            return False, "Formato de correo inválido."
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return False, "Solo un administrador cambia el correo de recuperación."
            cursor.execute("SELECT role FROM users WHERE id = %s FOR UPDATE", (user_id,))
            target = cursor.fetchone()
            if not target or target["role"] != "student":
                conn.rollback()
                return False, "Solo las cuentas de estudiante tienen correo de recuperación."
            cursor.execute("UPDATE users SET recovery_email = %s WHERE id = %s", (email, user_id))
            cursor.execute(
                "INSERT INTO audit_account_events (actor_id, user_id, action)"
                " VALUES (%s, %s, 'recovery_email_changed')",
                (admin_id, user_id),
            )
            conn.commit()
            return True, "Correo de recuperación actualizado."
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def create_group_for_teacher(
        self, admin_id, teacher_id, name, course_id=None, institution=None, grade=None
    ):
        """N25, N26 (a): an active admin creates a group owned by an approved teacher, with the
        institution and grade it is for, through `create_group` — the teacher's own method and
        checks. Returns (ok, message, group_id)."""
        from src.domain.student_import import group_for_teacher_problem, stored_institution

        problem = group_for_teacher_problem(name, institution, grade)
        if problem:
            return False, problem, None
        institution = (stored_institution(institution) or None) if institution else None
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            message = None
            if not self._is_active_admin(cursor, admin_id):
                message = "Solo un administrador crea grupos para un docente."
            else:
                cursor.execute(
                    "SELECT 1 FROM users WHERE id = %s AND role = 'teacher' AND approved = 1"
                    " AND active = 1 AND observer_institution IS NULL",
                    (teacher_id,),
                )
                if cursor.fetchone() is None:
                    message = "El docente no existe o no está aprobado."
                elif course_id is not None:
                    cursor.execute("SELECT 1 FROM courses WHERE id = %s", (course_id,))
                    if cursor.fetchone() is None:
                        message = "La materia no existe."
            conn.commit()
        finally:
            self.put_connection(conn)
        if message:
            return False, message, None
        return self.create_group(
            name.strip(), teacher_id, course_id, institution=institution, grade=grade
        )

    # ── Spec 009 GI: a group's institution and grade ─────────────────────────────────────────

    def set_group_institution(self, admin_id, group_id, institution, grade, confirm_same=False):
        """GI, FR-019 … FR-021, FR-023, FR-024: an active admin sets the institution (as stored)
        and grade of an existing group. In one transaction, with the group locked: an unchanged
        save writes nothing; another group with the same institution key and grade is named and
        nothing is written unless `confirm_same` (O-GI5 (a)); otherwise the group's institution and
        grade — no other column, no account — and the audit row (O-GI1 (a): spec 004's
        `audit_account_events`, the group's teacher as the account). Returns (ok, code, result):
        ("invalid" | "forbidden" | "not_found", message), ("same_institution_and_grade",
        [{id, name, teacher}]) or ("changed" | "unchanged", {group_id, institution, grade,
        unchanged, students_with_other_grade})."""
        from src.domain.identity import comparable_key
        from src.domain.student_import import group_institution_problem, stored_institution

        problem = group_institution_problem(institution, grade)
        if problem:
            return False, "invalid", problem
        institution = stored_institution(institution)
        key = comparable_key(institution)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._is_active_admin(cursor, admin_id):
                conn.rollback()
                return (
                    False,
                    "forbidden",
                    "Solo un administrador cambia la institución de un grupo.",
                )
            cursor.execute(
                "SELECT id, teacher_id, institution, grade FROM groups WHERE id = %s FOR UPDATE",
                (group_id,),
            )
            row = cursor.fetchone()
            if row is None:
                conn.rollback()
                return False, "not_found", "El grupo no existe."
            teacher_id = row["teacher_id"]
            before = {"institution": row["institution"], "grade": row["grade"]}
            unchanged = before["institution"] == institution and before["grade"] == grade
            if not unchanged:
                cursor.execute(
                    "SELECT g.id, g.name, g.institution, g.grade, u.username"
                    " FROM groups g LEFT JOIN users u ON u.id = g.teacher_id"
                    " WHERE g.id <> %s AND g.institution IS NOT NULL ORDER BY g.id",
                    (group_id,),
                )
                same = [
                    {"id": r["id"], "name": r["name"], "teacher": r["username"]}
                    for r in cursor.fetchall()
                    if r["grade"] == grade and comparable_key(r["institution"]) == key
                ]
                if same and not confirm_same:
                    conn.rollback()
                    return False, "same_institution_and_grade", same
                cursor.execute(
                    "UPDATE groups SET institution = %s, grade = %s WHERE id = %s",
                    (institution, grade, group_id),
                )
                detail = {
                    "group_id": group_id,
                    "before": before,
                    "after": {"institution": institution, "grade": grade},
                }
                cursor.execute(
                    "INSERT INTO audit_account_events (actor_id, user_id, action, detail)"
                    " VALUES (%s, %s, 'group_institution_changed', %s)",
                    (admin_id, teacher_id, json.dumps(detail, ensure_ascii=False)),
                )
            cursor.execute(
                "SELECT grade FROM users WHERE group_id = %s AND role = 'student' AND active = 1"
                " AND COALESCE(is_test_user, 0) = 0",
                (group_id,),
            )
            # O-GI2 (a): the students whose own recorded grade is not the group's; never changed.
            other_grade = (
                0
                if grade is None
                else sum(
                    1
                    for r in cursor.fetchall()
                    if r["grade"] is not None and str(r["grade"]).strip() != str(grade)
                )
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return (
            True,
            "unchanged" if unchanged else "changed",
            {
                "group_id": group_id,
                "institution": institution,
                "grade": grade,
                "unchanged": unchanged,
                "students_with_other_grade": other_grade,
            },
        )

    @_read_only
    def get_recorded_institutions(self):
        """GI, FR-024: every group's recorded institution as raw (id, institution) rows, oldest
        group first; the caller groups them by key (no folding in SQL)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id, institution FROM groups WHERE institution IS NOT NULL ORDER BY id"
            )
            return [{"id": r["id"], "institution": r["institution"]} for r in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    # ─── Gestión de GRUPOS ────────────────────────────────────────────────────────

    @_timing
    def create_group(self, name, teacher_id, course_id=None, institution=None, grade=None):
        """Crea un nuevo grupo para un profesor, opcionalmente vinculado a un curso, con la
        institución y el grado para los que es (spec 009 N26 (a); NULL si no se indican).

        Returns (True, msg, group_id) si fue creado, (False, msg, None) si hay error.
        """
        name_normalized = name.strip().lower()
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "INSERT INTO groups (name, teacher_id, course_id, name_normalized, institution,"
                " grade) VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
                (name, teacher_id, course_id, name_normalized, institution, grade),
            )
            row = cursor.fetchone()
            group_id = row["id"] if row else None
            conn.commit()
            return True, f"Grupo '{name}' creado exitosamente.", group_id
        except psycopg2.IntegrityError:
            conn.rollback()
            return False, "Ya existe un grupo con ese nombre.", None
        finally:
            self.put_connection(conn)

    @_timing
    def get_groups_by_teacher(self, teacher_id):
        """Lista grupos de un profesor con el nombre y bloque del curso vinculado (JOIN)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                f"""
                WITH {self._teacher_links_cte()}
                SELECT g.id AS group_id, g.name, g.course_id, COALESCE(c.name, '—') AS course_name,
                       g.created_at, COALESCE(c.block, 'Universidad') AS block, g.invite_code,
                       (SELECT COUNT(DISTINCT l.user_id) FROM teacher_links l
                    WHERE l.group_id = g.id) AS student_count,
                       g.institution, g.grade
                FROM groups g
                LEFT JOIN courses c ON g.course_id = c.id
                WHERE g.teacher_id = %s
                ORDER BY g.name ASC
            """,
                (teacher_id, teacher_id, teacher_id),
            )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["group_id"],
                    "group_id": r["group_id"],
                    "name": r["name"],
                    "course_id": r["course_id"],
                    "course_name": r["course_name"],
                    "created_at": str(r["created_at"])[:10],
                    "block": r["block"],
                    "invite_code": r["invite_code"],
                    "student_count": int(r["student_count"]),
                    "institution": r["institution"],
                    "grade": r["grade"],
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    def get_teachers_with_groups_and_courses(self, education_level: str, grade: str = None) -> list:
        """Devuelve lista de profesores con sus grupos y cursos para un nivel educativo."""
        _LEVEL_TO_BLOCK = {
            "universidad": "Universidad",
            "colegio": "Colegio",
            "concursos": "Concursos",
            "semillero": "Semillero",
        }
        block = _LEVEL_TO_BLOCK.get((education_level or "universidad").lower(), "Universidad")
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if grade and block == "Semillero":
                cursor.execute(
                    """
                    SELECT g.id AS group_id, g.name AS group_name, g.course_id,
                           c.name AS course_name, u.id AS teacher_id, u.username AS teacher_name,
                           (SELECT COUNT(DISTINCT e.user_id) FROM enrollments e WHERE e.group_id = g.id) AS student_count
                    FROM groups g
                    JOIN users u ON g.teacher_id = u.id
                    JOIN courses c ON g.course_id = c.id
                    WHERE u.active = 1 AND u.approved = 1
                      AND c.block = %s AND c.id LIKE %s
                    ORDER BY u.username ASC, c.name ASC
                """,
                    (block, f"%semillero_{grade}"),
                )
            else:
                cursor.execute(
                    """
                    SELECT g.id AS group_id, g.name AS group_name, g.course_id,
                           c.name AS course_name, u.id AS teacher_id, u.username AS teacher_name,
                           (SELECT COUNT(DISTINCT e.user_id) FROM enrollments e WHERE e.group_id = g.id) AS student_count
                    FROM groups g
                    JOIN users u ON g.teacher_id = u.id
                    JOIN courses c ON g.course_id = c.id
                    WHERE u.active = 1 AND u.approved = 1
                      AND c.block = %s
                    ORDER BY u.username ASC, c.name ASC
                """,
                    (block,),
                )
            rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        teachers: dict = {}
        for r in rows:
            tid = r["teacher_id"]
            if tid not in teachers:
                teachers[tid] = {"teacher_id": tid, "teacher_name": r["teacher_name"], "groups": []}
            teachers[tid]["groups"].append(
                {
                    "group_id": r["group_id"],
                    "group_name": r["group_name"],
                    "course_id": r["course_id"],
                    "course_name": r["course_name"],
                    "student_count": r["student_count"] or 0,
                }
            )
        return list(teachers.values())

    def generate_group_invite_code(self, group_id: int) -> str:
        """Genera o regenera el código de invitación de 6 chars para un grupo."""
        import random, string

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            for _ in range(10):
                code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
                try:
                    cursor.execute(
                        "UPDATE groups SET invite_code = %s WHERE id = %s", (code, group_id)
                    )
                    conn.commit()
                    return code
                except psycopg2.IntegrityError:
                    conn.rollback()
            raise RuntimeError("No se pudo generar un código único. Intenta de nuevo.")
        finally:
            self.put_connection(conn)

    def get_group_by_invite_code(self, code: str) -> dict | None:
        """Busca un grupo por su código de invitación. Retorna dict o None."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT g.id, g.name, g.course_id, c.name AS course_name, u.username AS teacher_name,
                       c.block
                FROM groups g
                JOIN courses c ON g.course_id = c.id
                JOIN users u ON g.teacher_id = u.id
                WHERE g.invite_code = %s AND u.active = 1 AND u.approved = 1
            """,
                (code.upper().strip(),),
            )
            r = cursor.fetchone()
            if not r:
                return None
            return {
                "group_id": r["id"],
                "group_name": r["name"],
                "course_id": r["course_id"],
                "course_name": r["course_name"],
                "teacher_name": r["teacher_name"],
                "block": r["block"],
            }
        finally:
            self.put_connection(conn)

    # ─── Spec 001, delivery INV: single-use group invitations ────────────────────

    @staticmethod
    def _teacher_owns_group(cursor, teacher_id, group_id) -> bool:
        """The group is `teacher_id`'s, and they are an active, approved teacher."""
        cursor.execute(
            """
            SELECT 1 AS owned FROM groups g JOIN users u ON u.id = g.teacher_id
            WHERE g.id = %s AND g.teacher_id = %s
              AND u.role = 'teacher' AND u.active = 1 AND u.approved = 1
            """,
            (group_id, teacher_id),
        )
        return cursor.fetchone() is not None

    @_timing
    def create_group_invitations(self, teacher_id, group_id, count, ttl_days):
        """Spec 001 FR-028p: `count` (1–50) single-use invitations to the teacher's own group,
        each expiring `ttl_days` days after its creation. Returns their tokens, or None when the
        group is not this active, approved teacher's. A drawn token that already exists is drawn
        again."""
        if not valid_invitation_count(count) or int(ttl_days) < 1:
            raise ValueError("Se pueden generar de 1 a 50 invitaciones a la vez.")
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._teacher_owns_group(cursor, teacher_id, group_id):
                return None
            tokens = []
            for _ in range(count + 20):
                if len(tokens) == count:
                    break
                token = new_token()
                cursor.execute(
                    "INSERT INTO group_invitations"
                    " (group_id, token, created_by, created_at, expires_at)"
                    " VALUES (%s, %s, %s, NOW(), NOW() + make_interval(days => %s))"
                    " ON CONFLICT (token) DO NOTHING RETURNING id",
                    (group_id, token, teacher_id, int(ttl_days)),
                )
                if cursor.fetchone() is not None:
                    tokens.append(token)
            if len(tokens) < count:
                raise RuntimeError("No se pudieron generar códigos únicos. Intenta de nuevo.")
            conn.commit()
            return tokens
        finally:
            self.put_connection(conn)

    @_timing
    def get_group_invitations(self, teacher_id, group_id):
        """Spec 001 FR-028t: the invitations of the teacher's own group, newest first, or None
        when the group is not this active, approved teacher's. A used one carries the student's
        public name (spec 004 FR-023) and no other data of theirs."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if not self._teacher_owns_group(cursor, teacher_id, group_id):
                return None
            cursor.execute(
                """
                SELECT gi.id, gi.token, gi.created_at, gi.expires_at, gi.used_at,
                       gi.used_by IS NOT NULL AS used, gi.revoked_at IS NOT NULL AS revoked,
                       gi.expires_at <= NOW() AS expired,
                       COALESCE(u.display_name, u.username) AS used_by_name
                FROM group_invitations gi
                LEFT JOIN users u ON u.id = gi.used_by
                WHERE gi.group_id = %s
                ORDER BY gi.created_at DESC, gi.id DESC
                """,
                (group_id,),
            )
            rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return [
            {
                "id": r["id"],
                "token": r["token"],
                "status": invitation_status(
                    used=r["used"], revoked=r["revoked"], expired=r["expired"]
                ),
                "created_at": str(r["created_at"])[:19],
                "expires_at": str(r["expires_at"])[:19],
                "used_at": str(r["used_at"])[:19] if r["used_at"] else None,
                "used_by_name": r["used_by_name"] if r["used"] else None,
            }
            for r in rows
        ]

    @_timing
    def revoke_group_invitation(self, teacher_id, invitation_id):
        """Spec 001 FR-028t: revoke an unused, unexpired invitation of the teacher's own group.

        Returns "revoked", "not_found" (no such invitation in a group of this active, approved
        teacher) or "not_revocable" (already used, expired or revoked).
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT group_id FROM group_invitations WHERE id = %s", (invitation_id,))
            row = cursor.fetchone()
            if not row or not self._teacher_owns_group(cursor, teacher_id, row["group_id"]):
                return "not_found"
            cursor.execute(
                "UPDATE group_invitations SET revoked_at = NOW()"
                " WHERE id = %s AND used_by IS NULL AND revoked_at IS NULL"
                " AND expires_at > NOW() RETURNING id",
                (invitation_id,),
            )
            if cursor.fetchone() is None:
                return "not_revocable"
            conn.commit()
            return "revoked"
        finally:
            self.put_connection(conn)

    @_timing
    def redeem_group_invitation(self, user_id, token):
        """Spec 001 FR-028q … FR-028s: consume the invitation and enrol the student in its group's
        course with the group (as `enroll_user` does), in one transaction.

        Returns {"status", "course_id", "group_id"}. "ok" consumed it; "invalid" (unknown,
        revoked, or its group's teacher no longer active and approved), "used", "expired",
        "no_course" and "already_member" (enrolled in that course with that group) change
        nothing. Locks the student, then the invitation (FOR UPDATE): of two redemptions of one
        invitation at the same moment exactly one consumes it, and one student's simultaneous
        redemptions run one after the other.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT id FROM users WHERE id = %s FOR UPDATE", (user_id,))
            cursor.execute(
                """
                SELECT gi.id, gi.group_id, g.course_id, gi.used_by IS NOT NULL AS used,
                       gi.revoked_at IS NOT NULL AS revoked, gi.expires_at <= NOW() AS expired,
                       (u.role = 'teacher' AND u.active = 1 AND u.approved = 1) AS teacher_ok
                FROM group_invitations gi
                JOIN groups g ON g.id = gi.group_id
                JOIN users u ON u.id = g.teacher_id
                WHERE gi.token = %s
                FOR UPDATE OF gi
                """,
                (token,),
            )
            row = cursor.fetchone()
            member = False
            if row and row["course_id"]:
                cursor.execute(
                    "SELECT 1 AS member FROM enrollments"
                    " WHERE user_id = %s AND course_id = %s AND group_id = %s",
                    (user_id, row["course_id"], row["group_id"]),
                )
                member = cursor.fetchone() is not None
            refusal = redemption_refusal(
                found=bool(row and row["teacher_ok"]),
                used=bool(row and row["used"]),
                revoked=bool(row and row["revoked"]),
                expired=bool(row and row["expired"]),
                has_course=bool(row and row["course_id"]),
                already_member=member,
            )
            if refusal is None:
                cursor.execute(
                    "UPDATE group_invitations SET used_by = %s, used_at = NOW()"
                    " WHERE id = %s AND used_by IS NULL AND revoked_at IS NULL"
                    " AND expires_at > NOW() RETURNING id",
                    (user_id, row["id"]),
                )
                refusal = None if cursor.fetchone() is not None else USED
            if refusal is not None:
                conn.rollback()
                return {"status": refusal, "course_id": None, "group_id": None}
            self._enrol(cursor, user_id, row["course_id"], row["group_id"])
            conn.commit()
            return {"status": REDEEMED, "course_id": row["course_id"], "group_id": row["group_id"]}
        finally:
            self.put_connection(conn)

    @_timing
    def get_all_groups(self):
        """Lista todos los grupos con su docente y su número de estudiantes (vista del admin).

        `student_count` cuenta lo mismo que `get_groups_by_teacher`: estudiantes activos cuyo grupo
        es este, sin las cuentas de prueba.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT g.id, g.name, g.teacher_id, u.username as teacher_name,
                       (SELECT COUNT(*) FROM users u2
                        WHERE u2.group_id = g.id AND u2.active = 1 AND u2.role = 'student'
                          AND COALESCE(u2.is_test_user, 0) = 0) AS student_count,
                       g.course_id, g.institution, g.grade
                FROM groups g
                JOIN users u ON g.teacher_id = u.id
                ORDER BY g.name ASC
            """
            )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["id"],
                    "name": r["name"],
                    "teacher_id": r["teacher_id"],
                    "teacher_name": r["teacher_name"],
                    "student_count": int(r["student_count"]),
                    "course_id": r["course_id"],
                    "institution": r["institution"],
                    "grade": r["grade"],
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def delete_group(self, group_id, admin_id):
        """Elimina un grupo (solo admin). Desvincula estudiantes y matrículas del grupo."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            # Validar que el ejecutor sea admin
            cursor.execute("SELECT role FROM users WHERE id = %s AND active = 1", (admin_id,))
            res = cursor.fetchone()
            if not res or res["role"] != "admin":
                return False, "Error de seguridad: Solo un administrador puede eliminar grupos."

            # Verificar que el grupo existe
            cursor.execute("SELECT name FROM groups WHERE id = %s", (group_id,))
            grp = cursor.fetchone()
            if not grp:
                return False, "El grupo no existe."

            group_name = grp["name"]

            # Desvincular estudiantes del grupo (conservar sus datos)
            cursor.execute("UPDATE users SET group_id = NULL WHERE group_id = %s", (group_id,))

            # Desvincular matrículas del grupo
            cursor.execute(
                "UPDATE enrollments SET group_id = NULL WHERE group_id = %s", (group_id,)
            )

            # Eliminar el grupo
            cursor.execute("DELETE FROM groups WHERE id = %s", (group_id,))

            conn.commit()
            return True, f"Grupo '{group_name}' eliminado. Los estudiantes fueron desvinculados."
        except Exception as e:
            conn.rollback()
            return False, f"Error al eliminar grupo: {e}"
        finally:
            self.put_connection(conn)

    @_timing
    def get_students_by_teacher(self, teacher_id):
        """Retorna estudiantes vinculados al profesor vía grupo primario O matrículas."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT u.id, u.username, u.created_at, g.name AS group_name, g.id AS group_id,
                       g.course_id, COALESCE(c.name, '—') AS course_name,
                       COALESCE(c.block, '—') AS course_block
                FROM users u
                JOIN groups g ON u.group_id = g.id
                LEFT JOIN courses c ON g.course_id = c.id
                WHERE g.teacher_id = %s AND u.active = 1

                UNION

                SELECT u.id, u.username, u.created_at, g.name AS group_name, g.id AS group_id,
                       g.course_id, COALESCE(c.name, '—') AS course_name,
                       COALESCE(c.block, '—') AS course_block
                FROM enrollments e
                JOIN users u ON e.user_id = u.id
                JOIN groups g ON e.group_id = g.id
                LEFT JOIN courses c ON g.course_id = c.id
                WHERE g.teacher_id = %s AND u.active = 1

                ORDER BY username ASC
            """,
                (teacher_id, teacher_id),
            )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["id"],
                    "username": r["username"],
                    "created_at": r["created_at"],
                    "group_name": r["group_name"],
                    "group_id": r["group_id"],
                    "course_id": r["course_id"],
                    "course_name": r["course_name"],
                    "course_block": r["course_block"],
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    # ── Spec 006 C1: the teacher's student set ───────────────────────────────

    @staticmethod
    def _teacher_links_cte() -> str:
        """`teacher_links(user_id, group_id, course_id)`: the active, non-test students of the
        teacher's groups, by main group or enrolment group, with the course that links each one
        to the teacher (spec 006 FR-040). Two `teacher_id` parameters."""
        return """
            teacher_links AS (
                SELECT u.id AS user_id, g.id AS group_id, g.course_id AS course_id
                FROM users u
                JOIN groups g ON u.group_id = g.id
                WHERE g.teacher_id = %s AND u.active = 1 AND u.role = 'student'
                  AND COALESCE(u.is_test_user, 0) = 0
                UNION
                SELECT u.id, g.id, e.course_id
                FROM enrollments e
                JOIN groups g ON e.group_id = g.id
                JOIN users u ON e.user_id = u.id
                WHERE g.teacher_id = %s AND u.active = 1 AND u.role = 'student'
                  AND COALESCE(u.is_test_user, 0) = 0
            )"""

    @staticmethod
    def _linked_course(user_col: str, course_col: str) -> str:
        """The course is one that links the student to the teacher (spec 006 N7)."""
        return (
            f"EXISTS (SELECT 1 FROM teacher_links l WHERE l.user_id = {user_col}"
            f" AND (l.course_id IS NULL OR l.course_id = {course_col}))"
        )

    @staticmethod
    def _procedure_reaches_teacher() -> str:
        """Spec 006 FR-050: the procedure `ps` (student `u`, bank item `i`, LEFT JOINed) is one
        the teacher reviews — the student is in the teacher's set and linked through the item's
        course (by enrolment or main group); an id with no bank item follows the main group."""
        return (
            "EXISTS (SELECT 1 FROM teacher_links l WHERE l.user_id = ps.student_id AND ("
            "(i.id IS NOT NULL AND (l.course_id IS NULL OR l.course_id = i.course_id))"
            " OR (i.id IS NULL AND l.group_id = u.group_id)))"
        )

    def _procedure_for_teacher(self, cursor, submission_id, teacher_id) -> bool:
        """Spec 006 FR-050: the teacher reviews this procedure (same rule as the queue)."""
        cursor.execute(
            f"WITH {self._teacher_links_cte()}"
            " SELECT 1 FROM procedure_submissions ps JOIN users u ON u.id = ps.student_id"
            f" LEFT JOIN items i ON i.id = ps.item_id WHERE ps.id = %s"
            f" AND {self._procedure_reaches_teacher()}",
            (teacher_id, teacher_id, submission_id),
        )
        return cursor.fetchone() is not None

    @staticmethod
    def _since(column: str, days: int | None) -> tuple[str, list]:
        """Spec 006 FR-043: `column` within the last `days` days; no filter for None."""
        if days is None:
            return "", []
        return f" AND {column} >= NOW() - %s * INTERVAL '1 day'", [days]

    @_timing
    def get_teacher_student_links(self, teacher_id) -> list[dict]:
        """Spec 006 FR-040, FR-041a/b: each link of the teacher's set — student, the teacher's
        group that lists them and the course that link names (None: the group has no course)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                f"WITH {self._teacher_links_cte()}"
                " SELECT DISTINCT user_id, group_id, course_id FROM teacher_links"
                " ORDER BY user_id, group_id",
                (teacher_id, teacher_id),
            )
            return [
                {"user_id": r["user_id"], "group_id": r["group_id"], "course_id": r["course_id"]}
                for r in cursor.fetchall()
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def get_teacher_dashboard_stats(self, teacher_id, days: int | None = None):
        """Spec 006 FR-040, FR-043: one row per student of the teacher's set, with the teacher's
        group that lists them, and their attempts, accuracy and last activity in the courses that
        link them to the teacher, within the last `days` days (None = the whole history)."""
        since, since_params = self._since("a.timestamp", days)
        linked = self._linked_course(
            "a.user_id", "(SELECT course_id FROM items WHERE id = a.item_id)"
        )
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                f"""
                WITH {self._teacher_links_cte()},
                students AS (
                    SELECT user_id, MIN(group_id) AS group_id FROM teacher_links GROUP BY user_id
                )
                SELECT u.id AS user_id, COALESCE(u.display_name, u.username) AS name,
                       u.education_level, s.group_id, COALESCE(g.name, 'Sin grupo') AS group_name,
                       COUNT(a.id) AS total_attempts,
                       CASE WHEN COUNT(a.id) > 0
                            THEN SUM(CASE WHEN a.is_correct THEN 1.0 ELSE 0.0 END) / COUNT(a.id)
                            ELSE 0.0 END AS accuracy,
                       MAX(a.timestamp) AS last_activity
                FROM students s
                JOIN users u ON u.id = s.user_id
                LEFT JOIN groups g ON g.id = s.group_id
                LEFT JOIN attempts a ON a.user_id = s.user_id{since} AND {linked}
                GROUP BY u.id, u.username, u.display_name, u.education_level, s.group_id, g.name
                ORDER BY u.username ASC
                """,
                [teacher_id, teacher_id, *since_params],
            )
            rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return [
            {
                "user_id": r["user_id"],
                "name": r["name"],
                "education_level": r["education_level"],
                "group_id": r["group_id"],
                "group_name": r["group_name"],
                "total_attempts": int(r["total_attempts"]),
                "accuracy": float(r["accuracy"]),
                "last_activity": str(r["last_activity"])[:10] if r["last_activity"] else None,
                # Spec 006 FR-135: the time of the last answer, as UTC with its zone.
                "last_answer_at": _utc_text(r["last_activity"]),
            }
            for r in rows
        ]

    @_timing
    def get_students_by_group(self, group_id, teacher_id):
        """Retorna estudiantes de un grupo específico, validando que sea del profesor."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT u.id, u.username, u.created_at
                FROM users u
                JOIN groups g ON u.group_id = g.id
                WHERE u.group_id = %s AND g.teacher_id = %s AND u.active = 1
                ORDER BY u.username ASC
            """,
                (group_id, teacher_id),
            )
            rows = cursor.fetchall()
            return [
                {"id": r["id"], "username": r["username"], "created_at": r["created_at"]}
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def get_teacher_metrics(self, teacher_id, days: int | None = None):
        """Spec 006 FR-040, FR-043: time, abandonment, topics and activity of the teacher's set,
        in the courses that link each student to the teacher, within the last `days` days."""
        since, since_params = self._since("a.timestamp", days)
        linked = self._linked_course("a.user_id", "i.course_id")
        base = f"""
            WITH {self._teacher_links_cte()}
            SELECT {{columns}}
            FROM attempts a
            JOIN items i ON i.id = a.item_id
            WHERE a.user_id IN (SELECT user_id FROM teacher_links) AND {linked}{since}
            {{tail}}
        """
        params = [teacher_id, teacher_id, *since_params]
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                base.format(
                    columns="""COUNT(*) AS n,
                        AVG(CASE WHEN a.time_taken BETWEEN 3 AND 600 THEN a.time_taken END)
                            AS avg_time,
                        SUM(CASE WHEN a.time_taken IS NOT NULL
                                 AND (a.time_taken < 3 OR a.time_taken > 600)
                            THEN 1.0 ELSE 0.0 END) / NULLIF(COUNT(*), 0) AS abandonment""",
                    tail="",
                ),
                params,
            )
            row = cursor.fetchone()
            totals = {
                "total_attempts": int(row["n"] or 0),
                "avg_time_seconds": round(float(row["avg_time"] or 0), 1),
                "abandonment_rate": round(float(row["abandonment"] or 0), 4),
            }
            cursor.execute(
                base.format(
                    columns="""a.topic, COUNT(*) AS n,
                        SUM(CASE WHEN a.is_correct THEN 1.0 ELSE 0.0 END) / COUNT(*) AS accuracy,
                        AVG(CASE WHEN a.time_taken BETWEEN 3 AND 600 THEN a.time_taken END)
                            AS avg_time""",
                    tail="AND a.topic IS NOT NULL AND a.topic != ''"
                    " GROUP BY a.topic ORDER BY COUNT(*) DESC LIMIT 10",
                ),
                params,
            )
            topic_stats = [
                {
                    "topic": r["topic"],
                    "attempts": int(r["n"]),
                    "accuracy": round(float(r["accuracy"] or 0), 3),
                    "avg_time": round(float(r["avg_time"] or 0), 1),
                }
                for r in cursor.fetchall()
            ]
            cursor.execute(
                base.format(
                    columns="DATE(a.timestamp) AS date, COUNT(*) AS n",
                    tail="GROUP BY date ORDER BY date ASC",
                ),
                params,
            )
            daily_attempts = [
                {"date": str(r["date"]), "count": int(r["n"])} for r in cursor.fetchall()
            ]
            cursor.execute(
                base.format(
                    columns="EXTRACT(HOUR FROM a.timestamp)::INTEGER AS hour, COUNT(*) AS n",
                    tail="GROUP BY hour ORDER BY hour ASC",
                ),
                params,
            )
            hourly = {r["hour"]: int(r["n"]) for r in cursor.fetchall()}
        finally:
            self.put_connection(conn)
        return {
            **totals,
            "topic_stats": topic_stats,
            "daily_attempts": daily_attempts,
            "hourly_distribution": [{"hour": h, "count": hourly.get(h, 0)} for h in range(24)],
        }

    @_timing
    def get_student_attempts_detail(self, student_id):
        """Historial detallado de intentos de un estudiante (para el teacher)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT id, topic, difficulty, is_correct, elo_after, rating_deviation,
                       prob_failure, timestamp, time_taken
                FROM attempts
                WHERE user_id = %s
                ORDER BY timestamp ASC
            """,
                (student_id,),
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            self.put_connection(conn)

    def export_teacher_student_data(self, teacher_id, group_id=None):
        """Exporta datos de intentos de los estudiantes del profesor para análisis externo.

        Cada intento aparece UNA sola vez. Incluye columna 'cursos_matriculados'
        con la lista de cursos del estudiante (separados por coma).
        Si group_id se proporciona, filtra solo ese grupo.
        """
        import json

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            _params = [teacher_id, teacher_id]
            _gf = ""
            if group_id:  # V1 passes a group
                _gf = "WHERE group_id = %s"
                _params.append(group_id)

            cursor.execute(
                f"""
                WITH {self._teacher_links_cte()},
                teacher_student_ids AS (
                    SELECT DISTINCT user_id FROM teacher_links {_gf}
                )
                SELECT
                    u.id AS student_id,
                    COALESCE(u.display_name, u.username) AS name,
                    u.education_level,
                    u.grade,
                    COALESCE(pg.name, 'Sin grupo') AS group_name,
                    c.name AS course_name,
                    c.block AS course_block,
                    a.id AS attempt_id,
                    a.item_id,
                    i.topic,
                    i.content AS item_content,
                    a.difficulty AS item_difficulty,
                    a.is_correct,
                    a.elo_after,
                    a.rating_deviation AS attempt_rd,
                    a.prob_failure,
                    a.expected_score,
                    a.time_taken,
                    a.confidence_score,
                    a.error_type,
                    a.timestamp AS attempt_timestamp,
                    i.tags AS item_tags,
                    COALESCE(
                        (SELECT STRING_AGG(DISTINCT c2.name, ', ')
                         FROM enrollments e2
                         LEFT JOIN courses c2 ON e2.course_id = c2.id
                         WHERE e2.user_id = u.id),
                        ''
                    ) AS cursos_matriculados
                FROM teacher_student_ids ts
                JOIN users u ON u.id = ts.user_id
                LEFT JOIN groups pg ON u.group_id = pg.id
                JOIN attempts a ON a.user_id = ts.user_id
                JOIN items i ON a.item_id = i.id
                LEFT JOIN courses c ON i.course_id = c.id
                -- Spec 006 FR-040 (N7): only the courses that link the student to the teacher.
                WHERE {self._linked_course("a.user_id", "i.course_id")}
                ORDER BY u.username ASC, a.timestamp ASC
            """,
                tuple(_params),
            )
            rows = cursor.fetchall()
            result = [dict(row) for row in rows]
            for row in result:
                try:
                    tags = json.loads(row.pop("item_tags") or "[]")
                except Exception:
                    tags = []
                row["item_area"] = next(
                    (
                        t.split(":", 1)[1].rstrip("]").strip()
                        for t in tags
                        if t.startswith("[General:")
                    ),
                    "Sin registro",
                )
                row["item_enfoque"] = next(
                    (
                        t.split(":", 1)[1].rstrip("]").strip()
                        for t in tags
                        if t.startswith("[Enfoque:")
                    ),
                    "Sin registro",
                )
                row["item_componente"] = next(
                    (
                        t.split(":", 1)[1].rstrip("]").strip()
                        for t in tags
                        if t.startswith("[Específica:")
                    ),
                    "Sin registro",
                )
            return result
        finally:
            self.put_connection(conn)

    def export_teacher_enrollments(self, teacher_id, group_id=None):
        """Exporta matrículas de los estudiantes del profesor."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            _gf = "WHERE group_id = %s" if group_id else ""
            _params = [teacher_id, teacher_id] + ([group_id] if group_id else [])
            cursor.execute(
                f"""
                WITH {self._teacher_links_cte()}
                SELECT
                    u.id AS student_id,
                    COALESCE(u.display_name, u.username) AS name,
                    u.education_level,
                    u.grade,
                    g.name AS group_name,
                    c.id AS course_id,
                    c.name AS course_name,
                    c.block AS course_block,
                    e.enrolled_at
                FROM enrollments e
                JOIN users u ON e.user_id = u.id
                LEFT JOIN groups g ON e.group_id = g.id
                LEFT JOIN courses c ON e.course_id = c.id
                -- Spec 006 FR-040: the teacher's set, in the courses that link them.
                WHERE e.user_id IN (SELECT user_id FROM teacher_links {_gf})
                  AND {self._linked_course("e.user_id", "e.course_id")}
                ORDER BY u.username ASC, c.name ASC
            """,
                tuple(_params),
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            self.put_connection(conn)

    def export_teacher_procedures(self, teacher_id, group_id=None):
        """Exporta datos de procedimientos de los estudiantes del profesor."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            _gf = "WHERE group_id = %s" if group_id else ""
            _params = [teacher_id, teacher_id] + ([group_id] if group_id else [])
            cursor.execute(
                f"""
                WITH {self._teacher_links_cte()}
                SELECT
                    u.id AS student_id,
                    COALESCE(u.display_name, u.username) AS name,
                    g.name AS group_name,
                    ps.item_id,
                    ps.item_content,
                    ps.status,
                    ps.ai_proposed_score,
                    ps.teacher_score,
                    ps.final_score,
                    ps.elo_delta,
                    ps.submitted_at,
                    ps.reviewed_at,
                    ps.contribution_origin,
                    (SELECT pg.applied FROM procedure_gradings pg
                      WHERE pg.submission_id = ps.id
                      ORDER BY pg.review_round DESC, pg.id DESC LIMIT 1) AS applied
                FROM procedure_submissions ps
                JOIN users u ON ps.student_id = u.id
                LEFT JOIN groups g ON u.group_id = g.id
                -- Spec 006 FR-040: the teacher's set, in the courses that link them (an
                -- exercise outside the bank has no course and stays).
                WHERE ps.student_id IN (SELECT user_id FROM teacher_links {_gf})
                  AND (NOT EXISTS (SELECT 1 FROM items i WHERE i.id = ps.item_id)
                       OR {self._linked_course("ps.student_id", "(SELECT course_id FROM items WHERE id = ps.item_id)")})
                ORDER BY u.username ASC, ps.submitted_at ASC
            """,
                tuple(_params),
            )
            rows = [dict(row) for row in cursor.fetchall()]
            for row in rows:
                # FR-024f: the export's delta is the amount applied, as on every screen.
                row["elo_delta"] = _procedure_effect(row)
                del row["contribution_origin"], row["applied"]
            return rows
        finally:
            self.put_connection(conn)

    # ─── Gestión de SEGURIDAD (Admin) ───────────────────────────────────────────

    @_timing
    def change_student_group(self, student_id, new_group_id, admin_id, allow_null=False):
        """Reasigna a un estudiante a un nuevo grupo con validaciones y auditoría."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)

            # 1. Validar que el ejecutor sea ADMIN
            cursor.execute("SELECT role FROM users WHERE id = %s AND active = 1", (admin_id,))
            res = cursor.fetchone()
            if not res or res["role"] != "admin":
                return (
                    False,
                    "Error de seguridad: Solo un administrador puede realizar esta acción.",
                )

            # 2. Validar que el objetivo sea ESTUDIANTE y obtener su grupo actual
            cursor.execute(
                "SELECT role, group_id FROM users WHERE id = %s AND active = 1", (student_id,)
            )
            res = cursor.fetchone()
            if not res:
                return False, "Error: El estudiante no existe o está inactivo."

            target_role = res["role"]
            old_group_id = res["group_id"]
            if target_role != "student":
                return False, f"Error: No se puede cambiar el grupo de un {target_role}."

            # 3. Validar redundancia
            if old_group_id == new_group_id:
                return False, "Información: El estudiante ya pertenece al grupo seleccionado."

            # 4. Validar existencia del nuevo grupo
            if new_group_id is not None:
                cursor.execute("SELECT id FROM groups WHERE id = %s", (new_group_id,))
                if not cursor.fetchone():
                    return False, "Error: El grupo destino no existe."
            elif not allow_null:
                return False, "Error: No se permite dejar al estudiante sin grupo."

            # 5. Ejecutar cambio y auditoría en una transacción
            cursor.execute(
                "UPDATE users SET group_id = %s WHERE id = %s", (new_group_id, student_id)
            )

            cursor.execute(
                """
                INSERT INTO audit_group_changes (student_id, old_group_id, new_group_id, admin_id)
                VALUES (%s, %s, %s, %s)
            """,
                (student_id, old_group_id, new_group_id, admin_id),
            )

            conn.commit()
            return True, "Reasignación completada y auditada correctamente."

        except Exception as e:
            conn.rollback()
            return False, f"Error crítico en la base de datos: {str(e)}"
        finally:
            self.put_connection(conn)

    # ─── Gestión de CURSOS y MATRÍCULAS ─────────────────────────────────────────

    @_timing
    def sync_items_from_bank_folder(self, bank_dir="items/bank"):
        """Escanea items/bank/*.json, registra cada archivo como curso y sincroniza
        sus ítems sin sobreescribir ratings ELO ya calculados.

        Optimización: carga IDs existentes en un set, filtra localmente y escribe con
        execute_batch() — por páginas, no un viaje de red por fila como executemany().
        """
        import json
        import glob as _glob

        if not os.path.isdir(bank_dir):
            return

        json_files = sorted(_glob.glob(os.path.join(bank_dir, "*.json")))
        # También escanear el subdirectorio semillero/
        json_files += sorted(_glob.glob(os.path.join(bank_dir, "semillero", "*.json")))
        if not json_files:
            return

        # Cargar todos los JSONs en memoria
        courses_data = []
        for filepath in json_files:
            course_id = os.path.splitext(os.path.basename(filepath))[0]
            _fname = os.path.basename(filepath)
            # Block and name come from the course catalogue (spec 008 FR-020, FR-021); a course
            # it does not know is skipped, never stored in «Universidad» (O-C5).
            _relpath = os.path.relpath(filepath, bank_dir).replace(os.sep, "/")
            entry = course_entry(course_id, _relpath)
            if entry is None:
                logger.error(
                    "Curso desconocido en '%s': no está en el catálogo de cursos "
                    "(src/domain/bank/catalogue.py); no se sincroniza. "
                    "Ejecuta: python scripts/validate_bank.py",
                    _relpath,
                )
                continue
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    items_list = json.load(f)
            except UnicodeDecodeError as e:
                logger.error(
                    "Error de encoding en '%s': %s. "
                    "Asegúrate de que el archivo sea UTF-8 sin BOM. "
                    "Ejecuta: python scripts/validate_bank.py",
                    _fname,
                    e,
                )
                continue
            except json.JSONDecodeError as e:
                logger.error(
                    "JSON inválido en '%s': %s. " "Verifica la sintaxis con un linter JSON.",
                    _fname,
                    e,
                )
                continue
            except FileNotFoundError:
                logger.warning("Archivo no encontrado: '%s'. Ignorando.", filepath)
                continue
            if items_list:
                courses_data.append((course_id, entry, items_list))

        if not courses_data:
            return

        conn = self.get_connection()
        locked = False
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT pg_try_advisory_lock(12348)")
            locked = cursor.fetchone()["pg_try_advisory_lock"]
            if not locked:
                self._skipped_locked_steps.append("sync_items_from_bank_folder")
                return
            try:

                # 1. Ítems existentes y sus columnas estáticas, en una sola query
                cursor.execute(
                    "SELECT id, content, options, correct_option, topic, course_id, "
                    "image_url, tags, block, subtopic, difficulty, bank_difficulty, "
                    "retired_at IS NOT NULL AS retired, reserved_at IS NOT NULL AS reserved"
                    " FROM items"
                )
                rows = cursor.fetchall()
                # Spec 008 L: what the sync decides per item beyond the static columns — the
                # difficulty, the bank value last synced and whether it is retired.
                life = {
                    row["id"]: (row["difficulty"], row["bank_difficulty"], row["retired"])
                    for row in rows
                }
                # Spec 008 R: whether each item is reserved for templates (FR-035).
                was_reserved = {row["id"]: row["reserved"] for row in rows}
                existing_items = {
                    row["id"]: (
                        row["content"],
                        row["options"],
                        row["correct_option"],
                        row["topic"],
                        row["course_id"],
                        row["image_url"],
                        row["tags"],
                        row["block"],
                        row["subtopic"],
                    )
                    for row in rows
                }

                cursor.execute("SELECT id, name, block FROM courses")
                existing_courses = {
                    row["id"]: (row["name"], row["block"]) for row in cursor.fetchall()
                }

                # 2. Construir listas de courses/items nuevos y de UPDATEs para existentes
                new_courses_params = []
                new_items_params = []
                # Para ítems ya existentes: sincronizar content/options/correct_option/
                # topic/course_id/image_url/tags desde el JSON del banco. NO se toca
                # difficulty ni rating_deviation (preservan la calibración por uso).
                # Antes solo se actualizaba image_url (si era NULL) y tags — eso
                # dejaba content/options viejos en prod tras correcciones del banco
                # (paridad rota con SQLite). Ver bug #14 del QA de mayo 2026.
                update_static_params = []
                update_courses_params = []
                retire_params = []  # (retired, id)
                reserve_params = []  # (reserved, id)
                bank_value_params = []  # (bank_difficulty, id)
                bank_wins_params = []  # (difficulty, bank_difficulty, id)
                change_params = []  # (id, previous, new): item_difficulty_changes, source sync

                for course_id, entry, items_list in courses_data:
                    course_name, block = entry.name, entry.block

                    if course_id not in existing_courses:
                        new_courses_params.append(
                            (course_id, course_name, block, f"Curso de {course_name}")
                        )
                    elif existing_courses[course_id] != (course_name, block):
                        # The bank is the source: a renamed course, or one moved to another
                        # block, is renamed or moved here too, as on SQLite (spec 002 N1).
                        update_courses_params.append(
                            (course_name, block, f"Curso de {course_name}", course_id)
                        )

                    for item in items_list:
                        retired = item.get("retired") is True  # spec 008 FR-030, FR-033
                        reserved = item.get("reserved") is True  # spec 008 FR-035
                        img = item.get("image_url") or item.get("image_path")
                        tags_json = json.dumps(item.get("tags") or [])
                        options_json = json.dumps(item["options"])
                        item_block = item.get("block", "")
                        static = (
                            item["content"],
                            options_json,
                            item["correct_option"],
                            item["topic"],
                            course_id,
                            img,
                            tags_json,
                            item_block,
                            item.get("subtopic"),
                        )
                        if item["id"] not in existing_items:
                            new_items_params.append(
                                (
                                    item["id"],
                                    item["topic"],
                                    item["content"],
                                    options_json,
                                    item["correct_option"],
                                    item["difficulty"],
                                    course_id,
                                    img,
                                    tags_json,
                                    item_block,
                                    item.get("subtopic"),
                                    item["difficulty"],
                                    retired,
                                    reserved,
                                )
                            )
                            was_reserved[item["id"]] = reserved
                            # Survey 008 B22: a later file with the same id updates it, as on
                            # SQLite — the insert's ON CONFLICT DO NOTHING would keep the first.
                            existing_items[item["id"]] = static
                            life[item["id"]] = (item["difficulty"], item["difficulty"], retired)
                        else:
                            # Ítem ya existe → re-sincronizar metadatos estáticos, solo si
                            # cambiaron: un arranque sin cambios en el banco no reescribe filas.
                            if existing_items[item["id"]] != static:
                                update_static_params.append(static + (item["id"],))
                                existing_items[item["id"]] = static
                            # Spec 008 L, as on SQLite: the mark stamps the first retirement and
                            # keeps it, removed or false it clears it (FR-030, FR-033); a bank
                            # value edited since the last sync wins, an untouched one keeps the
                            # calibration (FR-031, O-IL6, O-IL8); the RD is not touched (O-IL11).
                            difficulty, bank_value, was_retired = life[item["id"]]
                            if retired != was_retired:
                                retire_params.append((retired, item["id"]))
                            if reserved != was_reserved[item["id"]]:
                                reserve_params.append((reserved, item["id"]))
                                was_reserved[item["id"]] = reserved
                            change = sync_difficulty(difficulty, bank_value, item["difficulty"])
                            if change is not None and change.audit is not None:
                                change_params.append((item["id"], *change.audit))
                                bank_wins_params.append(
                                    (change.difficulty, change.bank_difficulty, item["id"])
                                )
                                difficulty = change.difficulty
                            elif change is not None:
                                bank_value_params.append((change.bank_difficulty, item["id"]))
                            if change is not None:
                                bank_value = change.bank_difficulty
                            life[item["id"]] = (difficulty, bank_value, retired)

                # 3. Si no hay nada que hacer, salir
                if not (
                    new_courses_params
                    or update_courses_params
                    or new_items_params
                    or update_static_params
                    or retire_params
                    or reserve_params
                    or bank_value_params
                    or bank_wins_params
                ):
                    return  # finally blocks devuelven conexión y liberan lock

                # 4. Insertar/actualizar
                if new_courses_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        "INSERT INTO courses (id, name, block, description) "
                        "VALUES (%s, %s, %s, %s) ON CONFLICT (id) DO NOTHING",
                        new_courses_params,
                    )

                if update_courses_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        "UPDATE courses SET name = %s, block = %s, description = %s WHERE id = %s",
                        update_courses_params,
                    )

                if new_items_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        """
                        INSERT INTO items
                            (id, topic, content, options, correct_option, difficulty, rating_deviation, course_id, image_url, tags, block, subtopic, bank_difficulty, retired_at, reserved_at)
                        VALUES (%s, %s, %s, %s, %s, %s, 350.0, %s, %s, %s, %s, %s, %s,
                                CASE WHEN %s THEN CURRENT_TIMESTAMP END,
                                CASE WHEN %s THEN CURRENT_TIMESTAMP END)
                        ON CONFLICT (id) DO NOTHING
                    """,
                        new_items_params,
                    )

                if update_static_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        """
                        UPDATE items SET
                            content = %s,
                            options = %s,
                            correct_option = %s,
                            topic = %s,
                            course_id = %s,
                            image_url = %s,
                            tags = %s,
                            block = %s,
                            subtopic = %s
                        WHERE id = %s
                        """,
                        update_static_params,
                    )

                if retire_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        "UPDATE items SET retired_at = CASE WHEN %s THEN CURRENT_TIMESTAMP END "
                        "WHERE id = %s",
                        retire_params,
                    )
                if reserve_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        "UPDATE items SET reserved_at = CASE WHEN %s THEN CURRENT_TIMESTAMP END "
                        "WHERE id = %s",
                        reserve_params,
                    )
                if change_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        "INSERT INTO item_difficulty_changes"
                        " (item_id, previous_difficulty, new_difficulty, source)"
                        " VALUES (%s, %s, %s, 'sync')",
                        change_params,
                    )
                if bank_wins_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        "UPDATE items SET difficulty = %s, bank_difficulty = %s WHERE id = %s",
                        bank_wins_params,
                    )
                if bank_value_params:
                    psycopg2.extras.execute_batch(
                        cursor,
                        "UPDATE items SET bank_difficulty = %s WHERE id = %s",
                        bank_value_params,
                    )

                conn.commit()
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
                raise
        finally:
            if locked:
                try:
                    cursor.execute("SELECT pg_advisory_unlock(12348)")
                    conn.commit()
                except Exception:
                    pass
            self.put_connection(conn)

    def _seed_test_students(self):
        """Crea estudiantes de prueba permanentes (inline PostgreSQL version).

        The student list is the one seed_test_students.py (SQLite) uses, so both engines seed
        the same students and groups (spec 002 N8).
        """
        from src.domain.entities import (
            LEVEL_COLEGIO,
            LEVEL_CONCURSOS,
            LEVEL_UNIVERSIDAD,
            LEVEL_SEMILLERO,
            LEVEL_TO_BLOCK,
            in_catalogue,
        )
        from src.infrastructure.persistence.seed_test_students import (
            _TEST_PASSWORD,
            _TEST_STUDENTS,
        )

        conn = self.get_connection()
        locked = False
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT pg_try_advisory_lock(12349)")
            locked = cursor.fetchone()["pg_try_advisory_lock"]
            if not locked:
                self._skipped_locked_steps.append("seed_test_students")
                return
            try:

                # ── Salida rápida: si todos ya existen, no hay nada que hacer ────
                placeholders = ",".join(["%s"] * len(_TEST_STUDENTS))
                cursor.execute(
                    "SELECT username FROM users WHERE username IN ({})".format(placeholders),
                    [s[0] for s in _TEST_STUDENTS],
                )
                existing = {row["username"] for row in cursor.fetchall()}
                students_to_create = [(u, l, g) for u, l, g in _TEST_STUDENTS if u not in existing]

                if not students_to_create:
                    return  # Todos existen — finally blocks liberan lock y conexión

                # Solo computar hash si hay estudiantes nuevos
                password_hash = self.hashing.hash_password(_TEST_PASSWORD)

                # Necesitamos un profesor para crear grupos; usar profesor1
                cursor.execute("SELECT id FROM users WHERE username = 'profesor1'")
                row = cursor.fetchone()
                if not row:
                    return  # Sin profesor demo no podemos crear grupos
                profesor_id = row["id"]

                # Grupos de prueba por nivel
                _level_groups = {
                    LEVEL_COLEGIO: ("Grupo Prueba - Colegio", None),
                    LEVEL_UNIVERSIDAD: ("Grupo Prueba - Universidad", None),
                    LEVEL_SEMILLERO: ("Grupo Prueba - Semillero", None),
                    LEVEL_CONCURSOS: ("Grupo Prueba - Concursos", None),
                }
                for level, (g_name, _) in list(_level_groups.items()):
                    g_norm = g_name.strip().lower()
                    cursor.execute(
                        "SELECT id FROM groups WHERE name_normalized = %s AND teacher_id = %s",
                        (g_norm, profesor_id),
                    )
                    row = cursor.fetchone()
                    if not row:
                        # Semillero courses share the block 'Semillero' (the grade is the id
                        # suffix), so the group points at the first course of the level's block.
                        cursor.execute(
                            "SELECT id FROM courses WHERE block = %s ORDER BY name ASC LIMIT 1",
                            (LEVEL_TO_BLOCK[level],),
                        )
                        first_course = cursor.fetchone()
                        course_id = first_course["id"] if first_course else None
                        cursor.execute(
                            "INSERT INTO groups (name, teacher_id, course_id, name_normalized) VALUES (%s, %s, %s, %s) RETURNING id",
                            (g_name, profesor_id, course_id, g_norm),
                        )
                        conn.commit()
                        new_row = cursor.fetchone()
                        _level_groups[level] = (g_name, new_row["id"])
                    else:
                        _level_groups[level] = (g_name, row["id"])

                # Crear SOLO estudiantes que no existen
                for username, edu_level, student_grade in students_to_create:
                    group_id = _level_groups[edu_level][1]
                    _grade = student_grade if edu_level == LEVEL_SEMILLERO else None
                    cursor.execute(
                        "INSERT INTO users (username, password_hash, role, approved, group_id, "
                        "rating_deviation, education_level, is_test_user, grade) "
                        "VALUES (%s, %s, 'student', 1, %s, 350.0, %s, 1, %s)",
                        (username, password_hash, group_id, edu_level, _grade),
                    )
                conn.commit()

                # Enrol each new student in exactly the catalogue of their level and grade
                # (in_catalogue, spec 001 FR-028k): for semillero, the courses whose id ends in
                # `_semillero_{grade}`.
                for username, edu_level, _grade in students_to_create:
                    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
                    student_id = cursor.fetchone()["id"]
                    group_id = _level_groups[edu_level][1]

                    cursor.execute(
                        "SELECT id, block FROM courses WHERE block = %s",
                        (LEVEL_TO_BLOCK[edu_level],),
                    )
                    courses = [
                        course_row["id"]
                        for course_row in cursor.fetchall()
                        if in_catalogue(edu_level, _grade, course_row["id"], course_row["block"])
                    ]
                    for course_id in courses:
                        cursor.execute(
                            "INSERT INTO enrollments (user_id, course_id, group_id) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
                            (student_id, course_id, group_id),
                        )

                conn.commit()
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
                raise
        finally:
            if locked:
                try:
                    cursor.execute("SELECT pg_advisory_unlock(12349)")
                    conn.commit()
                except Exception:
                    pass
            self.put_connection(conn)

    @_timing
    @_read_only
    def get_available_courses_by_level(self, level: str, grade=None):
        """The catalogue of a level — for semillero, of the grade (spec 001 FR-028k).

        The courses of the level's block, kept by the domain rule `in_catalogue`: a semillero
        grade *g* gives the `*_semillero_g` courses, and no grade gives none. An unknown level
        falls back to universidad.
        """
        from src.domain.entities import LEVEL_TO_BLOCK, LEVEL_UNIVERSIDAD, in_catalogue

        level = (level or LEVEL_UNIVERSIDAD).lower()
        block = LEVEL_TO_BLOCK.get(level, LEVEL_TO_BLOCK[LEVEL_UNIVERSIDAD])
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id, name, block, description FROM courses WHERE block = %s ORDER BY name ASC",
                (block,),
            )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["id"],
                    "name": r["name"],
                    "block": r["block"],
                    "description": r["description"],
                }
                for r in rows
                if in_catalogue(level, grade, r["id"], r["block"])
            ]
        finally:
            self.put_connection(conn)

    @_timing
    @_read_only
    def get_courses(self, block=None):
        """Devuelve todos los cursos, opcionalmente filtrados por bloque."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if block:
                cursor.execute(
                    "SELECT id, name, block, description FROM courses WHERE block = %s ORDER BY name ASC",
                    (block,),
                )
            else:
                cursor.execute(
                    "SELECT id, name, block, description FROM courses ORDER BY block ASC, name ASC"
                )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["id"],
                    "name": r["name"],
                    "block": r["block"],
                    "description": r["description"],
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def get_available_groups_for_course(self, course_id):
        """Retorna los grupos activos disponibles para un curso.

        Busca grupos por bloque del curso (no por course_id exacto) para que
        un único grupo de bloque aparezca en todos los cursos de ese bloque.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT DISTINCT g.id, g.name, u.username AS teacher_name
                FROM groups g
                JOIN users u ON g.teacher_id = u.id
                WHERE g.course_id IN (
                    SELECT id FROM courses WHERE block = (
                        SELECT block FROM courses WHERE id = %s
                    )
                )
                AND u.active = 1 AND u.approved = 1
                ORDER BY g.name ASC
            """,
                (course_id,),
            )
            rows = cursor.fetchall()
            return [
                {"id": r["id"], "name": r["name"], "teacher_name": r["teacher_name"]} for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def enroll_user(self, user_id, course_id, group_id=None):
        """Matricula a un usuario en un curso. Idempotente."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            self._enrol(cursor, user_id, course_id, group_id)
            conn.commit()
        finally:
            self.put_connection(conn)

    @staticmethod
    def _enrol(cursor, user_id, course_id, group_id=None):
        """The writes of `enroll_user`, inside the caller's transaction (also used when an
        invitation is redeemed, spec 001 FR-028q)."""
        cursor.execute(
            "INSERT INTO enrollments (user_id, course_id, group_id) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
            (user_id, course_id, group_id),
        )
        if group_id is not None:
            cursor.execute(
                "UPDATE enrollments SET group_id = %s WHERE user_id = %s AND course_id = %s",
                (group_id, user_id, course_id),
            )
            cursor.execute("UPDATE users SET group_id = %s WHERE id = %s", (group_id, user_id))

    @_timing
    def unenroll_user(self, user_id, course_id):
        """Elimina la matrícula de un usuario en un curso."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "DELETE FROM enrollments WHERE user_id = %s AND course_id = %s",
                (user_id, course_id),
            )
            conn.commit()
        finally:
            self.put_connection(conn)

    @_timing
    @_read_only
    def get_user_enrollments(self, user_id):
        """Devuelve los cursos en los que está matriculado el usuario."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT c.id, c.name, c.block, c.description,
                       e.group_id, COALESCE(g.name, '') AS group_name
                FROM enrollments e
                JOIN courses c ON e.course_id = c.id
                LEFT JOIN groups g ON e.group_id = g.id
                WHERE e.user_id = %s
                ORDER BY c.name ASC
            """,
                (user_id,),
            )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["id"],
                    "name": r["name"],
                    "block": r["block"],
                    "description": r["description"],
                    "group_id": r["group_id"],
                    "group_name": r["group_name"],
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def get_enrolled_topics(self, user_id):
        """Retorna el conjunto de tópicos relevantes para el filtrado de la tabla ELO."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            # Fuente 1: cursos matriculados → tópicos de sus ítems
            cursor.execute(
                """
                SELECT DISTINCT i.topic
                FROM enrollments e
                JOIN items i ON i.course_id = e.course_id
                WHERE e.user_id = %s AND i.topic IS NOT NULL
            """,
                (user_id,),
            )
            topics = {row["topic"] for row in cursor.fetchall()}
            # Fuente 2: tópicos de ítems con procedimientos enviados
            cursor.execute(
                """
                SELECT DISTINCT i.topic
                FROM procedure_submissions ps
                JOIN items i ON ps.item_id = i.id
                WHERE ps.student_id = %s AND i.topic IS NOT NULL
            """,
                (user_id,),
            )
            topics |= {row["topic"] for row in cursor.fetchall()}
            return topics
        finally:
            self.put_connection(conn)

    @_timing
    def set_education_level(self, user_id, level):
        """Guarda el nivel educativo del usuario."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("UPDATE users SET education_level = %s WHERE id = %s", (level, user_id))
            conn.commit()
        finally:
            self.put_connection(conn)

    @_timing
    @_read_only
    def get_education_level(self, user_id):
        """Retorna el education_level del usuario, o None si no existe."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT education_level FROM users WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            return row["education_level"] if row else None
        finally:
            self.put_connection(conn)

    @_timing
    def set_grade(self, user_id, grade):
        """Guarda el grado escolar del usuario (solo válido para nivel semillero)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("UPDATE users SET grade = %s WHERE id = %s", (grade, user_id))
            conn.commit()
        finally:
            self.put_connection(conn)

    @_timing
    def get_grade(self, user_id):
        """Retorna el grado del usuario, o None si no aplica."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT grade FROM users WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            return row["grade"] if row else None
        finally:
            self.put_connection(conn)

    # ─── Gestión de ÍTEMS (ELO Dinámico) ────────────────────────────────────────

    @_timing
    @_read_only
    def get_items_from_db(
        self, topic=None, course_id=None, block=None, include_reserved=False, owner_id=None
    ):
        """Obtiene ítems desde la base de datos.
        Only items in circulation: every serving path reads here, so a retired item is never
        served (spec 008 FR-030, O-IL1); history reads use get_item_by_id and joins. A reserved
        item is left out too unless `include_reserved` — only a teacher's template asks for it
        (spec 008 FR-035). A teacher's own question is left out unless `owner_id` is that
        teacher, and a draft always (spec 008 FR-171). `subtopic` finds the item's ficha
        (spec 008 FC)."""
        open_only = "" if include_reserved else " AND reserved_at IS NULL"
        # An int, never text from a request: it goes in the statement as a literal.
        own = f" OR owner_id = {int(owner_id)}" if owner_id is not None else ""
        open_only += f" AND own_draft = 0 AND (owner_id IS NULL{own})"
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            import json

            if course_id and block:
                cursor.execute(
                    "SELECT id, topic, content, options, correct_option, difficulty, rating_deviation, image_url, tags, subtopic, owner_id, image_alt, image_size FROM items WHERE course_id = %s AND block = %s"
                    " AND retired_at IS NULL" + open_only,
                    (course_id, block),
                )
            elif course_id:
                cursor.execute(
                    "SELECT id, topic, content, options, correct_option, difficulty, rating_deviation, image_url, tags, subtopic, owner_id, image_alt, image_size FROM items WHERE course_id = %s"
                    " AND retired_at IS NULL" + open_only,
                    (course_id,),
                )
            elif topic and topic != "Todos":
                cursor.execute(
                    "SELECT id, topic, content, options, correct_option, difficulty, rating_deviation, image_url, tags, subtopic, owner_id, image_alt, image_size FROM items WHERE topic = %s"
                    " AND retired_at IS NULL" + open_only,
                    (topic,),
                )
            else:
                cursor.execute(
                    "SELECT id, topic, content, options, correct_option, difficulty, rating_deviation, image_url, tags, subtopic, owner_id, image_alt, image_size FROM items"
                    " WHERE retired_at IS NULL" + open_only
                )

            rows = cursor.fetchall()

            items = []
            for r in rows:
                items.append(
                    {
                        "id": r["id"],
                        "topic": r["topic"],
                        "content": r["content"],
                        "options": json.loads(r["options"]),
                        "correct_option": r["correct_option"],
                        "difficulty": r["difficulty"],
                        "rating_deviation": r["rating_deviation"],
                        "image_url": r["image_url"],
                        "tags": json.loads(r["tags"]) if r["tags"] else [],
                        "subtopic": r["subtopic"],
                        "owner_id": r["owner_id"],
                        "image_alt": r["image_alt"],
                        "image_size": r["image_size"],
                    }
                )
            return items
        finally:
            self.put_connection(conn)

    @_timing
    def get_course_blocks(self, course_id: str) -> list[dict]:
        """Retorna los bloques temáticos de un curso con su conteo de ítems."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT block, COUNT(*) as item_count FROM items WHERE course_id = %s AND block != ''"
                " AND retired_at IS NULL AND reserved_at IS NULL GROUP BY block ORDER BY block ASC",
                (course_id,),
            )
            return [{"block": r["block"], "item_count": r["item_count"]} for r in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    # ── Spec 008 L: recalibration and orphans (FR-032, FR-034) ──────────────────

    @_read_only
    def get_item_calibration_rows(self, course_ids=None) -> list[dict]:
        """Spec 008 FR-032: raw rows for the recalibration script — one per valid attempt of each
        item, and one with `elo_before` None for an item never answered validly. No aggregation
        here: `src/domain/bank/recalibration.py` plans the changes."""
        statement = (
            "SELECT i.id, i.course_id, i.difficulty, i.bank_difficulty, i.retired_at,"
            " a.elo_before, a.is_correct FROM items i"
            " LEFT JOIN attempts a ON a.item_id = i.id AND COALESCE(a.elo_valid, 1) = 1"
            # Spec 001 FR-008b: test accounts never calibrate an item.
            " AND a.user_id NOT IN (SELECT id FROM users WHERE COALESCE(is_test_user, 0) = 1)"
        )
        params = tuple(course_ids or ())
        if params:
            statement += " WHERE i.course_id IN (" + ", ".join(["%s"] * len(params)) + ")"
        statement += " ORDER BY i.id, a.id"
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(statement, params)
            rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return [
            {
                "item_id": r["id"],
                "course_id": r["course_id"],
                "difficulty": float(r["difficulty"]),
                "bank_difficulty": (
                    None if r["bank_difficulty"] is None else int(r["bank_difficulty"])
                ),
                "retired_at": None if r["retired_at"] is None else str(r["retired_at"])[:19],
                "elo_before": None if r["elo_before"] is None else float(r["elo_before"]),
                "is_correct": None if r["is_correct"] is None else bool(r["is_correct"]),
            }
            for r in rows
        ]

    def apply_item_difficulty_changes(self, changes: list[dict], source: str) -> dict:
        """Spec 008 FR-032: writes each planned difficulty and records it in
        `item_difficulty_changes` (item, previous, new, source, detail, time), in one
        transaction; each item is locked (FOR UPDATE, in id order) and read again. An item whose
        difficulty is no longer the planned `previous` — an answer moved it since the plan — is
        skipped and counted."""
        if source not in ("bank", "dstar"):
            raise ValueError(f"unknown source {source!r}: bank or dstar")
        applied = skipped = 0
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            for change in sorted(changes, key=lambda c: c["item_id"]):
                cursor.execute(
                    "SELECT difficulty FROM items WHERE id = %s FOR UPDATE", (change["item_id"],)
                )
                row = cursor.fetchone()
                if row is None or abs(float(row["difficulty"]) - float(change["previous"])) > 1e-6:
                    skipped += 1
                    continue
                cursor.execute(
                    "UPDATE items SET difficulty = %s WHERE id = %s",
                    (float(change["new"]), change["item_id"]),
                )
                cursor.execute(
                    "INSERT INTO item_difficulty_changes"
                    " (item_id, previous_difficulty, new_difficulty, source, detail)"
                    " VALUES (%s, %s, %s, %s, %s)",
                    (
                        change["item_id"],
                        float(row["difficulty"]),
                        float(change["new"]),
                        source,
                        change.get("detail"),
                    ),
                )
                applied += 1
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return {"applied": applied, "skipped_moved": skipped}

    def existing_item_ids(self, ids: list[str]) -> set[str]:
        """Spec 008 IM (FR-052): which of `ids` the database already holds."""
        if not ids:
            return set()
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("SELECT id FROM items WHERE id = ANY(%s)", (list(ids),))
                found = {r["id"] for r in cursor.fetchall()}
            conn.commit()
        finally:
            self.put_connection(conn)
        return found

    def import_reserved_items(self, admin_id: int, items: list[dict], images: dict) -> int:
        """Spec 008 IM (FR-053): stores the admin's unseen questions in one transaction —
        reserved for templates, in their olympiad course, marked as imported and by whom — each
        image once under its token (`images`: file name → (token, content type, bytes)). An id
        already present is left as it is. Returns how many were stored."""
        conn = self.get_connection()
        stored = 0
        try:
            with conn.cursor() as cursor:
                saved_images = set()
                for item in items:
                    image = item.get("image")
                    image_url = None
                    if image:
                        token, content_type, data = images[image]
                        image_url = f"api/item-images/{token}"
                        if token not in saved_images:
                            cursor.execute(
                                "INSERT INTO imported_item_images"
                                " (token, item_id, content_type, data) VALUES (%s, %s, %s, %s)"
                                " ON CONFLICT (token) DO NOTHING",
                                (token, item["id"], content_type, psycopg2.Binary(data)),
                            )
                            saved_images.add(token)
                    cursor.execute(
                        "INSERT INTO items (id, topic, content, options, correct_option,"
                        " difficulty, rating_deviation, course_id, image_url, tags, block,"
                        " subtopic, bank_difficulty, reserved_at, imported_at, imported_by)"
                        " VALUES (%s, %s, %s, %s, %s, %s, 350.0, %s, %s, '[]', '', %s, %s,"
                        " CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, %s)"
                        " ON CONFLICT (id) DO NOTHING",
                        (
                            item["id"],
                            item["topic"],
                            item["content"],
                            json.dumps(item["options"]),
                            item["correct_option"],
                            item["difficulty"],
                            item["course_id"],
                            image_url,
                            item.get("subtopic"),
                            item["difficulty"],
                            admin_id,
                        ),
                    )
                    stored += cursor.rowcount
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return stored

    def get_imported_item_image(self, token: str) -> dict | None:
        """Spec 008 IM (FR-054): an imported question's image by its token."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT content_type, data FROM imported_item_images WHERE token = %s",
                    (token,),
                )
                row = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        return {"content_type": row["content_type"], "data": bytes(row["data"])} if row else None

    def list_imported_items(self) -> list[dict]:
        """Spec 008 IM (FR-055): every imported question, the latest first, with whether it is
        retired — never the correct option."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT id, course_id, topic, content, difficulty, image_url, imported_at,"
                    " retired_at FROM items WHERE imported_at IS NOT NULL"
                    " ORDER BY imported_at DESC, course_id, id"
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "id": r["id"],
                "course_id": r["course_id"],
                "topic": r["topic"],
                "content": r["content"],
                "difficulty": r["difficulty"],
                "image_url": r["image_url"],
                "imported_at": str(r["imported_at"])[:19],
                "retired": r["retired_at"] is not None,
            }
            for r in rows
        ]

    def set_imported_item_retired(self, item_id: str, retired: bool) -> bool:
        """Spec 008 IM (FR-055): retires an imported question, or serves it again (FR-030's
        meaning). False when `item_id` is not an imported question."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE items SET retired_at = CASE WHEN %s THEN COALESCE(retired_at,"
                    " CURRENT_TIMESTAMP) END WHERE id = %s AND imported_at IS NOT NULL",
                    (retired, item_id),
                )
                changed = cursor.rowcount > 0
            conn.commit()
            return changed
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    # ── Spec 008 MB: a teacher's own questions (FR-170 … FR-175) ────────────────

    def list_own_items(self, owner_id: int) -> list[dict]:
        """Spec 008 MB (FR-170): the teacher's own questions in circulation, drafts included, the
        latest first, with the option each marks as correct (only its owner reads this)."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT id, course_id, topic, content, options, own_correct_index, difficulty,"
                    " image_url, image_alt, image_size, own_draft FROM items"
                    " WHERE owner_id = %s AND retired_at IS NULL ORDER BY created_at DESC, id",
                    (owner_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "id": r["id"],
                "course_id": r["course_id"],
                "topic": r["topic"],
                "content": r["content"],
                "options": json.loads(r["options"]),
                "correct_index": r["own_correct_index"],
                "difficulty": int(r["difficulty"]),
                "image_url": r["image_url"],
                "image_alt": r["image_alt"],
                "image_size": r["image_size"],
                "draft": bool(r["own_draft"]),
            }
            for r in rows
        ]

    def list_course_topics(self, course_id: str) -> list[str]:
        """Spec 008 MB (FR-170): the topics a course's questions in circulation have."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT DISTINCT topic FROM items WHERE course_id = %s AND topic <> ''"
                    " AND retired_at IS NULL AND owner_id IS NULL",
                    (course_id,),
                )
                topics = [r["topic"] for r in cursor.fetchall()]
            conn.commit()
        finally:
            self.put_connection(conn)
        return sorted(topics)

    def save_own_item(self, owner_id: int, item: dict, images: list[tuple], create: bool) -> bool:
        """Spec 008 MB, MC (FR-170, FR-173, FR-176): stores a teacher's question, or changes one
        of theirs, in one transaction with its new images (`images`: token, content type, bytes;
        the statement's in `image_url`, an option's in the option). Always reserved for templates
        (FR-035). An image no question shows any more is dropped. False when `item["id"]` is not
        theirs to change."""
        values = (
            item["course_id"],
            item["topic"],
            item["content"],
            json.dumps(item["options"]),
            item["correct_option"],
            item["correct_index"],
            item["difficulty"],
            item["difficulty"],
            item["image_url"],
            item["image_alt"],
            item["image_size"],
            1 if item["draft"] else 0,
        )
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                previous = ""
                if create:
                    cursor.execute(
                        "INSERT INTO items (course_id, topic, content, options, correct_option,"
                        " own_correct_index, difficulty, bank_difficulty, image_url, image_alt,"
                        " image_size, own_draft, id, owner_id, rating_deviation, tags, block,"
                        " reserved_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,"
                        " %s, 350.0, '[]', '', CURRENT_TIMESTAMP)",
                        (*values, item["id"], owner_id),
                    )
                else:
                    cursor.execute(
                        "SELECT image_url, options FROM items WHERE id = %s AND owner_id = %s"
                        " AND retired_at IS NULL FOR UPDATE",
                        (item["id"], owner_id),
                    )
                    row = cursor.fetchone()
                    if row is None:
                        conn.rollback()
                        return False
                    previous = f"{row['image_url']} {row['options']}"
                    cursor.execute(
                        "UPDATE items SET course_id = %s, topic = %s, content = %s, options = %s,"
                        " correct_option = %s, own_correct_index = %s, difficulty = %s,"
                        " bank_difficulty = %s, image_url = %s, image_alt = %s, image_size = %s,"
                        " own_draft = %s WHERE id = %s AND owner_id = %s",
                        (*values, item["id"], owner_id),
                    )
                for token, content_type, data in images:
                    cursor.execute(
                        "INSERT INTO imported_item_images (token, item_id, content_type, data)"
                        " VALUES (%s, %s, %s, %s) ON CONFLICT (token) DO NOTHING",
                        (token, item["id"], content_type, psycopg2.Binary(data)),
                    )
                for token in set(re.findall(r"item-images/([0-9a-f]{32})", previous)):
                    cursor.execute(
                        "DELETE FROM imported_item_images WHERE token = %s AND NOT EXISTS"
                        " (SELECT 1 FROM items WHERE image_url = %s"
                        " OR (owner_id IS NOT NULL AND options LIKE %s))",
                        (token, f"api/item-images/{token}", f"%item-images/{token}%"),
                    )
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def retire_own_item(self, owner_id: int, item_id: str) -> bool:
        """Spec 008 MB (FR-174): takes a teacher's question out of their bank; the exams already
        taken keep it (FR-030's meaning). False when it is not theirs."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "UPDATE items SET retired_at = CURRENT_TIMESTAMP"
                    " WHERE id = %s AND owner_id = %s AND retired_at IS NULL",
                    (item_id, owner_id),
                )
                changed = cursor.rowcount > 0
            conn.commit()
            return changed
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def list_template_item_uses(self, teacher_id: int) -> list[dict]:
        """Spec 008 MB (FR-174): the teacher's templates — title, items, whether archived and
        whether any student has started it (spec 006 FR-031)."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT t.title, t.item_ids, t.archived,"
                    " (EXISTS (SELECT 1 FROM active_exam_sessions a WHERE a.exam_template_id = t.id)"
                    " OR EXISTS (SELECT 1 FROM exam_sessions s WHERE s.exam_template_id = t.id))"
                    " AS started FROM exam_templates t WHERE t.teacher_id = %s ORDER BY t.id",
                    (teacher_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "title": r["title"],
                "item_ids": json.loads(r["item_ids"]) if r["item_ids"] else [],
                "archived": bool(r["archived"]),
                "started": bool(r["started"]),
            }
            for r in rows
        ]

    def retire_orphan_items(self, apply: bool = False) -> int:
        """Spec 008 FR-034 (O-IL4): the items in circulation that no bank file carries (an
        older bank's ids, e.g. `albS*`). Counts them; with `apply`, stamps their `retired_at`.
        Never deletes; a bank item is never touched; a bank file that cannot be read stops it."""
        bank_ids = bank_item_ids(self.BANK_DIR)
        if not bank_ids:
            raise RuntimeError(f"no bank items in {self.BANK_DIR}: nothing to compare with")
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            # Spec 008 IM: an imported question is in no bank file by design; nor is a
            # teacher's own (spec 008 MB).
            cursor.execute(
                "SELECT id FROM items WHERE retired_at IS NULL AND imported_at IS NULL"
                " AND owner_id IS NULL"
            )
            orphans = sorted(r["id"] for r in cursor.fetchall() if r["id"] not in bank_ids)
            if apply and orphans:
                cursor.execute(
                    "UPDATE items SET retired_at = CURRENT_TIMESTAMP"
                    " WHERE id = ANY(%s) AND retired_at IS NULL",
                    (orphans,),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return len(orphans)

    # ── PvP ──────────────────────────────────────────────────────────────────

    def create_pvp_match(self, course_id: str, p1: int, p2: int, item_ids: list[str]) -> int:
        import json

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "INSERT INTO pvp_matches (course_id, player1_id, player2_id, item_ids) VALUES (%s,%s,%s,%s) RETURNING id",
                (course_id, p1, p2, json.dumps(item_ids)),
            )
            match_id = cursor.fetchone()["id"]
            conn.commit()
            return match_id
        finally:
            self.put_connection(conn)

    def save_pvp_answer(self, match_id: int, user_id: int, item_id: str, is_correct: bool) -> None:
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO pvp_answers (match_id, user_id, item_id, is_correct) VALUES (%s,%s,%s,%s)",
                (match_id, user_id, item_id, int(is_correct)),
            )
            conn.commit()
        finally:
            self.put_connection(conn)

    def finish_pvp_match(
        self,
        match_id: int,
        winner_id: int | None,
        score_p1: int,
        score_p2: int,
        elo_delta_p1: float,
        elo_delta_p2: float,
        p1_id: int,
        p2_id: int,
        reason: str | None = None,
        rated: bool = True,
    ) -> dict | None:
        """Close an active match once and apply each player's delta (FR-025, FR-029b, FR-029c).

        The delta goes to every rated topic of the match's course (atomic addition, floor 0).
        A player with no rated topic there gets 0 with reason 'no_rated_topics'; any other
        player's reason is `reason` (spec 007 F, O-F3: 'forfeit'), None by default. Returns
        {"p1": (applied, reason), "p2": (applied, reason)}, or None when the match was not
        active (closed already: nothing changes).

        Spec 007 M (FR-031, O-M5): `rated=False` closes an over-cap match — finished, winner and
        scores kept, both deltas 0 with `reason` for both — and touches no rating row.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            # Students first, in id order, as every rating writer does (users → …): an answer
            # between its read and its write holds its student, so the delta waits for it
            # instead of being overwritten (spec 001 R15; survey 002 P1).
            cursor.execute(
                "SELECT id FROM users WHERE id IN (%s, %s) ORDER BY id FOR UPDATE", (p1_id, p2_id)
            )
            # La guarda de status hace el cierre idempotente: si el timer y el
            # último jugador disparan a la vez, el ELO se aplica una sola vez.
            cursor.execute(
                """UPDATE pvp_matches SET status='finished', winner_id=%s, score_p1=%s, score_p2=%s,
                   finished_at=NOW()
                   WHERE id=%s AND status='active'
                   RETURNING course_id""",
                (winner_id, score_p1, score_p2, match_id),
            )
            row = cursor.fetchone()
            if row is None:
                conn.commit()
                return None
            applied = {}
            for key, player, delta in (("p1", p1_id, elo_delta_p1), ("p2", p2_id, elo_delta_p2)):
                if not rated:
                    applied[key] = (0.0, reason)
                    continue
                cursor.execute(
                    """UPDATE student_course_topic_elo
                       SET current_elo = GREATEST(0, current_elo + %s), updated_at = NOW()
                       WHERE user_id = %s AND course_id = %s""",
                    (float(delta), player, row["course_id"]),
                )
                applied[key] = (
                    (float(delta), reason) if cursor.rowcount else (0.0, "no_rated_topics")
                )
            cursor.execute(
                """UPDATE pvp_matches SET elo_delta_p1=%s, elo_reason_p1=%s,
                   elo_delta_p2=%s, elo_reason_p2=%s WHERE id=%s""",
                (*applied["p1"], *applied["p2"], match_id),
            )
            conn.commit()
            return applied
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def expire_stale_pvp_matches(self, max_age_seconds: int = 600) -> int:
        """Cierra partidas que quedaron 'active' sin que nadie las terminara.

        Una partida dura 180s y su cronómetro vive en el proceso que la creó:
        un reinicio lo pierde y la fila se queda activa para siempre, invisible
        en el historial (que filtra status='finished'). Se marcan 'abandoned'
        y no tocan ELO — nadie ganó. Devuelve cuántas se cerraron.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE pvp_matches SET status='abandoned', finished_at=NOW(),
                    elo_delta_p1=0, elo_reason_p1='orphaned',
                    elo_delta_p2=0, elo_reason_p2='orphaned'
                WHERE status='active'
                  AND started_at < NOW() - make_interval(secs => %s)
                """,
                (max_age_seconds,),
            )
            closed = cursor.rowcount
            conn.commit()
            if closed:
                logger.info("Partidas PvP huérfanas cerradas: %d", closed)
            return closed
        finally:
            self.put_connection(conn)

    def abandon_pvp_match(self, match_id: int, reason: str) -> bool:
        """Spec 007 FR-061 and spec 004 FR-051/052: close a match that is still active as
        abandoned with `reason` (`not_saved`, `account_expired`), changing no rating (both deltas
        0); its saved answers stay. False when it was no longer active."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """UPDATE pvp_matches SET status='abandoned', finished_at=NOW(),
                       elo_delta_p1=0, elo_reason_p1=%s, elo_delta_p2=0, elo_reason_p2=%s
                   WHERE id = %s AND status='active'""",
                (reason, reason, match_id),
            )
            changed = cursor.rowcount
            conn.commit()
            return changed == 1
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    @_read_only
    def get_pvp_pair_matches_since(self, user_a: int, user_b: int, since) -> list[dict]:
        """Spec 007 FR-031 (O-M5): the raw rows of the matches between the two students, in
        either seat order, closed at or after `since` (UTC) — finished and abandoned alike. The
        domain decides which count; nothing is counted or ordered here (R15)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """SELECT id, status, elo_reason_p1, elo_reason_p2, finished_at
                   FROM pvp_matches
                   WHERE ((player1_id = %s AND player2_id = %s)
                          OR (player1_id = %s AND player2_id = %s))
                     AND finished_at >= %s""",
                (user_a, user_b, user_b, user_a, _pg_utc(since)),
            )
            return [
                {
                    "id": r["id"],
                    "status": r["status"],
                    "elo_reason_p1": r["elo_reason_p1"],
                    "elo_reason_p2": r["elo_reason_p2"],
                    "finished_at": r["finished_at"],
                }
                for r in cursor.fetchall()
            ]
        finally:
            self.put_connection(conn)

    @_read_only
    def get_item_ids_seen_since(self, user_ids: list[int], course_id: str, since) -> list[str]:
        """Spec 007 FR-032 (O-M9): the ids of the course's items any of `user_ids` answered in
        practice (`attempts`) or in an exam (`exam_responses`), or was served in a League match
        (`pvp_matches.item_ids`), at or after `since` (UTC). Raw and unordered: repeats are kept,
        the domain makes the set."""
        users = list(user_ids)
        if not users:
            return []
        moment = _pg_utc(since)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """SELECT a.item_id FROM attempts a JOIN items i ON i.id = a.item_id
                   WHERE a.user_id = ANY(%s) AND i.course_id = %s AND a.timestamp >= %s
                   UNION ALL
                   SELECT e.item_id FROM exam_responses e JOIN items i ON i.id = e.item_id
                   WHERE e.user_id = ANY(%s) AND i.course_id = %s AND e.created_at >= %s""",
                (users, course_id, moment, users, course_id, moment),
            )
            ids = [r["item_id"] for r in cursor.fetchall()]
            cursor.execute(
                """SELECT item_ids FROM pvp_matches
                   WHERE course_id = %s AND started_at >= %s
                     AND (player1_id = ANY(%s) OR player2_id = ANY(%s))""",
                (course_id, moment, users, users),
            )
            for r in cursor.fetchall():
                ids.extend(json.loads(r["item_ids"] or "[]"))
            return ids
        finally:
            self.put_connection(conn)

    @_read_only
    def get_league_entry_profile(self, user_id: int) -> dict | None:
        """Spec 007 G (FR-021, FR-022): what the League reads of a student at entry, raw — the
        account's `is_test_user` and its main group's (`users.group_id`) `institution`, both as
        stored; the institution is None without a main group or when the group records none
        (spec 009 N26 (a)). None when the account does not exist."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT u.is_test_user, g.institution FROM users u"
                " LEFT JOIN groups g ON g.id = u.group_id WHERE u.id = %s",
                (user_id,),
            )
            row = cursor.fetchone()
        finally:
            self.put_connection(conn)
        if row is None:
            return None
        return {"is_test_user": row["is_test_user"], "institution": row["institution"]}

    def get_pvp_history(
        self, user_id: int, limit: int = 20, before: int | None = None
    ) -> list[dict]:
        """Spec 007 FR-060: the student's closed matches — finished or abandoned, never active —
        newest first (by close, then id), each with its subject and the student's own reason.
        `before` (a match id) returns the ones after it in that order."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT m.id, m.course_id, m.winner_id, m.score_p1, m.score_p2,
                       m.elo_delta_p1, m.elo_delta_p2, m.finished_at,
                       m.player1_id, m.player2_id, m.status,
                       m.elo_reason_p1, m.elo_reason_p2, c.name AS course_name,
                       COALESCE(u1.display_name, u1.username) AS p1_name,
                       COALESCE(u2.display_name, u2.username) AS p2_name
                FROM pvp_matches m
                JOIN users u1 ON u1.id = m.player1_id
                JOIN users u2 ON u2.id = m.player2_id
                LEFT JOIN courses c ON c.id = m.course_id
                WHERE (m.player1_id = %s OR m.player2_id = %s)
                  AND m.status IN ('finished', 'abandoned')
                  AND (%s::INTEGER IS NULL OR (m.finished_at, m.id) <
                       (SELECT finished_at, id FROM pvp_matches WHERE id = %s))
                ORDER BY m.finished_at DESC, m.id DESC LIMIT %s
                """,
                (user_id, user_id, before, before, limit),
            )
            results = []
            for r in cursor.fetchall():
                is_p1 = r["player1_id"] == user_id
                results.append(
                    {
                        "match_id": r["id"],
                        "course_id": r["course_id"],
                        "course_name": r["course_name"] or r["course_id"],
                        "status": r["status"],
                        "reason": r["elo_reason_p1"] if is_p1 else r["elo_reason_p2"],
                        "won": r["winner_id"] == user_id,
                        "draw": r["winner_id"] is None,
                        "my_score": r["score_p1"] if is_p1 else r["score_p2"],
                        "opp_score": r["score_p2"] if is_p1 else r["score_p1"],
                        "elo_delta": r["elo_delta_p1"] if is_p1 else r["elo_delta_p2"],
                        "opponent": r["p2_name"] if is_p1 else r["p1_name"],
                        "finished_at": str(r["finished_at"])[:16] if r["finished_at"] else None,
                    }
                )
            return results
        finally:
            self.put_connection(conn)

    # ── Spec 007 S: the League's answers, for study (FR-070) ─────────────────

    # One raw row per answer: the match's course, the item's current topic (O-S7: no new column).
    _LEAGUE_ANSWER_COLUMNS = (
        "m.id AS match_id, m.course_id, c.name AS course_name, a.item_id, i.topic,"
        " a.is_correct, a.answered_at"
    )

    @staticmethod
    def _league_answer(row) -> dict:
        answer = dict(row)
        answer["is_correct"] = bool(answer["is_correct"])
        answer["answered_at"] = str(answer["answered_at"])[:19]
        return answer

    @_read_only
    def get_league_answers(self, user_id) -> list:
        """Spec 007 FR-070: the student's own League answers, one raw row each, from closed
        matches only — an active match is never read. No count and no order by result (R15):
        the domain counts. An answer whose item left `items` is left out."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                f"""
            SELECT {self._LEAGUE_ANSWER_COLUMNS}
            FROM pvp_matches m
            JOIN pvp_answers a ON a.match_id = m.id AND a.user_id = %s
            JOIN items i ON i.id = a.item_id
            LEFT JOIN courses c ON c.id = m.course_id
            WHERE (m.player1_id = %s OR m.player2_id = %s) AND m.status <> 'active'
            ORDER BY a.id
                """,
                (user_id, user_id, user_id),
            )
            return [self._league_answer(row) for row in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    @_read_only
    def get_teacher_league_answers(self, teacher_id, student_id=None) -> list:
        """Spec 007 FR-070, O-S5: the League answers of the teacher's set (spec 006 FR-040), in
        the courses that link each student to the teacher, closed matches only; `student_id`
        narrows it to one student. Raw rows with `user_id` and `student_name` (as «Intentos»)."""
        params = [teacher_id, teacher_id]
        narrow = ""
        if student_id is not None:
            narrow = " AND s.user_id = %s"
            params.append(student_id)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                f"""
            WITH {self._teacher_links_cte()},
            students AS (SELECT DISTINCT user_id FROM teacher_links)
            SELECT {self._LEAGUE_ANSWER_COLUMNS}, s.user_id,
                   COALESCE(u.display_name, u.username) AS student_name
            FROM students s
            JOIN users u ON u.id = s.user_id
            JOIN pvp_matches m ON m.player1_id = s.user_id OR m.player2_id = s.user_id
            JOIN pvp_answers a ON a.match_id = m.id AND a.user_id = s.user_id
            JOIN items i ON i.id = a.item_id
            LEFT JOIN courses c ON c.id = m.course_id
            WHERE m.status <> 'active'
              AND {self._linked_course("s.user_id", "m.course_id")}{narrow}
            ORDER BY a.id
                """,
                params,
            )
            return [self._league_answer(row) for row in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    def get_item_by_id(self, item_id: str) -> dict | None:
        """Retorna el ítem completo (incluido correct_option) por su ID."""
        import json

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT id, topic, content, options, correct_option, difficulty, rating_deviation, image_url, tags, course_id, reserved_at, owner_id, image_alt, image_size "
                "FROM items WHERE id = %s",
                (item_id,),
            )
            r = cursor.fetchone()
            if not r:
                return None
            return {
                "id": r["id"],
                "topic": r["topic"],
                "content": r["content"],
                "options": (
                    r["options"] if isinstance(r["options"], list) else json.loads(r["options"])
                ),
                "correct_option": r["correct_option"],
                "difficulty": float(r["difficulty"]),
                "rating_deviation": (
                    float(r["rating_deviation"]) if r["rating_deviation"] else 350.0
                ),
                "image_url": r.get("image_url"),
                "tags": (
                    r["tags"]
                    if isinstance(r["tags"], list)
                    else (json.loads(r["tags"]) if r["tags"] else [])
                ),
                "course_id": r.get("course_id"),
                "reserved_at": r.get("reserved_at"),
                "owner_id": r.get("owner_id"),
                "image_alt": r.get("image_alt"),
                "image_size": r.get("image_size"),
            }
        finally:
            self.put_connection(conn)

    # ── Achievements / Logros ─────────────────────────────────────────────────

    def get_achievements(self, user_id: int) -> list[dict]:
        """Retorna todos los logros desbloqueados por el usuario."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT badge_id, earned_at FROM achievements WHERE user_id = %s ORDER BY earned_at",
                (user_id,),
            )
            rows = cursor.fetchall()
            return [
                {"badge_id": r["badge_id"], "earned_at": str(r["earned_at"])[:19]} for r in rows
            ]
        finally:
            self.put_connection(conn)

    def award_achievement(self, user_id: int, badge_id: str) -> bool:
        """
        Otorga un logro al usuario si no lo tiene ya.
        Retorna True si fue otorgado por primera vez, False si ya lo tenía.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO achievements (user_id, badge_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                (user_id, badge_id),
            )
            conn.commit()
            return cursor.rowcount > 0
        finally:
            self.put_connection(conn)

    @_timing
    def create_session(self, user_id):
        import secrets
        from datetime import datetime, timedelta, timezone

        token = secrets.token_hex(32)
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "INSERT INTO sessions (token, user_id, expires_at) VALUES (%s, %s, %s)",
                (token, user_id, expires_at.isoformat()),
            )
            conn.commit()
        finally:
            self.put_connection(conn)
        return token

    @_timing
    def validate_session(self, token):
        from datetime import datetime, timezone

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT user_id, expires_at FROM sessions WHERE token = %s", (token,))
            row = cursor.fetchone()
            if not row:
                return None
            user_id = row["user_id"]
            expires_at = row["expires_at"]
            # Handle both string and datetime objects
            if isinstance(expires_at, str):
                exp_dt = datetime.fromisoformat(expires_at)
            else:
                exp_dt = expires_at
            # Ensure timezone-aware comparison
            if exp_dt.tzinfo is None:
                from datetime import timezone as tz

                exp_dt = exp_dt.replace(tzinfo=tz.utc)
            if exp_dt < datetime.now(timezone.utc):
                cursor.execute("DELETE FROM sessions WHERE token = %s", (token,))
                conn.commit()
                return None
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            return cursor.fetchone()
        finally:
            self.put_connection(conn)

    @_timing
    def delete_session(self, token):
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("DELETE FROM sessions WHERE token = %s", (token,))
            conn.commit()
        finally:
            self.put_connection(conn)

    # ── Procedimientos para revisión del docente ──────────────────────────────

    @_timing
    def check_file_hash_duplicate(self, item_id, student_id, file_hash):
        """Verifica si el hash SHA-256 de un archivo ya fue registrado por OTRO estudiante
        para la misma pregunta."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT 1 FROM procedure_submissions
                WHERE item_id = %s AND file_hash = %s AND student_id != %s
                LIMIT 1
            """,
                (item_id, file_hash, student_id),
            )
            found = cursor.fetchone() is not None
            return found
        finally:
            self.put_connection(conn)

    @_timing
    def save_procedure_submission(
        self, student_id, item_id, item_content, image_data, mime_type="image/jpeg", file_hash=None
    ):
        """Guarda o reemplaza el procedimiento del estudiante con las reglas del bloque 7 (spec 001):
        la id del procedimiento, o None si el archivo se rechaza (FR-024j, FR-024k). Una copia de
        otro estudiante queda calificada con 0 (FR-024i). V1 y los llamadores antiguos entran aquí.
        """
        from src.domain.elo.model import procedure_grading
        from src.domain.procedures import classify_upload

        result = self.submit_procedure(
            student_id,
            item_id,
            item_content,
            image_data,
            mime_type,
            file_hash,
            classify_upload,
            lambda contribution, rating: procedure_grading(0.0, contribution, rating),
        )
        return result["submission_id"]

    def _store_procedure_file(self, student_id, item_id, image_data, mime_type, file_hash):
        """Sube el archivo a Supabase Storage y prepara la copia BYTEA y el respaldo en disco
        (R9). Devuelve (bytea_value, img_path, storage_url)."""
        import time as _time

        print(
            f"[SAVE_PROC] Recibido: student_id={student_id}, item_id={item_id}, "
            f"image_data={'bytes:'+str(len(image_data)) if image_data else 'None'}, mime_type={mime_type}"
        )
        ext = {
            "image/jpeg": "jpg",
            "image/png": "png",
            "image/webp": "webp",
            "application/pdf": "pdf",
        }.get(mime_type, "bin")

        # ── Intentar subir a Supabase Storage ────────────────────────────
        segment = safe_path_component(item_id)
        storage_path = f"{student_id}/{segment}/{file_hash or int(_time.time())}.{ext}"
        if self._storage.available:
            print(f"[STORAGE] Subiendo archivo a Supabase Storage...")
        else:
            print("[STORAGE] WARNING: SUPABASE_URL/KEY no definidas, usando BYTEA fallback")
        storage_url = self._storage.upload_file(
            "procedimientos",
            storage_path,
            image_data,
            mime_type,
        )
        print(f"[SAVE_PROC] storage_url resultado={storage_url}")

        # ── BYTEA backup + disco local fallback ────────────────────────
        img_path = None
        bytea_value = None
        if image_data:
            # Always keep BYTEA as backup regardless of storage_url
            bytea_value = psycopg2.Binary(image_data)
        if not storage_url:
            if image_data:
                os.makedirs(os.path.join("data", "uploads", "procedures"), exist_ok=True)
                img_filename = f"{student_id}_{segment}_{int(_time.time())}.{ext}"
                img_path = os.path.join("data", "uploads", "procedures", img_filename)
                with open(img_path, "wb") as _f:
                    _f.write(image_data)
            else:
                print(
                    "[SAVE_PROC] ERROR: storage_url=None AND image_data=None, no hay datos para guardar"
                )

        print(
            f"[SAVE_PROC] Guardando en DB: storage_url={storage_url}, "
            f"image_data={'bytes:'+str(len(image_data)) if image_data else 'None'}"
        )

        return bytea_value, img_path, storage_url

    def _procedure_upload_facts(self, cursor, student_id, file_hash):
        """The item this student already uploaded this file for, and the file's first sender."""
        cursor.execute(
            "SELECT item_id FROM procedure_uploads WHERE student_id = %s AND file_hash = %s",
            (student_id, file_hash),
        )
        own = cursor.fetchone()
        cursor.execute("SELECT student_id FROM procedure_files WHERE file_hash = %s", (file_hash,))
        first = cursor.fetchone()
        return (own["item_id"] if own else None), (first["student_id"] if first else None)

    @_timing
    def submit_procedure(
        self,
        student_id,
        item_id,
        item_content,
        image_data,
        mime_type,
        file_hash,
        classify,
        grade_copy,
    ):
        """One student's upload for one item (spec 001 block 7: FR-024a, FR-024c, FR-024i …
        FR-024k). `classify(student_id, item_id, own_upload_item, first_owner)` and
        `grade_copy(contribution, rating_before)` are the domain's; this method reads, calls
        them and persists. A refused file is decided before anything is stored, and decided
        again under the student's lock (users → procedure, the order answers use).

        Returns {"outcome", "submission_id", "grading"}: `submission_id` is None for a refusal
        and `grading` is set only for a copy, graded 0 by the system in the same transaction.
        """
        from src.domain.procedures import ACCEPT, COPY, REFUSED

        if file_hash:
            conn = self.get_connection()
            try:
                cursor = conn.cursor(cursor_factory=RealDictCursor)
                outcome = classify(
                    student_id,
                    item_id,
                    *self._procedure_upload_facts(cursor, student_id, file_hash),
                )
                conn.rollback()
            finally:
                self.put_connection(conn)
            if outcome in REFUSED:
                return {"outcome": outcome, "submission_id": None, "grading": None}

        bytea_value, img_path, storage_url = self._store_procedure_file(
            student_id, item_id, image_data, mime_type, file_hash
        )

        recorded = False
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT id FROM users WHERE id = %s FOR UPDATE", (student_id,))
            outcome = ACCEPT
            if file_hash:
                # The first sender of a file is claimed, not looked up: of two students sending
                # the same new file at once, the second waits for the first and sees its row.
                cursor.execute(
                    "INSERT INTO procedure_files (file_hash, student_id, item_id)"
                    " VALUES (%s, %s, %s) ON CONFLICT (file_hash) DO NOTHING",
                    (file_hash, student_id, item_id),
                )
                outcome = classify(
                    student_id,
                    item_id,
                    *self._procedure_upload_facts(cursor, student_id, file_hash),
                )
                if outcome in REFUSED:
                    conn.rollback()
                    logger.warning("Procedure upload refused under lock after its file was stored")
                    return {"outcome": outcome, "submission_id": None, "grading": None}
            is_copy = 1 if outcome == COPY else 0

            # ORDER BY id: while an old duplicate pair holds the unique index back (FR-024a),
            # the upload resubmits one procedure, the first, and never touches the other.
            cursor.execute(
                "SELECT id FROM procedure_submissions WHERE student_id = %s AND item_id = %s"
                " ORDER BY id LIMIT 1 FOR UPDATE",
                (student_id, item_id),
            )
            existing = cursor.fetchone()
            if existing:
                # FR-024c: back to review with its contribution kept; a new review round.
                cursor.execute(
                    """
                    UPDATE procedure_submissions
                    SET image_data=%s, mime_type=%s, procedure_image_path=%s, file_hash=%s,
                        storage_url=%s, is_copy=%s, review_round = review_round + 1,
                        status='pending',
                        ai_proposed_score=NULL, ai_feedback=NULL,  -- spec 006 FR-051
                        teacher_feedback=NULL,
                        feedback_image=NULL, feedback_image_path=NULL,
                        procedure_score=NULL, teacher_score=NULL, final_score=NULL,
                        submitted_at=CURRENT_TIMESTAMP, reviewed_at=NULL
                    WHERE id=%s
                    RETURNING id, review_round, contribution
                """,
                    (
                        bytea_value,
                        mime_type,
                        img_path,
                        file_hash,
                        storage_url,
                        is_copy,
                        existing["id"],
                    ),
                )
            else:
                cursor.execute(
                    """
                    INSERT INTO procedure_submissions
                        (student_id, item_id, item_content, image_data, mime_type,
                         procedure_image_path, file_hash, storage_url, is_copy)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id, review_round, contribution
                """,
                    (
                        student_id,
                        item_id,
                        item_content,
                        bytea_value,
                        mime_type,
                        img_path,
                        file_hash,
                        storage_url,
                        is_copy,
                    ),
                )
            row = cursor.fetchone()
            if file_hash:
                cursor.execute(
                    "INSERT INTO procedure_uploads"
                    " (student_id, item_id, file_hash, submission_id, outcome)"
                    " VALUES (%s, %s, %s, %s, %s)",
                    (student_id, item_id, file_hash, row["id"], "copy" if is_copy else "accepted"),
                )
            grading = None
            if is_copy:
                grading = self._apply_procedure_grading(
                    cursor,
                    row["id"],
                    student_id,
                    item_id,
                    row["contribution"],
                    row["review_round"],
                    0.0,
                    grade_copy,
                    None,
                    "copy",
                    None,
                )
            conn.commit()
            recorded = True
            return {"outcome": outcome, "submission_id": row["id"], "grading": grading}
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
            if not recorded:
                try:
                    self._discard_unused_procedure_file(img_path, storage_url)
                except Exception:  # the upload's own result or error stands
                    logger.warning("Procedure upload not recorded; its file was not checked")

    def _discard_unused_procedure_file(self, img_path, storage_url):
        """FR-024j, FR-024k: an upload that was not recorded leaves no file behind, on disk or in
        Storage — unless a procedure uses it: two uploads of one file for one item share its
        Storage path."""
        if not img_path and not storage_url:
            return
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT"
                " EXISTS (SELECT 1 FROM procedure_submissions WHERE procedure_image_path = %s)"
                " AS file_in_use,"
                " EXISTS (SELECT 1 FROM procedure_submissions WHERE storage_url = %s)"
                " AS object_in_use",
                (img_path, storage_url),
            )
            in_use = cursor.fetchone()
        finally:
            self.put_connection(conn)
        if img_path and not in_use["file_in_use"]:
            try:
                os.remove(img_path)
            except OSError:
                logger.warning("Procedure upload not recorded; its file could not be removed")
        if storage_url and not in_use["object_in_use"]:
            self._storage.remove_file("procedimientos", storage_url)

    @_timing
    def save_ai_proposed_score(
        self, student_id: int, item_id: str, ai_score: float, ai_feedback: str = None
    ):
        """Guarda la puntuación propuesta por la IA y actualiza el status. Spec 001 block 7:
        only a procedure waiting for review takes it — never a graded one or a copy (V1 calls
        this after every upload, a refused file or a copy included)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                UPDATE procedure_submissions
                SET ai_proposed_score = %s,
                    ai_feedback = %s,
                    status = 'PENDING_TEACHER_VALIDATION'
                WHERE student_id = %s AND item_id = %s
                  AND status IN ('pending', 'PENDING_TEACHER_VALIDATION')
                  AND COALESCE(is_copy, 0) = 0
            """,
                (ai_score, ai_feedback, student_id, item_id),
            )
            conn.commit()
        finally:
            self.put_connection(conn)

    @_timing
    def get_student_submission(self, student_id, item_id):
        """Retorna la entrega del estudiante para una pregunta, o None."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT id, status, teacher_feedback, feedback_image,
                       feedback_mime_type, submitted_at, reviewed_at,
                       procedure_score, feedback_image_path,
                       ai_proposed_score, ai_feedback, teacher_score, final_score,
                       storage_url
                FROM procedure_submissions
                WHERE student_id=%s AND item_id=%s
            """,
                (student_id, item_id),
            )
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
        finally:
            self.put_connection(conn)

    @_timing
    def get_reviewed_submission_ids(self, student_id):
        """Retorna los IDs de entregas que ya tienen retroalimentación."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT id FROM procedure_submissions
                WHERE student_id = %s AND reviewed_at IS NOT NULL
            """,
                (student_id,),
            )
            ids = {row["id"] for row in cursor.fetchall()}
            return ids
        finally:
            self.put_connection(conn)

    @_timing
    def get_student_feedback_history(self, student_id):
        """Historial completo de entregas del estudiante para el Centro de Feedback."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT ps.id, ps.item_id,
                       SUBSTR(ps.item_content, 1, 80) AS item_short,
                       ps.ai_proposed_score, ps.ai_feedback,
                       ps.final_score, ps.teacher_score,
                       ps.procedure_score,
                       ps.teacher_feedback,
                       ps.status, ps.submitted_at, ps.reviewed_at,
                       ps.procedure_image_path, ps.feedback_image_path,
                       ps.storage_url
                FROM procedure_submissions ps
                WHERE ps.student_id = %s
                ORDER BY ps.submitted_at DESC
            """,
                (student_id,),
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            self.put_connection(conn)

    @_retry_on_deadlock()
    @_timing
    def get_pending_submissions_count(self, teacher_id, group_id=None):
        """Cuenta las entregas pendientes de revisión del docente.
        Si se pasa group_id, restringe al grupo indicado.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if group_id:
                cursor.execute(
                    """
                    SELECT COUNT(*) AS cnt FROM procedure_submissions ps
                    JOIN users u ON ps.student_id = u.id
                    WHERE u.group_id = %s
                      AND ps.status IN ('pending', 'PENDING_TEACHER_VALIDATION')
                """,
                    (group_id,),
                )
            else:
                cursor.execute(
                    f"""
                    WITH {self._teacher_links_cte()}
                    SELECT COUNT(*) AS cnt FROM procedure_submissions ps
                    JOIN users u ON ps.student_id = u.id
                    LEFT JOIN items i ON i.id = ps.item_id
                    WHERE ps.status IN ('pending', 'PENDING_TEACHER_VALIDATION')
                      AND {self._procedure_reaches_teacher()}
                """,
                    (teacher_id, teacher_id),
                )
            count = cursor.fetchone()["cnt"]
            return count
        finally:
            self.put_connection(conn)

    @_retry_on_deadlock()
    @_timing
    def get_pending_submissions_for_teacher(self, teacher_id, group_id=None):
        """Retorna las entregas pendientes del docente.
        Si se pasa group_id, restringe al grupo indicado.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if group_id:
                cursor.execute(
                    """
                    SELECT ps.id, ps.student_id, COALESCE(u.display_name, u.username) AS student_name,
                           ps.item_id, ps.item_content, ps.mime_type,
                           ps.submitted_at, ps.procedure_image_path,
                           ps.status, ps.ai_proposed_score, ps.ai_feedback,
                           ps.storage_url, ps.review_round,
                           CASE WHEN ps.storage_url IS NULL THEN ps.image_data
                                ELSE NULL END AS image_data
                    FROM procedure_submissions ps
                    JOIN users u ON ps.student_id = u.id
                    WHERE u.group_id = %s
                      AND ps.status IN ('pending', 'PENDING_TEACHER_VALIDATION')
                    ORDER BY ps.submitted_at DESC
                """,
                    (group_id,),
                )
            else:
                cursor.execute(
                    f"""
                    WITH {self._teacher_links_cte()}
                    SELECT ps.id, ps.student_id, COALESCE(u.display_name, u.username) AS student_name,
                           ps.item_id, ps.item_content, ps.mime_type,
                           ps.submitted_at, ps.procedure_image_path,
                           ps.status, ps.ai_proposed_score, ps.ai_feedback,
                           ps.storage_url, ps.review_round,
                           CASE WHEN ps.storage_url IS NULL THEN ps.image_data
                                ELSE NULL END AS image_data
                    FROM procedure_submissions ps
                    JOIN users u ON ps.student_id = u.id
                    LEFT JOIN items i ON i.id = ps.item_id
                    WHERE ps.status IN ('pending', 'PENDING_TEACHER_VALIDATION')
                      AND {self._procedure_reaches_teacher()}
                    ORDER BY ps.submitted_at DESC
                """,
                    (teacher_id, teacher_id),
                )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        finally:
            self.put_connection(conn)

    @_timing
    def validate_procedure_submission(
        self,
        submission_id: int,
        teacher_score: float,
        feedback: str = "",
        teacher_id: int | None = None,
    ) -> bool:
        """Valida la calificación de un procedimiento pendiente (ronda actual) con las reglas del
        bloque 7: True solo si esta llamada la registró. Un reintento devuelve False."""
        from src.domain.elo.model import procedure_grading

        result = self.grade_procedure_transaction(
            submission_id,
            teacher_score,
            lambda contribution, rating: procedure_grading(teacher_score, contribution, rating),
            feedback=feedback,
            teacher_id=teacher_id,
        )
        return bool(result and result["created"])

    _PENDING_PROCEDURE = ("pending", "PENDING_TEACHER_VALIDATION")

    @_timing
    def grade_procedure_transaction(
        self,
        submission_id: int,
        grade: float,
        compute,
        feedback: str = "",
        teacher_id: int | None = None,
        review_round: int | None = None,
    ) -> dict | None:
        """One teacher grading of one review of a procedure (spec 001 FR-024b, FR-024d, FR-024g).

        Locks the student (users → procedure, the order answers use), and returns the grading
        already recorded for that review unchanged (`created` False) — a retry, or the second of
        two simultaneous gradings. Otherwise, if the procedure is pending in that review and the
        teacher owns the student's group (FR-023), `compute(contribution, rating_before)` — the
        domain's `procedure_grading` — gives the correction and the amount applied, and the
        rating, the grading and the procedure are written together (`created` True). None when
        there is nothing to grade; `ReviewRoundSuperseded` when a resubmission replaced the review
        (FR-024l).
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT student_id FROM procedure_submissions WHERE id = %s", (submission_id,)
            )
            found = cursor.fetchone()
            if not found:
                conn.rollback()
                return None
            student_id = found["student_id"]
            cursor.execute("SELECT id FROM users WHERE id = %s FOR UPDATE", (student_id,))
            if teacher_id is not None:
                if not self._procedure_for_teacher(cursor, submission_id, teacher_id):
                    conn.rollback()
                    return None
            cursor.execute(
                "SELECT item_id, status, review_round, contribution FROM procedure_submissions"
                " WHERE id = %s FOR UPDATE",
                (submission_id,),
            )
            row = cursor.fetchone()
            current_round = row["review_round"] if review_round is None else int(review_round)
            recorded = self._procedure_grading_rows(cursor, submission_id, current_round)
            if recorded:
                conn.rollback()
                return {**recorded[0], "created": False}
            if current_round < row["review_round"]:
                # FR-024l: a resubmission replaced the review being graded (rolled back below).
                raise ReviewRoundSuperseded(row["review_round"])
            if current_round != row["review_round"] or row["status"] not in self._PENDING_PROCEDURE:
                conn.rollback()
                return None
            grading = self._apply_procedure_grading(
                cursor,
                submission_id,
                student_id,
                row["item_id"],
                row["contribution"],
                current_round,
                grade,
                compute,
                teacher_id,
                "teacher",
                feedback,
            )
            conn.commit()
            return {**grading, "created": True}
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def _apply_procedure_grading(
        self,
        cursor,
        submission_id,
        student_id,
        item_id,
        contribution,
        review_round,
        grade,
        compute,
        grader_id,
        reason,
        feedback,
    ) -> dict:
        """Inside the caller's transaction: read the item's (course, topic) rating, let the domain
        compute, then write the rating, the grading row and the procedure (FR-024d, FR-024e).
        An unknown contribution applies nothing (FR-024h); an exercise not in the bank applies
        nothing either, and the procedure records 0, not marked as applied (FR-024m)."""
        cursor.execute("SELECT course_id, topic FROM items WHERE id = %s", (item_id,))
        item = cursor.fetchone()
        rating_before = 1000.0  # an absent row starts from 1000, as _bump_course_topic_rating
        if item:
            cursor.execute(
                "SELECT current_elo FROM student_course_topic_elo"
                " WHERE user_id = %s AND course_id = %s AND topic = %s FOR UPDATE",
                (student_id, item["course_id"], item["topic"]),
            )
            current = cursor.fetchone()
            if current:
                rating_before = float(current["current_elo"])
        known = None if contribution is None else float(contribution)
        effect = compute(known, rating_before)
        applied, contribution_after = (
            (effect.applied, effect.contribution_after) if item else (0.0, known)
        )
        if item and not effect.contribution_unknown:
            self._bump_course_topic_rating(
                cursor, student_id, item["course_id"], item["topic"], applied, "procedure"
            )
        cursor.execute(
            """
            INSERT INTO procedure_gradings
                (submission_id, review_round, grade, computed_delta, correction, applied,
                 contribution_after, grader_id, reason)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
            (
                submission_id,
                review_round,
                grade,
                effect.computed_delta,
                effect.correction,
                applied,
                contribution_after,
                grader_id,
                reason,
            ),
        )
        cursor.execute(
            """
            UPDATE procedure_submissions
            SET teacher_score = %s, final_score = %s, teacher_feedback = %s,
                elo_delta = %s, elo_applied = %s, contribution = %s,
                contribution_origin = CASE WHEN %s THEN contribution_origin ELSE 'grading' END,
                status = 'VALIDATED_BY_TEACHER', reviewed_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """,
            (
                grade,
                grade,
                feedback or None,
                # FR-024m: an exercise not in the bank records what was applied, 0.
                effect.computed_delta if item else 0.0,
                1 if item else 0,
                contribution_after,
                effect.contribution_unknown,
                submission_id,
            ),
        )
        return self._procedure_grading_rows(cursor, submission_id, review_round)[0]

    def _procedure_grading_rows(self, cursor, submission_id, review_round=None) -> list:
        query = (
            "SELECT g.submission_id, g.review_round, g.grade, g.computed_delta, g.correction,"
            " g.applied, g.contribution_after, g.grader_id, g.reason, g.created_at,"
            " COALESCE(u.display_name, u.username) AS grader_name"
            " FROM procedure_gradings g LEFT JOIN users u ON u.id = g.grader_id"
            " WHERE g.submission_id = %s"
        )
        params = [submission_id]
        if review_round is not None:
            query += " AND g.review_round = %s"
            params.append(review_round)
        cursor.execute(query + " ORDER BY g.review_round, g.id", tuple(params))
        return [
            {
                "submission_id": r["submission_id"],
                "review_round": r["review_round"],
                "grade": float(r["grade"]),
                "computed_delta": float(r["computed_delta"]),
                "correction": None if r["correction"] is None else float(r["correction"]),
                "applied": float(r["applied"]),
                "contribution_after": (
                    None if r["contribution_after"] is None else float(r["contribution_after"])
                ),
                "grader_id": r["grader_id"],
                "grader_name": r["grader_name"],
                "reason": r["reason"],
                "created_at": str(r["created_at"]) if r["created_at"] else None,
            }
            for r in cursor.fetchall()
        ]

    @_timing
    def get_procedure_gradings(self, submission_id: int, teacher_id: int | None = None):
        """Every grading of a procedure, oldest first (FR-024e, US9-AS8). With `teacher_id`,
        only for a teacher who reviews it (spec 006 FR-050): None otherwise."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            if teacher_id is not None:
                if not self._procedure_for_teacher(cursor, submission_id, teacher_id):
                    return None
            return self._procedure_grading_rows(cursor, submission_id)
        finally:
            self.put_connection(conn)

    @_timing
    def get_recent_procedure_copies_for_teacher(self, teacher_id: int, days: int = 30) -> list:
        """Procedures graded 0 automatically as copies (FR-024i) that the teacher reviews (spec
        006 FR-050), during the last `days` days. Never the student who sent the file first."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                f"""
                WITH {self._teacher_links_cte()}
                SELECT ps.id AS submission_id, ps.student_id,
                       COALESCE(u.display_name, u.username) AS student_name,
                       ps.item_id, ps.item_content, ps.reviewed_at
                FROM procedure_submissions ps
                JOIN users u ON u.id = ps.student_id
                LEFT JOIN items i ON i.id = ps.item_id
                WHERE ps.is_copy = 1 AND {self._procedure_reaches_teacher()}
                  AND ps.reviewed_at >= CURRENT_TIMESTAMP - make_interval(days => %s)
                ORDER BY ps.reviewed_at DESC
            """,
                (teacher_id, teacher_id, int(days)),
            )
            return [
                {**dict(r), "reviewed_at": str(r["reviewed_at"]) if r["reviewed_at"] else None}
                for r in cursor.fetchall()
            ]
        finally:
            self.put_connection(conn)

    @_timing
    def save_teacher_feedback(
        self,
        submission_id,
        feedback_text,
        feedback_image=None,
        feedback_mime_type=None,
        procedure_score=None,
    ):
        """Guarda la retroalimentación del docente y marca la entrega como revisada."""
        feedback_image_path = None
        if feedback_image:
            import time as _time

            ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(
                feedback_mime_type, "jpg"
            )
            os.makedirs(os.path.join("data", "uploads", "feedback"), exist_ok=True)
            fb_filename = f"feedback_{submission_id}_{int(_time.time())}.{ext}"
            feedback_image_path = os.path.join("data", "uploads", "feedback", fb_filename)
            with open(feedback_image_path, "wb") as _f:
                _f.write(feedback_image)

        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                UPDATE procedure_submissions
                SET teacher_feedback=%s, feedback_image=%s, feedback_mime_type=%s,
                    procedure_score=%s, feedback_image_path=%s,
                    status='reviewed', reviewed_at=CURRENT_TIMESTAMP
                WHERE id=%s
            """,
                (
                    feedback_text,
                    psycopg2.Binary(feedback_image) if feedback_image else None,
                    feedback_mime_type,
                    procedure_score,
                    feedback_image_path,
                    submission_id,
                ),
            )
            conn.commit()
        finally:
            self.put_connection(conn)

    def save_exam_session(
        self,
        user_id: int,
        course_id: str,
        course_name: str,
        n_questions: int,
        correct_count: int,
        score_pct: float,
        global_elo_after: float | None,
        template_id: int | None = None,
        responses: list[dict] | None = None,
    ) -> int:
        """Persiste la sesión y, si se pasan, las respuestas por pregunta en
        exam_responses (análisis del docente). `responses`: list de dicts
        {item_id, topic, is_correct}."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """INSERT INTO exam_sessions
                       (user_id, course_id, course_name, n_questions, correct_count, score_pct,
                        global_elo_after, global_elo_status, exam_template_id)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                       RETURNING id""",
                    (
                        user_id,
                        course_id,
                        course_name,
                        n_questions,
                        correct_count,
                        score_pct,
                        global_elo_after or 0,
                        "pending" if global_elo_after is None else "rated",
                        template_id,
                    ),
                )
                row = cursor.fetchone()
                session_id = row["id"]
                if responses:
                    psycopg2.extras.execute_batch(
                        cursor,
                        """INSERT INTO exam_responses
                           (session_id, template_id, user_id, item_id, topic, is_correct)
                           VALUES (%s, %s, %s, %s, %s, %s)""",
                        [
                            (
                                session_id,
                                template_id,
                                user_id,
                                r["item_id"],
                                r.get("topic"),
                                1 if r.get("is_correct") else 0,
                            )
                            for r in responses
                        ],
                    )
                conn.commit()
                return session_id
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    @_read_only
    def get_diagnostic(self, user_id: int, course_id: str) -> dict | None:
        """Devuelve el diagnóstico de un estudiante en una materia, o None."""
        import json as _json

        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT initial_elo, score_pct, result_json,
                              to_char(completed_at, 'YYYY-MM-DD HH24:MI') AS completed_at
                       FROM diagnostics WHERE user_id = %s AND course_id = %s""",
                    (user_id, course_id),
                )
                row = cursor.fetchone()
        finally:
            self.put_connection(conn)
        if not row:
            return None
        return {
            "initial_elo": row["initial_elo"],
            "score_pct": row["score_pct"],
            "result": _json.loads(row["result_json"] or "{}"),
            "completed_at": row["completed_at"],
        }

    @_read_only
    def get_completed_diagnostic_course_ids(self, user_id: int) -> list:
        """course_ids con diagnóstico completado por el estudiante."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("SELECT course_id FROM diagnostics WHERE user_id = %s", (user_id,))
                return [r["course_id"] for r in cursor.fetchall()]
        finally:
            self.put_connection(conn)

    def save_diagnostic(
        self, user_id: int, course_id: str, initial_elo: float, score_pct: float, result_json: str
    ) -> None:
        """Persiste (upsert) el diagnóstico completado de una materia."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO diagnostics
                       (user_id, course_id, initial_elo, score_pct, result_json, completed_at)
                       VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                       ON CONFLICT (user_id, course_id) DO UPDATE SET
                           initial_elo = EXCLUDED.initial_elo,
                           score_pct = EXCLUDED.score_pct,
                           result_json = EXCLUDED.result_json,
                           completed_at = CURRENT_TIMESTAMP""",
                    (user_id, course_id, initial_elo, score_pct, result_json),
                )
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    @_read_only
    def get_lesson_progress(self, user_id: int, course_id: str, node_id: str) -> dict:
        """Progreso de un nodo no evaluativo; nunca consulta ni modifica ELO."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT state, objectives_viewed, math_convention_viewed,
                              viewed_at, completed_at
                       FROM lesson_progress
                       WHERE user_id = %s AND course_id = %s AND node_id = %s""",
                    (user_id, course_id, node_id),
                )
                row = cursor.fetchone()
        finally:
            self.put_connection(conn)
        if not row:
            return {
                "state": "available",
                "objectives_viewed": False,
                "math_convention_viewed": False,
                "viewed_at": None,
                "completed_at": None,
            }
        return {
            "state": row["state"],
            "objectives_viewed": bool(row["objectives_viewed"]),
            "math_convention_viewed": bool(row["math_convention_viewed"]),
            "viewed_at": str(row["viewed_at"]) if row["viewed_at"] else None,
            "completed_at": str(row["completed_at"]) if row["completed_at"] else None,
        }

    @_read_only
    def get_lesson_states(self, user_id: int, course_id: str) -> dict[str, str]:
        """Estado guardado de cada nodo con progreso en la materia, en una sola lectura."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT node_id, state FROM lesson_progress
                       WHERE user_id = %s AND course_id = %s""",
                    (user_id, course_id),
                )
                rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return {row["node_id"]: row["state"] for row in rows}

    def record_lesson_event(self, user_id: int, course_id: str, node_id: str, event: str) -> dict:
        """Registra un hito curricular idempotente sin afectar ELO."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO lesson_progress
                       (user_id, course_id, node_id, state, objectives_viewed,
                        math_convention_viewed, viewed_at, completed_at, updated_at)
                       VALUES (
                           %s, %s, %s,
                           CASE WHEN %s = 'node_completed' THEN 'completed' ELSE 'viewed' END,
                           CASE WHEN %s = 'objectives_viewed' THEN 1 ELSE 0 END,
                           CASE WHEN %s = 'math_convention_viewed' THEN 1 ELSE 0 END,
                           CURRENT_TIMESTAMP,
                           CASE WHEN %s = 'node_completed' THEN CURRENT_TIMESTAMP ELSE NULL END,
                           CURRENT_TIMESTAMP
                       )
                       ON CONFLICT (user_id, course_id, node_id) DO UPDATE SET
                           state = CASE WHEN EXCLUDED.state = 'completed' THEN 'completed'
                                        ELSE lesson_progress.state END,
                           objectives_viewed = GREATEST(lesson_progress.objectives_viewed,
                                                       EXCLUDED.objectives_viewed),
                           math_convention_viewed = GREATEST(
                               lesson_progress.math_convention_viewed,
                               EXCLUDED.math_convention_viewed),
                           viewed_at = COALESCE(lesson_progress.viewed_at, EXCLUDED.viewed_at),
                           completed_at = COALESCE(
                               lesson_progress.completed_at, EXCLUDED.completed_at),
                           updated_at = CURRENT_TIMESTAMP""",
                    (user_id, course_id, node_id, event, event, event, event),
                )
                conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return self.get_lesson_progress(user_id, course_id, node_id)

    @_read_only
    def get_lesson_interactions(self, user_id: int, course_id: str, node_id: str) -> dict:
        """Selecciones estructuradas del nodo, indexadas por interacción."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT interaction_id, selected_option, is_expected, misconception_tag
                       FROM lesson_interactions
                       WHERE user_id = %s AND course_id = %s AND node_id = %s""",
                    (user_id, course_id, node_id),
                )
                rows = cursor.fetchall()
                return {
                    row["interaction_id"]: {
                        "interaction_id": row["interaction_id"],
                        "selected_option": row["selected_option"],
                        "is_expected": (
                            None if row["is_expected"] is None else bool(row["is_expected"])
                        ),
                        "misconception_tag": row["misconception_tag"],
                    }
                    for row in rows
                }
        finally:
            self.put_connection(conn)

    def save_lesson_interaction(
        self,
        user_id: int,
        course_id: str,
        node_id: str,
        interaction_id: str,
        selected_option: str,
        is_expected: bool | None,
        misconception_tag: str | None,
    ) -> None:
        """Guarda una opción cerrada; nunca recibe contenido de texto libre."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO lesson_interactions
                       (user_id, course_id, node_id, interaction_id, selected_option,
                        is_expected, misconception_tag, answered_at)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                       ON CONFLICT(user_id, course_id, node_id, interaction_id) DO UPDATE SET
                           selected_option = EXCLUDED.selected_option,
                           is_expected = EXCLUDED.is_expected,
                           misconception_tag = EXCLUDED.misconception_tag,
                           answered_at = CURRENT_TIMESTAMP""",
                    (
                        user_id,
                        course_id,
                        node_id,
                        interaction_id,
                        selected_option,
                        None if is_expected is None else int(is_expected),
                        misconception_tag,
                    ),
                )
                # Spec 003 L4 (FR-040): the history keeps every answer, in the same transaction.
                cursor.execute(
                    """INSERT INTO lesson_answers
                       (user_id, course_id, node_id, interaction_id, selected_option,
                        is_expected, misconception_tag)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (
                        user_id,
                        course_id,
                        node_id,
                        interaction_id,
                        selected_option,
                        None if is_expected is None else int(is_expected),
                        misconception_tag,
                    ),
                )
            conn.commit()
        finally:
            self.put_connection(conn)

    @_read_only
    def get_lesson_answers(self, user_id: int, course_id: str) -> list[dict]:
        """Spec 003 L4: every answer of the student in the course, oldest first. The chosen
        value is not returned: the teacher reads right or wrong and the tag (N11)."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT node_id, interaction_id, is_expected, misconception_tag, answered_at
                       FROM lesson_answers
                       WHERE user_id = %s AND course_id = %s
                       ORDER BY id""",
                    (user_id, course_id),
                )
                rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return [
            {
                "node_id": row["node_id"],
                "interaction_id": row["interaction_id"],
                "is_expected": None if row["is_expected"] is None else bool(row["is_expected"]),
                "misconception_tag": row["misconception_tag"],
                "answered_at": str(row["answered_at"]),
            }
            for row in rows
        ]

    def save_lesson_outcome(
        self,
        user_id: int,
        course_id: str,
        node_id: str,
        diagnostic_correct: int,
        post_correct: int,
        items: int,
        outcome: str,
    ) -> None:
        """Spec 003 L4 (FR-041): the node's post-diagnostic outcome, the latest one."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO lesson_outcomes
                       (user_id, course_id, node_id, diagnostic_correct, post_correct, items,
                        outcome, recorded_at)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                       ON CONFLICT(user_id, course_id, node_id) DO UPDATE SET
                           diagnostic_correct = EXCLUDED.diagnostic_correct,
                           post_correct = EXCLUDED.post_correct,
                           items = EXCLUDED.items,
                           outcome = EXCLUDED.outcome,
                           recorded_at = CURRENT_TIMESTAMP""",
                    (user_id, course_id, node_id, diagnostic_correct, post_correct, items, outcome),
                )
            conn.commit()
        finally:
            self.put_connection(conn)

    @_read_only
    def get_lesson_outcomes(self, user_id: int, course_id: str) -> dict:
        """Spec 003 L4: each node's stored post-diagnostic outcome, by node."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT node_id, diagnostic_correct, post_correct, items, outcome
                       FROM lesson_outcomes WHERE user_id = %s AND course_id = %s""",
                    (user_id, course_id),
                )
                rows = cursor.fetchall()
        finally:
            self.put_connection(conn)
        return {
            row["node_id"]: {
                "diagnostic_correct": row["diagnostic_correct"],
                "post_correct": row["post_correct"],
                "items": row["items"],
                "outcome": row["outcome"],
            }
            for row in rows
        }

    def set_topic_rating_baseline(
        self, user_id: int, course_id: str, topic: str, elo: float, rd: float = 350.0
    ) -> None:
        """Diagnostic writer: the starting rating of one (course, topic) (FR-020, FR-029).

        No attempt is created. The caller skips topics already practised (FR-021).
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                self._set_course_topic_rating(
                    cursor, user_id, course_id, topic, elo, rd, "diagnostic"
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def create_active_exam_session(
        self,
        session_id: str,
        user_id: int,
        course_id: str,
        template_id: int | None,
        item_ids: list[str],
        expires_at: str,
        open_question_ids: list[int] | None = None,
    ) -> None:
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO active_exam_sessions
                       (id, user_id, course_id, exam_template_id, item_ids, expires_at,
                        open_question_ids)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (
                        session_id,
                        user_id,
                        course_id,
                        template_id,
                        json.dumps(item_ids),
                        expires_at,
                        None if open_question_ids is None else json.dumps(open_question_ids),
                    ),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def has_submitted_template(self, user_id: int, template_id: int) -> bool:
        """Spec 006 FR-021: whether the student already submitted this template."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT 1 AS found FROM exam_sessions"
                " WHERE user_id = %s AND exam_template_id = %s LIMIT 1",
                (user_id, template_id),
            )
            return cursor.fetchone() is not None
        finally:
            self.put_connection(conn)

    def set_template_rules(
        self,
        template_id: int,
        max_attempts: int,
        practice: bool,
        open_weight: int,
        draw_count: int,
        quota: int = 0,
        tie_rule: str = "all",
        previous_template_id: int | None = None,
    ) -> None:
        """Spec 006 IN (FR-068, FR-071, FR-072): stores a template's rules, replacing any; CL
        (FR-096): with how its classification is settled."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO exam_template_rules (template_id, max_attempts, practice,"
                    " open_weight, draw_count, quota, tie_rule, previous_template_id)"
                    " VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
                    " ON CONFLICT (template_id) DO UPDATE SET"
                    " max_attempts = EXCLUDED.max_attempts, practice = EXCLUDED.practice,"
                    " open_weight = EXCLUDED.open_weight, draw_count = EXCLUDED.draw_count,"
                    " quota = EXCLUDED.quota, tie_rule = EXCLUDED.tie_rule,"
                    " previous_template_id = EXCLUDED.previous_template_id",
                    (
                        template_id,
                        max_attempts,
                        1 if practice else 0,
                        open_weight,
                        draw_count,
                        quota,
                        tie_rule,
                        previous_template_id,
                    ),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_template_rules(self, template_id: int) -> dict | None:
        """Spec 006 IN: a template's stored rules, or None when it never set them."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT max_attempts, practice, open_weight, draw_count, quota, tie_rule,"
                    " previous_template_id FROM exam_template_rules WHERE template_id = %s",
                    (template_id,),
                )
                r = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        if r is None:
            return None
        return {
            "max_attempts": r["max_attempts"],
            "practice": bool(r["practice"]),
            "open_weight": r["open_weight"],
            "draw_count": r["draw_count"],
            "quota": r["quota"],
            "tie_rule": r["tie_rule"],
            "previous_template_id": r["previous_template_id"],
        }

    def list_template_seen(self, user_id: int, template_id: int) -> dict:
        """Spec 006 SO (FR-076): what a student has already been given of a template — the items
        and open questions of their sessions, and of their submissions."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT item_ids, open_question_ids FROM active_exam_sessions"
                    " WHERE user_id = %s AND exam_template_id = %s",
                    (user_id, template_id),
                )
                sessions = cursor.fetchall()
                cursor.execute(
                    "SELECT DISTINCT item_id FROM exam_responses"
                    " WHERE user_id = %s AND template_id = %s",
                    (user_id, template_id),
                )
                answered = cursor.fetchall()
                cursor.execute(
                    "SELECT DISTINCT question_id FROM exam_open_answers"
                    " WHERE user_id = %s AND template_id = %s",
                    (user_id, template_id),
                )
                opened = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        items = {r["item_id"] for r in answered}
        questions = {int(r["question_id"]) for r in opened}
        for r in sessions:
            items.update(json.loads(r["item_ids"] or "[]"))
            questions.update(int(q) for q in json.loads(r["open_question_ids"] or "[]"))
        return {"item_ids": sorted(items), "open_question_ids": sorted(questions)}

    def count_template_attempts(self, user_id: int, template_id: int) -> int:
        """Spec 006 IN (FR-069; FR-026): the attempts of a template a student used — each
        submission, and each session never submitted whose time ran out."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT (SELECT COUNT(*) FROM exam_sessions"
                    "        WHERE user_id = %s AND exam_template_id = %s) AS submitted,"
                    "       (SELECT COUNT(*) FROM active_exam_sessions"
                    "        WHERE user_id = %s AND exam_template_id = %s"
                    "          AND submitted_at IS NULL AND expires_at < CURRENT_TIMESTAMP"
                    "          AND paper_by IS NULL) AS expired",
                    (user_id, template_id, user_id, template_id),
                )
                r = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        return int(r["submitted"]) + int(r["expired"])

    def expire_stale_exam_sessions(self, max_age_hours: int = 24) -> int:
        """Spec 006 FR-023: deletes the active sessions `max_age_hours` past their deadline,
        submitted or not (a submitted one is already in `exam_sessions`), except a template's
        session never submitted, which records that the attempt was used (FR-027)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "DELETE FROM active_exam_sessions"
                " WHERE expires_at < CURRENT_TIMESTAMP - %s * INTERVAL '1 hour'"
                " AND NOT (exam_template_id IS NOT NULL AND submitted_at IS NULL)",
                (max_age_hours,),
            )
            deleted = cursor.rowcount
            conn.commit()
            return deleted
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    # ── Spec 006 AB: the open question (FR-060 … FR-067) ─────────────────────────

    def set_template_open_questions(self, template_id: int, questions: list[dict]) -> None:
        """FR-060: replaces a template's open questions, in the order given."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM exam_open_questions WHERE template_id = %s", (template_id,)
                )
                psycopg2.extras.execute_batch(
                    cursor,
                    "INSERT INTO exam_open_questions (template_id, position, kind, statement,"
                    " accepted_answers, reference_solution) VALUES (%s, %s, %s, %s, %s, %s)",
                    [
                        (
                            template_id,
                            n,
                            q["kind"],
                            q["statement"],
                            json.dumps(q.get("accepted_answers") or []),
                            q.get("reference_solution") or "",
                        )
                        for n, q in enumerate(questions)
                    ],
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_template_open_questions(self, template_id: int) -> list[dict]:
        """FR-060, FR-061: a template's open questions in the teacher's order."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT id, position, kind, statement, accepted_answers, reference_solution"
                    " FROM exam_open_questions WHERE template_id = %s ORDER BY position, id",
                    (template_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "id": r["id"],
                "position": r["position"],
                "kind": r["kind"],
                "statement": r["statement"],
                "accepted_answers": json.loads(r["accepted_answers"] or "[]"),
                "reference_solution": r["reference_solution"],
            }
            for r in rows
        ]

    def save_open_photo(
        self,
        session_id: str,
        template_id: int,
        question_id: int,
        user_id: int,
        image_data: bytes,
        mime_type: str,
        file_hash: str,
    ) -> None:
        """FR-063: a procedure's photo, uploaded to Storage by its relative path, with the bytes
        in the row only when the upload fails (R9); a new one replaces the last."""
        ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(mime_type, "bin")
        path = f"exams/{safe_path_component(session_id)}/{int(question_id)}/{file_hash}.{ext}"
        storage_url = self._storage.upload_file("procedimientos", path, image_data, mime_type)
        fallback = None if storage_url else psycopg2.Binary(image_data)
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """INSERT INTO exam_open_answers
                       (session_id, template_id, question_id, user_id, mime_type, file_hash,
                        storage_url, image_data)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                       ON CONFLICT (session_id, question_id) DO UPDATE SET
                         mime_type = EXCLUDED.mime_type, file_hash = EXCLUDED.file_hash,
                         storage_url = EXCLUDED.storage_url, image_data = EXCLUDED.image_data""",
                    (
                        session_id,
                        template_id,
                        question_id,
                        user_id,
                        mime_type,
                        file_hash,
                        storage_url,
                        fallback,
                    ),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def save_exam_answer(self, session_id: str, item_id: str, selected_option: str | None) -> None:
        """Spec 006 GU (FR-078): the option marked for an item of a session — kept, replaced, or
        cleared with None."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                if selected_option is None:
                    cursor.execute(
                        "DELETE FROM exam_saved_answers WHERE session_id = %s AND item_id = %s",
                        (session_id, item_id),
                    )
                else:
                    cursor.execute(
                        "INSERT INTO exam_saved_answers (session_id, item_id, selected_option)"
                        " VALUES (%s, %s, %s) ON CONFLICT (session_id, item_id) DO UPDATE SET"
                        " selected_option = EXCLUDED.selected_option,"
                        " saved_at = CURRENT_TIMESTAMP",
                        (session_id, item_id, selected_option),
                    )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def save_exam_open_text(self, session_id: str, question_id: int, text: str) -> None:
        """Spec 006 GU (FR-079): the text typed for a short open question of a session."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO exam_saved_open_texts (session_id, question_id, answer_text)"
                    " VALUES (%s, %s, %s) ON CONFLICT (session_id, question_id) DO UPDATE SET"
                    " answer_text = EXCLUDED.answer_text, saved_at = CURRENT_TIMESTAMP",
                    (session_id, question_id, text),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_saved_exam_answers(self, session_id: str) -> dict:
        """Spec 006 GU (FR-080): a session's saved answers — option per item, text per short open
        question."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT item_id, selected_option FROM exam_saved_answers"
                    " WHERE session_id = %s",
                    (session_id,),
                )
                options = cursor.fetchall()
                cursor.execute(
                    "SELECT question_id, answer_text FROM exam_saved_open_texts"
                    " WHERE session_id = %s",
                    (session_id,),
                )
                texts = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return {
            "items": {r["item_id"]: r["selected_option"] for r in options},
            "open": {int(r["question_id"]): r["answer_text"] for r in texts},
        }

    def ensure_open_answer_codes(
        self, session_id: str, template_id: int, user_id: int, question_ids: list[int]
    ) -> dict[int, int]:
        """Spec 006 CO (FR-082): the answer row of each of a session's procedure questions, made
        at the start if missing, so its code exists before the photo; question id → answer id."""
        if not question_ids:
            return {}
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.executemany(
                    "INSERT INTO exam_open_answers (session_id, template_id, question_id, user_id)"
                    " VALUES (%s, %s, %s, %s) ON CONFLICT (session_id, question_id) DO NOTHING",
                    [(session_id, template_id, q, user_id) for q in question_ids],
                )
                cursor.execute(
                    "SELECT question_id, id FROM exam_open_answers"
                    " WHERE session_id = %s AND question_id = ANY(%s)",
                    (session_id, list(question_ids)),
                )
                rows = cursor.fetchall()
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return {int(r["question_id"]): int(r["id"]) for r in rows}

    def get_session_open_photos(self, session_id: str) -> list[int]:
        """FR-061: the procedure questions of a session that already have a photo."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT question_id FROM exam_open_answers WHERE session_id = %s"
                    " AND (image_data IS NOT NULL OR storage_url IS NOT NULL)",
                    (session_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [r["question_id"] for r in rows]

    def get_session_open_answers(self, session_id: str) -> list[dict]:
        """FR-064: a session's submitted procedure answers with their question and photo, for the
        AI's proposal; a stored photo is read back from Storage (R9)."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT a.id, a.question_id, a.ai_status, a.mime_type, a.image_data,"
                    " a.storage_url, q.statement, q.reference_solution FROM exam_open_answers a"
                    " JOIN exam_open_questions q ON q.id = a.question_id"
                    " WHERE a.session_id = %s AND q.kind = 'procedure'"
                    " AND a.submitted_at IS NOT NULL ORDER BY q.position, a.id",
                    (session_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        answers = []
        for r in rows:
            image = bytes(r["image_data"]) if r["image_data"] is not None else None
            if image is None and r["storage_url"]:
                image = self._storage.get_file("procedimientos", r["storage_url"])
            answers.append(
                {
                    "id": r["id"],
                    "question_id": r["question_id"],
                    "ai_status": r["ai_status"],
                    "mime_type": r["mime_type"],
                    "image": image,
                    "statement": r["statement"],
                    "reference_solution": r["reference_solution"],
                }
            )
        return answers

    _OPEN_ANSWER_COLUMNS = (
        "a.id, a.question_id, q.position, q.kind, q.statement, q.accepted_answers,"
        " q.reference_solution, a.user_id, a.answer_text, a.auto_correct, a.ai_status,"
        " a.ai_levels, a.ai_feedback, a.teacher_levels, a.verified_by, a.verified_at,"
        " (a.image_data IS NOT NULL OR a.storage_url IS NOT NULL) AS has_photo, a.submitted_at,"
        " a.session_id, a.file_hash"
    )

    def list_template_open_answers(self, template_id: int) -> list[dict]:
        """FR-065, FR-067: a template's submitted open answers with their question, the AI's
        proposal and the teacher's grade, in question order."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    f"SELECT {self._OPEN_ANSWER_COLUMNS}"
                    " FROM exam_open_answers a JOIN exam_open_questions q ON q.id = a.question_id"
                    " WHERE a.template_id = %s AND a.submitted_at IS NOT NULL"
                    " ORDER BY a.user_id, q.position, a.id",
                    (template_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [self._open_answer_row(r) for r in rows]

    def list_student_open_answers(self, user_id: int) -> list[dict]:
        """FR-066: a student's own submitted open answers, with their template's title."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    f"SELECT {self._OPEN_ANSWER_COLUMNS}, a.template_id, t.title"
                    " FROM exam_open_answers a JOIN exam_open_questions q ON q.id = a.question_id"
                    " JOIN exam_templates t ON t.id = a.template_id"
                    " WHERE a.user_id = %s AND a.submitted_at IS NOT NULL"
                    " ORDER BY a.submitted_at DESC, a.template_id, q.position",
                    (user_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                **self._open_answer_row(r),
                "template_id": r["template_id"],
                "template_title": r["title"],
            }
            for r in rows
        ]

    @staticmethod
    def _open_answer_row(r) -> dict:
        return {
            "id": r["id"],
            "question_id": r["question_id"],
            "position": r["position"],
            "kind": r["kind"],
            "statement": r["statement"],
            "accepted_answers": json.loads(r["accepted_answers"] or "[]"),
            "reference_solution": r["reference_solution"],
            "user_id": r["user_id"],
            "answer_text": r["answer_text"],
            "auto_correct": None if r["auto_correct"] is None else bool(r["auto_correct"]),
            "ai_status": r["ai_status"],
            "ai_levels": json.loads(r["ai_levels"]) if r["ai_levels"] else None,
            "ai_feedback": r["ai_feedback"],
            "teacher_grade": json.loads(r["teacher_levels"]) if r["teacher_levels"] else None,
            "verified_by": r["verified_by"],
            "verified_at": None if r["verified_at"] is None else str(r["verified_at"]),
            "has_photo": bool(r["has_photo"]),
            "submitted_at": None if r["submitted_at"] is None else str(r["submitted_at"]),
            "session_id": r["session_id"],
            "file_hash": r["file_hash"],
        }

    def get_open_answer(self, answer_id: int) -> dict | None:
        """FR-065, FR-066: one submitted open answer, its template and kind."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT a.id, a.template_id, q.kind, a.auto_correct, a.ai_status,"
                    " a.teacher_levels, a.user_id FROM exam_open_answers a"
                    " JOIN exam_open_questions q ON q.id = a.question_id"
                    " WHERE a.id = %s AND a.submitted_at IS NOT NULL",
                    (answer_id,),
                )
                r = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        if not r:
            return None
        return {
            "id": r["id"],
            "template_id": r["template_id"],
            "kind": r["kind"],
            "auto_correct": None if r["auto_correct"] is None else bool(r["auto_correct"]),
            "ai_status": r["ai_status"],
            "teacher_grade": json.loads(r["teacher_levels"]) if r["teacher_levels"] else None,
            "user_id": r["user_id"],
        }

    def get_open_answer_photo(self, answer_id: int) -> tuple[bytes, str] | None:
        """FR-065: a procedure's photo and its type, for the template's teacher; read back from
        Storage by its relative path, or from the row (R9)."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT image_data, storage_url, mime_type FROM exam_open_answers"
                    " WHERE id = %s",
                    (answer_id,),
                )
                r = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        if not r:
            return None
        data = bytes(r["image_data"]) if r["image_data"] is not None else None
        if data is None and r["storage_url"]:
            data = self._storage.get_file("procedimientos", r["storage_url"])
        if data is None:
            return None
        return data, r["mime_type"] or "image/jpeg"

    def grade_open_answer(
        self,
        answer_id: int,
        teacher_id: int,
        grade_before: dict | None,
        grade_after: dict,
        reason: str,
    ) -> None:
        """FR-066: the teacher's grade and its record — who, when, before, after, reason — in one
        transaction."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO exam_open_grade_changes"
                    " (answer_id, changed_by, grade_before, grade_after, reason)"
                    " VALUES (%s, %s, %s, %s, %s)",
                    (
                        answer_id,
                        teacher_id,
                        json.dumps(grade_before) if grade_before is not None else None,
                        json.dumps(grade_after),
                        reason,
                    ),
                )
                cursor.execute(
                    "UPDATE exam_open_answers SET teacher_levels = %s, verified_by = %s,"
                    " verified_at = CURRENT_TIMESTAMP WHERE id = %s",
                    (json.dumps(grade_after), teacher_id, answer_id),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def list_open_grade_changes(self, answer_ids: list[int]) -> list[dict]:
        """FR-066: the record of manual grades of these answers, oldest first."""
        if not answer_ids:
            return []
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT answer_id, changed_by, changed_at, grade_before, grade_after, reason"
                    " FROM exam_open_grade_changes WHERE answer_id = ANY(%s) ORDER BY id",
                    (list(answer_ids),),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "answer_id": r["answer_id"],
                "changed_by": r["changed_by"],
                "changed_at": str(r["changed_at"]),
                "grade_before": json.loads(r["grade_before"]) if r["grade_before"] else None,
                "grade_after": json.loads(r["grade_after"]),
                "reason": r["reason"],
            }
            for r in rows
        ]

    def set_open_answer_proposal(
        self, answer_id: int, status: str, levels: dict | None, feedback: str | None
    ) -> None:
        """FR-063: records the AI's proposal (or why there is none) for one answer."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE exam_open_answers SET ai_status = %s, ai_levels = %s,"
                    " ai_feedback = %s, ai_at = CURRENT_TIMESTAMP WHERE id = %s",
                    (
                        status,
                        json.dumps(levels) if levels is not None else None,
                        feedback,
                        answer_id,
                    ),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def list_template_live_sessions(self, template_id: int) -> list[dict]:
        """Spec 006 TB (FR-107): every session of a template still kept — its student, items,
        whether it was submitted and whether its time is over — with the options saved in it
        (GU), for the final's board."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT id, user_id, item_ids, submitted_at IS NOT NULL AS submitted,"
                    " expires_at < CURRENT_TIMESTAMP AS expired, paper_by IS NOT NULL AS paper"
                    " FROM active_exam_sessions"
                    " WHERE exam_template_id = %s ORDER BY started_at, id",
                    (template_id,),
                )
                sessions = cursor.fetchall()
                cursor.execute(
                    "SELECT s.session_id, s.item_id, s.selected_option"
                    " FROM exam_saved_answers s"
                    " JOIN active_exam_sessions a ON a.id = s.session_id"
                    " WHERE a.exam_template_id = %s",
                    (template_id,),
                )
                saved = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        options: dict = {}
        for r in saved:
            options.setdefault(r["session_id"], {})[r["item_id"]] = r["selected_option"]
        return [
            {
                "session_id": r["id"],
                "user_id": r["user_id"],
                "item_ids": json.loads(r["item_ids"]),
                "submitted": bool(r["submitted"]),
                "expired": bool(r["expired"]),
                "paper": bool(r["paper"]),  # spec 006 PA
                "saved": options.get(r["id"], {}),
            }
            for r in sessions
        ]

    def list_ran_out_template_sessions(
        self, template_id: int | None = None, user_id: int | None = None
    ) -> list[dict]:
        """Spec 006 GS (FR-089): the template sessions never submitted whose stored deadline (the
        submission grace included) is over — of one template, of one student, or all — with what
        their submission needs."""
        where, params = [], []
        if template_id is not None:
            where.append(" AND exam_template_id = %s")
            params.append(template_id)
        if user_id is not None:
            where.append(" AND user_id = %s")
            params.append(user_id)
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT id, user_id, exam_template_id, course_id, item_ids, open_question_ids"
                    " FROM active_exam_sessions WHERE exam_template_id IS NOT NULL"
                    " AND submitted_at IS NULL AND expires_at < CURRENT_TIMESTAMP"
                    " AND paper_by IS NULL"  # spec 006 PA: a sheet waits for capture
                    + "".join(where)
                    + " ORDER BY started_at, id",
                    tuple(params),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "id": r["id"],
                "user_id": r["user_id"],
                "template_id": r["exam_template_id"],
                "course_id": r["course_id"],
                "item_ids": json.loads(r["item_ids"]),
                "open_question_ids": (
                    json.loads(r["open_question_ids"]) if r["open_question_ids"] else None
                ),
            }
            for r in rows
        ]

    def get_open_template_session(
        self, user_id: int, template_id: int, course_id: str
    ) -> dict | None:
        """Spec 006 FR-025, FR-026: the student's latest session of this template in this
        course that was never submitted, whether or not its time ran out; None if there is none
        (spec 006 IN: with several attempts, an earlier one that ran out stays behind it)."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT id, item_ids, expires_at, open_question_ids, paper_by
                       FROM active_exam_sessions
                       WHERE user_id = %s AND exam_template_id = %s AND course_id = %s
                         AND submitted_at IS NULL
                       ORDER BY started_at DESC, id DESC LIMIT 1""",
                    (user_id, template_id, course_id),
                )
                row = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        if not row:
            return None
        return {
            "id": row["id"],
            "item_ids": json.loads(row["item_ids"]),
            "expires_at": str(row["expires_at"]),
            "open_question_ids": (
                json.loads(row["open_question_ids"]) if row["open_question_ids"] else None
            ),
            "paper": row["paper_by"] is not None,  # spec 006 PA
        }

    def get_active_exam_session(self, session_id: str, user_id: int) -> dict | None:
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT id, course_id, exam_template_id, item_ids, expires_at,
                              submitted_at, result_json, open_question_ids, paper_by
                       FROM active_exam_sessions WHERE id=%s AND user_id=%s""",
                    (session_id, user_id),
                )
                row = cursor.fetchone()
                if not row:
                    return None
                return {
                    "id": row["id"],
                    "course_id": row["course_id"],
                    "template_id": row["exam_template_id"],
                    "item_ids": json.loads(row["item_ids"]),
                    "expires_at": str(row["expires_at"]),
                    "submitted_at": row["submitted_at"],
                    "result": json.loads(row["result_json"]) if row["result_json"] else None,
                    "open_question_ids": (
                        json.loads(row["open_question_ids"]) if row["open_question_ids"] else None
                    ),
                    "paper": row["paper_by"] is not None,  # spec 006 PA
                }
        finally:
            self.put_connection(conn)

    def complete_active_exam_session(
        self,
        session_id: str,
        user_id: int,
        course_name: str,
        result: dict,
        responses: list[dict],
        open_answers: list[dict] | None = None,
        allow_expired: bool = False,
        paper_capture: dict | None = None,
    ) -> bool:
        """Records a session's submission. Spec 006 GS (FR-089): `allow_expired` records one
        whose time ran out unsubmitted, graded from its saved answers. Spec 006 PA (FR-120):
        `paper_capture` (`{"by", "after"}`) records a sheet captured from paper, marked so, with
        its capture logged in the same transaction."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """UPDATE active_exam_sessions
                       SET submitted_at=CURRENT_TIMESTAMP, result_json=%s
                       WHERE id=%s AND user_id=%s AND submitted_at IS NULL
                         AND (%s OR expires_at >= CURRENT_TIMESTAMP)
                       RETURNING course_id, exam_template_id""",
                    (json.dumps(result), session_id, user_id, allow_expired),
                )
                run = cursor.fetchone()
                if not run:
                    conn.rollback()
                    return False
                cursor.execute(
                    """INSERT INTO exam_sessions
                       (user_id, course_id, course_name, n_questions, correct_count, score_pct,
                        global_elo_after, global_elo_status, exam_template_id, active_session_id,
                        ran_out, paper)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
                    (
                        user_id,
                        run["course_id"],
                        course_name,
                        result["total_questions"],
                        result["correct_count"],
                        result["score_pct"],
                        # Pending: the column stays NOT NULL (AGENTS R8); the status says pending.
                        result["global_elo_after"] or 0,
                        "pending" if result["global_elo_after"] is None else "rated",
                        run["exam_template_id"],
                        session_id,
                        1 if result.get("ran_out") else 0,
                        1 if paper_capture else 0,
                    ),
                )
                history_id = cursor.fetchone()["id"]
                if paper_capture:
                    cursor.execute(
                        "INSERT INTO exam_paper_captures (session_id, template_id, user_id,"
                        " captured_by, kind, after_json) VALUES (%s, %s, %s, %s, 'capture', %s)",
                        (
                            session_id,
                            run["exam_template_id"],
                            user_id,
                            paper_capture["by"],
                            json.dumps(paper_capture["after"]),
                        ),
                    )
                if responses:
                    psycopg2.extras.execute_batch(
                        cursor,
                        """INSERT INTO exam_responses
                           (session_id, template_id, user_id, item_id, topic, is_correct,
                            selected_option)
                           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                        [
                            (
                                history_id,
                                run["exam_template_id"],
                                user_id,
                                r["item_id"],
                                r.get("topic"),
                                1 if r.get("is_correct") else 0,
                                r.get("selected_option"),
                            )
                            for r in responses
                        ],
                    )
                if open_answers:
                    # Spec 006 FR-062: the typed answers, in the transaction that records the
                    # session.
                    psycopg2.extras.execute_batch(
                        cursor,
                        """INSERT INTO exam_open_answers
                           (session_id, template_id, question_id, user_id, answer_text,
                            auto_correct, ai_status, ai_levels, submitted_at)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                           ON CONFLICT (session_id, question_id) DO UPDATE SET
                             answer_text = EXCLUDED.answer_text,
                             auto_correct = EXCLUDED.auto_correct,
                             ai_status = EXCLUDED.ai_status, ai_levels = EXCLUDED.ai_levels,
                             submitted_at = CURRENT_TIMESTAMP""",
                        [
                            (
                                session_id,
                                run["exam_template_id"],
                                a["question_id"],
                                user_id,
                                a["text"],
                                a.get("auto_correct"),
                                a["ai_status"],
                                a.get("ai_levels"),
                            )
                            for a in open_answers
                        ],
                    )
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    # ── Spec 006 PA: a finalist's sheet on paper (FR-117 … FR-122) ──────────────────────────
    def mark_paper_sheet(self, session_id: str, teacher_id: int, expires_at: str) -> bool:
        """FR-117: turns a session never submitted into a sheet on paper, printed by `teacher_id`.
        A sheet has no clock: its deadline moves to `expires_at` (far ahead), so no sweep grades,
        counts or deletes it while it waits for its capture. False if it was already a sheet or
        was submitted."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE active_exam_sessions SET paper_by = %s, paper_at = CURRENT_TIMESTAMP,"
                    " expires_at = %s WHERE id = %s AND submitted_at IS NULL AND paper_by IS NULL",
                    (teacher_id, expires_at, session_id),
                )
                changed = cursor.rowcount
            conn.commit()
            return changed == 1
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    @staticmethod
    def _paper_sheet_row(r) -> dict:
        return {
            "id": r["id"],
            "user_id": r["user_id"],
            "course_id": r["course_id"],
            "template_id": r["exam_template_id"],
            "item_ids": json.loads(r["item_ids"]),
            "open_question_ids": (
                json.loads(r["open_question_ids"]) if r["open_question_ids"] else None
            ),
            "paper_by": r["paper_by"],
            "paper_at": str(r["paper_at"])[:19] if r["paper_at"] else None,
            "submitted": r["submitted_at"] is not None,
            "result": json.loads(r["result_json"]) if r["result_json"] else None,
        }

    _PAPER_SHEET_COLUMNS = (
        "SELECT id, user_id, course_id, exam_template_id, item_ids, open_question_ids, paper_by,"
        " paper_at, submitted_at, result_json FROM active_exam_sessions"
    )

    def list_template_paper_sheets(self, template_id: int) -> list[dict]:
        """FR-117, FR-119: a template's sheets on paper, captured or waiting."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    self._PAPER_SHEET_COLUMNS
                    + " WHERE exam_template_id = %s AND paper_by IS NOT NULL"
                    " ORDER BY paper_at, id",
                    (template_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [self._paper_sheet_row(r) for r in rows]

    def get_paper_sheet(self, session_id: str) -> dict | None:
        """FR-118, FR-120: one sheet on paper; None if the session is not one."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    self._PAPER_SHEET_COLUMNS + " WHERE id = %s AND paper_by IS NOT NULL",
                    (session_id,),
                )
                row = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        return self._paper_sheet_row(row) if row else None

    def get_paper_capture(self, session_id: str) -> dict:
        """FR-121: what a captured sheet holds now — the option per item and the text per open
        answer — for its correction."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT er.item_id, er.selected_option FROM exam_responses er"
                    " JOIN exam_sessions es ON es.id = er.session_id"
                    " WHERE es.active_session_id = %s ORDER BY er.id",
                    (session_id,),
                )
                items = cursor.fetchall()
                cursor.execute(
                    "SELECT question_id, answer_text FROM exam_open_answers"
                    " WHERE session_id = %s AND submitted_at IS NOT NULL",
                    (session_id,),
                )
                texts = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return {
            "items": {r["item_id"]: r["selected_option"] for r in items},
            "open": {int(r["question_id"]): r["answer_text"] or "" for r in texts},
        }

    def correct_paper_capture(
        self,
        session_id: str,
        corrected_by: int,
        reason: str,
        result: dict,
        responses: list[dict],
        short_answers: list[dict],
        before: dict,
        after: dict,
    ) -> bool:
        """FR-121: corrects a captured sheet in one transaction — each item's option and whether
        it is right, each short answer's text and grade, the submission's counts — and logs the
        correction with who, why, before and after. False if the sheet was not captured."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT id, exam_template_id, user_id FROM exam_sessions"
                    " WHERE active_session_id = %s AND paper = 1 FOR UPDATE",
                    (session_id,),
                )
                row = cursor.fetchone()
                if not row:
                    conn.rollback()
                    return False
                history_id = row["id"]
                cursor.execute(
                    "UPDATE exam_sessions SET n_questions = %s, correct_count = %s,"
                    " score_pct = %s WHERE id = %s",
                    (
                        result["total_questions"],
                        result["correct_count"],
                        result["score_pct"],
                        history_id,
                    ),
                )
                psycopg2.extras.execute_batch(
                    cursor,
                    "UPDATE exam_responses SET selected_option = %s, is_correct = %s"
                    " WHERE session_id = %s AND item_id = %s",
                    [
                        (
                            r.get("selected_option"),
                            1 if r.get("is_correct") else 0,
                            history_id,
                            r["item_id"],
                        )
                        for r in responses
                    ],
                )
                psycopg2.extras.execute_batch(
                    cursor,
                    "UPDATE exam_open_answers SET answer_text = %s, auto_correct = %s"
                    " WHERE session_id = %s AND question_id = %s",
                    [
                        (a["text"], a.get("auto_correct"), session_id, a["question_id"])
                        for a in short_answers
                    ],
                )
                cursor.execute(
                    "UPDATE active_exam_sessions SET result_json = %s WHERE id = %s",
                    (json.dumps(result), session_id),
                )
                cursor.execute(
                    "INSERT INTO exam_paper_captures (session_id, template_id, user_id,"
                    " captured_by, kind, reason, before_json, after_json)"
                    " VALUES (%s, %s, %s, %s, 'correction', %s, %s, %s)",
                    (
                        session_id,
                        row["exam_template_id"],
                        row["user_id"],
                        corrected_by,
                        reason,
                        json.dumps(before),
                        json.dumps(after),
                    ),
                )
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def list_paper_captures(self, template_id: int) -> list[dict]:
        """FR-120, FR-121: every capture and correction of a template's sheets, in order."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT session_id, user_id, captured_by, kind, reason, before_json,"
                    " after_json, created_at FROM exam_paper_captures"
                    " WHERE template_id = %s ORDER BY id",
                    (template_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "session_id": r["session_id"],
                "user_id": r["user_id"],
                "captured_by": r["captured_by"],
                "kind": r["kind"],
                "reason": r["reason"],
                "before": json.loads(r["before_json"]) if r["before_json"] else None,
                "after": json.loads(r["after_json"]),
                "created_at": str(r["created_at"])[:19],
            }
            for r in rows
        ]

    def get_answer_by_request_id(self, user_id: int, request_id: str) -> dict | None:
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT item_id, is_correct, elo_before, elo_after, rating_deviation, "
                "request_fingerprint, elo_valid FROM attempts WHERE user_id=%s AND request_id=%s",
                (user_id, request_id),
            )
            row = cursor.fetchone()
            return {**row, "elo_valid": bool(row["elo_valid"])} if row else None
        finally:
            self.put_connection(conn)

    def has_practice_attempts(self, user_id: int, course_id: str, topic: str) -> bool:
        """Whether the student answered items of this course and topic (FR-021)."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM attempts a JOIN items i ON i.id = a.item_id"
                    " WHERE a.user_id = %s AND i.course_id = %s AND i.topic = %s LIMIT 1",
                    (user_id, course_id, topic),
                )
                return cursor.fetchone() is not None
        finally:
            self.put_connection(conn)

    def get_exam_template_responses(self, template_id: int) -> list[dict]:
        """Spec 006 FR-033: every stored answer to a template, with its submission; the domain
        keeps the teacher's students and each one's first submission."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """SELECT er.session_id, es.active_session_id AS attempt_id, er.user_id,
                          es.created_at AS submitted_at,
                          er.item_id, er.topic, COALESCE(i.content, er.item_id) AS content,
                          er.is_correct, er.selected_option, es.ran_out, es.paper
                   FROM exam_responses er
                   JOIN exam_sessions es ON es.id = er.session_id
                   LEFT JOIN items i ON i.id = er.item_id
                   WHERE er.template_id = %s
                   ORDER BY er.session_id, er.id""",
                (template_id,),
            )
            rows = []
            for row in cursor.fetchall():
                r = dict(row)
                r["submitted_at"] = str(r["submitted_at"])[:19]
                rows.append(r)
            return rows
        finally:
            self.put_connection(conn)

    def template_has_sessions(self, template_id: int) -> bool:
        """Spec 006 FR-031: whether any student has started this template."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                "SELECT 1 AS found FROM active_exam_sessions WHERE exam_template_id = %s"
                " UNION SELECT 1 FROM exam_sessions WHERE exam_template_id = %s LIMIT 1",
                (template_id, template_id),
            )
            return cursor.fetchone() is not None
        finally:
            self.put_connection(conn)

    def get_exam_history(self, user_id: int, limit: int = 20) -> list[dict]:
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT id, course_id, course_name, n_questions, correct_count,
                              score_pct,
                              CASE WHEN global_elo_status = 'rated' THEN global_elo_after END
                                  AS global_elo_after,
                              COALESCE(global_elo_status, 'unknown') AS global_elo_status,
                              to_char(created_at, 'YYYY-MM-DD HH24:MI') AS created_at
                       FROM exam_sessions
                       WHERE user_id = %s
                       ORDER BY created_at DESC
                       LIMIT %s""",
                    (user_id, limit),
                )
                rows = cursor.fetchall()
                return [dict(r) for r in rows]
        finally:
            self.put_connection(conn)

    # ── Sprint C: plantillas de examen del docente ────────────────────────────

    def create_exam_template(
        self,
        teacher_id: int,
        course_id: str,
        title: str,
        time_limit_min: int,
        item_ids: list[str],
    ) -> int:
        import json

        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """INSERT INTO exam_templates
                       (teacher_id, course_id, title, time_limit_min, item_ids)
                       VALUES (%s, %s, %s, %s, %s)
                       RETURNING id""",
                    (teacher_id, course_id, title, time_limit_min, json.dumps(item_ids)),
                )
                row = cursor.fetchone()
                conn.commit()
                return row["id"]
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def get_exam_template(self, template_id: int) -> dict | None:
        import json

        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    """SELECT id, teacher_id, course_id, title, time_limit_min, item_ids,
                              archived,
                              to_char(created_at, 'YYYY-MM-DD HH24:MI') AS created_at
                       FROM exam_templates WHERE id = %s""",
                    (template_id,),
                )
                r = cursor.fetchone()
                if not r:
                    return None
                d = dict(r)
                d["item_ids"] = json.loads(d["item_ids"]) if d.get("item_ids") else []
                d["archived"] = bool(d.get("archived"))
                return d
        finally:
            self.put_connection(conn)

    def list_exam_templates(
        self,
        course_id: str | None = None,
        teacher_id: int | None = None,
        include_archived: bool = False,
    ) -> list[dict]:
        import json

        clauses = []
        params: list = []
        if course_id is not None:
            clauses.append("course_id = %s")
            params.append(course_id)
        if teacher_id is not None:
            clauses.append("teacher_id = %s")
            params.append(teacher_id)
        if not include_archived:
            clauses.append("archived = FALSE")
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    f"""SELECT id, teacher_id, course_id, title, time_limit_min, item_ids,
                               archived,
                               to_char(created_at, 'YYYY-MM-DD HH24:MI') AS created_at
                        FROM exam_templates {where}
                        ORDER BY created_at DESC""",
                    tuple(params),
                )
                rows = cursor.fetchall()
                result = []
                for r in rows:
                    d = dict(r)
                    d["item_ids"] = json.loads(d["item_ids"]) if d.get("item_ids") else []
                    d["archived"] = bool(d.get("archived"))
                    result.append(d)
                return result
        finally:
            self.put_connection(conn)

    def list_template_organizers(self, template_id: int) -> list[dict]:
        """Spec 006 OR (FR-113): a template's co-organisers, each with the name colleagues see."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT o.teacher_id, COALESCE(u.display_name, u.username) AS name,"
                    " o.added_at FROM exam_template_organizers o JOIN users u ON u.id = o.teacher_id"
                    " WHERE o.template_id = %s ORDER BY o.added_at, o.teacher_id",
                    (template_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {"teacher_id": r["teacher_id"], "name": r["name"], "added_at": str(r["added_at"])[:19]}
            for r in rows
        ]

    def add_template_organizers(
        self, template_ids: list[int], teacher_ids: list[int], added_by: int
    ) -> int:
        """Spec 006 OR (FR-112): makes each teacher a co-organiser of each template, in one
        transaction; a pair already there stays as it is. Returns how many pairs were added."""
        conn = self.get_connection()
        added = 0
        try:
            with conn.cursor() as cursor:
                for template_id in template_ids:
                    for teacher_id in teacher_ids:
                        cursor.execute(
                            "INSERT INTO exam_template_organizers"
                            " (template_id, teacher_id, added_by) VALUES (%s, %s, %s)"
                            " ON CONFLICT (template_id, teacher_id) DO NOTHING",
                            (template_id, teacher_id, added_by),
                        )
                        added += cursor.rowcount
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return added

    def remove_template_organizer(self, template_id: int, teacher_id: int) -> bool:
        """Spec 006 OR (FR-112): the teacher stops co-organising the template."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM exam_template_organizers"
                    " WHERE template_id = %s AND teacher_id = %s",
                    (template_id, teacher_id),
                )
                removed = cursor.rowcount > 0
            conn.commit()
            return removed
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def organized_template_ids(self, teacher_id: int) -> list[int]:
        """Spec 006 OR (FR-114): the templates the teacher co-organises."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT template_id FROM exam_template_organizers WHERE teacher_id = %s"
                    " ORDER BY template_id",
                    (teacher_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [r["template_id"] for r in rows]

    def list_colleague_teachers(self) -> list[dict]:
        """Spec 006 OR (FR-112): the approved, active teacher accounts that may co-organise — never
        an observer (spec 006 OB) — with the name colleagues see."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT id, COALESCE(display_name, username) AS name FROM users"
                    " WHERE role = 'teacher' AND approved = 1 AND active = 1"
                    " AND observer_institution IS NULL ORDER BY 2, id"
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [{"teacher_id": r["id"], "name": r["name"]} for r in rows]

    def update_exam_template(
        self,
        template_id: int,
        title: str | None = None,
        time_limit_min: int | None = None,
        item_ids: list[str] | None = None,
    ) -> bool:
        import json

        sets = []
        params: list = []
        if title is not None:
            sets.append("title = %s")
            params.append(title)
        if time_limit_min is not None:
            sets.append("time_limit_min = %s")
            params.append(time_limit_min)
        if item_ids is not None:
            sets.append("item_ids = %s")
            params.append(json.dumps(item_ids))
        if not sets:
            return False
        params.append(template_id)
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    f"UPDATE exam_templates SET {', '.join(sets)} WHERE id = %s",
                    tuple(params),
                )
                conn.commit()
                return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def archive_exam_template(self, template_id: int) -> bool:
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE exam_templates SET archived = TRUE WHERE id = %s",
                    (template_id,),
                )
                conn.commit()
                return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    # ── Asignación de plantillas a grupos + ventana de tiempo ────────────────

    def create_exam_assignment(
        self,
        template_id: int,
        group_id: int,
        starts_at: str | None = None,
        ends_at: str | None = None,
    ) -> int:
        """Asigna una plantilla a un grupo con una ventana opcional.

        starts_at / ends_at son ISO datetime strings (UTC). NULL = sin restricción.
        Si ya existe (template_id, group_id), actualiza las fechas.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                INSERT INTO exam_assignments (template_id, group_id, starts_at, ends_at)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (template_id, group_id) DO UPDATE
                  SET starts_at = EXCLUDED.starts_at,
                      ends_at = EXCLUDED.ends_at
                RETURNING id
                """,
                (template_id, group_id, starts_at, ends_at),
            )
            row = cursor.fetchone()
            conn.commit()
            return int(row["id"])
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def assign_template_to_groups(
        self,
        template_id: int,
        group_ids: list[int],
        starts_at: str | None = None,
        ends_at: str | None = None,
    ) -> None:
        """Spec 006 FR-032: assigns the template to every group in one transaction — all or
        none. Upsert per (template, group)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            for group_id in group_ids:
                cursor.execute(
                    """INSERT INTO exam_assignments (template_id, group_id, starts_at, ends_at)
                       VALUES (%s, %s, %s, %s)
                       ON CONFLICT (template_id, group_id) DO UPDATE
                         SET starts_at = EXCLUDED.starts_at, ends_at = EXCLUDED.ends_at""",
                    (template_id, group_id, starts_at, ends_at),
                )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def delete_exam_assignment(self, assignment_id: int, template_id: int | None = None) -> bool:
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                if template_id is None:
                    cursor.execute(
                        "DELETE FROM exam_assignments WHERE id = %s",
                        (assignment_id,),
                    )
                else:
                    cursor.execute(
                        "DELETE FROM exam_assignments WHERE id = %s AND template_id = %s",
                        (assignment_id, template_id),
                    )
                conn.commit()
                return cursor.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)

    def create_pvp_exhibition(
        self, course_id: str, teacher_id: int, title: str, minutes: int
    ) -> dict:
        """Spec 007 EX (FR-080): opens a subject's exhibition now, for `minutes` minutes."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "INSERT INTO pvp_exhibitions (course_id, teacher_id, title, starts_at, ends_at)"
                    " VALUES (%s, %s, %s, CURRENT_TIMESTAMP,"
                    " CURRENT_TIMESTAMP + %s * INTERVAL '1 minute') RETURNING id",
                    (course_id, teacher_id, title, minutes),
                )
                exhibition_id = cursor.fetchone()["id"]
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return self._pvp_exhibition(exhibition_id)

    _EXHIBITION_COLUMNS = (
        "id, course_id, teacher_id, title, starts_at, ends_at,"
        " ends_at > CURRENT_TIMESTAMP AS is_open"
    )

    def _pvp_exhibition(self, exhibition_id: int) -> dict | None:
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    f"SELECT {self._EXHIBITION_COLUMNS} FROM pvp_exhibitions WHERE id = %s",
                    (exhibition_id,),
                )
                row = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        return self._pvp_exhibition_row(row) if row else None

    @staticmethod
    def _pvp_exhibition_row(r) -> dict:
        return {
            "id": r["id"],
            "course_id": r["course_id"],
            "teacher_id": r["teacher_id"],
            "title": r["title"],
            "starts_at": str(r["starts_at"])[:19],
            "ends_at": str(r["ends_at"])[:19],
            "open": bool(r["is_open"]),
        }

    def get_open_pvp_exhibition(self, course_id: str) -> dict | None:
        """Spec 007 EX (FR-081): the subject's exhibition open now, the latest; None when none is."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    f"SELECT {self._EXHIBITION_COLUMNS} FROM pvp_exhibitions"
                    " WHERE course_id = %s AND starts_at <= CURRENT_TIMESTAMP"
                    " AND ends_at > CURRENT_TIMESTAMP ORDER BY id DESC LIMIT 1",
                    (course_id,),
                )
                row = cursor.fetchone()
            conn.commit()
        finally:
            self.put_connection(conn)
        return self._pvp_exhibition_row(row) if row else None

    def list_pvp_exhibitions(self, teacher_id: int) -> list[dict]:
        """Spec 007 EX (FR-080): the teacher's exhibitions, the latest first."""
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    f"SELECT {self._EXHIBITION_COLUMNS} FROM pvp_exhibitions"
                    " WHERE teacher_id = %s ORDER BY id DESC LIMIT 50",
                    (teacher_id,),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [self._pvp_exhibition_row(r) for r in rows]

    def close_pvp_exhibition(self, exhibition_id: int, teacher_id: int) -> bool:
        """Spec 007 EX (FR-080): ends the teacher's open exhibition now; False when it is not
        theirs or already over."""
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE pvp_exhibitions SET ends_at = CURRENT_TIMESTAMP"
                    " WHERE id = %s AND teacher_id = %s AND ends_at > CURRENT_TIMESTAMP",
                    (exhibition_id, teacher_id),
                )
                changed = cursor.rowcount
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.put_connection(conn)
        return changed == 1

    def list_group_students_activity(self, group_ids: list[int], days: int = 30) -> list[dict]:
        """Spec 006 OB (FR-086): the active, non-test students whose main group is one of
        `group_ids` — display name, grade, group — with their practice answers in the last `days`
        days, the day they last answered and (IF, FR-105) on how many days of the window they
        practised."""
        if not group_ids:
            return []
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT u.id, u.display_name, u.grade, u.group_id,"
                    " (SELECT COUNT(*) FROM attempts a WHERE a.user_id = u.id"
                    "  AND a.timestamp >= NOW() - %s * INTERVAL '1 day') AS answers,"
                    " (SELECT MAX(a.timestamp) FROM attempts a WHERE a.user_id = u.id)"
                    " AS last_activity,"
                    " (SELECT COUNT(DISTINCT a.timestamp::date) FROM attempts a"
                    "  WHERE a.user_id = u.id AND a.timestamp >= NOW() - %s * INTERVAL '1 day')"
                    " AS active_days"
                    " FROM users u WHERE u.role = 'student' AND u.active = 1"
                    " AND COALESCE(u.is_test_user, 0) = 0 AND u.group_id = ANY(%s)"
                    " ORDER BY u.id",
                    (days, days, list(group_ids)),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "user_id": r["id"],
                "display_name": r["display_name"],
                "grade": r["grade"],
                "group_id": r["group_id"],
                "answers": int(r["answers"]),
                "last_activity": str(r["last_activity"])[:10] if r["last_activity"] else None,
                "active_days": int(r["active_days"]),  # spec 006 IF
            }
            for r in rows
        ]

    def list_templates_for_groups(self, group_ids: list[int]) -> list[dict]:
        """Spec 006 OB (FR-087): every assignment of a template to one of `group_ids`, with the
        template's title and course, oldest template first."""
        if not group_ids:
            return []
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(
                    "SELECT et.id, et.title, et.course_id, ea.group_id, ea.starts_at,"
                    " ea.ends_at FROM exam_assignments ea"
                    " JOIN exam_templates et ON et.id = ea.template_id"
                    " WHERE ea.group_id = ANY(%s) AND NOT et.archived"
                    " ORDER BY et.id, ea.group_id",
                    (list(group_ids),),
                )
                rows = cursor.fetchall()
            conn.commit()
        finally:
            self.put_connection(conn)
        return [
            {
                "template_id": r["id"],
                "title": r["title"],
                "course_id": r["course_id"],
                "group_id": r["group_id"],
                "starts_at": str(r["starts_at"]) if r["starts_at"] else None,
                "ends_at": str(r["ends_at"]) if r["ends_at"] else None,
            }
            for r in rows
        ]

    def list_assignments_for_template(self, template_id: int) -> list[dict]:
        """Lista asignaciones de una plantilla con nombre del grupo (join)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT ea.id, ea.template_id, ea.group_id, g.name AS group_name,
                       ea.starts_at, ea.ends_at, ea.created_at
                FROM exam_assignments ea
                JOIN groups g ON g.id = ea.group_id
                WHERE ea.template_id = %s
                ORDER BY ea.created_at DESC
                """,
                (template_id,),
            )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["id"],
                    "template_id": r["template_id"],
                    "group_id": r["group_id"],
                    "group_name": r["group_name"],
                    "starts_at": str(r["starts_at"]) if r["starts_at"] else None,
                    "ends_at": str(r["ends_at"]) if r["ends_at"] else None,
                    "created_at": str(r["created_at"]),
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    def list_active_templates_for_student(
        self,
        user_id: int,
        course_id: str,
    ) -> list[dict]:
        """Plantillas activas visibles a un estudiante en un curso.

        Lógica de visibilidad:
        - Plantilla NO archivada y del curso indicado, aún no presentada (FR-021)
        - Con una asignación de ventana abierta a su grupo principal o al grupo de su matrícula
          en el curso (spec 006 FR-022a); sin asignación es un borrador (FR-030)
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT et.id, et.title, et.course_id, et.item_ids,
                       et.time_limit_min, et.created_at,
                       MAX(ea.ends_at) AS window_ends_at, et.teacher_id
                FROM exam_templates et
                LEFT JOIN exam_assignments ea
                    ON ea.template_id = et.id
                   AND ea.group_id IN (
                       -- Spec 006 FR-022a: the main group or the course's enrolment group.
                       SELECT group_id FROM users WHERE id = %s
                       UNION
                       SELECT group_id FROM enrollments
                       WHERE user_id = %s AND course_id = et.course_id
                   )
                   AND (ea.starts_at IS NULL OR ea.starts_at <= NOW())
                   AND (ea.ends_at IS NULL OR ea.ends_at >= NOW())
                LEFT JOIN exam_template_rules r ON r.template_id = et.id
                WHERE et.archived = FALSE
                  AND et.course_id = %s
                  -- Spec 006 FR-030: a template with no assignment is a draft, seen by no
                  -- student.
                  AND ea.id IS NOT NULL
                  -- Spec 006 FR-021, FR-022, IN (FR-069): while the template has attempts left.
                  AND (COALESCE(r.max_attempts, 1) = 0
                       OR (SELECT COUNT(*) FROM exam_sessions es
                           WHERE es.user_id = %s AND es.exam_template_id = et.id)
                          < COALESCE(r.max_attempts, 1))
                GROUP BY et.id, r.max_attempts
                ORDER BY et.created_at DESC
                """,
                (user_id, user_id, course_id, user_id),
            )
            rows = cursor.fetchall()
            return [
                {
                    "id": r["id"],
                    "title": r["title"],
                    "course_id": r["course_id"],
                    "item_ids": json.loads(r["item_ids"]) if r["item_ids"] else [],
                    "time_limit_min": r["time_limit_min"],
                    "created_at": str(r["created_at"]),
                    "teacher_id": r["teacher_id"],
                    "window_ends_at": (str(r["window_ends_at"]) if r["window_ends_at"] else None),
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)

    def list_pending_exams_for_student(self, user_id: int) -> list[dict]:
        """Resumen de todas las plantillas pendientes (todos los cursos inscritos), con la misma
        regla de grupos que `list_active_templates_for_student` (spec 006 FR-022, FR-022a)."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(
                """
                SELECT et.id, et.title, et.course_id, c.name AS course_name,
                       et.time_limit_min
                FROM exam_templates et
                JOIN enrollments en
                    ON en.course_id = et.course_id AND en.user_id = %s
                JOIN courses c ON c.id = et.course_id
                LEFT JOIN exam_assignments ea
                    ON ea.template_id = et.id
                   AND ea.group_id IN (
                       -- Spec 006 FR-022a: the main group or the course's enrolment group.
                       SELECT group_id FROM users WHERE id = %s
                       UNION
                       SELECT group_id FROM enrollments
                       WHERE user_id = %s AND course_id = et.course_id
                   )
                   AND (ea.starts_at IS NULL OR ea.starts_at <= NOW())
                   AND (ea.ends_at IS NULL OR ea.ends_at >= NOW())
                LEFT JOIN exam_template_rules r ON r.template_id = et.id
                WHERE et.archived = FALSE
                  AND ea.id IS NOT NULL
                  -- Spec 006 FR-021, FR-022, IN (FR-069): while the template has attempts left.
                  AND (COALESCE(r.max_attempts, 1) = 0
                       OR (SELECT COUNT(*) FROM exam_sessions es
                           WHERE es.user_id = %s AND es.exam_template_id = et.id)
                          < COALESCE(r.max_attempts, 1))
                ORDER BY et.created_at DESC
                """,
                (user_id, user_id, user_id, user_id),
            )
            rows = cursor.fetchall()
            return [
                {
                    "template_id": r["id"],
                    "title": r["title"],
                    "course_id": r["course_id"],
                    "course_name": r["course_name"],
                    "time_limit_min": r["time_limit_min"],
                }
                for r in rows
            ]
        finally:
            self.put_connection(conn)
