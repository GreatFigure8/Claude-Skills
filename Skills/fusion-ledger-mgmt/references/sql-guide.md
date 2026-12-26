# SQL guide: general ledger and subledger accounting

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- Header and batch are joined by `JE_BATCH_ID`. Posted is `GL_JE_HEADERS.STATUS = 'P'`.
- `GL_JE_HEADERS.JE_SOURCE` and `JE_CATEGORY` are codes. Names are in the `_TL` tables.
- **`GL_BALANCES` traps:** filter `ACTUAL_FLAG`, `CURRENCY_CODE` and leave out translated rows (`TRANSLATED_FLAG`), or you double count.
  `BEGIN_BALANCE_*` plus `PERIOD_NET_*` is the closing balance.
- `GL_CODE_COMBINATIONS.SUMMARY_FLAG = 'N'` leaves out summary accounts.
- `GL_PERIOD_STATUSES` has a row per application; 101 is General Ledger. `CLOSING_STATUS`: `O` open, `C` closed, `F` future, `N` never opened.

## Trial balance

```sql
SELECT l.name AS ledger, b.period_name, c.segment1, c.segment2, c.segment3, c.account_type,
       SUM(NVL(b.begin_balance_dr, 0) - NVL(b.begin_balance_cr, 0)) AS opening,
       SUM(NVL(b.period_net_dr, 0) - NVL(b.period_net_cr, 0)) AS movement,
       SUM(NVL(b.begin_balance_dr, 0) - NVL(b.begin_balance_cr, 0)
         + NVL(b.period_net_dr, 0) - NVL(b.period_net_cr, 0)) AS closing
FROM   gl_balances b
JOIN   gl_ledgers l ON l.ledger_id = b.ledger_id AND l.currency_code = b.currency_code
JOIN   gl_code_combinations c ON c.code_combination_id = b.code_combination_id
WHERE  l.name = :p_ledger
AND    b.period_name = :p_period
AND    b.actual_flag = 'A'
AND    b.translated_flag IS NULL
AND    c.summary_flag = 'N'
GROUP  BY l.name, b.period_name, c.segment1, c.segment2, c.segment3, c.account_type
```

Which segment is the account varies. `FND_KF_SEGMENTS_B` gives each segment's `COLUMN_NAME` and `SEQUENCE_NUMBER` for a structure.

## Journal lines

```sql
SELECT jb.name AS batch, jh.name AS journal, s.user_je_source_name, jh.period_name, jh.status,
       jl.je_line_num, jl.entered_dr, jl.entered_cr, jl.accounted_dr, jl.accounted_cr, jl.description
FROM   gl_je_batches jb
JOIN   gl_je_headers jh ON jh.je_batch_id = jb.je_batch_id
JOIN   gl_je_lines jl ON jl.je_header_id = jh.je_header_id
JOIN   gl_je_sources_tl s ON s.je_source_name = jh.je_source AND s.language = USERENV('LANG')
WHERE  jh.ledger_id = :p_ledger_id
AND    jh.period_name = :p_period
```

## From a journal line down to the transaction

```sql
SELECT jl.je_header_id, jl.je_line_num, xl.accounted_dr, xl.accounted_cr, xl.accounting_class_code,
       te.entity_code, te.transaction_number, te.source_id_int_1
FROM   gl_je_lines jl
JOIN   gl_import_references gr ON gr.je_header_id = jl.je_header_id AND gr.je_line_num = jl.je_line_num
JOIN   xla_ae_lines xl ON xl.gl_sl_link_id = gr.gl_sl_link_id AND xl.gl_sl_link_table = gr.gl_sl_link_table
JOIN   xla_ae_headers xh ON xh.ae_header_id = xl.ae_header_id AND xh.application_id = xl.application_id
JOIN   xla_transaction_entities te ON te.entity_id = xh.entity_id AND te.application_id = xh.application_id
WHERE  jl.je_header_id = :p_je_header_id
```

`ENTITY_CODE` says what `SOURCE_ID_INT_1` is: an invoice ID for payables invoices, a transaction ID for receivables, and so on.

## Import errors

```sql
SELECT gi.status, gi.status_description, COUNT(*) AS row_count, SUM(gi.entered_dr) AS dr, SUM(gi.entered_cr) AS cr
FROM   gl_interface gi
WHERE  gi.group_id = :p_group_id
GROUP  BY gi.status, gi.status_description
```

## Is the period open?

```sql
SELECT l.name, ps.period_name, ps.closing_status
FROM   gl_period_statuses ps
JOIN   gl_ledgers l ON l.ledger_id = ps.ledger_id
WHERE  ps.application_id = 101
AND    ps.period_name = :p_period
```
