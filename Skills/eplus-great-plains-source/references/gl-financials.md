# General Ledger — financials, journals, balances

Physical names, keys and row counts are from the live PLUS catalog (2026-09-25).
Display names are GP's own Resource Descriptions (via the azurecurve table reference
and `DYNAMICS..DU000010`). Every query below ran against PLUS.

## The tables

| Table | Technical / display name | PLUS rows | What it is |
|---|---|---|---|
| GL00100 | GL_Account_MSTR / Account Master | 7,558 | One row per account. Segments in `ACTNUMBR_1..4`, description `ACTDESCR`, `ACCTTYPE`, `PSTNGTYP` (0 balance sheet, 1 P&L), `ACTIVE`, `ACCATNUM`, `USERDEF1/2` |
| GL00105 | Account Index Master | 7,544 | `ACTINDX` → `ACTNUMST` (the formatted account string). **Join target for every ACTINDX** |
| GL00102 | Account Category Master | 48 | `ACCATNUM`, `ACCATDSC` |
| GL40200 | Segment Description Master | 509 | `SGMTNUMB`, `SGMNTID`, `DSCRIPTN` — names for Dept/Sub/Site values |
| GL10000 / GL10001 | Transaction Work / Transaction Amounts Work | 344 / 917 | **Unposted** batches: header (BACHNUMB, JRNENTRY, TRXDATE, REFRENCE) and lines (ACTINDX, DEBITAMT, CRDTAMNT) |
| GL20000 | GL_YTD_TRX_OPEN / Year-to-Date Transaction Open | 694,552 | Posted lines for the **open year** (`OPENYEAR`) |
| GL30000 | GL_Account_TRX_HIST / Account Transaction History | 35,075,340 | Posted lines for **closed years** (`HSTYEAR`). Same columns as GL20000 except HSTYEAR/OPENYEAR |
| GL10110 | Account Current Summary Master | 11,725 | Period balances for the open year: `ACTINDX, YEAR1, PERIODID, DEBITAMT, CRDTAMNT, PERDBLNC` |
| GL10111 | Account Summary History | 356,446 | Same for closed years |
| GL00200 / GL00201 | Budget Master / Budget Summary | 14 / 99,511 | Budgets by account/period |
| GL40000 | General Ledger Setup | 1 | Retained-earnings index, last close date, next JE |
| SY40100 | Period Setup | 26,294 | Fiscal calendar: `YEAR1, PERIODID, PERIODDT, PERDENDT, CLOSED, SERIES` |
| SY00300 | Account Format Setup | 4 | Segment names/lengths |
| SY00900 | Source Document Master | 105 | `SOURCDOC` → description |
| SY01000 | Audit Trail Codes | ~70 | `TRXSRCPX` prefix → `SERIES`, `TRXSOURC` (window), `SOURCDOC`. Decodes the `TRXSORCE`/`ORTRXSRC` prefixes |
| MC00200 | Multicurrency Account Master | 231,208 | Which currencies each account allows (`ACTINDX, CURNCYID`) |

Keys (from `sys.indexes`):
- `GL00100` PK `ACTINDX`; unique `ACTNUMBR_1,ACTNUMBR_2,ACTNUMBR_3,ACTNUMBR_4` (AK6).
- `GL00105` PK `ACTINDX`; unique `ACTNUMST` (AK3).
- `GL20000`/`GL30000` PK `DEX_ROW_ID`; useful alternate keys `JRNENTRY,…`, `ACTINDX,OPENYEAR|HSTYEAR,…`, `OPENYEAR|HSTYEAR,TRXDATE,ACTINDX`.
- `GL10000` PK `BCHSOURC,BACHNUMB,JRNENTRY`; `GL10001` PK `JRNENTRY,SQNCLINE`.
- `SY40100` PK `FORIGIN,YEAR1,PERIODID,SERIES,ODESCTN`.

## How a posted GL line is described

`GL20000`/`GL30000` columns that carry meaning (full list: `gp_lookup.py table GL20000`):

