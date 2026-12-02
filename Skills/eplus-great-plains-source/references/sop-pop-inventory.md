# Sales Order Processing, Purchase Order Processing, Inventory

These are the operational modules that feed AR, AP and the GL. Finance conversions need
them for invoice line detail, open POs/receipts (accruals), and on-hand inventory.

## Sales Order Processing (SOP)

| Table | PLUS rows | Notes |
|---|---|---|
| SOP10100 / SOP10200 | 8,138 / 100,017 | **unposted** header / lines (work): quotes, orders, unposted invoices, returns |
| SOP30200 / SOP30300 | 5,691,275 / 19,516,112 | **posted history** header / lines |
| SOP10102 | 14,464,379 | GL distributions (work **and** history) |
| SOP10103 | 7 | payments on sales documents (work and history) |
| SOP10104 | 466,523 | process holds |
| SOP10105 | 40,980,090 | commissions (work and history) — the largest table in PLUS |
| SOP10106 | 5,414,788 | user-defined + comments |
| SOP10107 | 555 | tracking numbers |
| SOP10201 / SOP10202 | 7,761,548 / 17,840,911 | serial/lot numbers, line comments/kit components (work and history) |
| SOP60100 | 936,933 | SOP↔POP link (drop-ship / back-to-back): `SOPNUMBE, SOPTYPE, LNITMSEQ ↔ PONUMBER, ORD` |
| SOP40100 / SOP40200 / SOP40300 / SOP40400 / SOP40500 | 1 / 193 / 7 / 206 / 1,352,735 | setup, document IDs (`DOCID`), … , SOP-POP link setup / number tables |

Keys: header PK `SOPNUMBE, SOPTYPE`; lines PK `SOPTYPE, SOPNUMBE, LNITMSEQ, CMPNTSEQ`.

`SOPTYPE` (Microsoft eConnect docs): **1 Quote · 2 Order · 3 Invoice · 4 Return · 5 Back Order · 6 Fulfillment Order**. PLUS history since 2025-04-01: orders 138,000+, invoices 188,000+, returns 4,700; work table: 7,800 orders, 271 invoices, 67 returns.

Header columns that matter: `DOCID` (document type ID), `DOCDATE, GLPOSTDT, INVODATE, ORDRDATE, ACTLSHIP, DUEDATE`, `CUSTNMBR, CUSTNAME, CSTPONBR` (customer PO), `PRSTADCD` ship-to code + embedded address, `SUBTOTAL, TRDISAMT, FRTAMNT, MISCAMNT, TAXAMNT, DOCAMNT`, `PYMTRMID, SLPRSNID, SALSTERR, LOCNCODE`, `VOIDSTTS`, `TRXSORCE`, `MSTRNUMB` (master number linking quote→order→invoice), `ORIGTYPE/ORIGNUMB` (the document this was transferred from), `CURNCYID`, `BACHNUMB`.

```sql
-- posted invoices with lines for a period
SELECT h.SOPNUMBE, h.DOCDATE, h.CUSTNMBR, RTRIM(h.CUSTNAME) AS customer, RTRIM(h.CSTPONBR) AS cust_po,
       l.LNITMSEQ, RTRIM(l.ITEMNMBR) AS item, RTRIM(l.ITEMDESC) AS item_desc, l.QUANTITY, l.UNITPRCE, l.XTNDPRCE, l.UNITCOST, l.EXTDCOST, RTRIM(l.LOCNCODE) AS site
FROM SOP30200 h JOIN SOP30300 l ON l.SOPNUMBE = h.SOPNUMBE AND l.SOPTYPE = h.SOPTYPE
WHERE h.SOPTYPE = 3 AND h.VOIDSTTS = 0 AND h.DOCDATE BETWEEN '2026-04-01' AND '2026-04-30';
```
(Line column names above — `LNITMSEQ, ITEMNMBR, ITEMDESC, QUANTITY, UNITPRCE, XTNDPRCE, UNITCOST, EXTDCOST, LOCNCODE` — are in the SOP30300 catalog; run `gp_lookup.py table SOP30300` for the full list before adding more.)

Shipped views: `SalesTransactions`, `SalesLineItems`, `SalesDistributions`, `SalesSerialLot`, `sopHistoryTransactions`, `sopWorkTransactions`, and ePlus's `SopDocsWithSerialNumbers` (2022).

## Purchase Order Processing (POP)

