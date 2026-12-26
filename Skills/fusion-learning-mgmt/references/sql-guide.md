# SQL guide: learning tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- Tables ending in `_F` are dated. Join each one as of your date, or you count every version.
- **Views ending in `_VL` over dated tables still need the date filter.**
- `WLF_LEARNING_ITEMS_F` holds every kind of item. Filter on `LEARNING_ITEM_TYPE`.
- A learner has a course record *and* an offering record for the same training. Count one type, usually `ORA_COURSE`.
- Learners are in `LEARNER_ID`, a person ID (join to `PER_ALL_PEOPLE_F`).
- `STATUS` gives the state, `SUB_STATUS` the detail such as not started. List the values in the pod before you filter.

## Learning records with title and learner

```sql
SELECT papf.person_number, li.learning_item_number, li.name AS title,
       ar.status, ar.sub_status, ar.calculated_due_date, ar.completion_date, ar.expiration_date
FROM   wlf_assignment_records_f ar
JOIN   wlf_learning_items_f_vl li
       ON li.learning_item_id = ar.learning_item_id
      AND :p_date BETWEEN li.effective_start_date AND li.effective_end_date
JOIN   per_all_people_f papf
       ON papf.person_id = ar.learner_id
      AND :p_date BETWEEN papf.effective_start_date AND papf.effective_end_date
WHERE  :p_date BETWEEN ar.effective_start_date AND ar.effective_end_date
AND    li.learning_item_type = 'ORA_COURSE'
```

## Overdue required training

```sql
SELECT li.name AS title, COUNT(DISTINCT ar.learner_id) AS learners
FROM   wlf_assignment_records_f ar
JOIN   wlf_learning_items_f_vl li
       ON li.learning_item_id = ar.learning_item_id
      AND TRUNC(SYSDATE) BETWEEN li.effective_start_date AND li.effective_end_date
WHERE  TRUNC(SYSDATE) BETWEEN ar.effective_start_date AND ar.effective_end_date
AND    ar.status = :p_active_status
AND    ar.event_type = :p_required_type
AND    ar.calculated_due_date < TRUNC(SYSDATE)
GROUP  BY li.name
ORDER  BY learners DESC
```

REST and HDL call these values `ORA_ASSN_REC_ACTIVE` and `ORA_REQUIRE_ASSIGNMENT`. Oracle's table description lists shorter
words, so read the real ones with `SELECT status, event_type, COUNT(*)` before you pass them.

Leave out people who no longer work there: join `PER_ALL_ASSIGNMENTS_M`. In a compliance report say how you treated them.

## Offerings of a course

```sql
SELECT li.learning_item_number, li.name AS offering, c.delivery_mode, li.start_date, li.end_date,
       c.maximum_attendees, c.remaining_seats
FROM   wlf_li_classes_f c
JOIN   wlf_learning_items_f_vl li
       ON li.learning_item_id = c.learning_item_id
      AND :p_date BETWEEN li.effective_start_date AND li.effective_end_date
WHERE  c.course_learning_item_id = :p_course_learning_item_id
AND    :p_date BETWEEN c.effective_start_date AND c.effective_end_date
```

## After a load

| Check | How |
|---|---|
| Catalog | items by `LEARNING_ITEM_TYPE` and `STATUS` against the source |
| Offerings without activities | the second file was missed or failed |
| Completions | records per item and year of `COMPLETION_DATE` against the source |
| Completions moved | completion dates one day off mean a time zone problem |
| Wrongly reopened | people with a source completion whose record is active |
| Duplicates | same learner, item and completion date twice |
| Expiry | `EXPIRATION_DATE` filled for training that must be repeated |