| Column | Meaning | Values seen in PLUS FY2027 |
|---|---|---|
| `OPENYEAR` / `HSTYEAR` | fiscal year the line belongs to | 2027 (open) |
| `PERIODID` | fiscal period; **0 = beginning balance** | 0–12 |
| `JRNENTRY` | journal entry number (one per posting) | |
| `SERIES` | originating series | **2 Financial, 3 Sales, 4 Purchasing, 5 Inventory, 6 Payroll, 7 Project** (from SY01000) |
| `SOURCDOC` | source document (joins `SY00900`) | SJ, CDJ, GJ, GJ-DEFER, RECVG, CRJ, IVADJ, POIVC, GJ-RECLASS, RMJ, CMTRX, GJ-CUTOFF, BBF, GJ-CUSTFEE, MC, APL, IVTFR, GJ-INVNTRY, P/L |
| `ORTRXSRC` | originating audit trail code, e.g. `SLSTE00012345`, `PMTRX…`, `GLTRX…` | prefix decodes via `SY01000.TRXSRCPX` |
| `ORMSTRID`, `ORMSTRNM`, `ORDOCNUM`, `ORCTRNUM` | originating master (vendor/customer ID and name), document number, control number (voucher) | filled for subledger postings |
| `DEBITAMT`, `CRDTAMNT` | functional (USD) amounts; `ORDBTAMT`,`ORCRDAMT` originating-currency amounts | |
| `CURNCYID`, `XCHGRATE`, `RATETPID` | currency of the transaction | |
| `VOIDED` | 1 if the JE was voided/backed out | |
| `Back_Out_JE`, `Correcting_JE`, `Original_JE` | correction chain | |
| `USWHPSTD`, `LSTDTEDT`, `TRXDATE`, `DOCDATE` | user who posted, last edited, transaction date, document date | |

Two special rows exist only in the **open year**: `SOURCDOC='BBF'` (balance brought forward, period 0, 440 rows) and `SOURCDOC='P/L'` (year-end close of P&L into retained earnings, 14 rows). Exclude both when building activity reports; include BBF when building balance sheets from detail.

Subledger postings arrive **summarised per document** (a SOP invoice with five lines to the same account posts one GL line), so drill from GL to items through `ORDOCNUM` / `ORCTRNUM`, not by line.

## Where ePlus FY2027 activity comes from (GL20000, rows)

| Series | SOURCDOC | Rows | JEs | Meaning |
|---|---|---|---|---|
| 3 Sales | SJ | 243,100 | 56,112 | SOP/RM invoices (`ORTRXSRC` prefix SLSTE) |
| 4 Purchasing | CDJ | 108,889 | 31,245 | Payables: PMTRX invoices, PMCHK computer checks, PMVPY voids |
| 2 Financial | GJ-DEFER | 72,412 | 339 | custom deferred-revenue entries |
| 2 Financial | GJ | 72,313 | 1,099 | general journals (GLTRX / GLREV reversing / ICTRX intercompany) |
| 4 Purchasing | RECVG | 66,585 | 29,831 | PO receipts |
| 3 Sales | CRJ | 36,224 | 18,112 | cash receipts (RMCSH) |
| 5 Inventory | IVADJ | 32,890 | 9,591 | inventory adjustments |
| 5 Inventory | GJ | 26,860 | 13,055 | inventory-series journals |
| 4 Purchasing | POIVC | 13,835 | 5,341 | PO invoice matching |
| 2 Financial | GJ-RECLASS | 6,824 | 150 | custom reclass entries |
| 3 Sales | RMJ | 6,403 | 3,092 | RM sales/misc entries |
| 2 Financial | CMTRX | 3,449 | 1,692 | bank transactions |
| 2 Financial | GJ-CUTOFF | 3,313 | 109 | custom cutoff entries |

## Tested queries

Account string with description — the join you will write most:
```sql
SELECT m.ACTINDX, RTRIM(m.ACTNUMST) AS account, RTRIM(a.ACTDESCR) AS description,
       a.ACCTTYPE, a.PSTNGTYP, a.ACTIVE, c.ACCATDSC
FROM GL00105 m
JOIN GL00100 a ON a.ACTINDX = m.ACTINDX
LEFT JOIN GL00102 c ON c.ACCATNUM = a.ACCATNUM
WHERE a.ACTIVE = 1;
```

