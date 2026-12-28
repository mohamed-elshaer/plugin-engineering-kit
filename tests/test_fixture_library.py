#!/usr/bin/env python3
"""The cross-layer fixture runs, and its expected-answer file matches the code."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "library-loans"
EXPECTED = ROOT / "tests" / "intelligence" / "library-loans.expected.json"


class LibraryFixtureTests(unittest.TestCase):
    def test_fixture_tests_pass(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."],
            cwd=FIXTURE,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ran 2 tests", result.stderr)

    def test_every_expected_fact_is_anchored_in_the_code(self) -> None:
        for fact in json.loads(EXPECTED.read_text(encoding="utf-8"))["facts"]:
            with self.subTest(fact["id"]):
                self.assertIn(fact["anchor"], (FIXTURE / fact["path"]).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
