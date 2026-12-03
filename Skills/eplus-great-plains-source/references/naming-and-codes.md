# How GP names things, and what the codes mean

## Physical table names: `<module><group><nn>`

GP tables are named by module prefix + a 5-digit number. The **first digit after the prefix**
tells you the table's role — this is the single most useful thing to know:

| Digit | Role | Example |
|---|---|---|
| **0**0xxx | Master / setup-like reference (customers, vendors, accounts, addresses, summaries) | GL00100 accounts, PM00200 vendors, RM00101 customers, CM00100 checkbooks |
| **1**0xxx | **Work** — unposted transactions (batches) | GL10000/GL10001, PM10000, RM10301, SOP10100/SOP10200, POP10100 (POs live here while open) |
| **2**0xxx | **Open** — posted, not yet complete/moved to history | GL20000 open year, PM20000 unpaid vouchers, RM20101, CM20200 |
| **3**0xxx | **History** — posted and finished, or prior years | GL30000, PM30200, RM30101, SOP30200, POP30300 |
| **4**0xxx | Setup / module options | GL40000, PM40100, RM40101, SOP40100, MC40000 |
| **5**0xxx | Temporary | |
| **6**0xxx | Links / cross-references | SOP60100 SOP-POP link |
| **7**0xxx | Report options | GL70500 |
| **8**0xxx | Reprint journals / audit | PM80100, PM80600 |
| **9**0xxx | Logs | CM90001 EFT log |

Module prefixes in PLUS: `GL` General Ledger · `PM` Payables · `RM` Receivables · `CM` Bank Rec (checkbook) · `MC` Multicurrency · `SY` System/Company · `TX` Tax · `SOP` Sales Order Processing · `POP` Purchase Order Processing · `IV` Inventory · `IVC` Invoicing · `UPR` Payroll · `FA` Fixed Assets (unused) · `PA` Project Accounting · `CN` Collections Management · `SVC` Field Service · `VTX_` Vertex · `EXT` Extender · `ASI` SmartList Builder · `WF/WFI` Workflow · `AF` Advanced Financial Analysis · `SE` Account Rollups · `LK` Trx Matching · `AAG` Analytical Accounting · `CO` Doc Attach · `GS/TA` Greenshades · `DTA` MDA.

Three names per table: **physical** (GL20000), **technical** (GL_YTD_TRX_OPEN), **display** (Year-to-Date Transaction Open). `DYNAMICS..DU000010` maps physical→technical for 1,066 tables; the bundled catalog carries display names for 939 tables (`gp_lookup.py table X`).

## Column names

Eight-character Dexterity abbreviations (`CUSTNMBR`, `VCHRNMBR`, `DOCNUMBR`, `TRXDATE`, `DEBITAMT`, `CRDTAMNT`, `ACTINDX`, `CHEKBKID`, `CURNCYID`), with newer columns spelled out (`Workflow_Status`, `Back_Out_JE`). The same name means the same thing everywhere, so once you know `DOCDATE` you know it in every module. Common stems:

| Stem | Meaning |
|---|---|
| `ACTINDX` | account index — the surrogate key for a GL account; join to `GL00105` for the string, `GL00100` for attributes |
| `ACTNUMBR_1..4` / `ACTNUMST` | account segments / formatted string |
| `DOCNUMBR`, `DOCTYPE`, `DOCDATE`, `DOCAMNT` | document number/type/date/amount |
| `VCHRNMBR` | voucher (AP internal number); `VCHNUMWK` in work tables |
| `CURTRXAM` | current (remaining) transaction amount — the *unpaid* piece |
| `ORTRXAMT` / `OR…` prefix | originating (document-currency) amounts; unprefixed = functional USD |
| `TRXSORCE` / `ORTRXSRC` | audit trail code = 5-letter prefix + sequence (decode via `SY01000`) |
| `BCHSOURC`, `BACHNUMB` | batch origin and batch number |
| `PSTGDATE` / `GLPOSTDT` | GL posting date; `POSTEDDT` = when the post button was pressed |
| `DSTINDX`, `DISTTYPE`, `DSTSQNUM`/`SEQNUMBR` | distribution account / type / sequence |
| `APTVCHNM`, `APTODCTY`, `APTODCNM` / `APFRDCNM`, `APFRDCTY` | apply-to (the invoice) / apply-from (the payment or credit) |
| `VOIDED`, `VOIDSTTS`, `VOIDDATE` | void flags |
| `NOTEINDX` | record note → `SY03900` (4,997,687 notes in PLUS) |
| `DEX_ROW_ID` | identity column on every table (physical row id) ; `DEX_ROW_TS` last-modified timestamp (UTC) where present |
| `USERDEF1/2`, `USRDEFS1/2`, `User_Defined_Text01` | user-defined fields — ask ePlus what they hold |

Character columns are fixed-width `char` — **`RTRIM()` everything you output** and expect trailing spaces when joining to external data.

## Codes verified for this skill

Series (`GL20000.SERIES`, `SY40100.SERIES`, `SY01000.SERIES`): **2 Financial · 3 Sales · 4 Purchasing · 5 Inventory · 6 Payroll · 7 Project** (from SY01000 in PLUS; 1 = All/System in SY40100 usage).

Document types:

