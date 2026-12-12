"""Executes the file, Git and SQLite backup and restoration for this retirement."""

import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import stat
import subprocess
import sys
import tarfile
import tempfile
from contextlib import closing


ROOTS = {
    "oficial": Path(r"D:\dev\central-agentes-lab"),
    "v13": Path(r"D:\dev\worktrees\dw-forge-integration-13"),
    "v12": Path(r"D:\dev\worktrees\dw-forge-local-worker-12"),
    "v11": Path(r"D:\dev\worktrees\dw-forge-local-worker-11"),
}
DELEGATION = ".runtime/delegations/5b2a007f-2795-4318-a10c-429a809d3c1f/worktree"
SQLITE = {".sqlite", ".sqlite3", ".db"}
EFS = 0x4000


def check_path(path, encrypted=False):
    info = path.lstat()
    if info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise RuntimeError(f"Punto de reanálisis fuera del respaldo: {path}")
    if encrypted and not info.st_file_attributes & EFS:
        raise RuntimeError(f"Objeto sin cifrado EFS: {path}")
    return info


def tree(root, encrypted=False):
    stack = [root]
    while stack:
        path = stack.pop()
        info = check_path(path, encrypted)
        yield path, info
        if stat.S_ISDIR(info.st_mode):
            stack.extend(sorted(path.iterdir(), reverse=True))
        elif not stat.S_ISREG(info.st_mode):
            raise RuntimeError(f"Tipo de archivo inesperado: {path}")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(repo, *args, input_text=None):
    command = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false",
               f"--git-dir={repo}", *map(str, args)]
    raw_input = input_text.encode("utf-8") if input_text is not None else None
    result = subprocess.run(command, input=raw_input,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"Git {args[0]} falló en {repo}: {detail}")
    return result.stdout.decode("utf-8").splitlines()


def ensure_worktrees():
    actual = {Path(line[9:]).resolve(strict=True) for line in
              git(ROOTS["oficial"] / ".git", "worktree", "list", "--porcelain")
              if line.startswith("worktree ")}
    expected = {*ROOTS.values(), ROOTS["oficial"] / DELEGATION}
    if actual != expected:
        raise RuntimeError("Cambió el inventario de worktrees de DW Forge")


def sensitive(path):
    name = path.name.lower()
    return (name == ".env" or name.startswith(".env.") or name in {
        ".git-credentials", ".netrc", "_netrc", ".npmrc", ".pypirc", "auth.json",
        "config", "config.worktree",
    } or name.startswith("credentials") or path.suffix.lower() in {".pem", ".pfx", ".key"}
        or ("token" in name and path.suffix.lower() == ".json"))


def archive_tree(source, archive_path, restricted_path):
    dirs, files, repositories = [], {}, []
    with tarfile.open(archive_path, "x:gz", compresslevel=1, dereference=True) as archive, \
            tarfile.open(restricted_path, "x:gz", compresslevel=1, dereference=True) as restricted:
        for path, info in tree(source):
            name = path.relative_to(source).as_posix()
            compressed = restricted if sensitive(path) and stat.S_ISREG(info.st_mode) else archive
            details = compressed.gettarinfo(str(path), arcname=name)
            if details.isdir():
                dirs.append(name)
                compressed.addfile(details)
                if path.name.lower().endswith(".git") and (path / "HEAD").is_file():
                    repositories.append(path)
                continue
            if not details.isfile():
                raise RuntimeError(f"No se archivó el objeto como archivo regular: {path}")
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
                stream.seek(0)
                compressed.addfile(details, stream)
            after = path.stat()
            if (info.st_size, info.st_mtime_ns, info.st_ino) != (
                after.st_size, after.st_mtime_ns, after.st_ino
            ):
                raise RuntimeError(f"Archivo cambiado durante la captura: {path}")
            files[name] = digest
    print(f"{source.name}: {len(files)} archivos, {len(dirs)} directorios", flush=True)
    return files, dirs, repositories