| Table | PLUS rows | Notes |
|---|---|---|
| POP10100 / POP10110 | 364,795 / 2,542,471 | **PO header / lines** — open and closed POs stay here until moved to history; `POSTATUS` header, `POLNESTA` line status |
| POP30100 / POP30110 | 1,842,357 / 5,000,561 | PO history (moved by the Remove Completed POs routine) |
| POP10300 / POP10310 | 247 / 772 | unposted receipts header / lines |
| POP30300 / POP30310 | 2,596,241 / 6,761,124 | posted receipts header / lines: `POPRCTNM`, `POPTYPE`, `VNDDOCNM` (vendor invoice no.), `receiptdate`, `VCHRNMBR` (the AP voucher created) |
| POP10500 | 6,870,017 | receipt line quantities / shipment-invoice matching (work) — a 6.77M-row copy `POP10500_51756341` was made on 2026-06-08 |
| POP30330 / POP30390 | 6,213,274 / 5,999,841 | receipt serial/lot, receipt line detail history |
| POP10150 / POP10600 | 1,995,317 / 1,222,246 | PO line receipt links / receipt distributions |
| POP10390 | 1,832 | receipt distributions work |
| POP70100 | 76,510 | | 

`POTYPE`: 1 Standard · 2 Drop Ship · 3 Blanket · 4 Blanket Drop Ship (PLUS: essentially all Standard). `POPTYPE` on receipts: 1 Shipment · 2 Invoice · 3 Shipment/Invoice (PLUS history: 481k / 431k / 1.68M). `POSTATUS` observed in PLUS: 1 (81,552 open), 2 (38,629), 3 (557), 4 (243), 5 (232,643), 6 (11,152) in POP10100; history is almost entirely 5 and 6. GP documents POSTATUS as 1 New · 2 Released · 3 Change Order · 4 Received · 5 Closed · 6 Canceled — treat this mapping as documentation-based; confirm on live rows (`SELECT POSTATUS, COUNT(*) FROM POP10100 GROUP BY POSTATUS`) before relying on it.

```sql
-- open PO lines (received-not-invoiced accrual candidates start here)
SELECT h.PONUMBER, h.POSTATUS, h.DOCDATE, h.VENDORID, RTRIM(h.VENDNAME) AS vendor, h.CURNCYID,
       l.ORD, l.POLNESTA, RTRIM(l.ITEMNMBR) AS item, l.QTYORDER, l.QTYCANCE, l.UNITCOST, l.EXTDCOST, RTRIM(l.LOCNCODE) AS site
FROM POP10100 h JOIN POP10110 l ON l.PONUMBER = h.PONUMBER
WHERE h.POSTATUS IN (1,2,3,4);
```

Shipped views: `PurchaseOrders`, `PurchaseLineItems`, `PurchaseOrderStatus`, `ReceivingsTransactions`, `ReceivingsLineItems`, `PurchaseRequisitions`, `popWorkTransactions`, `popHistoryTransactions`.

## Inventory (IV)

| Table | PLUS rows | Notes |
|---|---|---|
| IV00101 | 715,539 | Item Master: `ITEMNMBR, ITEMDESC, ITEMTYPE, ITMCLSCD, UOMSCHDL, VCTNMTHD (valuation), CURRCOST, STNDCOST, ITMTRKOP` |
| IV00102 | 8,927,236 | Item Quantity Master: on-hand by item × site (`LOCNCODE`), `QTYONHND, QTYONORD, ATYALLOC` — a row with blank LOCNCODE is the item total |
| IV00103 / IV00105 / IV00106 / IV00107 / IV00108 | | vendors per item, currency, price list, UOM, price list options |
| IV00115 / IV00118 | | site bins / serial-lot? — check catalog |
| IV00200 / IV00300 | 46,830 / 29 | serial / lot masters |
| IV10200 / IV10201 | 7.2M / 7.7M | **purchase receipt layers (cost layers)** and their sales-out detail — the FIFO/LIFO valuation source |
| IV30200 / IV30300 / IV30301 | 845,971 / 16.3M / 22.1M | inventory transaction history header / lines / serial-lot |
| IV30400 / IV30500 | 1.7M / 21.2M | inventory distribution history / transaction amounts history |
| IV40700 / IV40701 | 193 / 62 | sites (`LOCNCODE`) |
| IVC10102 / IVC30102 | 599k / 608k | Invoicing module (non-SOP invoices) work/history line detail |

Shipped views: `Items`, `ItemQuantities`, `InventoryTransactions`, `InventoryPurchaseReceipts` (cost layers), `ivHistoryTransactions`, `ivWorkTransactions`; ePlus custom `csiInventoryLayers` (2017).

```sql
-- on-hand by item and site
SELECT RTRIM(q.ITEMNMBR) AS item, RTRIM(i.ITEMDESC) AS description, RTRIM(q.LOCNCODE) AS site, q.QTYONHND, q.ATYALLOC, q.QTYONORD, i.CURRCOST
FROM IV00102 q JOIN IV00101 i ON i.ITEMNMBR = q.ITEMNMBR
WHERE q.LOCNCODE <> '' AND q.QTYONHND <> 0;
```