| Field | Values |
|---|---|
| PM `DOCTYPE` | 1 Invoice · 2 Finance Charge · 3 Misc Charge · 4 Return · 5 Credit Memo · 6 Payment |
| RM `RMDTYPAL` | 0 Balance Carried Forward · 1 Sales/Invoice · 2 Scheduled Payment · 3 Debit Memo · 4 Finance Charge · 5 Service/Repair · 6 Warranty · 7 Credit Memo · 8 Return · 9 Payment |
| SOP `SOPTYPE` | 1 Quote · 2 Order · 3 Invoice · 4 Return · 5 Back Order · 6 Fulfillment Order |
| POP `POTYPE` | 1 Standard · 2 Drop Ship · 3 Blanket · 4 Blanket Drop Ship |
| POP receipt `POPTYPE` | 1 Shipment · 2 Invoice · 3 Shipment/Invoice |
| CM `CMTrxType` | 1 Deposit · 2 Receipt · 3 Check · 4 Withdrawal · 5 Increase Adj · 6 Decrease Adj · 7 Transfer · 101 Interest Income · 102 Other Income · 103 Other Expense · 104 Service Charge |
| CM `RcpType` | 1 Check · 2 Cash · 3 Credit Card |
| CM `DEPTYPE` | 1 Deposit with Receipts · 2 Deposit without Receipts · 3 Clearing Deposit |
| PM/RM `DCSTATUS` (key tables PM00400 / RM00401) | 1 Work · 2 Open · 3 History |
| GL `ACCTTYPE` | 1 Posting · 2 Unit · 3 Posting Allocation · 4 Unit Allocation |
| GL `PSTNGTYP` | 0 Balance Sheet · 1 Profit and Loss |
| GL `TPCLBLNC` | 0 Debit · 1 Credit |
| PM `VENDSTTS` | 1 Active · 2 Inactive · 3 Temporary |
| PM `CNTRLTYP` | 0 Voucher · 1 Payment · 2 Alignment form |
| PM `PYENTTYP` | 0 Check · 1 Cash · 2 Credit Card |
| PM `DISTTYPE` | 1 Cash · 2 Payable · 3 Discount Available · 4 Discount Taken · 5 Finance Charge · 6 Purchase · 7 Trade Disc · 8 Misc Charge · 9 Freight · 10 Taxes · 11 Writeoffs · 12 Other · 13 GST Disc · 14 PPS |
| RM `DISTTYPE` (per MVP tables list; verify on live rows) | 1 Sales · 2 Receivables · 3 Cash · 4 Discount Taken · 5 Discount Available · 6 Trade Discount · 7 Freight · 8 Misc · 9 Taxes · 10 Markdown · 11 Commission Expense · 12 Commission Payable · 13 Other · 14 COGS · 15 Inventory · 16 Returns · 17 In Use · 18 In Service · 19 Damaged · 20 Unit · 21 Deposits · 22 Round · 23 Rebate |
| TX `TXDTLTYP` | 1 Sales · 2 Purchases |

Sources: GP field dictionary (azurecurve mirror of Resource Descriptions) for PM/RM/GL/POP enums; Microsoft Learn KBs for CMTrxType; Microsoft eConnect docs for SOPTYPE; PM DOCTYPE 6 = Payment from Dynamics MVP references and confirmed by PLUS data (305k rows with check numbers and checkbook IDs).

## Audit trail prefixes seen in PLUS GL (from SY01000)

| Prefix | Series | Window | SOURCDOC |
|---|---|---|---|
| GLTRX / GLTHS | 2 | General Entry | GJ |
| GLREV | 2 | reversing entries — **not present in SY01000**, so a lookup join returns NULL (54,121 FY2027 lines in PLUS); treat as GJ | GJ |
| ICTRX / ICTHS | 2 | Intercompany General Entry | GJ |
| CMTRX / CMDEP / CMADJ / CMXFR | 2 | Bank Transaction / Deposit / Reconcile / Transfer | CMTRX / CMDEP / CMADJ / CMXFR |
| MCRVL / MCCNV | 2 | Currency Revaluation / Euro Conversion | MC |
| SLSTE / SLSVT / SLSDP | 3 | Sales Transaction Entry / Voided / Deposits | SJ / SJ / CRJ |
| RMSLS / RMCSH / RMAPY / RMMSC / RMCOM | 3 | RM Sales / Cash Receipts / Apply / Voided Maint / Commission | RMJ / CRJ / APL / RMJ / COM |
| PMTRX / PMPAY / PMCHK / PMAPY / PMVVR / PMVPY | 4 | Payables Trx / Payment / Computer Checks / Apply / Void Open / Void Historical | CDJ |
| PMRVL | 4 | Currency Revaluation | MC |
| RECVG / RECVT / POIVC / PVIVC / PORET / POPVT / PPPMT / EDTPO | 4 | Receivings / Voided Receivings / PO Invoice / Voided PO Invoice / Returns / Voided / Prepayments / Edit PO Status | RECVG / RECVT / POIVC / PVIVC / PORET / POPVT / PPPMT / EDTPO |
| IVADJ / IVTFR | 5 | Inventory Transaction / Transfer | IVADJ / IVTFR |
| PABL / PATS / PAEE … | 7 | Project Accounting | PABL / PATS / PAEE … |
