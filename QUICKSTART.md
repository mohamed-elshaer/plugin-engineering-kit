# Quickstart

Use this when Git, Python 3, and Cursor are already installed. The full explanation of every step is in [INSTALLATION.md](INSTALLATION.md).

Plan on about five minutes after the repository download and GitHub login are finished.

## 1. Clone

```bash
git clone https://github.com/mohamed-elshaer/plugin-engineering-kit.git
cd plugin-engineering-kit
```

## 2. Install

macOS or Linux:

```bash
chmod +x installer/install.sh
./installer/install.sh
```

Windows PowerShell, from the same folder:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\installer\install.ps1
```

The last line must start with `Verified mohamed-senior-engineering-kit` and include the version from the `VERSION` file. Current source version: `1.1.0`.

## 3. Reload Cursor

Open the Command Palette and run **Developer: Reload Window**.

## 4. Understand the project (this one prompt only)

Open the application folder → Agent chat → paste **only** this (same as Arabic guide §4). Other prompts in the guide are for bugs/features **after** understanding — not instead of this.

```text
/deep-project-intelligence

Understand this repository end-to-end from source evidence only (operation_first).
Do not invent business rules. Do not modify application source or original docs.

1) Map the repository (solutions, frontend, backend, database, jobs, auth, integrations).
2) Select the critical business operations from evidence and list them once — then proceed immediately.
3) For each selected operation, trace: screen → API → auth → services → DB/SPs → jobs → inventory/accounting side effects → errors/rollback → cross-module links. Write docs/deep-analysis/execution-traces.md and operation-backlog.md. Label VERIFIED / INFERRED / UNKNOWN / NEEDS INVESTIGATION.
4) Consolidate architecture, risks, and important shared services. Write useful docs only (domain-glossary.md, history-evidence.md, getting-started.md, change-playbooks.md, comprehension-test.md when helpful).
5) Finish with docs/deep-analysis/project-understanding-report.md and paste a clear summary in this chat. Never claim 100% understanding.
```

## 5. Read the result

In that application repository, open:

- `docs/deep-analysis/project-understanding-report.md`
- `docs/deep-analysis/operation-backlog.md`
- `docs/deep-analysis/execution-traces.md`

If you ran Project Intelligence only, open `docs/project-context/discovery-report.md` and the other `docs/project-context/` files instead.

Sections marked `[UNKNOWN]` / `[NEEDS INVESTIGATION]` still need evidence from opened source paths. Never treat a finished scan as 100% understanding.

Next: [INSTALLATION.md](INSTALLATION.md) step 7 for resume, feature, debug, review, performance, and refactor prompts. If a command failed, use [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
