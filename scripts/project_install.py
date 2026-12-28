#!/usr/bin/env python3
"""Install the kit into one project, without touching files it does not own.

Ownership is a manifest of hashes at .engineering-kit/manifest.json. A file the
installer did not write, or that was edited since, is reported and left alone.
A file that was already there is never deleted: uninstall leaves it, or puts its
first bytes back. Every run that changes something can be rolled back.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import kit
import platforms

STATE_DIR = ".engineering-kit"
MANIFEST = f"{STATE_DIR}/manifest.json"
BACKUPS = f"{STATE_DIR}/backup"
ORIGINALS = f"{STATE_DIR}/originals"
BLOCK_KEY = platforms.AGENTS_FILE
SETTINGS = platforms.CLAUDE_SETTINGS
# Files the user owns, where the kit adds and removes only its own lines.
SHARED = (BLOCK_KEY, SETTINGS)
# The only places a manifest or journal may point the installer at.
OWNED_ROOTS = (
    ".claude/rules/engineering-kit/", ".claude/kit-rules/", ".claude/skills/", ".claude/agents/",
    ".cursor/rules/", ".cursor/skills/", ".cursor/agents/",
    ".agents/kit-rules/", ".agents/skills/", ".codex/agents/",
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_path(project: Path, rel: str) -> Path:
    """Refuse a destination outside the project or reached through any symlink."""
    path = project / rel
    if Path(rel).is_absolute() or ".." in Path(rel).parts:
        kit.fail(f"Unsafe path: {rel}")
    step = project
    for part in Path(rel).parts:
        step = step / part
        # Junctions are Windows' other kind of link; Python reports them from 3.12.
        if step.is_symlink() or getattr(os.path, "isjunction", lambda _: False)(step):
            name = step.relative_to(project).as_posix()
            kit.fail(f"{name} is a symlink and could lead outside the project. Refusing to write through it.")
    if project not in path.resolve().parents:
        kit.fail(f"{rel} resolves outside the project: {path.resolve()}")
    return path


def require_owned(rel: str, source: str, *, block: bool = False) -> None:
    parts = rel.split("/")
    if not (block and rel in SHARED) and (
        not rel.startswith(OWNED_ROOTS) or ".." in parts or ".git" in parts or "\\" in rel
    ):
        kit.fail(f"{source} names a file the kit never writes: {rel}")


def write_atomic(path: Path, data: bytes, mode: int | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if mode is None:
        if path.is_file():
            mode = path.stat().st_mode & 0o777
        else:
            mask = os.umask(0)
            os.umask(mask)
            mode = 0o666 & ~mask
    handle, name = tempfile.mkstemp(prefix=".kit-", dir=path.parent)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        os.chmod(name, mode)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def dump(value: object) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8")


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as error:
        kit.fail(f"Cannot read {path}: {error}")


def require_project(project: Path) -> Path:
    project = project.resolve()
    if not project.is_dir():
        kit.fail(f"Project is not a directory: {project}")
    if project == kit.ROOT or kit.ROOT in project.parents:
        kit.fail("Refusing to install the kit into its own repository.")
    return project


def load_manifest(project: Path) -> dict:
    path = safe_path(project, MANIFEST)
    if not path.is_file():
        return {"files": {}, "tools": [], "profile": None, "block": None}
    data = read_json(path)
    if data.get("kit") != kit.KIT_ID:
        kit.fail(f"{MANIFEST} belongs to something else.")
    for rel in data["files"]:
        require_owned(rel, MANIFEST)
    return data


def split_block(text: str) -> tuple[str, str, str]:
    """Return (before, block, after). block is '' when the file has none."""
    begins, ends = text.count(platforms.BLOCK_BEGIN), text.count(platforms.BLOCK_END)
    if begins == ends == 0:
        return text, "", ""
    start, stop = text.find(platforms.BLOCK_BEGIN), text.find(platforms.BLOCK_END)
    if begins != 1 or ends != 1 or stop < start:
        kit.fail(f"{platforms.AGENTS_FILE}: the engineering-kit markers are damaged. Fix them first.")
    stop += len(platforms.BLOCK_END)
    if text[stop : stop + 2] == "\r\n":
        stop += 2
    elif text[stop : stop + 1] == "\n":
        stop += 1
    return text[:start], text[start:stop], text[stop:]


def read_agents(project: Path) -> str:
    path = safe_path(project, platforms.AGENTS_FILE)
    try:
        return path.read_bytes().decode("utf-8") if path.is_file() else ""
    except UnicodeDecodeError:
        kit.fail(f"{platforms.AGENTS_FILE} is not UTF-8. Convert it first.")


def block_hash(block: str) -> str:
    return sha(block.replace("\r\n", "\n").encode("utf-8"))


class Change:
    def __init__(self, action: str, rel: str, data: bytes | None = None, note: str = "") -> None:
        self.action, self.rel, self.data, self.note = action, rel, data, note


def plan_files(project: Path, desired: dict[str, tuple[bytes, str]], manifest: dict, overwrite: bool):
    recorded = manifest["files"]
    # A skill folder that is the user's own is skipped whole, never merged into.
    foreign: set[str] = set()
    for rel in desired:
        if not rel.endswith("/SKILL.md") or rel in recorded:
            continue
        path = safe_path(project, rel)
        if path.is_file() and kit.MARKER not in path.read_text(encoding="utf-8", errors="replace"):
            foreign.add(rel[: -len("SKILL.md")])
    changes: list[Change] = []
    for rel, (data, _) in sorted(desired.items()):
        path = safe_path(project, rel)
        if not overwrite and any(rel.startswith(prefix) for prefix in foreign):
            changes.append(Change("skip", rel, note="a skill of yours has this name"))
        elif not path.exists():
            changes.append(Change("create", rel, data))
        elif not path.is_file():
            changes.append(Change("skip", rel, note="a folder is in the way"))
        else:
            current = path.read_bytes()
            if current == data:
                changes.append(Change("keep", rel, data))
            elif overwrite or (rel in recorded and recorded[rel]["sha"] == sha(current)):
                changes.append(Change("update", rel, data))
            else:
                why = "you edited it" if rel in recorded else "not installed by this kit"
                changes.append(Change("skip", rel, note=why))
    for rel in sorted(set(recorded) - set(desired)):
        path = safe_path(project, rel)
        row = recorded[rel]
        if not path.is_file() or row.get("adopted"):
            continue
        if sha(path.read_bytes()) != row["sha"]:
            changes.append(Change("skip", rel, note="no longer shipped, but you edited it"))
        elif row.get("original"):
            first = safe_path(project, f"{ORIGINALS}/{rel}")
            if first.is_file():
                changes.append(Change("update", rel, first.read_bytes(), note="your file is restored"))
            else:
                changes.append(Change("skip", rel, note="the copy of your original is missing"))
        else:
            changes.append(Change("remove", rel))
    return changes


def plan_block(project: Path, block: str | None, manifest: dict, overwrite: bool) -> Change | None:
    text = read_agents(project)
    before, current, after = split_block(text)
    recorded = manifest.get("block")
    if current and not overwrite:
        if recorded is None and block_hash(current) != block_hash(block or ""):
            return Change("skip", BLOCK_KEY, note="has a kit block this installer did not record")
        if recorded and block_hash(current) != recorded["sha"]:
            return Change("skip", BLOCK_KEY, note="you edited the kit block")
    if block is None:
        if not current or (recorded and recorded.get("adopted")):
            return None
        if recorded and recorded.get("original"):
            remaining = before + recorded["original"] + after
        else:
            glue = (recorded or {}).get("glue", "")
            if glue and not after:
                for form in (glue.replace("\n", "\r\n"), glue):
                    if before.endswith(form):
                        before = before[: -len(form)]
                        break
            remaining = before + after
            if recorded and recorded.get("created_file") and not remaining:
                return Change("remove", BLOCK_KEY)
        return Change("update", BLOCK_KEY, remaining.encode("utf-8"), note="kit block removed")
    if current:
        new = before + block + after
    else:
        new = text + glue_for(text) + block
    if new == text:
        return Change("keep", BLOCK_KEY, new.encode("utf-8"))
    action = "update" if (project / BLOCK_KEY).exists() else "create"
    return Change(action, BLOCK_KEY, new.encode("utf-8"), note="kit block only")


def glue_for(text: str) -> str:
    return "" if not text else ("\n" if text.endswith("\n") else "\n\n")


def block_record(project: Path, block: str, previous: dict | None) -> dict:
    text = read_agents(project)
    current = split_block(text)[1]
    if previous and current:
        row = dict(previous)
        if row.pop("adopted", False) and block_hash(current) != block_hash(block):
            row["original"] = current
    elif current:
        row = {"created_file": False, "glue": ""}
        if block_hash(current) == block_hash(block):
            row["adopted"] = True
        else:
            row["original"] = current
    else:
        row = {"created_file": not (project / BLOCK_KEY).exists(), "glue": glue_for(text)}
    row["sha"] = block_hash(block)
    return row


def plan_settings(project: Path, manifest: dict, *, remove: bool) -> tuple[Change | None, dict | None]:
    """Add or take back the kit's Read deny rules. Everything else in the file stays.

    A rule the user deleted is remembered and not added again.
    """
    record = manifest.get("settings")
    if remove and not record:
        return None, None
    path = safe_path(project, SETTINGS)
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else {}
        permissions = data.get("permissions", {})
        deny = permissions.get("deny", [])
        if not isinstance(permissions, dict) or not isinstance(deny, list):
            raise ValueError("permissions.deny is not a list")
    except (OSError, ValueError, AttributeError) as error:
        return Change("skip", SETTINGS, note=f"left alone, cannot read it: {error}"), record

    offered = set((record or {}).get("offered", []))
    added = list((record or {}).get("added", []))
    if remove:
        new_deny = [rule for rule in deny if rule not in added]
        if new_deny == deny:
            return None, None
        permissions["deny"] = new_deny
        if not new_deny:
            del permissions["deny"]
        if not permissions:
            del data["permissions"]
        if not data and record.get("created_file"):
            return Change("remove", SETTINGS), None
        return Change("update", SETTINGS, dump_settings(data), note="kit rules removed"), None

    new = [rule for rule in platforms.CLAUDE_DENY if rule not in deny and rule not in offered]
    after = {
        "added": added + new,
        "offered": sorted(offered | set(platforms.CLAUDE_DENY)),
        "created_file": record["created_file"] if record else not path.is_file(),
    }
    if not new:
        return None, after
    data["permissions"] = {**permissions, "deny": deny + new}
    action = "update" if path.is_file() else "create"
    return Change(action, SETTINGS, dump_settings(data), note=f"{len(new)} Read deny rules added"), after


def dump_settings(data: dict) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def apply(project: Path, changes: list[Change], manifest_after: dict | None) -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = safe_path(project, f"{BACKUPS}/{stamp}")
    journal = {"created": [], "saved": [], "after": {}}
    manifest_path = safe_path(project, MANIFEST)
    backup.mkdir(parents=True)
    write_atomic(safe_path(project, f"{STATE_DIR}/.gitignore"), b"backup/\noriginals/\n")
    if manifest_path.is_file():
        shutil.copy2(manifest_path, backup / "manifest.json")
    write_atomic(backup / "journal.json", dump(journal))

    for change in changes:
        if change.action not in {"create", "update", "remove"}:
            continue
        path = safe_path(project, change.rel)
        if path.is_file():
            kept = backup / "files" / change.rel
            kept.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, kept)
            journal["saved"].append(change.rel)
        else:
            journal["created"].append(change.rel)
        journal["after"][change.rel] = None if change.action == "remove" else sha(change.data)
        write_atomic(backup / "journal.json", dump(journal))  # before the write it describes
        if change.action == "remove":
            path.unlink()
            prune(project, path.parent)
        else:
            write_atomic(path, change.data)
    if manifest_after is None:
        manifest_path.unlink(missing_ok=True)
    else:
        write_atomic(manifest_path, dump(manifest_after))


def prune(project: Path, folder: Path) -> None:
    while folder != project and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent


def report(changes: list[Change], dry_run: bool) -> None:
    counts: dict[str, int] = {}
    for change in changes:
        counts[change.action] = counts.get(change.action, 0) + 1
        if change.action == "skip" or (dry_run and change.action != "keep"):
            detail = f" ({change.note})" if change.note else ""
            print(f"{change.action.upper():6} {change.rel}{detail}")
    summary = ", ".join(f"{counts.get(k, 0)} {k}" for k in ("create", "update", "remove", "keep", "skip"))
    print(("Dry run, nothing written: " if dry_run else "") + summary)


def notices(project: Path, tools: list[str], new_agents_text: bytes | None) -> None:
    if new_agents_text is not None and len(new_agents_text) > platforms.CODEX_DOC_LIMIT:
        print(f"WARNING: AGENTS.md is over {platforms.CODEX_DOC_LIMIT} bytes; Codex cuts off the rest.")
    if "cursor" in tools and len(tools) > 1:
        print("NOTE: Cursor may also read the Claude and Codex skill folders and list a skill twice.")
    if {"claude", "codex"} <= set(tools) and not (project / "CLAUDE.md").exists():
        print("NOTE: without a CLAUDE.md, Claude Code also reads AGENTS.md and loads the rules twice.")


def install(project: Path, tools: list[str], profile: str, *, dry_run: bool, overwrite: bool) -> bool:
    project = require_project(project)
    kit.validate()
    manifest = load_manifest(project)
    wanted = [t for t in platforms.TOOLS if t in set(tools) | set(manifest["tools"])]
    desired: dict[str, tuple[bytes, str]] = {}
    block = None
    for tool in wanted:
        files, tool_block = platforms.build(tool, profile)
        desired.update({rel: (data, tool) for rel, data in files.items()})
        block = tool_block or block
    changes = plan_files(project, desired, manifest, overwrite)
    block_change = plan_block(project, block, manifest, overwrite) if block else None
    if block_change:
        changes.append(block_change)
    settings_change, settings_after = None, manifest.get("settings")
    if "claude" in wanted:
        settings_change, settings_after = plan_settings(project, manifest, remove=False)
    if settings_change:
        changes.append(settings_change)

    files_after: dict[str, dict] = {}
    originals: list[str] = []
    for change in changes:
        if change.rel in SHARED:
            continue
        previous = manifest["files"].get(change.rel)
        if change.action in {"create", "update", "keep"} and change.rel in desired:
            row = {"sha": sha(change.data), "tool": desired[change.rel][1]}
            if previous and previous.get("original"):
                row["original"] = True
            elif change.action == "update" and (previous is None or previous.get("adopted")):
                row["original"] = True
                originals.append(change.rel)
            elif change.action == "keep" and (previous is None or previous.get("adopted")):
                row["adopted"] = True
            files_after[change.rel] = row
        elif previous and (change.action == "skip" or (change.action == "update" and change.rel in desired)):
            files_after[change.rel] = previous
    block_after = manifest.get("block")
    if block_change and block_change.action != "skip":
        block_after = block_record(project, block, manifest.get("block"))
    after = {
        "kit": kit.KIT_ID,
        "version": kit.kit_version(),
        "profile": profile,
        "tools": wanted,
        "files": files_after,
        "block": block_after,
        "settings": settings_after,
    }
    report(changes, dry_run)
    notices(project, wanted, block_change.data if block_change else None)
    if dry_run:
        return True
    changed = any(c.action in {"create", "update", "remove"} for c in changes)
    if changed or after != {k: manifest.get(k) for k in after}:
        for rel in originals:
            write_atomic(safe_path(project, f"{ORIGINALS}/{rel}"), safe_path(project, rel).read_bytes())
        apply(project, changes, after)
    return not any(c.action == "skip" for c in changes)


def uninstall(project: Path, tools: list[str] | None, *, dry_run: bool) -> None:
    project = require_project(project)
    manifest = load_manifest(project)
    if not manifest["tools"]:
        print("The kit is not installed in this project.")
        return
    removing = set(tools or manifest["tools"]) & set(manifest["tools"])
    if not removing:
        print("None of those tools is installed here. Nothing to do.")
        return
    keep_files = {rel: row for rel, row in manifest["files"].items() if row["tool"] not in removing}
    gone = {**manifest, "files": {r: v for r, v in manifest["files"].items() if r not in keep_files}}
    changes = plan_files(project, {}, gone, overwrite=False)
    block_after = manifest.get("block")
    remaining = [t for t in manifest["tools"] if t not in removing]
    if "codex" not in remaining and manifest.get("block"):
        block_change = plan_block(project, None, manifest, overwrite=False)
        if block_change:
            changes.append(block_change)
        if not block_change or block_change.action != "skip":
            block_after = None
    settings_after = manifest.get("settings")
    if "claude" not in remaining:
        settings_change, settings_after = plan_settings(project, manifest, remove=True)
        if settings_change:
            changes.append(settings_change)
    report(changes, dry_run)
    if dry_run:
        return
    after = {
        **manifest, "tools": remaining, "files": keep_files,
        "block": block_after, "settings": settings_after,
    }
    apply(project, changes, after if remaining else None)


def rollback(project: Path) -> None:
    """Undo the most recent run that changed the project."""
    project = require_project(project)
    root = safe_path(project, BACKUPS)
    runs = sorted(p for p in root.glob("*") if (p / "journal.json").is_file()) if root.is_dir() else []
    if not runs:
        kit.fail("Nothing to roll back.")
    latest = runs[-1]
    journal = read_json(latest / "journal.json")
    changed, undo = [], []
    for rel in journal["created"] + journal["saved"]:
        require_owned(rel, "The rollback journal", block=True)
        path = safe_path(project, rel)
        current = sha(path.read_bytes()) if path.is_file() else None
        kept = latest / "files" / rel
        before = sha(kept.read_bytes()) if rel in journal["saved"] else None
        if current == before:
            continue  # never written, or already undone
        if current is not None and current != journal["after"][rel]:
            changed.append(rel)
        undo.append((rel, path, kept if before else None))
    if changed:
        kit.fail(
            "Not rolled back: these changed after that run, and undoing it would lose your work.\n- "
            + "\n- ".join(changed)
            + "\nMove your changes aside and run project-rollback again."
        )
    for rel, path, kept in undo:
        if kept is None:
            path.unlink()
            prune(project, path.parent)
        else:
            write_atomic(path, kept.read_bytes(), kept.stat().st_mode & 0o777)
    manifest_path = safe_path(project, MANIFEST)
    if (latest / "manifest.json").is_file():
        write_atomic(manifest_path, (latest / "manifest.json").read_bytes())
    else:
        manifest_path.unlink(missing_ok=True)
    shutil.rmtree(latest)
    print(f"Rolled back the run of {latest.name}.")


def verify(project: Path) -> None:
    project = require_project(project)
    manifest = load_manifest(project)
    if not manifest["tools"]:
        kit.fail("FAIL: the kit is not installed in this project.")
    problems = []
    for rel, row in sorted(manifest["files"].items()):
        path = safe_path(project, rel)
        if not path.is_file():
            problems.append(f"missing: {rel}")
        elif sha(path.read_bytes()) != row["sha"]:
            problems.append(f"changed: {rel}")
    if manifest.get("block"):
        _, current, _ = split_block(read_agents(project))
        if not current or block_hash(current) != manifest["block"]["sha"]:
            problems.append("changed: the kit block in AGENTS.md")
    if problems:
        kit.fail("FAIL:\n- " + "\n- ".join(problems))
    print(f"PASS: {len(manifest['files'])} files for {', '.join(manifest['tools'])} match the manifest.")
