# Projects, deployments, AI and MCP

Paths are under `/ic/api/integration/v1/projects`. **[O]** = send `X-HTTP-Method-Override: PATCH`.

## Projects

| Operation | Body |
|---|---|
| `POST /` create | `{"name":"Orders","code":"ORDERS","keyword":"o2c","description":"…"}` (name, code required) |
| `POST /{id}` update, no override header | `{"name":"Orders","description":"…","mcpEnabled":true}` |
| `POST /{id}/clone` | `{"name":"Orders Copy","code":"ORDERS_COPY"}` |
| `POST /{id}/archive` export `.car` | none for the whole project; for one deployment, below |
| `POST /archive` import | multipart `.car`; 409 if it exists, and there is no replace |
| `DELETE /{id}` | 412 while any integration in it is active or locked |

Export one deployment. `label` is the deployment code:
`{"name":"Orders","code":"ORDERS","type":"DEVELOPED","builtBy":"","label":"01.00.0000"}`

### Access: `PUT /{id}/acl`

Replaces the lists, so GET first. All four roles; IDs are the user or group IDs from the identity domain.

```json
{
  "administrators": {"allowAll": false, "allowed": [{"id": "abc123", "displayName": "Jo", "type": "user"}]},
  "editors":        {"allowAll": false, "allowed": [{"id": "def456", "displayName": "OIC Devs", "type": "group"}]},
  "viewers":        {"allowAll": true,  "allowed": []},
  "monitors":       {"allowAll": true,  "allowed": []}
}
```

`allowAll` and `allowed` are required in each role; `id`, `displayName`, `type` in each entry. Keep an
administrator in the list or you lock the project's owners out.

### Deployments: `/{projectId}/deployments`

A named set of versions, used to promote. `POST` creates; `POST /{id}` **[O]** updates.

```json
{
  "name": "Release 1", "code": "RELEASE_1", "description": "…",
  "integrations": [{"code": "ORDERS_IN", "version": "01.00.0000"}],
  "robots": [{"identifier": "INVOICE_BOT", "version": "01.00.0000"}],
  "decisions": [{"code": "APPROVAL", "version": "01.00.0000"}],
  "b2btradingpartners": [{"code": "ACME", "version": "01.00.0000"}]
}
```

- Robots use `identifier`. For decisions Oracle's example says `code` and its schema says `identifier`; if
  one is rejected, use the other.
- On update, send the full arrays you want to end up with; merge behaviour isn't documented.

### Git (`/ic/api/integration/v1/gitprojects`)

- `POST /{projectId}/exporttorepository`: `{}` for the project, `{"label":"<deployment code>"}` for a deployment.
- `POST /{projectId}/importfromrepository`: `{"downloadUrl":"…"}`, copied from `download_url` in
  `GET gitprojects`. Asynchronous. That URL carries a token; don't log it.
- Oracle's export page also shows `gitprojects/settings/create` and `/settings/test`, which aren't in the
  published operation list.

## AI: `/{projectId}/ai`

Build order: connections and integrations → tools → templates → pattern → agent.

| Operation | Body |
|---|---|
| `POST templates` | `{"name":"P","code":"P","description":"…","content":"Create an order from …"}` |
| `POST patterns/accelerators/archive` | `{"patternCode":"ORDER_PATTERN","patternVersion":"01.00.0000","projectCode":"ORDERS","id":"<accelerator UUID>"}` |
| `POST agents` | below |

```json
{
  "name": "Order Agent", "code": "ORDER_AGENT", "version": "01.00.0000",
  "description": "…", "role": "…", "guidelines": "…",
  "dependencies": {
    "thinkingPattern": {"id": "ORDER_PATTERN|01.00.0000"},
    "tools": [{"id": "CREATE_ORDER_TOOL"}],
    "templates": [{"id": "ORDER_PROMPT|01.00.0000", "isPrimary": true}]
  }
}
```

Tools are read and delete only; create them in the console. Agents, patterns and templates have no
update call. Lists filter by `name`; agents also by `status`.

### Knowledge bases: `ai/knowledgeBases`

Oracle publishes **no fields** for create, update or the document filters (the schemas are empty objects).
GET an existing knowledge base and mirror it. What is documented:

- `POST {id}/kbDocs/search?queryType=ALL|EXACT|WILDCARD|DATE_RANGE&connectionId=C&dbType=opensearch`
- `POST {id}/kbDocs/delete?deleteType=ALL|EXACT|WILDCARD&connectionId=C&dbType=opensearch`, 204. `ALL`
  empties the knowledge base. Run the matching search first and show the user what it hits.
- `DELETE {id}?hardDelete=true` also erases indexes; unrecoverable.

## MCP gateways: `/{projectId}/mcp`

Enable with `mcpEnabled` on the project. Build order: server → discovery → policies → gateway → activate.

```json
POST servers                    {"id":"CRM_MCP","name":"CRM MCP","role":"TARGET","adapter":{"name":"oracle:mcp"}}
POST servers/{id}/discovery     {}                      → tools[].name, inputSchema
POST policies/security          {"code":"TOOLS_POLICY","name":"Tools","policyType":"TOOLS_FILTER"}
POST policies/business          {"code":"CITY_RULE","name":"City rule","policyType":"DECISION_RULE"}
POST gateways                   {"code":"CRM_GW","name":"CRM gateway"}
POST gateways/{id}/activate     {"traceLevel":"PRODUCTION","authorizationMode":"OIC"}
POST gateways/{id}/deactivate   (no body)
```

Complete the draft gateway, then activate it. `POST gateways/{id}` **[O]**:

```json
{
  "mcpServers": [{"code": "CRM_MCP"}],
  "securityPolicies": [{"code": "TOOLS_POLICY"}],
  "businessPolicies": [{"code": "CITY_RULE"}],
  "executionPlan": {
    "request": [
      {"step": 1, "kind": "SECURITY_POLICY", "policyCode": "TOOLS_POLICY"},
      {"step": 2, "kind": "BUSINESS_POLICY", "policyCode": "CITY_RULE"}
    ],
    "response": []
  }
}
```

- A configured gateway needs at least one server, one policy, and an execution plan. Steps count from 1
  without gaps in each list, and each policy code must also appear in the policy arrays.
- On update, leaving out a policy array **keeps** it; `[]` **clears** it.
- Version is always `01.00.0000`; omit it. Server `role` must be `SOURCE` or `TARGET`.
- An existing server code returns 412, not 409.
- Policy `config` depends on the type: `GET policies/configs/{policyType}` returns the template. Attach
  a policy with `scope` `{"level":"…","code":"…"}`; allowed levels aren't documented, so read an existing policy.
- `PII_DETECTION` works only where its feature flag is on. `GET policies/configs` shows what is available.
- `POST policies/business/actions/generate` turns a rule into JavaScript:
  `{"serverId":"CRM_MCP","toolName":"get_weather","prompt":"Allow only when city is non-empty."}`.
  It returns `javascript`, `config` and `warnings`; it saves nothing.
- Deactivate before deleting. 404 across `/mcp` can mean the feature isn't enabled.
- `authorizationMode`: `OIC` or `DEDICATED_RESOURCE`. After activation, `GET gateways/{id}/resource-server`.
