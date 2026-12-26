# FBDI guide: items, opening stock, standard costs

`python scripts/fusion.py fbdi <TABLE>` prints the CSV columns **in file order**, date masks, template link, UCM account and
process, all taken from Oracle's control files. If you build a CSV without the template, that order is what counts: no header row,
and every column present even when empty.

## The files

| Load | Interface tables | Process | UCM account |
|---|---|---|---|
| Items and children | `EGP_SYSTEM_ITEMS_INTERFACE`, `EGP_ITEM_CATEGORIES_INTERFACE`, `EGP_ITEM_REVISIONS_INTERFACE`, `EGP_ITEM_RELATIONSHIPS_INTF`, `EGO_ITEM_ASSOCIATIONS_INTF` and more | Item Import Job | `scm$/item$/import$` |
| Movements, opening stock | `INV_TRANSACTIONS_INTERFACE`, `INV_TRANSACTION_LOTS_INTERFACE`, `INV_SERIAL_NUMBERS_INTERFACE`, `CST_I_INCOMING_TXN_COSTS` | Create Inventory Transactions | `scm$/inventoryTransaction$/import$` |
| Standard costs | `CST_INTERFACE_STD_COST_HEADERS`, `CST_INTERFACE_STD_COST_DETAILS` | Define Standard Costs | `scm$/standardCost$/import$` |
| Balance messages | `INV_BALANCE_TXNS_INT` | Manage Inventory Balances Process | `scm$/inventoryBalanceMessage$/import$` |
| Items by reference organization | `EGP_IMPORT_REF_ORG_ITEMS_INT` | Import Reference Organization Items | `scm$/item$/import$` |

## Items

- `TRANSACTION_TYPE`: `CREATE` for new, `UPDATE` for existing, `SYNC` for either. A rerun with `CREATE` rejects what's already there.
- `BATCH_ID` must be the batch you give the import. A mismatch finishes fast with nothing loaded.
- **Minimum:** `ITEM_NUMBER`, `ORGANIZATION_CODE`, `DESCRIPTION`, `ITEM_CATALOG_GROUP_NAME`, `PRIMARY_UOM_NAME`, and usually `TEMPLATE_NAME`. Class,
  template and unit must match the pod's names exactly.
- **Master organization first,** in its own import. Then one row per item and stocking organization, with little else on it.
- Lot, serial, revision and locator control are hard to change once there's stock. Settle them before go-live.
- Load in waves: 100 items, then 1,000, then the rest. Item errors come in patterns.

## Opening stock

1. Items, organizations, subinventories, locators and costs are in place, and the inventory period is open.
2. One `INV_TRANSACTIONS_INTERFACE` row per item, subinventory, locator and revision, as a miscellaneous receipt or a transaction type of your
   own: `ORGANIZATION_NAME`, `ITEM_NUMBER`, `SUBINVENTORY_CODE`, `TRANSACTION_QUANTITY`, `TRANSACTION_UNIT_OF_MEASURE`, `TRANSACTION_DATE`,
   `TRANSACTION_TYPE_NAME`, plus the offset account.
3. `PROCESS_FLAG` says the row is ready, and `TRANSACTION_MODE` how it's processed. Take both from Oracle's template notes.
4. **Lots:** `INV_LOTSERIAL_INTERFACE_NUM` on the movement equals `INV_LOT_INTERFACE_NUM` on the lot row. Lot quantities add up to the movement.
5. **Serials:** the same number equals `INV_SERIAL_INTERFACE_NUM` on the serial row, or the lot row carries it for items with both. A range runs
   from `FM_SERIAL_NUMBER` to `TO_SERIAL_NUMBER`.
6. Offset to a conversion account that the opening journal clears to zero. If it doesn't clear, value is missing.
7. Negative source balances don't load as receipts. Get them corrected in the source.

## Standard costs

`CST_INTERFACE_STD_COST_HEADERS` names the scenario, item, cost organization and book; the details give a cost element and `UNIT_COST`. The two tie on
`EXTERNAL_SYSTEM_REFERENCE` and `EXTERNAL_SYSTEM_REF_ID`. Loading isn't enough: the scenario must be published, and that should happen before stock arrives.

## Load a file by REST (`erpintegrations`)

The same four calls work for every FBDI file in this skill.

1. **Upload and import in one step** (after Oracle's example): `POST erpintegrations`

   ```json
   {
     "OperationName": "importBulkData",
     "DocumentContent": "<base64 of the zip>",
     "ContentType": "zip",
     "FileName": "items.zip",
     "DocumentAccount": "scm$/item$/import$",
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

- **Items:** `EGP_IMPORT_ERRORS`. It also holds success and trace messages, and must be joined on the transaction, not just the request. Use the
  query in `references/sql-guide.md`.
- **Movements:** `ERROR_CODE` and `ERROR_EXPLANATION` on `INV_TRANSACTIONS_INTERFACE`. Failed rows stay, and can be fixed and resubmitted on the
  staged transactions page.
- **Fix the first error on an item, then retest.** Many later errors follow from it.
