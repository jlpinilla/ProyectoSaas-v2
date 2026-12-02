"""Comprueba docstrings españoles en las funciones Python del alcance indicado."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import unicodedata
from pathlib import Path

SPANISH_MARKERS = {
    "con",
    "cuando",
    "de",
    "del",
    "devuelve",
    "el",
    "en",
    "error",
    "es",
    "esta",
    "este",
    "para",
    "por",
    "que",
    "un",
    "valida",
}


def _is_spanish_docstring(text: str) -> bool:
    """Aplica una heurística conservadora para detectar vocabulario español."""
    normalized = unicodedata.normalize("NFKD", text.lower())
    normalized = "".join(
        character for character in normalized if not unicodedata.combining(character)
    )
    words = set(re.findall(r"[a-z]+", normalized))
    return bool(words & SPANISH_MARKERS)


def inspect_python_file(path: Path) -> list[str]:
    """Busca funciones sin docstring o sin indicadores léxicos de español."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, SyntaxError, UnicodeError) as exc:
        return [f"{path}: no se pudo analizar: {exc}"]
    errors: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        docstring = ast.get_docstring(node)
        if not docstring:
            errors.append(f"{path}:{node.lineno}: {node.name} necesita docstring en español.")
        elif not _is_spanish_docstring(docstring):
            errors.append(
                f"{path}:{node.lineno}: el docstring de {node.name} no parece estar en español."
            )
    return errors


def main(argv: list[str] | None = None) -> int:
    """Valida docstrings y emite un informe JSON apto para adjuntarse como evidencia."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--report", type=Path, help="Ruta opcional para el informe JSON.")
    args = parser.parse_args(argv)
    files = [
        path for item in args.paths for path in ([item] if item.is_file() else item.rglob("*.py"))
    ]
    errors = [error for path in files for error in inspect_python_file(path)]
    report = {
        "status": "PASS" if not errors else "FAIL",
        "checked_files": len(files),
        "errors": errors,
    }
    encoded = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
