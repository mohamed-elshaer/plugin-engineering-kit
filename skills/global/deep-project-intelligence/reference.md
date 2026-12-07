<!-- kit:mohamed-senior-engineering-kit -->

# Deep Project Intelligence Reference

Templates, status rules, reconciliation classifications, and coverage formulas for `deep-project-intelligence`.

## 1. Status Values (Files and Symbols)

Use only these seven explicit statuses:

1. `Not Started` — listed in scope before inventory inspection.
2. `Discovered` — found by `inventory.py` or symbol extraction; not yet opened and analyzed.
3. `Opened` — file has been read at least once; analysis not yet complete.
4. `Partially Analyzed` — some sections or symbols are traced, others remain open.
5. `Fully Analyzed` — every symbol, dependency, side effect, error path, and rule inside the file has been read and recorded with file evidence. Never assign from filename or declaration alone.
6. `Requires Further Investigation` — modified since previous checkpoint, ambiguous behavior, dynamic dispatch, or missing external dependency/live database.
7. `Excluded With Reason` — secret file (never read), binary/asset, oversized file, build/vendor directory, or explicitly out-of-scope file with a written reason.

## 2. Evidence and Reconciliation Labels

Every factual statement uses one evidence label:

- `[VERIFIED]` — opened the file and directly observed the behavior, signature, or configuration.
- `[INFERRED]` — supported by multiple opened files, with the remaining unconfirmed link stated.
- `[UNKNOWN]` — searched the repository (and sibling projects one parent level up when applicable) and found no source confirming it.
- `[NEEDS INVESTIGATION]` — requires a live database, runtime environment, external binary/package source, or human confirmation.

Every extracted knowledge item in reconciliation uses one classification:

- `Unique to <Source>` — present only in that documentation source and still meaningful/accurate or historically noted.
- `Shared` — stated consistently across multiple documentation sources.
- `Complementary` — different documentation sources describe non-conflicting parts of the same module or flow; combine both while citing both.
- `Conflicting` — documentation sources disagree with each other or with code; keep visible in `conflicts.md` until resolved by code evidence or explicit human confirmation.
- `Outdated` — refers to removed, renamed, or superseded behavior in the current codebase; retain as historical note only if useful, clearly marked outdated.
- `Missing from all sources` / `Discovered in source code` — behavior, rule, dependency, or risk present in implementation and absent from all prior documentation.

## 3. Deliverables Under `docs/deep-analysis/`

### 3.1 `source-inventory.md` and `file-analysis-registry.md` and `.checkpoint.json`

Initialized and incrementally updated by `inventory.py`. Add `<!-- deep-analysis:manual -->` at the top only if a human takes full manual ownership of a file.

`source-inventory.md` structure:

```markdown
# Source Inventory

## Documentation Sources
| Label | Path | Origin | File Count |
| --- | --- | --- | --- |

## Inventory by Category
| Category | Total Files | In-Scope | Excluded With Reason |
| --- | --- | --- | --- |

## Processing Status Summary
| Status | File Count |
| --- | --- |
```

`file-analysis-registry.md` structure (updated by the agent after every batch):

```markdown
# File Analysis Registry

| File Path | Project / Source | Category | Lines | Size (bytes) | Opened | Fully Processed | Symbols Extracted | Dependencies Discovered | Analysis Status | Remaining Work |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

### 3.2 `symbol-analysis-registry.md`

```markdown
# Symbol Analysis Registry

| Symbol ID | Symbol Name | Kind | File Path | Lines | Inputs | Outputs | Dependencies / Callees | DB & Side Effects | Analysis Status | Remaining Work |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
```

`Kind` uses factual types observed in code: `class`, `controller`, `endpoint`, `handler`, `service`, `repository`, `component`, `page`, `route`, `guard`, `store`, `table`, `view`, `procedure`, `function`, `trigger`, `migration`, `job`, `middleware`, `validator`, `config`.

### 3.3 `knowledge-catalog.md`

One atomic row or block per claim/rule/symbol/workflow extracted from every documentation file across all discovered or named sources:

```markdown
# Atomic Knowledge Catalog

