# Shipped views, ePlus custom objects, and the data-quality register

## Views you can query (PLUS has 1,320 views; the login can SELECT from them but cannot read their definitions)

**GP "Excel Report" views** (created 2026-06-06 by the 18.8 upgrade; friendly column names with spaces — bracket them):

| Area | Views |
|---|---|
| GL | `Accounts`, `AccountSummary`, `AccountTransactions`, `glOpenTransactions`, `glHistoryTransactions`, `glWorkTransactions`, `GL10000CurrencyTranslationView`, `GL20000CurrencyTranslationView`, `GL30000CurrencyTranslationView` |
| AP | `Vendors`, `VendorAddress`, `VendorItems`, `PayablesTransactions`, `PayablesApply_Open`, `pmOpenTransactions`, `pmHistoryTransactions`, `pmWorkTransactions` |
| AR | `Customers`, `CustomerAddress`, `CustomerItems`, `Prospects`, `ReceivablesTransactions`, `ReceivablesApply_Open`, `rmHistoryTransactions`, `rmWorkTransactions` |
| Bank | `BankTransactions` (CM20200 + CM20300 + checkbook) |
| Sales | `SalesTransactions`, `SalesLineItems`, `SalesDistributions`, `SalesSerialLot`, `sopHistoryTransactions`, `sopWorkTransactions` |
| Purchasing | `PurchaseOrders`, `PurchaseLineItems`, `PurchaseOrderStatus`, `PurchaseRequisitions`, `PurchaseRequisitionLines`, `ReceivingsTransactions`, `ReceivingsLineItems`, `popHistoryTransactions`, `popWorkTransactions` |
| Inventory | `Items`, `ItemQuantities`, `InventoryTransactions`, `InventoryPurchaseReceipts`, `ivHistoryTransactions`, `ivWorkTransactions`, `LandedCostID`, `LandedCostGroupID` |
| Tax | `TaxDetailTransactions` |
| Field Service / Contracts | `Contracts`, `ContractLines`, `HistoryContracts`, `RMAs`, `RTVs`, `FieldServiceCalls`, `Equipment`, `WorkOrders`, `svcContractDeferRev604`, `svcContractLineDeferRev` … |
| Project | `PAProjects`, `PAContracts`, `PABillingOpenTrx`, `PATimesheetTransactions` … (2016) |
| Fixed Assets | `FixedAssets*` exist but the FA tables are empty |
| SmartList Builder | `slb*` (~70 views) mirror the above with different column sets |

Column lists for the main finance views are in the AP/AR/GL/Bank references. Rule of thumb: use the views to *explore* and to give end users readable names; use the base tables for conversion extracts (explicit columns, explicit filters, no hidden unions of 35M-row history).

## ePlus-specific objects in PLUS (not standard GP)

| Object | Type | Created | Rows | What it appears to be |
|---|---|---|---|---|
| `GE_SPP_DETAIL` | table | 2004 | 3,815 | custom (GE = ? — confirm with ePlus) |
| `PM20000GE` | table | 2004 | 21,592 | custom shadow of PM open transactions |
| `GLUpload` | table | 2008 | 215 | GL upload staging |
| `XLImport`, `XLActInf`, `XLVerAct`, `XLFileIn` | tables | 2002/2010 | 114,712 / 16,688 / 15,245 / 16 | Excel import staging/logging |
| `frl_acct_code` | table | 2006 | 7,563 | FRx/Management Reporter account codes |
| `ITEMINFO`, `VENDORINFO` | tables | 2006 | 330 / 148 | custom lookups |
| `RM00101VAR` | table | 2005 | 428 | customer master variant |
| `logTable_Trigger` (86,176), `logTable_Address` (2,555), `logTable_RM_Posted` (639), `logTable_RM`, `logTable_SOP`, `logTable_SOP_Posted` | tables | 2019–2020 | | trigger-based change logs feeding an integration |
| `GP_Polling*`, `ClientIntegration_*`, `csi*`, `RmIntegration_*`, `SopIntegration_*`, `RetotalTax`, `CreateTaxDetailID`, `HandleProcessHold`, `Fix_Locked_*`, `GetTransactionData`, `GetFlexTableValues`, `BatchAddressCleansing` | procedures | 2022-12 | | an external RM/SOP/tax integration layer (polls posted RM/SOP, cleanses addresses, creates tax lines) |
| `SMART_LIST_AP_Distributions` | view | 2013 | | AP distributions with Lease Number |
| `SopDocsWithSerialNumbers`, `csiInventoryLayers`, `csiGLAccountInformation`, `VertexAddressErrors`, `VertexTaxCalcErrors`, `EFP_LiabilitiesWithSubTypes` | views | 2017–2026 | | custom reporting |
| `TableColumnQualityFK` (506), `ColumnFKRelationships`, `TableProfilingSummary`, `DBConfiguration`, `ACColumn` | tables | 2019/2026 | | a profiling/FK-inference tool's metadata (2026-05-06) — worth reading: it may already hold inferred relationships |
| `eConnect_Out`, `eConnect_Out_Setup` (105), `eConnectOutTemp` | tables | 2010 | | eConnect outbound event setup |
| `WorkflowHistory`, `WorkflowTrackingHistory` | tables | 2010 | 0 | |
| `syMSGraphTokenCache` | table | 2026-06 | 0 | GP 18.8 Microsoft Graph e-mail |

