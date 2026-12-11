"""Adaptador shell de FORJA para planes locales de confianza y argv literal."""

from pathlib import Path

from .process import Command, prepare_command


def prepare(config: dict, scope: Path) -> Command:
    """Prepara el comando shell declarado para el supervisor común."""
    return prepare_command(
        config["argv"], cwd=config["cwd"], write_root=config["write_root"],
        scope=scope, timeout=config["timeout"],
    )
