#!/usr/bin/env python3
"""Operation records and client-to-route links. Standard library only.

kit:mohamed-senior-engineering-kit

Records live in docs/deep-analysis/state/operations.json and follow
state-templates/operation.schema.json. They index what was read; they do not
replace reading it. A link found by matching text is static_inferred, never observed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from intelligence_index import walk_source_files, write_atomic  # noqa: E402

SCHEMA = Path(__file__).resolve().parent / "state-templates" / "operation.schema.json"
STORE = "docs/deep-analysis/state/operations.json"
TYPES = {"object": dict, "array": list, "string": str, "integer": int}
REF_FIELDS = (
    "entry_points", "db_reads", "db_writes", "integrations", "events", "side_effects",
    "authorization", "scope_boundaries", "error_paths", "transactions", "async", "tests",
)


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def schema_errors(value, rule: dict, root: dict, at: str = "$") -> list[str]:
    """The subset of JSON Schema that operation.schema.json uses."""
    if "$ref" in rule:
        rule = root["$defs"][rule["$ref"].rsplit("/", 1)[1]]
    found = []
    if "enum" in rule and value not in rule["enum"]:
        found.append(f"{at}: {value!r} is not one of {', '.join(rule['enum'])}")
    if "type" in rule and not isinstance(value, TYPES[rule["type"]]):
        return found + [f"{at}: expected {rule['type']}"]
    if "pattern" in rule and not re.search(rule["pattern"], value):
        found.append(f"{at}: does not match {rule['pattern']}")
    if "minimum" in rule and value < rule["minimum"]:
        found.append(f"{at}: below {rule['minimum']}")
    if isinstance(value, dict):
        properties = rule.get("properties", {})
        found += [f"{at}: missing {k}" for k in rule.get("required", []) if k not in value]
        for key, item in value.items():
            if key in properties:
                found += schema_errors(item, properties[key], root, f"{at}.{key}")
            elif rule.get("additionalProperties") is False:
                found.append(f"{at}: unknown field {key}")
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            found.append(f"{at}: needs at least {rule['minItems']}")
        for index, item in enumerate(value):
            found += schema_errors(item, rule.get("items", {}), root, f"{at}[{index}]")
    return found


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        fail(f"Cannot read {path}: {error}")


def load_store(repo: Path) -> list[dict]:
    path = repo / STORE
    return load_json(path)["operations"] if path.is_file() else []


def save_store(repo: Path, operations: list[dict]) -> None:
    path = repo / STORE
    if repo.resolve() not in path.resolve().parents:
        fail(f"{STORE} resolves outside the repository.")
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"schema_version": 1, "operations": sorted(operations, key=lambda o: o["id"])}
    write_atomic(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def paths_of(operation: dict) -> list[str]:
    rows = list(operation.get("stages", []))
    for field in REF_FIELDS:
        rows += operation.get(field, [])
    return sorted({row["path"] for row in rows})


def add(repo: Path, record_path: Path) -> None:
    record = load_json(record_path)
    operations = load_store(repo)
    if isinstance(record, dict) and "id" not in record:
        same = [o["id"] for o in operations if o["name"] == record.get("name")]
        numbers = [int(o["id"][3:]) for o in operations]
        record["id"] = same[0] if same else f"OP-{max(numbers, default=0) + 1:04d}"
    schema = load_json(SCHEMA)
    errors = schema_errors(record, schema, schema)
    if not errors:
        errors = [f"no such file in the repository: {p}" for p in paths_of(record) if not (repo / p).is_file()]
    if errors:
        fail("Not recorded:\n- " + "\n- ".join(errors))
    save_store(repo, [o for o in operations if o["id"] != record["id"]] + [record])
    print(f"Recorded {record['id']} {record['name']}")


def check(repo: Path) -> None:
    schema = load_json(SCHEMA)
    problems = []
    for operation in load_store(repo):
        problems += [f"{operation.get('id')}: {e}" for e in schema_errors(operation, schema, schema)]
        for path in paths_of(operation):
            if not (repo / path).is_file():
                problems.append(f"{operation['id']}: {path} no longer exists")
        for stage in operation.get("stages", []):
            symbol, path = stage.get("symbol"), repo / stage["path"]
            if symbol and path.is_file() and symbol not in path.read_text(encoding="utf-8", errors="replace"):
                problems.append(f"{operation['id']}: {symbol} is no longer in {stage['path']}")
    if problems:
        fail("FAIL:\n- " + "\n- ".join(problems))
    print(f"PASS: {len(load_store(repo))} operation records point at existing files and symbols.")


def show(repo: Path, operation_id: str) -> None:
    for operation in load_store(repo):
        if operation["id"] != operation_id:
            continue
        print(f"{operation['id']} {operation['name']} [{operation['analysis_status']}, {operation['confidence']}]")
        print(f"Intent: {operation['intent']}\nTrigger: {operation['trigger']}")
        for stage in sorted(operation["stages"], key=lambda s: s["order"]):
            where = f"{stage['path']}:{stage['symbol']}" if stage.get("symbol") else stage["path"]
            print(f"{stage['order']:>3}. {stage['layer']}: {stage['what']} ({where}) [{stage['provenance']}]")
        for relation in operation["relations"]:
            print(f"     {relation['from']} -{relation['kind']}-> {relation['to']} [{relation['provenance']}]")
        for item in operation["not_opened"]:
            print(f"Not opened: {item}")
        return
    fail(f"No operation {operation_id}")


def impact(repo: Path, term: str) -> None:
    """Which recorded operations mention a file, symbol or table."""
    needle = term.replace("\\", "/").lower()
    found = 0
    for operation in load_store(repo):
        if needle in json.dumps(operation, ensure_ascii=False).lower():
            found += 1
            print(f"{operation['id']} {operation['name']}")
    print(f"{found} recorded operation(s) mention {term}. Unrecorded code is not covered.")


# --- client call to server route -------------------------------------------------

_CS_TOKENS = re.compile(
    r"""\[Route\(\s*"(?P<route>[^"]*)"[^\]]*\]"""
    r"""|\bclass\s+(?P<cls>\w+)"""
    r"""|\[Http(?P<verb>Get|Post|Put|Delete|Patch)(?:\(\s*(?:"(?P<tail>[^"]*)")?[^)]*\))?[^\]]*\]"""
)
_NEST_PREFIX = re.compile(r"""@Controller\(\s*['"]([^'"]*)['"]""")
_NEST_ROUTE = re.compile(r"""@(Get|Post|Put|Delete|Patch)\(\s*(?:['"]([^'"]*)['"])?\s*\)""")
_PY_ROUTE = re.compile(r"""@\w+\.(get|post|put|delete|patch|route)\(\s*['"]([^'"]+)['"]""")
_LITERAL = re.compile(r"""(['"`])([^'"`\n]{2,200})\1""")
_SCREEN_PATH = re.compile(r"\bpath\s*:\s*$")
CLIENT_SUFFIXES = {".js", ".ts", ".tsx", ".jsx", ".vue", ".dart"}


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def normalize(route: str) -> str:
    route = route.strip().lstrip("~").strip("/")
    return route[4:] if route.lower().startswith("api/") else route


