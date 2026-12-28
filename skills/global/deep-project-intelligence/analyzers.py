#!/usr/bin/env python3
"""Optional syntax-tree readers for route links.

kit:mohamed-senior-engineering-kit

Used only when tree-sitter and its grammars are installed (requirements-analysis.txt).
They read one repository's source; they do not run or build it.
"""

from __future__ import annotations

import re

try:
    import tree_sitter_c_sharp
    import tree_sitter_javascript
    import tree_sitter_typescript
    from tree_sitter import Language, Parser

    _LANGUAGES = {
        ".cs": Language(tree_sitter_c_sharp.language()),
        ".js": Language(tree_sitter_javascript.language()),
        ".jsx": Language(tree_sitter_javascript.language()),
        ".ts": Language(tree_sitter_typescript.language_typescript()),
        ".tsx": Language(tree_sitter_typescript.language_tsx()),
    }
except Exception:  # not installed, or grammar and runtime versions disagree
    _LANGUAGES = {}

VERBS = ("Get", "Post", "Put", "Delete", "Patch")
_SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.S | re.I)


def available() -> bool:
    return bool(_LANGUAGES)


def parse(suffix: str, text: str):
    return Parser(_LANGUAGES[suffix]).parse(text.encode("utf-8")).root_node


def walk(node):
    stack = [node]
    while stack:
        current = stack.pop()
        yield current
        stack.extend(reversed(current.named_children))


def text_of(node) -> str:
    return node.text.decode("utf-8", "replace")


def line(node) -> int:
    return node.start_point[0] + 1


# --- C# ------------------------------------------------------------------------

def cs_string(node, constants: dict[str, str]) -> str | None:
    """A literal, or a constant declared somewhere in the repository."""
    if node is None:
        return None
    if node.type in ("string_literal", "verbatim_string_literal", "raw_string_literal"):
        return text_of(node).lstrip("@").strip('"')
    if node.type in ("identifier", "member_access_expression"):
        return constants.get(text_of(node).split(".")[-1])
    return None


def cs_constants(root) -> dict[str, str]:
    out = {}
    for node in walk(root):
        if node.type in ("field_declaration", "local_declaration_statement") and "const" in [
            text_of(c) for c in node.children if c.type == "modifier" or c.type == "const"
        ]:
            for declarator in (n for n in walk(node) if n.type == "variable_declarator"):
                value = cs_string(declarator.named_children[-1], {})
                if value is not None and declarator.named_children:
                    out[text_of(declarator.named_children[0])] = value
    return out


def cs_attributes(node, constants: dict[str, str]) -> list[tuple[str, str | None]]:
    out = []
    for group in node.named_children:
        if group.type != "attribute_list":
            continue
        for attribute in (a for a in group.named_children if a.type == "attribute"):
            name = text_of(attribute.named_children[0]).split(".")[-1].removesuffix("Attribute")
            first = None
            for child in attribute.named_children:
                if child.type == "attribute_argument_list" and child.named_children:
                    argument = child.named_children[0]
                    if "=" not in [text_of(c) for c in argument.children]:
                        first = cs_string(argument.named_children[-1], constants)
            out.append((name, first))
    return out


def cs_classes(rel: str, root, constants: dict[str, str]) -> list[dict]:
    classes = []
    for node in walk(root):
        if node.type != "class_declaration":
            continue
        base = None
        for child in node.named_children:
            if child.type == "base_list" and child.named_children:
                first = child.named_children[0]
                base = text_of(first).split("<")[0].split("(")[0].split(".")[-1]
        routes = [value for name, value in cs_attributes(node, constants) if name == "Route"]
        actions = []
        body = node.child_by_field_name("body")
        for method in (body.named_children if body else []):
            if method.type != "method_declaration":
                continue
            attributes = cs_attributes(method, constants)
            extra = next((v for n, v in attributes if n == "Route" and v is not None), "")
            for name, value in attributes:
                if name.startswith("Http") and name[4:] in VERBS:
                    actions.append(
                        {
                            "verb": name[4:],
                            "tail": value if value is not None else extra,
                            "name": text_of(method.child_by_field_name("name")),
                            "file": rel,
                            "line": line(method),
                        }
                    )
        classes.append(
            {
                "name": text_of(node.child_by_field_name("name")),
                "base": base,
                "abstract": any(text_of(c) == "abstract" for c in node.children if c.type == "modifier"),
                "prefix": routes[0] if routes else None,
                "actions": actions,
            }
        )
    return classes


