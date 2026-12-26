"""Check a skill's hand-written guides against its generated reference data.  python verify.py [<skill>]

With no argument, checks every fusion-*-mgmt skill at once.

Prints every table, column, REST path, field, HDL attribute, file link and JSON body it can't match.
"""
import io
import json
import pathlib
import re
import subprocess
import sys

if len(sys.argv) < 2:
    names = sorted(d.name for d in (pathlib.Path(__file__).resolve().parents[2] / "Skills").glob("fusion-*-mgmt"))
    runs = [subprocess.Popen([sys.executable, "-X", "utf8", __file__, n]) for n in names]
    sys.exit(max([r.wait(timeout=60) for r in runs]))

SKILL = pathlib.Path(__file__).resolve().parents[2] / "Skills" / sys.argv[1]
REF = SKILL / "references"
OLD = r"hcm-\w+-(?:data|conversion)-profiling|(?:ap|ar|fa|gl)-\w+-conversion-profiling|finance-data-profiling|inventory-onhand-conversion|data-analysis-report-format"


def rows(folder):
    return [json.loads(l) for f in sorted((REF / folder).glob("*.jsonl")) for l in f.read_text("utf-8").splitlines()]


def short(p):
    return "/".join(x for x in p.split("?")[0].strip("/").split("/") if x and x != "child" and x[0] not in "{.<")


rest, tabs, hdl, fbdi = (rows(x) for x in ("rest", "tables", "hdl", "fbdi"))
WHO = {"CREATED_BY", "CREATION_DATE", "LAST_UPDATED_BY", "LAST_UPDATE_DATE", "REQUEST_ID"}


def columns(t):
    """Columns listed, plus the ones build.py leaves out: who columns, numbered flexfield columns, indexed ones."""
    numbered = {f[:-1] + str(n) for f in t.get("flex", []) if re.fullmatch(r"[A-Z_]+n", f) for n in range(1, 51)}
    return set(t["cols"]) | WHO | numbered


T = {t["t"]: columns(t) for t in tabs}
# Lookup codes and attributes confirmed in Oracle's guides, which the reference data doesn't carry, and plain words
KNOWN = set("""submitESSJobRequest uploadFileToUCM fin/payables/import hasMore camelCase PascalCase
ALLOCATE_GRP_CMP CHANGE_SALARY CMP_SALARY_BASIS GLB_TRANSFER HIRE_ADD_WORK_RELATION DateForPrimaryFlagChange
GeneratedUserAccountFlag PersonDuplicateCheck SendCredentialsEmailFlag EMPL_GLB_TRANSFER MANAGER_CHANGE
ORA_LN_FI_DOB_NID findContactsByWorker findReports DELETE_CHANGES GLB_TEMP_TRANSFER CMP_GRADE_STEP_PROGRESSION
CMP_GSP_GP CMP_GSP_GSP HCM_DISABILITY_ORGANIZATION HCM_DIVISION HCM_REPORTING_ESTABLISHMENT
HR_DISABLE_PENDING_APPROVALS_CHECK_IN_HCM_DATA_LOADER PER_DEPT_TREE_STRUCTURE PER_WORKER_UNION
ORA_ANC_PREVCOVR PER_CAL_EVENT_CATEGORY TIME_SUBMIT PayrollTimeType
 LastVerifiedOn ORA_ADD_PARTICIPANT ORA_CANCEL_PD ORA_COMPLETE_PD ORA_CREATE_PD ORA_DELETE_PD
ORA_EMP_MGR_DEL_GOAL ORA_MGR_DEL_GOAL ORA_RATING_PD ORA_REOPEN_PD ORA_RESTORE_PD ClobFiles ORA_CANDIDATE_POOL
ORA_CANDIDATE_SEARCH ORA_PRIVATE ORA_PUBLIC ORA_REQUISITION ORA_SHARED REQUISITION_APPROVAL
REQUISITION_CANCELLED REQUISITION_DELETED REQUISITION_DRAFT REQUISITION_IN_PROGRESS REQUISITION_JOB_FORMATTING
REQUISITION_OPEN REQUISITION_POSTING REQUISITION_REJECTED ORA_CLASS ORA_COURSE ORA_ELEARNING ORA_LEGACY
ORA_NONCATALOG ORA_SPECIALIZATION ORA_TUTORIAL ORA_VIDEO ORA_INSTRUCTOR ORA_TRNG_VENDOR findReqs ORA_ASSN_REC_ACTIVE ORA_REQUIRE_ASSIGNMENT""".split())
F = {}
for r in fbdi:
    F.setdefault(r["t"], set()).update({c.split(" ")[0] for c in r["csv"]} | set(r.get("auto", [])))
