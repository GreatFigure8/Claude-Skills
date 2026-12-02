# Bank Reconciliation (cash), Multicurrency, Tax

## Bank Reconciliation (CM tables)

Microsoft's own description of these tables: learn.microsoft.com → "Description of Bank Reconciliation tables".

| Table | Display name | PLUS rows | Notes |
|---|---|---|---|
| CM00100 | CM Checkbook Master | 20 | PK `CHEKBKID`. `DSCRIPTN`, `BANKID` (→ `SY04100` Bank Master), `CURNCYID`, **`ACTINDX` = GL cash account**, `NXTCHNUM`, `Next_Deposit_Number`, `INACTIVE`, **`CURRBLNC` = GP's checkbook balance**, `Last_Reconciled_Date`, `Last_Reconciled_Balance`, `CHKBKTYP`, `DDACTNUM`/`DDINDNAM` (bank account / routing for EFT) |
| CM20200 | CM Transaction | 481,723 | every checkbook transaction **except receipts**: PK `CMRECNUM`; `CHEKBKID, CMTrxNum, CMTrxType, TRXDATE, GLPOSTDT, TRXAMNT, Checkbook_Amount, paidtorcvdfrom, DSCRIPTN, Recond (1 reconciled), RECONUM, ClrdAmt, clearedate, VOIDED, VOIDDATE, SOURCDOC, SRCDOCTYP, SRCDOCNUM, AUDITTRAIL, DEPTYPE, CURNCYID, XCHGRATE` |
| CM20300 | CM Receipt | 974,472 | receipts (deposited and undeposited): PK `CMRECNUM`; `CHEKBKID, RCPTNMBR, receiptdate, RCPTAMT, RcpType, DEPOSITED, depositnumber, RcvdFrom, CARDNAME, SOURCDOC, SRCDOCNUM, VOIDED`. Join to its deposit: `CM20300.depositnumber = CM20200.CMTrxNum AND CM20200.CMTrxType = 1` |
| CM20400 | CM Distribution | 200,029 | GL distributions for bank-rec transactions: `CMDNUMWK, ACTINDX, DEBITAMT, CRDTAMNT, GLPOSTDT` |
| CM20100 | CM Journal | 1,461,203 | posting-journal reprint records (audit trail per posted trx) |
| CM20201 | CM Transaction Totals | 82,899 | totals for posted deposits |
| CM20500 | CM Reconcile Header | 8,582 | one row per reconciliation: PK `CHEKBKID, RECONUM`; `StmntDate, StmntBal, CUTOFFBAL, CUTOFDAT, ClrePayAmt, ClrdDepAmt, Cleared_Difference, OUTPAYTOT, OUTDEPTOT, ASOFBAL, Recond` |
| CM20502 | CM Unreconciled History | 478,315 | outstanding items snapshot per reconciliation (GP 2013 R2+) |
| CM20600 | CM Transfer | 227 | bank transfers |
| CM00101 / CM20202 / CM20203 | Checkbook EFT master / EFT transaction / EFT batch | 1 / 2,791 / 1 | |
| CM90001 | Checkbook EFT Log | 785 | |
| SY04100 | Bank Master | 2 | bank names/branches |

`CMTrxType` (confirmed by Microsoft Learn KB "difference must be zero" and "adjusted book balance"): **1 Deposit · 2 Receipt (not stored in CM20200) · 3 Check · 4 Withdrawal · 5 Increase Adjustment · 6 Decrease Adjustment · 7 Transfer · 101 Interest Income · 102 Other Income · 103 Other Expense · 104 Service Charge**. Increase types: 1, 5, 7 (Transfer To), 101, 102. Decrease types: 3, 4, 6, 7 (Transfer From), 103, 104.
`DEPTYPE` on deposits: 1 with receipts · 2 without receipts · 3 clearing deposit. `RcpType` on CM20300: 1 check · 2 cash · 3 credit card.

PLUS mix in CM20200: checks (3) 301,757 · deposits (1) 82,895 · decrease adj (6) 63,591 · increase adj (5) 28,796 · withdrawals (4) 3,852 · transfers (7) 456 · 101–104 types last used 2015. Unreconciled (`Recond=0`) non-void rows: 22,307 deposits, 67,986 checks, 10,714 increase adj, 17,254 decrease adj — some going back to 1996.

### Tested queries

Checkbook register for a period:
```sql
SELECT t.CHEKBKID, t.CMTrxNum, t.CMTrxType, t.TRXDATE, t.GLPOSTDT, t.paidtorcvdfrom, t.DSCRIPTN,
       t.Checkbook_Amount, t.Recond, t.clearedate, t.VOIDED, t.SOURCDOC, t.SRCDOCNUM
FROM CM20200 t
WHERE t.CHEKBKID = 'OPERATING' AND t.TRXDATE BETWEEN '2026-04-01' AND '2026-09-15'
ORDER BY t.TRXDATE, t.CMTrxNum;
```

Deposits with their receipts:
```sql
SELECT d.CMTrxNum AS deposit, d.TRXDATE, d.Checkbook_Amount AS deposit_amount,
       r.RCPTNMBR, r.receiptdate, r.RCPTAMT, r.RcpType, RTRIM(r.RcvdFrom) AS received_from, RTRIM(r.SRCDOCNUM) AS source_doc
FROM CM20200 d JOIN CM20300 r ON r.depositnumber = d.CMTrxNum AND r.CHEKBKID = d.CHEKBKID
WHERE d.CMTrxType = 1 AND d.CHEKBKID = 'ATLANTA' AND d.TRXDATE >= '2026-09-01';
```

