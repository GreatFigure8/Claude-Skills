#!/usr/bin/env python3
"""Build the single-file, tool-neutral edition of the eplus-great-plains-source skill.

The skill folder stays the source of truth; this regenerates
eplus-great-plains-source-portable.md from it so the two never drift apart.
The 3 MB catalog cannot travel in one Markdown file, so the portable edition
carries the column dictionary for the core finance tables, an index of the
finance-module tables, and the live T-SQL that replaces the offline lookup.

    usage: python3 Skills/eplus-great-plains-source/build-eplus-gp-portable.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE
OUT = HERE / "eplus-great-plains-source-portable.md"

# (reference file, part title) in reading order; Part 1 is SKILL.md.
PARTS = [
    ("environment.md", "Environment"),
    ("gl-financials.md", "General Ledger"),
    ("ap-payables.md", "Payables (AP)"),
    ("ar-receivables.md", "Receivables (AR)"),
    ("bank-cash-mc-tax.md", "Bank, cash, multicurrency, tax"),
    ("sop-pop-inventory.md", "Sales, purchasing, inventory"),
    ("naming-and-codes.md", "Naming and codes"),
    ("views-custom-dq.md", "Views, custom objects, data quality"),
]
PART_NO = {f: i + 2 for i, (f, _) in enumerate(PARTS)}
MATRIX_PART = len(PARTS) + 2
LOOKUP_PART = MATRIX_PART + 1
DICT_PART = LOOKUP_PART + 1
INDEX_PART = DICT_PART + 1

# Table prefixes worth indexing for a finance conversion (physical name prefix).
INDEX_PREFIXES = ("GL", "PM", "RM", "CM", "MC", "TX", "SY", "SOP", "POP", "IV", "CN", "VTX")


def part_ref(fname: str) -> str:
    title = dict(PARTS)[fname]
    return f'Part {PART_NO[fname]}, "{title}"'


def relink(text: str) -> str:
    """Rewrite file and script references into part references."""
    for fname in PART_NO:
        text = text.replace(f"`references/{fname}`", part_ref(fname))
    # Bare file names in table cells: "| environment.md |"
    for fname in PART_NO:
        text = re.sub(rf"(?<![\w/`-]){re.escape(fname)}(?![\w`])", f"Part {PART_NO[fname]}", text)
    text = text.replace("`data/company_matrix.json`", f"Part {MATRIX_PART}")
    text = re.sub(r"run `gp_lookup\.py table (\w+)`",
                  rf"see Part {LOOKUP_PART} (query 1) for `\1`", text)
    text = re.sub(r"`gp_lookup\.py table (\w+)`",
                  rf"Part {LOOKUP_PART} query 1 for `\1`", text)
    text = text.replace("`gp_lookup.py enum TABLE FIELD`",
                        f"Part {DICT_PART} enumerations")
    return text


def strip_front_matter(text: str) -> str:
    if text.startswith("---"):
        return text.split("---", 2)[2].lstrip("\n")
    return text


def drop_title(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return "\n".join(lines).strip("\n") + "\n"


def core_rules() -> str:
    body = drop_title(strip_front_matter((SRC / "SKILL.md").read_text()))
    # Rule 1 and workflow step 3 point at the offline script; point them at Part 11 instead.
    body = body.replace(
        "Look it up first: `python3 scripts/gp_lookup.py table GL20000` (columns, types, keys, enums) "
        "or `... find CURTRXAM` / `... like %DOCDATE%`. The catalog was pulled from the live PLUS database. "
        "If the lookup and the live server disagree, the server wins — re-query `sys.columns`.",
        f"Look it up first: Part {DICT_PART} lists the core finance tables' columns, types and codes, "
        f"and Part {LOOKUP_PART} gives the live `sys.columns` queries for everything else "
        "(one table, a column across tables, a wildcard). The live server always wins.",
    )
    body = body.replace(
        "3. **Look up columns** with `scripts/gp_lookup.py` for any table you are about to touch.",
        f"3. **Look up columns** for any table you are about to touch (Part {DICT_PART}, "
        f"or Part {LOOKUP_PART} live).",
    )
    body = body.replace(
        "2. **Read the matching reference** in `references/` (they contain verified tables, keys, codes and tested SQL). "
        "Read `references/environment.md` once per conversation",
        "2. **Read the matching part** of this document (they contain verified tables, keys, codes and tested SQL). "
        f"Read {part_ref('environment.md')} once per conversation",
    )
    # The Files section lists the folder layout, which this edition does not have.
    body = re.sub(r"## Files\n.*?(?=\nSources used)", "", body, flags=re.S)
    return relink(body)


def company_matrix() -> str:
    m = json.loads((SRC / "data" / "company_matrix.json").read_text())
    cols = m["columns"]
    out = [f"Row counts of finance tables in every company database, as of {m['as_of']} "
           f"({m['source']}). Blank = the table does not exist in that company.\n",
           "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in m["rows"]:
        cells = [row[0]] + ["" if v is None else f"{v:,}" for v in row[1:]]
        out.append("| " + " | ".join(cells) + " |")
    legend = ("\nColumns read as Part 2's matrix headings: open and history GL lines, accounts, vendors, "
              "open and history AP documents, customers, open and history AR documents, bank transactions, "
              "fixed assets, SOP and PO history, projects, and the count of user tables in the database.\n")
    return "\n".join(out) + "\n" + legend


LOOKUP_SQL = """\
The Claude edition ships an offline catalog of all 1,824 PLUS tables (42,186 columns). It is
3 MB, so this edition replaces it with the same lookups run live. They work on any company
site; prefix with the database name (`PLUS..`) when running from another site.

