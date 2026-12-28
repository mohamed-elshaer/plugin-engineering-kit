# Cursor

**Status:** the user-level install is Available ([INSTALLATION.md](../../INSTALLATION.md)). The project install below is Experimental: its files are byte-identical to the kit's source, and it has not been run inside Cursor.

## Prerequisites

Python 3.9 or newer, a clone of this repository, and Cursor.

## Install into a project

```bash
python3 scripts/kit.py project-install --tool cursor --project /path/to/project --dry-run
```

```bash
python3 scripts/kit.py project-install --tool cursor --project /path/to/project
```

On Windows use `py` in place of `python3`. This writes `.cursor/rules`, `.cursor/skills` and `.cursor/agents`.

Use either the user-level install or the project install. With both, rules and skills appear twice.

## Verify, undo, uninstall

```bash
python3 scripts/kit.py project-verify --project /path/to/project
```

```bash
python3 scripts/kit.py project-rollback --project /path/to/project
```

```bash
python3 scripts/kit.py project-uninstall --project /path/to/project --tool cursor
```

To update, pull the kit and install again.

## Troubleshooting

- **`PARTIAL`:** something of yours has the same name and was left alone.
- **A skill is listed twice:** Cursor may also read `.claude/skills` or `.agents/skills` when those tools are installed in the same project.
