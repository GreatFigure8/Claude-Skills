# SQL guide: employee tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

## What each suffix means

| Suffix | Rows | Filter for "now" |
|---|---|---|
| `_F` | date-effective | `TRUNC(SYSDATE) BETWEEN effective_start_date AND effective_end_date` |
| `_M` | several changes per day | the same, plus `effective_latest_change = 'Y'` |
| none | not date-effective; may have `DATE_FROM` / `DATE_TO` | check the columns |
| trailing `_` | audit shadow | not for reporting |

Forgetting `effective_latest_change` on an `_M` table is the usual cause of duplicate rows.

## Joins that matter

- `PERSON_ID` links everything on the person side. `PER_ALL_PEOPLE_F` has the person number, and points to the
  primary email, phone, national ID and mailing address.
- `PERIOD_OF_SERVICE_ID` links assignments to the work relationship.
- **`PER_ALL_ASSIGNMENTS_M` holds two kinds of row:** employment terms (`ASSIGNMENT_TYPE` = `ET`; also `CT`, `PT`
  for other worker types) and real assignments (`E`, `C`, `N`, `P`). Leave the terms out or headcount doubles.
- Names: `PER_PERSON_NAMES_F` has a global and a local row per person; use `NAME_TYPE = 'GLOBAL'`.
- Addresses go through `PER_PERSON_ADDR_USAGES_F`, which holds the type, to `PER_ADDRESSES_F`.
- Department, job, grade, location and position names are in setup tables this skill doesn't cover.

## Active workers with manager

```sql
SELECT papf.person_number, ppnf.last_name, ppnf.first_name, pea.email_address,
       ppos.date_start, paam.assignment_number, paam.assignment_status_type,
       mgr.person_number AS manager_number
FROM   per_all_people_f papf
JOIN   per_person_names_f ppnf
       ON ppnf.person_id = papf.person_id AND ppnf.name_type = 'GLOBAL'
      AND TRUNC(SYSDATE) BETWEEN ppnf.effective_start_date AND ppnf.effective_end_date
JOIN   per_all_assignments_m paam
       ON paam.person_id = papf.person_id
      AND paam.assignment_type IN ('E','C','N','P')
      AND paam.primary_flag = 'Y'
      AND paam.effective_latest_change = 'Y'
      AND TRUNC(SYSDATE) BETWEEN paam.effective_start_date AND paam.effective_end_date
JOIN   per_periods_of_service ppos
       ON ppos.period_of_service_id = paam.period_of_service_id
LEFT JOIN per_email_addresses pea
       ON pea.email_address_id = papf.primary_email_id
LEFT JOIN per_assignment_supervisors_f pasf
       ON pasf.assignment_id = paam.assignment_id AND pasf.manager_type = 'LINE_MANAGER'
      AND TRUNC(SYSDATE) BETWEEN pasf.effective_start_date AND pasf.effective_end_date
LEFT JOIN per_all_people_f mgr
       ON mgr.person_id = pasf.manager_id
      AND TRUNC(SYSDATE) BETWEEN mgr.effective_start_date AND mgr.effective_end_date
WHERE  TRUNC(SYSDATE) BETWEEN papf.effective_start_date AND papf.effective_end_date
AND    paam.assignment_status_type = 'ACTIVE'
```

Swap `TRUNC(SYSDATE)` for a bind such as `:p_as_of` to report on another date. Someone with two work
relationships can still appear twice; decide with the user which counts.

## Source keys after a load

```sql
SELECT object_name, source_system_owner, source_system_id, surrogate_id
FROM   hrc_integration_key_map
WHERE  source_system_owner = :owner AND source_system_id LIKE :prefix || '%'
```

`SURROGATE_ID` is the Fusion ID, such as `PERSON_ID`. Run this without an object filter once to see the exact
`OBJECT_NAME` values.

## Reconcile a conversion

Compare source and Fusion on distinct persons, active assignments, work relationships by legal employer,
workers with no manager, and national IDs by type (count them, don't list them). Then list the exceptions.
