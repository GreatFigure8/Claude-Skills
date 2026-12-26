# GET queries

Paths are under `/ic/api/integration/v1` unless shown in full. A project-scoped list takes the same
`q` keys as its global twin but not `expand` or `return`.

## q grammar

| Want | Write |
|---|---|
| Exact | `{name:'My Connection'}` |
| Contains, any case | `{name:/oracle/}` |
| Both conditions | `{name:/RN/, status:'CONFIGURED'}` |
| Several words in a tracking value or error text | `{primaryValue:'"PO 1001"'}` (double quotes inside single) |
| Exact tracking value | `{primaryValue:'[PO-1001]'}` (square brackets inside single quotes) |
| Time window | `{timewindow:'6h'}` |
| Date range, **UTC** | `{startdate:'2026-01-05 00:00:00', enddate:'2026-01-06 00:00:00'}` |

- All values are quoted strings, including numbers and booleans: `recoverable:'true'`.
- There is no OR, negation, or comparison. Make separate calls, or filter a narrow result locally.
- `timewindow`: `1h` (default), `6h`, `1d`, `2d`, `3d`, `RETENTIONPERIOD`. Logs also take `8d`, `32d`.
  MCP monitoring also takes `7d`, `8d`, `32d`. Date ranges can span up to 32 days.
- Use a window or dates, not both. Oracle states this for MCP monitoring; treat it as general.
- A tracking value containing an underscore only matches on the whole word: search `test_instance`,
  not `instance`.
- `code` is the integration code without version. Put the version in `version`.

## Design-time lists

| GET | `q` keys | `orderBy` | `expand` |
|---|---|---|---|
| `connections` | name, status (`CONFIGURED`, `INPROGRESS`), role (`SOURCE`, `TARGET`, `SOURCE_AND_TARGET`) | name, time, type | adapter |
| `integrations` | name, status (`ACTIVATED`, `CONFIGURED`, `INPROGRESS`, `FAILEDACTIVATION`), type (`PREBUILT`, `CUSTOM`, `DEVELOPED`), style | name, time | connection, connection.adapter |
| `lookups` | name, status (`CONFIGURED`, `LOCKED`) | name | adapter |
| `libraries` | name (contains only), type (`preinstalled`, `private`) | name, time | – |
| `packages` | name, type (`PREBUILT`, `DEVELOPED`) | – | – |
| `projects` | name, type (`ACCELERATOR`, `DEVELOPED`) | name, time | – |
| `certificates` | name, status, type (`DIGITALSIGNATURE`, `PGP`, `SAML`, `SIGNKEY`, `X509`) | name, expiry (latest first), expiry:asc | undocumented value |
| `eventTypes` | name, code | name, time | – |

`style`: `freeform_mapmydata` = application-driven, `freeform_scheduled` = scheduled,
`template_mapmydata` = basic routing, `template_subscribetooic`, `template_publishtooic`.
Role in the console: SOURCE = trigger, TARGET = invoke. `INPROGRESS` shows there as Draft.

Expiring certificates first: `certificates?orderBy=expiry:asc`.

## Monitoring

| GET | `q` keys | Other parameters |
|---|---|---|
| `monitoring/instances` | window; code, version, projectCode, status (`COMPLETED`, `FAILED`, `ABORTED`), integration-style (`appdriven`, `scheduled`), minDuration, maxDuration (ms), id, instanceId, parentInstanceId, requestId, runId, jobid, includePurged (`yes`, `no`, `onlyPurged`), tracking keys | `return`, `fields` (id, runId, all), `groupBy` (integration), `orderBy` (lastupdateddate, creationdate, executiontime) |
| `monitoring/errors` | window; code, version, projectCode, connectionCode, integration-style, id, instanceId, recoverable, includePurged, errorMessage, errorDetails, tracking keys, **orderBy** | `return=minimal`, `groupBy` (messages, integration, connection), `expand` (integration, connection) |
| `monitoring/errors/recoveryJobs` | window; primaryValue (full or partial job ID) | `expand` |
| `monitoring/integrations` | window; status (default `ACTIVATED`; `ALL`), name, style | `orderBy` (name, time) |
| `monitoring/integrations/{id}` | timewindow | |
| `monitoring/history` | window | `frequency` (hourly = 24h, daily = 30 days) |
| `monitoring/futureruns` | startdate, enddate, code, version, projectCode | `returnAll` (false = daily counts), `timezone` |
| `monitoring/auditRecords` | code, version, timewindow, type, distinct, **limit** (default 15) | `offset`, `limit` |
| `monitoring/agentgroups` | name | `orderBy` (name, time) |
| `monitoring/logs/{id}` | window | returns a zip; IDs seen in the docs: `icsdiagnosticlog`, `icsflowlog`, `icsauditlog`, `fsauditlog` |
| `monitoring/mcp/instances` | window; id, instanceId, status (`RECEIVED`, `FAULTED`, `DISALLOWED_BY_MCP_GATEWAY_POLICY`, `COMPLETED`) | `projectId`, `orderBy`, `sortOrder`, `limit` (default 100, max 500) |

