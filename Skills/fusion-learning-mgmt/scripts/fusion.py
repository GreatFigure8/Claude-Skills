"""Offline lookup for this skill's Oracle Fusion references. Sends nothing; needs only Python 3.8+.

    python scripts/fusion.py find WORD [WORD...]              search every layer at once
    python scripts/fusion.py list                             what this skill covers
    python scripts/fusion.py rest workers/emails              one REST resource: methods, finders, fields
    python scripts/fusion.py rest workers/emails --writable   only fields you may send
    python scripts/fusion.py check POST workers body.json     check a request body ("-" reads stdin)
    python scripts/fusion.py table PER_JOBS_F [word]          key, indexes, columns; or columns matching a word
    python scripts/fusion.py hdl WorkRelationship             HDL attributes Oracle's examples use
    python scripts/fusion.py fbdi AP_INVOICES_INTERFACE       FBDI file: CSV columns in order, template, process

The names above are samples; each skill holds only its own area. REST paths can be shortened: leave out
"child" and the {ids}. Field flags: c = accepted on create, u = accepted on update, r = returned only,
* = required by the schema. In tables, * = not null.
"""
import json
import pathlib
import re
import sys

REF = pathlib.Path(__file__).resolve().parent.parent / "references"


def load(folder):
    for f in sorted((REF / folder).glob("*.jsonl")):
        for line in f.read_text("utf-8").splitlines():
            yield json.loads(line)


def short(path):
    path = path.split("?")[0]
    path = re.sub(r"^.*?/resources/[^/]+/", "", path)
    parts = [p for p in path.strip("/").split("/") if p and p != "child" and not p.startswith("{")]
    return "/".join(parts).lower()


def resource(path):
    rows = list(load("rest"))
    want = short(path)
    exact = [r for r in rows if short(r["r"]) == want]
    if not exact:  # a real URL: drop the ID segments that follow each collection
        names = {n.lower() for r in rows for n in short(r["r"]).split("/")}
        want = "/".join(p for p in want.split("/") if p in names)
        exact = [r for r in rows if short(r["r"]) == want]
    if exact:
        return exact[0]
    tail = [r for r in rows if short(r["r"]).endswith("/" + want)]
    if len(tail) == 1:
        return tail[0]
    near = tail or [r for r in rows if want.split("/")[-1] in short(r["r"])]
    sys.exit(f"No single match for '{path}'." + "".join("\n  " + short_name(r) for r in near[:15]))


def short_name(r):
    return "/".join(p for p in r["r"].split("/") if p != "child" and not p.startswith("{"))


def flags(spec):
    m = re.search(r"\[([cur*]+)\]", spec)
    return m.group(1) if m else ""


def find(words):
    words = [w.lower() for w in words]

    def hit(name, texts):
        got = [t for t in texts if all(w in t.lower() for w in words)]
        return all(w in name.lower() for w in words), got

    for label, folder, key, name in (("REST", "rest", "fields", short_name), ("HDL", "hdl", "attrs", lambda r: r["c"]),
                                     ("TABLE", "tables", "cols", lambda r: r["t"]),
                                     ("FBDI", "fbdi", "csv", lambda r: r["t"] + " (" + r["i"] + ")")):
        found = []
        for r in load(folder):
            items = r.get(key, {})
            by_name, got = hit(name(r), items if isinstance(items, list) else list(items))
            if by_name or got:
                found.append((not by_name, name(r), r.get("ops", ""), got))
        for _, n, ops, got in sorted(found)[:25]:
            print(f"{label:5} {n}{'  ' + ops if ops else ''}{'  : ' + ', '.join(got[:8]) if got else ''}")
        if len(found) > 25:
            print(f"{label:5} ... {len(found) - 25} more; add a word")


def rest(path, writable):
    r = resource(path)
    print(r["b"] + r["r"])
    if r.get("about"):
        print(r["about"])
    print("collection:", r.get("ops", "-"), "| item:", (r["item_ops"] + " by {" + r["id"] + "}") if r.get("item_ops") else "-")
    if r.get("media"):
        print("Content-Type:", r["media"])
    if r.get("dated"):
        print("Date-effective: use ?effectiveDate= to read, the Effective-Of header to write.")
    for n, v in r.get("finders", {}).items():
        print(f"finder {n}: {', '.join(v)}")
    if not r.get("fields"):
        print("No fields published (flexfield segments or an action without a body): GET {resource}/describe on your pod.")
    seen = set()
    for k, v in r.get("fields", {}).items():
        run = re.sub(r"(NameInformation)\d+$", r"\1", k)
        if run != k:  # 30 numbered segments, twice: say it once
            if run not in seen:
                seen.add(run)
                print(f"  {run}1-30: string(150) [{flags(v)}] 1-14 Oracle localizations, 15-30 legislation-specific")
        elif not writable or flags(v) != "r":
            print(f"  {k}: {v}")


def table(name, word):
    r = next((t for t in load("tables") if t["t"] == name.upper()), None)
    if not r:
        sys.exit("Not in this skill: " + name + "\nHave: " + " ".join(t["t"] for t in load("tables")))
    print(r["t"], "(view)" if r.get("view") else "", "\n" + r.get("about", ""))
    print("primary key:", r.get("pk", "-"))
    if not word:
        for x in r.get("fk", []):
            print("foreign key:", x)
        print("indexes:", " | ".join(r.get("idx", [])) or "-")
        if r.get("flex"):
            print("flexfield columns left out:", "; ".join(r["flex"]))
    for k, v in r["cols"].items():
        if not word or word.lower() in (k + v).lower():
            print(f"  {k}: {v}" if v else f"  {k}")


