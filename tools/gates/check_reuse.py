"""Detecta nombres de funciones y workers duplicados dentro del código del proyecto."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path


def _fingerprint(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Calcula una huella estable de firma y cuerpo, sin posiciones del archivo."""
    payload = ast.dump(node, include_attributes=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def find_duplicates(root: Path, paths: list[Path]) -> list[str]:
    """Encuentra funciones idénticas con el mismo nombre y workers repetidos."""
    function_locations: dict[tuple[str, str], list[str]] = defaultdict(list)
    worker_locations: dict[str, list[str]] = defaultdict(list)
    for input_path in paths:
        source = input_path if input_path.is_absolute() else root / input_path
        files = [source] if source.is_file() else list(source.rglob("*.py"))
        for file_path in files:
            try:
                tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
            except (OSError, SyntaxError, UnicodeError):
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name not in {
                    "__init__",
                    "__str__",
                    "__repr__",
                }:
                    key = (node.name, _fingerprint(node))
                    function_locations[key].append(f"{file_path}:{node.lineno}")
                elif isinstance(node, ast.ClassDef) and node.name.lower().endswith("worker"):
                    worker_locations[node.name].append(f"{file_path}:{node.lineno}")

    duplicates = [
        f"Función duplicada {name}: {', '.join(locations)}"
        for (name, _), locations in function_locations.items()
        if len(locations) > 1
    ]
    duplicates.extend(
        f"Worker duplicado {name}: {', '.join(locations)}"
        for name, locations in worker_locations.items()
        if len(locations) > 1
    )
    return sorted(duplicates)


def main(argv: list[str] | None = None) -> int:
    """Ejecuta el detector de duplicados y genera evidencia JSON."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    duplicates = find_duplicates(args.root.resolve(), args.paths)
    report = {"status": "PASS" if not duplicates else "FAIL", "duplicates": duplicates}
    encoded = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if not duplicates else 1


if __name__ == "__main__":
    sys.exit(main())
