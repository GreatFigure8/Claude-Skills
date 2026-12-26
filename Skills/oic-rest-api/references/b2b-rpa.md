# B2B and Robotic Process Automation

## B2B (`/ic/api/b2b/v1`)

Project scope inserts `/projects/{projectId}` after `v1`. Error groups and the error-code lookup exist
only there; the host profile (`tpm/host`), monitoring and SOA migration only globally. Bodies below are
unwrapped: read "Wrapped bodies" in SKILL.md first.

```
Standard (X12, EDIFACT) → version → transaction
      └→ Schema (customised) → Document ─┬→ Inbound agreement  → backend integration
Host identifiers ────────────────────────┤
Trading partner: contacts, identifiers ──┴→ Outbound agreement → Transport → connection (AS2, FTP)
Wire message (envelope) ↔ Business message (one document) ↔ integration instance
```

Build order: connection → schema → document → host identifiers → partner → identifiers → transport
(deploy) → agreements (deploy).

| Operation | Minimum body |
|---|---|
| `POST schemas`, `POST b2bdocuments` | `{"id":"PO_850","name":"PO 850","std":"X12","version":"4010","txId":"850","desc":"…"}` |
| `POST …/{id}/clone` | `{"id":"PO_850_V2","name":"PO 850 v2"}` |
| `POST tpm/partners` | `{"name":"Acme","desc":"…"}` |
| `POST tpm/partners/{tpId}/identifiers` | `{"items":[{"identifierType":"…","identifierValue":"…"}]}` |
| `POST tpm/partners/{tpId}/contacts` | `{"items":[{"contactType":"…","contactValue":"…"}]}` |
| `POST tpm/host` | `{"name":"My Company","items":[{"identifierType":"…","identifierValue":"…"}]}` |
| `POST …/transports` | below |
| `POST …/inboundagrs` | `{"name":"Acme PO in","docId":"PO_850","backendIntgCode":"PO_IN","backendIntgVersion":"01.00.0000"}` |
| `POST …/outboundagrs` | `{"name":"Acme INV out","docId":"INV_810","transportId":"<id>","tpIdentifiersRef":[{"id":"…"}],"hostIdentifiersRef":[{"id":"…"}]}` |
| `PUT tpm/partners/{tpId}/controlNumbers` | `{"interchangeControlNumberStart":"1","groupControlNumberStart":"1","transactionControlNumberStart":"1"}` |
| `POST tpm/partners/{tpId}/errorGroups` (project) | `{"name":"Retryable","errorCodes":["…"]}`, codes from `tpm/errorCodeLookup` |

```json
{"name": "Acme AS2", "transportType": "AS2", "connectionId": "ACME_AS2_CONN",
 "b2bIntegrations": {"integrationNamePrefix": "Acme", "integrationIdentifierPrefix": "ACME"}}
```

- Oracle states only the minimum for agreements (name, docId) and transports (name, transportType,
  connectionId, both prefixes). The other fields above come from the schema. `std`, `version` and `txId`
  must be a valid combination: walk `GET standards/{std}/{version}`.
- `name` up to 50 characters, ID up to 32, description up to 1024. `Standard` and `Default` are reserved.
- Identifier types: `GET …/identifiers` returns `supported_identifiers_types`. Posting an item with an `id`
  updates it; without one it adds.
- A transport generates its send and receive integrations from the prefixes.
- A backend integration must be active before you deploy its inbound agreement.
- `POST …/deploy` and `/undeploy` on agreements need `isProceedWithWarnings=true|false` in the URL; send
  `{}`. Transports take no such flag. Undeploying lets in-flight messages finish.
- Undeploy the agreement before changing its document or schema.
- `GET schemas/{schemaId}` also needs `standard`, `version` and `transactionId`.
- Imports (`schemas/import`, `b2bdocuments/import`, `tpm/partners/import`) are multipart zips and need
  `isOverwrite=true|false`. Partner export carries its agreements, documents, schemas and identifiers:
  use it to promote a partner whole.
- `documentOverrideVersion` on schema and document create arrived in January 2026 according to Oracle's
  release notes, but isn't in the published schema.
- Finding what uses a document: `b2bdocuments/{id}/integrations` and `/partners`.

## RPA (`/rpa/v1`, on the `.rpa.` host)

```
Connection shape (JSON Schema) → Connection (content fits the shape) → Flow identifier + version → Instance
Environment (machine + agent) → Environment group ← flow's default group
```

Different conventions from the rest of OIC:

- `projectId` is a **query parameter** on GET, PUT and DELETE, and a **body field** on POST.
- Writes return **202** with `opc-work-request-id`. Poll the resource's `lifecycleState`; no work-request
  endpoint is published here.
- On create, send a unique `opc-retry-token` header so a timeout can be retried safely (valid 24 hours).
- On update, action and delete, send `if-match` with the `etag` from your last GET. 412 means someone
  changed it: GET again and reapply.
- Several fields are JSON **inside a string**: `schema`, `content`, `designTimeData`.

| Operation | Body (required fields first) |
|---|---|
| `POST connectionShapes` | `{"projectId":"P","displayName":"Login","identifier":"LOGIN","schema":"{\"type\":\"object\"}"}` |
| `POST connections` | `{"projectId":"P","displayName":"SAP login","connectionShapeIdentifier":"LOGIN","identifier":"SAP_LOGIN","content":"{…}"}` |
| `POST environmentGroups` | `{"projectId":"P","identifier":"POOL_A","displayName":"Pool A"}` |
| `POST environmentGroups/{id}/actions/addEnvironments` | `{"projectId":"P","environments":["env1"]}`: 8 per request, 100 per group |
| `POST …/actions/removeEnvironments` | `{"projectId":"P","environments":["env1"]}` |
| `POST flows` | `{"projectId":"P","displayName":"Invoice bot","identifier":"INVOICE_BOT","version":"1.0.0","environmentGroupIdentifier":"POOL_A"}` |
| `POST flows/actions/validate` | `{"projectId":"P","designTimeData":"{…}"}`: checks without saving; an empty `errors` is a pass |
| `POST flows/{identifier}/{version}/actions/activate` | `{"projectId":"P","tracingLevel":"PROD","areScreenshotsAllowed":false}` |
| `POST …/actions/deactivate` | `{"projectId":"P"}` |
| `POST …/actions/clone` | `{"projectId":"P","displayName":"Bot v2","identifier":"INVOICE_BOT","version":"1.1.0"}` |
| `POST instances/{id}/abort` | none |

- `tracingLevel`: `PROD`, `AUDIT`, `DEBUG` (not `Production`, as elsewhere). Screenshots can capture
  personal data; leave them off outside debugging.
- An autonomous group adds `type`, `subType` and `autonomousConfig`, whose required parts are
  `instancePoolId` and `scalingConfig {minAgentVm, maxAgentVm, scaleOutRule, scaleInRule}`; each rule
  needs `utilizationThreshold`. Run `show POST rpa/v1/environmentGroups` for the rest.
- Flow states: `DRAFT`, `CONFIGURED`, `ACTIVATING`, `ACTIVE`, `DEACTIVATING`, `LOCKED`.
- Instances: poll until `isTerminalState` is true, then read `lifecycleState` (`SUCCEEDED`, `FAILED`,
  `TIMEOUT`, `AGENT_ANOMALY`, `ABORTED`). There is no start-instance call here.