R = {short(r["r"]): r for r in rest}
H = {h["c"]: set(h["attrs"]) for h in hdl}
fields = {k for r in rest for k in r.get("fields", {})} | {v for r in rest for f in r.get("finders", {}).values() for v in f}
finders = {f for r in rest for f in r.get("finders", {})}
upper = set(T) | set(F) | {c for s in list(T.values()) + list(F.values()) for c in s}
pascal = fields | finders | set(H) | {a.split("(")[0] for s in H.values() for a in s}
bad, seen = [], 0
guides = [p for p in [SKILL / "SKILL.md", *sorted(REF.glob("*.md"))]]
mine = {"SKILL.md", "crosswalk.md", "rest-guide.md", "hdl-guide.md", "fbdi-guide.md", "sql-guide.md"}
for p in guides:
    text = p.read_text("utf-8")
    say = lambda what: bad.append(f"{p.name}: {what}")
    for m in re.findall(r"references/[\w-]+\.md", text):
        (SKILL / m).exists() or say("missing file " + m)
    for m in re.findall(OLD, text):
        say("old skill name " + m)
    if p.name not in mine:
        continue
    prose = re.sub(r"```.*?```", "", text, flags=re.S)
    for tok, dagger in set(re.findall(r"`([^`\n]+)`( †)?", prose)):
        seen += 1
        if dagger or tok in KNOWN:
            continue
        if re.fullmatch(r"[A-Z][A-Z0-9]*(_[A-Z0-9]+)+\*?", tok):
            tok.endswith("*") or tok in upper or say("unknown name " + tok)
            tok.endswith("*") and (any(u.startswith(tok[:-1]) for u in upper) or say("unknown prefix " + tok))
        elif m := re.fullmatch(r"([A-Z][A-Z_0-9]+)\.([A-Z][A-Z_0-9]+)", tok):
            m[2] in T.get(m[1], F.get(m[1], ())) or say("no such column " + tok)
        elif re.fullmatch(r"[a-z][A-Za-z0-9]*(/[A-Za-z0-9{}]+)*", tok) and re.search(r"[A-Z/]", tok):
            t = short(re.sub(r"/action$", "", tok))
            t in R or any(k.endswith("/" + t) for k in R) or tok in fields or say("unknown REST path or field " + tok)
        elif re.fullmatch(r"([A-Z][a-z0-9]+){2,}(\(SourceSystem(Id|Owner)\))?", tok):
            tok.split("(")[0] in pascal or say("unknown field " + tok)
    for sql in re.findall(r"```sql\n(.*?)```", text, re.S):
        alias = {a.lower(): t.upper() for t, a in re.findall(r"(?i)\b(?:from|join)\s+(\w+)\s+(\w+)", sql)}
        inline = {a.lower() for a in re.findall(r"\)\s+(\w+)\s*(?:\n|$)", sql)}
        for t in alias.values():
            t in T or say("SQL table not in references " + t)
        for a, c in re.findall(r"\b([a-z]\w*)\.(\w+)", sql):
            seen += 1
            if a in alias and alias[a] in T:
                c.upper() in T[alias[a]] or say(f"SQL {alias[a]}.{c}")
            elif a not in alias and a not in inline:
                say(f"SQL alias {a}")
    for line in re.findall(r"^METADATA\|(.+)$", text, re.M):
        c, *cols = line.split("|")
        for a in cols:
            seen += 1
            c in H and a in H[c] or say(f"HDL {c}.{a} is not in Oracle's examples")
    heads = {}  # each data line belongs to the last METADATA line above it for that component
    for kind, c, tail in re.findall(r"^(METADATA|MERGE)\|(\w+)\|(.*)$", text, re.M):
        if kind == "METADATA":
            heads[c] = tail.count("|")
        else:
            heads.get(c) == tail.count("|") or say(f"HDL column count {c}|{tail[:50]}")
    for call in re.findall(r"^GET (\S.*)$", text, re.M):
        path, _, q = call.partition("?")
        r = R.get(short(path))
        if not r:
            say("GET " + path)
            continue
        f = re.search(r"finder=(\w+);([^&]*)", q)
        if f and r.get("finders"):
            f[1] in r["finders"] or say(f"finder {f[1]} on {path}")
            for v in re.findall(r"(?:^|,)(\w+)=", f[2]):
                v in r["finders"].get(f[1], [v]) or say(f"finder variable {v} on {path}")
        for v in re.findall(r"(?:q=|;)(\w+)=", "" if f else q):
            v in r["fields"] or say(f"q field {v} on {path}")
        for v in (re.search(r"fields=([\w,]+)", q) or ["", ""])[1].split(","):
            not v or v in r["fields"] or say(f"field {v} on {path}")
        for v in (re.search(r"expand=([\w.,]+)", q) or ["", ""])[1].split(","):
            not v or v == "all" or short(path + "/" + v.replace(".", "/")) in R or say(f"expand {v} on {path}")
    # each JSON block belongs to the last POST or PATCH named above it
    flat = re.sub(r"(?m)^ +", "", text)
    for m in re.finditer(r"```json\n(.*?)```", flat, re.S):
        seen += 1
        call = re.findall(r"\b(POST|PATCH) ([\w/{}]+)", flat[:m.start()])
        if not call:
            say("JSON block with no call above it")
            continue
        verb, path = call[-1]
        out = subprocess.run([sys.executable, "-X", "utf8", str(SKILL / "scripts" / "fusion.py"), "check", verb, path, "-"],
                             input=m[1], capture_output=True, text=True, encoding="utf-8", timeout=30)
        out.returncode == 0 and "OK:" in out.stdout or say(f"body for {verb} {path}: {(out.stdout + out.stderr).strip()[-300:]}")
for p in [x for x in SKILL.rglob("*") if x.suffix in (".md", ".jsonl", ".py")]:
    for m in re.findall(r"(?i)\b(regal|cineworld|picturehouse|cinema city|cinema|digikey|eplus|greenlight|bailiwick)\b", p.read_text("utf-8")):
        bad.append(f"{p.name}: client word {m}")
router = (SKILL / "SKILL.md").read_text("utf-8")
bad += [f"SKILL.md never mentions {p.name}" for p in REF.glob("*.md") if p.name not in router]
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
print(f"{SKILL.name}: {seen} checks, {len(set(bad))} problems")
print("\n".join("  " + b for b in sorted(set(bad))))
sys.exit(bool(bad))
