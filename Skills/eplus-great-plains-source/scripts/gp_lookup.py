#!/usr/bin/env python3
"""Offline lookup against the bundled PLUS catalog (data/plus_catalog.json).

Usage:
  gp_lookup.py table GL20000            # columns, types, keys, names for one table
  gp_lookup.py find VCHRNMBR            # every table containing a column (exact, case-insensitive)
  gp_lookup.py like %DOCDATE%           # column-name wildcard search (SQL LIKE style, % and _)
  gp_lookup.py tables PM3               # tables whose physical name starts with a prefix
  gp_lookup.py enum PM20000 DOCTYPE     # enumeration values captured from the field dictionary
  gp_lookup.py select GL20000           # emit a SELECT listing every column (copy-ready)

The catalog was pulled live from ePlus site PLUS on 2026-09-25. If the live
environment disagrees with this file, the live environment wins: re-query
sys.columns and update the catalog.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CAT = json.load(open(os.path.join(HERE, '..', 'data', 'plus_catalog.json')))['tables']
try:
    FD = json.load(open(os.path.join(HERE, '..', 'data', 'field_dictionary.json')))
except FileNotFoundError:
    FD = {}


def fmt_type(c):
    t = c['type']
    if t in ('char', 'varchar', 'nchar', 'nvarchar', 'binary', 'varbinary'):
        ln = c['max_length']
        if t.startswith('n') and ln > 0:
            ln //= 2
        return f"{t}({'max' if ln == -1 else ln})"
    return t


def cmd_table(name):
    t = CAT.get(name.upper())
    if not t:
        print(f"{name}: not in catalog (1,824 PLUS tables). Try: gp_lookup.py tables {name[:3]}")
        return
    print(f"{name.upper()}  technical={t['technical_name']}  display={t['display_name']}  series={t['series']}")
    print("columns:")
    disp = {f: d for f, d in FD.get(name.upper(), {}).get('fields', [])}
    for c in t['columns']:
        d = disp.get(c['name'])
        print(f"  {c['name']:<28} {fmt_type(c):<14} {d or ''}")
    if t['keys']:
        print("keys:")
        for k in t['keys']:
            tag = 'PK' if k['pk'] else ('UQ' if k['unique'] else '  ')
            print(f"  {tag} {k['index']:<16} {','.join(k['columns'])}")
    en = FD.get(name.upper(), {}).get('enums', {})
    for f, body in en.items():
        print(f"enum {f}:\n  " + body.replace('\n', '\n  '))


def cmd_find(col):
    col = col.upper()
    hits = [t for t, v in CAT.items() if any(c['name'].upper() == col for c in v['columns'])]
    print(f"{col}: {len(hits)} tables")
    for h in hits:
        print(f"  {h:<12} {CAT[h]['display_name'] or CAT[h]['technical_name'] or ''}")


def cmd_like(pattern):
    rx = re.compile('^' + re.escape(pattern).replace('%', '.*').replace('_', '.') + '$', re.I)
    for t, v in CAT.items():
        for c in v['columns']:
            if rx.match(c['name']):
                print(f"{t:<12} {c['name']:<28} {fmt_type(c)}")


def cmd_tables(prefix):
    for t in sorted(CAT):
        if t.upper().startswith(prefix.upper()):
            v = CAT[t]
            print(f"{t:<14} {len(v['columns']):>3} cols  {v['display_name'] or v['technical_name'] or ''}")


def cmd_enum(table, field):
    body = FD.get(table.upper(), {}).get('enums', {}).get(field)
    print(body or f"no captured enumeration for {table}.{field}; see references/enumerations.md")


def cmd_select(name):
    t = CAT.get(name.upper())
    if not t:
        print('unknown table'); return
    cols = ',\n  '.join(c['name'] for c in t['columns'])
    print(f"SELECT TOP 100\n  {cols}\nFROM {name.upper()}")


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(0)
    cmd, args = sys.argv[1], sys.argv[2:]
    {'table': lambda: cmd_table(args[0]), 'find': lambda: cmd_find(args[0]),
     'like': lambda: cmd_like(args[0]), 'tables': lambda: cmd_tables(args[0]),
     'enum': lambda: cmd_enum(args[0], args[1]), 'select': lambda: cmd_select(args[0])}[cmd]()
