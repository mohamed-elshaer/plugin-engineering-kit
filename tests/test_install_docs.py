#!/usr/bin/env python3
"""Every project command written in the guides runs, and every guide link exists."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", *sorted((ROOT / "docs" / "installation").glob("*.md"))]


class InstallDocsTests(unittest.TestCase):
    def test_documented_project_commands_run(self) -> None:
        commands = []
        for doc in DOCS:
            text = doc.read_text(encoding="utf-8")
            commands += re.findall(r"^python3 (scripts/kit\.py project-.*)$", text, re.M)
        self.assertGreaterEqual(len(commands), 10)
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory).resolve()
            for command in commands:
                args = [a.replace("/path/to/project", str(project)) for a in command.split()]
                if args[1] != "project-install":
                    # Each follows an install in its guide.
                    subprocess.run(
                        [sys.executable, "-B", args[0], "project-install", "--tool", "all", "--project", str(project)],
                        cwd=ROOT, capture_output=True, check=True,
                    )
                result = subprocess.run(
                    [sys.executable, "-B", *args], cwd=ROOT, text=True, capture_output=True
                )
                with self.subTest(command):
                    self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def test_relative_links_resolve(self) -> None:
        for doc in DOCS:
            for target in re.findall(r"\]\(([^)#:]+\.md)\)", doc.read_text(encoding="utf-8")):
                with self.subTest(doc=doc.name, target=target):
                    self.assertTrue((doc.parent / target).is_file())


if __name__ == "__main__":
    unittest.main()
