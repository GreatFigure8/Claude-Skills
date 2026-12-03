#!/usr/bin/env python3
"""RAID log helper for the ePlus RAID skill.

Commands
  read   --log LOG                      Summarise the existing RAID log (rows, column check, hygiene flags)
  dupes  --log LOG --candidates C.json  Shortlist possible duplicates for candidate items
  text   --file FILE                    Print a transcript or notes file (.txt .vtt .md .docx) as plain text
  build  --spec SPEC.json --out OUT.xlsx [--log LOG] [--allow-column-mismatch]
                                        Validate the spec, write the workbook, and copy the
                                        transcripts into a folder beside it

The duplicate shortlist is only a first pass on wording. The final call on whether two
items are the same is a judgment about meaning, made by reading both.
"""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE.parent / "assets" / "config.json"

STOP = set("""the a an and or of to for in on with by is are be will need needs must should from at as
that this it its into within between vs versus via per not can may also have has what which who how
their they them there team need needed currently current""".split())

DISPOSITIONS = ["New item", "Consolidated into new item", "Already in Integrated RAID Log",
                "Not added (completed)", "Not added (your decision)", "Pending your decision"]

# "RAID 12", "RAID-12", "RAID #12", but not a date such as "RAID_2026-09-30"
ID_PAT = re.compile(r"\bRAID[\s#_-]*\d{1,5}\b(?![-/.]\d)", re.I)
VTT_TS = re.compile(r"(?:(\d{2,}):)?(\d{2}):(\d{2})\.\d+\s+-->")


# ---------------------------------------------------------------- helpers
def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def blank(v):
    return v is None or (isinstance(v, str) and v.strip() == "") or (isinstance(v, float) and v != v)


def text(v):
    if v is None:
        return ""
    if isinstance(v, (dt.date, dt.datetime)):
        return v.strftime("%Y-%m-%d")
    return str(v).strip()


def iso_date(v):
    """A date as YYYY-MM-DD, whatever the export gave (Excel date, 07/14/26, 2026-07-14).
    Returns the text unchanged if it isn't a recognisable date."""
    if blank(v):
        return ""
    if isinstance(v, (dt.date, dt.datetime)):
        return v.strftime("%Y-%m-%d")
    s = str(v).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%y", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return s


def is_iso(v):
    try:
        dt.date.fromisoformat(str(v))
        return True
    except ValueError:
        return False


def norm_title(s):
    """Titles identify items, so compare them ignoring case and spacing."""
    return " ".join(text(s).split()).casefold()


def load_log(path):
    import pandas as pd
    p = Path(path)
    if p.suffix.lower() == ".csv":
        df = pd.read_csv(p, dtype=object, keep_default_na=False)
    else:
        xl = pd.ExcelFile(p)
        wanted = [cfgv().get("output_format", {}).get("sheet_name"), "Integrated RAID Log", "RAID Log"]
        sheet = next((s for s in wanted if s and s in xl.sheet_names), xl.sheet_names[0])
        df = pd.read_excel(p, sheet_name=sheet, dtype=object)
    df.columns = [str(c).strip() for c in df.columns]
    rows = []
    for rec in df.to_dict("records"):
        rec = {k: (None if blank(v) else v) for k, v in rec.items()}
        if any(v is not None for v in rec.values()):
            rows.append(rec)
    return list(df.columns), rows


def read_vtt(lines):
    """Spoken lines of a WebVTT file, each cue's first line prefixed with [HH:MM:SS].
    Drops the header, NOTE blocks and cue identifiers (Teams writes one above each timestamp)."""
    out, stamp, in_note = [], None, False
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            in_note = False
            continue
        if in_note:
            continue
        prev_blank = i == 0 or not lines[i - 1].strip()
        if i == 0 and s.startswith("WEBVTT"):
            continue
        if prev_blank and (s == "NOTE" or s.startswith(("NOTE ", "NOTE\t"))):
            in_note = True
            continue
        m = VTT_TS.match(s)
        if m:
            stamp = f"{m.group(1) or '00'}:{m.group(2)}:{m.group(3)}"
            continue
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if prev_blank and VTT_TS.match(nxt):
            continue  # cue identifier
        txt = re.sub(r"<v ([^>]+)>", r"\1: ", s)
        txt = re.sub(r"</?[a-zA-Z][^>]*>", "", txt).strip()
        if not txt:
            continue
        out.append(f"[{stamp}] {txt}" if stamp else txt)
        stamp = None
    return out