def server_routes(rel: str, text: str) -> list[dict]:
    routes = []

    def add_route(verb: str, *parts: str, index: int) -> None:
        route = normalize("/".join(p.strip("/") for p in parts if p))
        if route:
            routes.append({"verb": verb.upper(), "route": route, "file": rel, "line": line_of(text, index)})

    if rel.endswith(".cs"):
        pending, prefix, controller = None, "", ""
        for match in _CS_TOKENS.finditer(text):
            if match.group("route") is not None:
                pending = match.group("route")
            elif match.group("cls"):
                if match.group("cls").endswith("Controller"):
                    controller = match.group("cls")[: -len("Controller")]
                    prefix, pending = pending or "", None
            else:
                tail = match.group("tail") or ""
                base = "" if tail.startswith(("/", "~")) else prefix
                full = "/".join(p.strip("/") for p in (base, tail) if p)
                action = re.search(r"\b(\w+)\s*\(", re.sub(r"\[[^\]]*\]", "", text[match.end() : match.end() + 600]))
                full = re.sub(r"(?i)\[controller\]", controller, full)
                full = re.sub(r"(?i)\[action\]", action.group(1) if action else "", full)
                add_route(match.group("verb"), full, index=match.start())
    elif rel.endswith((".ts", ".js")):
        prefix = _NEST_PREFIX.search(text)
        if prefix:
            for match in _NEST_ROUTE.finditer(text):
                add_route(match.group(1), prefix.group(1), match.group(2) or "", index=match.start())
    elif rel.endswith(".py"):
        for match in _PY_ROUTE.finditer(text):
            add_route("ANY" if match.group(1) == "route" else match.group(1), match.group(2), index=match.start())
    return routes


