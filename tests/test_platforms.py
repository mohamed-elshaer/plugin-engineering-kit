#!/usr/bin/env python3
"""Each platform receives every instruction, in a layout it can read."""

from __future__ import annotations

import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import intelligence_manifest as manifest  # noqa: E402
import kit  # noqa: E402
import platforms  # noqa: E402


def body_of(path: Path) -> str:
    return kit.split_frontmatter(kit.read_kit_text(path), path)[1]


def output_text(tool: str) -> str:
    files, block = platforms.build(tool, "all")
    parts = [data.decode("utf-8") for name, data in sorted(files.items()) if name.endswith((".md", ".mdc"))]
    for name, data in files.items():
        if name.endswith(".toml"):
            for line in data.decode("utf-8").splitlines():
                parts.append(json.loads(line.split(" = ", 1)[1]))
    return "\n".join(parts + [block or ""])


class PlatformBuildTests(unittest.TestCase):
    def test_no_instruction_line_is_dropped(self) -> None:
        sources = [*(ROOT / "rules").glob("*.mdc"), *(ROOT / "agents").glob("*.md")]
        sources += [p for p in (ROOT / "skills").rglob("*.md")]
        for tool in platforms.TOOLS:
            have = {" ".join(line.split()) for line in output_text(tool).splitlines()}
            lost = Counter()
            for source in sources:
                text = platforms.retarget(source.read_text(encoding="utf-8"), tool)
                if text.startswith("---\n"):
                    text = text.split("\n---\n", 1)[1]
                for line in text.splitlines():
                    line = " ".join(line.split())
                    if len(line) >= manifest.MIN_CHARS and line not in have:
                        lost[source.relative_to(ROOT).as_posix()] += 1
            with self.subTest(tool):
                self.assertEqual(dict(lost), {})

    def test_cursor_output_is_byte_identical_to_the_source(self) -> None:
        files, block = platforms.build("cursor", "all")
        self.assertIsNone(block)
        for name, data in files.items():
            kind, rest = name.removeprefix(".cursor/").split("/", 1)
            if kind == "skills":
                folder, relative = rest.split("/", 1)
                source = next(p for p in (ROOT / "skills").glob(f"*/{folder}")) / relative
            else:
                source = ROOT / kind / rest
            self.assertEqual(data, source.read_bytes(), name)

    def test_counts_and_frontmatter(self) -> None:
        for tool, root in platforms.SKILL_ROOT.items():
            files, _ = platforms.build(tool, "all")
            skills = [n for n in files if n.startswith(root) and n.endswith("/SKILL.md")]
            self.assertEqual(len(skills), kit.EXPECTED_SKILLS, tool)
            suffix = ".toml" if tool == "codex" else ".md"
            agents = [n for n in files if n.startswith(f".{tool}/agents/") and n.endswith(suffix)]
            self.assertEqual(len(agents), kit.EXPECTED_AGENTS, tool)

    def test_script_paths_point_at_the_installed_skill(self) -> None:
        for tool in ("claude", "codex"):
            text = output_text(tool)
            self.assertNotIn(".cursor/skills", text)
            self.assertNotIn(".cursor\\skills", text)
            self.assertIn(f"{platforms.SKILL_ROOT[tool]}/project-intelligence/discover.py", text)

    def test_rule_loading_matches_the_source_intent(self) -> None:
        files, _ = platforms.build("claude", "all")
        always = files[".claude/rules/engineering-kit/never-claim-unrun-tests.md"].decode()
        self.assertFalse(always.startswith("---"))
        sql = files[".claude/rules/engineering-kit/sql-server-stored-procedures.md"].decode()
        self.assertTrue(sql.startswith('---\npaths:\n  - "**/*.sql"\n---\n'))
        self.assertIn(".claude/kit-rules/security-baseline.md", files)
        self.assertIn(
            "disallowedTools: Write, Edit, NotebookEdit",
            files[".claude/agents/security-reviewer.md"].decode(),
        )
        self.assertNotIn("disallowedTools", files[".claude/agents/backend-engineer.md"].decode())

    def test_codex_specifics(self) -> None:
        files, block = platforms.build("codex", "all")
        self.assertIn(b"allow_implicit_invocation: false", files[".agents/skills/engineering-report/agents/openai.yaml"])
        self.assertIn(b"Read-only role", files[".codex/agents/security-reviewer.toml"])
        self.assertNotIn(b"sandbox_mode", b"".join(v for k, v in files.items() if k.endswith(".toml")))
        self.assertLess(len(block.encode()), platforms.CODEX_DOC_LIMIT // 2)
        try:
            import tomllib
        except ImportError:  # Python 3.10 and older
            return
        for name, data in files.items():
            if name.endswith(".toml"):
                parsed = tomllib.loads(data.decode("utf-8"))
                self.assertEqual(set(parsed), {"name", "description", "developer_instructions"})


class ShortenedRuleTests(unittest.TestCase):
    def test_claude_keeps_the_full_workflow_and_a_short_trigger_that_points_to_it(self) -> None:
        files, _ = platforms.build("claude", "erp")
        full = files[".claude/kit-rules/engineering-workflow.md"].decode("utf-8")
        short = files[".claude/rules/engineering-kit/engineering-workflow.md"].decode("utf-8")
        self.assertIn("## Push", full)
        self.assertIn(".claude/kit-rules/engineering-workflow.md", short)
        self.assertLess(len(short), len(full) // 3)
    def test_claude_agents_get_their_model_and_the_rest_follow_the_session(self) -> None:
        files, _ = platforms.build("claude", "erp")
        for name, model in (("security-reviewer", "opus"), ("qa-engineer", "sonnet"), ("backend-engineer", "inherit")):
            self.assertIn(f"\nmodel: {model}\n", files[f".claude/agents/{name}.md"].decode("utf-8"), name)

if __name__ == "__main__":
    unittest.main()
