---
name: transaction-integrity
description: Checks a write that moves money, stock or balances for duplicate submission, partial saves, ignored failures and concurrent updates. Use when saving, posting, editing, deleting or syncing invoices, vouchers, payments or stock, or when records are duplicated or totals do not match.
---

<!-- kit:mohamed-senior-engineering-kit -->

# Transaction integrity

Trace the write from the button to the last statement it runs. Open each step; do not judge from names.

| Question | What to look for |
| --- | --- |
| Sent twice? | Button or key repeat, client retry, offline resync. Is there a request key or unique constraint the server enforces? |
| Half saved? | Every write inside one transaction. A second save, posting or stock update outside it, or outside `try`. |
| Failure ignored? | A validation or result returned and not checked, a swallowed exception, a stray `;` after a condition. |
| Two users at once? | Read then write of a balance or quantity without a lock, row version or atomic update. |
| Reversed correctly? | Edit and delete undo every effect create made: stock, balances, safes, ledger. |
| Scoped? | Tenant and branch filtered on the server for each read and write. |

Report each as **finding**, **safe** or **not verified**, with `path:line`. Source alone does not prove a
failure happens at run time: give the test or query that would confirm it. Propose fixes; change code
only when asked.
