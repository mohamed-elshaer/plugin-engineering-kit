---
name: deep-project-intelligence
description: Performs exhaustive, multi-phase universal project understanding and multi-source documentation reconciliation into docs/deep-analysis/ and docs/unified/ without modifying application source. Use when the user asks to deeply understand any repository, reconcile documentation with code, reverse engineer architecture runtime and business rules, or run deep project intelligence.
---

<!-- kit:mohamed-senior-engineering-kit -->

# Deep Project Intelligence — Universal Understanding Engine

Investigate the open repository as an experienced senior team would: architecture, bootstrap, middleware, runtime, data, integrations, business rules, security, tests, and operations. Reconcile zero or more existing documentation sources against code. Never modify application source or delete original documentation.

Follow [reference.md](reference.md) for schemas, evidence, coverage, templates, and auditor rules. After stack detection, load the matching file under [adapters/](adapters/) (or `adapters/generic.md`). Adapters are investigation starting points, not assumptions.

## Hard Execution Rules

- Never modify application source, tests, package manifests, lockfiles, migrations, SQL objects, environment files, CI config, or original documentation.
- Never silently skip files. Every walked file gets an explicit status; every exclusion states a reason.
- Never invent endpoints, tables, procedures, permissions, workflows, or business rules.
- Never confuse file discovery or symbol discovery with behavior analysis or verified execution.
- Never mark a file or symbol `Fully Analyzed` from its name or declaration alone.
- Never claim live database inspection when only scripts, migrations, or ORM models were read.
- Never read `.env` secrets, private keys, or credential files; never copy passwords, tokens, keys, or connection strings (a public service address may link client to host).
- Git is read-only: use read-only git commands only. Never run a git command that changes the working tree, the index, or a branch. Do not record author emails or secrets.
- Do not run install, build, migration, or start commands to write documentation. Copy commands from files and cite them.
- Never write `100%` understanding. File or symbol coverage may report `100%` only when every in-scope file and important symbol is `Fully Analyzed` and verified.
- Never generate final unified docs as complete while mandatory phase work or in-scope files remain unfinished. Persist after every batch; resume from `.checkpoint.json` and `file-analysis-registry.md`.
- Preserve `<!-- deep-analysis:manual -->` and never overwrite `docs/project-context/` files marked `<!-- project-intelligence:manual -->`.
- Do not force a project into ERP, web, or any other classification without evidence.

## Phase 0 — Repository and Project Discovery

Run `inventory.py` from the repository root to initialize or resume `docs/deep-analysis/source-inventory.md`, `file-analysis-registry.md`, and `.checkpoint.json`.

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

Flags: `--doc-source "Label=path"` (repeatable), `--include-siblings` (one parent level only), `--batch-size 25`, `--refresh` only when explicitly requested. Manual-registry and checkpoint recovery uses [reference.md](reference.md) §1.1. If the script refuses an output path outside the repository, stop.

Verify the inventory accounts for docs, manifests, code, database artifacts, configs, infra, tests, and build/deploy scripts, and that every exclusion has a reason.

## Phase 1 — Project Classification and Technology Detection

Write `docs/deep-analysis/project-profile.md` per [reference.md](reference.md) §16: project type(s), business domain if evidenced, languages, frameworks, runtimes, package managers, build systems, deployment model, databases, external services, FE/BE boundaries, and architecture style (monolith, modular monolith, microservices, distributed, hybrid, library/SDK, CLI, unknown). Support multiple independently deployable projects in one repo. Prefer `Unknown` / `Not Applicable` over a forced label. Select adapter(s) from [adapters/](adapters/).

If prior documentation sources exist, read every file completely (do not skip by similar filenames): extract atomic claims, business rules, named classes/methods/endpoints/tables/procedures/permissions/workflows, dependencies, assumptions, and suspected outdated statements into `knowledge-catalog.md` with exact source label, document path, and section heading. If none, record `0 prior documentation sources` and continue.

## Phase 2 — Application Boundaries and Architecture Reconstruction

From imports, references, DI, calls, config, and execution paths — not folder names alone — reconstruct boundaries, modules, layers, dependency direction, shared libraries, public interfaces, cross-project deps, patterns, violations, cycles, and extension points into `docs/deep-analysis/backend-analysis.md` / architecture notes and later `docs/unified/system-architecture.md`. Mark architectural claims with evidence statuses from [reference.md](reference.md) §10.

## Phase 3 — Bootstrap, Lifecycle, Configuration, and Framework Internals

Trace process entry points, startup order, config loading, DI/service registration, middleware/guards/interceptors/filters/pipes/hooks/plugins, auth handlers, exception handlers, hosted/background startup, and shutdown hooks. Write `docs/deep-analysis/application-lifecycle.md` and `docs/deep-analysis/middleware-registry.md` using [reference.md](reference.md) §12 and the selected adapter. A component that exists is not “global” until registration and scope are traced.

