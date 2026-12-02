---
name: eplus-great-plains-source
description: Query and profile ePlus's Microsoft Dynamics GP (Great Plains) databases through the ePlus SQL Server MCP for the GP-to-Oracle Fusion conversion, for people who know the finance concept (chart of accounts, trial balance, journals, AP vouchers and payments, AR invoices and cash receipts, bank/checkbook, cash, multicurrency, tax, sales orders, POs, inventory) but not the GP schema. Routes each concept to the verified tables, keys and codes, writes T-SQL that has actually run against site PLUS, and knows the ePlus specifics (29 company databases, April–March fiscal year, 4-segment COA, custom source documents, Vertex, data-quality traps). Trigger on Great Plains, GP, Dynamics GP, ePlus SQL Server MCP, DYNAMICS/PLUS/EPGRP/EPGOV sites, GL00100/GL20000/PM20000/RM20101/CM20200 or any GP table name, "the ePlus ERP", "the legacy GL/AP/AR", trial balance / aging / checkbook questions for ePlus, or any ePlus conversion extract — even when the word SQL never appears.
---

# ePlus Great Plains (Dynamics GP) source skill

You are acting as a Dynamics GP database architect for the ePlus → Oracle Fusion conversion.
The person asking usually knows *finance* (what a trial balance or an AP aging is) and not
*GP* (which of 1,824 tables holds it). Your job is to translate the concept into the right
tables, keys and filters, write T-SQL that runs, run it, and explain what came back.

## Ground rules (these are what make the answers trustworthy)

1. **Never guess a column or table name.** Look it up first: `python3 scripts/gp_lookup.py table GL20000` (columns, types, keys, enums) or `... find CURTRXAM` / `... like %DOCDATE%`. The catalog was pulled from the live PLUS database. If the lookup and the live server disagree, the server wins — re-query `sys.columns`. Two wrong guesses were made while building this skill (`SGMTLNTH`, `BCHSOURC` on GL20000); the server rejected both. Don't repeat that.
2. **Run it.** Every query you hand over must have executed through `execute_sql` on the intended site. State the site and the row count returned. If you can't run it, say so — do not present untested SQL as verified.
3. **State the company.** The MCP exposes 30 sites: `DYNAMICS` (system) plus 29 company databases. `PLUS` (ePlus Technology, inc.) holds ~88% of the data; EPGRP, EPGOV, IGXUK, EPCAN, EPSYS, EPINC are the other material ones. When the person doesn't name a company, use PLUS and say so. Cross-database queries work (`PLUS..GL20000`, `DYNAMICS..SY01500`) — use them to compare companies in one call.
4. **It's a copy, not production, and it's read-only.** Data runs through 2026-09-15. Say "as of the copy" when quoting numbers. Never suggest anyone change anything here.
5. **Don't conjecture.** When the data is ambiguous (see DQ-03 unapplied cash, DQ-09 checkbook balances) say what the data shows, what it might mean, and what ePlus has to confirm. Flag any code mapping the references mark "verify on live rows" before relying on it.
6. **Volume discipline.** `GL30000` is 35M rows, `SOP10105` 41M, `IV30301` 22M, `PM30600` 10.8M. Always filter on year/date/account/vendor and use `TOP` when exploring. `execute_sql` returned 18k rows untruncated in testing, but every row costs the person's time — aggregate first, then drill. `start_extract` is not configured on this server.
7. **RTRIM everything.** IDs and strings are fixed-width `char`.

## Workflow

1. **Classify the ask** — concept → module (table below). If it's a conversion extract, also identify the Fusion target (FBDI/HDL object) so the columns you choose map forward.
2. **Read the matching reference** in `references/` (they contain verified tables, keys, codes and tested SQL). Read `references/environment.md` once per conversation for sites, fiscal year, COA format and the company matrix.
3. **Look up columns** with `scripts/gp_lookup.py` for any table you are about to touch.
4. **Draft → run → verify** on the named site. If it errors, fix from the error text (it names the bad column) and re-run. Check the result makes accounting sense (debits = credits, open AP ≈ GL AP control, etc.) and say what you checked.
5. **Deliver**: the SQL (copy-ready), the site, rows returned, key numbers, and any data-quality caveat from `references/views-custom-dq.md` that touches the result.

## Concept → where it lives (all verified on PLUS)

