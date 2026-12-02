"""Crea el manifiesto y los metadatos de CI a partir de evidencias existentes."""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

try:
    from .common import current_branch, current_commit, current_repository, sha256_file
except ImportError:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))

    from tools.gates.common import current_branch, current_commit, current_repository, sha256_file


def create_manifest(root: Path, phase: str, status: str, evidence_specs: list[str]) -> None:
    """Escribe hashes de evidencias locales y metadatos ligados al checkout actual."""
    commit = current_commit(root)
    branch = current_branch(root)
    if not commit or not branch:
        raise ValueError("Se necesita un checkout Git con commit y rama identificables.")
    directory = root / "docs" / "gates" / phase
    directory.mkdir(parents=True, exist_ok=True)
    evidence = []
    for spec in evidence_specs:
        kind, separator, relative_path = spec.partition("=")
        if not separator or not kind or not relative_path:
            raise ValueError(f"Evidencia inválida: {spec}; use tipo=ruta.")
        path = (root / relative_path).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            raise ValueError(
                f"La ruta de evidencia no existe o sale del repositorio: {relative_path}"
            )
        evidence.append({"kind": kind, "path": relative_path, "sha256": sha256_file(path)})

    manifest = {
        "schema_version": 1,
        "phase": phase,
        "status": status,
        "commit": commit,
        "branch": branch,
        "repository": current_repository(root),
        "protected_branch": os.environ.get("PRISMA_PROTECTED_BRANCH", "main"),
        "created_at_utc": datetime.now(UTC).isoformat(),
        "evidence": evidence,
        "ci_attestation": "ci-attestation.json",
    }
    manifest_path = directory / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    if os.environ.get("GITHUB_ACTIONS", "").lower() == "true":
        attestation = {
            "schema_version": 1,
            "phase": phase,
            "commit": commit,
            "branch": branch,
            "manifest_sha256": sha256_file(manifest_path),
            "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
            "workflow_url": (
                f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/"
                f"{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/"
                f"{os.environ.get('GITHUB_RUN_ID', '')}"
            ),
            "conclusion": "success" if status == "PASS" else "failure",
        }
        (directory / "ci-attestation.json").write_text(
            json.dumps(attestation, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )


def main(argv: list[str] | None = None) -> int:
    """Genera un manifiesto de fase para adjuntarlo al artefacto de CI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", required=True)
    parser.add_argument("--status", choices=("PASS", "BLOCKED"), required=True)
    parser.add_argument("--evidence", action="append", default=[], metavar="TIPO=RUTA")
    parser.add_argument("--root", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    root = args.root.resolve() if args.root else PROJECT_ROOT
    try:
        create_manifest(root, args.phase, args.status, args.evidence)
    except (OSError, ValueError) as exc:
        print(f"BLOCKED: no se pudo generar el manifiesto: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
