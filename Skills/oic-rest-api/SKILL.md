---
name: oic-rest-api
description: Build correct, efficient requests for the Oracle Integration 3 (OIC) Developer REST APIs — JSON bodies for POST, PUT, PATCH and X-HTTP-Method-Override, DELETE preconditions, and q-filter GET queries — across all 395 operations. Covers how the entities relate (connections, integrations, schedules, lookups, libraries, packages, projects, deployments, instances, errors, recovery jobs, AI agents, MCP gateways, B2B partners, RPA flows), the IDs that join them, paging, and where Oracle's docs are wrong. Use whenever calling, scripting or debugging /ic/api/integration/v1, /ic/api/b2b/v1, /ic/api/common/v1 or /rpa/v1 — activating or deactivating integrations, updating connections, running or scheduling integrations, monitoring instances, resubmitting errors, importing or exporting .iar/.par/.car, deploying projects, managing lookups — or when the user mentions an OIC REST API, OIC curl, OIC Postman or OIC CI/CD. Not for designing flows inside the OIC canvas (oic-integration-build) or Fusion Applications REST.
---

# Oracle Integration 3 REST API

Three things break most OIC requests: a composite ID that isn't encoded, a body in the casing the
schema pages print, and an update sent without the override header. Get those right, then use the
entity map to make one call where a naive client makes hundreds.

## Workflow

1. **Find the operation.** Don't guess paths; several obvious ones don't exist (see Gaps).
2. **Read its fields.** `show` prints the query parameters, headers, and every writable body field.
3. **Write the smallest request that does the job.** Omit server-set fields.
4. **Check it** before giving it to the user or sending it.

```bash
python scripts/oic_api.py find lookup clone
python scripts/oic_api.py show POST "lookups/{name}/clone"
python scripts/oic_api.py check GET "monitoring/instances?return=minimal&limit=50" -q "{timewindow:'6h', status:'FAILED'}"
python scripts/oic_api.py check POST "integrations/HELLO|01.00.0000" -H X-HTTP-Method-Override:PATCH -b body.json
```

The script is offline and sends nothing. Without Python, grep `references/endpoints.jsonl`: one line
per operation (`{"op":"POST /ic/...`) and one per body schema (`{"schema":"LookupCreateRs"...`);
`*` marks required.

| Load this | For |
|---|---|
| `references/queries.md` | any GET: `q` keys per endpoint, `orderBy`, `expand`, `return`, paging |
| `references/bodies.md` | connections, integrations, schedules, lookups, libraries, certificates, packages, events, errors, clone instance |
| `references/projects-ai-mcp.md` | projects, deployments, ACLs, Git, AI agents, knowledge bases, MCP gateways |
| `references/b2b-rpa.md` | trading partners, agreements, EDI schemas; robots, environments, flows |

## Request anatomy

```
https://design.integration.<region>.ocp.oraclecloud.com/ic/api/integration/v1/<resource>?integrationInstance=<name>
```

- **Host.** Prefer the design-time host for API-only clients. The runtime/service-console host also
  works and drops `integrationInstance`, but it redirects, so curl needs `--location-trusted` or the
  token is lost. (One Oracle page says `-l`; that flag does something else.) **RPA** uses its own
  runtime host, `https://<instance>.rpa.integration.<region>.ocp.oraclecloud.com/rpa/v1/...`.
- **`integrationInstance`** goes on every design-time call. A few operations (project schedules,
  future runs, logs, replay, clone instance, B2B) leave it off their parameter list; Oracle's
  own examples for several of those still send it, so send it.
- **Auth** is OAuth only. Scope ending `/ic/api/` covers these APIs; `urn:opc:resource:consumer::all`
  also covers calling integration endpoints. Tokens last `expires_in` seconds (3600 in Oracle's
  example): reuse one, don't fetch per call. ServiceUser is the minimum role; creating or importing
  needs ServiceDeveloper; CORS calls need an administrator. Take tokens from the environment, never
  inline.

### IDs

