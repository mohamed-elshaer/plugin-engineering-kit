#!/usr/bin/env python3
"""The kit's written intelligence is preserved, and the guard notices a loss."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import intelligence_manifest as manifest  # noqa: E402


class IntelligenceBaselineTests(unittest.TestCase):
    def test_no_baseline_line_is_lost(self) -> None:
        self.assertEqual(manifest.missing(ROOT), {})

    def test_moving_a_line_passes_and_removing_it_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "rules").mkdir()
            rule = root / "rules" / "a.mdc"
            rule.write_text("Never claim a test ran when it did not.\n", encoding="utf-8")
            manifest.capture(root)
            (root / "packs").mkdir()
            shutil.move(rule, root / "packs" / "a.md")
            self.assertEqual(manifest.missing(root), {})
            (root / "packs" / "a.md").write_text("Run tests when convenient.\n", encoding="utf-8")
            self.assertEqual(manifest.missing(root), {"rules/a.mdc": 1})


if __name__ == "__main__":
    unittest.main()
