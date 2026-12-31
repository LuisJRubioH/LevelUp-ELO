"""
tests/unit/test_architecture_layers.py
=======================================
R2 comprobado, no solo escrito. Del hallazgo P2 #9 de la auditoría
(2026-09-05): "los servicios importan el cliente de IA de infraestructura; el
dominio contiene carga de archivos pickle, entrenamiento y dependencias
numpy/sklearn".

Las capas solo son capas si algo las sostiene:

    domain/         → sin imports de capas superiores ni de librerías externas
    application/    → importa domain/, NO infrastructure/
    infrastructure/ → implementa lo que domain/ y application/ declaran
    interface/, api/→ pueden importar todo (son la composición)
"""

import ast
import pathlib
import re

import pytest

_SRC = pathlib.Path(__file__).resolve().parents[2] / "src"

# Librerías que no pueden aparecer en domain/: el dominio es aritmética y reglas,
# no I/O ni modelos entrenados. `pickle` salió de aquí con IsotonicCalibrator.
_FORBIDDEN_IN_DOMAIN = {"numpy", "sklearn", "pandas", "pickle", "psycopg2", "sqlite3", "requests"}


def _modules(layer: str) -> list[pathlib.Path]:
    return sorted((_SRC / layer).rglob("*.py"))


def _imported_names(path: pathlib.Path) -> set[str]:
    """Módulos importados, incluidos los locales dentro de funciones."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module)
    return names


def _ids(paths):
    return [str(p.relative_to(_SRC)) for p in paths]


@pytest.mark.parametrize("path", _modules("application"), ids=_ids(_modules("application")))
def test_application_does_not_import_infrastructure(path):
    offenders = sorted(
        name for name in _imported_names(path) if name.startswith("src.infrastructure")
    )
    assert not offenders, (
        f"{path.name} importa infraestructura: {offenders}. La capa de aplicación declara lo "
        "que necesita y la composición (api/routers, streamlit/app.py) se lo inyecta."
    )


@pytest.mark.parametrize("path", _modules("domain"), ids=_ids(_modules("domain")))
def test_domain_does_not_import_upper_layers(path):
    offenders = sorted(
        name
        for name in _imported_names(path)
        if name.startswith(("src.application", "src.infrastructure", "src.interface", "api."))
    )
    assert not offenders, f"{path.name} importa capas superiores: {offenders}."


@pytest.mark.parametrize("path", _modules("domain"), ids=_ids(_modules("domain")))
def test_domain_stays_free_of_io_and_ml_dependencies(path):
    offenders = sorted(
        name for name in _imported_names(path) if name.split(".")[0] in _FORBIDDEN_IN_DOMAIN
    )
    assert not offenders, (
        f"{path.name} depende de {offenders}. Eso es infraestructura: va en "
        "src/infrastructure/ y se inyecta (así se movió IsotonicCalibrator)."
    )


# ── Spec 001 (T061): rating arithmetic lives in the domain, not in SQL or routers ──

_RATING_SQL = re.compile(
    r"AVG\(\s*[\w.]*(current_elo|elo_after)|ORDER BY[^\"\n]*\b(current_elo|elo_after)\b",
    re.IGNORECASE,
)


def test_spec001_no_rating_aggregation_in_repositories_or_routers():
    """Constitution III (supplementary to the behavioural tests): repositories return raw rows and
    participants; routers present what RatingReadService computed."""
    root = _SRC.parent
    files = sorted((_SRC / "infrastructure" / "persistence").glob("*_repository.py"))
    files += sorted((root / "api" / "routers").glob("*.py"))
    offenders = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        for match in _RATING_SQL.finditer(text):
            line = text[: match.start()].count("\n") + 1
            offenders.append(f"{path.name}:{line}: {match.group(0)[:60]}")
        imported = _imported_names(path)
        for module in ("src.domain.elo.aggregation", "src.domain.elo.ranks"):
            if module in imported:
                offenders.append(f"{path.name}: imports {module}")
    assert not offenders, "\n".join(offenders)


def test_spec003_router_names_no_path_node():
    """Spec 003 FR-050, US5-AS3: which node opens, which node gates which, which band a node
    needs and what completes a hub are node data, read by one domain function — the router names
    no node of the path."""
    router = _SRC.parent / "api" / "routers" / "student.py"
    tree = ast.parse(router.read_text(encoding="utf-8"))
    named = sorted(
        {
            node.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Name) and re.search(r"_NODE_IDS?$", node.id)
        }
    )
    assert named == []


# ── Spec 008 L (FR-030, constitution II): one place decides «in circulation» ──

_SERVING_READS = {"get_items_from_db", "get_course_blocks", "retire_orphan_items"}
# Spec 008 MB: the teacher's own bank — what is in it, the topics it may use, its edits.
_OWN_BANK = {"list_own_items", "list_course_topics", "save_own_item", "retire_own_item"}


def test_spec008_l_only_serving_reads_filter_retired_items():
    """Only the reads that serve items (and the orphan repair, which counts the items still in
    circulation, and a teacher's own bank, which is what they have not deleted) filter `retired_at IS NULL`, in both repositories; every read of history keeps a
    retired item (plan-l.md O-IL1, O-IL2)."""
    persistence = _SRC / "infrastructure" / "persistence"
    found = {}
    for name in ("sqlite_repository.py", "postgres_repository.py"):
        tree = ast.parse((persistence / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and re.search(
                r"retired_at\s+IS\s+NULL", ast.unparse(node), re.IGNORECASE
            ):
                found.setdefault(name, set()).add(node.name)

    assert found == {
        "sqlite_repository.py": _SERVING_READS | _OWN_BANK,
        "postgres_repository.py": _SERVING_READS | _OWN_BANK,
    }


# ── Spec 010: the University level touches only its own tables (FR-008, FR-058) ──────────────

_ROOT = _SRC.parent
_UNIV_SQL = re.compile(r"\b(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|REVOKE|DROP)\b")
_TABLE_NAME = re.compile(
    r"\b(?:FROM|JOIN|INTO|UPDATE|REFERENCES|TABLE(?:\s+IF\s+(?:NOT\s+)?EXISTS)?"
    r"|INDEX\s+IF\s+NOT\s+EXISTS\s+\w+\s+ON)\s+(\w+)"
)
# What the owner's list names (spec 010, plan § Architecture guard): none may appear.
_COLEGIO_TABLES = re.compile(
    r"^(sessions|courses|groups|group_invitations|enrollments|items|attempts|diagnostics"
    r"|student_topic_elo|student_course_topic_elo|student_imports|student_import_rows"
    r"|student_identifications|weekly_rankings|achievements|(lesson|exam|pvp|procedure)_\w+)$"
)


def _university_modules() -> list[pathlib.Path]:
    patterns = (
        "src/domain/universidad/*.py",
        "src/application/services/univ_*.py",
        "src/infrastructure/persistence/univ_*.py",
        "api/routers/universidad.py",
    )
    return [path for pattern in patterns for path in sorted(_ROOT.glob(pattern))]


def _sql_strings(path: pathlib.Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docstrings = {
        ast.get_docstring(node, clean=False)
        for node in ast.walk(tree)
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef))
    }
    return [
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and node.value not in docstrings
        and _UNIV_SQL.search(node.value)
    ]


def _sql_of_method(path: pathlib.Path, method: str) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [
        node.value
        for function in ast.walk(tree)
        if isinstance(function, ast.FunctionDef) and function.name == method
        for node in ast.walk(function)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and _UNIV_SQL.search(node.value)
    ]


def _tables_named(path: pathlib.Path) -> set[str]:
    return {name for sql in _sql_strings(path) for name in _TABLE_NAME.findall(sql)}


def test_spec010_university_modules_name_only_their_own_tables():
    """FR-008: an allowlist — `univ_*`; `users` only for the row of the signed-in user, which
    U1b adds to the repository mixins and to this test; `pg_roles` for the REVOKE's check."""
    modules = _university_modules()
    assert modules, "the guard found no University module"
    for path in modules:
        names = _tables_named(path)
        # The one method that reads the signed-in user's own row by id.
        own = _sql_of_method(path, "univ_get_own_user")
        if own:
            assert all(re.search(r"FROM users WHERE id = (\?|%s)$", s) for s in own), path.name
            assert sum("users" in s for s in _sql_strings(path)) == len(own), path.name
            names -= {"users"}
        assert not {n for n in names if _COLEGIO_TABLES.match(n) or n == "users"}, path.name
        assert not {n for n in names if not n.startswith("univ_") and n != "pg_roles"}, path.name
    assert any(_tables_named(path) for path in modules), "the guard read no table name"


def test_spec010_only_the_key_modules_name_the_key_table():
    """FR-058: the schema, and from U2/U3 the import writer and the grading read."""
    allowed = {"univ_schema.py", "univ_sqlite.py", "univ_postgres.py"}
    naming = {
        path.name
        for folder in (_SRC, _ROOT / "api")
        for path in folder.rglob("*.py")
        if any("univ_item_keys" in sql for sql in _sql_strings(path))
    }
    assert "univ_schema.py" in naming
    assert naming <= allowed, naming
