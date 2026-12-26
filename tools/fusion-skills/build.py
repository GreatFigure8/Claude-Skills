"""Generate the reference data for the portable Fusion skills, and zip them.

    python tools/fusion-skills/build.py refs fusion-employee-mgmt    # needs the network; ~750 MB cached on first use
    python tools/fusion-skills/build.py zip  fusion-employee-mgmt    # writes dist/<skill>.zip and dist/<skill>.skill

Sources, all public Oracle documentation: the REST OpenAPI files, "HCM Data Loading Business Objects"
(HDL examples), "Tables and Views", and the FBDI guides with their SQL*Loader control files. Downloads
are cached in tools/fusion-skills/.cache; delete it to pick up a new Oracle release. Areas are in areas.py.
scripts/fusion.py in every skill is a copy of tools/fusion-skills/fusion.py: edit it here, then run refs.
"""
import html
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CACHE = HERE / ".cache"
SAAS = "https://docs.oracle.com/en/cloud/saas/"
DOCS = SAAS + "human-resources/"
# product -> (cached OpenAPI file, its folder on docs.oracle.com, REST base path on a pod)
SPECS = {
    "hcm": ("openapi.json", "human-resources/farws", "/hcmRestApi/resources/11.13.18.05/"),
    "fin": ("financials/openapi.json", "financials/farfa", "/fscmRestApi/resources/11.13.18.05/"),
    "scm": ("supply-chain-and-manufacturing/openapi.json", "supply-chain-and-manufacturing/fasrp", "/fscmRestApi/resources/11.13.18.05/"),
    "prc": ("procurement/openapi.json", "procurement/fapra", "/fscmRestApi/resources/11.13.18.05/"),
}
# "Tables and Views" books, searched in this order
BOOKS = {"oedmh": "human-resources/oedmh", "financials/oedmf": "financials/oedmf", "procurement/oedmp": "procurement/oedmp",
         "supply-chain-and-manufacturing/oedsc": "supply-chain-and-manufacturing/oedsc", "sales/oedms": "sales/oedms",
         "applications-common/oedma": "applications-common/oedma"}
FBDI = {"fin": "financials/oefbf", "scm": "supply-chain-and-manufacturing/oefsc", "prc": "procurement/oefbp"}
from areas import AREAS

def fetch(url, name):
    path = CACHE / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=600) as r:
            path.write_bytes(r.read())
    return path


def plain(s, limit=0):
    s = html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(s or "")))
    s = re.sub(r"(\w)\?s\b", r"\1's", re.sub(r"\s+", " ", s)).strip()  # Oracle's pages print ' as ?
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + "..."
    return s


def links(page):
    seen = []
    for href, text in re.findall(r'<a[^>]*href="([^"#]+)[^"]*"[^>]*>(.*?)</a>', page.read_text("utf-8"), re.S):
        item = (href, plain(text))
        if item[1] and item not in seen:
            seen.append(item)
    return seen


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"{path.relative_to(ROOT)}: {len(rows)} rows, {path.stat().st_size // 1024} KB")


# ---------- REST ----------

def finders(op):
    out = {}
    for p in op.get("parameters", []):
        if p.get("name") != "finder":
            continue
        d = html.unescape(p.get("description", ""))
        for name, body in re.findall(r"<li>\s*(\w+)\s+Finds?\b(.*?)(?=</ul>\s*</li>|$)", d, re.S):
            out[name] = [v for v in re.findall(r"<li>\s*(\w+)\s*;", body)]
    return out


def rest(cfg, out):
    for product, shards in cfg["rest"].items():
        rest_one(product, shards, out)