| Resource | Path ID | Encoded example |
|---|---|---|
| Integration, library, AI agent, pattern, template | `CODE\|VERSION` | `HELLO_WORLD%7C01.02.0000` |
| Event type | `CODE\|REVISION` to read, clone, update; **`CODE` alone to delete**, which removes every revision | `ORDER_EVT%7C1` |
| Certificate | `installedType\|type\|category\|name` | `USER%7CPGP%7CPUBLIC%7CMYCERT` |
| Connection, project, deployment, AI tool | code | `REST_SAMPLE` |
| MCP gateway, MCP policy | code, version optional | `MY_GATEWAY` |
| Lookup, package | **name** | `CountryLookup` |
| Instance | opaque string | `hpTwuRitEe2sHXnqDAJVyQ` |

Encode `|` as `%7C` in **paths**. In a **JSON body** it stays a literal `|`
(`["TEST_INT|01.00.0000"]`). Versions are always `NN.NN.NNNN`. Instance IDs are strings; the
integers in Oracle's older examples are legacy.

### Body rules

1. **Send camelCase.** Oracle's schema pages print kebab-case for 176 schemas
   (`connection-properties`, `flow-code`). That is a generator artifact: every JSON key in every
   worked example is camelCase (`connectionProperties`, `flowCode`). Irregular ones in responses:
   `lockedDVMFlag`, `endPointURI`, `proxyWSDL`.
2. **Updates are usually `POST` + `X-HTTP-Method-Override: PATCH`**, not PATCH. That covers
   connections, integrations, packages, certificates, project deployments, and all MCP resources.
   Send only the fields that change.
3. **`PUT` replaces the whole thing**: lookups, schedules, project ACLs, CORS domains, B2B resources,
   RPA resources. GET first, edit, PUT back; a partial PUT can drop rows or members.
4. **Real `PATCH` exists for one thing**: `integrations/{id}/schedule/parameters` (and its project twin).
5. **`DELETE` never takes a body** on any of the 45 operations. Bulk deletes are POSTs.
6. **Imports are multipart**, never JSON: `-F file=@x.iar -F type=application/octet-stream`.
   `POST .../archive` adds (409 if present); `PUT .../archive` replaces (404 if absent).
7. **Strip server-set fields** when turning a GET into a PUT: `links`, `created*`, `lastUpdated*`,
   `locked*`, `usage*`, `percentageComplete`. `check` flags them.

**Wrapped bodies.** B2B and CORS schema pages nest the body under a Java parameter name
(`{"transportRs":{...}}`, `{"documentUi":{...}}`). Oracle's CORS description shows the same payload
unwrapped, and sibling B2B operations document the same type unwrapped, so send it **unwrapped**.
This is inferred from the docs, not tested on an instance: say so to the user, and if the response is
a 400 about missing data, retry once with the wrapper.

### q filter

`q` is a filter literal, not JSON: `{name: /RN/, status: 'CONFIGURED'}`. Single-quoted value = exact,
`/.../` = contains, case-insensitive. Keys combine with AND. Always URL-encode it:

```bash
curl -G "$OIC/ic/api/integration/v1/connections" -H "Authorization: Bearer $TOKEN" \
  -d integrationInstance="$INST" -d limit=50 -d orderBy=name \
  --data-urlencode "q={name: /RN/, status: 'CONFIGURED'}"
```

Keys differ by endpoint and casing is inconsistent: `startdate`, `jobid` but `runId`, `requestId`.
Look them up in `references/queries.md`.

## How the entities fit together

```
Service instance
├─ Global scope                                  ├─ Project (code) ── acl, deployments (named version sets)
│   Connection ─(agentGroupId)→ Agent group      │   its own connections, integrations, lookups, libraries
│       ↑ used by                                │   AI:  Agent → Pattern, Tools, Templates
│   Integration CODE|VERSION → lookups,          │        Tool  → integration or connection
│       libraries, certificates                  │   MCP: Gateway → Servers (connections)
│   Schedule: 1 per scheduled integration        │                → Security / Business policies
│   Package = group of integrations              │   B2B resources, RPA flows
│   Event type ← publishers, subscribers         │
└─ Runtime (monitoring spans both scopes; filter with projectCode)
    Integration ─runs→ Instance ─fails→ Error ─resubmit→ Recovery job ─→ new Instances
                          └→ Activity stream → large payload (> 32 KB)
```

