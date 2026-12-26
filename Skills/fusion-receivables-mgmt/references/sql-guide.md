# SQL guide: receivables and customers

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- **Open balance:** `AR_PAYMENT_SCHEDULES_ALL.AMOUNT_DUE_REMAINING`. Open is `STATUS = 'OP'`.
- `CLASS` separates invoices (`INV`), credit memos (`CM`), debit memos (`DM`) and receipts (`PMT`). Receipts and credits are negative.
- Customer accounts, account sites and site uses have **no `ORG_ID`**; sites carry `SET_ID`. The business unit is on the transaction.
- `HZ_CUSTOMER_PROFILES_F` is date-effective, and an account-level row has `SITE_USE_ID IS NULL`.
- Transaction types and sources join on `CUST_TRX_TYPE_SEQ_ID` and `BATCH_SOURCE_SEQ_ID`.
- Sum lines with an explicit `LINE_TYPE`: tax is its own line.

## Open items and aging

```sql
SELECT bu.bu_name, hp.party_name AS customer, ca.account_number, ps.trx_number, ps.class,
       ps.invoice_currency_code, ps.due_date, ps.amount_due_original, ps.amount_due_remaining,
       TRUNC(SYSDATE) - ps.due_date AS days_late
FROM   ar_payment_schedules_all ps
JOIN   hz_cust_accounts ca ON ca.cust_account_id = ps.customer_id
JOIN   hz_parties hp ON hp.party_id = ca.party_id
JOIN   fun_all_business_units_v bu ON bu.bu_id = ps.org_id
WHERE  ps.status = 'OP'
```

This is open today. For a past date you must add back applications and adjustments made since then.

## Invoice with its bill-to

```sql
SELECT t.trx_number, t.trx_date, t.complete_flag, l.line_number, l.line_type, l.description,
       l.extended_amount, ca.account_number, su.location AS bill_to_site
FROM   ra_customer_trx_all t
JOIN   ra_customer_trx_lines_all l ON l.customer_trx_id = t.customer_trx_id
JOIN   hz_cust_accounts ca ON ca.cust_account_id = t.bill_to_customer_id
JOIN   hz_cust_site_uses_all su ON su.site_use_id = t.bill_to_site_use_id
WHERE  t.customer_trx_id = :p_customer_trx_id
ORDER  BY l.line_number
```

## What a receipt paid

```sql
SELECT cr.receipt_number, cr.amount, ra.status, ra.amount_applied, t.trx_number
FROM   ar_cash_receipts_all cr
JOIN   ar_receivable_applications_all ra ON ra.cash_receipt_id = cr.cash_receipt_id AND ra.display = 'Y'
LEFT JOIN ra_customer_trx_all t ON t.customer_trx_id = ra.applied_customer_trx_id
WHERE  cr.cash_receipt_id = :p_cash_receipt_id
```

`STATUS` is `APP` for applied, `UNAPP` for unapplied, `ACC` for on account.

## AutoInvoice errors

```sql
SELECT e.message_text, e.invalid_value, COUNT(*) AS lines
FROM   ra_interface_errors_all e
JOIN   ra_interface_lines_all il ON il.interface_line_id = e.interface_line_id
WHERE  il.batch_source_name = :p_source
GROUP  BY e.message_text, e.invalid_value
ORDER  BY lines DESC
```

## Customers not ready for invoices

```sql
SELECT ca.account_number
FROM   hz_cust_accounts ca
WHERE  ca.status = 'A'
AND    NOT EXISTS (SELECT 1
                   FROM   hz_cust_acct_sites_all s
                   JOIN   hz_cust_site_uses_all u ON u.cust_acct_site_id = s.cust_acct_site_id
                   WHERE  s.cust_account_id = ca.cust_account_id
                   AND    u.site_use_code = 'BILL_TO' AND u.status = 'A')
```

## Tie out a conversion

By business unit, currency and class: count, signed original amount and remaining amount against the source subledger, then against
the receivables account in the ledger. List transactions with `COMPLETE_FLAG = 'N'` separately; they're in no balance.
