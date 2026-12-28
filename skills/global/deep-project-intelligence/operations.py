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
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analyzers  # noqa: E402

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


def mentions(operations: list[dict], term: str) -> list[str]:
    needle = term.replace("\\", "/").lower()
    return [
        f"{o['id']} {o['name']}" for o in operations if needle in json.dumps(o, ensure_ascii=False).lower()
    ]


def impact(repo: Path, term: str) -> None:
    """Which recorded operations mention a file, symbol or table."""
    found = mentions(load_store(repo), term)
    for line in found:
        print(line)
    print(f"{len(found)} recorded operation(s) mention {term}. Unrecorded code is not covered.")


def git_lines(repo: Path, *args: str) -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(repo), "-c", "core.quotepath=off", *args],
        capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode:
        fail(result.stderr.strip() or "git failed")
    return [line for line in result.stdout.splitlines() if line]


def changed_impact(repo: Path, revision: str) -> None:
    """For each changed file: recorded operations, routes it declares and who names them."""
    changed = sorted(
        set(git_lines(repo, "diff", "--name-only", "--relative", revision, "--"))
        | set(git_lines(repo, "ls-files", "--others", "--exclude-standard"))
    )
    changed = [c for c in changed if not c.startswith((".claude/", ".cursor/", ".agents/", "docs/"))]
    if not changed:
        print(f"No changes against {revision}.")
        return
    operations, routes = load_store(repo), scan_routes(repo)
    for path in changed:
        print(path)
        for line in mentions(operations, path):
            print(f"  operation {line}")
        for route in routes:
            if route["file"] == path:
                users = ", ".join(route["clients"]) or "no client literal found"
                print(f"  declares {route['verb']} {route['route']} <- {users}")
            elif any(c.rsplit(":", 1)[0] == path for c in route["clients"]):
                print(f"  names {route['verb']} {route['route']} ({route['file']}:{route['line']})")
    print(f"{len(changed)} changed file(s). Links are static_inferred, and an empty list is not proof of no impact.")


# --- client call to server route -------------------------------------------------

_CS_TOKENS = re.compile(
    r"""\[Route\(\s*"(?P<route>[^"]*)"[^\]]*\]"""
    r"""|(?P<abstract>\babstract\s+(?:partial\s+)?)?\bclass\s+(?P<cls>\w+)(?:<[^>{]*>)?(?:\s*:\s*(?P<base>\w+))?"""
    r"""|\[Http(?P<verb>Get|Post|Put|Delete|Patch)(?:\(\s*(?:"(?P<tail>[^"]*)")?[^)]*\))?[^\]]*\]"""
)
_MINIMAL = re.compile(r"""\.Map(Get|Post|Put|Delete|Patch)\(\s*"([^"]+)\"""")
# Strings are matched first so that "http://" inside one is not read as a comment.
_C_LIKE = re.compile(
    r"""("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|//[^\n]*|/\*.*?\*/|<!--.*?-->""",
    re.S,
)
_HASH = re.compile(r"""("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')|#[^\n]*""")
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


def without_comments(rel: str, text: str) -> str:
    """Blank comments, keeping every offset and line number."""
    pattern = _HASH if rel.endswith(".py") else _C_LIKE
    return pattern.sub(lambda m: m.group(1) or re.sub(r"[^\n]", " ", m.group(0)), text)


def make_route(verb: str, path: str, rel: str, line: int) -> dict:
    return {"verb": verb.upper(), "route": normalize(path), "file": rel, "line": line}


def join(*parts: str) -> str:
    return "/".join(p.strip("/") for p in parts if p)


def cs_classes(rel: str, text: str) -> list[dict]:
    classes, current, pending = [], None, None
    for match in _CS_TOKENS.finditer(text):
        if match.group("route") is not None:
            pending = match.group("route")
        elif match.group("cls"):
            current = {
                "name": match.group("cls"),
                "base": match.group("base"),
                "abstract": bool(match.group("abstract")),
                "prefix": pending,
                "actions": [],
            }
            classes.append(current)
            pending = None
        elif current:
            after = re.sub(r"\[[^\]]*\]", "", text[match.end() : match.end() + 600])
            action = re.search(r"\b(\w+)\s*(?:<[^>(]*>)?\s*\(", after)
            current["actions"].append(
                {
                    "verb": match.group("verb"),
                    "tail": match.group("tail") or "",
                    "name": action.group(1) if action else "",
                    "file": rel,
                    "line": line_of(text, match.start()),
                }
            )
    return classes


