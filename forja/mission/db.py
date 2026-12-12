"""SQLite local por misión, con identidad y migraciones.

Precedente: DW Forge (central-agentes-lab),
088d77b89808a763be3d874a330ff079ef1e2c00, job_store.py:91–137:
persistencia de tareas, precedencias, intentos y eventos.
"""

from __future__ import annotations

from contextlib import closing, contextmanager
from datetime import datetime, timezone
import json
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import sqlite3
import stat
import tempfile

from forja.quota.config import forja_home

from . import MissionError


APPLICATION_ID = 0x464F524A  # FORJ
SQLITE_TIMEOUT = 5.0
_SCHEMA_V1 = (
    """CREATE TABLE mission (
        singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
        id TEXT NOT NULL UNIQUE,
        project_root TEXT NOT NULL,
        scope_root TEXT NOT NULL,
        handoff_path TEXT NOT NULL,
        base_sha TEXT NOT NULL,
        max_parallel INTEGER NOT NULL CHECK (max_parallel BETWEEN 1 AND 8),
        quota_policy_json TEXT NOT NULL,
        paused INTEGER NOT NULL DEFAULT 0 CHECK (paused IN (0, 1))
    )""",
    """CREATE TABLE task (
        seq INTEGER PRIMARY KEY,
        id TEXT NOT NULL UNIQUE,
        block_id TEXT NOT NULL,
        base_sha TEXT NOT NULL,
        agent TEXT NOT NULL CHECK (agent IN ('codex', 'claude', 'shell', 'manual')),
        executor TEXT NOT NULL CHECK (executor IN ('codex', 'shell', 'manual')),
        state TEXT NOT NULL CHECK (state IN
            ('pending', 'ready', 'running', 'completed', 'failed', 'blocked', 'cancelled')),
        priority INTEGER NOT NULL DEFAULT 0,
        idempotent INTEGER NOT NULL CHECK (idempotent IN (0, 1)),
        max_attempts INTEGER NOT NULL CHECK (max_attempts >= 1),
        config_json TEXT NOT NULL,
        block_reason TEXT,
        CHECK ((state = 'blocked') = (block_reason IS NOT NULL)),
        CHECK ((executor = 'codex' AND agent = 'codex')
            OR (executor = 'shell' AND agent = 'shell')
            OR (executor = 'manual' AND agent IN ('claude', 'manual')))
    )""",
    """CREATE TABLE dependency (
        task_id TEXT NOT NULL REFERENCES task(id),
        prerequisite_id TEXT NOT NULL REFERENCES task(id),
        PRIMARY KEY (task_id, prerequisite_id),
        CHECK (task_id <> prerequisite_id)
    )""",
    """CREATE TABLE attempt (
        id TEXT PRIMARY KEY NOT NULL,
        task_id TEXT NOT NULL REFERENCES task(id),
        number INTEGER NOT NULL CHECK (number >= 1),
        run_id TEXT NOT NULL,
        state TEXT NOT NULL CHECK (state IN ('running', 'completed', 'failed', 'interrupted')),
        started_at TEXT NOT NULL,
        finished_at TEXT,
        exit_code INTEGER,
        reason TEXT,
        process_receipt TEXT,
        usage_json TEXT,
        quota_json TEXT,
        UNIQUE (task_id, number)
    )""",
    "CREATE UNIQUE INDEX one_running_attempt ON attempt(task_id) WHERE state = 'running'",
    "CREATE INDEX task_schedule ON task(state, priority DESC, seq)",
    """CREATE TABLE evidence (
        id INTEGER PRIMARY KEY,
        attempt_id TEXT NOT NULL REFERENCES attempt(id),
        kind TEXT NOT NULL,
        path TEXT NOT NULL,
        sha256 TEXT NOT NULL CHECK (length(sha256) = 64),
        base_sha TEXT NOT NULL,
        authority TEXT NOT NULL,
        UNIQUE (attempt_id, kind, path)
    )""",
    """CREATE TABLE attempt_input (
        attempt_id TEXT NOT NULL REFERENCES attempt(id),
        evidence_id INTEGER NOT NULL REFERENCES evidence(id),
        PRIMARY KEY (attempt_id, evidence_id)
    )""",
    """CREATE TABLE event (
        seq INTEGER PRIMARY KEY,
        at TEXT NOT NULL,
        kind TEXT NOT NULL,
        task_id TEXT REFERENCES task(id),
        attempt_id TEXT REFERENCES attempt(id),
        data_json TEXT NOT NULL
    )""",
    """CREATE TRIGGER event_no_update BEFORE UPDATE ON event
       BEGIN SELECT RAISE(ABORT, 'eventos append-only'); END""",
    """CREATE TRIGGER event_no_delete BEFORE DELETE ON event
       BEGIN SELECT RAISE(ABORT, 'eventos append-only'); END""",
)