Trial balance by account for the open year (net = debits − credits; sums to 0.005 across FY2027 in PLUS):
```sql
SELECT RTRIM(m.ACTNUMST) AS account, RTRIM(a.ACTDESCR) AS description,
       SUM(t.DEBITAMT) AS debits, SUM(t.CRDTAMNT) AS credits,
       SUM(t.DEBITAMT) - SUM(t.CRDTAMNT) AS net
FROM GL20000 t
JOIN GL00105 m ON m.ACTINDX = t.ACTINDX
JOIN GL00100 a ON a.ACTINDX = t.ACTINDX
WHERE t.OPENYEAR = 2027 AND t.VOIDED = 0
GROUP BY m.ACTNUMST, a.ACTDESCR
ORDER BY account;
```

Period balances without touching detail (fast; `PERIODID=0` row is the opening balance):
```sql
SELECT RTRIM(m.ACTNUMST) AS account, s.YEAR1, s.PERIODID, s.DEBITAMT, s.CRDTAMNT, s.PERDBLNC
FROM GL10110 s JOIN GL00105 m ON m.ACTINDX = s.ACTINDX
WHERE s.YEAR1 = 2027 ORDER BY account, s.PERIODID;
-- closed years: GL10111 (same columns)
```

All posted detail across open + history for one account and date range:
```sql
SELECT 'OPEN' AS status, OPENYEAR AS yr, JRNENTRY, TRXDATE, SOURCDOC, REFRENCE, ORTRXSRC, ORMSTRID, ORDOCNUM, DEBITAMT, CRDTAMNT, CURNCYID
FROM GL20000 WHERE ACTINDX = 2701 AND TRXDATE BETWEEN '2026-04-01' AND '2026-09-30'
UNION ALL
SELECT 'HIST', HSTYEAR, JRNENTRY, TRXDATE, SOURCDOC, REFRENCE, ORTRXSRC, ORMSTRID, ORDOCNUM, DEBITAMT, CRDTAMNT, CURNCYID
FROM GL30000 WHERE ACTINDX = 2701 AND TRXDATE BETWEEN '2026-04-01' AND '2026-09-30'
ORDER BY TRXDATE, JRNENTRY;
```

Fiscal period for a date (use to bucket transactions the way GP does):
```sql
SELECT YEAR1, PERIODID, PERIODDT, PERDENDT, CLOSED
FROM SY40100 WHERE SERIES = 2 AND PERIODID > 0 AND '2026-06-15' BETWEEN PERIODDT AND PERDENDT;
```

Decode an audit trail code prefix:
```sql
SELECT TRXSRCPX, SERIES, RTRIM(TRXSOURC) AS window_name, RTRIM(SOURCDOC) AS sourcdoc
FROM SY01000 ORDER BY SERIES, TRXSRCPX;
```

Unposted GL batches (what would still need to be posted before a cutover):
```sql
SELECT h.BCHSOURC, h.BACHNUMB, h.JRNENTRY, h.TRXDATE, h.REFRENCE, h.LASTUSER,
       SUM(l.DEBITAMT) AS debits, SUM(l.CRDTAMNT) AS credits
FROM GL10000 h JOIN GL10001 l ON l.JRNENTRY = h.JRNENTRY
GROUP BY h.BCHSOURC, h.BACHNUMB, h.JRNENTRY, h.TRXDATE, h.REFRENCE, h.LASTUSER;
```

## Ready-made views (GP ships them; they run under this login)

`Accounts`, `AccountSummary` (period balances with account attributes), `AccountTransactions`
(open + history + work unioned, friendly column names such as `Journal Entry`, `Account Number`,
`Debit Amount`, `Source Document`, `Originating Master ID`), `glOpenTransactions`,
`glHistoryTransactions`, `glWorkTransactions`. Column names contain spaces — bracket them:
`SELECT [Journal Entry], [Account Number], [Debit Amount] FROM AccountTransactions WHERE [Open Year] = 2027`.
`AccountTransactions` unions 35M+ rows; always filter on year/date.

## Pitfalls seen in this database

- `ACTNUMST` is padded (`char`), e.g. `203-    -   -`; use `RTRIM()` and compare with `LIKE '203-%'` rather than equality on a hand-typed string.
- Accounts with empty Dept/Sub/Site segments are real accounts (e.g. 203 Accounts Payable, 401 Revenue) — the segment is stored as spaces, not NULL.
- The GL is in USD; foreign-currency lines carry originating amounts in `ORDBTAMT/ORCRDAMT` and rates in `XCHGRATE`. Some rows carry non-standard currency IDs (`USD`, `US$`, `1000`) instead of `USDOLLARS`.
- Never sum `GL30000` without a year or account predicate — 35M rows.
