#!/usr/bin/env python3
"""Native files for Claude Code, Cursor and Codex, generated from the kit's one source.

Nothing here rewrites instructions. A platform gets the same text in its own layout;
the only edit is the install path of the kit's scripts.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import kit

TOOLS = ("claude", "cursor", "codex")
BLOCK_BEGIN = "<!-- engineering-kit:begin -->"
BLOCK_END = "<!-- engineering-kit:end -->"
AGENTS_FILE = "AGENTS.md"
CODEX_DOC_LIMIT = 32768
SKILL_ROOT = {"claude": ".claude/skills", "cursor": ".cursor/skills", "codex": ".agents/skills"}
ON_DEMAND_ROOT = {"claude": ".claude/kit-rules", "codex": ".agents/kit-rules"}

# Long always-on rules that Claude Code loads in short form. The source text is unchanged.
CLAUDE_SHORTENED = {"engineering-workflow": "claude-engineering-workflow.md"}
# Claude Code model per agent; the others follow the session's model.
CLAUDE_AGENT_MODELS = {
    "documentation-engineer": "sonnet",
    "qa-engineer": "sonnet",
    "principal-tech-lead": "opus",
    "security-reviewer": "opus",
}
CLAUDE_SETTINGS = ".claude/settings.json"
# Generated output that costs context and is not edited by hand. `bin` is limited to .NET's
# build folders because other projects keep source scripts in bin/.
CLAUDE_DENY = tuple(
    f"Read({pattern})"
    for pattern in (
        "**/node_modules/**", "**/bin/Debug/**", "**/bin/Release/**", "**/obj/**",
        "**/dist/**", "**/.nuxt/**", "**/.next/**", "**/*.min.js", "**/*.min.css", "**/*.map",
    )
)

# The user-level and project-level Cursor paths the skills spell out, in POSIX and Windows form.
_USER_SKILL_PATH = re.compile(
    r"(?:\$HOME|\$env:USERPROFILE|%USERPROFILE%)(?P<sep>[/\\])\.cursor[/\\]skills[/\\]"
    r"mohamed-senior-engineering-kit[/\\][a-z]+[/\\]"
)
_PROJECT_SKILL_PATH = re.compile(r"\.cursor(?P<sep>[/\\])skills[/\\]")


def retarget(text: str, tool: str) -> str:
    if tool == "cursor":
        return text
    root = SKILL_ROOT[tool]

    def replace(match: re.Match[str]) -> str:
        sep = match.group("sep")
        return root.replace("/", sep) + sep

    return _PROJECT_SKILL_PATH.sub(replace, _USER_SKILL_PATH.sub(replace, text))


def rule_parts(path: Path) -> tuple[dict[str, str], str]:
    meta, body = kit.split_frontmatter(kit.read_kit_text(path), path)
    return meta, body.strip() + "\n"


def globs_of(meta: dict[str, str]) -> list[str]:
    return [g.strip() for g in re.split(r"[,\n]", meta.get("globs", "")) if g.strip()]


def profile_rules(profile: str) -> list[Path]:
    return [kit.ROOT / "rules" / name for name in kit.PROFILES[profile]["rules"]]


def skill_files(tool: str, profile: str) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for folder in kit.selected_skills(profile):
        meta, _ = kit.split_frontmatter(kit.read_kit_text(folder / "SKILL.md"), folder / "SKILL.md")
        base = f"{SKILL_ROOT[tool]}/{folder.name}"
        for path in sorted(folder.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.name == ".DS_Store":
                continue
            data = path.read_bytes()
            if path.suffix == ".md":
                data = retarget(data.decode("utf-8"), tool).encode("utf-8")
            out[f"{base}/{path.relative_to(folder).as_posix()}"] = data
        if tool == "codex" and meta.get("disable-model-invocation") == "true":
            out[f"{base}/agents/openai.yaml"] = b"policy:\n  allow_implicit_invocation: false\n"
    return out


def on_demand_index(tool: str, entries: list[tuple[str, str]]) -> str:
    lines = [
        "## Rules to read when they apply",
        "",
        "Read the file before doing work it describes.",
        "",
    ]
    lines += [f"- `{ON_DEMAND_ROOT[tool]}/{name}.md`: {when}" for name, when in entries]
    return "\n".join(lines) + "\n"


def claude_files(profile: str) -> dict[str, str]:
    out: dict[str, str] = {}
    on_demand: list[tuple[str, str]] = []
    for path in profile_rules(profile):
        meta, body = rule_parts(path)
        body = retarget(body, "claude")
        target = f".claude/rules/engineering-kit/{path.stem}.md"
        if path.stem in CLAUDE_SHORTENED:
            # The full text is read when a change needs it; a short trigger stays loaded.
            out[f"{ON_DEMAND_ROOT['claude']}/{path.stem}.md"] = body
            out[target] = kit.read_kit_text(kit.ROOT / "context" / CLAUDE_SHORTENED[path.stem])
        elif meta.get("alwaysApply") == "true":
            out[target] = body
        elif globs_of(meta):
            paths = "".join(f"  - {json.dumps(g)}\n" for g in globs_of(meta))
            out[target] = f"---\npaths:\n{paths}---\n\n{body}"
        else:
            out[f"{ON_DEMAND_ROOT['claude']}/{path.stem}.md"] = body
            on_demand.append((path.stem, meta["description"]))
    if on_demand:
        out[".claude/rules/engineering-kit/on-demand.md"] = (
            f"<!-- {kit.MARKER} -->\n" + on_demand_index("claude", on_demand)
        )
    out[".claude/rules/engineering-kit/context-discipline.md"] = kit.read_kit_text(
        kit.ROOT / "context" / "claude-context-discipline.md"
    )
    for path in sorted((kit.ROOT / "agents").glob("*.md")):
        meta, body = kit.split_frontmatter(kit.read_kit_text(path), path)
        head = [
            "---",
            f"name: {meta['name']}",
            f"description: {json.dumps(meta['description'], ensure_ascii=False)}",
            f"model: {CLAUDE_AGENT_MODELS.get(meta['name'], 'inherit')}",
        ]
        if meta.get("readonly") == "true":
            head.append("disallowedTools: Write, Edit, NotebookEdit")
        out[f".claude/agents/{path.name}"] = "\n".join(head + ["---", ""]) + retarget(body, "claude")
    return out


def codex_files(profile: str) -> tuple[dict[str, str], str]:
    """Owned files, plus the block to keep inside the project's AGENTS.md."""
    out: dict[str, str] = {}
    always: list[str] = []
    on_demand: list[tuple[str, str]] = []
    for path in profile_rules(profile):
        meta, body = rule_parts(path)
        body = retarget(body, "codex")
        if meta.get("alwaysApply") == "true":
            always.append(body)
            continue
        out[f"{ON_DEMAND_ROOT['codex']}/{path.stem}.md"] = body
        globs = globs_of(meta)
        when = f"editing files matching {', '.join(globs)}" if globs else meta["description"]
        on_demand.append((path.stem, when))
    for path in sorted((kit.ROOT / "agents").glob("*.md")):
        meta, body = kit.split_frontmatter(kit.read_kit_text(path), path)
        instructions = retarget(body.strip() + "\n", "codex")
        if meta.get("readonly") == "true":
            # Codex keeps the parent's sandbox for a subagent, so this is the only limit.
            instructions = "Read-only role: do not create, edit or delete files.\n\n" + instructions
        out[f".codex/agents/{path.stem}.toml"] = "".join(
            f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
            for key, value in (
                ("name", meta["name"]),
                ("description", meta["description"]),
                ("developer_instructions", instructions),
            )
        )
    block = "\n".join(always)
    if on_demand:
        block += "\n" + on_demand_index("codex", on_demand)
    return out, f"{BLOCK_BEGIN}\n{block}{BLOCK_END}\n"


def cursor_files(profile: str) -> dict[str, bytes]:
    out = {f".cursor/rules/{p.name}": p.read_bytes() for p in profile_rules(profile)}
    for path in sorted((kit.ROOT / "agents").glob("*.md")):
        out[f".cursor/agents/{path.name}"] = path.read_bytes()
    return out


def build(tool: str, profile: str) -> tuple[dict[str, bytes], str | None]:
    """Return ({project-relative path: bytes}, AGENTS.md block or None)."""
    if tool not in TOOLS:
        kit.fail(f"Unknown tool '{tool}'. Choose: {', '.join(TOOLS)}")
    if profile not in kit.PROFILES:
        kit.fail(f"Unknown profile '{profile}'. Choose: {', '.join(kit.PROFILES)}")
    files = skill_files(tool, profile)
    block = None
    if tool == "cursor":
        files.update(cursor_files(profile))
    elif tool == "claude":
        files.update({k: v.encode("utf-8") for k, v in claude_files(profile).items()})
    else:
        text, block = codex_files(profile)
        files.update({k: v.encode("utf-8") for k, v in text.items()})
    return files, block