def _create_schema(conn: sqlite3.Connection) -> None:
    for statement in _SCHEMA_V1:
        conn.execute(statement)


_EXECUTORS_V1 = "executor IN ('codex', 'shell', 'manual')"
_EXECUTORS_V2 = "executor IN ('codex', 'claude', 'shell', 'manual')"
_PAIRS_V1 = "OR (executor = 'manual' AND agent IN ('claude', 'manual')))"
_PAIRS_V2 = ("OR (executor = 'claude' AND agent = 'claude')\n"
             "            OR (executor = 'manual' AND agent IN ('claude', 'manual')))")


def _claude_executor(conn: sqlite3.Connection) -> None:
    """v2: admite el ejecutor automático de Claude.

    Solo amplía dos CHECK de la tabla task, sin cambiar el formato en disco. Sigue el
    procedimiento documentado por SQLite para cambios de esquema que no alteran los datos
    (writable_schema y schema_version dentro de la transacción de migración); la
    reconstrucción de la tabla no es posible con claves foráneas activas.
    """
    sql = conn.execute("SELECT sql FROM sqlite_schema WHERE type = 'table' AND name = 'task'").fetchone()[0]
    if sql.count(_EXECUTORS_V1) != 1 or sql.count(_PAIRS_V1) != 1:
        raise MissionError("El esquema de task no coincide con la versión 1")
    updated = sql.replace(_EXECUTORS_V1, _EXECUTORS_V2).replace(_PAIRS_V1, _PAIRS_V2)
    version = conn.execute("PRAGMA schema_version").fetchone()[0]
    conn.execute("PRAGMA writable_schema = ON")
    try:
        conn.execute(
            "UPDATE sqlite_schema SET sql = ? WHERE type = 'table' AND name = 'task'", (updated,)
        )
        conn.execute(f"PRAGMA schema_version = {version + 1}")
    finally:
        conn.execute("PRAGMA writable_schema = OFF")
    issues = [row[0] for row in conn.execute("PRAGMA integrity_check").fetchall()]
    if issues != ["ok"]:
        raise MissionError(f"La migración v2 no superó integrity_check: {issues[:3]}")


# Una función por versión, en orden. Cada función usa execute para no
# confirmar implícitamente la transacción que contiene la migración.
MIGRATIONS = (_create_schema, _claude_executor)
IDENTITY_FIELDS = (
    "id", "project_root", "scope_root", "handoff_path", "base_sha", "max_parallel", "quota_policy_json"
)


def _windows_reserved(value: str) -> bool:
    if hasattr(ntpath, "isreserved"):
        return ntpath.isreserved(value)
    return PureWindowsPath(value).is_reserved() or value.endswith((".", " "))


def validate_id(value: object, field: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value):
        raise MissionError(f"{field} debe ser un identificador de letras ASCII, números, _, . o -")
    if _windows_reserved(value):
        raise MissionError(f"{field} no es un identificador portable")
    return value


def validate_sha(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"(?:[a-fA-F0-9]{40}|[a-fA-F0-9]{64})", value):
        raise MissionError("base_sha debe ser un SHA completo de Git")
    return value.lower()


def json_object(value: object, field: str) -> str:
    if not isinstance(value, dict):
        raise MissionError(f"{field} debe ser un objeto JSON")
    try:
        encoded = json.dumps(value, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError, RecursionError) as exc:
        raise MissionError(f"{field} contiene un valor JSON inválido") from exc
    return encoded


def _reject_network(path: Path) -> None:
    if path.as_posix().startswith("//"):
        raise MissionError("No se admiten rutas UNC o de dispositivo")
    if os.name == "nt":
        from ctypes import WinDLL

        if WinDLL("kernel32").GetDriveTypeW(str(path.anchor)) not in (2, 3, 6):
            raise MissionError("La ruta debe estar en una unidad local")