Outstanding (unreconciled) items per checkbook — the conversion needs these as opening bank-rec items:
```sql
SELECT CHEKBKID, CMTrxType, COUNT(*) AS items, SUM(Checkbook_Amount) AS amount, MIN(TRXDATE) AS oldest
FROM CM20200 WHERE Recond = 0 AND VOIDED = 0
GROUP BY CHEKBKID, CMTrxType ORDER BY CHEKBKID, CMTrxType;
```

Last reconciliation per checkbook:
```sql
SELECT c.CHEKBKID, RTRIM(c.DSCRIPTN) AS checkbook, c.INACTIVE, c.CURRBLNC, c.Last_Reconciled_Date, c.Last_Reconciled_Balance,
       m.ACTNUMST AS gl_cash_account, h.RECONUM, h.StmntDate, h.StmntBal, h.CUTOFDAT
FROM CM00100 c
LEFT JOIN GL00105 m ON m.ACTINDX = c.ACTINDX
OUTER APPLY (SELECT TOP 1 RECONUM, StmntDate, StmntBal, CUTOFDAT FROM CM20500 h WHERE h.CHEKBKID = c.CHEKBKID AND h.Recond = 1 ORDER BY RECONUM DESC) h
ORDER BY c.INACTIVE, c.CHEKBKID;
```

**Balance caution (tested):** recomputing the OPERATING checkbook from CM20200 with the Microsoft increase/decrease formula gave 8,004,044,031.68 while `CM00100.CURRBLNC` is 5,392,777,177.47. The two do not tie in this database; treat `CURRBLNC` as GP's number and use the GL cash account (`GL10110` for `CM00100.ACTINDX`) as the accounting balance. Checkbook balances in PLUS are large and include negative and stale checkbooks (e.g. DFS −15.5B), consistent with a floor-plan / lockbox structure — confirm meaning with ePlus treasury before reporting.

## Multicurrency (MC)

| Table | Where | Notes |
|---|---|---|
| MC40000 | company | Multicurrency setup: `FUNLCURR` functional currency (USDOLLARS), `FUNCRIDX` 1000, `RPTGCURR`, default rate types `DEFFINTP/DEFSLSTP/DEFPURTP` |
| MC40200 | **DYNAMICS** | Currency Setup: `CURNCYID, CURRNIDX, CRNCYDSC, CRNCYSYM, …` (system-wide) |
| MC00100 | **DYNAMICS** | Exchange Rate Maintenance headers (`EXGTBLID`); rates by date in `MC00100` detail tables — query `DYNAMICS.sys.tables WHERE name LIKE 'MC%'` before use |
| MC40100 | company | Rate Type setup (AVERAGE, BUY, SELL …) |
| MC00200 | company | Currency Account Master — 231,208 rows: each account × each allowed currency (31 currency IDs incl. blank, `1000`, `US$`, `USD`, `CNY`, `Z-…`) |
| MC00201 / MC30001 | company | Multicurrency account summary open / history |
| MC020102 / MC020103 / MC020104 | company | MC detail for RM / PM / other transactions (originating amounts, rates) |

Every transaction table carries `CURNCYID`, `CURRNIDX`, `RATETPID`, `EXGTBLID`, `XCHGRATE`, `EXCHDATE`, `DENXRATE`, `MCTRXSTT`, and originating amounts prefixed `OR…` (e.g. `ORDBTAMT`, `ORTRXAMT`, `ORDOCAMT`). Functional = USD; originating = document currency.

## Tax (TX + Vertex)

| Table | Notes |
|---|---|
| TX00101 | Tax Schedule Header (`TAXSCHID`) — 56 |
| TX00102 | Tax Schedule Detail: schedule → tax details — 62 |
| TX00201 | Tax Detail Master (`TAXDTLID`, `TXDTLDSC`, `TXDTLTYP` 1 sales / 2 purchases, `ACTINDX`, `TXDTLPCT`) — 5,262 |
| TX00202 | Tax Detail summary YTD/LYTD — 5,262 |
| TX00203 | Tax Detail Period Summary — 251,276 |
| TX30000 | Tax History — 4,515,579: one row per document × tax detail: `DOCNUMBR, DOCTYPE, SERIES, TAXDTLID, TAXAMNT, Taxable_Amount, DOCDATE, PSTGDATE, CustomerVendor_ID, VOIDSTTS` |

Vertex integration tables (`VTX_*`): `VTX_SOP10200` 1.86M and `VTX_SOP10100` 480k (Vertex line/header results for SOP), `VTX_SOP_Data` 269k, `VTX_Header` 39,740, `VTX_RM00102` 84,889 (validated addresses), `VTX_Ccodes` 396, `VTX_Nexus` 12, `VTX_SETUP`. Views `VertexAddressErrors`, `VertexTaxCalcErrors`, `TaxDetailTransactions` (shipped). Most-used tax detail IDs in TX30000: `VERTEX`, then state IDs such as `2398` (CA), `24354` (NY), `39067` (VA).

```sql
-- tax by detail for a date range (sales side)
SELECT RTRIM(t.TAXDTLID) AS tax_detail, RTRIM(d.TXDTLDSC) AS description, t.SERIES,
       COUNT(*) AS docs, SUM(t.Taxable_Amount) AS taxable, SUM(t.TAXAMNT) AS tax
FROM TX30000 t JOIN TX00201 d ON d.TAXDTLID = t.TAXDTLID
WHERE t.DOCDATE BETWEEN '2026-04-01' AND '2026-06-30' AND t.VOIDSTTS = 0
GROUP BY t.TAXDTLID, d.TXDTLDSC, t.SERIES ORDER BY tax DESC;
```
