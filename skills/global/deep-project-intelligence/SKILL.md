---
name: deep-project-intelligence
description: Performs exhaustive, multi-phase codebase investigation and multi-source documentation reconciliation into docs/deep-analysis/ and docs/unified/ without modifying application source. Use when the user asks to reconcile existing documentation sources with code, perform deep reverse engineering, audit codebase documentation coverage, or run deep project intelligence on any repository.
---

<!-- kit:mohamed-senior-engineering-kit -->

# Deep Project Intelligence and Documentation Reconciliation

Perform deep, implementation-grounded reverse engineering and documentation reconciliation on the open repository (any language, framework, or business domain) and reconcile zero, one, two, or more existing documentation sources against the actual source code. Never modify application source or delete original documentation.

Follow the schemas, status values, reconciliation tags, and deliverable templates in [reference.md](reference.md).

## Hard Execution Rules

- Never modify application source, tests, package manifests, lockfiles, migrations, SQL objects, environment files, CI config, or original documentation.
- Never silently skip files. Every walked file receives an explicit status, and every exclusion states a reason.
- Never invent endpoints, tables, procedures, permissions, workflows, or business rules.
- Never confuse file discovery or symbol discovery with behavior analysis.
- Never mark a file or symbol `Fully Analyzed` merely because its name or declaration was seen.
- Never claim live database inspection when only SQL scripts, migrations, or ORM models were read.
- Never read `.env` secrets, private keys, or credential files, and never copy passwords, tokens, keys, or connection strings into documentation (a public service address may be recorded to link client to host).
- Git is read-only: use read-only git commands only. Never run a git command that changes the working tree, the index, or a branch. Do not record author emails or secrets.
- Do not run install, build, migration, or start commands to write documentation. Copy commands from files and cite them.
- Never write `100%` understanding. File or symbol coverage may report `100%` only when every in-scope file and important symbol is `Fully Analyzed` and verified.
- Never claim `100%` completion or generate final unified docs as complete while in-scope files remain unfinished. Persist batch progress after every batch and resume from `.checkpoint.json` and `file-analysis-registry.md`.
- Preserve `<!-- deep-analysis:manual -->` sections and never overwrite existing `docs/project-context/` files marked `<!-- project-intelligence:manual -->`.

## Step 0: Run Deterministic Inventory First

Run `inventory.py` from the repository root to initialize or resume `docs/deep-analysis/source-inventory.md`, `file-analysis-registry.md`, and `.checkpoint.json` without losing prior progress.

Machine install (macOS / Linux):

```bash
python3 "$HOME/.cursor/skills/mohamed-senior-engineering-kit/global/deep-project-intelligence/inventory.py" .
```

Machine install (Windows PowerShell):

```powershell
python "$env:USERPROFILE\.cursor\skills\mohamed-senior-engineering-kit\global\deep-project-intelligence\inventory.py" .
```

Project install:

```bash
python3 .cursor/skills/deep-project-intelligence/inventory.py .
```

Optional flags:

- `--doc-source "Label=path"` (repeatable) — register each existing documentation folder or file (`0`, `1`, `2`, or more) inside or beside the repository.
- `--include-siblings` — include sibling repositories strictly one parent level up when this repository calls external sibling services or shared modules.
- `--batch-size 25` — control how many pending files appear in `Next Batch to Analyze`.
- `--refresh` — reset non-manual registry rows back to `Discovered` / `Excluded With Reason` only when explicitly requested. Analyzed rows in a manual registry become `Requires Further Investigation` (the tool cannot verify them), so use the manual sequence in Phase 3 step 6.

If the script refuses an output path outside the repository, stop and fix the path.

## Phase 1 — Complete Source Discovery

1. Verify `docs/deep-analysis/source-inventory.md` and `file-analysis-registry.md` account for all documentation directories, Markdown files, `.mdc` / Cursor instructions, READMEs, solution/project manifests, backend code, frontend code, database scripts/migrations/procedures, configs, infra, tests, and build/deploy scripts.
2. Confirm every excluded path has a real `Excluded With Reason` entry (secrets, binaries, large assets, vendor/build trees) rather than being omitted silently.