def local_path(value: str | Path, *, root: Path | None = None) -> Path:
    """Resuelve una ruta local y comprueba su pertenencia a una raíz canónica."""
    if not isinstance(value, (str, Path)) or not str(value).strip() or "\0" in str(value):
        raise MissionError("Se esperaba una ruta local no vacía")
    if str(value).replace("\\", "/").startswith("//"):
        raise MissionError("No se admiten rutas UNC o de dispositivo")
    path = Path(value)
    if not path.is_absolute():
        if path.anchor:
            raise MissionError("La ruta debe ser absoluta o relativa sin unidad")
        path = (root if root is not None else Path.cwd()) / path
    if os.name == "nt" and any(
        part not in (".", "..") and _windows_reserved(part) for part in path.parts[1:]
    ):
        raise MissionError("La ruta contiene un nombre reservado de Windows")
    _reject_network(path)
    if root is not None and (not path.is_relative_to(root) or ".." in path.parts):
        raise MissionError("La ruta queda fuera del alcance autorizado")
    resolved = path.resolve()
    _reject_network(resolved)
    if root is not None and not resolved.is_relative_to(root):
        raise MissionError("La ruta queda fuera del alcance autorizado")
    return resolved


def _outside_git(path: Path) -> None:
    for parent in path.parents:
        if os.path.normcase(parent.name) == ".git" or os.path.lexists(parent / ".git"):
            raise MissionError("La base debe quedar fuera de un árbol de Git")
        if (parent / "HEAD").is_file() and (parent / "objects").is_dir() and (parent / "refs").is_dir():
            raise MissionError("La base debe quedar fuera de un árbol de Git")


def mission_path(mission_id: str, db: str | Path | None = None) -> Path:
    """Devuelve la ruta canónica de la base sin crearla."""
    validate_id(mission_id, "id de misión")
    home = local_path(forja_home()) if db is None else None
    raw = home / "missions" / mission_id / "mission.sqlite3" if home is not None else db
    path = local_path(raw, root=home)
    lexical = Path(raw).absolute()
    _outside_git(lexical)
    if path != lexical:
        _outside_git(path)
    if lexical.is_symlink() and path.parent != lexical.parent.resolve():
        raise MissionError("El enlace de la base sale del directorio autorizado")
    _check_single_file(path)
    return path


def _check_single_file(path: Path) -> None:
    try:
        info = path.stat()
    except FileNotFoundError:
        return
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise MissionError("La base debe ser un archivo regular sin enlaces duros")


def private_directory(path: Path) -> Path:
    """Ubicación estable para lock y capturas. No crea el directorio."""
    private = path.with_name(path.name + ".private")
    if local_path(private) != private:
        raise MissionError("El directorio privado debe ser adyacente a la base y sin alias")
    return private


