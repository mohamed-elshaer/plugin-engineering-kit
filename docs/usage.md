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

## Deep investigation and documentation reconciliation

Both skills now instruct agents to produce team-grade documents: `domain-glossary.md`, `history-evidence.md` from read-only git, `getting-started.md`, lifecycles and catalogs, `change-playbooks.md`, and `comprehension-test.md` with a measured score (never a claim of 100% understanding). When the command finishes, they must also write a proof report (`project-intelligence-report.md` or `project-understanding-report.md`) and paste a clear summary into the Cursor chat: what was understood, which docs were written, coverage numbers, evidence, and remaining gaps — not “fully understood” just because files exist. See each skill's `reference.md`.

When you want universal project understanding (architecture, lifecycle, middleware, runtime, business-to-code, security, tests, ops) or need to reconcile one, two, or more existing documentation folders against the real code, use `/deep-project-intelligence` Phases 0–11 (or `Deep Reconcile Docs` in `/engineering-workflows`). It keeps `docs/project-context/` intact as the quick index and writes audit registries under `docs/deep-analysis/` and unified reference docs under `docs/unified/`. Framework adapters under the skill's `adapters/` folder are investigation starting points after stack detection.

Run the deterministic inventory initializer from the target repository:

```bash
python3 "$HOME/.cursor/skills/mohamed-senior-engineering-kit/global/deep-project-intelligence/inventory.py" . \
  --doc-source "SourceA=docs/source-a" \
  --doc-source "SourceB=docs/source-b" \
  --include-siblings
```

Re-run without `--refresh` after batches to keep analyzed statuses while flagging files modified on disk as `Requires Further Investigation`.

## Workflows

Type `/engineering-workflows` or ask for one workflow by name. The skill calls the existing specialist skill instead of repeating a second procedure. The names are Understand Project, Deep Reconcile Docs, Analyze Requirements, Plan Implementation, Implement Feature, Debug Issue, Review Code, Refactor Safely, Investigate Performance, Investigate Production Issues, and Prepare Release.

More prompts are in [GUIDE.md](GUIDE.md).
