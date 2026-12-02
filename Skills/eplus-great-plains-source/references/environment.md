# ePlus Great Plains environment (verified live 2026-09-25)

Everything here was read from the ePlus SQL Server MCP. Dates, counts and settings
are a snapshot; re-run the query shown under each fact if it matters for a decision.

## Server and access

| Fact | Value | How verified |
|---|---|---|
| Host | 10.18.18.14:1433, SQL Server 2022 (RTM-CU27) Standard, Windows Server 2022 | `connect` |
| Login | `srvc-erp-zenith` — **read-only**, no db_datawriter / db_owner / sysadmin | `connect` reports what the server says |
| TLS | server certificate NOT validated (`trust_server_certificate`) | `list_sites` |
| Database copy | copy of production, **not** production; data current through 2026-09-15 (max GL/AP/AR/bank dates) | `MAX(TRXDATE)` on GL20000, PM30200, RM20101, CM20200 |
| Cross-database queries | allowed — the login sees every company DB on the host, so `PLUS..GL20000` and `DYNAMICS..SY01500` work from any site | cross-db profile ran from site DYNAMICS |
| View definitions | `OBJECT_DEFINITION()` returns NULL (no VIEW DEFINITION permission); views can still be **queried** and their columns read from `sys.columns` | tested |
| Extracts | `start_extract` is **not configured** (`EXTRACT_BUCKET_NAME` missing); use `execute_sql`, which returned 18,430 rows untruncated in testing | tested |

## Sites = databases

`DYNAMICS` is the GP **system** database (companies, users, currencies, product/version registry).
Every other site is one **company** database, and the 29 company sites map one-to-one to
`DYNAMICS..SY01500` (Company Master). `INTERID` in SY01500 is the database name.

| Site | CMPANYID | Company name | Created |
|---|---|---|---|
| PLUS | 1 | ePlus Technology, inc. | 2000-05-09 |
| EPGOV | 4 | ePlus Government, inc. | 2001-02-13 |
| EPGRP | 5 | ePlus Group, inc. | 2001-02-13 |
| EPSYS | 9 | ePlus Systems, Inc. | 2001-05-24 |
| EPSRV | 10 | ePlus Content Services, Inc. | 2001-05-24 |
| EPINC | 14 | ePlus inc. | 2001-10-17 |
| EPCAN | 18 | ePlus Canada | 2002-04-22 |
| ECAP | 20 | ePlus Capital, Inc. | 2002-10-29 |
| ELM | 21 | Elimination Company | 2002-10-29 |
| CNX | 22 | Canadian Exchange Rate | 2002-10-29 |
| EPDOC | 24 | ePlus Document Systems | 2003-10-15 |
| EPJAM | 26 | ePlus Jamaica | 2005-05-02 |
| EPICE | 27 | ePlus Iceland | 2005-06-04 |
| EPTSV | 33 | ePlus Technology Services, Inc. | 2010-11-09 |
| IGXUK | 34 | IGX Global UK | 2015-12-15 |
| IGXEX | 35 | IGX Global UK Exchange | 2016-01-11 |
| EPSOF | 36 | ePlus Software, LLC | 2016-03-04 |
| EPUK | 37 | IGX Capital UK, LTD. | 2016-03-04 |
| EPUKX | 38 | IGX Capital UK Exchange | 2016-03-04 |
| CLDSG | 39 | Cloud Uno PTE. LTD. | 2017-06-02 |
| CLDIN | 40 | CloudUno Consulting India Private Limited | 2017-06-02 |
| EPSPN | 41 | ePlus Spain | 2018-05-01 |
| GOVED | 42 | ePlus GovEd, LLC | 2019-01-13 |
| EPEME | 43 | ePlus EMEA, inc. Ltd. | 2019-07-03 |
| EPNLT | 44 | ePlus Technology Netherlands, B.V. | 2020-05-23 |
| EPNLF | 45 | ePlus Financing Netherlands, B.V. | 2020-05-23 |
| ELMT | 46 | Elimination Company - Tech | 2020-05-23 |
| BAIL | 47 | Bailiwick Services, LLC | 2024-09-11 |
| OPPO | 48 | Oppo Holdco | 2025-07-08 |

Query: `SELECT CMPANYID, INTERID, CMPNYNAM FROM DYNAMICS..SY01500 ORDER BY CMPANYID`