def hdl(name):
    r = next((c for c in load("hdl") if c["c"].lower() == name.lower()), None)
    if not r:
        sys.exit(f"Oracle publishes no example for '{name}'. See references/crosswalk.md, then View Business Objects "
                 "in the pod.\nHave: " + " ".join(c["c"] for c in load("hdl")))
    print(r["c"], "- seen in Oracle's examples; the pod's View Business Objects page has the full list")
    print("  " + ", ".join(r["attrs"]))
    print("  from: " + ", ".join(r["src"]))


def fbdi(name):
    rows = list(load("fbdi"))
    got = [r for r in rows if r["t"] == name.upper()] or [r for r in rows if name.lower() in (r["t"] + " " + r["i"]).lower()]
    if not got:
        sys.exit("Not in this skill: " + name + "\nHave: " + " ".join(sorted({r["t"] for r in rows})))
    if len(got) > 1 and len({r["t"] for r in got}) > 1:
        print("Several files match; name one table:")
        for r in got:
            print(f"  {r['t']}  ({r['i']}, {len(r['csv'])} columns)")
        return
    for r in got:
        print(f"{r['t']} - {r['i']}\nprocess: {r.get('job', '-')}\nUCM account: {r.get('ucm', '-')}\ntemplate: {r.get('template', '-')}"
              f"\ncontrol file: {r['ctl']}" + (f"\nonly rows where {r['when']}" if r.get("when") else "") + "\nCSV columns in file order (a date shows its format):")
        for i, c in enumerate(r["csv"], 1):
            print(f"  {i:3} {c}")
        if r.get("auto"):
            print("filled by the loader, not in the CSV:", ", ".join(r["auto"]))


def listing():
    top = {}
    for r in load("rest"):
        name = r["r"].split("/")[0]
        if name == r["r"]:
            top[name] = r.get("ops", "") + (" | item " + r["item_ops"] if r.get("item_ops") else "")
    for k in sorted(top):
        print(f"REST  {k}  {top[k]}")
    for label, folder, key in (("HDL", "hdl", "c"), ("TABLE", "tables", "t"), ("FBDI", "fbdi", "t")):
        names = sorted({r[key] for r in load(folder)})
        if names:
            print(f"{label}: {' '.join(names)}")


def check(method, path, source):
    method, problems, notes = method.upper(), [], []
    body = json.loads(sys.stdin.read() if source == "-" else pathlib.Path(source).read_text("utf-8"))
    flag = {"POST": "c", "PATCH": "u"}.get(method) or sys.exit("check handles POST and PATCH bodies")

    def walk(r, obj, at, flag):
        fields = r.get("fields", {})
        if not fields:
            print(f"note: {at or '/'} has no published fields; not checked")
            return
        for k, v in obj.items():
            spec = fields.get(k)
            if spec is None:
                near = [f for f in fields if f.lower() == k.lower()]
                problems.append(f"{at}{k}: unknown field" + (f", did you mean {near[0]}?" if near else ""))
                continue
            if flag not in flags(spec):
                problems.append(f"{at}{k}: not accepted on {method} [{flags(spec)}]")
            kind = spec.split(" ")[0]
            size = re.search(r"\((\d+)\)", kind)
            if isinstance(v, str) and size and len(v) > int(size.group(1)):
                problems.append(f"{at}{k}: longer than {size.group(1)}")
            if isinstance(v, str) and kind == "date" and not re.fullmatch(r"\d{4}-\d\d-\d\d", v):
                problems.append(f"{at}{k}: REST dates are YYYY-MM-DD")
            if kind == "child[]" and v is not None:
                if not isinstance(v, list):
                    problems.append(f"{at}{k}: must be an array")
                    continue
                child = next((c for c in load("rest") if short(c["r"]) == short(r["r"]) + "/" + k.lower()), None)
                for i, one in enumerate(v):
                    if child and isinstance(one, dict):
                        walk(child, one, f"{at}{k}[{i}].", flag)
        for k, spec in fields.items():
            if flag + "*" in flags(spec) and k not in obj:
                notes.append(f"{at}{k}")

    r = resource(path)
    ops = r.get("ops", "") if method == "POST" else r.get("item_ops", "")
    if method not in ops.split():
        problems.append(f"{method} is not offered here (collection: {r.get('ops', '-')}; item: {r.get('item_ops', '-')})")
    walk(r, body, "", flag)
    if short(r["r"]) == "workers" and method == "POST":
        for need in ("names", "workRelationships"):
            if not body.get(need):
                problems.append(f"{need}: a new worker needs one (Oracle's create example)")
    if r.get("dated"):
        print("reminder: send Effective-Of" + (": RangeStartDate=YYYY-MM-DD" if method == "POST"
              else ": RangeMode=UPDATE|CORRECTION;RangeStartDate=...;RangeEndDate=..."))
    if r.get("media"):
        print("reminder: Content-Type", r["media"])
    if notes:
        print("note: the schema marks these required, though Oracle's examples omit those the server can default "
              "(effective dates from the header, an ID when the name or code is sent):", ", ".join(notes))
    print("\n".join(problems) if problems else "OK: names, types and nesting match the published spec. Pod rules still apply.")
    return 1 if problems else 0


def main(a):
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(a) >= 2 and a[0] == "find":
        find(a[1:])
    elif len(a) >= 2 and a[0] == "rest":
        rest(a[1], "--writable" in a)
    elif len(a) >= 2 and a[0] == "table":
        table(a[1], a[2] if len(a) > 2 else "")
    elif len(a) == 2 and a[0] == "hdl":
        hdl(a[1])
    elif len(a) == 2 and a[0] == "fbdi":
        fbdi(a[1])
    elif a == ["list"]:
        listing()
    elif len(a) == 4 and a[0] == "check":
        return check(*a[1:])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
