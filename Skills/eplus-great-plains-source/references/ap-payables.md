# Payables Management (AP) — vendors, vouchers, payments, applies, distributions

## Document lifecycle = which table

GP moves a payables document through three states, each in its own table:

| State | Header table | Meaning |
|---|---|---|
| **Work** | `PM10000` PM_Transaction_WORK | entered, not yet posted (batch `BACHNUMB`) |
| **Open** | `PM20000` PM_Transaction_OPEN | posted, not fully paid/applied |
| **History** | `PM30200` PM_Paid_Transaction_HIST | posted and fully paid/applied (and voids) |

PLUS counts: PM10000 342 · PM20000 13,607 · PM30200 3,947,235.

`PM20000` in PLUS contains only invoices (DOCTYPE 1: 13,569 rows) and credit memos (DOCTYPE 5: 38). Payments and paid invoices are in `PM30200`. `PM30200` DOCTYPE mix: 1 Invoice 3,525,344 · 5 Credit Memo 116,777 · 6 Payment 305,093 · 4 Return 13 · 2 Finance Charge 6 · 3 Misc Charge 2.

## Tables

| Table | Display name | PLUS rows | Notes |
|---|---|---|---|
| PM00200 | PM Vendor Master File | 20,566 | PK `VENDORID`. `VENDNAME`, `VNDCHKNM` (check name), `VENDSTTS` (1 Active, 2 Inactive, 3 Temporary — 5,164 active / 13,453 inactive / 3 temporary in PLUS), `HOLD`, `VNDCLSID`, `CURNCYID`, `PYMTRMID`, `TXIDNMBR` (tax ID), `TEN99TYPE`, address codes `VADDCDPR/VADCDPAD/VADCDSFR/VADCDTRO` (primary / purchase / ship-from / remit-to), default account indexes `PMAPINDX` (AP), `PMCSHIDX` (cash), `PMPRCHIX` (purchases), … |
| PM00201 | PM Vendor Master Summary | 18,006 | lifetime/YTD totals, current balance |
| PM00202 | PM Vendor Period Summary | 601,054 | per period |
| PM00300 | PM Address Master | 21,698 | PK `VENDORID, ADRSCODE` — one row per vendor address |
| PM00400 | PM Key Master File | 3,961,314 | one row per document across all states: `CNTRLNUM` (voucher), `DCSTATUS` (1 work, 2 open, 3 history), `DOCTYPE`, `VENDORID`, `DOCNUMBR`. Fast way to find *where* a voucher lives |
| PM10100 | PM Distribution WORK/OPEN | 36,146 | GL distributions for work + open documents: `VCHRNMBR, CNTRLTYP, DSTSQNUM, DISTTYPE, DSTINDX (ACTINDX), DEBITAMT, CRDTAMNT` |
| PM30600 | PM Distribution HIST | 10,821,126 | same for history |
| PM20100 | PM Apply To OPEN | 13,704 | apply records for open documents |
| PM30300 | PM Apply To HIST | 3,399,002 | apply history: `APTVCHNM/APTODCTY/APTODCNM` (the invoice) ← `VCHRNMBR/DOCTYPE/APFRDCNM` (the payment/credit), `APPLDAMT`, `DISTKNAM`, `WROFAMNT` |
| PM10300 | PM Payment WORK | 124 | unposted computer-check batches |
| PM80100 | PM Reprint Batch Headers | 137,655 | posted batch headers (check runs) |
| PM30700 | PM Tax HIST | 59,401 | tax detail lines |
| PM00204 | pm1099PeriodDtl | 535,332 | 1099 detail by period |
| PM40100 | PM Setup | 1 | |
| MC020103 | Multicurrency Payables Transactions | 2,694 | originating-currency detail for MC vouchers |

Keys: `PM20000`/`PM30200` PK **`DOCTYPE, VCHRNMBR`** (voucher number alone is unique per type; `VENDORID,DOCTYPE,DOCNUMBR` is also unique). `PM30300` PK `APTVCHNM, APTODCTY, VCHRNMBR, DOCTYPE`. `PM10100` PK `VCHRNMBR, CNTRLTYP, APTVCHNM, SPCLDIST, DSTSQNUM`.

## Codes

