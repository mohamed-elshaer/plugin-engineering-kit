#!/usr/bin/env python3
"""project-install never loses the project's own files, and can be undone."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "scripts" / "kit.py"


def run(command: str, project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", str(KIT), command, "--project", str(project), *args],
        text=True,
        encoding="utf-8",
        capture_output=True,
    )


def snapshot(project: Path) -> dict[str, bytes]:
    return {
        p.relative_to(project).as_posix(): p.read_bytes()
        for p in project.rglob("*")
        if p.is_file() and ".engineering-kit" not in p.parts
    }


class ProjectInstallTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name).resolve()
        self.project = self.base / "app"
        self.project.mkdir()
        (self.project / "AGENTS.md").write_bytes(b"# Our rules\r\nKeep tabs.\r\n")
        own = self.project / ".claude" / "agents"
        own.mkdir(parents=True)
        (own / "qa-engineer.md").write_text("our own agent\n")
        skill = self.project / ".agents" / "skills" / "safe-refactoring"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("our own skill\n")
        self.original = snapshot(self.project)

    def install(self, *args: str, tool: str = "all") -> subprocess.CompletedProcess[str]:
        return run("project-install", self.project, "--tool", tool, *args)

    def test_deny_rules_are_merged_and_taken_back_without_touching_the_users_settings(self) -> None:
        settings = self.project / ".claude" / "settings.json"
        mine = {"model": "x", "permissions": {"allow": ["Bash(ls)"], "deny": ["Read(secret.txt)"]}}
        settings.write_text(json.dumps(mine), encoding="utf-8")
        self.install(tool="claude")
        deny = json.loads(settings.read_text(encoding="utf-8"))["permissions"]["deny"]
        self.assertEqual(deny[0], "Read(secret.txt)")
        self.assertIn("Read(**/node_modules/**)", deny)

        # A rule the user deletes stays deleted on the next run.
        data = json.loads(settings.read_text(encoding="utf-8"))
        data["permissions"]["deny"].remove("Read(**/dist/**)")
        settings.write_text(json.dumps(data), encoding="utf-8")
        self.install(tool="claude")
        self.assertNotIn("Read(**/dist/**)", settings.read_text(encoding="utf-8"))

        self.assertEqual(run("project-uninstall", self.project).returncode, 0)
        self.assertEqual(json.loads(settings.read_text(encoding="utf-8")), mine)

    def test_settings_the_kit_created_are_removed_and_unreadable_ones_left_alone(self) -> None:
        settings = self.project / ".claude" / "settings.json"
        self.install(tool="claude")
        self.assertTrue(settings.is_file())
        self.assertEqual(run("project-rollback", self.project).returncode, 0)
        self.assertFalse(settings.exists())
        self.install(tool="claude")
        self.assertEqual(run("project-uninstall", self.project).returncode, 0)
        self.assertFalse(settings.exists())

        settings.parent.mkdir(exist_ok=True)
        settings.write_text("{ broken", encoding="utf-8")
        result = self.install(tool="claude")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(settings.read_text(encoding="utf-8"), "{ broken")

    def test_dry_run_writes_nothing(self) -> None:
        result = self.install("--dry-run")
        self.assertIn("nothing written", result.stdout)
        self.assertEqual(snapshot(self.project), self.original)
        self.assertFalse((self.project / ".engineering-kit").exists())

    def test_install_keeps_user_files_and_reports_partial(self) -> None:
        result = self.install()
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("PARTIAL", result.stdout)
        after = snapshot(self.project)
        for name in (".claude/agents/qa-engineer.md", ".agents/skills/safe-refactoring/SKILL.md"):
            self.assertEqual(after[name], self.original[name])
        self.assertNotIn(".agents/skills/safe-refactoring/reference.md", after)
        self.assertTrue(after["AGENTS.md"].startswith(self.original["AGENTS.md"]))
        self.assertEqual(run("project-verify", self.project).returncode, 0)

    def test_second_install_changes_nothing(self) -> None:
        self.install()
        first = snapshot(self.project)
        backups = list((self.project / ".engineering-kit" / "backup").iterdir())
        self.assertIn("0 create, 0 update, 0 remove", self.install().stdout)
        self.assertEqual(snapshot(self.project), first)
        self.assertEqual(list((self.project / ".engineering-kit" / "backup").iterdir()), backups)

    def test_uninstall_restores_the_original_bytes(self) -> None:
        self.install()
        self.assertEqual(run("project-uninstall", self.project).returncode, 0)
        self.assertEqual(snapshot(self.project), self.original)

    def test_uninstalling_one_tool_keeps_the_others(self) -> None:
        self.install()
        run("project-uninstall", self.project, "--tool", "codex")
        after = snapshot(self.project)
        self.assertEqual(after["AGENTS.md"], self.original["AGENTS.md"])
        self.assertFalse(any(n.startswith(".codex/") for n in after))
        self.assertTrue(any(n.startswith(".cursor/") for n in after))
        self.assertEqual(run("project-verify", self.project).returncode, 0)

    def test_an_edited_file_survives_update_and_uninstall(self) -> None:
        self.install()
        edited = self.project / ".claude" / "agents" / "backend-engineer.md"
        edited.write_text("tuned by us\n")
        self.assertIn("you edited it", self.install().stdout)
        self.assertNotEqual(run("project-verify", self.project).returncode, 0)
        run("project-uninstall", self.project)
        self.assertEqual(edited.read_text(), "tuned by us\n")

    def test_overwrite_is_undone_by_rollback(self) -> None:
        self.install("--overwrite", tool="claude")
        own = self.project / ".claude" / "agents" / "qa-engineer.md"
        self.assertIn("name: qa-engineer", own.read_text(encoding="utf-8"))
        result = run("project-rollback", self.project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(snapshot(self.project), self.original)

    def test_refuses_a_destination_outside_the_project(self) -> None:
        outside = self.base / "outside"
        outside.mkdir()
        try:
            (self.project / ".codex").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks are not available")
        result = self.install(tool="codex")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("outside the project", result.stderr)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), self.original["AGENTS.md"])

    def test_damaged_markers_stop_the_install(self) -> None:
        (self.project / "AGENTS.md").write_text("<!-- engineering-kit:begin -->\nhalf\n")
        result = self.install(tool="codex")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("markers are damaged", result.stderr)
        self.assertFalse((self.project / ".codex").exists())

    def test_rollback_refuses_to_discard_later_edits(self) -> None:
        self.install(tool="codex")
        agents = self.project / "AGENTS.md"
        agents.write_bytes(agents.read_bytes() + b"MY NOTES\n")
        result = run("project-rollback", self.project)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("lose your work", result.stderr)
        self.assertIn(b"MY NOTES", agents.read_bytes())
        self.assertTrue((self.project / ".codex").exists())

    def test_uninstall_keeps_files_that_were_already_there(self) -> None:
        self.install()
        shutil.rmtree(self.project / ".engineering-kit")
        before = snapshot(self.project)
        self.install()
        run("project-uninstall", self.project)
        self.assertEqual(snapshot(self.project), before)

    def test_uninstall_restores_an_overwritten_file(self) -> None:
        self.install("--overwrite")
        run("project-uninstall", self.project)
        self.assertEqual(snapshot(self.project), self.original)

    def test_agents_file_without_a_final_newline_is_restored(self) -> None:
        for text in (b"abc", b"a\r\nb", b"\xef\xbb\xbfx", b"abc\n\n\n"):
            with self.subTest(text=text):
                (self.project / "AGENTS.md").write_bytes(text)
                self.install(tool="codex")
                run("project-uninstall", self.project)
                self.assertEqual((self.project / "AGENTS.md").read_bytes(), text)

    def test_refuses_symlinks_inside_the_project(self) -> None:
        try:
            (self.project / ".claude" / "skills").symlink_to("../.agents/skills", target_is_directory=True)
        except OSError:
            self.skipTest("symlinks are not available")
        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("is a symlink", result.stderr)
        self.assertFalse((self.project / ".codex").exists())

    def test_a_tampered_manifest_cannot_delete_project_files(self) -> None:
        self.install(tool="cursor")
        target = self.project / "app.py"
        target.write_bytes(b"code\n")
        path = self.project / ".engineering-kit" / "manifest.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["files"]["app.py"] = {"sha": hashlib.sha256(b"code\n").hexdigest(), "tool": "cursor"}
        path.write_text(json.dumps(data), encoding="utf-8")
        result = run("project-uninstall", self.project)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("never writes", result.stderr)
        self.assertTrue(target.exists())

    def test_a_run_that_does_nothing_is_not_what_rollback_undoes(self) -> None:
        self.install(tool="claude")
        run("project-uninstall", self.project, "--tool", "cursor")
        self.assertEqual(run("project-rollback", self.project).returncode, 0)
        self.assertEqual(snapshot(self.project), self.original)

    def test_leaving_a_profile_releases_a_restored_file(self) -> None:
        own = self.project / ".claude" / "skills" / "vue-erp-frontend" / "SKILL.md"
        own.parent.mkdir(parents=True)
        own.write_bytes(b"ours kit:mohamed-senior-engineering-kit\n")
        self.install("--overwrite", tool="claude")
        self.install("--profile", "core", tool="claude")
        self.assertEqual(own.read_bytes(), b"ours kit:mohamed-senior-engineering-kit\n")
        self.assertEqual(run("project-verify", self.project).returncode, 0)
        self.assertEqual(self.install("--profile", "core", tool="claude").returncode, 0)
        self.assertNotIn("vue-erp-frontend", self.install("--profile", "core", tool="claude").stdout)

    def test_rollback_works_once_changes_are_moved_aside(self) -> None:
        self.install(tool="codex")
        agents = self.project / "AGENTS.md"
        agents.write_bytes(agents.read_bytes() + b"NOTES\n")
        self.assertNotEqual(run("project-rollback", self.project).returncode, 0)
        agents.unlink()
        self.assertEqual(run("project-rollback", self.project).returncode, 0)
        self.assertEqual(snapshot(self.project), self.original)

    def test_a_skipped_block_can_still_be_removed_later(self) -> None:
        self.install(tool="claude,codex")
        agents = self.project / "AGENTS.md"
        installed = agents.read_bytes()
        agents.write_bytes(installed.replace(b"# ", b"# edited ", 3))
        run("project-uninstall", self.project, "--tool", "codex")
        agents.write_bytes(installed)
        run("project-uninstall", self.project)
        self.assertEqual(agents.read_bytes(), self.original["AGENTS.md"])

    def test_agents_file_converted_to_crlf_loses_only_the_block(self) -> None:
        agents = self.project / "AGENTS.md"
        agents.write_bytes(b"a\n")
        self.install(tool="codex")
        agents.write_bytes(agents.read_bytes().replace(b"\n", b"\r\n"))
        run("project-uninstall", self.project)
        self.assertEqual(agents.read_bytes(), b"a\r\n")

    def test_agents_file_rewritten_by_the_user_is_restored(self) -> None:
        agents = self.project / "AGENTS.md"
        for first in (None, b"abc\n"):
            with self.subTest(first=first):
                agents.unlink(missing_ok=True)
                if first:
                    agents.write_bytes(first)
                self.install(tool="codex")
                agents.write_bytes(b"mine")
                self.install(tool="codex")
                run("project-uninstall", self.project)
                self.assertEqual(agents.read_bytes(), b"mine")

    def test_a_tampered_manifest_cannot_claim_agents_md(self) -> None:
        self.install(tool="claude")
        path = self.project / ".engineering-kit" / "manifest.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        digest = hashlib.sha256(self.original["AGENTS.md"]).hexdigest()
        data["files"]["AGENTS.md"] = {"sha": digest, "tool": "claude"}
        path.write_text(json.dumps(data), encoding="utf-8")
        self.assertNotEqual(run("project-uninstall", self.project).returncode, 0)
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), self.original["AGENTS.md"])

    def test_refuses_the_kit_repository(self) -> None:
        result = run("project-install", ROOT, "--tool", "claude")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
