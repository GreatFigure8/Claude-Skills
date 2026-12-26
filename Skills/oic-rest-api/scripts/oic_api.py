"""Look up and check Oracle Integration 3 REST requests offline. Sends nothing.

    python scripts/oic_api.py find schedule resume
    python scripts/oic_api.py show POST "integrations/{id}"
    python scripts/oic_api.py check GET "monitoring/instances?return=minimal" -q "{timewindow:'6h', status:'FAILED'}"
    python scripts/oic_api.py check POST "integrations/HELLO|01.00.0000" -H X-HTTP-Method-Override:PATCH -b body.json

Paths may omit /ic/api/integration/v1/. Leave off the leading slash: Git Bash rewrites it. `check` prints problems (exit 1) or the encoded URL to send.
Use -b - to read the body from stdin.
"""
import argparse
import json
import pathlib
import re
import sys
from urllib.parse import parse_qsl, quote, unquote, urlsplit

DIGEST = pathlib.Path(__file__).resolve().parent.parent / "references" / "endpoints.jsonl"
ROOT = "/ic/api/integration/v1"
PAIR = re.compile(r"""\s*['"]?([\w-]+)['"]?\s*:\s*(?:'[^']*'|"[^"]*"|/[^/]*/|[\w.-]+)\s*([,}])""")
VERSION = re.compile(r"^[A-Za-z0-9_\-]+\|\d{2}\.\d{2}\.\d{4}$")


def load():
    ops, schemas = {}, {}
    for line in DIGEST.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if "op" in row:
            ops[row["op"]] = row
        elif "schema" in row:
            schemas[row["schema"]] = row["fields"]
    return ops, schemas


def full(path):
    path = "/" + path.lstrip("/")
    return path if path.startswith(("/ic/", "/rpa/")) else ROOT + path


def match(ops, method, path):
    """Best template for a concrete path; literal segments beat placeholders."""
    parts, hits = path.strip("/").split("/"), []
    for op, row in ops.items():
        verb, template = op.split(" ", 1)
        names = template.strip("/").split("/")
        greedy = names[-1] == "{key}" and len(parts) >= len(names)
        if verb != method or not (len(names) == len(parts) or greedy):
            continue
        if all(n == p or n.startswith("{") for n, p in zip(names, parts)):
            hits.append((sum(n == p for n, p in zip(names, parts)), row, names))
    return max(hits, key=lambda h: h[0])[1:] if hits else (None, None)


def refs(kind):
    return re.findall(r"@(\w[\w.]*)", json.dumps(kind))


def check_filter(text, row):
    """q is {key:'value', key:/contains/}: a filter literal, not strict JSON."""
    if "q" not in row:
        return [], []  # RPA q and undocumented filters: nothing to compare with
    pos, keys = text.find("{") + 1, []
    if not pos or text[:pos - 1].strip():
        return ["q must be wrapped in braces: {name:'X'}"], []
    while True:
        pair = PAIR.match(text, pos)
        if not pair:
            return [f"q does not parse at: {text[pos:pos + 30]!r}; write {{key:'value', key:/contains/}}"], []
        keys.append(pair.group(1))
        pos = pair.end()
        if pair.group(2) == "}":
            break
    errors = [f"q key '{k}' is not documented here; valid: {', '.join(row['q'])}" for k in keys if k not in row["q"]]
    both = "timewindow" in keys and {"startdate", "enddate"} & set(keys)
    return errors, ["q mixes timewindow with startdate/enddate; send one or the other"] if both else []


def check_value(value, kind, schemas, where):
    if isinstance(kind, dict):
        fields = kind
    elif kind.startswith("[") and kind.endswith("]") and not kind.startswith("[{"):
        if not isinstance(value, list):
            return [f"{where or 'body'} must be an array"]
        return [e for n, v in enumerate(value) for e in check_value(v, kind[1:-1], schemas, f"{where}[{n}]")]
    elif kind.startswith("@"):
        fields = schemas[kind[1:]]
    elif "|" in kind and isinstance(value, str) and value not in kind.split("|"):
        return [f"{where} = {value!r}; allowed: {kind}"]
    else:
        return []
    if not isinstance(value, dict):
        return [f"{where or 'body'} must be an object"]
    known, errors = {k.rstrip("*"): (k, v) for k, v in fields.items()}, []
    for key, item in value.items():
        spot = f"{where}.{key}".lstrip(".")
        if key in known:
            errors += check_value(item, known[key][1], schemas, spot)
        elif "-" in key:
            errors.append(f"{spot}: send camelCase, not the kebab-case the schema pages print")
        else:
            errors.append(f"{spot} is not a writable field here (wrong name, or set by the server)")
    errors += [f"{where + '.' if where else ''}{k} is required" for k, (raw, _) in known.items()
               if raw.endswith("*") and k not in value]
    return errors