def scan_routes(repo: Path) -> list[dict]:
    """Every server route found, with client string literals that name it."""
    routes, clients = [], []
    for path in walk_source_files(repo):
        rel = path.relative_to(repo).as_posix()
        if path.suffix.lower() not in CLIENT_SUFFIXES | {".cs", ".py"} or os.path.getsize(path) > 2_000_000:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        found = server_routes(rel, text)
        routes += found
        if not found and path.suffix.lower() in CLIENT_SUFFIXES:
            for match in _LITERAL.finditer(text):
                if _SCREEN_PATH.search(text, max(0, match.start() - 12), match.start()):
                    continue  # a router's `path:` is a screen, not an API call
                raw = match.group(2).split("?")[0]
                value = normalize(raw.split("${")[0])
                if value:
                    # "x/${id}" names a longer route than "x".
                    argument = "/${" in raw or raw.endswith("/")
                    clients.append((value.lower(), argument, rel, line_of(text, match.start())))
    for route in routes:
        fixed = re.split(r"[{:]", route["route"])[0].rstrip("/").lower()
        # A single short word ("list") matches too much text to mean anything.
        distinctive = "/" in fixed or "-" in fixed or len(fixed) >= 8
        exact = route["route"].lower() == fixed
        route["clients"] = sorted(
            {
                f"{rel}:{line}"
                for value, has_argument, rel, line in clients
                if distinctive
                # A route with a parameter needs text that leaves room for it.
                and ((value == fixed and has_argument != exact) or (not exact and value.startswith(fixed + "/")))
            }
        )
        route["provenance"] = "static_inferred"
    return sorted(routes, key=lambda r: (r["route"], r["verb"], r["file"], r["line"]))


def routes(repo: Path, term: str | None, as_json: bool) -> None:
    found = scan_routes(repo)
    if term:
        needle = term.lower()
        found = [r for r in found if needle in json.dumps(r).lower()]
    if as_json:
        print(json.dumps(found, indent=2, ensure_ascii=False))
        return
    for route in found:
        print(f"{route['verb']:6} {route['route']}  ({route['file']}:{route['line']})")
        for client in route["clients"]:
            print(f"         <- {client} [static_inferred]")
    linked = sum(1 for r in found if r["clients"])
    print(f"{len(found)} routes, {linked} with a client literal. Text matching only: open both ends before "
          "claiming a call. Inherited, convention-based and computed routes are not seen.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=Path("."), help="repository root (default: current directory)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add", help="validate a record and store it").add_argument("record", type=Path)
    sub.add_parser("check", help="records still point at existing files and symbols")
    sub.add_parser("list", help="recorded operations")
    sub.add_parser("show", help="one operation, step by step").add_argument("id")
    sub.add_parser("impact", help="operations that mention a file, symbol or table").add_argument("term")
    route_parser = sub.add_parser("routes", help="server routes and the client text that names them")
    route_parser.add_argument("term", nargs="?")
    route_parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    repo = args.repo.resolve()
    if not repo.is_dir():
        fail(f"Not a directory: {repo}")
    if args.command == "add":
        add(repo, args.record)
    elif args.command == "check":
        check(repo)
    elif args.command == "list":
        for operation in load_store(repo):
            print(f"{operation['id']} {operation['name']} [{operation['analysis_status']}]")
    elif args.command == "show":
        show(repo, args.id)
    elif args.command == "impact":
        impact(repo, args.term)
    else:
        routes(repo, args.term, args.json)


if __name__ == "__main__":
    main()