## Which companies carry data (row counts, partition stats)

Full matrix in `data/company_matrix.json`. Headlines:

| Site | GL open | GL hist | Accts | Vendors | AP open | AP hist | Custs | AR open | AR hist | Bank trx | SOP hist | PO hist |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PLUS | 694,552 | 35,075,340 | 7,558 | 20,566 | 13,607 | 3,947,235 | 31,378 | 975,819 | 3,578,247 | 481,723 | 5,691,275 | 1,842,357 |
| EPGRP | 16,059 | 7,330,374 | 1,481 | 6,749 | 3 | 432,546 | 0 | 0 | 0 | 115,277 | 0 | 0 |
| EPGOV | 9,712 | 905,389 | 264 | 489 | 0 | 30,240 | 0 | 0 | 0 | 17,317 | 0 | 0 |
| IGXUK | 27,436 | 480,335 | 893 | 473 | 324 | 41,895 | 1,153 | 29,384 | 4,435 | 13,433 | 35,790 | 12,739 |
| EPCAN | 1,805 | 249,588 | 149 | 106 | 0 | 13,008 | 0 | 0 | 0 | 6,238 | 0 | 0 |
| EPSYS | 39 | 144,334 | 376 | 717 | 0 | 24,109 | 157 | 4,461 | 3,041 | 12,808 | 3,694 | 0 |
| EPINC | 2,601 | 131,530 | 147 | 441 | 6 | 23,674 | 0 | 0 | 0 | 19,959 | 0 | 0 |
| GOVED | 142 | 67,587 | 2,333 | 813 | 0 | 9,530 | 480 | 5,640 | 4,373 | 5,733 | 7,033 | 1,683 |
| CLDIN | 2,753 | 50,914 | 2,294 | 209 | 28 | 10,316 | 199 | 3,203 | 0 | 3,522 | 2,902 | 286 |
| EPSRV | 23 | 49,812 | 196 | 191 | 0 | 8,751 | 44 | 1,034 | 785 | 5,689 | 846 | 0 |
| EPSOF | 442 | 33,033 | 297 | 107 | 3 | 3,898 | 80 | 2,915 | 47 | 2,997 | 1,478 | 0 |
| EPDOC | 17 | 32,502 | 156 | 90 | 0 | 4,484 | 69 | 1,543 | 496 | 3,365 | 987 | 0 |
| CLDSG | 1,230 | 31,421 | 2,278 | 58 | 7 | 3,977 | 107 | 300 | 1,316 | 1,636 | 1,740 | 309 |
| EPICE | 237 | 30,518 | 107 | 22 | 0 | 984 | 0 | 0 | 0 | 867 | 0 | 0 |
| EPUK | 791 | 27,091 | 127 | 29 | 0 | 1,343 | 0 | 0 | 0 | 922 | 0 | 0 |
| CNX | 35 | 9,761 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| EPEME | 431 | 7,609 | 4,814 | 19 | 5 | 1,333 | 15 | 356 | 0 | 927 | 375 | 84 |
| EPNLT | 196 | 4,565 | 2,155 | 19 | 1 | 510 | 80 | 199 | 2 | 453 | 189 | 38 |
| IGXEX, BAIL, EPNLF, ECAP, ELM, EPTSV, EPUKX, ELMT, OPPO, EPJAM | GL only (≤3,119 hist rows) | | | | | | | | | | | |
| EPSPN | empty | | | | | | | | | | | |

Observations that matter for a Fusion conversion:

- **PLUS carries almost everything**: ~88% of GL history and nearly all subledger volume.
- **EPGRP (ePlus Group — the leasing/financing entity)** has a large GL and AP but **zero AR/SOP/POP** in GP — its receivables are not in these tables.
- **Fixed Assets is not used in GP**: `FA00100` has 0 rows in every company (1 row in EPSRV). FA tables exist because the module is installed, not because assets live here.
- **Project Accounting** (`PA01001`) is 0 rows where the table exists and absent in newer companies (GOVED, EPEME, EPNLT, EPNLF, ELMT, BAIL, OPPO — those companies have ~1,300 tables instead of ~1,700).
- Company table counts differ (1,268–1,824) because add-on products were only installed for some companies; always check `sys.tables` in the target company before assuming a table exists there.

