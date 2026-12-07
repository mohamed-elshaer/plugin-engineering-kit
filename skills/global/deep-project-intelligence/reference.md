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
10. **Honest Completion Status**: never report `100%` unless every in-scope file and important symbol is `Fully Analyzed` and verified.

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

Skip or mark `N/A — not present in repository` for layers the target repository does not contain (for example, a CLI library with no frontend).