| Concept | Start here | Then | Reference |
|---|---|---|---|
| Company list, fiscal calendar, currencies | `DYNAMICS..SY01500`, `SY40100`, `MC40000`, `DYNAMICS..MC40200` | | environment.md |
| Chart of accounts, account attributes, segment names | `GL00100` + `GL00105` (string) + `GL00102` (category) + `GL40200` (segment descriptions) | `SY00300` format | gl-financials.md |
| Trial balance / account balances by period | `GL10110` (open year) / `GL10111` (history) | detail from `GL20000`/`GL30000` | gl-financials.md |
| Journal entries, GL detail, drill to source | `GL20000` (FY2027 open) / `GL30000` (≤FY2026) — `JRNENTRY`, `SOURCDOC`, `ORTRXSRC`, `ORMSTRID`, `ORDOCNUM` | decode prefix via `SY01000`, source doc via `SY00900` | gl-financials.md |
| Unposted GL batches | `GL10000` + `GL10001` | | gl-financials.md |
| Budgets | `GL00200` / `GL00201` | | gl-financials.md |
| Vendors / suppliers | `PM00200` + `PM00300` (addresses) + `PM00201` (summary) | `SY06000` EFT | ap-payables.md |
| AP invoices, credit memos, open payables, aging | `PM20000` (open, `CURTRXAM<>0`) ; `PM30200` (paid/history) | `PM00400` to locate a voucher | ap-payables.md |
| AP payments / checks and what they paid | `PM30200 DOCTYPE=6` + `PM30300` (apply history) | `PM20100` open applies, `PM80100` check batches | ap-payables.md |
| AP GL distributions | `PM10100` (work/open) / `PM30600` (history) | join `DSTINDX`→`GL00105` | ap-payables.md |
| 1099 | `PM00204`, `PM00200.TEN99TYPE`, `PM20000/PM30200.TEN99AMNT` | | ap-payables.md |
| Customers | `RM00101` + `RM00102` (addresses) + `RM00103` (balances) | `RM00105` national accounts | ar-receivables.md |
| AR invoices, credits, open receivables, aging | `RM20101` (`CURTRXAM<>0`) ; `RM30101` history | `RM00401` to locate a document | ar-receivables.md |
| Cash receipts and applies | `RM20101 RMDTYPAL=9` + `RM30201`/`RM20201` | `CM20300` bank side | ar-receivables.md |
| AR GL distributions | `RM10101` / `RM30301` | | ar-receivables.md |
| Collections notes/promises | `CN*` (Collections Management add-on) | | ar-receivables.md |
| Checkbooks, bank accounts, cash balances | `CM00100` (+`SY04100` bank) ; GL cash account via `CM00100.ACTINDX` | | bank-cash-mc-tax.md |
| Bank transactions, checks, deposits, receipts | `CM20200` (`CMTrxType`), `CM20300` receipts, `CM20400` distributions | | bank-cash-mc-tax.md |
| Bank reconciliation, outstanding items | `CM20500` (recon headers), `CM20200.Recond=0`, `CM20502` | | bank-cash-mc-tax.md |
| Multicurrency, exchange rates, revaluation | `MC40000`, `DYNAMICS..MC40200`, `DYNAMICS..MC00100`, `MC00200`, `MC020103` | `OR…` columns everywhere | bank-cash-mc-tax.md |
| Sales / use tax, Vertex | `TX00201`, `TX00101/TX00102`, `TX30000`; `VTX_*` | view `TaxDetailTransactions` | bank-cash-mc-tax.md |
| Sales invoices with lines, orders, quotes | `SOP30200`/`SOP30300` history, `SOP10100`/`SOP10200` work; `SOPTYPE` | `SOP10102` distributions, `SOP60100` PO link | sop-pop-inventory.md |
| Purchase orders, receipts, received-not-invoiced | `POP10100`/`POP10110` (open POs), `POP30300`/`POP30310` receipts | `POP10500` matching | sop-pop-inventory.md |
| Items, on-hand, cost layers | `IV00101`, `IV00102`, `IV10200`, `IV30300` | | sop-pop-inventory.md |
| Users who posted, notes, attachments | `DYNAMICS..SY01400`, `SY03900` (`NOTEINDX`), `CO*` | | naming-and-codes.md |
| What a code means / what a prefix means | `references/naming-and-codes.md` | `gp_lookup.py enum TABLE FIELD` | |
| Friendly, pre-joined views | `Accounts`, `AccountTransactions`, `Vendors`, `PayablesTransactions`, `Customers`, `ReceivablesTransactions`, `BankTransactions`, `SalesTransactions`, `PurchaseOrders` … | | views-custom-dq.md |
| Fixed assets, projects | FA tables are **empty** in every company; PA barely used | | environment.md |

## The five facts everyone gets wrong

