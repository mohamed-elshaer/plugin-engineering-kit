# ERP checklists (§21.12)

<!-- kit:mohamed-senior-engineering-kit -->

Part of the ERP domain pack. These are Pass 1 rows of reference.md §21.12 when the pack is active.

#### Standard sales create+delete checklist (block Pass 2)

When standard sales create/delete exist in evidence, do **not** start POS/restaurant/sales-returns/concrete until each row is Body-traced or `Not opened`:

1. Discount **equation** + user max-discount gate + named errors.  
2. Credit-sale permission gate; **NoOpenSafeFound** (or equivalent) when present.  
3. **Full** `ValidateBalance` (or equivalent) branch order — earlier branches before empty-`if` / components paths; never collapse to one outcome; caller checks vs discards (cite line).  
4. `GetItem` (or equivalent) bugs when opened.  
5. Line cost freeze: name the cost procedure/helper opened (e.g. last-cost-by-date) + how the edit screen reads that cost.  
6. History-line / immediate-update flag gating.  
7. Effect contract: open `UpdateItemBalance` (or equivalent) **body** — state in-request `ItemStores` write vs schedule-only vs both, from **this** tree only; dealer / GL for create **and** delete.  
8. After-save: QR job schedule, ZATCA flags, source consumed-quantity update, agent/visit hooks.  
9. Delete: posted guard; delete stock override; dealer job on delete.  
10. Document-type card at top of Sales WORKFLOWS.

#### Purchase + inventory-beyond-stocktaking (block Pass 2)

When handlers exist in evidence, each is its own Pass 1 backlog item with create (and edit/delete when present) Body-traced or `Not opened` — **do not** leave these unopened while writing Pass 2 sales siblings:

1. Purchase create/**edit**/delete: positive sign + flag + in-request update + posting (result checked/discarded); expenses; serials; `ValidateReferenceNumber` (or equivalent); tax; secure source; cost helpers (`UpdateItemCostPrice` / PerfectlyMade variant when present); edit blocked when an add-order (or equivalent) exists.  
2. Purchase **return**.  
3. Purchase **order** (+ payment-on-PO when present).  
4. Inventory **add** order / **issue** order.  
5. **Scrap** settlement.  
6. Warehouse **transfer**.  
7. Stocktaking close: balance equation when opened (e.g. opening + SUM); each save/post boundary.  
8. Shared inventory create/edit base path: document as its own steps when overrides call into it — do not only describe one subtype.

#### Finance checklist (create is not enough)

When present in evidence:

1. Bank/safe/payment-method / income/expense/transfer / journal create+delete (already common).  
2. **Edit** paths: collection, payment, allowance, income, expense, transfer — including attachment notes that do **not** revert when opened.  
3. Income/expense **line items** + automatic account creation when present.  
4. `HandleSourceTransactionId` (or equivalent) **body** (e.g. clears posted voucher id without deleting the line).  
5. Posting/unpost: whether the procedure inserts the voucher; periodic stocktaking clearing of add/issue/transfer/scrap flags when present.  
6. Dealer balance: assign vs sum when both patterns appear.  
7. Cost centers + account groups; customer/supplier allowance movements; transfers/settlements.