def controller_routes(classes: list[dict]) -> list[dict]:
    """Each concrete controller's own actions plus those it inherits from a base in the repository."""
    by_name = {c["name"]: c for c in classes}
    routes = []
    for cls in classes:
        if cls["abstract"] or not cls["name"].endswith("Controller"):
            continue
        actions, prefix, seen, node = [], None, set(), cls
        while node and node["name"] not in seen:
            seen.add(node["name"])
            prefix = prefix or node["prefix"]
            overridden = {a["name"] for a in actions}
            actions += [a for a in node["actions"] if a["name"] not in overridden]
            node = by_name.get(node["base"])
        controller = cls["name"][: -len("Controller")]
        for action in actions:
            tail = action["tail"]
            full = join("" if tail.startswith(("/", "~")) else prefix or "", tail)
            full = re.sub(r"(?i)\[controller\]", controller, full)
            full = re.sub(r"(?i)\[action\]", action["name"], full)
            if normalize(full):
                routes.append(make_route(action["verb"], full, action["file"], action["line"]))
    return routes


def shape(path: str) -> str:
    """A path with every parameter written as {}, for comparing client text with a route."""
    return normalize(re.sub(r"\$\{[^}]*\}|\{[^}]*\}|(?<=/):\w+", "{}", path)).lower()


def server_routes(rel: str, text: str) -> list[dict]:
    """Routes a single file declares on its own. C# controllers are resolved across files."""
    routes = []
    if rel.endswith(".cs"):
        for match in _MINIMAL.finditer(text):
            routes.append(make_route(match.group(1), match.group(2), rel, line_of(text, match.start())))
    elif rel.endswith((".ts", ".js")):
        prefix = _NEST_PREFIX.search(text)
        if prefix:
            for match in _NEST_ROUTE.finditer(text):
                path = join(prefix.group(1), match.group(2) or "")
                routes.append(make_route(match.group(1), path, rel, line_of(text, match.start())))
    elif rel.endswith(".py"):
        for match in _PY_ROUTE.finditer(text):
            verb = "ANY" if match.group(1) == "route" else match.group(1)
            routes.append(make_route(verb, match.group(2), rel, line_of(text, match.start())))
    return [r for r in routes if r["route"]]


def client_value(raw: str) -> str:
    """The shape of a client URL, without its query string or an unknown host in front."""
    value = shape(raw.split("?")[0])
    while value.startswith("{}/"):
        value = value[3:]
    return value


def scan_routes(repo: Path, engine: str = "auto") -> list[dict]:
    """Every server route found, with client text that names it."""
    trees = engine != "regex" and analyzers.available()
    if engine == "ast" and not trees:
        fail("The parsers are not installed. See requirements-analysis.txt.")
    routes, clients, classes = [], [], []
    sources = []
    for path in walk_source_files(repo):
        if path.suffix.lower() not in CLIENT_SUFFIXES | {".cs", ".py"} or os.path.getsize(path) > 2_000_000:
            continue
        sources.append((path.relative_to(repo).as_posix(), path.read_text(encoding="utf-8", errors="replace")))
    constants: dict[str, str] = {}
    cs_roots = {}
    if trees:
        for rel, text in sources:
            if rel.endswith(".cs"):
                cs_roots[rel] = analyzers.parse(".cs", text)
                constants.update(analyzers.cs_constants(cs_roots[rel]))
    for rel, original in sources:
        text = without_comments(rel, original)
        if rel in cs_roots:
            classes += analyzers.cs_classes(rel, cs_roots[rel], constants)
            found = [
                make_route(verb, path, rel, number)
                for verb, path, number in analyzers.cs_minimal(cs_roots[rel], constants)
            ]
        else:
            if rel.endswith(".cs"):
                classes += cs_classes(rel, text)
            found = server_routes(rel, text)
        routes += found
        if found or Path(rel).suffix.lower() not in CLIENT_SUFFIXES:
            continue
        urls = analyzers.client_urls(rel, original) if trees else None
        if urls is None:
            urls = []
            for match in _LITERAL.finditer(text):
                if not _SCREEN_PATH.search(text, max(0, match.start() - 12), match.start()):
                    urls.append((match.group(2), line_of(text, match.start()), None))
        for raw, number, verb in urls:
            value = client_value(raw)
            if value:
                clients.append((value, raw.split("?")[0].endswith("/"), verb, rel, number))
    routes += controller_routes(classes)
    for route in routes:
        wanted = shape(route["route"])
        # A single short word ("list") matches too much text to mean anything.
        distinctive = "/" in wanted or "-" in wanted or len(wanted) >= 8
        route["clients"] = sorted(
            {
                f"{rel}:{line}"
                for value, open_ended, verb, rel, line in clients
                # "x/" + id is open ended: it can only be a route that continues with a parameter.
                if distinctive
                and (verb is None or route["verb"] in (verb, "ANY"))
                and (wanted.startswith(value + "/{}") if open_ended else wanted == value)
            }
        )
        route["provenance"] = "static_inferred"
    return sorted(routes, key=lambda r: (r["route"], r["verb"], r["file"], r["line"]))


