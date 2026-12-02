"""Pruebas del motor de gates y de sus controles contra evidencia manipulada."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from tools.gates.common import sha256_file
from tools.gates.verify_gate import REQUIRED_EVIDENCE, verify_gate


def _create_git_repository(root: Path) -> tuple[str, str]:
    """Inicializa un repositorio temporal y devuelve su commit y rama reales."""
    subprocess.run(["git", "init", "-b", "main", str(root)], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(root), "config", "user.email", "ci@example.invalid"], check=True
    )
    subprocess.run(["git", "-C", str(root), "config", "user.name", "CI Test"], check=True)
    (root / "seed.txt").write_text("contenido\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(root), "add", "seed.txt"], check=True)
    subprocess.run(
        ["git", "-C", str(root), "commit", "-m", "seed"], check=True, capture_output=True
    )
    commit = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    return commit, "main"


def _write_gate(
    root: Path, *, include_evidence: bool = True, commit_override: str | None = None
) -> None:
    """Crea un conjunto de evidencia de prueba ligado al checkout temporal."""
    commit_result = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    )
    commit = commit_override or commit_result.stdout.strip()
    gate_dir = root / "docs" / "gates" / "P00"
    gate_dir.mkdir(parents=True, exist_ok=True)
    evidence = []
    if include_evidence:
        for kind in sorted(REQUIRED_EVIDENCE):
            relative = Path("evidence") / f"{kind}.txt"
            target = gate_dir / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if kind == "branch_protection":
                target = gate_dir / "evidence" / "branch-protection.json"
                target.write_text(
                    json.dumps(
                        {
                            "status": "VERIFIED",
                            "repository": "acme/example",
                            "branch": "main",
                            "protection": {
                                "required_status_checks": {
                                    "strict": True,
                                    "contexts": [
                                        "phase-gates / security-review",
                                        "phase-gates / validate",
                                        "phase-gates / attested-gate",
                                    ],
                                },
                                "required_pull_request_reviews": {
                                    "required_approving_review_count": 1
                                },
                                "required_conversation_resolution": {"enabled": True},
                                "enforce_admins": {"enabled": True},
                                "allow_force_pushes": {"enabled": False},
                                "allow_deletions": {"enabled": False},
                            },
                        }
                    ),
                    encoding="utf-8",
                )
            else:
                target.write_text(f"Evidencia local de {kind}\n", encoding="utf-8")
            evidence.append(
                {
                    "kind": kind,
                    "path": str(target.relative_to(root)).replace("\\", "/"),
                    "sha256": sha256_file(target),
                }
            )
    manifest = {
        "schema_version": 1,
        "phase": "P00",
        "status": "PASS",
        "commit": commit,
        "branch": "main",
        "repository": "acme/example",
        "protected_branch": "main",
        "created_at_utc": "2026-12-02T00:00:00+00:00",
        "evidence": evidence,
        "ci_attestation": "ci-attestation.json",
    }
    (gate_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    debt = {
        "schema_version": 1,
        "phase": "P00",
        "commit": commit,
        "baseline": {"inherited_application_code": 0, "donor_code_copied": False},
        "items": [],
    }
    (gate_dir / "technical-debt.json").write_text(json.dumps(debt), encoding="utf-8")
    schema_source = Path(__file__).resolve().parents[1] / "docs" / "gates" / "P00"
    for schema_name in ("manifest.schema.json", "technical-debt.schema.json"):
        (gate_dir / schema_name).write_bytes((schema_source / schema_name).read_bytes())


def test_strict_gate_accepts_matching_commit_branch_and_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Acepta un gate completo cuando hashes, rama y commit coinciden."""
    monkeypatch.setenv("GITHUB_REPOSITORY", "acme/example")
    _create_git_repository(tmp_path)
    _write_gate(tmp_path)

    assert verify_gate(tmp_path, "P00", strict=True, require_ci_attestation=False) == []


def test_strict_gate_rejects_missing_evidence(tmp_path: Path) -> None:
    """Rechaza un PASS estricto sin evidencias disponibles para la fase."""
    _create_git_repository(tmp_path)
    _write_gate(tmp_path, include_evidence=False)

    errors = verify_gate(tmp_path, "P00", strict=True, require_ci_attestation=False)

    assert any("evidencias verificables" in error for error in errors)


def test_strict_gate_rejects_manifest_for_another_commit(tmp_path: Path) -> None:
    """Rechaza evidencia cuyo PASS declara un commit distinto al del checkout."""
    commit, _ = _create_git_repository(tmp_path)
    other_commit = "0" * len(commit)
    _write_gate(tmp_path, commit_override=other_commit)

    errors = verify_gate(tmp_path, "P00", strict=True, require_ci_attestation=False)

    assert any("otro commit" in error for error in errors)