## Version and products (DYNAMICS..DU000020, companyID 1)

- Microsoft Dynamics GP **18.8, build 1919** (PRODID 0). Product names live in the client's Dynamics.set file, not in SQL; product IDs registered for PLUS: 0, 258, 309, 949, 1042, 1157, 1235, 1428, 1493, 1632, 1878, 2277, 2416, 2547, 2992, 3104, 3107, 3180, 3278, 3830, 4612, 5597, 6499.
- Table prefixes observed with data in PLUS: core (GL, PM, RM, CM, MC, SY, TX, SOP, POP, IV, IVC, UPR), `CN` Collections Management, `SVC` Field Service (contracts/RMA/RTV/depot), `VTX_` Vertex tax integration, `PA` Project Accounting, `EXT` Extender, `ASI` SmartList Builder, `WF`/`WFI` Workflow, `AF` Advanced Financial Analysis, `SE` Account Rollups, `LK` Transaction Matching, `AAG` Analytical Accounting (installed 2018, 0 rows), `GS`/`TA` Greenshades, `CO` Document Attach.

## PLUS financial setup (the facts a conversion hinges on)

| Setting | Value | Source |
|---|---|---|
| Chart of accounts format | 4 segments: **Main (3) – Dept (4) – Sub (3) – Site (3)**; Main is the main segment (`MNSEGIND=1`) | `SY00300` |
| Account string in `GL00105.ACTNUMST` | fixed-width with dashes, blank segments padded with spaces, e.g. `203-    -   -` for account 203 with empty Dept/Sub/Site | live rows |
| Accounts | 7,558 in `GL00100`; 6,495 active P&L posting, 342 active balance-sheet posting, 721 inactive; all are ACCTTYPE 1 (posting) — no unit or allocation accounts | `GL00100` |
| Segment descriptions | Main 442, Dept 57, Sub 5, Site 5 | `GL40200` |
| Account categories | standard GP 48 categories; heaviest: Other Expenses 2,122, COGS 1,518, Salaries 1,286, Sales 851 | `GL00102` joined to `GL00100.ACCATNUM` |
| Functional currency | **USDOLLARS** (index 1000); reporting currency USDOLLARS; default financial rate type AVERAGE | `MC40000` |
| Fiscal year | **April 1 – March 31**, 12 periods, year named by the calendar year it **ends** in (FY2027 = 2026-04-01..2027-03-31). Period 0 = beginning balance | `SY40100` |
| Years defined | 1994 … 2027 | `SY40100 WHERE SERIES=2` |
| Last year closed | 2026-03-31 (FY2026); FY2027 is the open year (`GL20000.OPENYEAR = 2027`) | `GL40000.LSTCLSDT` |
| Retained earnings account | ACTINDX 74 | `GL40000.RERINDX` |
| Next journal entry | 10,258,815 | `GL40000.NJRNLENT` |
| Reporting ledgers | not enabled (`Allow_Reporting_Ledgers=0`) | `GL40000` |
| Checkbooks | 20 in `CM00100`; active USD checkbooks include OPERATING (Bank of America), ATLANTA / CA LOCKBOX / LOCK BOX / NC-LOCKBOX / PA-LOCKBOX / PBM LOCKBOX, DEPOSIT, CONTROLLED, DFS (Deutsche Financial Services floor plan), WELLSFARGO-EURO (currency ID still USDOLLARS); several are INACTIVE=1 | `CM00100` |
| GL source documents | standard codes plus ePlus custom: **GJ-DEFER** (Deferred Entries), **GJ-RECLASS** (Reclass Entries), **GJ-CUTOFF** (Cutoff Entries), **GJ-CUSTFEE**, **GJ-INVNTRY**, and **CONEXP** (Concur Expense) | `SY00900` |
| Tax | Vertex (`VTX_*` tables, `TAXDTLID='VERTEX'` in TX00201) plus state tax details (e.g. CA/NY/VA) | `TX00201`, `TX30000` |

Currencies seen on GL20000 in FY2027: USDOLLARS 692,829 rows; also USD (541), Z-C$ (685), Z-UK (197), Z-AUD, Z-JPY, Z-EUROS, Z-DK, Z-SGD and others in small counts. Note the inconsistent currency IDs `USDOLLARS`, `USD`, `US$`, `1000` — a data-quality item.
