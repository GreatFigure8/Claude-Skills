# Receivables Management (AR) — customers, invoices, cash receipts, applies

## Lifecycle = table

| State | Table | PLUS rows | Notes |
|---|---|---|---|
| Work | `RM10301` RM Sales WORK / `RM10201` RM Cash WORK | — / 191 | unposted RM transactions and cash receipts |
| Open | `RM20101` RM_OPEN | 975,819 | posted; **contains fully-applied documents too** until Paid Transaction Removal runs |
| History | `RM30101` RM_HISTORY | 3,578,247 | moved by Paid Transaction Removal. In PLUS the newest history document is **2024-10-31** — nothing has been moved since, so "open" must be determined by `CURTRXAM <> 0`, never by table membership |

`RM30201` RM Applied History (2,657,811) holds the apply chains; `RM20201` (683,368) is the open-apply table. `RM30301` (13.7M) is the distribution history and `RM10101` (3.4M) the distribution work/open table; both carry `DOCNUMBR, RMDTYPAL, SEQNUMBR, DISTTYPE, DSTINDX (ACTINDX), DEBITAMT, CRDTAMNT` (run `gp_lookup.py table RM30301` for the full list).

Most ePlus invoices originate in **Sales Order Processing** (SOP) and post into RM: SOP invoices (SOPTYPE 3) become RM documents of type 1 with the same document number, and the GL sees them as `SOURCDOC='SJ'`. Sales detail (items, lines, ship-to) lives in `SOP30200/SOP30300`, not in RM.

## Tables

| Table | Display name | PLUS rows | Notes |
|---|---|---|---|
| RM00101 | RM Customer MSTR | 31,378 | PK `CUSTNMBR`. `CUSTNAME`, `CUSTCLAS`, `CPRCSTNM` (corporate/parent customer), `INACTIVE`, `HOLD`, `PYMTRMID`, `CURNCYID`, `SLPRSNID`, `SALSTERR`, `TAXSCHID`, `CRLMTTYP/CRLMTAMT`, default address codes `PRBTADCD` (bill-to) / `PRSTADCD` (ship-to) / `STADDRCD` (statement), account indexes `RMARACC` (AR), `RMCSHACC` (cash), `RMSLSACC` (sales) … |
| RM00102 | RM Customer MSTR ADDR | 115,564 | PK `CUSTNMBR, ADRSCODE` — every customer address; `VTX_RM00102` (84,889) is the Vertex-validated address shadow |
| RM00103 | RM Customer MSTR Summary | 31,200 | balances and lifetime totals |
| RM00104 | RM Customer Period Summary | 1,098,765 | |
| RM00105 | National Accounts | 49 | parent/child structures |
| RM00201 / RM00301 / RM00303 | Class / Salesperson / Territory masters | 10 / 2,336 / 57 | |
| RM00401 | RM Keys MSTR | 4,554,666 | one row per document across states — locate a document fast (`DOCNUMBR, RMDTYPAL, DCSTATUS`) |
| RM20101 | RM_OPEN | 975,819 | PK `CUSTNMBR, RMDTYPAL, DOCNUMBR` |
| RM30101 | RM_HISTORY | 3,578,247 | same key |
| RM20201 / RM30201 | Applied Open / Applied History | 683,368 / 2,657,811 | `APFRDCTY/APFRDCNM` (payment or credit) applied to `APTODCTY/APTODCNM` (invoice); `APPTOAMT`, `DISTKNAM`, `WROFAMNT` |
| RM30601 | RM Tax History | 3,600,695 | |
| RM30502 | RM Batch History | 284,629 | |
| CN* | Collections Management (add-on) | CN04001 4.6M, CN30200 2.4M, CN00100/CN00300 1.36M | collector notes, promises, contacts; not part of core AR |

## Codes

`RMDTYPAL` (document type — verified from GP field dictionary): 0 Balance Carried Forward · **1 Sales/Invoice** · 2 Scheduled Payment · 3 Debit Memo · 4 Finance Charge · 5 Service/Repair · 6 Warranty · **7 Credit Memo** · **8 Return** · **9 Payment**. Types 1–6 increase the customer balance; 7–9 reduce it.

PLUS open table (RM20101) mix: type 1 705,469 · 9 219,135 · 7 21,497 · 8 18,770 · 3 10,948. History: 1 2,494,279 · 9 755,325 · 7 171,846 · 3 82,514 · 8 74,280.

- `VOIDSTTS`: 0 normal · 1 voided · 2 seen on 134 payments (GP uses 2 for NSF-style reversal; verify with ePlus before relying on it).
- Amounts: `ORTRXAMT` original amount; `CURTRXAM` remaining (unapplied) amount; `SLSAMNT`, `COSTAMNT`, `FRTAMNT`, `MISCAMNT`, `TAXAMNT`, `TRDISAMT`, `CASHAMNT`, `DISTKNAM`, `WROFAMNT`.
- Dates: `DOCDATE`, `DUEDATE`, `GLPOSTDT`, `POSTDATE`, `DINVPDOF` (date invoice paid off), `VOIDDATE`.
- `CSPORNBR` customer PO, `SLPRSNID`, `SLSTERCD`, `CURNCYID`, `PYMTRMID`, `CHEKNMBR` (check number on payments), `CBKIDCHK` / `CBKIDCSH` / `CBKIDCRD` checkbook by tender, `CSHRCTYP` cash receipt type.
- `TRXSORCE` prefixes: `SLSTE` SOP sales entry, `RMSLS` RM sales entry, `RMCSH` cash receipts, `RMAPY` apply, `RMMSC` voided-trx maintenance, `SLSDP` sales deposits (all from SY01000).

