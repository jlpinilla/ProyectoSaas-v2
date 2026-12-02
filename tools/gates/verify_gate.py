"""Valida manifiestos de fase, hashes de evidencia y atestaciones CI."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import jsonschema

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tools.gates.common import (  # noqa: E402  # Permite ejecutar este archivo directamente desde R0.
    current_branch,
    current_commit,
    current_repository,
    is_within_root,
    load_json,
    sha256_file,
)  # noqa: E402  # Mantiene disponible la invocación directa exigida por R0.

REQUIRED_EVIDENCE = {
    "pytest",
    "ruff",
    "mypy",
    "security_scan",
    "dependency_scan",
    "secret_scan",
    "docstring_validation",
    "reuse_validation",
    "documentation",
    "branch_protection",
    "technical_debt",
    "workflow_validation",
}
SIGNER_WORKFLOW = ".github/workflows/phase-gates.yml"


def _validate_manifest(
    root: Path, phase: str, strict: bool
) -> tuple[list[str], dict[str, Any] | None]:
    """Valida estructura, hashes, identidad del checkout y requisitos de una fase."""
    errors: list[str] = []
    directory = root / "docs" / "gates" / phase
    manifest_path = directory / "manifest.json"
    debt_path = directory / "technical-debt.json"
    if not manifest_path.is_file():
        return [f"No existe el manifiesto requerido: {manifest_path}"], None
    try:
        manifest = load_json(manifest_path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return [f"No se puede leer el manifiesto: {exc}"], None
    schema_path = directory / "manifest.schema.json"
    if not schema_path.is_file():
        schema_path = root / "docs" / "gates" / "P00" / "manifest.schema.json"
    if not schema_path.is_file():
        errors.append("No se encontró el esquema para validar el manifiesto.")
    else:
        try:
            jsonschema.validate(manifest, load_json(schema_path))
        except (
            jsonschema.ValidationError,
            jsonschema.SchemaError,
            OSError,
            json.JSONDecodeError,
            ValueError,
        ) as exc:
            errors.append(f"El manifiesto no cumple su esquema: {exc}")

    if manifest.get("phase") != phase:
        errors.append("La fase del manifiesto no coincide con la fase solicitada.")
    if manifest.get("status") != "PASS":
        errors.append("El estado del manifiesto no es PASS.")
    if not re.fullmatch(r"[0-9a-f]{40,64}", str(manifest.get("commit", ""))):
        errors.append("El manifiesto no declara un hash de commit válido.")
    if not isinstance(manifest.get("branch"), str) or not manifest["branch"].strip():
        errors.append("El manifiesto no declara una rama.")
    if manifest.get("ci_attestation") != "ci-attestation.json":
        errors.append("La ruta de atestación del manifiesto no es válida.")

    evidence = manifest.get("evidence")
    if not isinstance(evidence, list):
        evidence = []
        errors.append("La lista evidence no es válida.")
    evidence_kinds: set[str] = set()
    for entry in evidence:
        if not isinstance(entry, dict):
            errors.append("Cada evidencia debe ser un objeto.")
            continue
        kind = entry.get("kind")
        relative_path = entry.get("path")
        expected_hash = entry.get("sha256")
        if not all(
            isinstance(value, str) and value for value in (kind, relative_path, expected_hash)
        ):
            errors.append("Cada evidencia necesita kind, path y sha256.")
            continue
        if (
            not isinstance(kind, str)
            or not isinstance(relative_path, str)
            or not isinstance(expected_hash, str)
        ):
            continue
        evidence_kinds.add(kind)
        candidate = root / relative_path
        if not is_within_root(root, candidate):
            errors.append(f"La evidencia sale del repositorio: {relative_path}")
            continue
        if not candidate.is_file():
            errors.append(f"Falta la evidencia declarada: {relative_path}")
            continue
        if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
            errors.append(f"Hash SHA-256 inválido para {relative_path}.")
            continue
        if sha256_file(candidate) != expected_hash:
            errors.append(f"Hash manipulado o desactualizado para {relative_path}.")

    if strict:
        if not evidence:
            errors.append("Un gate estricto exige evidencias verificables.")
        missing_kinds = REQUIRED_EVIDENCE - evidence_kinds
        if missing_kinds:
            errors.append("Faltan tipos de evidencia: " + ", ".join(sorted(missing_kinds)))
        commit = current_commit(root)
        branch = current_branch(root)
        if commit is None or branch is None:
            errors.append("No se pudo determinar commit y rama del repositorio actual.")
        else:
            if manifest.get("commit") != commit:
                errors.append("El PASS pertenece a otro commit.")
            if manifest.get("branch") != branch:
                errors.append("El PASS pertenece a otra rama.")
            repository = current_repository(root)
            if repository and manifest.get("repository") != repository:
                errors.append("El PASS pertenece a otro repositorio.")
        if not debt_path.is_file():
            errors.append("Falta technical-debt.json para esta fase.")
        else:
            try:
                debt = load_json(debt_path)
                debt_schema = directory / "technical-debt.schema.json"
                if not debt_schema.is_file():
                    debt_schema = root / "docs" / "gates" / "P00" / "technical-debt.schema.json"
                if not debt_schema.is_file():
                    errors.append("No se encontró el esquema para validar technical-debt.json.")
                else:
                    jsonschema.validate(debt, load_json(debt_schema))
                if debt.get("phase") != phase or debt.get("commit") != manifest.get("commit"):
                    errors.append("La deuda técnica no corresponde a fase y commit del manifiesto.")
                debt_items = debt.get("items")
                if not isinstance(debt_items, list):
                    errors.append("La lista items de deuda técnica no es válida.")
                    debt_items = []
                blockers = [
                    item
                    for item in debt_items
                    if isinstance(item, dict)
                    and item.get("status") != "resolved"
                    and item.get("classification") == "blocking"
                ]
                if blockers:
                    errors.append(f"Quedan {len(blockers)} bloqueos de deuda técnica sin resolver.")
                for item in debt_items:
                    if not isinstance(item, dict) or item.get("classification") != "blocking":
                        continue
                    if item.get("status") != "resolved":
                        continue
                    references = item.get("evidence")
                    if not isinstance(references, list) or not references:
                        errors.append(
                            f"El bloqueo {item.get('id', '(sin id)')} está resuelto sin evidencia."
                        )
                        continue
                    for reference in references:
                        if not isinstance(reference, str) or not reference:
                            errors.append("La evidencia de un bloqueo resuelto no es válida.")
                            continue
                        evidence_path = root / reference
                        if not is_within_root(root, evidence_path) or not evidence_path.is_file():
                            errors.append(
                                f"No existe evidencia verificable para el bloqueo: {reference}"
                            )
            except (
                jsonschema.ValidationError,
                jsonschema.SchemaError,
                OSError,
                json.JSONDecodeError,
                ValueError,
                TypeError,
            ) as exc:
                errors.append(f"No se puede validar technical-debt.json: {exc}")
        branch_evidence = next(
            (
                entry
                for entry in evidence
                if isinstance(entry, dict) and entry.get("kind") == "branch_protection"
            ),
            None,
        )
        if branch_evidence:
            try:
                from tools.gates.check_branch_protection import validate_branch_protection
            except ImportError as exc:
                errors.append(f"No se pudo cargar el validador de protección de rama: {exc}")
            else:
                proof_path_value = branch_evidence.get("path")
                if not isinstance(proof_path_value, str):
                    errors.append("La ruta de evidencia de protección de rama no es válida.")
                else:
                    proof_path = root / proof_path_value
                    if not is_within_root(root, proof_path):
                        errors.append("La evidencia de protección de rama sale del repositorio.")
                    else:
                        errors.extend(
                            validate_branch_protection(
                                proof_path,
                                expected_repository=current_repository(root)
                                or str(manifest.get("repository") or ""),
                                expected_branch=str(manifest.get("protected_branch") or "main"),
                            )
                        )

    return errors, manifest


def _verify_ci_attestation(root: Path, phase: str, manifest: dict[str, Any]) -> list[str]:
    """Exige metadatos CI ligados al manifiesto y una firma de GitHub verificable."""
    errors: list[str] = []
    manifest_path = root / "docs" / "gates" / phase / "manifest.json"
    attestation_path = root / "docs" / "gates" / phase / "ci-attestation.json"
    if not attestation_path.is_file():
        return ["Falta ci-attestation.json descargado desde el artefacto CI."]
    try:
        attestation = load_json(attestation_path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return [f"No se puede leer la evidencia CI: {exc}"]

    expected_commit = current_commit(root)
    expected_branch = current_branch(root)
    if attestation.get("phase") != phase:
        errors.append("La atestación CI pertenece a otra fase.")
    if attestation.get("commit") != expected_commit or manifest.get("commit") != expected_commit:
        errors.append("La atestación CI no corresponde al commit actual.")
    if attestation.get("branch") != expected_branch or manifest.get("branch") != expected_branch:
        errors.append("La atestación CI no corresponde a la rama actual.")
    if attestation.get("manifest_sha256") != sha256_file(manifest_path):
        errors.append("La atestación CI no corresponde al hash del manifiesto actual.")
    if attestation.get("conclusion") != "success" or not attestation.get("workflow_run_id"):
        errors.append("La evidencia CI no acredita una ejecución satisfactoria.")

    repository = current_repository(root)
    gh = shutil.which("gh")
    if not repository or not gh:
        errors.append(
            "Se requiere gh y un repositorio GitHub para validar la firma de la atestación."
        )
        return errors

    command = [
        gh,
        "attestation",
        "verify",
        str(attestation_path),
        "--repo",
        repository,
        "--signer-workflow",
        f"{repository}/{SIGNER_WORKFLOW}",
        "--format",
        "json",
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        errors.append("GitHub no pudo verificar la firma de procedencia CI.")
    return errors


def verify_gate(root: Path, phase: str, strict: bool, require_ci_attestation: bool) -> list[str]:
    """Valida un gate y devuelve todos los bloqueos detectados."""
    errors, manifest = _validate_manifest(root, phase, strict)
    if require_ci_attestation and manifest is not None:
        errors.extend(_verify_ci_attestation(root, phase, manifest))
    return errors


def main(argv: list[str] | None = None) -> int:
    """Ejecuta la validación del gate y devuelve un código de salida apto para CI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--phase", required=True, help="Fase que se va a verificar, por ejemplo P00."
    )
    parser.add_argument(
        "--strict", action="store_true", help="Exige evidencias y coincidencia exacta del checkout."
    )
    parser.add_argument(
        "--require-ci-attestation",
        action="store_true",
        help="Exige una atestación de GitHub verificable para el commit y rama actuales.",
    )
    parser.add_argument("--root", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"P\d{2,}", args.phase):
        parser.error("--phase debe tener formato P00, P01, etc.")
    root = args.root.resolve() if args.root else PROJECT_ROOT
    errors = verify_gate(root, args.phase, args.strict, args.require_ci_attestation)
    if errors:
        print(f"BLOCKED: {args.phase}")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"PASS: {args.phase} | commit={current_commit(root)} | branch={current_branch(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