def cs_minimal(root, constants: dict[str, str]) -> list[tuple[str, str, int]]:
    """(verb, path, line) for app.MapGet(...) with any MapGroup prefix in the same file."""
    groups: dict[str, str] = {}

    def call(node):
        if node.type != "invocation_expression":
            return None
        function = node.child_by_field_name("function")
        arguments = node.child_by_field_name("arguments")
        if function is None or function.type != "member_access_expression" or arguments is None:
            return None
        first = None
        if arguments.named_children:
            first = cs_string(arguments.named_children[0].named_children[-1], constants)
        return function.child_by_field_name("expression"), text_of(function.child_by_field_name("name")), first

    def prefix(node) -> str:
        if node.type == "identifier":
            return groups.get(text_of(node), "")
        found = call(node)
        if not found:
            return ""
        receiver, name, first = found
        return prefix(receiver) + ("/" + first.strip("/") if name == "MapGroup" and first else "")

    routes = []
    for node in walk(root):
        if node.type == "variable_declarator" and node.named_children:
            value = node.named_children[-1]
            if "MapGroup" in text_of(value):
                groups[text_of(node.named_children[0])] = prefix(value)
        found = call(node)
        if found and found[1][3:] in VERBS and found[1].startswith("Map") and found[2] is not None:
            receiver, name, first = found
            routes.append((name[3:], prefix(receiver) + "/" + first.strip("/"), line(node)))
    return routes


# --- JavaScript, TypeScript, Vue -----------------------------------------------

def js_value(node, constants: dict) -> str:
    """The text a URL expression builds, with {} for each part that is not known here."""
    if node.type == "string":
        return "".join(text_of(c) for c in node.named_children if c.type == "string_fragment")
    if node.type == "template_string":
        raw, start, out = node.text, node.start_byte, []
        position = 1
        for child in node.named_children:
            if child.type != "template_substitution":
                continue
            out.append(raw[position : child.start_byte - start].decode("utf-8", "replace"))
            out.append(js_value(child.named_children[0], constants) if child.named_children else "{}")
            position = child.end_byte - start
        out.append(raw[position:-1].decode("utf-8", "replace"))
        return "".join(out)
    if node.type == "binary_expression" and any(c.type == "+" for c in node.children):
        return js_value(node.child_by_field_name("left"), constants) + js_value(
            node.child_by_field_name("right"), constants
        )
    if node.type == "identifier" and text_of(node) in constants:
        return constants[text_of(node)][0]
    if node.type == "parenthesized_expression" and node.named_children:
        return js_value(node.named_children[0], constants)
    return "{}"


def _is_piece(node) -> bool:
    """Part of a bigger URL expression, which is read as a whole instead."""
    parent = node.parent
    while parent is not None and parent.type == "parenthesized_expression":
        parent = parent.parent
    return parent is not None and (
        parent.type == "template_substitution"
        or (parent.type == "binary_expression" and any(c.type == "+" for c in parent.children))
    )


def js_urls(suffix: str, text: str, offset: int = 0) -> list[tuple[str, int, str | None]]:
    """(url text, line, HTTP verb or None) for each URL-like expression."""
    root = parse(suffix, text)
    constants: dict[str, tuple[str, int]] = {}
    for node in walk(root):
        if node.type == "variable_declarator":
            name, value = node.child_by_field_name("name"), node.child_by_field_name("value")
            if name is not None and value is not None and value.type in ("string", "template_string", "binary_expression"):
                built = js_value(value, constants)
                if built.strip("{}/"):
                    constants[text_of(name)] = (built, line(value))
    out, used = [], set()
    handled = set()
    for node in walk(root):
        if node.type != "call_expression":
            continue
        function, arguments = node.child_by_field_name("function"), node.child_by_field_name("arguments")
        if function is None or function.type != "member_expression" or arguments is None:
            continue
        verb = text_of(function.child_by_field_name("property")).capitalize()
        if verb not in VERBS or not arguments.named_children:
            continue
        first = arguments.named_children[0]
        built = js_value(first, constants)
        if built.strip("{}/"):
            out.append((built, line(first) + offset, verb.upper()))
            handled.add((first.start_byte, first.end_byte))
            used |= {text_of(n) for n in walk(first) if n.type == "identifier"}
    for node in walk(root):
        if node.type not in ("string", "template_string", "binary_expression") or _is_piece(node):
            continue
        if (node.start_byte, node.end_byte) in handled:
            continue
        parent = node.parent
        if parent is not None and parent.type == "pair" and text_of(parent.child_by_field_name("key")).strip("'\"") == "path":
            continue  # a router's screen path
        if parent is not None and parent.type == "variable_declarator":
            name = parent.child_by_field_name("name")
            if name is not None and text_of(name) in used:
                continue  # reported where it is used, with its verb
        built = js_value(node, constants)
        if built.strip("{}/"):
            out.append((built, line(node) + offset, None))
    return out


def client_urls(rel: str, text: str) -> list[tuple[str, int, str | None]] | None:
    """None when this file type is not handled here."""
    suffix = "." + rel.rsplit(".", 1)[-1].lower()
    if suffix == ".vue":
        out = []
        for match in _SCRIPT.finditer(text):
            language = ".ts" if re.search(r"""lang=["']ts""", match.group(1)) else ".js"
            out += js_urls(language, match.group(2), text.count("\n", 0, match.start(2)))
        return out
    return js_urls(suffix, text) if suffix in _LANGUAGES and suffix != ".cs" else None