**Scope is part of identity.** The same code can exist globally and in a project, on different paths:
`/integrations/{id}` vs `/projects/{projectId}/integrations/{id}`. A 404 on something visible in the
console usually means the wrong scope. Most bodies are identical in both.

**Join keys**

| From | To |
|---|---|
| integration `dependencies.connections[].id` | `connections/{id}` |
| `lookups/{name}/usage` → `integrationUsage[].code` + `version` | `integrations/{code%7Cversion}` |
| instance `integrationId` + `integrationVersion` | `integrations/{id}`, or `code` + `version` in `q` |
| run-now, or a request | instances with `q={requestId:'…'}` or `{runId:'…'}` (scheduled only) |
| parent instance | children with `q={parentInstanceId:'…'}` |
| resubmit response `recoveryJobId` | `errors/recoveryJobs/{id}`; instances with `q={jobid:'…'}` |
| B2B message `instanceId` | `monitoring/instances/{id}` |

**State order.** Connection `INPROGRESS` (draft) → `CONFIGURED`. Integration `INPROGRESS` →
`CONFIGURED` → `ACTIVATION_INPROGRESS` → `ACTIVATED` or `FAILEDACTIVATION`.
Go up in dependency order: connections (update, test) → lookups, libraries, certificates →
integrations → schedules. Come down in reverse:

| To delete | First |
|---|---|
| Integration (423 while active or locked) | deactivate; if scheduled, stop the schedule |
| Connection, lookup, library | remove the integrations using it; check lookup `/usage` |
| Package (412) | deactivate its integrations; `DEVELOPED` packages can't be deleted this way |
| Project (412) | deactivate every integration in it, clear locks |
| MCP server or policy (412) | detach from configured or active gateways |
| B2B schema → document → agreement (409) | delete in the opposite order of that chain |

**Versions.** Activating `X|01.00.0001` automatically deactivates `X|01.00.0000`. Activating
`X|02.00.0000` leaves both live. Deactivation loses unprocessed pending requests.

## Being efficient

1. **Filter on the server.** `q` + `limit` beats listing and filtering locally. Fetch by ID when you have it.
2. **Trim the payload.** Instances: `return=metadataminimal` (fastest) or `minimal`; errors:
   `return=minimal`; only need IDs: `fields=id`. Minimal modes return *default*, not real, values for
   integration name and project flags, so don't display those.
3. **Keep the window tight.** Monitoring defaults to the last **1h**. An empty result often means the
   window, not the absence of data. Oracle advises the narrowest window that fits; the maximum is 32 days.
4. **Don't page instances to count them.** `monitoring/integrations` returns received, succeeded,
   errored and aborted counts per integration; `errors?groupBy=integration` ranks failures;
   `monitoring/history?frequency=daily` gives trends; `monitoring/integrations/messages/summary` gives totals.
5. **Avoid N+1.** `integrations?expand=connection.adapter` and `packages/{name}?includeDependencies=true`
   return dependencies in one call. Project-scoped lists have no `expand`; there, GET each integration
   you actually need.
6. **Use bulk operations.** `errors/resubmit` and `errors/discard` take `ids[]`;
   `integrations/reactivate?connectionCode=X` takes a list; a project deployment exports everything as one `.car`.
7. **Go async, then poll the small endpoint.** Activate with `enableAsyncActivationMode=true`, then poll
   `/activationStatus` (one field) with backoff, not the full integration. On `FAILEDACTIVATION`, read
   `/activationErrors`. Schedule actions take `async=true` and return a `Location` to poll.
8. **Page until `hasMore` is false** (fall back to `offset >= totalResults`), advancing `offset` by the
   number of items received. Set `limit` explicitly; Oracle documents no default or maximum for most lists.
   Event types and RPA page by token instead (see `queries.md`).

## Common jobs

`I` = `/ic/api/integration/v1`. For a project, insert `/projects/{projectId}` after it.

