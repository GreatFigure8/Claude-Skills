# SQL guide: time and schedule tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- Records and groups are versioned. Filter `LATEST_VERSION = 'Y'` and leave out `DELETE_FLAG = 'Y'`. Check both on one
  known card before trusting a total.
- **Join on ID and version together.** Joining on the ID alone multiplies rows.
- `LAYER_CODE` and the group type tell reported time from calculated time. Choose one before adding up hours.
- `RESOURCE_ID` is the person ID when `RESOURCE_TYPE` is `PERSON`. `SUBRESOURCE_ID` is the assignment.
- `HWM_TM_REC` is very large. Always give a date range, and a person or a group.
- `HWM_TIMECARDS` and `HWM_TIME_ENTRIES` also exist. Check that they hold rows on the pod before using them.

## Card totals and status

```sql
SELECT papf.person_number, s.start_time, s.stop_time, s.status, s.submission_date,
       s.recorded_hours, s.absence_hours, s.scheduled_hours, s.payroll_transfer
FROM   hwm_tm_rec_grp_sum s
JOIN   hwm_tm_rec_grp g
       ON g.tm_rec_grp_id = s.tm_rec_grp_id
      AND g.tm_rec_grp_version = s.tm_rec_grp_version
      AND g.latest_version = 'Y'
JOIN   per_all_people_f papf
       ON papf.person_id = s.resource_id
      AND TRUNC(SYSDATE) BETWEEN papf.effective_start_date AND papf.effective_end_date
WHERE  s.start_time >= :p_from
AND    s.start_time < :p_to
ORDER  BY papf.person_number, s.start_time
```

## Entries on one card

```sql
SELECT r.start_time, r.stop_time, r.measure, r.unit_of_measure, r.layer_code, r.comment_text
FROM   hwm_tm_rec r
JOIN   hwm_tm_rec_grp_usages u
       ON u.tm_rec_id = r.tm_rec_id
      AND u.tm_rec_version = r.tm_rec_version
JOIN   hwm_tm_rec_grp d
       ON d.tm_rec_grp_id = u.tm_rec_grp_id
      AND d.tm_rec_grp_version = u.tm_rec_grp_version
WHERE  d.parent_tm_rec_grp_id = :p_card_id
AND    r.latest_version = 'Y'
AND    NVL(r.delete_flag, 'N') <> 'Y'
ORDER  BY r.start_time
```

## Statuses on an entry

```sql
SELECT sd.status_def_cd, st.status_value, st.date_from, st.date_to
FROM   hwm_tm_statuses st
JOIN   hwm_tm_status_def_b sd
       ON sd.tm_status_def_id = st.tm_status_def_id
WHERE  st.tm_bldg_blk_id = :p_tm_rec_id
AND    st.tm_bldg_blk_version = :p_version
```

## Attribute names on this pod (Oracle's query)

```sql
SELECT atrb.name, atrb.display_name, atrb.class, atrb.attribute_type
FROM   hwm_tm_atrb_flds_vl atrb
WHERE  atrb.attribute_category NOT IN ('TIME_BUILDING_BLOCK', 'TIME_RECORD', 'TIME_RECORD_GROUP')
```

## After a load

| Check | How |
|---|---|
| Hours match | sum by person and day, one layer only, against the source |
| Nothing stuck | events in `HWM_TM_REC_EVENTS` or `HWM_TM_EVENTS` whose `EVENT_STATUS` isn't complete |
| Messages | `HWM_TM_REP_MSGS` for the cards, errors first |
| Missing cards | active workers who need a card and have none for the period |
| Transfer | `PAYROLL_TRANSFER` on `HWM_TM_REC_GRP_SUM` for approved cards |
| Unpaired punches | an in with no out within the longest allowed shift |
