# Request bodies: integration, runtime and platform resources

Paths are under `/ic/api/integration/v1`. **[O]** = marked rows send `X-HTTP-Method-Override: PATCH`.
Project-scoped twins take the same body unless noted. `oic_api.py show` lists every accepted field.

## Contents
Connections · Integrations · Schedules · Lookups · Libraries · Certificates · Packages · Event types ·
Errors and instances · CORS · Clone instance

## Connections

`POST connections/{id}` **[O]** updates only `connectionProperties`, `securityProperties`,
`securityPolicy`, `agentGroupId`. Everything else is ignored.

```json
{
  "securityPolicy": "BASIC_AUTH",
  "connectionProperties": [{"propertyName": "connectionUrl", "propertyValue": "https://host/api"}],
  "securityProperties": [
    {"propertyName": "username", "propertyValue": "svc_oic"},
    {"propertyName": "password", "propertyValue": "<secret>"}
  ]
}
```

- Property names come from the adapter. GET the connection and copy them; don't assume `connectionUrl`.
- `propertyName` + `propertyValue` is enough. `propertyGroup` and `propertyType` are optional.
- Valid `securityPolicy` values depend on the adapter. Changing the policy changes which
  `securityProperties` apply, so send them together. `{"securityPolicy":"NONE"}` removes security.
- `POST connections/{id}/test` and `/metadata` (refresh adapter metadata) take no body. Metadata refresh
  isn't available in projects.
- WSDL or key files: `POST connections/{id}/attachments/{connPropName}` multipart, e.g. property
  `targetWSDLURL`. For a zip, add `?serviceWSDL=/path/inside/source.wsdl` to the URL.
- After a connection's metadata changes: `POST integrations/reactivate?connectionCode=MY_CONN` with a
  bare array `["INT_A|01.00.0000","INT_B|02.00.0000"]`.

## Integrations

| Operation | Body |
|---|---|
| Activate `POST integrations/{id}` **[O]** | `{"status":"ACTIVATED"}` |
| Deactivate **[O]** | `{"status":"CONFIGURED"}` |
| Stop schedule and deactivate **[O]** | `{"status":"CONFIGURED","stopScheduleForDeactivation":"true"}` |
| Set integration properties **[O]** (documented for projects) | `{"properties":[{"name":"batch_size","currentValue":"500"}]}` |
| `POST integrations/{id}/clone` | `{"code":"NEW_CODE","version":"01.00.0000","name":"New Name","description":"…"}` (first three required) |
| `POST projects/{projectId}/integrations/copy` | `{"projectCode":"SOURCE_PROJECT","integrations":[{"code":"INT","version":"01.00.0000"}]}` |

- URL flags on activate/deactivate: `enableAsyncActivationMode=true`, `deleteEventSubscriptionFlag=true`.
- In `copy`, the path project is the **target**. `"projectCode": null` copies a global integration. A
  source in another project must be marked globally available.
- `POST` / `PUT integrations/archive`: multipart `.iar`. Code and version can't change on import.
- Deactivate before modifying, replacing or deleting.

## Schedules

One schedule per scheduled integration, at `integrations/{id}/schedule`.

| Operation | Body |
|---|---|
| `POST` create (409 if it exists), `PUT` replace | below |
| `POST …/schedule/start` | optional run settings, or `{}` |
| `POST …/schedule/pause`, `/resume`, `/stop` | none |
| `POST …/schedule/jobs` run once now | `{"action":"NOW"}`, optional `parameters` |
| `PATCH …/schedule/parameters` (real PATCH) | `{"parameters":[{"name":"p_ledger","value":"US1"}]}` |

```json
{
  "name": "ORDERS_DAILY",
  "description": "Daily order pull",
  "scheduleTZ": "America/New_York",
  "icalExpression": "FREQ=DAILY;BYHOUR=6;BYMINUTE=0;BYSECOND=0;"
}
```

Oracle publishes the field list but **no example body and no allowed values** for `scheduleType` or
`frequency.frequencyType`. The fields are `name`, `description`, `scheduleTZ`, `startDate`, `endDate`,
`scheduleType`, `icalExpression`, and
`frequency {frequencyType, interval, daysOfWeek[], daysOfMonth[], weeksOfMonth[], monthsOfYear[]}`.
The block above is a draft built from that list. Before writing one, GET a schedule already set up in
the console the way you want and mirror its shape.

- Pause lets running jobs finish; **stop cancels them**.
- `async=true` returns 202 with a `Location`. `retry=true` unsticks a schedule in `STARTING`, `PAUSING`,
  `RESUMING` or `STOPPING`.
- Parameters are the integration's defined schedule parameters; read names and values from
  `GET integrations/{id}`. Values are strings. Updating them affects later runs; passing them to `/jobs`
  is for that run.
- After replacing or reactivating an integration, check the schedule is started.

## Lookups

`POST lookups` creates; `PUT lookups/{name}` replaces.

```json
{
  "name": "CountryLookup",
  "description": "ISO code to name",
  "columns": ["CountryCode", "CountryName"],
  "rows": [{"rowData": ["IN", "India"]}, {"rowData": ["CA", "Canada"]}]
}
```