- `DOCTYPE`: 1 Invoice · 2 Finance Charge · 3 Miscellaneous Charge · 4 Return · 5 Credit Memo · 6 Payment (1–5 per GP field dictionary; 6 = Payment is the standard community/MVP reading and matches 305,093 rows in PLUS that carry check numbers).
- `CNTRLTYP`: 0 voucher types · 1 payment types · 2 printed alignment forms.
- `PYENTTYP` (payment entry type): 0 Check · 1 Cash · 2 Credit Card.
- `DISTTYPE` (PM10100/PM30600): 1 Cash · 2 Payable · 3 Discount Available · 4 Discount Taken · 5 Finance Charge · 6 Purchase · 7 Trade Discount · 8 Misc Charge · 9 Freight · 10 Taxes · 11 Writeoffs · 12 Other · 13 GST Disc · 14 PPS Amount.
- `VOIDED` 1 = voided (`VOIDPDATE` on history). `HOLD` 1 = on hold.
- Amounts: `DOCAMNT` original document total; `CURTRXAM` **remaining unapplied amount** (0 when fully applied); `PRCHAMNT`, `TAXAMNT`, `FRTAMNT`, `MSCCHAMT`, `TRDISAMT`; `TEN99AMNT`.
- Dates: `DOCDATE` document date; `PSTGDATE` GL posting date; `DUEDATE`; `DISCDATE`; `POSTEDDT` when the post button was pressed (not the accounting date).
- `TRXSORCE` audit trail (e.g. `PMTRX…`, `PMCHK…`, `PMPAY…`, `PMVPY…`) decodes via `SY01000`; `BCHSOURC` batch origin.

## Tested queries

Open AP (unpaid balance) — signed so credits reduce the liability. PLUS result 2026-09-25: 12,055 documents, 349 vendors, **$351,370,801.10**:
```sql
SELECT p.VENDORID, RTRIM(v.VENDNAME) AS vendor, p.DOCTYPE, p.VCHRNMBR, RTRIM(p.DOCNUMBR) AS doc_number,
       p.DOCDATE, p.DUEDATE, p.DOCAMNT, p.CURTRXAM,
       CASE WHEN p.DOCTYPE <= 3 THEN p.CURTRXAM ELSE -p.CURTRXAM END AS open_liability
FROM PM20000 p JOIN PM00200 v ON v.VENDORID = p.VENDORID
WHERE p.VOIDED = 0 AND p.CURTRXAM <> 0
ORDER BY p.VENDORID, p.DOCDATE;
```

AP aging buckets as of a date (by due date):
```sql
SELECT CASE WHEN DATEDIFF(day, p.DUEDATE, '2026-09-15') <= 0 THEN 'Current'
            WHEN DATEDIFF(day, p.DUEDATE, '2026-09-15') <= 30 THEN '1-30'
            WHEN DATEDIFF(day, p.DUEDATE, '2026-09-15') <= 60 THEN '31-60'
            WHEN DATEDIFF(day, p.DUEDATE, '2026-09-15') <= 90 THEN '61-90' ELSE '90+' END AS bucket,
       COUNT(*) AS docs,
       SUM(CASE WHEN p.DOCTYPE <= 3 THEN p.CURTRXAM ELSE -p.CURTRXAM END) AS amount
FROM PM20000 p WHERE p.VOIDED = 0 AND p.CURTRXAM <> 0
GROUP BY CASE WHEN DATEDIFF(day, p.DUEDATE, '2026-09-15') <= 0 THEN 'Current'
              WHEN DATEDIFF(day, p.DUEDATE, '2026-09-15') <= 30 THEN '1-30'
              WHEN DATEDIFF(day, p.DUEDATE, '2026-09-15') <= 60 THEN '31-60'
              WHEN DATEDIFF(day, p.DUEDATE, '2026-09-15') <= 90 THEN '61-90' ELSE '90+' END;
```

