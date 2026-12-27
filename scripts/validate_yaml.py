#!/usr/bin/env python3
"""Check that practice YAML parses and Kubernetes manifests have apiVersion and kind."""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML is required: python3 -m pip install pyyaml", file=sys.stderr)
    sys.exit(2)

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_ROOTS = [ROOT / "manifests"]
ERRORS: list[str] = []


def check_file(path: Path, require_k8s: bool) -> None:
    text = path.read_text(encoding="utf-8")
    if "\t" in text:
        ERRORS.append(f"{path.relative_to(ROOT)}: tabs are not allowed; use spaces")
    try:
        docs = list(yaml.safe_load_all(text))
    except yaml.YAMLError as exc:
        ERRORS.append(f"{path.relative_to(ROOT)}: {exc}")
        return
    if not docs or all(doc is None for doc in docs):
        ERRORS.append(f"{path.relative_to(ROOT)}: no YAML documents")
        return
    if not require_k8s:
        return
    for index, doc in enumerate(docs, start=1):
        if doc is None:
            continue
        if not isinstance(doc, dict):
            ERRORS.append(f"{path.relative_to(ROOT)}: document {index} is not a mapping")
            continue
        missing = [key for key in ("apiVersion", "kind") if not doc.get(key)]
        if missing:
            ERRORS.append(
                f"{path.relative_to(ROOT)}: document {index} missing {', '.join(missing)}"
            )


def main() -> int:
    files = sorted(ROOT.rglob("*.yaml")) + sorted(ROOT.rglob("*.yml"))
    if not files:
        print("no YAML files found", file=sys.stderr)
        return 1
    for path in files:
        require_k8s = any(path.is_relative_to(root) for root in MANIFEST_ROOTS)
        check_file(path, require_k8s)
    if ERRORS:
        print("\n".join(ERRORS), file=sys.stderr)
        return 1
    print(f"ok: {len(files)} YAML files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
