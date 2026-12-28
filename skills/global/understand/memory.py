#!/usr/bin/env python3
"""Remember which files a module card was written from, and say when they moved on.

kit:mohamed-senior-engineering-kit
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

MEMORY = "docs/project-memory"
STATE = f"{MEMORY}/state.json"
CARD_LINES, INDEX_LINES = 120, 60


def fail(message: str) -> None:
    raise SystemExit(message)


def fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load(root: Path) -> dict:
    path = root / STATE
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        fail(f"Cannot read {STATE}: {error}")


def siblings(root: Path, folder: str, suffixes: set[str]) -> set[str]:
    directory = root / folder
    if not directory.is_dir():
        return set()
    return {
        (Path(folder) / p.name).as_posix()
        for p in directory.iterdir()
        if p.is_file() and p.suffix in suffixes
    }


def neighbours(root: Path, files: list[str]) -> set[str]:
    """Files beside the recorded ones, of the same kinds."""
    kinds: dict[str, set[str]] = {}
    for name in files:
        kinds.setdefault(Path(name).parent.as_posix(), set()).add(Path(name).suffix)
    return {found for folder, suffixes in kinds.items() for found in siblings(root, folder, suffixes)}


def record(root: Path, module: str, files: list[str]) -> None:
    if not re.fullmatch(r"[\w-]+", module):
        fail("A module name is letters, numbers, - and _.")
    hashes = {}
    for name in files:
        path = (root / name).resolve()
        if root not in path.parents or not path.is_file():
            fail(f"Not a file in this project: {name}")
        hashes[path.relative_to(root).as_posix()] = fingerprint(path)
    state = load(root)
    state[module] = {"files": hashes, "seen": sorted(neighbours(root, list(hashes)))}
    target = root / STATE
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, target)
    print(f"Recorded {len(hashes)} file(s) for {module}.")
    warn_size(root, module)


def warn_size(root: Path, module: str) -> None:
    for rel, limit in ((f"{MEMORY}/modules/{module}.md", CARD_LINES), (f"{MEMORY}/index.md", INDEX_LINES)):
        path = root / rel
        if not path.is_file():
            print(f"WARNING: {rel} is not written yet.")
        elif len(path.read_text(encoding="utf-8", errors="replace").splitlines()) > limit:
            print(f"WARNING: {rel} is over {limit} lines. Shorten it.")


def status(root: Path, module: str | None) -> None:
    state = load(root)
    if module and module not in state:
        print(f"NEW {module}: no card recorded.")
        return
    if not state:
        print("No module is recorded yet.")
        return
    for name in [module] if module else sorted(state):
        row = state[name]
        changed = [f for f, h in row["files"].items() if (root / f).is_file() and fingerprint(root / f) != h]
        missing = [f for f in row["files"] if not (root / f).is_file()]
        added = sorted(neighbours(root, list(row["files"])) - set(row["seen"]))
        if not (changed or missing or added):
            print(f"CURRENT {name}: {len(row['files'])} recorded file(s) unchanged.")
            continue
        print(f"STALE {name}:")
        for label, items in (("changed", changed), ("missing", missing), ("new beside them", added)):
            for item in items:
                print(f"  {label}: {item}")
    print("Only recorded files and their own folders are checked; a change elsewhere is not seen.")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Freshness of module memory cards.")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("record")
    add.add_argument("module")
    add.add_argument("files", nargs="+")
    sub.add_parser("status").add_argument("module", nargs="?")
    args = parser.parse_args()
    root = args.repo.resolve()
    if args.command == "record":
        record(root, args.module, args.files)
    else:
        status(root, args.module)


if __name__ == "__main__":
    main()