def _connect(path: Path, mode: str) -> sqlite3.Connection:
    conn = sqlite3.connect(
        f"{path.as_uri()}?mode={mode}", uri=True, isolation_level=None, timeout=SQLITE_TIMEOUT
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA recursive_triggers = ON")
    return conn


@contextmanager
def write_transaction(conn: sqlite3.Connection):
    """Ejecuta una operación atómica, incluso cuando falla el commit."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.commit()
    except BaseException:
        conn.rollback()
        raise


def read_mission(conn: sqlite3.Connection) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM mission WHERE singleton = 1").fetchone()
    if row is None:
        raise MissionError("La base carece de identidad de misión")
    return row


def append_event(
    conn: sqlite3.Connection, kind: str, data: dict, *,
    task_id: str | None = None, attempt_id: str | None = None,
) -> None:
    conn.execute(
        "INSERT INTO event (at, kind, task_id, attempt_id, data_json) VALUES (?, ?, ?, ?, ?)",
        (datetime.now(timezone.utc).isoformat(), kind, task_id, attempt_id, json_object(data, "evento")),
    )


def _revision(conn: sqlite3.Connection, path: Path, *, initializing: bool = False) -> int:
    application_id = conn.execute("PRAGMA application_id").fetchone()[0]
    version = conn.execute("PRAGMA user_version").fetchone()[0]
    if initializing and (application_id, version) == (0, 0) and path.stat().st_size == 0:
        return 0
    if application_id != APPLICATION_ID:
        raise MissionError("La base no tiene formato de misión FORJA")
    if not 1 <= version <= len(MIGRATIONS):
        raise MissionError(f"Versión de esquema no compatible: {version}")
    return version


def _check_identity(conn: sqlite3.Connection, mission_id: str) -> sqlite3.Row:
    mission = read_mission(conn)
    if mission["id"] != mission_id:
        raise MissionError("El ID solicitado no coincide con el de la base")
    project = local_path(mission["project_root"])
    scope = local_path(mission["scope_root"])
    handoff = local_path(mission["handoff_path"], root=project)
    if (str(project), str(scope), str(handoff)) != tuple(
        mission[field] for field in ("project_root", "scope_root", "handoff_path")
    ):
        raise MissionError("El alcance registrado ya no coincide con las rutas canónicas")
    return mission


def _backup(path: Path, version: int) -> None:
    fd, filename = tempfile.mkstemp(prefix=f"{path.name}.v{version}-", suffix=".sqlite3", dir=path.parent)
    os.close(fd)
    try:
        with closing(_connect(path, "ro")) as source, closing(sqlite3.connect(filename)) as target:
            source.backup(target)
    except BaseException:
        Path(filename).unlink(missing_ok=True)
        raise


def _migrate(conn: sqlite3.Connection, path: Path, version: int) -> None:
    if version == len(MIGRATIONS):
        return
    if version:
        _backup(path, version)
    for revision, migrate in enumerate(MIGRATIONS[version:], version + 1):
        migrate(conn)
        conn.execute(f"PRAGMA user_version = {revision}")


def _check_journal(conn: sqlite3.Connection) -> None:
    if conn.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
        raise MissionError("La base requiere un journal local de rollback en modo DELETE")


def _prepare_write(conn: sqlite3.Connection, path: Path, mission_id: str) -> None:
    version = _revision(conn, path)
    _check_journal(conn)
    _check_identity(conn, mission_id)
    _migrate(conn, path, version)


def init_mission(path: str | Path, mission_id: str, manifest: dict) -> None:
    """Registra la identidad completa o comprueba que coincide con la existente."""
    from .quota import validate_policy

    path = mission_path(mission_id, path)
    required = {"project_root", "scope_root", "handoff_path", "base_sha"}
    optional = {"max_parallel", "quota_policy"}
    if not isinstance(manifest, dict) or not required <= manifest.keys() <= required | optional:
        raise MissionError("Campos de manifiesto de misión inválidos")
    project = local_path(manifest["project_root"])
    scope_value = manifest["scope_root"]
    scope = local_path(scope_value, root=None if Path(str(scope_value)).is_absolute() else project)
    handoff = local_path(manifest["handoff_path"], root=project)
    if not project.is_dir() or not scope.is_dir() or not handoff.is_file():
        raise MissionError("Las raíces y el archivo de misión deben existir")
    base_sha = validate_sha(manifest["base_sha"])
    parallel = manifest.get("max_parallel", 1)
    if type(parallel) is not int or not 1 <= parallel <= 8:
        raise MissionError("max_parallel debe ser un entero entre 1 y 8")
    quota_policy = manifest.get("quota_policy", {})
    policy = json_object(quota_policy, "quota_policy")
    try:
        validate_policy(quota_policy)
    except ValueError as exc:
        raise MissionError(str(exc)) from exc
    identity = (mission_id, str(project), str(scope), str(handoff), base_sha, parallel, policy)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not path.exists():
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
    _check_single_file(path)
    with closing(_connect(path, "rw")) as conn, write_transaction(conn):
        version = _revision(conn, path, initializing=True)
        _check_journal(conn)
        if version:
            stored = _check_identity(conn, mission_id)
            if tuple(stored[field] for field in IDENTITY_FIELDS) != identity:
                raise MissionError("El manifiesto no coincide con la identidad y configuración registradas")
        _migrate(conn, path, version)
        if not version:
            conn.execute(f"PRAGMA application_id = {APPLICATION_ID}")
            conn.execute(
                """INSERT INTO mission
                   (singleton, id, project_root, scope_root, handoff_path, base_sha,
                    max_parallel, quota_policy_json) VALUES (1, ?, ?, ?, ?, ?, ?, ?)""",
                identity,
            )


@contextmanager
def _existing_connection(path: str | Path, mission_id: str, write: bool):
    path = mission_path(mission_id, path)
    if not path.is_file():
        raise FileNotFoundError(f"No existe la base para la misión {mission_id}")
    with closing(_connect(path, "rw" if write else "ro")) as conn:
        yield path, conn


@contextmanager
def mission_transaction(path: str | Path, mission_id: str):
    """Ejecuta una operación de escritura junto con las migraciones pendientes."""
    with _existing_connection(path, mission_id, True) as (path, conn), write_transaction(conn):
        _prepare_write(conn, path, mission_id)
        yield conn


@contextmanager
def open_mission(path: str | Path, mission_id: str, *, write: bool = False):
    """Abre una instantánea de lectura o una conexión de escritura en autocommit."""
    with _existing_connection(path, mission_id, write) as (path, conn):
        if write:
            with write_transaction(conn):
                _prepare_write(conn, path, mission_id)
        else:
            conn.execute("BEGIN")
            version = _revision(conn, path)
            _check_journal(conn)
            if version != len(MIGRATIONS):
                raise MissionError("La base requiere una migración mediante apertura de escritura")
            _check_identity(conn, mission_id)
        yield conn