```sql
-- 1. One table: columns, types, nullability (replaces `gp_lookup.py table GL20000`)
SELECT c.column_id, c.name AS column_name, ty.name AS type_name,
       CASE WHEN ty.name IN ('char','varchar','binary','varbinary') THEN c.max_length
            WHEN ty.name IN ('nchar','nvarchar') THEN c.max_length / 2 END AS length,
       c.is_nullable
FROM sys.columns c JOIN sys.types ty ON ty.user_type_id = c.user_type_id
WHERE c.object_id = OBJECT_ID('dbo.GL20000') ORDER BY c.column_id;

-- 2. Keys and indexes of one table
SELECT i.name AS index_name, i.is_primary_key, i.is_unique,
       STRING_AGG(c.name, ',') WITHIN GROUP (ORDER BY ic.key_ordinal) AS key_columns
FROM sys.indexes i
JOIN sys.index_columns ic ON ic.object_id = i.object_id AND ic.index_id = i.index_id AND ic.is_included_column = 0
JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
WHERE i.object_id = OBJECT_ID('dbo.GL20000') GROUP BY i.name, i.is_primary_key, i.is_unique;

-- 3. Every table holding a column (replaces `find VCHRNMBR`)
SELECT t.name AS table_name FROM sys.columns c JOIN sys.tables t ON t.object_id = c.object_id
WHERE c.name = 'VCHRNMBR' ORDER BY t.name;

-- 4. Column-name wildcard (replaces `like %DOCDATE%`)
SELECT t.name AS table_name, c.name AS column_name FROM sys.columns c JOIN sys.tables t ON t.object_id = c.object_id
WHERE c.name LIKE '%DOCDATE%' ORDER BY t.name, c.name;

-- 5. Tables by prefix, with row counts from partition stats (replaces `tables PM3`)
SELECT t.name, SUM(p.rows) AS rows_
FROM sys.tables t JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0,1)
WHERE t.name LIKE 'PM3%' GROUP BY t.name ORDER BY t.name;

-- 6. A SELECT listing every column, copy-ready (replaces `select GL20000`)
SELECT 'SELECT TOP 100 ' + STRING_AGG(CAST(name AS varchar(max)), ', ') WITHIN GROUP (ORDER BY column_id)
       + ' FROM GL20000;'
FROM sys.columns WHERE object_id = OBJECT_ID('dbo.GL20000');
```