def restore_tree(target, archives, files, directories):
    target.mkdir()
    for path in archives:
        check_path(path, encrypted=True)
        with tarfile.open(path, "r:gz") as archive:
            archive.extractall(target, filter="data")
    restored_files, restored_dirs = {}, set()
    for path, info in tree(target, encrypted=True):
        relative = path.relative_to(target).as_posix()
        if stat.S_ISDIR(info.st_mode):
            restored_dirs.add(relative)
        else:
            restored_files[relative] = sha256(path)
    if restored_files != files or restored_dirs != set(directories):
        raise RuntimeError(f"El árbol restaurado difiere del inventario fuente: {target}")


def bundle_repo(source, number, packet, restored, stage):
    name = f"repo-{number:02}"
    mirror = stage / f"{name}.git"
    destination = restored / f"{name}.git"
    bundle = packet / f"{name}.bundle"
    object_format, = git(source, "rev-parse", "--show-object-format")
    objects, = git(source, "rev-parse", "--path-format=absolute", "--git-path", "objects")
    git(mirror, "init", "--bare", f"--object-format={object_format}", mirror)
    (mirror / "objects" / "info" / "alternates").write_bytes(
        (Path(objects).as_posix() + "\n").encode("utf-8"),
    )
    refs = git(source, "for-each-ref", "--format=%(objectname) %(refname)")
    symbolic = [line.split() for line in git(source, "for-each-ref", "--format=%(refname) %(symref)")
                if len(line.split()) == 2]
    worktrees = git(source, "worktree", "list", "--porcelain")
    heads = {line[5:] for line in worktrees if line.startswith("HEAD ")}
    refs.extend(f"{sha} refs/heads/rescate-retirada/{sha}" for sha in sorted(heads)
                if sha.strip("0"))
    if not refs:
        raise RuntimeError(f"Repositorio inventariado sin referencias: {source}")
    ref_pairs = [line.split() for line in refs]
    git(mirror, "update-ref", "--stdin",
        input_text="".join(f"create {ref} {sha}\n" for sha, ref in ref_pairs))
    git(mirror, "bundle", "create", bundle, "--all")
    check_path(bundle, encrypted=True)
    git(destination, "init", "--bare", f"--object-format={object_format}", destination)
    git(destination, "bundle", "verify", bundle)
    git(destination, "fetch", "--no-tags", bundle, "+refs/*:refs/*")
    for ref, target in symbolic:
        git(destination, "symbolic-ref", ref, target)
    if set(git(destination, "for-each-ref", "--format=%(objectname) %(refname)")) != set(refs):
        raise RuntimeError(f"Refs diferentes tras restaurar {source}")
    git(destination, "fsck", "--full")
    return {"source": str(source), "bundle": bundle.name, "format": object_format,
            "refs": refs, "symbolic": symbolic, "worktrees": worktrees}