- At least two columns. Each `rowData` has one string per column, in column order.
- There is no add-a-row call. GET, change `rows`, PUT the full set back. Confirm the GET response
  contains `rows` before you rely on it: Oracle's sample response shows only `rowCount`.
  If rows are missing, export the CSV (`/archive`), edit and re-import it.
- `POST lookups/{name}/clone`: `{"name":"CountryLookup2"}`. Global only.
- CSV import: `POST` (add) or `PUT` (replace) `lookups/archive`. In a project only `POST` exists.
- Check `lookups/{name}/usage` before deleting. Global only.

## Libraries (multipart)

`POST libraries/archive`: `-F name= -F code= -F version=01.00.0000 -F type=API -F file=@lib.jar`
`POST libraries/{id}/archive`: `-F file=@lib.js` replaces the file. The `/metadata` calls are deprecated.

## Certificates (multipart)

`POST certificates`: `name`, `type`, `category`, `file`, optional `description`. Leaving out `file`
creates a PGP certificate as a draft.

| type | category | Extra fields |
|---|---|---|
| X509 | TRUST, IDENTITY | identity: `keystorePassword`, `keyPasswords` |
| PGP | PUBLIC | `ascii`, `cipher` (e.g. `CAST5`) |
| PGP, SIGNKEY | PRIVATE | `passPhrase` |
| SIGNKEY | PUBLIC | |
| SAML | OWSM | |

`POST certificates/{id}` **[O]**: `-F file=@new.asc -F certificate=@certificate.json`. The JSON file uses
different names from the create form (`keystore`, not `category`; `asciiArmored`, not `ascii`):

```json
{"id": "USER|PGP|PUBLIC|MYCERT", "name": "MYCERT", "keystore": "PUBLIC", "type": "PGP",
 "asciiArmored": false, "cipherAlgorithm": "CAST5"}
```

## Packages

`POST packages/{packagename}` **[O]** swaps dependencies for the integrations in it:

```json
{"integrations": [{"code": "INT", "version": "01.00.0000",
  "dependencies": {"connections": [{"id": "NEW_CONN"}], "certificates": []}}]}
```

Oracle's example leaves out `code` and `version`; including them removes the ambiguity in packages
with more than one integration. Import with `POST` or `PUT packages/archive` (`.par`); 412 if any of
its integrations are active.

## Event types

`POST eventTypes`, and `POST eventTypes/{code%7Crevision}/update` (no override header):

```json
{"name": "Order Created", "code": "ORDER_CREATED", "description": "New order",
 "schemaType": "json", "schema": "{\"type\":\"object\",\"properties\":{\"orderId\":{\"type\":\"string\"}}}"}
```

`schema` is a **string**, so JSON inside it is escaped. All five fields are listed as mandatory. The new
URL is in the `Location` header. Clone takes `name`, `code`, `description`.

## Errors and instances

| Operation | Body |
|---|---|
| `POST monitoring/errors/resubmit` | `{"ids":["id1","id2"],"recoveryTraceLevel":"Audit"}` |
| `POST monitoring/errors/{id}/resubmit` | optional `{"recoveryTraceLevel":"Debug"}` |
| `POST monitoring/errors/discard` | `{"ids":["id1","id2"]}` |
| `POST monitoring/errors/{id}/discard` | none |
| `POST monitoring/instances/{id}/abort` | `{}` |
| `POST monitoring/instances/{id}/replay` | `{"flowCode":"INT","flowVersion":"01.00.0000","replayTraceLevel":"Audit"}`, plus `projectCode` if in a project |

- Trace levels: `Production`, `Audit`, `Debug`.
- The bulk schema also lists `timewindow`, `flowCode`, `flowVersion`, `connectionCode`, `startDate`,
  `endDate`, `projectCode`. How they select instances is undocumented. Query the errors, review them,
  then send explicit `ids`.
- Resubmit reruns a **recoverable failed** instance; replay reruns an instance and returns 412 if it
  isn't replayable; discard is final; abort works on waiting or paused scheduled runs and in-progress
  async ones (409 otherwise).

## CORS domains: `environment/corsdomains`

`POST` creates, `PUT` replaces the list, `DELETE` clears **all** of it.
`{"corsDomains":["https://app.example.com","http://host.example.com:8080"]}` (scheme and host required, port optional)

## Clone instance (`/ic/api/common/v1`)

```json
POST exportServiceInstanceArchive
{"jobName": "export_dev_20260105", "description": "…", "exportSecurityArtifacts": true,
 "storageInfo": {"storageUrl": "https://swiftobjectstorage.<region>.oraclecloud.com/v1/<tenancy>/<bucket>",
                 "storageUser": "<user>", "storagePassword": "<auth token>"}}

POST importServiceInstanceArchive
{"jobName": "import_test_20260105", "archiveFile": "export_dev_20260105", "importActivateMode": "importOnly",
 "importSecurityArtifacts": true, "storageInfo": {"…": "as above"}}
```

Asynchronous: poll `…/{jobId}`. `importActivateMode` is `importOnly` or `importActivate`; with
`importActivate`, `startSchedules` (boolean) decides whether schedules start. 409 means a job is running
or the name is taken.