**Backup / support copies** (ignore for conversion, but they explain odd row counts): `POP10500_51756341` (6.77M, 2026-06-08), `SOP10200_5170572` (108,978), `PM00204_BACKUP` (221,431), `*_RCT1569109` / `*_RCT1573575` / `*_RCT1575855` etc. (Microsoft support case copies, June–Sept 2026), `*_20220712_CJ` / `*_20260403_CJ` / `MC020104_20260521_CJ`, `RM20101_V3090833`, `SOP10100_R0094274`, `SY01200_EmailCcAddress_Backup_2026061x`. Pattern: `<table>_<case or date>[_initials]`.

## Data-quality register (PLUS, observed 2026-09-25)

| # | Area | Finding | Evidence | Conversion impact |
|---|---|---|---|---|
| DQ-01 | AP history | Document dates with impossible years: 2110 (42 rows), 2424 (18), 2201 (8), 9064 (8), plus singles in 2027–9232; MIN(DOCDATE)=1825 on credit memos | `PM30200 GROUP BY YEAR(DOCDATE)` | date-driven history loads must clamp/repair; flag to ePlus |
| DQ-02 | AR open / SOP | Invoice dated 4729-03-07 in RM20101; SOP30200 documents dated 3475, 3517, 4729, 6417, 9109 | `MAX(DOCDATE)` | same |
| DQ-03 | AR open | ~$659M of type-9 payments with `CURTRXAM <> 0` vs ~$618M open invoices; net open AR negative (−$60.8M) | signed sum on RM20101 | reconcile to RM00103 / Customers view before trusting detail-level open AR |
| DQ-04 | AR history | Paid Transaction Removal last moved documents on 2024-10-31; ~700k fully applied invoices remain in RM20101 | `MAX(DOCDATE)` on RM30101 | "open" = `CURTRXAM <> 0`, never table membership |
| DQ-05 | Currency IDs | `USDOLLARS`, `USD`, `US$`, `1000`, blank all appear as currency IDs on GL20000, PM00200, RM00101, MC00200 | GROUP BY CURNCYID | map all to USD; blanks on 91 vendors / 2,888 customers |
| DQ-06 | Vendor master | 13,453 of 20,566 vendors inactive; 1,832 inactive+hold; CREATDDT=1900-01-01 on legacy rows | `PM00200` | decide active-only vs all for supplier conversion |
| DQ-07 | Customer master | 13,058 of 31,378 inactive; 11,220 inactive+hold; 275 active on hold | `RM00101` | same |
| DQ-08 | Bank rec | Unreconciled non-void items back to 1996 (22,307 deposits, 67,986 checks, 28k adjustments) | `CM20200 WHERE Recond=0` | opening outstanding items list needs cleanup |
| DQ-09 | Bank balances | `CM00100.CURRBLNC` does not tie to a CM20200 recomputation; several huge/negative balances (DFS −15.5B, OPERATING 5.39B) | tested formula | treat GL cash accounts as the balance of record |
| DQ-10 | Fixed Assets | module installed, no data | FA00100 = 0 rows in all companies | FA conversion source is elsewhere |
| DQ-11 | Copies | multiple backup tables with millions of rows | `sys.tables` | exclude by name pattern |
| DQ-12 | Voids | PM30200: 152/148/26 voided payments in 2024/2025/2026; RM20101: 134 payments with VOIDSTTS=2 | | filter `VOIDED=0` / `VOIDSTTS=0` |
