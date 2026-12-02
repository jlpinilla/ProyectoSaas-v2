"""Funciones compartidas para validar manifiestos y evidencias de fase."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any


def sha256_file(path: Path) -> str:
    """Calcula el SHA-256 de un archivo leyendo bloques para limitar memoria."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    """Lee un objeto JSON y rechaza documentos cuya raíz no sea un objeto."""
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"La raíz de {path} debe ser un objeto JSON.")
    return value


def git_value(root: Path, *arguments: str) -> str | None:
    """Obtiene un valor Git y devuelve None si el directorio no es un repositorio válido."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *arguments],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def current_commit(root: Path) -> str | None:
    """Devuelve el commit exacto del checkout actual."""
    return git_value(root, "rev-parse", "HEAD")


def current_branch(root: Path) -> str | None:
    """Devuelve la rama local o la rama fuente declarada por GitHub Actions."""
    if os.environ.get("GITHUB_ACTIONS", "").lower() == "true":
        return os.environ.get("GITHUB_HEAD_REF") or os.environ.get("GITHUB_REF_NAME")
    return git_value(root, "symbolic-ref", "--short", "HEAD")


def current_repository(root: Path) -> str | None:
    """Devuelve owner/repository del workflow o remoto origin de Git."""
    from_environment = os.environ.get("GITHUB_REPOSITORY")
    if from_environment:
        return from_environment
    remote = git_value(root, "remote", "get-url", "origin")
    if not remote:
        return None
    match = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", remote)
    return match.group(1) if match else None


def is_within_root(root: Path, candidate: Path) -> bool:
    """Comprueba que una ruta resuelta permanece dentro del repositorio."""
    try:
        candidate.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True
