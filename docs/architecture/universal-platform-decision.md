# Decision: the understanding-first freeze is lifted for the universal platform work

Date: 2026-12-28. Approved by the repository owner.

## Decision

The kit may add platform adapters, a project installer, an operation record and, in later
approved stages, packs and a code graph. This replaces the feature freeze in
[understanding-first-freeze.md](understanding-first-freeze.md) for that work only.

## What stays in force

- Depth of understanding comes before file counts.
- No instruction is removed or reworded without the owner's approval
  (`tests/intelligence/baseline.json` enforces it).
- No new dependency, and no new architecture imposed on a project the kit works in.
- The frozen benchmark topic catalog stays frozen.

## Choices made in stage 1

| Choice | Reason |
| --- | --- |
| Adapters generate from `rules/`, `skills/`, `agents/` in place; nothing moved | One source, no drift |
| Project install, not a Claude plugin | A plugin cannot carry rules |
| Rules without a file pattern are listed and read on demand on Claude and Codex | Neither loads a rule by description |
| Large skills are not split | Codex sends a repository skill's full body when it is invoked explicitly (source reading) |