def check(ops, schemas, method, target, q=None, headers=(), body=None, has_body=False):
    split = urlsplit(target)
    path = full(unquote(split.path))
    row, names = match(ops, method, path)
    if not row:
        others = [m for m in ("GET", "POST", "PUT", "PATCH", "DELETE") if match(ops, m, path)[0]]
        hint = f"; this path supports {', '.join(others)}" if others else "; try: find <word>"
        return [f"no {method} {path}{hint}"], [], None
    errors, notes = [], []
    template = row["op"].split(" ", 1)[1]
    parts = path.strip("/").split("/")
    if len(parts) > len(names):
        parts = [*parts[:len(names) - 1], "/".join(parts[len(names) - 1:])]

    parent = {n: names[i - 1] for i, n in enumerate(names) if n == "{id}"}.get("{id}")
    if (parent in ("integrations", "libraries") and parts[names.index("{id}")] != "{id}"
            and not VERSION.match(parts[names.index("{id}")])):
        errors.append(f"{parent} id must be CODE|NN.NN.NNNN, e.g. HELLO_WORLD|01.00.0000")

    params = dict(parse_qsl(split.query, keep_blank_values=True))
    if q is not None:
        params["q"] = q
    allowed = [p.rstrip("*") for p in row.get("query", [])]
    for key in params:
        if key not in allowed and key != "integrationInstance":
            errors.append(f"query parameter '{key}' is not supported here; valid: {', '.join(allowed) or 'none'}")
    for name in row.get("query", []):
        if name.endswith("*") and name[:-1] not in params:
            if name == "integrationInstance*":
                notes.append("add integrationInstance=<service instance> when calling the design-time host")
            else:
                errors.append(f"query parameter '{name[:-1]}' is required")
    if "q" in params:
        q_errors, q_notes = check_filter(params["q"], row)
        errors += q_errors
        notes += q_notes

    given = {h.split(":", 1)[0].strip().lower(): h.split(":", 1)[-1].strip() for h in headers}
    if "X-HTTP-Method-Override" in " ".join(row.get("headers", [])):
        if given.get("x-http-method-override", "").upper() != "PATCH":
            errors.append("add header X-HTTP-Method-Override: PATCH")
    if "if-match" in row.get("headers", []) and "if-match" not in given:
        notes.append("send if-match with the etag from the last GET to avoid overwriting someone else's change")

    if has_body:
        kind = row.get("body")
        if row.get("media", "application/json") != "application/json":
            errors.append(f"this operation takes {row['media']}, not JSON")
        elif kind is None:
            notes.append("no request body is documented for this operation")
        else:
            if isinstance(kind, dict) and len(kind) == 1:  # generator wrapper, e.g. {"transportRs": {...}}
                wrapper, inner = next(iter(kind.items()))
                if not (isinstance(body, dict) and wrapper in body):
                    kind = inner
                    notes.append(f"schema page shows this body inside \"{wrapper}\"; see 'Wrapped bodies' in SKILL.md")
            errors += check_value(body, kind, schemas, "")
            sent = body if isinstance(body, dict) else {}
            errors += [f"{k} is required" for k in row.get("needs", []) if k not in sent]
            choice = row.get("needsOneOf")
            if choice and not any(k in sent for k in choice):
                errors.append(f"one of {', '.join(choice)} is required")
    elif row.get("media") == "application/json":
        notes.append("this operation accepts a JSON body; none was checked")

    url = "/" + "/".join(quote(p, safe="") for p in parts)
    if params:
        url += "?" + "&".join(f"{k}={quote(v, safe='')}" for k, v in params.items())
    return errors, notes, {"template": template, "url": url}


def show(ops, schemas, method, path):
    path = full(path)
    row = ops.get(f"{method} {path}") or match(ops, method, path)[0]
    if not row:
        return False
    print(json.dumps(row, indent=1))
    todo, seen = refs(row.get("body", "")), set()
    while todo:
        name = todo.pop(0)
        if name not in seen:
            seen.add(name)
            print(f"\n{name}: {json.dumps(schemas[name], indent=1)}")
            todo += refs(schemas[name])
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("find").add_argument("words", nargs="+")
    for name in ("show", "check"):
        p = sub.add_parser(name)
        p.add_argument("method", type=str.upper)
        p.add_argument("path")
    p.add_argument("-q", help="value of the q filter, unencoded")
    p.add_argument("-H", dest="headers", action="append", default=[], metavar="NAME:VALUE")
    p.add_argument("-b", dest="body", help="JSON body file, or - for stdin")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    ops, schemas = load()

    if args.cmd == "find":
        words = [w.lower() for w in args.words]
        hits = [r for r in ops.values() if all(w in (r["op"] + r["does"]).lower() for w in words)]
        for row in hits:
            print(f"{row['op']}  -- {row['does']}")
        return 0 if hits else 1
    if args.cmd == "show":
        if show(ops, schemas, args.method, args.path):
            return 0
        print("no such operation; try: find <word>")
        return 1

    body = None
    if args.body:
        text = sys.stdin.read() if args.body == "-" else pathlib.Path(args.body).read_text(encoding="utf-8-sig")
        try:
            body = json.loads(text)
        except json.JSONDecodeError as exc:
            print(f"ERROR body is not valid JSON: {exc}")
            return 1
    errors, notes, result = check(ops, schemas, args.method, args.path, args.q, args.headers, body, bool(args.body))
    for e in errors:
        print("ERROR", e)
    for n in notes:
        print("NOTE ", n)
    if result and not errors:
        print("OK   ", args.method, result["url"])
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
