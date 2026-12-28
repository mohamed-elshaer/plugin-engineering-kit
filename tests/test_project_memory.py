#!/usr/bin/env python3
"""A module card is reported stale when what it was written from changes."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "global" / "understand" / "memory.py"


class MemoryTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve() / "app"
        (self.root / "Sales").mkdir(parents=True)
        (self.root / "Sales" / "Invoice.cs").write_bytes(b"class Invoice\n{\n}\n")

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--repo", str(self.root), *args],
            text=True, encoding="utf-8", capture_output=True,
        )

    def test_status_follows_changes_new_neighbours_and_deletions(self) -> None:
        self.assertIn("NEW sales", self.run_script("status", "sales").stdout)
        self.assertEqual(self.run_script("record", "sales", "Sales/Invoice.cs").returncode, 0)
        self.assertIn("CURRENT sales", self.run_script("status").stdout)

        # Line endings alone are not a change.
        (self.root / "Sales" / "Invoice.cs").write_bytes(b"class Invoice\r\n{\r\n}\r\n")
        self.assertIn("CURRENT sales", self.run_script("status").stdout)

        (self.root / "Sales" / "Invoice.cs").write_bytes(b"class Invoice { int x; }\n")
        (self.root / "Sales" / "Return.cs").write_bytes(b"class Return {}\n")
        stale = self.run_script("status", "sales").stdout
        self.assertIn("changed: Sales/Invoice.cs", stale)
        self.assertIn("new beside them: Sales/Return.cs", stale)

        (self.root / "Sales" / "Invoice.cs").unlink()
        self.assertIn("missing: Sales/Invoice.cs", self.run_script("status").stdout)

    def test_files_outside_the_project_are_refused(self) -> None:
        (self.root.parent / "other.cs").write_text("x", encoding="utf-8")
        for bad in (["sales", "../other.cs"], ["../sales", "Sales/Invoice.cs"]):
            self.assertNotEqual(self.run_script("record", *bad).returncode, 0)
        self.assertFalse((self.root / "docs").exists())


if __name__ == "__main__":
    unittest.main()