Tracking keys: `primaryValue`, `secondaryValue`, `tertiaryValue`, matched against `primaryName`,
`secondaryName`, `tertiaryName` if given. `businessIDValue` searches all three values at once.
`secondaryValue` searches both secondary and tertiary, so add `secondaryName` to pin it.

Traps:
- For errors, sorting is a **key inside `q`** (`{orderBy:'creationdate'}`), not a URL parameter.
- Audit `type` uses internal names: `ICS_ProjectV2` = integrations, `ICS_AppInstance` = connections,
  `ICS_DVM` = lookups, plus `ICS_AgentDefinition`, `ICS_AgentInstance`, `ICS_Schedule`,
  `API_LIBRARY`, `ICS_PACKAGE`. (The first three meanings are read from the names.)
- Instance `status` in responses is wider than the filter allows: `IN_PROGRESS`, `SCHEDULE_WAITING`,
  `QUEUED`, `PAUSED`, `BLOCKED`, `RESUBMITTED` and others. To find running instances, drop the status
  filter and select locally.

### return levels for instances

| Value | You get |
|---|---|
| `metadataminimal` | IDs, version, status. Fastest. No integration or project name |
| `metadata` | the same plus integration and project name |
| `minimal` | instance data without names; `integrationName` and `projectFound` are defaults, ignore them |
| `summary` | default; only the primary tracking variable |

A single instance or error (`/{id}`) takes only `return=minimal`.

### Drilling into one instance

1. `monitoring/instances/{id}?return=minimal`
2. `monitoring/instances/{id}/activityStreamDetails` (the plain `/activityStream` is deprecated)
3. Payloads over 32 KB come back as a key: `activityStreamDetails/{key}`, e.g. `tracking-data/debug/X5Yd…`

## Paging

| Family | Send | Continue with |
|---|---|---|
| Integration, project, B2B monitoring | `offset`, `limit` | `hasMore`, `totalResults` |
| Event types | `limit`, header `next-page-token` | response header `nextpagetoken` |
| RPA | `limit` (default 100), `page` | response header `opc-next-page`; stop when absent |
| B2B partners, documents, schemas, agreements | nothing | the whole list comes back; filter locally |

Offset paging over live monitoring data shifts as new rows arrive. For a complete extract, fix
`startdate` and `enddate` in the past and dedupe on instance ID.

Monitoring responses add `totalRecordsCount` beside `totalResults` and `timeWindow` echoing the window used.

## RPA lists

`GET /rpa/v1/flows?projectId=P&sortBy=TIME_CREATED&sortOrder=DESC&limit=100`

- `projectId` is required on nearly every list. `displayName` and `lifecycleState` are exact-match parameters.
- `q` is different here: a plain string, or real JSON
  `{"operator":"AND","criteria":[{"name":"example"},{"version":"1.0"}]}`.
- `sortBy`: `TIME_CREATED` (default, descending) or `DISPLAY_NAME`.

## B2B monitoring

`GET /ic/api/b2b/v1/monitoring/businessmessages` and `/wiremessages`; both take window, direction
(`INBOUND`, `OUTBOUND`), id, status, instanceId, errorcode, tradingpartnerid, messagetype,
userdefinedid, parentmessageid.

- Business only: documenttype, documentstandard, documentversion, identifiervalue,
  interchangecontrolnumber, groupcontrolnumber, transactioncontrolnumber. messagetype `MSG` or `FA`.
- Wire only: transportprotocol (`AS2`, `FTP`). messagetype `WIRE` or `MDN`.
- `/payload` truncates at 500 KB; use `/payload/download` for the full file.
- Tracking is written asynchronously, so a fresh message can be missing or incomplete. Retry with a delay.
