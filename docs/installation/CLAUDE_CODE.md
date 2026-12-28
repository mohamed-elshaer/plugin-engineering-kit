# Claude Code

**Status: Available.** A real session was run on Claude Code 2.1.358 (Linux). macOS and Windows runtime: not tested.

## Prerequisites

Python 3.9 or newer, a clone of this repository, and Claude Code.

## Install into a project

Run from the kit repository. Replace `/path/to/project`.

Preview first. Nothing is written:

```bash
python3 scripts/kit.py project-install --tool claude --project /path/to/project --dry-run
```

```bash
python3 scripts/kit.py project-install --tool claude --project /path/to/project
```

On Windows use `py` in place of `python3`.

`--profile core|erp|modern|all` limits what is installed. The default is `all`.

| Written to | Content |
| --- | --- |
| `.claude/rules/engineering-kit/` | Always-on rules, and file rules scoped with `paths` |
| `.claude/kit-rules/` | Rules Claude reads when they apply, listed in `on-demand.md` |
| `.claude/skills/` | The skills and their scripts |
| `.claude/agents/` | Nine subagents |
| `.engineering-kit/` | Manifest and rollback copies |

## First run

Open the project in Claude Code and ask:

```text
What happens, end to end, when a user does <one operation of yours>? Cite file paths. Do not edit anything.
```

## Verify

```bash
python3 scripts/kit.py project-verify --project /path/to/project
```

## Update

Pull the kit, then run the install command again. Files you edited are reported as `SKIP` and left alone.

## Undo and uninstall

Undo the last change:

```bash
python3 scripts/kit.py project-rollback --project /path/to/project
```

Remove the kit:

```bash
python3 scripts/kit.py project-uninstall --project /path/to/project --tool claude
```

## Troubleshooting

- **`PARTIAL` and exit code 2:** a file or skill of yours has the same name. It was not changed. Rename it, or add `--overwrite` to replace it (rollback restores it).
- **Rules seem not to load:** ask Claude to list the project rules in its instructions. Claude Code does not load instruction files from a session scratchpad folder.
- **Read-only reviewers:** they have no edit tools, but can still run shell commands.
- **Some skills are not offered at start:** skills limited to file types appear after such a file is read, and `engineering-report` runs only when you call it.
- **A plugin is not provided:** Claude Code plugins cannot carry rules.

## Token use

The install merges Read deny rules for generated files into `.claude/settings.json` and adds a context-discipline rule. Arabic guide: [TOKENS_AR.md](TOKENS_AR.md).