def rest_one(product, shards, out):
    name, folder, base = SPECS[product]
    spec = json.loads(fetch(SAAS + folder + "/openapi.json", name).read_text("utf-8"))
    comp = spec["components"]

    def ref(o):
        while isinstance(o, dict) and "$ref" in o:
            _, _, kind, name = o["$ref"].split("/", 3)
            o = comp[kind][name.replace("~1", "/")]
        return o or {}

    def props(holder):
        holder = ref(holder)
        for media in (holder.get("content") or {}).values():
            s = ref(media.get("schema"))
            merged = dict(s.get("properties", {}))
            for part in s.get("allOf", []):
                merged.update(ref(part).get("properties", {}))
            if set(merged) >= {"items"} and "count" in merged:
                item = ref(ref(merged["items"]).get("items"))
                merged = dict(item.get("properties", {}))
                for part in item.get("allOf", []):
                    merged.update(ref(part).get("properties", {}))
            return merged, set(s.get("required", []))
        return {}, set()

    def response(op):
        for code in ("200", "201", "default"):
            if code in op.get("responses", {}):
                return props(op["responses"][code])[0]
        return {}

    def describe(name, s, flags):
        s = ref(s)
        t = s.get("type", "object")
        if t == "array":
            t = "child[]"
        elif s.get("format") in ("date", "date-time"):
            t = s["format"]
        size = f"({s['maxLength']})" if s.get("maxLength") else ""
        text = plain(s.get("description") or s.get("title"), 130)
        return f"{t}{size} {flags}" + (f" {text}" if text and t != "child[]" else "")

    for shard, picks in shards.items():
        picks = [(p, "") for p in picks.split()] if isinstance(picks, str) else picks
        missing = [r for r, _ in picks if not any(p.strip("/").split("/")[0] == r for p in spec["paths"])]
        if missing:
            print("NOT IN SPEC", product, missing)
        rows = {}
        for path, item in spec["paths"].items():
            top = path.strip("/").split("/")[0]
            if not any(top == r and re.search(rx, path) for r, rx in picks):
                continue
            if "/enclosure/" in path:
                continue
            parent = re.sub(r"/\{[^}]+\}$", "", path)
            row = rows.setdefault(parent, {"r": parent.lstrip("/"), "b": base})
            is_item = parent != path
            if is_item:
                row["id"] = re.search(r"\{([^}]+)\}$", path).group(1)
            row["item_ops" if is_item else "ops"] = " ".join(m.upper() for m in ("get", "post", "patch", "put", "delete") if m in item)
            f = row.setdefault("_f", {})
            for m, flag in (("post", "c"), ("patch", "u"), ("get", "r")):
                op = item.get(m)
                if not op:
                    continue
                if any(p.get("name") == "Effective-Of" for p in map(ref, op.get("parameters", []))):
                    row["dated"] = True
                if m == "get":
                    got, req = response(op), set()
                    if not is_item:
                        row["finders"] = finders({"parameters": [ref(p) for p in op.get("parameters", [])]})
                else:
                    got, req = props(op.get("requestBody"))
                    media = ref(op.get("requestBody")).get("content") or {}
                    if "/action/" in path:
                        row["media"] = next(iter(media), "")
                        row["about"] = plain(op.get("description"), 200)
                for k, v in got.items():
                    if k in ("links", "@context"):
                        continue
                    e = f.setdefault(k, [v, set()])
                    e[1].add(flag + ("*" if k in req else ""))
        result = []
        for key in sorted(rows):
            row = rows[key]
            f = row.pop("_f")
            row["fields"] = {}
            for k, (v, flags) in f.items():
                shown = "".join(x for x in ("c*", "c", "u*", "u") if x in flags) or "r"
                row["fields"][k] = describe(k, v, f"[{shown}]")
            result.append({k: v for k, v in row.items() if v})
        write(out / "rest" / f"{shard}.jsonl", result)
    print(product, "REST spec version", spec["info"].get("version"))


# ---------- tables ----------

FLEX = re.compile(r"^(?:.*_)?(?:ATTRIBUTE|INFORMATION|SEGMENT|ATTRIBUTE_NUMBER|ATTRIBUTE_DATE|INFORMATION_NUMBER"
                  r"|INFORMATION_DATE|ATTRIBUTE_TIMESTAMP|INFORMATION_TIMESTAMP)(?:_?\d+)$")
WHO = {"LAST_UPDATE_DATE", "LAST_UPDATED_BY", "LAST_UPDATE_LOGIN", "CREATED_BY", "CREATION_DATE", "OBJECT_VERSION_NUMBER",
       "REQUEST_ID", "JOB_DEFINITION_NAME", "JOB_DEFINITION_PACKAGE"}


