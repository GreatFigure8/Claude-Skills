# FBDI guide: fixed assets

`python scripts/fusion.py fbdi <TABLE>` prints the CSV columns **in file order**, date masks, template link and process, all taken
from Oracle's control files. If you build a CSV without the template, that order is what counts: no header row, and every column
present even when empty.

## The files

| Load | Interface tables | Process |
|---|---|---|
| Additions | `FA_MASS_ADDITIONS`, `FA_MASSADD_DISTRIBUTIONS`, `FA_MC_MASS_RATES` | Post Mass Additions |
| Adjustments | `FA_ADJUSTMENTS_T`, `FA_ADJ_SRC_LINES_T` | Post Mass Fixed Asset Financial Transactions |
| Retirements | `FA_RETIREMENTS_T`, `FA_RETIREMENT_DISTS_T`, `FA_RET_SRC_LINES_T` | Post Mass Retirements |
| Transfers | `FA_TRANSFERS_T`, `FA_TRANSFER_DISTS_T` | Post Mass Transfers |
| Physical inventory | `FA_INVENTORY_INT` | Asset Physical Inventory Comparison |

All go to UCM account `fin$/fixedAsset$/import$`.

## Additions

- **`MASS_ADDITION_ID`** is your own number. It ties an asset to its distributions inside the file. Keep it the same in both when you
  split a load into batches.
- **Always:** `BOOK_TYPE_CODE`, `DESCRIPTION`, `ASSET_TYPE`, `FIXED_ASSETS_COST`, `FIXED_ASSETS_UNITS`, `DATE_PLACED_IN_SERVICE`, category
  segments, `POSTING_STATUS`.
- **`POSTING_STATUS`** decides what happens: `POST` is ready to become an asset. Rows still in `NEW` or on hold wait for someone.
- **Mid-life assets:** `DEPRN_RESERVE`, `YTD_DEPRN`, `METHOD_CODE`, `LIFE_IN_MONTHS`, `PRORATE_CONVENTION_CODE`. Blank method and life
  take the category's default, which may not be the legacy one.
- **`ASSET_NUMBER`:** give the legacy number to keep it, or leave it blank to have one generated. Either way keep the legacy number
  somewhere you can report on, such as `TAG_NUMBER` or a flexfield.
- `AMORTIZE_FLAG` belongs to changes to existing assets. Don't set it by habit.
- **Distributions:** one row per unit split, with location segments, the expense account and optionally a person's email.
- **Tax books:** load the corporate book first. Then load the tax book's own cost and reserve; don't copy the corporate ones.

## Conversion timing

1. Choose the cutover period. The book's first open period should be the one after the last legacy depreciation run.
2. Load balances as of that legacy run. `YTD_DEPRN` covers only the current fiscal year.
3. Post, then run depreciation in a test pod and compare one period's charge with the legacy system. This is the real test: cost and
   reserve can match while method, life or convention is wrong.
4. Decide whether the ledger's asset balances come from this load or from the opening journal. Not both.

## Load a file by REST (`erpintegrations`)

The same four calls work for every FBDI file in this skill.

1. **Upload and import in one step** (after Oracle's example): `POST erpintegrations`

   ```json
   {
     "OperationName": "importBulkData",
     "DocumentContent": "<base64 of the zip>",
     "ContentType": "zip",
     "FileName": "additions.zip",
     "DocumentAccount": "fin$/fixedAsset$/import$",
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

## When rows don't post

- Read `POSTING_STATUS` and `ERROR_MSG` on `FA_MASS_ADDITIONS`, and the process log.
- Common causes: the category isn't set up **in that book**; the date in service is after the open period; life isn't valid for the
  method; an account fails cross-validation; units across distributions don't add up; reserve is above recoverable cost.
- Fix the rows and post again. Don't reload rows that already became assets.
