"""Resolución, instalación y ejecución del OpenSpec fijado por FORJA."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from forja.quota.config import forja_home


VENDOR = Path(__file__).with_name("vendor")
PACKAGE_PATH = Path("node_modules", "@fission-ai", "openspec")
ENTRY_POINT = Path("bin", "openspec.js")
QUIET_ENV = {
    "OPENSPEC_TELEMETRY": "0",
    "DO_NOT_TRACK": "1",
    "OPENSPEC_NO_UPDATE_CHECK": "1",
    "OPENSPEC_NO_ANIMATION": "1",
    "OPENSPEC_NO_COMPLETIONS": "1",
    "NO_COLOR": "1",
}


class OpenSpecError(ValueError):
    """Error de configuración o ejecución de la dependencia interna."""


@dataclass(frozen=True)
class Pin:
    version: str
    node_engine: str

    @property
    def install_dir(self) -> Path:
        return forja_home().resolve() / "openspec" / self.version


@dataclass(frozen=True)
class Installation:
    path: Path
    source: str


@dataclass(frozen=True)
class Node:
    path: Path
    version: str


def _json_file(path: Path) -> dict:
    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict):
        raise ValueError(f"{path} debe contener un objeto JSON")
    return document


def read_pin() -> Pin:
    try:
        package = _json_file(VENDOR / "package-lock.json")["packages"][PACKAGE_PATH.as_posix()]
        version, engine = package["version"], package["engines"]["node"]
        if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version) or not re.fullmatch(
            r">=[0-9]+\.[0-9]+\.[0-9]+", engine
        ):
            raise ValueError("versión o engines.node inválidos")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise OpenSpecError(f"No se pudo leer la versión fijada de OpenSpec: {exc}") from exc
    return Pin(version, engine)


def _run(
    argv: list[str], *, cwd: Path | None, timeout: int, env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            argv, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8",
            errors="replace", timeout=timeout, shell=False, env={**os.environ, **QUIET_ENV, **(env or {})},
        )
    except subprocess.TimeoutExpired as exc:
        raise OpenSpecError(f"{Path(argv[0]).name} superó el plazo de {timeout} s") from exc
    except OSError as exc:
        raise OpenSpecError(f"No se pudo ejecutar {argv[0]}: {exc}. Consulta forja setup --check") from exc


def probe_node() -> Node:
    executable = shutil.which(os.environ.get("FORJA_NODE") or "node")
    if executable is None or Path(executable).suffix.lower() in (".cmd", ".bat", ".ps1"):
        raise OpenSpecError("Node no está disponible. Configura FORJA_NODE o consulta forja setup --check")
    # Mantener el directorio de instalación usado para encontrar npm, incluso si node es un enlace.
    path = Path(executable).absolute()
    result = _run([str(path), "--version"], cwd=None, timeout=10)
    if result.returncode or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", result.stdout.strip()):
        raise OpenSpecError("No se pudo determinar una versión estable de Node. Consulta forja setup --check")
    return Node(path, result.stdout.strip()[1:])


def check_node(node: Node, pin: Pin) -> None:
    current = tuple(map(int, node.version.split(".")))
    minimum = tuple(map(int, pin.node_engine[2:].split(".")))
    if current < minimum:
        raise OpenSpecError(f"Node {node.version} no cumple {pin.node_engine}. Actualiza Node y ejecuta forja setup")


def _package_problem(path: Path, version: str) -> str | None:
    try:
        declared = _json_file(path / "package.json").get("version")
        if declared != version:
            return f"versión declarada {declared!r}; se requiere {version}"
        if not (path / ENTRY_POINT).is_file():
            return f"falta {ENTRY_POINT.as_posix()}"
    except (OSError, ValueError) as exc:
        return f"package.json no disponible o inválido ({exc})"
    return None


def resolve_installation(pin: Pin) -> tuple[Installation | None, list[str]]:
    candidates = []
    if override := os.environ.get("FORJA_OPENSPEC"):
        candidates.append(("FORJA_OPENSPEC", Path(override)))
    candidates.append(("managed", pin.install_dir / PACKAGE_PATH))
    if os.name == "nt" and (appdata := os.environ.get("APPDATA")):
        candidates.append(("npm-global", Path(appdata) / "npm" / PACKAGE_PATH))

    rejected = []
    for source, candidate in candidates:
        path = candidate.resolve()
        if source != "FORJA_OPENSPEC" and not path.exists():
            continue
        problem = _package_problem(path, pin.version)
        if problem is None:
            return Installation(path, source), rejected
        rejected.append(f"{source} ({path}): {problem}")
    return None, rejected


@dataclass(frozen=True)
class OpenSpec:
    node: Node
    installation: Installation

    def run(self, args: list[str], *, cwd: Path, state_dir: Path | None = None) -> subprocess.CompletedProcess[str]:
        """Ejecuta OpenSpec. `state_dir` usa un estado global descartable en lugar del de FORJA."""
        cwd = cwd.resolve()
        env = _isolated_env(state_dir)
        if args[0] not in ("--version", "--help", "help"):
            self._check_root(cwd, env, creating=args[0] == "init")
        entry = self.installation.path / ENTRY_POINT
        return _run([str(self.node.path), str(entry), *args], cwd=cwd, timeout=120, env=env)

    def _check_root(self, root: Path, env: dict[str, str], *, creating: bool) -> None:
        directory = root / "openspec"
        layouts = [directory, directory / "changes", directory / "specs"]
        for path in layouts:
            if path.resolve() != path:
                raise OpenSpecError(f"La ruta de OpenSpec debe ser directa: {path}")
        if not directory.is_dir() and not creating:
            raise OpenSpecError(f"No existe el directorio {directory}. Consulta forja adopt")
        for config in (directory / "config.yaml", directory / "config.yml"):
            if config.exists():
                if config.resolve() != config or not config.is_file():
                    raise OpenSpecError(f"La configuración de OpenSpec debe ser un archivo directo: {config}")
                self._check_store(root, env)
                return
        # OpenSpec puede saltarse un directorio vacío y elegir la raíz de un ancestro.
        if not creating and not any(
            path.is_dir() and not (path / ".openspec-store" / "store.yaml").exists()
            for path in layouts[1:]
        ):
            raise OpenSpecError(f"Raíz de OpenSpec incompleta: {directory} requiere config.yaml, changes/ o specs/")

    def _check_store(self, root: Path, env: dict[str, str]) -> None:
        # Reutilizar el parser fijado de OpenSpec para reconocer también las formas YAML no simples.
        module = (self.installation.path / "dist" / "core" / "project-config.js").as_uri()
        script = (
            "const {readStorePointer} = await import(process.argv[1]);\n"
            "const pointer = readStorePointer(process.cwd());\n"
            "console.log(JSON.stringify(pointer));"
        )
        result = _run(
            [str(self.node.path), "--input-type=module", "-e", script, module],
            cwd=root, env=env, timeout=10,
        )
        if result.returncode:
            raise OpenSpecError(f"No se pudo comprobar la configuración de OpenSpec: {result.stderr.strip()}")
        pointer = json.loads(result.stdout)
        if "value" in pointer or pointer.get("malformed") == "non_string":
            raise OpenSpecError(f"Quita store: de {pointer['filePath']} para usar la raíz local con forja change")
        if pointer.get("malformed"):
            raise OpenSpecError(f"No se pudo leer la configuración YAML de OpenSpec: {pointer['filePath']}")


def user_schema_dir(name: str) -> Path:
    """Ruta donde OpenSpec buscaría un esquema de usuario dentro del área aislada de FORJA."""
    return forja_home().resolve() / "openspec" / "xdg" / "data" / "openspec" / "schemas" / name


def _isolated_env(base: Path | None = None) -> dict[str, str]:
    xdg = (base.resolve() if base is not None else forja_home().resolve() / "openspec" / "xdg")
    paths = {"XDG_CONFIG_HOME": xdg / "config", "XDG_DATA_HOME": xdg / "data"}
    for path in paths.values():
        if path.resolve() != path:
            raise OpenSpecError(f"La ruta de aislamiento de OpenSpec debe ser directa: {path}")
        path.mkdir(parents=True, exist_ok=True)
    return {key: str(path) for key, path in paths.items()}


def resolve_openspec() -> OpenSpec:
    """Prepara el ejecutor fijado para change, diagnóstico o adopción."""
    pin = read_pin()
    node = probe_node()
    check_node(node, pin)
    installation, rejected = resolve_installation(pin)
    if installation is None:
        details = f" ({' · '.join(rejected)})" if rejected else ""
        raise OpenSpecError(f"OpenSpec {pin.version} no está disponible{details}. Ejecuta forja setup")
    return OpenSpec(node, installation)


def _npm_cli(node: Node) -> Path:
    for directory in dict.fromkeys((node.path.parent, node.path.resolve().parent)):
        for path in (
            directory / "node_modules" / "npm" / "bin" / "npm-cli.js",
            directory.parent / "lib" / "node_modules" / "npm" / "bin" / "npm-cli.js",
            directory.parent / "share" / "nodejs" / "npm" / "bin" / "npm-cli.js",
        ):
            if path.is_file():
                return path.resolve()
    raise OpenSpecError(f"No se encontró npm-cli.js junto a {node.path}. Instala Node con npm para forja setup")


def _publish(pin: Pin, staging: Path, target: Path) -> bool:
    lock = target.with_name(f".{target.name}.lock")
    with lock.open("a+b") as handle:
        # El sistema operativo libera el bloqueo también si setup se interrumpe.
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        if _package_problem(target / PACKAGE_PATH, pin.version) is None:
            return False
        previous = staging.with_name("previous")
        if target.exists():
            target.rename(previous)
        try:
            staging.rename(target)
        except OSError:
            if previous.exists():
                previous.rename(target)
            raise
    return True


def install_managed(pin: Pin, node: Node) -> bool:
    """Instala en un área temporal y publica el runtime tras un npm ci correcto."""
    target = pin.install_dir
    if target.resolve() != target or (target.exists() and not target.is_dir()):
        raise OpenSpecError(f"La ruta de instalación gestionada no es un directorio directo: {target}")
    if _package_problem(target / PACKAGE_PATH, pin.version) is None:
        return False
    npm = _npm_cli(node)
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=f".{pin.version}-", dir=target.parent) as temp:
        staging = Path(temp) / "runtime"
        staging.mkdir()
        for name in ("package.json", "package-lock.json"):
            shutil.copyfile(VENDOR / name, staging / name)
        result = _run(
            [str(node.path), str(npm), "ci", "--ignore-scripts", "--no-audit", "--no-fund",
             "--cache", str(target.parent / ".npm-cache")],
            cwd=staging, timeout=300,
        )
        if result.returncode:
            detail = result.stderr.strip() or result.stdout.strip() or f"código {result.returncode}"
            raise OpenSpecError(f"npm ci falló: {detail}")
        if problem := _package_problem(staging / PACKAGE_PATH, pin.version):
            raise OpenSpecError(f"npm ci no dejó el OpenSpec fijado: {problem}")
        return _publish(pin, staging, target)
