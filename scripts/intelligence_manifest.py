#!/usr/bin/env python3
"""Guard the kit's written intelligence: no instruction line may disappear unnoticed.

capture  write tests/intelligence/baseline.json from the current knowledge files
check    fail when a baseline line now appears fewer times than it did

Lines may move between files (core to pack). Rewording or removing one needs an
entry in tests/intelligence/approved-changes.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = Path("tests/intelligence/baseline.json")
APPROVED = Path("tests/intelligence/approved-changes.json")
KNOWLEDGE_DIRS = ("rules", "skills", "agents", "packs", "adapters")
SUFFIXES = {".md", ".mdc", ".txt"}
FALLBACK = Path("docs/user-rules-fallback.txt")
MIN_CHARS = 12


def lines_of(path: Path, *, fenced_only: bool = False) -> list[str]:
    """Meaningful lines of a file. Root guides count only their fenced prompt blocks."""
    out: list[str] = []
    fenced = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = " ".join(raw.split())
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced_only and not fenced:
            continue
        if len(line) >= MIN_CHARS and not re.fullmatch(r"[|:\- ]+", line):
            out.append(line)
    return out


def knowledge(root: Path) -> dict[str, list[str]]:
    paths = [
        p
        for name in KNOWLEDGE_DIRS
        for p in (root / name).rglob("*")
        if p.is_file() and p.suffix in SUFFIXES
    ]
    if (root / FALLBACK).is_file():
        paths.append(root / FALLBACK)
    found = {p.relative_to(root).as_posix(): lines_of(p) for p in paths}
    for p in root.glob("*.md"):
        found[p.name] = lines_of(p, fenced_only=True)
    return {rel: lines for rel, lines in sorted(found.items()) if lines}


def digest(line: str) -> str:
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def capture(root: Path) -> None:
    items = {rel: [digest(line) for line in lines] for rel, lines in knowledge(root).items()}
    target = root / BASELINE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps({"version": 1, "items": items}, indent=0, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"Captured {sum(map(len, items.values()))} lines from {len(items)} files.")


def missing(root: Path) -> dict[str, int]:
    """Baseline files mapped to how many of their lines are no longer present anywhere."""
    baseline = json.loads((root / BASELINE).read_text(encoding="utf-8"))["items"]
    approved_path = root / APPROVED
    approved = (
        json.loads(approved_path.read_text(encoding="utf-8")) if approved_path.is_file() else []
    )
    for entry in approved:
        if not (entry.get("hash") and entry.get("reason") and entry.get("approved_by")):
            raise SystemExit(f"{APPROVED}: every entry needs hash, reason and approved_by")
    have = Counter(digest(line) for lines in knowledge(root).values() for line in lines)
    have.update(entry["hash"] for entry in approved)
    lost: dict[str, int] = {}
    for rel, hashes in sorted(baseline.items()):
        for value in hashes:
            if have[value] > 0:
                have[value] -= 1
            else:
                lost[rel] = lost.get(rel, 0) + 1
    return lost


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("capture", "check"))
    if parser.parse_args().command == "capture":
        capture(ROOT)
        return
    lost = missing(ROOT)
    for rel, count in lost.items():
        print(f"LOST {count} line(s) recorded in {rel}; see: git log -p -- {rel}", file=sys.stderr)
    if lost:
        raise SystemExit(1)
    print("Every baseline instruction line is still present.")


if __name__ == "__main__":
    main()
