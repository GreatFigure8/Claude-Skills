# FBDI guide: invoices, suppliers, bank accounts

`python scripts/fusion.py fbdi <TABLE>` prints the CSV columns **in file order**, date masks, template link, UCM account and
process name, all taken from Oracle's control files. If you build a CSV without the template, that order is what counts:
no header row, and every column present even when empty.

## The files

| Load | Interface tables | Process | UCM account |
|---|---|---|---|
| Invoices | `AP_INVOICES_INTERFACE`, `AP_INVOICE_LINES_INTERFACE` | Import Payables Invoices | `fin$/payables$/import$` |
| Payment requests | `AP_PAYMENT_REQUESTS_INT` | Import Payables Payment Request | `fin$/payables$/import$` |
| Bank accounts | `IBY_TEMP_EXT_PAYEES`, `IBY_TEMP_EXT_BANK_ACCTS`, `IBY_TEMP_PMT_INSTR_USES` | Import Supplier Bank Accounts | `fin$/payables$/import$` |
| Suppliers | `POZ_SUPPLIERS_INT` | Import Suppliers | `prc$/supplier$/import$` |
| Addresses | `POZ_SUP_ADDRESSES_INT` | Import Supplier Addresses | the same |
| Sites | `POZ_SUPPLIER_SITES_INT` | Import Supplier Sites | the same |
| Site assignments | `POZ_SITE_ASSIGNMENTS_INT` | Import Supplier Site Assignments | the same |
| Contacts | `POZ_SUP_CONTACTS_INT` | Import Supplier Contacts | the same |

Load suppliers in that order. Each step needs the one before it to have worked, so check the counts between steps.

## Invoice file rules

- **`INVOICE_ID` is yours.** Any unique number that ties lines to their header inside the file. It isn't the final ID.
- **Header:** `OPERATING_UNIT`, `SOURCE`, `INVOICE_NUM`, `INVOICE_AMOUNT`, `INVOICE_DATE`, supplier (`VENDOR_NAME` or `VENDOR_NUM`),
  `VENDOR_SITE_CODE`, `INVOICE_CURRENCY_CODE`, `INVOICE_TYPE_LOOKUP_CODE` (`STANDARD`, `CREDIT`, and so on), `TERMS_NAME`,
  `TERMS_DATE`, `GL_DATE`.
- **Line:** `INVOICE_ID`, `LINE_NUMBER`, `LINE_TYPE_LOOKUP_CODE` (`ITEM`, `TAX`, `FREIGHT`, `MISCELLANEOUS`), `AMOUNT`, and
  one of `DIST_CODE_CONCATENATED`, a distribution set, or the purchase order columns.
- **Use `GROUP_ID`** for the batch, and pass it to the import, so a rerun picks up only your rows.
- **Open balance conversion:** load the open amount against one conversion account, keep the original invoice number and
  date, and set `TERMS_DATE` so the due date comes out right. The import calculates due dates; it doesn't take them.
- Turn tax calculation off for converted invoices, or tax is charged twice. Agree this with the tax owner.
- Give the liability account in `ACCTS_PAY_CODE_CONCATENATED` only if it differs from the default.

## Load a file by REST (`erpintegrations`)

The same four calls work for every FBDI file in this skill.

1. **Upload and import in one step** (after Oracle's example): `POST erpintegrations`

   ```json
   {
     "OperationName": "importBulkData",
     "DocumentContent": "<base64 of the zip>",
     "ContentType": "zip",
     "FileName": "invoices.zip",
     "DocumentAccount": "fin$/payables$/import$",
     "JobName": "<job package>,<job definition>",
     "ParameterList": "<the process's parameters in order, #NULL for a blank>",
     "CallbackURL": "#NULL",
     "NotificationCode": "10",
     "JobOptions": "InterfaceDetails=1,ImportOption=Y,PurgeOption=N,ExtractFileType=ALL"
   }
   ```

   `fusion.py` prints the account as `fin/payables/import`; this call wants the form with `$`.
   Get the package, definition and parameter order from the process's definition in the pod. Don't guess them.
   `PurgeOption=Y` clears the interface rows afterwards: leave it at `N` until the load is proven.
2. **Watch it:** `GET erpintegrations?finder=ESSJobStatusRF;requestId=<ReqstId>`
3. **Fetch the log and output:** `GET erpintegrations?finder=ESSJobExecutionDetailsRF;requestId=<ReqstId>,fileType=ALL`.
   `DocumentContent` is a base64 zip.
4. **Read the interface errors.** A job that ends `SUCCEEDED` can still have rejected every row.

`uploadFileToUCM` followed by `submitESSJobRequest` does the same in separate steps, for when a process needs its own order.

Oracle's published example for invoices uses `JobName` `oracle/apps/ess/financials/payables/invoices/transactions,APXIIMPT` and
`ParameterList` `#NULL,<business unit>,#NULL,#NULL,#NULL,#NULL,#NULL,<source>,#NULL,#NULL,#NULL,1,#NULL`.

## When rows are rejected

1. Get the rejection by table and row: `AP_INTERFACE_REJECTIONS` for invoices, `POZ_SUPPLIER_INT_REJECTIONS` for suppliers. Queries
   are in `references/sql-guide.md`.
2. **Group by reason.** Hundreds of rows often share one bad value.
3. Common causes: the site isn't assigned to that business unit; the account fails cross-validation or isn't postable; the
   terms name doesn't match; the invoice already exists; the date is in a closed period.
4. Fix and resend **only the rejected rows**, with a new group.
