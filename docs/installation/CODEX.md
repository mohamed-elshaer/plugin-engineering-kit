# Codex

**Status: Experimental. Not tested inside Codex.** The layout follows the public `openai/codex` source; `developers.openai.com` could not be checked.

## Prerequisites

Python 3.9 or newer, a clone of this repository, and the Codex CLI.

## Install into a project

```bash
python3 scripts/kit.py project-install --tool codex --project /path/to/project --dry-run
```

```bash
python3 scripts/kit.py project-install --tool codex --project /path/to/project
```

On Windows use `py` in place of `python3`.

| Written to | Content |
| --- | --- |
| `AGENTS.md`, between `engineering-kit` markers | Always-on rules and the list of rules to read when they apply |
| `.agents/kit-rules/` | File-type and on-demand rules |
| `.agents/skills/` | The skills and their scripts |
| `.codex/agents/` | Nine subagents |

Your text in `AGENTS.md` is not changed. Codex reads project instructions up to 32 KiB in total; the installer warns above that.

## First run

Start `codex` in the project, trust the folder, and ask it to list the skills it has.

## Verify, undo, uninstall

```bash
python3 scripts/kit.py project-verify --project /path/to/project
```

```bash
python3 scripts/kit.py project-rollback --project /path/to/project
```

```bash
python3 scripts/kit.py project-uninstall --project /path/to/project --tool codex
```

To update, pull the kit and install again.

## Limits

- File rules are not applied automatically; `AGENTS.md` tells Codex when to read each one.
- A subagent keeps the parent session's sandbox. The read-only reviewers are read-only by instruction only.
