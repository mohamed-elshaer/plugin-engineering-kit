# \<ModuleName\> API and screens

<!-- kit:mohamed-senior-engineering-kit -->

Copy to `Documentation/Modules/<ModuleName>/API_AND_UI.md`.

## Coverage

Say which controller actions and Vue URL searches were done. Handler behavior for traced ops lives in `WORKFLOWS.md`.

## Primary operations

For every investigated path that has a UI, fill **all** of: Vue file/route, permission name, controller action. Route string alone fails the screen-map rule (§21.5 item 27).

| HTTP | Route | Controller action | Permission | Vue (if found) | Behavior |
| --- | --- | --- | --- | --- | --- |
| | | | | | → `WORKFLOWS.md` §… |

## Other routes (listed, handlers not opened)

| Route attribute / path | Controller | Notes |
| --- | --- | --- |
| | | Not opened |

## Must not

- Stock / posting / balance step narratives (→ `WORKFLOWS.md`)
- Inventing permissions or screens without evidence — use `screen not found` / `[UNKNOWN]`
- Shipping a module pack with only login or capabilities while admin/stream/other families exist in evidence without `Not opened` rows
