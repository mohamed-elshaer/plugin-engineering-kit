# Usage

Install with [INSTALLATION.md](../INSTALLATION.md) or [QUICKSTART.md](../QUICKSTART.md). Update with [UPDATING.md](../UPDATING.md).

## One-time setup

1. Clone this repository.
2. Run `./installer/install.sh` or `.\installer\install.ps1`.
3. Reload Cursor.

## On each application repository

1. Open that repository in Cursor, not this kit.
2. In Agent chat, ask: `Run Project Intelligence on this repository.`
3. Review `docs/project-context/`. Treat `[UNKNOWN]` as not yet known.
4. Ask for the change you want. Skills such as `senior-engineer-workflow` and `codebase-intelligence` can read the project-context files, then check the code.

## Run discovery from the terminal

Machine install:

```bash
python3 "$HOME/.cursor/skills/mohamed-senior-engineering-kit/global/project-intelligence/discover.py" .
```

From a checkout of this kit, against another repository:

```bash
python3 skills/global/project-intelligence/discover.py /path/to/app
```

Add `--refresh` only when you want kit-authored documents rewritten. Files containing `<!-- project-intelligence:manual -->` stay as they are.

## What the scanner writes

It writes only under `docs/project-context/`. It records manifests, framework versions, entry points, route strings it can see, SQL procedure names, and test or deployment filenames. It does not invent the business purpose. The agent fills those sections after reading the code, and only inside `docs/project-context/`.

## What a later run does

- No structural change: markdown stays, including your edits. `.discovery.json` updates `discoveredAt`.
- New or removed source files: untouched generated documents are updated. Edited documents are preserved and named in the command output.
- `--refresh`: generated documents are rewritten. Manual-marked documents are preserved.

## Workflows

Type `/engineering-workflows` or ask for one workflow by name. The skill calls the existing specialist skill instead of repeating a second procedure. The names are Understand Project, Analyze Requirements, Plan Implementation, Implement Feature, Debug Issue, Review Code, Refactor Safely, Investigate Performance, Investigate Production Issues, and Prepare Release.

More prompts are in [GUIDE.md](GUIDE.md).
