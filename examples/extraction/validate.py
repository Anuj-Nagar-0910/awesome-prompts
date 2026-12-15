"""Validate extraction outputs against their JSON Schema and check that every quoted
`evidence` string really appears in the source text.

    python validate.py            # checks every example folder here
    python validate.py DIR ...    # checks the given folders

A folder holds input.txt and output.json; the schema is ../../schemas/<folder>.json.
Passing means: the output has the right shape AND nothing was invented in the evidence
fields. It does not prove the extraction is complete or the judgement calls are right.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
SCHEMAS = HERE.parent.parent / "schemas"


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def evidence_strings(node, path="$"):
    """Yield (path, quote) for every 'evidence' / 'intent_evidence' string in the output."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("evidence", "intent_evidence") and isinstance(value, str):
                yield f"{path}.{key}", value
            else:
                yield from evidence_strings(value, f"{path}.{key}")
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from evidence_strings(value, f"{path}[{i}]")


def check(folder: Path) -> list[str]:
    problems = []
    schema = json.loads((SCHEMAS / f"{folder.name}.json").read_text(encoding="utf-8"))
    output = json.loads((folder / "output.json").read_text(encoding="utf-8"))
    source = norm((folder / "input.txt").read_text(encoding="utf-8"))
    for err in Draft202012Validator(schema).iter_errors(output):
        problems.append(f"schema: {'/'.join(map(str, err.absolute_path)) or '(root)'}: {err.message}")
    for where, quote in evidence_strings(output):
        if norm(quote) not in source:
            problems.append(f"evidence not found in input at {where}: {quote!r}")
    return problems


def main(argv: list[str]) -> int:
    folders = [Path(a) for a in argv] or sorted(p for p in HERE.iterdir() if (p / "output.json").exists())
    failed = 0
    for folder in folders:
        problems = check(folder)
        n = sum(1 for _ in evidence_strings(json.loads((folder / "output.json").read_text(encoding="utf-8"))))
        print(f"{'FAIL' if problems else 'ok  '} {folder.name}  ({n} evidence quotes checked)")
        for p in problems:
            print("     -", p)
        failed += bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