**Activate, wait, diagnose**
```
POST I/integrations/{id}?enableAsyncActivationMode=true    X-HTTP-Method-Override: PATCH
     {"status":"ACTIVATED"}
GET  I/integrations/{id}/activationStatus     → {"activationStatus":"ACTIVATION_INPROGRESS"}
GET  I/integrations/{id}/activationErrors     → shortSummaryMessage, errorMessage
```
Deactivate a scheduled integration in one call:
`{"status":"CONFIGURED","stopScheduleForDeactivation":"true"}`

**Point a connection at a new environment**
```
GET  I/connections/{id}      read real propertyName values; they vary by adapter
POST I/connections/{id}      X-HTTP-Method-Override: PATCH
     {"connectionProperties":[{"propertyName":"targetWSDLURL","propertyValue":"https://…"}],
      "securityProperties":[{"propertyName":"username","propertyValue":"…"},
                            {"propertyName":"password","propertyValue":"…"}]}
POST I/connections/{id}/test 200 means CONFIGURED
```

**Run a scheduled integration now with parameters**
```
POST I/integrations/{id}/schedule/jobs
     {"action":"NOW","parameters":[{"name":"p_from_date","value":"2026-01-01"}]}
```

**Triage and resubmit failures**
```
GET  I/monitoring/errors?groupBy=integration                q={timewindow:'1d'}
GET  I/monitoring/errors?return=minimal&limit=50            q={timewindow:'1d', code:'ORDERS', recoverable:'true'}
POST I/monitoring/errors/resubmit                           {"ids":["…","…"]}     → 202, recoveryJobId
GET  I/monitoring/errors/recoveryJobs/{recoveryJobId}       totalCount, recoveredCount, inProgressCount, failedCount
```
Read `invalidIds`, `nonRecoverableIds` and `resubmittedFailedInstances` in the 202: partial failure is normal.

**Promote dev → test**: projects: `POST I/projects/{id}/archive` with `{"label":"<deployment code>", …}`,
then `POST I/projects/archive` on the target. Global: `GET I/packages/{name}/archive`, then `POST`
(new) or `PUT` (existing, integrations deactivated) `I/packages/archive`. Then set connection
credentials, test, activate.

## Before sending a write

Activation changes, resubmits, replays, aborts, schedule stop (cancels current runs), connection
updates and deletes act on live integrations. Show the user the exact method, URL, headers and body
with secrets as placeholders, and name the instance it targets. Get a yes before running it against
anything but a clearly named dev instance. Never retry a resubmit, replay, or run-now POST after a
timeout without checking whether the first one landed; it can process the same business data twice.

## Status codes with an OIC-specific meaning

| Code | Read it as |
|---|---|
| 400 | `q` syntax, kebab-case body, or a missing override header |
| 401 / 403 | token scope or expiry / missing role |
| 404 | wrong scope, unencoded `\|`, or `PUT` import of something not there yet |
| 409 | already exists, a schedule already exists, or (connection test) not configured |
| 412 | wrong state: already active, not replayable, dependents still active |
| 423 | locked by another user, or still active |
| 202 | accepted only; poll the `Location` or job ID |

## Gaps and documentation errors

**Not available:** creating a connection (import it, then update), creating an integration from
scratch (import, clone or copy), exporting or `PUT`-importing a single integration inside a project
(export the project instead), creating an AI tool, updating an AI agent. Oracle's October 2023 release note
mentions B2B message resubmit, but no such operation is published.

**Don't copy these from Oracle's examples:**
- `-d @update.json -d 'enableAsyncActivationMode=true'`: curl joins both into the body and breaks the
  JSON. Put the flag in the URL.
- `-X GET -d "expand=…"` without `-G` sends a body, not a query.
- `connectionProperties` as an object: it's an array.
- The lookup example has a trailing comma, the replay example is unquoted JavaScript, the package
  example has doubled braces.
- Activation's `status` is missing from the documented schema, but it is the field to send.

Source: Oracle's OpenAPI file, version in line 1 of `references/endpoints.jsonl`. Refresh with
`python scripts/build_digest.py`. Built from documentation, not a live instance: when behaviour
differs, trust the instance and tell the user.