## Tested queries

Open receivables — signed so credits/payments reduce the balance. PLUS 2026-09-25: 28,923 documents, 2,713 customers, net **−$60,841,136.52** (open invoices ≈ $618M offset by unapplied payments ≈ $659M + credits — see finding below):
```sql
SELECT r.CUSTNMBR, RTRIM(c.CUSTNAME) AS customer, r.RMDTYPAL, RTRIM(r.DOCNUMBR) AS doc_number,
       r.DOCDATE, r.DUEDATE, r.ORTRXAMT, r.CURTRXAM,
       CASE WHEN r.RMDTYPAL <= 6 THEN r.CURTRXAM ELSE -r.CURTRXAM END AS open_balance
FROM RM20101 r JOIN RM00101 c ON c.CUSTNMBR = r.CUSTNMBR
WHERE r.VOIDSTTS = 0 AND r.CURTRXAM <> 0
ORDER BY r.CUSTNMBR, r.DOCDATE;
```

Customer balance as GP reports it (summary table) — use to reconcile the detail above:
```sql
SELECT c.CUSTNMBR, RTRIM(c.CUSTNAME) AS customer, s.*
FROM RM00103 s JOIN RM00101 c ON c.CUSTNMBR = s.CUSTNMBR
WHERE c.INACTIVE = 0;
-- or the shipped view: SELECT [Customer Number],[Customer Name],[Customer Balance],[Aging Bucket1],… FROM Customers
```

Cash receipt with what it was applied to:
```sql
SELECT pay.CUSTNMBR, RTRIM(pay.DOCNUMBR) AS receipt, pay.DOCDATE, pay.ORTRXAMT AS receipt_amount, RTRIM(pay.CHEKNMBR) AS check_no,
       RTRIM(a.APTODCNM) AS invoice, a.APTODCTY, a.APPTOAMT, a.DISTKNAM, a.WROFAMNT, a.GLPOSTDT
FROM RM20101 pay
JOIN RM30201 a ON a.APFRDCNM = pay.DOCNUMBR AND a.APFRDCTY = pay.RMDTYPAL AND a.CUSTNMBR = pay.CUSTNMBR
WHERE pay.RMDTYPAL = 9 AND pay.DOCDATE >= '2026-04-01';
```

Customer master extract for conversion (active, with bill-to and ship-to):
```sql
SELECT c.CUSTNMBR, RTRIM(c.CUSTNAME) AS name, RTRIM(c.CUSTCLAS) AS class, RTRIM(c.CPRCSTNM) AS parent,
       c.INACTIVE, c.HOLD, RTRIM(c.PYMTRMID) AS terms, RTRIM(c.CURNCYID) AS currency, RTRIM(c.SLPRSNID) AS salesperson,
       RTRIM(c.TAXSCHID) AS tax_schedule, c.CRLMTTYP, c.CRLMTAMT,
       RTRIM(b.ADDRESS1) AS billto_addr1, RTRIM(b.CITY) AS billto_city, RTRIM(b.STATE) AS billto_state, RTRIM(b.ZIP) AS billto_zip, RTRIM(b.COUNTRY) AS billto_country,
       RTRIM(s.ADDRESS1) AS shipto_addr1, RTRIM(s.CITY) AS shipto_city, RTRIM(s.STATE) AS shipto_state,
       ar.ACTNUMST AS ar_account
FROM RM00101 c
LEFT JOIN RM00102 b ON b.CUSTNMBR = c.CUSTNMBR AND b.ADRSCODE = c.PRBTADCD
LEFT JOIN RM00102 s ON s.CUSTNMBR = c.CUSTNMBR AND s.ADRSCODE = c.PRSTADCD
LEFT JOIN GL00105 ar ON ar.ACTINDX = c.RMARACC
WHERE c.INACTIVE = 0;
```

Customer master status mix in PLUS: 18,045 active (INACTIVE=0) of which 275 on hold; 13,058 inactive of which 11,220 are also on hold.

Friendly views: `Customers` (balances, aging buckets, lifetime totals), `CustomerAddress`, `ReceivablesTransactions` (open+history unioned, `[Document Type]`, `[Aging Bucket Description]`, `[Current Trx Amount]`), `ReceivablesApply_Open`, `rmHistoryTransactions`, `rmWorkTransactions`.

## Data-quality findings (PLUS, 2026-09-25)

- `RM20101` has an invoice dated **4729-03-07**; `SOP30200` has documents dated 3475, 3517, 4729, 6417, 9109. Filter `DOCDATE <= '2030-12-31'` (or similar) in any date-driven extract and report the exceptions.
- Unapplied payments in `RM20101` (type 9 with `CURTRXAM <> 0`) total ≈ $659M against ≈ $618M of open invoices. Either large amounts of cash are genuinely unapplied or applies were done in a way that did not update `CURTRXAM`; reconcile to `RM00103`/`Customers.[Customer Balance]` and confirm with ePlus before using detail-level open AR for conversion.
- History has not been rolled forward since 2024-10-31: expect ~700k fully-applied invoices sitting in the open table with `CURTRXAM = 0`.
- `RM00101.CURNCYID` is blank for 2,888 customers.