## Documentation Sources Cataloged
- `<Source Label>`: `<path>` (`<count>` files read completely)

## Knowledge Items

| Claim ID | Source Label | Document & Section | Category | Atomic Claim / Rule | Named Code / DB Entities | Dependencies / Assumptions / Uncertainty |
| --- | --- | --- | --- | --- | --- | --- |
```

### 3.4 `execution-traces.md`

```markdown
# Execution Traces

## Trace <ID>: <Workflow or Entry Name>
- Evidence status: [VERIFIED | INFERRED | PARTIAL]
- Entry point: `<route / command / component / job>` (`<path:line>`)
- Call chain:
  1. `<file:symbol>` -> `<file:symbol>`
  2. ...
- Auth & tenancy / scope checks: `<paths or not found>`
- Transaction boundaries: `<unit of work / transaction scope or none observed>`
- Database operations: `<tables, procedures, queries with paths>`
- External effects & jobs: `<HTTP calls, queues, emails, files>`
- Error handling: `<exceptions, status codes, UI fallback>`
- Unresolved / unopened segments: `<none or exact gap>`
```

### 3.5 `database-analysis.md`

Must begin with an explicit scope declaration:
- State clearly whether analysis is based on SQL scripts, migrations, entity models, or ORM schemas only, and explicitly warn: **Live database was not connected; runtime-only objects, data, and live constraints not present in files remain `[UNKNOWN]` / `[NEEDS INVESTIGATION]`.**
- Sections: Tables & Columns (PK, FK, types, constraints, indexes), Views, Stored Procedures, Functions, Triggers, Migrations, Transaction Boundaries, Application Callers (traced back to code).

### 3.6 `frontend-analysis.md`

Sections: Detected Clients & Frameworks, Modules & Folder Ownership, Pages & Screens, Components, Routing & Navigation Guards, API Clients & HTTP Services, State Management, Forms & Validators, Interceptors & Error Handling, Auth & Permission Gates, UI-to-API-to-Backend-to-Database Mapping.

### 3.7 `backend-analysis.md`

Sections: Solutions / Manifests / Project References & Versions, Entry Points & Startup Pipeline, Middleware / Filters / Exception Handling / Logging, Dependency Injection Registrations, Controllers & Endpoints, Commands / Queries / Handlers / Services / Repositories, DTOs / Entities / Validators, Background Jobs & Scheduled Tasks, External Integrations, Authentication & Authorization, Per-Method Analysis (Inputs, Outputs, Dependencies, Business Rules, DB Operations, Side Effects, Error Handling, Callers/Callees).

### 3.8 `documentation-comparison.md`

Supports `0`, `1`, `2`, or `N` documentation sources:

```markdown
# Documentation Comparison

| Claim ID | Topic | Source A (`<label or N/A>`) | Source B (`<label or N/A>`) | Actual Implementation (Evidence) | Verdict | Notes |
| --- | --- | --- | --- | --- | --- | --- |
```

Verdict values: `Implemented`, `Partially Implemented`, `Outdated`, `Incorrect`, `Missing From Code`, `Impossible To Verify`, `Different Code Version`. When there is only 1 doc source, put `N/A (single doc source)` in Source B (or add extra columns for 3+ sources). When there are 0 doc sources, record `N/A (0 prior documentation sources)` and proceed to code discovery.

### 3.9 `codebase-validation.md`

Records implementation-level verification of architecture, DI/startup wiring, cross-project calls (including sibling projects one parent level up), client-to-host bindings (with public service URLs only, never secrets), and duplicate/backup folder resolution.

### 3.10 `gap-analysis.md`

Documents implementation knowledge missing from ALL prior documentation sources: undocumented execution paths, hidden dependencies, business rules, DB side effects, auth behavior, transaction boundaries, job interactions, FE/BE contract behavior, error handling, config dependencies, and architectural risks — each citing exact opened files.

### 3.11 `conflicts.md`

```markdown
# Conflicts Register