def sqlite_backups(restored_trees, packet, restored):
    databases = sorted(path for path, _ in tree(restored_trees, encrypted=True)
                       if path.is_file() and path.suffix.lower() in SQLITE)
    if len(databases) < 69:
        raise RuntimeError("Faltan bases SQLite del inventario original")
    results = []
    for path in databases:
        relative = path.relative_to(restored_trees)
        backup, target = packet / relative, restored / relative
        backup.parent.mkdir(parents=True, exist_ok=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as src:
            src.execute("PRAGMA query_only=ON")
            with closing(sqlite3.connect(backup)) as dst:
                src.backup(dst)
                if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                    raise RuntimeError(f"SQLite dañada: {relative}")
        check_path(backup, encrypted=True)
        shutil.copy2(backup, target)
        check_path(target, encrypted=True)
        if sha256(target) != sha256(backup):
            raise RuntimeError(f"SHA-256 distinto tras restaurar SQLite: {relative}")
        with closing(sqlite3.connect(target.as_uri() + "?mode=ro&immutable=1", uri=True)) as dst:
            if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise RuntimeError(f"SQLite restaurada dañada: {relative}")
        results.append(relative.as_posix())
    return results


def check_vault(run_root):
    for parent in (run_root.parent, run_root):
        check_path(parent, encrypted=True)
    if run_root.parent != Path(r"D:\DW-Forge-Custodia"):
        raise RuntimeError("Ruta de custodia inesperada")
    ensure_worktrees()


def run(run_root):
    check_vault(run_root)
    packet, restricted = run_root / "paquete", run_root / "configuracion-restringida"
    stage, restored = run_root / "temporal", run_root / "restauracion"
    restored_trees = restored / "arboles"
    for path in (packet, restricted, stage, restored, restored_trees):
        path.mkdir()
        check_path(path, encrypted=True)
    repositories = []
    totals = {}
    for key, source in ROOTS.items():
        archive, secured = packet / f"{key}.tar.gz", restricted / f"{key}.tar.gz"
        files, directories, git_dirs = archive_tree(source, archive, secured)
        repositories.extend(git_dirs)
        (packet / f"{key}.sha256.json").write_text(json.dumps(files, ensure_ascii=False),
                                                   encoding="utf-8")
        restore_tree(restored_trees / key, (archive, secured), files, directories)
        totals[key] = {"files": len(files), "directories": len(directories)}
    finish(run_root, repositories, totals, stage)


def resume_git(run_root):
    check_vault(run_root)
    if (run_root / "verificado.json").exists():
        raise RuntimeError("La custodia ya está verificada")
    # La primera pasada de esta custodia llegó a update-ref después de restaurar los cuatro
    # árboles. Reanudar desde ese punto con un directorio Git temporal nuevo.
    packet, restored_trees = run_root / "paquete", run_root / "restauracion" / "arboles"
    totals, repositories = {}, []
    for key, source in ROOTS.items():
        target = restored_trees / key
        files = set(json.loads((packet / f"{key}.sha256.json").read_text(encoding="utf-8")))
        restored_files, directories = set(), 0
        for path, info in tree(target, encrypted=True):
            relative = path.relative_to(target)
            if stat.S_ISDIR(info.st_mode):
                directories += 1
                if path.name.lower().endswith(".git") and (path / "HEAD").is_file():
                    repositories.append(source / relative)
            else:
                restored_files.add(relative.as_posix())
        if restored_files != files:
            raise RuntimeError(f"Cambió el árbol ya restaurado: {target}")
        totals[key] = {"files": len(files), "directories": directories}
    stage = Path(tempfile.mkdtemp(prefix="git-reanudado-", dir=run_root / "temporal"))
    finish(run_root, repositories, totals, stage)


def finish(run_root, repositories, totals, stage):
    packet, restricted = run_root / "paquete", run_root / "configuracion-restringida"
    restored = run_root / "restauracion"
    restored_trees = restored / "arboles"
    restored_git = Path(tempfile.mkdtemp(prefix="repositorios-", dir=restored))
    if len(repositories) < 24:
        raise RuntimeError("Faltan repositorios Git del inventario")
    repos = [bundle_repo(repo, number, packet, restored_git, stage)
             for number, repo in enumerate(repositories, start=1)]
    print(f"Repositorios Git restaurados y verificados: {len(repos)}", flush=True)
    (packet / "repositorios.json").write_text(json.dumps(repos, indent=2), encoding="utf-8")
    databases = sqlite_backups(restored_trees, packet / "sqlite", restored / "sqlite")
    print(f"SQLite restauradas con integridad verificada: {len(databases)}", flush=True)
    (packet / "sqlite.json").write_text(json.dumps(databases, indent=2), encoding="utf-8")
    manifest = run_root / "SHA256.csv"
    with manifest.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("Ruta", "SHA256"))
        for directory in (packet, restricted):
            for path, info in tree(directory, encrypted=True):
                if stat.S_ISREG(info.st_mode):
                    writer.writerow((path.relative_to(run_root).as_posix(), sha256(path)))
    check_path(manifest, encrypted=True)
    with manifest.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if sha256(run_root / row["Ruta"]) != row["SHA256"]:
                raise RuntimeError("Manifiesto SHA-256 no reproducible")
    report = {"files": totals, "repositories": len(repos), "sqlite": len(databases),
              "manifest_sha256": sha256(manifest)}
    (run_root / "verificado.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    (resume_git if sys.argv[2:] == ["--continuar-git"] else run)(Path(sys.argv[1]))
