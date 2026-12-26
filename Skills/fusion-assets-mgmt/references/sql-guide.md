# SQL guide: fixed assets

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- `FA_BOOKS` keeps every version of an asset in a book. **The current one has `DATE_INEFFECTIVE IS NULL`.** The same goes for
  `FA_DISTRIBUTION_HISTORY`.
- **Always filter `BOOK_TYPE_CODE`.** Without it, cost is counted once per book.
- Method and life are not on `FA_BOOKS`: join `METHOD_ID` to `FA_METHODS`.
- `FA_DEPRN_SUMMARY` has one row per asset, book and period. Take the latest `PERIOD_COUNTER`; an asset has no new row once it is
  fully depreciated, so "this period" isn't enough.
- A retired asset has `PERIOD_COUNTER_FULLY_RETIRED` set.
- Assignments follow the corporate book, found in `FA_BOOK_CONTROLS.DISTRIBUTION_SOURCE_BOOK`.

## Cost, reserve and net book value

```sql
SELECT ad.asset_number, tl.description, c.concatenated_segments AS category, bk.date_placed_in_service,
       m.method_code, m.life_in_months, bk.cost,
       ds.deprn_reserve, ds.ytd_deprn, bk.cost - NVL(ds.deprn_reserve, 0) AS net_book_value
FROM   fa_books bk
JOIN   fa_additions_b ad ON ad.asset_id = bk.asset_id
JOIN   fa_additions_tl tl ON tl.asset_id = ad.asset_id AND tl.language = USERENV('LANG')
LEFT JOIN fa_methods m ON m.method_id = bk.method_id
JOIN   fa_categories_b c ON c.category_id = ad.asset_category_id
LEFT JOIN fa_deprn_summary ds
       ON ds.asset_id = bk.asset_id AND ds.book_type_code = bk.book_type_code
      AND ds.period_counter = (SELECT MAX(d2.period_counter)
                               FROM   fa_deprn_summary d2
                               WHERE  d2.asset_id = bk.asset_id AND d2.book_type_code = bk.book_type_code)
WHERE  bk.book_type_code = :p_book
AND    bk.date_ineffective IS NULL
AND    bk.period_counter_fully_retired IS NULL
```

## Assignments

```sql
SELECT ad.asset_number, dh.units_assigned, l.concatenated_segments AS location, dh.code_combination_id
FROM   fa_distribution_history dh
JOIN   fa_additions_b ad ON ad.asset_id = dh.asset_id
JOIN   fa_locations l ON l.location_id = dh.location_id
WHERE  dh.book_type_code = :p_corporate_book
AND    dh.date_ineffective IS NULL
```

## Rows still waiting or failed

```sql
SELECT m.posting_status, m.error_msg, COUNT(*) AS row_count, SUM(m.fixed_assets_cost) AS total_cost
FROM   fa_mass_additions m
WHERE  m.book_type_code = :p_book
GROUP  BY m.posting_status, m.error_msg
```

## Tie out a conversion

By book and category: asset count, cost, reserve, year-to-date depreciation, net book value. Then the same totals against the
asset and accumulated depreciation accounts in the ledger, and one period's depreciation against the legacy run.
