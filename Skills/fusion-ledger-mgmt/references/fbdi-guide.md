# FBDI guide: general ledger

`python scripts/fusion.py fbdi <TABLE>` prints the CSV columns **in file order**, date masks, template link, UCM account and
process, all taken from Oracle's control files. If you build a CSV without the template, that order is what counts: no header row,
and every column present even when empty.

## The files

| Load | Interface table | Process | UCM account |
|---|---|---|---|
| Journals | `GL_INTERFACE` | Import Journals | `fin$/generalLedger$/import$` |
| Budget balances | `GL_BUDGET_INTERFACE` | Validate and Upload Budgets | `fin$/generalLedgerBudgetBalance$/import$` |
| Daily rates | `GL_DAILY_RATES_INTERFACE` | Import and Calculate Daily Rates | as journals |
| Account combinations | `GL_BULK_COMBINATIONS_INT` | Import Account Combinations | as journals |
| Cross-validation rules | `GL_CROSS_VALIDATION_RULES_INT` | Manage Account Combination Validation Rules | as journals |
| Segment values and hierarchies | `GL_SEGMENT_VALUES_INTERFACE`, `GL_SEGMENT_HIER_INTERFACE` | Import Segment Values and Hierarchies | as journals |

**Order for a conversion:** segment values and hierarchies, cross-validation rules, combinations (if they aren't created on the fly),
rates, then journals.

## Journal rows

| Column | Rule |
|---|---|
| `STATUS` | `NEW` |
| `LEDGER_ID` | the ID of the target ledger. Look it up per pod: it differs between pods |
| `ACCOUNTING_DATE` | in an open period |
| `USER_JE_SOURCE_NAME`, `USER_JE_CATEGORY_NAME` | names, exactly as in the pod |
| `CURRENCY_CODE`, `ACTUAL_FLAG` | entered currency; `A` for actuals |
| `SEGMENT1` to `SEGMENT30` | in the order of the chart of accounts, as text, leading zeros kept |
| `ENTERED_DR`, `ENTERED_CR` | one of them, positive |
| `ACCOUNTED_DR`, `ACCOUNTED_CR` | only if you fix the converted amount yourself |
| `REFERENCE1`, `REFERENCE4`, `REFERENCE10` | batch name, journal name, line description |
| `GROUP_ID` | one number per load, so an import picks up only your rows |

- **Balance per balancing segment value,** not just in total, unless intercompany balancing is set up to do it for you.
- **Foreign currency:** either a rate type and date, or type `User` with your own rate, or accounted amounts. Leave conversion columns
  empty on ledger-currency rows.
- **Suspense hides errors.** If suspense posting is on, a bad account can import and land there. Check the suspense account afterwards.
- Summarize to one line per account and period unless the detail is really needed.

## Opening balances

1. Choose the opening period and load it as journals with a conversion source.
2. Balance sheet accounts: the closing balance of the period before. Income statement: either activity by period, or the net result in
   retained earnings. Never both.
3. Post, then compare every account with the source trial balance.
4. Accounts fed by converted payables, receivables or assets need an agreed owner: this load or the subledger.

## Load a file by REST (`erpintegrations`)

The same four calls work for every FBDI file in this skill.

1. **Upload and import in one step** (after Oracle's example): `POST erpintegrations`

   ```json
   {
     "OperationName": "importBulkData",
     "DocumentContent": "<base64 of the zip>",
     "ContentType": "zip",
     "FileName": "journals.zip",
     "DocumentAccount": "fin$/generalLedger$/import$",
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

## When rows fail

- Failed rows stay in `GL_INTERFACE` with `STATUS` changed from `NEW` to an error code. `STATUS_DESCRIPTION` and the import report explain it.
- Common causes: account doesn't exist and can't be created; period not open; unbalanced; unknown source or category; missing rate.
- One bad line usually stops its whole journal. Correct the rows, or delete them by group and resend, but **check first that nothing from
  the group was imported**, or it goes in twice.
