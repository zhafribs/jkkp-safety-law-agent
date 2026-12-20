#!/usr/bin/env python3
"""Validate the source manifest and text snapshots."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "sources" / "manifest.json"
AGENT = ROOT / ".opencode" / "agents" / "safety-law.md"


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    docs = manifest["documents"]
    errors: list[str] = []
    seen: set[str] = set()
    required = ("id", "agency", "title", "url", "class", "category", "status", "text_status")
    for doc in docs:
        missing = [key for key in required if not doc.get(key)]
        if missing:
            errors.append(f"{doc.get('id', '?')}: missing {missing}")
        if doc["url"] in seen:
            errors.append(f"duplicate URL: {doc['url']}")
        seen.add(doc["url"])
        text_file = doc.get("text_file")
        if text_file:
            path = ROOT / text_file
            if not path.exists():
                errors.append(f"{doc['id']}: missing text file {text_file}")
            elif (
                doc.get("file_type") == "pdf"
                and doc["text_status"] in {"extracted", "ocr"}
                and "===== PAGE " not in path.read_text(errors="replace")
            ):
                errors.append(f"{doc['id']}: text file has no page markers")
    if not AGENT.exists():
        errors.append("missing OpenCode agent file")
    counts = manifest.get("counts", {})
    if sum(counts.values()) != len(docs):
        errors.append("counts do not sum to document count")
    for error in errors:
        print(f"FAIL {error}")
    print(f"{len(docs)} documents, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