## Phase 2 — Documentation Deep Reading

If zero external or in-repo documentation sources exist, record `0 prior documentation sources` in `docs/deep-analysis/knowledge-catalog.md` and proceed to Phase 3.

Otherwise, read every file in every discovered or named documentation source completely (do not skip files by similar filenames):

1. Read every section and extract atomic claims, business rules, named classes/methods/endpoints/tables/procedures/permissions/workflows, dependencies, assumptions, unique details, and suspected outdated statements.
2. Record each item in `docs/deep-analysis/knowledge-catalog.md` with its exact source label, document path, and section heading.

## Phase 3 — Exhaustive Codebase Investigation (Incremental Batches)

Process pending files from `file-analysis-registry.md` in manageable batches (for example 15–25 files per batch). Do not stop after the first module or sample file.

1. **Repository & Structure**: inspect solutions, manifests, project references, framework versions, package dependencies, and entry points.
2. **Backend**: inspect controllers, endpoints, commands, queries, handlers, services, repositories, interfaces, DTOs, entities, validators, middleware, filters, DI registrations, background/scheduled jobs, integrations, exception handling, logging, authentication, and authorization. For each important method, record inputs, outputs, dependencies, rules, DB operations, side effects, errors, and callers/callees in `backend-analysis.md` and `symbol-analysis-registry.md`.
3. **Frontend**: inspect modules, components, pages/screens, routing, guards, API clients, state management, forms, validators, interceptors, auth, permissions, error handling, and UI-to-API-to-DB links in `frontend-analysis.md`.
4. **Database**: inspect tables, columns, data types, keys, indexes, constraints, views, stored procedures, functions, triggers, migrations, relationships, and transaction boundaries in `database-analysis.md`, tracing operations back to code callers. Declare clearly that only repository artifacts (not a live database) were inspected unless live evidence was explicitly supplied.
5. **Infrastructure & Runtime**: inspect startup/composition roots, middleware pipelines, environment configs, external integrations, deployment files, and client-to-host bindings. When code calls an outside sibling repository one parent level up, read that sibling file and cite it.
6. **Execution Traces & Checkpoints**: trace end-to-end flows in `execution-traces.md`. After **every batch**, update `file-analysis-registry.md`, `symbol-analysis-registry.md`, and run `inventory.py` again (without `--refresh`) so interrupted sessions resume cleanly from the last verified batch. Before setting any analyzed status (`Opened`, `Partially Analyzed`, `Fully Analyzed`), re-read the file's current content in this batch; never set it from an earlier read. Run `inventory.py` only after the registry edits are saved. To clear `Requires Further Investigation` in a non-manual registry, re-read the changed file, analyze the current content, then set the status. In a manual registry, the tool keeps the old acknowledged hash: set the row to `Requires Further Investigation`, run `inventory.py`, re-read the changed file, then set the analyzed status and run `inventory.py` again.

7. **Domain Language**: while reading each batch, note every enum, status value, constant, lookup row, validation message, UI or localization string (every language present), report title, and role or permission name, following [reference.md](reference.md) §6. Keep the working notes in `docs/deep-analysis/knowledge-catalog.md` under a `Domain language` heading. Do not translate or invent a meaning.
8. **History Evidence**: after the structure is known, read git history with read-only commands only and write `docs/deep-analysis/history-evidence.md` following [reference.md](reference.md) §7. Label every row `[INFERRED]`. Do not record author emails or secrets. If there is no history, say so in the file.

## Phase 4 — Multi-Way Cross-Validation

Compare every item in `knowledge-catalog.md` across all present documentation sources against the actual implementation in `docs/deep-analysis/documentation-comparison.md` and `codebase-validation.md`. Mark each claim `Implemented`, `Partially Implemented`, `Outdated`, `Incorrect`, `Missing From Code`, `Impossible To Verify`, or `Different Code Version`. Use `N/A` columns cleanly when fewer than two documentation sources exist. Actual implementation is the authority for current behavior; retain intended or historical behavior separately when relevant.

