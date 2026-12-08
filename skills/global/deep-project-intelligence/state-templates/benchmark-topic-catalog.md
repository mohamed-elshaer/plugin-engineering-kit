# Benchmark topic catalog (Pass 1)

<!-- kit:mohamed-senior-engineering-kit -->

**Purpose:** one complete Pass 1 topic set for ERP-like Plugin trees. When a matching handler, route, config key, or project exists in **this** repository’s evidence, the topic is a Pass 1 backlog row until Body-traced or explicitly `Not opened` with search.

**Rules**

- Do **not** wait for an external gap report to discover these topics. Seed the backlog from this catalog × evidence in one pass.
- Prefer **this tree’s** opened code over any prior documentation when they disagree.
- Never copy foreign-tree helper names that are absent here.
- Pass 2 sales siblings (POS, restaurant, sales-return, concrete, …) do **not** clear missing Pass 1 rows below.
- Proof report Topic coverage uses these rows as the denominator for topics present in evidence.

---

## Root / system maps

1. Solution map: host references; projects **outside** main `.sln`; duplicate project refs; Framework-era reporting hosts; missing test projects when verified absent.  
2. ConnectionStrings **key names** only (e.g. Application, second-product, Administration, Hangfire, SignalR, AuditTrail — exact names from opened config).  
3. Second product/host path that selects a different database.  
4. Facade `Register*` **order**; which business modules have **no** Register* (e.g. Purchase/Mobile when absent).  
5. Startup: CORS, SignalR/backplane, HttpClients, hosted tasks.  
6. Frontend stack: state library, HTTP client, router **mode**, UI kit, form validation, i18n/locale files; entry + screen→endpoint samples.  
7. Database projects map + procedure inventory (counts/paths); which business ops live in SQL vs C#.  
8. Posting helpers: duplicate copies of the same posting query (e.g. two `GetTransactionsForPosting`); dynamic SQL on posting path.  
9. Jobs surface (Hangfire or equivalent) as registered — bodies only when scheduled from an investigated op.  
10. Cross-module create flows for standard sales and purchase (or `Not opened`).

---

## Sales (standard invoice)

11. Create: discount **equation** + user max-discount + named errors.  
12. Create: credit-sale permission; **NoOpenSafeFound** / receive-safe rules; Result checked vs discarded.  
13. Create: full `ValidateBalance` branch order (including PerfectlyMade / empty components → item balance **before** empty-`if` / components balance); caller discard cite.  
14. Create: `GetItem` (or equivalent) shadowing / outer-instance bugs when opened.  
15. Create: line cost freeze — name cost helper/SP; how edit **screen** reads cost.  
16. Create: history-line / `ImmediatelyUpdateItemBalanceOnSales` (or equivalent) gating.  
17. Create: open `UpdateItemBalance` **body** — in-request `ItemStores` write and/or schedule-only (this tree only); dealer job; restaurant/perfectly-made side paths when present.  
18. Create after-save: source consumed qty; QR job schedule; auto-posting job; agent/visit; try/catch still returns id.  
19. Delete: posted guard; stock restore vs no-op override; dealer job on delete.  
20. Document-type card + Effect contract for standard sales.  
21. Other item-transaction types: each family Body-traced **or** listed `Not opened` (do not narrate from sales).

---

## Purchase

22. Create: positive sign, flags, taxes/net, reference validation, safe/NoOpenSafeFound, history, in-request balance update, posting (result checked/discarded), dealer supplier job, source consumed.  
23. Create: expenses, serials, secure source, cost helpers (`UpdateItemCostPrice` / PerfectlyMade variant when present).  
24. Edit: blocked when add-order (or equivalent) exists; other edit gates opened.  
25. Delete: posted guard behavior for this type.  
26. Purchase **return** (create/delete as present).  
27. Purchase **order** (+ PO payment when present).

---

## Inventory (beyond stocktaking)

28. Shared create path (base handler steps).  
29. Shared edit path.  
30. Shared delete path.  
31. Addition / add order.  
32. Exchange / issue order.  
33. Damage / scrap settlement.  
34. Storage / warehouse **transfer**.  
35. Stocktaking create + **close** (each save/post boundary; shortage/overflow).  
36. Balance calculation equation when opened (e.g. OpeningBalance + SUM history).  
37. Dealer balance path (assign vs sum when both appear); facade **and** job/`Execute`.

---

## Accounts / GL

38. Post: `GetTransactionsForPosting` (or equivalent) does **not** insert voucher; flag clearing for periodic stocktaking; posted-flag update.  
39. Unpost.  
40. Manual voucher create + delete.  
41. Chart of accounts create (validator Result checked/discarded) + delete.  
42. Cost centers; account groups; edit voucher/account when present — else `Not opened`.

---

## Financial

43. Collection create (+ allocation, location/visit, safe, auto-post, dealer job).  
44. Payment create (same family as needed).  
45. Collection/payment **edit** and **delete** (posted guard; attachment non-revert when opened).  
46. Discount (customer/supplier) create, edit, delete.  
47. Expense / income / transfer create + delete.  
48. Expense/income/transfer **edit**.  
49. Income/expense **line items** + automatic account creation.  
50. Master data: bank, safe, payment method create/delete (and edit when present).  
51. Purchase-order payment.  
52. `HandleSourceTransactionId` (or equivalent) **body** (e.g. clears PostedVoucherId without deleting line).  
53. Cost centers / account groups if owned here; allowance movements; settlements/transfers already covered above.

---

## Organization / identity

54. Authenticate / login (`Users` auth) — not password-change alone.  
55. Change password **steps**.  
56. Create / edit / delete **branch** (logo, scrap accounts, agent, extra tax, `ValidateManualVouchers` when present).  
57. Create / edit / delete **user**.  
58. Company edit.  
59. Favorites.  
60. Support **tickets**.  
61. Closed / locked **period** enforcement.  
62. Fiscal-year **validation** (rules, not lookup-only).  
63. Licensing / GL-status flag.

---

## Mobile

64. Item-transaction create — full **type table**.  
65. Item-transaction **edit** (including named editing-sales-not-available errors).  
66. Item-transaction **delete** (including return-purchase → delete PO when opened).  
67. Bulk invoices.  
68. Collections / payments / customers / branch flags (e.g. SetDisplayCustomerBalance).

---

## AI

69. Stream endpoint + **SSE** shape (`data:` / `[DONE]`).  
70. `SendStream` / turn path: admission/busy limits, timeout clamp, history authority.  
71. Tool loop (round limit, complete-chat rules).  
72. Sales-summary tool **body** + DB proc name when opened.  
73. Chat **monitor**.  
74. Provider client: retry / fallback models.  
75. Capabilities shortcut vs full stream.

---

## Explicitly Pass 2 (only after Pass 1 catalog rows that exist in evidence are done)

- POS, restaurant, sales return, concrete sales/delivery, quotations, sales orders, contracts, reservations, under-review.  
- Safe open/close as standalone ops.  
- ZATCA / QR job **Execute** bodies.  
- Offline queue / sync integrations (e.g. SnaPos) bodies.  
- Manufacturing delete and other families not in the Pass 1 list above.

Pass 2 prose written while any Pass 1 catalog row that exists in evidence is still empty ⇒ **failed** run.
