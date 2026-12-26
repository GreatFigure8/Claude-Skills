# Crosswalk: business object, load file, table, REST resource

| Object | FBDI interface table | Main tables | REST |
|---|---|---|---|
| Asset identity | `FA_MASS_ADDITIONS` | `FA_ADDITIONS_B`, `FA_ADDITIONS_TL` | none |
| Asset in a book: cost, life, method | the same | `FA_BOOKS` | none |
| Assignment: units, location, person, expense account | `FA_MASSADD_DISTRIBUTIONS` | `FA_DISTRIBUTION_HISTORY`, `FA_LOCATIONS` | none |
| Source invoice line | columns on the addition | `FA_ASSET_INVOICES` | none |
| Depreciation by period | reserve and YTD on the addition | `FA_DEPRN_SUMMARY`, `FA_DEPRN_DETAIL` | none |
| Adjustment | `FA_ADJUSTMENTS_T`, `FA_ADJ_SRC_LINES_T` | `FA_TRANSACTION_HEADERS`, `FA_BOOKS` | none |
| Retirement | `FA_RETIREMENTS_T`, `FA_RETIREMENT_DISTS_T`, `FA_RET_SRC_LINES_T` | `FA_RETIREMENTS` | none |
| Transfer | `FA_TRANSFERS_T`, `FA_TRANSFER_DISTS_T` | `FA_DISTRIBUTION_HISTORY` | none |
| Physical inventory | `FA_INVENTORY_INT` | see the pod | none |
| Book | setup | `FA_BOOK_CONTROLS` | `fixedAssetBooksLOV`, read only |
| Category and its defaults | setup | `FA_CATEGORIES_B`, `FA_CATEGORY_BOOKS`, `FA_CATEGORY_BOOK_DEFAULTS` | `fixedAssetCategoriesLOV`, read only |
| Method, convention, periods | setup | `FA_METHODS`, `FA_CONVENTION_TYPES`, `FA_DEPRN_PERIODS`, `FA_CALENDAR_PERIODS` | none |
| Leased asset | not here | not here | `leaseAssets` |
| Submit a load, read its output | - | - | `erpintegrations` |

"None" means none in Oracle's current Financials REST spec.

## Names that differ

| Meaning | Load file | Table |
|---|---|---|
| Cost | `FIXED_ASSETS_COST` | `FA_BOOKS.COST` |
| Units | `FIXED_ASSETS_UNITS` | `FA_ADDITIONS_B.CURRENT_UNITS` |
| Accumulated depreciation | `DEPRN_RESERVE` | `FA_DEPRN_SUMMARY.DEPRN_RESERVE` |
| Year-to-date depreciation | `YTD_DEPRN` | `FA_DEPRN_SUMMARY.YTD_DEPRN` |
| Category | `CATEGORY_SEGMENT1` to `CATEGORY_SEGMENT7` | `FA_ADDITIONS_B.ASSET_CATEGORY_ID` |
| Location | `LOCATION_SEGMENT1` to `LOCATION_SEGMENT7` on the distribution | `FA_DISTRIBUTION_HISTORY.LOCATION_ID` |
| Expense account | `DEPRN_EXPENSE_SEGMENT1` onward | `FA_DISTRIBUTION_HISTORY.CODE_COMBINATION_ID` |
| Person | `EMPLOYEE_EMAIL_ADDRESS` | `FA_DISTRIBUTION_HISTORY.ASSIGNED_TO` |
