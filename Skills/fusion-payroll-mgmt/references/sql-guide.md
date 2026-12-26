# SQL guide: payroll tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- Tables ending in `_F` are dated: join them all as of the same day. `_DN` tables are not, but have a start and end.
- Names are in the `_VL` views. For stable joins and filters use `BASE_ELEMENT_NAME`, `BASE_NAME` and `BASE_BALANCE_NAME`:
  the display names are translated.
- Filter the LDG, or two countries' elements mix.
- Values are text (`SCREEN_ENTRY_VALUE`, `RESULT_VALUE`). Convert only the input values you know are numbers.
- Result and balance tables are huge. Always give a payroll action, a relationship or a date range.
- Leave bank account numbers out. If you must identify an account, use `MASKED_ACCOUNT_NUM`.

## Current element entries

```sql
SELECT rg.assignment_number, et.base_element_name, iv.base_name AS input_value,
       ev.screen_entry_value, ee.effective_start_date, ee.effective_end_date
FROM   pay_element_entries_f ee
JOIN   pay_entry_usages eu
       ON eu.element_entry_id = ee.element_entry_id
JOIN   pay_rel_groups_dn rg
       ON rg.relationship_group_id = eu.payroll_assignment_id
JOIN   pay_element_types_vl et
       ON et.element_type_id = ee.element_type_id
      AND TRUNC(SYSDATE) BETWEEN et.effective_start_date AND et.effective_end_date
JOIN   pay_element_entry_values_f ev
       ON ev.element_entry_id = ee.element_entry_id
      AND TRUNC(SYSDATE) BETWEEN ev.effective_start_date AND ev.effective_end_date
JOIN   pay_input_values_vl iv
       ON iv.input_value_id = ev.input_value_id
      AND TRUNC(SYSDATE) BETWEEN iv.effective_start_date AND iv.effective_end_date
WHERE  TRUNC(SYSDATE) BETWEEN ee.effective_start_date AND ee.effective_end_date
AND    rg.assignment_number = :p_assignment_number
```

Entries held at relationship level have no assignment on the usage: join `PAY_PAY_RELATIONSHIPS_DN` on
`PAYROLL_RELATIONSHIP_ID` for those.

## Run results for one process

```sql
SELECT pr.payroll_relationship_number, et.base_element_name, iv.base_name AS input_value, rrv.result_value
FROM   pay_payroll_rel_actions ra
JOIN   pay_pay_relationships_dn pr
       ON pr.payroll_relationship_id = ra.payroll_relationship_id
JOIN   pay_payroll_actions pa
       ON pa.payroll_action_id = ra.payroll_action_id
JOIN   pay_run_results rr
       ON rr.payroll_rel_action_id = ra.payroll_rel_action_id
JOIN   pay_run_result_values rrv
       ON rrv.run_result_id = rr.run_result_id
JOIN   pay_element_types_vl et
       ON et.element_type_id = rr.element_type_id
      AND pa.effective_date BETWEEN et.effective_start_date AND et.effective_end_date
JOIN   pay_input_values_vl iv
       ON iv.input_value_id = rrv.input_value_id
      AND pa.effective_date BETWEEN iv.effective_start_date AND iv.effective_end_date
WHERE  ra.payroll_action_id = :p_payroll_action_id
AND    ra.payroll_relationship_id = :p_relationship_id
```

`ACTION_TYPE` on `PAY_PAYROLL_ACTIONS` separates runs, prepayments, costing and the rest. A year-to-date figure is a
balance, not a sum of results you add up yourself: take it from `BalanceView` or the pages.

## Messages from a process

```sql
SELECT ml.message_level, ml.line_text, ml.source_type, ml.source_id
FROM   pay_message_lines ml
WHERE  ml.source_id = :p_action_id
ORDER  BY ml.line_sequence
```

`SOURCE_TYPE` says whether `SOURCE_ID` is the process or one relationship's action.

## After a load

| Check | How |
|---|---|
| Entries complete | count and total by element and input value against the source |
| No doubles | same assignment, element and start date more than once |
| Nothing endless | one-time elements with an end date of 4712-12-31 |
| Everyone on a payroll | active payroll relationships with no `PAY_ASSIGNED_PAYROLLS_DN` row |
| Payment methods whole | percentages under 100 with no remainder method; workers with none get the default |
| One tax card | more than one card of the same definition per relationship in `PAY_DIR_CARDS_F` |
| Balances | year to date by balance and tax unit against the legacy register, to the cent |
