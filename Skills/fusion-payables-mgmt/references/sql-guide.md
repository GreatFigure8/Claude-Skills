# SQL guide: payables and suppliers

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- `ORG_ID` is the business unit: `FUN_ALL_BUSINESS_UNITS_V.BU_ID`.
- Supplier names are in `HZ_PARTIES`, joined on `PARTY_ID`. `POZ_SUPPLIERS.SEGMENT1` is the supplier number.
- `POZ_SUPPLIER_SITES_ALL_M` and `POZ_SITE_ASSIGNMENTS_ALL_M` are date-effective: filter on `EFFECTIVE_START_DATE` and
  `EFFECTIVE_END_DATE`.
- Outstanding balance comes from `AP_PAYMENT_SCHEDULES_ALL.AMOUNT_REMAINING`, not from the header.
- Leave out cancelled invoices (`CANCELLED_DATE IS NULL`) unless asked.

## Open invoices

```sql
SELECT bu.bu_name, hp.party_name AS supplier, ps.segment1 AS supplier_number, ai.invoice_num,
       ai.invoice_date, ai.invoice_currency_code, ai.invoice_amount, sch.due_date, sch.amount_remaining
FROM   ap_invoices_all ai
JOIN   ap_payment_schedules_all sch ON sch.invoice_id = ai.invoice_id
JOIN   poz_suppliers ps ON ps.vendor_id = ai.vendor_id
JOIN   hz_parties hp ON hp.party_id = ps.party_id
JOIN   fun_all_business_units_v bu ON bu.bu_id = ai.org_id
WHERE  sch.amount_remaining <> 0
AND    ai.cancelled_date IS NULL
```

## Import rejections

```sql
SELECT r.reject_lookup_code, r.parent_table, COUNT(*) AS rejected_rows, MIN(r.rejection_message) AS sample_message
FROM   ap_interface_rejections r
WHERE  r.load_request_id = :p_load_request_id
GROUP  BY r.reject_lookup_code, r.parent_table
ORDER  BY rejected_rows DESC
```

`PARENT_ID` holds the interface row's `INVOICE_ID` or `INVOICE_LINE_ID`, depending on `PARENT_TABLE`. For suppliers use
`POZ_SUPPLIER_INT_REJECTIONS`, whose detail is in `VALUE` and the token columns.

## Holds still open

```sql
SELECT ai.invoice_num, h.hold_lookup_code, h.hold_reason, h.hold_date
FROM   ap_holds_all h
JOIN   ap_invoices_all ai ON ai.invoice_id = h.invoice_id
WHERE  h.release_lookup_code IS NULL
```

## Payments on an invoice

```sql
SELECT ai.invoice_num, c.check_number, c.check_date, c.status_lookup_code, p.amount
FROM   ap_invoice_payments_all p
JOIN   ap_checks_all c ON c.check_id = p.check_id
JOIN   ap_invoices_all ai ON ai.invoice_id = p.invoice_id
WHERE  ai.invoice_id = :p_invoice_id
```

## Tie out a conversion

Compare with the source by business unit and currency, on all of: invoice count, **credit count separately**, signed total, open
balance, and aging bucket by due date. Matching totals with different counts usually hides a dropped invoice and a duplicate.
Never select bank account numbers; use `IBY_EXT_BANK_ACCOUNTS.MASKED_BANK_ACCOUNT_NUM`.
