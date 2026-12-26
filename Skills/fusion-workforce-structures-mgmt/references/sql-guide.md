# SQL guide: workforce structures

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- `_F` tables are date-effective: filter `TRUNC(SYSDATE) BETWEEN effective_start_date AND effective_end_date` on
  **every** one you join, the `_TL` tables included.
- Names are in `_TL` tables: also filter `language = USERENV('LANG')`.
- `SET_ID` resolves in `FND_SETID_SETS` (`SET_CODE`). Report set and code together; a code alone can repeat.
- A position's department is `ORGANIZATION_ID`, and its headcount is `MAX_PERSONS`.

## Jobs with their valid grades

```sql
SELECT s.set_code, j.job_code, jt.name AS job_name, j.active_status, g.grade_code
FROM   per_jobs_f j
JOIN   per_jobs_f_tl jt
       ON jt.job_id = j.job_id AND jt.language = USERENV('LANG')
      AND TRUNC(SYSDATE) BETWEEN jt.effective_start_date AND jt.effective_end_date
JOIN   fnd_setid_sets s
       ON s.set_id = j.set_id AND s.language = USERENV('LANG')
LEFT JOIN per_valid_grades_f vg
       ON vg.job_id = j.job_id
      AND TRUNC(SYSDATE) BETWEEN vg.effective_start_date AND vg.effective_end_date
LEFT JOIN per_grades_f g
       ON g.grade_id = vg.grade_id
      AND TRUNC(SYSDATE) BETWEEN g.effective_start_date AND g.effective_end_date
WHERE  TRUNC(SYSDATE) BETWEEN j.effective_start_date AND j.effective_end_date
```

## Positions with resolved references

```sql
SELECT p.position_code, pt.name AS position_name, d.name AS department, j.job_code,
       l.internal_location_code AS location_code, p.fte, p.max_persons, par.position_code AS parent_code
FROM   hr_all_positions_f p
JOIN   hr_all_positions_f_tl pt
       ON pt.position_id = p.position_id AND pt.language = USERENV('LANG')
      AND TRUNC(SYSDATE) BETWEEN pt.effective_start_date AND pt.effective_end_date
LEFT JOIN per_departments d
       ON d.organization_id = p.organization_id
      AND TRUNC(SYSDATE) BETWEEN d.effective_start_date AND d.effective_end_date
LEFT JOIN per_jobs_f j
       ON j.job_id = p.job_id
      AND TRUNC(SYSDATE) BETWEEN j.effective_start_date AND j.effective_end_date
LEFT JOIN per_locations l
       ON l.location_id = p.location_id
LEFT JOIN per_position_hierarchy_f ph
       ON ph.position_id = p.position_id
      AND TRUNC(SYSDATE) BETWEEN ph.effective_start_date AND ph.effective_end_date
LEFT JOIN hr_all_positions_f par
       ON par.position_id = ph.parent_position_id
      AND TRUNC(SYSDATE) BETWEEN par.effective_start_date AND par.effective_end_date
WHERE  TRUNC(SYSDATE) BETWEEN p.effective_start_date AND p.effective_end_date
```

## Grade rates

```sql
SELECT g.grade_code, r.rate_type, r.currency_code, r.rate_frequency,
       v.minimum, v.mid_value, v.maximum, v.value
FROM   per_rates_f r
JOIN   per_rate_values_f v
       ON v.rate_id = r.rate_id
      AND TRUNC(SYSDATE) BETWEEN v.effective_start_date AND v.effective_end_date
JOIN   per_grades_f g
       ON g.grade_id = v.rate_object_id
      AND TRUNC(SYSDATE) BETWEEN g.effective_start_date AND g.effective_end_date
WHERE  v.rate_object_type = 'GRADE'
AND    TRUNC(SYSDATE) BETWEEN r.effective_start_date AND r.effective_end_date
```

`RATE_OBJECT_ID` points at a grade or a step, depending on `RATE_OBJECT_TYPE`. Select its distinct values on the pod
before trusting the filter above.

## Locations and departments

```sql
SELECT l.internal_location_code, lt.location_name, ld.active_status, a.address_line_1, a.town_or_city, a.postal_code
FROM   per_locations l
JOIN   per_location_details_f ld
       ON ld.location_id = l.location_id
      AND TRUNC(SYSDATE) BETWEEN ld.effective_start_date AND ld.effective_end_date
JOIN   per_location_details_f_tl lt
       ON lt.location_details_id = ld.location_details_id AND lt.language = USERENV('LANG')
      AND TRUNC(SYSDATE) BETWEEN lt.effective_start_date AND lt.effective_end_date
LEFT JOIN per_addresses_f a
       ON a.address_id = ld.main_address_id
      AND TRUNC(SYSDATE) BETWEEN a.effective_start_date AND a.effective_end_date
```

`PER_DEPARTMENTS` already filters organizations to departments. For every classification an organization holds, join
`HR_ALL_ORGANIZATION_UNITS_F` to `HR_ORG_UNIT_CLASSIFICATIONS_F` on `ORGANIZATION_ID`.

## After a load

- Compare counts per object with the file, by `SOURCE_SYSTEM_OWNER` in `HRC_INTEGRATION_KEY_MAP`; `SURROGATE_ID` is the
  Fusion ID.
- List workers dated before their job, grade, location or department exists.
- List positions whose `BUSINESS_UNIT_ID` has no access to the job's set.