def test_strict_gate_rejects_resolved_blocker_without_evidence(tmp_path: Path) -> None:
    """Valida que la deuda bloqueante resuelta tenga artefacto verificable."""
    _create_git_repository(tmp_path)
    _write_gate(tmp_path)
    debt_path = tmp_path / "docs" / "gates" / "P00" / "technical-debt.json"
    debt = json.loads(debt_path.read_text(encoding="utf-8"))
    debt["items"] = [
        {
            "id": "missing-proof",
            "classification": "blocking",
            "status": "resolved",
            "description": "Estado que requiere una prueba.",
            "evidence": [],
        }
    ]
    debt_path.write_text(json.dumps(debt), encoding="utf-8")

    errors = verify_gate(tmp_path, "P00", strict=True, require_ci_attestation=False)

    assert any("resuelto sin evidencia" in error for error in errors)


def test_gate_rejects_tampered_evidence_hash(tmp_path: Path) -> None:
    """Detecta cambios de bytes posteriores a la generación del manifiesto."""
    _create_git_repository(tmp_path)
    _write_gate(tmp_path)
    evidence_file = next((tmp_path / "docs" / "gates" / "P00" / "evidence").glob("*.txt"))
    evidence_file.write_text("contenido alterado\n", encoding="utf-8")

    errors = verify_gate(tmp_path, "P00", strict=True, require_ci_attestation=False)

    assert any("Hash manipulado" in error for error in errors)


def test_branch_protection_validator_rejects_missing_required_controls(tmp_path: Path) -> None:
    """Rechaza una evidencia GitHub que permita bypass administrativo."""
    from tools.gates.check_branch_protection import validate_branch_protection

    evidence_path = tmp_path / "protection.json"
    evidence_path.write_text(
        json.dumps(
            {
                "status": "VERIFIED",
                "repository": "acme/example",
                "branch": "main",
                "protection": {
                    "required_status_checks": [],
                    "required_pull_request_reviews": {"required_approving_review_count": True},
                    "required_conversation_resolution": {"enabled": False},
                    "enforce_admins": {"enabled": False},
                    "allow_force_pushes": {"enabled": True},
                    "allow_deletions": {"enabled": True},
                },
            }
        ),
        encoding="utf-8",
    )

    errors = validate_branch_protection(
        evidence_path,
        expected_repository="acme/example",
        expected_branch="main",
    )

    assert len(errors) >= 4


def test_reuse_checker_reports_duplicate_functions_and_workers(tmp_path: Path) -> None:
    """Detecta dos implementaciones iguales y dos clases worker con el mismo nombre."""
    from tools.gates.check_reuse import find_duplicates

    (tmp_path / "one.py").write_text(
        'def procesar():\n    """Procesa datos del tenant."""\n    return 1\n\n'
        'class ExportWorker:\n    """Exporta datos."""\n    pass\n',
        encoding="utf-8",
    )
    (tmp_path / "two.py").write_text(
        'def procesar():\n    """Procesa datos del tenant."""\n    return 1\n\n'
        'class ExportWorker:\n    """Exporta datos."""\n    pass\n',
        encoding="utf-8",
    )

    duplicates = find_duplicates(tmp_path, [Path("one.py"), Path("two.py")])

    assert any("Función duplicada procesar" in duplicate for duplicate in duplicates)
    assert any("Worker duplicado ExportWorker" in duplicate for duplicate in duplicates)


def test_committed_p00_templates_match_their_schemas() -> None:
    """Valida que los artefactos P00 versionados respeten sus JSON Schema."""
    import jsonschema

    gate_dir = Path(__file__).resolve().parents[1] / "docs" / "gates" / "P00"
    jsonschema.validate(
        json.loads((gate_dir / "manifest.json").read_text(encoding="utf-8")),
        json.loads((gate_dir / "manifest.schema.json").read_text(encoding="utf-8")),
    )
    jsonschema.validate(
        json.loads((gate_dir / "technical-debt.json").read_text(encoding="utf-8")),
        json.loads((gate_dir / "technical-debt.schema.json").read_text(encoding="utf-8")),
    )


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ('def cargar():\n    """Carga los datos para el usuario."""\n    return None\n', []),
        ('def load():\n    """Load data for user."""\n    return None\n', ["docstring"]),
        ("def cargar():\n    return None\n", ["docstring"]),
    ],
)
def test_docstring_rule_checks_presence_and_spanish(
    tmp_path: Path, source: str, expected: list[str]
) -> None:
    """Comprueba la heurística española y el requisito de docstring."""
    from tools.gates.check_docstrings import inspect_python_file

    file_path = tmp_path / "module.py"
    file_path.write_text(source, encoding="utf-8")

    errors = inspect_python_file(file_path)

    assert len(errors) == len(expected)