def sections(page):
    """{heading: [row cells]} for every table on a Tables-and-Views page."""
    text, out = page.read_text("utf-8"), {}
    for m in re.finditer(r"<table.*?</table>", text, re.S):
        heads = re.findall(r"<h\d[^>]*>(.*?)</h\d>", text[:m.start()], re.S)
        rows = [[plain(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
                for tr in re.findall(r"<tr.*?</tr>", m.group(0), re.S)]
        out[plain(heads[-1]) if heads else ""] = rows
    return out


def tables(cfg, out):
    where = {}
    for local, folder in BOOKS.items():
        for href, text in links(fetch(SAAS + folder + "/toc.htm", local + "/toc.htm")):
            where.setdefault(text, (SAAS + folder + "/" + href, local + "/" + href))
    for shard, names in cfg["tables"].items():
        names = names.split()
        missing = [n for n in names if n not in where]
        if missing:
            print("NOT IN ANY TABLE BOOK", missing)
        names = [n for n in names if n in where]
        with ThreadPoolExecutor(8) as pool:
            pages = list(pool.map(lambda n: fetch(*where[n]), names))
        rows = []
        for name, page in zip(names, pages):
            sec = sections(page)
            text = page.read_text("utf-8")
            m = re.search(r"</h\d>\s*(?:<[^>]+>\s*)*([^<]{25,})", text[text.find("<h1"):])
            row = {"t": name, "about": plain(m.group(1), 260) if m else "", "pk": "", "cols": {}}
            flex = set()
            for head, body in sec.items():
                low = head.lower()
                if low == "primary key" and len(body) > 1:
                    row["pk"] = body[1][1]
                elif low == "columns":
                    if len(body[0]) == 1:  # a view: column names only
                        row["view"] = True
                        row["cols"] = {c: "" for c in re.split(r"[\s,]+", " ".join(r[0] for r in body[1:])) if c and c not in WHO}
                        continue
                    h = {c.lower(): i for i, c in enumerate(body[0])}
                    for r in body[1:]:
                        col = r[0]
                        fx = r[h["flexfield-mapping"]] if "flexfield-mapping" in h and len(r) > h["flexfield-mapping"] else ""
                        if FLEX.match(col):
                            flex.add(fx or re.sub(r"\d+$", "n", col))
                            continue
                        if col in WHO:
                            continue
                        cell = lambda k: r[h[k]] if k in h and h[k] < len(r) else ""
                        size = cell("length") or cell("precision")
                        kind = (cell("datatype") + (f"({size})" if size else "") + ("*" if cell("not-null") == "Yes" else ""))
                        row["cols"][col] = f"{kind} {plain(cell('comments'), 110)}".strip()
                elif low == "foreign keys":
                    # the page lists inbound keys too; column comments already name most parents
                    row["fk"] = [f"{r[2]} -> {r[1].upper()}" for r in body[1:] if len(r) > 2 and r[0].upper() == name]
                elif low == "indexes":
                    row["idx"] = [f"{r[3] if len(r) > 3 else r[-1]}{' UNIQUE' if r[1].lower() == 'unique' else ''}" for r in body[1:] if len(r) > 2]
            if flex:
                row["flex"] = sorted(flex)
            rows.append({k: v for k, v in row.items() if v})
        write(out / "tables" / f"{shard}.jsonl", rows)


# ---------- HDL ----------

def hdl(cfg, out):
    toc = [h for h, _ in links(fetch(DOCS + "fahbo/toc.htm", "fahbo/toc.htm"))]
    jobs = []
    for first, last in cfg["hdl"]:
        jobs += [("fahbo/" + h, "fahbo/" + h) for h in toc[toc.index(first):toc.index(last) + 1]]
    jobs += [(u, u.replace("/", "_") if u.endswith("/") else u) for u in cfg.get("hdl_extra", [])]
    with ThreadPoolExecutor(6) as pool:
        pages = list(pool.map(lambda j: fetch(DOCS + j[0], j[1]), jobs))
    found = {}
    for (url, _), page in zip(jobs, pages):
        text = re.sub(r"</(p|tr|li|h\d|div|pre)>|<br\s*/?>", "\n", re.sub(r"\s+", " ", page.read_text("utf-8", "replace")))
        text = re.sub(r"[ \t]*\|[ \t]*", "|", html.unescape(re.sub(r"<[^>]+>", "", text)))
        for name, attrs in re.findall(r"METADATA\|(\w+)\|([^\n]*?)(?=\s?(?:MERGE|DELETE|METADATA|COMMENT)\b|\n|$)", text):
            row = found.setdefault(name, {"c": name, "attrs": set(), "src": set()})
            row["attrs"].update(a.strip() for a in attrs.split("|") if re.fullmatch(r"[A-Za-z]\w*(\(\w+\))?", a.strip()))
            row["src"].add(url)
    write(out / "hdl" / "components.jsonl",
          [{"c": r["c"], "attrs": sorted(r["attrs"]), "src": sorted(r["src"])[:4]} for _, r in sorted(found.items())])


# ---------- FBDI ----------

def control(text):
    """[(table, record condition, [csv columns in order], [columns the loader fills itself])] from a SQL*Loader control file."""
    text = re.sub(r"(?m)^\s*--.*$", "", text)
    result = []
    for part in re.split(r"(?i)\binto\s+table\s+", text)[1:]:
        table = re.match(r'"?([\w.$]+)', part).group(1).upper()
        body, depth, quote, item, items = part[part.index("(", part.upper().find("NULLCOLS") if "NULLCOLS" in part.upper() else 0) + 1:], 0, "", "", []
        for ch in body:
            if quote:
                quote = "" if ch == quote else quote
            elif ch in "\"'":
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                if depth == 0:
                    break
                depth -= 1
            elif ch == "," and depth == 0:
                items.append(item)
                item = ""
                continue
            item += ch
        items.append(item)
        when = re.search(r"(?i)\bwhen\b\s+(.*?)\s+fields\b", part[:part.index("(")], re.S)
        csv, auto = [], []
        for it in items:
            it = re.sub(r"--[^\n]*", "", it).strip()
            m = re.match(r'"?(\w+)"?\s*(.*)', it, re.S)
            if not m:
                continue
            col, rest_ = m.group(1).upper(), m.group(2)
            if re.match(r"(?i)(constant|expression|sequence|recnum|sysdate)\b", rest_):
                auto.append(col)
            else:
                mask = re.search(r"(?i)to_(?:date|timestamp)\s*\([^,]*,\s*'([^']+)'", rest_)
                csv.append(col + (f" {mask.group(1)}" if mask else ""))
        result.append((table, when and when.group(1).strip(), csv, auto))
    return result


def fbdi(cfg, out):
    rows = []
    for product, wanted in cfg["fbdi"].items():
        toc = {t: h for h, t in links(fetch(SAAS + FBDI[product] + "/toc.htm", FBDI[product] + "/toc.htm"))}
        for title in wanted:
            if title not in toc:
                print("NOT IN FBDI GUIDE", title)
                continue
            page = fetch(SAAS + FBDI[product] + "/" + toc[title], FBDI[product] + "/" + toc[title]).read_text("utf-8", "replace")
            flat = plain(re.sub(r"<(script|style).*?</\1>", " ", page, flags=re.S))
            ucm = re.search(r"UCM account:?\s*(\S+)", flat)
            job = re.search(r"Scheduled process(?:es)?\s+(.*?)\s+Tables?\b", flat)
            tpl = re.search(r'href="([^"]+\.xlsm)"', page)
            for url in dict.fromkeys(re.findall(r'href="([^"]+\.ctl)"', page)):
                name = url.rsplit("/", 1)[1]
                try:
                    fetch(url, "ctl/" + name)
                except urllib.error.HTTPError as e:
                    print("ORACLE LINK IS BROKEN", e.code, url)
                    continue
                for table, when, csv, auto in control(fetch(url, "ctl/" + name).read_text("latin-1")):
                    rows.append({k: v for k, v in {"i": title, "t": table, "when": when, "ctl": name, "template": tpl and tpl.group(1),
                                 "ucm": ucm and ucm.group(1), "job": job and job.group(1)[:120], "csv": csv, "auto": auto}.items() if v})
    write(out / "fbdi" / "files.jsonl", rows)


# ---------- package ----------

def package(skill):
    src = ROOT / "Skills" / skill
    head = re.match(r"---\n(.*?)\n---\n", (src / "SKILL.md").read_text("utf-8"), re.S).group(1)
    name = re.search(r"^name:\s*(\S+)", head, re.M).group(1)
    desc = re.search(r"^description:\s*(.+)", head, re.M).group(1)
    assert name == skill and re.fullmatch(r"[a-z0-9-]{1,64}", name), "name must match the folder"
    assert len(desc) <= 1024 and "<" not in desc, f"description is {len(desc)} characters (limit 1024) or has a tag"
    import shutil
    dist = ROOT / "dist" / f"{skill}.zip"
    dist.parent.mkdir(exist_ok=True)
    files = sorted(p for p in src.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    with zipfile.ZipFile(dist, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, f"{skill}/{p.relative_to(src).as_posix()}")
    shutil.copyfile(dist, dist.with_suffix(".skill"))  # same archive; Claude opens .skill files directly
    print(f"{dist.relative_to(ROOT)}: {len(files)} files, {dist.stat().st_size // 1024} KB, description {len(desc)} characters")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("refs", "zip") or sys.argv[2] not in AREAS:
        sys.exit(__doc__)
    if sys.argv[1] == "zip":
        package(sys.argv[2])
    else:
        cfg, out = AREAS[sys.argv[2]], ROOT / "Skills" / sys.argv[2] / "references"
        for layer, step in (("rest", rest), ("tables", tables), ("hdl", hdl), ("fbdi", fbdi)):
            if layer in cfg:
                step(cfg, out)
        (out.parent / "scripts").mkdir(exist_ok=True)
        (out.parent / "scripts" / "fusion.py").write_text((HERE / "fusion.py").read_text("utf-8"), "utf-8", newline="\n")
