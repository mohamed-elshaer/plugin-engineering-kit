#!/usr/bin/env python3
"""The v0 operation record can describe the fixture's operation."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "skills" / "global" / "deep-project-intelligence" / "state-templates" / "operation.schema.json"
RECORD = ROOT / "tests" / "intelligence" / "borrow-book.operation.json"
FIXTURE = ROOT / "tests" / "fixtures" / "library-loans"
TYPES = {"object": dict, "array": list, "string": str, "integer": int}


def errors(value, rule, root, at="$"):
    """The subset of JSON Schema that operation.schema.json uses."""
    if "$ref" in rule:
        rule = root["$defs"][rule["$ref"].rsplit("/", 1)[1]]
    found = []
    if "enum" in rule and value not in rule["enum"]:
        found.append(f"{at}: {value!r} not allowed")
    if "type" in rule and not isinstance(value, TYPES[rule["type"]]):
        return found + [f"{at}: not {rule['type']}"]
    if "pattern" in rule and not re.search(rule["pattern"], value):
        found.append(f"{at}: does not match {rule['pattern']}")
    if isinstance(value, dict):
        properties = rule.get("properties", {})
        found += [f"{at}: missing {k}" for k in rule.get("required", []) if k not in value]
        for key, item in value.items():
            if key in properties:
                found += errors(item, properties[key], root, f"{at}.{key}")
            elif rule.get("additionalProperties") is False:
                found.append(f"{at}: unknown {key}")
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            found.append(f"{at}: too few items")
        for index, item in enumerate(value):
            found += errors(item, rule.get("items", {}), root, f"{at}[{index}]")
    return found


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


if __name__ == "__main__":
    unittest.main()