| Conflict ID | Topic | Source Statements | Actual Code Evidence | Status | Resolution / Confirmation Needed |
| --- | --- | --- | --- | --- | --- |
```

Status: `Resolved By Code Evidence` or `Unresolved — Needs Human Confirmation`. Never delete or hide an unresolved conflict.

### 3.12 `traceability-matrix.md`

```markdown
# Traceability Matrix

| Item ID | Knowledge / Rule | Doc Source(s) | Frontend Screen / Route | Backend Endpoint / Handler | Database Object / Procedure | Test Coverage | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
```

### 3.13 `coverage-report.md`

Must include all ten separate metrics without altering denominators:

1. **Documentation Preservation (one section per source; target >= 95% of unique meaningful items)**:
   - `Preserved Unique Meaningful Items / Total Unique Meaningful Items in <Source>`.
   - State `N/A` only when that source does not exist (`0` or `1` source repo). Never drop valid items to raise the percentage.
2. **Actual Codebase File Coverage**:
   - `Fully Analyzed in-scope files / (Total discovered files - Excluded With Reason)`.
3. **Symbol Analysis Coverage**:
   - `Fully Analyzed symbols / Total discovered important symbols`.
4. **Business Workflow Coverage**:
   - `Complete end-to-end traced workflows / Discovered entry workflows`.
5. **Database Analysis Coverage**:
   - `Analyzed database artifacts / Discovered database artifacts` + explicit script-only vs live-DB note.
6. **Technical Verification Rate**:
   - `Claims verified against opened source / Total claims evaluated`.
7. **Unresolved Conflicts**: count and IDs from `conflicts.md`.
8. **Missing Information**: list of `[UNKNOWN]` and `[NEEDS INVESTIGATION]` items.
9. **Excluded Files and Reasons**: exact counts and reasons from `file-analysis-registry.md` / `source-inventory.md`.
10. **Honest Completion Status**: never report `100%` file or symbol coverage unless every in-scope file and important symbol is `Fully Analyzed` and verified. That coverage metric is separate from comprehension understanding, which never claims `100%`.

### 3.14 `final-audit.md`

Independent verification checklist confirming:
- [ ] Every original documentation file across all sources is accounted for (and unmodified).
- [ ] Every discovered file has an explicit status in `file-analysis-registry.md`.
- [ ] Every important discovered symbol has an explicit status in `symbol-analysis-registry.md`.
- [ ] Important workflows have complete execution traces in `execution-traces.md`.
- [ ] Claims in `docs/unified/` cite verified code or explicit uncertainty labels.
- [ ] Unique/complementary knowledge preservation >= 95% per source (or blocker stated).
- [ ] All unresolved conflicts remain visible in `conflicts.md`.
- [ ] Cross-references between `docs/unified/`, `docs/deep-analysis/`, and `docs/project-context/` (when present) resolve cleanly.
- [ ] Zero application source files modified (`git status` / checksum check).
- [ ] `docs/unified/glossary-and-status-catalog.md` covers every enum, status, and permission group found in code (§6), or states the search that found none.
- [ ] `docs/deep-analysis/history-evidence.md` exists, or states why there is no git history (§7).
- [ ] `docs/unified/getting-started.md` cites the file each command came from, and no command was run to produce it (§8).
- [ ] `docs/deep-analysis/comprehension-test.md` states the first-pass score, the final-pass score, and the remaining `Not documented` items (§9). The audit does not say `100%` understanding.

## 4. Deliverables Under `docs/unified/`

Organize by project concepts, not by copying prior documentation folder trees. Keep AI operational rules (`.cursor/rules/`, `AGENTS.md`) out of explanatory project documentation:

- `docs/unified/README.md` — System map, reading order, evidence/uncertainty legend, and link to `docs/deep-analysis/coverage-report.md`.
- `docs/unified/system-architecture.md`
- `docs/unified/backend-architecture.md`
- `docs/unified/frontend-architecture.md`
- `docs/unified/database-architecture.md`
- `docs/unified/modules/<module-name>.md` — One file per business module discovered in the repository.
- `docs/unified/api-reference.md`
- `docs/unified/business-rules.md`
- `docs/unified/workflows.md`
- `docs/unified/integrations.md`
- `docs/unified/security-and-permissions.md`
- `docs/unified/configuration.md`
- `docs/unified/infrastructure-and-runtime.md`
- `docs/unified/development-conventions.md`
- `docs/unified/technical-risks.md`
- `docs/unified/troubleshooting.md`
- `docs/unified/glossary-and-status-catalog.md` (§6)
- `docs/unified/getting-started.md`, `lifecycles.md`, `screens-catalog.md`, `jobs-catalog.md`, `reports-catalog.md`, `change-playbooks.md` (§8)

Skip or mark `N/A — not present in repository` for layers the target repository does not contain (for example, a CLI library with no frontend).

## 5. Team-Grade Documentation Standard

The bar: a new developer who reads only `docs/unified/` can answer what a senior on the team would answer, and the documents say where they are unsure. Prose that describes behavior without a file reference does not meet it. "Handles X" is not an answer; say how, with the file.

Every `docs/unified/modules/<name>.md` has these nine sections. Each statement cites `path:line` or is `[UNKNOWN]` with the search terms:

1. **Purpose in business terms**, using the words in `glossary-and-status-catalog.md`.
2. **Entry points**: each screen, route, job, or command, then its handler, then the data it touches.
3. **Data owned**: tables, entities, or stores this module writes, and which other modules read or write them.
4. **Business rules as implemented**: calculation order, rounding, inclusive or exclusive tax and discount, null branches, permission checks, status guards, and immutability after posting. Write what the code does, not the textbook rule.
5. **Side effects**: ledger, stock, audit, outbox, cache, notifications, files, offline sync records.
6. **Failure and edge cases**: validation errors, concurrency, partial failure, retries, empty inputs.
7. **Dependents**: callers, and what breaks if this module changes.
8. **Tests**: the tests that cover it and the command to run them, or `no test found` with the search terms.
9. **Known pitfalls and history**: reverts, repeated fixes, and fragile areas from §7, labeled `[INFERRED]`.

If the repository has no such thing for a section, write `N/A — not present in repository`. Do not delete the heading.

## 6. Domain Language and Status Catalog

The words the business uses live in the code. Extract them before writing prose. Search for:

- enums, constants, and lookup or seed data files;
- status columns and `CHECK` constraints;
- validation messages and exception text;
- UI strings and localization or resource files, in every language present;
- report titles, menu and route titles;
- role, policy, and permission names;
- error codes.

Write `docs/unified/glossary-and-status-catalog.md` with three tables:

| Table | Columns |
| --- | --- |
| Terms | term exactly as in code (each language), meaning from the code context, where defined, top three places used, evidence label |
| Status and enum values | value, label per language, transitions into and out of it, who sets it, file |
| Permissions | name, where it is checked, what it gates |

Rules: do not translate or invent a meaning. If the files do not give it, write `[UNKNOWN]`. For lookup rows that hold personal or secret data, record the column names and the row count only. Do not copy passwords, tokens, keys, or connection strings.

## 7. History Evidence

Why-knowledge lives in history. Use read-only git commands only. Never run `git checkout`, `reset`, `stash`, `clean`, `commit`, `push`, or any command that changes the working tree, the index, or a branch.

```bash
git log --oneline --no-merges -n 300
git log --since="12 months ago" --name-only --pretty=format: | sort | uniq -c | sort -rn | head -40
git log --follow --oneline -n 20 -- <file>
git show --stat <sha>
```

For each of the 20 most-changed files and each module, read the commit messages for that file. Open `git show --stat` for the three commits whose messages mention fix, bug, hotfix, rule, revert, or why. Write `docs/deep-analysis/history-evidence.md`:

| File or module | Change count | Commit (7 chars) | Message | What it implies | Label |
| --- | --- | --- | --- | --- | --- |

Every row is `[INFERRED]`: a commit message states intent, and the code stays the authority. Reverts and repeated fixes in one area become "Known pitfalls" in the module document. Do not record author emails, names, secrets, or personal data. If the directory is not a git repository, or the clone is shallow, write that in the file and skip the rows you cannot read.

## 8. Onboarding Deliverables

Write these under `docs/unified/` after the module documents. Each is `N/A — not present in repository` when the repository has none of that thing.

- `getting-started.md`: prerequisites, configuration variable names (never secret values), how to build and run each project, how to run the tests, how to run database scripts, and a first-day reading order. Copy each command from the file that holds it (README, CI, Docker, package scripts, Makefile) and cite that file. Do not run install, build, migration, or start commands to write this document. A command that no file holds is `[NEEDS INVESTIGATION]`.
- `lifecycles.md`: one state machine per document or entity that has statuses (use §6). Per transition: trigger, endpoint or procedure with file, who may do it, what changes (stock, ledger, totals), and what is immutable afterward. A Mermaid `stateDiagram-v2` is allowed.
- `screens-catalog.md`: one row per route or screen: component file, API calls it makes, permission, backend handler, tables touched. Built from `frontend-analysis.md`.
- `jobs-catalog.md`: scheduled and background jobs, queue consumers, and triggers: schedule, entry file, data read and written, failure behavior.
- `reports-catalog.md`: each report or export: name in every language, where it is triggered, data source (query or procedure), parameters, permission.
- `change-playbooks.md`: for each recurring change type that exists in the repository (for example add an endpoint, a screen, a column with its migration, a permission, a report, a job, a localized string, an offline-synced entity): the files touched in order, an existing example to copy (cited), the check to run, and the pitfalls. A playbook needs two existing examples in the repository, both cited. With one example, mark it `[INFERRED]`.

## 9. Comprehension Self-Test

Purpose: measure whether the documents alone carry the understanding. Write `docs/deep-analysis/comprehension-test.md` in Phase 9, after Phase 7 docs exist.

1. **Build the question set from the registries, not from memory.** At least 2 questions per module, 1 per workflow, 1 per status or enum group, 1 per integration, 1 per permission group, and 5 about the most-changed files from §7, and at least 25 overall. Each question must have an answer that exists in the code.
2. **Do not pick easy questions.** At least 40% are `What-if` or trace questions that cross two or more projects or layers. Categories: `Where` (which file owns X), `How` (trace a flow), `Why` (rule or history), `What-if` (what breaks if Y changes), `Setup` (how to run).
3. **Answer from `docs/unified/` only.** Cite the document and section. If the documents do not hold the answer, grade it `Not documented`. Do not open code to answer.
4. **Verify each answer against code.** Open the files. Grade: `Correct`, `Partly correct`, `Wrong`, or `Not documented`.
5. **Fix every grade that is not `Correct`.** Edit the document from the code, or mark `[UNKNOWN]` with the search terms. Log the fix next to the question.
6. **Re-ask with a fresh set.** At least 10 new questions per failed area. Never reuse a question. Grade again. Repeat until a fresh set is at least 90% `Correct` with no `Wrong`, or record the blocker.
7. **Report the measured score.** Template:

```markdown
# Comprehension Test

| # | Category | Question | Answer from docs (doc §) | Code evidence | Grade | Fix |
| --- | --- | --- | --- | --- | --- | --- |

## Scores
- First pass: <correct>/<total> (<percent>)
- Final pass (fresh set): <correct>/<total> (<percent>)
- Remaining `Not documented` or `[UNKNOWN]` items: <list>
```

State the first-pass score even when it is low. Never write `100%` understanding. The score measures this question set, not the whole repository.
