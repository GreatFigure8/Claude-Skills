# SQL guide: salary tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- `CMP_SALARY` isn't an `_F` table. Its dates are `DATE_FROM` and `DATE_TO`.
- It holds pay on pending changes too: check `SALARY_APPROVED` and `SALARY_TRANSACTION_STATUS` on the pod before reporting.
- `PER_ALL_ASSIGNMENTS_M` needs `effective_latest_change = 'Y'` and an assignment type filter, or rows multiply.
- Compare people on `ANNUAL_FT_SALARY`, and add up cost on `ANNUAL_SALARY`. Mixing them is the usual error.
- Amounts are in `CURRENCY_CODE`. Never sum across currencies.

## Current salary

```sql
SELECT paam.assignment_number, b.name AS salary_basis, s.salary_basis_code, s.currency_code,
       s.date_from, s.salary_amount, s.annual_salary, s.annual_ft_salary, s.fte_value, s.compa_ratio
FROM   cmp_salary s
JOIN   per_all_assignments_m paam
       ON paam.assignment_id = s.assignment_id
      AND paam.assignment_type IN ('E','C','N','P')
      AND paam.effective_latest_change = 'Y'
      AND TRUNC(SYSDATE) BETWEEN paam.effective_start_date AND paam.effective_end_date
JOIN   cmp_salary_bases b
       ON b.salary_basis_id = s.salary_basis_id
WHERE  TRUNC(SYSDATE) BETWEEN s.date_from AND NVL(s.date_to, DATE '4712-12-31')
AND    s.salary_approved = 'Y'
```

## History with percent change

```sql
SELECT s.assignment_id, s.date_from, s.date_to, s.annual_ft_salary,
       ROUND(100 * (s.annual_ft_salary / NULLIF(LAG(s.annual_ft_salary)
             OVER (PARTITION BY s.assignment_id ORDER BY s.date_from), 0) - 1), 2) AS pct_change
FROM   cmp_salary s
WHERE  s.assignment_id = :p_assignment_id
ORDER  BY s.date_from
```

A change of basis makes `SALARY_AMOUNT` jump (hourly to annual) with no real raise; that's why this uses the annual figure.

## After a load

| Check | How |
|---|---|
| Nobody without pay | active assignments with no `CMP_SALARY` row today |
| No overlaps or gaps | order by `DATE_FROM`; each start is the previous `DATE_TO` + 1 |
| Pay not before hire | `DATE_FROM` against the first `EFFECTIVE_START_DATE` of the assignment |
| Annual figures agree | `ANNUAL_SALARY` against the source, with a tolerance for rounding |
| Outside range | `COMPA_RATIO` or `RANGE_POSITION` null or extreme: usually a missing grade or the wrong basis |
