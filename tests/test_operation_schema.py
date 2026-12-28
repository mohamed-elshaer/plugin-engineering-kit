#!/usr/bin/env python3
"""The v0 operation record can describe the fixture's operation."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "skills" / "global" / "deep-project-intelligence" / "state-templates" / "operation.schema.json"
RECORD = ROOT / "tests" / "intelligence" / "borrow-book.operation.json"
FIXTURE = ROOT / "tests" / "fixtures" / "library-loans"
sys.path.insert(0, str(SCHEMA.parents[1]))

import operations  # noqa: E402

errors = operations.schema_errors


class OperationSchemaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.record = json.loads(RECORD.read_text(encoding="utf-8"))

    def test_fixture_record_is_valid_and_points_at_real_code(self) -> None:
        self.assertEqual(errors(self.record, self.schema, self.schema), [])
        for stage in self.record["stages"]:
            text = (FIXTURE / stage["path"]).read_text(encoding="utf-8")
            self.assertIn(stage["symbol"], text)

    def test_a_relation_without_provenance_is_rejected(self) -> None:
        del self.record["relations"][0]["provenance"]
        self.assertTrue(errors(self.record, self.schema, self.schema))


def cli(repo, *args):
    return subprocess.run(
        [sys.executable, "-B", str(SCHEMA.parents[1] / "operations.py"), "--repo", str(repo), *args],
        text=True, encoding="utf-8", capture_output=True,
    )


class OperationCommandTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name).resolve() / "app"
        shutil.copytree(FIXTURE, self.repo)

    def test_record_query_and_go_stale(self) -> None:
        self.assertEqual(cli(self.repo, "add", str(RECORD)).returncode, 0)
        self.assertEqual(cli(self.repo, "add", str(RECORD)).returncode, 0)
        self.assertEqual(cli(self.repo, "list").stdout.count("OP-0001"), 1)
        self.assertIn("[hypothesis]", cli(self.repo, "show", "OP-0001").stdout)
        self.assertIn("1 recorded operation(s)", cli(self.repo, "impact", "loan_audit").stdout)
        self.assertEqual(cli(self.repo, "check").returncode, 0)
        loans = self.repo / "backend" / "loans.py"
        loans.write_text("def lend():\n    pass\n", encoding="utf-8")
        result = cli(self.repo, "check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("borrow is no longer in backend/loans.py", result.stderr)

    def test_a_record_naming_a_missing_file_is_refused(self) -> None:
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        record["stages"][0]["path"] = "frontend/imagined.js"
        path = self.repo / "record.json"
        path.write_text(json.dumps(record), encoding="utf-8")
        result = cli(self.repo, "add", str(path))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("imagined.js", result.stderr)
        self.assertFalse((self.repo / operations.STORE).exists())

    def test_vue_literal_is_linked_to_the_aspnet_route(self) -> None:
        controller = self.repo / "api" / "SalesController.cs"
        controller.parent.mkdir()
        controller.write_text(
            '[Route("ItemTransactions-Sales")]\npublic class SalesController : Base\n{\n'
            '  [HttpPost]\n  [CheckPermission(1)]\n  public Task Create() => null;\n'
            '  [HttpGet("{id}")]\n  public Task Get(int id) => null;\n}\n'
            '[Route("api/[controller]")]\npublic class CustomersController : Base\n{\n'
            '  [HttpPost("[action]")]\n  public Task Merge() => null;\n}\n',
            encoding="utf-8",
        )
        (self.repo / "Edit.vue").write_text(
            "<script>\nconst url = 'ItemTransactions-Sales';\n"
            "this.get(`ItemTransactions-Sales/${id}`);\n</script>\n",
            encoding="utf-8",
        )
        found = {(r["verb"], r["route"]): r for r in json.loads(cli(self.repo, "routes", "--json").stdout)}
        self.assertEqual(found[("POST", "ItemTransactions-Sales")]["clients"], ["Edit.vue:2"])
        self.assertEqual(found[("GET", "ItemTransactions-Sales/{id}")]["clients"], ["Edit.vue:3"])
        self.assertIn(("POST", "Customers/Merge"), found)
        self.assertEqual(found[("POST", "ItemTransactions-Sales")]["provenance"], "static_inferred")

    def test_a_router_screen_path_is_not_an_api_call(self) -> None:
        (self.repo / "InvoicesController.cs").write_text(
            '[Route("api/invoices")]\npublic class InvoicesController : Base\n{\n'
            '  [HttpGet("{id}")]\n  public Task Get(int id) => null;\n}\n',
            encoding="utf-8",
        )
        (self.repo / "router.js").write_text(
            'routes: [{ path: "/invoices" }, { path: "/invoices/" }]\n', encoding="utf-8"
        )
        found = json.loads(cli(self.repo, "routes", "invoices", "--json").stdout)
        self.assertEqual([r["clients"] for r in found], [[]])


class RouteAccuracyTests(unittest.TestCase):
    """Measured on tests/fixtures/route-links, whose right answer is written down."""

    def test_no_wrong_and_no_missed_route_or_link_on_the_labelled_cases(self) -> None:
        fixture = ROOT / "tests" / "fixtures" / "route-links"
        expected = json.loads((fixture / "expected.json").read_text(encoding="utf-8"))
        found = operations.scan_routes(fixture.resolve(), "regex")
        self.assertEqual(sorted(f"{r['verb']} {r['route']}" for r in found), sorted(expected["routes"]))
        links = sorted([f"{r['verb']} {r['route']}", c] for r in found for c in r["clients"])
        self.assertEqual(links, sorted(expected["links"]))

    @unittest.skipUnless(operations.analyzers.available(), "optional parsers are not installed")
    def test_parsers_read_both_labelled_sets_completely(self) -> None:
        for name in ("route-links", "route-links-hard"):
            fixture = ROOT / "tests" / "fixtures" / name
            expected = json.loads((fixture / "expected.json").read_text(encoding="utf-8"))
            found = operations.scan_routes(fixture.resolve(), "ast")
            with self.subTest(name):
                self.assertEqual(sorted(f"{r['verb']} {r['route']}" for r in found), sorted(expected["routes"]))
                links = sorted([f"{r['verb']} {r['route']}", c] for r in found for c in r["clients"])
                self.assertEqual(links, sorted(expected["links"]))


class ImpactTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name).resolve()
        self.repo = self.base / "app"
        shutil.copytree(ROOT / "tests" / "fixtures" / "route-links", self.repo)
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "base"]):
            subprocess.run(
                ["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                check=True, capture_output=True,
            )

    def test_changed_controller_lists_its_callers_and_compare_sees_a_removed_route(self) -> None:
        before = self.base / "before.json"
        before.write_text(cli(self.repo, "routes", "--json").stdout, encoding="utf-8")
        self.assertIn("No route or link differences", cli(self.repo, "compare", str(before)).stdout)
        base = self.repo / "server" / "BaseLookupController.cs"
        base.write_text(base.read_text(encoding="utf-8").replace('"lookup-list"', '"lookup-all"'), encoding="utf-8")
        changed = cli(self.repo, "impact", "--changed")
        self.assertEqual(changed.returncode, 0, changed.stderr)
        self.assertIn("declares DELETE store-houses/{id} <- client/stores.js:2", changed.stdout)
        after = cli(self.repo, "compare", str(before)).stdout
        self.assertIn("removed route: GET store-houses/lookup-list (was named by client/stores.js)", after)
        self.assertIn("new route: GET store-houses/lookup-all", after)

if __name__ == "__main__":
    unittest.main()
