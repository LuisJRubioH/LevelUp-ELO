"""
scripts/backup_phase.py — la copia de seguridad de una fase de la olimpiada, y su prueba.

Spec 006 BK. Antes y después de cada fase (y, si se quiere, a mitad de ella) el organizador
copia la base de datos y prueba que la copia sirve, restaurándola en una base vacía:

  backup  1. una transacción READ ONLY REPEATABLE READ exporta su instantánea
          2. pg_dump del esquema public con esa instantánea (--snapshot): el volcado y las cuentas
             de abajo ven exactamente los mismos datos, aunque haya estudiantes respondiendo
          3. en la misma instantánea: filas y huella de cada tabla, versión del esquema y, para
             las pruebas indicadas (--templates), el resumen de la fase — solo cuentas
          4. con --bucket, las fotos del bucket (scripts/backup_storage_bucket.py), comprobando
             que estén todas las que la base cita (procedimientos y preguntas abiertas)
          5. meta.json y SHA256SUMS; con --encrypt, un único .tar.gz.gpg (AES-256, la frase de
             BACKUP_PASSPHRASE, el formato de docs/transfer.md § 4.1), comprobado al descifrarlo
  verify  1. descifra (si es un .gpg) y comprueba SHA256SUMS: ningún archivo cambiado ni de más
          2. pg_restore --list, y la restauración en una base VACÍA (local salvo
             --allow-remote-scratch; nunca la base de origen)
          3. cada tabla con las mismas filas y la misma huella, la misma versión del esquema y el
             mismo resumen de cada prueba
          4. las fotos: cada objeto con su SHA-256, y cada foto que la copia restaurada cita
             presente en la copia del bucket; una copia sin bucket que cita fotos no pasa, salvo
             con --database-only (las fotos se copiaron aparte)

Uso:
    python scripts/backup_phase.py backup --database-url "$MIGRATION_DATABASE_URL" \\
        --out fase1-antes-YYYYMMDD --label "fase 1, antes" --templates 41,42 --bucket --encrypt
    python scripts/backup_phase.py verify --backup fase1-antes-YYYYMMDD.tar.gz.gpg \\
        --scratch-url postgresql://u:p@localhost:5432/scratch

Solo lee la base de origen. La salida estándar lleva cuentas, nunca datos de estudiantes. La copia
sí los lleva: nunca en el repositorio. pg_dump y pg_restore al menos tan nuevos como el servidor.
Código de salida 0 solo si todo pasa.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from rehearse_migration import (  # noqa: E402
    LOCAL_HOSTS,
    _connect,
    _scalar,
    _tables,
    _target,
    restore_errors,
)

DUMP = "public.dump"
META = "meta.json"
SUMS = "SHA256SUMS"
BUCKET_DIR = "procedimientos"
FORMAT = 1
# The text of a row depends on the session: the same settings on the source and the scratch copy,
# so a table's fingerprint compares across machines and time zones.
SESSION_SETTINGS = (
    "SET TIME ZONE 'UTC'",
    "SET DateStyle = 'ISO, YMD'",
    "SET IntervalStyle = 'postgres'",
    "SET extra_float_digits = 1",
    "SET bytea_output = 'hex'",
)
# The photos the application stores in the bucket (AGENTS.md R9): a procedure's and, since spec
# 006 AB, an exam's procedure answer.
STORED_PHOTOS = (
    ("procedure_submissions", "storage_url"),
    ("exam_open_answers", "storage_url"),
)
SUMMARY_SQL = {
    "submitted": "SELECT COUNT(*) FROM exam_sessions WHERE exam_template_id = %(t)s",
    "students": (
        "SELECT COUNT(DISTINCT user_id) FROM exam_sessions WHERE exam_template_id = %(t)s"
    ),
    "ran_out": (
        "SELECT COUNT(*) FROM exam_sessions WHERE exam_template_id = %(t)s AND ran_out = 1"
    ),
    "paper": "SELECT COUNT(*) FROM exam_sessions WHERE exam_template_id = %(t)s AND paper = 1",
    "running": (
        "SELECT COUNT(*) FROM active_exam_sessions"
        " WHERE exam_template_id = %(t)s AND submitted_at IS NULL"
    ),
    "paper_waiting": (
        "SELECT COUNT(*) FROM active_exam_sessions"
        " WHERE exam_template_id = %(t)s AND submitted_at IS NULL AND paper_by IS NOT NULL"
    ),
    "open_answers": (
        "SELECT COUNT(*) FROM exam_open_answers"
        " WHERE template_id = %(t)s AND submitted_at IS NOT NULL"
    ),
    "photos": (
        "SELECT COUNT(*) FROM exam_open_answers WHERE template_id = %(t)s"
        " AND submitted_at IS NOT NULL"
        " AND (COALESCE(storage_url, '') <> '' OR image_data IS NOT NULL)"
    ),
    "photos_in_bucket": (
        "SELECT COUNT(*) FROM exam_open_answers WHERE template_id = %(t)s"
        " AND submitted_at IS NOT NULL AND COALESCE(storage_url, '') <> ''"
    ),
    "grade_changes": (
        "SELECT COUNT(*) FROM exam_open_grade_changes c"
        " JOIN exam_open_answers a ON a.id = c.answer_id WHERE a.template_id = %(t)s"
    ),
    "paper_captures": "SELECT COUNT(*) FROM exam_paper_captures WHERE template_id = %(t)s",
}


class Report:
    def __init__(self):
        self.failures = []

    def log(self, msg=""):
        print(msg, flush=True)

    def check(self, ok, label, detail=""):
        self.log(f"  [{'PASS' if ok else 'FAIL'}] {label}{(' — ' + detail) if detail else ''}")
        if not ok:
            self.failures.append(label)
        return ok

    def result(self):
        self.log("RESULT: " + ("PASS" if not self.failures else "FAIL"))
        for label in self.failures:
            self.log(f"  failed: {label}")
        return 0 if not self.failures else 1


# ── Pure helpers ─────────────────────────────────────────────────────────────


def parse_templates(text):
    """'41, 42' → [41, 42]; an empty text → []."""
    out = []
    for part in (text or "").split(","):
        part = part.strip()
        if not part:
            continue
        if not part.isdigit() or int(part) <= 0:
            raise ValueError(f"not a template id: {part!r}")
        if int(part) not in out:
            out.append(int(part))
    return out


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _files(directory):
    found = []
    for base, _dirs, names in os.walk(directory):
        for name in names:
            rel = os.path.relpath(os.path.join(base, name), directory)
            found.append(rel.replace(os.sep, "/"))
    return sorted(found)


def write_sums(directory):
    """SHA256SUMS in sha256sum's format: every file but itself, sorted."""
    lines = [f"{sha256_file(os.path.join(directory, rel))}  {rel}" for rel in _files(directory)]
    lines = [ln for ln in lines if not ln.endswith(f"  {SUMS}")]
    with open(os.path.join(directory, SUMS), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return len(lines)


def check_sums(directory):
    """(changed or missing files, files not listed) against SHA256SUMS."""
    path = os.path.join(directory, SUMS)
    if not os.path.exists(path):
        return [SUMS], []
    listed = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line:
                digest, rel = line.split("  ", 1)
                listed[rel] = digest
    bad = []
    for rel, digest in sorted(listed.items()):
        full = os.path.join(directory, *rel.split("/"))
        if not os.path.isfile(full) or sha256_file(full) != digest:
            bad.append(rel)
    extra = [rel for rel in _files(directory) if rel != SUMS and rel not in listed]
    return bad, extra


def compare_tables(expected, found):
    """The differences between two {table: [rows, fingerprint]} maps, as readable lines."""
    lines = []
    for table in sorted(set(expected) | set(found)):
        if table not in found:
            lines.append(f"{table}: missing from the restored copy")
        elif table not in expected:
            lines.append(f"{table}: not in the backup's record")
        else:
            (rows_a, sum_a), (rows_b, sum_b) = expected[table], found[table]
            if rows_a != rows_b:
                lines.append(f"{table}: {rows_a} rows recorded, {rows_b} restored")
            elif sum_a != sum_b:
                lines.append(f"{table}: same rows, different content")
    return lines


# ── Database reads (the same on the source and on the restored copy) ─────────


def _session(conn):
    with conn.cursor() as cur:
        for statement in SESSION_SETTINGS:
            cur.execute(statement)


def table_fingerprints(conn):
    """{table: [rows, fingerprint]}: an order-independent digest of every row's text. A digest
    per row first, so a table of photos is never held whole in memory."""
    out = {}
    for table in _tables(conn):
        rows = _scalar(conn, f'SELECT COUNT(*) FROM "{table}"')
        digest = _scalar(
            conn,
            "SELECT md5(COALESCE(string_agg(h, '' ORDER BY h), '')) FROM"
            f' (SELECT md5((t)::text) AS h FROM "{table}" t) s',
        )
        out[table] = [int(rows), digest]
    return out


def phase_summary(conn, template_ids):
    """For each template: its title and course and the phase's counts — never a student."""
    tables = set(_tables(conn))
    out = {}
    for template_id in template_ids:
        with conn.cursor() as cur:
            cur.execute("SELECT title, course_id FROM exam_templates WHERE id = %s", (template_id,))
            row = cur.fetchone()
        entry = {"found": row is not None}
        if row is not None:
            entry.update({"title": row["title"], "course_id": row["course_id"]})
            for key, sql in SUMMARY_SQL.items():
                if all(t in tables for t in _summary_tables(sql)):
                    entry[key] = int(_scalar(conn, sql, {"t": template_id}))
        out[str(template_id)] = entry
    return out


def _summary_tables(sql):
    words = sql.replace(",", " ").split()
    return [words[i + 1] for i, w in enumerate(words[:-1]) if w in ("FROM", "JOIN")]


def stored_photo_paths(conn):
    """Every bucket path the database cites (procedures and exam answers)."""
    tables = set(_tables(conn))
    paths = set()
    for table, column in STORED_PHOTOS:
        if table not in tables:
            continue
        with conn.cursor() as cur:
            cur.execute(f"SELECT {column} AS p FROM {table} WHERE COALESCE({column}, '') <> ''")
            paths.update(row["p"] for row in cur.fetchall())
    return paths


def schema_version(conn):
    if "schema_versions" not in _tables(conn):
        return None
    return _scalar(conn, "SELECT MAX(version) FROM schema_versions")


# ── backup ───────────────────────────────────────────────────────────────────


def _pg_dump_version():
    return subprocess.run(["pg_dump", "--version"], capture_output=True, text=True).stdout.strip()


def _encrypt(r, out_dir, passphrase, keep_plain):
    """<out>.tar.gz.gpg, proved by decrypting it again; then the plain copy goes unless kept."""
    tar_path = out_dir.rstrip("/\\") + ".tar.gz"
    gpg_path = tar_path + ".gpg"
    if os.path.exists(gpg_path) or os.path.exists(tar_path):
        r.check(False, "encrypted file", f"{os.path.basename(gpg_path)} already exists")
        return None
    with tarfile.open(tar_path, "w:gz") as tar:
        tar.add(out_dir, arcname=".")
    gpg = [
        "gpg",
        "--batch",
        "--yes",
        "--quiet",
        "--pinentry-mode",
        "loopback",
        "--passphrase-fd",
        "0",
    ]
    proc = subprocess.run(
        gpg + ["--symmetric", "--cipher-algo", "AES256", "--output", gpg_path, tar_path],
        input=passphrase.encode(),
        capture_output=True,
    )
    if not r.check(proc.returncode == 0, "encrypted with gpg (AES-256)"):
        os.remove(tar_path)
        return None
    check = subprocess.run(
        gpg + ["--decrypt", gpg_path], input=passphrase.encode(), capture_output=True
    )
    plain_sha = sha256_file(tar_path)
    ok = check.returncode == 0 and hashlib.sha256(check.stdout).hexdigest() == plain_sha
    r.check(ok, "the encrypted file decrypts to the same archive")
    os.remove(tar_path)
    if ok and not keep_plain:
        shutil.rmtree(out_dir)
        r.log("  the plain copy was removed (--keep-plain keeps it)")
    return gpg_path if ok else None


def cmd_backup(args):
    r = Report()
    try:
        templates = parse_templates(args.templates)
    except ValueError as exc:
        sys.exit(str(exc))
    if os.path.exists(args.out) and os.listdir(args.out):
        sys.exit(f"Refusing: {args.out} is not empty.")
    passphrase = os.environ.get("BACKUP_PASSPHRASE", "")
    if args.encrypt and len(passphrase) < 12:
        sys.exit("Set BACKUP_PASSPHRASE (12 characters or more) to encrypt.")
    os.makedirs(args.out, exist_ok=True)
    taken_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    host, port, db = _target(args.database_url)

    r.log(f"== Copia «{args.label}» ({taken_at})")
    conn = _connect(args.database_url, args.sslmode)
    conn.autocommit = True
    try:
        _session(conn)
        server = _scalar(conn, "SHOW server_version")
        r.log(f"  servidor {server}; {_pg_dump_version()}")
        with conn.cursor() as cur:
            cur.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        snapshot = None
        if not args.no_shared_snapshot:
            snapshot = _scalar(conn, "SELECT pg_export_snapshot()")
        dump = [
            "pg_dump",
            "--format=custom",
            "--no-owner",
            "--no-privileges",
            "--schema=public",
            f"--file={os.path.join(args.out, DUMP)}",
            f"--dbname={args.database_url}",
        ]
        if snapshot:
            dump.insert(1, f"--snapshot={snapshot}")
        proc = subprocess.run(
            dump, env=dict(os.environ, PGSSLMODE=args.sslmode), capture_output=True, text=True
        )
        if not r.check(proc.returncode == 0, "pg_dump del esquema public", proc.stderr[-300:]):
            return r.result()
        tables = table_fingerprints(conn)
        summary = phase_summary(conn, templates)
        version = schema_version(conn)
        photos = len(stored_photo_paths(conn))
        with conn.cursor() as cur:
            cur.execute("COMMIT")
    finally:
        conn.close()
    rows = sum(rows for rows, _ in tables.values())
    r.check(bool(tables), "cuentas en la misma instantánea", f"{len(tables)} tablas, {rows} filas")
    r.log(f"  versión del esquema {version}; fotos citadas en el bucket {photos}")
    for template_id, entry in summary.items():
        if not entry["found"]:
            r.check(False, f"prueba {template_id}", "no existe")
            continue
        figures = ", ".join(f"{k} {v}" for k, v in entry.items() if isinstance(v, int))
        r.log(f"  prueba {template_id} «{entry['title']}»: {figures}")

    bucket = None
    if args.bucket:
        r.log("== Fotos del bucket")
        proc = subprocess.run(
            [
                sys.executable,
                os.path.join(ROOT, "scripts", "backup_storage_bucket.py"),
                "--out",
                os.path.join(args.out, BUCKET_DIR),
                "--database-url",
                args.database_url,
                "--sslmode",
                args.sslmode,
            ]
            + (["--strict-catalog"] if args.strict_catalog else []),
            capture_output=True,
            text=True,
        )
        for line in proc.stdout.splitlines():
            r.log(f"  {line}")
        bucket = proc.returncode == 0
        r.check(bucket, "copia del bucket completa")

    meta = {
        "format": FORMAT,
        "label": args.label,
        "taken_at": taken_at,
        "source": {"host": host, "port": port, "database": db},
        "server_version": server,
        "pg_dump": _pg_dump_version(),
        "shared_snapshot": bool(snapshot),
        "schema_version": version,
        "tables": tables,
        "templates": summary,
        "stored_photos": photos,
        "bucket": bucket,
    }
    with open(os.path.join(args.out, META), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1, sort_keys=True)
    files = write_sums(args.out)
    r.log(f"  SHA256SUMS: {files} archivos")

    if args.encrypt and not r.failures:
        r.log("== Cifrado")
        gpg_path = _encrypt(r, args.out, passphrase, args.keep_plain)
        if gpg_path:
            r.log(f"  {os.path.basename(gpg_path)} sha256 {sha256_file(gpg_path)}")
    return r.result()


# ── verify ───────────────────────────────────────────────────────────────────


def _open_backup(r, path, work):
    """The backup's directory: itself, or the decrypted archive inside `work`."""
    if os.path.isdir(path):
        return path
    if not path.endswith(".gpg"):
        sys.exit("The backup is a directory or a .tar.gz.gpg file.")
    passphrase = os.environ.get("BACKUP_PASSPHRASE", "")
    if not passphrase:
        sys.exit("Set BACKUP_PASSPHRASE to decrypt the backup.")
    r.log(f"  sha256 del archivo cifrado {sha256_file(path)}")
    proc = subprocess.run(
        [
            "gpg",
            "--batch",
            "--quiet",
            "--pinentry-mode",
            "loopback",
            "--passphrase-fd",
            "0",
            "--decrypt",
            "--output",
            os.path.join(work, "backup.tar.gz"),
            path,
        ],
        input=passphrase.encode(),
        capture_output=True,
    )
    if not r.check(proc.returncode == 0, "descifrado"):
        return None
    target = os.path.join(work, "backup")
    os.makedirs(target)
    with tarfile.open(os.path.join(work, "backup.tar.gz")) as tar:
        for member in tar.getmembers():
            name = os.path.normpath(member.name)
            if (
                name.startswith("..")
                or os.path.isabs(name)
                or not (member.isfile() or member.isdir())
            ):
                r.check(False, "archivo del respaldo", f"entrada no válida {member.name!r}")
                return None
        if hasattr(tarfile, "data_filter"):
            tar.extractall(target, filter="data")
        else:  # Python < 3.12: the members were checked above
            tar.extractall(target)
    os.remove(os.path.join(work, "backup.tar.gz"))
    return target


def _check_bucket(r, directory, cited, database_only=False):
    manifest_path = os.path.join(directory, BUCKET_DIR, "manifest.json")
    if not os.path.exists(manifest_path):
        if cited and database_only:
            r.log(f"  aviso: copia sin bucket (--database-only); {len(cited)} fotos sin comprobar")
            return
        r.check(
            not cited,
            "fotos citadas por la copia",
            f"{len(cited)} citadas y la copia no trae el bucket" if cited else "ninguna",
        )
        return
    with open(manifest_path, encoding="utf-8") as fh:
        objects = json.load(fh)["objects"]
    bad = 0
    for entry in objects:
        full = os.path.join(directory, BUCKET_DIR, "objects", *entry["path"].split("/"))
        if not os.path.isfile(full) or sha256_file(full) != entry["sha256"]:
            bad += 1
    r.check(bad == 0, "cada objeto del bucket con su SHA-256", f"{len(objects)} objetos, {bad} mal")
    missing = cited - {entry["path"] for entry in objects}
    r.check(
        not missing,
        "cada foto citada por la copia restaurada está en el bucket",
        f"{len(cited)} citadas, {len(missing)} faltan",
    )


def cmd_verify(args):
    r = Report()
    scratch = _target(args.scratch_url)
    if scratch[0] not in LOCAL_HOSTS and not args.allow_remote_scratch:
        sys.exit(
            f"Refusing: scratch host {scratch[0]!r} is not local (use --allow-remote-scratch)."
        )
    work = tempfile.mkdtemp(prefix="verificar-copia-")
    try:
        r.log("== 1. Archivos")
        directory = _open_backup(r, args.backup, work)
        if directory is None:
            return r.result()
        bad, extra = check_sums(directory)
        r.check(not bad and not extra, "SHA256SUMS", f"{len(bad)} cambiados, {len(extra)} de más")
        try:
            with open(os.path.join(directory, META), encoding="utf-8") as fh:
                meta = json.load(fh)
        except (OSError, ValueError):
            r.check(False, "meta.json legible")
            return r.result()
        r.log(f"  copia «{meta['label']}» del {meta['taken_at']}")
        source = meta["source"]
        if (source["host"], source["port"], source["database"]) == scratch:
            sys.exit("Refusing: the scratch database is the backup's source.")
        if not meta.get("shared_snapshot"):
            r.log("  aviso: tomada sin instantánea compartida; las cuentas valen si nadie escribía")

        r.log("== 2. Restauración")
        dump = os.path.join(directory, DUMP)
        listing = subprocess.run(["pg_restore", "--list", dump], capture_output=True, text=True)
        entries = [ln for ln in listing.stdout.splitlines() if ln and not ln.startswith(";")]
        if not r.check(listing.returncode == 0 and entries, "pg_restore --list", f"{len(entries)}"):
            return r.result()
        conn = _connect(args.scratch_url, args.scratch_sslmode)
        try:
            existing = _tables(conn)
        finally:
            conn.close()
        if not r.check(not existing, "la base de prueba está vacía", f"{len(existing)} tablas"):
            return r.result()
        proc = subprocess.run(
            [
                "pg_restore",
                "--no-owner",
                "--no-privileges",
                "--schema=public",
                f"--dbname={args.scratch_url}",
                dump,
            ],
            env=dict(os.environ, PGSSLMODE=args.scratch_sslmode),
            capture_output=True,
            text=True,
        )
        errors, benign = restore_errors(proc.stderr)
        real = [ln for ln in errors if ln not in benign]
        r.check(not real, "pg_restore sin errores", f"{len(real)} errores")

        r.log("== 3. Contenido")
        conn = _connect(args.scratch_url, args.scratch_sslmode)
        conn.autocommit = True
        try:
            _session(conn)
            tables = table_fingerprints(conn)
            summary = phase_summary(conn, [int(t) for t in meta["templates"]])
            version = schema_version(conn)
            cited = stored_photo_paths(conn)
        finally:
            conn.close()
        diff = compare_tables(meta["tables"], tables)
        rows = sum(rows for rows, _ in tables.values())
        r.check(
            not diff, "cada tabla con sus filas y su huella", f"{len(tables)} tablas, {rows} filas"
        )
        for line in diff[:20]:
            r.log(f"    {line}")
        r.check(version == meta["schema_version"], "versión del esquema", str(version))
        for template_id, entry in meta["templates"].items():
            r.check(summary.get(template_id) == entry, f"resumen de la prueba {template_id}")

        r.log("== 4. Fotos")
        _check_bucket(r, directory, cited, args.database_only)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return r.result()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)

    b = sub.add_parser("backup", help="copiar la base (y el bucket) y registrar sus cuentas")
    b.add_argument("--database-url", required=True, help="base de origen (solo lectura; 5432)")
    b.add_argument("--out", required=True, help="carpeta nueva y vacía para la copia")
    b.add_argument("--label", required=True, help='p. ej. "fase 1, antes"')
    b.add_argument("--templates", default="", help="ids de las pruebas de la fase, con comas")
    b.add_argument("--bucket", action="store_true", help="copiar también las fotos del bucket")
    b.add_argument("--strict-catalog", action="store_true", help="ver backup_storage_bucket.py")
    b.add_argument("--encrypt", action="store_true", help="un .tar.gz.gpg con BACKUP_PASSPHRASE")
    b.add_argument("--keep-plain", action="store_true", help="con --encrypt, conservar la carpeta")
    b.add_argument(
        "--no-shared-snapshot",
        action="store_true",
        help="sin instantánea compartida (solo con la base quieta: antes o después de la fase)",
    )
    b.add_argument("--sslmode", default=os.environ.get("DATABASE_SSLMODE", "require"))

    v = sub.add_parser("verify", help="restaurar una copia en una base vacía y compararla")
    v.add_argument("--backup", required=True, help="la carpeta o el .tar.gz.gpg")
    v.add_argument("--scratch-url", required=True, help="base VACÍA donde restaurar")
    v.add_argument("--scratch-sslmode", default="prefer")
    v.add_argument("--allow-remote-scratch", action="store_true")
    v.add_argument(
        "--database-only",
        action="store_true",
        help="aceptar una copia sin bucket (las fotos se copiaron aparte)",
    )

    args = ap.parse_args(argv)
    return cmd_backup(args) if args.command == "backup" else cmd_verify(args)


if __name__ == "__main__":
    sys.exit(main())