def read_source_text(path):
    """Plain text of a transcript or notes file, one list item per line."""
    p = Path(path)
    suf = p.suffix.lower()
    if suf == ".docx":
        import docx
        d = docx.Document(str(p))
        lines = [para.text for para in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                lines.append(" | ".join(c.text.strip() for c in row.cells))
    else:
        lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        if suf == ".vtt":
            lines = read_vtt(lines)
    return [ln.rstrip() for ln in lines if ln.strip()]


def cmd_text(args):
    for ln in read_source_text(args.file):
        print(ln)


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


def similarity(a, b):
    ta = tokens(a["short"] + " " + a["description"])
    tb = tokens(b["short"] + " " + b["description"])
    if not ta or not tb:
        return 0.0
    inter = len(ta & tb)
    jac = inter / len(ta | tb)
    contain = inter / min(len(ta), len(tb))
    sr = SequenceMatcher(None, a["short"].lower(), b["short"].lower()).ratio()
    score = 0.45 * contain + 0.25 * jac + 0.30 * sr
    if a.get("module") and a.get("module") == b.get("module"):
        score += 0.10
    return round(min(score, 1.0), 3)


_CFG = None


def cfgv():
    global _CFG
    if _CFG is None:
        _CFG = load_config()
    return _CFG


def TITLE():
    return cfgv()["title_col"]


def DESC():
    return cfgv()["description_col"]


def DATE_ID():
    return cfgv()["date_identified_col"]


def as_item(r):
    return {
        "date_identified": iso_date(r.get(DATE_ID())),
        "type": text(r.get("RAID Type")),
        "status": text(r.get("Status")),
        "workstream": text(r.get("Workstream")),
        "pod": text(r.get("Pod")),
        "module": text(r.get("Module")),
        "short": text(r.get(TITLE())),
        "description": text(r.get(DESC())),
        "mitigation_plan": text(r.get("Mitigation Plan")),
        "resolution": text(r.get("Resolution")),
        "notes": text(r.get("Notes")),
    }


# ---------------------------------------------------------------- read
def cmd_read(args):
    cfg = cfgv()
    cols, rows = load_log(args.log)
    missing = [c for c in cfg["columns"] if c not in cols]
    extra = [c for c in cols if c not in cfg["columns"]]
    hygiene = []
    closed = set(cfg["closed_statuses"])
    open_dec = [r for r in rows if text(r.get("RAID Type")) == "Decision" and text(r.get("Status")) not in closed]
    if open_dec:
        hygiene.append(f"{len(open_dec)} existing Decision rows are still open (Not Started / Open / In Progress). "
                       "Check new decisions against them: a session that settles one is an update, not a new row.")
    for r in rows:
        t = text(r.get(TITLE()))
        if not text(r.get("Status")):
            hygiene.append(f"'{t}': Status is blank.")
        if not t:
            hygiene.append(f"Row with Description '{text(r.get(DESC()))[:60]}…' has no Title.")
    counts = Counter(norm_title(r.get(TITLE())) for r in rows if text(r.get(TITLE())))
    shown = set()
    for r in rows:
        t = text(r.get(TITLE()))
        k = norm_title(t)
        if t and counts[k] > 1 and k not in shown:
            shown.add(k)
            hygiene.append(f"'{t}': Title is used by {counts[k]} existing rows; "
                           f"identify these rows by Title plus {DATE_ID()}.")
    for c in cfg["picklists"]:
        if c in cols:
            allowed = cfg["picklists"][c]
            seen_vals = {text(r.get(c)) for r in rows if text(r.get(c))}
            extra_vals = sorted(v for v in seen_vals if allowed and v not in allowed)
            if extra_vals:
                hygiene.append(f"Column '{c}' has values not in the skill's value set: {extra_vals}")
    out = {
        "row_count": len(rows),
        "missing_columns": missing,
        "unexpected_columns": extra,
        "hygiene_flags": hygiene,
        "rows": [as_item(r) for r in rows],
    }
    print(json.dumps(out, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- dupes
def cmd_dupes(args):
    _, rows = load_log(args.log) if args.log else ([], [])
    existing = [as_item(r) for r in rows]
    cands = read_json(args.candidates)
    for c in cands:
        c.setdefault("module", "")
        c["short"] = c.get("short", "") or ""
        c["description"] = c.get("description", "") or ""
    report = []
    for i, c in enumerate(cands):
        hits = []
        for e in existing:
            s = similarity(c, e)
            if s >= args.threshold:
                hits.append({"against": "existing", "short": e["short"], "date_identified": e["date_identified"],
                             "score": s, "status": e["status"], "type": e["type"]})
        for j, o in enumerate(cands):
            if j == i:
                continue
            s = similarity(c, o)
            if s >= args.threshold:
                hits.append({"against": "candidate", "short": o["short"], "score": s})
        hits.sort(key=lambda h: -h["score"])
        report.append({"candidate": c.get("key", i), "short": c["short"], "matches": hits[: args.top]})
    print(json.dumps(report, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- build
def split_names(v):
    return [] if blank(v) else [n.strip() for n in re.split(r"[;,]", str(v)) if n.strip()]


def canonical_hackett(cfg):
    names = {}
    for full, aliases in cfg["hackett_team"].items():
        names[full.lower()] = full
        for a in aliases:
            names[a.lower()] = full
    return names


def validate(spec, cfg, log_rows):
    errors, warnings = [], []
    cols = set(cfg["columns"])
    date_cols = set(cfg["date_columns"])
    hackett = canonical_hackett(cfg)
    hackett_full = set(cfg["hackett_team"].keys())
    DEFAULT_BASIS = "Default owner by workstream"

    def org_of(nm):
        # Hackett if on the Hackett team list; everyone else is recorded as ePlus
        if nm in hackett_full or nm.lower() in hackett:
            return cfg["hackett_org"]
        return cfg["client_org"]

    existing_by_title = {}
    for r in log_rows:
        if text(r.get(TITLE())):
            existing_by_title.setdefault(norm_title(r.get(TITLE())), []).append(r)
    new_titles = {norm_title(i.get(TITLE())) for i in spec.get("new_items", []) if text(i.get(TITLE()))}
    seen = set()
    formula_used = set()
    closed = set(cfg["closed_statuses"])

    for n, item in enumerate(spec.get("new_items", []), 1):
        rid = text(item.get(TITLE())) or f"(item {n})"
        tag = f"'{rid}'"
        for k in item:
            if k not in cols:
                errors.append(f"{tag}: unknown column '{k}'")
        for c in cfg["required"]:
            if blank(item.get(c)):
                errors.append(f"{tag}: required column '{c}' is blank")
        for c in cfg["always_blank"]:
            if not blank(item.get(c)):
                errors.append(f"{tag}: '{c}' must be left blank")
        for c, allowed in cfg["picklists"].items():
            v = item.get(c)
            if blank(v):
                continue
            if not allowed:
                errors.append(f"{tag}: '{c}' has no confirmed values yet, so it must stay blank (ask the user)")
            elif v not in allowed:
                errors.append(f"{tag}: '{c}' value '{v}' is not in the picklist")
        for c in cfg.get("formula_columns", []):
            if not blank(item.get(c)):
                formula_used.add(c)
        for c in cfg["checkbox_columns"]:
            v = item.get(c)
            if not blank(v) and v is not True:
                errors.append(f"{tag}: checkbox '{c}' must be true or omitted (got {v!r})")
        for c in cfg["date_columns"]:
            v = item.get(c)
            if not blank(v) and not is_iso(v):
                errors.append(f"{tag}: '{c}' must be YYYY-MM-DD (got {v!r})")
        key = norm_title(rid)
        if key in seen:
            errors.append(f"{tag}: Title used twice in this batch (it identifies the item, so make each unique)")
        seen.add(key)
        if key in existing_by_title:
            errors.append(f"{tag}: an existing row has the same Title (ignoring case and spacing); "
                          "check for a duplicate or make it distinct")

        typ, st = item.get("RAID Type"), item.get("Status")
        tname = typ or "item"
        if typ == "Decision":
            if st in closed and st not in cfg["decision_closed_statuses"]:
                errors.append(f"{tag}: an agreed Decision's Status must be one of {cfg['decision_closed_statuses']}")
            if st in closed and blank(item.get("Resolution")):
                errors.append(f"{tag}: agreed Decision needs a Resolution stating what was decided")
            if st in closed and blank(item.get("Date Closed")):
                errors.append(f"{tag}: agreed Decision needs a Date Closed (the date of the session that agreed it)")
        else:
            if st in closed and not (typ == "Risk" and st == "Accepted"):
                warnings.append(f"{tag}: {tname} is '{st}'. Only agreed decisions and accepted risks should be closed on a new row")
            if st in closed and blank(item.get("Date Closed")):
                warnings.append(f"{tag}: Status '{st}' but no Date Closed")
        if st in cfg.get("existing_rows_only_statuses", []):
            errors.append(f"{tag}: '{st}' is only for updating existing rows, not new items")
        if st == "Accepted" and typ != "Risk":
            errors.append(f"{tag}: 'Accepted' is for Risks the session agreed to accept; an agreed Decision is 'Closed / Resolved'")
        if st not in closed and not blank(item.get("Date Closed")):
            errors.append(f"{tag}: Date Closed is filled but Status '{st}' is not a closed status")
        if not blank(item.get("SR Status")) and blank(item.get("Oracle SR/Note Number")):
            warnings.append(f"{tag}: SR Status filled but no Oracle SR/Note Number")
        if st not in closed and not blank(item.get("Resolution")):
            warnings.append(f"{tag}: open item has a Resolution")
        # type-specific rating columns
        if not blank(item.get("Severity (Issue Only)")) and typ != "Issue":
            errors.append(f"{tag}: Severity is for Issues only")
        if not blank(item.get("Probability (Risk Only)")) and typ != "Risk":
            errors.append(f"{tag}: Probability is for Risks only")
        if typ == "Risk":
            for c in ("Impact", "Probability (Risk Only)"):
                if blank(item.get(c)):
                    warnings.append(f"{tag}: Risk has no {c} (flag it)")
        if typ == "Issue":
            for c in ("Impact", "Severity (Issue Only)"):
                if blank(item.get(c)):
                    warnings.append(f"{tag}: Issue has no {c} (flag it)")
        if blank(item.get("Criticality")):
            warnings.append(f"{tag}: Criticality is blank (rate it, or flag why it can't be rated)")
        if typ in ("Action", "Decision", "Assumption") and not blank(item.get("Impact")):
            warnings.append(f"{tag}: Impact is filled on a {typ}; it's normally used on Risks and Issues")
        if typ not in ("Risk", "Issue") and not blank(item.get("Mitigation Plan")):
            warnings.append(f"{tag}: Mitigation Plan is filled on a {tname}; it's normally used on Risks and Issues")

        if cfg.get("current_phase") and not blank(item.get("Project Phase")) and item.get("Project Phase") != cfg["current_phase"]:
            warnings.append(f"{tag}: Project Phase is '{item.get('Project Phase')}' but the program is in '{cfg['current_phase']}'")
        kdd_opts = [c for c in cols if c.startswith("KDD_Option") and not blank(item.get(c))]
        if kdd_opts and item.get("KDD") is not True:
            warnings.append(f"{tag}: KDD options filled but KDD box not ticked")

        ho, at, org = item.get("Hackett Owner"), item.get("Assigned To"), item.get("Assigned Org")
        for nm in split_names(ho):
            if nm not in hackett_full:
                errors.append(f"{tag}: Hackett Owner '{nm}' is not on the Hackett team list")
        at_names = split_names(at)
        if at_names:
            orgs = {org_of(nm) for nm in at_names}
            if len(orgs) > 1:
                errors.append(f"{tag}: Assigned To mixes people from {sorted(orgs)}; use one org and put others in Notes as co-owners")
            want = next(iter(orgs))
            if not blank(org) and len(orgs) == 1 and org != want:
                errors.append(f"{tag}: Assigned Org '{org}' does not match Assigned To '{at}' ({want})")
            for nm in at_names:
                if nm.lower() in hackett and nm not in hackett_full:
                    warnings.append(f"{tag}: Assigned To '{nm}' should use the full name '{hackett[nm.lower()]}'")
        elif typ == "Action":
            warnings.append(f"{tag}: Action has no Assigned To (flag it for the user)")

        short = text(item.get(TITLE()))
        if len(short.split()) > cfg["short_description_max_words"]:
            warnings.append(f"{tag}: Title is {len(short.split())} words")
        desc = text(item.get(DESC()))
        sentences = [s for s in re.split(r"(?<=[.!?])\s+", desc) if s]
        if len(sentences) > cfg["description_max_sentences"]:
            warnings.append(f"{tag}: Description is {len(sentences)} sentences")

    # people traceability. A person may be listed more than once, with a different Basis each time
    # (e.g. stated in the session for one item, default owner on another).
    PERSON_FIELDS = cfg["person_columns"]
    BASIS = {"Stated in session", "Completed from past material",
             "Proposed owner – confirmed by user", DEFAULT_BASIS, "Needs confirmation"}
    people = {}
    for x in spec.get("people", []):
        name = text(x.get("Resolved Name"))
        people.setdefault(name, set()).add(x.get("Basis"))
        if x.get("Basis") not in BASIS:
            errors.append(f"people: '{name}' has Basis '{x.get('Basis')}', expected one of {sorted(BASIS)}")
        if x.get("Org") not in (cfg["hackett_org"], cfg["client_org"]):
            errors.append(f"people: '{name}' has Org '{x.get('Org')}', expected Hackett or ePlus (everyone who isn't Hackett is ePlus)")
        if name in hackett_full and x.get("Org") != cfg["hackett_org"]:
            errors.append(f"people: '{name}' is on the Hackett team list but Org is '{x.get('Org')}'")
        if name not in hackett_full and x.get("Org") == cfg["hackett_org"]:
            errors.append(f"people: '{name}' is marked Hackett but isn't on the Hackett team list")
        if blank(x.get("Source")):
            errors.append(f"people: '{name}' has no Source")
    contact_rows = cfg.get("contacts", {}).get("people", [])
    contacts = {x["Name"] for x in contact_rows}
    for x in contact_rows:
        if (x.get("Organization") or x.get("Org")) == cfg["hackett_org"] and x["Name"] not in hackett_full:
            warnings.append(f"config: '{x['Name']}' is Hackett in RAID_Contacts but not in hackett_team, so the build "
                            "records them as ePlus while the sheet shows Hackett; add them to hackett_team")
    for item in spec.get("new_items", []):
        rid = text(item.get(TITLE()))
        for f in PERSON_FIELDS:
            for nm in split_names(item.get(f)):
                if nm.upper() == "TBD":
                    continue
                if nm not in people:
                    errors.append(f"'{rid}': '{f}' name '{nm}' is not on the people list (Names & Owners tab)")
                elif "Needs confirmation" in people[nm]:
                    warnings.append(f"'{rid}': '{f}' uses '{nm}', whose name still needs confirmation")
                if contacts and nm not in contacts:
                    warnings.append(f"'{rid}': '{f}' name '{nm}' is not in RAID_Contacts, "
                                    "so the sheet's lookups will show 'Not in Contacts' (flag it)")
    for u in spec.get("updates", []):
        if u.get("Field") in PERSON_FIELDS:
            for nm in split_names(u.get("Proposed Value")):
                if nm.upper() != "TBD" and nm not in people:
                    errors.append(f"update '{text(u.get('Existing Item'))}': name '{nm}' is not on the people list")

    # default owners: only where the item carries a "Default Owner" note, and only per the rules
    d = cfg.get("default_owners", {})
    defaulted = {norm_title(n.get("Item")) for n in spec.get("review_notes", []) if n.get("Note Type") == "Default Owner"}
    default_names = set()
    for item in spec.get("new_items", []):
        rid = text(item.get(TITLE()))
        if norm_title(rid) not in defaulted:
            continue
        mod, ws = item.get("Module"), item.get("Workstream")
        allowed = []
        if mod in d.get("by_module", {}):
            allowed.append(sorted(d["by_module"][mod]))
        if mod in d.get("technical_modules", []):
            allowed += [sorted(x) for x in d.get("functional_owner_sets", [])]
        if ws in d.get("by_workstream", {}):
            allowed.append(sorted(d["by_workstream"][ws]))
        got = sorted(split_names(item.get("Assigned To")))
        default_names.update(got)
        if not allowed:
            errors.append(f"'{rid}': neither Module '{mod or ''}' nor Workstream '{ws or ''}' has a default owner, "
                          "so the owner must come from a source or the user")
        elif got not in allowed:
            errors.append(f"'{rid}': default owner {got} doesn't match the rules for Module '{mod or ''}' / "
                          f"Workstream '{ws or ''}' (allowed: {allowed})")
        elif sorted(split_names(item.get("Hackett Owner"))) != got:
            errors.append(f"'{rid}': Hackett Owner must match the default Assigned To {got}")
        for nm in got:
            if nm in people and DEFAULT_BASIS not in people[nm]:
                warnings.append(f"'{rid}': '{nm}' is a default owner here but has no people entry with Basis '{DEFAULT_BASIS}'")
    for name, bases in people.items():
        if DEFAULT_BASIS in bases and name not in default_names:
            warnings.append(f"people: '{name}' has Basis '{DEFAULT_BASIS}' but isn't Assigned To on any item with a Default Owner note")

    if formula_used:
        warnings.append("Populated columns that are column formulas in Smartsheet (values won't take on paste): "
                        + ", ".join(sorted(formula_used)))

    # sessions, sources and review notes
    sessions = {text(x.get("Session")) for x in spec.get("sessions", [])}
    if not sessions:
        errors.append("No sessions listed: every run must record the sessions reviewed")
    notes = spec.get("review_notes", [])
    sourced = {norm_title(n.get("Item")) for n in notes if n.get("Note Type") == "Source"}
    for item in spec.get("new_items", []):
        rid = text(item.get(TITLE()))
        if norm_title(rid) not in sourced:
            errors.append(f"'{rid}': no Source note tracing it to a session")
    update_titles = {norm_title(u.get("Existing Item")) for u in spec.get("updates", [])}
    for t in sorted({text(u.get("Existing Item")) for u in spec.get("updates", [])}):
        if norm_title(t) not in sourced:
            warnings.append(f"update '{t}': no Source note for this update")
    known_items = new_titles | update_titles | {norm_title(x.get("Candidate")) for x in spec.get("duplicates", [])}
    for n in notes:
        if sessions and text(n.get("Session")) not in sessions:
            errors.append(f"review note for '{text(n.get('Item'))}': session '{n.get('Session')}' is not in the sessions list")
        if text(n.get("Item")) and norm_title(n.get("Item")) not in known_items:
            warnings.append(f"review note Item '{text(n.get('Item'))}' doesn't match any new item, update or duplicate "
                            "(check the Title is spelled the same)")
    for s in spec.get("sessions", []):
        name = text(s.get("Session"))
        got = len({norm_title(n.get("Item")) for n in notes if n.get("Note Type") == "Source"
                   and text(n.get("Session")) == name and norm_title(n.get("Item")) in new_titles})
        stated = s.get("New Items")
        if not blank(stated) and str(stated).strip() != str(got):
            warnings.append(f"session '{name}': New Items is {stated} but {got} new item(s) have a Source note from it")
    for t in spec.get("transcripts", []):
        if not Path(str(t.get("path", ""))).exists():
            errors.append(f"transcript file not found: {t.get('path')}")
        if sessions and text(t.get("Session")) not in sessions:
            errors.append(f"transcript '{t.get('path')}': session '{t.get('Session')}' is not in the sessions list")

    # no RAID numbers anywhere (a verbatim quote in a Source note only warns)
    for section in ("new_items", "updates", "duplicates", "review_notes", "people", "sessions", "reconciliation"):
        for row in spec.get(section, []):
            for k, v in row.items():
                if isinstance(v, str) and ID_PAT.search(v):
                    msg = (f"{section}: '{k}' refers to a RAID number ('{ID_PAT.search(v).group(0)}'). "
                           "RAID IDs are reassigned in Smartsheet; refer to items by Title")
                    quote = section == "review_notes" and row.get("Note Type") == "Source" and k == "Detail"
                    (warnings if quote else errors).append(msg + (" (allowed only inside a verbatim quote)" if quote else ""))

    # updates must point at exactly one existing row
    for u in spec.get("updates", []):
        rid, field = text(u.get("Existing Item")), u.get("Field")
        v = u.get("Proposed Value")
        di = u.get("Date Identified")
        if not blank(di) and not is_iso(di):
            errors.append(f"update '{rid}': Date Identified must be YYYY-MM-DD (got {di!r})")
        if field not in cols:
            errors.append(f"update '{rid}': unknown field '{field}'")
            continue
        if field in cfg["always_blank"]:
            errors.append(f"update '{rid}': '{field}' is a formula/blank column and cannot be updated")
        if field in cfg["picklists"] and not blank(v) and v not in cfg["picklists"][field]:
            errors.append(f"update '{rid}': proposed '{field}' value '{v}' is not in the picklist")
        if field in date_cols and not blank(v) and not is_iso(v):
            errors.append(f"update '{rid}': proposed '{field}' must be YYYY-MM-DD (got {v!r})")
        if not log_rows:
            continue
        matches = existing_by_title.get(norm_title(rid), [])
        if not matches:
            errors.append(f"update '{rid}': no existing row has this Title")
            continue
        if len(matches) > 1:
            matches = [r for r in matches if iso_date(r.get(DATE_ID())) == iso_date(di)]
            if len(matches) != 1:
                errors.append(f"update '{rid}': more than one existing row has this Title; give the Date Identified "
                              f"of the one meant (got {di!r}, which matches {len(matches)})")
                continue

        def cmp(x, is_date=field in date_cols):
            t = iso_date(x) if is_date else text(x)
            t = " ".join(t.split()).casefold()
            return "" if t in ("false", "0") else t

        if cmp(matches[0].get(field)) != cmp(u.get("Current Value")):
            warnings.append(f"update '{rid}': Current Value for '{field}' is {text(u.get('Current Value'))!r} "
                            f"but the log has {text(matches[0].get(field))!r}")

    # reconciliation (bringing in another log)
    recon = spec.get("reconciliation", [])
    if recon:
        for row in recon:
            ref = f"reconciliation {text(row.get('Source'))} / {text(row.get('Source Ref'))}"
            disp, maps = row.get("Disposition"), norm_title(row.get("Maps To"))
            if disp not in DISPOSITIONS:
                errors.append(f"{ref}: Disposition '{disp}' is not one of {DISPOSITIONS}")
            elif disp in DISPOSITIONS[:2] and maps not in new_titles:
                errors.append(f"{ref}: Maps To '{text(row.get('Maps To'))}' is not the Title of a new item")
            elif disp == DISPOSITIONS[2] and log_rows and maps not in existing_by_title:
                errors.append(f"{ref}: Maps To '{text(row.get('Maps To'))}' is not the Title of an existing row")
            elif disp == DISPOSITIONS[5]:
                warnings.append(f"{ref}: still 'Pending your decision'")
        per_source = Counter(text(row.get("Source")) for row in recon)
        stated = {text(s.get("Source")): s.get("Rows") for s in spec.get("reconciliation_sources", [])}
        if not stated:
            warnings.append("reconciliation: no reconciliation_sources given, so row counts per source were not checked")
        for src in sorted(set(per_source) | set(stated)):
            if src in stated and per_source.get(src, 0) != stated[src]:
                errors.append(f"reconciliation: source '{src}' has {stated[src]} rows but {per_source.get(src, 0)} "
                              "are accounted for")
            elif stated and src not in stated:
                errors.append(f"reconciliation: source '{src}' is not listed in reconciliation_sources")
    return errors, warnings


def write_workbook(spec, cfg, out):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    head_font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    head_fill = PatternFill("solid", fgColor="1F3864")
    body_font = Font(name="Arial", size=10)
    wrap = Alignment(wrap_text=True, vertical="top")
    wide = {"Description": 60, "Mitigation Plan": 45, "Resolution": 45, "Notes": 45, "Title": 38,
            "Detail": 70, "Current Value": 40, "Proposed Value": 40, "Reason": 50,
            "Candidate Description": 55, "Existing Description": 55,
            "Source Title": 50, "Maps To": 50, "Disposition": 28}

    def sheet(ws, headers, rows):
        ws.append(headers)
        for c in ws[1]:
            c.font, c.fill, c.alignment = head_font, head_fill, Alignment(wrap_text=True, vertical="center")
        for r in rows:
            vals = []
            for h in headers:
                v = r.get(h)
                if h in cfg["date_columns"] and not blank(v) and is_iso(v):
                    v = dt.date.fromisoformat(str(v))
                vals.append(None if blank(v) else v)
            ws.append(vals)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font, c.alignment = body_font, wrap
                if isinstance(c.value, dt.date):
                    c.number_format = "mm/dd/yyyy"
        for i, h in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = wide.get(h, max(12, min(24, len(h) + 2)))
        ws.freeze_panes = "A2"

    def log_sheet(ws, headers, rows):
        """Main tab: same layout and formatting as the Integrated RAID Log export."""
        of = cfg.get("output_format", {})
        hf = of.get("header_font", ["Arial", 12, True])
        bf = of.get("body_font", ["Arial", 10])
        ws.append(headers)
        for c in ws[1]:
            c.font = Font(name=hf[0], size=hf[1], bold=hf[2])
        for r in rows:
            vals = []
            for h in headers:
                v = r.get(h)
                if h in cfg["date_columns"] and not blank(v):
                    v = dt.datetime.fromisoformat(str(v))
                vals.append(None if blank(v) else v)
            ws.append(vals)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = Font(name=bf[0], size=bf[1])
                c.alignment = Alignment(horizontal="left", vertical=of.get("vertical", "center"), wrap_text=of.get("wrap", True))
                if isinstance(c.value, dt.datetime):
                    c.number_format = of.get("date_format", "MM/dd/yy")
        widths = cfg.get("column_widths", {})
        for i, h in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = widths.get(h, 13)

    wb = Workbook()
    ws = wb.active
    ws.title = cfg.get("output_format", {}).get("sheet_name", "New RAIDs")
    log_sheet(ws, cfg["columns"], spec.get("new_items", []))
    sheet(wb.create_sheet("Updates to Existing"),
          ["Existing Item", "Date Identified", "Field", "Current Value", "Proposed Value", "Reason"], spec.get("updates", []))
    sheet(wb.create_sheet("Duplicate Review"),
          ["Candidate", "Candidate Description", "Existing Item", "Existing Description", "Outcome", "Reason"],
          spec.get("duplicates", []))
    sheet(wb.create_sheet("Review Notes"),
          ["Item", "Session", "Note Type", "Detail"], spec.get("review_notes", []))
    sheet(wb.create_sheet("Names & Owners"),
          ["Name as Heard", "Resolved Name", "Org", "Role", "Source", "Basis"], spec.get("people", []))
    if spec.get("reconciliation"):
        sheet(wb.create_sheet("Source Reconciliation"),
              ["Source", "Source Ref", "Source Title", "Disposition", "Maps To", "Where", "Notes"],
              spec["reconciliation"])
    sheet(wb.create_sheet("Sessions Reviewed"),
          ["Session", "Date", "Sources Reviewed", "Location", "New Items", "Updates", "Skipped"],
          spec.get("sessions", []))
    trows = []
    for t in spec.get("transcripts", []):
        for i, ln in enumerate(read_source_text(t["path"]), 1):
            trows.append({"Session": t.get("Session"), "File": t.get("_name") or Path(t["path"]).name,
                          "Line": i, "Text": ln[:32000]})
    ws_t = wb.create_sheet("Transcripts")
    sheet(ws_t, ["Session", "File", "Line", "Text"], trows)
    ws_t.column_dimensions["D"].width = 110
    wb.save(out)


def cmd_build(args):
    cfg = cfgv()
    spec = read_json(args.spec)
    log_cols, log_rows = load_log(args.log) if args.log else ([], [])
    if log_cols:
        missing = [c for c in cfg["columns"] if c not in log_cols]
        extra = [c for c in log_cols if c not in cfg["columns"]]
        if missing or extra:
            print(f"{'WARNING' if args.allow_column_mismatch else 'ERROR'}: the log export's columns differ from "
                  f"config: missing {missing}, extra {extra}. Rows built in config's order would not line up "
                  "when pasted into the sheet.")
            if not args.allow_column_mismatch:
                print("Update 'columns' in assets/config.json to match the sheet (tell the user), or rerun with "
                      "--allow-column-mismatch if the user confirms the difference doesn't matter. Workbook not written.")
                sys.exit(1)
        elif list(log_cols) != cfg["columns"]:
            cfg["columns"] = list(log_cols)
            print("NOTE: the log export's column order differs from config; using the export's order.")
    errors, warnings = validate(spec, cfg, log_rows)
    for w in warnings:
        print("WARNING:", w)
    if errors:
        for e in errors:
            print("ERROR:", e)
        print(f"\n{len(errors)} error(s). Workbook not written.")
        sys.exit(1)
    # two sessions can have transcripts with the same file name; keep both
    used = set()
    for t in spec.get("transcripts", []):
        name = Path(t["path"]).name
        if name.lower() in used:
            name = re.sub(r"[^\w.-]+", "_", text(t.get("Session"))) + "_" + name
        used.add(name.lower())
        t["_name"] = name
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    write_workbook(spec, cfg, args.out)
    if spec.get("transcripts"):
        folder = Path(args.out).with_name(Path(args.out).stem + "_transcripts")
        folder.mkdir(parents=True, exist_ok=True)
        for t in spec["transcripts"]:
            dest = folder / t["_name"]
            shutil.copy2(t["path"], dest)
            print("Attached:", dest)
    print(f"Wrote {args.out}: {len(spec.get('new_items', []))} new, {len(spec.get('updates', []))} updates, "
          f"{len(spec.get('duplicates', []))} duplicate-review rows, {len(warnings)} warning(s).")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read"); r.add_argument("--log", required=True); r.set_defaults(f=cmd_read)
    d = sub.add_parser("dupes"); d.add_argument("--log"); d.add_argument("--candidates", required=True)
    d.add_argument("--threshold", type=float, default=0.25); d.add_argument("--top", type=int, default=5)
    d.set_defaults(f=cmd_dupes)
    t = sub.add_parser("text"); t.add_argument("--file", required=True); t.set_defaults(f=cmd_text)
    b = sub.add_parser("build"); b.add_argument("--spec", required=True); b.add_argument("--out", required=True)
    b.add_argument("--log"); b.add_argument("--allow-column-mismatch", action="store_true")
    b.set_defaults(f=cmd_build)
    args = ap.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
