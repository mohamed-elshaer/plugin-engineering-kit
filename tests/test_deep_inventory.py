#!/usr/bin/env python3
"""Deep Project Intelligence inventory tests. Standard library only."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "skills" / "global" / "deep-project-intelligence" / "inventory.py"
FIXTURES = ROOT / "tests" / "fixtures"
PYTHON = sys.executable


def snapshot(repo: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in repo.rglob("*"):
        if path.is_symlink() or not path.is_file():
            continue
        rel = path.relative_to(repo).as_posix()
        if rel.startswith(("docs/deep-analysis/", "docs/unified/", "docs/project-context/")):
            continue
        hashes[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def run_inventory(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [PYTHON, str(INVENTORY), str(repo), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def update_registry_rows(reg_path: Path, updates: dict[str, tuple[str, str, str, str, str, str]]) -> None:
    lines: list[str] = []
    for line in reg_path.read_text().splitlines():
        matched = False
        for key, (opened, fully, symbols, deps, status, remaining) in updates.items():
            if line.startswith(f"| `{key}` |"):
                parts = [c.strip() for c in line.strip().strip("|").split("|")]
                parts[5], parts[6], parts[7], parts[8], parts[9], parts[10] = (
                    opened,
                    fully,
                    symbols,
                    deps,
                    status,
                    remaining,
                )
                lines.append("| " + " | ".join(parts) + " |")
                matched = True
                break
        if not matched:
            lines.append(line)
    reg_path.write_text("\n".join(lines) + "\n")


class DeepInventoryTests(unittest.TestCase):
    def copy_fixture(self, name: str) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        repo = Path(directory.name) / "repo"
        shutil.copytree(FIXTURES / name, repo)
        return repo

    def test_ac3_read_only_exclusions_secrets_large_sql_and_symlinks(self) -> None:
        repo = self.copy_fixture("vue-aspnet")
        (repo / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
        (repo / "cert.key").write_text("PRIVATE-KEY-DO-NOT-READ\n")
        (repo / "id_ed25519").write_text("SSH-KEY-DO-NOT-READ\n")
        (repo / "main.tf").write_text('resource "null_resource" "ok" {}\n')
        (repo / "helper.c").write_text("int helper(void) { return 1; }\n")
        (repo / "Sales.Tests").mkdir()
        (repo / "Sales.Tests" / "InvoiceTests.cs").write_text("public class InvoiceTests {}\n")
        (repo / "database" / "big.sql").write_text("-- large sql\n" * 45_000)
        (repo / "database" / "usp_Utf16.sql").write_bytes("CREATE PROCEDURE dbo.usp_Utf16 AS SELECT 1;\n".encode("utf-16"))
        (repo / ".aws").mkdir()
        (repo / ".aws" / "credentials").write_text("aws_secret_access_key=TOPSECRET\n")
        (repo / ".terraform").mkdir()
        (repo / ".terraform" / "provider.bin").write_bytes(b"\x00\x01\x02")
        (repo / "docs" / "specs").mkdir(parents=True)
        (repo / "docs" / "specs" / "invoice.md").write_text("# Spec\nAC-1\n")

        os.symlink(repo / ".env", repo / "config-link.json")
        os.symlink(repo / "does-not-exist", repo / "dangling.link")
        outside_file = repo.parent / "outside-target.txt"
        outside_file.write_text("OUTSIDE-DATA\n")
        os.symlink(outside_file, repo / "escape.link")

        before = snapshot(repo)
        result = run_inventory(repo)
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        self.assertEqual(before, snapshot(repo))

        out = repo / "docs" / "deep-analysis"
        inventory_md = (out / "source-inventory.md").read_text()
        registry_md = (out / "file-analysis-registry.md").read_text()
        checkpoint = json.loads((out / ".checkpoint.json").read_text())

        all_generated = inventory_md + "\n" + registry_md + "\n" + json.dumps(checkpoint)
        for secret in ("super-secret-value", "hunter2", "change-me", "PRIVATE-KEY-DO-NOT-READ", "SSH-KEY-DO-NOT-READ", "OUTSIDE-DATA", "TOPSECRET"):
            self.assertNotIn(secret, all_generated)

        files = checkpoint["files"]
        self.assertFalse(any(".aws/" in p or ".terraform/" in p for p in files))
        for sec in (".env", "cert.key", "id_ed25519", "config-link.json"):
            self.assertEqual(files[sec]["status"], "Excluded With Reason")
            self.assertEqual(files[sec]["category"], "secret")
            self.assertEqual(files[sec]["sha256"], "NOT_READ_SECRET")

        self.assertEqual(files["logo.png"]["status"], "Excluded With Reason")
        self.assertEqual(files["dangling.link"]["status"], "Excluded With Reason")
        self.assertEqual(files["escape.link"]["status"], "Excluded With Reason")

        self.assertEqual(files["main.tf"]["status"], "Discovered")
        self.assertEqual(files["main.tf"]["category"], "config")
        self.assertEqual(files["helper.c"]["status"], "Discovered")
        self.assertEqual(files["helper.c"]["category"], "source_code")
        self.assertEqual(files["Sales.Tests/InvoiceTests.cs"]["category"], "test")
        self.assertEqual(files["database/big.sql"]["status"], "Discovered")
        self.assertEqual(files["database/big.sql"]["category"], "database")
        self.assertEqual(files["database/big.sql"]["lines"], 45_000)
        self.assertEqual(files["database/usp_Utf16.sql"]["status"], "Discovered")
        self.assertEqual(files["database/usp_Utf16.sql"]["category"], "database")
        self.assertEqual(files["database/usp_Utf16.sql"]["lines"], 1)
        self.assertEqual(files["docs/specs/invoice.md"]["category"], "documentation")

        total = checkpoint["counts"]["total"]
        by_status = checkpoint["counts"]["byStatus"]
        self.assertEqual(sum(by_status.values()), total)
        self.assertEqual(total, len(files))

    def test_ac3_refuses_unsafe_outputs(self) -> None:
        repo = self.copy_fixture("flutter-app")
        (repo / ".git").mkdir()
        (repo / "src").mkdir()
        (repo / "src" / "source-inventory.md").write_text("user file\n")
        outside = repo.parent / "outside-deep"
        outside_link = repo / "link-out"
        os.symlink(outside, outside_link)

        for target in (str(outside), ".", ".git", "src", str(outside_link)):
            result = run_inventory(repo, "--output", target)
            self.assertNotEqual(result.returncode, 0, f"expected failure for --output {target}")
        self.assertFalse(outside.exists())
        self.assertEqual((repo / "src" / "source-inventory.md").read_text(), "user file\n")

    def test_ac4_zero_one_multiple_doc_sources_and_auto_resume(self) -> None:
        zero_repo = self.copy_fixture("flutter-app")
        res0 = run_inventory(zero_repo)
        self.assertEqual(res0.returncode, 0, res0.stderr)
        cp0 = json.loads((zero_repo / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
        self.assertEqual(cp0["docSources"], [])
        self.assertIn("None detected", (zero_repo / "docs" / "deep-analysis" / "source-inventory.md").read_text())

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            app = root / "app"
            shutil.copytree(FIXTURES / "react-node", app)
            (app / "docs" / "source-a").mkdir(parents=True)
            (app / "docs" / "source-a" / "overview.md").write_text("# Overview\nA\n")
            (app / "docs" / "source-a" / "rules.md").write_text("# Rules\nR\n")
            (app / "docs" / "project-context").mkdir(parents=True)
            (app / "docs" / "project-context" / "projects.md").write_text("# Projects\n")

            ext_b = root / "external-docs-b"
            ext_b.mkdir()
            (ext_b / "architecture.md").write_text("# External B\nB\n")
            (ext_b / "Helper.cs").write_text("public class Helper {}\n")

            dup = run_inventory(app, "--doc-source", "Same=docs/source-a", "--doc-source", f"Same={ext_b}")
            self.assertNotEqual(dup.returncode, 0)
            self.assertIn("Duplicate", dup.stderr)

            res1 = run_inventory(app, "--doc-source", "SourceA=docs/source-a")
            self.assertEqual(res1.returncode, 0, res1.stderr)
            cp1 = json.loads((app / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            self.assertEqual(cp1["docSources"][0]["label"], "SourceA")
            self.assertEqual(cp1["docSources"][0]["count"], 2)

            res2 = run_inventory(
                app,
                "--doc-source",
                "SourceA=docs/source-a",
                "--doc-source",
                f"SourceB={ext_b}",
                "--doc-source",
                "Context=docs/project-context",
            )
            self.assertEqual(res2.returncode, 0, res2.stderr)
            cp2 = json.loads((app / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            labels = {d["label"]: d["count"] for d in cp2["docSources"]}
            self.assertEqual(labels, {"SourceA": 2, "SourceB": 2, "Context": 1})
            self.assertEqual(cp2["files"]["doc-source:SourceB/Helper.cs"]["category"], "source_code")
            self.assertEqual(cp2["files"]["doc-source:SourceB/architecture.md"]["category"], "documentation")

            # Mark an external doc file Fully Analyzed, then re-run without repeating --doc-source
            reg = app / "docs" / "deep-analysis" / "file-analysis-registry.md"
            update_registry_rows(
                reg,
                {"doc-source:SourceB/architecture.md": ("Yes", "Yes", "arch", "none", "Fully Analyzed", "none")},
            )
            res_resume = run_inventory(app)
            self.assertEqual(res_resume.returncode, 0, res_resume.stderr)
            cp3 = json.loads((app / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            self.assertEqual(cp3["files"]["doc-source:SourceB/architecture.md"]["status"], "Fully Analyzed")
            self.assertEqual({d["label"] for d in cp3["docSources"]}, {"SourceA", "SourceB", "Context"})

    def test_ac4_include_siblings_one_parent_level_and_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            grandparent = Path(tmp)
            uncle = grandparent / "uncle-api"
            uncle.mkdir()
            (uncle / "package.json").write_text('{"name":"uncle"}\n')
            (uncle / "index.js").write_text("console.log('uncle');\n")

            workspace = grandparent / "workspace"
            workspace.mkdir()
            app_a = workspace / "app-a"
            shutil.copytree(FIXTURES / "flutter-app", app_a)

            app_b = workspace / "app-b"
            (app_b / ".github" / "workflows").mkdir(parents=True)
            (app_b / ".github" / "workflows" / "ci.yml").write_text("name: CI\n")
            (app_b / ".cursor" / "rules").mkdir(parents=True)
            (app_b / ".cursor" / "rules" / "local.mdc").write_text("---\ndescription: x\n---\n")
            (app_b / "go.mod").write_text("module example.com/appb\n")
            (app_b / "main.go").write_text("package main\nfunc main() {}\n")

            hidden = workspace / ".hidden-sibling"
            hidden.mkdir()
            (hidden / "package.json").write_text('{"name":"hidden"}\n')

            res = run_inventory(app_a, "--include-siblings")
            self.assertEqual(res.returncode, 0, res.stderr)
            cp = json.loads((app_a / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            self.assertEqual(cp["siblings"], ["app-b"])
            self.assertEqual(cp["files"]["../app-b/.github/workflows/ci.yml"]["category"], "build_deploy")
            self.assertEqual(cp["files"]["../app-b/.cursor/rules/local.mdc"]["category"], "cursor_config")
            self.assertFalse(any("uncle" in path for path in cp["files"]))
            self.assertFalse(any(".hidden-sibling" in path for path in cp["files"]))

            reg = app_a / "docs" / "deep-analysis" / "file-analysis-registry.md"
            update_registry_rows(reg, {"../app-b/main.go": ("Yes", "Yes", "main", "none", "Fully Analyzed", "none")})
            res_again = run_inventory(app_a)
            self.assertEqual(res_again.returncode, 0, res_again.stderr)
            cp2 = json.loads((app_a / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
            self.assertEqual(cp2["files"]["../app-b/main.go"]["status"], "Fully Analyzed")
            self.assertTrue(cp2["includeSiblings"])

    def test_ac4_incremental_statuses_removals_and_manual_preservation(self) -> None:
        repo = self.copy_fixture("react-node")
        first = run_inventory(repo, "--batch-size", "2")
        self.assertEqual(first.returncode, 0, first.stderr)

        reg_path = repo / "docs" / "deep-analysis" / "file-analysis-registry.md"
        update_registry_rows(
            reg_path,
            {
                "package.json": ("Yes", "Yes", "scripts, deps", "react, express", "Fully Analyzed", "none"),
                "src/index.js": ("Yes", "No", "render", "App", "Opened", "trace App"),
                "server/index.js": ("Yes", "No", "GET /api/tasks", "express", "Partially Analyzed", "check middleware"),
                "src/App.jsx": ("Yes", "Yes", "App", "react", "Fully Analyzed", "none"),
            },
        )

        (repo / "src" / "App.jsx").write_text("export default function App() { return <div>changed</div>; }\n")
        (repo / "src" / "Extra.jsx").write_text("export function Extra() { return null; }\n")
        old_css = repo / "src" / "gone.css"
        old_css.write_text("body {}\n")
        old_css.unlink()

        # Add a file, scan it, then delete it to test removal accounting
        temp_file = repo / "src" / "TempNote.txt"
        temp_file.write_text("temp\n")
        run_inventory(repo, "--batch-size", "2")
        temp_file.unlink()

        second = run_inventory(repo, "--batch-size", "2")
        self.assertEqual(second.returncode, 0, second.stderr)
        cp2 = json.loads((repo / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
        self.assertEqual(cp2["files"]["package.json"]["status"], "Fully Analyzed")
        self.assertEqual(cp2["files"]["src/index.js"]["status"], "Opened")
        self.assertEqual(cp2["files"]["server/index.js"]["status"], "Partially Analyzed")
        self.assertEqual(cp2["files"]["src/App.jsx"]["status"], "Requires Further Investigation")
        self.assertEqual(cp2["files"]["src/Extra.jsx"]["status"], "Discovered")
        self.assertEqual(cp2["files"]["src/TempNote.txt"]["status"], "Excluded With Reason")
        self.assertIn("removed from disk", cp2["files"]["src/TempNote.txt"]["remaining_work"])

        # Manual marker on source-inventory.md AND file-analysis-registry.md survives even --refresh
        inv_path = repo / "docs" / "deep-analysis" / "source-inventory.md"
        inv_path.write_text("<!-- deep-analysis:manual -->\n# Custom Inventory\nKEEP-THIS\n")
        reg_path.write_text("<!-- deep-analysis:manual -->\n" + reg_path.read_text())
        refreshed = run_inventory(repo, "--refresh")
        self.assertEqual(refreshed.returncode, 0, refreshed.stderr)
        self.assertIn("KEEP-THIS", inv_path.read_text())
        cp3 = json.loads((repo / "docs" / "deep-analysis" / ".checkpoint.json").read_text())
        self.assertEqual(cp3["files"]["package.json"]["status"], "Fully Analyzed")


if __name__ == "__main__":
    unittest.main()