## Phase 4 — File and Symbol Analysis

Process pending files from `file-analysis-registry.md` in batches (about 15–25). Open bodies; extract important symbols into `symbol-analysis-registry.md` with relationships: calls, implements, extends, imports, injects, registers, publishes, subscribes, reads, writes, validates, authorizes, depends on. Update registries after every batch; follow [reference.md](reference.md) §1.1 for re-read, `inventory.py` resume, and manual-registry recovery. An opened file is not an analyzed file.

## Phase 5 — Runtime Flow and Dependency Tracing

Reconstruct important flows in `execution-traces.md` using [reference.md](reference.md) §13: entry → middleware/guards → routing → handler → services → domain → data access → DB/external → response (adapt to the stack). Cover HTTP/UI/CLI/jobs/events/queues/websockets as present. Trace branches, async, retries, transactions, error propagation, idempotency, concurrency. Untraced in-scope entry points remain unresolved and block Phase 10 completion.

## Phase 6 — Database, Data, and Integration Analysis

Fill `database-analysis.md` from repository artifacts only unless live DB inspection was explicitly authorized. Trace business operations to data read/written. Document APIs and integrations (REST/GraphQL/RPC/WebSocket/gRPC/webhooks/brokers/files): contracts, auth between services, retries/timeouts, failure behavior. Record model/migration/script/API/UI mismatches as `Potential Gap` or `[NEEDS INVESTIGATION]`, not as verified bugs without evidence.

## Phase 7 — Business Domain and Workflow Reconstruction

Build domain language notes ([reference.md](reference.md) §6), business process and business rules catalogs, and business-to-code traceability ([reference.md](reference.md) §14). Do not invent requirements. Use gated `Missing / Not Implemented` only per §10. Read history with read-only git into `history-evidence.md` ([reference.md](reference.md) §7).

## Phase 8 — Security, Testing, and Operations Analysis

Investigate authn/authz, permissions, secrets handling, validation, tenant isolation, and sensitive data paths — distinguish verified issues, potential risks, and needs-investigation. Map tests to behaviors they actually cover; existence of a test file is not full coverage. Document build/CI/CD, deploy, config sources (names only for secrets), logging/metrics/health, workers, and failure recovery when present.

## Phase 9 — Evidence Reconciliation and Gap Investigation

Cross-validate documentation sources vs code (`documentation-comparison.md`, `codebase-validation.md`). Record undocumented knowledge (`gap-analysis.md`). Classify items in `traceability-matrix.md` / `conflicts.md`. Maintain `docs/deep-analysis/evidence-registry.md` and `unresolved-investigation-register.md` ([reference.md](reference.md) §10, §16).

## Phase 10 — Documentation Generation

Do not generate `docs/unified/` while any in-scope file remains `Not Started`, `Discovered`, `Opened`, `Partially Analyzed`, or `Requires Further Investigation`, or while mandatory traces/middleware/business-to-code links from prior phases are still pending. Proceed only once every in-scope file is `Fully Analyzed` (or an external blocker such as a live-database-only object prevents verification while every repository file is `Fully Analyzed`, with that gap marked `[NEEDS INVESTIGATION]` / `[UNKNOWN]`). Then write adaptive deliverables from [reference.md](reference.md) §4 and §16 — skip with `N/A — not present in repository` when absent. Team-grade module sections ([reference.md](reference.md) §5), glossary §6, and onboarding §8 apply: write `getting-started.md`, `lifecycles.md`, `screens-catalog.md`, `jobs-catalog.md`, `reports-catalog.md`, and `change-playbooks.md`. Keep AI rules out of explanatory unified docs. Complement `docs/project-context/` without overwriting manual markers.

## Phase 11 — Independent Completeness and Correctness Audit

Run the comprehension self-test ([reference.md](reference.md) §9) into `comprehension-test.md` in Phase 11, after Phase 10 docs exist. Then run the independent auditor ([reference.md](reference.md) §15): compare inventory vs registries; find false completions, untraced entry points, unanalyzed middleware, routes without traces, business processes without implementation links, bad denominators, contradictions. The auditor may reopen work and downgrade statuses. Write multi-dimension `coverage-report.md` ([reference.md](reference.md) §11) and `final-audit.md`. Verify zero application source edits (`git status`). Never claim 100% understanding.

Finally write `docs/deep-analysis/project-understanding-report.md` ([reference.md](reference.md) §18): what was understood, every documentation file created or updated with a one-line description, multi-dimension coverage numbers (discovered/analyzed/traced/verified/unresolved) with denominators and sources, important claims with code/symbol/test evidence, and remaining gaps. Run that report's consistency checklist. Then paste a clear summary of it into the Cursor chat reply — a file alone is not done. Never say the project is fully understood merely because the scan finished or every template file exists.
