# FBDI guide: AutoInvoice, receipts, customers

`python scripts/fusion.py fbdi <TABLE>` prints the CSV columns **in file order**, date masks, template link, UCM account and
process name, all taken from Oracle's control files. If you build a CSV without the template, that order is what counts, and it
can differ from the sheet: no header row, and every column present even when empty.

## The files

| Load | Interface tables | Process | UCM account |
|---|---|---|---|
| Invoices, credit memos | `RA_INTERFACE_LINES_ALL`, `RA_INTERFACE_DISTRIBUTIONS_ALL`, `RA_INTERFACE_SALESCREDITS_ALL`, `AR_INTERFACE_CONTS_ALL` | Import AutoInvoice | `fin$/autoInvoice$/import$` |
| Receipts | `AR_PAYMENTS_INTERFACE_ALL` | Process Receipts Through Lockbox | `fin$/receivablesStandardReceipt$/import$` |
| Customers | `HZ_IMP_*`, `RA_CUSTOMER_PROFILES_INT_ALL`, bank and receipt method files | Import Trading Community Data in Bulk | `fin$/receivables$/import$` |
| Customer upload | `AR_UPD_CUSTOMERS`, `AR_UPD_CONTACTS`, `AR_UPD_BANK_ACCOUNTS`, `AR_UPD_REF_ACCOUNTS` | Upload Customers | the same |

## AutoInvoice rules

- One row per line. Rows with the same grouping values become one transaction; the batch source's grouping rule decides which.
- **Setup by name:** `BATCH_SOURCE_NAME`, `CUST_TRX_TYPE_NAME`, `TERM_NAME`. The source must be of the imported kind.
- **Customer:** either `BILL_CUSTOMER_ACCOUNT_NUMBER` and `BILL_CUSTOMER_SITE_NUMBER`, or the legacy references used in the
  customer load. Not a mix.
- **Always fill** `INTERFACE_LINE_CONTEXT` and enough `INTERFACE_LINE_ATTRIBUTE1-15` to make each line unique. This is the
  tie to distributions, to errors, and to a credit memo's original invoice. The context must be set up in the pod.
- `LINE_TYPE` is `LINE`, `TAX`, `FREIGHT` or `CHARGES`. `AMOUNT` should equal quantity times price.
- Credit memos are negative, with terms left blank.
- **Distributions:** leave the file out and let AutoAccounting do it, or supply every account class for every line. A `REC` row
  carries 100 percent of the transaction.
- `GL_DATE` must be in an open period. For conversion, also decide whether these entries should reach the ledger at all, or the
  opening balance is counted twice.

## Lockbox receipts

One file holds several record types, told apart by `RECORD_TYPE`; `fusion.py fbdi AR_PAYMENTS_INTERFACE_ALL` prints a layout for each.
A small load can use just the payment and overflow records if the lockbox format in the pod is defined that way. Match the format first.

## Customer Import rules

1. **Order inside the zip:** parties, locations, party sites and uses, accounts, account sites and uses, then profiles, contacts and
   contact points. They load together, but a missing parent fails its children.
2. **Every row carries a source system and a reference.** Reuse exactly the same pair on every file and later on the invoices. The
   source system must exist and be active in the pod.
3. `BATCH_ID` is a number, the same on every file and not used before.
4. Give one party one identifying address, and each account one primary bill-to.
5. The profile file isn't covered by the bulk import's preview. Check it separately.
6. Turn on duplicate matching deliberately, or match against existing customers before you load.

## Load a file by REST (`erpintegrations`)

The same four calls work for every FBDI file in this skill.

1. **Upload and import in one step** (after Oracle's example): `POST erpintegrations`

   ```json
   {
     "OperationName": "importBulkData",
     "DocumentContent": "<base64 of the zip>",
     "ContentType": "zip",
     "FileName": "autoinvoice.zip",
     "DocumentAccount": "fin$/autoInvoice$/import$",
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

## When rows are rejected

- AutoInvoice: `RA_INTERFACE_ERRORS_ALL` has `MESSAGE_TEXT` and `INVALID_VALUE` per line. Failed rows stay in the interface; fix them there
  or purge them before resending, or you get duplicates.
- Customers: `HZ_IMP_ERRORS` by `BATCH_ID`, with the table in `INTERFACE_TABLE_NAME`.
- **Group by message** before touching rows. Setup names and customers that don't resolve cause most of them.