Payments with what they paid (history apply-to):
```sql
SELECT pay.VENDORID, pay.VCHRNMBR AS payment_voucher, RTRIM(pay.DOCNUMBR) AS check_number, pay.DOCDATE AS check_date,
       pay.DOCAMNT AS check_amount, RTRIM(pay.CHEKBKID) AS checkbook,
       a.APTVCHNM AS invoice_voucher, RTRIM(a.APTODCNM) AS invoice_number, a.APPLDAMT, a.DISTKNAM, a.WROFAMNT
FROM PM30200 pay
JOIN PM30300 a ON a.VCHRNMBR = pay.VCHRNMBR AND a.DOCTYPE = pay.DOCTYPE
WHERE pay.DOCTYPE = 6 AND pay.VOIDED = 0 AND pay.DOCDATE >= '2026-04-01'
ORDER BY pay.DOCDATE, pay.VCHRNMBR;
```

GL distributions behind a voucher (open or history):
```sql
SELECT d.VCHRNMBR, d.DOCTYPE, d.DISTTYPE, RTRIM(m.ACTNUMST) AS account, d.DEBITAMT, d.CRDTAMNT, d.PSTGDATE
FROM PM30600 d JOIN GL00105 m ON m.ACTINDX = d.DSTINDX
WHERE d.VCHRNMBR = '00000000000012345'
UNION ALL
SELECT d.VCHRNMBR, NULL, d.DISTTYPE, RTRIM(m.ACTNUMST), d.DEBITAMT, d.CRDTAMNT, d.PSTGDATE
FROM PM10100 d JOIN GL00105 m ON m.ACTINDX = d.DSTINDX
WHERE d.VCHRNMBR = '00000000000012345';
```

Where is this voucher? (one lookup instead of three):
```sql
SELECT CNTRLNUM, DOCTYPE, VENDORID, RTRIM(DOCNUMBR) AS doc, DCSTATUS  -- 1 work, 2 open, 3 history
FROM PM00400 WHERE DOCNUMBR = 'INV-12345';
```

Vendor master extract shape for a conversion (active vendors with remit-to address):
```sql
SELECT v.VENDORID, RTRIM(v.VENDNAME) AS name, RTRIM(v.VNDCHKNM) AS check_name, v.VENDSTTS, v.HOLD,
       RTRIM(v.VNDCLSID) AS class, RTRIM(v.PYMTRMID) AS terms, RTRIM(v.CURNCYID) AS currency,
       RTRIM(v.TXIDNMBR) AS tax_id, v.TEN99TYPE, RTRIM(v.VADCDTRO) AS remit_to_code,
       RTRIM(r.ADDRESS1) AS remit_addr1, RTRIM(r.CITY) AS remit_city, RTRIM(r.STATE) AS remit_state, RTRIM(r.ZIPCODE) AS remit_zip, RTRIM(r.COUNTRY) AS remit_country,
       ap.ACTNUMST AS ap_account, cash.ACTNUMST AS cash_account
FROM PM00200 v
LEFT JOIN PM00300 r ON r.VENDORID = v.VENDORID AND r.ADRSCODE = v.VADCDTRO
LEFT JOIN GL00105 ap ON ap.ACTINDX = v.PMAPINDX
LEFT JOIN GL00105 cash ON cash.ACTINDX = v.PMCSHIDX
WHERE v.VENDSTTS = 1;
```

Friendly views: `Vendors` (with lifetime/YTD totals), `VendorAddress`, `PayablesTransactions` (open + history unioned, aging bucket, ~300 columns — filter!), `PayablesApply_Open`, `pmOpenTransactions`, `pmHistoryTransactions`, and an ePlus-built `SMART_LIST_AP_Distributions` (2013) with Batch ID, Voucher, Vendor, Account Number, Distribution_Type, Lease Number, Debit/Credit, Trx_Status.

## Data-quality findings (PLUS, 2026-09-25)

- `PM30200.DOCDATE` contains obvious typos in far-future years: 2110 (42 rows), 2424 (18), 2201 (8), 9064 (8), and single rows in 2029–9232. `MIN(DOCDATE)` is 1825-01-18 on credit memos. Any date-driven extract must filter or repair these.
- `PM00200.CURNCYID` has blank (91 vendors), `US$`, `USD` and `Z-C$` alongside `USDOLLARS`.
- `PM00200.CREATDDT = 1900-01-01` for many vendors (legacy conversion default).
- Vendor IDs and document numbers are `char` — always `RTRIM()` in output and beware trailing spaces in joins to external lists.
