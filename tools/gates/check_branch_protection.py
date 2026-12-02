"""Valida evidencia exportada de la protección de rama en GitHub."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REQUIRED_CHECKS = {
    "phase-gates / security-review",
    "phase-gates / validate",
    "phase-gates / attested-gate",
}


def validate_branch_protection(
    path: Path,
    *,
    expected_repository: str,
    expected_branch: str,
) -> list[str]:
    """Comprueba que la respuesta GitHub acredita las reglas mínimas requeridas."""
    errors: list[str] = []
    try:
        raw_evidence = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"No se puede leer la evidencia de protección: {exc}"]
    if not isinstance(raw_evidence, dict):
        return ["La evidencia de protección debe ser un objeto JSON."]
    evidence: dict[str, Any] = raw_evidence
    if evidence.get("status") != "VERIFIED":
        return ["La evidencia de protección no está marcada VERIFIED."]
    if evidence.get("repository") != expected_repository:
        errors.append("La protección exportada pertenece a otro repositorio.")
    if evidence.get("branch") != expected_branch:
        errors.append("La protección exportada pertenece a otra rama.")
    protection = evidence.get("protection")
    if not isinstance(protection, dict):
        return errors + ["Falta la respuesta original de protección de GitHub."]
    checks = protection.get("required_status_checks") or {}
    if not isinstance(checks, dict):
        errors.append("Faltan checks requeridos o actualización estricta de rama.")
    else:
        contexts = checks.get("contexts", [])
        if (
            not isinstance(contexts, list)
            or not all(isinstance(context, str) for context in contexts)
            or not checks.get("strict")
            or not REQUIRED_CHECKS.issubset(set(contexts))
        ):
            errors.append("Faltan checks requeridos o actualización estricta de rama.")
    reviews = protection.get("required_pull_request_reviews") or {}
    approval_count = (
        reviews.get("required_approving_review_count", 0) if isinstance(reviews, dict) else 0
    )
    if (
        isinstance(approval_count, bool)
        or not isinstance(approval_count, int)
        or approval_count < 1
    ):
        errors.append("Se exige al menos una aprobación de pull request.")
    conversation_resolution = protection.get("required_conversation_resolution") or {}
    if not isinstance(conversation_resolution, dict) or not conversation_resolution.get(
        "enabled", False
    ):
        errors.append("La resolución de conversaciones debe ser obligatoria.")
    for key in ("enforce_admins",):
        setting = protection.get(key) or {}
        if not isinstance(setting, dict) or not setting.get("enabled", False):
            errors.append("El bypass de administradores no está deshabilitado.")
    for key in ("allow_force_pushes", "allow_deletions"):
        setting = protection.get(key) or {}
        if not isinstance(setting, dict) or setting.get("enabled", True):
            errors.append(f"La regla {key} debe estar deshabilitada.")
    return errors


def main(argv: list[str] | None = None) -> int:
    """Valida un archivo de protección exportado y falla si falta un control."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--branch", default="main")
    args = parser.parse_args(argv)
    errors = validate_branch_protection(
        args.input,
        expected_repository=args.repository,
        expected_branch=args.branch,
    )
    if errors:
        for error in errors:
            print(f"BLOCKED: {error}")
        return 1
    print("PASS: protección de rama verificada.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