These are standard SQL Server catalog queries; Part {index} gives the GP display names that
`sys.tables` does not carry.
"""


def fmt_type(c: dict) -> str:
    t = c["type"]
    if t in ("char", "varchar", "nchar", "nvarchar", "binary", "varbinary"):
        ln = c["max_length"]
        if t.startswith("n") and ln > 0:
            ln //= 2
        return f"{t}({'max' if ln == -1 else ln})"
    return t


def field_dictionary(catalog: dict) -> str:
    fd = json.loads((SRC / "data" / "field_dictionary.json").read_text())
    out = ["Columns of the core finance tables in PLUS order, with type (from the live catalog, "
           "2026-09-25) and GP display name, followed by keys and every enumeration captured from "
           "GP Resource Descriptions. Enumerations are the GP product's; ePlus-specific usage is in "
           f"Part {PART_NO['naming-and-codes.md']}.\n"]
    for name in sorted(fd):
        entry, table = fd[name], catalog.get(name, {})
        disp = dict(entry.get("fields", []))
        header = table.get("display_name") or table.get("technical_name") or ""
        out.append(f"### {name}{' — ' + header if header else ''}\n")
        cols = table.get("columns") or [{"name": f, "type": "", "max_length": 0} for f in disp]
        out.append("| Column | Type | Display name |\n|---|---|---|")
        for c in cols:
            out.append(f"| `{c['name']}` | {fmt_type(c) if c['type'] else ''} | {disp.get(c['name'], '')} |")
        keys = table.get("keys") or []
        if keys:
            out.append("\nKeys: " + "; ".join(
                f"{'PK ' if k['pk'] else ('UQ ' if k['unique'] else '')}`{k['index']}` ({', '.join(k['columns'])})"
                for k in keys))
        for field, body in (entry.get("enums") or {}).items():
            pairs = [ln.split("\t", 1) for ln in body.splitlines() if "\t" in ln]
            out.append(f"\n`{field}`: " + "; ".join(f"{v.strip()} = {d.strip()}" for v, d in pairs))
        out.append("")
    return "\n".join(out)


def table_index(catalog: dict) -> str:
    out = ["Every PLUS table in the finance modules (prefixes " + ", ".join(INDEX_PREFIXES) +
           "), with GP display or technical name and column count. Use it to find the right table "
           f"by meaning; use Part {LOOKUP_PART} for its columns.\n",
           "| Table | Name | Cols |", "|---|---|---|"]
    for name in sorted(catalog):
        if not name.upper().startswith(INDEX_PREFIXES):
            continue
        t = catalog[name]
        label = (t.get("display_name") or t.get("technical_name") or "").replace("|", "/")
        out.append(f"| `{name}` | {label} | {len(t.get('columns', []))} |")
    return "\n".join(out) + "\n"


HEADER = """\
<!-- Generated by Skills/eplus-great-plains-source/build-eplus-gp-portable.py from the skill folder. Edit the sources, then rebuild. -->

# ePlus Great Plains (Dynamics GP) knowledge pack (portable edition)

**What this is.** Working knowledge of ePlus's Microsoft Dynamics GP databases, written for the
GP-to-Oracle Fusion conversion: which tables hold each finance concept, the keys and codes, ePlus's
own setup, data-quality traps and T-SQL that ran against site PLUS. It is plain Markdown and T-SQL
with no dependency on any one assistant or tool.

**How to use it.**

- *With an AI assistant:* give this whole file as system instructions, project knowledge, a custom
  instruction file or an attached document. Tell the assistant how it reaches the databases (the
  ePlus SQL Server MCP's `execute_sql`, or any SQL Server client).
- *As a person:* read Part 1, then the part that fits the task.
- *With Claude Code:* use the packaged skill `eplus-great-plains-source` instead; it carries the
  same content split into files that load on demand, plus an offline catalog of every PLUS column.

**Parts.** {parts}

**Instructions to an assistant reading this.** Treat Part 1 as rules. Before writing SQL, check the
table and column names in Part {dict_part} or live with Part {lookup_part}; never guess one. Figures
describe the copy as of 2026-09-15 (catalog pulled 2026-09-25); re-run the query before a decision
rests on a number. The databases are a read-only copy: never suggest changing them.

---

# Part 1. Core rules

"""


def main() -> None:
    catalog = json.loads((SRC / "data" / "plus_catalog.json").read_text())["tables"]
    titles = (["Core rules"] + [t for _, t in PARTS] +
              ["Company matrix", "Column lookup (live)", "Core table dictionary", "Finance table index"])
    parts = " · ".join(f"{i} {t}" for i, t in enumerate(titles, 1))
    chunks = [HEADER.format(parts=parts, dict_part=DICT_PART, lookup_part=LOOKUP_PART), core_rules()]
    for fname, title in PARTS:
        body = drop_title((SRC / "references" / fname).read_text())
        chunks.append(f"\n---\n\n# Part {PART_NO[fname]}. {title}\n\n{relink(body)}")
    chunks.append(f"\n---\n\n# Part {MATRIX_PART}. Company matrix\n\n{company_matrix()}")
    chunks.append(f"\n---\n\n# Part {LOOKUP_PART}. Column lookup (live)\n\n"
                  + LOOKUP_SQL.replace("{index}", str(INDEX_PART)))
    chunks.append(f"\n---\n\n# Part {DICT_PART}. Core table dictionary\n\n{field_dictionary(catalog)}")
    chunks.append(f"\n---\n\n# Part {INDEX_PART}. Finance table index\n\n{table_index(catalog)}")
    text = "".join(chunks)
    OUT.write_text(text)
    print(f"wrote {OUT} ({len(text.splitlines())} lines, {len(text.encode()) // 1024} KB)")


if __name__ == "__main__":
    main()
