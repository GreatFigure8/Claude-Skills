"""Rebuild references/endpoints.jsonl from Oracle's published OpenAPI file.

    python scripts/build_digest.py [local-openapi.json]

With no argument it downloads the current spec. Re-run when Oracle's "What's New" page
lists new endpoints, then diff the result.
"""
import json
import pathlib
import re
import sys
import urllib.request

URL = "https://docs.oracle.com/en/cloud/paas/application-integration/rest-api/openapi.json"
OUT = pathlib.Path(__file__).resolve().parent.parent / "references" / "endpoints.jsonl"
METHODS = ("get", "post", "put", "patch", "delete")
I, B = "/ic/api/integration/v1", "/ic/api/b2b/v1"

# The spec prints kebab-case names; every JSON body in Oracle's worked examples is camelCase.
# These are the names a plain kebab-to-camel conversion gets wrong (seen in sample responses).
IRREGULAR = {"locked-dvm-flag": "lockedDVMFlag", "end-point-uri": "endPointURI", "proxy-wsdl": "proxyWSDL"}

# Fields Oracle's worked examples or descriptions use that the schema leaves out.
EXTRA = {
    "IntegrationRs": {"status": "ACTIVATED|CONFIGURED", "stopScheduleForDeactivation": "string",
                      "properties": "[{name,currentValue}]"},
    "ProjectTypeRs": {"mcpEnabled": "boolean"},
    "PatternRs": {"patternCode": "string", "patternVersion": "string", "projectCode": "string"},
    "GitRequest": {"downloadUrl": "string"},
    "DecisionDeploymentFlow": {"code": "string"},
}
# Set by the server; sending them back is noise.
SERVER = re.compile(r"^(links|processingTime|created(By|Date)?|updated(By|Date)?|updateBy|lastUpdated(By|Date)?"
                    r"|locked(By|Date|Flag|DVMFlag)|usage(Active|Count)?|percentageComplete|state|origin)$")

WINDOW = "timewindow startdate enddate"
TRACK = "primaryValue secondaryValue tertiaryValue primaryName secondaryName tertiaryName businessIDValue"
MSG = f"{WINDOW} direction id status instanceId errorcode tradingpartnerid messagetype userdefinedid parentmessageid"
# Keys each endpoint documents for its q filter.
FILTERS = {
    f"{I}/certificates": "name status type",
    f"{I}/connections": "name status role",
    f"{I}/integrations": "name status type style",
    f"{I}/lookups": "name status",
    f"{I}/libraries": "name type",
    f"{I}/packages": "name type",
    f"{I}/projects": "name type",
    f"{I}/eventTypes": "name code",
    f"{I}/monitoring/agentgroups": "name",
    f"{I}/monitoring/auditRecords": "limit code version timewindow type distinct",
    f"{I}/monitoring/errors": f"{WINDOW} code version orderBy id instanceId {TRACK} errorMessage errorDetails "
                              "recoverable includePurged projectCode connectionCode integration-style",
    f"{I}/monitoring/errors/recoveryJobs": f"{WINDOW} primaryValue",
    f"{I}/monitoring/futureruns": "startdate enddate code version projectCode",
    f"{I}/monitoring/history": WINDOW,
    f"{I}/monitoring/instances": f"{WINDOW} code version minDuration maxDuration status {TRACK} jobid runId requestId "
                                 "id instanceId includePurged parentInstanceId projectCode integration-style",
    f"{I}/monitoring/integrations": f"{WINDOW} status name style",
    f"{I}/monitoring/integrations/{{id}}": "timewindow",
    f"{I}/monitoring/logs/{{id}}": WINDOW,
    f"{I}/monitoring/mcp/instances": f"{WINDOW} id instanceId status",
    f"{I}/projects/{{projectId}}/ai/agents": "name status",
    f"{I}/projects/{{projectId}}/ai/patterns": "name",
    f"{I}/projects/{{projectId}}/ai/templates": "name",
    f"{I}/projects/{{projectId}}/ai/tools": "name",
    f"{I}/projects/{{projectId}}/mcp/gateways": "name code status",
    f"{I}/projects/{{projectId}}/mcp/policies/security": "name status policyType",
    f"{I}/projects/{{projectId}}/mcp/policies/business": "name status policyType",
    f"{I}/projects/{{projectId}}/mcp/servers": "name status",
    f"{B}/monitoring/wiremessages": f"{MSG} transportprotocol",
    f"{B}/monitoring/businessmessages": f"{MSG} documenttype documentstandard documentversion identifiervalue "
                                        "interchangecontrolnumber groupcontrolnumber transactioncontrolnumber",
}
for kind in ("connections", "integrations", "lookups", "libraries"):
    FILTERS[f"{I}/projects/{{projectId}}/{kind}"] = FILTERS[f"{I}/{kind}"]


