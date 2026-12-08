# \<ModuleName\> workflows

<!-- kit:mohamed-senior-engineering-kit -->

Copy to `Documentation/Modules/<ModuleName>/WORKFLOWS.md`.  
This is the home for operation steps. A reader must understand an operation from this file alone.

## Coverage

**Body-traced:**  
**Call-site only:**  
**Not opened:**

## \<Operation name, e.g. Document create\>

Entry: screen/API → command/handler (paths).

Numbered steps from opened code:

1. …
2. …

Side effects after save (stock, dealer, GL, jobs, integrations) — name in-request vs scheduled job.  
Error / rollback notes (what is swallowed, what returns a named error).  
Document-type overrides: open the override; do not assume the base virtual method’s behavior.  
Say whether validator/`Result` returns are checked or discarded.  
Cover create and delete (or state delete Not opened). Sibling families in this module that were not traced stay in Coverage — do not imply the standard path applies to them.

```text
UI -> API -> Handler -> … -> DB / Job
```

## \<Operation name, e.g. Document delete\>

Same structure. State posted checks, balance restore, and dealer updates **from this path only**.

## Other related operations

Name files that exist but were not opened. Do not describe them as if traced.

## Must not

- Replace steps with “see OP-…” or “see execution-traces”
- Invent steps for unopened methods
- Re-copy full domain table catalogs (→ `DOMAIN.md`)