## Phase 5 — Undocumented Knowledge Discovery

Record important implementation knowledge absent from all prior documentation sources in `docs/deep-analysis/gap-analysis.md` (undocumented paths, hidden dependencies, implicit business rules, DB side effects, auth behavior, transactions, job interactions, FE/BE communication, error handling, config dependencies, architectural risks), each with file/line evidence.

## Phase 6 — Knowledge Reconciliation

Classify every knowledge item (`Unique to <Source>`, `Shared`, `Complementary`, `Conflicting`, `Outdated`, `Missing from all sources`, `Discovered in source code`) across `traceability-matrix.md` and `conflicts.md`. Preserve valuable unique and complementary details. Keep unresolved conflicts visible in `conflicts.md` until resolved by code evidence or explicit human confirmation.

## Phase 7 — Unified Documentation (`docs/unified/`)

Do not generate `docs/unified/` while any in-scope file or important symbol remains `Not Started`, `Discovered`, `Opened`, `Partially Analyzed`, or `Requires Further Investigation`. Proceed to Phase 7 only once every in-scope file is `Fully Analyzed` (or an external blocker such as a live-database-only object prevents verification while every repository file is `Fully Analyzed`, with that external gap explicitly marked `[NEEDS INVESTIGATION]` / `[UNKNOWN]`). Then generate `docs/unified/` organized by project concepts (not copying legacy folder structures), following [reference.md](reference.md):

- Include architecture (system, backend, frontend, database), business modules (`docs/unified/modules/`), API reference, business rules, workflows, integrations, security/permissions, configuration, infrastructure/runtime, conventions, technical risks, and troubleshooting.
- Write every `docs/unified/modules/<name>.md` with the nine sections in [reference.md](reference.md) §5. A statement with no file reference does not count.
- Write `docs/unified/glossary-and-status-catalog.md` from the Phase 3 domain-language notes ([reference.md](reference.md) §6), and write `getting-started.md`, `lifecycles.md`, `screens-catalog.md`, `jobs-catalog.md`, `reports-catalog.md`, and `change-playbooks.md` ([reference.md](reference.md) §8). Copy commands from files and cite them. Do not run install, build, migration, or start commands to write them. A catalog is `N/A — not present in repository` when the repository has none of that thing.
- Keep AI operational rules separate (in `.cursor/rules/` or `AGENTS.md`) from explanatory project documentation in `docs/unified/`.
- **Complement `docs/project-context/`**: if `docs/project-context/` exists in the repository, keep it as the fast operational index (`projects.md` and `projects/*.md`) and update its `[UNKNOWN]` sections with `[VERIFIED]` summaries and links to `docs/unified/` without overwriting files marked `<!-- project-intelligence:manual -->`.

## Phase 8 — Coverage and Audit (`docs/deep-analysis/coverage-report.md`)

Report all ten separate metrics defined in [reference.md](reference.md): preservation rate for each existing documentation source (target `>= 95%`, never shrinking the denominator; `N/A` when absent), codebase file coverage, symbol coverage, business workflow coverage, database coverage, technical verification rate, unresolved conflicts, missing `[UNKNOWN]`/`[NEEDS INVESTIGATION]` items, excluded files with reasons, and honest completion status.

## Phase 9 — Final Quality Review (`docs/deep-analysis/final-audit.md`)

Run the comprehension self-test in [reference.md](reference.md) §9 first and write `docs/deep-analysis/comprehension-test.md`: sample the questions from the registries, answer from `docs/unified/` only, grade against code, fix every miss, and re-ask a fresh set. Report the first-pass and final-pass scores as measured. Never write `100%` understanding; the score measures the question set, not the whole repository.

Then independently audit the deliverables against the checklist in [reference.md](reference.md). Verify zero source code modifications (`git status`), zero deleted original docs, complete accounting of every discovered file and important symbol, visible conflicts, valid cross-references, and report blockers honestly.