def camel(name):
    return IRREGULAR.get(name) or re.sub(r"-(\w)", lambda m: m.group(1).upper(), name)


class Digest:
    def __init__(self, spec):
        self.spec, self.schemas = spec, {}

    def ref(self, node):
        while "$ref" in node:
            target = self.spec
            for part in node["$ref"].lstrip("#/").split("/"):
                target = target[part.replace("~1", "/").replace("~0", "~")]
            node = target
        return node

    def props(self, node):
        """Merged (properties, required) across allOf."""
        node = self.ref(node)
        fields, required = {}, set(node.get("required", []))
        for part in node.get("allOf", []):
            f, r = self.props(part)
            fields.update(f)
            required |= r
        fields.update(node.get("properties", {}))
        return fields, required

    def kind(self, node):
        name = node.get("$ref", "").split("/")[-1]
        node = self.ref(node)
        if node.get("type") == "array":
            return f"[{self.kind(node.get('items', {}))}]"
        if "enum" in node:
            return "|".join(map(str, node["enum"]))
        fields, _ = self.props(node)
        if fields and name:
            self.add(name, node)
            return f"@{name}"
        if fields:
            return self.fields(node)
        return node.get("type", "any")

    def fields(self, node):
        props, required = self.props(node)
        out = {}
        for key, value in props.items():
            key_c = camel(key)
            if not SERVER.match(key_c):
                out[key_c + ("*" if key in required else "")] = self.kind(value)
        return out

    def add(self, name, node):
        if name not in self.schemas:
            self.schemas[name] = {}  # placeholder stops recursion
            self.schemas[name] = {**self.fields(node), **EXTRA.get(name, {})}

    def body(self, op):
        content = self.ref(op["requestBody"]).get("content", {})
        media, first = next(iter(content.items()))
        node = first.get("schema", {})
        # allOf[$ref, constraints]: name the referenced schema, keep the constraints' required list
        base = next((p for p in node.get("allOf", []) if "$ref" in p), None)
        extra = {}
        if base and "$ref" not in node and any("properties" in self.ref(p) or "required" in p for p in node["allOf"]):
            extra = {"needs": sorted(self.props(node)[1])}
            any_of = [p["required"][0] for part in node["allOf"] for p in part.get("anyOf", []) if p.get("required")]
            if any_of:
                extra["needsOneOf"] = any_of
            node = base
        return {"media": media.split(";")[0], "body": self.kind(node), **{k: v for k, v in extra.items() if v}}

    def lines(self):
        for path, item in self.spec["paths"].items():
            for method in METHODS:
                if method not in item:
                    continue
                op = item[method]
                params = [self.ref(p) for p in [*item.get("parameters", []), *op.get("parameters", [])]]
                row = {"op": f"{method.upper()} {path}", "does": " ".join(op.get("summary", "").split())}
                for place, label in (("query", "query"), ("header", "headers")):
                    names = [p["name"] + ("*" if p.get("required") else "") for p in params if p["in"] == place]
                    if names:
                        row[label] = names
                if method == "get" and path in FILTERS:
                    row["q"] = FILTERS[path].split()
                if "requestBody" in op:
                    row.update(self.body(op))
                row["ok"] = [c for c in op["responses"] if c.startswith("2")]
                yield row
        for name in sorted(self.schemas):
            yield {"schema": name, "fields": self.schemas[name]}


def main():
    if len(sys.argv) > 1:
        raw = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(URL, timeout=60) as response:
            raw = response.read().decode("utf-8")
    spec = json.loads(raw)
    missing = [p for p in FILTERS if p not in spec["paths"]]
    if missing:
        sys.exit(f"FILTERS names paths the spec no longer has: {missing}")
    rows = list(Digest(spec).lines())
    head = {"source": URL, "specVersion": spec["info"]["version"], "operations": sum("op" in r for r in rows)}
    OUT.write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in [head, *rows]) + "\n",
                   encoding="utf-8", newline="\n")
    print(f"{OUT}: {head['operations']} operations, spec {head['specVersion']}")


if __name__ == "__main__":
    main()