def compare(repo: Path, before_path: Path) -> None:
    """Differences from an earlier `routes --json` output."""
    try:
        before = json.loads(before_path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        fail(f"Cannot read {before_path}: {error}")

    def table(rows: list[dict]) -> dict[tuple[str, str], set[str]]:
        out: dict[tuple[str, str], set[str]] = {}
        for row in rows:
            # Line numbers move with any edit; compare by calling file.
            files = {c.rsplit(":", 1)[0] for c in row["clients"]}
            out.setdefault((row["verb"], row["route"]), set()).update(files)
        return out

    old, new = table(before), table(scan_routes(repo))
    lines = [f"removed route: {v} {r} (was named by {', '.join(sorted(old[v, r])) or 'no client'})"
             for v, r in sorted(set(old) - set(new))]
    lines += [f"new route: {v} {r}" for v, r in sorted(set(new) - set(old))]
    for key in sorted(set(old) & set(new)):
        lines += [f"no longer named: {key[0]} {key[1]} by {f}" for f in sorted(old[key] - new[key])]
        lines += [f"now also named: {key[0]} {key[1]} by {f}" for f in sorted(new[key] - old[key])]
    print("\n".join(lines) if lines else "No route or link differences.")


def routes(repo: Path, term: str | None, as_json: bool, engine: str) -> None:
    found = scan_routes(repo, engine)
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
    reader = "syntax trees" if engine != "regex" and analyzers.available() else "text patterns"
    unseen = "convention-based and computed routes"
    if reader == "text patterns":
        unseen = "route constants, MapGroup prefixes, built-up URLs, " + unseen
    print(f"Read with {reader}.")
    print(f"{len(found)} routes, {linked} with client text. A link is a match, not a traced call: open both "
          f"ends before claiming it. Not seen: {unseen}.")


def use_parser_environment() -> None:
    """Run again with ~/.engineering-kit-venv when the parsers are installed only there."""
    venv = Path.home() / ".engineering-kit-venv"
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if analyzers.available() or not python.is_file() or Path(sys.prefix).resolve() == venv.resolve():
        return
    raise SystemExit(subprocess.run([str(python), "-B", str(Path(__file__).resolve()), *sys.argv[1:]]).returncode)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=Path("."), help="repository root (default: current directory)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("add", help="validate a record and store it").add_argument("record", type=Path)
    sub.add_parser("check", help="records still point at existing files and symbols")
    sub.add_parser("list", help="recorded operations")
    sub.add_parser("show", help="one operation, step by step").add_argument("id")
    impact_parser = sub.add_parser("impact", help="what mentions a term, or what the changed files touch")
    impact_parser.add_argument("term", nargs="?")
    impact_parser.add_argument("--changed", nargs="?", const="HEAD", metavar="REV",
                               help="files changed against a git revision (default HEAD)")
    sub.add_parser("compare", help="route differences from a saved `routes --json`").add_argument("before", type=Path)
    route_parser = sub.add_parser("routes", help="server routes and the client text that names them")
    route_parser.add_argument("term", nargs="?")
    route_parser.add_argument("--json", action="store_true")
    route_parser.add_argument("--engine", choices=("auto", "regex", "ast"), default="auto",
                              help="ast needs requirements-analysis.txt installed")
    args = parser.parse_args()
    if args.command in ("routes", "compare", "impact"):
        use_parser_environment()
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
        if args.changed:
            changed_impact(repo, args.changed)
        elif args.term:
            impact(repo, args.term)
        else:
            fail("impact needs a term or --changed")
    elif args.command == "compare":
        compare(repo, args.before)
    else:
        routes(repo, args.term, args.json, args.engine)


if __name__ == "__main__":
    main()