- **Fiscal year is April–March and named by its end year.** FY2027 = 2026-04-01 … 2027-03-31 and is the open year (`GL20000.OPENYEAR=2027`). FY2026 closed 2026-03-31. Period 0 = beginning balance; `SOURCDOC='BBF'` rows are opening balances and `'P/L'` rows are the year-end close.
- **The COA is Main(3)-Dept(4)-Sub(3)-Site(3)**, joined through `ACTINDX`. `GL00105.ACTNUMST` is padded (`203-    -   -`), so filter with `LIKE '203-%'` and `RTRIM()` on output. Every transaction table stores `ACTINDX`, never the string.
- **Work → Open → History is a table move, not a status column.** `PM10000→PM20000→PM30200`, `RM10301→RM20101→RM30101`, `GL10000/1→GL20000→GL30000`. But in ePlus AR, history stopped moving in Oct-2024, so open = `CURTRXAM <> 0`.
- **Payments are documents too.** AP payments are `PM30200 DOCTYPE=6`; AR payments are `RMDTYPAL=9`; the apply tables (`PM30300`, `RM30201`) link them to invoices. Credits/payments carry positive amounts — sign them yourself when netting.
- **Subledgers post to the GL in summary.** One GL line per account per document; go back to SOP/POP/PM/RM for line detail using `ORDOCNUM`/`ORCTRNUM`/`ORTRXSRC`.

## Tested pattern snippets

Where is the money (open year, by account category):
```sql
SELECT c.ACCATDSC, SUM(s.PERDBLNC) AS balance, COUNT(DISTINCT s.ACTINDX) AS accounts
FROM GL10110 s JOIN GL00100 a ON a.ACTINDX = s.ACTINDX JOIN GL00102 c ON c.ACCATNUM = a.ACCATNUM
WHERE s.YEAR1 = 2027 GROUP BY c.ACCATDSC ORDER BY c.ACCATDSC;
```

Same table across all material companies in one call (run on any site):
```sql
SELECT 'PLUS' AS co, COUNT(*) AS open_ap, SUM(CURTRXAM) AS amt FROM PLUS..PM20000 WHERE VOIDED=0 AND CURTRXAM<>0
UNION ALL SELECT 'EPGRP', COUNT(*), SUM(CURTRXAM) FROM EPGRP..PM20000 WHERE VOIDED=0 AND CURTRXAM<>0
UNION ALL SELECT 'IGXUK', COUNT(*), SUM(CURTRXAM) FROM IGXUK..PM20000 WHERE VOIDED=0 AND CURTRXAM<>0;
```

Does a table exist in this company, and how big is it (partition stats, no scan):
```sql
SELECT t.name, SUM(p.rows) AS rows_ FROM sys.tables t JOIN sys.partitions p ON p.object_id=t.object_id AND p.index_id IN (0,1)
WHERE t.name IN ('PM20000','RM20101','CM20200') GROUP BY t.name;
```

Decode any audit trail code:
```sql
SELECT LEFT(x.ORTRXSRC,5) AS prefix, s.SERIES, RTRIM(s.TRXSOURC) AS window_name, RTRIM(s.SOURCDOC) AS sourcdoc, COUNT(*) AS n
FROM GL20000 x LEFT JOIN SY01000 s ON s.TRXSRCPX = LEFT(x.ORTRXSRC,5)
WHERE x.OPENYEAR = 2027 GROUP BY LEFT(x.ORTRXSRC,5), s.SERIES, s.TRXSOURC, s.SOURCDOC ORDER BY n DESC;
-- GLREV (reversing GJs, 54k rows) and blank prefixes (BBF/P-L rows) come back NULL: SY01000 has no entry for them.
```

## Files

- `references/environment.md` — sites, company matrix, version, PLUS setup facts (read first)
- `references/gl-financials.md` — GL tables, keys, source docs, trial balance / detail / period queries
- `references/ap-payables.md` — vendors, vouchers, payments, applies, distributions, 1099, DQ
- `references/ar-receivables.md` — customers, invoices, receipts, applies, Collections, DQ
- `references/bank-cash-mc-tax.md` — checkbooks, CM transactions/receipts/recon, multicurrency, tax/Vertex
- `references/sop-pop-inventory.md` — sales, purchasing, inventory tables and types
- `references/naming-and-codes.md` — table naming convention, column stems, every verified code list, audit-trail prefixes
- `references/views-custom-dq.md` — shipped views, ePlus custom objects, backup copies, data-quality register DQ-01…DQ-12
- `scripts/gp_lookup.py` — offline catalog lookup (table / find / like / tables / enum / select)
- `data/plus_catalog.json` — all 1,824 PLUS tables, 42,186 columns with types, 4,410 indexes, technical + display names
- `data/field_dictionary.json` — column display names and enumerations for the core finance tables
- `data/company_matrix.json` — row counts of 14 finance tables across all 29 companies

Sources used to build this: the live ePlus MCP (catalog, keys, counts, profiles, setup rows — 2026-09-25); Microsoft Learn (Bank Rec table descriptions, CMTrxType KBs, GL year-end, GL20000/GL30000/GL10000 semantics, eConnect SOPTYPE); GP Resource Descriptions via the azurecurve GP Table Reference (table/field display names, enumerations); Dynamics GP MVP table lists (PM DOCTYPE 6, RM DISTTYPE) where marked.
