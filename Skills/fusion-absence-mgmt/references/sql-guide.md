# SQL guide: absence tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- `ANC_PER_ABS_ENTRIES` is one row per absence, with `START_DATE` and `END_DATE`. It isn't an `_F` table.
- The setup tables end in `_F`: join them as of a date, and use the `_VL` views for names.
- Filter `ABSENCE_STATUS_CD` and `APPROVAL_STATUS_CD`. Drafts and withdrawn absences stay in the table. List the
  codes in use first with a `GROUP BY`; a withdrawn absence is usually `ORA_WITHDRAWN` †.
- `DURATION` is in the absence's own `UOM`. Never add up hours and days together.
- Balance tables are keyed on the employment terms (`WORK_TERM_ASG_ID`), not the assignment.

## Absences in a period

```sql
SELECT papf.person_number, t.name AS absence_type, e.start_date, e.end_date,
       e.duration, e.uom, e.absence_status_cd, e.approval_status_cd
FROM   anc_per_abs_entries e
JOIN   per_all_people_f papf
       ON papf.person_id = e.person_id
      AND TRUNC(SYSDATE) BETWEEN papf.effective_start_date AND papf.effective_end_date
JOIN   anc_absence_types_vl t
       ON t.absence_type_id = e.absence_type_id
      AND e.start_date BETWEEN t.effective_start_date AND t.effective_end_date
WHERE  e.start_date <= :p_to
AND    NVL(e.end_date, DATE '4712-12-31') >= :p_from
AND    e.absence_status_cd = 'SUBMITTED'
AND    e.approval_status_cd = 'APPROVED'
ORDER  BY papf.person_number, e.start_date
```

## Latest accrual balance per plan

```sql
SELECT x.person_id, x.plan_name, x.accrual_period, x.begin_bal, x.accrued, x.used, x.end_bal
FROM  (SELECT a.person_id, p.name AS plan_name, a.accrual_period, a.begin_bal, a.accrued, a.used, a.end_bal,
              ROW_NUMBER() OVER (PARTITION BY a.per_plan_enrt_id ORDER BY a.accrual_period DESC) AS rn
       FROM   anc_per_accrual_entries a
       JOIN   anc_absence_plans_vl p
              ON p.absence_plan_id = a.plan_id
             AND a.accrual_period BETWEEN p.effective_start_date AND p.effective_end_date
       WHERE  a.accrual_period <= :p_as_of) x
WHERE  x.rn = 1
```

This is the balance at the last accrual calculation, not today's. For a live figure use REST `planBalances`.

## Where a balance came from

```sql
SELECT d.procd_date, d.type, d.value, d.source, d.per_absence_entry_id
FROM   anc_per_acrl_entry_dtls d
WHERE  d.person_id = :p_person_id
AND    d.pl_id = :p_plan_id
ORDER  BY d.procd_date, d.per_accrual_entry_dtl_id
```

## After a load

| Check | How |
|---|---|
| Every balance arrived | sum of `VALUE` by person and plan against the source, on the cutover date |
| No double opening balance | more than one row with the same person, plan, `TYPE` and `PROCD_DATE` |
| Everyone enrolled | active workers with no open `ANC_PER_PLAN_ENROLLMENT` row for the plan |
| Durations sensible | `DURATION` against the source; a steady ratio such as 8 to 7.5 means the wrong schedule |
| No overlap | two approved absences for one person with crossing dates |
| History didn't reduce the balance | movements with `PER_ABSENCE_ENTRY_ID` dated before the opening balance |
