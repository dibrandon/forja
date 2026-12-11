"""Exclusión no bloqueante de runners cooperantes por base SQLite.

Precedente: DW Forge (central-agentes-lab),
088d77b89808a763be3d874a330ff079ef1e2c00, job_store.py:34–82: lock del
sistema operativo mantenido durante el ciclo y liberado al morir el dueño.
"""

from contextlib import contextmanager
import errno
import os
import stat

from . import MissionError
from .db import mission_path, private_directory


class RunnerBusy(MissionError):
    """Otro runner ya posee la base."""


if os.name == "nt":
    import msvcrt

    def _lock(fd):
        # Windows permite bloquear un byte más allá del final del archivo.
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)

    def _unlock(fd):
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)

else:
    import fcntl

    def _lock(fd):
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _unlock(fd):
        fcntl.flock(fd, fcntl.LOCK_UN)


def _check_file(path, fd):
    named = path.lstat()
    opened = os.fstat(fd)
    if (
        not stat.S_ISREG(named.st_mode) or opened.st_nlink != 1
        or getattr(named, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        or not os.path.samestat(named, opened)
    ):
        raise MissionError("El lock debe ser un archivo regular estable sin alias")


@contextmanager
def runner_lock(path, mission_id):
    """Mantiene el lock estable hasta salir y devuelve la ruta canónica."""
    database = mission_path(mission_id, path)
    if not database.is_file():
        raise FileNotFoundError(f"No existe la base para la misión {mission_id}")
    private = private_directory(database)
    private.mkdir(mode=0o700, exist_ok=True)
    lock_path = private / "runner.lock"
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(lock_path, flags, 0o600)
    try:
        _check_file(lock_path, fd)
        try:
            _lock(fd)
        except OSError as exc:
            if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise
            raise RunnerBusy("La base ya tiene un runner activo") from exc
        try:
            _check_file(lock_path, fd)
            yield database
        finally:
            _unlock(fd)
    finally:
        os.close(fd)
