# Crosswalk: business object, load file, table, REST resource

| Object | FBDI interface table | Main tables | REST |
|---|---|---|---|
| Journal batch | `GL_INTERFACE` | `GL_JE_BATCHES` | `journalBatches` |
| Journal | the same | `GL_JE_HEADERS` | `journalBatches/journalHeaders` |
| Journal line | the same, one row each | `GL_JE_LINES` | `journalBatches/journalHeaders/journalLines` |
| Import errors | `STATUS` on the row | `GL_INTERFACE` | `journalBatches/journalErrors` for batch errors |
| Balance | none: load journals | `GL_BALANCES` | `ledgerBalances`, read only |
| Budget balance | `GL_BUDGET_INTERFACE` | `GL_BALANCES`, by `ACTUAL_FLAG` | `ledgerBalances` |
| Daily rate | `GL_DAILY_RATES_INTERFACE` | `GL_DAILY_RATES` | `currencyRates`, read only |
| Account combination | `GL_BULK_COMBINATIONS_INT` | `GL_CODE_COMBINATIONS` | `accountCombinationsLOV`, read only |
| Segment value | `GL_SEGMENT_VALUES_INTERFACE` | `FND_VS_VALUES_B`, `FND_VS_VALUES_TL` | none here |
| Segment hierarchy | `GL_SEGMENT_HIER_INTERFACE` | tree tables | none here |
| Cross-validation rule | `GL_CROSS_VALIDATION_RULES_INT` | see the pod | none here |
| Ledger, chart of accounts | setup | `GL_LEDGERS`, `FND_KF_STRUCTURES_B`, `FND_KF_SEGMENTS_B` | `ledgersLOV`, `chartOfAccountsLOV` |
| Period and its status | setup | `GL_PERIODS`, `GL_PERIOD_STATUSES` | `accountingPeriodsLOV`, `accountingPeriodStatusLOV` |
| Source, category | setup | `GL_JE_SOURCES_TL`, `GL_JE_CATEGORIES_TL` | `journalSourcesLOV`, `journalCategoriesLOV` |
| Subledger entry | created by accounting | `XLA_AE_HEADERS`, `XLA_AE_LINES` | none here |
| Journal to subledger link | - | `GL_IMPORT_REFERENCES` to `XLA_AE_LINES` | none |

## Names that differ between layers

| Meaning | `GL_INTERFACE` | Table | REST |
|---|---|---|---|
| Accounting date | `ACCOUNTING_DATE` | `GL_JE_LINES.EFFECTIVE_DATE` | `DefaultEffectiveDate` on the batch |
| Source | `USER_JE_SOURCE_NAME` | `GL_JE_HEADERS.JE_SOURCE` is a code; the name is in `GL_JE_SOURCES_TL` | `JeSource`, `UserJeSourceName` |
| Batch name | `REFERENCE1` | `GL_JE_BATCHES.NAME` | `BatchName` |
| Journal name | `REFERENCE4` | `GL_JE_HEADERS.NAME` | on `journalHeaders` |
| Line description | `REFERENCE10` | `GL_JE_LINES.DESCRIPTION` | on the line |
| Account | `SEGMENT1` to `SEGMENT30` | `CODE_COMBINATION_ID` | `AccountCombination` |
