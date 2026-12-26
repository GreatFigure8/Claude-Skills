# OIC components

What each component does and where it bites. **Doc** facts come from Oracle's Oracle Integration 3 guides, read December 2026.
**Seen** facts come from building on a live instance. When they differ from what an instance does, trust the instance and say so.

Base for links: `https://docs.oracle.com/en/cloud/paas/application-integration/`. Each guide's `toc.htm` lists its pages.

## Contents
Assign · Switch · For Each · While and Parallel · Scope and faults · Logger and tracing · Maps · REST adapter · ERP Cloud adapter ·
Business identifiers · Schedule · Lookups · Limits

## Assign: library `assign`
- Doc: scalar variables only, stored as text. Complex types need Stitch.
- Doc: a variable created inside a scope or loop isn't visible outside. Create it above and change it inside.
- Seen: `''` and a bare `0` are refused as values.
- `integrations-user/assign-values-scalar-variables-assign-action.html`

## Switch: library `switch`
- Doc: takes the **first** route that is true and ignores the rest, so put the narrowest condition first. Otherwise runs when none is.
- Doc: a condition must give true or false. XPath 2.0 functions work. Switches can be nested.
- Seen: an empty route is refused. For "do this or nothing", use one route and no otherwise.
- Seen: compare numbers with `number(...)` on both sides, and keep flags as the texts `'true'` and `'false'`.
- `integrations-user/route-expressions-switch-actions-branches.html`

## For Each: library `each`
- Doc: runs over a repeating element. For a list inside a list, loop the parent first and nest a second loop.
- Seen: the source is a plain path, without filter, index or function. Put a Switch first in the loop to filter. Indexes work
  everywhere else, counted from 1.
- Seen: a loop has no index. To count (not tried with the library yet), change a variable that starts as text: assign `'1'` before the loop and
  `string(number($n) + 1)` at the end of the body.
- Doc: a stop action inside the loop ends the whole integration.
- Prefer one filtered call (`IN (...)`) over a call per entry. Before looping, ask whether `count()`, `sum()` or `string-join()` is enough.
- `integrations-user/loop-over-repeating-elements-each-action.html`

## While and Parallel: not in the library
- Doc: While stops at 5,000 iterations. Parallel has at most five branches, can't sit inside a loop, and has no fault
  handling per branch.
- `integrations-user/loop-over-actions-or-invoke-connections-while-condition-is-satisfied-while-action.html`
- `integrations-user/process-tasks-parallel-parallel-action.html`

## Scope and faults: library `scope`
- Doc: each scope has a default fault handler, and nested scopes have no depth limit. Invokes add named handlers. The library uses the default handler.
- Doc: calls through a connectivity agent never reach named handlers, only the default one.
- Seen: the fault object is `$<Scope>FaultObject` with `fault/errorCode`, `fault/reason` and `fault/details`. After the handler, the run goes on
  behind the scope.
- Seen: a 404, an ERP fault and a failed POST were all caught this way.
- A handled fault makes the run **succeed**. If the caller or operations must know, say it in the reply or a log.
- Doc: outside any scope, the global fault handler applies. It starts with a re-throw and doesn't answer the trigger. Re-throw Fault and Throw New Fault are
  not in the library.
- `integrations-user/manage-group-actions-scope-action.html`, `integrations-user/add-global-faults-orchestrated-integrations.html`

## Logger and tracing: library `log`
- Doc: a logger writes always, or only when tracing is Audit.
- In a schedule a logger is the only way to see a value, as there is no reply. Don't log personal data or secrets.
- Doc: tracing levels are Production (kept 32 days), Audit (adds payloads, kept 8 days) and Debug (all payloads, 24 hours, then back to
  Production). It can be changed while the integration is active.
- The library activates with **Audit**. Oracle advises against Audit and Debug in production.
- `integrations-user/log-payload-details-log-action.html`, `integrations-user/activate-integration.html`

## Maps: from `query`, `headers`, `pathValues`, `body` and `reply`
- The library writes XSLT in the mapper's **Code** view, presses Validate, saves, then opens the map again and compares it.
- Doc: editing XSLT in the mapper is supported. The mapper is XSLT **2.0 only**. The source, target and global parameter
  sections are read-only.
- Seen: Validate accepts a map with fields that don't exist. The designer names them only when the map is opened again.
- Seen: namespaces must be declared on the stylesheet element, or the designer doesn't find them.
- Doc: a map may run for 120 seconds.
- `mapper-user/edit-xslt-code-mapper.html`

## REST adapter: library `call`, and the REST trigger
- Doc: a JSON sample file may be at most 100 KB. Trim lists to one entry.
- Doc: query parameters are encoded automatically. Pass plain values.
- Doc: a trigger that receives too much answers 413.
- Seen: OIC doesn't check the path while designing. A wrong path fails only when it runs.
- Use the connection's relative path (`/fscmRestApi/...`), never a full address, so the integration can move between environments.
- `rest-adapter/rest-adapter-capabilities.html`, `rest-adapter/rest-adapter-restrctions.html` (spelled like that)

## ERP Cloud adapter: library `erp`
- Doc: three actions: "Query, Create, Update or Delete Information", "Import Bulk Data into Oracle ERP Cloud" and "Send Files to ERP Cloud". The library uses
  the first, browsing by **Services**.
- Seen: the wizard preselects the service's first operation, which can be one that writes. The library checks the summary page before
  finishing.
- Tried live: `ErpIntegrationService.getESSJobStatus`. Treat other operations as untried. For anything Fusion REST also offers, prefer `call`,
  because its answer has a sample that the checker can use.
- `erp-adapter/invoke-action-page.html`, `erp-adapter/invoke-operation-page.html`

## Business identifiers: `identifier`
- Doc: one to three, one of them primary, from the trigger's fields. At least one is needed to activate. The library sets the primary one.
- Choose what support will search for, such as an order or invoice number. It is visible in monitoring, so no personal data.
- `integrations-user/assign-business-identifiers-tracking-fields-messages.html`

## Schedule: trigger `schedule`
- Doc: up to five iCal rules joined with `&`, at least one minute apart. Set `BYMINUTE=0` for whole hours. Lookups can't be used.
- Doc: a scheduled integration has up to five parameters of at most 256 characters each. The library doesn't create any.
- The library saves the schedule and leaves it stopped.
- `integrations-user/define-integration-schedule.html`

## Lookups: not in the library
- Doc: `dvm:lookupValue('LOOKUP', 'sourceColumn', value, 'targetColumn', 'default')`. Changes take effect without activating again.
- `integrations-user/managing-lookups.html`

## Limits (Doc)

| | |
|---|---|
| Synchronous run | 5 minutes, then 502 |
| Scheduled or asynchronous run | 6 hours |
| JavaScript call | 15 seconds |
| Active integrations per instance | 800 |
| Integrations calling each other | 16 deep |

`oracle-integration-oci/component-integrations.html`. Payload limits depend on the adapter:
`oracle-integration-oci/component-adapters.html`. Check it before moving large files or lists.
